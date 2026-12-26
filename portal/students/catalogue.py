"""Course catalogue (built from content/ at image build time) and simple, explainable recommendations."""
import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def _data():
    try:
        data = json.loads(settings.COURSES_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"courses": [], "paths": []}
    if isinstance(data, list):  # catalogue built before paths existed
        data = {"courses": data, "paths": []}
    for c in data["courses"]:
        c["summary"] = summary(c)
    return data


def courses():
    return _data()["courses"]


def task_check(task_idnumber):
    """lil-check check name for a Moodle Task step idnumber, or None for evidence tasks."""
    return _data().get("tasks", {}).get(task_idnumber)


def work(task_idnumber):
    """The brief, questions (with guidance for tutors) and rubric of an evidence task, or {}."""
    return _data().get("work", {}).get(task_idnumber, {})


def all_paths():
    return _data()["paths"]


def path_by_id(path_id):
    return next((p for p in all_paths() if p["id"] == path_id), None)


def paths_for_course(course_id):
    return [p for p in all_paths() if course_id in p["courses"]]


def by_id(course_id):
    return next((c for c in courses() if c["id"] == course_id), None)


# Interest keywords -> career paths. Kept deliberately simple so a learner can see why something was suggested.
INTEREST_MAP = {
    "security": ["security-operations", "grc-privacy"],
    "cyber": ["security-operations", "grc-privacy"],
    "soc": ["security-operations"],
    "data": ["data-analysis"],
    "ai": ["data-analysis"],
    "support": ["it-support"],
    "network": ["it-support"],
    "hardware": ["it-support"],
    "privacy": ["grc-privacy"],
    "compliance": ["grc-privacy"],
    "audit": ["grc-privacy"],
    "risk": ["grc-privacy"],
    "programming": ["security-operations"],
    "business": ["data-analysis"],
}


def summary(course, words=26):
    """The course's opening sentences, cut at a sentence end (never mid-word with '...')."""
    text = " ".join((course.get("story") or "").split())
    out = ""
    for sentence in text.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|"):
        if out and len((out + " " + sentence).split()) > words:
            break
        out = (out + " " + sentence).strip()
    return out


def recommend_paths(student, joined=()):
    """[(path, reason)] for open career paths the learner has not joined, best first."""
    picks = []

    def add(pid, why):
        p = path_by_id(pid)
        if p and p["status"] == "open" and pid not in joined and pid not in [x[0]["id"] for x in picks]:
            picks.append((p, why))

    for word, pids in INTEREST_MAP.items():
        if word in (student.interests or "").lower():
            for pid in pids:
                add(pid, f"You said you are interested in {word}.")
    if student.goal in ("first_job", "switch"):
        add("it-support", "IT Support is the most common first job in tech.")
        add("data-analysis", "Data skills are in demand in almost every organisation.")
    if student.goal in ("grow", "business"):
        add("data-analysis", "Make better decisions with your organisation's data.")
    add("security-operations", "LIL's flagship path, for defenders.")
    add("it-support", "A practical first role in tech.")
    add("data-analysis", "Useful in any organisation.")
    add("grc-privacy", "Security careers without heavy coding.")
    return picks[:4]
