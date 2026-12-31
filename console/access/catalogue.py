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
    scopable: bool = True     # can be limited to some courses or paths

    @property
    def action(self) -> str:
        return self.key.split(".", 1)[1]


# Areas, in menu order.
AREAS = [
    ("people", "People & access"),
    ("learners", "Learners"),
    ("documents", "Learners' documents"),
    ("help", "Learners' questions"),
    ("academics", "Paths & courses"),
    ("tutors", "Tutors"),
    ("cohorts", "Cohorts"),
    ("events", "Events & sessions"),
    ("announcements", "Announcements"),
    ("partners", "Partners"),
    ("suppliers", "Vendors"),
    ("workspace", "Own organisation's area (for vendors and partners)"),
    ("finance", "Finance"),
    ("incidents", "Incidents"),
    ("health", "Service health"),
    ("backups", "Backups"),
    ("analytics", "Analytics"),
    ("audit", "Audit log"),
    ("console", "The Console itself"),
]

# Every key here is enforced by a working page or action. `test_every_permission_is_real` fails for one that is not.
# `scopable` is only True where the page really limits what is shown and done to the given courses or paths.
_P = Permission
_CATALOGUE: list[Permission] = [
    _P("people.view", "See who may use the Console", "people", scopable=False),
    _P("people.invite", "Add a person", "people", high_risk=True, scopable=False),
    _P("people.edit", "Change a person's details and last day", "people", high_risk=True, scopable=False),
    _P("people.grant", "Give and take permissions (only the ones they hold themselves)", "people", high_risk=True, scopable=False),
    _P("people.suspend", "Suspend or restore a person", "people", high_risk=True, scopable=False),
    _P("people.remove", "Remove a person for good", "people", high_risk=True, scopable=False),
    _P("people.reset_mfa", "Reset a person's passkeys, so they set them up again", "people", high_risk=True, scopable=False),
    _P("people.grant_owner", "Make or remove an Owner (Owners only)", "people", high_risk=True, scopable=False),

    _P("learners.view", "See learners, their progress and handed-in work", "learners"),
    _P("learners.edit", "Mark learners' work", "learners"),
    _P("learners.courses", "Give a learner a course, or take it away", "learners"),
    _P("learners.exempt", "Let a learner skip Foundations", "learners", scopable=False),
    _P("learners.certificates", "Withdraw or restore a certificate", "learners", high_risk=True, scopable=False),
    _P("learners.export", "Download the learner list", "learners", high_risk=True),
    _P("learners.delete", "Carry out a learner's request to delete the account", "learners", high_risk=True, scopable=False),

    _P("documents.view", "Open the documents learners uploaded", "documents", high_risk=True),
    _P("documents.verify", "Mark a document as checked", "documents"),

    _P("help.view", "Read learners' questions", "help"),
    _P("help.answer", "Answer and close learners' questions", "help"),

    _P("academics.view", "See paths and courses", "academics", scopable=False),

    _P("tutors.view", "See tutors and what they cover", "tutors", scopable=False),
    _P("tutors.manage", "Edit tutors and what they cover", "tutors", scopable=False),

    _P("cohorts.view", "See cohorts", "cohorts", scopable=False),
    _P("cohorts.manage", "Create cohorts and choose their learners", "cohorts", scopable=False),

    _P("events.view", "See events and sessions", "events", scopable=False),
    _P("events.manage", "Create, edit and cancel events", "events"),
    _P("events.broadcast", "Email an event to its learners", "events", high_risk=True),

    _P("announcements.view", "See announcements", "announcements", scopable=False),
    _P("announcements.draft", "Write announcements", "announcements"),
    _P("announcements.broadcast", "Send an announcement to learners", "announcements", high_risk=True),

    _P("partners.view", "See partner organisations and their totals", "partners", scopable=False),
    _P("partners.manage", "Add and edit partner organisations", "partners", scopable=False),

    _P("suppliers.view", "See vendors, contracts, tasks and files", "suppliers", scopable=False),
    _P("suppliers.manage", "Add and edit vendors, contracts, tasks and files", "suppliers", scopable=False),

    _P("workspace.view", "See their own organisation's contracts, tasks, files or learner totals", "workspace", scopable=False),
    _P("workspace.update", "Update tasks and add files for their own organisation", "workspace", scopable=False),

    _P("finance.view", "See money in and out", "finance", scopable=False),
    _P("finance.manage", "Record and cancel money in and out", "finance", high_risk=True, scopable=False),

    _P("incidents.view", "See incidents", "incidents", scopable=False),
    _P("incidents.manage", "Open, update and close incidents", "incidents", scopable=False),

    _P("health.view", "See whether each service works", "health", scopable=False),
    _P("backups.view", "See whether backups and restore tests work", "backups", scopable=False),

    _P("analytics.view", "See analytics", "analytics"),

    _P("audit.view", "Read the audit log", "audit", scopable=False),
    _P("audit.export", "Download the audit log", "audit", high_risk=True, scopable=False),

    _P("console.roles.edit", "Create and edit roles", "console", high_risk=True, scopable=False),
    _P("console.settings.edit", "Change Console settings", "console", high_risk=True, scopable=False),
    _P("console.sync.view", "See whether all systems are in sync", "console", scopable=False),
]

# Keys that had another name, so that nobody loses a permission they were given.
RENAMED = {"moodle.enrol": "learners.courses", "people.impersonate_reset": "people.reset_mfa"}

BY_KEY = {p.key: p for p in _CATALOGUE}
ALL_KEYS = [p.key for p in _CATALOGUE]


def get(key: str) -> Permission:
    return BY_KEY[key]


def exists(key: str) -> bool:
    return key in BY_KEY


def by_area():
    """[(key, name, its permissions)] in menu order."""
    return [(area, name, [p for p in _CATALOGUE if p.area == area]) for area, name in AREAS]


def area_label(area: str) -> str:
    return dict(AREAS).get(area, area)


# The default role catalogue (ADR 0004). Each maps to a set of permission keys.
# Owners are handled specially (every permission) and are not in this table.
ROLE_TEMPLATES = {
    "Administrator": [k for k in ALL_KEYS if k != "people.grant_owner" and not k.startswith("workspace.")],
    "Academic lead": ["learners.view", "learners.edit", "learners.courses", "learners.exempt", "documents.view", "documents.verify",
                      "help.view", "help.answer", "academics.view", "tutors.view", "tutors.manage", "cohorts.view", "cohorts.manage",
                      "events.view", "events.manage", "analytics.view"],
    "Tutor": ["learners.view", "learners.edit", "help.view", "help.answer", "academics.view", "events.view"],
    "Volunteer guide": ["academics.view", "events.view", "help.view", "help.answer"],
    "Support desk": ["learners.view", "help.view", "help.answer", "academics.view", "events.view"],
    "Admissions": ["learners.view", "documents.view", "documents.verify", "learners.exempt", "cohorts.view", "cohorts.manage"],
    "Safeguarding lead": ["learners.view", "help.view", "documents.view", "incidents.view", "incidents.manage"],
    "Data protection": ["learners.view", "learners.export", "learners.delete", "audit.view"],
    "Community and events": ["events.view", "events.manage", "events.broadcast", "announcements.view", "announcements.draft", "announcements.broadcast"],
    "Communications": ["announcements.view", "announcements.draft", "announcements.broadcast", "analytics.view"],
    "Finance": ["finance.view", "finance.manage", "suppliers.view", "analytics.view"],
    "Operations": ["health.view", "backups.view", "incidents.view", "incidents.manage", "console.sync.view", "suppliers.view", "suppliers.manage"],
    "Partner": ["workspace.view"],
    "Vendor": ["workspace.view", "workspace.update"],
    "Auditor": ["audit.view", "audit.export", "people.view", "health.view", "backups.view", "incidents.view", "console.sync.view"],
}
# Built-in roles from earlier versions that no longer have anything to open.
RETIRED_ROLES = ["Content author", "Reviewer"]

ROLE_ABOUT = {
    "Administrator": "Everything except making Owners.",
    "Academic lead": "Runs teaching: learners, tutors, cohorts and events.",
    "Tutor": "Marks work and answers questions, for the courses you choose.",
    "Volunteer guide": "Answers learners' questions and joins events.",
    "Support desk": "Finds learners and answers their questions.",
    "Admissions": "Checks documents and places learners in cohorts.",
    "Safeguarding lead": "Handles concerns about learners.",
    "Data protection": "Carries out data requests from learners.",
    "Community and events": "Plans events and writes to learners.",
    "Communications": "Writes to learners and sees the figures.",
    "Finance": "Keeps the record of money in and out.",
    "Operations": "Watches services, backups, incidents and vendors.",
    "Partner": "Sees totals for its own learners. Never names.",
    "Vendor": "Sees its own contracts, tasks and files.",
    "Auditor": "Reads the records. Changes nothing.",
}

# The kind of person decides the suggested role and whether they belong to an organisation.
KINDS = [("staff", "Staff", ""), ("tutor", "Tutor", "Tutor"), ("volunteer", "Volunteer", "Volunteer guide"), ("vendor", "Vendor", "Vendor"),
         ("partner", "Partner", "Partner"), ("auditor", "Auditor", "Auditor")]
