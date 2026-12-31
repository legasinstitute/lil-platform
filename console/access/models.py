"""Console data model: people, roles, grants, the audit chain, and change records.

Design (ADR 0004): absolute control for Owners, exact permissions for everyone else, every change
reflected on its target system immediately, and an append-only hash-chained audit log.
"""
from __future__ import annotations

import hashlib
import json

from django.conf import settings
from django.db import models
from django.utils import timezone

from . import catalogue

SCOPE_TYPES = [
    ("", "Everything (no scope)"),
    ("path", "Path"),
    ("course", "Course"),
]
PERSON_KINDS = [(k, label) for k, label, _ in catalogue.KINDS]


class Organisation(models.Model):
    """A partner or a vendor. Its people see only its own area. A partner's figures come from its cohorts."""

    KINDS = [("partner", "Partner"), ("vendor", "Vendor")]

    kind = models.CharField(max_length=10, choices=KINDS)
    name = models.CharField(max_length=160)
    contact_name = models.CharField(max_length=160, blank=True)
    contact_email = models.EmailField(blank=True)
    notes = models.TextField(blank=True, help_text="Only staff see this")
    cohort_ids = models.JSONField(default=list, blank=True, help_text="Partners: the cohorts whose totals they see")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        unique_together = [("kind", "name")]

    def __str__(self):
        return self.name


class Person(models.Model):
    """Anyone with Console access — staff, tutors, volunteers, mentors, authors, reviewers, partners,
    vendors, auditors. Not a learner (a learner who becomes a tutor has two linked records)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name="person", null=True, blank=True)
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=160)
    title = models.CharField(max_length=160, blank=True)
    kind = models.CharField(max_length=10, choices=PERSON_KINDS, default="staff")
    org = models.ForeignKey(Organisation, on_delete=models.PROTECT, null=True, blank=True, related_name="people")
    is_owner = models.BooleanField(default=False)
    ends_at = models.DateTimeField(null=True, blank=True, help_text="Access stops by itself after this moment")
    # Kept by access.sync: whether Cloudflare lets them in, and whether their invitation went out.
    door_open = models.BooleanField(default=False)
    invite_note = models.CharField(max_length=500, blank=True)
    invite_wanted = models.BooleanField(default=False)
    invite_sent_at = models.DateTimeField(null=True, blank=True)
    covers_synced = models.JSONField(default=list, blank=True, help_text="Tutor assignments that sync made")
    mfa_fails = models.PositiveSmallIntegerField(default=0)
    mfa_locked_until = models.DateTimeField(null=True, blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    invited_by = models.CharField(max_length=254, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} <{self.email}>"

    @property
    def ended(self):
        return self.ends_at is not None and self.ends_at <= timezone.now()

    @property
    def active(self):
        return self.suspended_at is None and not self.ended

    @property
    def state(self):
        return "suspended" if self.suspended_at else "ended" if self.ended else "active"

    @property
    def initials(self):
        parts = [p for p in self.name.split() if p]
        return (parts[0][0] + parts[-1][0]).upper() if len(parts) >= 2 else (parts[0][:2].upper() if parts else "?")


class Role(models.Model):
    """A named bundle of permissions. Giving a role copies its grants, which can then be trimmed."""

    name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=300, blank=True)
    builtin = models.BooleanField(default=False, help_text="Came with the Console")
    edited = models.BooleanField(default=False, help_text="Changed here, so an update of the Console leaves it alone")
    permissions = models.JSONField(default=list, help_text="List of permission keys")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Grant(models.Model):
    """One permission given to one Person, optionally scoped and optionally expiring."""

    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="grants")
    permission = models.CharField(max_length=60)
    scope_type = models.CharField(max_length=10, choices=SCOPE_TYPES, blank=True, default="")
    scope_id = models.CharField(max_length=80, blank=True)
    from_role = models.CharField(max_length=80, blank=True, help_text="The role this grant came from, if any")
    granted_by = models.CharField(max_length=254, blank=True)
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("person", "permission", "scope_type", "scope_id")]
        ordering = ["permission"]
        indexes = [models.Index(fields=["person", "permission"])]

    def __str__(self):
        s = self.permission
        if self.scope_type:
            s += f" @ {self.scope_type}:{self.scope_id}"
        return s

    @property
    def active(self):
        return self.expires_at is None or self.expires_at > timezone.now()

    @property
    def scope_label(self):
        if not self.scope_type:
            return "Everything"
        return f"{dict(SCOPE_TYPES).get(self.scope_type, self.scope_type)}: {self.scope_id}"


class AuditEntry(models.Model):
    """Append-only, hash-chained record of every view of personal data and every change.

    Each entry's hash includes the previous entry's hash, so any tampering with an earlier entry
    breaks every hash after it. Entries are never edited or deleted.
    """

    seq = models.BigAutoField(primary_key=True)
    at = models.DateTimeField(default=timezone.now)
    actor_email = models.CharField(max_length=254)
    action = models.CharField(max_length=60)          # e.g. "people.invite", "learners.view"
    target = models.CharField(max_length=200, blank=True)
    detail = models.JSONField(default=dict, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    prev_hash = models.CharField(max_length=64, blank=True)
    entry_hash = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering = ["-seq"]

    def compute_hash(self) -> str:
        payload = json.dumps({
            "at": self.at.isoformat(), "actor": self.actor_email, "action": self.action,
            "target": self.target, "detail": self.detail, "ip": self.ip or "", "prev": self.prev_hash,
        }, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode()).hexdigest()

    def __str__(self):
        return f"{self.seq} {self.action} by {self.actor_email}"


class ChangeRecord(models.Model):
    """A change the Console made (or scheduled) on a target system, with before/after and result.

    Nothing is reported as done unless the target system confirmed it (status == applied)."""

    STATUS = [("applied", "Applied"), ("failed", "Failed"), ("scheduled", "Scheduled"), ("pending", "Pending"), ("discarded", "Dropped")]

    at = models.DateTimeField(auto_now_add=True)
    actor_email = models.CharField(max_length=254)
    area = models.CharField(max_length=30)
    action = models.CharField(max_length=60)
    target_system = models.CharField(max_length=30, help_text="portal")
    target = models.CharField(max_length=200, blank=True)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="pending")
    attempts = models.PositiveSmallIntegerField(default=0)
    error = models.CharField(max_length=500, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    applied_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-at"]
        indexes = [models.Index(fields=["status", "at"])]

    def __str__(self):
        return f"{self.area}.{self.action} -> {self.target_system} [{self.status}]"

    @property
    def unresolved(self):
        return self.status in ("failed", "pending")


class ConsoleSetting(models.Model):
    """One saved value for a setting that access.options defines."""

    key = models.CharField(max_length=80, unique=True)
    value = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.CharField(max_length=254, blank=True)

    def __str__(self):
        return self.key


class Authenticator(models.Model):
    """A second factor: a passkey, or an authenticator app. The app secret is stored encrypted."""

    KINDS = [("passkey", "Passkey"), ("app", "Authenticator app")]

    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="authenticators")
    kind = models.CharField(max_length=10, choices=KINDS)
    label = models.CharField(max_length=80)
    credential_id = models.CharField(max_length=1400, blank=True, db_index=False)
    public_key = models.TextField(blank=True)
    secret = models.TextField(blank=True)
    counter = models.BigIntegerField(default=0, help_text="Passkey: sign count. App: the last time step used")
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.get_kind_display()} {self.label}"


class RecoveryCode(models.Model):
    person = models.ForeignKey(Person, on_delete=models.CASCADE, related_name="recovery_codes")
    digest = models.CharField(max_length=64)
    used_at = models.DateTimeField(null=True, blank=True)


class Mail(models.Model):
    """Emails the Console sends. Written first and sent by access.sync, so a mail server that is away loses nothing."""

    to = models.EmailField()
    subject = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    next_try_at = models.DateTimeField(default=timezone.now)
    attempts = models.PositiveSmallIntegerField(default=0)
    sent_at = models.DateTimeField(null=True, blank=True)
    error = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.subject} to {self.to}"


class SyncState(models.Model):
    """The last result for one system. Written by access.sync, shown on the Sync page."""

    system = models.CharField(max_length=30, unique=True)
    ok = models.BooleanField(default=False)
    detail = models.CharField(max_length=500, blank=True)
    at = models.DateTimeField(default=timezone.now)
    changed_at = models.DateTimeField(null=True, blank=True, help_text="When sync last had to correct something")

    class Meta:
        ordering = ["system"]

    def __str__(self):
        return f"{self.system}: {'ok' if self.ok else 'not ok'}"


class Contract(models.Model):
    org = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="contracts")
    title = models.CharField(max_length=200)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default="USD")
    terms = models.TextField(blank=True, help_text="The vendor sees this")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-starts_on", "title"]

    def __str__(self):
        return self.title

    @property
    def state(self):
        today = timezone.localdate()
        if self.starts_on and self.starts_on > today:
            return "not started"
        return "ended" if self.ends_on and self.ends_on < today else "running"

    @property
    def ending_soon(self):
        return bool(self.state == "running" and self.ends_on and (self.ends_on - timezone.localdate()).days <= 30)


class OrgTask(models.Model):
    """Something asked of a vendor or partner. They move it to done; staff accept it or send it back."""

    STATES = [("open", "To do"), ("doing", "In progress"), ("done", "Done, waiting for LIL"), ("accepted", "Accepted")]

    org = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=200)
    detail = models.TextField(blank=True)
    due_on = models.DateField(null=True, blank=True)
    state = models.CharField(max_length=10, choices=STATES, default="open")
    note = models.TextField(blank=True, help_text="The latest word from either side")
    updated_by = models.CharField(max_length=254, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["due_on", "pk"]

    def __str__(self):
        return self.title

    @property
    def late(self):
        return bool(self.due_on and self.due_on < timezone.localdate() and self.state in ("open", "doing"))


class OrgFile(models.Model):
    """A file shared between LIL and one organisation. Kept in the database, so it is in the Console's backup."""

    org = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="files")
    name = models.CharField(max_length=200)
    size = models.PositiveIntegerField()
    data = models.BinaryField()
    by = models.CharField(max_length=254)
    from_org = models.BooleanField(default=False)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-at"]

    def __str__(self):
        return self.name


class Incident(models.Model):
    LEVELS = [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")]
    STATES = [("open", "Open"), ("watching", "Fixed, being watched"), ("closed", "Closed")]

    title = models.CharField(max_length=200)
    level = models.CharField(max_length=10, choices=LEVELS, default="medium")
    state = models.CharField(max_length=10, choices=STATES, default="open")
    opened_by = models.CharField(max_length=254)
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-opened_at"]

    def __str__(self):
        return self.title


class IncidentUpdate(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="updates")
    at = models.DateTimeField(auto_now_add=True)
    by = models.CharField(max_length=254)
    text = models.TextField()
    state = models.CharField(max_length=10, blank=True)

    class Meta:
        ordering = ["at"]


class FinanceEntry(models.Model):
    """Money in or out. An entry is never deleted: a wrong one is cancelled and stays visible."""

    FLOWS = [("out", "Money out"), ("in", "Money in")]

    on = models.DateField()
    flow = models.CharField(max_length=3, choices=FLOWS)
    category = models.CharField(max_length=80)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    org = models.ForeignKey(Organisation, on_delete=models.SET_NULL, null=True, blank=True, related_name="entries")
    note = models.CharField(max_length=300, blank=True)
    by = models.CharField(max_length=254)
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.CharField(max_length=254, blank=True)

    class Meta:
        ordering = ["-on", "-pk"]

    def __str__(self):
        return f"{self.on} {self.flow} {self.amount} {self.currency}"
