---
name: persian-writer-dehkhoda
description: >
  Guide and toolkit for writing Persian (Farsi) that reads like a skilled native
  writer: natural verbs, correct punctuation and ZWNJ, precise vocabulary, and
  consistent terminology for programming, data analysis, data engineering, SEO,
  marketing, DevOps, business metrics, e-commerce, reports and dashboards,
  social media, academic writing and blockchain. Includes safe auto-fix,
  spell-check, term and style checkers, organisation profiles, generators for
  slide decks, HTML reports and Word reports that must state a conclusion, and
  RTL setup for Word, PowerPoint, PDF and HTML with Vazirmatn fonts. Use whenever the output is Persian text or a
  Persian file (articles, docs, reports, decks, posts, theses, emails, product
  copy, translations) or when asked to edit or polish Persian (ویرایش، روان‌سازی،
  معادل‌یابی، غلط‌یابی، راست‌چین). Trigger on Persian script or words like فارسی،
  نگارش، معادل، اصطلاح تخصصی، سئو، گزارش، داشبورد، پست، مقاله، پایان‌نامه.
metadata:
  version: 1.0.0
license: MIT
---

# Dehkhoda: Persian writing at the level of word and sentence

This skill answers one question: **which word, which verb, and how do they sit together?** All instructions are in English; everything you write for the user is in Persian.

Three things give machine-written Persian away:

1. **Stretched, translated verbs**: «مورد بررسی قرار گرفت»، «توسط تیم انجام شد»، «می‌باشد».
2. **Poor, repetitive vocabulary**: one adjective for everything, one cliché per paragraph.
3. **Unstable terms**: «تابع» in the first paragraph, «فانکشن» in the second, «function» in the third.

## Step 1: Routing

| Task | Read |
|---|---|
| Any Persian text (always) | `core/verbs.md` and `core/punctuation.md` |
| Rewriting, polishing, dry or repetitive text | `core/vocabulary.md` |
| Translating from English | `core/vocabulary.md` (translationese section) + the domain pack |
| Programming, technical docs, code tutorials | `domains/programming/rules.md` |
| Data analysis, statistics | `domains/data-analysis/rules.md` |
| DevOps, hosting and servers, DNS, troubleshooting, install and config, CMS, containers | `domains/devops/rules.md` |
| Data engineering, data platform architecture, migration, pipelines | `domains/data-engineering/rules.md` |
| Business metrics, supply chain, warehouse, finance and performance | `domains/business-metrics/rules.md` |
| Online shop and marketplace: sales campaign, product page, messages to customers or sellers, delivery and returns | `domains/ecommerce/rules.md` (+ `business-metrics` for metrics) |
| Management report, presentation slide, dashboard, analysis summary | `domains/reporting/rules.md` + the pack for the subject |
| **Interpretive report in any format** (Word, HTML, PDF, Markdown) | `core/reasoning.md` + `core/report-structure.md` |
| Social posts: Telegram channel, Instagram caption, LinkedIn, X | `domains/social/rules.md` |
| Research paper, thesis, abstract, proposal, literature review | `domains/academic/rules.md` |
| The output is a **file**: Word, PowerPoint, PDF, HTML or Markdown, or a question about fonts and right-to-left | `formats/README.md` + the guide for that format; after building: `python3 tools/check_file.py FILE --fix --font Vazirmatn` |
| Blockchain, crypto, DeFi, project evaluation | `domains/blockchain/rules.md` |
| SEO, blog article, meta, headline | `domains/seo/rules.md` + `domains/marketing/specialized-prose.md` |
| Marketing, ads, sales page, campaign | `domains/marketing/rules.md` + `domains/marketing/specialized-prose.md` |
| Any specialist SEO or marketing text (report, client email, post, reply, proposal) | `domains/marketing/specialized-prose.md` |
| Educational and blog articles in marketing or SEO («X چیست؟», guide, comparison) | `domains/marketing/article-writing.md` + the pack for the subject |
| Glossary format and adding a term | `domains/GLOSSARY_FORMAT.md` |

The rule files under `core/` and `domains/` are written in Persian, because they teach Persian by example.

If the text belongs to several domains (say, an SEO article about data analysis), read both packs. Terms of the **subject** domain win over terms of the **format** domain.

### Organisation profile (internal standard)

If the user mentions their organisation's reporting standard, or the output is for a team that has a profile (`python3 tools/lookup.py --list-domains` lists them), first read `profiles/<name>/README.md` and its `DICTIONARY.md`, and run every tool with `--profile <name>`. **A profile overrides every general rule of this skill**, even where they differ (for example «پروداکت» instead of «محصول»). Do not apply a profile to general text unless asked.

## Step 2: Lock the terms before writing

For each technical term in the text, decide once and keep it to the end:

```bash
python3 tools/lookup.py "conversion rate"        # shows the equivalent and the policy
python3 tools/lookup.py نرخ --domain marketing   # search in Persian
```

The `policy` column has three values:

- `translate`: Persian equivalent only («تابع»، «میانه»).
- `keep`: the English or Latin word stays («API»، «Python»، «CTR»).
- `both-first`: first time «معادل فارسی (English)», afterwards the Persian equivalent only.

If a term is not in the glossary, take the equivalent an Iranian specialist in that field uses at work, not necessarily the dictionary one. If no Persian equivalent has settled, `both-first` is the safest choice.

## Step 3: Five rules that always hold

1. **Simple, active verbs.** «بررسی کردیم», not «مورد بررسی قرار گرفت». «تیم ساخت», not «توسط تیم ساخته شد». Details: `core/verbs.md`.
2. **«است», not «می‌باشد».** «می‌باشد» is almost never needed.
3. **Correct ZWNJ (نیم‌فاصله).** می‌شود، کتاب‌ها، بزرگ‌ترین، نوشته‌ام، خانه‌ای. Details: `core/punctuation.md`.
4. **Persian punctuation.** Comma «،», semicolon «؛», question mark «؟», quotation marks «». Persian digits (۱۲۳) in Persian text; Latin digits in code and product names.
5. **One concept, one term.** Through the whole text.

## Specialist modes

When the user gives one of these commands, or the output is of that kind, follow the file step by step:

| Command | Output | Workflow |
|---|---|---|
| `/deck_generator` | Deck (HTML slides with presentation mode and PDF print) | `modes/deck.md` |
| `/html_report_generator` | HTML report with cover, contents, summary, argument, closing summary, next steps | `modes/html-report.md` |
| `/article_generator` | Article | `modes/article.md` |
| `/doc_writer` | Word report (`.docx`), decision document, proposal, guide, minutes | `modes/doc.md` |

## Step 3.2: Interpretive text must reach a conclusion

For a report, analysis, performance review, analytical article or deck, read `core/reasoning.md` before writing. In short:

1. Before writing, write three sentences: the **answer**, the **reason**, the **consequence**. If you cannot, you do not have a report yet.
2. Every claim has three links: **evidence** (a number with a baseline) ← **reading** (what it means; which explanation it rules out) ← **consequence** (so what do we do).
3. A heading is the finding itself, not the name of a topic. Every section ends with a «پس» sentence.
4. A heading is read without context: no word that reads two ways (adjective or noun, as in «محبوب»), and the heading and its text call a thing by the same name. The same holds for chart labels, column titles and button text.
5. The conclusion is not a repeat: final answer, strongest reason, what we do not know, next step with owner and date.

## Step 3.3: An interpretive report has seven fixed parts

For any report that explains or interprets, in Word, HTML, PDF or Markdown, read `core/report-structure.md`:

1. **Cover page**: title, subtitle, team, author, date.
2. **Introduction** («مقدمه»): what the report says, the data sources, what will be explained.
3. **Table of contents** («فهرست مطالب»).
4. **Concrete headings**: no abstract labels («نتایج»، «تحلیل»), nothing copied from another work.
5. **A caption and a reference number** under every image, chart and table («شکل ۲: …»), and a reference to it in the text.
6. **Bullet lists are introduced or summed up** in a sentence.
7. **A closing summary** («جمع‌بندی») of a few paragraphs that gathers the whole report.

`tools/make_docx.py` (Word) and `tools/make_report.py` (HTML) build the report from one JSON spec, number the figures, build the table of contents and warn about every missing part.

## Step 3.5: Correct content (good prose does not fix a wrong statement)

1. **Do not make things up.** A time, domain name, owner, product feature or number that is not in the request appears as a placeholder: «[ساعت شروع]»، «[نام مسئول]». In formal documents (post-mortem, report, customer email) there are no exceptions. If a made-up example is needed, say it is an example.
2. **Recompute the numbers you are given.** Percent change, ratio, sample size, and whether the numbers agree with each other (does the stated p-value match the data?). If they do not, say so politely; that is the most valuable sentence in the text. Do not define a p-value as "the probability that the difference is due to chance".
3. **Sample code must show what the text says.** If you write "runs without error", do not show an error; do not define a function twice; run the code once in your head.
4. **Respect the length.** "Short" means short; "one paragraph" means one, not three.
5. **Call a guess a guess** and say which data would confirm it.

## Step 4: Check after writing

```bash
python3 tools/fix.py draft.md --write                 # 1. safe auto-fix: ZWNJ, Arabic letters, punctuation, Persian digits
python3 tools/style_check.py draft.md                 # 2. stretched verbs, توسط, می‌باشد, clichés, unmarked ezafe, repetition
python3 tools/term_check.py draft.md                  # 3. unstable terms (two equivalents for one concept)
python3 tools/spell_check.py draft.md                 # 4. typos and unknown words, with suggestions
python3 tools/term_check.py draft.md --profile NAME   # with an organisation standard; forbidden forms are flagged
```

`fix.py` changes only what needs no judgement, and leaves code, links and `<!-- dehkhoda-ignore-start -->…<!-- dehkhoda-ignore-end -->` regions alone. The other tools only report; fix each item with judgement. Some warnings (a passive in legal text, for instance) may be right as written. Tool messages are in Persian.

If you cannot run code, do the same check by hand with the checklist below.

## Final checklist

- [ ] No «می‌باشد», «مورد … قرار گرفتن» or «توسط» that could be made active.
- [ ] «انجام دادن/صورت گرفتن/نمودن» replaced wherever a simpler verb exists.
- [ ] Every technical term has one form through the whole text.
- [ ] No word repeated more than twice in a paragraph (except a key term).
- [ ] ZWNJ and Persian punctuation are right; no space before a mark, one after it.
- [ ] Sentence length varies; no paragraph has three sentences in a row with the same structure.
- [ ] Ezafe after silent «ه» is marked: «نسخهٔ جدید»، «درآمد تکرارشوندهٔ ماهانه».
- [ ] Every heading, read on its own, has one meaning and uses the same name for its subject as the text under it.
- [ ] Interpretive text: the summary alone is enough to decide; headings are sentences; every section has «پس»; every number has a comparison and a judgement.
- [ ] Interpretive report: cover, introduction, table of contents, concrete headings, numbered captions that the text refers to, explained bullet lists, closing summary of a few paragraphs.
- [ ] Nothing invented; numbers recomputed; sample code matches the text; length as requested.

## Folder structure

```
SKILL.md                     this file
core/verbs.md                verbs: simple/compound, active/passive, tense, agreement (Persian)
core/punctuation.md          punctuation and ZWNJ (Persian)
core/vocabulary.md           vocabulary, clichés, translationese, register (Persian)
core/reasoning.md            conclusion, argument and summary in interpretive text (Persian)
core/report-structure.md     the seven fixed parts of an interpretive report
domains/GLOSSARY_FORMAT.md   glossary format
domains/<domain>/rules.md    style rules of a domain, with before/after examples (Persian)
domains/<domain>/glossary.csv  glossary of a domain
domains/marketing/specialized-prose.md  the language of specialist SEO and marketing prose
domains/marketing/article-writing.md    structure of an educational article
modes/                       workflows of the four specialist modes
design/DESIGN_SYSTEM.md      design system: tokens, 40 components and how to choose one
tools/make_deck.py           builds an HTML deck from JSON
tools/make_report.py         builds an HTML report; warns when a part or the conclusion is missing
tools/make_docx.py           builds a Word report from the same JSON, with cover, contents and captions
tools/fix.py                 safe auto-fix (ZWNJ, letters, punctuation, digits, line direction)
tools/check_file.py          checks and fixes right-to-left settings in docx, pptx, html and pdf
tools/spell_check.py         typos, with a list of about 194 thousand words (data/)
tools/lookup.py              search the glossaries
tools/term_check.py          term consistency
tools/style_check.py         verbs, clichés, punctuation, ezafe, repetition
tools/build_profile.py       builds an organisation profile from DICTIONARY.md
formats/                     guides for Word, PowerPoint, PDF, HTML and fonts
assets/fonts/                Vazirmatn and Lalezar (OFL); install with scripts/install_fonts.py
data/                        hazm word list (MIT) for the spell-checker
profiles/<name>/             vocabulary and writing standard of one organisation (only with --profile)
```
