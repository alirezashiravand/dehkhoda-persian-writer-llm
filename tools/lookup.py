#!/usr/bin/env python3
"""Look up a term in the domain glossaries (English or Persian, substring match).

Usage:
    python3 tools/lookup.py "conversion rate"
    python3 tools/lookup.py نرخ --domain marketing
    python3 tools/lookup.py --list-domains
    python3 tools/lookup.py feature --json
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import list_domains, list_profiles, load_glossary, normalize_chars  # noqa: E402

POLICY_FA = {
    "translate": "فقط معادل فارسی",
    "keep": "شکل لاتین بماند",
    "both-first": "بار اول «فارسی (English)»، بعد فقط فارسی",
    "strict": "استاندارد سازمان: فقط همین شکل؛ بقیه ممنوع",
}


def _key(s):
    return re.sub(r"[\s‌\-]+", "", normalize_chars(s)).lower()


def search(query, entries):
    q = _key(query)
    exact, partial = [], []
    for e in entries:
        fields = [e["en"], e["fa"]] + e["variants"]
        keys = [_key(f) for f in fields]
        if q in keys:
            exact.append(e)
        elif any(q in k for k in keys):
            partial.append(e)
    return exact + partial


def format_entry(e):
    lines = ["%s  →  %s   [%s]" % (e["en"], e["fa"], e["domain"]),
             "    سیاست: %s (%s)" % (e["policy"], POLICY_FA.get(e["policy"], ""))]
    if e["variants"]:
        lines.append("    شکل‌های دیگر (یکدست کن به «%s»): %s" % (e["fa"], "، ".join(e["variants"])))
    if e["note"]:
        lines.append("    نکته: " + e["note"])
    if e["example"]:
        lines.append("    مثال: " + e["example"])
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("query", nargs="?")
    ap.add_argument("--domain", action="append")
    ap.add_argument("--profile", help="house-style profile from profiles/")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list-domains", action="store_true")
    args = ap.parse_args(argv)

    if args.list_domains:
        print("\n".join(list_domains()))
        if list_profiles():
            print("profiles: " + ", ".join(list_profiles()))
        return 0
    if not args.query:
        ap.error("query is required")

    results = search(args.query, load_glossary(args.domain, args.profile))
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    elif not results:
        print("«%s» در واژه‌نامه‌ها نیست. رایج‌ترین معادل متخصصان این حوزه را بگیر؛ "
              "اگر جا نیفتاده، بار اول «فارسی (English)» بنویس." % args.query)
    else:
        print("\n\n".join(format_entry(e) for e in results))
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
