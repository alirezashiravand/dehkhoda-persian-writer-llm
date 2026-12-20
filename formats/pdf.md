# Persian PDF

A PDF is only the final picture; its quality depends on the tool that makes it. Two common failures:

1. **Disconnected or reversed letters:** the tool cannot shape Arabic-script text or handle its direction.
2. **Text looks right but search and copy are broken:** the text was converted to presentation forms and visual order with `arabic_reshaper` and `python-bidi`. It looks correct, but copying gives reversed letters or odd characters and a screen reader cannot read it.

## Which tool

| Tool | Persian | Note |
|---|---|---|
| Browser (Chrome or Edge, "Print to PDF" or headless) | excellent | full shaping; build from HTML |
| WeasyPrint | good | HTML and CSS to PDF; shaping with HarfBuzz |
| LibreOffice (`soffice --convert-to pdf`) | good | from docx or odt; honours the document's right-to-left settings |
| Word (Save as PDF) | good | |
| XeLaTeX or LuaLaTeX with xepersian | excellent | for papers and books |
| ReportLab and FPDF | poor | no shaping; with a reshaper it looks right but the text is not searchable. Do not use |
| matplotlib (text on charts) | poor | for Persian labels, draw the chart in HTML or put the label outside the image |

**Recommendation:** turn the text into HTML (guide: [html.md](html.md)) and convert with a browser or WeasyPrint. For a Word document, use LibreOffice or Word itself.

```bash
# HTML -> PDF with Chrome
google-chrome --headless --print-to-pdf=report.pdf report.html
# docx -> PDF
soffice --headless --convert-to pdf report.docx
```

## Check

```bash
python3 tools/check_file.py report.pdf
```

The tool checks three things:

- Are the fonts embedded?
- Can Persian text be extracted from the PDF?
- Is the text free of presentation forms and reversed words?

It needs pdftotext and pdffonts (the poppler package) or `pip install pypdf`. Then look at one page yourself.
