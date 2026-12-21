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
}
