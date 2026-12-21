from django.db import migrations, models
import django.db.models.deletion

# Courses learners had already started before paths existed, and the path that now holds each of them.
EXISTING = {"computing-core": "security-operations", "security-operations": "security-operations",
            "it-support": "it-support", "grc-privacy": "grc-privacy", "data-analysis": "data-analysis"}


def join_existing(apps, schema_editor):
    Enrolment = apps.get_model("students", "Enrolment")
    PathEnrolment = apps.get_model("students", "PathEnrolment")
    for e in Enrolment.objects.filter(course_id__in=EXISTING):
        PathEnrolment.objects.get_or_create(student_id=e.student_id, path_id=EXISTING[e.course_id])


class Migration(migrations.Migration):
    dependencies = [("students", "0002_paths_progress")]

    operations = [
        migrations.CreateModel(
            name="PathEnrolment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("path_id", models.CharField(max_length=60)),
                ("joined_at", models.DateTimeField(auto_now_add=True)),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="path_enrolments", to="students.student")),
            ],
            options={"ordering": ["joined_at"], "unique_together": {("student", "path_id")}},
        ),
        migrations.RunPython(join_existing, migrations.RunPython.noop),
    ]
