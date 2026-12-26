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
    ("cohort", "Cohort"),
    ("partner", "Partner organisation"),
    ("vendor", "Vendor contract"),
]


class Person(models.Model):
    """Anyone with Console access — staff, tutors, volunteers, mentors, authors, reviewers, partners,
    vendors, auditors. Not a learner (a learner who becomes a tutor has two linked records)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name="person", null=True, blank=True)
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=160)
    title = models.CharField(max_length=160, blank=True)
    organisation = models.CharField(max_length=160, blank=True, help_text="For partners and vendors")
    is_owner = models.BooleanField(default=False)
    suspended_at = models.DateTimeField(null=True, blank=True)
    learner_student_number = models.CharField(max_length=20, blank=True,
                                              help_text="Link to a learner record, if this person is also a learner")
    invited_by = models.CharField(max_length=254, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} <{self.email}>"

    @property
    def active(self):
        return self.suspended_at is None

    @property
    def initials(self):
        parts = [p for p in self.name.split() if p]
        return (parts[0][0] + parts[-1][0]).upper() if len(parts) >= 2 else (parts[0][:2].upper() if parts else "?")


class Role(models.Model):
    """A named bundle of permissions. Giving a role copies its grants, which can then be trimmed."""

    name = models.CharField(max_length=80, unique=True)
    description = models.CharField(max_length=300, blank=True)
    builtin = models.BooleanField(default=False, help_text="Seeded from the ADR catalogue")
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
    target_system = models.CharField(max_length=30, help_text="authentik, moodle, portal, zulip, gatus, console")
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
    """Simple key/value Console settings (feature flags, embedded-analytics URL, etc.)."""

    key = models.CharField(max_length=80, unique=True)
    value = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.CharField(max_length=254, blank=True)

    def __str__(self):
        return self.key
