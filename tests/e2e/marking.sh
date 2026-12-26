#!/usr/bin/env bash
# Marking, end to end, on the running stack (run from deploy/): a learner hands in evidence on Moodle, the portal gets it from
# cron, the file can be fetched, the tutor asks for more work, the learner hands in again and passes. Test data only.
set -euo pipefail
E=marking@example.test
KEY=$(docker compose exec -T portal printenv PORTAL_INTERNAL_KEY)
api() { curl -sS -H "X-LIL-Key: $KEY" "$@"; }
say() { echo "marking: $*"; }
want() { [ "$2" = "$3" ] || { echo "::error::marking: $1: wanted '$3', got '$2'"; exit 1; }; say "$1: ok"; }

docker compose exec -T -e E=$E portal python3 manage.py shell -c "
import os
from django.contrib.auth import get_user_model
from django.utils import timezone
from students.models import Student
u, _ = get_user_model().objects.get_or_create(username='marking-test', defaults={'email': os.environ['E']})
s, _ = Student.objects.get_or_create(user=u, defaults={'first_name': 'Ama', 'last_name': 'Test'})
Student.objects.filter(pk=s.pk).update(onboarded_at=timezone.now())" > /dev/null

moodle() { docker compose exec -T -u www-data -e E=$E -e STEP="$1" moodle php -r '
define("CLI_SCRIPT", true); require "/var/www/moodle/config.php";
require_once $CFG->dirroot."/mod/assign/locallib.php"; require_once $CFG->dirroot."/user/lib.php"; require_once $CFG->libdir."/completionlib.php";
$email = getenv("E"); $step = getenv("STEP");
$cmid = $DB->get_field_sql("SELECT cm.id FROM {course_modules} cm JOIN {assign_plugin_config} c ON c.assignment = cm.instance AND c.plugin = ? AND c.subtype = ? AND c.name = ?
   JOIN {modules} m ON m.id = cm.module AND m.name = ? WHERE cm.idnumber LIKE ? AND ".$DB->sql_compare_text("c.value", 1)." = ? ORDER BY cm.id", ["file", "assignsubmission", "enabled", "assign", "%-task", "1"], IGNORE_MULTIPLE);
$cm = get_coursemodule_from_id("assign", $cmid, 0, false, MUST_EXIST); $course = get_course($cm->course); $ctx = context_module::instance($cm->id);
$user = $DB->get_record("user", ["email" => $email]);
if (!$user) {
  $id = user_create_user((object) ["username" => "marking-test", "email" => $email, "firstname" => "Ama", "lastname" => "Test", "auth" => "manual", "confirmed" => 1, "mnethostid" => $CFG->mnet_localhost_id], false, false);
  $user = $DB->get_record("user", ["id" => $id]);
  $plugin = enrol_get_plugin("manual"); $inst = $DB->get_record("enrol", ["courseid" => $course->id, "enrol" => "manual"], "*", IGNORE_MULTIPLE);
  if (!$inst) { $plugin->add_default_instance($course); $inst = $DB->get_record("enrol", ["courseid" => $course->id, "enrol" => "manual"], "*", MUST_EXIST); }
  $plugin->enrol_user($inst, $user->id, $DB->get_field("role", "id", ["shortname" => "student"]));
}
$assign = new assign($ctx, $cm, $course);
if ($step === "intro") { echo strpos($DB->get_field("assign", "intro", ["id" => $cm->instance]), "A tutor checks that") === false ? "no" : "yes"; exit; }
if ($step === "state") {
  $g = $DB->get_records("assign_grades", ["assignment" => $cm->instance, "userid" => $user->id], "attemptnumber"); $o = [];
  foreach ($g as $x) { if ($x->grade >= 0) { $o[] = (int) $x->grade . ":" . trim((string) $DB->get_field("assignfeedback_comments", "commenttext", ["grade" => $x->id])); } }
  echo implode("|", $o) . " complete=" . (int) in_array((int) (new completion_info($course))->get_data($cm, false, $user->id)->completionstate, [1, 2]); exit;
}
\core\session\manager::set_user($user);
$draft = file_get_unused_draft_itemid();
get_file_storage()->create_file_from_string(["contextid" => context_user::instance($user->id)->id, "component" => "user", "filearea" => "draft", "itemid" => $draft, "filepath" => "/", "filename" => "evidence $step.txt"], "evidence for $step");
$notices = []; $ok = $assign->save_submission((object) ["onlinetext_editor" => ["text" => "<p>My write-up, <b>$step</b></p>", "format" => FORMAT_HTML, "itemid" => file_get_unused_draft_itemid()], "files_filemanager" => $draft], $notices);
echo "\n", $ok ? "handed in" : "refused: ".implode("; ", $notices);'; }
cron() { docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/adhoc_task.php --execute > /tmp/adhoc.txt 2>&1 || { tail -30 /tmp/adhoc.txt; exit 1; }; }
row() { api "http://127.0.0.1:8090/internal/console/submissions?status=$1" | python3 -c "import json,sys; d=[s for s in json.load(sys.stdin)['submissions'] if s['student'].startswith('Ama')]; print(d[-1]['id'] if d else '', len(d))"; }
field() { api "http://127.0.0.1:8090/internal/console/submission?id=$1" | python3 -c "import json,sys; d=json.load(sys.stdin); print($2)"; }
mark() { api -X POST -H 'Content-Type: application/json' -d "{\"id\": $1, \"result\": \"$2\", \"notes\": \"$3\", \"by\": \"tutor@example.test\"}" http://127.0.0.1:8090/internal/console/submission/grade; }

want "the brief is on the task" "$(moodle intro)" yes
want "first hand-in" "$(moodle one | tail -1)" "handed in"; cron
read -r ID N <<< "$(row submitted)"; want "one piece of work waits in the Console" "$N" 1
want "write-up arrives as plain text" "$(field "$ID" "'My write-up' in d['text'] and '<b>' not in d['text']")" True
want "the tutor sees the rubric" "$(field "$ID" "len(d['work']['rubric']) > 0")" True
FID=$(field "$ID" "d['files'][0]['id']")
want "the file can be fetched" "$(api "http://127.0.0.1:8090/internal/console/submission/file?id=$ID&file=$FID")" "evidence for one"
for H in "X-LIL-Key: wrong" "CF-Connecting-IP: 1.2.3.4"; do
  want "no file for '$H'" "$(curl -s -o /dev/null -w '%{http_code}' -H "X-LIL-Key: ${KEY}" -H "$H" "http://localhost:8080/lil/work.php?submission=1&file=1")" 404; done
R=$(mark "$ID" revise "Add a screenshot"); echo "$R" | grep -q '"ok": true' || { echo "::error::marking: $R"; docker compose logs --tail 40 moodle portal; exit 1; }
want "Moodle has the mark and the feedback" "$(moodle state | cut -d' ' -f1-3)" "0:Add a screenshot"
cron
want "marked work is not marked twice" "$(mark "$ID" passed x | python3 -c "import json,sys; print(json.load(sys.stdin)['ok'])")" False
want "second hand-in" "$(moodle two | tail -1)" "handed in"; cron
read -r ID2 N <<< "$(row submitted)"; want "the new attempt waits" "$N $(field "$ID2" "d['attempt']")" "1 2"
mark "$ID2" passed "Good" | grep -q '"ok": true' || { echo "::error::marking: pass failed"; exit 1; }
want "passed and complete in Moodle" "$(moodle state)" "0:Add a screenshot|100:Good complete=1"
cron
want "one email for each decision" "$(docker compose exec -T portal python3 manage.py shell -c "
from students.models import OutboxEmail; print(OutboxEmail.objects.filter(key__startswith='work:').count())" | tail -1)" 2
