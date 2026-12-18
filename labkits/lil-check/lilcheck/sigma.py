"""A small, dependency-free Sigma rule evaluator for testing rules against JSONL events.

Supports: selections as maps (AND of fields) or lists of maps (OR); value lists (OR);
modifiers contains, startswith, endswith, all, re, cidr, exists, windash, base64offset|contains (exact offsets),
null values; conditions with and/or/not/parentheses, '1 of name*', 'all of name*', '1 of them', 'all of them'.
Matching is case-insensitive except |re. Not supported: correlation rules, aggregation, keyword (list-only) searches.
It is a teaching tool: production SIEMs use pySigma backends.
"""
import base64
import ipaddress
import json
import re
from fnmatch import fnmatch

from ._vendor import yaml

SUPPORTED = {"contains", "startswith", "endswith", "all", "re", "cidr", "exists", "windash", "base64offset"}


class SigmaError(Exception):
    pass


def load_rule(text):
    rule = yaml.safe_load(text)
    if not isinstance(rule, dict) or "detection" not in rule:
        raise SigmaError("not a Sigma rule: no 'detection' section")
    det = dict(rule["detection"])
    cond = det.pop("condition", None)
    if cond is None:
        raise SigmaError("detection has no 'condition'")
    if isinstance(cond, list):
        cond = " or ".join(f"({c})" for c in cond)
    det.pop("timeframe", None)
    return rule, det, str(cond)


def _b64_variants(s):
    out = []
    for i in range(3):
        enc = base64.b64encode(b"\0" * i + s.encode()).decode()
        start = (0, 2, 3)[i]
        end = len(enc) - (0, 3, 2)[(len(s) + i) % 3]
        out.append(enc[start:end] if end > start else enc[start:])
    return out


def _match_value(field_val, mods, pattern):
    if "exists" in mods:
        return (field_val is not None) == bool(pattern)
    if pattern is None:
        return field_val in (None, "")
    if field_val is None:
        return False
    fv = str(field_val)
    p = str(pattern)
    if "re" in mods:
        return re.search(p, fv) is not None
    if "cidr" in mods:
        try:
            return ipaddress.ip_address(fv) in ipaddress.ip_network(p, strict=False)
        except ValueError:
            return False
    fl, pl = fv.lower(), p.lower()
    candidates = [pl]
    if "windash" in mods:
        candidates = [pl, pl.replace("-", "/", 1) if pl.startswith("-") else pl.replace("/", "-", 1)]
    if "base64offset" in mods:
        candidates = [v.lower() for v in _b64_variants(p)]
    for c in candidates:
        if "contains" in mods or "base64offset" in mods:
            if c in fl:
                return True
        elif "startswith" in mods:
            if fl.startswith(c):
                return True
        elif "endswith" in mods:
            if fl.endswith(c):
                return True
        else:
            if "*" in c or "?" in c:
                if fnmatch(fl, c):
                    return True
            elif fl == c:
                return True
    return False


def _match_map(event, sel):
    for key, pattern in sel.items():
        parts = key.split("|")
        field, mods = parts[0], set(parts[1:])
        bad = mods - SUPPORTED
        if bad:
            raise SigmaError(f"unsupported modifier(s) {', '.join(sorted(bad))} in '{key}'")
        val = event.get(field)
        pats = pattern if isinstance(pattern, list) else [pattern]
        hits = [_match_value(val, mods, p) for p in pats]
        if not (all(hits) if "all" in mods else any(hits)):
            return False
    return True


def match_selection(event, sel):
    if isinstance(sel, dict):
        return _match_map(event, sel)
    if isinstance(sel, list):
        if all(isinstance(s, dict) for s in sel):
            return any(_match_map(event, s) for s in sel)
        raise SigmaError("keyword (list-only) selections are not supported by this tester")
    raise SigmaError("selection must be a map or a list of maps")


TOKEN = re.compile(r"\s*(\(|\)|\band\b|\bor\b|\bnot\b|\b1 of\b|\ball of\b|[A-Za-z0-9_*]+)", re.I)


def _tokens(cond):
    pos, out = 0, []
    while pos < len(cond):
        m = TOKEN.match(cond, pos)
        if not m:
            if cond[pos:].strip() == "":
                break
            raise SigmaError(f"cannot parse condition near: {cond[pos:]!r}")
        out.append(m.group(1).lower() if m.group(1).lower() in ("and", "or", "not", "1 of", "all of") else m.group(1))
        pos = m.end()
    return out


def evaluate(cond, det, event):
    toks = _tokens(cond)
    i = 0
    cache = {}

    def sel(name):
        if name not in cache:
            if name not in det:
                raise SigmaError(f"condition uses unknown selection '{name}'")
            cache[name] = match_selection(event, det[name])
        return cache[name]

    def names(pat):
        if pat == "them":
            return [n for n in det]
        found = [n for n in det if fnmatch(n, pat)]
        if not found:
            raise SigmaError(f"no selection matches '{pat}'")
        return found

    def expr():
        nonlocal i
        v = term()
        while i < len(toks) and toks[i] == "or":
            i += 1
            r = term()
            v = v or r
        return v

    def term():
        nonlocal i
        v = factor()
        while i < len(toks) and toks[i] == "and":
            i += 1
            r = factor()
            v = v and r
        return v

    def factor():
        nonlocal i
        if i >= len(toks):
            raise SigmaError("condition ends unexpectedly")
        t = toks[i]
        if t == "not":
            i += 1
            return not factor()
        if t == "(":
            i += 1
            v = expr()
            if i >= len(toks) or toks[i] != ")":
                raise SigmaError("missing ')' in condition")
            i += 1
            return v
        if t in ("1 of", "all of"):
            i += 1
            ns = names(toks[i])
            i += 1
            vals = [sel(n) for n in ns]
            return any(vals) if t == "1 of" else all(vals)
        i += 1
        return sel(t)

    v = expr()
    if i != len(toks):
        raise SigmaError(f"unexpected '{toks[i]}' in condition")
    return v


def run_rule(rule_text, events):
    _, det, cond = load_rule(rule_text)
    return [evaluate(cond, det, e) for e in events]


def read_jsonl(path):
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise SigmaError(f"{path.name} line {n}: not valid JSON ({e.msg})")
    return out


def test(rule_path, positive=None, negative=None):
    """Return (report_lines, ok)."""
    text = rule_path.read_text(encoding="utf-8")
    rule, det, cond = load_rule(text)
    lines = [f"Rule: {rule.get('title', rule_path.name)}  (level {rule.get('level', '?')})"]
    missing_meta = [k for k in ("title", "id", "logsource", "level") if not rule.get(k)]
    if missing_meta:
        lines.append("  WARN  missing metadata: " + ", ".join(missing_meta))
    tp = fn = fp = tn = 0
    if positive:
        pos = read_jsonl(positive)
        res = run_rule(text, pos)
        tp, fn = sum(res), len(res) - sum(res)
        for e, hit in zip(pos, res):
            if not hit:
                lines.append(f"  MISSED  {json.dumps(e)[:160]}")
    if negative:
        neg = read_jsonl(negative)
        res = run_rule(text, neg)
        fp, tn = sum(res), len(res) - sum(res)
        for e, hit in zip(neg, res):
            if hit:
                lines.append(f"  FALSE POSITIVE  {json.dumps(e)[:160]}")
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    lines.append(f"  TP {tp}  FN {fn}  FP {fp}  TN {tn}  precision {prec:.2f}  recall {rec:.2f}")
    ok = fn == 0 and fp == 0 and (tp > 0 or not positive)
    lines.append("  Result: " + ("PASSED" if ok else "NOT YET"))
    return lines, ok
