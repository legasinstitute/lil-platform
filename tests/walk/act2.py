import json,re
from playwright.sync_api import sync_playwright
P="http://127.0.0.1:8101"; C="http://127.0.0.1:8102"; ps=json.load(open("portal.json")); cs=json.load(open("console.json")); R=[]
def ok(n,c,x=""): R.append((bool(c),n,x)); print("PASS" if c else "FAIL",n,"" if c else str(x)[:300])
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome")
    def page(base,cn,cv):
        ctx=b.new_context(accept_downloads=True); ctx.add_cookies([{"name":cn,"value":cv,"url":base}]); pg=ctx.new_page(); pg.set_default_timeout(6000); pg.on("dialog",lambda d:(dialogs.append(d.message),d.accept() if accept[0] else d.dismiss())); return pg
    dialogs=[]; accept=[True]; T=lambda g:g.inner_text("main")
    try:
        g=page(P,"lil_portal",ps["new"]); g.goto(P+"/dashboard/"); ok("new learner is sent to enrolment","/onboarding/" in g.url,g.url)
        g.evaluate("document.querySelectorAll('form').forEach(f=>f.noValidate=true)"); g.locator("main form button[type=submit], main form button").last.click(); g.wait_for_timeout(700); ok("empty enrolment is refused with messages","/onboarding/" in g.url and re.search("required",T(g),re.I),T(g))
        for n,v in {"first_name":"Nia","last_name":"Cole","city":"Bo","date_of_birth":"2015-01-01"}.items(): g.fill(f"[name={n}]",v)
        c=g.locator("[name=country]"); c.select_option("Sierra Leone") if c.evaluate("e=>e.tagName")=="SELECT" else c.fill("Sierra Leone")
        for n in ("education_level","employment","goal","device","hours_per_week"):
            s=g.locator(f"[name={n}]").first
            if s.evaluate("e=>e.tagName")=="SELECT": s.select_option(index=1)
            else: s.check()
        for n in ("accept_terms","accept_privacy"): g.check(f"[name={n}]")
        g.locator("main form button").last.click(); g.wait_for_timeout(700); ok("an 11-year-old is refused","17" in T(g) and "/onboarding/" in g.url,T(g)[:400])
        g.fill("[name=date_of_birth]","2001-05-04"); g.locator("main form button").last.click(); g.wait_for_timeout(700); ok("enrolment completes","/onboarding/" not in g.url,g.url+T(g)[:300])
        pass
    except Exception as e: ok('STOPPED: # new learner: enrolment form',False,str(e)[:500])
    try:
        g=page(P,"lil_portal",ps["empty"]); g.goto(P+"/paths/it-support/"); ok("path page explains the Foundations rule",re.search("Foundations",T(g)),T(g)[:300])
        g.goto(P+"/paths/it-support/"); jb=g.locator("form[action*=join] button"); ok("join button exists",jb.count()); jb.first.click(); g.wait_for_timeout(700); g.goto(P+"/dashboard/"); ok("joined path is on the dashboard","IT Support" in T(g),T(g)[:300])
        r=g.goto(P+"/courses/security-operations/"); ok("locked course page opens",r.status==200)
        pass
    except Exception as e: ok('STOPPED: # paths and courses',False,str(e)[:500])
    try:
        g=page(P,"lil_portal",ps["full"]); g.goto(P+"/documents/"); open("/tmp/a.exe","wb").write(b"MZ"+b"0"*50); __import__("reportlab.pdfgen.canvas",fromlist=["x"]).Canvas("/tmp/a.pdf").save()
        def up(f,t):
            g.goto(P+"/documents/"); g.locator("[name=kind]").select_option(index=1); g.fill("[name=title]",t); g.set_input_files("input[type=file]",f); g.locator("main form:has(input[type=file]) button").click(); g.wait_for_timeout(700); return T(g)
        t=up("/tmp/a.exe","Bad"); ok("a program is refused as a document",re.search("PDF|type|only",t) and not re.search("Bad\\s",t.split("Your documents")[-1]),t[:400])
        t=up("/tmp/a.pdf","My certificate"); ok("a PDF is stored","My certificate" in t,t[:500])
        href=g.locator("a[href^='/documents/']:not([href$='/documents/'])").first
        if href.count():
            u=href.get_attribute("href"); q=g.context.request.get(P+u); ok("the owner can open it",q.status==200 and q.body()[:4]==b"%PDF",q.status)
            o=page(P,"lil_portal",ps["empty"]); q=o.context.request.get(P+u); ok("another learner cannot",q.status==404,q.status)
        else: ok("document link found",False,T(g)[:400])
        pass
    except Exception as e: ok('STOPPED: # documents',False,str(e)[:500])
    try:
        g.goto(P+"/help/"); g.fill("[name=subject]","Test <b>bold</b>"); g.fill("textarea","<script>alert(1)</script> hello"); g.locator("main form button").first.click(); g.wait_for_timeout(700); ok("question is created and shown as text","<script>alert(1)</script>" in T(g),T(g)[:300]); hu=g.url
        g.fill("textarea","A second message"); g.locator("main form button").first.click(); g.wait_for_timeout(700); ok("reply is added","A second message" in T(g))
        o=page(P,"lil_portal",ps["empty"]); ok("another learner cannot read it",o.goto(hu).status==404)
        pass
    except Exception as e: ok('STOPPED: # help',False,str(e)[:500])
    try:
        g.goto(P+"/me/"); [x.select_option(index=1) for x in g.locator("main select[required]").all()]; g.fill("[name=city]","Makeni"); g.locator("main form button").first.click(); g.wait_for_timeout(700); g.goto(P+"/me/"); ok("profile is saved",g.input_value("[name=city]")=="Makeni")
        q=g.context.request.get(P+"/me/data/"); d=q.json() if q.ok else {}; ok("data export holds their data",q.ok and "Makeni" in json.dumps(d) and "My certificate" in json.dumps(d),q.status)
        pass
    except Exception as e: ok('STOPPED: # profile, export, deletion',False,str(e)[:500])
    try:
        q=g.goto(P+"/dashboard/"); code=re.search(r"/certificates/([^\"/]+)\.pdf",g.content()); ok("certificate is on the dashboard",code)
        if code:
            q=g.context.request.get(P+f"/certificates/{code[1]}.pdf"); ok("certificate PDF opens",q.ok and q.body()[:4]==b"%PDF",q.status)
            a=b.new_context().new_page(); a.goto(P+"/verify/"); a.fill("main input",code[1].lower()); a.locator("main button").click(); a.wait_for_timeout(700); ok("anyone can verify it","Ama Kamara" in T(a),T(a)[:300])
            a.goto(P+"/verify/LIL-NOPE-0000/"); ok("a wrong code is refused",not "Ama" in T(a) and re.search("not|No",T(a)),T(a)[:200])
            ok("badge data is public",a.context.request.get(P+f"/verify/{code[1]}/badge.json").ok)
        pass
    except Exception as e: ok('STOPPED: # certificates',False,str(e)[:500])
    try:
        r=g.goto(P+"/courses/web-development/"); l=re.findall(r'href="(/courses/web-development/[^"]+/submit/)"',g.content()); ok("course page shows handed-in work",re.search("Your handed-in work",T(g)),T(g)[:300])
        if l:
            g.goto(P+l[0]); g.evaluate("document.querySelectorAll('form').forEach(f=>f.noValidate=true)")
            if g.locator("[name=deliverable_url]").count(): g.fill("[name=deliverable_url]","javascript:alert(1)"); g.locator("main form button").first.click(); g.wait_for_timeout(700); ok("a javascript: link is refused",re.search("valid|https",T(g),re.I),T(g)[:300]); g.fill("[name=deliverable_url]","https://github.com/me/site")
            for x in g.locator("main form textarea").all(): x.fill("I built it with semantic HTML and tested it on my phone with a real user.")
            g.locator("main form button").first.click(); g.wait_for_timeout(700); ok("work is handed in",re.search("submitted|received|review",T(g),re.I),T(g)[:300])
        g.goto(P+"/me/"); de=g.locator("form[action*=delete] button"); ok("deletion can be asked for",de.count())
        if de.count(): g.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); [c.check() for c in g.locator("form[action*=delete] input[type=checkbox]").all()]; de.first.click(); g.wait_for_timeout(700); ok("deletion request is confirmed",re.search("delet",T(g),re.I),T(g)[:200])
        g.goto(P+"/dashboard/"); g.locator("form[action='/logout/'] button").evaluate("e=>e.form.submit()"); 
        pass
    except Exception as e: ok('STOPPED: # submit work',False,str(e)[:500])
    try:
        w=page(C,"lilconsole_sessionid",cs["owner"])
        pass
    except Exception as e: ok('STOPPED: # ---- Console',False,str(e)[:500])
    try:
        w.goto(C+"/tutors/"); accept[0]=False; n=w.locator("form[data-confirm]").count(); w.locator("form[data-confirm] button").first.click(); w.wait_for_timeout(400); ok("Remove asks first, and Cancel keeps the row",dialogs and w.locator("form[data-confirm]").count()==n,dialogs); accept[0]=True
        w.locator("form[data-confirm] button").first.click(); w.wait_for_timeout(700); ok("Remove works after OK",w.locator("form[data-confirm]").count()==n-1,T(w)[:200])
        w.locator("[name=scope_id]").first.fill("no-such-course"); w.locator('form[action$="/tutors/assign/"] button').first.click(); w.wait_for_timeout(700); ok("a wrong course id is refused",w.locator(".flash.error").count(),T(w)[:300])
        w.locator("[name=scope_id]").first.fill("online-safety"); w.locator('form[action$="/tutors/assign/"] button').first.click(); w.wait_for_timeout(700); ok("a course is assigned","online-safety" in T(w))
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/tutors/); accept[0]=False; n=w.locator(form[data-c',False,str(e)[:500])
    try:
        w.goto(C+"/grading/"); ok("handed-in work reaches the list","Attempt 2" in T(w),T(w)[:300]); w.locator("table a").first.click(); w.wait_for_timeout(500); ok("work shows as text with the rubric","<script>alert" in T(w) and "It passes when" in T(w),T(w)[:300]); w.screenshot(path="/tmp/mark.png",full_page=True)
        with w.expect_download() as d: w.locator(".files a").first.click()
        ok("file downloads",d.value.suggested_filename=="notes & plan.pdf",d.value.suggested_filename)
        w.locator("button[value=revise]").click(); w.wait_for_timeout(600); ok("feedback is needed for more work","what the learner should improve" in T(w),T(w)[:200]); w.fill("[name=notes]","Add a sitemap"); w.locator("button[value=revise]").click(); w.wait_for_timeout(800); ok("sent back","Sent back" in T(w),T(w)[:200])
        w.locator("table a",has_text="Unknown").first.click(); w.wait_for_timeout(500); w.fill("[name=notes]","keep me"); w.locator("button[value=passed]").click(); w.wait_for_timeout(800); ok("Moodle's refusal is shown and the text kept","newer attempt" in T(w) and w.input_value("[name=notes]")=="keep me",T(w)[:300])
        w.goto(C+"/grading/"); w.locator("table a",has_text=re.compile("^(?!Unknown)")).last.click(); w.wait_for_timeout(500); w.fill("[name=notes]","Good structure"); w.locator("button[value=passed]").click(); w.wait_for_timeout(800); w.goto(C+"/grading/?status=passed"); ok("Pass is recorded","Attempt 2" in T(w),T(w)[:200]); w.goto(C+"/grading/?status=revise"); ok("sent-back work is listed","owner@x.test" in T(w),T(w)[:200])
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/grading/); ok(handed-in work reaches the grading q',False,str(e)[:500])
    try:
        w.goto(C+"/events/new/"); w.fill("[name=title]","Test class"); 
        for i in w.locator("main input[type=datetime-local], [name=starts_at]").all(): i.fill("2027-02-01T18:00")
        w.locator("main form button").first.click(); w.wait_for_timeout(700); w.goto(C+"/events/"); ok("event is created","Test class" in T(w) and "1 Feb 2027" in T(w),T(w)[:300])
        w.locator("tr",has_text="Test class").locator("a",has_text="Edit").click(); w.wait_for_timeout(500); ok("edit form is filled in",w.input_value("[name=starts_at]")=="2027-02-01T18:00" and w.input_value("[name=join_url]").startswith("https://meet.jit.si/"),w.input_value("[name=starts_at]")); w.fill("[name=summary]","Bring questions"); w.locator("main form button").first.click(); w.wait_for_timeout(500); w.locator("tr",has_text="Test class").locator("a",has_text="Edit").click(); w.wait_for_timeout(500); ok("edit is kept",w.input_value("[name=summary]")=="Bring questions"); w.select_option("[name=scope]","course"); w.fill("[name=scope_id]","zzz"); w.locator("main form button").first.click(); w.wait_for_timeout(500); ok("wrong audience is refused, text kept","There is no course" in T(w) and w.input_value("[name=title]")=="Test class",T(w)[:200])
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/events/new/); w.fill([name=title],Test class);',False,str(e)[:500])
    try:
        w.goto(C+"/announcements/new/"); w.fill("[name=title]","Hello all"); w.fill("textarea","Text"); w.locator("main form button").first.click(); w.wait_for_timeout(700); w.goto(C+"/announcements/"); ok("announcement draft is saved","Hello all" in T(w),T(w)[:300])
        s=w.locator("form[action*=broadcast] button").first; s.click(); w.wait_for_timeout(700); ok("announcement can be sent",w.locator(".flash").count(),T(w)[:300]); print("   ",w.locator(".flash").all_inner_texts())
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/announcements/new/); w.fill([name=title],Hello all',False,str(e)[:500])
    try:
        w.goto(C+"/learners/?q=full@x"); ok("learner search works","Ama" in T(w) and "Tom" not in T(w),T(w)[:200]); w.locator("table a").first.click(); w.wait_for_timeout(700); ok("learner page opens","Ama" in T(w))
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/learners/?q=full@x); ok(learner search works,Ama i',False,str(e)[:500])
    try:
        w.goto(C+"/people/"); w.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); w.fill("[name=email]","new@x.test"); 
        if w.locator("[name=name]").count(): w.fill("[name=name]","New Tutor")
        w.locator("form[action*=invite] button").first.click(); w.wait_for_timeout(700); w.goto(C+"/people/"); ok("a person is invited",w.goto(C+"/people/").status==200 and "New Tutor" in T(w),T(w)[:300])
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/people/); w.evaluate(document.querySelectorAll(det',False,str(e)[:500])
    try:
        w.goto(C+"/people/2/"); sr=w.locator("form[action*='/role/'] select"); sr.first.select_option(label="Tutor") if sr.count() else None; w.locator("form[action*='/role/'] button").first.click(); w.wait_for_timeout(700); ok("a role is applied","learners.edit" in w.content(),T(w)[:300])
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/people/2/); sr=w.locator(form[action*=/role/] sele',False,str(e)[:500])
    try:
        w.goto(C+"/audit/"); ok("audit log shows the actions and verifies","people.role.apply" in T(w) and not re.search("broken|tamper",T(w),re.I),T(w)[:300])
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/audit/); ok(audit log shows the actions and verifi',False,str(e)[:500])
    try:
        w.goto(C+"/settings/"); w.fill("[aria-label='New key']","k1"); w.fill("[aria-label='New value']","v1"); w.locator("form.row button.btn:not(.ghost)").click(); w.wait_for_timeout(700); ok("setting is added","k1" in T(w)); w.locator("form[data-confirm] button").first.click(); w.wait_for_timeout(700); ok("setting is deleted","k1" not in w.locator("table").inner_text())
        x=page(C,"lilconsole_sessionid",cs["nobody"]); ok("a person without rights cannot open learners",x.goto(C+"/learners/").status==404)
        pass
    except Exception as e: ok('STOPPED: w.goto(C+/settings/); w.fill([aria-label=New key],k1); w.fil',False,str(e)[:500])
    try:
        g=page(P,"lil_portal",ps["empty"]); g.goto(P+"/dashboard/"); ok("sent announcement is on the learner dashboard","Hello all" in T(g),T(g)[:300])
    except Exception as e: ok("STOPPED: dashboard",False,str(e)[:300])
    b.close()
print(sum(r[0] for r in R),"of",len(R))
