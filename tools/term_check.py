#!/usr/bin/env python3
"""Report terminology inconsistency in a Persian text.

Finds every glossary term in the text and flags concepts that appear in more
than one form (e.g. «تابع» and «فانکشن» and "function" in one document), plus
concepts written only in a non-preferred form. An English form written in
parentheses right after a term — «تابع (function)» — counts as a gloss and is
not flagged.

Usage:
    python3 tools/term_check.py draft.md [--domain seo ...] [--json]
    cat draft.md | python3 tools/term_check.py -

Exit code: 0 = consistent, 1 = at least one inconsistent concept.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import canonical, is_latin, line_col, load_glossary, mask_code, normalize_chars, term_pattern  # noqa: E402


def _compile(entries):
    """All (pattern, entry_index, form) triples, longest form first."""
    items = []
    for i, e in enumerate(entries):
        forms = [e["fa"], e["en"]] + e["variants"]
        seen = set()
        for f in forms:
            key = f.lower()
            if f and key not in seen:
                seen.add(key)
                items.append((term_pattern(f), i, f))
    items.sort(key=lambda t: len(t[2]), reverse=True)
    return items


def _canonical(entry, form):
    """Group forms that are the same word written differently (case, space/ZWNJ, English plural)."""
    key = canonical(form)
    if entry is not None and is_latin(form):
        others = {canonical(f) for f in [entry["fa"], entry["en"]] + entry["variants"] if f}
        for suffix in ("es", "s"):
            if key.endswith(suffix) and key[: -len(suffix)] in others:
                return key[: -len(suffix)]
    return key


def scan(text, entries):
    """Return {entry_index: [(form, offset, is_gloss, matched_text), ...]}."""
    work = list(normalize_chars(mask_code(text)))
    found = {}
    for pat, idx, form in _compile(entries):
        current = "".join(work)
        for m in pat.finditer(current):
            start, end = m.span()
            before = current[:start].rstrip()
            is_gloss = is_latin(form) and before.endswith("(")
            found.setdefault(idx, []).append((form, start, is_gloss, text[start:end]))
            # Mask so shorter forms don't re-match. A masked English name stays «letters»
            # so a neighbouring English word is still seen as part of a longer name.
            fill = "x" if is_latin(form) else "\0"
            for k in range(start, end):
                work[k] = fill
    return found


def check(text, entries):
    issues = []
    for idx, hits in sorted(scan(text, entries).items()):
        e = entries[idx]
        preferred = e["fa"]
        counts = {}
        first = {}
        display = {}
        for form, off, gloss, seen in hits:
            if gloss:
                continue
            c = _canonical(e, form)
            counts[c] = counts.get(c, 0) + 1
            first.setdefault(c, off)
            display.setdefault(c, seen.strip())
        if not counts:
            continue
        pref_key = _canonical(e, preferred)
        used = [(display[c], counts[c], line_col(text, first[c]), c) for c in sorted(counts, key=first.get)]
        # First-use gloss: «MCP (Model Context Protocol)» or «Model Context Protocol یا MCP» once,
        # at the first use, is what the rules ask for; don't count that single expansion.
        if e["policy"] in ("keep", "both-first") and pref_key in counts and len(counts) == 2:
            other = next(k for k in counts if k != pref_key)
            is_expansion = is_latin(display[other]) and len(display[other]) > len(display[pref_key]) + 3
            if is_expansion and counts[other] == 1 and abs(first[other] - first[pref_key]) <= 60:
                del counts[other]
        if e["policy"] == "strict" and any(k != pref_key for k in counts):
            kind, severity = "forbidden", "warn"
            used = [u for u in used if u[3] != pref_key] or used
        elif len(counts) > 1:
            kind, severity = "inconsistent", "warn"
        elif pref_key not in counts and e["policy"] in ("translate", "keep"):
            kind, severity = "non-preferred", "info"
        else:
            continue
        issues.append({
            "severity": severity,
            "kind": kind,
            "domain": e["domain"],
            "en": e["en"],
            "preferred": preferred,
            "policy": e["policy"],
            "used": [{"form": f, "count": n, "line": lc[0], "col": lc[1]} for f, n, lc, _ in used],
            "note": e["note"],
        })
    return issues


def format_text(issues, path):
    if not issues:
        return "%s: اصطلاحات یکدست‌اند." % path
    out = []
    for it in issues:
        forms = "، ".join("«%s» ×%d (سطر %d)" % (u["form"], u["count"], u["line"]) for u in it["used"])
        if it["kind"] == "forbidden":
            msg = "شکل ممنوع در این پروفایل: %s ← فقط «%s»" % (forms, it["preferred"])
        elif it["kind"] == "inconsistent":
            msg = "یک مفهوم با چند شکل: %s ← یکی را نگه دار؛ پیشنهاد: «%s»" % (forms, it["preferred"])
        else:
            msg = "شکل غیرمرجح: %s ← پیشنهاد: «%s»" % (forms, it["preferred"])
        line = "[%s] %s (%s / %s, %s): %s" % (it["severity"], it["en"], it["domain"], it["policy"], path, msg)
        if it["note"]:
            line += "\n        نکته: " + it["note"]
        out.append(line)
    n_inc = sum(1 for i in issues if i["kind"] == "inconsistent")
    n_forb = sum(1 for i in issues if i["kind"] == "forbidden")
    out.append("— %d مفهوم ناپایدار، %d شکل ممنوع، %d شکل غیرمرجح" % (n_inc, n_forb, len(issues) - n_inc - n_forb))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", help="text/markdown file, or - for stdin")
    ap.add_argument("--domain", action="append", help="limit to a domain (repeatable)")
    ap.add_argument("--profile", help="house-style profile from profiles/ (overrides domain terms)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    issues = check(text, load_glossary(args.domain, args.profile))
    if args.json:
        print(json.dumps(issues, ensure_ascii=False, indent=2))
    else:
        print(format_text(issues, args.file))
    return 1 if any(i["kind"] in ("inconsistent", "forbidden") for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
