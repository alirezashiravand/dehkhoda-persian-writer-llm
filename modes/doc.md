# Document mode (`/doc_writer`)

Output: a working document in Markdown, or a right-to-left Word file when the user asks for `.docx`.

| Document type | Structure |
|---|---|
| Interpretive report (analysis, review, study) | `core/report-structure.md`; build with `tools/make_docx.py` |
| Decision document | problem, options with cost and benefit, recommendation and why, what we do not know, next step |
| Proposal | need, solution, why this solution, cost and time, success measure, the ask |
| Technical or architecture document | `domains/data-engineering/rules.md` or `domains/programming/rules.md` |
| Guide or procedure | prerequisites, numbered steps in the imperative, expected result of each step, common errors |
| Meeting minutes | decisions first, then actions (who, by when), then discussion |

## Steps

1. Identify the document type and the reader. Ask if unclear.
2. Read `core/reasoning.md`: the summary at the top must be enough to decide on.
3. Read the domain rules and glossary (or the organisation profile).
4. Write. Headings are full sentences; every section ends with a «پس» sentence.
5. Check: `fix.py --write`, `style_check.py`, `term_check.py`, `spell_check.py`.

## Interpretive report as Word

1. Read `core/report-structure.md` (the seven rules: cover, introduction, table of contents, concrete headings, numbered captions, explained bullet lists, closing summary).
2. Write the JSON spec, then:
   ```bash
   python3 tools/make_docx.py report.json --check        # structure and argument only
   python3 tools/make_docx.py report.json -o report.docx
   python3 tools/check_file.py report.docx                # right-to-left settings
   ```
3. Fix every warning. Do not silence a warning by filling a field with invented names, dates or numbers; use a placeholder and tell the user.
4. Charts are embedded as images when Playwright or Chrome is installed; otherwise the file gets a placeholder and the tool says so. Tables, lists and text are native Word content.
5. Word fills in page numbers of the table of contents when the file is opened (it may ask to update fields; answer yes).

For any other Word document, build it as described in `formats/docx.md` and run `python3 tools/check_file.py FILE.docx --fix --font Vazirmatn --write`.
