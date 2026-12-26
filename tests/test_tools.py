import csv
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import lookup  # noqa: E402
import style_check  # noqa: E402
import term_check  # noqa: E402
from _common import PROFILE_POLICIES, POLICIES, REQUIRED_COLUMNS, list_domains, list_profiles, load_glossary, normalize_chars, profile_dir, term_pattern  # noqa: E402
import build_profile  # noqa: E402


def cats(text, only=None):
    return [i["category"] for i in style_check.check(text, only)]


class GlossaryFiles(unittest.TestCase):
    def test_domains_exist(self):
        self.assertTrue({"programming", "data-analysis", "seo", "marketing"} <= set(list_domains()))

    def test_csv_shape(self):
        for d in list_domains():
            path = os.path.join(ROOT, "domains", d, "glossary.csv")
            with open(path, encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                self.assertEqual(tuple(reader.fieldnames), REQUIRED_COLUMNS, d)
                for n, row in enumerate(reader, start=2):
                    self.assertEqual(len(row), len(REQUIRED_COLUMNS), "%s line %d" % (d, n))
                    self.assertTrue(row["en"] and row["fa"], "%s line %d" % (d, n))
                    self.assertIn(row["policy"], POLICIES, "%s line %d" % (d, n))

    def test_no_arabic_letters(self):
        for e in load_glossary():
            for f in [e["fa"]] + e["variants"]:
                self.assertEqual(f, normalize_chars(f), "%s: %s" % (e["en"], f))

    def test_no_variant_is_just_the_plural(self):
        for e in load_glossary():
            fa = normalize_chars(e["fa"]).replace("\u200c", "")
            for v in e["variants"]:
                self.assertNotIn(normalize_chars(v).replace("\u200c", ""), (fa + "ها", fa + "های"), (e["en"], v))

    def test_no_form_claimed_by_two_concepts(self):
        owner = {}
        for e in load_glossary():
            for f in [e["fa"], e["en"]] + e["variants"]:
                key = term_check._canonical(e, f)
                prev = owner.setdefault(key, (e["domain"], e["en"]))
                self.assertEqual(prev, (e["domain"], e["en"]), "form %r used by %s and %s" % (f, prev, e["en"]))


class Profiles(unittest.TestCase):
    def test_profile_glossaries_valid(self):
        for p in list_profiles():
            path = os.path.join(profile_dir(p), "glossary.csv")
            with open(path, encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                self.assertEqual(tuple(reader.fieldnames), REQUIRED_COLUMNS, p)
                for row in reader:
                    self.assertIn(row["policy"], PROFILE_POLICIES, (p, row["en"]))

    def test_profile_csv_is_up_to_date(self):
        for p in list_profiles():
            md = os.path.join(profile_dir(p), "DICTIONARY.md")
            if not os.path.isfile(md):
                continue
            built = build_profile.build(open(md, encoding="utf-8").read())
            with open(os.path.join(profile_dir(p), "glossary.csv"), encoding="utf-8", newline="") as fh:
                self.assertEqual(len(list(csv.DictReader(fh))), len(built),
                                 "%s: run tools/build_profile.py %s" % (p, p))

    def test_profile_overrides_domain(self):
        text = "فانل این ماه کوتاه‌تر شد."
        self.assertEqual(term_check.check(text, load_glossary()), [])
        kinds = {(i["en"], i["kind"]) for i in term_check.check(text, load_glossary(profile="example-reporting"))}
        self.assertIn(("funnel", "forbidden"), kinds)

    def test_strict_flags_consistent_forbidden_form(self):
        issues = term_check.check("محصول اول و محصول دوم.", load_glossary(profile="example-reporting"))
        self.assertEqual([i["kind"] for i in issues], ["forbidden"])
        ok = term_check.check("کالاها و کالای اصلی.", load_glossary(profile="example-reporting"))
        self.assertEqual(ok, [])

    def test_profile_style(self):
        text = "نرخ تبدیل 12% شد."
        plain = [i["message"] for i in style_check.check(text)]
        prof = [i["message"] for i in style_check.check(text, profile="example-reporting")]
        self.assertFalse(any("%" in m for m in plain))
        self.assertTrue(any("%" in m for m in prof))


class TermCheck(unittest.TestCase):
    def setUp(self):
        self.entries = load_glossary()

    def kinds(self, text):
        return {(i["en"], i["kind"]) for i in term_check.check(text, self.entries)}

    def test_consistent_text_is_clean(self):
        self.assertEqual(self.kinds("این تابع یک آرایه می‌گیرد. تابع دوم هم آرایه برمی‌گرداند."), set())

    def test_mixed_forms_flagged(self):
        self.assertIn(("function", "inconsistent"), self.kinds("این تابع را صدا بزنید. آن فانکشن خطا می‌دهد."))

    def test_english_gloss_is_allowed(self):
        self.assertEqual(self.kinds("تابع (function) یک بلوک کد است. هر تابع نام دارد."), set())

    def test_suffixes_and_zwnj_variants_match(self):
        k = self.kinds("داده‌ها را خواندیم. دیتاها ناقص بود.")
        self.assertIn(("data", "inconsistent"), k)

    def test_non_preferred_translate(self):
        self.assertIn(("correlation", "non-preferred"), self.kinds("کورلیشن مثبت بود."))

    def test_both_first_consistent_variant_ok(self):
        self.assertEqual(self.kinds("لندینگ پیج اول خوب بود و لندینگ پیج دوم بهتر."), set())

    def test_longest_match_wins(self):
        k = self.kinds("نرخ تبدیل بالا رفت.")
        self.assertNotIn(("conversion", "non-preferred"), k)
        self.assertEqual(k, set())

    def test_seo_acronym_vs_persian(self):
        self.assertIn(("click-through rate", "inconsistent"), self.kinds("نرخ کلیک بالا رفت و CTR صفحه دوم هم بهتر شد."))

    def test_ymyl_literal_translation_flagged(self):
        self.assertIn(("YMYL", "non-preferred"), self.kinds("محتوای پول شما یا زندگی شما حساس است."))

    def test_status_code_digits(self):
        self.assertIn(("301 redirect", "inconsistent"), self.kinds("ریدایرکت ۳۰۱ گذاشتیم و بعد یک ریدایرکت 301 دیگر."))

    def test_instagram_follow_not_flagged(self):
        self.assertEqual(self.kinds("پیج ما را در اینستاگرام فالو کنید."), set())

    def test_specific_term_does_not_trigger_general(self):
        k = self.kinds("سئو کلاه سفید امن است و سئو کلاه سفید جواب می‌دهد.")
        self.assertEqual(k, set())

    def test_dom_spoken_form(self):
        self.assertIn(("Document Object Model", "inconsistent"), self.kinds("DOM صفحه را تغییر می‌دهد و بعد دام دوباره رندر می‌شود."))

    def test_common_word_not_a_term(self):
        self.assertEqual(self.kinds("اشکالی ندارد که باگ را بعداً رفع کنیم."), set())

    def test_compound_word_not_split(self):
        self.assertEqual(self.kinds("این فهرست را با چک‌لیست انتشار مقایسه کنید."), set())

    def test_first_use_expansion_allowed(self):
        self.assertEqual(self.kinds("پروتکل MCP یا Model Context Protocol ابزارها را وصل می‌کند. MCP متن‌باز است."), set())

    def test_english_word_inside_product_name(self):
        self.assertEqual(self.kinds("داده در SQL Server و Data Warehouse است و سرورها کندند."), set())

    def test_english_plural_same_term(self):
        self.assertEqual(self.kinds("هر Measure و همه Measures را بنویسید."), set())

    def test_code_is_ignored(self):
        self.assertEqual(self.kinds("تابع را ببینید: `def function(): pass`"), set())


class Lookup(unittest.TestCase):
    def test_english(self):
        r = lookup.search("conversion rate", load_glossary())
        self.assertEqual(r[0]["fa"], "نرخ تبدیل")

    def test_persian_variant_exact_first(self):
        r = lookup.search("دیتابیس", load_glossary())
        self.assertEqual(r[0]["en"], "database")

    def test_zwnj_insensitive(self):
        r = lookup.search("بک لینک", load_glossary())
        self.assertEqual(r[0]["en"], "backlink")


class StyleCheck(unittest.TestCase):
    def test_verbs(self):
        self.assertIn("verb", cats("این ابزار رایگان می‌باشد."))
        self.assertIn("verb", cats("گزارش مورد بررسی قرار گرفت."))
        self.assertIn("verb", cats("کتابخانه توسط گوگل ساخته شد."))
        self.assertIn("verb", cats("ثبت‌نام نمایید."))
        self.assertIn("verb", cats("فایل حذف گردید."))

    def test_no_false_verb_hits(self):
        self.assertEqual(cats("نمودار فروش را ببینید و نماینده فروش تماس می‌گیرد.", {"verb"}), [])
        self.assertEqual(cats("گردش مالی بالا رفت و او بازگشت.", {"verb"}), [])
        self.assertEqual(cats("شاید درست باشد.", {"verb"}), [])
        self.assertEqual(cats("مشتری خودش دنبال محصول می‌گردد.", {"verb"}), [])

    def test_cliches(self):
        self.assertIn("cliche", cats("لازم به ذکر است که قیمت ثابت است."))
        self.assertIn("cliche", cats("در دنیای امروز همه آنلاین‌اند."))
        self.assertIn("cliche", cats("گاهاً خطا می‌دهد."))
        self.assertIn("cliche", cats("الگوریتم YMYL سخت‌گیر است."))
        self.assertIn("cliche", cats("لذا پیشنهاد می‌شود."))

    def test_mixed_script(self):
        self.assertIn("mixed", cats("همه Headingها را اصلاح کنید."))
        self.assertIn("mixed", cats("در Google Analytics ۴ ببینید."))
        self.assertEqual(cats("در GA4 و Python 3.12 ببینید.", {"mixed"}), [])
        self.assertEqual(cats("نرخ CTR ۵ درصد شد.", {"mixed"}), [])

    def test_layout_checks(self):
        self.assertIn("mixed", cats("API این سرویس ساده است."))
        self.assertEqual(cats("این سرویس یک API ساده دارد.", {"mixed"}), [])
        self.assertIn("mixed", cats("فروش 12 درصد بالا رفت."))
        self.assertIn("chars", cats("در مرحلة بعد."))
        self.assertIn("zwnj", cats("این نامه ام را فرستادم."))
        self.assertEqual(cats("گفت که ای کاش زودتر می‌آمد.", {"zwnj"}), [])
        self.assertEqual(cats("کار انجام شد و گزارش انجام می‌شود.", {"verb"}), [])

    def test_persian_form_not_inside_compound(self):
        self.assertIsNone(term_pattern("گیت").search("از گیت‌هاب بگیرید"))
        self.assertTrue(term_pattern("گیت").search("با گیت‌ها کار کنید"))

    def test_ezafe_forms_match_one_term(self):
        pat = term_pattern("درآمد تکرارشوندهٔ ماهانه")
        for t in ("درآمد تکرارشوندهٔ ماهانه", "درآمد تکرارشونده‌ی ماهانه", "درآمد تکرارشونده ماهانه"):
            self.assertTrue(pat.search(t), t)

    def test_glossaries_mark_ezafe(self):
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "mark_ezafe.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_report_numbers(self):
        self.assertIn("numbers", cats("فروش به 12M رسید."))
        self.assertIn("punctuation", cats("فروش · سود"))
        self.assertEqual(cats("ویدیوی 4K را دیدیم و GPT-4o را.", {"numbers"}), [])

    def test_doubled_word(self):
        self.assertIn("repetition", cats("حافظه را بزرگ بزرگ‌تر کنید."))
        self.assertEqual(cats("آرام آرام بهتر شد.", {"repetition"}), [])

    def test_spelling_pairs(self):
        self.assertIn("spelling", cats("تأیید شد. باز هم تایید شد."))
        self.assertEqual(cats("تأیید شد. باز هم تأیید شد.", {"spelling"}), [])

    def test_raw_english_verb(self):
        self.assertIn("verb", cats("محتوا را Optimize کنید."))
        self.assertIn("verb", cats("مخاطب را Engage کرده است."))
        self.assertIn("verb", cats("صفحه را Optimize کرد."))
        self.assertEqual(cats("با Python کار کنید.", {"verb"}), [])

    def test_zwnj(self):
        self.assertIn("zwnj", cats("این کار می شود."))
        self.assertIn("zwnj", cats("این کار میشود."))
        self.assertIn("zwnj", cats("کتاب ها روی میز است."))
        self.assertEqual(cats("میز و میوه و میدان و میانگین.", {"zwnj"}), [])

    def test_punctuation(self):
        self.assertIn("punctuation", cats("سلام, خوبی?"))
        self.assertIn("punctuation", cats("این \"نمونه\" است."))
        self.assertIn("punctuation", cats("سلام ، خوبی؟"))
        self.assertEqual(cats("سلام، خوبی؟ بله.", {"punctuation"}), [])

    def test_arabic_chars(self):
        self.assertIn("chars", cats("كتاب علي"))

    def test_code_skipped(self):
        self.assertEqual(cats("دستور `x = 1 ,  y` را اجرا کنید."), [])

    def test_repetition(self):
        self.assertIn("repetition", cats("محصول خوب است. محصول ارزان است. محصول سبک است."))

    def test_clean_text(self):
        clean = "این تابع یک فهرست می‌گیرد و آن را مرتب می‌کند. اگر فهرست خالی باشد، خطا می‌دهد."
        self.assertEqual(style_check.check(clean), [])


if __name__ == "__main__":
    unittest.main()


import fix as fixer  # noqa: E402


class Fix(unittest.TestCase):
    def f(self, text, **kw):
        return fixer.fix(text, **kw)

    def test_zwnj_and_chars(self):
        self.assertEqual(self.f("اين كتاب ها را می خوانم و نمیدانم."), "این کتاب‌ها را می‌خوانم و نمی‌دانم.")
        self.assertEqual(self.f("سریع تر و بزرگ ترین، نامه ام و خسته اند."), "سریع‌تر و بزرگ‌ترین، نامه‌ام و خسته‌اند.")

    def test_not_verbs_kept(self):
        self.assertEqual(self.f("میز و میوه و میزان و میلیون"), "میز و میوه و میزان و میلیون")
        self.assertEqual(self.f("پژوهش میدانی"), "پژوهش میدانی")

    def test_punctuation(self):
        self.assertEqual(self.f("خوب است , نه? \"عالی\" ..."), "خوب است، نه؟ «عالی» …")
        self.assertEqual(self.f("واقعاً؟؟ عالی!!!"), "واقعاً؟ عالی!")
        self.assertEqual(self.f("امکان … را فراهم می‌کند"), "امکان … را فراهم می‌کند")

    def test_digits(self):
        self.assertEqual(self.f("فروش 12 درصد بالا رفت."), "فروش ۱۲ درصد بالا رفت.")
        self.assertEqual(self.f("نسخه PHP 8.3 و GA4 و خطای 502 Bad Gateway"), "نسخه PHP 8.3 و GA4 و خطای 502 Bad Gateway")
        self.assertEqual(self.f("1. گام اول 3 دقیقه"), "1. گام اول ۳ دقیقه")
        self.assertEqual(self.f("به گفتهٔ (Smith, 2021) و (Lee 2020)"), "به گفتهٔ (Smith, 2021) و (Lee 2020)")
        self.assertEqual(self.f("نرخ ۳.۵ درصد"), "نرخ ۳٫۵ درصد")
        self.assertEqual(self.f("### ۴.۱. عنوان"), "### ۴.۱. عنوان")
        self.assertEqual(self.f("فروش 12 درصد", digits=False), "فروش 12 درصد")

    def test_protected_regions(self):
        text = "کد `x = 'ي'` و https://ex.com/a?b=ي\n```\nمی شود\n```\nتمام"
        self.assertEqual(self.f(text), text)
        ignored = "<!-- dehkhoda-ignore-next-line -->\nکتاب ها\nکتاب ها"
        self.assertEqual(self.f(ignored), "<!-- dehkhoda-ignore-next-line -->\nکتاب ها\nکتاب‌ها")

    def test_latin_plural(self):
        self.assertEqual(self.f("همه KPI ها"), "همه KPIها")

    def test_ezafe_options(self):
        self.assertEqual(self.f("نسخه‌ی جدید و خانه ی ما"), "نسخه‌ی جدید و خانه ی ما")
        self.assertEqual(self.f("نسخه‌ی جدید و خانه ی ما", ezafe="hamza"), "نسخهٔ جدید و خانهٔ ما")
        self.assertEqual(self.f("تأمین‌کننده‌ی اصلی", ezafe="hamza"), "تأمین‌کنندهٔ اصلی")

    def test_bidi(self):
        self.assertEqual(self.f("React برای رابط کاربری است.", bidi=True), "\u200fReact برای رابط کاربری است.")

    def test_idempotent_on_corpus(self):
        sys.path.insert(0, os.path.join(ROOT, "benchmark"))
        import corpus
        for item in corpus.split():
            once = self.f(item["broken"])
            self.assertEqual(self.f(once), once, item["broken"])
            self.assertEqual(self.f(item["clean"]), item["clean"], item["clean"])


class EnglishLines(unittest.TestCase):
    def test_digits_stay_latin_on_an_english_line_that_quotes_persian(self):
        line = "| 2 | **Introduction** («مقدمه»): what the report says | all 3 are present |"
        self.assertEqual(fixer.fix(line), line)
        self.assertEqual(fixer.fix("نسخه 3 از React آمد."), "نسخه ۳ از React آمد.")


class IgnoreMarkers(unittest.TestCase):
    def test_style_check_skips_ignored(self):
        text = "<!-- dehkhoda-ignore-start -->\nاین می‌باشد.\n<!-- dehkhoda-ignore-end -->\nآن می‌باشد."
        self.assertEqual(len([i for i in style_check.check(text) if i["category"] == "verb"]), 1)


import spell_check  # noqa: E402
import _words  # noqa: E402


class Spell(unittest.TestCase):
    def words(self, text):
        return [(i["word"], i["severity"]) for i in spell_check.check(text)]

    def test_typos_found(self):
        found = dict(self.words("از این روش اسنفاده کردیم و خوبب بود."))
        self.assertEqual(found.get("اسنفاده"), "warn")
        self.assertIn("خوبب", found)
        self.assertEqual(_words.suggest("اسنفاده")[0], "استفاده")

    def test_inflections_known(self):
        text = ("کتاب‌هایشان بزرگ‌ترین بود و نمی‌نویسند و نیاورد و باشند و واقعاً و خریداران "
                "دنبالش اینجاست بی‌کیفیت بازنشر")
        self.assertEqual(self.words(text), [])

    def test_glossary_and_extra_known(self):
        self.assertEqual(self.words("ایجنت و کش‌بک و سوکت و دواپس"), [])

    def test_code_ignored(self):
        self.assertEqual(self.words("دستور `اسنفاده` را ببین"), [])


class Ezafe(unittest.TestCase):
    def test_missing_ezafe(self):
        self.assertIn("ezafe", cats("نسخه جدید را نصب کنید."))
        self.assertEqual(cats("نسخهٔ جدید را نصب کنید.", {"ezafe"}), [])
        self.assertEqual(cats("دو دقیقه صبر کنید و دوباره امتحان کنید.", {"ezafe"}), [])
        self.assertEqual(cats("گزارش روزانه اجرا می‌شود.", {"ezafe"}), [])

    def test_profile_can_disable(self):
        issues = style_check.check("نسخه جدید را نصب کنید.", {"ezafe"}, "iranian-ecommerce-reporting")
        self.assertEqual(issues, [])


import check_file  # noqa: E402
import tempfile  # noqa: E402
import zipfile  # noqa: E402

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def make_docx(path, body, styles=""):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", '<?xml version="1.0"?><w:document %s><w:body>%s'
                   '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:docGrid w:linePitch="360"/></w:sectPr>'
                   '</w:body></w:document>' % (W, body))
        z.writestr("word/styles.xml", '<?xml version="1.0"?><w:styles %s>%s</w:styles>' % (W, styles))


class CheckFile(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def test_docx_fix_roundtrip(self):
        path = os.path.join(self.dir, "a.docx")
        body = ('<w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="both"/></w:pPr>'
                '<w:r><w:rPr><w:b/><w:lang w:val="en-US"/></w:rPr><w:t>فروش ۱۲٪ بالا رفت.</w:t></w:r></w:p>'
                '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/></w:tblPr><w:tr><w:tc><w:p><w:r><w:t>دسته</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')
        make_docx(path, body)
        rep, out = check_file.check_docx(path, fix=True, font="Vazirmatn")
        self.assertTrue(any(s == "warn" for s, _, _ in rep.items))
        doc = out["word/document.xml"]
        # elements inserted in schema order
        self.assertIn('<w:pPr><w:bidi/><w:spacing', doc)
        self.assertIn('<w:rPr><w:b/><w:rtl/><w:lang', doc)
        self.assertIn('<w:bidiVisual/><w:tblW', doc)
        self.assertIn('<w:bidi/><w:docGrid', doc)
        self.assertIn('w:cs="Vazirmatn"', out["word/styles.xml"])
        fixed = os.path.join(self.dir, "b.docx")
        check_file.write_zip(path, fixed, out)
        rep2, _ = check_file.check_docx(fixed)
        self.assertEqual([i for i in rep2.items if i[0] == "warn"], [])

    def test_pptx_fix(self):
        path = os.path.join(self.dir, "a.pptx")
        slide = ('<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
                 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:p><a:pPr algn="l"/>'
                 '<a:r><a:rPr lang="en-US"/><a:t>فروش بالا رفت</a:t></a:r></a:p></p:sld>')
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("ppt/slides/slide1.xml", slide)
        rep, out = check_file.check_pptx(path, fix=True, font="Vazirmatn")
        xml = out["ppt/slides/slide1.xml"]
        self.assertIn('<a:pPr rtl="1" algn="l"/>', xml)
        self.assertIn('<a:cs typeface="Vazirmatn"/>', xml)

    def test_html(self):
        path = os.path.join(self.dir, "a.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write('<html><body style="letter-spacing:2px">این یک صفحهٔ فارسی است با متن کافی.</body></html>')
        msgs = " ".join(m for _, _, m in check_file.check_html(path).items)
        self.assertIn('dir="rtl"', msgs)
        self.assertIn("letter-spacing", msgs)


import json  # noqa: E402
import re  # noqa: E402
import _render  # noqa: E402
import make_deck  # noqa: E402
import make_report  # noqa: E402


def example(name):
    with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as fh:
        return json.load(fh)


class Render(unittest.TestCase):
    def test_examples_have_no_warnings(self):
        self.assertEqual(_render.validate_deck(example("deck.json")), [])
        self.assertEqual(_render.validate_deck(example("components.json")), [])
        self.assertEqual(_render.validate_report(example("report.json")), [])

    def test_every_component_is_demonstrated(self):
        used = set()
        for name in ("deck.json", "components.json"):
            for s in example(name)["slides"]:
                used.update(b["type"] for b in _render.walk(s["blocks"]))
        self.assertEqual(set(_render.COMPONENTS) - used - {"reading", "text", "bullets"}, set())

    def test_deck_builds_rtl_html(self):
        html = _render.page("t", make_deck.build(example("deck.json")), "is-deck", embed_fonts=False)
        self.assertIn('<html lang="fa" dir="rtl">', html)
        self.assertEqual(html.count('class="slide'), 8)
        self.assertIn("۳٬۸۰۰", html)

    def test_new_components_render(self):
        html = make_deck.build(example("components.json"))
        for cls in ("flow", "gantt", "hm-c", "ck-done", "tml", "wf-up", "sl-up", "line prev", "opt", "tk-s"):
            self.assertIn(cls, html, cls)
        self.assertEqual(len(_render.COMPONENTS), 40)

    def test_title_must_be_a_claim(self):
        self.assertFalse(_render.is_claim("تحلیل فروش آبان"))
        self.assertFalse(_render.is_claim("نتایج"))
        self.assertTrue(_render.is_claim("افت فروش فقط در موبایل است"))
        self.assertTrue(_render.is_claim("سه چیز یاد گرفتیم که برنامه را عوض می‌کند"))
        self.assertTrue(_render.is_claim("چرا فروش آبان کمتر از هدف شد؟"))

    def test_report_without_conclusion_warns(self):
        spec = example("report.json")
        spec.pop("closing_summary")
        spec["summary"].pop("recommendation")
        spec["sections"][0].pop("takeaway")
        spec["sections"][0]["title"] = "تحلیل فروش"
        warnings = " ".join(_render.validate_report(spec))
        for word in ("جمع‌بندی", "توصیه", "پس", "انتزاعی"):
            self.assertIn(word, warnings)

    def test_report_structure_rules(self):
        spec = example("report.json")
        for key in ("subtitle", "team", "author", "date"):
            spec.pop(key)
        spec["introduction"].pop("sources")
        chart = spec["sections"][1]["blocks"][0]
        chart.pop("caption")
        spec["sections"][0]["blocks"][-1].pop("intro")
        spec["sections"][0]["blocks"][-1].pop("summary")
        spec["sections"][1]["blocks"].pop(1)            # the paragraph that cites the chart
        warnings = " ".join(_render.validate_report(_render.prepare_report(spec)))
        for word in ("زیرعنوان", "تیم", "نویسنده", "تاریخ", "منابع داده", "زیرنویس", "ارجاع داده نشده", "شرح یا جمع‌بندی"):
            self.assertIn(word, warnings, word)

    def test_long_heading_warns_and_sections_are_numbered(self):
        spec = example("report.json")
        spec["sections"][0]["id"] = "first"
        spec["closing_summary"][0] += " {ref:first}"
        spec["sections"][1]["title"] = "افت نرخ تبدیل فقط در موبایل و فقط در گام پرداخت دیده می‌شود و از روز انتشار صفحهٔ تازه شروع شده است"
        spec = _render.prepare_report(spec)
        self.assertIn("تیتر بلند است", " ".join(_render.validate_report(spec)))
        html = make_report.build(spec)
        self.assertIn('<span class="no">۲</span>', html)
        self.assertIn("بخش ۱", html)

    def test_report_text_is_13px_and_fills_are_tinted(self):
        css = open(os.path.join(ROOT, "tools", "render.css"), encoding="utf-8").read()
        rule = re.search(r"\.report\{[^}]*\}", css).group(0)
        self.assertIn("font-size:13px", rule)
        self.assertIn("--fill:color-mix(in srgb,var(--accent)", css)
        self.assertIn("@page{size:A4", css)
        self.assertNotIn(".report section{break-inside:avoid}", css)

    def test_figures_are_numbered_and_references_resolve(self):
        spec = _render.prepare_report(example("report.json"))
        self.assertEqual(_render.validate_report(spec), [])
        html = make_report.build(spec)
        self.assertIn("شکل ۱:", html)
        self.assertIn("شکل ۲:", html)
        self.assertIn("فهرست مطالب", html)
        self.assertNotIn("{ref:", html)
        self.assertNotIn("ارجاع نامعلوم", html)
        self.assertLess(html.index('class="toc"'), html.index('id="intro"'))

    def test_docx_report_has_cover_toc_captions_and_rtl(self):
        import tempfile, zipfile
        import make_docx
        make_docx.chart_png = lambda block, theme=None: None      # no browser needed in tests
        spec = _render.prepare_report(example("report.json"))
        out = os.path.join(tempfile.mkdtemp(), "r.docx")
        make_docx.write(make_docx.build(spec), out)
        with zipfile.ZipFile(out) as z:
            doc = z.read("word/document.xml").decode("utf-8")
            self.assertIn("updateFields", z.read("word/settings.xml").decode("utf-8"))
        for piece in ('w:pStyle w:val="Title"', 'w:pStyle w:val="Subtitle"', "TOC \\o", "فهرست مطالب", "مقدمه",
                      'w:pStyle w:val="Caption"', "شکل ۱: ", "جمع‌بندی", "<w:bidi/>", "<w:bidiVisual/>"):
            self.assertIn(piece, doc, piece)
        self.assertEqual(check_file.check_docx(out)[0].items, [])

    def test_deck_data_without_message_warns(self):
        spec = {"slides": [{"title": "فروش آبان کمتر از هدف شد", "blocks": [{"type": "bars", "labels": ["الف"], "values": [1]}]}]}
        self.assertTrue(any("پیام" in w for w in _render.validate_deck(spec)))

    def test_text_is_fixed_and_numbers_are_persian(self):
        self.assertEqual(_render.t("اين كتاب ها"), "این کتاب‌ها")
        self.assertEqual(_render.fnum(3800), "۳٬۸۰۰")
        self.assertEqual(_render.fnum(2.4), "۲٫۴")
        self.assertEqual(_render.fnum(None), "—")

    def test_status_from_value_and_target(self):
        self.assertEqual(_render.status_of(61, 60), "good")
        self.assertEqual(_render.status_of(1.9, 2.4), "bad")
        self.assertEqual(_render.status_of(2.4, 2.5, higher_is_better=False), "good")
        self.assertEqual(_render.status_of(None, 5), "none")

    def test_commands_point_to_existing_modes(self):
        import glob
        cmds = glob.glob(os.path.join(ROOT, "commands", "*.md"))
        self.assertEqual(len(cmds), 4)
        for c in cmds:
            mode = re.search(r"modes/([\w-]+\.md)", open(c, encoding="utf-8").read()).group(1)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, "modes", mode)), mode)
