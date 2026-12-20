# واژه‌نامه گزارش‌نویسی — Example Co. Reporting Dictionary

Version 1.0 | fictional example. This profile shows how an organisation can ship its own term
standard with the skill. «Example Co.» is invented; replace this file with your organisation's
dictionary (same table format) and run `python3 tools/build_profile.py <name>`.

## How to use the word list

1. Write Persian prose with the **Persian** column.
2. Words after **not:** are forbidden variants, even when they are good Persian.
3. Terms in [Allowed English](#allowed-english) may stay in Latin script; define each one in the deliverable's glossary.

## Writing rules

- Persian digits everywhere; percent sign «٪».
- Jalali dates with month names (۱۵ آبان ۱۴۰۵).
- Money in toman.

## Vocabulary

### Core terms

| English | Persian | Notes |
|---|---|---|
| product | کالا | forms: کالاها; not: «محصول»، «پروداکت»، «Product» |
| category | دسته | forms: دسته‌ها; not: «کتگوری»، «Category» |
| customer | مشتری | forms: مشتریان; not: «خریدار»، «کاستومر» |
| order | سفارش | forms: سفارش‌ها; not: «اوردر»، «Order» |
| campaign | کمپین | forms: کمپین‌ها; not: «Campaign» |
| target | هدف فروش | the sales team's monthly number; not: «تارگت»، «Target» |
| funnel | قیف فروش | not: «فانل»، «Funnel» |
| conversion rate | نرخ تبدیل | not: «کانورژن»، «Conversion» |
| uplift | رشد نسبت به روزهای عادی | not: «آپلیفت»، «Uplift» |
| estimate | برآورد | not: «تخمین» |
| statistically significant | قابل اتکا | not: «معنادار»، «Significant» |
| seller | فروشنده | forms: فروشنده‌ها; not: «سلر»، «Seller» |
| stock ⚠ | موجودی | not: «استوک»، «Stock» |
| return | مرجوعی | not: «ریترن» |

### Status labels

| English | Persian | Notes |
|---|---|---|
| `On track` | مطابق برنامه |  |
| `At risk` | در معرض خطر |  |
| `Behind` | عقب‌تر از هدف |  |

## Allowed English

| Term | Form in Persian prose | Glossary definition |
|---|---|---|
| `AOV` | میانگین ارزش سفارش (AOV) | درآمد ÷ تعداد سفارش |
| `GMV` | GMV | ارزش ناخالص کالاهای فروخته‌شده پیش از کسر مرجوعی و لغو |
| `SKU` | SKU | کد یکتای هر کالا |

## Do not use

| Forbidden | Use instead |
|---|---|
| «محصولات» | کالا |
| «یوزر» | مشتری |
