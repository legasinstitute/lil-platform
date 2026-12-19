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
    redirect(new moodle_url('/login/index.php'));
}
$returnurl = new moodle_url('/auth/oauth2/login.php', ['wantsurl' => $wantsurl, 'sesskey' => sesskey(), 'id' => $issuer->get('id')]);
$client = \core\oauth2\api::get_user_oauth_client($issuer, $returnurl);
$url = $client->get_login_url()->out(false);
if ($action === 'signup') {
    // Sign-up ends with email confirmation, often in another browser, so it cannot resume this request.
    // Remember where the learner was heading; the sign-up flow returns them here, signed in.
    setcookie('lil_wants', $wantsurl, ['expires' => time() + 86400, 'path' => '/', 'secure' => is_https(), 'httponly' => true, 'samesite' => 'Lax']);
    $parts = parse_url($url);
    // Go through authentik's cancel endpoint first: it drops any half-finished sign-up kept in the browser
    // (for example one abandoned at the code step), so "Create account" always starts clean.
    $url = $parts['scheme'] . '://' . $parts['host'] . '/flows/-/cancel/?next=' . rawurlencode('/if/flow/lil-learner-signup/');
}
redirect($url);
