import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import students.models


def backfill(apps, schema_editor):
    """Issue certificates for learners who already completed courses/paths before this feature existed."""
    Student = apps.get_model("students", "Student")
    Enrolment = apps.get_model("students", "Enrolment")
    Certificate = apps.get_model("students", "Certificate")
    # Use the real app code for titles/paths (safe: read-only helpers).
    from students import catalogue
    for s in Student.objects.all():
        done = set(Enrolment.objects.filter(student=s, completed_at__isnull=False).values_list("course_id", flat=True))
        name = " ".join(p for p in (s.first_name, s.middle_name, s.last_name) if p) or (s.preferred_name or s.first_name)
        for cid in done:
            c = catalogue.by_id(cid)
            Certificate.objects.get_or_create(
                student=s, kind="participation", subject_type="course", subject_id=cid,
                defaults={"subject_title": c["title"] if c else cid, "recipient_name": name or "Learner",
                          "code": students.models.new_certificate_code()})
        for p in catalogue.all_paths():
            if p["status"] == "open" and p["courses"] and all(cc in done for cc in p["courses"]):
                Certificate.objects.get_or_create(
                    student=s, kind="completion", subject_type="path", subject_id=p["id"],
                    defaults={"subject_title": p["title"], "recipient_name": name or "Learner",
                              "code": students.models.new_certificate_code()})


class Migration(migrations.Migration):
    dependencies = [("students", "0003_path_enrolment")]
    operations = [
        migrations.CreateModel(
            name="Certificate",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("participation", "Certificate of Participation"), ("completion", "Certificate of Completion")], max_length=20)),
                ("subject_type", models.CharField(choices=[("course", "course"), ("path", "path")], max_length=10)),
                ("subject_id", models.CharField(max_length=60)),
                ("subject_title", models.CharField(max_length=200)),
                ("recipient_name", models.CharField(max_length=200)),
                ("code", models.CharField(default=students.models.new_certificate_code, max_length=24, unique=True)),
                ("issued_at", models.DateTimeField(auto_now_add=True)),
                ("revoked_at", models.DateTimeField(blank=True, null=True)),
                ("revoked_reason", models.CharField(blank=True, max_length=200)),
                ("revoked_by", models.CharField(blank=True, max_length=150)),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="certificates", to="students.student")),
            ],
            options={"ordering": ["-issued_at"], "unique_together": {("student", "kind", "subject_type", "subject_id")}},
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
