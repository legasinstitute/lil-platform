"""Learner records. Identity (sign-in, password, Google) lives in the LIL account; this holds what a school keeps."""
import secrets
from datetime import date

from django.conf import settings
from django.db import models
from django.utils import timezone

EDUCATION_LEVELS = [
    ("primary", "Primary school"),
    ("jss", "Junior secondary (JSS / BECE)"),
    ("sss", "Senior secondary (SSS / WASSCE)"),
    ("vocational", "Technical or vocational certificate"),
    ("diploma", "Diploma / HND"),
    ("bachelor", "Bachelor's degree"),
    ("postgrad", "Master's or doctorate"),
    ("other", "Other"),
]
GOALS = [
    ("first_job", "Get my first job in tech"),
    ("switch", "Switch into a tech career"),
    ("grow", "Grow in my current job"),
    ("business", "Use tech in my own business"),
    ("study", "Prepare for further study"),
    ("curious", "Learn for myself"),
]
EMPLOYMENT = [
    ("student", "Student"),
    ("employed", "Employed"),
    ("self", "Self-employed"),
    ("seeking", "Looking for work"),
    ("other", "Other"),
]
DOC_KINDS = [
    ("wassce", "WASSCE / secondary school results"),
    ("certificate", "Certificate"),
    ("diploma", "Diploma"),
    ("degree", "Degree"),
    ("transcript", "Transcript"),
    ("other", "Other"),
]


def new_certificate_code():
    """Readable, unguessable public code: LIL-XXXX-XXXX-XXXX (Crockford base32, no ambiguous chars)."""
    import secrets
    alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford: no I L O U
    raw = "".join(secrets.choice(alphabet) for _ in range(12))
    return "LIL-" + "-".join(raw[i:i + 4] for i in range(0, 12, 4))


def new_student_number():
    year = timezone.now().year
    return f"LIL-{year}-{secrets.randbelow(10**6):06d}"


class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student")
    sub = models.CharField(max_length=255, unique=True, help_text="LIL account subject identifier")
    student_number = models.CharField(max_length=20, unique=True, default=new_student_number)
    first_name = models.CharField(max_length=80, blank=True)
    middle_name = models.CharField(max_length=80, blank=True)
    last_name = models.CharField(max_length=80, blank=True)
    preferred_name = models.CharField(max_length=80, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=40, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=80, blank=True)
    city = models.CharField(max_length=80, blank=True)
    education_level = models.CharField(max_length=20, choices=EDUCATION_LEVELS, blank=True)
    institution = models.CharField(max_length=160, blank=True)
    employment = models.CharField(max_length=20, choices=EMPLOYMENT, blank=True)
    goal = models.CharField(max_length=20, choices=GOALS, blank=True)
    interests = models.CharField(max_length=300, blank=True)
    hours_per_week = models.PositiveSmallIntegerField(null=True, blank=True)
    device = models.CharField(max_length=40, blank=True)
    heard_from = models.CharField(max_length=80, blank=True)
    accepted_terms_at = models.DateTimeField(null=True, blank=True)
    accepted_privacy_at = models.DateTimeField(null=True, blank=True)
    news_opt_in = models.BooleanField(default=False)
    foundations_exempt = models.BooleanField(default=False, help_text="Prior learning verified by staff: may skip the Foundations path")
    foundations_exempt_by = models.CharField(max_length=150, blank=True)
    onboarded_at = models.DateTimeField(null=True, blank=True)
    deletion_requested_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student_number} {self.full_name}"

    @property
    def full_name(self):
        return " ".join(p for p in (self.first_name, self.middle_name, self.last_name) if p)

    @property
    def display_name(self):
        return self.preferred_name or self.first_name or self.user.email

    @property
    def onboarded(self):
        return self.onboarded_at is not None

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        t = date.today()
        b = self.date_of_birth
        return t.year - b.year - ((t.month, t.day) < (b.month, b.day))


class Enrolment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrolments")
    course_id = models.CharField(max_length=60)
    started_at = models.DateTimeField(auto_now_add=True)
    last_opened_at = models.DateTimeField(auto_now=True)
    setup_confirmed_at = models.DateTimeField(null=True, blank=True)
    percent = models.PositiveSmallIntegerField(default=0, help_text="Activities completed, reported by Moodle")
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = [("student", "course_id")]
        ordering = ["-last_opened_at"]


class Document(models.Model):
    """An optional proof of prior learning. The file is encrypted at rest; only the learner and admins can open it."""

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="documents")
    kind = models.CharField(max_length=20, choices=DOC_KINDS)
    title = models.CharField(max_length=120)
    issuer = models.CharField(max_length=160, blank=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    original_name = models.CharField(max_length=200)
    content_type = models.CharField(max_length=40)
    size = models.PositiveIntegerField()
    sha256 = models.CharField(max_length=64)
    stored_name = models.CharField(max_length=80, unique=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    verified = models.BooleanField(default=False)
    verified_by = models.CharField(max_length=150, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.get_kind_display()}: {self.title}"


class AuditEvent(models.Model):
    """Who did what with learner data. Admin views of documents are always recorded."""

    at = models.DateTimeField(auto_now_add=True)
    actor = models.CharField(max_length=150)
    action = models.CharField(max_length=40)
    student = models.ForeignKey(Student, null=True, blank=True, on_delete=models.SET_NULL)
    detail = models.CharField(max_length=300, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ["-at"]


class PathEnrolment(models.Model):
    """A learner has chosen a career path. Everyone is in the Foundations path without a row."""

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="path_enrolments")
    path_id = models.CharField(max_length=60)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("student", "path_id")]
        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.student.student_number} in {self.path_id}"


class Certificate(models.Model):
    """A verifiable credential a learner earned. Issued automatically when a course or path completes.
    The code is the public handle (printed on the PDF, encoded in the QR, and the Open Badge assertion id)."""

    KINDS = [("participation", "Certificate of Participation"), ("completion", "Certificate of Completion")]
    SUBJECTS = [("course", "course"), ("path", "path")]

    student = models.ForeignKey(Student, on_delete=models.SET_NULL, null=True, blank=True, related_name="certificates",
                                help_text="Empty after the learner's account was deleted: the certificate stays verifiable")
    recipient_identity = models.JSONField(null=True, blank=True, help_text="Badge identity (hashed), kept when the account is deleted")
    kind = models.CharField(max_length=20, choices=KINDS)
    subject_type = models.CharField(max_length=10, choices=SUBJECTS)
    subject_id = models.CharField(max_length=60)
    subject_title = models.CharField(max_length=200)          # snapshot, so the cert text never changes under it
    recipient_name = models.CharField(max_length=200)         # legal name at time of issue
    code = models.CharField(max_length=24, unique=True, default=new_certificate_code)
    issued_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_reason = models.CharField(max_length=200, blank=True)
    revoked_by = models.CharField(max_length=150, blank=True)

    class Meta:
        unique_together = [("student", "kind", "subject_type", "subject_id")]
        ordering = ["-issued_at"]

    def __str__(self):
        return f"{self.code} {self.get_kind_display()} — {self.subject_title}"

    @property
    def valid(self):
        return self.revoked_at is None

    @property
    def verb(self):
        return "participated in" if self.kind == "participation" else "successfully completed"


class Event(models.Model):
    """A scheduled live session (a class, clinic, Q&A, or guest talk). Learners join by link at the
    time; a recording link is added afterwards so people who missed it can catch up.

    Scope decides who sees it: 'all' everyone; 'path' the learners on that path; 'course' the learners
    enrolled in that course; 'cohort' the members of that cohort."""

    SCOPES = [("all", "All learners"), ("path", "A path"), ("course", "A course"), ("cohort", "A cohort")]
    KINDS = [("class", "Class"), ("clinic", "Help clinic"), ("qa", "Q&A"), ("talk", "Guest talk"), ("other", "Session")]

    title = models.CharField(max_length=160)
    kind = models.CharField(max_length=10, choices=KINDS, default="class")
    summary = models.CharField(max_length=300, blank=True)
    scope = models.CharField(max_length=10, choices=SCOPES, default="all")
    scope_id = models.CharField(max_length=60, blank=True, help_text="Path id, course id or cohort id when scoped")
    starts_at = models.DateTimeField()
    duration_minutes = models.PositiveSmallIntegerField(default=60)
    host_name = models.CharField(max_length=160, blank=True)
    join_url = models.URLField(blank=True, help_text="Meeting link (e.g. a Jitsi room). Learners join here at the time.")
    recording_url = models.URLField(blank=True, help_text="Added after the session (e.g. an unlisted video).")
    cancelled_at = models.DateTimeField(null=True, blank=True)
    created_by = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["starts_at"]
        indexes = [models.Index(fields=["starts_at"])]

    def __str__(self):
        return f"{self.title} @ {self.starts_at:%Y-%m-%d %H:%M}"

    @property
    def ends_at(self):
        from datetime import timedelta
        return self.starts_at + timedelta(minutes=self.duration_minutes or 0)

    @property
    def cancelled(self):
        return self.cancelled_at is not None

    @property
    def is_past(self):
        return self.ends_at < timezone.now()

    @property
    def is_live(self):
        return self.starts_at <= timezone.now() <= self.ends_at and not self.cancelled

    @property
    def scope_label(self):
        return "Everyone" if self.scope == "all" else dict(self.SCOPES).get(self.scope, self.scope)


class Tutor(models.Model):
    """A staff member who helps learners on specific courses or paths. Shown on the course page so a
    learner knows who to turn to, and in the tutor directory."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tutor_profile")
    name = models.CharField(max_length=160)
    headline = models.CharField(max_length=200, blank=True, help_text="e.g. 'Security engineer, Orange SL'")
    bio = models.TextField(blank=True)
    contact = models.CharField(max_length=300, blank=True,
                               help_text="How learners reach them — a session link, the help channel, etc.")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def initials(self):
        parts = [p for p in self.name.split() if p]
        return (parts[0][0] + parts[-1][0]).upper() if len(parts) >= 2 else (parts[0][:2].upper() if parts else "?")


class TutorAssignment(models.Model):
    """Which course or path a tutor covers. A tutor can cover several; a course can have several tutors."""

    SCOPES = [("course", "course"), ("path", "path")]

    GUIDE_KINDS = [("", "None"), ("live", "Live (Jitsi)"), ("recorded", "Recorded (video)")]

    tutor = models.ForeignKey(Tutor, on_delete=models.CASCADE, related_name="assignments")
    scope = models.CharField(max_length=10, choices=SCOPES)
    scope_id = models.CharField(max_length=60)
    guide_kind = models.CharField(max_length=10, choices=GUIDE_KINDS, blank=True, default="",
                                  help_text="The tutor/volunteer guide for this course or path: live or recorded.")
    guide_url = models.URLField(blank=True, help_text="Jitsi room (live) or video link (recorded).")

    class Meta:
        unique_together = [("tutor", "scope", "scope_id")]
        ordering = ["scope", "scope_id"]

    def __str__(self):
        return f"{self.tutor.name} — {self.scope}:{self.scope_id}"


class Cohort(models.Model):
    """A group of learners moving through the programme together, usually starting on the same date.
    Belonging to a cohort gives learners cohort-mates and cohort-only live sessions."""

    name = models.CharField(max_length=160, help_text="e.g. 'Freetown — January 2026'")
    path_id = models.CharField(max_length=60, blank=True, help_text="The path this cohort follows, if any")
    summary = models.CharField(max_length=300, blank=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-starts_on", "name"]

    def __str__(self):
        return self.name

    @property
    def member_count(self):
        return self.memberships.count()


class CohortMembership(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="cohort_memberships")
    cohort = models.ForeignKey(Cohort, on_delete=models.CASCADE, related_name="memberships")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [("student", "cohort")]
        ordering = ["joined_at"]

    def __str__(self):
        return f"{self.student.student_number} in {self.cohort.name}"


class HelpThread(models.Model):
    """A learner's question to the tutors. Private between the learner and staff — not a public forum,
    so there is nothing to moderate and no learner-to-learner contact."""

    STATUS = [("open", "Open"), ("answered", "Answered"), ("closed", "Closed")]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="help_threads")
    course_id = models.CharField(max_length=60, blank=True, help_text="The course this is about, if any")
    subject = models.CharField(max_length=160)
    status = models.CharField(max_length=10, choices=STATUS, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["status", "updated_at"])]

    def __str__(self):
        return f"[{self.status}] {self.subject}"

    @property
    def open(self):
        return self.status != "closed"


class HelpReply(models.Model):
    thread = models.ForeignKey(HelpThread, on_delete=models.CASCADE, related_name="replies")
    author_email = models.CharField(max_length=254)
    author_name = models.CharField(max_length=160, blank=True)
    from_staff = models.BooleanField(default=False)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"reply by {self.author_email} on {self.thread_id}"


class Announcement(models.Model):
    """A message from the institution to learners. Drafted in the Console, then broadcast by email
    (and shown on the learner dashboard). Scope decides who receives it, like Event."""

    SCOPES = [("all", "All learners"), ("path", "A path"), ("course", "A course"), ("cohort", "A cohort")]
    STATUS = [("draft", "Draft"), ("sent", "Sent")]

    title = models.CharField(max_length=160)
    body = models.TextField()
    scope = models.CharField(max_length=10, choices=SCOPES, default="all")
    scope_id = models.CharField(max_length=60, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="draft")
    created_by = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    recipients = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class AccountRemoval(models.Model):
    """A sign-in account that still has to be deleted after the learner's record was removed. The address is cleared when done."""

    email = models.CharField(max_length=254, blank=True)
    at = models.DateTimeField(auto_now_add=True)
    done_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["at"]

    def __str__(self):
        return f"{'done' if self.done_at else 'waiting'} {self.at:%Y-%m-%d}"


class OutboxEmail(models.Model):
    """One email that waits to be sent. Broadcasts write rows here in one step; `send_outbox` sends them each
    minute within the daily limit of the mail plan. `key` is unique, so nobody gets the same message twice."""

    key = models.CharField(max_length=320, unique=True)
    to = models.EmailField()
    subject = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    error = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["pk"]
        indexes = [models.Index(fields=["sent_at", "attempts"])]

    def __str__(self):
        return f"{self.subject} to {self.to}"


class TaskSubmission(models.Model):
    """One attempt at an evidence task, handed in on Moodle. Moodle reports it (/internal/work); a tutor marks it in
    the Console, and the mark goes back to Moodle. The files stay in Moodle."""

    STATUS = [("submitted", "Submitted"), ("passed", "Passed"), ("revise", "Needs revision")]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="submissions")
    course_id = models.CharField(max_length=60)
    module_id = models.CharField(max_length=160, help_text="The Moodle idnumber of the task")
    title = models.CharField(max_length=255, blank=True)
    moodle_id = models.PositiveBigIntegerField(unique=True, null=True, blank=True, help_text="Moodle's number for this attempt")
    attempt = models.PositiveSmallIntegerField(default=1)
    notes = models.TextField(blank=True, help_text="The learner's write-up, as plain text")
    files = models.JSONField(default=list, blank=True, help_text="Name, size and Moodle number of each file")
    status = models.CharField(max_length=10, choices=STATUS, default="submitted")
    grade_notes = models.TextField(blank=True)
    graded_by = models.CharField(max_length=254, blank=True)
    submitted_at = models.DateTimeField(default=timezone.now)
    graded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]
        indexes = [models.Index(fields=["status"]), models.Index(fields=["course_id", "module_id"])]

    def __str__(self):
        return f"{self.student.student_number} {self.course_id}/{self.module_id} [{self.status}]"
