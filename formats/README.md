# Persian files: Word, PowerPoint, PDF, HTML

The rest of this skill is about language. This folder is about the moment Persian text has to sit in a file and look right. Most broken Persian files share one cause: **the file does not know the text is right-to-left.** The symptoms are familiar: the full stop lands at the start of the sentence, brackets flip, numbers and Latin words swap places, tables start from the left.

| File | Guide | Automatic check and fix |
|---|---|---|
| Word (.docx) | [docx.md](docx.md) | `python3 tools/check_file.py file.docx --fix --font Vazirmatn` |
| Word report with cover, contents and captions | [docx.md](docx.md), `core/report-structure.md` | `python3 tools/make_docx.py report.json -o report.docx` |
| PowerPoint (.pptx) | [pptx.md](pptx.md) | `python3 tools/check_file.py deck.pptx --fix --font Vazirmatn` |
| PDF | [pdf.md](pdf.md) | `python3 tools/check_file.py file.pdf` (check only) |
| HTML, CSS, Markdown | [html.md](html.md) | `python3 tools/check_file.py page.html`; for Markdown: `python3 tools/fix.py file.md --bidi` |
| Fonts | [fonts.md](fonts.md) | `python3 scripts/install_fonts.py` |

## Five rules for every format

1. **Set direction at three levels:** document or section, paragraph, and run. Setting one is not enough.
2. **Set the complex-script font separately.** Word and PowerPoint pick a different font for Persian than for Latin text. If you change only the main font, Persian stays in the system default.
3. **Set the language to fa-IR.** Spell-checking, line breaking and sometimes digit shapes depend on it.
4. **No italics and no letter-spacing.** Persian has no italic (applications slant the letters) and letter-spacing breaks the joins. Use bold or colour for emphasis.
5. **Look before you deliver.** Open the file or convert it to PDF and look at the first page; most damage is visible at a glance. Then run `check_file.py`.

## Suggested order of work

1. Write the text and clean it with `fix.py`, `style_check.py` and `term_check.py`.
2. Build the file (python-docx, python-pptx, HTML, or the builders in `tools/`).
3. Run `check_file.py --fix`.
4. Open the final version, or convert it to PDF, and look.
