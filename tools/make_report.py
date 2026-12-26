#!/usr/bin/env python3
"""Build a Persian HTML report (one self-contained file) from a JSON spec.

    python3 tools/make_report.py report.json -o report.html
    python3 tools/make_report.py report.json --check     # only validate the argument
    python3 tools/make_report.py report.json --strict    # fail if the report concludes nothing

The report shape is fixed so that it always argues something: a question as the title, an
executive summary (answer, main evidence, recommendation), sections whose titles are findings
and which each end with a «پس» sentence, a conclusion, what is still unknown, and next steps
with an owner and a date. Spec format: modes/html-report.md and examples/report.json.
"""
import argparse
import json
import sys

import _render as R


def build(spec):
    sm = spec.get("summary") or {}
    intro = spec.get("introduction") or {}
    sections = spec.get("sections", [])
    no = lambda n, dot="": '<span class="no">%s%s</span>' % (R.fa(n), dot)
    meta = "".join("<dt>%s</dt><dd>%s</dd>" % (label, R.t(spec[key])) for key, label in
                   (("team", "تیم"), ("author", "نویسنده"), ("date", "تاریخ"), ("meta", "دامنه")) if spec.get(key))
    out = ['<header class="rcover">%s<h1>%s</h1>%s%s</header>' % (
        '<p class="kick">%s</p>' % R.t(spec["kicker"]) if spec.get("kicker") else "",
        R.t(spec.get("title", "")), '<p class="rsub">%s</p>' % R.t(spec["subtitle"]) if spec.get("subtitle") else "",
        '<dl class="rmeta">%s</dl>' % meta if meta else "")]
    rows = "".join('<dt>%s</dt><dd%s>%s</dd>' % (k, ' class="big"' if f == "answer" else "", R.t(sm[f]))
                   for f, k in (("answer", "پاسخ"), ("evidence", "دلیل اصلی"), ("recommendation", "توصیه"), ("unknown", "آنچه نمی‌دانیم")) if sm.get(f))
    if rows:
        out.append('<div class="ink"><div class="lbl">خلاصهٔ مدیریتی</div><dl class="sum">%s</dl></div>' % rows)
    toc = ['<li><span class="no"></span><a href="#intro">مقدمه</a></li>'] if intro else []
    toc += ['<li>%s<a href="#s%d">%s</a></li>' % (no(i, "."), i, R.t(s.get("title", ""))) for i, s in enumerate(sections, 1)]
    paras = R.summary_paragraphs(spec)
    for anchor, label, present in (("closing", "جمع‌بندی", paras), ("limits", "محدودیت‌ها", spec.get("caveats")), ("next", "قدم‌های بعدی", spec.get("next_steps"))):
        if present:
            toc.append('<li><span class="no"></span><a href="#%s">%s</a></li>' % (anchor, label))
    out.append('<nav class="toc"><div class="lbl">فهرست مطالب</div><ol>%s</ol></nav>' % "".join(toc))
    if intro:
        src = intro.get("sources") or []
        src = [src] if isinstance(src, str) else src
        out.append('<section id="intro"><h2>مقدمه</h2><p>%s</p>%s<p>%s</p></section>' % (
            R.t(intro.get("about", "")),
            "<p>منابع داده:</p>" + R.bullets({"items": src}) if src else "", R.t(intro.get("scope", ""))))
    for i, s in enumerate(sections, 1):
        so = '<p class="so"><b>پس:</b> %s</p>' % R.t(s["takeaway"]) if s.get("takeaway") else ""
        out.append('<section id="s%d"><h2>%s%s</h2>%s%s</section>' % (i, no(i), R.t(s.get("title", "")), R.render_blocks(s.get("blocks")), so))
    if paras:
        out.append('<section id="closing"><h2>جمع‌بندی</h2>%s</section>' % "".join("<p>%s</p>" % R.t(p) for p in paras))
    if spec.get("caveats"):
        out.append('<section id="limits"><h2>محدودیت‌ها</h2>%s</section>' % "".join(R.callout({"kind": "caution", "text": c}) for c in spec["caveats"]))
    if spec.get("next_steps"):
        rows = [[n.get("action"), n.get("owner"), n.get("due")] for n in spec["next_steps"]]
        table = R.table({"columns": ["اقدام", "مسئول", "تا تاریخ"], "rows": rows}).replace('class="tbl"', 'class="tbl tight"', 1)
        out.append('<section id="next"><h2>قدم‌های بعدی</h2>%s</section>' % table)
    return '<main class="report">%s</main>' % "".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("-o", "--out")
    ap.add_argument("--theme")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--no-embed-fonts", action="store_true")
    args = ap.parse_args(argv)
    with open(args.spec, encoding="utf-8") as fh:
        spec = R.prepare_report(json.load(fh))
    warnings = R.validate_report(spec)
    for w in warnings:
        print("هشدار: " + w, file=sys.stderr)
    if args.check or (args.strict and warnings):
        print("%d هشدار" % len(warnings))
        return 1 if warnings else 0
    out = args.out or args.spec.rsplit(".", 1)[0] + ".html"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(R.page(spec.get("title", "گزارش"), build(spec), "is-report", args.theme or spec.get("theme"), not args.no_embed_fonts))
    print("%s: %d بخش، %d هشدار" % (out, len(spec.get("sections", [])), len(warnings)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
