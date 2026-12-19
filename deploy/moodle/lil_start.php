<?php
// LIL: one-click entry for learners. /lil/start.php           -> sign in with the LIL account
//                                    /lil/start.php?action=signup -> create a LIL account, then come straight back signed in
// Optional wantsurl (a local Moodle URL) says where to land afterwards, e.g. a course page.
require_once(__DIR__ . '/../../config.php');

$action = optional_param('action', 'login', PARAM_ALPHA);
$wantsurl = optional_param('wantsurl', '/my/courses.php', PARAM_LOCALURL);
$PAGE->set_context(context_system::instance());
$PAGE->set_url(new moodle_url('/lil/start.php', ['action' => $action]));

if (isloggedin() && !isguestuser()) {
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
    // Start on the sign-up page; when it finishes, authentik continues the sign-in request back to Moodle.
    $parts = parse_url($url);
    $idp = $parts['scheme'] . '://' . $parts['host'];
    $url = $idp . '/if/flow/lil-learner-signup/?next=' . rawurlencode($parts['path'] . '?' . $parts['query']);
}
redirect($url);
