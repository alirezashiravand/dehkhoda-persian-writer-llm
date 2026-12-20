# واژه‌نامه گزارش‌نویسی فارسی — Persian Reporting Dictionary

Version 2.0 | 2026-12-13 | 271 approved and 59 proposed terms.

This file is the standard for every Persian (RTL) deck, report and dashboard. Copy it into a new project and point the project's CLAUDE.md to it («All Persian text follows DICTIONARY.md»).

To add or change a term, open an issue or pull request in this repository instead of editing a project copy, so every project stays on the same version.

## How to use the word list

1. Write Persian prose with the **Persian** column. An English word standing alone in a Persian sentence is a mistake.
2. Translate a fixed compound (e.g. `force discount`, `product participation`, `Product FORCE`) as a whole, never word by word.
3. Words after **not:** are forbidden variants, even when they are good Persian. The full list is in [Do not use](#do-not-use).
4. Terms in [Allowed English](#allowed-english) may stay in Latin script, but every one you use must appear in the deliverable's glossary with the definition given there.
5. ⚠ marks a **proposed** term. It is the expected form but not yet approved: use it, and flag it if it seems wrong.
6. Use the exact [glossary definitions](#glossary-definitions) so every deliverable defines a term the same way.

### Keep in English (never translate)

1. Glossary term headings: the English heading stays and the Persian goes in parentheses — «CORE (حضور محوری)».
2. Enum chips that mirror a literal data value, shown as compact badges: `P:FORCE`, `D:TEST`, `FORCE` / `CONTROLLED` / `TEST` / `NONE` as pressure levels, `NOT_APPLICABLE`, `PROXY_ONLY`. In Persian prose and headers use the labels in the Status section instead.
3. Code and schema identifiers: CamelCase, no spaces or arrow notation — `RecordedDiscountShare`, `ExecutionTier`, `Payment→CartClose`.
4. 2-letter category codes (MO, JW, LA …) and brand or model names (iPhone, PS5), each in an LTR-isolated span.
5. HTML comments, CSS class names and attribute values. They are code, not visible text.

## Writing rules

These matter as much as the word list: most past corrections were about style, numbers and layout, not vocabulary.

### Numbers

- Persian digits everywhere (۰–۹), including percentages and numbers inside English tokens in Persian text.
- `٫` is the decimal mark and `٬` the thousands mark.
- Percent is always `٪`: never `%`, and never the word «درصد» in tables or dashboards.
- The sign goes after the number: «۹٪−», «۶٪+». In HTML wrap the value in `<bdi dir="rtl">`.
- Use short forms in headlines (۸۹۹ هزار, ۱٫۲ میلیارد), never k / M / B in Persian text.
- Never round a decision threshold: ۸۹۹ هزار ≠ ۹۰۰ هزار.
- State the unit once, in a footnote: «ارقام به میلیارد تومان». Do not repeat it in every cell.
- Money is in **toman**. Source tables are in Rial: divide by 10.
- Ranges in prose use «تا» (۵ تا ۱۵٪), never «/» or «-». Drop ranges and intervals from tables when they confuse readers.

### Dates

- Jalali dates only, with month names (۱۵ آبان ۱۴۰۵), never Gregorian.
- A deck's date line names the month the analysis was done, and the same line is the footer on every slide.

### Typography

- Use ZWNJ (نیم‌فاصله) correctly: پروداکت‌ها، فروشگاه‌ها، بلک‌فرایدی.
- No tanwin (ـاً): write «معمولا»، «بعدا».
- Persian ی and ک only, never Arabic ي / ك.
- Separator is «|», never «·» (it reads like the Persian zero).
- Font: Vazirmatn embedded as base64 `@font-face` (Regular / Medium / Bold), fallback `"Vazirmatn", "Tahoma", "Arial", sans-serif`. Charts and PDFs use the same font.
- HTML root: `<html lang="fa" dir="rtl">`.
- Isolate codes and English tokens (`<bdi>` or an LTR span) so they do not break the line order.
- English card or glossary titles come first, then the Persian in parentheses: «CORE (حضور محوری)».
- In tables with RTL headers, right-align English text too.
- Never put a long ENUM token inside a Persian text box; use its Persian label.
- Deck navigation: ← = next, → = previous.

### Style

- The audience is non-technical managers. Write simple, plain Persian.
- One actionable headline per slide, written as a full sentence.
- Every deliverable stands alone: never mention earlier versions, corrections or the project's history.
- No defensive or meta caveats, and no team or owner lists.
- Define every piece of jargon (see the glossary definitions below).
- Use the past tense for method steps that are done.
- Keep labels short and parallel.
- Start caveats with «احتیاط:» and notes with «نکته:».
- An executive summary must make sense on its own. One topic per report.
- Use the same term for the same concept on every slide and page.

### Deliverable shapes

- **Deck:** write a wireframe (.md, English + Persian) first, with `{placeholders}` for numbers. Then build, take screenshots and check the visible text against this file. Charts by default, white backgrounds, grey message box at the bottom of the slide, glossary at the end with headings «English (فارسی)».
- **Dashboard:** a single offline HTML file. Persian RTL UI (English only for internal analyst tools). Keep all visible strings in one `TEXT` dict. Use `fa-IR` number formatting, pagination instead of scrolling, a «راهنما» box at the top, and status labels as plain sentences that end with an action. CSV export includes a BOM.
- **Report:** a title phrased as a question, a metadata line (date, currency), then خلاصه مدیریتی, method (prose, no formulas), details, what-if, caveats, and attached files.
- **Scope:** when editing, change only what was asked and keep everything else identical.

## Vocabulary

### Core analysis terms

| English | Persian | Notes |
|---|---|---|
| product | پروداکت | forms: پروداکت‌ها / پروداکت‌های; catalogue product; not: «محصول»، «محصولات»، «Product» |
| item (unit sold) | کالا | forms: کالاها; a sold unit or line item (NetItem; items sold); «آیتم» allowed only in fixed phrases: «ارزش هر آیتم» and «آیتم گپ» |
| category | کتگوری | forms: کتگوری‌ها / کتگوری‌های; not: «دسته‌بندی»، «Category»; «دسته» is also forbidden when it means a category |
| category L1 / L2 | کتگوری سطح ۱ / کتگوری سطح ۲ | not: «زیردسته» |
| discount | تخفیف |  |
| banner | بنر | forms: بنرها |
| landing | لندینگ | forms: لندینگ‌ها / لندینگ‌های |
| force (as a verb) | اعمال | prose action only — not the FORCE enum |
| force discount | اعمال تخفیف | fixed compound |
| test | تست | forms: تست‌ها; prose — not the TEST tier or level enum |
| mechanism | مکانیزم | forms: مکانیزم‌ها |
| product participation | مشارکت پروداکت | fixed compound |
| product-led | پروداکت‌محور | fixed compound; not: «محصول‌محور» |
| discount-led | تخفیف‌محور | fixed compound |
| volume-led | حجم‌محور | growth type |
| breadth-led | تنوع‌محور | growth type; not: «Breadth-led» |
| depth-led | عمق‌محور | growth type; not: «Depth-led» |
| both (dual lever) | اهرم دوگانه | not: «Both» |
| lever | اهرم | forms: اهرم‌ها |
| hero product | پروداکت اصلی | forms: پروداکت‌های اصلی; glossary heading «Hero Product» may stay English |
| assortment | تنوع | not: «Assortment» |
| proxy | عدد تقریبی | after «عدد» write just «تقریبی» (no «عدد عدد») |

### Campaigns and calendar

| English | Persian | Notes |
|---|---|---|
| Pay Day | پی دی | prose; written with an ordinary space; not: «پی‌دی»، «Pay Day»; Pay Day is the first-of-month campaign. Customer-facing name: «حراج سرماه» |
| first-of-month campaign | کمپین اول ماه | = Pay Day; never call Pay Day «کمپین آخر ماه» |
| end of month (EoM) | آخر ماه | the EoM campaign or period; not: «EoM» |
| last week of month (LW) | هفته آخر ماه | not: «LW» |
| mid-month | میانه ماه | baseline period in EoM analysis |
| first week of month (W1) | هفته اول ماه | not: «W1» |
| Back to School (BTS) | بک تو اسکول | prose; BTS allowed only as a compact badge; not: «بازگشت به مدرسه»، «Back to School» |
| Black Friday | بلک‌فرایدی | not: «بلک فرایدی»، «Black Friday» |
| summer festival | جشنواره تابستانی |  |
| campaign | کمپین | forms: کمپین‌ها; «جشنواره» only inside a festival's own name |
| Yalda ⚠ | یلدا |  |
| Nowruz ⚠ | نوروز |  |
| early access (D0) ⚠ | دسترسی زودهنگام |  |
| campaign start day ⚠ | روز آغاز کمپین |  |
| last campaign day ⚠ | روز پایانی کمپین |  |
| target | تارگت | forms: تارگت‌ها; campaign team's sales or order targets; not: «هدف»، «برنامه»، «Target»; also in status labels: «عقب‌تر از تارگت» |

### Metrics and KPIs

| English | Persian | Notes |
|---|---|---|
| `PC2` | حاشیه سود PC2 | not: «سود خالص (PC2)»، «سود عملیاتی»، «حاشیه اقتصادی»، «کف سود PC2» |
| `PC2 floor` | کف حاشیه سود PC2 | not: «کف سود PC2» |
| net profit | سود خالص | derived net figures only (e.g. PC2 of extra orders − free-shipping cost − pull-forward loss); never a synonym for PC2 |
| `AOV` | ارزش هر سفارش (AOV) |  |
| `ASP` | سطح قیمت (ASP) |  |
| `AIV` ⚠ | میانگین ارزش هر کالا (AIV) |  |
| items sold | تعداد کالای فروخته‌شده |  |
| conversion rate (CR) | نرخ تبدیل | not: «کانورژن»، «Conversion» |
| session | سشن | forms: سشن‌ها; not: «Session» |
| traffic ⚠ | ترافیک | loose prose only; say traffic not website traffic (includes the app); not: «ترافیک وبسایت» |
| product view | بازدید پروداکت | forms: بازدیدها |
| add to cart (ATC) | افزودن به سبد | not: «ATC»، «Add to Cart» |
| add-to-cart rate | نرخ افزودن به سبد |  |
| funnel | فانل | not: «قیف»، «قیف خرید»، «قیف فروش»، «Funnel» |
| funnel step | مرحله فانل | not: «مرحله قیف» |
| Discount Intensity | شدت تخفیف | the % metric — not Discount Pressure |
| recorded discount | تخفیف ثبت‌شده |  |
| uplift | آپلیفت | % change vs ordinary days; not: «Uplift»، «اثر افزایشی» |
| incremental / extra orders | سفارش اضافه | forms: سفارش‌های اضافه |
| `pull-forward` ⚠ | خرید جلوافتاده | noun; the verb form «جلو انداختن خرید» is also fine; not: «جلو افتادن خرید»، «Pull-forward»، «Pull Forward» |
| break-even | نقطه سربه‌سر |  |
| share | سهم |  |
| cost per order | هزینه هر سفارش |  |
| cost per new customer | هزینه به ازای هر مشتری جدید |  |
| free-shipping cost | هزینه ارسال رایگان | not: «درآمد شیپینگ از دست‌رفته»، «هزینه ارسال رایگان تحمیل‌شده»; shipping fees are not a revenue stream |
| total shipping fees not paid by customers | کل هزینه ارسال پرداخت‌نشده توسط مشتری | not: «کل هزینه ارسال بخشیده‌شده»، «کل هزینه بخشیده‌شده» |
| eligible orders (above threshold) | سفارش بالای کف | table header: «تعداد بالای کف»; not: «سفارش واجد شرایط»، «سهم واجد شرایط» |
| range backed by historical data | پشتوانه داده‌های تاریخی | not: «محدوده پشتیبانی‌شده» |
| percentage point | واحد درصد | not: «pp» |
| index (normal day = 100) | شاخص |  |
| expected sales (counterfactual) | فروش مورد انتظار |  |
| actual | واقعی |  |
| estimate ⚠ | برآورد | not: «تخمین» |
| forecast ⚠ | پیش‌بینی |  |
| `ROI` ⚠ | بازده هزینه (ROI) |  |
| `CTR` ⚠ | نرخ کلیک (CTR) |  |
| impression ⚠ | نمایش | not: «ایمپرشن» |
| `CPC` ⚠ | هزینه هر کلیک (CPC) |  |
| retention ⚠ | ماندگاری مشتری |  |
| churn ⚠ | ریزش مشتری |  |

### E-commerce entities

| English | Persian | Notes |
|---|---|---|
| membership subscription | اشتراک ویژه | a paid membership (free shipping, extra discounts); in titles use the programme's own name |
| non-subscribers | کاربران بدون اشتراک | not: «کاربران غیراشتراکی» |
| order | سفارش | forms: سفارش‌ها; not: «اوردر»، «Order» |
| shipment | مرسوله | forms: مرسوله‌ها |
| basket | سبد |  |
| cart | سبد خرید |  |
| threshold | کف سفارش | minimum basket for free shipping; long form «کف مبلغ سفارش»; not: «کف درخواست اولیه»; never round a decision threshold (۸۹۹ هزار ≠ ۹۰۰ هزار) |
| free shipping | ارسال رایگان |  |
| shipping | شیپینگ | «ارسال» when it means delivery or the fee |
| shipping fee | هزینه ارسال |  |
| 3-hour delivery ⚠ | ارسال ۳ ساعته | not: «ارسال سه ساعته» |
| seller-shipped (SBS) | ارسال توسط فروشنده | SBS may stay as a code |
| seller ⚠ | فروشنده | forms: فروشنده‌ها; not: «سلر» |
| customer ⚠ | مشتری | forms: مشتریان; someone who places orders; not: «خریدار»، «خریداران» |
| user ⚠ | کاربر | forms: کاربران; site/app users and segments (کاربران بدون اشتراک); not: «یوزر» |
| new customer | مشتری جدید | forms: مشتریان جدید |
| existing customer | مشتری فعلی | forms: مشتریان فعلی; not: «مشتری قدیمی» |
| reactivated customer ⚠ | مشتری بازگشتی |  |
| frequent buyer | مشتری پرتکرار |  |
| Retail (business type) | ریتیل | not: «Retail» |
| Marketplace | مارکت‌پلیس | not: «مارکت پلیس»، «Marketplace» |
| Mix (business type) ⚠ | ترکیبی |  |
| markdown | کاهش قیمت | not: «Markdown» |
| return | مرجوعی |  |
| cancellation | لغو |  |
| `BNPL` | اعتبار خرید (BNPL) | first use «اعتبار خرید (BNPL)» then BNPL; not: «خرید اعتباری (BNPL)» |
| other credit | اعتبارهای دیگر |  |
| in-house wallet | کیف پول | the store's own payment and credit service |
| province | استان | forms: استان‌ها |
| provincial capital | مرکز استان | forms: مراکز استان |
| whole province | کل استان |  |
| price bucket ⚠ | باکت قیمتی |  |
| stock ⚠ | موجودی | not: «Stock» |
| out of stock (OOS) ⚠ | ناموجود | not: «OOS» |
| search ⚠ | جستجو | not: «Search» |
| search query ⚠ | عبارت جستجو | not: «Query» |
| site / app | سایت / اپلیکیشن |  |

### Marketing channels, touchpoints and mechanisms

| English | Persian | Notes |
|---|---|---|
| push notification | نوتیفیکیشن | the eCRM channel — «پوش» means FORCE; not: «پوش (as a channel)» |
| SMS | پیامک |  |
| email | ایمیل |  |
| affiliate | افیلیت | not: «Affiliate» |
| ads | تبلیغات | not: «Ads» |
| partnership | پارتنرشیپ | not: «Partnership» |
| all paid channels | همه کانال‌های پولی |  |
| channel ⚠ | کانال | forms: کانال‌ها |
| sub-channel ⚠ | ساب‌چنل | not: «ساب چنل» |
| content magazine ⚠ | مجله | the store's editorial blog |
| direct ⚠ | مستقیم |  |
| organic ⚠ | ارگانیک |  |
| social ⚠ | سوشال |  |
| influencer ⚠ | اینفلوئنسر |  |
| touchpoint ⚠ | تاچ‌پوینت |  |
| attribution | اتریبیوشن |  |
| voucher | ووچر | forms: ووچرها; internal jargon; not: «وچر»، «واچر»، «Voucher» |
| discount code (customer-facing) | کد تخفیف | only when the customer sees the code |
| cashback | کش‌بک |  |
| deal | دیل |  |
| Deal of the Day (DoD) | پیشنهاد روز | DoD may stay as a chip |
| special offer / flash deal | پیشنهاد ویژه | not: «Deal»، «Flash deal» |
| Retail special offer | پیشنهاد ویژهٔ ریتیل |  |
| Marketplace special offer | پیشنهاد ویژهٔ مارکت‌پلیس |  |
| custom special offer | پیشنهاد ویژهٔ سفارشی | not: «Custom» |
| `Retail Discount` | تخفیف هدفمند (Retail Discount) |  |
| billboard | بیلبورد |  |
| pilot | پایلوت |  |
| incentive | اینسنتیو |  |

### Analytics and statistics

| English | Persian | Notes |
|---|---|---|
| baseline | مبنا | «روزهای عادی» when it means the ordinary-day baseline |
| ordinary days / normal day | روزهای عادی | forms: روز عادی |
| control group ⚠ | گروه کنترل | never use subscribers as a control group |
| `holdout` ⚠ | گروه بدون کمپین (Holdout) |  |
| placebo | دارونما | only in «آزمون دارونما» |
| confidence | اطمینان | not: «Confidence»، «اعتماد» |
| uncertainty | عدم قطعیت |  |
| confidence interval (95%) ⚠ | بازه اطمینان ۹۵٪ | not: «حدود اطمینان» |
| uncertainty range (P10–P90) | بازه عدم قطعیت |  |
| `pessimistic scenario (P10)` | سناریوی بدبینانه (P10) |  |
| base scenario | سناریوی پایه | chart labels may shorten to «مبنا» |
| optimistic scenario | سناریوی خوش‌بینانه |  |
| scenario | سناریو | forms: سناریوها |
| statistically significant | قابل اتکا | not: «معنادار»، «Significant» |
| benchmark | بنچمارک | not: «Benchmark» |
| median | میانه |  |
| percentile | صدک |  |
| quartile | چارک |  |
| average | میانگین |  |
| correlation ⚠ | همبستگی |  |
| cohort ⚠ | کوهورت | forms: کوهورت‌ها |
| trend ⚠ | روند |  |
| seasonality ⚠ | فصلی بودن |  |
| outlier ⚠ | داده پرت |  |
| substitution ⚠ | جایگزینی |  |
| purchase intent | قصد خرید | not: «Intent» |
| evidence | شواهد |  |
| `reference / check (chart series)` | مبنا / کنترل |  |
| `data correction` | اصلاح داده |  |
| `new evidence` | شواهد جدید |  |
| `method change` | تغییر روش |  |
| `supports / contradicts` | هم‌راستا / تناقض | BTS compatibility |

### Status, tier and enum labels

| English | Persian | Notes |
|---|---|---|
| Execution Tier | لایه اجرا | not: «سطح اجرا» |
| `CORE` | حضور محوری | ExecutionTier display name; not: «مشارکت محوری» |
| `CONTROLLED SCALE` | حضور کنترل‌شده | ExecutionTier display name; not: «مشارکت کنترل‌شده» |
| `TEST (tier)` | حضور آزمایشی | only when TEST is the ExecutionTier; not: «مشارکت آزمایشی» |
| `HOLD` | توقف حضور | ExecutionTier display name; not: «توقف مشارکت» |
| `High execution confidence` | اطمینان اجرایی بالا |  |
| `Positive evidence but not certain` | شواهد مثبت اما بدون قطعیت |  |
| `Promising evidence for a limited run` | شواهد امیدوارکننده برای اجرای محدود |  |
| `Insufficient or conflicting evidence` | شواهد ناکافی یا متناقض |  |
| Product Pressure | فشار پروداکت |  |
| Discount Pressure | فشار تخفیف | not: «شدت تخفیف (for pressure)» |
| `Product FORCE` | پوش پروداکت | not: «اهرم پروداکت» |
| `Product CONTROLLED` | پوش کنترل‌شده پروداکت |  |
| `Product TEST` | تست پوش پروداکت |  |
| `Product NONE` | بدون پوش پروداکت |  |
| `Discount FORCE` | پوش تخفیف | not: «اهرم تخفیف» |
| `Discount CONTROLLED` | تخفیف کنترل‌شده |  |
| `Discount TEST` | تست تخفیف |  |
| `Discount NONE` | بدون تخفیف |  |
| `RECOMMENDED` | پیشنهاد اجرایی | Discount Intensity recommendation status |
| `TEST_RANGE` | پیشنهاد آزمایشی | not: «پیشنهاد برای آزمایش» |
| `NO_RECOMMENDATION` | بدون پیشنهاد عددی |  |
| `LOW (confidence)` | اطمینان پایین |  |
| `MEDIUM (confidence)` | اطمینان متوسط |  |
| `HIGH (confidence)` | اطمینان بالا |  |
| `MIXED (confidence)` | متفاوت؛ روی هر کارت آمده است |  |
| `USE` | از این مکانیزم استفاده شود |  |
| `TARGETED_TEST` | تست محدود و هدفمند |  |
| `DO_NOT_FORCE` | تخفیف مجاز؛ مکانیزم خاص اجباری نیست |  |
| `NO_CLEAR_WINNER` | هیچ مکانیزمی به‌وضوح بهتر نیست |  |
| `CONFLICT` ⚠ | تناقض شواهد |  |
| `DISAGREE` ⚠ | ناهم‌جهت با پی دی مبنا |  |
| `LOW VAR` | تنوع کم تخفیف |  |
| `DEGRADED` ⚠ | ضعیف‌تر از حالت عادی |  |
| `Strong product participation` | مشارکت پروداکت قوی |  |
| `Moderate product participation` | مشارکت پروداکت متوسط |  |
| `Weak product participation` | مشارکت پروداکت ضعیف |  |
| `STRONG_POSITIVE (intent)` | تخفیف قصد خرید را به‌وضوح بالا می‌برد |  |
| `MODERATE_POSITIVE (intent)` | تخفیف معمولا قصد خرید را بالا می‌برد |  |
| `INCONCLUSIVE (intent)` | رابطه تخفیف و قصد خرید روشن نیست |  |
| `MODERATE_NEGATIVE (intent)` | تخفیف بیشتر معمولا قصد خرید را بالا نمی‌برد |  |
| `STRONG_NEGATIVE (intent)` | تخفیف بیشتر قصد خرید را بالا نمی‌برد |  |
| `Launch` | اجرا |  |
| `Launch · break-even` | اجرا \| سربه‌سر | «·» renders like Persian zero — use «\|» |
| `Launch · loss-making` | اجرا \| زیان‌ده |  |
| `Optional (pilot)` | اختیاری (پایلوت) |  |
| `Do not launch` | عدم اجرا |  |
| `Final (short-tail status)` | نهایی |  |
| `Signs of decline` | نشانه‌های افت |  |
| `Signs of growth` | نشانه‌های رشد |  |
| `recent sales drop (flag)` | افت فروش اخیر |  |
| `BTS-theme dependent (flag)` ⚠ | وابسته به تم بک تو اسکول | not: «وابسته به تم BTS» |
| `growing (flag)` | رو به رشد |  |
| `last year's season best-seller (flag)` | پرفروش فصل پارسال |  |
| `On track` ⚠ | مطابق برنامه | ≤5% short of target |
| `At risk` ⚠ | در معرض خطر | 5–15% short |
| `Behind` ⚠ | عقب‌تر از تارگت | >15% short; not: «عقب‌تر از هدف» |
| `Declining / Stable / Growing` ⚠ | رو به افت / ثابت / رو به رشد |  |

### Verticals

| English | Persian | Notes |
|---|---|---|
| `Home` | خانه و آشپزخانه | not: «خانه» |
| `Home Electronics` | لوازم خانگی برقی |  |
| `Fashion` | مد و پوشاک |  |
| `FMCG` ⚠ | سوپرمارکت | not: «سوپرمارکتی» |
| `Consumer Electronics (CE)` | کالای دیجیتال | not: «لوازم الکترونیکی مصرفی» |
| `Health and Beauty (H&B)` | آرایشی و بهداشتی | not: «سلامت و زیبایی»، «زیبایی و سلامت»، «آرایشی بهداشتی» |
| `IT` | کامپیوتر و لوازم جانبی |  |
| `Gold` | طلا |  |
| `OTHERS` | سایر |  |
| `Other (target sheets)` | سایر (شامل سوپرمارکت) | target sheets: FMCG + OTHERS |
| vertical | ورتیکال | forms: ورتیکال‌ها; not: «حوزه»، «Vertical» |

### Dates and time

| English | Persian | Notes |
|---|---|---|
| `Farvardin` | فروردین |  |
| `Ordibehesht` | اردیبهشت |  |
| `Khordad` | خرداد |  |
| `Tir` | تیر |  |
| `Mordad` | مرداد |  |
| `Shahrivar` | شهریور |  |
| `Mehr` | مهر |  |
| `Aban` | آبان |  |
| `Azar` | آذر |  |
| `Dey` | دی |  |
| `Bahman` | بهمن |  |
| `Esfand` | اسفند |  |
| `Saturday` | شنبه |  |
| `Sunday` | یکشنبه |  |
| `Monday` | دوشنبه |  |
| `Tuesday` | سه‌شنبه |  |
| `Wednesday` | چهارشنبه |  |
| `Thursday` | پنجشنبه |  |
| `Friday` | جمعه |  |
| `daily / monthly` | روزانه / ماهانه |  |

### Dashboard and chart UI labels, units

| English | Persian | Notes |
|---|---|---|
| `search box placeholder` | جستجوی نام یا شناسه پروداکت |  |
| `filters` | فیلترها |  |
| `clear filters` | پاک کردن فیلترها |  |
| `download CSV` | دانلود CSV |  |
| `page X of Y` | صفحه … از … |  |
| `previous / next` | قبلی / بعدی |  |
| `no results` | موردی با این فیلترها پیدا نشد. |  |
| `guide (help box)` | راهنما | place at the top |
| `status` | وضعیت | not: «Recommendation» |
| `reasons / flags` | نشانه‌ها |  |
| `score method` | روش محاسبه امتیاز | not: «امتیاز (as a column title)» |
| `rank` | رتبه |  |
| `total` | جمع |  |
| `all` | همه |  |
| `count` | تعداد |  |
| `share of …` | سهم از … |  |
| `range` | بازه | drop ranges from tables when they confuse |
| `to (ranges)` | تا | never «/» or «-» for ranges in prose |
| `recommended` | پیشنهادی |  |
| `decision` | تصمیم |  |
| `action` | اقدام |  |
| `meaning` | معنی |  |
| `why` | دلیل |  |
| `e.g.` | مثل |  |
| `glossary` | واژه‌نامه |  |
| `what the chart shows` | یافته | chart-slide box |
| `what it means for the campaign` | پیام برای کمپین | chart-slide box |
| `thousand` | هزار | not: «k (in Persian text)» |
| `million` | میلیون | not: «M (in Persian text)» |
| `billion` | میلیارد | not: «B (in Persian text)» |
| `thousand billion toman (HMT)` ⚠ | هزار میلیارد تومان (همت) | not: «HMT (in Persian text)» |
| `toman` | تومان | source data is Rial — divide by 10; not: «ریال (in deliverables)» |
| `percent` ⚠ | ٪ | always the sign — never the word in tables or dashboards; not: «درصد (in tables)»، «%» |

### Report and deck boilerplate

| English | Persian | Notes |
|---|---|---|
| `glossary slide heading` | واژه‌های به‌کاررفته در این ارائه |  |
| `deck summary slide heading` | خلاصه مهم‌ترین یافته‌ها و نکات تحلیل |  |
| `executive summary (report)` | خلاصه مدیریتی |  |
| `method section` | روش محاسبه |  |
| `key notes` | نکات مهم |  |
| `caveats and considerations` | نکات و ملاحظات مهم |  |
| `supporting files` | فایل‌های تکمیلی گزارش |  |
| `recommendation at a glance` | توصیه در یک نگاه |  |
| `conclusion` | جمع‌بندی: |  |
| `follow-up priorities` | اولویت‌های پیگیری |  |
| `last updated` | آخرین به‌روزرسانی: |  |
| `all amounts in toman` | تمام مبالغ به تومان هستند. |  |
| `figures in billion toman (table footnote)` | ارقام به میلیارد تومان | unit once in a footnote — not in every cell |
| `caution prefix` | احتیاط: |  |
| `note prefix` | نکته: |  |
| `Pay Day deck footer / date line` | تحلیل جامع برای طراحی کمپین پی دی \| {ماه سال} | month = month the analysis was done |
| `risks and watch list` ⚠ | ریسک‌ها و موارد پایش |  |

## Allowed English

These may stay in Latin script. Define each one you use in the deliverable's glossary.

| Term | Form in Persian prose | Glossary definition |
|---|---|---|
| `category code (MO; JW; LA …)` | (code as is) |  |
| `NMV` | NMV | ارزش خالص فروش پس از کسر مرجوعی و لغو |
| `GMV` ⚠ | GMV | ارزش ناخالص فروش پیش از کسر مرجوعی و لغو |
| `PC2` | حاشیه سود PC2 | حاشیه سود پس از همه تخفیف‌ها و هزینه‌ها |
| `PC2 floor` | کف حاشیه سود PC2 | کمترین حاشیه سود PC2 قابل قبول برای هر کتگوری (صدک ۲۵ روزهای عادی) |
| `AOV` | ارزش هر سفارش (AOV) | میانگین ارزش هر سفارش = NMV ÷ تعداد سفارش |
| `ASP` | سطح قیمت (ASP) | میانگین قیمت فروش هر کالا = NMV ÷ تعداد کالای فروخته‌شده |
| `AIV` ⚠ | میانگین ارزش هر کالا (AIV) | میانگین ارزش هر کالای فروخته‌شده |
| `PDP` | PDP | صفحه جزئیات پروداکت |
| `Payment→CartClose` | Payment→CartClose | سهم پرداخت‌هایی که به سفارش نهایی می‌رسند |
| `pull-forward` ⚠ | خرید جلوافتاده | خریدی که مشتری بعدا انجام می‌داد اما به زمان کمپین جلو می‌اندازد و فروش بلافاصله بعد از کمپین افت می‌کند |
| `ROI` ⚠ | بازده هزینه (ROI) | سود حاصل به ازای هر واحد هزینه |
| `CTR` ⚠ | نرخ کلیک (CTR) | تعداد کلیک ÷ تعداد نمایش |
| `CPC` ⚠ | هزینه هر کلیک (CPC) |  |
| `B2C` | B2C | مشتریان فردی (غیرسازمانی) |
| `B2B` ⚠ | B2B | مشتریان سازمانی |
| `SKU` | SKU | کالای مشخص |
| `BNPL` | اعتبار خرید (BNPL) | الان بخر، بعدا پرداخت کن: اعتبار یک‌قسطه و چندقسطه |
| `eCRM` | eCRM | ارتباط مستقیم با مشتریان (نوتیفیکیشن، پیامک، ایمیل) |
| `CRM` | CRM | ارتباط مستقیم با مشتریان (نوتیفیکیشن، پیامک، ایمیل) |
| `SEO` ⚠ | SEO |  |
| `last-click` | last-click |  |
| `Retail Discount` | تخفیف هدفمند (Retail Discount) |  |
| `holdout` ⚠ | گروه بدون کمپین (Holdout) | گروه کوچکی از مخاطبان که کمپین را دریافت نمی‌کنند و برای اندازه‌گیری اثر واقعی کمپین استفاده می‌شوند |
| `pessimistic scenario (P10)` | سناریوی بدبینانه (P10) |  |
| `bootstrap` | Bootstrap | نمونه‌گیری مجدد از ماه‌ها به دفعات زیاد برای اندازه‌گیری عدم قطعیت |
| `FORCE / CONTROLLED / TEST / NONE` | کامل / کنترل‌شده / فقط تست / استفاده نشود | سطح اهرم: کامل، کنترل‌شده، فقط تست، استفاده نشود |

## Do not use

| Forbidden | Use instead |
|---|---|
| «محصول» | پروداکت |
| «محصولات» | پروداکت |
| «Product» | پروداکت |
| «دسته‌بندی» | کتگوری |
| «Category» | کتگوری |
| «زیردسته» | کتگوری سطح ۱ / کتگوری سطح ۲ |
| «محصول‌محور» | پروداکت‌محور |
| «Breadth-led» | تنوع‌محور |
| «Depth-led» | عمق‌محور |
| «Both» | اهرم دوگانه |
| «Assortment» | تنوع |
| «پی‌دی» | پی دی |
| «Pay Day» | پی دی |
| «EoM» | آخر ماه |
| «LW» | هفته آخر ماه |
| «W1» | هفته اول ماه |
| «بازگشت به مدرسه» | بک تو اسکول |
| «Back to School» | بک تو اسکول |
| «بلک فرایدی» | بلک‌فرایدی |
| «Black Friday» | بلک‌فرایدی |
| «هدف» | تارگت |
| «برنامه» | تارگت |
| «Target» | تارگت |
| «کاربران غیراشتراکی» | کاربران بدون اشتراک |
| «ارزش ناخالص فروش» | NMV |
| «سود خالص (PC2)» | حاشیه سود PC2 |
| «سود عملیاتی» | حاشیه سود PC2 |
| «حاشیه اقتصادی» | حاشیه سود PC2 |
| «کف سود PC2» | حاشیه سود PC2 or کف حاشیه سود PC2 |
| «کانورژن» | نرخ تبدیل |
| «Conversion» | نرخ تبدیل |
| «Session» | سشن |
| «ترافیک وبسایت» | ترافیک ⚠ |
| «ATC» | افزودن به سبد |
| «Add to Cart» | افزودن به سبد |
| «قیف» | فانل |
| «قیف خرید» | فانل |
| «قیف فروش» | فانل |
| «Funnel» | فانل |
| «مرحله قیف» | مرحله فانل |
| «Uplift» | آپلیفت |
| «اثر افزایشی» | آپلیفت |
| «جلو افتادن خرید» | خرید جلوافتاده ⚠ |
| «Pull-forward» | خرید جلوافتاده ⚠ |
| «Pull Forward» | خرید جلوافتاده ⚠ |
| «درآمد شیپینگ از دست‌رفته» | هزینه ارسال رایگان |
| «هزینه ارسال رایگان تحمیل‌شده» | هزینه ارسال رایگان |
| «کل هزینه ارسال بخشیده‌شده» | کل هزینه ارسال پرداخت‌نشده توسط مشتری |
| «کل هزینه بخشیده‌شده» | کل هزینه ارسال پرداخت‌نشده توسط مشتری |
| «سفارش واجد شرایط» | سفارش بالای کف |
| «سهم واجد شرایط» | سفارش بالای کف |
| «محدوده پشتیبانی‌شده» | پشتوانه داده‌های تاریخی |
| «pp» | واحد درصد |
| «تخمین» | برآورد ⚠ |
| «ایمپرشن» | نمایش ⚠ |
| «اوردر» | سفارش |
| «Order» | سفارش |
| «کف درخواست اولیه» | کف سفارش |
| «ارسال سه ساعته» | ارسال ۳ ساعته ⚠ |
| «سلر» | فروشنده ⚠ |
| «خریدار» | مشتری ⚠ |
| «خریداران» | مشتری ⚠ |
| «یوزر» | کاربر ⚠ |
| «مشتری قدیمی» | مشتری فعلی |
| «Retail» | ریتیل |
| «مارکت پلیس» | مارکت‌پلیس |
| «Marketplace» | مارکت‌پلیس |
| «Markdown» | کاهش قیمت |
| «خرید اعتباری (BNPL)» | اعتبار خرید (BNPL) |
| «Stock» | موجودی ⚠ |
| «OOS» | ناموجود ⚠ |
| «Search» | جستجو ⚠ |
| «Query» | عبارت جستجو ⚠ |
| «پوش (as a channel)» | نوتیفیکیشن |
| «Affiliate» | افیلیت |
| «Ads» | تبلیغات |
| «Partnership» | پارتنرشیپ |
| «ساب چنل» | ساب‌چنل ⚠ |
| «وچر» | ووچر |
| «واچر» | ووچر |
| «Voucher» | ووچر |
| «Deal» | پیشنهاد ویژه |
| «Flash deal» | پیشنهاد ویژه |
| «Custom» | پیشنهاد ویژهٔ سفارشی |
| «Confidence» | اطمینان |
| «اعتماد» | اطمینان |
| «حدود اطمینان» | بازه اطمینان ۹۵٪ ⚠ |
| «معنادار» | قابل اتکا |
| «Significant» | قابل اتکا |
| «Benchmark» | بنچمارک |
| «Intent» | قصد خرید |
| «سطح اجرا» | لایه اجرا |
| «مشارکت محوری» | حضور محوری |
| «مشارکت کنترل‌شده» | حضور کنترل‌شده |
| «مشارکت آزمایشی» | حضور آزمایشی |
| «توقف مشارکت» | توقف حضور |
| «شدت تخفیف (for pressure)» | فشار تخفیف |
| «اهرم پروداکت» | پوش پروداکت |
| «اهرم تخفیف» | پوش تخفیف |
| «پیشنهاد برای آزمایش» | پیشنهاد آزمایشی |
| «وابسته به تم BTS» | وابسته به تم بک تو اسکول ⚠ |
| «عقب‌تر از هدف» | عقب‌تر از تارگت ⚠ |
| «خانه» | خانه و آشپزخانه |
| «سوپرمارکتی» | سوپرمارکت ⚠ |
| «لوازم الکترونیکی مصرفی» | کالای دیجیتال |
| «سلامت و زیبایی» | آرایشی و بهداشتی |
| «زیبایی و سلامت» | آرایشی و بهداشتی |
| «آرایشی بهداشتی» | آرایشی و بهداشتی |
| «حوزه» | ورتیکال |
| «Vertical» | ورتیکال |
| «Recommendation» | وضعیت |
| «امتیاز (as a column title)» | روش محاسبه امتیاز |
| «k (in Persian text)» | هزار |
| «M (in Persian text)» | میلیون |
| «B (in Persian text)» | میلیارد |
| «HMT (in Persian text)» | هزار میلیارد تومان (همت) ⚠ |
| «ریال (in deliverables)» | تومان |
| «درصد (in tables)» | ٪ ⚠ |
| «%» | ٪ ⚠ |

## Glossary definitions

| Term | Definition |
|---|---|
| `volume-led` (حجم‌محور) | رشد از فروش بیشتر همان پروداکت‌ها |
| `breadth-led` (تنوع‌محور) | رشد از فروش پروداکت‌های بیشتر |
| `depth-led` (عمق‌محور) | رشد از فروش تعداد بیشتر از هر پروداکت |
| `Pay Day` (پی دی) | کمپین روزهای ۱ تا ۷ ماه شمسی |
| `last week of month (LW)` (هفته آخر ماه) | ۷ روز آخر ماه شمسی |
| `mid-month` (میانه ماه) | روز ۸ تا روز قبل از هفته آخر؛ مبنای مقایسه |
| `first week of month (W1)` (هفته اول ماه) | روزهای ۱ تا ۷ ماه (بازه پی دی) |
| `Back to School (BTS)` (بک تو اسکول) | کمپین بک تو اسکول |
| `non-subscribers` (کاربران بدون اشتراک) | کاربرانی که هنگام سفارش اشتراک ویژه ندارند |
| `NMV` (NMV) | ارزش خالص فروش پس از کسر مرجوعی و لغو |
| `GMV` (GMV) | ارزش ناخالص فروش پیش از کسر مرجوعی و لغو |
| `PC2` (حاشیه سود PC2) | حاشیه سود پس از همه تخفیف‌ها و هزینه‌ها |
| `PC2 floor` (کف حاشیه سود PC2) | کمترین حاشیه سود PC2 قابل قبول برای هر کتگوری (صدک ۲۵ روزهای عادی) |
| `net profit` (سود خالص) | PC2 سفارش‌های اضافه منهای هزینه ارسال رایگان و زیان خرید جلوافتاده |
| `AOV` (ارزش هر سفارش (AOV)) | میانگین ارزش هر سفارش = NMV ÷ تعداد سفارش |
| `ASP` (سطح قیمت (ASP)) | میانگین قیمت فروش هر کالا = NMV ÷ تعداد کالای فروخته‌شده |
| `AIV` (میانگین ارزش هر کالا (AIV)) | میانگین ارزش هر کالای فروخته‌شده |
| `conversion rate (CR)` (نرخ تبدیل) | تعداد سفارش ÷ تعداد سشن |
| `session` (سشن) | یک بار بازدید از سایت یا اپلیکیشن |
| `PDP` (PDP) | صفحه جزئیات پروداکت |
| `add to cart (ATC)` (افزودن به سبد) | افزودن پروداکت به سبد خرید |
| `Payment→CartClose` (Payment→CartClose) | سهم پرداخت‌هایی که به سفارش نهایی می‌رسند |
| `Discount Intensity` (شدت تخفیف) | مبلغ تخفیف ثبت‌شده تقسیم بر NMV کتگوری، به درصد |
| `uplift` (آپلیفت) | افزایش سفارش نسبت به روزهای عادی، به درصد |
| `incremental / extra orders` (سفارش اضافه) | سفارش‌هایی که فقط به خاطر ارسال رایگان ثبت می‌شوند، پس از کسر خریدهای جلوافتاده |
| `pull-forward` (خرید جلوافتاده) | خریدی که مشتری بعدا انجام می‌داد اما به زمان کمپین جلو می‌اندازد و فروش بلافاصله بعد از کمپین افت می‌کند |
| `break-even` (نقطه سربه‌سر) | سطحی از اثر که سود خالص در آن صفر است |
| `free-shipping cost` (هزینه ارسال رایگان) | هزینه ارسالی که مشتری برای سفارش‌هایی که در هر صورت ثبت می‌شدند می‌پرداخت و با ارسال رایگان، فروشگاه آن را می‌پردازد |
| `expected sales (counterfactual)` (فروش مورد انتظار) | فروش مورد انتظار در صورت اجرا نشدن کمپین |
| `ROI` (بازده هزینه (ROI)) | سود حاصل به ازای هر واحد هزینه |
| `CTR` (نرخ کلیک (CTR)) | تعداد کلیک ÷ تعداد نمایش |
| `threshold` (کف سفارش) | حداقل مبلغ سبد برای ارسال رایگان، بعد از تخفیف کالا و قبل از کد تخفیف |
| `seller-shipped (SBS)` (ارسال توسط فروشنده) | مرسوله‌هایی که فروشنده ارسال می‌کند |
| `new customer` (مشتری جدید) | مشتری که اولین سفارش خود را ثبت می‌کند |
| `reactivated customer` (مشتری بازگشتی) | مشتری فعلی که در ۱۲ ماه گذشته سفارشی نداشته |
| `frequent buyer` (مشتری پرتکرار) | مشتری با ۶ سفارش یا بیشتر در ۱۲ ماه گذشته |
| `B2C` (B2C) | مشتریان فردی (غیرسازمانی) |
| `B2B` (B2B) | مشتریان سازمانی |
| `Retail (business type)` (ریتیل) | فروش مستقیم خود فروشگاه |
| `Marketplace` (مارکت‌پلیس) | فروش از طریق فروشندگان دیگر در فروشگاه |
| `SKU` (SKU) | کالای مشخص |
| `markdown` (کاهش قیمت) | درصد کاهش قیمت یک کالا |
| `BNPL` (اعتبار خرید (BNPL)) | الان بخر، بعدا پرداخت کن: اعتبار یک‌قسطه و چندقسطه |
| `other credit` (اعتبارهای دیگر) | اعتبارهای غیر از BNPL (تسهیلات کیف پول، اعتبار بانکی، کارت اعتباری، سرویس‌های اقساطی دیگر) |
| `eCRM` (eCRM) | ارتباط مستقیم با مشتریان (نوتیفیکیشن، پیامک، ایمیل) |
| `CRM` (CRM) | ارتباط مستقیم با مشتریان (نوتیفیکیشن، پیامک، ایمیل) |
| `ordinary days / normal day` (روزهای عادی) | سفارش مورد انتظار در روزهای بدون کمپین |
| `holdout` (گروه بدون کمپین (Holdout)) | گروه کوچکی از مخاطبان که کمپین را دریافت نمی‌کنند و برای اندازه‌گیری اثر واقعی کمپین استفاده می‌شوند |
| `confidence interval (95%)` (بازه اطمینان ۹۵٪) | بازه‌ای که اثر واقعی به احتمال زیاد در آن قرار دارد |
| `uncertainty range (P10–P90)` (بازه عدم قطعیت) | بازه عدم قطعیت: ۸ از ۱۰ نتیجه داخل آن قرار می‌گیرد |
| `scenario` (سناریو) | برآورد «اگر ... آنگاه» بر اساس فرض‌های مشخص، نه پیش‌بینی |
| `statistically significant` (قابل اتکا) | احتمال اینکه نتیجه تصادفی باشد کم است |
| `bootstrap` (Bootstrap) | نمونه‌گیری مجدد از ماه‌ها به دفعات زیاد برای اندازه‌گیری عدم قطعیت |
| `cohort` (کوهورت) | گروهی از مشتریان که در یک بازه زمانی مشترک اولین سفارش خود را ثبت کرده‌اند |
| `substitution` (جایگزینی) | سفارش‌های ازدست‌رفته BNPL که با روش دیگری پرداخت می‌شوند |
| `CORE` (حضور محوری) | بالاترین اطمینان اجرایی؛ اجرای کامل |
| `CONTROLLED SCALE` (حضور کنترل‌شده) | شواهد مثبت با کمی عدم قطعیت؛ اجرای کنترل‌شده |
| `TEST (tier)` (حضور آزمایشی) | امیدوارکننده اما نه برای اجرای گسترده؛ اجرای محدود و قابل اندازه‌گیری |
| `HOLD` (توقف حضور) | شواهد ناکافی یا متناقض؛ بدون اجرای گسترده |
| `Product Pressure` (فشار پروداکت) | شدت تمرکز بر مشارکت پروداکت (تنوع و پروداکت‌های اصلی) |
| `Discount Pressure` (فشار تخفیف) | شدت تمرکز بر تخفیف |
| `FORCE / CONTROLLED / TEST / NONE` (کامل / کنترل‌شده / فقط تست / استفاده نشود) | سطح اهرم: کامل، کنترل‌شده، فقط تست، استفاده نشود |
| `RECOMMENDED` (پیشنهاد اجرایی) | بازه شدت تخفیف قابل دفاع برای اجرا |
| `TEST_RANGE` (پیشنهاد آزمایشی) | بازه شدت تخفیف قابل دفاع برای آزمایش |
| `NO_RECOMMENDATION` (بدون پیشنهاد عددی) | عدد تخفیف قابل دفاع وجود ندارد |
| `CONFLICT` (تناقض شواهد) | منابع شواهد جهت‌های متفاوت نشان می‌دهند |
| `DISAGREE` (ناهم‌جهت با پی دی مبنا) | نتیجه آخرین پی دی با پی دی مبنا هم‌جهت نبود |
| `LOW VAR` (تنوع کم تخفیف) | تنوع تخفیف برای اندازه‌گیری اثر آن کافی نیست |
| `DEGRADED` (ضعیف‌تر از حالت عادی) | مرحله فانل در کل سایت ضعیف‌تر از حالت عادی است |
| `Declining / Stable / Growing` (رو به افت / ثابت / رو به رشد) | حداقل ۵٪ کمتر / بدون تغییر قابل اتکا / حداقل ۵٪ بیشتر، به شرط قابل اتکا بودن |
