"""Tiny, valid practice files made with the standard library only (PDF, DOCX, XLSX, JPEG, text)."""
import base64
import io
import zipfile
from xml.sax.saxutils import escape

# 8x8 teal JPEG; a COM (comment) segment is inserted per file so different files differ.
_JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAA0JCgsKCA0LCgsODg0PEyAVExISEyccHhcgLikxMC4pLSwzOko+MzZGNywtQFdBRkxO"
    "UlNSMj5aYVpQYEpRUk//2wBDAQ4ODhMREyYVFSZPNS01T09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09PT09P"
    "T09PT09PT0//wAARCAAIAAgDASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUF"
    "BAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVW"
    "V1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi"
    "4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAEC"
    "AxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVm"
    "Z2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq"
    "8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDBooorc8U//9k="
)
_FIXED_ZIP_TIME = (2027, 1, 1, 0, 0, 0)  # identical inputs give identical bytes (needed for duplicates)


def jpeg(note: str) -> bytes:
    data = note.encode("ascii", "replace")[:60000]
    seg = b"\xff\xfe" + (len(data) + 2).to_bytes(2, "big") + data
    return _JPEG[:2] + seg + _JPEG[2:]


def pdf(lines) -> bytes:
    text = " ".join(f"({_pdf_escape(l)}) Tj 0 -18 Td" for l in lines)
    stream = f"BT /F1 12 Tf 72 760 Td {text} ET".encode("latin-1", "replace")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(out.tell())
        out.write(b"%d 0 obj\n" % i + body + b"\nendobj\n")
    xref = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1))
    for off in offsets:
        out.write(b"%010d 00000 n \n" % off)
    out.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref))
    return out.getvalue()


def _pdf_escape(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _zip(files: dict) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, date_time=_FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text)
    return out.getvalue()


_CT = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>{over}</Types>'
_RELS = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="{target}"/></Relationships>'


def docx(lines) -> bytes:
    paras = "".join(f"<w:p><w:r><w:t xml:space=\"preserve\">{escape(l)}</w:t></w:r></w:p>" for l in lines)
    return _zip({
        "[Content_Types].xml": _CT.format(over='<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'),
        "_rels/.rels": _RELS.format(target="word/document.xml"),
        "word/document.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' + paras + "</w:body></w:document>",
    })


def xlsx(rows) -> bytes:
    def cell(ref, v):
        if isinstance(v, (int, float)):
            return f'<c r="{ref}"><v>{v}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(v))}</t></is></c>'
    body = "".join(
        f'<row r="{i}">' + "".join(cell(f"{chr(65 + j)}{i}", v) for j, v in enumerate(r)) + "</row>"
        for i, r in enumerate(rows, 1))
    return _zip({
        "[Content_Types].xml": _CT.format(over='<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'),
        "_rels/.rels": _RELS.format(target="xl/workbook.xml"),
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
        "xl/worksheets/sheet1.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>' + body + "</sheetData></worksheet>",
    })


def png(w: int, h: int, rgb=(13, 115, 119)) -> bytes:
    """A small solid-colour PNG (stdlib only)."""
    import struct
    import zlib
    raw = b"".join(b"\0" + bytes(rgb) * w for _ in range(h))
    def chunk(t, d):
        return struct.pack("!I", len(d)) + t + d + struct.pack("!I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


HANDBOOK = [
    ("1 Before you drive", ["1.1 Daily vehicle check", "1.2 Documents you must carry"]),
    ("2 Loading safely", ["2.1 Weight limits", "2.2 Securing the load"]),
    ("3 On the road", ["3.1 Speed and rest breaks", "3.2 Night driving"]),
    ("4 Fuel and costs", ["4.1 Fuel cards", "4.2 Receipts"]),
    ("5 Incidents", ["5.1 Breakdowns", "5.2 Accidents"]),
    ("6 Delivery and paperwork", ["6.1 Proof of delivery", "6.2 Returns"]),
    ("7 Vehicle care", ["7.1 Weekly checks", "7.2 Reporting faults"]),
]
HANDBOOK_FAKE_TABLES = [
    ["Item          Check            Who", "Tyres         Pressure, tread  Driver", "Lights        All working      Driver", "Brakes        Test stop        Driver"],
    ["Vehicle       Max load (kg)    Notes", "Van           1,200            No roof load", "Small truck   3,500            Two people to load", "Truck         10,000           Forklift only"],
    ["Fuel card     Daily limit      Approver", "Van           SLE 1,500,000    Depot manager", "Small truck   SLE 3,000,000    Depot manager", "Truck         SLE 6,000,000    Operations"],
]


def odt_messy_handbook() -> bytes:
    """The Week 5 practice document: 14 pages, hand-formatted headings, fake tables, two images without alt text. Invented content."""
    import zipfile
    filler = ("This section explains what KFL drivers must do and why. Follow the steps in order and ask your depot manager "
              "if anything is unclear. Invented practice text for LIL; not real company policy. ")
    body = ['<text:p text:style-name="Title">KFL Driver Handbook</text:p>', '<text:p text:style-name="P0">Version 3 (practice copy)</text:p>',
            '<text:p text:style-name="PB"/>']
    tables = iter(HANDBOOK_FAKE_TABLES)
    for ci, (h1, subs) in enumerate(HANDBOOK):
        body.append(f'<text:p text:style-name="PH1">{escape(h1)}</text:p>')
        body.append(f'<text:p text:style-name="Standard">{escape(filler * 3)}</text:p>')
        if ci in (0, 4):
            n = 1 if ci == 0 else 2
            body.append(f'<text:p text:style-name="Standard"><draw:frame draw:name="Image{n}" text:anchor-type="as-char" svg:width="6cm" svg:height="3cm">'
                        f'<draw:image xlink:href="Pictures/image{n}.png" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/></draw:frame></text:p>')
        for h2 in subs:
            body.append(f'<text:p text:style-name="PH2">{escape(h2)}</text:p>')
            body += [f'<text:p text:style-name="Standard">{escape(filler * 5)}</text:p>'] * 4
            if h2.endswith(("check", "limits", "cards")):
                for line in next(tables):
                    body.append(f'<text:p text:style-name="Mono">{escape(line).replace("  ", " <text:s/>")}</text:p>')
        body.append('<text:p text:style-name="PB"/>')
    ns = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
          'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
          'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
          'xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" office:version="1.3"')
    auto = ('<office:automatic-styles>'
            '<style:style style:name="PH1" style:family="paragraph" style:parent-style-name="Standard"><style:text-properties fo:font-size="16pt" fo:font-weight="bold"/></style:style>'
            '<style:style style:name="PH2" style:family="paragraph" style:parent-style-name="Standard"><style:text-properties fo:font-size="13pt" fo:font-weight="bold" fo:font-style="italic"/></style:style>'
            '<style:style style:name="P0" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:text-align="center"/></style:style>'
            '<style:style style:name="PB" style:family="paragraph" style:parent-style-name="Standard"><style:paragraph-properties fo:break-after="page"/></style:style>'
            '<style:style style:name="Mono" style:family="paragraph" style:parent-style-name="Standard"><style:text-properties style:font-name="Liberation Mono" fo:font-size="10pt"/></style:style>'
            '</office:automatic-styles>')
    content = f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {ns}>{auto}<office:body><office:text>{"".join(body)}</office:text></office:body></office:document-content>'
    styles = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-styles {ns}><office:styles>'
              '<style:style style:name="Standard" style:family="paragraph"><style:text-properties fo:font-size="11pt"/></style:style>'
              '<style:style style:name="Title" style:family="paragraph" style:parent-style-name="Standard"><style:text-properties fo:font-size="24pt" fo:font-weight="bold"/></style:style>'
              '<style:style style:name="Heading_20_1" style:display-name="Heading 1" style:family="paragraph" style:parent-style-name="Standard" style:default-outline-level="1"><style:text-properties fo:font-size="16pt" fo:font-weight="bold"/></style:style>'
              '<style:style style:name="Heading_20_2" style:display-name="Heading 2" style:family="paragraph" style:parent-style-name="Standard" style:default-outline-level="2"><style:text-properties fo:font-size="13pt" fo:font-weight="bold"/></style:style>'
              '</office:styles><office:master-styles><style:master-page style:name="Standard"/></office:master-styles></office:document-styles>')
    manifest = ('<?xml version="1.0" encoding="UTF-8"?>\n<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3">'
                '<manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/>'
                '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
                '<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>'
                '<manifest:file-entry manifest:full-path="Pictures/image1.png" manifest:media-type="image/png"/>'
                '<manifest:file-entry manifest:full-path="Pictures/image2.png" manifest:media-type="image/png"/></manifest:manifest>')
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype", date_time=_FIXED_ZIP_TIME), "application/vnd.oasis.opendocument.text")
        for name, data in (("content.xml", content), ("styles.xml", styles), ("META-INF/manifest.xml", manifest),
                           ("Pictures/image1.png", png(240, 120)), ("Pictures/image2.png", png(240, 120, (232, 106, 79)))):
            info = zipfile.ZipInfo(name, date_time=_FIXED_ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return out.getvalue()


BOOKING_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>KFL booking (practice)</title>
<style>body{font-family:sans-serif;max-width:34rem;margin:2rem auto;padding:0 1rem}label{display:block;margin-top:.8rem}
input,select{width:100%;padding:.4rem;font-size:1rem}button{margin-top:1rem;padding:.5rem 1rem;font-size:1rem}
#err{color:#b00020;font-weight:bold;margin-top:1rem}:focus{outline:3px solid #0d7377}</style></head>
<body><h1>KFL front desk: new booking (practice)</h1>
<p>Practice form for LIL. Nothing is sent anywhere. Sample customer phone: <span id="phone">+232 76 000 000</span> (invented).</p>
<form id="f" novalidate>
<label>Customer name <input id="name" autocomplete="off"></label>
<label>Phone <input id="tel" autocomplete="off"></label>
<label>From <select id="from"><option></option><option>Freetown</option><option>Bo</option><option>Kenema</option><option>Makeni</option></select></label>
<label>To <select id="to"><option></option><option>Freetown</option><option>Bo</option><option>Kenema</option><option>Makeni</option></select></label>
<label>Weight (kg) <input id="kg" inputmode="numeric"></label>
<label>Pick-up date <input id="date" type="date"></label>
<button type="submit">Submit</button></form>
<div id="err" role="alert"></div>
<p id="timer"></p>
<script>
const t0 = Date.now(); const f = document.getElementById('f');
f.addEventListener('submit', e => { e.preventDefault();
  const empty = ['name','tel','from','to','kg','date'].filter(id => !document.getElementById(id).value.trim());
  const err = document.getElementById('err');
  if (empty.length) { err.textContent = 'Error KFL-104: required field missing: ' + empty.join(', '); return; }
  err.textContent = ''; document.getElementById('timer').textContent = 'Saved (practice). Time taken: ' + ((Date.now() - t0) / 1000).toFixed(1) + ' seconds.';
});
</script></body></html>
"""
