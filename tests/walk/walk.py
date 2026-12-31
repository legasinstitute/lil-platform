import json,sys,re,collections
from urllib.parse import urljoin,urlparse
from playwright.sync_api import sync_playwright
P="http://127.0.0.1:8101"; C="http://127.0.0.1:8102"
ps=json.load(open("portal.json")); cs=json.load(open("console.json"))
runs=[("portal anon",P,None,None,["/"]) ]+[(f"portal {k}",P,"lil_portal",v,["/","/dashboard/"]) for k,v in ps.items()]+[(f"console {k}",C,"lilconsole_sessionid",v,["/"]) for k,v in cs.items()]
skip=re.compile(r"/(login|logout|oidc|admin|static|signup/email|go)/|/delete/|/me/data/|\.pdf|\.ics|\.json|/leave/|/start/|/documents/\d+/|/files/\d+/")
bad=collections.OrderedDict(); ext=collections.Counter(); signin=collections.Counter(); shots="/tmp/walk"; import os; os.makedirs(shots,exist_ok=True)
def add(who,url,msg): bad.setdefault((msg,re.sub(r"\d+","N",urlparse(url).path)),[]).append(who)
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); total=0
    for who,base,cn,cv,start in runs:
        ctx=b.new_context(viewport={"width":1200,"height":900})
        if cn: ctx.add_cookies([{"name":cn,"value":cv,"url":base}])
        pg=ctx.new_page(); log=[]
        pg.on("console",lambda m:log.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e:log.append("JS "+str(e)))
        todo=[base+s for s in start]; seen=set(); shapes=collections.Counter()
        while todo:
            u=todo.pop(0); u=u.split("#")[0]
            if u in seen: continue
            seen.add(u); shape=re.sub(r"/(courses|paths|academics|learners)/[^/]+/",r"/\1/X/",urlparse(u).path)
            shapes[shape]+=1
            if shapes[shape]>(40 if shape in("/courses/X/","/paths/X/","/academics/X/") else 6): continue
            log.clear(); total+=1
            try: r=pg.goto(u)
            except Exception as e:
                if "TUNNEL" in str(e) or "ABORTED" in str(e): signin[who]+=1; continue
                raise
            if r.status>=400: add(who,u,f"HTTP {r.status}")
            if log: add(who,u,"console: "+log[0][:150])
            t=pg.inner_text("body")
            for w in ("None","{{","{%","undefined","Traceback","NaN"):
                if re.search(r"(?<![\w])"+re.escape(w)+r"(?![\w])",t): add(who,u,f"shows '{w}'")
            if pg.locator("h1").count()!=1: add(who,u,f"{pg.locator('h1').count()} h1")
            nolab=pg.evaluate("""()=>[...document.querySelectorAll('input:not([type=hidden]):not([type=submit]),select,textarea')].filter(e=>!(e.labels&&e.labels.length)&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).map(e=>e.name)""")
            if nolab: add(who,u,"fields without a label: "+",".join(nolab))
            for a in pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.href)"):
                if a.startswith(base):
                    if not skip.search(urlparse(a).path): todo.append(a)
                else: ext[a]+=1
            pg.set_viewport_size({"width":375,"height":800})
            w=pg.evaluate("document.documentElement.scrollWidth")
            if w>376: add(who,u,f"phone: page is {w}px wide")
            if shapes[shape]==1: pg.screenshot(path=f"{shots}/{who.replace(' ','-')}{shape.replace('/','_')}.png",full_page=True)
            pg.set_viewport_size({"width":1200,"height":900})
        print(who,len(seen),"pages")
        ctx.close()
    b.close()
print(total,"views; sent to sign-in:",dict(signin))
for (m,u),w in bad.items(): print("-",m,"|",u,"|",len(w),sorted(set(w))[:4])
json.dump(sorted(ext),open("/tmp/ext.json","w")); print(len(ext),"external links")
