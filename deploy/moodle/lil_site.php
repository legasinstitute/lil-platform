<?php
// LIL: learner-facing Moodle settings. Safe to run on every deploy.
// - Self enrolment (no key) in every LIL course, so signed-in learners can start any course.
// - Site home for visitors: "Create your free account" and "Log in" buttons, then the course list.
// - Password reset and sign-in help point to the LIL account.
define('CLI_SCRIPT', true);
require(__DIR__ . '/../../config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/course/lib.php');

\core\session\manager::set_user(get_admin());
$idp = 'https://id.legasinstitute.com';

// Self enrolment
if (!enrol_is_enabled('self')) {
    \core\plugininfo\enrol::enable_plugin('self', 1);
}
$self = enrol_get_plugin('self');
$cat = $DB->get_record('course_categories', ['idnumber' => 'lil-courses']);
$n = 0;
if ($cat) {
    foreach ($DB->get_records('course', ['category' => $cat->id]) as $course) {
        $inst = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'self'], '*', IGNORE_MULTIPLE);
        if (!$inst) {
            $self->add_instance($course, ['status' => ENROL_INSTANCE_ENABLED, 'customint6' => 1, 'name' => 'Free enrolment',
                'roleid' => $self->get_config('roleid', 5), 'password' => '', 'customint1' => 0, 'customint3' => 0]);
        } else if ((int) $inst->status !== ENROL_INSTANCE_ENABLED || (int) $inst->customint6 !== 1) {
            $DB->update_record('enrol', (object) ['id' => $inst->id, 'status' => ENROL_INSTANCE_ENABLED, 'customint6' => 1, 'password' => '']);
        }
        $n++;
    }
}

// Site home for visitors and learners
set_config('frontpage', '6');            // Visitors: all courses.
set_config('frontpageloggedin', '5,6');  // Signed in: my courses, then all courses.
$start = (new moodle_url('/lil/start.php'))->out(false);
$portal = getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com';
$html = '<div class="lil-hero" style="padding:1.5rem 0">'
    . '<h2>Free, hands-on technology courses</h2>'
    . '<p>Create your free LIL account in two minutes, confirm your email, and start any course.</p>'
    . '<p><a class="btn btn-primary btn-lg me-2 mb-2" href="' . $portal . '/signup/">Create your free account</a>'
    . '<a class="btn btn-outline-primary btn-lg mb-2" href="' . $start . '">Log in</a></p>'
    . '<p class="small">One account for everything at LIL. Forgot your password? <a href="' . $idp . '/if/flow/lil-recovery/">Reset it here</a>.</p>'
    . '</div>';
$section = $DB->get_record('course_sections', ['course' => SITEID, 'section' => 1]);
if (!$section) {
    course_create_sections_if_missing(SITEID, [1]);
    $section = $DB->get_record('course_sections', ['course' => SITEID, 'section' => 1]);
}
course_update_section(SITEID, $section, ['summary' => $html, 'summaryformat' => FORMAT_HTML, 'visible' => 1]);
course_get_format(SITEID)->update_course_format_options(['numsections' => 1]);

// Sign-in help
set_config('forgottenpasswordurl', $idp . '/if/flow/lil-recovery/');
set_config('auth_instructions', '<p><strong>New to LIL?</strong> One free account opens every course.</p>'
    . '<p><a class="btn btn-primary btn-lg me-2 mb-2" href="' . $portal . '/signup/">Create your free account</a>'
    . '<a class="btn btn-outline-primary btn-lg mb-2" href="' . $start . '">Log in with your LIL account</a></p>');
set_config('forcelogin', 0);
// Learners never see Moodle's own login form: "Log in" goes straight to LIL single sign-on.
// Administrators can still reach the form at /login/index.php?loginredirect=0
set_config('alternateloginurl', $start);
set_config('sessiontimeout', 4 * 24 * 3600);  // stay signed in to courses for 4 days of inactivity
set_config('authloginviaemail', 1);
set_config('guestloginbutton', 0);
set_config('registerauth', '');
purge_caches(['theme' => false]);
cli_writeln("LIL site home ready; self enrolment open in $n courses");
