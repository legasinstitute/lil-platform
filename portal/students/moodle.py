"""Best-effort Moodle enrolment from the portal (ADR 0004).

When a learner starts a course on the portal, enrol them in the matching Moodle course so the two
systems stay in step without a manual Console action. Runs on the learning server alongside Moodle;
the LIL course id is the Moodle course idnumber, the learner is resolved by email.

This is best-effort: a Moodle hiccup must never block a learner from starting a course, so failures
are logged and swallowed. With no MOODLE_WS_TOKEN (tests, local, pre-go-live) it is a no-op.
"""
from __future__ import annotations

import json as _json
import logging
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings

log = logging.getLogger("students.moodle")
STUDENT_ROLE_ID = 5


def enabled() -> bool:
    return bool(getattr(settings, "MOODLE_WS_TOKEN", "") and getattr(settings, "MOODLE_WS_URL", ""))


def _ws(function, params, timeout=10):
    base = settings.MOODLE_WS_URL.rstrip("/")
    form = {"wstoken": settings.MOODLE_WS_TOKEN, "moodlewsrestformat": "json", "wsfunction": function}
    form.update(_flatten(params))
    data = urllib.parse.urlencode(form).encode()
    req = urllib.request.Request(base + "/webservice/rest/server.php", data=data, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read().decode()
    out = _json.loads(body) if body and body != "null" else None
    if isinstance(out, dict) and out.get("exception"):
        raise RuntimeError(f"{out.get('errorcode')}: {out.get('message')}")
    return out


def enrol(email: str, course_idnumber: str) -> bool:
    """Enrol a learner (by email) into a Moodle course (by idnumber). Best-effort; returns success."""
    if not enabled() or not email or not course_idnumber:
        return False
    try:
        users = _ws("core_user_get_users_by_field", {"field": "email", "values": [email]})
        if not users:
            log.warning("moodle enrol: no Moodle user for %s", email)
            return False
        courses = (_ws("core_course_get_courses_by_field", {"field": "idnumber", "value": course_idnumber}) or {})
        clist = courses.get("courses") if isinstance(courses, dict) else None
        if not clist:
            log.warning("moodle enrol: no course idnumber %s", course_idnumber)
            return False
        _ws("enrol_manual_enrol_users", {"enrolments": [
            {"roleid": STUDENT_ROLE_ID, "userid": users[0]["id"], "courseid": clist[0]["id"]}]})
        return True
    except (urllib.error.URLError, RuntimeError, OSError, KeyError, TimeoutError) as e:
        log.warning("moodle enrol failed for %s/%s: %s", email, course_idnumber, e)
        return False


class WorkRefused(Exception):
    """Moodle did not do it. The message says why, in words for a tutor."""


def _work_request(path="", body=None):
    """Our own endpoint in Moodle (deploy/moodle/lil_work.php), over the private Docker network. Moodle only answers
    to its public name, so the request carries that name."""
    if not (settings.MOODLE_INTERNAL_URL and settings.INTERNAL_KEY):
        raise WorkRefused("The portal is not linked to Moodle.")
    req = urllib.request.Request(settings.MOODLE_INTERNAL_URL.rstrip("/") + "/lil/work.php" + path,
                                 data=_json.dumps(body).encode() if body is not None else None,
                                 headers={"X-LIL-Key": settings.INTERNAL_KEY, "Content-Type": "application/json",
                                          "Host": urllib.parse.urlsplit(settings.MOODLE_WWWROOT).netloc})
    try:
        return _no_redirect.open(req, timeout=6)
    except urllib.error.HTTPError as e:
        try:
            reason = _json.loads(e.read() or b"{}").get("error")
        except (ValueError, AttributeError, OSError):
            reason = None
        log.warning("moodle work %s: HTTP %s %s", path or "grade", e.code, reason or "")
        raise WorkRefused(reason or f"Moodle answered with an error (HTTP {e.code}).") from e
    except (urllib.error.URLError, OSError) as e:
        log.warning("moodle work %s: %s", path or "grade", e)
        raise WorkRefused("Moodle cannot be reached right now. Nothing was changed; try again in a few minutes.") from e


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # a redirect means a wrong address: never carry the key anywhere else


_no_redirect = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)


def grade_work(moodle_id: int, result: str, feedback: str) -> None:
    with _work_request(body={"submission": moodle_id, "result": result, "feedback": feedback}) as r:
        try:
            ok = _json.loads(r.read() or b"{}").get("ok")
        except (ValueError, AttributeError):
            ok = False
    if not ok:
        raise WorkRefused("Moodle gave an unclear answer. Open the work again to see whether the mark is there.")


def act(op: str, **what) -> None:
    """Change an account or an enrolment in Moodle: enrol, unenrol, forget. Raises WorkRefused with the reason."""
    with _work_request(body={"op": op, **what}) as r:
        try:
            ok = _json.loads(r.read() or b"{}").get("ok")
        except (ValueError, AttributeError):
            ok = False
    if not ok:
        raise WorkRefused("Moodle gave an unclear answer. Look at the learner again to see whether it was done.")


def work_file(moodle_id: int, file_id: int, limit: int) -> bytes:
    with _work_request(f"?submission={int(moodle_id)}&file={int(file_id)}") as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise WorkRefused("This file is too large to open here.")
    return data


def _flatten(params, prefix=""):
    out = {}
    if isinstance(params, dict):
        for k, v in params.items():
            key = f"{prefix}[{k}]" if prefix else k
            out.update(_flatten(v, key))
    elif isinstance(params, (list, tuple)):
        for i, v in enumerate(params):
            out.update(_flatten(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = params
    return out
