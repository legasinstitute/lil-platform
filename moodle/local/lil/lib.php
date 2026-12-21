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
