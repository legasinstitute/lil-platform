from django.contrib import admin
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html

from .models import (AuditEvent, Certificate, Document, Enrolment, Event, PathEnrolment,
                     Student, Tutor, TutorAssignment, Cohort, CohortMembership,
                     HelpThread, HelpReply)


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    can_delete = False
    fields = ["kind", "title", "issuer", "year", "uploaded_at", "verified", "open"]
    readonly_fields = ["kind", "title", "issuer", "year", "uploaded_at", "open"]

    def open(self, obj):
        # Opening a learner's document is recorded in the audit log.
        return format_html('<a href="{}">Download</a>', reverse("document_file", args=[obj.pk])) if obj.pk else ""


class EnrolmentInline(admin.TabularInline):
    model = Enrolment
    extra = 0
    can_delete = False
    readonly_fields = ["course_id", "started_at", "last_opened_at", "setup_confirmed_at", "percent", "completed_at"]


class PathEnrolmentInline(admin.TabularInline):
    model = PathEnrolment
    extra = 0
    can_delete = False
    readonly_fields = ["path_id", "joined_at"]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["student_number", "first_name", "last_name", "email", "country", "education_level", "goal", "foundations_exempt", "onboarded_at", "deletion_requested_at"]
    list_filter = ["education_level", "goal", "country", "employment", "foundations_exempt"]
    actions = ["exempt_foundations", "remove_exemption"]

    @admin.action(description="Exempt from the Foundations path (prior learning verified)")
    def exempt_foundations(self, request, queryset):
        queryset.update(foundations_exempt=True, foundations_exempt_by=request.user.email)
        for s in queryset:
            AuditEvent.objects.create(actor=request.user.email, action="foundations_exempted", student=s)

    @admin.action(description="Remove Foundations exemption")
    def remove_exemption(self, request, queryset):
        queryset.update(foundations_exempt=False, foundations_exempt_by="")
    search_fields = ["student_number", "first_name", "last_name", "user__email"]
    readonly_fields = ["sub", "student_number", "user", "date_of_birth", "foundations_exempt", "foundations_exempt_by", "accepted_terms_at", "accepted_privacy_at", "onboarded_at", "deletion_requested_at", "created_at", "updated_at"]
    inlines = [PathEnrolmentInline, EnrolmentInline, DocumentInline]

    def email(self, obj):
        return obj.user.email

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["student", "kind", "title", "year", "uploaded_at", "verified"]
    list_filter = ["kind", "verified"]
    search_fields = ["student__student_number", "student__last_name", "title"]
    readonly_fields = ["student", "kind", "title", "issuer", "year", "original_name", "content_type", "size", "sha256", "stored_name", "uploaded_at", "verified_by", "verified_at", "open"]
    exclude = []
    actions = ["mark_verified"]

    def open(self, obj):
        return format_html('<a href="{}">Download (recorded in the audit log)</a>', reverse("document_file", args=[obj.pk]))

    @admin.action(description="Mark as verified")
    def mark_verified(self, request, queryset):
        queryset.update(verified=True, verified_by=request.user.email, verified_at=timezone.now())

    def has_add_permission(self, request):
        return False


@admin.register(AuditEvent)
class AuditAdmin(admin.ModelAdmin):
    list_display = ["at", "actor", "action", "student", "detail", "ip"]
    list_filter = ["action"]
    search_fields = ["actor", "student__student_number", "detail"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ["code", "student", "kind", "subject_type", "subject_title", "issued_at", "status"]
    list_filter = ["kind", "subject_type", "revoked_at"]
    search_fields = ["code", "student__student_number", "student__last_name", "subject_title", "recipient_name"]
    readonly_fields = ["student", "kind", "subject_type", "subject_id", "subject_title", "recipient_name",
                       "code", "issued_at", "revoked_at", "revoked_reason", "revoked_by", "open"]
    actions = ["revoke_selected", "unrevoke_selected"]

    @admin.display(description="status")
    def status(self, obj):
        return "valid" if obj.valid else f"revoked ({obj.revoked_reason})"

    def open(self, obj):
        if not obj.pk:
            return ""
        return format_html('<a href="/certificates/{}.pdf">PDF</a> &middot; <a href="/verify/{}/">Verify</a>',
                           obj.code, obj.code)

    @admin.action(description="Revoke selected certificates")
    def revoke_selected(self, request, queryset):
        n = 0
        for cert in queryset.filter(revoked_at__isnull=True):
            cert.revoked_at = timezone.now()
            cert.revoked_reason = "revoked by admin"
            cert.revoked_by = request.user.email
            cert.save(update_fields=["revoked_at", "revoked_reason", "revoked_by"])
            AuditEvent.objects.create(actor=request.user.email, action="certificate_revoked",
                                      student=cert.student, detail=f"{cert.kind}:{cert.code}")
            n += 1
        self.message_user(request, f"Revoked {n} certificate(s).")

    @admin.action(description="Un-revoke selected certificates")
    def unrevoke_selected(self, request, queryset):
        n = 0
        for cert in queryset.filter(revoked_at__isnull=False):
            cert.revoked_at = None
            cert.revoked_reason = ""
            cert.revoked_by = ""
            cert.save(update_fields=["revoked_at", "revoked_reason", "revoked_by"])
            AuditEvent.objects.create(actor=request.user.email, action="certificate_unrevoked",
                                      student=cert.student, detail=f"{cert.kind}:{cert.code}")
            n += 1
        self.message_user(request, f"Un-revoked {n} certificate(s).")

    def has_add_permission(self, request):
        return False


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "scope", "scope_id", "starts_at", "host_name", "has_recording", "status"]
    list_filter = ["kind", "scope", "cancelled_at"]
    search_fields = ["title", "host_name", "summary", "scope_id"]
    fields = ["title", "kind", "summary", "scope", "scope_id", "starts_at", "duration_minutes",
              "host_name", "join_url", "recording_url", "cancelled_at", "created_by", "created_at"]
    readonly_fields = ["created_at"]
    actions = ["cancel_selected"]

    @admin.display(boolean=True, description="recording")
    def has_recording(self, obj):
        return bool(obj.recording_url)

    @admin.display(description="status")
    def status(self, obj):
        if obj.cancelled:
            return "cancelled"
        return "live" if obj.is_live else ("past" if obj.is_past else "upcoming")

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user.email
        super().save_model(request, obj, form, change)

    @admin.action(description="Cancel selected sessions")
    def cancel_selected(self, request, queryset):
        n = queryset.filter(cancelled_at__isnull=True).update(cancelled_at=timezone.now())
        self.message_user(request, f"Cancelled {n} session(s).")


class TutorAssignmentInline(admin.TabularInline):
    model = TutorAssignment
    extra = 1


@admin.register(Tutor)
class TutorAdmin(admin.ModelAdmin):
    list_display = ["name", "headline", "active", "assignment_count"]
    list_filter = ["active"]
    search_fields = ["name", "headline", "user__email"]
    inlines = [TutorAssignmentInline]

    @admin.display(description="covers")
    def assignment_count(self, obj):
        return obj.assignments.count()


class CohortMembershipInline(admin.TabularInline):
    model = CohortMembership
    extra = 0
    autocomplete_fields = ["student"]
    readonly_fields = ["joined_at"]


@admin.register(Cohort)
class CohortAdmin(admin.ModelAdmin):
    list_display = ["name", "path_id", "starts_on", "active", "member_count"]
    list_filter = ["active", "path_id"]
    search_fields = ["name", "summary"]
    inlines = [CohortMembershipInline]


class HelpReplyInline(admin.TabularInline):
    model = HelpReply
    extra = 0
    readonly_fields = ["author_email", "author_name", "from_staff", "created_at"]
    fields = ["author_name", "author_email", "from_staff", "body", "created_at"]


@admin.register(HelpThread)
class HelpThreadAdmin(admin.ModelAdmin):
    list_display = ["subject", "student", "course_id", "status", "updated_at"]
    list_filter = ["status", "course_id"]
    search_fields = ["subject", "student__student_number", "student__last_name"]
    readonly_fields = ["student", "course_id", "created_at", "updated_at"]
    inlines = [HelpReplyInline]
