#!/usr/bin/env python3
"""Flag verb, vocabulary and punctuation problems in a Persian text.

Checks (see core/*.md for the reasoning behind each):
  verb         می‌باشد، مورد … قرار، توسط، انجام/صورت گرفتن، نمودن، گردیدن، بایستی
  cliche       لازم به ذکر است، در راستای، حائز اهمیت، … ؛ تنوین روی واژه فارسی
  zwnj         «می شود»، «میشود»، «کتاب ها»، «بزرگ تر»
  punctuation  , ? ; لاتین در متن فارسی، فاصله پیش از علامت، گیومه انگلیسی، خط تیره بلند
  mixed        «Headingها»، رقم فارسی در نام لاتین («Analytics ۴»)
  chars        ي/ك عربی
  spelling     دو املای یک واژه در یک متن (تأیید/تایید، مبدأ/مبدا، فرایند/فرآیند)
  repetition   واژه‌ای که در یک بند ۳ بار یا بیشتر آمده
  length       جمله بیش از ۴۰ واژه

Code blocks and `inline code` are skipped. The tool only reports; it never edits.

Usage:
    python3 tools/style_check.py draft.md [--only verb,cliche] [--json]
    cat draft.md | python3 tools/style_check.py -

Exit code: 0 = no warnings, 1 = at least one warning.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import FA, FA_LETTER, NOT_FA_AFTER, NOT_FA_BEFORE, ZWNJ, line_col, load_profile_style, mask_code  # noqa: E402

SP = r"[\s" + ZWNJ + r"]"     # space or ZWNJ
MI = r"(?:ن?می" + SP + r"?)"   # optional present prefix

# (category, severity, regex, message, suggestion)
RULES = [
    # --- verbs -----------------------------------------------------------
    ("verb", "warn", NOT_FA_BEFORE + r"(?:ن?می" + SP + r"?)باش(?:د|ند|م|ی|یم|ید)" + NOT_FA_AFTER,
     "«می‌باشد»", "«است» (یا «هست/نیست»)"),
    ("verb", "warn", NOT_FA_BEFORE + r"مورد" + SP + r"+" + FA_LETTER + r"+(?:" + SP + r"+" + FA_LETTER + r"+)?" + SP + r"+قرار" + NOT_FA_AFTER,
     "«مورد … قرار گرفتن/دادن»", "فعل مستقیم: «بررسی شد»، «استفاده می‌شود»"),
    ("verb", "warn", NOT_FA_BEFORE + r"توسط" + NOT_FA_AFTER,
     "«توسط» (مجهول ترجمه‌ای)", "جمله را معلوم کن: «تیم ساخت» به‌جای «توسط تیم ساخته شد»"),
    # «انجام شد/داد» is ordinary Persian; only the stilted «انجام گرفت/پذیرفت» and «به انجام رساندن» are flagged.
    ("verb", "info", NOT_FA_BEFORE + r"(?:انجام" + SP + r"+(?:[نب])?" + MI + r"?(?:گرفت|گیر|پذیرفت|پذیر)|به" + SP + r"+انجام" + SP + r"+(?:ب|می" + SP + r"?)?رسا?ن)",
     "«انجام گرفتن/پذیرفتن»، «به انجام رساندن»", "«انجام شد» یا فعل ساده"),
    ("verb", "info", NOT_FA_BEFORE + r"صورت" + SP + r"+(?:[نب])?" + MI + r"?(?:گرفت|گیر|پذیرفت|پذیر)",
     "«صورت گرفتن»", "فعل ساده: «تغییر دادیم» به‌جای «تغییراتی صورت گرفت»"),
    ("verb", "warn", NOT_FA_BEFORE + MI + r"?(?:نمود(?:ه|ن|م|ی|یم|ید|ند)?(?!ار)|نما(?:ییم|یید|یند|ید|یم|یی))" + NOT_FA_AFTER,
     "«نمودن»", "«کردن»"),
    # Only forms without «می»: «می‌گردد/می‌گردید» are usually گشتن (to search), not گردیدن.
    ("verb", "warn", NOT_FA_BEFORE + r"(?<!می" + ZWNJ + r")(?<!می )(?:ن)?گرد(?:ید(?:ه|ند|م|یم)?|د|ند)" + NOT_FA_AFTER,
     "«گردیدن»", "«شدن»"),
    ("verb", "info", NOT_FA_BEFORE + r"(?:بایستی|می" + SP + r"?بایستی)" + NOT_FA_AFTER,
     "«بایستی»", "«باید»"),
    ("verb", "info", NOT_FA_BEFORE + r"نسبت" + SP + r"+به" + SP + r"+" + FA_LETTER + r"+(?:" + SP + r"+" + FA_LETTER + r"+)?" + SP + r"+اقدام",
     "«نسبت به … اقدام کردن»", "فعل مستقیم: «فایل را حذف کنید»"),

    ("verb", "info", r"(?<![A-Za-z])[A-Za-z]{3,}" + SP + r"+(?:ن)?(?:می" + SP + r"?)?(?:کرد|کن|نمود|نما|شد|شو|گرد)",
     "واژه انگلیسی خام با فعل فارسی («Optimize کردن»)", "فعل فارسی: «بهینه کردن»، «درگیر کردن»؛ مگر نام ابزار یا اصطلاح keep باشد"),

    # --- cliches -----------------------------------------------------------
    ("cliche", "warn", r"(?:لازم|شایان)" + SP + r"+(?:به" + SP + r"+)?ذکر" + SP + r"+است", "«لازم/شایان ذکر است»", "حذف؛ خود مطلب را بگو"),
    ("cliche", "info", NOT_FA_BEFORE + r"در" + SP + r"+راستای", "«در راستای»", "«برای» یا حذف"),
    ("cliche", "warn", r"حائز" + SP + r"+اهمیت", "«حائز اهمیت»", "«مهم» یا بگو چرا مهم است"),
    ("cliche", "warn", r"از" + SP + r"+اهمیت" + SP + r"+(?:بسیار" + SP + r"+)?(?:بالایی|زیادی|ویژه‌ای|خاصی)" + SP + r"+برخوردار", "«از اهمیت … برخوردار است»", "«مهم است»"),
    ("cliche", "warn", r"نقش" + SP + r"+(?:بسزا|به" + SP + r"+سزا|کلیدی|مهم)(?:یی|ای)?" + r"(?:" + SP + r"+" + FA_LETTER + r"+){0,4}?" + SP + r"+(?:را" + SP + r"+)?ایفا", "«نقش … ایفا می‌کند»", "بگو دقیقاً چه می‌کند"),
    ("cliche", "warn", r"در" + SP + r"+(?:دنیای" + SP + r"+امروز|عصر" + SP + r"+حاضر|جهان" + SP + r"+امروز)", "مقدمه کلیشه‌ای زمانه", "حذف"),
    ("cliche", "warn", r"همان" + SP + r"*طور" + SP + r"+که" + SP + r"+(?:می" + SP + r"?دانید|مستحضرید)", "«همان‌طور که می‌دانید»", "حذف"),
    ("cliche", "warn", r"تا" + SP + r"+(?:انتهای|پایان)" + SP + r"+(?:این" + SP + r"+)?(?:مقاله|مطلب)" + SP + r"+(?:با" + SP + r"+ما" + SP + r"+)?همراه", "«تا انتهای مقاله همراه باشید»", "حذف"),
    ("cliche", "warn", r"در" + SP + r"+این" + SP + r"+(?:مقاله|مطلب|نوشته)" + SP + r"+(?:قصد|سعی)" + SP + r"+(?:داریم|کرده" + SP + r"?ایم)", "«در این مقاله قصد داریم…»", "با خود مطلب شروع کن"),
    ("cliche", "info", r"به" + SP + r"+بررسی" + SP + r"+" + r"(?:" + FA_LETTER + r"+" + SP + r"+){0,6}?" + r"(?:ب|می" + SP + r"?)?پرداز", "«به بررسی … پرداختن»", "«… را بررسی می‌کنیم» یا مستقیم برو سر مطلب"),
    ("spelling", "info", NOT_FA_BEFORE + r"جستجو", "«جستجو»", "املای معیار: «جست‌وجو»"),
    ("cliche", "info", NOT_FA_BEFORE + r"(?:لذا|فلذا|علی" + SP + r"?ایحال|احتراماً)" + NOT_FA_AFTER, "واژه اداری کهنه", "«بنابراین»، «به هر حال»؛ «احتراماً» فقط در نامه اداری"),
    ("cliche", "info", NOT_FA_BEFORE + r"(?:بی" + SP + r"?شک|بدون" + SP + r"+شک)" + NOT_FA_AFTER, "«بی‌شک»", "حذف، یا دلیل بیاور"),
    ("cliche", "info", NOT_FA_BEFORE + r"الگوریتم" + SP + r"+(?:YMYL|E-?E-?A-?T|E-?A-?T)(?![A-Za-z])", "«الگوریتم YMYL/E-E-A-T»", "این‌ها الگوریتم نیستند: «محتوای YMYL»، «معیار E-E-A-T»"),
    ("cliche", "warn", NOT_FA_BEFORE + r"(?:گاهاً|گاها|زباناً|تلفناً|خواهشاً|جاناً|دوماً|سوماً|ناچاراً)" + NOT_FA_AFTER, "تنوین روی واژه فارسی", "گاهی، زبانی، تلفنی، خواهش می‌کنم، از جان، دوم، سوم، به ناچار"),

    # --- zwnj --------------------------------------------------------------
    ("zwnj", "warn", NOT_FA_BEFORE + r"ن?می (?=" + FA_LETTER + r")", "«می» جدا با فاصله", "نیم‌فاصله: «می‌شود»"),
    ("zwnj", "warn", NOT_FA_BEFORE + r"ن?می(?:شو|شد|کن|کرد|توان|تون|ده|داد|آی|آمد|رو|رفت|گیر|گرفت|خواه|خواست|دانم|دانی|داند|دانیم|دانید|دانند|دانست|بین|دید|گوی|گفت|ساز|ساخت|نویس|نوشت|خوان|رسد|رسند|رسید|کش|خورد|خور|زند|زنند|زد|گذار|گذاشت|پذیر|ماند|برد|برند|آور|آورد|یاب|یافت|پرداز|فرست|فروش|خرید)", "«می» چسبیده", "نیم‌فاصله: «می‌شود»"),
    ("zwnj", "warn", r"(?<=" + FA_LETTER + r") (?:ها|های|هایی|هایم|هایش|ترین|تر)" + NOT_FA_AFTER, "«ها/تر/ترین» جدا با فاصله", "نیم‌فاصله: «کتاب‌ها»، «بزرگ‌تر»"),

    # --- punctuation --------------------------------------------------------
    ("punctuation", "warn", r"(?<=" + FA_LETTER + r")\s*,", "ویرگول لاتین «,»", "«،»"),
    ("punctuation", "warn", r"(?<=" + FA_LETTER + r")\s*\?", "علامت سؤال لاتین «?»", "«؟»"),
    ("punctuation", "warn", r"(?<=" + FA_LETTER + r")\s*;", "نقطه‌ویرگول لاتین «;»", "«؛»"),
    ("punctuation", "warn", r"(?<=" + FA_LETTER + r") +[،؛؟!:.](?!\.)", "فاصله پیش از علامت", "علامت را به واژه قبل بچسبان"),
    ("punctuation", "info", r"[،؛؟](?=" + FA_LETTER + r")", "بی‌فاصله پس از علامت", "یک فاصله بعد از علامت"),
    ("punctuation", "warn", r"\"[^\"\n]*" + FA_LETTER + r"[^\"\n]*\"", "گیومه انگلیسی دور متن فارسی", "«…»"),
    ("punctuation", "info", r"—", "خط تیره بلند (رنگ ترجمه دارد)", "ویرگول، دونقطه، پرانتز یا شکستن جمله"),
    ("punctuation", "info", r"[؟!]{2,}|!{2,}", "علامت تکراری", "یک علامت کافی است"),
    ("punctuation", "info", r"(?<=\S)  +(?=\S)", "دو فاصله پشت‌سرهم", "یک فاصله"),

    # --- mixed Persian/Latin ---------------------------------------------------
    ("mixed", "info", r"(?<![A-Za-z])[A-Za-z]{3,}(?:" + ZWNJ + r")?(?:های|ها)" + NOT_FA_AFTER,
     "پسوند جمع فارسی روی واژه انگلیسی", "معادل فارسی جمع ببند: «تیترها»؛ یا اگر اصطلاح keep است، در کل متن همین شکل"),
    ("mixed", "warn", r"(?<=[A-Za-z])[\u06F0-\u06F9]+|[\u06F0-\u06F9]+(?=[A-Za-z])",
     "رقم فارسی چسبیده به نام لاتین («GA۴»)", "در نام لاتین رقم لاتین: «GA4»"),
    # With a space it is ambiguous («CTR ۵ درصد» is fine), so only info and not before a unit.
    ("mixed", "info", r"(?<=[A-Za-z]) [\u06F0-\u06F9]+(?![\u06F0-\u06F9٫/.]*\s*(?:درصد|٪|%|ثانیه|دقیقه|روز|ماه|سال|کلیک|بار|نفر|صفحه))",
     "رقم فارسی چسبیده به نام لاتین («Analytics ۴»)", "در نام لاتین رقم لاتین: «GA4»، «Soft 404»"),
    ("punctuation", "warn", r"(?<=[A-Za-z]) +[،,](?=\s)", "فاصله پیش از ویرگول", "ویرگول را به واژه قبل بچسبان"),

    ("mixed", "info", r"(?:(?<=" + FA_LETTER + r" )|(?<=" + FA_LETTER + r"))[0-9]+(?:[.,/][0-9]+)*(?![0-9A-Za-z])|(?<![A-Za-z0-9.])(?<![A-Za-z] )[0-9]+(?:[.,/][0-9]+)*(?= ?" + FA_LETTER + r")",
     "رقم لاتین در نثر فارسی", "رقم فارسی (۱۲، ۱۴۰۵)؛ رقم لاتین فقط در کد، نسخه و نام لاتین"),

    # --- chars ---------------------------------------------------------------
    ("punctuation", "info", r"(?<=" + FA_LETTER + r") ?·(?= ?" + FA_LETTER + r")", "جداکنندهٔ «·» میان واژهٔ فارسی", "در قلم فارسی شبیه صفر است؛ «|» یا «،»"),
    ("numbers", "info", r"(?<=" + FA_LETTER + r" )[0-9۰-۹]+(?:[٫.][0-9۰-۹]+)? ?[kMB](?![A-Za-z0-9])", "k / M / B در متن فارسی", "هزار، میلیون، میلیارد: «۱۲ میلیون»"),
    ("chars", "warn", r"[يك]", "حرف عربی «ي» یا «ك»", "«ی» و «ک» فارسی"),
    ("chars", "warn", "\u0629", "حرف «ة»", "«ه» یا «هٔ» (مگر در نقل عبارت عربی)"),
]

STOPWORDS = set("""
و در به از که این آن را با برای است هم تا یا اما ولی اگر چه هر یک می‌شود شود بود
باشد شد کرد کند می‌کند نیز بر پس چون همه دیگر خود ما شما او آنها آن‌ها اینکه آنکه
بین روی زیر پیش بعد هیچ نه بله نیست هست کنید کنیم دارد دارند داریم بیشتر کمتر
خیلی بسیار ها های ای ی
""".split())

# Two accepted spellings of one word: either is fine, mixing them in one text is not.
SPELLING_PAIRS = [
    ("تأیید", "تایید"), ("تأثیر", "تاثیر"), ("تأمین", "تامین"), ("تأخیر", "تاخیر"), ("تألیف", "تالیف"),
    ("مبدأ", "مبدا"), ("منشأ", "منشا"), ("مسئله", "مساله"), ("مسئول", "مسوول"), ("رئیس", "رییس"),
    ("پاسخ‌گو", "پاسخگو"), ("هم‌زمان", "همزمان"), ("کتابخانه", "کتاب‌خانه"),
    ("ویدیو", "ویدئو"), ("جست‌وجو", "جستجو"), ("آیین", "آئین"), ("فرایند", "فرآیند"), ("اطلاع‌رسانی", "اطلاع رسانی"),
]

WORD_RE = re.compile(r"[" + FA + ZWNJ + r"]+")
SENT_SPLIT = re.compile(r"(?<=[.!؟?؛])\s+|\n")
MAX_SENT_WORDS = 40


def _issue(text, start, category, severity, message, suggestion, excerpt):
    line, col = line_col(text, start)
    return {"line": line, "col": col, "category": category, "severity": severity,
            "message": message, "suggestion": suggestion, "excerpt": excerpt.strip()}


EZAFE_MSG = "اضافه بعد از «ه» غیرملفوظ بی‌نشانه"
FUNCTION_WORDS = set("""
همه هیچ که چه نه به در از با برای تا را و یا اما این آن هر چند یک دو سه همین همان چنین چنان
خیلی بسیار کمی هم نیز باید شاید اگر چون وقتی بعد قبل پیش پس روی زیر بالا درباره مانند مثل
بیشتر کمتر بهتر بدتر مورد طور نوع
""".split())


NOT_EZAFE_HEADS = {"آنچه", "هرچه", "چگونه", "همیشه", "دوباره", "هميشه", "نتیجه‌گیری", "اینکه", "آنکه"}
LIGHT_VERB_START = {"می", "نمی"}


def _missing_ezafe(text, masked):
    """«نسخه جدید» -> «نسخهٔ جدید». Uses word tags from data/words.tsv.gz; silent if the data is missing."""
    try:
        import _words
        lex = _words.words()
    except Exception:
        return []
    out = []
    pat = re.compile("(?<![" + FA + ZWNJ + "])(" + FA_LETTER + "{2,}ه) (" + FA_LETTER + "{2,})(?![" + FA + ZWNJ + "])"
                     "(?:[ " + ZWNJ + "]+([" + _words.LETTERS + "][" + _words.LETTERS + ZWNJ + "]*))?")
    for m in pat.finditer(masked):
        head, nxt, after = m.group(1), m.group(2), m.group(3) or ""
        if head[-2] in "اوی" or head.endswith("انه") or head in FUNCTION_WORDS or head in NOT_EZAFE_HEADS:
            continue
        if nxt in FUNCTION_WORDS or (after and (_words.is_verb(after) or after in LIGHT_VERB_START)):
            continue  # «دقیقه صبر کنید»، «ادامه پیدا کرد»: the noun belongs to a compound verb
        h, n = lex.get(head), lex.get(nxt)
        if not h or h[0] < 1000 or "N" not in h[1] or "ADV" in h[1] or _words.is_verb(head):
            continue
        if not n or n[0] < 1000 or not (n[1] & {"N", "AJ"}) or n[1] & {"V", "ADV"} or _words.is_verb(nxt):
            continue
        out.append(_issue(text, m.start(), "ezafe", "info", EZAFE_MSG,
                          "«%sٔ %s» یا «%s‌ی %s» (در کل متن یکی)" % (head, nxt, head, nxt), m.group(0)))
    return out


def check(text, only=None, profile=None):
    masked = mask_code(text)
    issues = []
    style = load_profile_style(profile)
    rules = [r for r in RULES if not any(d in r[3] for d in style["disable"])]
    rules += [tuple(r) for r in style["extra"]]
    for category, severity, pattern, message, suggestion in rules:
        if only and category not in only:
            continue
        for m in re.finditer(pattern, masked):
            issues.append(_issue(text, m.start(), category, severity, message, suggestion, m.group(0)))

    if not only or "zwnj" in only:
        stop = {"که", "به", "نه", "چه", "همه"}
        for m in re.finditer("(" + FA_LETTER + "+ه) (ام|ات|اش|ای|ایم|اید|اند)" + NOT_FA_AFTER, masked):
            if m.group(1) in stop:
                continue
            issues.append(_issue(text, m.start(2) - 1, "zwnj", "warn", "فاصله پیش از «%s» بعد از «ه»" % m.group(2),
                                 "نیم‌فاصله: «%s%s%s»" % (m.group(1), ZWNJ, m.group(2)), m.group(0)))

    if not only or "mixed" in only:
        offset = 0
        for line in masked.split("\n"):
            if line.lstrip().startswith("|"):  # table rows: each cell is laid out on its own
                offset += len(line) + 1
                continue
            body = re.sub(r"^\s*(?:#{1,6}\s+|[-*+>]\s+|\d+[.)]\s+)?", "", line)
            if re.match(r"[A-Za-z]", body) and re.search(FA_LETTER, body):
                issues.append(_issue(text, offset + len(line) - len(body), "mixed", "warn",
                                     "سطر فارسی که با واژه لاتین شروع می‌شود (نمایش چپ‌چین می‌شود)",
                                     "با واژه فارسی شروع کن: «کتابخانه React …»", body[:30]))
            offset += len(line) + 1

    if (not only or "ezafe" in only) and not any(d in EZAFE_MSG for d in style["disable"]):
        issues.extend(_missing_ezafe(text, masked))

    if not only or "repetition" in only:
        # Accidental doubled word: «را را»، «بزرگ بزرگ‌تر».
        for m in re.finditer(NOT_FA_BEFORE + "(" + FA_LETTER + "{2,}) " + r"\1(?:" + ZWNJ + r"?(?:تر|ترین|ها))?" + NOT_FA_AFTER, masked):
            if m.group(1) in ("کم", "آرام", "رفته", "تند", "دسته", "خرده", "گاه", "جا", "کم‌کم"):
                continue  # reduplication on purpose: «کم کم»، «آرام آرام»
            issues.append(_issue(text, m.start(), "repetition", "warn", "واژه دوبار پشت‌سرهم", "یکی را حذف کن", m.group(0)))
        offset = 0
        for para in re.split(r"(\n\s*\n)", masked):
            counts, first = {}, {}
            for m in WORD_RE.finditer(para):
                w = m.group(0).strip(ZWNJ)
                if len(w) < 3 or w in STOPWORDS:
                    continue
                counts[w] = counts.get(w, 0) + 1
                first.setdefault(w, offset + m.start())
            for w, n in counts.items():
                if n >= 3:
                    issues.append(_issue(text, first[w], "repetition", "info",
                                         "«%s» %d بار در یک بند" % (w, n),
                                         "ضمیر، اشاره یا هم‌معنا (اصطلاح فنی را عوض نکن)", w))
            offset += len(para)

    if not only or "length" in only:
        pos = 0
        for sent in SENT_SPLIT.split(masked):
            idx = masked.find(sent, pos)
            pos = idx + len(sent) if idx >= 0 else pos
            words = WORD_RE.findall(sent)
            if len(words) > MAX_SENT_WORDS:
                issues.append(_issue(text, max(idx, 0), "length", "info",
                                     "جمله %d واژه‌ای" % len(words), "بشکنش", sent[:40] + "…"))

    if not only or "spelling" in only:
        for x, y in SPELLING_PAIRS:
            px = re.compile(NOT_FA_BEFORE + re.escape(x).replace(ZWNJ, "[" + ZWNJ + " ]?"))
            py = re.compile(NOT_FA_BEFORE + re.escape(y) + r"(?!" + ZWNJ + r")")
            mx, my = list(px.finditer(masked)), list(py.finditer(masked))
            if mx and my:
                rare, common = (mx, my) if len(mx) < len(my) else (my, mx)
                word = rare[0].group(0)
                other = common[0].group(0)
                issues.append(_issue(text, rare[0].start(), "spelling", "info",
                                     "دو املای «%s» و «%s» در یک متن (%d و %d بار)" % (other, word, len(common), len(rare)),
                                     "یکی را در کل متن نگه دار", word))

    issues.sort(key=lambda i: (i["line"], i["col"]))
    return issues


def format_text(issues, path):
    if not issues:
        return "%s: موردی پیدا نشد." % path
    out = ["%s:%d:%d [%s/%s] %s ← %s   «%s»" % (path, i["line"], i["col"], i["severity"], i["category"],
                                            i["message"], i["suggestion"], i["excerpt"]) for i in issues]
    by = {}
    for i in issues:
        by[i["category"]] = by.get(i["category"], 0) + 1
    out.append("— " + "، ".join("%s: %d" % kv for kv in sorted(by.items())))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", help="text/markdown file, or - for stdin")
    ap.add_argument("--only", help="comma-separated categories: verb,cliche,zwnj,ezafe,punctuation,mixed,chars,spelling,numbers,repetition,length")
    ap.add_argument("--profile", help="house-style profile from profiles/ (its style.json adds/disables rules)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    only = set(args.only.split(",")) if args.only else None
    issues = check(text, only, args.profile)
    print(json.dumps(issues, ensure_ascii=False, indent=2) if args.json else format_text(issues, args.file))
    return 1 if any(i["severity"] == "warn" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
