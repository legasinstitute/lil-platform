#!/usr/bin/env python3
"""Build the interactive explainers: one small page per lesson around the shared player in site/explainers/.

Each lesson's data is content/<course>/<week>/<lesson>/visuals/<name>.yaml (format: content/_templates/EXPLAINERS.md).
Output: <out>/<course>/<week>-<lesson>.html, index.html, player.js, player.css. No inline scripts, so a strict
Content-Security-Policy applies. `--check` validates only.

Usage: python3 tools/build_explainers.py [--check] [--out site/dist/explainers]
"""
import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLAYER = ROOT / "site" / "explainers"
E = html.escape
TOP = {"title", "sub", "learn", "nodes", "links", "cols", "docs", "tables", "steps", "try", "unit", "unit0", "max", "bt"}
STEP = {"t", "b", "on", "ok", "bad", "go", "say", "set", "m", "show", "bars", "bt"}


def as_list(x):
    return [] if x is None else x if isinstance(x, list) else [x]


def icons():
    src = (PLAYER / "player.js").read_text(encoding="utf-8")
    block = src[src.index("var ICON = {"):src.index("function wrap(")]
    return set(re.findall(r'(?:^\s*|, )"?(\w+)"?: function \(\)', block, re.M))


def check(d, where, known):
    err = lambda m: errors.append(f"{where}: {m}")
    errors = []
    for k in set(d) - TOP:
        err(f"unknown key {k!r} (a comma inside unquoted text?)")
    for k in ("title", "sub", "learn", "steps", "try"):
        if not d.get(k):
            err(f"missing {k}")
    if errors:
        return errors
    nodes, docs, tables = d.get("nodes") or {}, d.get("docs") or {}, d.get("tables") or {}
    if not (3 <= len(d["learn"]) <= 5) or not all(isinstance(x, str) for x in d["learn"]):
        err("learn needs 3 to 5 lines of text")
    if not 4 <= len(d["steps"]) <= 9:
        err("needs 4 to 9 steps")
    for n, v in nodes.items():
        if not isinstance(v, str) or " " not in v or v.split(" ")[0] not in known:
            err(f"node {n}: start with a known icon, then the label ({v!r})")
    for a in as_list(d.get("links")):
        if a[0] not in nodes or a[1] not in nodes:
            err(f"link {a}: unknown node")
    for n, t in tables.items():
        if any(len(r) != len(t["cols"]) for r in t["rows"]):
            err(f"table {n}: a row has the wrong number of cells")
    for n, t in docs.items():
        if not t.get("title") or not all(isinstance(x, (str, int, float)) for x in t.get("lines", [None])):
            err(f"doc {n}: needs a title and lines of text")
    for i, s in enumerate(d["steps"], 1):
        w = f"step {i}"
        for k in set(s) - STEP:
            err(f"{w}: unknown key {k!r} (a comma inside unquoted text?)")
        if not isinstance(s.get("t"), str) or not isinstance(s.get("b"), str):
            err(f"{w}: t and b must be text")
            continue
        if len(s["b"]) > 420:
            err(f"{w}: text is too long ({len(s['b'])})")
        go = s.get("go")
        for g in ([] if not go else [go] if not isinstance(go[0], list) else go):
            if len(g) < 2 or g[0] not in nodes or g[1] not in nodes or g[0] == g[1]:
                err(f"{w}: go {g} names an unknown node")
        for k in ("say", "set"):
            for n in s.get(k) or {}:
                if n not in nodes:
                    err(f"{w}: {k} names unknown node {n}")
        show = as_list(s.get("show"))
        for n in show:
            if n not in docs and n not in tables:
                err(f"{w}: show names unknown panel {n}")
        for k, v in (s.get("m") or {}).items():
            if not isinstance(k, (str, int)) or v is None or isinstance(v, (list, dict)):
                err(f"{w}: tile {k!r} needs a text value")
        bars = next((x["bars"] for x in reversed(d["steps"][:i]) if x.get("bars")), {})
        lines = [str(x) for t in docs.values() for x in t["lines"]]
        for ref in [r for k in ("on", "ok", "bad") for r in as_list(s.get(k))]:
            r = str(ref)
            if ref in nodes or r in map(str, bars):
                continue
            if isinstance(ref, int) and (any(ref <= len(t["lines"]) for t in docs.values()) or any(1 <= ref <= len(t["rows"]) for t in tables.values())):
                continue
            if any(r in x for x in lines):
                continue
            tn, cell = r.split("!") if "!" in r else (None, r)
            if r in docs or (tn in docs and cell.isdigit() and 1 <= int(cell) <= len(docs[tn]["lines"])):
                continue
            pool = [tables[tn]] if tn in tables else [] if tn else list(tables.values())
            m = re.fullmatch(r"([A-H])?(\d+)?", cell)
            if m and cell and any((not m[1] or ord(m[1]) - 65 < len(t["cols"])) and (not m[2] or 1 <= int(m[2]) <= len(t["rows"])) for t in pool):
                continue
            err(f"{w}: {ref!r} points at nothing")
    if not (nodes or docs or tables or any(s.get("bars") for s in d["steps"])):
        err("has no picture")
    for i, q in enumerate(d["try"], 1):
        if set(q) != {"q", "a", "c", "w"} or not isinstance(q["a"], list) or not 2 <= len(q["a"]) <= 4 or not 0 <= q["c"] < len(q["a"]):
            err(f"question {i} is malformed {sorted(map(str, q))}")
        elif not all(isinstance(x, (str, int, float)) and not isinstance(x, bool) for x in q["a"] + [q["q"], q["w"]]):
            err(f"question {i}: every part must be text (quote yes and no)")
    return errors


def load_all(content, errors):
    known, out = icons(), []
    for f in sorted(content.glob("*/*/*/visuals/*.yaml")):
        if "_templates" in f.parts:
            continue
        try:
            d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            errors.append(f"{f}: {str(e).splitlines()[-1]}")
            continue
        if d.get("status") == "to-build":
            errors.append(f"{f}: not built yet")
            continue
        errors += check(d, f.relative_to(content), known)
        out.append((f.parts[-5], f"{f.parts[-4]}-{f.parts[-3]}", d))
    return out


def page(d, css):
    data = json.dumps(d, ensure_ascii=False, separators=(",", ":"), default=str).replace("<", "\\u003c")
    text = "".join(f"<li><strong>{E(s['t'])}.</strong> {E(s['b'])}</li>" for s in d["steps"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(d['title'])} | Legas Institute of Learning</title>
<meta name="description" content="{E(d['sub'])}">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../player.css?v={css}">
</head>
<body>
<main class="shell">
<header><h1>{E(d['title'])}</h1><p class="sub">{E(d['sub'])}</p></header>
<section class="stage" id="stage" aria-label="Picture"></section>
<section class="rail" aria-label="Steps"><div class="ctl"><button type="button" class="btn" id="back">Back</button><button type="button" class="btn main" id="next">Next</button><button type="button" class="btn" id="play">Play</button><button type="button" class="btn" id="again">Start again</button></div><ol class="track" id="track"></ol></section>
<aside class="side"><section class="narr" aria-live="polite"><p class="no" id="no"></p><h2 id="t"></h2><p id="b"></p></section><section class="learn" id="learnbox"><h3>You will learn</h3><ul id="learn"></ul></section></aside>
<section class="try" id="try"><h2>Now you try</h2></section>
<details class="text" id="text"><summary>Read it as text</summary><ol>{text}</ol></details>
</main>
<script type="application/json" id="data">{data}</script>
<script src="../player.js?v={css}"></script>
</body>
</html>
"""


def catalogue():
    """course id -> [(page name, title, subtitle)] for the site's list of interactive lessons."""
    out = {}
    for course, name, d in load_all(ROOT / "content", []):
        out.setdefault(course, []).append((name, d["title"], d["sub"]))
    return out


def build(out, errors, partial=False):
    """Write every explainer under out/. Returns how many. Nothing is written when something is wrong."""
    items = load_all(ROOT / "content", errors)
    if errors and not partial:
        return 0
    v = hashlib.sha256(b"".join((PLAYER / n).read_bytes() for n in ("player.js", "player.css"))).hexdigest()[:8]
    out = Path(out)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    for n in ("player.js", "player.css", "jetbrains-mono.woff2"):
        shutil.copy(PLAYER / n, out / n)
    for course, name, d in items:
        (out / course).mkdir(exist_ok=True)
        (out / course / f"{name}.html").write_text(page(d, v), encoding="utf-8")
    return len(items)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "site" / "dist" / "explainers"))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--partial", action="store_true", help="build what is valid (drafting only)")
    a = ap.parse_args()
    errors = []
    n = len(load_all(ROOT / "content", errors)) if a.check else build(a.out, errors, a.partial)
    for e in errors:
        print("ERROR", e)
    print(f"{n} explainers, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
