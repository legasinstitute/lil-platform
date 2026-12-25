"""Template context: the viewer's Person and the nav filtered to what they may see."""
from . import catalogue, perms

# Area -> (url name, nav label). Only areas with a landing view in this increment appear.
NAV = [
    ("people", "people", "People"),
    ("learners", "learners", "Learners"),
    ("learners", "grading", "Grading"),
    ("academics", "academics", "Academics"),
    ("tutors", "tutors", "Tutors"),
    ("cohorts", "cohorts", "Cohorts"),
    ("events", "events", "Events"),
    ("announcements", "announcements", "Announcements"),
    ("analytics", "analytics", "Analytics"),
    ("audit", "audit", "Audit log"),
]


def nav(request):
    person = getattr(request, "person", None)
    areas = perms.allowed_areas(person)
    items = [{"url": url, "label": label} for area, url, label in NAV if area in areas]
    return {
        "person": person,
        "nav_items": items,
        "is_owner": bool(person and person.is_owner),
        "console_areas": catalogue.AREAS,
    }
