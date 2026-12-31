import json
from playwright.sync_api import sync_playwright
C="http://127.0.0.1:8102"; cs=json.load(open("console.json"))
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); x=b.new_context(); x.add_cookies([{"name":"lilconsole_sessionid","value":cs["owner"],"url":C}]); g=x.new_page(); g.set_default_timeout(15000)
    for u in ("/","/learners/","/learners/LIL-1/","/grading/","/grading/1/","/tutors/","/tutors/1/edit/","/cohorts/","/events/","/events/new/","/events/1/edit/","/announcements/","/analytics/"):
        r=g.goto(C+u); t=g.inner_text("main"); print(r.status,u,"->",g.url.replace(C,""),"|"," ".join(t.split())[:150])
    g.goto(C+"/events/new/"); g.fill("[name=title]","Offline class"); g.fill("[name=starts_at]","2027-02-01T18:00"); g.locator("main form button").click(); g.wait_for_timeout(800); print("SAVE:"," ".join(g.inner_text("main").split())[:260],"| title kept:",g.input_value("[name=title]"))
    g.goto(C+"/queue/"); print("QUEUE:"," ".join(g.inner_text("main").split())[:300]); b.close()
