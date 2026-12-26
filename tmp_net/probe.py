# file: probe.py
"""Measure a path, learn what normal looks like, and alert when it stops being normal.
Usage: probe.py learn TARGET [n]  |  probe.py watch TARGET [n]     Baselines are kept in baseline.json"""
import json, pathlib, re, statistics as st, subprocess, sys
FILE = pathlib.Path("baseline.json")

def sample(target, n):
    out = subprocess.run(["ping", "-n", "-c", str(n), "-i", "0.05", "-W", "1", target], capture_output=True, text=True).stdout
    return [float(x) for x in re.findall(r"time=([\d.]+)", out)]

def summary(rtt, n):
    if not rtt: return dict(loss=100.0, p50=None, p95=None, jitter=None)
    q = sorted(rtt); pick = lambda p: q[min(len(q) - 1, int(p * len(q)))]
    return dict(loss=round(100 * (1 - len(rtt) / n), 1), p50=pick(.5), p95=pick(.95),
                jitter=round(st.mean(abs(a - b) for a, b in zip(rtt, rtt[1:])), 3) if len(rtt) > 1 else 0)

def judge(now, base):
    """Alert on what users feel: loss, and a typical delay far outside the learned range."""
    why = []
    if now["loss"] >= max(2, base["loss"] + 2): why.append(f"loss {now['loss']}% (normal {base['loss']}%)")
    if now["p50"] is not None and now["p50"] > base["p95"] * 2 + 1: why.append(f"median {now['p50']} ms (95% of normal samples are under {base['p95']} ms)")
    return why

if __name__ == "__main__":
    mode, target, n = sys.argv[1], sys.argv[2], int((sys.argv + ["100"])[3])
    now = summary(sample(target, n), n); books = json.loads(FILE.read_text()) if FILE.exists() else {}
    print(target, now)
    if mode == "learn": books[target] = now; FILE.write_text(json.dumps(books, indent=1)); print("baseline saved")
    else:
        why = judge(now, books[target]); print("ALERT " + "; ".join(why) if why else "OK within baseline"); sys.exit(bool(why))
