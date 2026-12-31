"""Template context: the viewer's Person and the menu, filtered to what they may see."""
from . import live, perms

# group -> (permission the page needs, url name, label, the figure from access.live that belongs beside it).
# A link is shown only when its page will open.
MENU = [
    ("Learning", [
        ("learners.view", "learners", "Learners", ""),
        ("learners.view", "grading", "Marking", "to_mark"),
        ("help.view", "help", "Questions", "help"),
        ("documents.view", "documents", "Documents", "documents"),
        ("cohorts.view", "cohorts", "Cohorts", ""),
        ("tutors.view", "tutors", "Tutors", ""),
        ("academics.view", "academics", "Paths and courses", ""),
        ("events.view", "events", "Events", ""),
        ("announcements.view", "announcements", "Announcements", ""),
        ("learners.delete", "removals", "Deletion requests", "removals"),
    ]),
    ("Our organisation", [("workspace.view", "workspace", "Our area", "own_tasks")]),
    ("People", [
        ("people.view", "people", "People", ""),
        ("console.roles.edit", "roles", "Roles", ""),
        ("partners.view", "partners", "Partners", ""),
        ("suppliers.view", "vendors", "Vendors", ""),
    ]),
    ("Running LIL", [
        ("analytics.view", "analytics", "Analytics", ""),
        ("finance.view", "finance", "Finance", ""),
        ("incidents.view", "incidents", "Incidents", "incidents"),
        ("health.view", "health", "Service health", ""),
        ("backups.view", "backups", "Backups", ""),
    ]),
    ("Console", [
        ("console.sync.view", "sync", "Sync", ""),
        ("audit.view", "audit", "Audit log", ""),
        ("console.settings.edit", "settings", "Settings", ""),
    ]),
]


def menu_for(person, here=""):
    out = []
    for group, links in MENU:
        items = [{"url": url, "label": label, "figure": figure, "here": url == here} for perm, url, label, figure in links
                 if perms.has_perm(person, perm) and (url != "workspace" or (person and person.org_id))]
        if items:
            out.append({"name": group, "items": items})
    return out


def nav(request):
    from django.conf import settings
    person = getattr(request, "person", None)
    ready = bool(person) and not (settings.REQUIRE_MFA and getattr(request, "mfa_page", False) and not request.session.get("mfa_at"))
    menu = menu_for(person, getattr(getattr(request, "resolver_match", None), "url_name", "")) if ready else []
    return {
        "person": person,
        "practice_mode": settings.ADAPTERS_DRY_RUN and not settings.TESTING,
        "menu": menu,
        "signature": live.signature(person) if ready else "",
        "is_owner": bool(person and person.is_owner),
        "can_open": {i["url"] for g in menu for i in g["items"]},
    }
