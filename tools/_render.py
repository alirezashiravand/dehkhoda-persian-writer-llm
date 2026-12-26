"""Component library behind make_deck.py and make_report.py.

Turns a JSON spec into one self-contained right-to-left HTML file: Persian typography
(Vazirmatn, embedded), Persian digits, data-driven SVG charts, status shown with a word and a
texture (never colour alone), print CSS, and for decks a presentation mode.

Every text field goes through tools/fix.py, so half-spaces, Arabic letters, punctuation and
digits are corrected on the way in. validate_* functions check that the document argues
something: sentence titles, a takeaway under data, a conclusion and a recommendation.
"""
import base64
import html
import json
import os
import re

from _common import ROOT
import fix as _fix

FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
FA_RE = re.compile("[\u0600-\u06ff]")
SERIES = ["var(--s1)", "var(--s2)", "var(--s3)"]
STATUS_WORD = {"good": "در مسیر", "watch": "نزدیک هدف", "bad": "دور از هدف", "none": "سنجیده نشده"}
DATA_BLOCKS = {"trend", "bars", "paired_bars", "rank_bars", "stacked", "table", "comparison", "metric_list",
               "funnel", "progress"}

# --- text helpers -------------------------------------------------------------------------


def fa(value):
    return str(value).translate(str.maketrans("0123456789", FA_DIGITS))


def fnum(x, digits=None):
    """Number -> Persian digits with «٬» thousands and «٫» decimal. Strings pass through t()."""
    if x is None or x == "":
        return "—"
    if isinstance(x, str):
        return t(x)
    if digits is None:
        digits = 0 if float(x).is_integer() else (2 if abs(x) < 10 else 1)
    s = "{:,.{d}f}".format(x, d=digits)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return fa(s.replace(",", "٬").replace(".", "٫").replace("-", "−"))


def t(s):
    """Escape, fix Persian orthography, and render **bold** and `code`."""
    if s is None:
        return ""
    s = str(s)
    if FA_RE.search(s):
        s = _fix.fix(s)
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s.replace("\n", "<br>")


def status_of(value, target, higher_is_better=True):
    if value is None or target in (None, 0) or isinstance(value, str) or isinstance(target, str):
        return "none"
    ratio = value / target if higher_is_better else target / value if value else 0
    return "good" if ratio >= 1 else "watch" if ratio >= 0.85 else "bad"


def chip(text, status="none", dot=True):
    return '<span class="chip st-%s%s">%s</span>' % (status, " dot" if dot else "", t(text))


def cell(v):
    if isinstance(v, dict):
        if "chip" in v:
            return chip(v["chip"], v.get("status", "none"))
        if "id" in v:
            return '<span class="idt k-%s">%s</span>' % (v.get("kind", "decision"), t(v["id"]))
        return t(v.get("text", ""))
    return fnum(v) if isinstance(v, (int, float)) else t(v)


# --- charts (SVG, drawn left-to-right) -----------------------------------------------------

def _scale(values, lo=None, hi=None):
    vals = [v for v in values if isinstance(v, (int, float))]
    lo = min(vals) if lo is None else lo
    hi = max(vals) if hi is None else hi
    if lo > 0 and lo < hi * 0.6:
        lo = 0
    if hi == lo:
        hi = lo + 1
    pad = (hi - lo) * 0.08
    return lo - (pad if lo != 0 else 0), hi + pad


def sparkline(values, status="none", w=84, h=24):
    vals = [v for v in values or [] if isinstance(v, (int, float))]
    if len(vals) < 2:
        return '<svg class="spark" viewBox="0 0 %d %d"><path d="M2 %d H%d" class="sp-empty"/></svg>' % (w, h, h / 2, w - 2)
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    pts = ["%.1f %.1f" % (2 + i * (w - 4) / (len(vals) - 1), h - 3 - (v - lo) / span * (h - 6)) for i, v in enumerate(vals)]
    return '<svg class="spark" viewBox="0 0 %d %d" aria-hidden="true"><path d="M%s" class="sp-line%s"/></svg>' % (
        w, h, " L".join(pts), " bad" if status == "bad" else "")


def trend(b):
    labels, series = b.get("labels", []), b.get("series", [])
    if not series or not any(s.get("values") for s in series):
        return empty({"title": "داده هنوز وارد نشده", "text": b.get("empty_note", "")})
    W, H, L, R, T, B = 680, 250, 46, 96 if len(series) > 1 else 22, 18, 30
    prev, prev_name = b.get("previous"), b.get("previous_name", "دورهٔ قبل")
    allv = [v for s in series for v in s["values"] if v is not None] + [v for v in prev or [] if v is not None]
    target = b.get("target")
    lo, hi = _scale(allv + ([target] if target is not None else []))
    n = max(len(s["values"]) for s in series)
    x = lambda i: L + i * (W - L - R) / max(n - 1, 1)
    y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, H, html.escape(b.get("label", "نمودار روند")))]
    for k in range(4):
        v = lo + (hi - lo) * k / 3
        out.append('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%s</text>'
                   % (L, W - R, y(v), y(v), L - 8, y(v) + 4, fnum(v, 0 if hi - lo > 6 else 1)))
    mk = b.get("marker")
    if mk:
        mx = x(mk["index"])
        out.append('<rect class="after" x="%.1f" y="%d" width="%.1f" height="%d"/>' % (mx, T, W - R - mx, H - T - B))
        out.append('<line class="marker" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="mk" x="%.1f" y="%d" text-anchor="end">%s</text>'
                   % (mx, mx, T, H - B, mx - 6, H - B - 8, t(mk.get("label", ""))))
    if target is not None:
        out.append('<line class="target" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="lb" x="%d" y="%.1f">هدف %s</text>'
                   % (L, W - R, y(target), y(target), L + 4, y(target) - 6, fnum(target)))
    if prev:
        out.append('<path class="line prev" d="M%s"><title>%s</title></path>' % (
            " L".join("%.1f %.1f" % (x(i), y(v)) for i, v in enumerate(prev) if v is not None), t(prev_name)))
    for si, s in enumerate(series[:3]):
        pts = [(x(i), y(v)) for i, v in enumerate(s["values"]) if v is not None]
        col = SERIES[si]
        out.append('<path class="line" style="stroke:%s" d="M%s"/>' % (col, " L".join("%.1f %.1f" % p for p in pts)))
        for i, v in enumerate(s["values"]):
            if v is not None:
                lab = labels[i] if i < len(labels) else ""
                out.append('<circle class="hit" cx="%.1f" cy="%.1f" r="9"><title>%s: %s</title></circle>' % (x(i), y(v), t(lab), fnum(v)))
        ex, ey = pts[-1]
        out.append('<circle cx="%.1f" cy="%.1f" r="4.5" style="fill:%s" class="end"/>' % (ex, ey, col))
        end_label = fnum(s["values"][-1]) if len(series) == 1 else t(s.get("name", ""))
        out.append('<text class="lb" x="%.1f" y="%.1f">%s</text>' % (ex + 9, ey + 4, end_label) if len(series) > 1
                   else '<text class="lb" x="%.1f" y="%.1f" text-anchor="end">%s</text>' % (ex - 2, ey - 10, end_label))
    step = max(1, (n + 5) // 6)
    for i in range(0, n, step):
        if i < len(labels):
            out.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (x(i), H - 8, t(labels[i])))
    out.append("</svg>")
    leg = [(SERIES[i], s.get("name")) for i, s in enumerate(series[:3])] if (len(series) > 1 or prev) else []
    return "".join(out) + _legend(leg, target is not None, [("lg-prev", prev_name)] if prev else [])


def _legend(items, target=False, extra=()):
    parts = ['<span><i style="background:%s"></i>%s</span>' % (c, t(n)) for c, n in items if n]
    if target:
        parts.append('<span><i class="lg-target"></i>هدف</span>')
    parts += ['<span><i class="%s"></i>%s</span>' % e for e in extra]
    return '<div class="legend">%s</div>' % "".join(parts) if parts else ""


def bars(b):
    labels, values = b.get("labels", []), b.get("values", [])
    if not values:
        return empty({"title": "داده هنوز وارد نشده"})
    targets = b.get("targets") or ([b["target"]] * len(values) if b.get("target") is not None else [])
    W, H, L, T, B = 680, 230, 46, 14, 30
    lo, hi = _scale([0] + [v for v in values if v is not None] + list(targets))
    y = lambda v: T + (hi - v) / (hi - 0) * (H - T - B)
    slot = (W - L - 10) / len(values)
    bw = min(24, slot * 0.5)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, H, html.escape(b.get("label", "نمودار ستونی")))]
    for k in range(1, 4):
        v = hi * k / 3.3
        out.append('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%s</text>'
                   % (L, W - 10, y(v), y(v), L - 8, y(v) + 4, fnum(v, 0 if hi > 6 else 1)))
    out.append('<line class="base" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - 10, y(0), y(0)))
    for i, v in enumerate(values):
        cx = L + slot * (i + 0.5)
        tg = targets[i] if i < len(targets) else None
        if v is None:
            out.append('<rect class="bar-empty" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4"/>' % (cx - bw / 2, y(hi * 0.5), bw, y(0) - y(hi * 0.5)))
        else:
            below = tg is not None and v < tg
            out.append('<path class="%s" d="%s"><title>%s: %s</title></path>'
                       % ("bar bad" if below else "bar", _round_top(cx - bw / 2, y(v), bw, y(0) - y(v)), t(labels[i] if i < len(labels) else ""), fnum(v)))
            out.append('<text class="lb" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cx, y(v) - 6, fnum(v)))
        if tg is not None:
            out.append('<line class="target" x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f"/>' % (cx - bw / 2 - 7, cx + bw / 2 + 7, y(tg), y(tg)))
        if i < len(labels):
            out.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (cx, H - 8, t(labels[i])))
    out.append("</svg>")
    extra = [("lg-bad", "زیر هدف")] if targets else []
    return "".join(out) + _legend([], bool(targets), extra)


def _round_top(x, y, w, h, r=4):
    r = min(r, w / 2, max(h, 0))
    return "M%.1f %.1f v%.1f a%s %s 0 0 1 %s -%s h%.1f a%s %s 0 0 1 %s %s v%.1f z" % (
        x, y + h, -(h - r), r, r, r, r, w - 2 * r, r, r, r, r, h - r)


def paired_bars(b):
    items = b.get("items", [])
    if not items:
        return empty({"title": "داده هنوز وارد نشده"})
    W, H, L, T, B = 680, 230, 46, 14, 30
    allv = [0] + [v for it in items for v in (it.get("before"), it.get("after"), it.get("target")) if isinstance(v, (int, float))]
    hi = _scale(allv)[1]
    y = lambda v: T + (hi - v) / hi * (H - T - B)
    slot = (W - L - 10) / len(items)
    bw = min(24, slot * 0.22)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="قبل و بعد">' % (W, H)]
    out.append('<line class="base" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - 10, y(0), y(0)))
    for i, it in enumerate(items):
        cx = L + slot * (i + 0.5)
        for key, cls, dx in (("before", "bar prev", -bw - 1), ("after", "bar", 1)):
            v = it.get(key)
            if isinstance(v, (int, float)):
                below = key == "after" and isinstance(it.get("target"), (int, float)) and v < it["target"] and it.get("higher_is_better", True)
                out.append('<path class="%s" d="%s"><title>%s: %s</title></path><text class="lb" x="%.1f" y="%.1f" text-anchor="middle">%s</text>'
                           % (cls + (" bad" if below else ""), _round_top(cx + dx, y(v), bw, y(0) - y(v)),
                              "قبل" if key == "before" else "بعد", fnum(v), cx + dx + bw / 2, y(v) - 6, fnum(v)))
        if isinstance(it.get("target"), (int, float)):
            out.append('<line class="target" x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f"/>' % (cx - bw - 8, cx + bw + 8, y(it["target"]), y(it["target"])))
        out.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (cx, H - 8, t(it.get("label", ""))))
    out.append("</svg>")
    return "".join(out) + _legend([("var(--prev)", "قبل"), ("var(--s1)", "بعد")], any("target" in it for it in items))


def rank_bars(b):
    items = b.get("items", [])
    hi = max([it["value"] for it in items if isinstance(it.get("value"), (int, float))] or [1])
    rows = []
    for it in items:
        v = it.get("value")
        if isinstance(v, (int, float)):
            rows.append('<div class="rk"><span>%s</span><span class="rk-t"><i style="width:%.1f%%"></i></span><b>%s%s</b></div>'
                        % (t(it["label"]), v / hi * 100, fnum(v), " " + t(b["unit"]) if b.get("unit") else ""))
        else:
            rows.append('<div class="rk"><span>%s</span><span class="rk-t none"></span><small>سنجیده نشده</small></div>' % t(it["label"]))
    return '<div class="rank">%s</div>' % "".join(rows)


def stacked(b):
    parts = b.get("parts", [])[:4]
    total = b.get("total") or sum(p["value"] for p in parts)
    cols = SERIES + ["var(--ink-4)"]
    segs, leg = [], []
    for i, p in enumerate(parts):
        pct = p["value"] / total * 100
        segs.append('<i style="width:%.2f%%;background:%s" title="%s: %s"></i>' % (pct, cols[i], html.escape(str(p["label"])), fnum(pct, 0) + "٪"))
        leg.append((cols[i], "%s %s٪" % (p["label"], fnum(pct, 0))))
    rest = total - sum(p["value"] for p in parts)
    if rest > 0:
        segs.append('<i class="rest" style="width:%.2f%%"></i>' % (rest / total * 100))
    return '<div class="stack">%s</div>%s' % ("".join(segs), _legend(leg, False, [("lg-rest", "باقی‌مانده")] if rest > 0 else []))


def _meter(value, target, maximum=None, status=None):
    if not isinstance(value, (int, float)):
        return '<div class="meter"></div>'
    maximum = maximum or max(value, target or 0) * 1.15 or 1
    mark = '<em style="left:%.1f%%"></em>' % (target / maximum * 100) if isinstance(target, (int, float)) else ""
    return '<div class="meter"><i class="st-%s" style="width:%.1f%%"></i>%s</div>' % (status or status_of(value, target), min(value / maximum * 100, 100), mark)


def progress(b):
    rows = []
    for it in b.get("items", []):
        st = it.get("status") or status_of(it.get("value"), it.get("target"), it.get("higher_is_better", True))
        rows.append('<div class="pg-row"><div class="pg-h"><span>%s</span><span>%s <small>از %s</small> %s</span></div>%s</div>'
                    % (t(it["label"]), fnum(it.get("value")), fnum(it.get("target")), chip(STATUS_WORD[st], st), _meter(it.get("value"), it.get("target"), it.get("max"), st)))
    return '<div class="pg">%s</div>' % "".join(rows)


def ring(b):
    pct = b.get("value")
    c = 2 * 3.14159 * 48
    arc = '<circle cx="60" cy="60" r="48" class="ring-v" stroke-dasharray="%.1f %.1f" transform="rotate(-90 60 60)"/>' % (
        c * min(pct, 100) / 100, c) if isinstance(pct, (int, float)) else ""
    return ('<div class="ring"><svg viewBox="0 0 120 120" role="img" aria-label="درصد تحقق"><circle cx="60" cy="60" r="48" class="ring-bg"/>%s'
            '<text x="60" y="66" text-anchor="middle" class="ring-t">%s</text></svg><span>%s</span></div>'
            % (arc, fnum(pct, 0) + "٪" if isinstance(pct, (int, float)) else "—", t(b.get("label", ""))))


def funnel(b):
    items = b.get("items", [])
    top = items[0]["value"] if items else 1
    rows = []
    for i, it in enumerate(items):
        if i:
            prev = items[i - 1]["value"]
            rows.append('<div class="fn-rate">نرخ تبدیل %s٪</div>' % fnum(it["value"] / prev * 100 if prev else 0, 1))
        rows.append('<div class="fn"><b>%s</b><span class="fn-b"><i style="width:%.1f%%"></i></span><span>%s</span></div>'
                    % (t(it["label"]), it["value"] / top * 100, fnum(it["value"])))
    return '<div class="funnel">%s</div>' % "".join(rows)


# --- cards, tables, narrative ----------------------------------------------------------------

def metric_cards(b):
    cards = []
    for it in b.get("items", []):
        st = it.get("status") or status_of(it.get("value"), it.get("target"), it.get("higher_is_better", True))
        chg = ""
        if isinstance(it.get("previous"), (int, float)) and it["previous"] and isinstance(it.get("value"), (int, float)):
            d = (it["value"] - it["previous"]) / abs(it["previous"]) * 100
            chg = "%s٪ %s از دورهٔ قبل" % (fnum(abs(d), 0 if abs(d) >= 10 else 1), "بیشتر" if d >= 0 else "کمتر")
        sub = " | ".join(x for x in ["هدف " + fnum(it["target"]) if it.get("target") is not None else "", chg, t(it.get("period", ""))] if x)
        cards.append('<div class="mc st-%s"><span class="mc-k">%s</span><span class="mc-v"><b>%s</b>%s</span><span class="mc-s">%s</span>'
                     '<div class="mc-f">%s%s</div></div>' % (st, t(it["label"]), fnum(it.get("value")), " " + t(it["unit"]) if it.get("unit") else "",
                                                               sub, chip(it.get("status_text") or STATUS_WORD[st], st), sparkline(it.get("trend"), st)))
    return '<div class="mcs" style="--n:%d">%s</div>' % (min(len(cards), 4) or 1, "".join(cards))


def metric_list(b):
    rows = ['<div class="ml-r ml-h"><span>شاخص</span><span>مقدار</span><span>تغییر</span><span>روند</span></div>']
    for it in b.get("items", []):
        st = it.get("status", "none")
        rows.append('<div class="ml-r"><span>%s</span><b>%s</b>%s%s</div>' % (t(it["label"]), fnum(it.get("value")),
                    chip(it.get("change", STATUS_WORD[st]), st, False), sparkline(it.get("trend"), st, 80, 22)))
    return '<div class="ml">%s</div>' % "".join(rows)


def delta(b):
    return ('<div class="delta"><div><span>قبل</span><b class="prev">%s</b></div><svg viewBox="0 0 42 22" aria-hidden="true"><path d="M40 11H4M11 4 4 11l7 7"/></svg>'
            '<div><span>بعد</span><b>%s</b></div>%s</div><p class="cap">%s</p>'
            % (fnum(b.get("before")), fnum(b.get("after")),
               '<div><span>هدف</span><b class="tg">%s</b></div>' % fnum(b["target"]) if b.get("target") is not None else "",
               " | ".join(x for x in [t(b.get("label", "")), t(b.get("period", ""))] if x)))


def table(b):
    cols, align = b.get("columns", []), b.get("align", [])
    al = lambda i: ' class="c"' if i < len(align) and align[i] == "c" else ""
    head = "".join("<th%s>%s</th>" % (al(i), t(c)) for i, c in enumerate(cols))
    body = "".join("<tr>%s</tr>" % "".join(("<th>%s</th>" if i == 0 else "<td%s>%%s</td>" % al(i)) % cell(v) for i, v in enumerate(r))
                   for r in b.get("rows", []))
    return '<table class="tbl"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (head, body)


def comparison(b):
    rows = []
    for it in b.get("rows", []):
        st = it.get("status") or status_of(it.get("after"), it.get("target"), it.get("higher_is_better", True))
        rows.append("<tr><th>%s</th><td class='c'>%s</td><td class='c'>%s</td><td class='c'>%s</td><td>%s</td><td>%s</td></tr>"
                    % (t(it["label"]), fnum(it.get("before")), fnum(it.get("after")), fnum(it.get("target")),
                       _meter(it.get("after"), it.get("target"), None, st), chip(STATUS_WORD[st], st)))
    return ('<table class="tbl"><thead><tr><th>شاخص</th><th class="c">قبل</th><th class="c">بعد</th><th class="c">هدف</th>'
            '<th>تا هدف</th><th>وضعیت</th></tr></thead><tbody>%s</tbody></table>' % "".join(rows))


def text(b):
    return "".join("<p>%s</p>" % t(p) for p in re.split(r"\n\s*\n", b.get("text", "").strip()) if p)


def bullets(b):
    intro = "<p>%s</p>" % t(b["intro"]) if b.get("intro") else ""
    outro = "<p>%s</p>" % t(b["summary"]) if b.get("summary") else ""
    return '%s<ul class="nl">%s</ul>%s' % (intro, "".join("<li>%s</li>" % t(i) for i in b.get("items", [])), outro)


def insight(b):
    pts = '<ul class="nl">%s</ul>' % "".join("<li>%s</li>" % t(p) for p in b["points"]) if b.get("points") else ""
    return '<div class="ink"><div class="lbl">%s</div><p class="big">%s</p>%s</div>' % (t(b.get("label", "جمع‌بندی")), t(b.get("text", "")), pts)


def card(b):
    inner = t(b["text"]) if "text" in b else bullets(b)
    return '<div class="card"><div class="lbl">%s</div>%s</div>' % (t(b.get("label", "")), inner)


def callout(b):
    kind = b.get("kind", "note")
    return '<p class="callout c-%s"><b>%s</b> %s</p>' % (kind, "احتیاط:" if kind == "caution" else "نکته:", t(b.get("text", "")))


def quote(b):
    return '<blockquote class="quote"><p>%s</p><footer>%s</footer></blockquote>' % (t(b.get("text", "")), t(b.get("by", "")))


def empty(b):
    return '<div class="empty"><b>%s</b><span>%s</span></div>' % (t(b.get("title", "هنوز داده‌ای نیست")), t(b.get("text", "")))


def steps(b):
    return '<div class="wf">%s</div>' % "".join(
        '<div class="wf-s k-%s"><i>%s</i><b>%s</b><span>%s</span></div>' % (s.get("kind", "step"), fa(i + 1), t(s.get("title", "")), t(s.get("text", "")))
        for i, s in enumerate(b.get("items", [])))


def stepper(b):
    word = {"done": ("انجام شد", "good"), "current": ("در جریان", "watch"), "next": ("بعدی", "none")}
    return '<ol class="stp">%s</ol>' % "".join(
        '<li class="s-%s"><span class="nd"></span><b>%s</b>%s</li>' % (s.get("state", "next"), t(s["title"]), chip(*word[s.get("state", "next")], dot=False))
        for s in b.get("items", []))


def trace(b):
    arrow = '<svg class="arr" viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>'
    return '<div class="trace">%s</div>' % arrow.join('<span class="idt k-%s">%s</span>' % (i.get("kind", "decision"), t(i["label"])) for i in b.get("items", []))


def learnings(b):
    rows = ['<span></span><span class="hd">چالش</span><span class="hd">آموخته</span><span class="hd">شاهد</span>']
    for i, r in enumerate(b.get("rows", [])):
        rows.append('<span class="idt k-learning">آموختهٔ %s</span><div class="card">%s</div><div class="card">%s</div><div class="card">%s</div>'
                    % (fa(i + 1), t(r.get("challenge")), t(r.get("lesson")), t(r.get("evidence"))))
    return '<div class="lrn">%s</div>' % "".join(rows)


def decisions(b):
    cols = (("keep", "ادامه می‌دهیم", "good"), ("change", "تغییر می‌دهیم", "watch"), ("stop", "متوقف می‌کنیم", "bad"))
    out, n = [], 0
    for key, title, st in cols:
        cards = []
        for d in b.get(key, []):
            n += 1
            meta = "".join("<span>%s <b>%s</b></span>" % (k, t(d[f])) for f, k in (("basis", "بر پایهٔ"), ("owner", "مسئول")) if d.get(f))
            cards.append('<div class="dc"><span class="idt k-decision">%s</span><p>%s</p><div class="dc-m">%s</div></div>'
                         % (t(d.get("id", "تصمیم %d" % n)), t(d.get("text")), meta))
        out.append('<div class="dcol"><h3>%s</h3>%s</div>' % (chip(title, st), "".join(cards) or '<p class="cap">موردی نیست.</p>'))
    return '<div class="dec">%s</div>' % "".join(out)


def asks(b):
    cards = []
    for i, a in enumerate(b.get("items", [])):
        rows = "".join("<dt>%s</dt><dd>%s</dd>" % (k, t(a[f])) for f, k in (("for", "برای"), ("due", "تا تاریخ"), ("risk", "اگر انجام نشود")) if a.get(f))
        cards.append('<div class="card ask"><div class="ask-h"><span class="idt k-ask">%s</span>%s</div><p>%s</p><dl>%s</dl></div>'
                     % (t(a.get("id", "درخواست %d" % (i + 1))), chip(a.get("kind", "تصمیم"), "none", False), t(a.get("text")), rows))
    return '<div class="asks" style="--n:%d">%s</div>' % (min(len(cards), 3) or 1, "".join(cards))


def roadmap(b):
    periods, items = b.get("periods", []), b.get("items", [])
    n = len(periods)
    out = ['<span></span>'] + ['<span class="rm-h">%s</span>' % t(p) for p in periods]
    for row, it in enumerate(items):
        r = row + 2
        out.append('<span class="rm-a" style="grid-row:%d">%s<small>%s</small></span>' % (r, t(it["label"]), t(it.get("owner", ""))))
        out.append('<span class="rm-bar%s" style="grid-row:%d;grid-column:%d/%d"></span>' % (" tentative" if it.get("tentative") else "", r, it["start"] + 1, it["end"] + 2))
        if it.get("milestone"):
            out.append('<span class="rm-ms" style="grid-row:%d;grid-column:%d" title="نقطهٔ عطف"></span>' % (r, it["milestone"] + 1))
    extra = [("lg-tent", "مشروط"), ("lg-ms", "نقطهٔ عطف")]
    return '<div class="rm" style="--n:%d">%s</div>%s' % (n, "".join(out), _legend([("var(--s1)", "برنامه‌ریزی‌شده")], False, extra))


def image(b):
    if b.get("src"):
        src = b["src"]
        if os.path.isfile(src):
            ext = os.path.splitext(src)[1].lstrip(".").lower().replace("jpg", "jpeg")
            with open(src, "rb") as fh:
                src = "data:image/%s;base64,%s" % (ext, base64.b64encode(fh.read()).decode())
        fig = '<img src="%s" alt="%s">' % (html.escape(src), html.escape(b.get("caption", "")))
    else:
        fig = '<div class="ev-empty"><b>[محل تصویر]</b><span>%s</span></div>' % t(b.get("placeholder", "تصویر یا اسکرین‌شات؛ اطلاعات حساس را بپوشانید."))
    return '<figure class="ev">%s<figcaption>%s</figcaption></figure>' % (fig, t(b.get("caption", "")))


def reading(b):
    """«یافته / پیام» under a chart or table."""
    rows = [(k, b.get(f)) for f, k in (("finding", "یافته"), ("message", "پیام")) if b.get(f)]
    return '<div class="reading">%s</div>' % "".join("<p><b>%s:</b> %s</p>" % (k, t(v)) for k, v in rows)


COMPONENTS = {f.__name__: f for f in (
    text, bullets, insight, card, callout, quote, empty, metric_cards, metric_list, delta, progress, ring, trend, bars,
    paired_bars, rank_bars, stacked, funnel, table, comparison, steps, stepper, trace, learnings, decisions, asks,
    roadmap, image, reading)}

# --- analysis and comparison components (design system v2) ------------------------------------

def grouped_bars(b):
    """Compare a measure across categories for up to three series (a parameter: channel, device, period)."""
    labels, series = b.get("labels", []), b.get("series", [])[:3]
    if not series:
        return empty({"title": "داده هنوز وارد نشده"})
    W, H, L, T, B = 680, 230, 46, 14, 30
    target = b.get("target")
    hi = _scale([0] + [v for s in series for v in s["values"] if v is not None] + ([target] if target is not None else []))[1]
    y = lambda v: T + (hi - v) / hi * (H - T - B)
    slot = (W - L - 10) / max(len(labels), 1)
    bw = min(24, slot * 0.7 / len(series))
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (W, H, html.escape(b.get("label", "مقایسهٔ گروهی")))]
    for k in range(1, 4):
        v = hi * k / 3.3
        out.append('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/><text class="ax" x="%d" y="%.1f" text-anchor="end">%s</text>'
                   % (L, W - 10, y(v), y(v), L - 8, y(v) + 4, fnum(v, 0 if hi > 6 else 1)))
    out.append('<line class="base" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - 10, y(0), y(0)))
    for i, lab in enumerate(labels):
        cx = L + slot * (i + 0.5)
        x0 = cx - (bw + 2) * len(series) / 2
        for si, s in enumerate(series):
            v = s["values"][i] if i < len(s["values"]) else None
            if v is None:
                continue
            bx = x0 + si * (bw + 2)
            out.append('<path class="bar" style="fill:%s" d="%s"><title>%s، %s: %s</title></path>'
                       % (SERIES[si], _round_top(bx, y(v), bw, y(0) - y(v)), t(lab), t(s.get("name", "")), fnum(v)))
            if len(labels) * len(series) <= 12:
                out.append('<text class="lb" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (bx + bw / 2, y(v) - 5, fnum(v)))
        out.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (cx, H - 8, t(lab)))
    if target is not None:
        out.append('<line class="target" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - 10, y(target), y(target)))
    out.append("</svg>")
    return "".join(out) + _legend([(SERIES[i], s.get("name")) for i, s in enumerate(series)], target is not None)


def waterfall(b):
    """How a start value becomes an end value: each step adds or removes."""
    steps = b.get("steps", [])
    start = b.get("start", {"label": "شروع", "value": 0})
    cols = [(start["label"], 0, start["value"], "total")]
    run = start["value"]
    for s in steps:
        cols.append((s["label"], run, run + s["value"], "up" if s["value"] >= 0 else "down"))
        run += s["value"]
    cols.append((b.get("end_label", "پایان"), 0, run, "total"))
    W, H, L, T, B = 680, 240, 46, 18, 30
    hi = _scale([0] + [max(a, c) for _, a, c, _ in cols])[1]
    y = lambda v: T + (hi - v) / hi * (H - T - B)
    slot = (W - L - 10) / len(cols)
    bw = min(40, slot * 0.55)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="نمودار آبشاری">' % (W, H),
           '<line class="base" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - 10, y(0), y(0))]
    for i, (lab, a, c, kind) in enumerate(cols):
        cx = L + slot * (i + 0.5)
        top, bot = y(max(a, c)), y(min(a, c))
        out.append('<rect class="wf-%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3"><title>%s: %s</title></rect>'
                   % (kind, cx - bw / 2, top, bw, max(bot - top, 2), t(lab), fnum(c - a if kind != "total" else c)))
        val = fnum(c) if kind == "total" else ("+" if c >= a else "−") + fnum(abs(c - a))
        out.append('<text class="lb" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (cx, top - 6, val))
        if i < len(cols) - 1:
            out.append('<line class="wf-link" x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f"/>' % (cx + bw / 2, cx + slot - bw / 2, y(c), y(c)))
        out.append('<text class="ax" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (cx, H - 8, t(lab)))
    out.append("</svg>")
    return "".join(out) + _legend([("var(--s1)", "افزایش"), ("var(--s2)", "کاهش"), ("var(--ink-3)", "جمع")])


def slope(b):
    """Two points per item: who moved up and who moved down between two periods."""
    items = b.get("items", [])[:6]
    if not items:
        return empty({"title": "داده هنوز وارد نشده"})
    W, H, T, B, XL, XR = 680, 240, 30, 16, 230, 450
    lo, hi = _scale([v for it in items for v in (it["before"], it["after"])])
    y = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-label="نمودار شیب">' % (W, H),
           '<text class="ax" x="%d" y="14" text-anchor="middle">%s</text><text class="ax" x="%d" y="14" text-anchor="middle">%s</text>'
           % (XL, t(b.get("before_label", "قبل")), XR, t(b.get("after_label", "بعد"))),
           '<line class="grid" x1="%d" x2="%d" y1="%d" y2="%d"/><line class="grid" x1="%d" x2="%d" y1="%d" y2="%d"/>' % (XL, XL, T - 6, H - B + 6, XR, XR, T - 6, H - B + 6)]
    for it in items:
        down = it["after"] < it["before"]
        cls = "sl-down" if down else "sl-up"
        out.append('<line class="%s" x1="%d" x2="%d" y1="%.1f" y2="%.1f"><title>%s: %s ← %s</title></line>'
                   % (cls, XL, XR, y(it["before"]), y(it["after"]), t(it["label"]), fnum(it["before"]), fnum(it["after"])))
        out.append('<circle class="%s-d" cx="%d" cy="%.1f" r="4"/><circle class="%s-d" cx="%d" cy="%.1f" r="4"/>' % (cls, XL, y(it["before"]), cls, XR, y(it["after"])))
        out.append('<text class="lb" x="%d" y="%.1f" text-anchor="end">%s  %s</text>' % (XL - 10, y(it["before"]) + 4, t(it["label"]), fnum(it["before"])))
        out.append('<text class="lb" x="%d" y="%.1f">%s</text>' % (XR + 10, y(it["after"]) + 4, fnum(it["after"])))
    out.append("</svg>")
    return "".join(out) + _legend([("var(--s1)", "بالا رفته"), ("var(--s2)", "پایین آمده")])


HEAT = ["#cce3fd", "#9dc8f7", "#519ced", "#2370cd", "#0e3d7e"]


def heatmap(b):
    """Magnitude over two dimensions (day by hour, channel by month) on one sequential ramp."""
    rows, cols, values = b.get("rows", []), b.get("cols", []), b.get("values", [])
    flat = [v for r in values for v in r if v is not None]
    lo, hi = (min(flat), max(flat)) if flat else (0, 1)
    out = ["<span></span>"] + ['<span class="hm-h">%s</span>' % t(c) for c in cols]
    for r, row in zip(rows, values):
        out.append('<span class="hm-r">%s</span>' % t(r))
        for v in row:
            if v is None:
                out.append('<span class="hm-c none">—</span>')
                continue
            k = min(4, int((v - lo) / ((hi - lo) or 1) * 5))
            out.append('<span class="hm-c" style="background:%s;color:%s" title="%s">%s</span>' % (HEAT[k], "#fff" if k >= 2 else "var(--ink)", fnum(v), fnum(v)))
    ramp = "".join('<i style="background:%s"></i>' % c for c in HEAT)
    return ('<div class="hm" style="--n:%d">%s</div><div class="legend hm-l"><span>%s</span><span class="hm-ramp">%s</span><span>%s</span></div>'
            % (len(cols), "".join(out), "کم (%s)" % fnum(lo), ramp, "زیاد (%s)" % fnum(hi)))


def _wrap(label, width=16):
    words, lines, cur = str(label).split(), [], ""
    for w in words:
        if cur and len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return (lines + [cur])[:3]


def flowchart(b):
    """Process with decisions. Each node sits on a grid: row (top to bottom) and col (right to left)."""
    nodes, edges = b.get("nodes", []), b.get("edges", [])
    if not nodes:
        return empty({"title": "فلوچارت خالی است"})
    CW, CH, GX, GY, P = 150, 58, 56, 40, 14
    ncol = max(n.get("col", 0) for n in nodes) + 1
    nrow = max(n.get("row", 0) for n in nodes) + 1
    W, H = ncol * CW + (ncol - 1) * GX + 2 * P, nrow * CH + (nrow - 1) * GY + 2 * P
    pos = {n["id"]: (W - P - n.get("col", 0) * (CW + GX) - CW / 2, P + n.get("row", 0) * (CH + GY) + CH / 2) for n in nodes}
    out = ['<svg class="chart flow" viewBox="0 0 %d %d" style="max-width:%dpx" role="img" aria-label="%s">' % (W, H, W, html.escape(b.get("label", "فلوچارت"))),
           '<defs><marker id="fa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" class="fl-head"/></marker></defs>']
    for e in edges:
        (x1, y1), (x2, y2) = pos[e["from"]], pos[e["to"]]
        if abs(y1 - y2) < 1:
            s = -1 if x2 < x1 else 1
            d = "M%.1f %.1f H%.1f" % (x1 + s * CW / 2, y1, x2 - s * CW / 2)
            lx, ly = (x1 + x2) / 2, y1 - 7
        elif abs(x1 - x2) < 1:
            s = 1 if y2 > y1 else -1
            d = "M%.1f %.1f V%.1f" % (x1, y1 + s * CH / 2, y2 - s * CH / 2)
            lx, ly = x1 + 8, (y1 + y2) / 2 + 4
        else:
            s = 1 if y2 > y1 else -1
            sx = -1 if x2 < x1 else 1
            d = "M%.1f %.1f H%.1f V%.1f" % (x1 + sx * CW / 2, y1, x2, y2 - s * CH / 2)
            lx, ly = (x1 + sx * CW / 2 + x2) / 2, y1 - 7
        out.append('<path class="fl-e" d="%s" marker-end="url(#fa)"/>' % d)
        if e.get("label"):
            anchor = "start" if abs(x1 - x2) < 1 else "middle"
            out.append('<text class="fl-l" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (lx, ly, anchor, t(e["label"])))
    for n in nodes:
        cx, cy = pos[n["id"]]
        kind = n.get("kind", "step")
        if kind == "decision":
            shape = '<path class="fl-n k-decision" d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f z"/>' % (cx, cy - CH / 2 - 6, cx + CW / 2, cy, cx, cy + CH / 2 + 6, cx - CW / 2, cy)
        else:
            shape = '<rect class="fl-n k-%s" x="%.1f" y="%.1f" width="%d" height="%d" rx="%d"/>' % (kind, cx - CW / 2, cy - CH / 2, CW, CH, CH // 2 if kind in ("start", "end") else 8)
        lines = _wrap(n["label"], 13 if kind == "decision" else 18)
        txt = "".join('<text class="fl-t k-%s" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (kind, cx, cy + 4 + (i - (len(lines) - 1) / 2) * 16, t(l)) for i, l in enumerate(lines))
        out.append(shape + txt)
    out.append("</svg>")
    return "".join(out)


def checklist(b):
    word = {"done": "انجام شد", "todo": "مانده", "blocked": "متوقف"}
    items = b.get("items", [])
    done = sum(1 for i in items if i.get("state") == "done")
    rows = "".join('<li class="ck-%s"><i></i><span>%s</span><small>%s</small><em>%s</em></li>'
                   % (i.get("state", "todo"), t(i["text"]), " | ".join(x for x in [t(i.get("owner", "")), t(i.get("due", ""))] if x), word[i.get("state", "todo")])
                   for i in items)
    return '<div class="ck-h"><b>%s از %s انجام شده</b>%s</div><ul class="ck">%s</ul>' % (fa(done), fa(len(items)), _meter(done, None, len(items) or 1, "good"), rows)


def timeline(b):
    return '<ol class="tml">%s</ol>' % "".join(
        '<li class="k-%s"><time>%s</time><i></i><b>%s</b><span>%s</span></li>' % (e.get("kind", "event"), t(e.get("date", "")), t(e.get("title", "")), t(e.get("text", "")))
        for e in b.get("events", []))


def gantt(b):
    """Schedule with progress and a «today» line. start/end are 1-based period numbers; time runs right to left."""
    periods, items = b.get("periods", []), b.get("items", [])
    n = max(len(periods), 1)
    W, LAB, RH, HEAD = 680, 200, 34, 26
    H = HEAD + RH * len(items) + 22
    pw = (W - LAB) / n
    xr = lambda p: W - LAB - p * pw           # right edge of period p (0-based)
    out = ['<svg class="chart gantt" viewBox="0 0 %d %d" style="max-height:none" role="img" aria-label="نمودار گانت">' % (W, H)]
    for i, p in enumerate(periods):
        out.append('<rect class="g-h" x="%.1f" y="0" width="%.1f" height="%d" rx="5"/><text class="ax" x="%.1f" y="17" text-anchor="middle">%s</text>'
                   % (xr(i + 1) + 2, pw - 4, HEAD - 4, xr(i) - pw / 2, t(p)))
        out.append('<line class="grid" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (xr(i + 1), xr(i + 1), HEAD, H))
    for r, it in enumerate(items):
        cy = HEAD + RH * r + RH / 2
        out.append('<text class="lb" x="%d" y="%.1f" text-anchor="end">%s</text>' % (W, cy + (0 if it.get("owner") else 4), t(it["label"])))
        if it.get("owner"):
            out.append('<text class="ax" x="%d" y="%.1f" text-anchor="end">%s</text>' % (W, cy + 14, t(it["owner"])))
        x2, x1 = xr(it["start"] - 1) - 3, xr(it["end"]) + 3
        st = it.get("status", "none")
        out.append('<rect class="g-bar%s" x="%.1f" y="%.1f" width="%.1f" height="16" rx="4"><title>%s</title></rect>'
                   % (" tentative" if it.get("tentative") else "", x1, cy - 8, x2 - x1, t(it["label"])))
        pr = it.get("progress")
        if isinstance(pr, (int, float)) and pr > 0:
            w = (x2 - x1) * min(pr, 1)
            out.append('<rect class="g-done st-%s" x="%.1f" y="%.1f" width="%.1f" height="16" rx="4"/>' % (st, x2 - w, cy - 8, w))
            if pr < 1:
                out.append('<text class="ax" x="%.1f" y="%.1f" text-anchor="end">%s٪</text>' % (x1 - 5, cy + 4, fnum(pr * 100, 0)))
        if it.get("milestone"):
            mx = xr(it["milestone"])
            out.append('<path class="g-ms" d="M%.1f %.1f l7 7 -7 7 -7 -7z"><title>نقطهٔ عطف</title></path>' % (mx, cy - 7))
    if b.get("today") is not None:
        tx = xr(b["today"])
        out.append('<line class="g-today" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/><text class="mk" x="%.1f" y="%d" text-anchor="middle">امروز</text>' % (tx, tx, HEAD - 2, H - 14, tx, H - 2))
    out.append("</svg>")
    return "".join(out) + _legend([("var(--prev)", "برنامه"), ("var(--s1)", "انجام‌شده")], False, [("lg-tent", "مشروط"), ("lg-ms", "نقطهٔ عطف")])


def options(b):
    """Compare alternatives on the same criteria; one may be marked recommended."""
    opts, criteria = b.get("options", []), b.get("criteria", [])
    head = "<th>معیار</th>" + "".join('<th class="c%s">%s%s</th>' % (" rec" if o.get("recommended") else "", t(o["name"]),
                                      " " + chip("پیشنهاد ما", "good", False) if o.get("recommended") else "") for o in opts)
    body = ""
    for i, c in enumerate(criteria):
        body += "<tr><th>%s</th>%s</tr>" % (t(c), "".join('<td class="c%s">%s</td>' % (" rec" if o.get("recommended") else "", cell(o["cells"][i]) if i < len(o.get("cells", [])) else "—") for o in opts))
    return '<table class="tbl opt"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (head, body)


def pros_cons(b):
    col = lambda title, items, cls: '<div class="pc %s"><div class="lbl">%s</div><ul class="nl">%s</ul></div>' % (cls, title, "".join("<li>%s</li>" % t(i) for i in items))
    return '<div class="pcs">%s%s</div>' % (col(t(b.get("pros_label", "مزایا")), b.get("pros", []), "pro"), col(t(b.get("cons_label", "معایب")), b.get("cons", []), "con"))


def tokens(b):
    """Design-system specimen: colour roles and the type scale."""
    groups = (("متن و سطح", [("--ink", "متن اصلی"), ("--ink-3", "متن فرعی"), ("--rule", "خط"), ("--fill", "زمینه"), ("--dark", "کادر پیام")]),
              ("سری نمودار", [("--s1", "سری ۱"), ("--s2", "سری ۲"), ("--s3", "سری ۳"), ("--prev", "قبل / مبنا"), ("--accent", "تأکید")]),
              ("وضعیت", [("--good", "در مسیر"), ("--watch", "نزدیک هدف"), ("--bad", "دور از هدف"), ("--ink-4", "سنجیده نشده")]))
    sw = "".join('<div class="tk-g"><div class="lbl">%s</div>%s</div>' % (g, "".join('<span class="tk-s"><i style="background:var(%s)"></i>%s<code>%s</code></span>' % (v, n, v) for v, n in items)) for g, items in groups)
    scale = (("۵۲ / ۹۰۰", "جلد", 34), ("۳۰ / ۹۰۰", "تیتر اسلاید", 26), ("۲۱ / ۹۰۰", "تیتر بخش", 21), ("۱۵٫۵ / ۴۰۰", "متن", 15.5), ("۱۲٫۵ / ۷۰۰", "برچسب", 12.5))
    ty = "".join('<div class="tk-t"><small>%s | %s</small><span style="font-size:%spx;font-weight:%s">فروش ۸٪ از هدف عقب ماند</span></div>' % (a, n, px, a.split(" / ")[1].translate(str.maketrans(FA_DIGITS, "0123456789"))) for a, n, px in scale)
    return '<div class="tk"><div class="tk-c">%s</div><div class="tk-y"><div class="lbl">مقیاس تایپ (اندازه / وزن)</div>%s</div></div>' % (sw, ty)


COMPONENTS.update({f.__name__: f for f in (grouped_bars, waterfall, slope, heatmap, flowchart, checklist, timeline, gantt, options, pros_cons, tokens)})
DATA_BLOCKS.update({"grouped_bars", "waterfall", "slope", "heatmap", "gantt", "options"})


def render_block(b):
    if "columns" in b and "type" not in b:
        ratio = b.get("ratio") or [1] * len(b["columns"])
        return '<div class="cols" style="grid-template-columns:%s">%s</div>' % (
            " ".join("minmax(0,%sfr)" % r for r in ratio), "".join('<div class="col">%s</div>' % render_blocks(c) for c in b["columns"]))
    fn = COMPONENTS.get(b.get("type"))
    if not fn:
        raise SystemExit("کامپوننت ناشناخته: %r. موجود: %s" % (b.get("type"), "، ".join(sorted(COMPONENTS))))
    inner = fn(b)
    if b.get("title") and b["type"] not in ("empty",):
        inner = '<div class="blk-t">%s</div>%s' % (t(b["title"]), inner)
    if b.get("_no"):
        inner += '<p class="capn"><b>%s %s:</b> %s</p>' % (b["_kind"], fa(b["_no"]), t(b.get("caption", "")))
    if (b.get("finding") or b.get("message")) and b["type"] != "reading":
        inner += reading(b)
    return '<div class="blk b-%s">%s</div>' % (b["type"], inner)


def render_blocks(blocks):
    return "".join(render_block(b) for b in blocks or [])


def walk(blocks):
    for b in blocks or []:
        if "columns" in b and "type" not in b:
            for c in b["columns"]:
                yield from walk(c)
        else:
            yield b


# --- validation: does the document argue something? ---------------------------------------------

TOPIC_ONLY = re.compile(r"^(تحلیل|بررسی|گزارش|مرور|وضعیت|نتایج|عملکرد|مقدمه|جمع‌بندی|خلاصه|نگاهی به)(\s|$)")
VERB_END = re.compile(r"(است|نیست|شد|شده|بود|دارد|ندارد|کرد|کردیم|می‌کنیم|می‌شود|می‌دهد|می‌دهیم|رسید|ماند|رفت|آمد|داریم|نداریم|کنیم|کنید|شود|باشد|هستند|می‌خواهیم|یافت|گرفت|[؟?])\W*$")


def _ends_with_verb(title):
    if VERB_END.search(title):
        return True
    last = re.sub(r"[^\w\u200c]+$", "", title).split()[-1] if title.split() else ""
    try:
        import _words
        return _words.is_verb(last)
    except Exception:
        return False


def is_claim(title):
    """A title that states something: at least four words and a verb (or a question) closing one of its clauses."""
    title = (title or "").strip()
    clauses = [c for c in re.split(r"[،؛:]", title) if c.strip()]
    return len(title.split()) >= 4 and any(_ends_with_verb(c) for c in clauses)


def validate_deck(spec):
    w = []
    slides = spec.get("slides", [])
    if not slides:
        w.append("دک اسلایدی ندارد.")
    for i, s in enumerate(slides, 1):
        where = "اسلاید %d" % i
        if not is_claim(s.get("title")):
            w.append("%s: تیتر «%s» برچسب است، نه پیام. یک جملهٔ کامل بنویس که یافته را بگوید." % (where, s.get("title", "")))
        data = [b for b in walk(s.get("blocks")) if b.get("type") in DATA_BLOCKS]
        if data and not s.get("takeaway") and not any(b.get("finding") or b.get("type") in ("reading", "insight") for b in walk(s.get("blocks"))):
            w.append("%s: نمودار یا جدول دارد ولی «پیام» ندارد. takeaway یا finding/message اضافه کن." % where)
    kinds = {b.get("type") for s in slides for b in walk(s.get("blocks"))}
    if len(slides) >= 4 and not (kinds & {"decisions", "asks"}) and not spec.get("closing"):
        w.append("دک تصمیم یا درخواستی ندارد: خواننده در پایان باید بداند چه کاری لازم است (decisions، asks یا closing).")
    return w


TABLE_BLOCKS = {"table", "comparison", "options", "metric_list"}
REF = re.compile(r"\{ref:([\w-]+)\}")
HEADING_MAX = 70      # characters; a heading longer than this wraps to a second line at 20 px
ABSTRACT = re.compile(r"^(مقدمه|نتیجه‌گیری|جمع‌بندی|بحث|تحلیل|بررسی|یافته‌ها|نتایج|روش|روش کار|کلیات|پیشینه|خلاصه)$")


def is_figure(b):
    """Blocks that get a number and a caption: charts, tables, images, and anything given a caption."""
    return b.get("type") in DATA_BLOCKS or b.get("type") == "image" or bool(b.get("caption"))


def prepare_report(spec):
    """Number sections, figures and tables, and turn {ref:id} into «بخش ۳» / «شکل ۲» / «جدول ۱» everywhere."""
    counts, ids = {"شکل": 0, "جدول": 0}, {}
    for n, s in enumerate(spec.get("sections", []), 1):
        s["_no"] = n
        if s.get("id"):
            ids[s["id"]] = "بخش %s" % fa(n)
        for b in walk(s.get("blocks")):
            if is_figure(b):
                kind = "جدول" if b["type"] in TABLE_BLOCKS else "شکل"
                counts[kind] += 1
                b["_kind"], b["_no"] = kind, counts[kind]
                if b.get("id"):
                    ids[b["id"]] = "%s %s" % (kind, fa(counts[kind]))

    def fill(x):
        if isinstance(x, str):
            return REF.sub(lambda m: ids.get(m.group(1), "[ارجاع نامعلوم: %s]" % m.group(1)), x)
        if isinstance(x, list):
            return [fill(i) for i in x]
        if isinstance(x, dict):
            return {k: (v if k in ("id", "src", "type") else fill(v)) for k, v in x.items()}
        return x

    used = set(REF.findall(json.dumps(spec, ensure_ascii=False)))
    out = fill(spec)
    out["_used_refs"] = used
    return out


def summary_paragraphs(spec):
    sm = spec.get("closing_summary") or spec.get("conclusion") or []
    return [sm] if isinstance(sm, str) else list(sm)


def validate_report(spec):
    """The seven structure rules of an interpretive report, plus the argument checks."""
    w = []
    # الف: cover
    for key, name in (("title", "عنوان"), ("subtitle", "زیرعنوان"), ("team", "تیم"), ("author", "نویسنده"), ("date", "تاریخ")):
        if not spec.get(key):
            w.append("صفحهٔ اول «%s» ندارد (%s)." % (name, key))
    # ب: introduction
    intro = spec.get("introduction") or {}
    for key, name in (("about", "این گزارش چه می‌گوید"), ("sources", "منابع داده"), ("scope", "چه چیزی تشریح یا تفسیر می‌شود")):
        if not intro.get(key):
            w.append("مقدمه «%s» را نمی‌گوید (introduction.%s)." % (name, key))
    sm = spec.get("summary") or {}
    for key, name in (("answer", "پاسخ"), ("evidence", "دلیل اصلی"), ("recommendation", "توصیه")):
        if not sm.get(key):
            w.append("خلاصهٔ مدیریتی «%s» ندارد (summary.%s)." % (name, key))
    used = spec["_used_refs"] if "_used_refs" in spec else set(REF.findall(json.dumps(spec, ensure_ascii=False)))
    for i, s in enumerate(spec.get("sections", []), 1):
        title = (s.get("title") or "").strip()
        # د: concrete headings
        if ABSTRACT.match(title) or not is_claim(title):
            w.append("بخش %d: تیتر «%s» انتزاعی است. تیتر باید یافتهٔ همان بخش را بگوید." % (i, title))
        if len(title) > HEADING_MAX:
            w.append("بخش %d: تیتر بلند است (%d نویسه؛ بیشینه %d). تیتر باید در یک سطر جا شود؛ جزئیات را به متن ببر." % (i, len(title), HEADING_MAX))
        if not s.get("takeaway"):
            w.append("بخش %d: جملهٔ «پس» ندارد (takeaway): این بخش برای تصمیم چه معنایی دارد؟" % i)
        for b in walk(s.get("blocks")):
            # ه: caption + reference number
            if is_figure(b):
                name = "%s %s" % (b.get("_kind", "شکل"), fa(b.get("_no", "")))
                if not b.get("caption"):
                    w.append("بخش %d: %s زیرنویس ندارد (caption)." % (i, name))
                if not b.get("id") or b["id"] not in used:
                    w.append("بخش %d: در متن به %s ارجاع داده نشده است (id بده و با {ref:id} ارجاع بده)." % (i, name))
            # و: bullets explained or summed up
            if b.get("type") == "bullets" and not (b.get("intro") or b.get("summary")):
                w.append("بخش %d: فهرست بولت‌دار شرح یا جمع‌بندی ندارد (intro یا summary)." % i)
    # ی: closing summary of a few paragraphs
    paras = summary_paragraphs(spec)
    if len(paras) < 2:
        w.append("جمع‌بندی پایانی باید چند پاراگراف باشد و کل گزارش را جمع کند (closing_summary: دست‌کم دو پاراگراف).")
    if not spec.get("next_steps"):
        w.append("قدم بعدی با مسئول و زمان نیامده است (next_steps).")
    return w


# --- page shell ----------------------------------------------------------------------------------

def load_theme(name):
    if not name or name == "default":
        return {}
    for path in (name, os.path.join(ROOT, "private", "themes", name, "theme.json"), os.path.join(ROOT, "render-themes", name, "theme.json")):
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                theme = json.load(fh)
            theme["_dir"] = os.path.dirname(os.path.abspath(path))
            return theme
    raise SystemExit("تم پیدا نشد: %s" % name)


def font_css(theme, embed=True):
    files = theme.get("font_files")
    base = theme.get("_dir", "")
    family = theme.get("font_family", "Vazirmatn")
    if not files:
        files = [{"path": os.path.join(ROOT, "assets", "fonts", "Vazirmatn-%s.ttf" % n), "weight": w}
                 for n, w in (("Regular", 400), ("Medium", 500), ("Bold", 700), ("Black", 900))]
        base = ""
    if not embed:
        return "", '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/vazirmatn@33.0.3/Vazirmatn-font-face.css">'
    css = []
    for f in files:
        path = f["path"] if os.path.isabs(f["path"]) else os.path.join(base, f["path"])
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(path)[1].lstrip(".")
        fmt = {"ttf": "truetype", "otf": "opentype"}.get(ext, ext)
        with open(path, "rb") as fh:
            data = base64.b64encode(fh.read()).decode()
        css.append('@font-face{font-family:"%s";src:url(data:font/%s;base64,%s) format("%s");font-weight:%s;font-display:swap}'
                   % (family, ext, data, fmt, f.get("weight", 400)))
    return "".join(css), ""


def page(title, body, mode, theme_name=None, embed_fonts=True, script=""):
    theme = load_theme(theme_name)
    fonts, link = font_css(theme, embed_fonts)
    with open(os.path.join(ROOT, "tools", "render.css"), encoding="utf-8") as fh:
        css = fh.read()
    overrides = ":root{%s}" % ";".join("%s:%s" % kv for kv in theme.get("vars", {}).items()) if theme.get("vars") else ""
    if theme.get("font_family"):
        overrides += ':root{--font:"%s",Vazirmatn,Tahoma,sans-serif}' % theme["font_family"]
    hatch = ('<svg class="defs" aria-hidden="true"><defs><pattern id="hatch" patternUnits="userSpaceOnUse" width="6" height="6" patternTransform="rotate(45)">'
             '<line x1="0" y1="0" x2="0" y2="6" stroke="var(--bad)" stroke-width="2.6"/></pattern></defs></svg>')
    return ('<!DOCTYPE html>\n<html lang="fa" dir="rtl">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
            '<title>%s</title>\n%s<style>%s%s%s</style>\n</head>\n<body class="%s">\n%s%s\n%s</body>\n</html>\n'
            % (html.escape(title), link, fonts, css, overrides, mode, hatch, body, script))
