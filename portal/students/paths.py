"""Learning paths: everyone starts with the Foundations path; the rest unlocks when it is complete.

Foundations courses can be taken in any order. Other courses need all Foundations courses completed
(or a staff-verified exemption for prior learning) plus their own prerequisite (e.g. Computing Core
before Security Operations). Completion comes from Moodle (all activities done)."""
from . import catalogue


def foundations():
    return [c for c in catalogue.courses() if c.get("level") == "Foundations"]


def completed_ids(student):
    return set(student.enrolments.filter(completed_at__isnull=False).values_list("course_id", flat=True))


def foundations_done(student, done=None):
    done = completed_ids(student) if done is None else done
    return student.foundations_exempt or all(c["id"] in done for c in foundations())


def can_start(student, course_id, done=None):
    """(allowed, reason). The reason is written for the learner."""
    c = catalogue.by_id(course_id)
    if not c:
        return False, "This course does not exist."
    if c.get("level") == "Foundations":
        return True, ""
    done = completed_ids(student) if done is None else done
    if not foundations_done(student, done):
        left = [f["title"] for f in foundations() if f["id"] not in done]
        return False, "Finish the Foundations path first. Still to complete: " + ", ".join(left) + "."
    req = c.get("requires")
    if req and req not in done and not catalogue.by_id(req).get("level") == "Foundations":
        return False, f"Complete {catalogue.by_id(req)['title']} first."
    return True, ""
