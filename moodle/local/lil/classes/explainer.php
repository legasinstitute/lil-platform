<?php
namespace local_lil;

/** Interactive pictures inside lessons (legasinstitute.com/explainers/). */
class explainer {
    /** Lesson pages only: give each frame the height its page reports. Without this script the frame keeps its CSS height and scrolls. */
    public static function resize_frames(\core\hook\output\before_footer_html_generation $hook): void {
        global $PAGE;
        if ($PAGE->pagetype !== 'mod-page-view') {
            return;
        }
        $hook->add_html(<<<'HTML'
<script>
window.addEventListener('message', function (e) {
    if (e.origin !== 'https://legasinstitute.com' || !e.data || e.data.lil !== 'height') { return; }
    var h = Math.round(Number(e.data.h));
    if (!(h > 200 && h < 6000)) { return; }
    document.querySelectorAll('.lil-explainer iframe').forEach(function (f) {
        if (f.contentWindow === e.source) { f.style.height = h + 'px'; }
    });
});
</script>
HTML);
    }
}
