<?php
// LIL: open a course from the portal. Signs the learner in (single sign-on), checks with the portal that the
// course is unlocked for them (Foundations path, prerequisites, computer setup), enrols them and opens it.
// /lil/enrol.php?course=<course id, e.g. it-support>
require_once(__DIR__ . '/../../config.php');
require_once($CFG->dirroot . '/local/lil/lib.php');

$shortname = required_param('course', PARAM_ALPHANUMEXT);
require_login(); // runs the portal enrolment gate (local_lil)
$course = $DB->get_record('course', ['shortname' => $shortname], '*', IGNORE_MISSING);
if (!$course || (int) $course->id === (int) SITEID) {
    redirect(new moodle_url('/my/courses.php'));
}
$context = context_course::instance($course->id);
if (!is_enrolled($context, $USER, '', true) && !is_siteadmin()) {
    $portal = getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com';
    $answer = local_lil_may_start($USER->email, $shortname);
    if ($answer === null) {
        redirect($portal . '/courses/' . $shortname . '/', 'LIL could not check your course access just now. Please try again in a minute.', 5);
    }
    if (empty($answer['allowed'])) {
        redirect($answer['where'] ?? ($portal . '/courses/'), $answer['reason'] ?? '', 0);
    }
    $plugin = enrol_get_plugin('manual');
    $instance = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', IGNORE_MULTIPLE);
    if (!$instance) {
        $plugin->add_default_instance($course);
        $instance = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', MUST_EXIST);
    }
    $role = $DB->get_field('role', 'id', ['shortname' => 'student']);
    $plugin->enrol_user($instance, $USER->id, $role);
    local_lil_push_progress([local_lil_progress_item($course, $USER)]);
}
redirect(new moodle_url('/course/view.php', ['id' => $course->id]));
