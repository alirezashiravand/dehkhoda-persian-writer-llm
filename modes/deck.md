# Deck mode (`/deck_generator`)

Output: one self-contained HTML file with 16:9 slides, a presentation mode and PDF printing. Tool: `tools/make_deck.py`.

## Steps

1. **Write three sentences first** (`core/reasoning.md`, section 1): answer, reason, consequence. If the data cannot support them, ask the user. Never invent numbers or names; leave a placeholder: «[مقدار]».
2. **Choose the narrative.** For a period review, the six steps of `core/reasoning.md` section 5 (goal, result, lesson, decision, plan, ask). For a proposal or a single-topic analysis: problem, evidence, options, recommendation, next step.
3. **One message per slide.** The title is a full sentence that states the message. If the title cannot be a sentence, the slide has no message.
4. **Choose the component by the job of the data** (table below), not by looks. At most two data blocks per slide.
5. **Under every chart and table, a finding and a message** (`finding`, `message`), or one `takeaway` for the whole slide.
6. Write the JSON file and build:
   ```bash
   python3 tools/make_deck.py deck.json --check     # checks the argument only
   python3 tools/make_deck.py deck.json -o deck.html
   ```
7. Fix the warnings, open the file and look at the slides (overflowing text, overlapping labels). Follow the domain glossary and profile as for any other text: `python3 tools/term_check.py deck.json`.

## File format

```json
{
  "title": "deck title", "kicker": "label above the cover title", "subtitle": "…", "author": "…", "date": "۱۵ مهر ۱۴۰۵",
  "footer": "slide footer text", "theme": "default",
  "path": ["هدف", "نتیجه", "آموخته", "تصمیم", "برنامه", "درخواست"],
  "slides": [
    {"step": 2, "kicker": "نتیجه", "title": "a full sentence: the finding of this slide",
     "question": "the question this slide answers (optional)",
     "blocks": [ {"type": "metric_cards", "items": []}, {"columns": [[], []], "ratio": [1, 1.2]} ],
     "takeaway": "the slide's message in one sentence"}
  ]
}
```

`path` and `step` are optional; when present, each slide shows where the reader is in the narrative. Full example: `examples/deck.json`. Every component with data: `examples/components.json`.

## Components

Full reference (40 components, colour and type tokens, and a "which question, which component" table): `design/DESIGN_SYSTEM.md`. The common ones:

| Job of the data | `type` | Data |
|---|---|---|
| One or a few key numbers with target and status | `metric_cards` | `items: [{label, value, unit, target, period, trend, higher_is_better}]` |
| Several metrics in rows | `metric_list` | `items: [{label, value, change, status, trend}]` |
| Effect of one change on one metric | `delta` | `label, before, after, target, period` |
| Change over time (up to three series) | `trend` | `labels, series: [{name, values}], target, marker: {index, label}` |
| Periods or categories against a target | `bars` | `labels, values, target` or `targets` |
| Before and after for several metrics | `paired_bars` | `items: [{label, before, after, target}]` |
| Against the previous period | `trend` with `previous` | `previous: [...], previous_name` |
| Against a parameter (channel, device) | `grouped_bars` | `labels, series: [{name, values}]` |
| Why a number changed | `waterfall` | `start, steps: [{label, value}], end_label` |
| Who moved up or down | `slope` | `items: [{label, before, after}]` |
| Two dimensions (day by hour) | `heatmap` | `rows, cols, values` |
| Comparing options | `options`, `pros_cons` | `criteria, options: [{name, cells, recommended}]` / `pros, cons` |
| Ranking | `rank_bars` | `items: [{label, value}], unit` |
| Share of a whole | `stacked` | `parts: [{label, value}], total` |
| Progress to a target | `progress`, `ring` | `items: [{label, value, target}]` / `value, label` |
| Funnel | `funnel` | `items: [{label, value}]` |
| Free table | `table` | `columns, rows, align`; a cell may be `{"chip": "...", "status": "good"}` |
| Before, after, target and status | `comparison` | `rows: [{label, before, after, target}]` |
| Path of a process | `steps`, `stepper` | `items: [{title, text, kind}]` / `[{title, state}]` |
| Process with decisions | `flowchart` | `nodes: [{id, label, kind, row, col}], edges: [{from, to, label}]` |
| What is done | `checklist` | `items: [{text, state, owner, due}]` |
| Events in time | `timeline` | `events: [{date, title, text, kind}]` |
| Plan with progress and a today line | `gantt` | `periods, today, items: [{label, start, end, progress}]` |
| Challenge, lesson, evidence | `learnings` | `rows: [{challenge, lesson, evidence}]` |
| Keep, change, stop | `decisions` | `keep, change, stop: [{text, basis, owner}]` |
| Asks to the decision maker | `asks` | `items: [{kind, text, for, due, risk}]` |
| Trace chain | `trace` | `items: [{kind: learning/decision/action/ask, label}]` |
| Schedule | `roadmap` | `periods, items: [{label, owner, start, end, milestone, tentative}]` |
| Text and emphasis | `text`, `bullets`, `card`, `insight`, `callout`, `quote` | `text` or `items` |
| Image and empty state | `image`, `empty` | `src, caption` / `title, text` |

Status (`good`, `watch`, `bad`, `none`) is computed from value and target and always appears as a word: «در مسیر»، «نزدیک هدف»، «دور از هدف»، «سنجیده نشده». Use `null` for a value that was not measured; never make one up.

## Themes

`--theme <name>` changes colours and fonts: `render-themes/README.md`. An organisation's theme (brand colours and fonts) stays in `private/themes/` and is not published.
