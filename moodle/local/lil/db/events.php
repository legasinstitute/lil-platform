<?php
defined('MOODLE_INTERNAL') || die();
$observers = [
    ['eventname' => '\core\event\course_module_completion_updated', 'callback' => '\local_lil\observer::completion_updated'],
    ['eventname' => '\core\event\course_completed', 'callback' => '\local_lil\observer::completion_updated'],
    ['eventname' => '\\mod_assign\\event\\assessable_submitted', 'callback' => '\\local_lil\\observer::task_submitted'],
];
