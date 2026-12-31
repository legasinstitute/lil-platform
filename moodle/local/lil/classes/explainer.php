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

    /**
     * The bar at the bottom of every step.
     * - A step that the learner ticks off (the computer setup): "Next" ticks it off first and goes on when Moodle has stored it.
     * - A check that is not passed or a task that is not handed in: "Next" says so here, instead of ending at a page "Not available".
     * - A locked page: a clear sentence and a button lead back to the step that is still open.
     */
    public static function guide_next(\core\hook\output\before_footer_html_generation $hook): void {
        global $PAGE, $CFG, $USER;
        if (empty($PAGE->course->id) || $PAGE->course->id == SITEID || !isloggedin() || isguestuser()) {
            return;
        }
        $say = '';
        if ($PAGE->cm && !has_capability('moodle/course:ignoreavailabilityrestrictions', $PAGE->context)) {
            require_once($CFG->libdir . '/completionlib.php');
            $info = new \completion_info($PAGE->course);
            if ($info->is_enabled($PAGE->cm) == COMPLETION_TRACKING_AUTOMATIC
                    && !in_array((int) $info->get_data($PAGE->cm, false, $USER->id)->completionstate, [COMPLETION_COMPLETE, COMPLETION_COMPLETE_PASS], true)) {
                $say = ['quiz' => 'Pass this check first. You need 70 percent, and you can try as often as you like. Then the next step opens.',
                    'assign' => 'Finish this task first: hand in your work, or paste your task code. Then the next step opens.'][$PAGE->cm->modname] ?? '';
            }
        }
        $say = json_encode($say, JSON_HEX_TAG | JSON_HEX_AMP);
        $hook->add_html(<<<HTML
<script>
(function (say) {
    function note(words, href, label) {
        var main = document.querySelector('[role="main"]') || document.querySelector('#region-main');
        if (!main) { return; }
        var box = document.querySelector('.lil-next-note');
        if (!box) {
            box = document.createElement('div');
            box.className = 'alert alert-info lil-next-note';
            box.setAttribute('role', 'status');
            box.tabIndex = -1;
            main.prepend(box);
            var text = document.createElement('p');
            text.textContent = words;
            text.className = href ? '' : 'mb-0';
            box.append(text);
            if (href) {
                var go = document.createElement('a');
                go.className = 'btn btn-primary';
                go.href = href;
                go.textContent = label;
                box.append(go);
            }
        }
        return box;
    }
    document.addEventListener('click', function (e) {
        var next = e.target.closest ? e.target.closest('.course-linear-navigation a[href$="/next"]') : null;
        if (!next || e.ctrlKey || e.metaKey || e.shiftKey || e.button) { return; }
        var open = document.querySelector('.course-linear-navigation [data-toggletype="manual:mark-done"]');
        if (say && !open) {
            e.preventDefault();
            var box = note(say);
            if (box) { box.scrollIntoView({block: 'center'}); box.focus({preventScroll: true}); }
            return;
        }
        if (!open) { return; }
        e.preventDefault();
        next.setAttribute('aria-busy', 'true');
        open.click();
        var tries = 0, wait = setInterval(function () {
            if (document.querySelector('.course-linear-navigation [data-toggletype="manual:undo"]') || ++tries > 80) {
                clearInterval(wait);
                window.location.href = next.href;
            }
        }, 100);
    }, true);
    document.addEventListener('DOMContentLoaded', function () {
        if (!/\/course\/cms\/\d+\/restricted\/?$/.test(window.location.pathname)) { return; }
        var back = document.querySelector('.course-linear-navigation a[href$="/previous"]');
        if (back) { note('A step before this one is still open. Finish it, and this page unlocks by itself.', back.href, 'Go to the step before'); }
    });
})($say);
</script>
HTML);
    }
}
