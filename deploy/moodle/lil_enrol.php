<?php
// LIL: open a course from the portal. Signs the learner in (single sign-on), enrols them (free self enrolment)
// and opens the course. /lil/enrol.php?course=<course id, e.g. it-support>
require_once(__DIR__ . '/../../config.php');

$shortname = required_param('course', PARAM_ALPHANUMEXT);
require_login(); // runs the portal enrolment gate (local_lil)
$course = $DB->get_record('course', ['shortname' => $shortname], '*', IGNORE_MISSING);
if (!$course || (int) $course->id === (int) SITEID) {
    redirect(new moodle_url('/my/courses.php'));
}
$context = context_course::instance($course->id);
if (!is_enrolled($context, $USER, '', true)) {
    $instance = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'self', 'status' => ENROL_INSTANCE_ENABLED], '*', IGNORE_MULTIPLE);
    $plugin = enrol_get_plugin('self');
    if ($instance && $plugin) {
        $plugin->enrol_user($instance, $USER->id, $instance->roleid ?: $plugin->get_config('roleid'));
    }
}
redirect(new moodle_url('/course/view.php', ['id' => $course->id]));
