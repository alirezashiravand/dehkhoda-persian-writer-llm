# Changelog

## 1.0.0 (1405-09-29 / 2026-12-20)

First public release. Benchmarks, including the blind rounds this skill lost, are in `benchmark/RESULTS.md`.

- **Core rules** (`core/`): verbs (simple and active over light-verb and passive chains), punctuation and ZWNJ, vocabulary (register, clichés, translationese, precise adjectives).
- **Content-accuracy step** in `SKILL.md`: no invented facts, re-compute given numbers, code that matches its text, requested length.
- **Ezafe after silent «ه»** marked in all glossary forms (`scripts/mark_ezafe.py`); matching accepts «نسخهٔ جدید»، «نسخه‌ی جدید» and «نسخه جدید».
- **Conclusion and argument** (`core/reasoning.md`): answer–evidence–implication before writing, claim titles, a «پس» sentence per section, a decision-ready summary, and a six-step narrative for period reviews.
- **Deck and HTML report generators** (`tools/make_deck.py`, `tools/make_report.py`): 40 data-driven components (metrics, comparison against target, previous period or a parameter, waterfall, slope, heatmap, flowchart, checklist, timeline, Gantt, options), documented in `design/DESIGN_SYSTEM.md`, Persian digits, status as word plus texture, presentation mode, print to PDF, organisation themes (`render-themes/`), and validation that refuses label-only titles, charts without a message and reports without a conclusion (`--strict`).
- **Report structure** (`core/report-structure.md`) enforced in HTML and Word: cover page (title, subtitle, team, author, date), introduction (what the report says, data sources, scope), table of contents, concrete headings, automatically numbered captions with `{ref:id}` references, bullet lists that are introduced or summed up, and a closing summary of several paragraphs.
- **Word report builder** (`tools/make_docx.py`): the same JSON spec as the HTML report, right-to-left with Vazirmatn, a real table-of-contents field, native tables and lists, charts embedded as PNG.
- **English documentation**: README, SKILL.md, workflows, format guides and the design system are in English; rule files that teach Persian by example stay in Persian.
- **Report typography and print layout**: 13 px body with a 1.25 heading scale, text backgrounds tinted from the accent colour instead of flat grey, numbered section headings, a cover page in print, A4 pages, and sections that flow across pages instead of each being pushed to a new one. A heading longer than 70 characters raises a warning; `finding`/`message` are optional in reports.
- **Headings are read without context** (`core/reasoning.md`): no word that reads two ways, one name for a thing in the heading and in its text, the subject's name before any metaphor. A manual check; an automatic one was tried and dropped because it flagged most ordinary headings.
- **Four specialist commands** with workflows in `modes/`: `/deck_generator`, `/html_report_generator`, `/article_generator`, `/doc_writer`.
- **Twelve domains** with style rules and glossaries (934 terms): programming, data analysis, data engineering, SEO (about 240 terms), marketing (incl. specialised prose and article structure), DevOps and hosting, business metrics (supply chain, finance), e-commerce (customers, sellers, campaigns, shipping, Iranian category names), reports and dashboards (structure, numbers, dates, UI strings), social media (Telegram, Instagram, LinkedIn, X), academic writing (articles, theses, citation), blockchain.
- **`iranian-ecommerce-reporting` profile**: the real 329-term reporting standard of an Iranian online store's analytics team, published with permission and brand names made generic.
- **Auto-fix** (`tools/fix.py`): half-spaces (incl. joined «میکند» via hazm verb stems), Arabic letters, punctuation and spacing, repeated marks and letters, Persian digits (not in versions, list markers or Latin names), optional ezafe unification and RTL marks; code, links, HTML and ignored regions are protected.
- **Spell-check** (`tools/spell_check.py`) with hazm's 194,000-word list (MIT) plus suffix, prefix and verb morphology, glossary terms and `data/words-extra.txt`.
- **Missing-ezafe check** in `style_check.py` (word tags from hazm), `numbers` checks (k/M/B in Persian text, «·» separator), and `<!-- dehkhoda-ignore-* -->` markers in every tool.
- **Files**: `formats/` guides for Word, PowerPoint, PDF, HTML/Markdown and fonts; `tools/check_file.py` checks docx, pptx, html and pdf and fixes docx/pptx with schema-ordered edits; Vazirmatn and Lalezar fonts (OFL) with `scripts/install_fonts.py`.
- **Benchmarks**: `benchmark/run_fix.py` for fixers alongside `run_tools.py` for checkers.
- **Checkers** (stdlib Python): `style_check.py` (verbs, clichés, ZWNJ, punctuation, mixed script, Arabic letters, spelling-pair consistency, Latin word at line start, Latin digits in prose), `term_check.py` (one concept written in several forms), `lookup.py`.
- **Organisation profiles**: a house term standard that overrides the general rules with `--profile`; built from a `DICTIONARY.md` by `build_profile.py`. Private profiles live in the git-ignored `private/profiles/`.
- **Benchmark**: labeled sentence pairs with a dev/test split (`benchmark/`), and a blind comparison of model outputs.
- **Universal files** for chat-only models (`universal/`), Claude Code plugin manifest, CI.
