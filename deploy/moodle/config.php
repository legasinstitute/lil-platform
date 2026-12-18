<?php
// LIL Moodle configuration. All values come from the environment (see deploy/.env.example); no secrets in this file.
unset($CFG);
global $CFG;
$CFG = new stdClass();

$env = static function (string $name, ?string $default = null): string {
    $v = getenv($name);
    if ($v === false || $v === '') {
        if ($default === null) {
            fwrite(STDERR, "Missing environment variable $name\n");
            exit(1);
        }
        return $default;
    }
    return $v;
};

$CFG->dbtype    = 'pgsql';
$CFG->dblibrary = 'native';
$CFG->dbhost    = $env('MOODLE_DB_HOST', 'postgres');
$CFG->dbname    = $env('MOODLE_DB_NAME', 'moodle');
$CFG->dbuser    = $env('MOODLE_DB_USER', 'moodle');
$CFG->dbpass    = $env('MOODLE_DB_PASS');
$CFG->prefix    = 'mdl_';
$CFG->dboptions = ['dbpersist' => false, 'dbport' => 5432];

$CFG->wwwroot   = $env('MOODLE_WWWROOT');
$CFG->dataroot  = '/var/moodledata';
$CFG->admin     = 'admin';
$CFG->directorypermissions = 02770;

// TLS ends at Cloudflare; the site is always served over HTTPS in production.
$CFG->sslproxy  = $env('MOODLE_SSLPROXY', 'false') === 'true';

$CFG->theme = 'lil';
$CFG->preventexecpath = true;
$CFG->disableupdatenotifications = true;
$CFG->disableupdateautodeploy = true;

$smtphost = getenv('MOODLE_SMTP_HOST');
if ($smtphost) {
    $CFG->smtphosts    = $smtphost;
    $CFG->smtpsecure   = 'tls';
    $CFG->smtpauthtype = 'LOGIN';
    $CFG->smtpuser     = $env('MOODLE_SMTP_USER');
    $CFG->smtppass     = $env('MOODLE_SMTP_PASS');
    $CFG->noreplyaddress = $env('MOODLE_NOREPLY', 'noreply@legasinstitute.com');
}

require_once(__DIR__ . '/lib/setup.php');
