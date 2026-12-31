"""Live states from the status monitor (Gatus) that runs beside the Console."""
import json
import logging
import urllib.request

from django.conf import settings
from django.core.cache import cache
from django.utils.dateparse import parse_datetime

log = logging.getLogger("access.monitor")
ABOUT = {
    "Backup copied to second server": "The nightly backup reached the operations server.",
    "Backup stored off-site in R2": "An encrypted copy went to storage outside our servers.",
    "Restore drill": "The newest backup was restored for real into an empty database and counted.",
}


def _statuses():
    data = cache.get("gatus")
    if data is None:
        if not settings.GATUS_URL:
            return None
        try:
            with urllib.request.urlopen(settings.GATUS_URL.rstrip("/") + "/api/v1/endpoints/statuses?pageSize=100", timeout=4) as r:  # noqa: S310
                data = json.loads(r.read())
        except (OSError, ValueError) as exc:
            log.warning("status monitor: %s", exc)
            return None
        cache.set("gatus", data, 15)
    return data


def checks(backups: bool):
    """The checks of one kind with their newest result, or None when the monitor does not answer."""
    data = _statuses()
    if data is None:
        return None
    rows = []
    for e in data:
        if (e.get("group") == "Backups") != backups:
            continue
        results = e.get("results") or []
        last = results[-1] if results else None
        good = sum(1 for r in results if r.get("success"))
        problem = ""
        if last and not last.get("success"):
            problem = "; ".join(last.get("errors") or [c["condition"] for c in last.get("conditionResults") or [] if not c.get("success")])
        rows.append({"name": e.get("name", ""), "group": e.get("group", ""), "about": ABOUT.get(e.get("name", ""), ""),
                     "ok": bool(last and last.get("success")), "at": parse_datetime(last["timestamp"][:26].rstrip("Z") + "Z") if last and last.get("timestamp") else None,
                     "problem": problem if last else "No result yet", "ms": round((last or {}).get("duration", 0) / 1e6),
                     "good": good, "results": len(results), "share": round(100 * good / len(results)) if results else 0})
    return rows
