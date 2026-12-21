"""Course catalogue (built from content/ at image build time) and simple, explainable recommendations."""
import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def courses():
    try:
        data = json.loads(settings.COURSES_FILE.read_text(encoding="utf-8"))
        for c in data:
            c["summary"] = summary(c)
        return data
    except FileNotFoundError:
        return []


def by_id(course_id):
    return next((c for c in courses() if c["id"] == course_id), None)


# Interest keywords -> courses. Kept deliberately simple so a learner can see why something was suggested.
INTEREST_MAP = {
    "security": ["online-safety", "security-operations", "grc-privacy"],
    "cyber": ["online-safety", "security-operations", "grc-privacy"],
    "data": ["data-analysis", "productivity-office"],
    "ai": ["ai-for-everyone", "data-analysis"],
    "office": ["productivity-office"],
    "support": ["it-support"],
    "network": ["it-support", "computing-core"],
    "programming": ["computing-core"],
    "coding": ["computing-core"],
    "privacy": ["grc-privacy"],
    "compliance": ["grc-privacy"],
    "business": ["productivity-office", "ai-for-everyone", "data-analysis"],
}
BEGINNER = ["primary", "jss", "sss", "vocational", "other", ""]


ADVANCED = ["diploma", "bachelor", "postgrad"]


def summary(course, words=26):
    """The course's opening sentences, cut at a sentence end (never mid-word with '...')."""
    text = " ".join((course.get("story") or "").split())
    out = ""
    for sentence in text.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|"):
        if out and len((out + " " + sentence).split()) > words:
            break
        out = (out + " " + sentence).strip()
    return out


def recommend(student, enrolled_ids=(), has_documents=False, foundations_done=True):
    """Return [(course, reason)], best first, excluding courses already started.

    A course with a prerequisite is only suggested once the learner has started that prerequisite (or, for
    Digital Essentials, has a diploma or degree or has added documents). Otherwise the prerequisite is suggested,
    with the reason naming what it opens."""
    picks = []
    started = set(enrolled_ids)
    experienced = (student.education_level or "") in ADVANCED or has_documents

    def ready(c):
        req = c.get("requires")
        return not req or req in started or (req == "digital-essentials" and experienced)

    def add(cid, why):
        c = by_id(cid)
        if not c or cid in started or cid in [p[0]["id"] for p in picks]:
            return
        if ready(c):
            picks.append((c, why))
        else:
            first = by_id(c["requires"])
            if first:
                add(first["id"], f"Start here: it opens {c['title']}" + (f" ({why[0].lower() + why[1:].rstrip('.')})." if why else "."))

    if not foundations_done:
        # The Foundations path comes first for everyone: suggest the next Foundations courses, Digital Essentials first.
        order = ["digital-essentials", "online-safety", "productivity-office", "ai-for-everyone"]
        whys = {"digital-essentials": "Start here: the everyday computer skills every other course builds on.",
                "online-safety": "Part of the Foundations path: stay safe online from day one.",
                "productivity-office": "Part of the Foundations path: documents, spreadsheets and email for work.",
                "ai-for-everyone": "Part of the Foundations path: use AI tools safely and well."}
        for cid in order:
            if cid not in started:
                c = by_id(cid)
                if c:
                    picks.append((c, whys[cid]))
        return picks[:4]
    level = student.education_level or ""
    if level in BEGINNER and not has_documents:
        add("digital-essentials", "A strong start: the everyday computer skills every other course builds on.")
    for word, cids in INTEREST_MAP.items():
        if word in (student.interests or "").lower():
            for cid in cids:
                add(cid, f"You said you are interested in {word}.")
    goal = student.goal
    if goal in ("first_job", "switch"):
        add("it-support", "IT Support is the most common first job in tech.")
        add("data-analysis", "Data skills are in demand in almost every organisation.")
    if goal == "grow":
        add("productivity-office", "Work faster with documents, spreadsheets and email.")
        add("ai-for-everyone", "Use AI tools safely and well at work.")
    if goal == "business":
        add("productivity-office", "Run your business paperwork and accounts with confidence.")
        add("ai-for-everyone", "Save time with AI, safely.")
    if experienced:
        add("computing-core", "Your previous study lets you go straight to the core of computing.")
    add("online-safety", "Stay safe online: useful for everyone.")
    add("ai-for-everyone", "Open to everyone and useful in any job.")
    add("productivity-office", "Everyday office skills employers ask for.")
    return picks[:4]
