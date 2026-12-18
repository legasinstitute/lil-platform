"""SVG practice 'screenshots' of system monitors for Computing Core Week 1 (invented values, generic styling, no vendor marks)."""
from xml.sax.saxutils import escape

FONT = "font-family='DejaVu Sans Mono, Consolas, monospace'"


def _bar(x, y, w, pct, colour, label):
    fill = max(1, int(w * pct / 100))
    return (f"<rect x='{x}' y='{y}' width='{w}' height='14' fill='#1b1b1b' stroke='#555'/>"
            f"<rect x='{x}' y='{y}' width='{fill}' height='14' fill='{colour}'/>"
            f"<text x='{x + w + 8}' y='{y + 12}' fill='#ddd' font-size='13' {FONT}>{escape(label)}</text>")


def windows_style(d):
    rows = [("CPU", d["cpu"], f"{d['cpu']}%  3.1 GHz"), ("Memory", d["mem_pct"], f"{d['mem_pct']}%  4.4/8.0 GB"),
            ("Disk 0 (C:)", 100 - d["disk_free_pct"], f"{100 - d['disk_free_pct']}% used, {d['disk_free_pct']}% free (7.2 GB of 238 GB)"),
            ("Wi-Fi", 4, "S: 120 Kbps  R: 860 Kbps")]
    body = "".join(f"<text x='24' y='{96 + i * 64}' fill='#eee' font-size='15' font-family='sans-serif'>{escape(n)}</text>"
                   + _bar(24, 104 + i * 64, 420, p, "#4aa3df" if i != 2 or p < 90 else "#d9534f", lab) for i, (n, p, lab) in enumerate(rows))
    procs = [("explorer.exe", "0.4%", "88 MB"), ("msedge.exe", "3.1%", "1,204 MB"), ("OneDrive.exe", "0.2%", "64 MB"), ("svchost.exe", "1.0%", "42 MB")]
    plist = "".join(f"<text x='24' y='{400 + i * 20}' fill='#ccc' font-size='13' {FONT}>{escape(a)}</text><text x='220' y='{400 + i * 20}' fill='#ccc' font-size='13' {FONT}>{b}</text>"
                    f"<text x='300' y='{400 + i * 20}' fill='#ccc' font-size='13' {FONT}>{c}</text>" for i, (a, b, c) in enumerate(procs))
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='500' viewBox='0 0 900 500' role='img' aria-labelledby='t'>"
            f"<title id='t'>Practice screenshot {d['id']}: Windows-style performance monitor (invented values)</title>"
            "<rect width='900' height='500' fill='#202020'/><rect width='900' height='36' fill='#2d2d2d'/>"
            "<text x='16' y='24' fill='#fff' font-size='15' font-family='sans-serif'>System monitor (Windows) - Performance - practice screenshot, invented</text>"
            "<text x='24' y='66' fill='#aaa' font-size='13' font-family='sans-serif'>Up time 3:02:11:45   Processes 142   Threads 1,904</text>"
            + body + "<text x='24' y='376' fill='#aaa' font-size='13' font-family='sans-serif'>Top processes (CPU, memory)</text>" + plist + "</svg>")


def htop_style(d):
    cores = d["cores"]
    busy = 99.8 if "top_process" in d else None
    lines = []
    for c in range(cores):
        pct = 99.8 if busy and c == 2 else (91 + c * 3 if "swap_used_gb" in d else 4 + c)
        lines.append(_bar(70, 52 + c * 22, 380, pct, "#3fb950", f"{pct:.1f}%") + f"<text x='24' y='{64 + c * 22}' fill='#7ee787' font-size='13' {FONT}>{c}</text>")
    y = 52 + cores * 22 + 10
    mem = d.get("mem_used_pct", 41)
    lines.append(f"<text x='24' y='{y + 12}' fill='#7ee787' font-size='13' {FONT}>Mem</text>" + _bar(70, y, 380, mem, "#d29922" if mem > 90 else "#3fb950", f"{mem}% of 4.0 GB"))
    swp = d.get("swap_used_gb", 0.0)
    lines.append(f"<text x='24' y='{y + 34}' fill='#7ee787' font-size='13' {FONT}>Swp</text>" + _bar(70, y + 22, 380, swp / 3.0 * 100, "#f85149" if swp > 1 else "#3fb950", f"{swp:.1f}G/3.0G"))
    la = " ".join(f"{x:.2f}" for x in d["load"])
    lines.append(f"<text x='640' y='64' fill='#ddd' font-size='13' {FONT}>Tasks: 118, 241 thr; 2 running</text>"
                 f"<text x='640' y='86' fill='#ddd' font-size='13' {FONT}>Load average: {la}</text>"
                 f"<text x='640' y='108' fill='#ddd' font-size='13' {FONT}>Uptime: 12 days, 04:11:09</text>")
    top = [("backup-sync", "99.8", "1.2", "kfl"), ("sshd", "0.3", "0.1", "root"), ("cron", "0.0", "0.1", "root")] if busy else \
          [("php-fpm8.3", "41.0", "22.4", "www-data"), ("php-fpm8.3", "39.5", "21.9", "www-data"), ("kswapd0", "18.2", "0.0", "root"), ("mysqld", "12.1", "30.6", "mysql")]
    ty = y + 70
    cols = (24, 200, 270, 340)
    lines.append(f"<rect x='0' y='{ty - 16}' width='900' height='22' fill='#238636'/>" + "".join(
        f"<text x='{x}' y='{ty}' fill='#000' font-size='13' {FONT}>{h}</text>" for x, h in zip(cols, ("COMMAND", "CPU%", "MEM%", "USER"))))
    for i, row in enumerate(top):
        lines.append("".join(f"<text x='{x}' y='{ty + 22 + i * 20}' fill='#ddd' font-size='13' {FONT}>{v}</text>" for x, v in zip(cols, row)))
    h = ty + 40 + len(top) * 20
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='{h}' viewBox='0 0 900 {h}' role='img' aria-labelledby='t'>"
            f"<title id='t'>Practice screenshot {d['id']}: htop-style monitor on Linux (invented values)</title>"
            f"<rect width='900' height='{h}' fill='#0d1117'/><text x='16' y='28' fill='#fff' font-size='14' {FONT}>kfl-server (Ubuntu) - htop-style view - practice screenshot, invented</text>"
            + "".join(lines) + "</svg>")


def render(d):
    return windows_style(d) if d["os"] == "windows" else htop_style(d)
