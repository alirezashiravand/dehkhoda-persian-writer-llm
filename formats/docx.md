# Persian Word (.docx)

## A full report in one command

For an interpretive report, do not assemble the file by hand. Write the JSON spec described in `core/report-structure.md` and run:

```bash
python3 tools/make_docx.py report.json --check        # structure and argument
python3 tools/make_docx.py report.json -o report.docx
```

The file comes out right-to-left with Vazirmatn, a cover page, a table of contents (a real Word field), numbered captions («شکل ۱»، «جدول ۱»), native tables and bullet lists, and page numbers. Charts are embedded as PNG when Playwright or Chrome is available. The rest of this guide is for documents you build yourself.

## What to set, and where

Word stores text direction in several separate layers. Each missing layer produces a familiar defect:

| Layer | XML element | If missing |
|---|---|---|
| Section | `<w:sectPr><w:bidi/>` | margins, columns and page numbers stay left-to-right |
| Paragraph | `<w:pPr><w:bidi/>` | full stops and question marks land at the start; indents and lists start from the left |
| Run | `<w:rPr><w:rtl/>` | numbers and brackets next to Persian swap places |
| Persian font | `<w:rFonts w:cs="Vazirmatn"/>` | Persian renders in the system default font |
| Persian size and bold | `<w:szCs/>` and `<w:bCs/>` | size and bold do not affect Persian (you changed only `w:sz` and `w:b`) |
| Language | `<w:lang w:bidi="fa-IR"/>` | the Persian spell-checker does not run |
| Table | `<w:tblPr><w:bidiVisual/>` | the first column sits on the left |

**Element order matters.** Word reads the file against a strict schema. If you append `<w:bidi/>` at the end of `<w:pPr>` after `<w:jc>` or `<w:rPr>`, Word may report the file as corrupt. `check_file.py --fix` puts every element in its place.

**Alignment:** in a right-to-left paragraph, `w:jc="left"` and `w:jc="right"` do not mean the same thing in Word and LibreOffice. Normal text without `w:jc` is right-aligned by itself; use `w:jc="both"` for justified text.

## Building with python-docx

python-docx has no functions for these settings; add them with `OxmlElement`:

```python
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FONT = "Vazirmatn"

def rtl_paragraph(p):
    ppr = p._p.get_or_add_pPr()
    if ppr.find(qn("w:bidi")) is None:
        ppr.insert_element_before(OxmlElement("w:bidi"),
            "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
            "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
            "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")
    for run in p.runs:
        rpr = run._r.get_or_add_rPr()
        if rpr.find(qn("w:rtl")) is None:
            rpr.insert_element_before(OxmlElement("w:rtl"), "w:cs", "w:em", "w:lang",
                                      "w:eastAsianLayout", "w:specVanish", "w:oMath")
        fonts = rpr.get_or_add_rFonts()
        fonts.set(qn("w:cs"), FONT)

doc = Document()
# document defaults: Persian font and language
normal = doc.styles["Normal"].element.get_or_add_rPr()
normal.get_or_add_rFonts().set(qn("w:cs"), FONT)
lang = normal.find(qn("w:lang"))
if lang is None:
    lang = OxmlElement("w:lang")
    normal.append(lang)
lang.set(qn("w:bidi"), "fa-IR")
# right-to-left section: margins, columns and page numbers
sect = doc.sections[0]._sectPr
if sect.find(qn("w:bidi")) is None:
    sect.insert_element_before(OxmlElement("w:bidi"), "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange")
p = doc.add_paragraph("فروش این ماه ۱۲٪ بیشتر بود.")
rtl_paragraph(p)
doc.save("report.docx")
```

Simpler: build the document without thinking about direction and run this once at the end:

```bash
python3 tools/check_file.py report.docx --fix --font Vazirmatn --write
```

## Headings, contents, captions

- Use the built-in heading styles («Heading 1», «Heading 2»); the table of contents is built from them.
- Insert the table of contents as a field (`TOC \\o "1-2" \\h \\z \\u`), not as typed text, so page numbers stay right.
- Put a caption in the «Caption» style under every figure and table: «شکل ۱: …», «جدول ۱: …». Keep the figure and its caption together (`<w:keepNext/>` on the figure paragraph).

## Lists, numbers and dates

- A numbered list in a right-to-left paragraph starts from the right by itself. If the numbers show as Latin (`1`, `2`) and you want Persian digits, use the **Vazirmatn-FD** font: the same font, but it draws Latin digits as Persian, so data (in a table, say) stays computable.
- Write dates and numbers in running text with Persian digits (`fix.py` does this).

## Before delivery

1. `python3 tools/check_file.py report.docx`
2. Open the file, or convert it to PDF with LibreOffice and look at the first page:
   `soffice --headless --convert-to pdf report.docx`
3. If Word cannot open the file, hand-written XML is usually broken: an element out of schema order, or a dropped namespace. Do not rewrite the file with ElementTree; it renames namespace prefixes and Word treats the result as corrupt.
