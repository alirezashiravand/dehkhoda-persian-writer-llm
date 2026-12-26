# HTML report mode (`/html_report_generator`)

Output: one self-contained, printable HTML page. Tool: `tools/make_report.py`.

The shape is fixed, because the shape is what forces the report to reach a conclusion. The full rules are in `core/report-structure.md`.

| Part | Key | Content |
|---|---|---|
| Cover | `title`, `subtitle`, `team`, `author`, `date` | the question the report answers, and who wrote it when |
| Table of contents | automatic | built from section titles |
| Executive summary | `summary` | `answer`, `evidence` (strongest reason), `recommendation`, `unknown` |
| Introduction | `introduction` | `about`, `sources[]`, `scope` |
| Sections | `sections[]` | `title` is the finding itself; `blocks` are the evidence; `takeaway` is the «پس» sentence |
| Closing summary | `closing_summary[]` | two to four paragraphs that gather the whole report |
| Caveats | `caveats[]` | what would change the recommendation if it turned out wrong |
| Next steps | `next_steps[]` | `action`, `owner`, `due` |

## Steps

1. Read `core/reasoning.md` and write the three sentences: answer, reason, consequence.
2. For each section complete the chain evidence ← reading ← consequence. Rule out the rival explanation.
3. Components are the ones listed in `modes/deck.md`. Every chart and table needs `id`, `caption` and a `{ref:id}` reference in the text. `finding` and `message` are optional; do not repeat what the text and the «پس» line already say.
4. Keep each section title to one line (70 characters at most); the numbers go in the text.
5. Every `bullets` block needs `intro` or `summary`.
6. Build and fix the warnings:
   ```bash
   python3 tools/make_report.py report.json --check
   python3 tools/make_report.py report.json -o report.html
   ```
7. Numbers and dates: `domains/reporting/rules.md`. Terms: the domain glossary or the profile.

`--strict` refuses to build while any rule is broken. The same spec builds a Word file with `tools/make_docx.py`. Example: `examples/report.json`.

Print to PDF from the browser (A4): the cover takes the first page, and tables, figures and «پس» lines are not split across pages.
