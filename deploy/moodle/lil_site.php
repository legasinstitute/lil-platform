<?php
// LIL: learner-facing Moodle settings. Safe to run on every deploy.
// - Enrolment only through the portal; activities open one after another (no skipping).
// - Site home for visitors: "Create your free account" and "Log in" buttons, then the course list.
// - Password reset and sign-in help point to the LIL account.
define('CLI_SCRIPT', true);
require(__DIR__ . '/../../config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/course/lib.php');

\core\session\manager::set_user(get_admin());
$idp = 'https://id.legasinstitute.com';

// Enrolment only through the portal (lil/enrol.php checks the Foundations path, prerequisites and computer setup).
// Self enrolment is switched off in every LIL course; anyone who joined that way is moved to manual enrolment
// first, so nobody loses access or progress.
require_once($CFG->dirroot . '/local/lil/lib.php');
$self = enrol_get_plugin('self');
$manual = enrol_get_plugin('manual');
$studentrole = $DB->get_field('role', 'id', ['shortname' => 'student']);
$cat = $DB->get_record('course_categories', ['idnumber' => 'lil-courses']);
$n = 0; $moved = 0; $sequenced = 0; $items = [];
if ($cat) {
    foreach ($DB->get_records('course', ['category' => $cat->id]) as $course) {
        $n++;
        $minst = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', IGNORE_MULTIPLE);
        if (!$minst) {
            $manual->add_default_instance($course);
            $minst = $DB->get_record('enrol', ['courseid' => $course->id, 'enrol' => 'manual'], '*', MUST_EXIST);
        }
        foreach ($DB->get_records('enrol', ['courseid' => $course->id, 'enrol' => 'self']) as $sinst) {
            foreach ($DB->get_records('user_enrolments', ['enrolid' => $sinst->id]) as $ue) {
                $manual->enrol_user($minst, $ue->userid, $studentrole, $ue->timestart, $ue->timeend, $ue->status);
                $self->unenrol_user($sinst, $ue->userid);
                $moved++;
            }
            $DB->set_field('enrol', 'status', ENROL_INSTANCE_DISABLED, ['id' => $sinst->id]);
        }

        // Step by step: every activity opens only when the one before it is complete.
        // Lesson pages complete when opened; checks complete when passed (70%); the setup lesson is ticked by the learner.
        $DB->set_field('course', 'enablecompletion', 1, ['id' => $course->id]);
        $modinfo = get_fast_modinfo($course);
        $first = true;
        foreach ($modinfo->get_section_info_all() as $section) {
            foreach ($modinfo->sections[$section->section] ?? [] as $cmid) {
                $cm = $modinfo->get_cm($cmid);
                if (!in_array($cm->modname, ['page', 'quiz', 'assign'], true)) {
                    continue;
                }
                $update = ['id' => $cm->id, 'completionexpected' => 0];
                if ($cm->modname === 'assign') {
                    // Tasks keep the completion rule that the importer gave them (right code, or handed in).
                    $update += [];
                } else if ($cm->modname === 'quiz') {
                    $update += ['completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 0, 'completionpassgrade' => 1, 'completiongradeitemnumber' => 0];
                } else if (strpos((string) $cm->idnumber, '-m0') !== false && $section->section <= 1) {
                    $update += ['completion' => COMPLETION_TRACKING_MANUAL, 'completionview' => 0];
                } else {
                    $update += ['completion' => COMPLETION_TRACKING_AUTOMATIC, 'completionview' => 1];
                }
                $update['availability'] = $first ? null
                    : json_encode(['op' => '&', 'c' => [['type' => 'completion', 'cm' => -1, 'e' => COMPLETION_COMPLETE]], 'showc' => [true]]);
                $DB->update_record('course_modules', (object) $update);
                $first = false;
                $sequenced++;
            }
        }
        rebuild_course_cache($course->id, true);
        \cache::make('core', 'completion')->purge();

        // Tell the portal where every LIL-account learner is in this course.
        $sql = "SELECT u.* FROM {user} u JOIN {user_enrolments} ue ON ue.userid = u.id JOIN {enrol} e ON e.id = ue.enrolid
                 WHERE e.courseid = :c AND u.deleted = 0 AND u.auth = 'oauth2'";
        foreach ($DB->get_records_sql($sql, ['c' => $course->id]) as $u) {
            $items[] = local_lil_progress_item($course, $u);
        }
    }
}
$pushed = 0;
foreach (array_chunk($items, 400) as $chunk) {
    $pushed = local_lil_push_progress($chunk) && $pushed !== 'FAILED' ? $pushed + count($chunk) : 'FAILED';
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

// Light and dark: every learner can choose (sun or moon in the top bar). Light until they do.
set_config('enablecolourmodes', 1, 'theme_boost');
set_config('defaultcolourmode', 'light', 'theme_boost');

// The way back to the learner portal, on every page of Moodle.
set_config('custommenuitems', "My LIL|{$portal}/dashboard/\nPaths|{$portal}/paths/\nHelp|{$portal}/help/");

// Learners do not rearrange Moodle's pages ("Edit mode" is for staff), and do not see lists of other learners.
$sys = context_system::instance();
$userrole = $DB->get_field('role', 'id', ['shortname' => 'user'], MUST_EXIST);
foreach (['moodle/my:manageblocks', 'moodle/user:manageownblocks'] as $cap) {
    assign_capability($cap, CAP_PREVENT, $userrole, $sys->id, true);
}
foreach (['moodle/course:viewparticipants'] as $cap) {
    assign_capability($cap, CAP_PREVENT, $studentrole, $sys->id, true);
}

set_config('enabled', 0, 'core_competency');  // an empty tab in every course

// Sign-in help
set_config('forgottenpasswordurl', $idp . '/if/flow/lil-recovery/');
set_config('auth_instructions', '<p><strong>New to LIL?</strong> One free account opens every course.</p>'
    . '<p><a class="btn btn-primary btn-lg me-2 mb-2" href="' . $portal . '/signup/">Create your free account</a>'
    . '<a class="btn btn-outline-primary btn-lg mb-2" href="' . $start . '">Log in with your LIL account</a></p>');
set_config('forcelogin', 0);
// Logging out of Moodle logs out of the portal and the LIL account too (auth_lil only adds that hook).
$auths = array_filter(explode(',', (string) get_config('core', 'auth')));
if (!in_array('lil', $auths, true)) {
    $auths[] = 'lil';
    set_config('auth', implode(',', $auths));
}
// Learners never see Moodle's own login form: "Log in" goes straight to LIL single sign-on.
// Administrators can still reach the form at /login/index.php?loginredirect=0
set_config('alternateloginurl', $start);
set_config('sessiontimeout', 4 * 24 * 3600);  // stay signed in to courses for 4 days of inactivity
set_config('authloginviaemail', 1);
set_config('guestloginbutton', 0);
set_config('registerauth', '');
set_config('submissionreceipts', 0, 'assign');  // the page confirms a hand-in; an email for each one would use up the daily mail limit
purge_caches(['theme' => false]);
cli_writeln("LIL site home ready; $n courses step by step ($sequenced activities); moved $moved self enrolments; progress sent for $pushed enrolments");
