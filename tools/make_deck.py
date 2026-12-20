#!/usr/bin/env python3
"""Build a Persian slide deck (one self-contained HTML file) from a JSON spec.

    python3 tools/make_deck.py deck.json -o deck.html
    python3 tools/make_deck.py deck.json --check          # only validate the argument
    python3 tools/make_deck.py deck.json --strict         # fail if a slide has no message
    python3 tools/make_deck.py --components               # list components
    python3 tools/make_deck.py deck.json --theme my-team  # render-themes/<name>/theme.json or private/themes/

Open the file in a browser: «ارائه» starts presentation mode (arrow keys, Esc), and
Print → Save as PDF gives one slide per page. Spec format: modes/deck.md and examples/deck.json.
"""
import argparse
import json
import sys

import _render as R

SCRIPT = """<script>
(function(){var d=document,b=d.body,fs=[].slice.call(d.querySelectorAll('.frame')),cur=0;
function fit(){fs.forEach(function(f){f.firstElementChild.style.setProperty('--z',(f.clientWidth/1280).toFixed(5))})}
new ResizeObserver(fit).observe(d.querySelector('.deck'));fit();
function show(i){cur=Math.max(0,Math.min(fs.length-1,i));fs.forEach(function(f,k){f.classList.toggle('cur',k===cur)});d.getElementById('pc').textContent=fs[cur].dataset.n+' / '+fs[fs.length-1].dataset.n;fit()}
function present(on){b.classList.toggle('present',on);if(on){show(cur);if(d.documentElement.requestFullscreen)d.documentElement.requestFullscreen().catch(function(){})}else if(d.fullscreenElement)d.exitFullscreen();fit()}
d.getElementById('pb').onclick=function(){present(true)};
d.addEventListener('fullscreenchange',function(){if(!d.fullscreenElement)present(false)});
d.addEventListener('keydown',function(e){if(!b.classList.contains('present'))return;
if(['ArrowLeft','ArrowDown','PageDown',' '].indexOf(e.key)>-1){e.preventDefault();show(cur+1)}
else if(['ArrowRight','ArrowUp','PageUp'].indexOf(e.key)>-1){e.preventDefault();show(cur-1)}
else if(e.key==='Escape')present(false)});
d.addEventListener('click',function(e){if(b.classList.contains('present')&&!e.target.closest('a,button'))show(cur+1)});
})();
</script>"""


def path_html(steps, current):
    if not steps or not current:
        return ""
    parts = []
    for i, name in enumerate(steps, 1):
        cls = "c" if i == current else "d" if i < current else ""
        if i > 1:
            parts.append('<u class="%s"></u>' % ("d" if i <= current else ""))
        parts.append('<i class="%s" title="%s">%s</i>' % (cls, R.t(name), R.fa(i)))
    return '<div class="path"><span>%s</span><div>%s</div></div>' % (R.t(steps[current - 1]), "".join(parts))


def build(spec):
    footer = R.t(spec.get("footer") or spec.get("title", ""))
    steps = spec.get("path", [])
    frames = []
    if spec.get("cover", True):
        meta = "".join("<span><small>%s</small>%s</span>" % (k, R.t(spec[f])) for f, k in (("author", "ارائه‌دهنده"), ("date", "تاریخ")) if spec.get(f))
        cpath = '<nav class="cpath">%s</nav>' % "".join("<div><i>%s</i>%s</div>" % (R.fa(i), R.t(s)) for i, s in enumerate(steps, 1)) if steps else ""
        frames.append('<div class="slide cover"><div>%s<h1>%s</h1>%s<div class="meta">%s</div></div>%s</div>' % (
            '<span class="eb">%s</span>' % R.t(spec["kicker"]) if spec.get("kicker") else "", R.t(spec.get("title", "")),
            '<p class="st">%s</p>' % R.t(spec["subtitle"]) if spec.get("subtitle") else "", meta, cpath))
    for s in spec.get("slides", []):
        head = '<div>%s<h2>%s</h2>%s</div>%s' % (
            '<div class="kick">%s</div>' % R.t(s["kicker"]) if s.get("kicker") else "", R.t(s.get("title", "")),
            '<p class="q">%s</p>' % R.t(s["question"]) if s.get("question") else "", path_html(steps, s.get("step")))
        take = '<div class="take"><small>پیام</small>%s</div>' % R.t(s["takeaway"]) if s.get("takeaway") else ""
        frames.append('<div class="slide"><header class="sh">%s</header><div class="sb">%s%s</div><footer class="sf"><span>%s</span><span class="pn">{n}</span></footer></div>'
                      % (head, R.render_blocks(s.get("blocks")), take, footer))
    body = "".join('<section class="frame" data-n="%s">%s</section>' % (R.fa(i), f.replace("{n}", R.fa(i))) for i, f in enumerate(frames, 1))
    return ('<style>@page{size:1280px 720px;margin:0}</style><button type="button" class="pbtn" id="pb">ارائه</button>'
            '<main class="deck">%s</main><div class="pnav"><span id="pc"></span></div>' % body)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--theme")
    ap.add_argument("--check", action="store_true", help="validate only")
    ap.add_argument("--strict", action="store_true", help="exit 1 on any warning")
    ap.add_argument("--no-embed-fonts", action="store_true", help="link the font from a CDN instead of embedding it")
    ap.add_argument("--components", action="store_true")
    args = ap.parse_args(argv)
    if args.components:
        print("\n".join(sorted(R.COMPONENTS)))
        return 0
    if not args.spec:
        ap.error("spec is required")
    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    warnings = R.validate_deck(spec)
    for w in warnings:
        print("هشدار: " + w, file=sys.stderr)
    if args.check or (args.strict and warnings):
        print("%d هشدار" % len(warnings))
        return 1 if warnings else 0
    out = args.out or args.spec.rsplit(".", 1)[0] + ".html"
    html = R.page(spec.get("title", "دک"), build(spec), "is-deck", args.theme or spec.get("theme"), not args.no_embed_fonts, SCRIPT)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("%s: %d اسلاید، %d هشدار" % (out, len(spec.get("slides", [])) + (1 if spec.get("cover", True) else 0), len(warnings)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
