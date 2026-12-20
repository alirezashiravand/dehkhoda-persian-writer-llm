#!/usr/bin/env python3
"""Apply safe, mechanical fixes to Persian text.

Only fixes that need no judgment are applied: half-spaces (ZWNJ), Arabic characters,
punctuation and spacing, ellipsis, Persian digits in Persian prose, optional RTL marks.
Code, URLs, e-mail addresses, HTML and ignored regions are never touched. Everything
that needs a human (verbs, clichés, terminology) stays with style_check and term_check.

    python3 tools/fix.py draft.md                 # print the fixed text
    python3 tools/fix.py draft.md --diff          # show what would change
    python3 tools/fix.py draft.md --write         # fix the file in place
    python3 tools/fix.py draft.md --check         # exit 1 if anything would change (CI)
    python3 tools/fix.py draft.md --keep-digits --ezafe hamza --bidi
    echo "اين كتاب ها" | python3 tools/fix.py -

Ignore a region:  <!-- dehkhoda-ignore-start --> … <!-- dehkhoda-ignore-end -->
Ignore one line:  <!-- dehkhoda-ignore-next-line -->
"""
import argparse
import difflib
import json
import os
import re
import sys
from collections import Counter

ZWNJ = "\u200c"
RLM = "\u200f"
EZAFE = "\u0654"
# Persian/Arabic letters only (no punctuation, no digits).
L = "\u0621-\u063a\u0641-\u064a\u067e\u0686\u0698\u06a9\u06af\u06c0\u06cc\u0622"
LET = "[" + L + "]"
NOT_LET_BEFORE = "(?<![" + L + ZWNJ + "])"
NOT_LET_AFTER = "(?![" + L + "])"
FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"

IGNORE_START = "<!-- dehkhoda-ignore-start -->"
IGNORE_END = "<!-- dehkhoda-ignore-end -->"
IGNORE_NEXT = "<!-- dehkhoda-ignore-next-line -->"

# Regions that must survive byte-for-byte.
PROTECT = [
    re.compile(re.escape(IGNORE_START) + r".*?" + re.escape(IGNORE_END), re.S),
    re.compile(re.escape(IGNORE_NEXT) + r"[^\n]*\n[^\n]*"),
    re.compile(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.S | re.M),
    re.compile(r"`[^`\n]+`"),
    re.compile(r"<!--.*?-->", re.S),
    re.compile(r"<[A-Za-z/!][^>\n]*>"),
    re.compile(r"\]\([^)\s]+\)"),
    re.compile(r"(?:https?|ftp)://[^\s<>()«»]+|www\.[^\s<>()«»]+"),
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
]
PH_OPEN, PH_CLOSE = "\ue000", "\ue001"


def protect(text):
    saved = []

    def keep(m):
        saved.append(m.group(0))
        return PH_OPEN + _encode(len(saved) - 1) + PH_CLOSE

    for pattern in PROTECT:
        text = pattern.sub(keep, text)
    return text, saved


# Placeholder indices use private-use characters, not digits, so no fix (digits!) can touch them.
PH_DIGITS = "".join(chr(0xE010 + i) for i in range(10))


def _encode(i):
    return str(i).translate(str.maketrans("0123456789", PH_DIGITS))


def restore(text, saved):
    # Placeholders can nest (a URL inside an ignored region was saved first), so loop.
    pattern = re.compile(PH_OPEN + "([" + PH_DIGITS + "]+)" + PH_CLOSE)
    while pattern.search(text):
        text = pattern.sub(lambda m: saved[int(m.group(1).translate(str.maketrans(PH_DIGITS, "0123456789")))], text)
    return text


# --- individual fixes: (name, function) ------------------------------------------

def fix_chars(t):
    t = t.replace("ي", "ی").replace("ى", "ی").replace("ك", "ک")
    t = t.translate(str.maketrans(AR_DIGITS, FA_DIGITS))
    # «ة» -> «ه», except in an Arabic phrase with the article («دائرة المعارف»).
    t = re.sub("ة(?! ?ال)", "ه", t)
    return t.replace("\u0640", "")  # kashida


def fix_zwnj_cleanup(t):
    t = re.sub(ZWNJ + "{2,}", ZWNJ, t)
    t = re.sub(r"[ \t]+" + ZWNJ + "|" + ZWNJ + r"[ \t]+", " ", t)
    t = re.sub(r"(^|[^" + L + r"])" + ZWNJ, r"\1", t, flags=re.M)
    return re.sub(ZWNJ + r"(?=[^" + L + "]|$)", "", t, flags=re.M)


VERB_ENDINGS = "(?:م|ی|د|یم|ید|ند|ه|ست)?"
# Present and past stems that follow «می». Used only for the joined form «میکند»,
# where a word list is the only safe way to tell a verb from «میز»، «میوه»، «میزان».
STEMS = """
کن کرد شو شد ده داد گیر گرفت رو رفت آی آمد آی دان دانست توان توانست خواه خواست گو گفت
بین دید کش کشید زن زد نویس نوشت خوان خواند رس رسید گرد گشت ساز ساخت پذیر پذیرفت
فرست فرستاد گذار گذاشت یاب یافت آور آورد بر برد خور خورد پرداز پرداخت مان ماند افت افتاد
نشین نشست بند بست شکن شکست فروش فروخت خر خرید پرس پرسید کوش کوشید ترس ترسید
اندیش اندیشید شناس شناخت کار کاشت پوش پوشید دو دوید چرخ چرخید لرز لرزید سنج سنجید
گشا گشود ریز ریخت سوز سوخت آموز آموخت فهم فهمید ماند دار داشت خواب خوابید بخش بخشید
چین چید کاه کاست افزا افزود نما نمود باش بود گنج گنجید رسان رساند گذر گذشت جو جست
""".split()
STEMS = sorted(set(STEMS), key=len, reverse=True)
NOT_VERBS = {"میدانی", "میانی", "میزانی", "میراثی", "میلادی", "میهنی", "میوه", "میزبان", "میدان",
             "میزان", "میانه", "میراث", "میکرو", "میکروب", "میلیون", "میلیارد", "میهمان", "مینی"}


def _lexicon():
    try:
        import _words
        return _words
    except Exception:  # data missing: fall back to the short stem list
        return None


def _is_joined_verb(word, prefix):
    if word in NOT_VERBS:
        return False
    lex = _lexicon()
    if lex is None:
        return re.fullmatch("(?:" + "|".join(STEMS) + ")" + VERB_ENDINGS, word[len(prefix):]) is not None
    entry = lex.words().get(word)
    # A real non-verb word («میدان»، «میزان»): listed with a frequency and a non-verb tag.
    # hazm also lists joined verbs like «میکند» with frequency 0 and tag «0»; those are not blocked.
    if entry and entry[0] > 0 and "V" not in entry[1] and entry[1] - {"0"}:
        return False
    return lex.is_verb(word[len(prefix):])


def fix_mi(t):
    # «می شود» / «نمی کنیم» -> half-space
    t = re.sub(NOT_LET_BEFORE + "(ن?می) (?=" + LET + "{2,})", r"\1" + ZWNJ, t)

    # «میشود» -> «می‌شود», only when the rest is a verb form and the whole is not a known non-verb
    def joined(m):
        word, prefix = m.group(0), m.group(1)
        return prefix + ZWNJ + word[len(prefix):] if _is_joined_verb(word, prefix) else word

    return re.sub(NOT_LET_BEFORE + "(ن?می)" + LET + "{2,}" + NOT_LET_AFTER, joined, t)


def fix_repeated_letters(t):
    """«سلاااام» -> «سلام», only when the collapsed form is a known word."""
    lex = _lexicon()
    if lex is None:
        return t

    def collapse(m):
        word = m.group(0)
        for n in (1, 2):
            cand = re.sub(r"(" + LET + r")\1{2,}", lambda r: r.group(1) * n, word)
            if lex.known(cand):
                return cand
        return word

    return re.sub(LET + "*(" + LET + ")\\1{2,}" + LET + "*", collapse, t)


SUFFIX_HA = "(?:ها(?:یی|یم|یت|یش|یمان|یتان|یشان|ی)?)"


def fix_suffixes(t):
    t = re.sub("(" + LET + ") (" + SUFFIX_HA + ")" + NOT_LET_AFTER, r"\1" + ZWNJ + r"\2", t)
    t = re.sub("(" + LET + ") (تر(?:ین|ی)?)" + NOT_LET_AFTER, r"\1" + ZWNJ + r"\2", t)
    # Latin word + plural: «KPI ها» -> «KPIها» (no space, no ZWNJ needed after a Latin letter)
    t = re.sub("(?<=[A-Za-z0-9]) (" + SUFFIX_HA + ")" + NOT_LET_AFTER, r"\1", t)
    return t


ENCLITIC_STOP = {"که", "به", "نه", "چه", "همه", "سه", "ده", "مه", "ته"}


def fix_enclitics(t):
    def join(m):
        if m.group(1) in ENCLITIC_STOP:
            return m.group(0)
        return m.group(1) + ZWNJ + m.group(2)
    return re.sub(NOT_LET_BEFORE + "(" + LET + "+ه) (ام|ات|اش|ای|ایم|اید|اند|ایی)" + NOT_LET_AFTER, join, t)


def make_fix_ezafe(mode):
    def fix(t):
        if mode == "keep":
            return t
        mark = EZAFE if mode == "hamza" else ZWNJ + "ی"

        def sub(m):
            if m.group(1) in ENCLITIC_STOP:
                return m.group(0)
            return m.group(1) + mark
        # «خانه ی ما» / «خانه‌ی ما» / «خانهٔ ما»: unify to one form
        word = "(?<![" + L + ZWNJ + "])((?:" + LET + "+" + ZWNJ + ")*" + LET + "+ه)"
        t = re.sub(word + "(?: ی|" + ZWNJ + "ی|" + EZAFE + ")(?= " + LET + ")", sub, t)
        return t
    return fix


def fix_punctuation(t):
    t = re.sub("(?<=" + LET + r")\s*,(?=\s|$)", "،", t, flags=re.M)
    t = re.sub("(?<=" + LET + r")\s*;", "؛", t)
    t = re.sub("(?<=" + LET + r")\s*\?", "؟", t)
    t = re.sub(r"\"([^\"\n]*" + LET + r"[^\"\n]*)\"", r"«\1»", t)
    t = re.sub(r"«\s+", "«", t)
    t = re.sub(r"\s+»", "»", t)
    return t


def fix_repeats(t):
    t = re.sub(r"\.{3,}", "…", t)
    t = re.sub(r"([!؟])\1+", r"\1", t)
    t = re.sub(r"؟!+|!؟+", "؟!", t)
    return t


def fix_spacing(t):
    # No space before ، ؛ ؟ ! . : after a Persian letter or » ; one space after when a letter follows.
    t = re.sub("(?<=[" + L + "»)]) +([،؛؟!:])", r"\1", t)
    t = re.sub("(?<=[" + L + "»]) +\\.(?!\\.)", ".", t)
    t = re.sub("([،؛؟!])(?=[" + L + "«])", r"\1 ", t)
    t = re.sub("(?<=[^\\s\n|])[ \t]{2,}(?=\\S)", " ", t)
    return t


def fix_digits(t):
    """Latin integers in Persian prose -> Persian digits.

    Left alone: numbers with a dot or comma (versions like 8.3 look like decimals),
    numbers touching Latin (GA4, v2, Python 3), a number followed by a Latin name
    (502 Bad Gateway), ordered-list markers (Markdown needs ASCII «1.»), lines
    with no Persian letter, and English lines that only quote some Persian
    (more than twice as many Latin letters as Persian ones).
    """
    table = str.maketrans("0123456789", FA_DIGITS)
    # not after «Smith » or «Smith, » (a Latin name or citation), not before a Latin word
    num = re.compile(r"(?<![A-Za-z0-9_.,\-/:])(?<![A-Za-z] )(?<![A-Za-z], )\d+(?![A-Za-z0-9_.,\-/:])(?! [A-Za-z])")
    out = []
    for line in t.split("\n"):
        if len(re.findall("[" + L + "]", line)) * 2 >= len(re.findall("[A-Za-z]", line)) and re.search("[" + L + "]", line):
            marker = re.match(r"^\s*\d+[.)]\s", line)
            head, rest = (line[:marker.end()], line[marker.end():]) if marker else ("", line)
            line = head + num.sub(lambda m: m.group(0).translate(table), rest)
        out.append(line)
    return "\n".join(out)


def fix_decimal(t):
    """«۳.۵» -> «۳٫۵», but not section numbers («۴.۱.») or heading numbers («### ۴.۱»)."""
    out = []
    for line in t.split("\n"):
        if not line.lstrip().startswith("#"):
            line = re.sub("(?<![" + FA_DIGITS + ".])([" + FA_DIGITS + "]+)\\.([" + FA_DIGITS + "]+)(?![." + FA_DIGITS + "])",
                          r"\1٫\2", line)
        out.append(line)
    return "\n".join(out)


def fix_bidi(t):
    """Prefix an RLM to a line that starts with a Latin word but is mostly Persian."""
    out = []
    for line in t.split("\n"):
        m = re.match(r"^(\s*(?:[-*+]|\d+[.)]|#{1,6}|>)?\s*)([A-Za-z0-9" + PH_OPEN + "])", line)
        if m and not line.startswith("|") and not line.lstrip().startswith(RLM):
            fa = len(re.findall("[" + L + "]", line))
            lat = len(re.findall("[A-Za-z]", line))
            if fa > lat:
                line = line[:m.end(1)] + RLM + line[m.end(1):]
        out.append(line)
    return "\n".join(out)


def build(digits=True, ezafe="keep", bidi=False):
    steps = [
        ("chars", fix_chars),
        ("zwnj-cleanup", fix_zwnj_cleanup),
        ("repeated-letters", fix_repeated_letters),
        ("zwnj-mi", fix_mi),
        ("zwnj-suffix", fix_suffixes),
        ("zwnj-enclitic", fix_enclitics),
        ("ezafe", make_fix_ezafe(ezafe)),
        ("punctuation", fix_punctuation),
        ("repeats", fix_repeats),
        ("spacing", fix_spacing),
        ("decimal", fix_decimal),
    ]
    if digits:
        steps.append(("digits", fix_digits))
    if bidi:
        steps.append(("bidi", fix_bidi))
    return steps


def fix(text, digits=True, ezafe="keep", bidi=False, report=None):
    """Return the fixed text. If `report` is a Counter, count changed lines per step."""
    body, saved = protect(text)
    for name, func in build(digits, ezafe, bidi):
        new = func(body)
        if report is not None and new != body:
            a, b = body.split("\n"), new.split("\n")
            report[name] += sum(1 for x, y in zip(a, b) if x != y) or 1
        body = new
    return restore(body, saved)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", help="file to fix, or - for stdin")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="fix the file in place")
    mode.add_argument("--diff", action="store_true", help="print a unified diff")
    mode.add_argument("--check", action="store_true", help="exit 1 if the file would change")
    ap.add_argument("--keep-digits", action="store_true",
                    help="leave Latin digits alone (default: Latin digits in Persian prose -> Persian)")
    ap.add_argument("--ezafe", choices=("hamza", "ye", "keep"), default="keep",
                    help="unify ezafe after silent «ه» that is already marked: «خانهٔ» (hamza) or «خانه‌ی» (ye); "
                         "default: keep the writer's choice. Unmarked ezafe is never added (style_check reports it)")
    ap.add_argument("--bidi", action="store_true", help="add an RLM before Latin at the start of a Persian line")
    ap.add_argument("--json", action="store_true", help="print a JSON summary of changes per step")
    args = ap.parse_args(argv)

    text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
    report = Counter()
    fixed = fix(text, not args.keep_digits, args.ezafe, args.bidi, report)

    if args.json:
        print(json.dumps({"changed": fixed != text, "steps": report}, ensure_ascii=False))
    elif args.check:
        if fixed != text:
            print("%s: %d step(s) would change it: %s" % (args.path, len(report), ", ".join(sorted(report))))
    elif args.diff:
        sys.stdout.writelines(difflib.unified_diff(text.splitlines(True), fixed.splitlines(True),
                                                   args.path, args.path + " (fixed)"))
    elif args.write and args.path != "-":
        if fixed != text:
            with open(args.path, "w", encoding="utf-8") as f:
                f.write(fixed)
        print("%s: %s" % (args.path, "fixed (" + ", ".join(sorted(report)) + ")" if report else "nothing to fix"))
    else:
        sys.stdout.write(fixed)
    return 1 if (args.check and fixed != text) else 0


if __name__ == "__main__":
    sys.exit(main())
