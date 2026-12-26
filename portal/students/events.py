"""Which live sessions a learner should see, and the iCalendar feed.

An event is visible to a learner when its scope matches them: 'all' to everyone, 'path' to learners
on that path (plus Foundations, which everyone is on), 'course' to learners enrolled in that course,
'cohort' to that cohort's members.
"""
from __future__ import annotations

from django.core import signing
from datetime import timedelta, timezone as _dttz

from django.db.models import Q
from django.utils import timezone

from . import paths

_SALT = "lil.calendar.feed"


def visible_to(student):
    """A queryset of events this learner may see, soonest first (cancelled ones included so the page
    can show them struck through)."""
    from .models import Event

    return Event.objects.filter(_audience(student))


def _audience(student):
    """The filter for records whose scope reaches this learner (events and announcements)."""
    return (Q(scope="all")
            | Q(scope="path", scope_id__in=set(paths.joined_ids(student)) | {paths.FOUNDATIONS})
            | Q(scope="course", scope_id__in=list(student.enrolments.values_list("course_id", flat=True)))
            | Q(scope="cohort", scope_id__in=[str(x) for x in student.cohort_memberships.values_list("cohort_id", flat=True)]))


def news_for(student, days=45, limit=3):
    """The newest announcements for this learner, for the dashboard."""
    from .models import Announcement

    return list(Announcement.objects.filter(_audience(student), status="sent",
                                            sent_at__gte=timezone.now() - timedelta(days=days)).order_by("-sent_at")[:limit])


def split_upcoming_past(student):
    """(upcoming, past) for this learner. Upcoming includes anything not yet ended."""
    now = timezone.now()
    evs = list(visible_to(student))
    upcoming = [e for e in evs if e.ends_at >= now]
    past = [e for e in reversed(evs) if e.ends_at < now and e.recording_url]
    return upcoming, past


# --- iCalendar ---------------------------------------------------------------
def feed_token(student) -> str:
    """A stable, unguessable token for this student's calendar subscription URL (no expiry)."""
    return signing.Signer(salt=_SALT).sign(str(student.pk))


def student_from_token(token: str):
    from .models import Student

    try:
        pk = signing.Signer(salt=_SALT).unsign(token)
    except signing.BadSignature:
        return None
    return Student.objects.filter(pk=pk).first()


def _ics_escape(text: str) -> str:
    return (text or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    # RFC 5545: lines longer than 75 octets are folded with CRLF + space.
    out, s = [], line
    while len(s.encode("utf-8")) > 73:
        cut = 73
        while len(s[:cut].encode("utf-8")) > 73:
            cut -= 1
        out.append(s[:cut])
        s = " " + s[cut:]
    out.append(s)
    return "\r\n".join(out)


def ical_for(student, site_url: str) -> str:
    """A VCALENDAR of the learner's upcoming sessions (and recent ones), for calendar subscription."""
    fmt = "%Y%m%dT%H%M%SZ"
    now = timezone.now()
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Legas Institute of Learning//Portal//EN",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:LIL sessions"]
    for e in visible_to(student):
        if e.cancelled or e.ends_at < now:
            continue
        desc = e.summary
        if e.host_name:
            desc = (desc + "\n" if desc else "") + f"Host: {e.host_name}"
        if e.join_url:
            desc = (desc + "\n" if desc else "") + f"Join: {e.join_url}"
        block = [
            "BEGIN:VEVENT",
            f"UID:lil-event-{e.pk}@legasinstitute.com",
            f"DTSTAMP:{e.created_at.astimezone(_dttz.utc):{fmt}}",
            f"DTSTART:{e.starts_at.astimezone(_dttz.utc):{fmt}}",
            f"DTEND:{e.ends_at.astimezone(_dttz.utc):{fmt}}",
            f"SUMMARY:{_ics_escape(e.title)}",
        ]
        if desc:
            block.append(f"DESCRIPTION:{_ics_escape(desc)}")
        if e.join_url:
            block.append(f"URL:{e.join_url}")
            block.append(f"LOCATION:{_ics_escape(e.join_url)}")
        block.append("END:VEVENT")
        lines.extend(_fold(b) for b in block)
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
