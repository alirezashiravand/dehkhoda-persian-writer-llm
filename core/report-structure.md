# Structure of an interpretive report

Applies to every report that explains or interprets something, in any format: Word (`.docx`), HTML, PDF or Markdown. `core/reasoning.md` covers the argument (answer, evidence, consequence); this file covers the parts a reader expects to find.

`tools/make_docx.py` and `tools/make_report.py` build the report from one JSON spec and warn when any rule below is broken. With `--strict` they refuse to build.

## The seven rules

| # | Rule | Spec keys | What the checker looks for |
|---|---|---|---|
| 1 | **Cover page**: title (what the report is about), subtitle, team, author, date | `title`, `subtitle`, `team`, `author`, `date` | every key is filled |
| 2 | **Introduction** («مقدمه»): what the report says, where the data comes from, what will be explained or interpreted | `introduction.about`, `.sources[]`, `.scope` | all three are present |
| 3 | **Table of contents** («فهرست مطالب») | built automatically from section titles | nothing to write |
| 4 | **Concrete headings**: a heading states the finding of its section in one line (70 characters at most). No abstract labels, and no heading copied from a book, article or another report | `sections[].title` | abstract labels («نتایج»، «تحلیل»، «بررسی X») and headings longer than 70 characters are rejected |
| 5 | **Caption and reference number** under every image, chart and table, and a reference to it in the text | `caption`, `id` on the block; `{ref:id}` in any text | caption present; each figure is cited at least once |
| 6 | **Bullet lists are introduced or summed up** | `intro` and/or `summary` on a `bullets` block | at least one of the two |
| 7 | **Closing summary** («جمع‌بندی»): a few paragraphs that gather the whole report | `closing_summary[]` | at least two paragraphs |

The parts always appear in this order: cover, table of contents, executive summary, introduction, sections, closing summary, caveats, next steps.

## How to write each part

**Cover.** The title names the subject or asks the question the report answers. The subtitle narrows it: period, scope, or the decision it serves. Never invent a name or date; write a placeholder such as «[نام نویسنده]».

**Introduction.** Three short paragraphs, one job each. It is not the executive summary: the summary gives the answer, the introduction tells the reader what they are about to read and how far to trust it.

```
این گزارش توضیح می‌دهد چرا فروش آبان ۸٪ کمتر از هدف شد و برای جبران آن چه باید کرد.
داده‌ها از داشبورد فروش روزانه (۱ مهر تا ۳۰ آبان ۱۴۰۵) و گزارش قیف خرید آمده است.
ابتدا نشان می‌دهیم افت از کدام شاخص می‌آید، بعد آن را به دستگاه و گام خرید می‌شکنیم.
```

**Headings.** Test: read only the headings. Do they tell the story?

<!-- dehkhoda-ignore-start -->
| Abstract (rejected) | Concrete |
|---|---|
| تحلیل فروش | فروش ۸٪ از هدف عقب ماند، با این‌که بازدید بیشتر شد |
| بررسی قیف خرید | افت فقط در موبایل و فقط در گام پرداخت دیده می‌شود |
| نتایج | صفحهٔ پرداخت تازه محتمل‌ترین علت است |
<!-- dehkhoda-ignore-end -->

Keep a heading to one line: one finding, without its numbers and side clauses. «باز شدن لینک در اپلیکیشن علت شکاف نیست» is a heading; the count of lost sessions belongs in the text under it. Sections are numbered automatically; give a section an `id` and write `{ref:id}` to get «بخش ۳» instead of typing the number.

A heading is read without context (in the table of contents, in search results, while skimming), so three more rules apply, to chart labels, column titles and button text as well: no word that reads two ways, the same name for a thing in the heading and in the text under it, and the subject's own name before any metaphor. Details and examples: `core/reasoning.md`, «تیتر بی‌بافت خوانده می‌شود». No tool catches these; read each heading on its own.

Write headings in your own words. A phrase lifted from a known title, slogan or someone else's report does not belong in a heading.

**Figures and tables.** Charts and images are numbered «شکل ۱، شکل ۲»; tables are numbered «جدول ۱، جدول ۲». Numbering is automatic. The caption says what is shown, with unit and period: «شکل ۲: نرخ تکمیل پرداخت در مهر و آبان، به تفکیک دستگاه (٪)». The text must point at the figure before or right after it: «همان‌طور که {ref:pay} نشان می‌دهد…» becomes «همان‌طور که شکل ۲ نشان می‌دهد…». A figure nobody refers to is decoration; remove it or use it.

**Say each thing once.** The paragraph before a table introduces it, the caption names it, and the «پس» line draws the consequence. `finding` and `message` under a figure are optional: add them only when they say something those three do not. A finding that repeats the sentence above the table makes the reader read it twice.

**Bullet lists.** A list is evidence, not a conclusion. Open it with a sentence that says what the items are, or close it with a sentence that says what they add up to. Better: both.

```
سه توضیح ممکن بود که داده دو تای آن‌ها را رد می‌کند:
• کمبود تقاضا: رد می‌شود، چون بازدید بیشتر شده است.
• تخفیف کمتر: رد می‌شود، چون ارزش سفارش ثابت است.
• مشکل در مسیر خرید: با داده می‌خواند.
پس بخش بعدی فقط مسیر خرید را بررسی می‌کند.
```

**Closing summary.** Two to four paragraphs a reader could read instead of the whole report: what was asked and found, the strongest evidence and its limits, what to do next. It restates the argument in connected prose; it does not list the section titles again.

## Spec

```json
{
  "title": "…", "subtitle": "…", "team": "…", "author": "…", "date": "۳ آذر ۱۴۰۵",
  "introduction": {"about": "…", "sources": ["…", "…"], "scope": "…"},
  "summary": {"answer": "…", "evidence": "…", "recommendation": "…", "unknown": "…"},
  "sections": [
    {"id": "pay-step", "title": "a full sentence, one line: the finding",
     "blocks": [
       {"type": "text", "text": "… {ref:pay} …"},
       {"type": "bars", "id": "pay", "caption": "…", "labels": [], "values": []},
       {"type": "bullets", "intro": "…", "items": ["…"], "summary": "…"}
     ],
     "takeaway": "the «پس» sentence"}
  ],
  "closing_summary": ["paragraph 1", "paragraph 2", "paragraph 3"],
  "caveats": ["…"],
  "next_steps": [{"action": "…", "owner": "…", "due": "…"}]
}
```

Full example: `examples/report.json`.

## Writing the report by hand

When no tool is available (plain Markdown, or a chat answer), keep the same parts and the same order, number figures and tables yourself, and go through the seven rules before delivering.
