#!/usr/bin/env python3
"""Benchmark automatic fixers on the labeled corpus in corpus.py.

For each pair (clean, broken):
  repaired  the fixer turns the broken sentence into exactly the clean one
  damaged   the fixer changes a clean sentence (any change counts)

Only mechanical error categories are counted for «repaired» (a fixer is not expected to
rewrite verbs or clichés), but «damaged» is measured on every clean sentence.

Fixers:
  dehkhoda          tools/fix.py (default options)
  ref-cleanup       persian-writing scripts/persian_cleanup.py --edit
  ref-falint        persian-writing scripts/fa_lint.py --fix
  (the two reference fixers run only with --reference PATH)

Usage:
  python3 benchmark/run_fix.py [--reference /path/to/persian-writing] [--split test|dev|all]
"""
import argparse
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import corpus  # noqa: E402
import fix as fixer  # noqa: E402

# Error categories a fixer can repair without rewriting the sentence.
MECHANICAL = {"zwnj-mi-space", "zwnj-mi-joined", "zwnj-ha", "zwnj-tar", "enclitic-he", "arabic-chars",
              "arabic-teh", "latin-digits", "latin-punct", "latin-quotes", "space-before-punct", "multi-bang"}


def is_mechanical(category):
    return category in MECHANICAL


def dehkhoda(text):
    return fixer.fix(text)


def run_file_tool(cmd_for, from_file=False):
    def run(text):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write(text + "\n")
            name = fh.name
        try:
            r = subprocess.run(cmd_for(name), capture_output=True, text=True)
            out = open(name, encoding="utf-8").read() if from_file else r.stdout
        finally:
            os.unlink(name)
        return out.rstrip("\n")
    return run


def evaluate(func, items):
    mech = [it for it in items if is_mechanical(it[0])]
    repaired = sum(1 for cat, clean, broken in mech if func(broken) == clean)
    damaged = [(cat, clean, func(clean)) for cat, clean, broken in items if func(clean) != clean]
    return repaired, len(mech), damaged


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference")
    ap.add_argument("--split", choices=("test", "dev", "all"), default="test")
    ap.add_argument("--show-damage", action="store_true")
    args = ap.parse_args(argv)

    items = [(i["category"], i["clean"], i["broken"]) for i in corpus.split()
             if args.split == "all" or i["split"] == args.split]
    fixers = [("dehkhoda", dehkhoda)]
    if args.reference:
        s = os.path.join(args.reference, "scripts")
        fixers.append(("ref-cleanup", run_file_tool(
            lambda n: [sys.executable, os.path.join(s, "persian_cleanup.py"), "--edit", "--in", n])))
        fixers.append(("ref-falint", run_file_tool(
            lambda n: [sys.executable, os.path.join(s, "fa_lint.py"), "--fix", n], from_file=True)))

    print("| fixer | broken sentences repaired exactly | clean sentences damaged |")
    print("|---|---|---|")
    for name, func in fixers:
        rep, total, damaged = evaluate(func, items)
        print("| %s | %d/%d (%d%%) | %d/%d |" % (name, rep, total, round(100 * rep / total), len(damaged), len(items)))
        if args.show_damage:
            for cat, clean, out in damaged:
                print("    [%s] %s\n        -> %s" % (cat, clean, out))


if __name__ == "__main__":
    main()
