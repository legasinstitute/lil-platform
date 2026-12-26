<?php
defined('MOODLE_INTERNAL') || die();

function xmldb_local_lil_upgrade($oldversion) {
    global $DB;
    if ($oldversion < 2026122601) {
        // Work that was handed in before tutors could see it: queue it now.
        $ids = $DB->get_fieldset_sql("SELECT s.id FROM {assign_submission} s
            JOIN {assign_plugin_config} c ON c.assignment = s.assignment AND c.plugin = 'file' AND c.subtype = 'assignsubmission' AND c.name = 'enabled'
            WHERE s.status = 'submitted' AND " . $DB->sql_compare_text('c.value', 1) . " = '1'");
        foreach ($ids as $id) {
            \local_lil\observer::queue_work((int) $id);
        }
        upgrade_plugin_savepoint(true, 2026122601, 'local', 'lil');
    }
    return true;
}
