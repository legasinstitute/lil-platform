"""Read-only view of the academic catalogue (paths and courses).

The catalogue is the same content/paths.yaml the portal and Moodle build from, baked into the Console
image at /app/catalogue.yaml. The Console reads it to show what is offered; changing it is a content
task in the repo, and publishing/unpublishing a path (a later increment) goes through the portal
adapter as a ChangeRecord.
"""
from __future__ import annotations

import functools

import yaml
from django.conf import settings


@functools.lru_cache(maxsize=1)
def _data():
    path = getattr(settings, "CATALOGUE_PATH", "/app/catalogue.yaml")
    try:
        with open(path) as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        # Catalogue is baked into the image in production; if it's ever absent, degrade to empty
        # (views show no paths/courses) rather than erroring.
        return {}


def all_paths():
    return _data().get("paths", [])


def path_by_id(pid):
    return next((p for p in all_paths() if p.get("id") == pid), None)


def schools():
    """Paths grouped by school, in first-seen order."""
    out = {}
    for p in all_paths():
        out.setdefault(p.get("school", "Other"), []).append(p)
    return out


def counts():
    paths = all_paths()
    open_paths = [p for p in paths if p.get("status") == "open"]
    course_ids = {c for p in open_paths for c in p.get("courses", [])}
    return {"paths": len(paths), "open": len(open_paths), "coming": len(paths) - len(open_paths),
            "courses": len(course_ids)}


def courses():
    """Distinct built course ids across open paths, in first-seen order (used for Moodle enrolment)."""
    seen = []
    for p in all_paths():
        for c in p.get("courses", []):
            if c not in seen:
                seen.append(c)
    return seen


def path_courses(pid):
    """The course ids of one path, in order."""
    return list((path_by_id(pid) or {}).get("courses", []))
