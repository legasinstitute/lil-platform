<?php
// LIL: configure Moodle sign-in through authentik (OpenID Connect) without network discovery.
// Usage: php admin/cli/lil_oauth2.php --idp=https://id.legasinstitute.com < secretfile
define('CLI_SCRIPT', true);
require(__DIR__ . '/../../config.php');
require_once($CFG->libdir . '/clilib.php');

[$opts] = cli_get_params(['idp' => '', 'clientid' => 'lil-moodle', 'app' => 'lil-learn']);
$idp = rtrim($opts['idp'], '/');
$secret = trim(stream_get_contents(STDIN));
if ($idp === '' || $secret === '') {
    cli_error('Need --idp and the client secret on standard input.');
}
\core\session\manager::set_user(get_admin());

$issuer = null;
foreach (\core\oauth2\api::get_all_issuers(true) as $i) {
    if ($i->get('name') === 'LIL account') {
        $issuer = $i;
    }
}
if (!$issuer) {
    // Created without a base URL so Moodle does not try network discovery; endpoints are set below.
    $issuer = new \core\oauth2\issuer(0, (object) ['name' => 'LIL account', 'image' => 'https://legasinstitute.com/favicon.svg',
        'clientid' => $opts['clientid'], 'clientsecret' => $secret]);
    $issuer->create();
}
$issuer->set('image', 'https://legasinstitute.com/favicon.svg');
$issuer->set('clientid', $opts['clientid']);
$issuer->set('clientsecret', $secret);
$issuer->set('baseurl', "$idp/application/o/{$opts['app']}/");
$issuer->set('loginscopes', 'openid profile email lil_names');
$issuer->set('loginscopesoffline', 'openid profile email lil_names offline_access');
$issuer->set('showonloginpage', \core\oauth2\issuer::EVERYWHERE);
$issuer->set('loginpagename', 'Sign in with your LIL account');
$issuer->set('requireconfirmation', 0);
$issuer->set('enabled', 1);
$issuer->update();

$endpoints = [
    'authorization_endpoint' => "$idp/application/o/authorize/",
    'token_endpoint' => "$idp/application/o/token/",
    'userinfo_endpoint' => "$idp/application/o/userinfo/",
    'end_session_endpoint' => "$idp/application/o/{$opts['app']}/end-session/",
];
foreach (\core\oauth2\endpoint::get_records(['issuerid' => $issuer->get('id')]) as $e) {
    $e->delete();
}
foreach ($endpoints as $name => $url) {
    (new \core\oauth2\endpoint(0, (object) ['issuerid' => $issuer->get('id'), 'name' => $name, 'url' => $url]))->create();
}
foreach (\core\oauth2\user_field_mapping::get_records(['issuerid' => $issuer->get('id')]) as $m) {
    $m->delete();
}
foreach (['given_name' => 'firstname', 'family_name' => 'lastname', 'email' => 'email'] as $ext => $int) {
    (new \core\oauth2\user_field_mapping(0, (object) ['issuerid' => $issuer->get('id'), 'externalfield' => $ext, 'internalfield' => $int]))->create();
}

// Enable the OAuth 2 authentication plugin; Moodle accounts are created on first sign-in.
$auths = array_filter(explode(',', $CFG->auth ?? ''));
if (!in_array('oauth2', $auths)) {
    $auths[] = 'oauth2';
    set_config('auth', implode(',', $auths));
}
set_config('authpreventaccountcreation', 0);
set_config('registerauth', '');
cli_writeln('LIL account sign-in configured: issuer ' . $issuer->get('id') . ', available for login: ' . ($issuer->is_available_for_login() ? 'yes' : 'no'));
