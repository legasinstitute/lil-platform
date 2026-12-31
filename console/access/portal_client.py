"""Live read/write link to the learning server's portal (ADR 0004).

The Console runs on lil-ops; the portal runs on the learning server. They share the private
network (10.42.0.0/24). This client calls the portal's internal/console/* API over that private
IP with the shared X-LIL-Key, so the Console always shows live learning-system state rather than a
copy. When the link isn't configured (no LEARN_PRIVATE_IP / PORTAL_INTERNAL_KEY — e.g. tests, local,
or before the first cross-server deploy) every call raises PortalUnavailable and views fall back to
an "offline" state instead of erroring.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings


class PortalUnavailable(Exception):
    """The portal link is unconfigured or unreachable."""


class PortalRefused(PortalUnavailable):
    """The portal answered and said no. The message is its reason, and trying again will not help."""


def configured() -> bool:
    return bool(settings.PORTAL_INTERNAL_URL and settings.PORTAL_INTERNAL_KEY)


def _call(path: str, params: dict | None = None, *, method: str = "GET", body: dict | None = None, raw: bool = False):
    if not configured():
        raise PortalUnavailable("portal link not configured")
    url = settings.PORTAL_INTERNAL_URL.rstrip("/") + "/internal/console/" + path
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "X-LIL-Key": settings.PORTAL_INTERNAL_KEY,
        **({"Content-Type": "application/json"} if data else {})})
    try:
        with urllib.request.urlopen(req, timeout=settings.PORTAL_INTERNAL_TIMEOUT) as r:
            if raw:
                return r.read()
            out = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        if e.code == 404 and method == "GET":
            if path == "learner":
                return {"found": False}
            raise PortalRefused("not found") from e
        try:
            reason = json.loads(e.read() or b"{}").get("error")
        except (ValueError, AttributeError, OSError):
            reason = None
        if reason and e.code < 500:
            raise PortalRefused(str(reason)) from e
        raise PortalUnavailable(f"the learning system answered with an error (HTTP {e.code})") from e
    except (TimeoutError, ValueError) as e:
        raise PortalUnavailable("the learning system took too long or gave an unclear answer") from e
    except (urllib.error.URLError, OSError) as e:
        raise PortalUnavailable(f"the learning system cannot be reached ({getattr(e, 'reason', e)})") from e
    if method == "POST" and isinstance(out, dict) and out.get("ok") is False:
        raise PortalRefused(str(out.get("error") or "the learning system refused the change"))
    return out


def get(path: str, **params) -> dict:
    return _call(path, params)


def get_file(path: str, **params) -> bytes:
    return _call(path, params, raw=True)


def post(path: str, payload: dict) -> dict:
    return _call(path, method="POST", body=payload)


def overview(courses: str = "") -> dict:
    return _call("overview", {"courses": courses})


def analytics(courses: str = "") -> dict:
    return _call("analytics", {"courses": courses})


def submissions(status: str = "", courses: str = "", limit: int = 50, offset: int = 0) -> dict:
    return _call("submissions", {"status": status, "courses": courses, "limit": limit, "offset": offset})


def submission(sub_id) -> dict:
    return _call("submission", {"id": sub_id})


def submission_file(sub_id, file_id) -> bytes:
    return _call("submission/file", {"id": sub_id, "file": file_id}, raw=True)


def submission_grade(sub_id, result: str, notes: str, by: str) -> dict:
    return _call("submission/grade", method="POST",
                 body={"id": sub_id, "result": result, "notes": notes, "by": by})


def learners(q: str = "", limit: int = 50, offset: int = 0, courses: str = "") -> dict:
    return _call("learners", {"q": q, "limit": limit, "offset": offset, "courses": courses})


def learner(number: str) -> dict:
    return _call("learner", {"number": number})


def tutors(include_inactive: bool = False) -> dict:
    return _call("tutors", {"all": "1"} if include_inactive else None)


def tutor_save(payload: dict) -> dict:
    return _call("tutor/save", method="POST", body=payload)


def tutor_assign(payload: dict) -> dict:
    return _call("tutor/assign", method="POST", body=payload)


def tutor_unassign(assignment_id) -> dict:
    return _call("tutor/unassign", method="POST", body={"assignment_id": assignment_id})


def cohorts() -> dict:
    return _call("cohorts")


def events() -> dict:
    return _call("events")


def set_exempt(number: str, exempt: bool, by: str) -> dict:
    return _call("exempt", method="POST", body={"number": number, "exempt": exempt, "by": by})


def event_save(payload: dict) -> dict:
    return _call("event/save", method="POST", body=payload)


def event_cancel(event_id, by: str) -> dict:
    return _call("event/cancel", method="POST", body={"id": event_id, "by": by})


def event_broadcast(event_id, by: str) -> dict:
    return _call("event/broadcast", method="POST", body={"id": event_id, "by": by})


def announcements() -> dict:
    return _call("announcements")


def announcement_save(payload: dict) -> dict:
    return _call("announcement/save", method="POST", body=payload)


def announcement_broadcast(ann_id, by: str) -> dict:
    return _call("announcement/broadcast", method="POST", body={"id": ann_id, "by": by})
