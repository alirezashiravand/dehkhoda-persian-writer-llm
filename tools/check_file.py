#!/usr/bin/env python3
"""Check (and optionally fix) right-to-left setup in Persian Word, PowerPoint, HTML and PDF files.

    python3 tools/check_file.py report.docx                # report problems
    python3 tools/check_file.py report.docx --fix          # write report.fixed.docx
    python3 tools/check_file.py report.docx --fix --font Vazirmatn --write   # fix in place
    python3 tools/check_file.py deck.pptx --fix
    python3 tools/check_file.py page.html
    python3 tools/check_file.py report.pdf                 # needs pdffonts/pdftotext or pypdf

What is checked:
  docx  section and paragraph direction (w:bidi), run direction (w:rtl), complex-script font
        (w:cs) and language, table column order (w:bidiVisual), left/right alignment traps
  pptx  paragraph direction (rtl="1"), complex-script font (a:cs), table direction
  html  dir="rtl" and lang="fa", a Persian-capable font, letter-spacing, LTR code blocks
  pdf   fonts embedded, Persian text extractable, no presentation-form glyphs (unsearchable text)

Fixes are minimal text edits that keep the OOXML element order Word requires; the XML is not
re-serialised, so namespaces and markup compatibility attributes survive untouched.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET

FA_RE = re.compile("[\u0600-\u06ff\u0750-\u077f\ufb50-\ufdff\ufe70-\ufeff]")
PRESENTATION_FORMS = re.compile("[\ufb50-\ufdff\ufe70-\ufeff]")
PERSIAN_FONTS = ("vazir", "vazirmatn", "sahel", "shabnam", "samim", "tanha", "lalezar", "iransans", "yekan",
                 "estedad", "noto sans arabic", "noto naskh", "b nazanin", "b mitra", "b lotus", "tahoma",
                 "segoe ui", "arial", "times new roman", "dana", "peyda", "kalameh", "morabba")

# OOXML child order (ECMA-376). A new element goes before the first of these that exists.
PPR_AFTER_BIDI = ("adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
                  "suppressOverlap", "jc", "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl",
                  "divId", "cnfStyle", "rPr", "sectPr", "pPrChange")
RPR_AFTER_RTL = ("cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath", "rPrChange")
SECT_AFTER_BIDI = ("rtlGutter", "docGrid", "printerSettings", "sectPrChange")
TBL_AFTER_BIDIVISUAL = ("tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
                        "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription",
                        "tblPrChange")


class Report:
    def __init__(self):
        self.items = []

    def add(self, severity, where, message):
        self.items.append((severity, where, message))

    def print(self, path):
        if not self.items:
            print("%s: تنظیمات راست‌به‌چپ درست است." % path)
            return
        for sev, where, msg in self.items:
            print("%s [%s] %s: %s" % (path, sev, where, msg))


# --- small XML text helpers --------------------------------------------------------

def insert_child(block, parent_tag, new, after_names):
    """Insert `new` into the first <parent_tag> of `block`, before the first child named in after_names."""
    open_m = re.search(r"<%s(?:\s[^>]*)?>" % parent_tag, block)
    if not open_m:
        return None
    close = block.find("</%s>" % parent_tag, open_m.end())
    if close < 0:
        return None
    inner = block[open_m.end():close]
    pos = len(inner)
    for name in after_names:
        m = re.search(r"<w:%s[\s/>]" % name, inner)
        if m and m.start() < pos:
            pos = m.start()
    return block[:open_m.end()] + inner[:pos] + new + inner[pos:] + block[close:]


def innermost(xml, tag):
    """Yield (start, end) spans of <tag> elements that contain no nested <tag>."""
    opens = [m.start() for m in re.finditer(r"<%s[\s>]" % tag, xml)]
    closes = [m.end() for m in re.finditer(r"</%s>" % tag, xml)]
    events = sorted([(p, 1) for p in opens] + [(p, -1) for p in closes])
    stack = []
    for pos, kind in events:
        if kind == 1:
            stack.append([pos, False])
        elif stack:
            start, has_child = stack.pop()
            if stack:
                stack[-1][1] = True
            if not has_child:
                yield start, pos


def text_of(block, tag):
    return "".join(re.findall(r"<%s(?:\s[^>]*)?>([^<]*)</%s>" % (tag, tag), block))


# --- docx -------------------------------------------------------------------------------

def check_docx(path, fix=False, font=None):
    rep = Report()
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        doc = z.read("word/document.xml").decode("utf-8")
        styles = z.read("word/styles.xml").decode("utf-8") if "word/styles.xml" in names else ""
    if not FA_RE.search(text_of(doc, "w:t")):
        rep.add("info", "document", "متن فارسی پیدا نشد؛ چیزی برای بررسی نیست")
        return rep, None

    defaults = re.search(r"<w:docDefaults>.*?</w:docDefaults>", styles, re.S)
    defaults = defaults.group(0) if defaults else ""
    default_bidi = "<w:bidi/>" in defaults or '<w:bidi w:val="1"' in defaults
    default_cs = re.search(r'w:cs="[^"]+"|w:cstheme="[^"]+"', defaults)
    # Persian language in document defaults or in the default paragraph style («Normal»)
    normal = re.search(r'<w:style [^>]*w:default="1"[^>]*>.*?</w:style>', styles, re.S)
    default_lang = re.search(r'<w:lang [^>]*w:bidi="fa', defaults + (normal.group(0) if normal else ""))
    bidi_styles = set(re.findall(r'<w:style [^>]*w:styleId="([^"]+)"[^>]*>(?:(?!</w:style>).)*<w:bidi/>', styles, re.S))

    paragraphs = list(innermost(doc, "w:p"))
    missing_p, missing_r, lr_jc = [], 0, 0
    new_doc, shift = doc, 0
    for start, end in paragraphs:
        block = doc[start:end]
        if not FA_RE.search(text_of(block, "w:t")):
            continue
        style = re.search(r'<w:pStyle w:val="([^"]+)"', block)
        has_bidi = "<w:bidi/>" in block or '<w:bidi w:val="1"' in block or default_bidi or (
            style and style.group(1) in bidi_styles)
        fixed = block
        if not has_bidi:
            missing_p.append(text_of(block, "w:t")[:30])
            if fix:
                if "<w:pPr>" in fixed or "<w:pPr " in fixed:
                    fixed = insert_child(fixed, "w:pPr", "<w:bidi/>", PPR_AFTER_BIDI) or fixed
                else:
                    fixed = re.sub(r"(<w:p(?:\s[^>]*)?>)", r"\1<w:pPr><w:bidi/></w:pPr>", fixed, count=1)
        if re.search(r'<w:jc w:val="(left|right)"', block):
            lr_jc += 1
        # runs with Persian text
        def fix_run(m):
            nonlocal missing_r
            run = m.group(0)
            if not FA_RE.search(text_of(run, "w:t")) or "<w:rtl/>" in run or '<w:rtl w:val="1"' in run:
                return run
            missing_r += 1
            if not fix:
                return run
            if "<w:rPr>" in run or "<w:rPr " in run:
                return insert_child(run, "w:rPr", "<w:rtl/>", RPR_AFTER_RTL) or run
            return re.sub(r"(<w:r(?:\s[^>]*)?>)", r"\1<w:rPr><w:rtl/></w:rPr>", run, count=1)
        fixed = re.sub(r"<w:r(?:\s[^>]*)?>(?:(?!</w:r>).)*</w:r>", fix_run, fixed, flags=re.S)
        if fix and fixed != block:
            new_doc = new_doc[:start + shift] + fixed + new_doc[end + shift:]
            shift += len(fixed) - len(block)

    if missing_p:
        rep.add("warn", "paragraphs", "%d پاراگراف فارسی جهت راست‌به‌چپ (w:bidi) ندارند؛ مثلاً «%s…»"
                % (len(missing_p), missing_p[0]))
    if missing_r:
        rep.add("warn", "runs", "%d تکهٔ متن فارسی w:rtl ندارند؛ علائم و عددها جابه‌جا نمایش داده می‌شوند" % missing_r)
    if lr_jc:
        rep.add("info", "alignment", "%d پاراگراف فارسی w:jc=left/right دارند؛ معنای این دو در پاراگراف "
                "راست‌به‌چپ بین Word و LibreOffice یکسان نیست. «both» یا بدون jc امن‌تر است" % lr_jc)
    # sections
    sects = re.findall(r"<w:sectPr(?:\s[^>]*)?>.*?</w:sectPr>", doc, re.S)
    if any("<w:bidi/>" not in s for s in sects):
        rep.add("warn", "section", "بخش سند راست‌به‌چپ نیست (sectPr/w:bidi): ستون‌ها و حاشیه‌ها چپ‌چین می‌مانند")
        if fix:
            new_doc = re.sub(r"<w:sectPr(?:\s[^>]*)?>.*?</w:sectPr>",
                             lambda m: m.group(0) if "<w:bidi/>" in m.group(0)
                             else insert_child(m.group(0), "w:sectPr", "<w:bidi/>", SECT_AFTER_BIDI) or m.group(0),
                             new_doc, flags=re.S)
    # tables
    tables_missing = 0
    for t in re.findall(r"<w:tbl>.*?</w:tbl>", doc, re.S):
        if FA_RE.search(text_of(t, "w:t")) and "<w:bidiVisual/>" not in t:
            tables_missing += 1
    if tables_missing:
        rep.add("warn", "tables", "%d جدول فارسی ترتیب ستون راست‌به‌چپ (w:bidiVisual) ندارند" % tables_missing)
        if fix:
            def fix_tbl(m):
                t = m.group(0)
                if "<w:bidiVisual/>" in t or not FA_RE.search(text_of(t, "w:t")):
                    return t
                return insert_child(t, "w:tblPr", "<w:bidiVisual/>", TBL_AFTER_BIDIVISUAL) or t
            new_doc = re.sub(r"<w:tbl>.*?</w:tbl>", fix_tbl, new_doc, flags=re.S)
    # fonts and language
    run_cs = re.search(r'<w:rFonts [^>]*w:cs="[^"]+"', doc)
    if not (default_cs or run_cs):
        rep.add("warn", "font", "فونت complex script (w:cs) تعیین نشده؛ Word برای متن فارسی فونت پیش‌فرض سیستم را می‌گذارد"
                + ("" if font else ". با --font Vazirmatn تنظیمش کن"))
    if not default_lang:
        rep.add("info", "language", "زبان پیش‌فرض متن راست‌به‌چپ fa-IR نیست (w:lang w:bidi)؛ غلط‌یاب و شکل رقم‌ها اثر می‌پذیرند")

    new_styles = styles
    if fix and font and styles:
        new_styles = _set_default_font(styles, font)
    out = None
    if fix:
        out = {"word/document.xml": new_doc}
        if new_styles != styles:
            out["word/styles.xml"] = new_styles
        for name, data in out.items():
            ET.fromstring(data.encode("utf-8"))  # fail loudly rather than write broken XML
    return rep, out


def _set_default_font(styles, font):
    """Set the complex-script font and Persian language in docDefaults."""
    m = re.search(r"<w:docDefaults>.*?</w:docDefaults>", styles, re.S)
    if not m:
        block = ('<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:cs="%s"/><w:lang w:bidi="fa-IR"/>'
                 '</w:rPr></w:rPrDefault></w:docDefaults>' % font)
        return re.sub(r"(<w:styles(?:\s[^>]*)?>)", r"\1" + block, styles, count=1)
    d = m.group(0)
    if "<w:rPrDefault>" not in d:
        d = d.replace("<w:docDefaults>", '<w:docDefaults><w:rPrDefault><w:rPr></w:rPr></w:rPrDefault>', 1)
    if "<w:rPr>" not in d.split("</w:rPrDefault>")[0]:
        d = d.replace("<w:rPrDefault>", "<w:rPrDefault><w:rPr></w:rPr>", 1)
    if re.search(r"<w:rFonts [^>]*>", d):
        d = re.sub(r'(<w:rFonts [^>]*?)\s*w:cs="[^"]*"', r"\1", d, count=1)
        d = re.sub(r'\s*w:cstheme="[^"]*"', "", d, count=1)
        d = re.sub(r"<w:rFonts ", '<w:rFonts w:cs="%s" ' % font, d, count=1)
    else:
        d = d.replace("<w:rPrDefault><w:rPr>", '<w:rPrDefault><w:rPr><w:rFonts w:cs="%s"/>' % font, 1)
    if re.search(r"<w:lang [^>]*>", d):
        if "w:bidi=" in d:
            d = re.sub(r'w:bidi="[^"]*"', 'w:bidi="fa-IR"', d, count=1)
        else:
            d = re.sub(r"<w:lang ", '<w:lang w:bidi="fa-IR" ', d, count=1)
    else:
        d = d.replace("</w:rPr></w:rPrDefault>", '<w:lang w:bidi="fa-IR"/></w:rPr></w:rPrDefault>', 1)
    return styles[:m.start()] + d + styles[m.end():]


# --- pptx -------------------------------------------------------------------------------

def check_pptx(path, fix=False, font=None):
    rep = Report()
    out = {}
    with zipfile.ZipFile(path) as z:
        slides = sorted(n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n))
        contents = {n: z.read(n).decode("utf-8") for n in slides}
    total_missing, cs_missing = 0, 0
    for name, xml in contents.items():
        missing = 0

        def fix_p(m):
            nonlocal missing
            p = m.group(0)
            if not FA_RE.search(text_of(p, "a:t")):
                return p
            ppr = re.search(r"<a:pPr(\s[^>]*)?/?>", p)
            if ppr and re.search(r'\srtl="1"', ppr.group(0)):
                return p
            missing += 1
            if not fix:
                return p
            if ppr:
                tag = ppr.group(0)
                new = re.sub(r'\srtl="0"', "", tag)
                new = new.replace("<a:pPr", '<a:pPr rtl="1"', 1)
                return p.replace(tag, new, 1)
            return re.sub(r"(<a:p(?:\s[^>]*)?>)", r'\1<a:pPr rtl="1"/>', p, count=1)

        new = re.sub(r"<a:p(?:\s[^>]*)?>(?:(?!</a:p>).)*</a:p>", fix_p, xml, flags=re.S)
        total_missing += missing
        fa_runs = [r for r in re.findall(r"<a:r>.*?</a:r>", xml, re.S) if FA_RE.search(text_of(r, "a:t"))]
        cs_missing += sum(1 for r in fa_runs if "<a:cs " not in r)
        if fix and font:
            def add_cs(m):
                r = m.group(0)
                if not FA_RE.search(text_of(r, "a:t")) or "<a:cs " in r:
                    return r
                if re.search(r"<a:rPr[^>]*/>", r):
                    return re.sub(r"<a:rPr([^>]*)/>", r'<a:rPr\1><a:cs typeface="%s"/></a:rPr>' % font, r, count=1)
                if "<a:rPr" in r:
                    return r.replace("</a:rPr>", '<a:cs typeface="%s"/></a:rPr>' % font, 1)
                return r.replace("<a:r>", '<a:r><a:rPr><a:cs typeface="%s"/></a:rPr>' % font, 1)
            new = re.sub(r"<a:r>.*?</a:r>", add_cs, new, flags=re.S)
        if fix and new != xml:
            ET.fromstring(new.encode("utf-8"))
            out[name] = new
    if total_missing:
        rep.add("warn", "paragraphs", "%d پاراگراف فارسی rtl=\"1\" ندارند؛ علائم و ترتیب واژه‌ها به هم می‌ریزد" % total_missing)
    if cs_missing:
        rep.add("info", "font", "%d تکهٔ متن فارسی فونت complex script (a:cs) ندارند و فونت را از قالب می‌گیرند"
                % cs_missing + ("" if font else "؛ با --font Vazirmatn تنظیمش کن"))
    return rep, (out if fix else None)


# --- html -------------------------------------------------------------------------------

def check_html(path):
    rep = Report()
    html = open(path, encoding="utf-8").read()
    body = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", body)
    if len(FA_RE.findall(text)) < len(re.findall("[A-Za-z]", text)):
        rep.add("info", "document", "متن غالب فارسی نیست؛ بررسی جهت سند انجام نشد")
        return rep
    root = re.search(r"<html\b[^>]*>", html, re.I)
    root = root.group(0) if root else ""
    if not re.search(r'dir\s*=\s*["\']?rtl', root, re.I) and not re.search(r"direction\s*:\s*rtl", html, re.I):
        rep.add("warn", "html", 'تگ <html> باید dir="rtl" داشته باشد')
    if not re.search(r'lang\s*=\s*["\']?fa', root, re.I):
        rep.add("warn", "html", 'تگ <html> باید lang="fa" داشته باشد (برای شکستن خط، صفحه‌خوان و فونت)')
    fonts = " ".join(re.findall(r"font-family\s*:\s*([^;}{]+)", html, re.I)).lower()
    if not fonts:
        rep.add("warn", "font", "font-family تعیین نشده؛ مرورگر فونت پیش‌فرض را برای فارسی می‌گذارد")
    elif not any(f in fonts for f in PERSIAN_FONTS):
        rep.add("info", "font", "در font-family فونت فارسی شناخته‌شده‌ای نیست (مثلاً Vazirmatn)")
    if re.search(r"letter-spacing\s*:\s*(?!0|normal)", html, re.I):
        rep.add("warn", "css", "letter-spacing اتصال حروف فارسی را می‌شکند؛ برای متن فارسی 0 یا normal")
    if re.search(r"font-style\s*:\s*italic", html, re.I):
        rep.add("info", "css", "فارسی ایتالیک ندارد و مرورگر حروف را کج می‌کند؛ برای تأکید پررنگ یا رنگ")
    for pre in re.findall(r"<pre\b[^>]*>", html, re.I):
        if not re.search(r'dir\s*=\s*["\']?ltr', pre, re.I) and "ltr" not in fonts:
            rep.add("info", "code", 'بلوک کد در صفحهٔ راست‌به‌چپ باید dir="ltr" داشته باشد (یا direction: ltr در CSS)')
            break
    return rep


# --- pdf --------------------------------------------------------------------------------

def check_pdf(path):
    rep = Report()
    text, fonts_ok = None, None
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout
    else:
        try:
            import pypdf
            text = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(path).pages)
        except ImportError:
            rep.add("info", "pdf", "برای بررسی PDF یکی از این‌ها لازم است: pdftotext/pdffonts (poppler) یا pip install pypdf")
            return rep
    if shutil.which("pdffonts"):
        lines = subprocess.run(["pdffonts", path], capture_output=True, text=True).stdout.splitlines()[2:]
        not_embedded = [l.split()[0] for l in lines if l.split() and len(l.split()) >= 5 and l.split()[-5] == "no"]
        fonts_ok = not not_embedded
        if not_embedded:
            rep.add("warn", "fonts", "فونت‌های جاسازی‌نشده: %s؛ روی سیستم دیگر جایگزین می‌شوند" % ", ".join(not_embedded))
    if not text or not text.strip():
        rep.add("warn", "text", "متنی از PDF درنیامد؛ اگر متن به‌شکل تصویر است، جست‌وجوپذیر و دسترس‌پذیر نیست")
        return rep
    if not FA_RE.search(text):
        rep.add("info", "text", "متن فارسی در PDF پیدا نشد")
        return rep
    forms = len(PRESENTATION_FORMS.findall(text))
    if forms > 20:
        rep.add("warn", "text", "%d نویسهٔ «شکل نمایشی» عربی (FB50–FEFF) در متن؛ نشانهٔ PDF ساخته‌شده با reshaper است. "
                "متن دیده می‌شود ولی جست‌وجو و کپی‌اش خراب است. PDF را از HTML یا Word بساز" % forms)
    words = re.findall("[\u0600-\u06ff]{3,}", text)
    common = {"است", "این", "برای", "که", "را", "از", "با", "در", "می", "شود", "های"}
    reversed_hits = sum(1 for w in words if w[::-1] in common)
    if words and reversed_hits > max(3, len([w for w in words if w in common]) // 2):
        rep.add("warn", "text", "واژه‌های فارسی وارونه استخراج می‌شوند؛ احتمالاً متن با ترتیب دیداری ذخیره شده و جست‌وجوپذیر نیست")
    if fonts_ok is None and not shutil.which("pdffonts"):
        rep.add("info", "fonts", "pdffonts نصب نیست؛ جاسازی فونت بررسی نشد")
    return rep


# --- main -------------------------------------------------------------------------------

def write_zip(src, dst, replacements):
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(dst)[1])
    tmp.close()
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = replacements[item.filename].encode("utf-8") if item.filename in replacements else zin.read(item.filename)
            zout.writestr(item, data)
    shutil.move(tmp.name, dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--fix", action="store_true", help="docx/pptx: write a fixed copy (NAME.fixed.EXT)")
    ap.add_argument("--write", action="store_true", help="with --fix: overwrite the original")
    ap.add_argument("--font", help="with --fix: set this complex-script font, e.g. Vazirmatn")
    args = ap.parse_args(argv)
    ext = os.path.splitext(args.path)[1].lower()
    if ext == ".docx":
        rep, out = check_docx(args.path, args.fix, args.font)
    elif ext == ".pptx":
        rep, out = check_pptx(args.path, args.fix, args.font)
    elif ext in (".html", ".htm"):
        rep, out = check_html(args.path), None
    elif ext == ".pdf":
        rep, out = check_pdf(args.path), None
    else:
        raise SystemExit("unsupported file type: %s (docx, pptx, html, pdf)" % ext)
    rep.print(args.path)
    if args.fix and out:
        dst = args.path if args.write else re.sub(r"(\.\w+)$", r".fixed\1", args.path)
        write_zip(args.path, dst, out)
        print("→ نوشته شد: %s" % dst)
    elif args.fix and out is None and ext in (".html", ".htm", ".pdf"):
        print("اصلاح خودکار فقط برای docx و pptx است.")
    return 1 if any(s == "warn" for s, _, _ in rep.items) else 0


if __name__ == "__main__":
    sys.exit(main())
