# AGENTS.md

Guidance for any AI agent (Claude, Codex, Cursor, Gemini-based agents, custom harnesses) that
uses or maintains this package. Nothing here is vendor-specific: the skill is Markdown rules,
CSV glossaries and stdlib-only Python checkers.

## Using the skill

1. Read `SKILL.md` first. Its routing table says which `core/` and `domains/<name>/` files to
   read for the text at hand. `core/verbs.md` and `core/punctuation.md` apply to every Persian text.
2. Before writing, look up technical terms: `python3 tools/lookup.py "<term>" [--domain NAME]`.
   Each term has a policy: `translate` (Persian only), `keep` (Latin script), `both-first`
   (first use «فارسی (English)», then Persian).
3. After writing:
   - `python3 tools/fix.py draft.md --write` applies safe mechanical fixes (ZWNJ, Arabic letters,
     punctuation, Persian digits) and never touches code, links or ignored regions.
   - `python3 tools/style_check.py draft.md`, `python3 tools/term_check.py draft.md` and
     `python3 tools/spell_check.py draft.md` only report; fix with judgement (a passive voice
     can be right in a legal text).
   - Skip a region in all tools with `<!-- dehkhoda-ignore-start -->` … `<!-- dehkhoda-ignore-end -->`.
4. If the output is a file (Word, PowerPoint, PDF, HTML), read `formats/README.md` and run
   `python3 tools/check_file.py FILE --fix --font Vazirmatn` after building it. Fonts are in
   `assets/fonts/`; `python3 scripts/install_fonts.py` installs them.
5. If the user's organisation has a profile (`python3 tools/lookup.py --list-domains`), pass
   `--profile NAME` to every tool. A profile overrides the general rules.
6. No code execution? Paste `universal/dehkhoda-core.md` (or `dehkhoda-full.md`) into the
   context and apply the rules by hand.

## Specialist modes

`/deck_generator`, `/html_report_generator`, `/article_generator` and `/doc_writer` each follow a workflow in
`modes/`. For any interpretive text (report, analysis, review, deck) read `core/reasoning.md` first: the text must
state an answer, its evidence, a conclusion and a next step. An interpretive report in any format also follows
`core/report-structure.md`: cover page, introduction, table of contents, concrete headings, numbered captions that
the text refers to, explained bullet lists, and a closing summary of a few paragraphs. Build from a JSON spec with
`tools/make_deck.py`, `tools/make_report.py` (HTML) and `tools/make_docx.py` (Word); `--check` validates without
building and `--strict` refuses to build while a rule is broken.

## Maintaining the package

- Python 3.8+, standard library only. No new dependencies. (`check_file.py` uses poppler or
  pypdf for PDFs only if they are installed.)
- Word data in `data/` comes from hazm (MIT); add missing loanwords to `data/words-extra.txt`.
- After editing any glossary or tool: `python3 -m unittest discover tests` and
  `python3 benchmark/run_tools.py --split test` and `python3 benchmark/run_fix.py --split test`. Tests also check that no form of a term is
  claimed by two concepts across domains.
- Tune checkers on the `dev` split of `benchmark/corpus.py` only. The `test` split is for
  reporting; do not edit rules to pass test items.
- After editing `SKILL.md`, `core/`, `domains/` or `formats/`: `python3 scripts/build_universal.py`.
- After editing a domain glossary: `python3 scripts/mark_ezafe.py` (adds «ٔ» after silent «ه»).
- After editing a profile's `DICTIONARY.md`: `python3 tools/build_profile.py NAME`.
- Never commit anything under `private/` (organisation profiles that must not be published).
- Documentation, workflows and code comments are in English. The rule files under `core/` and `domains/` teach
  Persian by example and stay in Persian; run the checkers on them.
