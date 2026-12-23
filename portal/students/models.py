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

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="certificates")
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
