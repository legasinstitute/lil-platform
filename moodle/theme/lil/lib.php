<?php
// This file is part of the LIL theme for Moodle - https://moodle.org/
//
// Moodle is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// Moodle is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with Moodle.  If not, see <http://www.gnu.org/licenses/>.

/**
 * LIL theme callbacks.
 *
 * Order of compiled SCSS: LIL variables (pre) -> Boost default preset -> LIL rules (extra).
 *
 * @package    theme_lil
 * @copyright  2026 Legas Institute of Learning
 * @license    http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

defined('MOODLE_INTERNAL') || die();

/**
 * Main SCSS: Boost's default preset, so all of Boost's components and colour modes are built.
 *
 * @param theme_config $theme The theme config object.
 * @return string
 */
function theme_lil_get_main_scss_content($theme): string {
    global $CFG;
    return file_get_contents($CFG->dirroot . '/theme/boost/scss/preset/default.scss');
}

/**
 * SCSS prepended before Boost: LIL brand variables (colours, fonts, shape, dark surfaces).
 *
 * @param theme_config $theme The theme config object.
 * @return string
 */
function theme_lil_get_pre_scss($theme): string {
    return file_get_contents(__DIR__ . '/scss/pre.scss');
}

/**
 * SCSS appended after Boost: fonts, dark-mode brand colours, LIL components.
 *
 * @param theme_config $theme The theme config object.
 * @return string
 */
function theme_lil_get_extra_scss($theme): string {
    return file_get_contents(__DIR__ . '/scss/fonts.scss') . "\n"
        . file_get_contents(__DIR__ . '/scss/post.scss');
}
