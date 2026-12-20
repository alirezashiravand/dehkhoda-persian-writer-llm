# Persian PowerPoint (.pptx)

## Required settings

| What | XML | python-pptx |
|---|---|---|
| Paragraph direction | `<a:pPr rtl="1">` | `p._p.get_or_add_pPr().set("rtl", "1")` |
| Right alignment | `<a:pPr algn="r">` | `p.alignment = PP_ALIGN.RIGHT` |
| Persian font | `<a:rPr><a:cs typeface="Vazirmatn"/>` | with `OxmlElement("a:cs")` (below) |
| Language | `<a:rPr lang="fa-IR">` | `run._r.get_or_add_rPr().set("lang", "fa-IR")` |
| Table | `<a:tblPr rtl="1">` | `table._tbl.tblPr.set("rtl", "1")` |

```python
from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement

def rtl_text(frame, font="Vazirmatn"):
    for p in frame.paragraphs:
        p._p.get_or_add_pPr().set("rtl", "1")
        p.alignment = PP_ALIGN.RIGHT
        for r in p.runs:
            rpr = r._r.get_or_add_rPr()
            rpr.set("lang", "fa-IR")
            if rpr.find(qn("a:cs")) is None:
                cs = OxmlElement("a:cs")
                cs.set("typeface", font)
                rpr.append(cs)
```

Or at the end: `python3 tools/check_file.py deck.pptx --fix --font Vazirmatn --write`.

## Writing slides

The language of slides is in `domains/reporting/rules.md`: the title is a full sentence that states the message, one message per slide, a finding and message box under each chart. A few points specific to the file:

- **Make the master right-to-left,** not each slide. With rtl in the master, new text boxes are right too.
- **Boxes side by side have a reading order:** on a Persian slide the right-hand box is read first. Reverse the order of steps, schedules and horizontal bar charts.
- **Charts:** the horizontal time axis still runs left to right in most Persian charts and readers are used to it; reverse it only when the whole document does.
- **Reverse arrows and directional icons** (←, "next").
- **Headline font:** Lalezar suits large headlines, not body text.
- **Embed the font** or export to PDF; on a machine without Vazirmatn, PowerPoint substitutes another font and the layout breaks.
