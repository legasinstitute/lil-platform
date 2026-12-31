"""Everything about learning: learners, marking, questions, documents, cohorts, tutors, events, announcements.

What is shown comes live from the learning system (`portal_client`), and each change goes there at once (`changes`).
A person whose permission is limited to some courses sees and changes only those.
"""
from __future__ import annotations

import re

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from . import academics, changes, perms, portal_client, web
from .portal_client import PortalRefused, PortalUnavailable

PAGE = 50
AWAY = "The learning system does not answer right now. Nothing was changed."


def _send(request, area, action, target, after):
    """One change on the learning system. Returns the record; its status says whether it happened."""
    return changes.apply_change(request.person.email, area, action, "portal", target=str(target),
                                after={**after, "by": request.person.email}, ip=web.ip(request))


def _tell(request, cr, done: str) -> bool:
    if cr.status == "applied":
        messages.success(request, done)
        return True
    messages.error(request, f"Not done: {cr.error or cr.status}")
    return False


def _list(request, perm, path, key, page=1, **params):
    """One page of a live list: (rows, total, offline). Empty for a person whose limit reaches nobody."""
    limit = web.reach(request.person, perm)
    if limit is None:
        return [], 0, False
    try:
        data = portal_client.get(path, limit=PAGE, offset=(page - 1) * PAGE, **limit, **params)
    except PortalUnavailable:
        return [], 0, True
    return data.get(key, []), data.get("total", 0), False


def _paging(page, total):
    return {"page": page, "total": total, "has_prev": page > 1, "has_next": page * PAGE < total}


# ---------- learners ----------
@perms.require("learners.view")
@require_GET
def learners_list(request):
    web.log(request, "learners.view", "list")
    q, page = (request.GET.get("q") or "").strip()[:200], web.page_number(request)
    rows, total, offline = _list(request, "learners.view", "learners", "learners", page, q=q)
    return render(request, "console/learners.html", {"learners": rows, "q": q, "offline": offline, **_paging(page, total),
                                                     "may_export": perms.has_perm(request.person, "learners.export")})


@perms.require("learners.export")
@require_GET
def learners_export(request):
    limit, rows = web.reach(request.person, "learners.export"), []
    try:
        while limit is not None:
            data = portal_client.get("learners", limit=200, offset=len(rows), **limit)
            rows += data["learners"]
            if len(rows) >= data["total"] or not data["learners"]:
                break
    except PortalUnavailable as exc:
        messages.error(request, f"The list could not be made: {exc}")
        return redirect("learners" if perms.has_perm(request.person, "learners.view") else "dashboard")
    web.log(request, "learners.export", "list", {"rows": len(rows)})
    return web.csv_file("LIL-learners", ["Student number", "Name", "Email", "Country", "City", "Enrolled on", "Courses", "Finished", "Cohort"], (
        [s["student_number"], s["name"], s["email"], s["country"], s["city"], (s["joined"] or "")[:10], s["courses_enrolled"], s["courses_complete"], s["cohort"]] for s in rows))


def _in_reach(request, learner, perm):
    """A person whose permission is limited to some courses only reaches the learners of those courses."""
    allowed = perms.courses_for(request.person, perm)
    return allowed is None or any(e.get("course") in allowed for e in learner.get("enrolments", []))


@perms.require("learners.view")
@require_GET
def learner_detail(request, number):
    try:
        data = portal_client.learner(number)
    except PortalUnavailable:
        return render(request, "console/learner.html", {"offline": True, "number": number})
    if not data.get("found") or not _in_reach(request, data, "learners.view"):
        raise Http404
    web.log(request, "learners.view", number)
    me = request.person
    allowed = perms.courses_for(me, "learners.courses") if perms.has_perm(me, "learners.courses") else set()
    on = {e["course"] for e in data["enrolments"]}
    mine = [(i, t) for i, t in web.course_list() if allowed is None or i in allowed]
    return render(request, "console/learner.html", {
        "L": data, "number": number, "may_exempt": perms.has_perm(me, "learners.exempt"), "may_certificates": perms.has_perm(me, "learners.certificates"),
        "may_documents": perms.has_perm(me, "documents.view"), "may_delete": perms.has_perm(me, "learners.delete"),
        "give": [c for c in mine if c[0] not in on], "take": [(e["course"], e["title"]) for e in data["enrolments"] if not e["complete"] and e["course"] in dict(mine)]})


@perms.require("learners.exempt")
@require_POST
def learner_exempt(request, number):
    on = request.POST.get("exempt") == "1"
    _tell(request, _send(request, "learners", "set_exempt", number, {"number": number, "exempt": on}),
          f"{number} may now start any course without Foundations." if on else f"{number} starts with Foundations again.")
    return redirect("learner_detail", number=number)


@perms.require("learners.courses")
@require_POST
def learner_course(request, number):
    """Give a course or take it away, on Moodle and in the learner's account in one step."""
    on, course = request.POST.get("action") == "give", web.field(request, "course", 80)
    allowed = perms.courses_for(request.person, "learners.courses")
    if course not in academics.courses():
        messages.error(request, "Choose a course.")
        return redirect("learner_detail", number=number)
    if allowed is not None and course not in allowed:
        raise Http404
    _tell(request, _send(request, "learners", "course", f"{number}:{course}", {"number": number, "course": course, "on": on}),
          f"{web.course_name(course)} is {'open for' if on else 'taken away from'} {number}, here and on Moodle.")
    return redirect("learner_detail", number=number)


@perms.require("learners.certificates")
@require_POST
def learner_certificate(request, number):
    code, revoke, reason = web.field(request, "code", 40), request.POST.get("action") == "revoke", web.field(request, "reason", 200)
    if revoke and not reason:
        messages.error(request, "Give the reason. Anyone who checks the certificate sees it.")
        return redirect("learner_detail", number=number)
    _tell(request, _send(request, "learners", "certificate", code, {"code": code, "revoke": revoke, "reason": reason}),
          f"Certificate {code} is {'withdrawn. The public check page says so from now on' if revoke else 'valid again'}.")
    return redirect("learner_detail", number=number)


@perms.require("learners.delete")
@require_GET
def removals(request):
    web.log(request, "learners.removals", "list")
    try:
        data, offline = portal_client.get("removals"), False
    except PortalUnavailable:
        data, offline = {}, True
    return render(request, "console/removals.html", {"requests": data.get("requests", []), "waiting": data.get("signin_waiting", 0), "offline": offline})


@perms.require("learners.delete")
@require_POST
def learner_remove(request, number):
    keep = request.POST.get("action") == "keep"
    if not keep and web.field(request, "confirm", 40).upper() != number.upper():
        messages.error(request, "Type the student number to confirm. Nothing was deleted.")
        return redirect("removals")
    _tell(request, _send(request, "learners", "remove", number, {"number": number, "keep": keep}),
          f"The request is closed and {number} keeps the account." if keep else f"The account of {number} is deleted, with its files and Moodle work. Certificates stay valid. The sign-in account goes within ten minutes.")
    return redirect("removals")


# ---------- marking ----------
WORK_STATES = [("submitted", "To mark"), ("revise", "More work needed"), ("passed", "Passed")]


@perms.require("learners.view")
@require_GET
def grading_queue(request):
    web.log(request, "learners.view", "marking")
    status = request.GET.get("status", "submitted")
    status, page = status if status in dict(WORK_STATES) else "submitted", web.page_number(request)
    rows, total, offline = _list(request, "learners.view", "submissions", "submissions", page, status=status)
    return render(request, "console/grading.html", {"subs": rows, "status": status, "states": WORK_STATES, "offline": offline, **_paging(page, total)})


def _work(request, sub_id, perm):
    """One piece of work this person may see, or 404. A tutor for one course cannot open another course's work by its number."""
    try:
        sub = portal_client.submission(sub_id)
    except PortalRefused as exc:
        raise Http404 from exc
    allowed = perms.courses_for(request.person, perm)
    if allowed is not None and sub.get("course") not in allowed:
        raise Http404
    return sub


@perms.require("learners.view")
@require_GET
def grading_detail(request, sub_id):
    try:
        sub = _work(request, sub_id, "learners.view")
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("grading")
    web.log(request, "learners.view", f"work:{sub_id}", {"learner": sub.get("student_number")})
    return _work_page(request, sub)


def _work_page(request, sub, typed="", status=200):
    may = perms.courses_for(request.person, "learners.edit") if perms.has_perm(request.person, "learners.edit") else set()
    return render(request, "console/grading_detail.html", status=status, context={
        "s": sub, "typed": typed, "may_grade": sub.get("status") == "submitted" and (may is None or sub.get("course") in may)})


@perms.require("learners.view")
@require_GET
def grading_file(request, sub_id, file_id):
    try:
        sub = _work(request, sub_id, "learners.view")
        f = next((f for f in sub.get("files", []) if f.get("id") == file_id), None)
        if not f:
            raise Http404
        data = portal_client.submission_file(sub_id, file_id)
    except PortalUnavailable as exc:
        messages.error(request, f"The file could not be fetched: {exc}")
        return redirect("grading_detail", sub_id=sub_id)
    web.log(request, "learners.work_file", f"work:{sub_id}", {"file": f["name"]})
    return web.attachment(data, f["name"])


@perms.require("learners.edit")
@require_POST
def grade_submission(request, sub_id):
    result, notes = request.POST.get("result"), web.field(request, "notes", 10000)
    try:
        sub = _work(request, sub_id, "learners.edit")
    except PortalUnavailable:
        messages.error(request, "The learning system does not answer right now. Nothing was marked.")
        return redirect("grading")
    if result not in ("passed", "revise") or (result == "revise" and not notes):
        messages.error(request, "Write what the learner should improve, so they know what to do next." if result == "revise"
                       else "Choose Pass or Ask for more work.")
        return _work_page(request, sub, notes, 400)
    cr = _send(request, "learners", "submission_grade", sub_id, {"id": sub_id, "result": result, "notes": notes})
    if not _tell(request, cr, "Passed. The learner gets an email." if result == "passed" else "Sent back with your feedback. The learner gets an email."):
        return _work_page(request, sub, notes, 409)
    return redirect("grading")


# ---------- learners' questions ----------
HELP_STATES = [("open", "To answer"), ("answered", "Answered"), ("closed", "Closed")]


@perms.require("help.view")
@require_GET
def help_list(request):
    web.log(request, "help.view", "list")
    status = request.GET.get("status", "open")
    status, page = status if status in dict(HELP_STATES) else "open", web.page_number(request)
    rows, total, offline = _list(request, "help.view", "help", "threads", page, status=status)
    return render(request, "console/help.html", {"threads": rows, "status": status, "states": HELP_STATES, "offline": offline, **_paging(page, total)})


def _thread(request, pk, perm):
    try:
        t = portal_client.get("help/thread", id=pk)
    except PortalRefused as exc:
        raise Http404 from exc
    allowed = perms.courses_for(request.person, perm)
    if allowed is not None and t["course"] not in allowed:
        raise Http404
    return t


def _thread_page(request, t, typed="", status=200):
    may = perms.has_perm(request.person, "help.answer")
    allowed = perms.courses_for(request.person, "help.answer") if may else set()
    return render(request, "console/help_thread.html", {"t": t, "typed": typed, "may_answer": may and (allowed is None or t["course"] in allowed)}, status=status)


@perms.require("help.view")
@require_GET
def help_thread(request, pk):
    try:
        t = _thread(request, pk, "help.view")
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("help")
    web.log(request, "help.view", f"question:{pk}", {"learner": t["student_number"]})
    return _thread_page(request, t)


@perms.require("help.answer")
@require_POST
def help_reply(request, pk):
    body, close = web.field(request, "body", 10000), request.POST.get("action") == "close"
    try:
        t = _thread(request, pk, "help.answer")
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("help")
    if not body and not close:
        messages.error(request, "Write an answer.")
        return _thread_page(request, t, "", 400)
    cr = _send(request, "help", "help_reply", pk, {"id": pk, "body": body, "close": close, "name": request.person.name})
    if not _tell(request, cr, ("Question closed." if close else "Answer sent.") + (" The learner gets an email." if body else "")):
        return _thread_page(request, t, body, 409)
    return redirect("help")


# ---------- documents ----------
@perms.require("documents.view")
@require_GET
def documents(request):
    number = (request.GET.get("number") or "")[:40]
    status, page = "all" if request.GET.get("status") == "all" or number else "waiting", web.page_number(request)
    web.log(request, "documents.view", number or "list")
    rows, total, offline = _list(request, "documents.view", "documents", "documents", page, status=status, number=number)
    return render(request, "console/documents.html", {"documents": rows, "status": status, "number": number, "offline": offline, **_paging(page, total),
                                                      "may_verify": perms.has_perm(request.person, "documents.verify")})


def _document(request, pk, perm):
    try:
        d = portal_client.get("document", id=pk)
    except PortalRefused as exc:
        raise Http404 from exc
    allowed = perms.courses_for(request.person, perm)
    if allowed is not None and not allowed & set(d["courses"]):
        raise Http404
    return d


@perms.require("documents.view")
@require_GET
def document_file(request, pk):
    try:
        d = _document(request, pk, "documents.view")
        data = portal_client.get_file("document/file", id=pk, by=request.person.email)
    except PortalUnavailable as exc:
        messages.error(request, f"The document could not be fetched: {exc}")
        return redirect("documents")
    web.log(request, "documents.open", d["student_number"], {"document": pk})
    return web.attachment(data, d["file"])


@perms.require("documents.verify")
@require_POST
def document_verify(request, pk):
    on, back = request.POST.get("verified") == "1", "documents" if perms.has_perm(request.person, "documents.view") else "dashboard"
    try:
        d = _document(request, pk, "documents.verify")
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect(back)
    _tell(request, _send(request, "documents", "document_verify", pk, {"id": pk, "verified": on}),
          f"“{d['title']}” of {d['student']} is {'marked as checked' if on else 'back in the list to check'}.")
    return redirect(back)


# ---------- cohorts ----------
@perms.require("cohorts.view")
@require_GET
def cohorts_list(request):
    web.log(request, "cohorts.view", "list")
    try:
        rows, offline = portal_client.cohorts().get("cohorts", []), False
    except PortalUnavailable:
        rows, offline = [], True
    for c in rows:
        c["path"] = (academics.path_by_id(c["path_id"]) or {}).get("title", "") if c["path_id"] else ""
    return render(request, "console/cohorts.html", {"cohorts": rows, "offline": offline, "may_manage": perms.has_perm(request.person, "cohorts.manage")})


def _cohort(pk):
    try:
        return portal_client.get("cohort", id=pk)
    except PortalRefused as exc:
        raise Http404 from exc


@perms.require("cohorts.view")
@require_GET
def cohort_detail(request, pk):
    try:
        c = _cohort(pk)
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("cohorts")
    manage = perms.has_perm(request.person, "cohorts.manage")
    names = manage or (perms.has_perm(request.person, "learners.view") and perms.courses_for(request.person, "learners.view") is None)
    web.log(request, "cohorts.view", c["name"])
    return render(request, "console/cohort.html", {"c": c, "path": (academics.path_by_id(c["path_id"]) or {}).get("title", ""), "may_manage": manage, "names": names,
                                                   "open_learner": perms.has_perm(request.person, "learners.view")})


@perms.require("cohorts.manage")
def cohort_form(request, pk=None):
    if request.method == "POST":
        c = {k: web.field(request, k, n) for k, n in (("name", 200), ("path_id", 80), ("summary", 500), ("starts_on", 10), ("ends_on", 10))}
        c["active"] = request.POST.get("active") != "0"
        cr = _send(request, "cohorts", "cohort_save", c["name"] or "cohort", {**c, **({"id": pk} if pk else {})})
        if _tell(request, cr, f"Cohort {c['name']} saved."):
            new = (cr.after.get("_result") or {}).get("id") or pk
            return redirect("cohort_detail", pk=new) if new else redirect("cohorts")
        status = 400
    else:
        status = 200
        try:
            c = _cohort(pk) if pk else {"active": True}
        except PortalUnavailable:
            messages.error(request, AWAY)
            return redirect("cohorts")
    return render(request, "console/cohort_form.html", {"c": c, "pk": pk, "paths": web.path_list()}, status=status)


@perms.require("cohorts.manage")
@require_POST
def cohort_members(request, pk):
    remove, add = web.field(request, "remove", 40), [x for x in re.split(r"[\s,;]+", web.field(request, "add", 40000)) if x]
    if not remove and not add:
        messages.error(request, "Give at least one student number or email address.")
        return redirect("cohort_detail", pk=pk)
    cr = _send(request, "cohorts", "cohort_members", pk, {"id": pk, "add": add, "remove": remove})
    r = cr.after.get("_result") or {}
    n = r.get("added", 0)
    if _tell(request, cr, f"{remove} is not in this cohort any more." if remove else f"{n} learner{'' if n == 1 else 's'} added.") and r.get("unknown"):
        messages.warning(request, "No learner has these numbers or addresses: " + ", ".join(r["unknown"][:20]))
    return redirect("cohort_detail", pk=pk)


# ---------- tutors ----------
@perms.require("tutors.view")
@require_GET
def tutors_list(request):
    web.log(request, "tutors.view", "list")
    manage = perms.has_perm(request.person, "tutors.manage")
    try:
        tutors, offline = portal_client.tutors(include_inactive=manage).get("tutors", []), False
    except PortalUnavailable:
        tutors, offline = [], True
    for t in tutors:
        for c in t["covers"]:
            c["name"] = web.scope_name(c["scope"], c["scope_id"])
    return render(request, "console/tutors.html", {
        "tutors": tutors, "offline": offline, "may_manage": manage, "may_add_people": perms.has_perm(request.person, "people.invite"),
        "guide_kinds": GUIDES, "groups": [("Courses", [(f"course:{i}", n) for i, n in web.course_list()]), ("Paths", [(f"path:{i}", n) for i, n in web.path_list()])]})


GUIDES = [("", "No guide"), ("live", "Live (Jitsi)"), ("recorded", "Recorded video")]


@perms.require("tutors.manage")
@require_GET
def tutor_form(request, tutor_id=None):
    current = {}
    if tutor_id:
        try:
            current = next((t for t in portal_client.tutors(include_inactive=True).get("tutors", []) if t.get("id") == tutor_id), None)
        except PortalUnavailable:
            messages.error(request, AWAY)
            return redirect("tutors")
        if not current:
            raise Http404
    return render(request, "console/tutor_form.html", {"current": current, "tutor_id": tutor_id})


@perms.require("tutors.manage")
@require_POST
def tutor_save(request):
    after = {"name": web.field(request, "name", 200), "email": web.field(request, "email", 254), "headline": web.field(request, "headline", 300),
             "bio": web.field(request, "bio"), "contact": web.field(request, "contact", 300), "active": request.POST.get("active") != "0"}
    if request.POST.get("id"):
        after["id"] = request.POST["id"]
    if not after["name"] or not after["email"]:
        messages.error(request, "Name and email are required.")
    elif _tell(request, _send(request, "tutors", "tutor_save", after["name"], after), "Tutor saved."):
        return redirect("tutors")
    return render(request, "console/tutor_form.html", {"current": after, "tutor_id": after.get("id")}, status=400)


@perms.require("tutors.manage")
@require_POST
def tutor_assign(request):
    scope, _, sid = web.field(request, "covers", 120).partition(":")
    if scope not in ("course", "path") or not sid:
        messages.error(request, "Choose a course or path.")
        return redirect("tutors")
    after = {"tutor_id": request.POST.get("tutor_id"), "scope": scope, "scope_id": sid, "guide_kind": web.field(request, "guide_kind", 20), "guide_url": web.field(request, "guide_url", 500)}
    _tell(request, _send(request, "tutors", "tutor_assign", f"{after['tutor_id']}:{sid}", after), f"{web.scope_name(scope, sid)} added.")
    return redirect("tutors")


@perms.require("tutors.manage")
@require_POST
def tutor_unassign(request, assignment_id):
    _tell(request, _send(request, "tutors", "tutor_unassign", assignment_id, {"assignment_id": assignment_id}), "Taken off the tutor's list.")
    return redirect("tutors")


# ---------- events and announcements ----------
EVENT_KINDS = [("class", "Class"), ("clinic", "Help clinic"), ("qa", "Q&A"), ("talk", "Guest talk"), ("other", "Session")]


def _audience(request, perm):
    """The chosen audience, or None when this person may not write to it."""
    scope, _, sid = web.field(request, "audience", 120).partition(":")
    if scope not in ("all", "path", "course", "cohort") or (scope != "all") != bool(sid):
        messages.error(request, "Choose who it is for.")
        return None
    if not perms.audience_ok(request.person, perm, scope, sid):
        messages.error(request, "Your permission is limited to some courses. Choose one of those.")
        return None
    return {"scope": scope, "scope_id": sid}


def _one(request, fetch, key, pk, perm):
    """One event or announcement that this person may act on, or 404."""
    row = next((x for x in fetch().get(key, []) if x.get("id") == pk), None)
    if not row or not perms.audience_ok(request.person, perm, row["scope"], row["scope_id"]):
        raise Http404
    return row


def _acts(request, fetch, key, pk, perm, back, act):
    """Fetch, check that it is in this person's reach, act. The learning system being away is told, not a crash."""
    try:
        row = _one(request, fetch, key, pk, perm)
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect(back)
    act(row)
    return redirect(back)


def _named(rows, person, perm):
    cohorts = web.cohort_names() if any(r["scope"] == "cohort" for r in rows) else {}
    for r in rows:
        r["audience"] = web.scope_name(r["scope"], r["scope_id"], cohorts)
        r["mine"] = perms.has_perm(person, perm) and perms.audience_ok(person, perm, r["scope"], r["scope_id"])
    return rows


def _going_out(cr):
    r = cr.after.get("_result") or {}
    if "recipients" not in r:
        return "."
    if not r["recipients"]:
        return ", but no learner matches this audience yet."
    if not r.get("queued"):
        return " earlier today to the same learners, so nobody was emailed again."
    return f" to {r['queued']} learner{'s' if r['queued'] != 1 else ''}. The emails go out in small groups."


@perms.require("events.view")
@require_GET
def events_list(request):
    web.log(request, "events.view", "list")
    try:
        events, offline = portal_client.events().get("events", []), False
    except PortalUnavailable:
        events, offline = [], True
    send = {e["id"] for e in _named(events, request.person, "events.broadcast") if e["mine"]}
    for e in _named(events, request.person, "events.manage"):
        e["may_send"], e["kind_name"] = e["id"] in send, dict(EVENT_KINDS).get(e["kind"], e["kind"])
    return render(request, "console/events.html", {"events": events, "offline": offline, "may_manage": perms.has_perm(request.person, "events.manage")})


def _event_page(request, current, event_id, status=200):
    return render(request, "console/event_form.html", status=status, context={
        "current": current, "event_id": event_id, "kinds": EVENT_KINDS, "groups": web.audiences(request.person, "events.manage"),
        "audience": f"{current['scope']}:{current['scope_id']}" if current.get("scope") else ""})


@perms.require("events.manage")
@require_GET
def event_form(request, event_id=None):
    try:
        current = _one(request, portal_client.events, "events", event_id, "events.manage") if event_id else {}
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("events")
    return _event_page(request, current, event_id)


@perms.require("events.manage")
@require_POST
def event_save(request):
    after = {k: web.field(request, k, 1000) for k in ("title", "summary", "starts_at", "duration_minutes", "host_name", "join_url", "recording_url")}
    after["kind"], eid = web.field(request, "kind", 20) or "class", request.POST.get("id", "")
    audience = _audience(request, "events.manage")
    if eid:
        try:  # moving somebody else's event into one's own course is not allowed either
            _one(request, portal_client.events, "events", int(eid) if eid.isascii() and eid.isdigit() else 0, "events.manage")
        except PortalUnavailable:
            messages.error(request, AWAY)
            return _event_page(request, {**after, **(audience or {})}, eid, 409)
        after["id"] = eid
    if not after["title"] or not after["starts_at"]:
        messages.error(request, "Title and start time are required.")
        audience = None
    if audience and _tell(request, _send(request, "events", "event_save", after["title"], {**after, **audience}), "Event saved. Learners see it now."):
        return redirect("events")
    return _event_page(request, {**after, **(audience or {})}, eid, 400)


@perms.require("events.manage")
@require_POST
def event_cancel(request, event_id):
    return _acts(request, portal_client.events, "events", event_id, "events.manage", "events",
                 lambda e: _tell(request, _send(request, "events", "event_cancel", e["title"], {"id": event_id}), "Event cancelled."))


@perms.require("events.broadcast")
@require_POST
def event_broadcast(request, event_id):
    def act(e):
        cr = _send(request, "events", "event_broadcast", e["title"], {"id": event_id})
        _tell(request, cr, "Invitation sent" + _going_out(cr))
    return _acts(request, portal_client.events, "events", event_id, "events.broadcast", "events" if perms.has_perm(request.person, "events.view") else "dashboard", act)


@perms.require("announcements.view")
@require_GET
def announcements_list(request):
    web.log(request, "announcements.view", "list")
    try:
        rows, offline = portal_client.announcements().get("announcements", []), False
    except PortalUnavailable:
        rows, offline = [], True
    send = {a["id"] for a in _named(rows, request.person, "announcements.broadcast") if a["mine"]}
    for a in _named(rows, request.person, "announcements.draft"):
        a["may_send"] = a["id"] in send
    return render(request, "console/announcements.html", {"announcements": rows, "offline": offline, "may_draft": perms.has_perm(request.person, "announcements.draft")})


def _announcement_page(request, current, ann_id, status=200):
    return render(request, "console/announcement_form.html", status=status, context={
        "current": current, "ann_id": ann_id, "groups": web.audiences(request.person, "announcements.draft"),
        "audience": f"{current['scope']}:{current['scope_id']}" if current.get("scope") else ""})


@perms.require("announcements.draft")
@require_GET
def announcement_form(request, ann_id=None):
    try:
        current = _one(request, portal_client.announcements, "announcements", ann_id, "announcements.draft") if ann_id else {}
    except PortalUnavailable:
        messages.error(request, AWAY)
        return redirect("announcements")
    if current.get("status") == "sent":
        raise Http404
    return _announcement_page(request, current, ann_id)


@perms.require("announcements.draft")
@require_POST
def announcement_save(request):
    after, aid = {"title": web.field(request, "title", 300), "body": web.field(request, "body", 20000)}, request.POST.get("id", "")
    audience = _audience(request, "announcements.draft")
    if aid:
        try:
            _one(request, portal_client.announcements, "announcements", int(aid) if aid.isascii() and aid.isdigit() else 0, "announcements.draft")
        except PortalUnavailable:
            messages.error(request, AWAY)
            return _announcement_page(request, {**after, **(audience or {})}, aid, 409)
        after["id"] = aid
    if not after["title"] or not after["body"]:
        messages.error(request, "Title and message are required.")
        audience = None
    if audience and _tell(request, _send(request, "announcements", "announcement_save", after["title"], {**after, **audience}), "Saved as a draft. Nobody has been emailed yet."):
        return redirect("announcements" if perms.has_perm(request.person, "announcements.view") else "dashboard")
    return _announcement_page(request, {**after, **(audience or {})}, aid, 400)


@perms.require("announcements.broadcast")
@require_POST
def announcement_broadcast(request, ann_id):
    def act(a):
        cr = _send(request, "announcements", "announcement_broadcast", a["title"], {"id": ann_id})
        _tell(request, cr, "Announcement sent" + _going_out(cr))
    return _acts(request, portal_client.announcements, "announcements", ann_id, "announcements.broadcast",
                 "announcements" if perms.has_perm(request.person, "announcements.view") else "dashboard", act)


# ---------- paths, courses, analytics ----------
@perms.require("academics.view")
@require_GET
def academics_list(request):
    return render(request, "console/academics.html", {"schools": academics.schools(), "counts": academics.counts()})


@perms.require("academics.view")
@require_GET
def academics_path(request, pid):
    p = academics.path_by_id(pid)
    if not p:
        raise Http404
    return render(request, "console/academics_path.html", {"p": p, "courses": [(c, web.course_name(c)) for c in p.get("courses", [])]})


@perms.require("analytics.view")
@require_GET
def analytics_view(request):
    limit, data, offline = web.reach(request.person, "analytics.view"), {}, False
    try:
        data = portal_client.analytics(**limit) if limit is not None else {}
    except PortalUnavailable:
        offline = True

    def bars(rows, key):
        top = max((r[key] for r in rows), default=0) or 1
        return [{**r, "pct": round(100 * r[key] / top)} for r in rows]
    courses = bars(data.get("by_course", []), "enrolled")
    for c in courses:
        c["done_pct"] = round(100 * c["complete"] / c["enrolled"]) if c["enrolled"] else 0
    return render(request, "console/analytics.html", {
        "offline": offline, "totals": data.get("totals", {}), "marking": data.get("marking", {}), "courses": courses, "limited": bool(limit),
        "paths": bars(data.get("by_path", []), "learners"), "cohorts": data.get("cohorts", []), "signups": bars(data.get("signups", []), "n"),
        "countries": bars(data.get("by_country", []), "n"), "refresh": reverse("analytics")})
