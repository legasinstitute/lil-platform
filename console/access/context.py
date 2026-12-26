"""Template context: the viewer's Person and the nav filtered to what they may see."""
from . import perms

# (permission the page needs, url name, nav label, one line for the dashboard). A link is shown only when its page will open.
NAV = [
    ("people.view", "people", "People", "Who may use the Console, and what they may do."),
    ("learners.view", "learners", "Learners", "Find a learner, see progress and enrolments."),
    ("learners.view", "grading", "Marking", "Work that learners have handed in."),
    ("academics.view", "academics", "Academics", "Schools, paths and courses."),
    ("tutors.view", "tutors", "Tutors", "Tutors and the courses they cover."),
    ("cohorts.view", "cohorts", "Cohorts", "Groups that study together."),
    ("events.view", "events", "Events", "Live sessions and recordings."),
    ("announcements.view", "announcements", "Announcements", "Messages to learners."),
    ("analytics.view", "analytics", "Analytics", "Enrolments, completions and sign-ups."),
    ("audit.view", "audit", "Audit log", "Everything done in the Console."),
    ("console.roles.edit", "roles", "Roles", "Ready-made sets of permissions."),
    ("console.settings.edit", "settings", "Settings", "Switches and addresses."),
    ("console.settings.edit", "queue", "Queue", "Changes that wait or have failed."),
]


def nav(request):
    from django.conf import settings
    person = getattr(request, "person", None)
    here = getattr(getattr(request, "resolver_match", None), "url_name", "")
    items = [{"url": url, "label": label, "about": about, "here": url == here}
             for perm, url, label, about in NAV if perms.has_perm(person, perm)]
    return {
        "person": person,
        "practice_mode": settings.ADAPTERS_DRY_RUN and not settings.TESTING,
        "nav_items": items,
        "is_owner": bool(person and person.is_owner),
        "can_open": {i["url"] for i in items},
    }
