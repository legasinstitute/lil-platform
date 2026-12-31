"""Production smoke test of the whole learner journey, with a throwaway account that is removed afterwards.

portal -> LIL account sign-in -> enrolment form -> start a course -> Moodle course page.
Run by the deploy workflow. The account is created and deleted by the caller (see hetzner-deploy.yml).
Usage: python3 prod_smoke.py <username> <password>
"""
import http.cookiejar
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

PORTAL = "https://my.legasinstitute.com"
IDP = "https://id.legasinstitute.com"
FAILS = []


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), NoRedirect)


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {str(detail)[:300]}"))
    if not ok:
        FAILS.append(name)
    return ok


def req(method, url, data=None, headers=None):
    body = None
    h = {"User-Agent": "LIL-smoke-test/1.0", "Accept": "text/html,application/json"}
    h.update(headers or {})
    if isinstance(data, dict) and h.get("Content-Type") == "application/json":
        body = json.dumps(data).encode()
    elif isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode()
        h["Content-Type"] = "application/x-www-form-urlencoded"
    r = urllib.request.Request(url, data=body, method=method, headers=h)
    try:
        resp = op.open(r, timeout=60)
        return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def cookie(name, host):
    for c in jar:
        if c.name == name and host.endswith(c.domain.lstrip(".")):
            return c.value
    return ""


def follow(url, limit=15):
    """GET and follow redirects by hand (so cookies on every host are kept). Returns (status, url, body)."""
    for _ in range(limit):
        st, hd, body = req("GET", url)
        if st in (301, 302, 303, 307, 308):
            url = urllib.parse.urljoin(url, hd["Location"])
            continue
        return st, url, body
    return 0, url, b""


def ak_flow(flow_url, username, password):
    """Drive the LIL account sign-in page like the browser app does. Returns the URL it sends us to."""
    parts = urllib.parse.urlsplit(flow_url)
    slug = parts.path.rstrip("/").split("/")[-1]
    api = f"{IDP}/api/v3/flows/executor/{slug}/?query=" + urllib.parse.quote(parts.query)
    hdr = {"Content-Type": "application/json", "Accept": "application/json"}

    def call(method, data=None):
        nonlocal api
        h = dict(hdr)
        csrf = cookie("authentik_csrf", "id.legasinstitute.com")
        if csrf:
            h["X-authentik-CSRF"] = csrf
        st, hd, body = req(method, api, data, h)
        for _ in range(5):
            if st == 302 and hd.get("Location", "").startswith("/api/v3/flows/executor/"):
                api = urllib.parse.urljoin(IDP, hd["Location"])  # after a POST, or to normalise its query string
                st, hd, body = req("GET", api, None, h)
        try:
            return json.loads(body or b"{}") | ({} if body else {"_status": st, "_location": hd.get("Location"), "_type": hd.get("Content-Type")})
        except ValueError:
            return {"_status": st, "_type": hd.get("Content-Type"), "_body": body[:200].decode(errors="replace")}

    ch = call("GET")
    for _ in range(6):
        comp = ch.get("component")
        print("  step:", comp, sorted(k for k in ch if k not in ("flow_info", "pending_user_avatar")),
              {k: ch.get(k) for k in ("device_challenges", "configuration_stages", "password_fields", "response_errors") if k in ch})
        if comp == "ak-stage-identification":
            ch = call("POST", {"component": comp, "uid_field": username})
        elif comp == "ak-stage-password":
            ch = call("POST", {"component": comp, "password": password})
        elif comp == "xak-flow-redirect":
            return urllib.parse.urljoin(IDP, ch["to"])
        else:
            check("sign-in page reached a known step", False, {k: ch.get(k) for k in ("component", "response_errors", "error_message", "_status", "_location", "_body")})
            return None
    return None


def main(username, password):
    st, url, body = follow(PORTAL + "/login/?next=/")
    check("portal sends you to the LIL account sign-in", "/if/flow/" in url and url.startswith(IDP), url)
    nxt = ak_flow(url, username, password)
    check("LIL account sign-in succeeds", bool(nxt), nxt)
    if not nxt:
        return
    st, url, body = follow(nxt)
    check("back on the portal, asked to enrol first", url.startswith(PORTAL + "/onboarding/") and st == 200, f"{st} {url}")
    token = re.search(rb'name="csrfmiddlewaretoken" value="([^"]+)"', body)
    form = {"csrfmiddlewaretoken": token.group(1).decode() if token else "", "first_name": "Smoke", "last_name": "Test",
            "country": "Sierra Leone", "city": "Freetown", "date_of_birth": "1999-01-01", "education_level": "sss",
            "employment": "student", "goal": "first_job", "hours_per_week": "5", "device": "phone",
            "accept_terms": "on", "accept_privacy": "on"}
    st, hd, body = req("POST", PORTAL + "/onboarding/", form, {"Referer": PORTAL + "/onboarding/"})
    check("enrolment form is accepted", st == 302 and hd.get("Location", "").endswith("/dashboard/"), f"{st} {hd.get('Location')}")
    st, url, body = follow(PORTAL + "/dashboard/")
    check("dashboard shows a student number", st == 200 and b"LIL-" in body, st)
    st, url, body = follow(PORTAL + "/courses/digital-essentials/")
    check("course page shows computer setup with Lab Kit downloads",
          st == 200 and b"lil-labkit-windows-x64.zip" in body and b"lil-check setup-check digital-essentials" in body, st)
    st2, _, _ = req("GET", "https://legasinstitute.com/downloads/lil-labkit-windows-x64.zip")
    check("Lab Kit download is available", st2 == 200, st2)
    token = re.search(rb'name="csrfmiddlewaretoken" value="([^"]+)"', body)
    st, hd, _ = req("POST", PORTAL + "/courses/digital-essentials/start/",
                    {"csrfmiddlewaretoken": token.group(1).decode() if token else "", "ready": "1"},
                    {"Referer": PORTAL + "/courses/digital-essentials/"})
    check("starting a course goes to Moodle", st == 302 and "learn.legasinstitute.com" in hd.get("Location", ""), hd.get("Location"))
    st, url, body = follow(hd.get("Location", ""), limit=20)
    ok = st == 200 and "/course/view.php" in url and b"Digital Essentials" in body
    check("Moodle opens the course, signed in and enrolled", ok, f"{st} {url}")
    check("learners see the way back (My LIL, Paths) and no Edit mode",
          b">My LIL" in re.sub(rb">\s+", b">", body) and b'name="setmode"' not in body, url)
    st2, hd2, _ = req("GET", "https://legasinstitute.com/explainers/digital-essentials/w01-your-computer-m1-meet-your-laptop.html")
    rules = [r.split() for r in (hd2.get("Content-Security-Policy") or "").split(";") if r.strip()]
    framers = next((r[1:] for r in rules if r[0] == "frame-ancestors"), [])
    check("interactive lessons may be shown inside a Moodle lesson",
          st2 == 200 and framers == ["'self'", "https://learn.legasinstitute.com"] and not hd2.get("X-Frame-Options"),
          f"{st2} X-Frame-Options={hd2.get('X-Frame-Options')} frame-ancestors={framers}")
    st, url, body = follow("https://learn.legasinstitute.com/lil/enrol.php?course=it-support", limit=20)
    check("a career course stays locked until its path is joined and Foundations is done",
          url.startswith(PORTAL + "/courses/it-support/") and b"IT Support path" in body, f"{st} {url}")
    st, url, body = follow(PORTAL + "/paths/")
    check("paths page lists every path", st == 200 and body.count(b'class="card') >= 25 and b"Digital Foundations" in body, f"{st} {url}")
    st, url, body = follow(PORTAL + "/dashboard/")
    token = re.search(rb'name="csrfmiddlewaretoken" value="([^"]+)"', body)
    st, hd, _ = req("POST", PORTAL + "/logout/", {"csrfmiddlewaretoken": token.group(1).decode() if token else ""}, {"Referer": PORTAL + "/dashboard/"})
    st, url, body = follow(urllib.parse.urljoin(PORTAL, hd.get("Location", "/")), limit=20)
    if url.startswith(IDP + "/if/flow/"):
        # The LIL account's logout page runs in the browser: drive it the way the page's script does.
        nxt = ak_flow(url, username, password)
        st, url, body = follow(nxt, limit=20) if nxt else (0, url, b"")
    check("log out ends on the portal home, signed out", url.rstrip("/") == PORTAL and b"Create your free account" in body, f"{st} {url}")
    st, url, body = follow(PORTAL + "/login/")
    check("after log out, signing in asks again (no automatic sign-in)", url.startswith(IDP + "/if/flow/"), f"{st} {url}")
    st, url, body = follow("https://learn.legasinstitute.com/my/courses.php", limit=20)
    check("Moodle is signed out too", url.startswith(IDP + "/if/flow/"), f"{st} {url}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
    print(f"{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)
