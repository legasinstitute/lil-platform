<?php
// LIL: the portal fetches a handed-in file, or records a tutor's decision, server to server inside Docker.
// Needs the shared key and is never answered through the public address (Cloudflare adds CF-Connecting-IP to every visit).
// GET  /lil/work.php?submission=ID&file=ID          -> the file
// POST /lil/work.php  {op: enrol|unenrol|forget, email, course}       -> the same answer
// POST /lil/work.php  {submission, result: passed|revise, feedback}  -> {"ok": true} or {"ok": false, "error": "..."}
define('NO_MOODLE_COOKIES', true);
define('NO_DEBUG_DISPLAY', true);
$key = getenv('PORTAL_INTERNAL_KEY') ?: '';
if ($key === '' || isset($_SERVER['HTTP_CF_CONNECTING_IP']) || !hash_equals($key, (string) ($_SERVER['HTTP_X_LIL_KEY'] ?? ''))) {
    http_response_code(404);
    exit;
}
require_once(__DIR__ . '/../../config.php');
require_once($CFG->dirroot . '/local/lil/lib.php');
require_once($CFG->libdir . '/filelib.php');

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    header('Content-Type: application/json');
    $in = json_decode((string) file_get_contents('php://input'), true);
    if (is_array($in) && isset($in['op'])) {
        try {
            $why = local_lil_account_change((string) $in['op'], (string) ($in['email'] ?? ''), (string) ($in['course'] ?? ''));
        } catch (Throwable $e) {
            error_log('[lil] account change failed: ' . $e->getMessage());
            $why = 'Moodle could not make the change.';
        }
        http_response_code($why === '' ? 200 : 409);
        echo json_encode($why === '' ? ['ok' => true] : ['ok' => false, 'error' => $why]);
        exit;
    }
    $result = is_array($in) ? (string) ($in['result'] ?? '') : '';
    if (!in_array($result, ['passed', 'revise'], true)) {
        http_response_code(400);
        echo json_encode(['ok' => false, 'error' => 'result must be passed or revise']);
        exit;
    }
    try {
        $why = local_lil_grade_work((int) ($in['submission'] ?? 0), $result, core_text::substr((string) ($in['feedback'] ?? ''), 0, 10000));
    } catch (Throwable $e) {
        error_log('[lil] marking failed: ' . $e->getMessage());
        $why = 'Moodle could not store the mark.';
    }
    http_response_code($why === '' ? 200 : 409);
    echo json_encode($why === '' ? ['ok' => true] : ['ok' => false, 'error' => $why]);
    exit;
}
$file = get_file_storage()->get_file_by_id(required_param('file', PARAM_INT));
if (!$file || $file->is_directory() || $file->get_component() !== 'assignsubmission_file' || $file->get_filearea() !== 'submission_files'
        || (int) $file->get_itemid() !== required_param('submission', PARAM_INT)) {
    http_response_code(404);
    exit;
}
send_stored_file($file, 0, 0, true);
