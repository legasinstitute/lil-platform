<?php
// Production self-test of a Task step: submits a task code as a learner THROUGH THE REAL SUBMIT PATH
// (assign::save_submission, which fires assessable_submitted/submission_* → local_lil grades it),
// then reports the grade and completion. Usage:
//   php admin/cli/lil_task_selftest.php --email=E --task=IDNUMBER --code=TASK-XXXXX-XXXXX
// Only runs for the throwaway smoke-test learner (infra/hetzner/smoke-user.sh task).
define('CLI_SCRIPT', true);
require(__DIR__ . '/../../config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->libdir . '/completionlib.php');
require_once($CFG->dirroot . '/mod/assign/locallib.php');
[$o] = cli_get_params(['email' => '', 'task' => '', 'code' => '']);
if (!preg_match('/@smoke-test\.legasinstitute\.com$/', $o['email'])) {
    cli_error('refusing: smoke-test learners only', 2);
}
$user = $DB->get_record('user', ['email' => $o['email'], 'deleted' => 0], '*', MUST_EXIST);
$cm = $DB->get_record('course_modules', ['idnumber' => $o['task']], '*', MUST_EXIST);
$cm = get_coursemodule_from_id('assign', $cm->id, 0, false, MUST_EXIST);
$course = get_course($cm->course);
\core\session\manager::set_user($user);               // act as the learner
$assign = new assign(context_module::instance($cm->id), $cm, $course);

// Diagnostics: confirm the Moodle container can reach the portal verify endpoint and the key works.
require_once($CFG->dirroot . '/local/lil/lib.php');
cli_writeln('diag env-key-len ' . strlen((string) getenv('PORTAL_INTERNAL_KEY')));
cli_writeln('diag verify-raw ' . json_encode(local_lil_task_verify($o['email'], $o['task'], $o['code'])));

$completion = new completion_info($course);
$is_complete = function () use ($completion, $cm, $user) {
    $s = (int) $completion->get_data($cm, false, $user->id)->completionstate;
    return in_array($s, [COMPLETION_COMPLETE, COMPLETION_COMPLETE_PASS], true);
};
foreach (['TASK-AAAAA-AAAAA', $o['code']] as $code) {
    // Real submit: save_submission() stores the onlinetext AND (submissiondrafts off) submits it,
    // firing the events local_lil\observer::task_submitted listens for. That observer grades the code.
    $data = (object)['onlinetext_editor' => ['text' => $code, 'format' => FORMAT_HTML, 'itemid' => file_get_unused_draft_itemid()]];
    $notices = [];
    if (!$assign->save_submission($data, $notices)) {
        cli_writeln('could not submit: ' . implode('; ', $notices));
    }
    $g = $assign->get_user_grade($user->id, false);
    // A wrong code is graded 0 and "reopen until pass" immediately opens a fresh (ungraded) attempt,
    // so the live grade reads as none again — correct retry UX. What matters: the wrong code must NOT
    // complete the activity; the right code must grade 100 and complete it.
    $label = ($code === $o['code']) ? 'right' : 'wrong';
    cli_writeln("$label code grade " . ($g ? (int) $g->grade : 'none') . ' completion ' . ($is_complete() ? 'complete' : 'open'));
}
