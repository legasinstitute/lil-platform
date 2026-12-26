"""Open every built explainer in a real browser, on a phone and a desktop, and use it as a learner would.
Usage: python3 tests/e2e/explainers.py SITE_DIR [--shots DIR] [name filter]"""
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

args = [a for a in sys.argv[1:] if not a.startswith("--")]
shots = args.pop(1) if "--shots" in sys.argv else None
root, want = Path(args[0]).resolve(), args[1] if len(args) > 1 else ""
CSP = "default-src 'none'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; font-src 'self'; script-src 'self'; frame-ancestors 'self' https://learn.legasinstitute.com; base-uri 'none'; form-action 'none'"  # same as deploy/site/nginx.conf


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        super().end_headers()


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(root)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}/explainers/"
OVERLAP = """() => { const b=[...document.querySelectorAll('.node .lab')].map(e=>e.getBoundingClientRect()); let n=0;
 for(let i=0;i<b.length;i++)for(let j=i+1;j<b.length;j++){const x=Math.min(b[i].right,b[j].right)-Math.max(b[i].left,b[j].left),y=Math.min(b[i].bottom,b[j].bottom)-Math.max(b[i].top,b[j].top); if(x>3&&y>3)n++;}
 const s=document.querySelector('svg.scene'); if(s){const v=s.getBoundingClientRect(); document.querySelectorAll('.node .lab,.say rect,.pkt rect').forEach(e=>{const r=e.getBoundingClientRect(); if(r.left<v.left-2||r.right>v.right+2)n++;});} return n; }"""
bad, n = [], 0
with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome")
    for w, h in ((1200, 900), (375, 800)):
        ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
        pg = ctx.new_page()
        log = []
        pg.on("console", lambda m: log.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: log.append(str(e)))
        for f in sorted((root / "explainers").glob("*/*.html")):
            name = f"{f.parent.name}/{f.stem}"
            if want not in name:
                continue
            n += 1
            log.clear()
            pg.goto(base + name + ".html")
            out = []
            if pg.evaluate("document.documentElement.dataset.ready") != "1":
                out.append("did not start")
            else:
                k = pg.locator("#track button").count()
                for i in range(k):
                    if i:
                        pg.keyboard.press("ArrowRight")
                    if pg.evaluate("document.documentElement.scrollWidth") > w + 1:
                        out.append(f"step {i + 1}: page is wider than the screen")
                    if pg.evaluate(OVERLAP):
                        out.append(f"step {i + 1}: labels collide or leave the picture")
                    if shots:
                        pg.screenshot(path=f"{shots}/{f.parent.name}-{f.stem}-{w}-{i + 1}.png", full_page=True)
                if not pg.locator("#next").is_disabled() or pg.locator("#learn li:not(.on)").count():
                    out.append("last step does not finish the lesson")
                for q in pg.locator(".q").all():
                    for o in q.locator("button").all():
                        if o.is_enabled():
                            o.click()
                    if q.locator(".opt.ok").count() != 1:
                        out.append("a question has no right answer")
            bad += [f"{name} at {w}px: {x}" for x in out + log]
    br.close()
print("\n".join("FAIL " + b for b in bad))
print(f"{n} page views, {len(bad)} problem(s)")
sys.exit(bool(bad))
