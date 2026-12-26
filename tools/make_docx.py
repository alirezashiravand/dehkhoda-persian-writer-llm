#!/usr/bin/env python3
"""Build a Persian Word report (.docx) from the same JSON spec as make_report.py.

    python3 tools/make_docx.py report.json -o report.docx
    python3 tools/make_docx.py report.json --check      # only validate structure and argument
    python3 tools/make_docx.py report.json --strict     # refuse to build while a rule is broken

The document always has: a cover page (title, subtitle, team, author, date), a table of
contents, an executive summary, an introduction (what the report says, data sources, what is
explained), sections with concrete headings, a numbered caption under every figure and table,
bullet lists that are introduced or summed up, a closing summary of several paragraphs, and
next steps. Everything is right-to-left with Vazirmatn as the complex-script font.

Charts are rendered to PNG with Playwright or a local Chrome/Chromium if one is available;
tables, text and lists are native Word content. Standard library only.
"""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

import _render as R

FONT = "Vazirmatn"
W_NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"')
NATIVE = {"text", "bullets", "table", "comparison", "callout", "image", "insight", "card"}


def plain(s):
    s = "" if s is None else str(s)
    return R._fix.fix(s) if R.FA_RE.search(s) else s


def val(v):
    if isinstance(v, dict):
        return plain(v.get("chip") or v.get("id") or v.get("text") or "")
    return re.sub("<[^>]+>", "", R.fnum(v)) if isinstance(v, (int, float)) else plain(v)


def run(text, bold=False, size=None, color=None):
    props = ("<w:b/><w:bCs/>" if bold else "") + ('<w:color w:val="%s"/>' % color if color else "") + \
            ('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size) if size else "") + "<w:rtl/>"
    return '<w:r><w:rPr>%s</w:rPr><w:t xml:space="preserve">%s</w:t></w:r>' % (props, escape(text))


def runs(text, **kw):
    """Plain text with **bold** spans."""
    parts = re.split(r"\*\*([^*]+)\*\*", plain(text))
    return "".join(run(p, bold=bool(i % 2) or kw.get("bold", False), size=kw.get("size"), color=kw.get("color")) for i, p in enumerate(parts) if p)


def para(inner, style=None, jc=None, num=False, keep=False, page_break=False):
    ppr = ('<w:pStyle w:val="%s"/>' % style if style else "") + ("<w:keepNext/>" if keep else "") + \
          ("<w:pageBreakBefore/>" if page_break else "") + ('<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>' if num else "") + \
          "<w:bidi/>" + ('<w:jc w:val="%s"/>' % jc if jc else "")
    return "<w:p><w:pPr>%s</w:pPr>%s</w:p>" % (ppr, inner)


def labelled(label, text):
    return para(run(label + " ", bold=True) + runs(text), jc="both")


def table_xml(columns, rows):
    def tc(text, head=False):
        shade = '<w:shd w:val="clear" w:color="auto" w:fill="F1F2F4"/>' if head else ""
        return '<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/>%s</w:tcPr>%s</w:tc>' % (shade, para(run(text, bold=head, size=20)))
    border = "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="C4C7CC"/>' % k for k in ("top", "left", "bottom", "right", "insideH", "insideV"))
    body = "<w:tr><w:trPr><w:tblHeader/></w:trPr>%s</w:tr>" % "".join(tc(val(c), True) for c in columns)
    body += "".join("<w:tr>%s</w:tr>" % "".join(tc(val(c)) for c in r) for r in rows)
    return ('<w:tbl><w:tblPr><w:bidiVisual/><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>%s</w:tblBorders>'
            '<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
            '</w:tblPr>%s</w:tbl>' % (border, body))


# --- images ------------------------------------------------------------------------------------

def image_size(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    i = 2                                                   # JPEG: walk segments to a SOF marker
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + size
    return 1600, 900


def trim_png(data):
    """Crop white rows from the bottom of an 8-bit RGB/RGBA PNG (used for whole-window screenshots)."""
    import zlib
    try:
        w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", data[16:29])
        bpp = {2: 3, 6: 4}.get(ctype)
        if depth != 8 or interlace or not bpp:
            return data
        raw, i = b"", 8
        while i < len(data):
            n, kind = struct.unpack(">I", data[i:i + 4])[0], data[i + 4:i + 8]
            if kind == b"IDAT":
                raw += data[i + 8:i + 8 + n]
            i += 12 + n
        raw, stride = zlib.decompress(raw), w * bpp
        rows, prev = [], bytearray(stride)
        for y in range(h):
            f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b, c = prev[x], (prev[x - bpp] if x >= bpp else 0)
                if f == 1:
                    line[x] = (line[x] + a) & 255
                elif f == 2:
                    line[x] = (line[x] + b) & 255
                elif f == 3:
                    line[x] = (line[x] + ((a + b) >> 1)) & 255
                elif f == 4:
                    pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                    line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
            rows.append(bytes(line))
            prev = line
        keep = h
        while keep > 1 and all(v >= 250 for v in rows[keep - 1]):
            keep -= 1
        keep = min(h, keep + 16)
        chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
        return (data[:8] + chunk(b"IHDR", struct.pack(">IIBBBBB", w, keep, 8, ctype, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + r for r in rows[:keep]), 6)) + chunk(b"IEND", b""))
    except Exception:
        return data


def chart_png(block, theme=None):
    """Render one component to PNG. Returns bytes, or None when no browser is available."""
    b = {k: v for k, v in block.items() if k not in ("caption", "finding", "message", "title", "_no", "_kind")}
    body = ('<style>html,body{background:#fff!important;margin:0!important;padding:0!important}</style>'
            '<div id="c" style="width:900px;padding:14px 18px;background:#fff">%s</div>' % R.COMPONENTS[b["type"]](b))
    page = R.page("chart", body, "is-report", theme).replace("<html ", '<html style="background:#fff" ', 1)
    tmp = tempfile.mkdtemp()
    src, out = os.path.join(tmp, "c.html"), os.path.join(tmp, "c.png")
    with open(src, "w", encoding="utf-8") as fh:
        fh.write(page)
    try:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                br = p.chromium.launch()
                pg = br.new_page(viewport={"width": 960, "height": 700}, device_scale_factor=2)
                pg.goto("file://" + src)
                pg.query_selector("#c").screenshot(path=out)
                br.close()
        except Exception:
            exe = next((e for e in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge") if shutil.which(e)), None) or next(
                (e for e in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                             "/Applications/Chromium.app/Contents/MacOS/Chromium",
                             "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                             r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                             r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.isfile(e)), None)
            if not exe:
                return None
            subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                            "--window-size=936,1100", "--screenshot=" + out, "file://" + src], capture_output=True, timeout=60)
            with open(out, "rb") as fh:
                return trim_png(fh.read())
        with open(out, "rb") as fh:
            return fh.read()
    except Exception:
        return None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class Doc:
    def __init__(self, theme=None):
        self.body, self.media, self.notes, self.theme = [], [], [], theme

    def add(self, xml):
        self.body.append(xml)

    def picture(self, data, ext, alt=""):
        self.media.append((data, ext))
        n = len(self.media)
        w, h = image_size(data)
        cx = 5600000
        cy = int(cx * h / max(w, 1))
        self.add(para(
            '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="fig%d" descr="%s"/>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="%d" name="fig%d"/><pic:cNvPicPr/></pic:nvPicPr>'
            '<pic:blipFill><a:blip r:embed="rIdImg%d"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>' % (cx, cy, n, n, escape(alt, {'"': "&quot;"}), n, n, n, cx, cy), jc="center", keep=True))

    def block(self, b):
        if "columns" in b and "type" not in b:
            for col in b["columns"]:
                for x in col:
                    self.block(x)
            return
        kind = b.get("type")
        if kind == "text":
            for p in re.split(r"\n\s*\n", b.get("text", "").strip()):
                self.add(para(runs(p), jc="both"))
        elif kind == "bullets":
            if b.get("intro"):
                self.add(para(runs(b["intro"]), keep=True))
            for item in b.get("items", []):
                self.add(para(runs(item), style="ListParagraph", num=True))
            if b.get("summary"):
                self.add(para(runs(b["summary"]), jc="both"))
        elif kind in ("insight", "card"):
            self.add(para(runs(b.get("text", ""), bold=kind == "insight"), style="Callout"))
            for item in b.get("points") or b.get("items") or []:
                self.add(para(runs(item), style="ListParagraph", num=True))
        elif kind == "callout":
            self.add(para(run("احتیاط: " if b.get("kind") == "caution" else "نکته: ", bold=True) + runs(b.get("text", "")), style="Callout"))
        elif kind == "table":
            self.add(table_xml(b.get("columns", []), b.get("rows", [])))
        elif kind == "comparison":
            rows = [[r["label"], r.get("before"), r.get("after"), r.get("target"),
                     R.STATUS_WORD[r.get("status") or R.status_of(r.get("after"), r.get("target"), r.get("higher_is_better", True))]] for r in b.get("rows", [])]
            self.add(table_xml(["شاخص", "قبل", "بعد", "هدف", "وضعیت"], rows))
        elif kind == "image":
            if b.get("src") and os.path.isfile(b["src"]):
                with open(b["src"], "rb") as fh:
                    self.picture(fh.read(), "jpeg" if b["src"].lower().endswith((".jpg", ".jpeg")) else "png", b.get("caption", ""))
            else:
                self.add(para(run("[محل تصویر]", color="9C9C9C"), jc="center", style="Callout"))
        elif kind in R.COMPONENTS:
            png = chart_png(b, self.theme)
            if png:
                self.picture(png, "png", b.get("caption", ""))
            else:
                self.notes.append("«%s» رندر نشد: برای جاسازی نمودار به Playwright یا Chrome نیاز است." % kind)
                self.add(para(run("[نمودار %s: برای جاسازی به Chrome نیاز است]" % kind, color="9C9C9C"), jc="center", style="Callout"))
        if b.get("_no"):
            self.add(para(run("%s %s: " % (b["_kind"], R.fa(b["_no"])), bold=True, size=20) + runs(b.get("caption", ""), size=20), style="Caption", jc="center"))
        if b.get("finding"):
            self.add(labelled("یافته:", b["finding"]))
        if b.get("message"):
            self.add(labelled("پیام:", b["message"]))


def build(spec, theme=None):
    d = Doc(theme)
    sections = spec.get("sections", [])
    # الف: cover page
    d.add(para("", jc="center") * 6)
    d.add(para(runs(spec.get("title", "")), style="Title", jc="center"))
    if spec.get("subtitle"):
        d.add(para(runs(spec["subtitle"]), style="Subtitle", jc="center"))
    d.add(para("", jc="center") * 4)
    for key, label in (("team", "تهیه‌شده در"), ("author", "نویسنده"), ("date", "تاریخ")):
        if spec.get(key):
            d.add(para(run(label + ": ", color="666666") + runs(spec[key], bold=True), jc="center"))
    # ج: table of contents (a real Word field with cached entries)
    heads = ["خلاصهٔ مدیریتی", "مقدمه"] + ["%s. %s" % (R.fa(n), plain(s.get("title", ""))) for n, s in enumerate(sections, 1)] + ["جمع‌بندی", "قدم‌های بعدی"]
    d.add(para(runs("فهرست مطالب"), style="TOCHeading", page_break=True))
    begin = ('<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
             '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
    for i, h in enumerate(heads):
        d.add(para((begin if i == 0 else "") + run(h) + ('<w:r><w:fldChar w:fldCharType="end"/></w:r>' if i == len(heads) - 1 else ""), style="TOC1"))
    # executive summary
    sm = spec.get("summary") or {}
    d.add(para(runs("خلاصهٔ مدیریتی"), style="Heading1", page_break=True))
    for key, label in (("answer", "پاسخ:"), ("evidence", "دلیل اصلی:"), ("recommendation", "توصیه:"), ("unknown", "آنچه نمی‌دانیم:")):
        if sm.get(key):
            d.add(labelled(label, sm[key]))
    # ب: introduction
    intro = spec.get("introduction") or {}
    d.add(para(runs("مقدمه"), style="Heading1"))
    if intro.get("about"):
        d.add(para(runs(intro["about"]), jc="both"))
    src = intro.get("sources") or []
    src = [src] if isinstance(src, str) else src
    if src:
        d.add(para(runs("داده‌های این گزارش از این منابع آمده است:"), keep=True))
        for item in src:
            d.add(para(runs(item), style="ListParagraph", num=True))
    if intro.get("scope"):
        d.add(para(runs(intro["scope"]), jc="both"))
    for n, s in enumerate(sections, 1):
        d.add(para(run(R.fa(n) + ". ", bold=True) + runs(s.get("title", "")), style="Heading1"))
        for b in s.get("blocks", []):
            d.block(b)
        if s.get("takeaway"):
            d.add(labelled("پس:", s["takeaway"]))
    # ی: closing summary
    d.add(para(runs("جمع‌بندی"), style="Heading1"))
    for p in R.summary_paragraphs(spec):
        d.add(para(runs(p), jc="both"))
    for c in spec.get("caveats", []):
        d.add(para(run("احتیاط: ", bold=True) + runs(c), style="Callout"))
    if spec.get("next_steps"):
        d.add(para(runs("قدم‌های بعدی"), style="Heading1"))
        d.add(table_xml(["اقدام", "مسئول", "تا تاریخ"], [[n.get("action"), n.get("owner"), n.get("due")] for n in spec["next_steps"]]))
    return d


def style(sid, name, based="Normal", ppr="", rpr="", kind="paragraph"):
    return ('<w:style w:type="%s" w:styleId="%s"><w:name w:val="%s"/>%s<w:qFormat/><w:pPr><w:bidi/>%s</w:pPr><w:rPr>%s</w:rPr></w:style>'
            % (kind, sid, name, '<w:basedOn w:val="%s"/>' % based if based else "", ppr, rpr))


def styles_xml():
    sz = lambda n: '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (n, n)
    bold = "<w:b/><w:bCs/>"
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles %s><w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>%s<w:lang w:val="en-US" w:bidi="fa-IR"/></w:rPr></w:rPrDefault>'
            '<w:pPrDefault><w:pPr><w:bidi/><w:spacing w:after="160" w:line="360" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>%s</w:styles>'
            % (W_NS, FONT, FONT, FONT, sz(24), "".join([
                '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:bidi/></w:pPr></w:style>',
                style("Title", "Title", ppr='<w:spacing w:after="120"/>', rpr=bold + sz(56)),
                style("Subtitle", "Subtitle", rpr='<w:color w:val="666666"/>' + sz(32)),
                style("Heading1", "heading 1", ppr='<w:keepNext/><w:spacing w:before="360" w:after="160"/><w:outlineLvl w:val="0"/>', rpr=bold + sz(34)),
                style("Heading2", "heading 2", ppr='<w:keepNext/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="1"/>', rpr=bold + sz(28)),
                style("TOCHeading", "TOC Heading", ppr='<w:spacing w:after="240"/>', rpr=bold + sz(34)),
                style("TOC1", "toc 1", ppr='<w:tabs><w:tab w:val="left" w:leader="dot" w:pos="9000"/></w:tabs><w:spacing w:after="100"/>'),
                style("Caption", "caption", ppr='<w:spacing w:before="60" w:after="200"/>', rpr='<w:color w:val="444444"/>' + sz(20)),
                style("ListParagraph", "List Paragraph", ppr='<w:spacing w:after="80"/><w:ind w:start="720" w:hanging="360"/>'),
                style("Callout", "Callout", ppr='<w:shd w:val="clear" w:color="auto" w:fill="F4F4F5"/><w:spacing w:before="120" w:after="200"/>'),
            ])))


def write(doc, path):
    rels = ['<Relationship Id="rIdS" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rIdN" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
            '<Relationship Id="rIdT" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
            '<Relationship Id="rIdF" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>']
    rels += ['<Relationship Id="rIdImg%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image%d.%s"/>' % (i, i, ext)
             for i, (_, ext) in enumerate(doc.media, 1)]
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdF"/><w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1418" w:header="708" w:footer="708" w:gutter="0"/><w:titlePg/><w:bidi/></w:sectPr>')
    document = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document %s><w:body>%s%s</w:body></w:document>' % (W_NS, "".join(doc.body), sect)
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    files = {
        "[Content_Types].xml": head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
        + "".join('<Override PartName="/word/%s.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.%s+xml"/>' % kv
                  for kv in (("document", "document.main"), ("styles", "styles"), ("numbering", "numbering"), ("settings", "settings"), ("footer1", "footer"))) + "</Types>",
        "_rels/.rels": head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
        "word/_rels/document.xml.rels": head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % "".join(rels),
        "word/document.xml": document,
        "word/styles.xml": styles_xml(),
        "word/settings.xml": head + '<w:settings %s><w:updateFields w:val="true"/></w:settings>' % W_NS,
        "word/numbering.xml": head + '<w:numbering %s><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/><w:lvl w:ilvl="0"><w:start w:val="1"/>'
        '<w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:start="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>'
        '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>' % W_NS,
        "word/footer1.xml": head + '<w:ftr %s><w:p><w:pPr><w:bidi/><w:jc w:val="center"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
        '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:rPr><w:rtl/></w:rPr><w:t>۱</w:t></w:r>'
        '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>' % W_NS,
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(name, data)
        for i, (data, ext) in enumerate(doc.media, 1):
            z.writestr("word/media/image%d.%s" % (i, ext), data)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("-o", "--out")
    ap.add_argument("--theme")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args(argv)
    with open(args.spec, encoding="utf-8") as fh:
        spec = R.prepare_report(json.load(fh))
    warnings = R.validate_report(spec)
    for w in warnings:
        print("هشدار: " + w, file=sys.stderr)
    if args.check or (args.strict and warnings):
        print("%d هشدار" % len(warnings))
        return 1 if warnings else 0
    out = args.out or args.spec.rsplit(".", 1)[0] + ".docx"
    doc = build(spec, args.theme or spec.get("theme"))
    write(doc, out)
    for n in doc.notes:
        print("توجه: " + n, file=sys.stderr)
    print("%s: %d بخش، %d تصویر، %d هشدار. فهرست مطالب هنگام باز شدن در Word به‌روز می‌شود." % (out, len(spec.get("sections", [])), len(doc.media), len(warnings)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
