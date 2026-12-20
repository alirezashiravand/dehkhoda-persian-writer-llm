#!/usr/bin/env python3
"""Benchmark Persian text checkers on the labeled corpus in corpus.py.

For each pair (clean, broken) a checker «detects» the error if it reports more issues on
the broken sentence than on the clean one. A «false alarm» is any issue on a clean
sentence. Results are reported per category and per split.

Checkers:
  dehkhoda   this repo: tools/style_check.py + tools/term_check.py (all levels)
  reference  github.com/ali2000hos/persian-writing scripts/fa_lint.py --check
             (pass its checkout with --reference PATH; skipped if not given)

Usage:
  python3 benchmark/run_tools.py [--reference /path/to/persian-writing] [--split test|dev|all] [--md out.md]
"""

import argparse
import collections
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import corpus  # noqa: E402
import style_check  # noqa: E402
import term_check  # noqa: E402
from _common import load_glossary  # noqa: E402

GLOSSARY = load_glossary()

GROUPS = [
    ("A. املا و چیدمان", ["zwnj-mi-space", "zwnj-mi-joined", "zwnj-ha", "zwnj-tar", "enclitic-he", "arabic-chars",
                         "arabic-teh", "latin-punct", "space-before-punct", "latin-quotes", "multi-bang", "fake-tanvin",
                         "em-dash", "bidi-start", "latin-digits"]),
    ("B. فعل، لحن، کلیشه", ["mibashad", "tavasot", "mored-gharar", "namudan", "gardidan", "surat-gereft", "bayesti",
                           "cliche", "raw-english-verb", "latin-plural"]),
    ("C. یکدستی در بند", ["term-mix", "spelling-mix"]),
    ("D. دشوار (نیازمند فهم)", ["hard-translationese", "hard-ellipsis", "hard-register"]),
]


def dehkhoda_count(text):
    # repetition/length need a whole text; ezafe is not labelled in the corpus (its «clean» sentences
    # predate the rule and leave ezafe unmarked, e.g. «نسخه پشتیبان»), so it is measured separately.
    issues = [i for i in style_check.check(text) if i["category"] not in ("repetition", "length", "ezafe")]
    return len(issues) + len(term_check.check(text, GLOSSARY))


def reference_counter(path):
    script = os.path.join(path, "scripts", "fa_lint.py")
    if not os.path.isfile(script):
        raise SystemExit("fa_lint.py not found under %s" % path)

    def count(text):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write(text + "\n")
            name = fh.name
        try:
            r = subprocess.run([sys.executable, script, "--check", name], capture_output=True, text=True)
            out = r.stdout + r.stderr  # fa_lint writes its report to stderr when not on a terminal
        finally:
            os.unlink(name)
        # Each issue kind prints «[kind] ×N»; the «fixable» line only says fixes exist.
        return sum(int(n) for kind, n in re.findall(r"\[([\w-]+)\] ×(\d+)", out) if kind != "fixable")
    return count


def evaluate(counter, items):
    per = collections.defaultdict(lambda: [0, 0, 0])  # detected, total, false alarms on clean
    for it in items:
        c, b = counter(it["clean"]), counter(it["broken"])
        row = per[it["category"]]
        row[0] += b > c
        row[1] += 1
        row[2] += c > 0
    return per


def table(results, names):
    lines = ["| گروه / دسته | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    totals = {n: [0, 0, 0] for n in names}
    for title, cats in GROUPS:
        g = {n: [0, 0, 0] for n in names}
        for cat in cats:
            if not any(cat in results[n] for n in names):
                continue
            cells = []
            for n in names:
                d, t, fa = results[n].get(cat, [0, 0, 0])
                cells.append("%d/%d" % (d, t))
                for k, v in enumerate((d, t, fa)):
                    g[n][k] += v
                    totals[n][k] += v
            lines.append("| %s | %s |" % (cat, " | ".join(cells)))
        lines.append("| **%s** | %s |" % (title, " | ".join("**%d/%d**" % (g[n][0], g[n][1]) for n in names)))
    lines.append("| **کل خطاهای پیداشده** | %s |" % " | ".join(
        "**%d/%d (%d٪)**" % (totals[n][0], totals[n][1], round(100 * totals[n][0] / max(totals[n][1], 1))) for n in names))
    lines.append("| **هشدار نادرست روی جمله درست** | %s |" % " | ".join(
        "%d/%d" % (totals[n][2], totals[n][1]) for n in names))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--reference", help="path to a checkout of ali2000hos/persian-writing")
    ap.add_argument("--split", default="test", choices=["dev", "test", "all"])
    ap.add_argument("--md", help="also write the table to this markdown file")
    ap.add_argument("--misses", action="store_true", help="list dehkhoda misses and false alarms")
    args = ap.parse_args(argv)

    items = [i for i in corpus.split() if args.split == "all" or i["split"] == args.split]
    counters = {"dehkhoda": dehkhoda_count}
    if args.reference:
        counters["persian-writing (fa_lint)"] = reference_counter(args.reference)
    results = {n: evaluate(c, items) for n, c in counters.items()}
    out = "split=%s, %d جفت جمله\n\n%s" % (args.split, len(items), table(results, list(counters)))
    print(out)
    if args.misses:
        print("\n--- dehkhoda misses / false alarms ---")
        for it in items:
            c, b = dehkhoda_count(it["clean"]), dehkhoda_count(it["broken"])
            if not b > c:
                print("MISS  %-20s %s" % (it["category"], it["broken"]))
            if c:
                print("FALSE %-20s %s" % (it["category"], it["clean"]))
    if args.md:
        open(args.md, "w", encoding="utf-8").write(out + "\n")


if __name__ == "__main__":
    main()
