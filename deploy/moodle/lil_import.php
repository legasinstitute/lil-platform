<?php
// LIL course importer: creates or updates a course from a bundle made by tools/build_moodle_bundle.py.
// Usage: php admin/cli/lil_import.php --bundle=/path/to/course.json
// Safe to re-run: pages are updated in place; existing quizzes (and learner attempts) are left untouched.

define('CLI_SCRIPT', true);
require(__DIR__ . '/../../config.php');
require_once($CFG->libdir . '/clilib.php');
require_once($CFG->dirroot . '/course/lib.php');
require_once($CFG->dirroot . '/course/modlib.php');
require_once($CFG->dirroot . '/mod/quiz/locallib.php');
require_once($CFG->libdir . '/questionlib.php');
require_once($CFG->dirroot . '/question/format.php');
require_once($CFG->dirroot . '/question/format/xml/format.php');

[$options] = cli_get_params(['bundle' => '', 'help' => false], ['h' => 'help']);
if ($options['help'] || !$options['bundle']) {
    cli_writeln("Usage: php admin/cli/lil_import.php --bundle=/path/to/course.json");
    exit($options['help'] ? 0 : 2);
}
$bundle = json_decode(file_get_contents($options['bundle']), true);
if (!$bundle || ($bundle['format'] ?? 0) !== 1) {
    cli_error('Not a LIL bundle (format 1).', 2);
}
\core\session\manager::set_user(get_admin());

function lil_category(): int {
    global $DB;
    if ($id = $DB->get_field('course_categories', 'id', ['idnumber' => 'lil-courses'])) {
        return (int)$id;
    }
    return (int)core_course_category::create(['name' => 'LIL courses', 'idnumber' => 'lil-courses'])->id;
}

function lil_module_defaults(stdClass $course, int $section, string $modname, string $name, string $idnumber): stdClass {
    global $DB;
    return (object)[
        'modulename' => $modname, 'module' => $DB->get_field('modules', 'id', ['name' => $modname], MUST_EXIST),
        'course' => $course->id, 'section' => $section, 'name' => $name, 'intro' => '', 'introformat' => FORMAT_HTML,
        'cmidnumber' => $idnumber, 'visible' => 1, 'visibleoncoursepage' => 1, 'groupmode' => 0, 'groupingid' => 0,
        'availability' => null, 'completion' => COMPLETION_TRACKING_MANUAL, 'completionview' => 0, 'completionexpected' => 0,
        'completionpassgrade' => 0, 'conditiongradegroup' => [], 'conditionfieldgroup' => [], 'conditioncompletiongroup' => [],
    ];
}

function lil_find_cm(stdClass $course, string $idnumber) {
    global $DB;
    return $DB->get_record('course_modules', ['course' => $course->id, 'idnumber' => $idnumber]);
}

function lil_page(stdClass $course, int $section, array $a): string {
    global $DB;
    if ($cm = lil_find_cm($course, $a['idnumber'])) {
        $DB->update_record('page', (object)['id' => $cm->instance, 'name' => $a['name'], 'content' => $a['markdown'],
            'contentformat' => FORMAT_MARKDOWN, 'timemodified' => time()]);
        return 'updated';
    }
    $m = lil_module_defaults($course, $section, 'page', $a['name'], $a['idnumber']);
    $m->content = $a['markdown'];
    $m->contentformat = FORMAT_MARKDOWN;
    $m->display = 5; // RESOURCELIB_DISPLAY_OPEN
    $m->printintro = 0;
    $m->printlastmodified = 1;
    add_moduleinfo($m, $course);
    return 'created';
}

/** Task step: an assignment. Checked tasks take a task code (graded at once by local_lil); evidence tasks take files or text and a tutor marks them in the Console. */
function lil_task(stdClass $course, int $section, array $a): string {
    global $DB, $CFG;
    require_once($CFG->dirroot . '/mod/assign/locallib.php');
    $intro = $a['intro'];
    if ($cm = lil_find_cm($course, $a['idnumber'])) {
        $DB->update_record('assign', (object)['id' => $cm->instance, 'name' => $a['name'], 'intro' => $intro, 'introformat' => FORMAT_MARKDOWN, 'sendstudentnotifications' => 0]);
        return 'updated';
    }
    $checked = !empty($a['check']);
    $m = lil_module_defaults($course, $section, 'assign', $a['name'], $a['idnumber']);
    $m->intro = $intro;
    $m->introformat = FORMAT_MARKDOWN;
    $m->alwaysshowdescription = 1;
    $m->submissiondrafts = 0;
    $m->requiresubmissionstatement = 0;
    $m->sendnotifications = 0;
    $m->sendlatenotifications = 0;
    $m->sendstudentnotifications = 0;  // grading is instant/automatic; no email needed (and Moodle SMTP isn't for this)
    $m->allowsubmissionsfromdate = 0;
    $m->duedate = 0;
    $m->cutoffdate = 0;
    $m->gradingduedate = 0;
    $m->teamsubmission = 0;
    $m->requireallteammemberssubmit = 0;
    $m->blindmarking = 0;
    $m->markingworkflow = 0;
    $m->markingallocation = 0;
    $m->attemptreopenmethod = 'untilpass';
    $m->maxattempts = -1;
    $m->grade = 100;
    $m->gradepass = 50;
    $m->assignsubmission_onlinetext_enabled = 1;
    $m->assignsubmission_onlinetext_wordlimit = $checked ? 0 : 0;
    $m->assignsubmission_file_enabled = $checked ? 0 : 1;
    $m->assignsubmission_file_maxfiles = 5;
    $m->assignsubmission_file_maxsizebytes = 10485760;
    $m->assignfeedback_comments_enabled = 1;
    $m->completion = COMPLETION_TRACKING_AUTOMATIC;
    if ($checked) {
        $m->completionusegrade = 1;
        $m->completionpassgrade = 1;
    } else {
        $m->completionsubmit = 1;
    }
    add_moduleinfo($m, $course);
    return 'created';
}

function lil_question_category(stdClass $course, string $idnumber, string $name): stdClass {
    global $DB;
    $cm = \core_question\local\bank\question_bank_helper::get_default_open_instance_system_type($course, true);
    $context = context_module::instance($cm->id);
    if ($cat = $DB->get_record('question_categories', ['contextid' => $context->id, 'idnumber' => $idnumber])) {
        return $cat;
    }
    $parent = question_get_default_category($context->id, true);
    $cat = (object)['name' => $name, 'contextid' => $context->id, 'info' => '', 'infoformat' => FORMAT_HTML,
        'stamp' => make_unique_id_code(), 'parent' => $parent->id, 'sortorder' => 999, 'idnumber' => $idnumber];
    $cat->id = $DB->insert_record('question_categories', $cat);
    return $cat;
}

function lil_import_questions(stdClass $course, stdClass $cat, string $xml): array {
    global $DB;
    $existing = $DB->count_records('question_bank_entries', ['questioncategoryid' => $cat->id]);
    if (!$existing) {
        $tmp = make_request_directory() . '/questions.xml';
        file_put_contents($tmp, $xml);
        $f = new qformat_xml();
        $f->setCategory($cat);
        $f->setContexts([context::instance_by_id($cat->contextid)]);
        $f->setCourse($course);
        $f->setFilename($tmp);
        $f->setRealfilename('questions.xml');
        $f->setMatchgrades('error');
        $f->setCatfromfile(false);
        $f->setContextfromfile(false);
        $f->setStoponerror(true);
        $f->set_display_progress(false);
        ob_start();
        $ok = $f->importpreprocess() && $f->importprocess() && $f->importpostprocess();
        $out = ob_get_clean();
        if (!$ok) {
            throw new moodle_exception('generalexceptionmessage', 'error', '', "Question import failed: " . strip_tags($out));
        }
    }
    return $DB->get_fieldset_sql("SELECT qv.questionid FROM {question_bank_entries} qbe
        JOIN {question_versions} qv ON qv.questionbankentryid = qbe.id
        WHERE qbe.questioncategoryid = ? AND qv.version = (SELECT MAX(v2.version) FROM {question_versions} v2 WHERE v2.questionbankentryid = qbe.id)
        ORDER BY qbe.id", [$cat->id]);
}

function lil_quiz(stdClass $course, int $section, array $a): string {
    if (lil_find_cm($course, $a['idnumber'])) {
        return 'kept';
    }
    $cat = lil_question_category($course, $a['idnumber'], $a['name']);
    $qids = lil_import_questions($course, $cat, $a['xml']);
    if (count($qids) !== (int)$a['count']) {
        throw new moodle_exception('generalexceptionmessage', 'error', '', "{$a['idnumber']}: expected {$a['count']} questions, found " . count($qids));
    }
    $m = lil_module_defaults($course, $section, 'quiz', $a['name'], $a['idnumber']);
    $m->intro = 'Pass mark 70%. Options are shuffled; you can try again as many times as you like.';
    $settings = ['timeopen' => 0, 'timeclose' => 0, 'preferredbehaviour' => 'deferredfeedback', 'attempts' => 0, 'attemptonlast' => 0,
        'grademethod' => QUIZ_GRADEHIGHEST, 'decimalpoints' => 0, 'questiondecimalpoints' => -1, 'questionsperpage' => 1,
        'shuffleanswers' => 1, 'sumgrades' => 0, 'grade' => 10, 'gradepass' => 7, 'timelimit' => 0, 'overduehandling' => 'autosubmit',
        'graceperiod' => 0, 'quizpassword' => '', 'subnet' => '', 'browsersecurity' => '', 'delay1' => 0, 'delay2' => 0,
        'showuserpicture' => 0, 'showblocks' => 0, 'navmethod' => QUIZ_NAVMETHOD_FREE];
    foreach (['attempt', 'correctness', 'maxmarks', 'marks', 'specificfeedback', 'generalfeedback', 'rightanswer', 'overallfeedback'] as $r) {
        foreach (['during', 'immediately', 'open', 'closed'] as $w) {
            $settings[$r . $w] = ($r === 'rightanswer' && $w === 'during') ? 0 : 1;
        }
    }
    foreach ($settings as $k => $v) {
        $m->$k = $v;
    }
    $m = add_moduleinfo($m, $course);
    $quiz = $GLOBALS['DB']->get_record('quiz', ['id' => $m->instance], '*', MUST_EXIST);
    $quiz->cmid = $m->coursemodule;
    if (!empty($a['draw'])) {
        $quizobj = \mod_quiz\quiz_settings::create($quiz->id);
        $filter = ['filter' => ['category' => ['jointype' => \core_question\local\bank\condition::JOINTYPE_DEFAULT,
            'values' => [$cat->id], 'filteroptions' => ['includesubcategories' => false]]]];
        $quizobj->get_structure()->add_random_questions(1, (int)$a['draw'], $filter);
    } else {
        foreach ($qids as $qid) {
            quiz_add_quiz_question($qid, $quiz);
        }
    }
    \mod_quiz\quiz_settings::create($quiz->id)->get_grade_calculator()->recompute_quiz_sumgrades();
    return 'created';
}

$c = $bundle['course'];
$course = $DB->get_record('course', ['idnumber' => $c['idnumber']]);
$n = count($bundle['sections']);
if (!$course) {
    $course = create_course((object)['category' => lil_category(), 'fullname' => $c['fullname'], 'shortname' => $c['shortname'],
        'idnumber' => $c['idnumber'], 'summary' => $c['summary'], 'summaryformat' => FORMAT_MARKDOWN, 'format' => 'topics',
        'numsections' => $n, 'enablecompletion' => 1, 'showcompletionconditions' => 1, 'lang' => 'en']);
    cli_writeln("Course {$c['shortname']}: created");
} else {
    update_course((object)['id' => $course->id, 'fullname' => $c['fullname'], 'summary' => $c['summary'], 'summaryformat' => FORMAT_MARKDOWN]);
    cli_writeln("Course {$c['shortname']}: updated");
}
course_create_sections_if_missing($course, range(0, $n));

$counts = ['created' => 0, 'updated' => 0, 'kept' => 0];
foreach ($bundle['sections'] as $i => $s) {
    $num = $i + 1;
    $sec = $DB->get_record('course_sections', ['course' => $course->id, 'section' => $num], '*', MUST_EXIST);
    course_update_section($course, $sec, ['name' => $s['name']]);
    foreach ($s['activities'] as $a) {
        $r = $a['kind'] === 'page' ? lil_page($course, $num, $a) : ($a['kind'] === 'task' ? lil_task($course, $num, $a) : lil_quiz($course, $num, $a));
        $counts[$r]++;
    }
}
rebuild_course_cache($course->id, true);
cli_writeln("Activities: {$counts['created']} created, {$counts['updated']} updated, {$counts['kept']} kept");
