import hashlib
import os
import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from lilcheck import checks, seeds
from lilcheck.paths import load
import io, re
from lilcheck import filemakers as fm


def fixed_odt():
        src = zipfile.ZipFile(io.BytesIO(fm.odt_messy_handbook()))
        content = src.read("content.xml").decode()
        content = re.sub(r'<text:p text:style-name="PH1">(.*?)</text:p>', r'<text:h text:style-name="Heading_20_1" text:outline-level="1">\1</text:h>', content)
        content = re.sub(r'<text:p text:style-name="PH2">(.*?)</text:p>', r'<text:h text:style-name="Heading_20_2" text:outline-level="2">\1</text:h>', content)
        toc = ('<text:table-of-content text:name="TOC1"><text:table-of-content-source text:outline-level="2"/><text:index-body>'
               + "".join(f'<text:p text:style-name="Contents_20_1">{a}</text:p>' for a, _ in fm.HANDBOOK) + '</text:index-body></text:table-of-content>')
        content = content.replace('<text:p text:style-name="PB"/>', toc + '<text:p text:style-name="PB"/>', 1)
        for t in fm.HANDBOOK_FAKE_TABLES:
            rows = [re.split(r"\s{2,}", l) for l in t]
            tab = ('<table:table table:name="T"><table:table-column table:number-columns-repeated="3"/><table:table-header-rows>'
                   + "<table:table-row>" + "".join(f"<table:table-cell><text:p>{c}</text:p></table:table-cell>" for c in rows[0]) + "</table:table-row></table:table-header-rows>"
                   + "".join("<table:table-row>" + "".join(f"<table:table-cell><text:p>{c}</text:p></table:table-cell>" for c in r) + "</table:table-row>" for r in rows[1:]) + "</table:table>")
            mono = "".join(f'<text:p text:style-name="Mono">{fm.escape(l).replace("  ", " <text:s/>")}</text:p>' for l in t)
            content = content.replace(mono, tab, 1)
        content = content.replace('xlink:actuate="onLoad"/></draw:frame>', 'xlink:actuate="onLoad"/><svg:title>Driver checking tyres before a trip</svg:title></draw:frame>', 1)
        content = content.replace('xlink:actuate="onLoad"/></draw:frame>', 'xlink:actuate="onLoad"/><svg:title>Hazard triangle placed behind a broken-down truck</svg:title></draw:frame>', 1)
        styles = src.read("styles.xml").decode().replace('<style:master-page style:name="Standard"/>',
            '<style:master-page style:name="Standard"><style:footer><text:p><text:page-number text:select-page="current">1</text:page-number></text:p></style:footer></style:master-page>')
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("mimetype", "application/vnd.oasis.opendocument.text")
            for n in src.namelist():
                if n == "mimetype": continue
                z.writestr(n, content if n == "content.xml" else styles if n == "styles.xml" else src.read(n), zipfile.ZIP_DEFLATED)
        return out.getvalue()


class DE(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        os.environ["LIL_HOME"] = str(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("LIL_HOME", None)

    def test_w02_m2_m3(self):
        seeds.seed_w02()
        base = self.tmp / "W02"
        spec = load("w02-downloads-mess.json")["files"]
        kfl = base / "KFL"
        kfl.mkdir()
        want = {}
        for ref, e in enumerate(spec, 1):
            if "dup_of" not in e:
                b = seeds._make(e["name"], e, ref)
                (kfl / f"f{ref}.bin").write_bytes(b)
                if e["name"] in ("invoice sierra cement jan.pdf", "inv 0101 sierra cement.pdf", "fuel prices feb.xlsx"):
                    want[e["name"]] = b
        (base / "find-answers.md").write_text("Sierra Cement invoices: 2\nJanuary photos: 6\nLatest price list: fuel prices 2027-02-01\n")
        with zipfile.ZipFile(base / "2027-02-02_cement-and-fuel_kfl.zip", "w") as z:
            for n, b in want.items():
                z.writestr(n.replace(" ", "_"), b)
        (base / "zip-test").mkdir()
        for n, b in want.items():
            (base / "zip-test" / n.replace(" ", "_")).write_bytes(b)
        self.assertTrue(checks.w02_m2().passed, checks.w02_m2().render())
        (base / "backup-plan.md").write_text("3 copies, 2 media (laptop and USB), 1 off-site in the cloud, weekly")
        bk = base / "pretend-usb" / "backup_2027-02-02"
        shutil.copytree(kfl, bk)
        (base / "backup-log.csv").write_text("date,what,where,restore tested\n2027-02-02,KFL,pretend-usb,yes\n")
        self.assertTrue(checks.w02_m3().passed, checks.w02_m3().render())

    def test_w05_m2(self):
        seeds.seed_w05()
        base = self.tmp / "W05"
        self.assertTrue((base / "booking-practice.html").is_file())
        (base / "2028-01-10_driver-handbook_kfl.odt").write_bytes(base.joinpath("driver-handbook-messy.odt").read_bytes())
        (base / "2028-01-10_driver-handbook_kfl.pdf").write_bytes(b"%PDF-1.4\n")
        self.assertFalse(checks.w05_m2().passed)
        (base / "2028-01-10_driver-handbook_kfl.odt").write_bytes(fixed_odt())
        self.assertTrue(checks.w05_m2().passed, checks.w05_m2().render())

    def test_w05_m1_w03_m3_w06_m1(self):
        b5 = self.tmp / "W05"; b5.mkdir()
        (b5 / "keyboard-times.md").write_text("mouse: 74 seconds\nkeyboard: 41 seconds\n")
        (b5 / "2028-01-10_booking-error_kfl.png").write_bytes(b"\x89PNG")
        (b5 / "it-report.md").write_text("Doing: submit\nExpected: saved\nHappened: Error KFL-104: required field missing\n")
        (b5 / "shortcut-card.md").write_text(" ".join(f"Ctrl+{c}" for c in "ACVXZYSFPW"))
        self.assertTrue(checks.w05_m1().passed, checks.w05_m1().render())
        b3 = self.tmp / "W03"; b3.mkdir()
        (b3 / "image-credits.md").write_text("CC0 https://a.example/1\nCC BY-SA 4.0 https://a.example/2\nAll rights reserved https://a.example/3\n")
        (b3 / "ai-source-check.md").write_text("| src | result |\n|---|---|\n| a | exists |\n| b | does not exist |\n| c | says something different |\n")
        (b3 / "2028-01-10_safety-leaflet_kfl.pdf").write_bytes(b"%PDF-1.7\n")
        self.assertTrue(checks.w03_m3().passed, checks.w03_m3().render())
        b6 = self.tmp / "W06"; b6.mkdir()
        h = hashlib.sha256(b"kit").hexdigest()
        (b6 / "install-log.md").write_text(f"computed {h}\npublished {h}\nremoved: Game, because unused\nremoved: Toolbar, because adware\n")
        (b6 / "doctor-report.txt").write_text("LIL Workstation doctor\n")
        (b6 / "build-record.md").write_text("## 2. Software\n| Program | Version | Source | Checksum verified |\n|---|---|---|---|\n"
                                            + "".join(f"| P{i} | 1.{i} | store | n/a |\n" for i in range(5)) + "\n## 3. Next\n")
        self.assertTrue(checks.w06_m1().passed, checks.w06_m1().render())


if __name__ == "__main__":
    unittest.main()
