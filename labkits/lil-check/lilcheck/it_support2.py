"""IT Support U3-U8 and capstone: practice data and checks. Files live in Documents/LIL/ITS/M<n> and ITS/CAP.
KFL's Accra office, its people, devices and addresses are invented for practice."""
import hashlib
import io
import ipaddress
import os
import random
import re
import zipfile
from collections import Counter
from datetime import datetime

from .it_support import KB, MATRIX, _csv, _norm, _put, _rows, _txt, mod
from .report import Report
from .paths import lil_home


def cap():
    return lil_home() / "ITS" / "CAP"


def _done(b, made):
    return f"{b}: created {', '.join(made)}" if made else f"{b}: files already there"


def _heads(text):
    return [h.strip().lower() for h in re.findall(r"(?m)^##\s+(.+?)\s*$", text)]


def _has_heads(text, need):
    hs = _heads(text)
    return all(any(h.startswith(n) for h in hs) for n in need)


def _answers(r, path, hint):
    rows = _rows(r, path, hint)
    return {x.get("question", "").lower(): x.get("answer", "").strip() for x in rows}


def _ans_check(r, got, want, need):
    ok = sum(_norm(got.get(k)) == _norm(v) for k, v in want.items())
    r.check(ok >= need, f"Answers right: {ok}/{len(want)} (need {need})", "question,answer rows; look again at the evidence")


def _classify(r, path, hint, want, col, need, vocab):
    rows = _rows(r, path, hint)
    got = {x.get("id", "").upper(): _norm(x.get(col)) for x in rows}
    ok = sum(got.get(i) == v for i, v in want.items())
    r.check(ok >= need, f"Right: {ok}/{len(want)} (need {need})", "use: " + ", ".join(sorted(vocab)))
    return rows


def _proof(r, path, need, words=250):
    t = _txt(path)
    r.check(_has_heads(t, need), f"{path.name} has sections: " + ", ".join(need), "use ## headings with these names")
    n = len(t.split())
    r.check(n >= words, f"{path.name} is {words}+ words ({n})", "make it usable by a new colleague")


# ================= U3 Windows administration =================
ACLS = [("Finance", ["KFL\\Finance-RW:(OI)(CI)(M)", "Everyone:(OI)(CI)(F)", "BUILTIN\\Administrators:(OI)(CI)(F)"], "everyone_full_control"),
        ("HR", ["KFL\\HR-RW:(OI)(CI)(M)", "KFL\\kofi.boateng:(OI)(CI)(M)", "BUILTIN\\Administrators:(OI)(CI)(F)"], "individual_user_entry"),
        ("Operations", ["KFL\\Ops-RW:(OI)(CI)(M)", "KFL\\Ops-RO:(OI)(CI)(RX)", "BUILTIN\\Administrators:(OI)(CI)(F)"], "ok"),
        ("Management", ["KFL\\Mgmt-RW:(OI)(CI)(M)", "KFL\\yaw.darko (disabled):(OI)(CI)(M)", "BUILTIN\\Administrators:(OI)(CI)(F)"], "disabled_account_entry"),
        ("Public", ["KFL\\Domain Users:(OI)(CI)(RX)", "KFL\\Comms-RW:(OI)(CI)(M)", "BUILTIN\\Administrators:(OI)(CI)(F)"], "ok")]
ACL_ISSUES = {f: i for f, _, i in ACLS}
TODAY = datetime(2027, 4, 12)
ALLOW = ["LibreOffice", "Firefox", "Microsoft Teams", "7-Zip", "VLC", "Adobe Acrobat Reader", "KFL Tracker"]
PCS = [("ACC-01", "2027-04-08", ["LibreOffice", "Firefox", "KFL Tracker"]),
       ("ACC-02", "2027-02-20", ["LibreOffice", "Firefox", "uTorrent"]),
       ("ACC-03", "2027-03-30", ["Firefox", "VLC", "7-Zip"]),
       ("ACC-04", "2027-01-15", ["LibreOffice", "AnyDesk", "Free Game Booster"]),
       ("ACC-05", "2027-04-10", ["Microsoft Teams", "Adobe Acrobat Reader"]),
       ("ACC-06", "2027-03-10", ["LibreOffice", "KFL Tracker", "CCleaner"]),
       ("ACC-07", "2027-04-01", ["Firefox", "LibreOffice"]),
       ("ACC-08", "2027-03-13", ["VLC", "WinRAR"])]


def pc_answers():
    out = {}
    for pc, last, inst in PCS:
        overdue = "yes" if (TODAY - datetime.strptime(last, "%Y-%m-%d")).days > 30 else "no"
        bad = sorted(x for x in inst if x not in ALLOW)
        out[pc] = (overdue, ";".join(bad) if bad else "none")
    return out


def events():
    rng = random.Random(303)
    rows = []
    for m in range(8 * 60, 17 * 60, 7):
        t = f"2027-04-11 {m // 60:02d}:{m % 60:02d}"
        k = rng.random()
        if k < 0.35:
            rows.append([t, 4624, "Security", "Information", rng.choice(["ama.owusu", "kofi.boateng", "efua.asante"]), "An account was successfully logged on"])
        elif k < 0.55:
            rows.append([t, 4625, "Security", "Information", rng.choices(["abena.mensah", "kwesi.appiah", "efua.asante"], [6, 2, 1])[0], "An account failed to log on"])
        elif k < 0.65:
            rows.append([t, 7034, "Service Control Manager", "Error", "", rng.choices(["Print Spooler", "KFL Tracker Agent"], [3, 1])[0] + " service terminated unexpectedly"])
        elif k < 0.7:
            rows.append([t, 2013, "srv", "Warning", "", "The D: disk is at or near capacity"])
        else:
            rows.append([t, 1014, "DNS Client Events", "Warning", "", "Name resolution for kfl-tracker.local timed out"])
    lock = next(i for i, r in enumerate(rows) if r[1] == 4625 and r[4] == "abena.mensah" and
                sum(1 for x in rows[:i + 1] if x[1] == 4625 and x[4] == "abena.mensah") == 5)
    rows.insert(lock + 1, [rows[lock][0], 4740, "Security", "Information", "abena.mensah", "A user account was locked out"])
    return rows


def event_answers():
    ev = events()
    fails = Counter(r[4] for r in ev if r[1] == 4625)
    top, n = fails.most_common(1)[0]
    svc = Counter(r[5].split(" service")[0] for r in ev if r[1] == 7034).most_common(1)[0][0]
    lock = next(r[0][11:] for r in ev if r[1] == 4740)
    return {"q1": top, "q2": str(n), "q3": svc, "q4": lock, "q5": "D:"}


def seed_m3():
    made, b = [], mod(3)
    _put(b / "share-acls.txt", "".join(f"D:\\Shares\\{f} " + "\n    ".join(aces) + "\n\n" for f, aces, _ in ACLS), made)
    _put(b / "pcs-status.csv", _csv(["pc", "last_update", "installed"], [(p, d, ";".join(i)) for p, d, i in PCS]), made)
    _put(b / "software-allowlist.txt", "\n".join(ALLOW) + "\n", made)
    _put(b / "security-events.csv", _csv(["time", "event_id", "log", "level", "account", "message"], events()), made)
    _put(b / "event-questions.md", EVENT_Q, made)
    return _done(b, made)


EVENT_Q = """# Event log questions (security-events.csv, 11 April 2027, ACC-03)

- q1: Which account has the most failed logons (event 4625)?
- q2: How many failed logons does that account have?
- q3: Which service terminated unexpectedly (7034) most often?
- q4: At what time (HH:MM) was an account locked out (4740)?
- q5: Which drive is near capacity (2013)? Answer like C:
"""


def its_m3_m1():
    r = Report("IT Support U3 Mission 1: Users, groups and share permissions")
    _classify(r, mod(3) / "acl-findings.csv", "write ITS/M3/acl-findings.csv (id,issue) with the folder name as id",
              {f.upper(): i for f, i in ACL_ISSUES.items()}, "issue", 5, set(ACL_ISSUES.values()))
    t = _txt(mod(3) / "acl-fixes.ps1")
    r.check(re.search(r"(?i)icacls", t) and re.search(r"(?i)/remove", t) and re.search(r"(?i)add-adgroupmember|net group|/grant", t),
            "Fix commands written (icacls /remove and a group-based grant)", "write ITS/M3/acl-fixes.ps1: remove the bad entries, grant through groups")
    return r


def its_m3_m2():
    r = Report("IT Support U3 Mission 2: Updates and software")
    rows = _rows(r, mod(3) / "pc-actions.csv", "write ITS/M3/pc-actions.csv (pc,update_overdue,unapproved)")
    got = {x.get("pc", "").upper(): x for x in rows}
    want = pc_answers()
    ok = sum(_norm(got.get(p, {}).get("update_overdue")) == o for p, (o, _) in want.items())
    r.check(ok == 8, f"Update status right for {ok}/8 PCs", "overdue = last update more than 30 days before 12 April 2027")
    def items(v):
        return sorted(x.strip().lower() for x in re.split(r"[;,]", v or "") if x.strip() and x.strip().lower() != "none")
    ok = sum(items(got.get(p, {}).get("unapproved")) == items(u) for p, (_, u) in want.items())
    r.check(ok >= 7, f"Unapproved software right for {ok}/8 PCs (need 7)", "list software not on the allowlist, separated by ;, or none")
    return r


def its_m3_m3():
    r = Report("IT Support U3 Mission 3: Event logs and the Windows runbook (module proof)")
    _ans_check(r, _answers(r, mod(3) / "event-answers.csv", "write ITS/M3/event-answers.csv (question,answer)"), event_answers(), 5)
    _proof(r, mod(3) / "windows-runbook.md", ["new pc build", "users and groups", "updates", "software", "event logs", "remote support"], 300)
    return r


# ================= U4 Linux desktop support =================
TREE = [("projects/report-q1.pdf", 120_000, 2027), ("projects/report-q2.pdf", 95_000, 2027), ("projects/notes.txt", 2_000, 2027),
        ("archive/2025/backup-old.tar.gz", 1_450_000, 2025), ("archive/2025/scan-001.pdf", 300_000, 2025), ("archive/2026/photos.zip", 880_000, 2026),
        ("archive/2026/minutes.odt", 40_000, 2026), ("downloads/installer.deb", 2_250_000, 2027), ("downloads/invoice-221.pdf", 60_000, 2027),
        ("downloads/song.mp3", 650_000, 2026), ("public/handbook.pdf", 410_000, 2026), ("public/logo.png", 25_000, 2025)]


def tree_answers():
    pdf = sum(p.endswith(".pdf") for p, _, _ in TREE)
    largest = max(TREE, key=lambda x: x[1])[0].split("/")[-1]
    arch = sum(s for p, s, _ in TREE if p.startswith("archive/"))
    old = sum(y < 2026 for _, _, y in TREE)
    return {"q1": str(pdf), "q2": largest, "q3": str(arch), "q4": str(old)}


PASSWD = """root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
syslog:x:104:110::/home/syslog:/usr/sbin/nologin
ama:x:1000:1000:Ama Owusu:/home/ama:/bin/bash
kofi:x:1001:1001:Kofi Boateng:/home/kofi:/bin/bash
efua:x:1002:1002:Efua Asante:/home/efua:/bin/bash
dispatch:x:1003:1003:Dispatch shared:/home/dispatch:/bin/bash
"""
GROUP = "root:x:0:\nsudo:x:27:ama,dispatch\nusers:x:100:\nlpadmin:x:120:ama\n"
FAILED = "  UNIT                 LOAD   ACTIVE SUB    DESCRIPTION\n● cups.service         loaded failed failed CUPS Scheduler\n\n1 loaded units listed.\n"
DF = """Filesystem      Size  Used Avail Use% Mounted on
/dev/nvme0n1p2  233G  101G  121G  46% /
/dev/nvme0n1p1  511M  6.1M  505M   2% /boot/efi
/dev/sda1       916G  879G   37G  96% /srv/share
tmpfs           3.9G  2.0M  3.9G   1% /run
"""
APT = """Listing...
firefox/noble-updates 125.0.2+build1 amd64 [upgradable from: 124.0.2]
libssl3t64/noble-security 3.0.13-0ubuntu3.1 amd64 [upgradable from: 3.0.13-0ubuntu3]
openssh-client/noble-security 1:9.6p1-3ubuntu13.1 amd64 [upgradable from: 1:9.6p1-3ubuntu13]
libreoffice-core/noble-updates 4:24.2.2-0ubuntu0.24.04.2 amd64 [upgradable from: 4:24.2.1]
sudo/noble-security 1.9.15p5-3ubuntu5.1 amd64 [upgradable from: 1.9.15p5-3ubuntu5]
"""
SYS_ANS = {"q1": "4", "q2": "ama;dispatch", "q3": "cups.service", "q4": "/srv/share", "q5": "3"}


def auth_log():
    rng = random.Random(404)
    lines = []
    for i in range(60):
        t = f"Apr 11 {8 + i // 8:02d}:{(i * 7) % 60:02d}:{(i * 13) % 60:02d}"
        ip = rng.choices(["41.66.203.17", "102.176.9.88", "10.20.0.41"], [5, 2, 1])[0]
        if ip == "10.20.0.41":
            lines.append(f"{t} acc-ws12 sshd[{2000 + i}]: Accepted password for ama from {ip} port {40000 + i} ssh2")
        else:
            lines.append(f"{t} acc-ws12 sshd[{2000 + i}]: Failed password for invalid user admin from {ip} port {40000 + i} ssh2")
    lines.append("Apr 11 15:02:11 acc-ws12 kernel: Out of memory: Killed process 8812 (soffice.bin) total-vm:6123400kB")
    return "\n".join(lines) + "\n"


def log_answers():
    ips = Counter(re.search(r"from ([\d.]+)", l).group(1) for l in auth_log().splitlines() if "Failed password" in l)
    ip, n = ips.most_common(1)[0]
    return {"q1": ip, "q2": str(n), "q3": "soffice.bin"}


def seed_m4():
    made, b = [], mod(4)
    for p, size, year in TREE:
        f = b / "share" / p
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(hashlib.sha256(p.encode()).digest() * (size // 32) + b"\0" * (size % 32))
            ts = datetime(year, 6, 15).timestamp()
            os.utime(f, (ts, ts))
            made.append(p)
    for n, t in (("passwd", PASSWD), ("group", GROUP), ("systemctl-failed.txt", FAILED), ("df-h.txt", DF), ("apt-upgradable.txt", APT),
                 ("auth.log", auth_log())):
        _put(b / "system" / n, t, made)
    _put(b / "questions.md", LINUX_Q, made)
    return _done(b, made)


LINUX_Q = """# Linux questions

## Files (folder share/), answer in files-answers.csv
- q1: How many .pdf files are there?
- q2: What is the name of the largest file?
- q3: Total size in bytes of everything under archive/?
- q4: How many files were last modified before 2026?

## System (folder system/), answer in system-answers.csv
- q1: How many human user accounts (UID 1000 or more)?
- q2: Members of the sudo group, separated by ; (e.g. a;b)
- q3: Which service has failed?
- q4: Which mount point is most full?
- q5: How many upgradable packages come from the security pocket?

## Logs (system/auth.log), answer in log-answers.csv
- q1: Which IP address has the most failed SSH passwords?
- q2: How many failed passwords from that IP?
- q3: Which process did the kernel kill for lack of memory?
"""


def its_m4_m1():
    r = Report("IT Support U4 Mission 1: Files from the command line")
    _ans_check(r, _answers(r, mod(4) / "files-answers.csv", "write ITS/M4/files-answers.csv (question,answer)"), tree_answers(), 4)
    t = _txt(mod(4) / "commands.md")
    r.check(len(re.findall(r"(?m)\b(find|du|ls|stat|wc)\b", t)) >= 4, "Commands you used are recorded", "write ITS/M4/commands.md with each command")
    return r


def its_m4_m2():
    r = Report("IT Support U4 Mission 2: Users, packages, services and disks")
    got = _answers(r, mod(4) / "system-answers.csv", "write ITS/M4/system-answers.csv (question,answer)")
    if "q2" in got:
        got["q2"] = ";".join(sorted(x.strip() for x in re.split(r"[;,]", got["q2"])))
    _ans_check(r, got, SYS_ANS, 5)
    return r


def its_m4_m3():
    r = Report("IT Support U4 Mission 3: Logs and the Linux runbook (module proof)")
    _ans_check(r, _answers(r, mod(4) / "log-answers.csv", "write ITS/M4/log-answers.csv (question,answer)"), log_answers(), 3)
    _proof(r, mod(4) / "linux-runbook.md", ["new user", "software and updates", "services", "disk space", "logs", "remote help"], 300)
    return r


# ================= U5 Networks for support staff =================
NET = "Office network: 10.20.0.0/24, gateway 10.20.0.1, DNS 10.20.0.10, DHCP range 10.20.0.100-10.20.0.199"
IPCONF = [("WS-11", "10.20.0.121", "255.255.255.0", "10.20.0.1", "10.20.0.10", "ok"),
          ("WS-12", "169.254.33.7", "255.255.0.0", "", "", "apipa"),
          ("WS-13", "10.20.0.135", "255.255.255.0", "10.20.0.254", "10.20.0.10", "wrong_gateway"),
          ("WS-14", "10.20.0.142", "255.255.0.0", "10.20.0.1", "10.20.0.10", "wrong_subnet_mask"),
          ("WS-15", "10.20.0.150", "255.255.255.0", "10.20.0.1", "8.8.4.4", "wrong_dns"),
          ("WS-16", "10.20.0.121", "255.255.255.0", "10.20.0.1", "10.20.0.10", "duplicate_ip"),
          ("PRN-02", "10.20.0.30", "255.255.255.0", "10.20.0.1", "10.20.0.10", "ok")]
NET_CASES = [("N1", "ping 10.20.0.1: Request timed out (4/4)\nipconfig: Media disconnected\nLink light on the wall port: off", "cable_or_wifi"),
             ("N2", "ping 8.8.8.8: Reply 38 ms (4/4)\nping kfl.example: could not find host\nnslookup kfl.example: DNS request timed out (server 10.20.0.10)", "dns"),
             ("N3", "ping 10.20.0.1: Reply 1 ms\nping 8.8.8.8: Request timed out\ntracert 8.8.8.8: 1 10.20.0.1 1 ms, 2 * * *, 3 * * *\nRouter status page: WAN link down", "isp"),
             ("N4", "ping 10.20.0.10: Reply 1 ms\nping 10.20.0.1: Request timed out\nOther PCs: same; switch lights normal\nRouter: power light off", "gateway"),
             ("N5", "ping tracker.kfl-lagos.example: Reply 140 ms\nTest-NetConnection tracker.kfl-lagos.example -Port 443: TcpTestSucceeded False\nOffice firewall log: DENY tcp 10.20.0.0/24 -> 443 rule 'block-new-vendors'", "firewall_blocks_port"),
             ("N6", "ping 8.8.8.8: Reply 35 ms\nnslookup tracker.kfl-lagos.example: 196.10.4.20\nping 196.10.4.20: Request timed out\nLagos IT status page: data centre power failure since 09:10", "remote_site_down")]
CIDRS = ["10.20.0.0/24", "10.20.4.37/22", "192.168.1.130/26", "172.16.5.9/28", "10.0.0.200/25", "192.168.50.77/27", "10.30.8.1/21", "172.20.1.254/30"]


def subnet_answers():
    out = {}
    for c in CIDRS:
        n = ipaddress.ip_interface(c).network
        out[c] = (str(n.network_address), str(n.broadcast_address), str(max(n.num_addresses - 2, 0)))
    return out


def seed_m5():
    made, b = [], mod(5)
    _put(b / "network.txt", NET + "\n", made)
    for h, ip, mask, gw, dns, _ in IPCONF:
        _put(b / "ipconfig" / f"{h}.txt", f"Host: {h}\nIPv4 Address: {ip}\nSubnet Mask: {mask}\nDefault Gateway: {gw}\nDNS Servers: {dns}\n", made)
    for i, ev, _ in NET_CASES:
        _put(b / "cases" / f"{i}.txt", ev + "\n", made)
    _put(b / "subnets.txt", "\n".join(CIDRS) + "\n", made)
    return _done(b, made)


def its_m5_m1():
    r = Report("IT Support U5 Mission 1: IP configuration")
    _classify(r, mod(5) / "ipconfig-findings.csv", "write ITS/M5/ipconfig-findings.csv (id,issue)", {h: x for h, *_, x in IPCONF}, "issue", 6,
              {x for *_, x in IPCONF})
    return r


def its_m5_m2():
    r = Report("IT Support U5 Mission 2: Ping, DNS and trace")
    _classify(r, mod(5) / "network-diagnosis.csv", "write ITS/M5/network-diagnosis.csv (id,fault)", {i: f for i, _, f in NET_CASES}, "fault", 5,
              {f for *_, f in NET_CASES})
    return r


def its_m5_m3():
    r = Report("IT Support U5 Mission 3: Subnets and the network fault report (module proof)")
    rows = _rows(r, mod(5) / "subnets.csv", "write ITS/M5/subnets.csv (cidr,network,broadcast,usable_hosts)")
    got = {x.get("cidr", ""): x for x in rows}
    ok = sum((got.get(c, {}).get("network"), got.get(c, {}).get("broadcast"), got.get(c, {}).get("usable_hosts")) == a for c, a in subnet_answers().items())
    r.check(ok >= 7, f"Subnets right: {ok}/8 (need 7)", "network = address with host bits 0; broadcast = all 1; usable = 2^host bits - 2")
    _proof(r, mod(5) / "network-report.md", ["summary", "symptoms", "tests", "cause", "fix", "prevention"], 250)
    return r


# ================= U6 Accounts, identity and MFA =================
BREACHED = ["Password1", "Accra2027!", "Welcome123", "Qwerty@123", "KFLkfl2027"]
PW = [("P1", "Password1", "reject"), ("P2", "green mango lorry sings", "accept"), ("P3", "Accra2027!", "reject"),
      ("P4", "Kofi.Boateng#2027", "reject"), ("P5", "tro-tro horn at dawn 7", "accept"), ("P6", "X7#kq9", "reject"),
      ("P7", "kfl-dispatch-2027", "reject"), ("P8", "blue canoe, heavy rain, Cape Coast", "accept"), ("P9", "Welcome123", "reject"),
      ("P10", "9vQ!tLm2#rWz", "accept")]
MFA = ["passkey_or_security_key", "authenticator_app", "sms_code", "email_code"]
ACCOUNTS = [("ama.owusu", "IT", "enabled", "IT-Admins;Staff", "2027-04-11"), ("kofi.boateng", "Operations", "enabled", "Ops-RW;Staff", "2027-04-09"),
            ("yaw.darko", "Management", "enabled", "Mgmt-RW;Staff", "2026-12-02"), ("reception", "Front desk", "enabled", "Staff", "2027-04-10"),
            ("efua.asante", "Finance", "enabled", "Finance-RW;Staff", "2027-04-11"), ("kwesi.appiah", "Sales", "enabled", "Staff;IT-Admins", "2027-04-08"),
            ("akosua.nyarko", "HR", "enabled", "HR-RW;Staff", "2027-04-07"), ("temp.audit", "Finance", "enabled", "Finance-RW", "2026-11-20"),
            ("abena.mensah", "Operations", "enabled", "Ops-RW;Staff", "2027-04-11")]
REVIEW = {"YAW.DARKO": "stale", "RECEPTION": "shared", "KWESI.APPIAH": "excess_admin", "TEMP.AUDIT": "stale", "AMA.OWUSU": "ok",
          "KOFI.BOATENG": "ok", "EFUA.ASANTE": "ok", "AKOSUA.NYARKO": "ok", "ABENA.MENSAH": "ok"}
HR = [("H1", "joiner", "Esi Quaye", "Finance", "", "2027-04-19"), ("H2", "leaver", "Abena Mensah", "Operations", "", "2027-04-16"),
      ("H3", "mover", "Kofi Boateng", "Operations", "Finance", "2027-04-21"), ("H4", "joiner", "Nana Agyei", "HR", "", "2027-04-26")]
GROUPS = {"Finance": "Finance-RW", "Operations": "Ops-RW", "HR": "HR-RW"}


def jml_answers():
    out = {}
    for i, kind, _, dept, new, _ in HR:
        if kind == "joiner":
            out[i] = ("create", f"{GROUPS[dept]};Staff", "")
        elif kind == "leaver":
            out[i] = ("disable", "", f"{GROUPS[dept]};Staff")
        else:
            out[i] = ("move", GROUPS[new], GROUPS[dept])
    return out


def seed_m6():
    made, b = [], mod(6)
    _put(b / "breached-passwords.txt", "\n".join(BREACHED) + "\n", made)
    _put(b / "candidate-passwords.csv", _csv(["id", "password", "for_user"], [(i, p, "kofi.boateng") for i, p, _ in PW]), made)
    _put(b / "mfa-methods.txt", "\n".join(sorted(MFA)) + "\n", made)
    _put(b / "accounts.csv", _csv(["account", "department", "status", "groups", "last_logon"], ACCOUNTS), made)
    _put(b / "hr-changes.csv", _csv(["id", "change", "person", "department", "new_department", "effective"], HR), made)
    return _done(b, made)


def its_m6_m1():
    r = Report("IT Support U6 Mission 1: Passwords and MFA")
    _classify(r, mod(6) / "password-decisions.csv", "write ITS/M6/password-decisions.csv (id,decision)", {i: d for i, _, d in PW}, "decision", 9, {"accept", "reject"})
    got = [_norm(x) for x in _txt(mod(6) / "mfa-ranking.txt").split()]
    r.check(got == MFA, "MFA methods ranked strongest to weakest", "write ITS/M6/mfa-ranking.txt, one method per line, strongest first")
    return r


def its_m6_m2():
    r = Report("IT Support U6 Mission 2: Joiners, movers and leavers")
    rows = _rows(r, mod(6) / "jml-actions.csv", "write ITS/M6/jml-actions.csv (id,action,groups_add,groups_remove)")
    got = {x.get("id", "").upper(): x for x in rows}
    def gs(v):
        return sorted(x.strip().lower() for x in re.split(r"[;,]", v or "") if x.strip())
    ok = sum(_norm(got.get(i, {}).get("action")) == a and gs(got.get(i, {}).get("groups_add")) == gs(ad) and gs(got.get(i, {}).get("groups_remove")) == gs(rm)
             for i, (a, ad, rm) in jml_answers().items())
    r.check(ok == 4, f"Actions and groups right for {ok}/4 changes", "joiner: create + department group + Staff; leaver: disable and remove; mover: swap department groups")
    return r


def its_m6_m3():
    r = Report("IT Support U6 Mission 3: Access review and the JML procedure (module proof)")
    _classify(r, mod(6) / "access-review.csv", "write ITS/M6/access-review.csv (id,finding) with the account as id", REVIEW, "finding", 8,
              set(REVIEW.values()))
    _proof(r, mod(6) / "jml-procedure.md", ["joiners", "movers", "leavers", "approvals", "mfa", "access review"], 300)
    return r


# ================= U7 Printers, mobile and peripherals =================
PRINTER = [("PR1", "Printer shows 'Offline' on all PCs since the router was replaced. Printer's own menu shows IP 10.20.0.187 (was 10.20.0.30, DHCP).", "ip_changed"),
           ("PR2", "Jobs stuck in the queue with status 'Error - Printing'; restarting the printer does not help; other PCs print fine to the same printer.", "spooler_stuck"),
           ("PR3", "Prints pages of random symbols after a Windows update installed a 'Microsoft IPP Class Driver' for this printer.", "driver"),
           ("PR4", "Pages come out faded with white vertical streaks; status page shows black 4%.", "toner_low"),
           ("PR5", "User says nothing printed; job went to 'Accra-Reception-PRN' instead of 'Accra-Finance-PRN'.", "wrong_default_printer"),
           ("PR6", "Printer display: 'Paper jam tray 2'; grinding noise when it tries to feed.", "paper_jam")]
DEVICES = [("M1", "android", 14, "yes", "yes", "no", "2027-04-11", "ok"), ("M2", "android", 9, "yes", "yes", "no", "2027-04-10", "old_os"),
           ("M3", "ios", 17, "no", "yes", "no", "2027-04-11", "no_screen_lock"), ("M4", "android", 13, "yes", "yes", "yes", "2027-04-09", "rooted"),
           ("M5", "ios", 16, "yes", "yes", "no", "2027-02-01", "not_synced"), ("M6", "android", 12, "yes", "no", "no", "2027-04-11", "not_encrypted"),
           ("M7", "ios", 17, "yes", "yes", "no", "2027-04-12", "ok")]
PERIPH = [("D1", "Headset plugged in but call audio still comes from the laptop speakers.", "default_audio_device"),
          ("D2", "Meeting room projector shows 'No signal' while the laptop shows the presentation.", "projector_input"),
          ("D3", "Laptop on the new dock: second monitor flickers; dock vendor lists a fix in firmware 2.1, dock has 1.4.", "dock_firmware"),
          ("D4", "USB barcode scanner disconnects when the label printer starts; both plugged into an unpowered USB hub.", "usb_power"),
          ("D5", "Wireless keyboard stopped working after the user's laptop was replaced.", "bluetooth_pairing"),
          ("D6", "Monitor shows wrong colours, magenta tint; pin bent in the VGA plug.", "cable")]


def seed_m7():
    made, b = [], mod(7)
    _put(b / "printer-tickets.csv", _csv(["id", "evidence"], [(i, e) for i, e, _ in PRINTER]), made)
    _put(b / "mobile-devices.csv", _csv(["id", "os", "os_version", "screen_lock", "encrypted", "rooted_or_jailbroken", "last_sync"], [d[:7] for d in DEVICES]), made)
    _put(b / "mobile-policy.md", "# KFL mobile policy (12 April 2027)\n\n- Android 12 or newer; iOS 16 or newer.\n- Screen lock required.\n- Storage encrypted.\n"
         "- Not rooted or jailbroken.\n- Synced with device management in the last 30 days.\n", made)
    _put(b / "peripheral-tickets.csv", _csv(["id", "evidence"], [(i, e) for i, e, _ in PERIPH]), made)
    return _done(b, made)


def its_m7_m1():
    r = Report("IT Support U7 Mission 1: Printers")
    _classify(r, mod(7) / "printer-diagnosis.csv", "write ITS/M7/printer-diagnosis.csv (id,cause)", {i: c for i, _, c in PRINTER}, "cause", 5, {c for *_, c in PRINTER})
    return r


def its_m7_m2():
    r = Report("IT Support U7 Mission 2: Phones and tablets")
    _classify(r, mod(7) / "mobile-findings.csv", "write ITS/M7/mobile-findings.csv (id,finding)", {d[0]: d[7] for d in DEVICES}, "finding", 6, {d[7] for d in DEVICES})
    return r


def its_m7_m3():
    r = Report("IT Support U7 Mission 3: Peripherals and the device support guide (module proof)")
    _classify(r, mod(7) / "peripheral-diagnosis.csv", "write ITS/M7/peripheral-diagnosis.csv (id,cause)", {i: c for i, _, c in PERIPH}, "cause", 5, {c for *_, c in PERIPH})
    _proof(r, mod(7) / "device-guide.md", ["printers", "mobile devices", "audio and video", "docks and monitors", "when to escalate"], 300)
    return r


# ================= U8 Security hygiene and backups =================
ENDPOINTS = [("ACC-01", "on", "on", 3, "no", "yes"), ("ACC-02", "off", "on", 52, "no", "yes"), ("ACC-03", "on", "off", 6, "no", "no"),
             ("ACC-04", "on", "on", 88, "yes", "yes"), ("ACC-05", "on", "on", 2, "yes", "no"), ("ACC-06", "on", "on", 10, "no", "yes")]


def hygiene_answers():
    out = {}
    for pc, av, fw, days, admin, enc in ENDPOINTS:
        i = [x for x, bad in (("av_off", av == "off"), ("firewall_off", fw == "off"), ("updates_overdue", days > 30),
                                 ("local_admin", admin == "yes"), ("no_encryption", enc == "no")) if bad]
        out[pc] = i or ["none"]
    return out


JOBS = ["finance-share", "hr-share", "ops-share", "tracker-db", "laptops-cloud"]


def backup_log():
    rows = []
    for d in range(1, 15):
        for j in JOBS:
            ok = not ((j == "hr-share" and d >= 9) or (j == "tracker-db" and d % 4 == 0))
            rows.append([f"2027-04-{d:02d} 23:00", j, "success" if ok else "failed", "" if ok else ("destination full" if j == "hr-share" else "database locked")])
    return rows


RESTORE = {"finance/invoices-march.csv": "invoice,customer,amount_le\nINV-0311,Gold Coast Traders,18450\nINV-0312,Tema Cold Store,9200\n",
           "finance/readme.txt": "Finance share backup.\n", "ops/routes.csv": "route,km\nAccra-Kumasi,250\n"}


def backup_zip():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for n, t in RESTORE.items():
            z.writestr(zipfile.ZipInfo(n, date_time=(2027, 4, 10, 23, 0, 0)), t)
    return out.getvalue()


def seed_m8():
    made, b = [], mod(8)
    _put(b / "endpoints.csv", _csv(["pc", "antivirus", "firewall", "days_since_update", "user_is_local_admin", "disk_encrypted"], ENDPOINTS), made)
    _put(b / "backup-jobs.csv", _csv(["time", "job", "result", "error"], backup_log()), made)
    _put(b / "backup-questions.md", "# Backup questions (backup-jobs.csv)\n\n- q1: Which job has failed every night since a certain date?\n"
         "- q2: What error does it report?\n- q3: Which other job fails now and then?\n", made)
    p = b / "backups" / "finance-2027-04-10.zip"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(backup_zip())
        made.append(p.name)
    return _done(b, made)


def its_m8_m1():
    r = Report("IT Support U8 Mission 1: Security hygiene check")
    rows = _rows(r, mod(8) / "hygiene.csv", "write ITS/M8/hygiene.csv (pc,issues) with issues separated by ;")
    got = {x.get("pc", "").upper(): sorted(_norm(v) for v in re.split(r"[;,]", x.get("issues", "")) if v.strip()) for x in rows}
    ok = sum(got.get(p) == sorted(v) for p, v in hygiene_answers().items())
    r.check(ok >= 5, f"Issues right for {ok}/6 PCs (need 5)", "issues: av_off, firewall_off, updates_overdue (over 30 days), local_admin, no_encryption, or none")
    return r


def its_m8_m2():
    r = Report("IT Support U8 Mission 2: Backups and a restore test (module proof)")
    got = _answers(r, mod(8) / "backup-answers.csv", "write ITS/M8/backup-answers.csv (question,answer)")
    _ans_check(r, got, {"q1": "hr-share", "q2": "destination full", "q3": "tracker-db"}, 3)
    f = mod(8) / "restored" / "invoices-march.csv"
    r.check(f.is_file() and f.read_text(encoding="utf-8").replace("\r\n", "\n") == RESTORE["finance/invoices-march.csv"], "invoices-march.csv restored intact",
            "extract finance/invoices-march.csv from the backup into ITS/M8/restored/")
    t = _txt(mod(8) / "restore-record.md")
    want = hashlib.sha256(RESTORE["finance/invoices-march.csv"].encode()).hexdigest()
    r.check(want in t.lower(), "Restore record includes the file's SHA-256", "Get-FileHash or sha256sum the restored file")
    r.check(_has_heads(t, ["what was restored", "steps", "result", "time taken", "issues found"]), "Restore record has all sections",
            "What was restored, Steps, Result, Time taken, Issues found")
    return r


# ================= Capstone =================
# id, text, type, impact, urgency, category, escalate_to (or "")
QUEUE = [
    ("C01", "Whole office: no internet since 08:05. Router WAN light red.", "incident", "high", "high", "network", "isp"),
    ("C02", "New starter Esi Quaye needs an account and laptop for Monday.", "service_request", "low", "medium", "account", ""),
    ("C03", "Finance printer prints faded pages.", "incident", "medium", "low", "printer", ""),
    ("C04", "Kofi locked out after holiday, cannot work.", "incident", "low", "high", "account", ""),
    ("C05", "Tracker website down for customers; vendor hosts it.", "incident", "high", "high", "application", "vendor"),
    ("C06", "Install VLC on reception PC.", "service_request", "low", "low", "software", ""),
    ("C07", "Dispatch PC very slow; disk 99% full.", "incident", "low", "medium", "hardware", ""),
    ("C08", "Monthly updates on all PCs this Saturday.", "change", "high", "low", "software", ""),
    ("C09", "Call centre headsets: audio from speakers on 6 PCs after update.", "incident", "medium", "high", "peripheral", ""),
    ("C10", "Phone of sales manager lost in a taxi; has company email.", "incident", "medium", "high", "mobile", ""),
    ("C11", "HR share backup failing for 6 nights.", "incident", "high", "medium", "backup", ""),
    ("C12", "Leaver Abena Mensah: last day today.", "service_request", "medium", "high", "account", ""),
    ("C13", "Projector in meeting room shows no signal.", "incident", "low", "medium", "peripheral", ""),
    ("C14", "Suspicious email with invoice attachment received by 12 staff.", "incident", "high", "high", "security", "security"),
    ("C15", "Request: second monitor for finance assistant.", "service_request", "low", "low", "hardware", ""),
    ("C16", "Wi-Fi in warehouse drops every afternoon.", "incident", "medium", "medium", "network", "network"),
    ("C17", "Give Efua read access to HR policies folder (approved by HR).", "service_request", "low", "low", "account", ""),
    ("C18", "PC restarts by itself in dispatch (known error KB).", "incident", "low", "medium", "hardware", ""),
    ("C19", "Payroll software licence expires tomorrow; payroll runs then.", "incident", "high", "high", "software", "vendor"),
    ("C20", "Change firewall to allow new courier partner API next month.", "change", "medium", "low", "network", "network"),
]
CATS = sorted({q[5] for q in QUEUE})


def seed_cap():
    made, b = [], cap()
    _put(b / "queue.csv", _csv(["id", "description"], [(q[0], q[1]) for q in QUEUE]), made)
    _put(b / "escalation-contacts.md", "# Escalation contacts\n\n- isp: internet provider NOC\n- vendor: the system's supplier\n- network: KFL regional network team (Lagos)\n"
         "- security: KFL SOC (Nairobi)\n\nEverything else the Accra desk resolves itself.\n", made)
    return _done(b, made)


def its_cap_m1():
    r = Report("IT Support Capstone Mission 1: Run the desk")
    rows = _rows(r, cap() / "ticket-log.csv", "write ITS/CAP/ticket-log.csv (id,type,impact,urgency,priority,category,escalated_to,action)")
    got = {x.get("id", "").upper(): x for x in rows}
    n = len(QUEUE)
    t = sum(_norm(got.get(q[0], {}).get("type")) == q[2] for q in QUEUE)
    r.check(t >= n - 2, f"Types right: {t}/{n}", "incident, service_request, change")
    p = sum(got.get(q[0], {}).get("priority", "").upper() == MATRIX[(q[3], q[4])] for q in QUEUE)
    r.check(p >= n - 3, f"Priorities right: {p}/{n}", "impact x urgency matrix")
    c = sum(_norm(got.get(q[0], {}).get("category")) == q[5] for q in QUEUE)
    r.check(c >= n - 3, f"Categories right: {c}/{n}", "categories: " + ", ".join(CATS))
    e = sum(_norm(got.get(q[0], {}).get("escalated_to")) == (q[6] or "none") for q in QUEUE)
    r.check(e >= n - 1, f"Escalation right: {e}/{n}", "escalated_to: isp, vendor, network, security or none")
    r.check(rows and all(len(got.get(q[0], {}).get("action", "")) >= 20 for q in QUEUE), "An action recorded for every ticket", "what you did or will do, 20+ characters")
    return r


def its_cap_m2():
    r = Report("IT Support Capstone Mission 2: Week report and knowledge updates")
    _proof(r, cap() / "week-report.md", ["summary", "volume", "priorities and sla", "escalations", "problems", "improvements"], 400)
    arts = sorted((cap() / "kb").glob("KB-*.md")) if (cap() / "kb").is_dir() else []
    good = sum(all(any(h.startswith(k) for h in _heads(_txt(a))) for k in KB) for a in arts)
    r.check(good >= 2, f"Two or more new KB articles in ITS/CAP/kb/ ({good})", "use the U1 KB template")
    t = _txt(cap() / "handover.md")
    r.check(len(re.findall(r"C\d\d", t)) >= 3 and len(t.split()) >= 80, "Handover lists open tickets for the next shift", "write ITS/CAP/handover.md")
    return r


SEEDS = {"its-m3": seed_m3, "its-m4": seed_m4, "its-m5": seed_m5, "its-m6": seed_m6, "its-m7": seed_m7, "its-m8": seed_m8, "its-cap": seed_cap}
CHECKS = {f"its-m{u}-m{m}": globals()[f"its_m{u}_m{m}"] for u in range(3, 8) for m in (1, 2, 3)}
CHECKS.update({"its-m8-m1": its_m8_m1, "its-m8-m2": its_m8_m2, "its-cap-m1": its_cap_m1, "its-cap-m2": its_cap_m2})
