#!/usr/bin/env python3
"""Build a house-style profile glossary from an organisation's DICTIONARY.md.

A profile is an organisation's own term standard. When a tool runs with
--profile NAME, the profile's terms override the general domain glossaries,
and forms the dictionary forbids are reported as warnings even when used
consistently.

Reads  profiles/NAME/DICTIONARY.md  (or private/profiles/NAME/, which is not published)  (markdown tables: Vocabulary sections with
       "| English | Persian | Notes |", "## Allowed English", "## Do not use")
Writes profiles/NAME/glossary.csv

Usage:
    python3 tools/build_profile.py example-reporting
"""

import csv
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import canonical, profile_dir  # noqa: E402

QUOTED = re.compile(r"«([^»]+)»")


def clean_en(s):
    s = s.replace("`", "").replace("⚠", "").strip()
    return re.sub(r"\s*\([^)]*\)", "", s).strip() or s


def clean_fa(s):
    return s.replace("⚠", "").replace("\\|", "|").strip()


def usable_form(f):
    """Skip contextual entries like «درصد (in tables)» and non-word symbols like «%»."""
    if "(" in f or ")" in f:
        return False
    return bool(re.search(r"[A-Za-z؀-ۿ]", f))


def forbidden_from_notes(notes):
    out = []
    for part in notes.split(";"):
        part = part.strip()
        if part.startswith("not:"):
            out += QUOTED.findall(part)
    return out


def rows(md):
    """Yield (section, cells) for every table body row."""
    section = ""
    for line in md.splitlines():
        if line.startswith("## ") or line.startswith("### "):
            section = line.lstrip("# ").strip()
            continue
        if not line.startswith("|") or set(line) <= set("|-: "):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if cells and cells[0] in ("English", "Term", "Forbidden"):
            continue
        yield section, cells


def build(md):
    entries = {}   # canonical fa -> entry
    order = []
    do_not_use = []

    def add(en, fa, forbidden, note, code_like):
        key = canonical(fa)
        if key not in entries:
            entries[key] = {"en": en, "fa": fa, "variants": [], "note": note, "code": code_like}
            order.append(key)
        e = entries[key]
        for f in forbidden:
            if usable_form(f) and f not in e["variants"]:
                e["variants"].append(f)
        if note and not e["note"]:
            e["note"] = note

    for section, c in rows(md):
        if section == "Do not use" and len(c) >= 2:
            for bad in QUOTED.findall(c[0]) or [c[0]]:
                do_not_use.append((bad.strip(), clean_fa(c[1]).split(" or ")[0].strip()))
        elif section == "Allowed English" and len(c) >= 2:
            add(clean_en(c[0]), clean_fa(c[1]), [], (c[2] if len(c) > 2 else "").strip(), c[0].startswith("`"))
        elif section == "Glossary definitions":
            continue
        elif len(c) >= 2 and c[1]:
            notes = c[2] if len(c) > 2 else ""
            add(clean_en(c[0]), clean_fa(c[1]), forbidden_from_notes(notes), notes, c[0].startswith("`"))

    for bad, use in do_not_use:
        key = canonical(use)
        if key in entries and usable_form(bad) and bad not in entries[key]["variants"]:
            entries[key]["variants"].append(bad)

    # A form may belong to one entry only (first wins).
    seen = {}
    out = []
    for key in order:
        e = entries[key]
        forms = [e["fa"], e["en"]] + e["variants"]
        if any(canonical(f) in seen for f in forms if f):
            e["variants"] = [v for v in e["variants"] if canonical(v) not in seen]
            if canonical(e["en"]) in seen:
                e["en"] = ""
        for f in [e["fa"], e["en"]] + e["variants"]:
            if f:
                seen.setdefault(canonical(f), key)
        # Enum/code rows (backticked) may legitimately appear in English as chips: not strict.
        policy = "translate" if e["code"] else "strict"
        if e["fa"] == e["en"] or re.fullmatch(r"[A-Za-z0-9 /→\-]+", e["fa"]):
            policy = "keep"
        out.append((e["en"] or e["fa"], e["fa"], "|".join(e["variants"]), policy,
                    e["note"].replace(",", "،"), ""))
    return out


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 1:
        raise SystemExit(__doc__)
    folder = profile_dir(argv[0])
    md = open(os.path.join(folder, "DICTIONARY.md"), encoding="utf-8").read()
    data = build(md)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["en", "fa", "variants", "policy", "note", "example"])
    w.writerows(data)
    open(os.path.join(folder, "glossary.csv"), "w", encoding="utf-8", newline="").write(buf.getvalue())
    strict = sum(1 for r in data if r[3] == "strict")
    print("%s: %d terms (%d strict, %d forbidden forms)" % (
        argv[0], len(data), strict, sum(len([v for v in r[2].split("|") if v]) for r in data)))


if __name__ == "__main__":
    main()
