"""Minimal OpenDocument reading and writing (stdlib only) for LIL labs and checks.
Reading works on files saved by LibreOffice; writing makes simple practice files that LibreOffice opens."""
import io
import re
import zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

NS = {
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "draw": "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0",
    "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0",
    "xlink": "http://www.w3.org/1999/xlink",
    "svg": "urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0",
    "chart": "urn:oasis:names:tc:opendocument:xmlns:chart:1.0",
    "presentation": "urn:oasis:names:tc:opendocument:xmlns:presentation:1.0",
    "form": "urn:oasis:names:tc:opendocument:xmlns:form:1.0",
    "dc": "http://purl.org/dc/elements/1.1/",
    "calcext": "urn:org:documentfoundation:names:experimental:calc:xmlns:calcext:1.0",
    "loext": "urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0",
}
_FIXED = (2027, 1, 1, 0, 0, 0)
MIME = {"odt": "application/vnd.oasis.opendocument.text", "ott": "application/vnd.oasis.opendocument.text-template",
        "ods": "application/vnd.oasis.opendocument.spreadsheet", "odp": "application/vnd.oasis.opendocument.presentation"}


def q(tag):
    p, t = tag.split(":")
    return f"{{{NS[p]}}}{t}"


class Doc:
    """An opened OpenDocument file: .mime, .content (Element), .styles (Element), .names, .raw(name)."""

    def __init__(self, path):
        self.zip = zipfile.ZipFile(path)
        self.names = self.zip.namelist()
        self.mime = self.zip.read("mimetype").decode().strip() if "mimetype" in self.names else ""
        self.content = ET.fromstring(self.zip.read("content.xml"))
        self.styles = ET.fromstring(self.zip.read("styles.xml")) if "styles.xml" in self.names else ET.Element("x")

    def raw(self, name):
        return self.zip.read(name)

    def text(self):
        return " ".join("".join(e.itertext()) for e in self.content.iter(q("text:p"))) + " " + \
               " ".join("".join(e.itertext()) for e in self.content.iter(q("text:h")))


def open_doc(path):
    try:
        return Doc(path)
    except (zipfile.BadZipFile, KeyError, ET.ParseError, FileNotFoundError):
        return None


# ---------- spreadsheets ----------
def _cell_value(c):
    t = c.get(q("office:value-type"))
    if t in ("float", "percentage", "currency"):
        return float(c.get(q("office:value")))
    if t == "date":
        return c.get(q("office:date-value"))
    if t == "boolean":
        return c.get(q("office:boolean-value")) == "true"
    txt = "\n".join("".join(p.itertext()) for p in c.findall(q("text:p")))
    return txt if txt != "" else None


def sheets(doc):
    """{sheet name: list of rows, each a list of values (None for empty)} with repeats expanded (capped)."""
    out = {}
    for t in doc.content.iter(q("table:table")):
        rows = []
        for r in t.iter(q("table:table-row")):
            cells = []
            for c in r:
                if c.tag not in (q("table:table-cell"), q("table:covered-table-cell")):
                    continue
                n = min(int(c.get(q("table:number-columns-repeated"), "1")), 64)
                cells += [_cell_value(c)] * n
            while cells and cells[-1] is None:
                cells.pop()
            rn = min(int(r.get(q("table:number-rows-repeated"), "1")), 2000)
            rows += [cells] * (rn if cells else min(rn, 1))
        while rows and not rows[-1]:
            rows.pop()
        out[t.get(q("table:name"))] = rows
    return out


def formula_cells(doc, sheet_name):
    for t in doc.content.iter(q("table:table")):
        if t.get(q("table:name")) == sheet_name:
            return [c.get(q("table:formula")) for c in t.iter(q("table:table-cell")) if c.get(q("table:formula"))]
    return []


def charts(doc):
    """List of (chart class, has title) for every embedded chart."""
    out = []
    for o in doc.content.iter(q("draw:object")):
        href = (o.get(q("xlink:href")) or "").lstrip("./").rstrip("/")
        name = f"{href}/content.xml"
        if name in doc.names:
            c = ET.fromstring(doc.raw(name)).find(f".//{q('chart:chart')}")
            if c is not None:
                out.append((c.get(q("chart:class"), "").split(":")[-1], c.find(q("chart:title")) is not None))
    return out


# ---------- writing ----------
_DOCNS = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items() if k not in ("calcext", "loext"))


def _pack(kind, content, styles=None, extra=None):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype", date_time=_FIXED), MIME[kind])
        files = {"content.xml": content, "styles.xml": styles or f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-styles {_DOCNS} office:version="1.3"/>'}
        files.update(extra or {})
        manifest = ('<?xml version="1.0" encoding="UTF-8"?>\n<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3">'
                    f'<manifest:file-entry manifest:full-path="/" manifest:media-type="{MIME[kind]}"/>'
                    + "".join(f'<manifest:file-entry manifest:full-path="{n}" manifest:media-type="text/xml"/>' for n in files)
                    + "</manifest:manifest>")
        files["META-INF/manifest.xml"] = manifest
        for n, d in files.items():
            i = zipfile.ZipInfo(n, date_time=_FIXED)
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, d)
    return out.getvalue()


def make_ods(sheets_rows):
    """sheets_rows: {name: [[values...], ...]}. Numbers become numeric cells; everything else text."""
    tables = []
    for name, rows in sheets_rows.items():
        xr = []
        for row in rows:
            cells = []
            for v in row:
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cells.append(f'<table:table-cell office:value-type="float" office:value="{v}"><text:p>{v}</text:p></table:table-cell>')
                elif v is None or v == "":
                    cells.append("<table:table-cell/>")
                else:
                    cells.append(f'<table:table-cell office:value-type="string"><text:p>{escape(str(v))}</text:p></table:table-cell>')
            xr.append("<table:table-row>" + "".join(cells) + "</table:table-row>")
        tables.append(f'<table:table table:name="{escape(name)}">' + "".join(xr) + "</table:table>")
    content = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {_DOCNS} office:version="1.3"><office:body><office:spreadsheet>'
               + "".join(tables) + "</office:spreadsheet></office:body></office:document-content>")
    return _pack("ods", content)


def make_odt(body_xml, automatic_styles="", styles_xml=None, kind="odt", tracked=""):
    content = (f'<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content {_DOCNS} office:version="1.3">'
               f"<office:automatic-styles>{automatic_styles}</office:automatic-styles><office:body><office:text>{tracked}{body_xml}</office:text></office:body></office:document-content>")
    return _pack(kind, content, styles_xml)


def p(text, style="Standard"):
    return f'<text:p text:style-name="{style}">{escape(text)}</text:p>'


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)
