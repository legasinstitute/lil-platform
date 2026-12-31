"""The figures on the dashboard and beside the menu. The open page asks for them again every 30 seconds (`/live/`).

Each figure belongs to one permission and is worked out from what that person may see. Nothing here is stored or made up:
a system that does not answer shows as not reachable.
"""
from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from . import monitor, perms, portal_client, web
from .models import FinanceEntry, Incident, OrgTask, Organisation, Person, SyncState


def _plural(n, one, many=None):
    return f"{n} {one if n == 1 else many or one + 's'}"


def money(entries) -> str:
    total = defaultdict(int)
    for e in entries:
        total[e.currency] += e.amount if e.flow == "in" else -e.amount
    return ", ".join(f"{c} {v:,.2f}" for c, v in sorted(total.items())) or "0"


def tiles(person) -> list[dict]:
    out, seen = [], {}

    def add(key, label, value, note="", url="", bad=False):
        out.append({"key": key, "label": label, "value": value, "note": note, "url": reverse(url) if url else "", "bad": bad})

    def learning(perm):
        """The learning system's figures for what this permission reaches, asked for once for each reach."""
        r = web.reach(person, perm)
        if r is None:
            return {}
        k = r.get("courses", "")
        if k not in seen:
            try:
                seen[k] = portal_client.overview(k)
            except portal_client.PortalUnavailable:
                seen[k] = None
        return seen[k]

    def from_learning(perm, key, label, url, value, note=lambda o: "", bad=lambda o: False):
        if perms.has_perm(person, perm):
            o = learning(perm)
            if o is None:
                add(key, label, "?", "The learning system does not answer right now", url, True)
            elif o:
                add(key, label, value(o), note(o), url, bad(o))

    def waited(o):
        if not o.get("oldest_work"):
            return "Nothing waits"
        days = (timezone.now() - parse_datetime(o["oldest_work"])).days
        return "The oldest came in today" if days < 1 else f"The oldest waits {_plural(days, 'day')}"

    from_learning("learners.edit", "to_mark", "Work to mark", "grading", lambda o: o["to_mark"], waited,
                  lambda o: bool(o.get("oldest_work")) and (timezone.now() - parse_datetime(o["oldest_work"])).days >= 5)
    from_learning("help.view", "help", "Questions to answer", "help", lambda o: o["help_open"])
    from_learning("documents.view", "documents", "Documents to check", "documents", lambda o: o["documents_waiting"])
    from_learning("learners.delete", "removals", "Deletion requests", "removals", lambda o: o["removals"], lambda o: "Due within 30 days" if o["removals"] else "")
    from_learning("learners.view", "learners", "Learners", "learners", lambda o: o["learners"], lambda o: f"{o['active_week']} active in the last 7 days")
    from_learning("analytics.view", "completions", "Courses finished", "analytics", lambda o: o["completions"],
                  lambda o: f"{_plural(o['enrolments'], 'enrolment')}, {_plural(o['certificates'], 'certificate')}")
    from_learning("cohorts.view", "cohorts", "Active cohorts", "cohorts", lambda o: o["cohorts"])
    from_learning("events.view", "events", "Events coming up", "events", lambda o: o["events_upcoming"])
    from_learning("tutors.view", "tutors", "Tutors", "tutors", lambda o: o["tutors"])
    from_learning("announcements.view", "emails", "Emails on the way to learners", "announcements", lambda o: o["emails_waiting"])

    if person.org_id and perms.has_perm(person, "workspace.view"):
        mine = person.org.tasks.filter(state__in=["open", "doing"])
        add("own_tasks", "Tasks for you", mine.count(), person.org.name, "workspace", mine.filter(due_on__lt=timezone.localdate()).exists())
    for kind, perm, url, name in (("vendor", "suppliers.view", "vendors", "Vendors"), ("partner", "partners.view", "partners", "Partners")):
        if perms.has_perm(person, perm):
            done = OrgTask.objects.filter(org__kind=kind, state="done").count()
            ending = sum(1 for o in Organisation.objects.filter(kind=kind, active=True) for c in o.contracts.all() if c.ending_soon)
            add(url, name, Organisation.objects.filter(kind=kind, active=True).count(),
                ". ".join(x for x in (f"{_plural(done, 'task')} to accept" if done else "", f"{_plural(ending, 'contract')} ending within 30 days" if ending else "") if x),
                url, bool(done or ending))
    if perms.has_perm(person, "finance.view"):
        first = timezone.localdate().replace(day=1)
        add("finance", "This month", money(FinanceEntry.objects.filter(on__gte=first, cancelled_at__isnull=True)), "Money in, less money out", "finance")
    if perms.has_perm(person, "incidents.view"):
        n = Incident.objects.exclude(state="closed").count()
        add("incidents", "Open incidents", n, "", "incidents", bool(Incident.objects.filter(state="open", level__in=["high", "critical"]).exists()))
    for perm, key, label, group in (("health.view", "health", "Services working", False), ("backups.view", "backups", "Backup checks passed", True)):
        if perms.has_perm(person, perm):
            rows = monitor.checks(backups=group)
            if rows is None:
                add(key, label, "?", "The status monitor does not answer right now", key, True)
            else:
                good = sum(1 for r in rows if r["ok"])
                add(key, label, f"{good} of {len(rows)}", ", ".join(r["name"] for r in rows if not r["ok"]), key, good < len(rows))
    if perms.has_perm(person, "people.view"):
        people = list(Person.objects.all())
        soon = sum(1 for p in people if p.active and p.ends_at and p.ends_at < timezone.now() + timedelta(days=14))
        add("people", "People with access", sum(1 for p in people if p.active), f"{soon} end within 14 days" if soon else "", "people")
    if perms.has_perm(person, "console.sync.view"):
        states = list(SyncState.objects.all())
        bad = [s for s in states if not s.ok]
        add("sync", "Systems in sync", f"{len(states) - len(bad)} of {len(states)}", "", "sync", bool(bad))
    return out


def signature(person) -> str:
    """Changes when what this person may do changes, so that their open page loads again with the right menu."""
    grants = sorted(f"{g.permission}|{g.scope_type}|{g.scope_id}" for g in perms.effective_grants(person))
    return hashlib.sha256(repr((person.is_owner, person.kind, person.org_id, grants)).encode()).hexdigest()[:16]
