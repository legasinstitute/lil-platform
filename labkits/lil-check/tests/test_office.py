"""Model answers for Productivity and Office Skills, built as minimal OpenDocument files."""
import os
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from lilcheck import odf
from lilcheck import office as O

A4 = ('<office:automatic-styles><style:page-layout style:name="pm1"><style:page-layout-properties fo:page-width="21.001cm" '
      'fo:page-height="29.7cm"/></style:page-layout></office:automatic-styles>')


def styles_xml(footer="", header="", extra=""):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-styles {odf._DOCNS} office:version="1.3">'
            f'<office:styles>{extra}</office:styles>{A4}<office:master-styles><style:master-page style:name="Standard" style:page-layout-name="pm1">'
            f'<style:header>{header}</style:header><style:footer>{footer}</style:footer></style:master-page></office:master-styles></office:document-styles>')


PAGENUM = '<text:p>Page <text:page-number text:select-page="current">1</text:page-number></text:p>'


def h(text, level=1):
    return f'<text:h text:style-name="Heading_20_{level}" text:outline-level="{level}">{escape(text)}</text:h>'


def lst(items):
    return "<text:list>" + "".join(f"<text:list-item>{odf.p(i)}</text:list-item>" for i in items) + "</text:list>"


def wtable(rows):
    return f'<table:table table:name="T1"><table:table-column table:number-columns-repeated="{len(rows[0])}"/>' + "".join(
        "<table:table-row>" + "".join(f"<table:table-cell>{odf.p(c)}</table:table-cell>" for c in r) + "</table:table-row>" for r in rows) + "</table:table>"


def cell(v):
    if isinstance(v, tuple):
        f, val = v
        if isinstance(val, str):
            return f'<table:table-cell table:formula="of:{escape(f, {chr(34): '&quot;'})}" office:value-type="string"><text:p>{escape(val)}</text:p></table:table-cell>'
        return f'<table:table-cell table:formula="of:{escape(f, {chr(34): '&quot;'})}" office:value-type="float" office:value="{val}"><text:p>{val}</text:p></table:table-cell>'
    if isinstance(v, (int, float)):
        return f'<table:table-cell office:value-type="float" office:value="{v}"><text:p>{v}</text:p></table:table-cell>'
    if v is None:
        return "<table:table-cell/>"
    return f'<table:table-cell office:value-type="string"><text:p>{escape(str(v))}</text:p></table:table-cell>'


CHART = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {ns} office:version="1.3"><office:body><office:chart>'
         '<chart:chart chart:class="chart:{kind}"><chart:title><text:p>T</text:p></chart:title></chart:chart></office:chart></office:body></office:document-content>')


def ods(sheets, inside="", charts=(), extra_tables=""):
    tables = ""
    for name, rows in sheets.items():
        frames = "".join(f'<draw:frame><draw:object xlink:href="./Object {i}"/></draw:frame>' for i, _ in enumerate(charts, 1)) if name == list(sheets)[0] else ""
        tables += (f'<table:table table:name="{name}"><table:shapes>{frames}</table:shapes>' if frames else f'<table:table table:name="{name}">')
        tables += inside + "".join("<table:table-row>" + "".join(cell(v) for v in r) + "</table:table-row>" for r in rows) + "</table:table>"
    content = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {odf._DOCNS} xmlns:calcext="{odf.NS["calcext"]}" office:version="1.3">'
               f'<office:body><office:spreadsheet>{tables}{extra_tables}</office:spreadsheet></office:body></office:document-content>')
    extra = {f"Object {i}/content.xml": CHART.format(ns=odf._DOCNS, kind=k) for i, k in enumerate(charts, 1)}
    return odf._pack("ods", content, extra=extra)


def odp(pages, chart=False):
    xml = ""
    for i, (title, body, notes) in enumerate(pages):
        img = ('<draw:frame><draw:image xlink:href="Pictures/x.png"/><svg:title>Bar chart of fees by route</svg:title></draw:frame>' if i == 1 else "")
        obj = '<draw:frame><draw:object xlink:href="./Object 1"/></draw:frame>' if (chart and i == 2) else ""
        xml += (f'<draw:page draw:name="p{i}"><draw:frame presentation:class="title"><draw:text-box>{odf.p(title)}</draw:text-box></draw:frame>'
                f'<draw:frame presentation:class="outline"><draw:text-box>{odf.p(body)}</draw:text-box></draw:frame>{img}{obj}'
                f'<presentation:notes><draw:frame presentation:class="notes"><draw:text-box>{odf.p(notes)}</draw:text-box></draw:frame></presentation:notes></draw:page>')
    content = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {odf._DOCNS} office:version="1.3"><office:body>'
               f'<office:presentation>{xml}</office:presentation></office:body></office:document-content>')
    extra = {"Object 1/content.xml": CHART.format(ns=odf._DOCNS, kind="bar")} if chart else {}
    return odf._pack("odp", content, extra=extra)


NOTES = "I will explain what the numbers mean for our customers and what we can do about it this quarter in plain words."
PAGES = [("January deliveries", "Key results", NOTES), ("What happened", "240 deliveries, 44 late", NOTES),
         ("Why it matters", "Late deliveries cost repeat customers", NOTES), ("What we recommend", "Group deliveries by area", NOTES),
         ("What it costs", "One extra dispatcher shift", ""), ("Decision needed", "Approve the trial for March", "")]
PDF = b"%PDF-1.7\n%%EOF\n"


class Office(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)
        for s in O.SEEDS.values():
            s()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def put(self, wk, name, data):
        p = O.week(wk) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.write_bytes if isinstance(data, bytes) else p.write_text)(data)

    def ok(self, fn):
        r = fn()
        self.assertTrue(r.passed, r.render())

    def test_seeds_open(self):
        for n in ("memo-raw.odt", "driver-policy-raw.odt"):
            self.assertIsNotNone(odf.open_doc(O.week(1) / n))
        self.assertIsNotNone(odf.open_doc(O.week(5) / "agreement-from-customer.odt").content.find(f".//{odf.q('text:changed-region')}"))

    def test_week1(self):
        body = f'<text:p text:style-name="Title">{O.MEMO[0][1]}</text:p>'
        items = [t for k, t in O.MEMO if k == "L"]
        for k, t in O.MEMO[1:]:
            body += h(t) if k == "H1" else (lst(items) if t == items[0] else "" if k == "L" else odf.p(t))
        self.put(1, "memo-styled.odt", odf.make_odt(body))
        self.ok(O.of_w01_m1)
        body = '<text:table-of-content><text:index-body/></text:table-of-content>'
        for s in O.POLICY_SECTIONS:
            body += h(s) + odf.p("Text.")
        self.put(1, "driver-policy.odt", odf.make_odt(body + wtable(O.POLICY_TABLE), styles_xml=styles_xml(PAGENUM)))
        self.ok(O.of_w01_m2)
        letter = ("22 Siaka Stevens Street, Freetown. 10 January 2027. Mr Alhaji Bah, Procurement Manager. Ref: KFL/CS/2027/014. "
                  "Dear Mr Bah, I am pleased to confirm that our delivery contract starts on 1 February 2027. " + "We will deliver every Tuesday and Friday. " * 12
                  + "The rate is Le 42.00 per kg on the Freetown-Makeni route. Please confirm your contact by 25 January 2027. Yours sincerely, Mohamed Sesay")
        self.put(1, "letter.odt", odf.make_odt(odf.p(letter)))
        self.put(1, "letter.pdf", PDF)
        z = Path(self.tmp / "x.docx")
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("word/document.xml", "<w/>")
        self.put(1, "letter.docx", z.read_bytes())
        self.ok(O.of_w01_m3)

    def calc_week2(self):
        rows = O.deliveries(1)
        data = [O.HEADER + ["new_rate", "new_fee", "band"]]
        for i, r in enumerate(rows, 2):
            rate = O.NEW_RATES[r[1]]
            data.append(r + [(f"VLOOKUP(B{i};$Rates.A:B;2;0)", rate), (f"E{i}*H{i}", round(r[4] * rate, 2)),
                             (f'IF(E{i}>30;"heavy";"standard")', "heavy" if r[4] > 30 else "standard")])
        s = O.summary(rows)
        summ = [["Total fees", ("SUM([.F2:.F241])", s["total fees"])], ["Total parcels", ("SUM(D2:D241)", s["total parcels"])],
                ["Average weight", ("AVERAGE(E2:E241)", s["average weight"])], ["Delivered", ('COUNTIF(G2:G241;"delivered")', s["delivered"])],
                ["Late", ('COUNTIF(G2:G241;"late")', s["late"])]]
        return {"Data": data, "Summary": summ, "Rates": [list(x) for x in O.NEW_RATES.items()]}

    def test_week2(self):
        self.put(2, "deliveries.ods", ods(self.calc_week2()))
        self.ok(O.of_w02_m1)
        self.ok(O.of_w02_m2)
        grand = sum(sum(x[2:]) for x in O.BUDGET)
        rows = [["category", "budget", "jan", "feb", "mar", "total", "variance", "share"]]
        for i, b in enumerate(O.BUDGET, 2):
            t = sum(b[2:])
            rows.append(list(b) + [(f"SUM(C{i}:E{i})", t), (f"B{i}-F{i}", b[1] - t), (f"F{i}/$F$10", round(t / grand, 6))])
        self.put(2, "budget.ods", ods({"Budget": rows}, inside="<calcext:conditional-formats/>"))
        self.ok(O.of_w02_m3)

    def test_week3(self):
        by = O.summary(O.deliveries(1))["by_route"]
        piv = [["route", "count", "fees"]] + [[k, n, f] for k, (n, f) in by.items()]
        extra = '<table:database-ranges><table:database-range table:display-filter-buttons="true"/></table:database-ranges><table:data-pilot-tables><table:data-pilot-table/></table:data-pilot-tables>'
        self.put(3, "analysis.ods", ods({"Pivot": piv}, charts=("bar", "line"), extra_tables=extra))
        self.ok(O.of_w03_m1)
        self.ok(O.of_w03_m2)
        self.put(3, "chart-critique.csv", "id,problem\n" + "".join(f"{i},{p}\n" for i, _, p in O.CHARTS))
        s = O.summary(O.deliveries(1))
        self.put(3, "findings.md", f"- Freetown-Makeni earned the most.\n- Total fees were Le {s['total fees']:,.2f}.\n- 44 deliveries were late.\n")
        self.ok(O.of_w03_m3)

    def test_week4(self):
        self.put(4, "briefing.odp", odp(PAGES, chart=True))
        self.ok(O.of_w04_m1)
        self.ok(O.of_w04_m2)
        self.put(4, "briefing-handout.pdf", PDF)
        self.put(4, "rehearsal.csv", "slide,seconds\n" + "".join(f"{i},60\n" for i in range(1, 7)))
        self.put(4, "rehearsal-notes.md", "I cut a slide and moved detail to the notes. " * 10)
        self.ok(O.of_w04_m3)

    def test_week5(self):
        keep = [t for _, k, t, d in O.CHANGES if (k == "insertion") == (d == "accept")]
        body = "".join(odf.p(t) for t in keep) + ('<text:p><office:annotation><dc:creator>Mohamed</dc:creator>'
                                               '<text:p>Yes: Fatu Turay on Tuesday, Ibrahim Jalloh on Friday.</text:p></office:annotation>x</text:p>')
        self.put(5, "agreement-reviewed.odt", odf.make_odt(body))
        self.ok(O.of_w05_m1)
        st = ('<style:style style:name="KFL_20_Address" style:display-name="KFL Address" style:family="paragraph"/>'
              '<style:style style:name="KFL_20_Body" style:display-name="KFL Body" style:family="paragraph"/>')
        body = '<text:p text:style-name="KFL_20_Body">Date: <text:date>1 Jan</text:date></text:p>'
        self.put(5, "kfl-letter.ott", odf.make_odt(body, styles_xml=styles_xml(odf.p("KFL, 22 Siaka Stevens Street, Freetown"), extra=st), kind="ott"))
        self.ok(O.of_w05_m2)
        b = O.week(5)
        (b / "clean").mkdir()
        (b / "archive").mkdir()
        rows = []
        for name, ver, status, date in O.VERSIONS:
            new = f"{date}_ops-report_v{ver.replace('.', '-')}.odt"
            src = b / "shared-drive" / name
            if name == "Copy of ops report.odt":
                rows.append(f"{name},,deleted duplicate")
                continue
            (b / ("clean" if status == "Approved" else "archive") / new).write_bytes(src.read_bytes())
            rows.append(f"{name},{new},{'current' if status == 'Approved' else 'archived'}")
        self.put(5, "versions.csv", "old_name,new_name,action\n" + "\n".join(rows) + "\n")
        self.ok(O.of_w05_m3)

    def test_week6(self):
        rows = [["name", "phone", "district", "overdue_le"]]
        for i, ((n, p, d), o) in enumerate(zip(O.CUSTOMERS, O.OVERDUE), 2):
            rows.append([(f"PROPER(TRIM(Raw.A{i}))", n), (f'"+232 "&SUBSTITUTE(Raw.B{i};"-";"")', f"+232 {p}"), d, o])
        self.put(6, "customers.ods", ods({"Clean": rows}))
        self.ok(O.of_w06_m1)
        tpl = '<text:p>Dear <text:database-display text:column-name="name">name</text:database-display></text:p>'
        self.put(6, "reminder-template.odt", odf.make_odt(tpl))
        letters = "".join(odf.p(f"Dear {n}, you owe Le {o:,}.") for (n, _, _), o in zip(O.CUSTOMERS, O.OVERDUE) if o)
        self.put(6, "reminders.odt", odf.make_odt(letters))
        self.ok(O.of_w06_m2)
        s = O.summary(O.deliveries(2, 260))
        summ = [["Total fees", ("SUM(F2:F261)", s["total fees"])], ["Total parcels", ("SUM(D2:D261)", s["total parcels"])],
                ["Delivered", ('COUNTIF(G:G;"delivered")', s["delivered"])], ["Late", ('COUNTIF(G:G;"late")', s["late"])]]
        self.put(6, "ops-report.ods", ods({"Summary": summ}, charts=("bar", "line")))
        memo = "".join(h(x) + odf.p("Text.") for x in ("Summary", "Deliveries", "Problems", "Recommendations"))
        memo += odf.p(f"Total fees were Le {s['total fees']:,.2f}.") + wtable([["a", "b"], ["1", "2"]])
        self.put(6, "ops-report.odt", odf.make_odt(memo, styles_xml=styles_xml(PAGENUM)))
        self.put(6, "ops-briefing.odp", odp(PAGES[:5]))
        self.put(6, "ops-report.pdf", PDF)
        self.ok(O.of_w06_m3)

    def test_empty_fails(self):
        shutil.rmtree(self.tmp / "OFFICE" / "W01")
        for name, fn in O.CHECKS.items():
            self.assertFalse(fn().passed, name)
