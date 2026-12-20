#!/usr/bin/env python3
"""Find Persian words that are not in the word list and suggest the closest ones.

A word counts as known if it is in the bundled list (hazm, ~194,000 words), is that word
with common suffixes («کتاب‌هایشان»، «بزرگ‌ترین»), is a verb form built from a known stem
(«نمی‌نویسند»), is made of known parts joined by a half-space, or appears in any glossary
or profile of this skill (so «ایجنت» and «کش‌بک» are not flagged).

    python3 tools/spell_check.py draft.md
    python3 tools/spell_check.py draft.md --profile example-reporting --json
    python3 tools/spell_check.py draft.md --dict my-words.txt   # extra words, one per line

Severity: «warn» when a close, much more common word exists (likely typo); «info» when the
word is simply unknown (a name, a new loanword, or a typo with no close match).
"""
import argparse
import json
import re
import sys

from _common import ZWNJ, line_col, list_profiles, load_glossary, mask_code, normalize_chars
import _words


def glossary_words(profile=None):
    forms = set()
    for e in load_glossary(profile=profile):
        for f in [e["fa"]] + e["variants"]:
            forms.update(w for w in _words.WORD_RE.findall(normalize_chars(f)))
    return frozenset(forms)


def load_extra(path):
    if not path:
        return frozenset()
    with open(path, encoding="utf-8") as fh:
        return frozenset(line.split("\t")[0].strip() for line in fh if line.strip() and not line.startswith("#"))


def strip_marks(word):
    return re.sub("[ًٌٍَُِّْٰ]", "", word).replace("\u0654", "")


def check(text, profile=None, extra=frozenset()):
    extra = extra | glossary_words(profile)
    masked = normalize_chars(mask_code(text))
    issues = []
    seen = {}
    for m in _words.WORD_RE.finditer(masked):
        word = strip_marks(m.group(0)).strip(ZWNJ)
        if len(word) < 2 or word in seen and seen[word] is None:
            continue
        if word not in seen:
            seen[word] = None if _words.known(word, extra) else _words.suggest(word)
        sugg = seen[word]
        if sugg is None:
            continue
        line, col = line_col(text, m.start())
        # A likely typo: a one-letter change gives a common word. A split («پرتقاضا» -> «پر تقاضا»)
        # is only a hint, because joined compounds are often right.
        severity = "warn" if sugg and " " not in sugg[0] and _words.freq(sugg[0]) >= 5000 else "info"
        issues.append({"line": line, "col": col, "severity": severity, "category": "spelling",
                       "word": m.group(0), "suggestions": sugg})
    return issues


def format_text(issues, path):
    if not issues:
        return "%s: واژهٔ ناشناخته‌ای پیدا نشد." % path
    out = []
    for i in issues:
        hint = "، ".join("«%s»" % s for s in i["suggestions"]) or "پیشنهادی نیست؛ اگر نام یا اصطلاح است، به واژه‌نامه اضافه کن"
        out.append("%s:%d:%d [%s/spelling] «%s» ← %s" % (path, i["line"], i["col"], i["severity"], i["word"], hint))
    out.append("— %d واژهٔ ناشناخته (%d احتمالاً غلط تایپی)" % (len(issues), sum(i["severity"] == "warn" for i in issues)))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", help="text/markdown file, or - for stdin")
    ap.add_argument("--profile", choices=list_profiles() or None, help="also accept this profile's terms")
    ap.add_argument("--dict", help="extra known words, one per line")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    issues = check(text, args.profile, load_extra(args.dict))
    print(json.dumps(issues, ensure_ascii=False, indent=2) if args.json else format_text(issues, args.file))
    return 1 if any(i["severity"] == "warn" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
