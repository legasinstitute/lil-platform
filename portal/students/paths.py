"""Learning paths. Every course belongs to a path; learners join paths and take each path's courses in order.

Everyone is in the Foundations path. Career paths can be joined at any time, but their courses open only
when the Foundations path is complete (or a staff-verified exemption for prior learning is recorded).
Inside a path, each course opens when the one before it is complete. A course shared by several paths
(Computing Core) counts in all of them once completed. Completion comes from Moodle (all activities done)."""
from . import catalogue

FOUNDATIONS = "foundations"


def foundations():
    p = catalogue.path_by_id(FOUNDATIONS)
    return [c for c in (catalogue.by_id(i) for i in (p["courses"] if p else [])) if c]


def completed_ids(student):
    return set(student.enrolments.filter(completed_at__isnull=False).values_list("course_id", flat=True))


def joined_ids(student):
    return {FOUNDATIONS} | set(student.path_enrolments.values_list("path_id", flat=True))


def foundations_done(student, done=None):
    done = completed_ids(student) if done is None else done
    return student.foundations_exempt or all(c["id"] in done for c in foundations())


def path_state(student, p, done=None):
    """(allowed, reason, next_course_id) for one path. Reason is written for the learner."""
    done = completed_ids(student) if done is None else done
    if p["status"] != "open":
        return False, "This path is being written and is not open yet.", None
    if p["id"] != FOUNDATIONS and not foundations_done(student, done):
        left = [c["title"] for c in foundations() if c["id"] not in done]
        return False, "Finish the Foundations path first. Still to complete: " + ", ".join(left) + ".", None
    nxt = next((cid for cid in p["courses"] if cid not in done), None)
    return True, "", nxt


def course_state_in_path(student, p, course_id, done=None):
    """(allowed, reason) for starting course_id as part of path p."""
    done = completed_ids(student) if done is None else done
    ok, why, _ = path_state(student, p, done)
    if not ok:
        return False, why
    if course_id not in p["courses"]:
        return False, "This course is not part of that path."
    if student.foundations_exempt and p["id"] == FOUNDATIONS:
        return True, ""
    for cid in p["courses"][: p["courses"].index(course_id)]:
        if cid not in done:
            return False, f"Complete {catalogue.by_id(cid)['title']} first: courses in a path are taken in order."
    return True, ""


def can_start(student, course_id, done=None):
    """(allowed, reason) for starting a course, through any path the learner has joined."""
    if not catalogue.by_id(course_id):
        return False, "This course does not exist."
    done = completed_ids(student) if done is None else done
    joined = joined_ids(student)
    containing = catalogue.paths_for_course(course_id)
    if not containing:
        return False, "This course is not part of any path."
    mine = [p for p in containing if p["id"] in joined]
    if not mine:
        names = " or ".join(p["title"] for p in containing)
        return False, f"Join the {names} path to take this course."
    reasons = []
    for p in mine:
        ok, why = course_state_in_path(student, p, course_id, done)
        if ok:
            return True, ""
        reasons.append(why)
    return False, reasons[0]


def rows(student, p, done=None, started=None):
    """Course rows of one path for templates: course, enrolment, state (done, doing, next, locked), reason."""
    done = completed_ids(student) if done is None else done
    started = {e.course_id: e for e in student.enrolments.all()} if started is None else started
    out = []
    for cid in p["courses"]:
        c = catalogue.by_id(cid)
        e = started.get(cid)
        ok, why = course_state_in_path(student, p, cid, done)
        state = "done" if cid in done else "doing" if e else "next" if ok else "locked"
        out.append({"c": c, "e": e, "state": state, "why": "" if ok or e else why})
    return out
