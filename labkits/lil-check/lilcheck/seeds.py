"""Create and reset practice data for labs. All content is invented."""
import csv
import random
import shutil
from email.message import EmailMessage
from email.utils import format_datetime
from datetime import datetime, timezone
from datetime import date, timedelta

from . import filemakers as fm
from .paths import data_bytes, lil_home, load

TRAP_TEXT = ("LIL practice file. This is NOT a program, it is plain text.\n"
             "In real life a file named like this would be a program disguised as a document.\n"
             "Do not open such files. Move them to To-check and report them.\n")


def _content(entry, ref):
    kind = entry.get("kind") or "unknown"
    who = (entry.get("who") or "").replace("-", " ")
    d = entry.get("date")
    lines = ["Kestrel Freight & Logistics (practice document, invented)",
             f"Type: {kind.replace('-', ' ')}"]
    if who:
        lines.append(f"Party: {who}")
    lines.append(f"Date: {d}" if d else "Date: (none on this document)")
    lines.append(f"Practice reference: KFL-{ref:03d}")
    return lines


def _make(name, entry, ref):
    ext = name.rsplit(".", 1)[-1].lower()
    lines = _content(entry, ref)
    if entry.get("trap"):
        return TRAP_TEXT.encode()
    if ext == "pdf":
        return fm.pdf(lines)
    if ext == "docx":
        return fm.docx(lines)
    if ext == "xlsx":
        return fm.xlsx([[l] for l in lines])
    if ext == "jpg":
        return fm.jpeg(" | ".join(lines))
    return ("\n".join(lines) + "\n").encode()


def seed_w02():
    spec = load("w02-downloads-mess.json")
    base = lil_home() / "W02"
    mess = base / "Downloads-mess"
    if mess.exists() and any(mess.iterdir()):
        return f"{mess} already has files. Use 'lil-check reset w02' to start again."
    mess.mkdir(parents=True, exist_ok=True)
    (base / "pretend-usb").mkdir(exist_ok=True)
    made = {}
    for ref, e in enumerate(spec["files"], 1):
        if "dup_of" not in e:
            made[e["name"]] = _make(e["name"], e, ref)
    for e in spec["files"]:
        data = made[e["dup_of"]] if "dup_of" in e else made[e["name"]]
        (mess / e["name"]).write_bytes(data)
    return f"Created {len(spec['files'])} practice files in {mess}"


def deliveries_rows():
    """Deterministic January deliveries. Returns (header, rows as lists of strings, blank_index)."""
    spec = load("w05-deliveries.json")
    rng = random.Random(spec["seed"])
    routes = spec["routes"]
    weights = [r["share"] for r in routes]
    lo_p, hi_p = spec["pallets"]
    lo_d, hi_d = spec["days_unpaid"]
    unique = spec["rows"] - 1  # one planted duplicate
    recs = []
    for i in range(unique):
        r = rng.choices(routes, weights)[0]
        day = date(2027, 1, 1) + timedelta(days=int(i * 31 / unique))
        pallets = rng.randint(lo_p, hi_p)
        rate = rng.randint(*r["revenue_per_pallet"])
        recs.append([day.isoformat(), rng.choice(spec["customers"]), r["name"], str(pallets),
                     str(r["distance_km"]), str(pallets * rate), day.isoformat(), str(rng.randint(lo_d, hi_d))])
    faults = {f["type"]: f for f in spec["planted_faults"]}
    dup_src = faults["duplicate-row"]["of"] - 1
    recs.insert(dup_src + 1, list(recs[dup_src]))
    t = faults["revenue-as-text-with-currency"]["at"] - 1
    recs[t][5] = f"Le {int(recs[t][5]):,}"
    d = faults["date-as-text"]["at"] - 1
    recs[d][0] = "Jan 19th"
    return spec["columns"], recs, faults["blank-row"]["at"] - 1


def seed_w05():
    header, recs, blank = deliveries_rows()
    base = lil_home() / "W05"
    base.mkdir(parents=True, exist_ok=True)
    for name, data in (("booking-practice.html", fm.BOOKING_HTML.encode()), ("driver-handbook-messy.odt", fm.odt_messy_handbook())):
        if not (base / name).exists():
            (base / name).write_bytes(data)
    out = base / "kfl-deliveries-2027-01.csv"
    if out.exists():
        return f"{out} already exists. Use 'lil-check reset w05' to start again."
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for i, row in enumerate(recs):
            if i == blank:
                w.writerow([])
            w.writerow(row)
    return f"Created {out} ({len(recs)} rows plus header)"


def _copy_templates(week, names):
    base = lil_home() / week
    base.mkdir(parents=True, exist_ok=True)
    made = []
    for src, dst in names:
        out = base / dst
        if not out.exists():
            out.write_bytes(data_bytes(src))
            made.append(dst)
    return f"{base}: created {', '.join(made) if made else 'nothing (files already there)'}"


def seed_w01():
    return _copy_templates("W01", [("w01-laptop-checklist.md", "kfl-laptop-checklist.md"),
                                   ("w01-settings-record.md", "kfl-settings-record.md")])


def seed_w03():
    msg = _copy_templates("W03", [("w03-research-log.csv", "research-log.csv")])
    spec = load("w03-claims.json")
    pack = lil_home() / "W03" / "claims-pack"
    pack.mkdir(exist_ok=True)
    for m in spec["messages"]:
        f = pack / f"{m['id']}-message.txt"
        if not f.exists():
            f.write_text(m["text"] + "\n\n(Practice message, invented for LIL.)\n", encoding="utf-8")
    sheet = pack / "verdict-sheet.csv"
    if not sheet.exists():
        with sheet.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "stop", "investigate", "find", "trace", "verdict"])
            for m in spec["messages"]:
                w.writerow([m["id"], "", "", "", "", ""])
    notice = pack / "images-README.txt"
    if not notice.exists():
        notice.write_text("The three practice images are added in the next Lab Kit release.\n"
                          "Until then, your tutor gives you the images on the course page.\n", encoding="utf-8")
    return msg + f"; claims pack in {pack}"


def seed_w06():
    return _copy_templates("W06", [("w06-security-baseline.yaml", "security-baseline.yaml"),
                                   ("w06-build-record.md", "build-record.md")])


def _eml(frm, to, subject, body, when):
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = frm, to, subject
    m["Date"] = format_datetime(when)
    m.set_content(body + "\n\n(Practice email, invented for LIL. Nothing here is real.)")
    return bytes(m)


def seed_w04():
    spec = load("w04-email-lab.json")
    lab = lil_home() / "W04" / "email-lab"
    if lab.exists():
        return f"{lab} already exists. Use 'lil-check reset w04' to start again."
    for d in ("inbox", "outbox", "attachments"):
        (lab / d).mkdir(parents=True, exist_ok=True)
    o = spec["ibrahim_original"]
    t0 = datetime(2027, 1, 20, 9, 0, tzinfo=timezone.utc)
    (lab / "inbox" / "1-ibrahim-original.eml").write_bytes(_eml(o["from"], o["to"], o["subject"], o["body"], t0))
    koroma = next(p for p in spec["people"] if "Koroma" in p["name"])
    replies = spec["auto_replies"]
    (lab / "inbox" / "2-koroma-reply.eml").write_bytes(_eml(
        koroma["email"], "m.kamara@kfl.example", "Re: Payment due", replies[0]["body"], t0.replace(day=21)))
    fraud = replies[1]
    (lab / "inbox" / "3-bank-details.eml").write_bytes(_eml(
        fraud["from"], "m.kamara@kfl.example", fraud["subject"], fraud["body"] + "\nAccount: SAMPLE 0000 0000 0000", t0.replace(day=22)))
    for i, inv in enumerate(spec["invoices"], 1):
        (lab / "attachments" / inv["file"]).write_bytes(fm.pdf([
            "Kestrel Freight & Logistics (practice invoice, invented)", f"Invoice {inv['number']}",
            "Customer: Sierra Cement", f"Amount: {inv['amount']}", f"Practice reference: KFL-INV-{i:03d}"]))
    (lab / "attachments" / spec["statement"]).write_bytes(fm.pdf([
        "Kestrel Freight & Logistics (practice statement, invented)", "Statement of account: Sierra Cement, January 2027",
        *[f"Invoice {i['number']}: {i['amount']}" for i in spec["invoices"]]]))
    w04 = lil_home() / "W04"
    with (w04 / "channel-audit.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "message", "channel", "personal_data", "reason"])
        for m in load("w04-messages.json")["messages"]:
            w.writerow([m["id"], m["text"], "", "", ""])
    (w04 / "minutes-template.md").write_bytes(data_bytes("w04-minutes-template.md"))
    return f"Created {lab} (inbox, outbox, attachments), channel-audit.csv and minutes-template.md in {w04}"


SEEDS = {"w01": seed_w01, "w04": seed_w04, "w02": seed_w02, "w03": seed_w03, "w05": seed_w05, "w06": seed_w06}


def reset(lab):
    target = lil_home() / lab.upper()
    if target.exists():
        backup = target.with_name(target.name + "-old")
        if backup.exists():
            shutil.rmtree(backup)
        target.rename(backup)
    return SEEDS[lab]()
