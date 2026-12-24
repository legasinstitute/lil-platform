"""Moodle adapter: enrolment and account sync via Moodle's Web Services REST API.

Config: config['url'] (Moodle base, e.g. https://learn.legasinstitute.com) and config['token']
(a Web Services token for a dedicated lil-console service account — owner-created, see README).
Until the token is set the registry keeps this adapter in dry-run.

Moodle WS quirks handled here: parameters are form-encoded with nested keys
(enrolments[0][userid]=...), the response is JSON (moodlewsrestformat=json), and an error comes
back as HTTP 200 with an {"exception": ...} body rather than a 4xx — so every call checks for it.

Course mapping: the LIL course id is the Moodle course idnumber; the learner is resolved by email.
"""
from __future__ import annotations

import json as _json
import urllib.error
import urllib.parse
import urllib.request

from .base import Adapter, AdapterError

STUDENT_ROLE_ID = 5  # standard Moodle "student" role


class MoodleAdapter(Adapter):
    system = "moodle"

    def _ws(self, function, params):
        base = self.config["url"].rstrip("/")
        form = {"wstoken": self.config["token"], "moodlewsrestformat": "json", "wsfunction": function}
        form.update(_flatten(params))
        data = urllib.parse.urlencode(form).encode()
        req = urllib.request.Request(base + "/webservice/rest/server.php", data=data, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                body = r.read().decode()
        except urllib.error.HTTPError as e:
            raise AdapterError(f"moodle {function}: HTTP {e.code} {e.read().decode()[:200]}") from e
        except Exception as e:  # noqa: BLE001
            raise AdapterError(f"moodle {function}: {e}") from e
        out = _json.loads(body) if body and body != "null" else None
        if isinstance(out, dict) and out.get("exception"):
            raise AdapterError(f"moodle {function}: {out.get('errorcode')}: {out.get('message')}")
        return out

    # --- resolution helpers ---
    def _user_id(self, email):
        res = self._ws("core_user_get_users_by_field", {"field": "email", "values": [email]})
        if not res:
            raise AdapterError(f"no Moodle user for {email}")
        return res[0]["id"]

    def _course_id(self, course):
        res = self._ws("core_course_get_courses_by_field", {"field": "idnumber", "value": course})
        courses = (res or {}).get("courses") if isinstance(res, dict) else None
        if not courses:
            raise AdapterError(f"no Moodle course with idnumber '{course}'")
        return courses[0]["id"]

    # --- handlers (action == ChangeRecord.action) ---
    def _enrol(self, change):
        a = change.after
        uid, cid = self._user_id(a["email"]), self._course_id(a["course"])
        self._ws("enrol_manual_enrol_users", {"enrolments": [
            {"roleid": a.get("roleid", STUDENT_ROLE_ID), "userid": uid, "courseid": cid}]})
        return {"enrolled": a["email"], "course": a["course"], "userid": uid, "courseid": cid}

    def _unenrol(self, change):
        a = change.after
        uid, cid = self._user_id(a["email"]), self._course_id(a["course"])
        self._ws("enrol_manual_unenrol_users", {"enrolments": [{"userid": uid, "courseid": cid}]})
        return {"unenrolled": a["email"], "course": a["course"]}

    def _suspend(self, change):
        email = change.after.get("email") or change.before.get("email")
        uid = self._user_id(email)
        self._ws("core_user_update_users", {"users": [{"id": uid, "suspended": 1}]})
        return {"suspended": email}

    def _restore(self, change):
        email = change.after.get("email") or change.before.get("email")
        uid = self._user_id(email)
        self._ws("core_user_update_users", {"users": [{"id": uid, "suspended": 0}]})
        return {"restored": email}


def _flatten(params, prefix=""):
    """Moodle wants nested params as form keys: {'enrolments':[{'userid':1}]} -> enrolments[0][userid]=1."""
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
