<?php
defined('MOODLE_INTERNAL') || die();

/**
 * Ask the learner portal about this learner (server to server, inside Docker). Returns null if the portal is unreachable.
 */
function local_lil_portal_record(string $email): ?array {
    $base = getenv('PORTAL_INTERNAL_URL') ?: 'http://portal:8000';
    $key = getenv('PORTAL_INTERNAL_KEY') ?: '';
    if ($key === '' || $email === '') {
        return null;
    }
    $ctx = stream_context_create(['http' => ['method' => 'GET', 'timeout' => 4, 'ignore_errors' => true,
        'header' => "X-LIL-Key: {$key}\r\nAccept: application/json\r\n"]]);
    $raw = @file_get_contents($base . '/internal/learner?email=' . rawurlencode($email), false, $ctx);
    $data = $raw ? json_decode($raw, true) : null;
    return is_array($data) ? $data : null;
}

/** One progress record: percentage of the course's tracked activities this learner has completed. */
function local_lil_progress_item(stdClass $course, stdClass $user): array {
    global $CFG;
    require_once($CFG->libdir . '/completionlib.php');
    $pct = \core_completion\progress::get_course_progress_percentage($course, $user->id);
    return ['email' => $user->email, 'course' => $course->shortname, 'percent' => (int) floor($pct ?? 0)];
}

/** Send progress records to the learner portal (server to server, inside Docker). Never blocks the learner. */
function local_lil_push_progress(array $items): bool {
    $base = getenv('PORTAL_INTERNAL_URL') ?: 'http://portal:8000';
    $key = getenv('PORTAL_INTERNAL_KEY') ?: '';
    if ($key === '' || !$items) {
        return false;
    }
    $ctx = stream_context_create(['http' => ['method' => 'POST', 'timeout' => 4, 'ignore_errors' => true,
        'header' => "X-LIL-Key: {$key}\r\nContent-Type: application/json\r\n",
        'content' => json_encode(['items' => array_values($items)])]]);
    $raw = @file_get_contents($base . '/internal/progress', false, $ctx);
    return $raw !== false && strpos($raw, '"ok": true') !== false;
}

/** Ask the portal whether this learner may start this course (Foundations path, prerequisites, computer setup). */
function local_lil_may_start(string $email, string $course): ?array {
    $base = getenv('PORTAL_INTERNAL_URL') ?: 'http://portal:8000';
    $key = getenv('PORTAL_INTERNAL_KEY') ?: '';
    if ($key === '') {
        return null;
    }
    $ctx = stream_context_create(['http' => ['method' => 'GET', 'timeout' => 4, 'ignore_errors' => true,
        'header' => "X-LIL-Key: {$key}\r\nAccept: application/json\r\n"]]);
    $raw = @file_get_contents($base . '/internal/may-start?email=' . rawurlencode($email) . '&course=' . rawurlencode($course), false, $ctx);
    $data = $raw ? json_decode($raw, true) : null;
    return is_array($data) ? $data : null;
}

/**
 * Gate: learners who signed in with their LIL account must finish portal enrolment first.
 * Admins, guests, CLI and anyone not using LIL single sign-on are not affected.
 * Names are refreshed from the portal record once per session.
 */
function local_lil_after_require_login() {
    global $USER, $SESSION, $DB, $CFG;
    if (CLI_SCRIPT || AJAX_SCRIPT || WS_SERVER || !isloggedin() || isguestuser() || is_siteadmin()) {
        return;
    }
    if (($USER->auth ?? '') !== 'oauth2' || !empty($SESSION->local_lil_ok)) {
        return;
    }
    $portal = getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com';
    $rec = local_lil_portal_record($USER->email);
    if ($rec === null) {
        return; // Portal unreachable: never lock learners out of their courses because of it.
    }
    if (empty($rec['onboarded'])) {
        redirect($portal . '/onboarding/');
    }
    $update = (object) ['id' => $USER->id];
    $changed = false;
    foreach (['first_name' => 'firstname', 'last_name' => 'lastname', 'country' => null, 'city' => 'city'] as $from => $to) {
        if ($to && !empty($rec[$from]) && $USER->$to !== $rec[$from]) {
            $update->$to = $rec[$from];
            $USER->$to = $rec[$from];
            $changed = true;
        }
    }
    if (!empty($rec['student_number']) && ($USER->idnumber ?? '') !== $rec['student_number']) {
        $update->idnumber = $rec['student_number'];
        $USER->idnumber = $rec['student_number'];
        $changed = true;
    }
    if ($changed) {
        $DB->update_record('user', $update);
    }
    $SESSION->local_lil_ok = true;
}


/** Ask the portal whether a task code is right for this learner and Task step. */
function local_lil_task_verify(string $email, string $task, string $code): ?array {
    $base = getenv('PORTAL_INTERNAL_URL') ?: 'http://portal:8000';
    $key = getenv('PORTAL_INTERNAL_KEY') ?: '';
    if ($key === '') {
        return null;
    }
    $ctx = stream_context_create(['http' => ['method' => 'POST', 'timeout' => 6, 'ignore_errors' => true,
        'header' => "X-LIL-Key: {$key}\r\nContent-Type: application/json\r\n",
        'content' => json_encode(['email' => $email, 'task' => $task, 'code' => $code])]]);
    $raw = @file_get_contents($base . '/internal/task-verify', false, $ctx);
    $data = $raw ? json_decode($raw, true) : null;
    return is_array($data) ? $data : null;
}

/** One piece of handed-in evidence for the portal: who, which task, the write-up as plain text, and the list of files. */
function local_lil_work_item(int $submissionid): ?array {
    global $DB, $CFG;
    require_once($CFG->dirroot . '/mod/assign/locallib.php');
    $sub = $DB->get_record('assign_submission', ['id' => $submissionid]);
    if (!$sub || $sub->status !== ASSIGN_SUBMISSION_STATUS_SUBMITTED) {
        return null;
    }
    $cm = get_coursemodule_from_instance('assign', $sub->assignment, 0, false, IGNORE_MISSING);
    $user = $DB->get_record('user', ['id' => $sub->userid, 'deleted' => 0]);
    if (!$cm || !$user) {
        return null;
    }
    $online = $DB->get_record('assignsubmission_onlinetext', ['submission' => $sub->id]);
    $text = $online ? html_to_text(format_text($online->onlinetext, $online->onlineformat, ['context' => context_module::instance($cm->id)]), 0) : '';
    $files = [];
    $stored = get_file_storage()->get_area_files(context_module::instance($cm->id)->id, 'assignsubmission_file', 'submission_files', $sub->id, 'filename', false);
    foreach ($stored as $f) {
        $files[] = ['id' => (int) $f->get_id(), 'name' => $f->get_filename(), 'size' => (int) $f->get_filesize()];
    }
    $grade = $DB->get_record('assign_grades', ['assignment' => $sub->assignment, 'userid' => $sub->userid, 'attemptnumber' => $sub->attemptnumber]);
    $result = '';
    $feedback = '';
    if ($grade && $grade->grade !== null && $grade->grade >= 0) {
        $result = $grade->grade >= 50 ? 'passed' : 'revise';
        $feedback = html_to_text((string) $DB->get_field('assignfeedback_comments', 'commenttext', ['grade' => $grade->id]), 0);
    }
    return ['email' => $user->email, 'course' => get_course($cm->course)->shortname, 'task' => (string) $cm->idnumber, 'title' => $cm->name,
        'submission' => (int) $sub->id, 'attempt' => (int) $sub->attemptnumber + 1, 'at' => (int) $sub->timemodified,
        'text' => core_text::substr(trim($text), 0, 50000), 'files' => $files, 'result' => $result, 'feedback' => trim($feedback)];
}

/** Send one piece of work to the portal. True when the portal has it, or has no such learner (nothing to try again for). */
function local_lil_push_work(array $item): bool {
    $base = getenv('PORTAL_INTERNAL_URL') ?: 'http://portal:8000';
    $key = getenv('PORTAL_INTERNAL_KEY') ?: '';
    if ($key === '') {
        return true; // Not linked to a portal.
    }
    $ctx = stream_context_create(['http' => ['method' => 'POST', 'timeout' => 10, 'ignore_errors' => true,
        'header' => "X-LIL-Key: {$key}\r\nContent-Type: application/json\r\n", 'content' => json_encode($item, JSON_INVALID_UTF8_SUBSTITUTE)]]);
    $raw = @file_get_contents($base . '/internal/work', false, $ctx);
    $data = $raw ? json_decode($raw, true) : null;
    return is_array($data) && array_key_exists('ok', $data);
}

/** Record a tutor's decision on a piece of work. Returns '' when done, or the reason it was refused. */
function local_lil_grade_work(int $submissionid, string $result, string $feedback): string {
    global $DB, $CFG;
    require_once($CFG->dirroot . '/mod/assign/locallib.php');
    $sub = $DB->get_record('assign_submission', ['id' => $submissionid]);
    $cm = $sub ? get_coursemodule_from_instance('assign', $sub->assignment, 0, false, IGNORE_MISSING) : null;
    if (!$cm || substr((string) $cm->idnumber, -5) !== '-task') {
        return 'This work is no longer in Moodle.';
    }
    if (!$sub->latest) {
        return 'The learner has started a newer attempt. Mark that one.';
    }
    if ($sub->status !== ASSIGN_SUBMISSION_STATUS_SUBMITTED) {
        return 'The learner took this work back to change it.';
    }
    $assign = new assign(context_module::instance($cm->id), $cm, get_course($cm->course));
    $want = $result === 'passed' ? 100 : 0;
    \core\session\manager::set_user(get_admin());
    $assign->save_grade($sub->userid, (object) ['grade' => $want, 'attemptnumber' => (int) $sub->attemptnumber,
        'assignfeedbackcomments_editor' => ['text' => $feedback, 'format' => FORMAT_PLAIN]]);
    $grade = $DB->get_field('assign_grades', 'grade', ['assignment' => $sub->assignment, 'userid' => $sub->userid, 'attemptnumber' => $sub->attemptnumber]);
    return $grade !== false && (int) $grade === $want ? '' : 'Moodle did not store the mark.';
}

/** Staff give or take a course, or a learner's account is deleted at their own request. Returns '' or the reason it was refused. */
function local_lil_account_change(string $op, string $email, string $shortname): string {
    global $DB, $CFG;
    require_once($CFG->dirroot . '/user/lib.php');
    if (!in_array($op, ['enrol', 'unenrol', 'forget'], true) || $email === '') {
        return 'Unknown change.';
    }
    $users = $DB->get_records_select('user', 'deleted = 0 AND ' . $DB->sql_equal('email', ':email', false), ['email' => $email], 'id', '*', 0, 2);
    $user = count($users) === 1 ? reset($users) : null;
    if ($op === 'forget') {
        if (!$users) {
            return ''; // Never opened Moodle, or already deleted.
        }
        if (!$user || is_siteadmin($user) || isguestuser($user)) {
            return 'This Moodle account cannot be deleted automatically.';
        }
        \core\session\manager::set_user(get_admin());
        return user_delete_user($user) ? '' : 'Moodle did not delete the account.';
    }
    if (!$user) {
        return 'This learner has not opened the learning platform yet, so there is no Moodle account to change.';
    }
    $course = $DB->get_record('course', ['shortname' => $shortname]);
    if (!$course || (int) $course->id === (int) SITEID) {
        return 'This course is not on Moodle.';
    }
    \core\session\manager::set_user(get_admin());
    $plugin = enrol_get_plugin('manual');
    $instance = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', IGNORE_MULTIPLE);
    if (!$instance) {
        $plugin->add_default_instance($course);
        $instance = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', MUST_EXIST);
    }
    if ($op === 'enrol') {
        $plugin->enrol_user($instance, $user->id, $DB->get_field('role', 'id', ['shortname' => 'student']));
    } else {
        $plugin->unenrol_user($instance, $user->id);
    }
    $is = is_enrolled(context_course::instance($course->id), $user, '', true);
    return $is === ($op === 'enrol') ? '' : 'Moodle did not make the change.';
}
