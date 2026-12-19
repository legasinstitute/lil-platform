"""Course catalogue (built from content/ at image build time) and simple, explainable recommendations."""
import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def courses():
    try:
        return json.loads(settings.COURSES_FILE.read_text(encoding="utf-8"))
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


def recommend(student, enrolled_ids=(), has_documents=False):
    """Return [(course, reason)], best first, excluding courses already started."""
    picks = []

    def add(cid, why):
        c = by_id(cid)
        if c and cid not in enrolled_ids and cid not in [p[0]["id"] for p in picks]:
            picks.append((c, why))

    level = student.education_level or ""
    if level in BEGINNER and not has_documents:
        add("digital-essentials", "A strong start: the everyday computer skills every other course builds on.")
        add("online-safety", "Stay safe online from day one.")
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
    if level in ("diploma", "bachelor", "postgrad") or has_documents:
        add("computing-core", "Your previous study lets you go straight to the core of computing.")
        add("grc-privacy", "Governance, risk and privacy suits people with study or work experience.")
    add("ai-for-everyone", "Open to everyone and useful in any job.")
    add("digital-essentials", "The foundation for every LIL path.")
    return picks[:4]
