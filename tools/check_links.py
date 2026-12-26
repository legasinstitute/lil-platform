#!/usr/bin/env python3
"""Check every reference link in content/**/sources.yaml.

A link passes only if the page answers and its title shares words with the title we cite, because a page that
answers can still be the wrong page. Sites that refuse automated readers are reported as "blocked", not as broken.

Usage: python3 tools/check_links.py [--course ID] [--out report.json] [--strict]
Needs network access; runs in GitHub Actions (link-check.yml), not in the normal content check.
"""
import argparse
import collections
import concurrent.futures as cf
import glob
import html
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import yaml

UA = "Mozilla/5.0 (compatible; LIL-link-check/1.0; +https://legasinstitute.com)"
BLOCKED = {401, 403, 405, 406, 429, 451, 503, 999}
STOP = set("the a an and or of for to in on with your how what is are from by at guide official docs documentation".split())
_locks = collections.defaultdict(threading.Lock)


def words(text):
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*;q=0.8", "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.geturl(), r.headers.get_content_type(), r.read(400_000).decode("utf8", "replace")


def classify(url, titles):
    host = urllib.parse.urlsplit(url).netloc
    for attempt in range(3):
        try:
            with _locks[host]:  # one request at a time per site
                status, final, ctype, body = fetch(url)
                time.sleep(0.3)
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            return ("blocked" if e.code in BLOCKED else "broken"), f"HTTP {e.code}"
        except Exception as e:  # DNS, TLS, timeout
            if attempt < 2:
                time.sleep(3)
                continue
            return "unreachable", f"{type(e).__name__}: {str(e)[:80]}"
    a, b = urllib.parse.urlsplit(url), urllib.parse.urlsplit(final)
    if a.path.strip("/") and not b.path.strip("/"):
        return "redirected-home", final
    if ctype != "text/html":
        return "ok", ctype
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    page = html.unescape(re.sub(r"\s+", " ", m[1])).strip() if m else ""
    if re.search(r"\b(404|not found|page (was )?(moved|missing))\b", page, re.I):
        return "broken", f"title says: {page[:80]}"
    if re.search(r"just a moment|attention required|access denied|are you a robot", page, re.I):
        return "blocked", page[:80]
    heading = " ".join(re.findall(r"<h1[^>]*>(.*?)</h1>", body, re.S | re.I)[:2])
    seen = words(page + " " + re.sub(r"<[^>]+>", " ", heading))
    if seen and not any(words(t) & seen for t in titles):
        return "title-differs", page[:100]
    return "ok", page[:80]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--course")
    ap.add_argument("--out", default="link-report.json")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any link is broken")
    args = ap.parse_args()
    refs = collections.defaultdict(lambda: {"titles": set(), "files": []})
    for path in sorted(glob.glob(f"content/{args.course or '*'}/**/sources.yaml", recursive=True)):
        if "/_templates/" in path:
            continue
        with open(path, encoding="utf8") as fh:
            data = yaml.safe_load(fh) or {}
        for ref in data.get("references") or []:
            if ref.get("url"):
                refs[ref["url"]]["titles"].add(ref.get("title", ""))
                refs[ref["url"]]["files"].append(path)
    with cf.ThreadPoolExecutor(24) as pool:
        results = dict(zip(refs, pool.map(lambda u: classify(u, refs[u]["titles"]), refs)))
    report = [{"url": u, "state": s, "detail": d, "titles": sorted(refs[u]["titles"]), "files": refs[u]["files"]} for u, (s, d) in results.items()]
    with open(args.out, "w", encoding="utf8") as fh:
        json.dump(report, fh, indent=1)
    count = collections.Counter(r["state"] for r in report)
    print(f"checked {len(report)} link(s):", dict(count.most_common()))
    for r in sorted(report, key=lambda r: (r["state"], r["url"])):
        if r["state"] != "ok":
            print("\t".join([r["state"], r["url"], r["detail"], "cited as: " + " / ".join(r["titles"])[:120], f"{len(r['files'])} file(s), {r['files'][0]}"]))
    return 1 if args.strict and count["broken"] else 0


if __name__ == "__main__":
    sys.exit(main())
