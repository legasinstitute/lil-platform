<?php
// Production self-test of a Task step: submits a task code as a learner and reports the grade and completion.
// Usage: php admin/cli/lil_task_selftest.php --email=E --task=IDNUMBER --code=TASK-XXXXX-XXXXX
// Used only with the throwaway smoke-test learner (infra/hetzner/smoke-user.sh task).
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
\core\session\manager::set_user($user);
$assign = new assign(context_module::instance($cm->id), $cm, $course);
foreach (['TASK-AAAAA-AAAAA', $o['code']] as $code) {
    $sub = $assign->get_user_submission($user->id, true);
    $assign->get_submission_plugin_by_type('onlinetext')->save($sub,
        (object)['onlinetext_editor' => ['text' => $code, 'format' => FORMAT_PLAIN, 'itemid' => 0]]);
    $notices = [];
    $assign->submit_for_grading((object)['userid' => $user->id], $notices);
    $g = $assign->get_user_grade($user->id, false);
    cli_writeln(($code === $o['code'] ? 'right' : 'wrong') . ' code grade ' . ($g ? (int)$g->grade : 'none'));
}
$state = (new completion_info($course))->get_data($cm, false, $user->id)->completionstate;
cli_writeln('completion ' . (in_array((int)$state, [COMPLETION_COMPLETE, COMPLETION_COMPLETE_PASS]) ? 'complete' : "not complete ($state)"));
