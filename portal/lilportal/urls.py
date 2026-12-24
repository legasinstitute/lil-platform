from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from mozilla_django_oidc.views import OIDCAuthenticationRequestView

from students import views

admin.site.site_header = "LIL learner records"
admin.site.site_title = "LIL admin"
admin.site.login = RedirectView.as_view(url="/login/?next=/admin/")

urlpatterns = [
    path("", views.home, name="home"),
    path("login/", OIDCAuthenticationRequestView.as_view(), name="login"),
    path("signup/", views.signup, name="signup"),
    path("signup/email/", views.signup_email, name="signup_email"),
    path("logout/", views.logout_view, name="logout"),
    path("oidc/", include("mozilla_django_oidc.urls")),
    path("onboarding/", views.onboarding, name="onboarding"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("internal/task-verify", views.internal_task_verify, name="internal_task_verify"),
    path("paths/", views.paths_list, name="paths"),
    path("paths/<slug:path_id>/", views.path_detail, name="path_detail"),
    path("paths/<slug:path_id>/join/", views.join_path, name="join_path"),
    path("paths/<slug:path_id>/leave/", views.leave_path, name="leave_path"),
    path("go/path/<slug:path_id>/", views.go_path, name="go_path"),
    path("courses/", views.courses, name="courses"),
    path("courses/<slug:course_id>/", views.course_detail, name="course_detail"),
    path("courses/<slug:course_id>/start/", views.start_course, name="start_course"),
    path("go/<slug:course_id>/", views.go, name="go"),
    path("me/", views.profile, name="profile"),
    path("me/data/", views.my_data, name="my_data"),
    path("me/delete/", views.request_deletion, name="request_deletion"),
    path("documents/", views.documents, name="documents"),
    path("documents/<int:pk>/", views.document_file, name="document_file"),
    path("documents/<int:pk>/delete/", views.document_delete, name="document_delete"),
    path("internal/learner", views.internal_learner, name="internal_learner"),
    path("internal/may-start", views.internal_may_start, name="internal_may_start"),
    path("internal/progress", views.internal_progress, name="internal_progress"),
    path("internal/console/overview", views.internal_console_overview, name="internal_console_overview"),
    path("internal/console/learners", views.internal_console_learners, name="internal_console_learners"),
    path("internal/console/learner", views.internal_console_learner, name="internal_console_learner"),
    path("internal/console/exempt", views.internal_console_exempt, name="internal_console_exempt"),
    path("internal/console/tutors", views.internal_console_tutors, name="internal_console_tutors"),
    path("internal/console/cohorts", views.internal_console_cohorts, name="internal_console_cohorts"),
    path("internal/console/events", views.internal_console_events, name="internal_console_events"),
    path("internal/console/event/save", views.internal_console_event_save, name="internal_console_event_save"),
    path("internal/console/event/cancel", views.internal_console_event_cancel, name="internal_console_event_cancel"),
    path("internal/console/event/broadcast", views.internal_console_event_broadcast, name="internal_console_event_broadcast"),
    path("verify/", views.verify, name="verify"),
    path("verify/<str:code>/", views.verify, name="verify_code"),
    path("verify/<str:code>/badge.json", views.badge_assertion, name="badge_assertion"),
    path("verify/<str:code>.json", views.verify_json, name="verify_json"),
    path("certificates/<str:code>.pdf", views.certificate_pdf, name="certificate_pdf"),
    path("badges/issuer.json", views.badge_issuer, name="badge_issuer"),
    path("badges/<slug:subject_type>/<slug:subject_id>.json", views.badge_class, name="badge_class"),
    path("tutors/", views.tutors, name="tutors"),
    path("cohort/", views.cohort, name="cohort"),
    path("help/", views.help_home, name="help"),
    path("help/<int:pk>/", views.help_thread, name="help_thread"),
    path("events/", views.events, name="events"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("calendar/<str:token>.ics", views.calendar_feed, name="calendar_feed"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
    path("healthz", views.healthz),
    path("api/whoami", views.whoami, name="whoami"),
    path("admin/", admin.site.urls),
]
