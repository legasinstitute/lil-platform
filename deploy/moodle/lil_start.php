<?php
// LIL: one-click entry for learners. /lil/start.php           -> sign in with the LIL account
//                                    /lil/start.php?action=signup -> create a LIL account, then come straight back signed in
// Optional wantsurl (a local Moodle URL) says where to land afterwards, e.g. a course page.
require_once(__DIR__ . '/../../config.php');

$action = optional_param('action', 'login', PARAM_ALPHA);
$wantsurl = optional_param('wantsurl', '', PARAM_LOCALURL);
if ($wantsurl === '' && !empty($_COOKIE['lil_wants'])) {
    $wantsurl = clean_param($_COOKIE['lil_wants'], PARAM_LOCALURL);
}
if ($wantsurl === '' && !empty($SESSION->wantsurl)) {
    // Moodle sends visitors here (alternate login page) after noting the page they wanted.
    try {
        $wantsurl = (new moodle_url($SESSION->wantsurl))->out_as_local_url(false);
    } catch (\Throwable $e) {
        $wantsurl = '';
    }
}
if ($wantsurl === '') {
    $wantsurl = '/my/courses.php';
}
$PAGE->set_context(context_system::instance());
$PAGE->set_url(new moodle_url('/lil/start.php', ['action' => $action]));

if (isloggedin() && !isguestuser()) {
    setcookie('lil_wants', '', ['expires' => 1, 'path' => '/', 'secure' => is_https(), 'httponly' => true, 'samesite' => 'Lax']);
    redirect(new moodle_url($wantsurl));
}
$issuer = null;
foreach (\core\oauth2\api::get_all_issuers(true) as $i) {
    if ($i->get('name') === 'LIL account' && $i->is_available_for_login()) {
        $issuer = $i;
    }
}
if (!$issuer) {
    redirect(new moodle_url('/login/index.php', ['loginredirect' => 0]));  // never loop back here
}
$returnurl = new moodle_url('/auth/oauth2/login.php', ['wantsurl' => $wantsurl, 'sesskey' => sesskey(), 'id' => $issuer->get('id')]);
$client = \core\oauth2\api::get_user_oauth_client($issuer, $returnurl);
$url = $client->get_login_url()->out(false);
if ($action === 'signup') {
    // New learners create their account and complete enrolment in the learner portal.
    redirect((getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com') . '/signup/');
}
redirect($url);
