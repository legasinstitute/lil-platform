<?php
// LIL: end the Moodle session as part of "Log out everywhere", then continue to the LIL account logout.
// /lil/logout.php?return=<https://id.legasinstitute.com/...>   (only the LIL account address is accepted)
require_once(__DIR__ . '/../../config.php');

$return = optional_param('return', '', PARAM_URL);
$idp = 'https://id.legasinstitute.com/';
$portal = (getenv('PORTAL_PUBLIC_URL') ?: 'https://my.legasinstitute.com') . '/';
if (isloggedin()) {
    require_logout();
}
redirect(strpos($return, $idp) === 0 ? $return : $portal);
