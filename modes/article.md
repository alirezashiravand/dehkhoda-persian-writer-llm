# Article mode (`/article_generator`)

Output: an article in Markdown (or HTML when asked).

1. **Write the reader's question** and its answer in one sentence. That sentence goes in the first paragraph; no warm-up.
2. Identify the domain and read its rules: `domains/<domain>/rules.md`. For educational and SEO articles: `domains/marketing/article-writing.md` and `domains/seo/rules.md`.
3. **Outline with sentence headings.** Each heading is a claim or a real reader question. Heading test (`core/reasoning.md`, section 6): read only the headings; is the story complete? Write headings in your own words; do not borrow a known title or slogan. Then read each heading alone: it must have one meaning, and name its subject with the word the text uses (`core/reasoning.md`, «تیتر بی‌بافت خوانده می‌شود»).
4. Lock the terms: `python3 tools/lookup.py "<term>" --domain <domain>`.
5. Write. Each section: claim, evidence or example, and a «پس» sentence. An analytical article without «پس» is only description.
6. Every image, chart and table gets a caption and a number («شکل ۱»، «جدول ۱») and is referred to in the text. Every bullet list is introduced or summed up in a sentence.
7. **The ending** does not repeat the answer; it says what the reader can now do.
8. Check: `fix.py --write`, then `style_check.py`, `term_check.py` and `spell_check.py`.

Do not invent what you do not know (statistics, quotes, dates); write «[منبع لازم است]» and tell the user.
