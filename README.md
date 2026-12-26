# Dehkhoda

**Persian (Farsi) writing for AI.** A skill for Claude and other models that writes Persian like a professional, keeps specialist terminology consistent, and builds reports that reach a conclusion.

[راهنمای کوتاه فارسی](README.fa.md) · [Benchmarks](benchmark/RESULTS.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · MIT

## Features

- **Writing rules**: simple active verbs, punctuation and half-spaces (ZWNJ), vocabulary and register (`core/`)
- **Conclusion and argument**: every interpretive text carries an answer, its evidence, a summary and a next step (`core/reasoning.md`)
- **12 domains**: programming, data analysis, data engineering, SEO, marketing, DevOps, business metrics, e-commerce, reports and dashboards, social media, academic writing, blockchain
- **934 terms**, each with a policy: Persian only, keep Latin, or both on first use
- **Organisation profiles**: your company's term standard overrides the general rules; a real 329-term profile ships with the skill
- **Deck generator**: HTML slides from 40 components, with presentation mode and PDF printing (`/deck_generator`)
- **Report generator, HTML and Word**: one JSON spec builds a printable HTML page or a right-to-left `.docx` (`/html_report_generator`, `/doc_writer`)
- **Report structure that is checked, not hoped for**: cover page, introduction with data sources, table of contents, concrete headings, numbered captions that the text refers to, explained bullet lists, closing summary (`core/report-structure.md`)
- **Articles and documents**: `/article_generator` and `/doc_writer`
- **Safe auto-fix**: half-spaces, Arabic letters, punctuation, Persian digits; code and links are never touched
- **Checkers**: style and verbs, term consistency, spell-check with a 194,000-word list
- **Persian files**: right-to-left fixes for Word and PowerPoint, checks for PDF and HTML, Vazirmatn and Lalezar fonts
- **Themes**: your organisation's colours and font for decks and reports
- **No dependencies**: Python 3.8+, standard library only; 85 tests

## Install

The skill follows the open Agent Skills format (a folder with `SKILL.md`), so the same package works in several products. Menu names change often; each section links to the vendor's own guide.

### Claude (web, desktop, mobile)

1. Download `persian-writer-dehkhoda.skill` from the [latest release](https://github.com/alirezashiravand/dehkhoda-persian-writer-llm/releases/latest).
2. In Claude, open **Customize → Skills** (in some layouts: **Plugins → Add**), choose **Upload a skill** and select the file.
3. Make sure **Code execution and file creation** is on under Settings → Capabilities; the checkers and builders need it.

Guide: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### Claude Code

```bash
# as a plugin (adds the four slash commands)
/plugin marketplace add alirezashiravand/dehkhoda-persian-writer-llm
/plugin install persian-writer-dehkhoda@persian-writer-dehkhoda

# or as a skill folder
git clone https://github.com/alirezashiravand/dehkhoda-persian-writer-llm ~/.claude/skills/persian-writer-dehkhoda
```

### ChatGPT

**With Skills** (plans and workspaces where Skills are available):

1. Download `persian-writer-dehkhoda.skill` from the latest release. If the uploader accepts only `.zip`, rename the file to `persian-writer-dehkhoda.zip`; the content is the same.
2. In the sidebar open **Plugins → Skills**, choose **Add → Upload from your computer** and select the file.
3. Ask for Persian text, or call the skill by typing `@` and picking it.

Guide: [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

**Without Skills** (any plan): create a Project or a custom GPT, upload [`universal/dehkhoda-full.md`](universal/dehkhoda-full.md) as a file, and paste the short instruction below.

### Gemini

1. On gemini.google.com (or the Mac app) create a new **skill**.
2. Paste the short instruction below as the skill's instructions.
3. Upload [`universal/dehkhoda-full.md`](universal/dehkhoda-full.md) as the skill's file. If `.md` is refused, rename it to `.txt`. Archives such as `.skill` or `.zip` cannot be uploaded there.

Guide: [About the transition from Gems to skills](https://support.google.com/gemini/answer/18560919).

### Any other model

Paste [`universal/dehkhoda-core.md`](universal/dehkhoda-core.md) (core rules, about 41 KB) into the system prompt, or attach [`universal/dehkhoda-full.md`](universal/dehkhoda-full.md) (all rules and glossaries, about 290 KB) as a file.

### Short instruction for ChatGPT projects, custom GPTs and Gemini

```text
Whenever you write, edit or translate Persian (Farsi), follow the attached file dehkhoda-full.md:
simple active verbs, «است» instead of «می‌باشد», correct ZWNJ, Persian punctuation and digits,
and one Persian term per concept, taken from the glossaries in the file.
A report or analysis must state its answer first, give evidence, and end with a conclusion and a next step.
Never invent numbers, names or dates; use a placeholder such as «[نام مسئول]».
```

### What works where

| | Rules and glossaries | Checkers and auto-fix | Deck, HTML and Word builders | Slash commands |
|---|---|---|---|---|
| Claude with the skill | yes | yes | yes | by asking in words |
| Claude Code plugin | yes | yes | yes | yes |
| ChatGPT with Skills | yes | where the workspace can run code | where the workspace can run code | by asking in words |
| ChatGPT project or GPT, Gemini skill, other models | yes | no (apply the checklist by hand) | no | no |

The tools are plain Python 3.8+ with no dependencies, so you can also run them yourself on any text a model produced: `python3 tools/fix.py draft.md --write`.

## Usage

Once installed, the skill activates whenever you ask for Persian text. For specialist work, use a command:

| Command | Output |
|---|---|
| `/deck_generator مرور عملکرد پاییز` | HTML deck that follows goal → result → learning → decision → plan → ask |
| `/html_report_generator چرا فروش آبان افت کرد؟` | HTML report with cover, contents, summary, argued sections, closing summary and next steps |
| `/article_generator کش مرورگر چیست` | Article with sentence headings and consistent terms |
| `/doc_writer گزارش افت فروش آبان در قالب Word` | Word report (`.docx`), decision doc, proposal, how-to or meeting notes |

In Claude Code the commands carry the plugin prefix: `/persian-writer-dehkhoda:deck_generator`.

## Before and after

### 1. Auto-fix (real output of `tools/fix.py`)

<!-- dehkhoda-ignore-start -->
```text
before:  اين گزارش توسط تيم ما تهيه شده است , و نتايج آن در 3 بخش ارائه ميشود. آيا كتاب ها رسيدند?
after:   این گزارش توسط تیم ما تهیه شده است، و نتایج آن در ۳ بخش ارائه می‌شود. آیا کتاب‌ها رسیدند؟
```
<!-- dehkhoda-ignore-end -->

What needs judgement is left alone and reported by `style_check.py`: «توسط» (a translated passive) → make the sentence active.

### 2. Text with no conclusion, and text with one (teaching example from `core/reasoning.md`)

<!-- dehkhoda-ignore-start -->
> **Before:** در این گزارش عملکرد فروش آبان بررسی شده است. فروش کل ۴۲۰ میلیارد تومان بود. نرخ تبدیل ۲٫۱٪ و میانگین ارزش سفارش ۸۵۰ هزار تومان بوده است. در مجموع عوامل مختلفی بر عملکرد فروش تأثیرگذار بوده‌اند و پیشنهاد می‌شود بررسی‌های بیشتری انجام شود.
<!-- dehkhoda-ignore-end -->

> **After:** **فروش آبان ۸٪ کمتر از هدف شد، و علتش تبدیل است، نه ترافیک.** ترافیک ۵٪ بیشتر از مهر بود، ولی نرخ تبدیل از ۲٫۶٪ به ۲٫۱٪ رسید؛ پس مشتری آمده و نخریده است. میانگین ارزش سفارش ثابت ماند، بنابراین تخفیف‌ها هم عامل افت نیستند. **پیشنهاد:** تیم محصول تا آخر همین هفته صفحهٔ پرداخت موبایل را با نسخهٔ قبلی مقایسه کند.

The first lists numbers. The second states the finding in its title, compares each number with something, rules out two rival explanations with «پس» and «بنابراین», and ends with who does what by when.

### 3. One request, two writers (real model output, unedited)

Two separate writers on the same model got the same [request](examples/before-after/prompt.txt): a 200-word report from six advertising and sales figures. One had no skill; the other had Dehkhoda. Both full texts are in [`examples/before-after/`](examples/before-after/).

| | Without Dehkhoda | With Dehkhoda |
|---|---|---|
| Title | A topic: "Advertising performance report; Mehr vs Aban" | The question: "Did Aban's extra budget bring more orders?" |
| First sentence | A summary with three figures | "No.", then the reason and the recommendation |
| Rival explanation | Says other channels dropped too | Computes it: without Instagram the conversion rate is 2.25%, about 14,500 fewer orders |
| What is unknown | Not stated | Stated separately |
| Next step | Three suggestions, no owner or date | One action with "[owner]" and "[date]" placeholders instead of invented names |

This is one run, not a benchmark. The writer without the skill also wrote a sound text and got the arithmetic right; the difference is that the second text opens with the answer, tests an explanation with a number and says what is still unknown.

## Decks and reports

```bash
python3 tools/make_deck.py examples/deck.json -o deck.html          # sample deck, 8 slides
python3 tools/make_deck.py examples/components.json -o gallery.html # gallery of all 40 components
python3 tools/make_report.py examples/report.json -o report.html    # sample report, HTML
python3 tools/make_docx.py examples/report.json -o report.docx      # the same report as a Word file
```

- **Input** is a JSON file; **output** is one self-contained HTML file with the font embedded, or a right-to-left Word file.
- **Components**: metric cards and lists, trend (vs target or previous period), bar, grouped bar, before/after, slope, waterfall, heatmap, ranking, share, progress, ring, funnel, comparison and options tables, process steps, flowchart, checklist, timeline, Gantt, learnings, decisions, asks, trace chain, roadmap, quote, image frame, empty state. Full list: [`modes/deck.md`](modes/deck.md).
- **Status is always a word** («در مسیر», «نزدیک هدف», «دور از هدف», «سنجیده نشده») and below-target values are hatched, so meaning never depends on colour alone.
- **The tools check the argument**: a title that is only a label, a chart with no message, a report with no conclusion or next step gets a warning, and `--strict` refuses to build it.
- **Every interpretive report has seven fixed parts**, in HTML and in Word alike:

  | Part | What the tools do |
  |---|---|
  | Cover page: title, subtitle, team, author, date | warn about each missing field |
  | Introduction: what the report says, data sources, what is explained | warn about each missing piece |
  | Table of contents | built from the section titles (a real field in Word) |
  | Concrete headings | reject abstract labels such as «نتایج» or «تحلیل فروش» |
  | Caption and reference number under every image, chart and table | number them («شکل ۱», «جدول ۱»), resolve `{ref:id}` in the text, warn about a figure nobody cites |
  | Bullet lists introduced or summed up | warn about a bare list |
  | Closing summary of a few paragraphs | warn when it is missing or a single line |

- **Design system**: tokens, all 40 components and a "which question, which component" table in [`design/DESIGN_SYSTEM.md`](design/DESIGN_SYSTEM.md). Comparison is built in: against a target, the previous period, or a parameter such as channel or device.
- **Organisation themes**: [`render-themes/`](render-themes/README.md).

## Tools

| Tool | Job |
|---|---|
| `tools/fix.py` | Safe auto-fix; `--diff` to preview, `--write` to apply |
| `tools/style_check.py` | Light-verb chains, clichés, missing ezafe, punctuation, mixed script |
| `tools/term_check.py` | One concept written several ways; with `--profile`, an organisation's forbidden forms |
| `tools/spell_check.py` | Typos with suggestions |
| `tools/lookup.py` | Preferred form, policy and other forms of a term |
| `tools/make_deck.py`, `tools/make_report.py`, `tools/make_docx.py` | Build decks, HTML reports and Word reports from JSON |
| `tools/check_file.py` | RTL checks for docx, pptx, html, pdf; fixes docx and pptx |
| `tools/build_profile.py` | Build an organisation profile from a Markdown file |

Skip a region in every tool with `<!-- dehkhoda-ignore-start -->` … `<!-- dehkhoda-ignore-end -->`.

## Organisation profiles

Write your team's glossary in `profiles/<name>/DICTIONARY.md` and run `python3 tools/build_profile.py <name>`. A profile that must stay private lives in the git-ignored `private/profiles/`. Two profiles ship with the skill: [`iranian-ecommerce-reporting`](profiles/iranian-ecommerce-reporting/) (a real analytics team's standard, brand names removed) and [`example-reporting`](profiles/example-reporting/) (a small sample).

## Benchmarks

Against [persian-writing](https://github.com/ali2000hos/persian-writing), on held-out sentences:

| Measure | Dehkhoda | persian-writing |
|---|---|---|
| Errors found | **52/56** | 22/56 |
| Auto-fixes exactly right | **23/23** | 19/23 |
| False alarms or wrong fixes | 0 | 0 |
| Blind test of model output (12 judgements) | 2 wins | **9 wins** |

In the blind test our language scores were ahead or level, but persian-writing won on content accuracy. The "content accuracy" and "conclusion and argument" rules were added after that and have not been re-measured. Method, every output and a feature comparison: [`benchmark/RESULTS.md`](benchmark/RESULTS.md).

## What the skill runs on your machine

Nothing runs by itself: there are no hooks, no MCP servers and no background processes. The skill contains Python scripts (standard library only) that Claude runs when a task calls for them, or that you run yourself.

- **Network:** no script connects to the internet or sends data anywhere.
- **Files:** the scripts read the files you point them at and write only the output you ask for (`--write`, `-o`).
- **Other programs:** `tools/make_docx.py` starts a local headless Chrome (or Playwright, if installed) to turn a chart into a PNG; `tools/check_file.py` calls `pdftotext` and `pdffonts` when they are installed; `scripts/install_fonts.py` copies the bundled fonts into your user font folder and, on Linux, runs `fc-cache`. It runs only when you call it.
- **Bundled data:** `data/words.tsv.gz` is a compressed word list from hazm (MIT), read by the spell-checker.

## Language

Documentation, workflows and code are in English. Persian is kept where it is the subject: the rule files in `core/` and `domains/` (they teach Persian by example), glossaries, examples, and the messages the tools print about Persian text.

## Contributing

The most useful contribution is one term, with evidence of how practitioners write it. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT ([LICENSE](LICENSE)). The word lists in `data/` come from [hazm](https://github.com/roshan-research/hazm) (MIT); the fonts in `assets/fonts/` are under SIL OFL 1.1.
