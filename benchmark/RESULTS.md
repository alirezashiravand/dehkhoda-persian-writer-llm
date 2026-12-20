# Benchmark results

Compared with [ali2000hos/persian-writing](https://github.com/ali2000hos/persian-writing) (commit `75fcdf3`, 4 Oct 2026), measured 20 Dec 2026.

Separate measurements: the deterministic **checkers** and **fixers**, and the **model output** a writer produces with each skill.

## 1. Checkers

**Corpus.** `corpus.py`: 123 pairs of a correct Persian sentence and the same sentence with exactly one known error, in 30 categories and 4 groups:
A. orthography and layout (both tools claim to check these), B. verbs, register and clichés,
C. consistency across a paragraph (terminology, spelling), D. errors that need understanding (translationese, verb ellipsis, register), which no regex tool is expected to catch.

**Split.** Items alternate within each category between `dev` (67 pairs) and `test` (56 pairs). Our checkers were improved using the dev split only. Table below is the test split, measured once.

**Scoring.** A checker *detects* an error when it reports more issues on the broken sentence than on the correct one. A *false alarm* is any issue reported on a correct sentence. Reference tool: `scripts/fa_lint.py --check` (its report tool). Ours: `tools/style_check.py` + `tools/term_check.py`, all severity levels, without the repetition and sentence-length notes.

**Reproduce**
```bash
git clone https://github.com/ali2000hos/persian-writing /tmp/persian-writing
python3 benchmark/run_tools.py --split test --reference /tmp/persian-writing
```

### Test split (held out)

| گروه / دسته | dehkhoda | persian-writing (fa_lint) |
|---|---|---|
| zwnj-mi-space | 3/3 | 3/3 |
| zwnj-mi-joined | 2/2 | 1/2 |
| zwnj-ha | 2/2 | 1/2 |
| zwnj-tar | 2/2 | 2/2 |
| enclitic-he | 2/2 | 0/2 |
| arabic-chars | 2/2 | 2/2 |
| arabic-teh | 1/1 | 1/1 |
| latin-punct | 3/3 | 3/3 |
| space-before-punct | 2/2 | 0/2 |
| latin-quotes | 1/1 | 1/1 |
| multi-bang | 1/1 | 0/1 |
| fake-tanvin | 1/1 | 1/1 |
| em-dash | 1/1 | 1/1 |
| bidi-start | 2/2 | 1/2 |
| latin-digits | 2/2 | 2/2 |
| **A. املا و چیدمان** | **27/27** | **19/27** |
| mibashad | 2/2 | 0/2 |
| tavasot | 2/2 | 0/2 |
| mored-gharar | 2/2 | 0/2 |
| namudan | 2/2 | 0/2 |
| gardidan | 2/2 | 2/2 |
| surat-gereft | 1/1 | 0/1 |
| bayesti | 1/1 | 0/1 |
| cliche | 3/4 | 0/4 |
| raw-english-verb | 2/2 | 0/2 |
| latin-plural | 2/2 | 1/2 |
| **B. فعل، لحن، کلیشه** | **19/20** | **3/20** |
| term-mix | 4/5 | 0/5 |
| spelling-mix | 2/2 | 0/2 |
| **C. یکدستی در بند** | **6/7** | **0/7** |
| hard-translationese | 0/1 | 0/1 |
| hard-ellipsis | 0/1 | 0/1 |
| **D. دشوار (نیازمند فهم)** | **0/2** | **0/2** |
| **کل خطاهای پیداشده** | **52/56 (93٪)** | **22/56 (39٪)** |
| **هشدار نادرست روی جمله درست** | 0/56 | 0/56 |

**After measurement**, two misses on the test split were fixed (a cliché with words between «نقش بسزایی» and «ایفا»; the spelling «بانس ریت»). Re-running now gives 54/56 (dev split 63/67, still 0 false alarms); the table above is the honest first measurement.

**Honest notes**
- The corpus was written by the authors of this skill. The categories come from both tools' documented rules, and group A is exactly what the reference linter targets, but a corpus written by a third party would be a stronger test. Contributions of labeled pairs are welcome (dev split).
- Philosophies differ on one point we left out of the corpus: `fa_lint` asks for tanvin on established words («لطفاً»), we accept both. Neither choice is scored.
- Group D shows the limit of any pattern checker: translationese and wrong ellipsis need a model (or a human).
- The ezafe check is left out of this count: the corpus does not label ezafe, and some of its «clean» sentences («نسخه پشتیبان») leave it unmarked.

## 1b. Automatic fixers

Same corpus. For the 12 mechanical categories (half-spaces, Arabic letters, Latin punctuation, digits, spacing, repeated marks), a fixer **repairs** a pair when it turns the broken sentence into exactly the correct one. It **damages** a sentence when it changes a correct one, measured on every correct sentence.

| fixer | broken sentences repaired exactly (test) | correct sentences damaged (test) |
|---|---|---|
| dehkhoda `tools/fix.py` | **23/23 (100%)** | 0/56 |
| persian-writing `persian_cleanup.py --edit` | 19/23 (83%) | 0/56 |
| persian-writing `fa_lint.py --fix` | 13/23 (57%) | 0/56 |

Dev split: 26/26, 23/26 and 14/26, no damage for any.

```bash
python3 benchmark/run_fix.py --split test --reference /tmp/persian-writing
```

**Honest notes**
- Two fixes («ة» → «ه», Latin → Persian digits by default) were added after seeing dev misses; the test split was not used for tuning.
- Short corpus sentences hide problems that real text shows. We also ran the fixer on the 26 model outputs in `blind/` and read every change. That found four bugs, all fixed before release: section numbers («۴.۱.») turned into decimals, Markdown list markers («1.») turned into Persian digits (Markdown then stops treating them as a list), «502 Bad Gateway» lost its Latin digits, and the ezafe form was changed inconsistently inside compound words. After the fixes, every remaining change in those outputs was correct, but that review is not independent of the tuning.

## 1c. Spell-check and missing ezafe

No labeled corpus yet; these are spot measurements on the 26 model outputs in `blind/` (about 13,800 words), used while building the tools, so they are not held out.

- **Spell-check** (`tools/spell_check.py`, hazm word list + verb stems + our own loanword list): the first version flagged about 150 correct words (copula «بود/باشد», suffix «ـش», tanvin, prefixed words, technical loanwords). After handling those forms it flags one correct word at «warn» level («آنکال», now in `data/words-extra.txt`) and a handful at «info» level. On a sentence with three planted typos it finds all three and ranks the right word first.
- **Missing ezafe after silent «ه»** (`style_check.py`, category `ezafe`, info level): 10 hits on the 26 outputs, 9 correct («نسخه جدید»، «نقطه سفارش»، «صفحه محصول»…), 1 wrong («خواننده جایگاه خودش»: a subject, not ezafe).

## 2. Model output (blind)

**Method.** Each round: separate writer agents (same model, fresh context) completed the same Persian writing tasks, one with no skill, one with `persian-writing` (commit `75fcdf3`) and one with this skill. Outputs were shuffled under anonymous labels with a fixed seed and scored by **two independent judge agents** that saw only the request and the anonymous outputs. Scores are 1–5 on five criteria; each judge also picked a winner per task. Everything is in [`blind/`](blind/): tasks, raw outputs, both judges' scores and notes, and the label key.

### Round 1: 8 tasks, three conditions

| Criterion (mean of 16 scores) | dehkhoda | persian-writing | no skill |
|---|---|---|---|
| Natural Persian | **4.62** | 4.50 | 4.25 |
| Verbs and register | **4.81** | **4.81** | 4.50 |
| Terminology | 4.56 | **4.81** | 4.19 |
| Orthography | 4.44 | **4.88** | 3.94 |
| Task done, content accurate | **4.75** | 4.62 | 4.50 |
| **Mean** | 4.64 | **4.72** | 4.28 |
| **First place (of 16)** | 5 | **9** | 2 |

**persian-writing won round 1.** The judges agreed on the winner in 7 of 8 tasks. Our losses, from their notes: ezafe after silent «ه» left unmarked («نسخه جدید»), «جستجو» without a half-space, «جستجوگر» (ambiguous: also «search engine»), English comments in code for Persian beginners, «روال ذخیره‌شده» where practitioners say *Stored Procedure*, and business conclusions not deduced from the combination of metrics.

**Changes after round 1** (all to rules and glossaries, none to the judges' tasks): the ezafe mark is now required and added to 80 glossary forms (`scripts/mark_ezafe.py`, tested); «جست‌وجو» everywhere plus a checker rule; a section on deducing from several metrics together; Persian code comments for learners; Stored Procedure kept in Latin; brand placement in SEO titles; a checker for doubled words.

### Round 2: 6 new held-out tasks, after the changes

Because the changes came from round 1's notes, round 2 used new tasks the changes were not tuned on. Two conditions only (this skill vs `persian-writing`).

| Criterion (mean of 12 scores) | dehkhoda | persian-writing |
|---|---|---|
| Natural Persian | **4.83** | 4.58 |
| Verbs and register | **5.00** | 4.67 |
| Terminology | 4.75 | 4.75 |
| Orthography | 4.67 | 4.67 |
| Task done, content accurate | 4.08 | **4.67** |
| **Mean** | 4.67 | 4.67 |
| **Wins (of 12 judgements)** | 2 | **9** (1 tie) |

**Language quality is now ahead or level; persian-writing still wins most head-to-heads, on content.** Our writer invented concrete facts (times, owners, a product feature) instead of leaving placeholders, wrote a code example that contradicted its own text, and accepted a given p-value that the data did not support, which the other writer caught. These are not language errors, but a reader cares about them more than about a half-space.

**Changes after round 2:** a "content accuracy" step in `SKILL.md` (no invented facts, re-compute given numbers, code must match the text, respect requested length, name guesses as guesses) and two checklist items. **This step has not been measured yet**; round 3 needs new tasks.

**Honest limits.** 14 tasks and two judges is a small sample; judges are models of the same family as the writers; one run per condition, so differences of 0.1–0.2 are within noise. What is robust across both rounds: the skill makes verbs and naturalness better than no skill and at least as good as `persian-writing`, and the checkers find far more errors (section 1). What is not yet shown: that model output with this skill beats `persian-writing` overall.

## 3. Feature comparison

| Feature | dehkhoda | [persian-writing](https://github.com/ali2000hos/persian-writing) |
|---|---|---|
| Writing rules: verbs, register, clichés | ✓ | ✓ |
| Domain rules | 12 domains | SEO copy, social, academic, content structures |
| Terminology glossaries with a policy per term | 934 terms + 329-term profile | — |
| Term-consistency checker, organisation profiles | ✓ | — |
| Style and orthography checker | ✓ | ✓ |
| Safe auto-fix | ✓ (23/23 on the held-out test) | ✓ (19/23) |
| Spell-check | ✓, hazm list (MIT), 194K words | ✓, 453K-word list (its source has no license) |
| Missing ezafe, repeated letters, ignore markers | ✓ | ✓ |
| Word / PowerPoint / PDF / HTML guidance | ✓ | ✓ |
| File checker | docx, pptx (both with fix), html, pdf | docx (with fix), pdf |
| Bundled fonts | Vazirmatn, Lalezar | Vazirmatn, Lalezar |
| Text-cleanup helpers for NLP (strip emoji, links, hashtags, Markdown) | — | ✓ |
| Sentence-rhythm report | long sentences only | ✓ |
| Deck and HTML-report generators with a component library | ✓ (29 components) | — |
| Checks that a report states a conclusion | ✓ | — |
| Published benchmarks, including losses | ✓ | — |
