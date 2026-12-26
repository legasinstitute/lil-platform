<?php
namespace local_lil\task;

defined('MOODLE_INTERNAL') || die();

/** Tells the learner portal about one piece of handed-in work, so that a tutor can mark it in the Console. */
class send_work extends \core\task\adhoc_task {
    public function execute() {
        global $CFG;
        require_once($CFG->dirroot . '/local/lil/lib.php');
        $id = (int) ($this->get_custom_data()->submission ?? 0);
        $item = $id ? local_lil_work_item($id) : null;
        if ($item === null) {
            return; // Deleted, or still a draft.
        }
        if (!local_lil_push_work($item)) {
            throw new \moodle_exception('generalexceptionmessage', 'error', '', "The portal did not take submission {$id}"); // Moodle tries again later.
        }
    }
}
