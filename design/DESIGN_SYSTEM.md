# Dehkhoda design system

The reference for the look and behaviour of decks and reports built by `tools/make_deck.py`, `tools/make_report.py` and `tools/make_docx.py`. Live gallery: `python3 tools/make_deck.py examples/components.json -o gallery.html`.

The system has one goal: **within seconds the reader knows whether a number is good or bad, compared with what, and what to do now.** Every rule below follows from that. All rendered text is Persian and right-to-left.

## 1. Principles

1. **Every number has a baseline.** A target, the previous period, or another parameter (channel, device, region). A component that cannot take a baseline is not in this system.
2. **Meaning never rests on colour alone.** Status always has a word, and a value below target is hatched; it reads in black-and-white print and for colour-blind readers.
3. **One sign, one meaning, everywhere.** Black dashed line: target. Grey dashed line: previous period. Diamond: milestone. Hatch: below target, or tentative.
4. **Every data block has a message.** `finding` and `message` under the block, or a `takeaway` for the whole slide.
5. **The empty state is designed too.** An unknown value stays `null` and shows as «سنجیده نشده»; no number is made up.
6. **Right-to-left from the ground up.** Text, tables, funnels, timelines and Gantt charts start from the right. Only the time axis of line and bar charts runs left to right, because readers are used to it.

## 2. Tokens

All are CSS variables in `tools/render.css`; an organisation theme can override them (`render-themes/README.md`).

### Colour

| Role | Variable | Default | Use |
|---|---|---|---|
| Primary text | `--ink` | `#191919` | titles, numbers, important labels |
| Body text | `--ink-2` | `#3d3d3d` | paragraphs |
| Secondary text | `--ink-3` | `#666` | axis labels, captions |
| Muted | `--ink-4` | `#9c9c9c` | empty state, previous period |
| Rule | `--rule` | accent 14% over grey | dividers, grid lines |
| Fill | `--fill` | accent 6% over white | text backgrounds: contents box, «پس» line, finding box, bar track |
| Fill, stronger | `--fill-2` | accent 11% over white | table header, section number badge |
| Message box | `--dark` | `#16202e` | cover, message, executive summary |
| Accent | `--accent` | `#257de0` | label above a title, current step |
| Series 1 to 3 | `--s1`, `--s2`, `--s3` | `#257de0`, `#f47230`, `#00b894` | chart series, in this fixed order |
| Baseline | `--prev` | `#c4c7cc` | "before" values, the Gantt plan |
| On track | `--good` | `#0aac23` | status |
| Near target | `--watch` | `#fbb315` | status |
| Off target | `--bad` | `#dc3c3d` | status, always with hatch or a word |

- **Never use a status colour for a chart series**, or the reverse. Green means "on track", not "series four".
- **No more than three series in one chart.** Move the fourth to a second chart or fold it into «سایر».
- **A continuous value has one hue** that runs from light to dark (heatmap), never a rainbow.
- **A background behind text is never flat grey.** `--fill`, `--fill-2`, `--rule` and `--page` are mixed from `--accent`, so every surface carries a little of the theme's hue and follows the theme when the accent changes.
- An organisation theme changes `--accent`, `--dark`, the text colours and the font; status colours stay fixed.

### Status

Computed from value and target (`higher_is_better: false` for metrics such as time and cost):

| Status | Condition | Word shown | Sign |
|---|---|---|---|
| `good` | target reached | در مسیر | green circle |
| `watch` | 85% of target or more | نزدیک هدف | amber square |
| `bad` | below 85% of target | دور از هدف | red diamond, hatch |
| `none` | value or target unknown | سنجیده نشده | grey dashed outline |

### Type

The default font is Vazirmatn (embedded in the output file). Line height 1.9 to 2.

**Report** (HTML and PDF): a modular scale with ratio 1.25 from a 13 px body. Body text is never larger than 13 px; headings step up from it.

| Role | Size (px) / weight |
|---|---|
| Report title (h1) | 26 / 900 (32 on the printed cover) |
| Section title (h2) | 20 / 800 |
| Sub-heading (h3) | 16 / 700 |
| Body, «پس» line | 13 / 400 |
| Table cell, finding box, caveat | 12.5 |
| Caption, table header, labels | 11.5 |

**Deck** (1280 by 720 slide, read from a distance):

| Role | Size (px) / weight |
|---|---|
| Cover title | 52 / 900 |
| Slide title | 30 / 900 |
| Metric card number | 26 / 900 |
| Slide body | 15 / 400 |
| Labels and captions | 12 to 13 / 700 |

- No italics and no letter-spacing. Emphasis by weight.
- Digits are Persian; thousands separator «٬» and decimal mark «٫». The tools convert them.

### Size and spacing

A slide is 1280 by 720 with 56 horizontal padding. Card radius 12; chips fully rounded. Gap between blocks 14 and between columns 18. Bars are at most 24 wide with a 4 rounded end and a gap of 2 between neighbours. Chart lines are 2 thick.

## 3. Components

Each component is a JSON block: `{"type": "<name>", "title": "…", …}`. Every data block accepts `finding` and `message`. In a report, every data block and image also takes `id` and `caption` (section 6).

### Metrics

| `type` | When | Data |
|---|---|---|
| `metric_cards` | one to four headline numbers | `items: [{label, value, unit, target, previous, period, trend, higher_is_better}]` |
| `metric_list` | five metrics or more | `items: [{label, value, change, status, trend}]` |
| `delta` | effect of one change on one metric | `label, before, after, target, period` |
| `progress` | progress of several metrics to target | `items: [{label, value, target}]` |
| `ring` | percent of one target achieved | `value, label` |

### Comparison

| Compared with | `type` | Data |
|---|---|---|
| a target, over time | `trend` | `labels, series: [{name, values}], target` |
| the previous period, over time | `trend` | the same, with `previous: […]` and `previous_name` |
| an event | `trend` | the same, with `marker: {index, label}` |
| a target, across categories | `bars` | `labels, values, target` or `targets: […]` |
| a parameter (channel, device) | `grouped_bars` | `labels, series: [{name, values}], target` |
| before and after, several metrics | `paired_bars` | `items: [{label, before, after, target}]` |
| before and after, who moved | `slope` | `items: [{label, before, after}], before_label, after_label` |
| before, after, target and status | `comparison` | `rows: [{label, before, after, target}]` |
| each other (rank) | `rank_bars` | `items: [{label, value}], unit` |
| the whole (share) | `stacked` | `parts: [{label, value}], total` |
| two dimensions (day by hour) | `heatmap` | `rows, cols, values: [[…]]` |
| options on the same criteria | `options` | `criteria, options: [{name, cells, recommended}]` |
| pros and cons | `pros_cons` | `pros, cons` |

### Explaining a change

| `type` | When | Data |
|---|---|---|
| `waterfall` | how one number became another | `start: {label, value}, steps: [{label, value}], end_label` |
| `funnel` | drop-off through successive steps | `items: [{label, value}]` |

### Process and time

| `type` | When | Data |
|---|---|---|
| `steps` | linear process, up to six steps | `items: [{title, text, kind}]`; `kind`: `ai` or `human` |
| `flowchart` | process with decisions and branches | `nodes: [{id, label, kind, row, col}], edges: [{from, to, label}]`; `kind`: `start`, `step`, `decision`, `ai`, `human`, `end` |
| `stepper` | where we are | `items: [{title, state}]`; `state`: `done`, `current`, `next` |
| `checklist` | what is done | `items: [{text, state, owner, due}]`; `state`: `done`, `todo`, `blocked` |
| `timeline` | events in time | `events: [{date, title, text, kind}]`; `kind`: `milestone`, `now`, `future` |
| `gantt` | plan, progress and today | `periods, today, items: [{label, owner, start, end, progress, milestone, tentative, status}]` |
| `roadmap` | simple plan without progress | `periods, items: [{label, owner, start, end, milestone, tentative}]` |

In `flowchart`, `row` counts from the top and `col` from the right; there is no automatic layout. In `gantt` and `roadmap`, `start` and `end` are period numbers (from 1) and `today` may be fractional.

### Narrative

| `type` | When | Data |
|---|---|---|
| `learnings` | challenge, lesson, evidence | `rows: [{challenge, lesson, evidence}]` |
| `decisions` | keep, change, stop | `keep, change, stop: [{text, basis, owner}]` |
| `asks` | requests to the decision maker | `items: [{kind, text, for, due, risk}]` |
| `trace` | which lesson each ask came from | `items: [{kind, label}]` |
| `insight` | the most important point | `label, text, points` |
| `quote` | user or customer feedback | `text, by` |
| `callout` | «نکته:» or «احتیاط:» | `kind, text` |

### Base

`text`, `bullets` (with `intro` and `summary`), `card`, `table` (a cell may be `{"chip": "…", "status": "good"}`), `image` (leaves a placeholder without `src`), `empty`, `reading` (finding and message on their own), `tokens` (colour and type samples of this document).

Layout: `{"columns": [[…], […]], "ratio": [1.2, 1]}` puts blocks side by side.

## 4. Choosing a component

| The reader asks | Component |
|---|---|
| Where are we now? | `metric_cards` |
| Will we reach the target? | `trend` with `target`, or `progress` |
| Are we better than last year? | `trend` with `previous` |
| Which part is behind? | `bars` with `targets`, or `comparison` |
| Is mobile or desktop better? | `grouped_bars` |
| Why did the number change? | `waterfall` |
| Where do customers drop off? | `funnel` |
| Who moved? | `slope` |
| When is it busiest? | `heatmap` |
| Which way should we go? | `options` and `pros_cons` |
| How is the work done? | `steps` or `flowchart` |
| Are we behind plan? | `gantt` |
| What is left? | `checklist` |

## 5. Do and don't

<!-- dehkhoda-ignore-start -->
| Do | Don't |
|---|---|
| At most two data blocks per slide | Six small charts nobody can read |
| Sentence title: «افت فقط در موبایل است» | Label title: «تحلیل فروش» |
| Unit in the block title: «نرخ تبدیل (٪)» | Unit in every cell |
| Bar axis from zero | A cut axis to exaggerate a difference |
| Two metrics on two scales in two charts | Two vertical axes in one chart |
| `null` for an unknown value | Zero or a guessed number |
| Open the file and look after building | Trusting that no text overflows |
<!-- dehkhoda-ignore-end -->

## 6. Reports: captions, numbering and contents

Rules: `core/report-structure.md`. In a report (HTML or Word):

- Every chart and image is numbered «شکل ۱، شکل ۲…» and every table «جدول ۱، جدول ۲…», in order of appearance. `table`, `comparison`, `options` and `metric_list` count as tables; other data blocks and images as figures.
- The caption sits under the block, centred, in the caption style: bold number, then the text.
- `{ref:id}` in any text field becomes the figure's number. A figure that is never referred to raises a warning.
- Sections are numbered (a badge before the heading); `{ref:id}` with a section's `id` becomes «بخش ۳».
- `finding` and `message` are optional in a report: use them only when they say something the surrounding text and the «پس» line do not.
- The table of contents is built from section titles: linked in HTML, a real field in Word.
- In Word, charts are embedded as PNG rendered from these same components at 2x; tables and lists are native.

## 7. Accessibility and print

- Every chart has `role="img"` and a label, and every point and bar shows its value on hover.
- Status and "below target" read without colour (word, sign shape, hatch).
- Print: each slide is one 1280 by 720 page. A report prints on A4 with the cover on its own page; a section runs on across pages, while a table row, a figure with its caption, a «پس» line and a callout are never split, and a heading stays with the text after it. Background colours are kept in print.
- The font is embedded in the file; the output looks the same offline and on any machine.

## 8. Adding a component

1. Write a function in `tools/_render.py` that takes the block and returns HTML, and add it to `COMPONENTS`. If it shows data, add it to `DATA_BLOCKS` too (and to `TABLE_BLOCKS` if it should be numbered as a table).
2. Build the look from the tokens in section 2 only; do not define a new colour.
3. Design the empty state.
4. Put an example in `examples/components.json`; the test `test_every_component_is_demonstrated` fails without it.
5. Add a row to the tables in this document.
