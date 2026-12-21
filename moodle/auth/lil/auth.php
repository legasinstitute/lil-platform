<?php
defined('MOODLE_INTERNAL') || die();
require_once($CFG->libdir . '/authlib.php');

/**
 * LIL logout: authenticates nobody. Its only job is to send learners who log out of Moodle on to the
 * portal's "log out everywhere", so the next visit asks for a sign-in (and another account can be used).
 */
class auth_plugin_lil extends auth_plugin_base {
    public function __construct() {
        $this->authtype = 'lil';
        $this->config = new stdClass();
    }

    public function user_login($username, $password) {
        return false;
    }

    public function logoutpage_hook() {
        global $redirect, $USER;
        if (!empty($USER->auth) && $USER->auth === 'oauth2') {
            $redirect = (getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com') . '/logout/';
        }
    }
}
