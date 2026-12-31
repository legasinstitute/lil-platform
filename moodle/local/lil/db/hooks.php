<?php
defined('MOODLE_INTERNAL') || die();
$callbacks = [
    ['hook' => \core\hook\output\before_footer_html_generation::class, 'callback' => [\local_lil\explainer::class, 'resize_frames']],
    ['hook' => \core\hook\output\before_footer_html_generation::class, 'callback' => [\local_lil\explainer::class, 'guide_next']],
];
