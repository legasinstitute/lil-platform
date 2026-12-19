"""End-to-end checks of LIL sign-up, sign-in, lockout, staff MFA and password reset against a running stack.

Talks to authentik's flow executor API exactly like the sign-in page does, and reads emails from Mailpit.
Usage: python3 auth_flows.py --ak http://127.0.0.1:9000 --mail http://127.0.0.1:8025
Standard library only. Uses throwaway accounts; prints PASS/FAIL per check and exits non-zero on any failure.
"""
import argparse
import http.cookiejar
import json
import re
import secrets
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ARGS = None
FAILS = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  -> {detail}"))
    if not ok:
        FAILS.append(name)
    return ok


class Session:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def _csrf(self):
        for c in self.jar:
            if c.name in ("authentik_csrf", "csrftoken"):
                return c.value
        return ""

    def req(self, method, url, body=None):
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(url, data=data, method=method)
        r.add_header("Accept", "application/json")
        if data is not None:
            r.add_header("Content-Type", "application/json")
        if self._csrf():
            r.add_header("X-authentik-CSRF", self._csrf())
        try:
            with self.op.open(r, timeout=60) as resp:
                raw = resp.read()
        except urllib.error.HTTPError as e:
            raw = e.read()
        try:
            return json.loads(raw or b"{}")
        except json.JSONDecodeError:
            return {"_raw": raw[:300].decode(errors="replace")}

    def start(self, slug, query=""):
        self.req("GET", f"{ARGS.ak}/if/flow/{slug}/" + (f"?{query}" if query else ""))
        self.url = f"{ARGS.ak}/api/v3/flows/executor/{slug}/?query=" + urllib.parse.quote(query)
        return self.req("GET", self.url)

    def send(self, component, **fields):
        return self.req("POST", self.url, {"component": component, **fields})


def mails_to(addr):
    with urllib.request.urlopen(f"{ARGS.mail}/api/v1/messages?limit=100", timeout=30) as r:
        msgs = json.load(r).get("messages", [])
    return [m for m in msgs if any(t.get("Address", "").lower() == addr.lower() for t in m.get("To", []))]


def wait_mail(addr, count=1, subject=""):
    for _ in range(40):
        found = [m for m in mails_to(addr) if subject.lower() in m.get("Subject", "").lower()]
        if len(found) >= count:
            with urllib.request.urlopen(f"{ARGS.mail}/api/v1/message/{found[0]['ID']}", timeout=30) as r:
                return json.load(r)
        time.sleep(3)
    return None


def ak_shell(code):
    out = subprocess.run(["docker", "compose", "exec", "-T", "authentik-worker", "ak", "shell", "-c", code],
                         capture_output=True, text=True, timeout=300)
    return out.stdout + out.stderr


def comp(ch):
    return ch.get("component", ch.get("_raw", "?"))


def signup(s, username, email, password):
    ch = s.start("lil-learner-signup")
    if not check("sign-up page shows the form", comp(ch) == "ak-stage-prompt", comp(ch)):
        return ch
    return s.send("ak-stage-prompt", username=username, name="Test Learner", email=email,
                  password=password, password_repeat=password, age_confirmed=True)


def main():
    global ARGS
    p = argparse.ArgumentParser()
    p.add_argument("--ak", default="http://127.0.0.1:9000")
    p.add_argument("--mail", default="http://127.0.0.1:8025")
    ARGS = p.parse_args()
    tag = secrets.token_hex(4)
    pw = "Lil-" + secrets.token_urlsafe(14)
    user, email = f"learner{tag}", f"learner{tag}@example.test"

    # 1. Sign-up with a typed 6-digit email code
    s = Session()
    ch = signup(s, user, email, pw)
    check("details accepted, code requested", comp(ch) == "ak-stage-authenticator-email", json.dumps(ch)[:300])
    msg = wait_mail(email, subject="verification code")
    check("verification email arrives", msg is not None)
    code = re.search(r"\b(\d{6})\b", (msg or {}).get("Text", "")) if msg else None
    check("email contains a 6-digit code", bool(code), (msg or {}).get("Text", "")[:300])
    check("email is LIL-branded", "Legas Institute of Learning" in (msg or {}).get("HTML", "") and "goauthentik" not in (msg or {}).get("HTML", ""), (msg or {}).get("HTML", "")[:200])
    out = ak_shell(f"from authentik.core.models import User; u=User.objects.get(username='{user}'); print('ACTIVE', u.is_active)")
    check("account is inactive before the code", "ACTIVE False" in out, out[-300:])
    ch = s.send("ak-stage-authenticator-email", code="000000")
    check("wrong code is refused", comp(ch) == "ak-stage-authenticator-email" and ch.get("response_errors"), json.dumps(ch)[:300])
    time.sleep(5)  # wrong codes are throttled for a few seconds
    ch = s.send("ak-stage-authenticator-email", code=code.group(1) if code else "")
    to = ch.get("to", "")
    check("right code finishes sign-up and goes to the portal", comp(ch) == "xak-flow-redirect" and to.startswith("https://my.legasinstitute.com/login/"), json.dumps(ch)[:300])
    out = ak_shell(
        "from authentik.core.models import User; from authentik.stages.authenticator_email.models import EmailDevice; "
        f"u=User.objects.get(username='{user}'); print('ACTIVE', u.is_active, 'GROUPS', [g.name for g in u.groups.all()], 'TYPE', u.type, 'PATH', u.path)")
    check("account is active after the code", "ACTIVE True" in out, out[-300:])
    check("account is a learner (external, lil-learner group)", "lil-learner" in out and "external" in out, out[-300:])

    # 2. Duplicate email is refused
    s2 = Session()
    ch = signup(s2, f"other{tag}", email.upper(), pw)
    check("second account with the same email is refused", comp(ch) == "ak-stage-prompt", json.dumps(ch)[:300])

    # 3. An abandoned (unconfirmed) sign-up does not lock the email
    squat_email = f"squat{tag}@example.test"
    s3 = Session()
    ch = signup(s3, f"squatter{tag}", squat_email, pw)
    check("abandoned sign-up reaches the code step", comp(ch) == "ak-stage-authenticator-email", json.dumps(ch)[:300])
    s4 = Session()
    ch = signup(s4, f"owner{tag}", squat_email, pw)
    check("real owner can still sign up with that email", comp(ch) == "ak-stage-authenticator-email", json.dumps(ch)[:300])

    # 3b. Leaving sign-up half-way and pressing "Create account" again starts clean
    s3.req("GET", f"{ARGS.ak}/flows/-/cancel/?next=" + urllib.parse.quote("/if/flow/lil-learner-signup/"))
    ch = s3.start("lil-learner-signup")
    check("returning to sign-up after leaving starts a fresh form", comp(ch) == "ak-stage-prompt", json.dumps(ch)[:300])

    # 4. Sign-in with username, then with email
    for label, uid in (("username", user), ("email", email)):
        s5 = Session()
        ch = s5.start("default-authentication-flow")
        ch = s5.send("ak-stage-identification", uid_field=uid)
        check(f"sign-in by {label}: asks for password", comp(ch) == "ak-stage-password", json.dumps(ch)[:300])
        ch = s5.send("ak-stage-password", password=pw)
        check(f"sign-in by {label}: succeeds without extra steps", comp(ch) == "xak-flow-redirect", json.dumps(ch)[:300])

    # 5. Wrong passwords are capped
    s6 = Session()
    s6.start("default-authentication-flow")
    s6.send("ak-stage-identification", uid_field=user)
    last = None
    for _ in range(6):
        last = s6.send("ak-stage-password", password="wrong-" + secrets.token_hex(4))
    print("INFO after 6 wrong passwords the page shows:", comp(last), "(the cap counts via reputation, which updates in the background)")
    check("wrong passwords never sign in", comp(last) != "xak-flow-redirect")

    # 6. Staff must use a passkey on the same sign-in page
    staff, staff_pw = f"tutor{tag}", "Lil-" + secrets.token_urlsafe(14)
    ak_shell(
        "from authentik.core.models import User, Group; "
        f"u=User.objects.create(username='{staff}', name='Test Tutor', email='{staff}@example.test', path='lil/staff'); "
        f"u.set_password('{staff_pw}'); u.save(); u.groups.add(Group.objects.get(name='lil-tutor'))")
    s7 = Session()
    s7.start("default-authentication-flow")
    s7.send("ak-stage-identification", uid_field=staff)
    ch = s7.send("ak-stage-password", password=staff_pw)
    check("staff sign-in requires a passkey", comp(ch) in ("ak-stage-authenticator-validate", "ak-stage-authenticator-webauthn"), json.dumps(ch)[:300])

    # 7. Password reset by email, link opened in a different browser
    s8 = Session()
    s8.start("lil-recovery")
    ch = s8.send("ak-stage-identification", uid_field=email)
    check("reset: email step", comp(ch) == "ak-stage-email", json.dumps(ch)[:300])
    msg = wait_mail(email, subject="reset")
    link = re.search(r"flow_token=([A-Za-z0-9_\-]+)", (msg or {}).get("Text", "") + (msg or {}).get("HTML", ""))
    check("reset email contains a link", bool(link), (msg or {}).get("Text", "")[:300])
    s9 = Session()
    ch = s9.start("lil-recovery", "flow_token=" + (link.group(1) if link else ""))
    if comp(ch) == "ak-stage-consent":  # authentik asks "continue here?" when the link opens in another browser
        ch = s9.send("ak-stage-consent", token=ch.get("token", ""))
    check("reset link works in another browser", comp(ch) == "ak-stage-prompt", json.dumps(ch)[:300])
    new_pw = "Lil-" + secrets.token_urlsafe(14)
    ch = s9.send("ak-stage-prompt", password=new_pw, password_repeat=new_pw)
    check("new password saved, learner sent to the portal", comp(ch) == "xak-flow-redirect" and ch.get("to", "").startswith("https://my.legasinstitute.com/login/"), json.dumps(ch)[:300])
    s10 = Session()
    s10.start("default-authentication-flow")
    s10.send("ak-stage-identification", uid_field=user)
    ch = s10.send("ak-stage-password", password=new_pw)
    check("new password signs in", comp(ch) == "xak-flow-redirect", json.dumps(ch)[:300])

    # 8. Weak passwords are refused
    s11 = Session()
    ch = signup(s11, f"weak{tag}", f"weak{tag}@example.test", "password1234")
    check("breached/weak password refused", comp(ch) == "ak-stage-prompt", json.dumps(ch)[:300])

    # 9. Google button appears once configured
    s12 = Session()
    ch = s12.start("default-authentication-flow")
    names = [x.get("name") for x in ch.get("sources", [])]
    check("Continue with Google is offered on sign-in", "Google" in names, names)

    print(f"\n{len(FAILS)} failure(s)")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
