"""The permission catalogue: every `area.action` the Console can check.

This is the single source of truth. Every view and every API call checks exactly one permission key
from this list. Adding a feature means adding its permission here first. Permissions are grouped by
area for the UI, carry a human label, and are flagged high_risk when they need recent re-authentication.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Permission:
    key: str              # "area.action"
    label: str            # human description
    area: str             # grouping for the UI
    high_risk: bool = False   # requires re-auth within REAUTH_WINDOW
    scopable: bool = True     # can be granted narrowed to a path/course/cohort/org/vendor

    @property
    def action(self) -> str:
        return self.key.split(".", 1)[1]


# Areas, in menu order.
AREAS = [
    ("people", "People & access"),
    ("learners", "Learners"),
    ("documents", "Learner documents"),
    ("academics", "Paths & courses"),
    ("tutors", "Tutors"),
    ("cohorts", "Cohorts"),
    ("events", "Events & sessions"),
    ("announcements", "Announcements & broadcast"),
    ("community", "Community"),
    ("moodle", "Moodle (LMS)"),
    ("identity", "Identity & policy"),
    ("health", "Health & status"),
    ("backups", "Backups & recovery"),
    ("incidents", "Incidents"),
    ("config", "Configuration"),
    ("finance", "Finance"),
    ("suppliers", "Suppliers & vendors"),
    ("partners", "Partners"),
    ("analytics", "Analytics"),
    ("audit", "Audit log"),
    ("console", "Console administration"),
]

_P = Permission
_CATALOGUE: list[Permission] = [
    # People & access
    _P("people.view", "View people and their access", "people", scopable=False),
    _P("people.invite", "Invite a new person to the Console", "people", high_risk=True, scopable=False),
    _P("people.edit", "Edit a person's profile", "people", scopable=False),
    _P("people.suspend", "Suspend or restore a person", "people", high_risk=True, scopable=False),
    _P("people.remove", "Remove a person's Console access", "people", high_risk=True, scopable=False),
    _P("people.grant", "Grant or remove permissions", "people", high_risk=True),
    _P("people.grant_owner", "Grant or remove Owner", "people", high_risk=True, scopable=False),
    _P("people.impersonate_reset", "Force a sign-out or passkey reset", "people", high_risk=True, scopable=False),

    # Learners
    _P("learners.view", "View learner records", "learners"),
    _P("learners.edit", "Edit learner records", "learners"),
    _P("learners.export", "Export learner data", "learners", high_risk=True),
    _P("learners.exempt", "Grant or remove a Foundations exemption", "learners"),
    _P("learners.delete", "Action a learner deletion request", "learners", high_risk=True),

    # Learner documents
    _P("documents.view", "Open a learner's uploaded documents", "documents", high_risk=True),
    _P("documents.verify", "Mark a document verified", "documents"),

    # Paths & courses
    _P("academics.view", "View paths and courses", "academics"),
    _P("academics.edit", "Edit paths and course metadata", "academics"),
    _P("academics.publish", "Publish or unpublish a path or course", "academics", high_risk=True),

    # Tutors
    _P("tutors.view", "View tutors and assignments", "tutors"),
    _P("tutors.manage", "Assign or remove tutors", "tutors"),

    # Cohorts
    _P("cohorts.view", "View cohorts", "cohorts"),
    _P("cohorts.manage", "Create cohorts and manage membership", "cohorts"),

    # Events & sessions
    _P("events.view", "View events and sessions", "events"),
    _P("events.manage", "Create and edit events", "events"),
    _P("events.broadcast", "Publish an event to learners", "events", high_risk=True),

    # Announcements & broadcast
    _P("announcements.view", "View announcements", "announcements"),
    _P("announcements.draft", "Draft announcements", "announcements"),
    _P("announcements.broadcast", "Send an announcement to learners, email and community", "announcements", high_risk=True),

    # Community
    _P("community.view", "View community spaces", "community"),
    _P("community.manage", "Manage community streams and members", "community"),

    # Moodle
    _P("moodle.view", "View Moodle configuration", "moodle"),
    _P("moodle.enrol", "Manage Moodle enrolments and roles", "moodle"),
    _P("moodle.config.edit", "Edit Moodle site settings", "moodle", high_risk=True),

    # Identity & policy
    _P("identity.view", "View identity groups and policies", "identity"),
    _P("identity.group.edit", "Edit identity group membership", "identity", high_risk=True),
    _P("identity.policy.edit", "Edit authentication policy", "identity", high_risk=True, scopable=False),

    # Health & status
    _P("health.view", "View system health and status", "health", scopable=False),
    _P("health.maintenance", "Set a maintenance window", "health", high_risk=True, scopable=False),

    # Backups & recovery
    _P("backups.view", "View backup and restore-drill status", "backups", scopable=False),
    _P("backups.run", "Trigger a backup or restore drill", "backups", high_risk=True, scopable=False),

    # Incidents
    _P("incidents.view", "View incidents", "incidents", scopable=False),
    _P("incidents.manage", "Open, update and close incidents", "incidents", scopable=False),

    # Configuration
    _P("config.view", "View configuration", "config"),
    _P("config.edit", "Edit configuration (with preview)", "config", high_risk=True),

    # Finance
    _P("finance.view", "View finance records", "finance", scopable=False),
    _P("finance.manage", "Manage finance records", "finance", high_risk=True, scopable=False),

    # Suppliers & vendors
    _P("suppliers.view", "View suppliers and contracts", "suppliers"),
    _P("suppliers.manage", "Manage suppliers and contracts", "suppliers"),

    # Partners
    _P("partners.view", "View partner organisations", "partners"),
    _P("partners.manage", "Manage partner organisations", "partners"),

    # Analytics
    _P("analytics.view", "View analytics dashboards", "analytics"),

    # Audit
    _P("audit.view", "Read the audit log", "audit", scopable=False),
    _P("audit.export", "Export a signed audit copy", "audit", high_risk=True, scopable=False),

    # Console administration
    _P("console.roles.edit", "Create and edit roles", "console", high_risk=True, scopable=False),
    _P("console.settings.edit", "Edit Console settings", "console", high_risk=True, scopable=False),
]

BY_KEY = {p.key: p for p in _CATALOGUE}
ALL_KEYS = [p.key for p in _CATALOGUE]


def get(key: str) -> Permission:
    return BY_KEY[key]


def exists(key: str) -> bool:
    return key in BY_KEY


def by_area():
    out = {area: [] for area, _ in AREAS}
    for p in _CATALOGUE:
        out.setdefault(p.area, []).append(p)
    return out


def area_label(area: str) -> str:
    return dict(AREAS).get(area, area)


# The default role catalogue (ADR 0004). Each maps to a set of permission keys.
# Owners are handled specially (every permission) and are not in this table.
ROLE_TEMPLATES = {
    "Administrator": [k for k in ALL_KEYS if not k.startswith("people.grant_owner")],
    "Academic lead": ["learners.view", "academics.view", "academics.edit", "academics.publish",
                      "tutors.view", "tutors.manage", "cohorts.view", "cohorts.manage",
                      "events.view", "events.manage", "moodle.view", "moodle.enrol", "analytics.view"],
    "Tutor": ["learners.view", "learners.edit", "academics.view", "tutors.view", "cohorts.view",
              "events.view", "community.view"],
    "Volunteer guide": ["academics.view", "cohorts.view", "events.view", "community.view"],
    "Content author": ["academics.view", "academics.edit"],
    "Reviewer": ["academics.view"],
    "Safeguarding lead": ["learners.view", "documents.view", "incidents.view", "incidents.manage", "audit.view"],
    "Finance": ["finance.view", "finance.manage", "suppliers.view", "analytics.view"],
    "Community and events": ["events.view", "events.manage", "events.broadcast", "announcements.view",
                             "announcements.draft", "announcements.broadcast", "community.view", "community.manage"],
    "Communications": ["announcements.view", "announcements.draft", "announcements.broadcast", "analytics.view"],
    "Support desk": ["learners.view", "academics.view", "events.view", "community.view"],
    "Partner": ["partners.view", "analytics.view"],
    "Vendor": ["suppliers.view"],
    "Auditor": ["audit.view", "audit.export", "people.view", "learners.view", "health.view",
                "backups.view", "incidents.view", "config.view"],
}
