from django.contrib import admin
from django.urls import include, path
from access import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", views.console_login, name="login"),
    path("oidc/", include("mozilla_django_oidc.urls")),
    path("goodbye/", views.goodbye, name="goodbye"),
    path("logout/", views.console_logout, name="logout"),
    path("healthz", views.healthz),
    path("reauth/", views.reauth, name="reauth"),

    path("people/", views.people, name="people"),
    path("people/invite/", views.person_invite, name="person_invite"),
    path("people/<int:pk>/", views.person_detail, name="person_detail"),
    path("people/<int:pk>/suspend/", views.person_suspend, name="person_suspend"),
    path("people/<int:pk>/owner/", views.owner_toggle, name="owner_toggle"),
    path("people/<int:pk>/grant/", views.grant_add, name="grant_add"),
    path("people/<int:pk>/grant/<int:gid>/remove/", views.grant_remove, name="grant_remove"),
    path("people/<int:pk>/role/", views.role_apply, name="role_apply"),

    path("learners/", views.learners_list, name="learners"),
    path("learners/<str:number>/", views.learner_detail, name="learner_detail"),
    path("learners/<str:number>/exempt/", views.learner_exempt, name="learner_exempt"),
    path("learners/<str:number>/moodle/", views.learner_moodle, name="learner_moodle"),
    path("grading/", views.grading_queue, name="grading"),
    path("grading/<int:sub_id>/", views.grading_detail, name="grading_detail"),
    path("grading/<int:sub_id>/files/<int:file_id>/", views.grading_file, name="grading_file"),
    path("grading/<int:sub_id>/mark/", views.grade_submission, name="grade_submission"),

    path("academics/", views.academics_list, name="academics"),
    path("academics/<slug:pid>/", views.academics_path, name="academics_path"),
    path("tutors/", views.tutors_list, name="tutors"),
    path("tutors/new/", views.tutor_form, name="tutor_new"),
    path("tutors/<int:tutor_id>/edit/", views.tutor_form, name="tutor_edit"),
    path("tutors/save/", views.tutor_save, name="tutor_save"),
    path("tutors/assign/", views.tutor_assign, name="tutor_assign"),
    path("tutors/assignment/<int:assignment_id>/remove/", views.tutor_unassign, name="tutor_unassign"),
    path("cohorts/", views.cohorts_list, name="cohorts"),
    path("events/", views.events_list, name="events"),
    path("events/new/", views.event_form, name="event_new"),
    path("events/<int:event_id>/edit/", views.event_form, name="event_edit"),
    path("events/save/", views.event_save, name="event_save"),
    path("events/<int:event_id>/cancel/", views.event_cancel, name="event_cancel"),
    path("events/<int:event_id>/broadcast/", views.event_broadcast, name="event_broadcast"),

    path("announcements/", views.announcements_list, name="announcements"),
    path("announcements/new/", views.announcement_form, name="announcement_new"),
    path("announcements/<int:ann_id>/edit/", views.announcement_form, name="announcement_edit"),
    path("announcements/save/", views.announcement_save, name="announcement_save"),
    path("announcements/<int:ann_id>/broadcast/", views.announcement_broadcast, name="announcement_broadcast"),

    path("roles/", views.roles, name="roles"),
    path("analytics/", views.analytics_view, name="analytics"),
    path("audit/", views.audit_log, name="audit"),
    path("settings/", views.settings_list, name="settings"),
    path("settings/save/", views.setting_save, name="setting_save"),
    path("settings/<str:key>/delete/", views.setting_delete, name="setting_delete"),

    path("queue/", views.queue, name="queue"),
    path("queue/<int:pk>/retry/", views.queue_retry, name="queue_retry"),
    path("queue/<int:pk>/drop/", views.queue_discard, name="queue_discard"),

    path("admin/", admin.site.urls),
]
