<?php
namespace local_lil;

defined('MOODLE_INTERNAL') || die();

/** Tells the learner portal how far a learner is in a course whenever their completion changes. */
class observer {
    public static function completion_updated(\core\event\base $event): void {
        global $DB;
        $userid = $event->relateduserid ?: $event->userid;
        $course = $DB->get_record('course', ['id' => $event->courseid]);
        $user = $DB->get_record('user', ['id' => $userid, 'deleted' => 0]);
        if (!$course || !$user || $user->auth !== 'oauth2') {
            return;
        }
        local_lil_push_progress([local_lil_progress_item($course, $user)]);
    }

    /**
     * A learner submitted a Task step. Checked tasks (idnumber ...-task with a task code): grade 100 if the code is right,
     * 0 with feedback if not (a new attempt opens at once). Evidence tasks are left for tutors.
     */
    public static function task_submitted(\core\event\base $event): void {
        global $DB, $CFG, $USER;
        require_once($CFG->dirroot . '/mod/assign/locallib.php');
        require_once($CFG->dirroot . '/local/lil/lib.php');
        $cm = get_coursemodule_from_id('assign', $event->contextinstanceid, 0, false, IGNORE_MISSING);
        if (!$cm || substr((string) $cm->idnumber, -5) !== '-task') {
            return;
        }
        $assign = new \assign(\context_module::instance($cm->id), $cm, get_course($cm->course));
        if (self::for_tutors($assign)) {
            self::queue_work((int) $event->objectid);
            return;
        }
        // Guard re-entrancy: grading below re-saves the submission, which can re-fire these events.
        static $grading = [];
        if (!empty($grading[$event->objectid])) {
            return;
        }
        $grading[$event->objectid] = true;
        $text = (string) $DB->get_field('assignsubmission_onlinetext', 'onlinetext', ['submission' => $event->objectid]);
        if (!preg_match('/TASK[\s-]*([A-Z2-7]{5})[\s-]*([A-Z2-7]{5})/i', strip_tags($text), $mm)) {
            if ($DB->get_field('assign', 'grade', ['id' => $cm->instance]) && $DB->record_exists('assignsubmission_file', ['submission' => $event->objectid])) {
                return; // evidence task with files: tutor review
            }
        }
        $user = $DB->get_record('user', ['id' => $event->relateduserid ?: $event->userid], '*', MUST_EXIST);
        $code = isset($mm[1]) ? "TASK-{$mm[1]}-{$mm[2]}" : '';
        $res = local_lil_task_verify($user->email, $cm->idnumber, $code);
        if (!$res || !array_key_exists('check', $res) && empty($res['ok'])) {
            return; // evidence task, or portal unreachable: leave for a tutor
        }
        $data = (object)['grade' => !empty($res['ok']) ? 100 : 0, 'attemptnumber' => -1,
            'assignfeedbackcomments_editor' => ['text' => !empty($res['ok']) ? 'Task code confirmed. The questions about your work are open.'
                : ($code === '' ? 'Paste the task code that lil-check printed (TASK-XXXXX-XXXXX), then submit again.' : $res['reason']),
                'format' => FORMAT_PLAIN]];
        // Grade as a site admin: the event fires in the learner's session, which has no grading
        // capability, and save_grade/gradebook updates must run with teacher-level context.
        $realuser = $USER;
        \core\session\manager::set_user(get_admin());
        try {
            $assign->save_grade($user->id, $data);
        } catch (\Throwable $e) {
            debugging('[lil] task grade failed for ' . $cm->idnumber . ': ' . $e->getMessage(), DEBUG_DEVELOPER);
        } finally {
            \core\session\manager::set_user($realuser);
        }
    }

    /** Work was marked, in the Console or here in Moodle: the portal keeps the same answer. */
    public static function work_graded(\core\event\base $event): void {
        global $DB, $CFG;
        require_once($CFG->dirroot . '/mod/assign/locallib.php');
        $cm = get_coursemodule_from_id('assign', $event->contextinstanceid, 0, false, IGNORE_MISSING);
        if (!$cm || substr((string) $cm->idnumber, -5) !== '-task') {
            return;
        }
        $grade = $DB->get_record('assign_grades', ['id' => $event->objectid]);
        if (!$grade || !self::for_tutors(new \assign(\context_module::instance($cm->id), $cm, get_course($cm->course)))) {
            return;
        }
        $id = $DB->get_field('assign_submission', 'id', ['assignment' => $grade->assignment, 'userid' => $grade->userid,
            'groupid' => 0, 'attemptnumber' => $grade->attemptnumber]);
        if ($id) {
            self::queue_work((int) $id);
        }
    }

    /** Evidence tasks take files, and a tutor marks them. Checked tasks take only a task code. */
    public static function for_tutors(\assign $assign): bool {
        $files = $assign->get_submission_plugin_by_type('file');
        return $files && $files->is_enabled();
    }

    /** Send from cron, not from the learner's request: Moodle tries again by itself while the portal is away. */
    public static function queue_work(int $submissionid): void {
        $task = new \local_lil\task\send_work();
        $task->set_custom_data(['submission' => $submissionid]);
        \core\task\manager::queue_adhoc_task($task, true);
    }
}
