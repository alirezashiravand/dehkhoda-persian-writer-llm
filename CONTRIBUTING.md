# Contributing

The most valuable contributions are **terms**: a missing term, a better Persian equivalent,
or a wrong form that should be normalised. Evidence matters more than taste: show where
professionals in that field actually write the form you propose.

**Add or change a term**
1. Check it does not exist: `python3 tools/lookup.py "<term>"`.
2. Edit `domains/<domain>/glossary.csv` (format: `domains/GLOSSARY_FORMAT.md`).
   Columns: `en, fa, variants (| separated), policy, note, example`. No ASCII commas inside cells
   other than as CSV separators; use the Persian comma «،».
3. A form may belong to one concept only, across all domains. If a variant is also an everyday
   Persian word («حادثه», «درگاه»), leave it out: it will cause false alarms.
4. Run `python3 -m unittest discover tests` and `python3 scripts/build_universal.py`.

**Report a checker problem** with the shortest text that shows it (issue template «False alarm or miss»).
If the spell-checker flags a correct word, add it to `data/words-extra.txt` (one per line).
If you fix a checker, add a regression test and a pair to the **dev** split of `benchmark/corpus.py`
(even index within its category). Do not tune rules on the test split.

**Add a domain**: `domains/<name>/rules.md` + `glossary.csv`, a row in the routing table in
`SKILL.md`, and an eval in `evals/evals.json`.

**Add an organisation profile**: see `profiles/example-reporting/README.md`. Keep private
profiles in `private/profiles/` (git-ignored).

**Add a component** to decks and reports: see section 8 of `design/DESIGN_SYSTEM.md`.

## Language of the project

Documentation, workflows, code comments and commit messages are in English. Persian appears only where it is the subject matter: the rule files under `core/` and `domains/` (they teach Persian by example and must pass the skill's own checkers), glossaries, examples, test sentences, and the messages the tools print about Persian text.
