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
