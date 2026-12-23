"""Which tutors help with a given course or path."""
from __future__ import annotations

from . import catalogue


def for_course(course_id):
    """Active tutors assigned to this course directly, or to any path the course belongs to."""
    from .models import Tutor

    path_ids = [p["id"] for p in catalogue.paths_for_course(course_id)]
    scopes = [("course", course_id)] + [("path", pid) for pid in path_ids]
    q = None
    from django.db.models import Q

    for scope, sid in scopes:
        clause = Q(assignments__scope=scope, assignments__scope_id=sid)
        q = clause if q is None else (q | clause)
    if q is None:
        return []
    return list(Tutor.objects.filter(active=True).filter(q).distinct())


def for_path(path_id):
    from .models import Tutor

    return list(Tutor.objects.filter(active=True, assignments__scope="path", assignments__scope_id=path_id).distinct())


def directory():
    """All active tutors with a readable list of what they cover, for the tutor directory page."""
    from .models import Tutor

    out = []
    for t in Tutor.objects.filter(active=True).prefetch_related("assignments"):
        covers = []
        for a in t.assignments.all():
            if a.scope == "course":
                c = catalogue.by_id(a.scope_id)
                covers.append(c["title"] if c else a.scope_id)
            else:
                p = catalogue.path_by_id(a.scope_id)
                covers.append((p["title"] if p else a.scope_id) + " path")
        out.append({"tutor": t, "covers": sorted(covers)})
    return out
