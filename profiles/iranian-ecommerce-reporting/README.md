# Reporting profile of an Iranian online retailer

The glossary and writing rules for Persian reports, presentations and dashboards that an analytics team at a large Iranian online retailer uses in practice. Published with the team's permission and without brand names: proprietary services and programmes are replaced by generic forms («اشتراک ویژه»، «کیف پول»، «پیشنهاد ویژه»).

It has 329 terms: sales and profit metrics, campaigns and discounts, marketing channels, customers and users, product categories, status labels, dashboard interface text, months and days, and a short definition of each term for a glossary slide.

## How it differs from the general packs

The general packs (`domains/ecommerce`, `domains/reporting`, `domains/business-metrics`) suggest the form most readers understand. This profile is a **house standard**: the team that wrote it made several different choices and made them **mandatory**. If your team makes the same choices, use the profile as it is; if not, start your own profile from it.

| Subject | General pack | This profile |
|---|---|---|
| product | محصول | پروداکت («محصول» forbidden) |
| category | دسته‌بندی | کتگوری («دسته‌بندی» forbidden) |
| funnel | قیف فروش | فانل («قیف» forbidden) |
| target | هدف فروش | تارگت |
| statistically significant | معنادار | قابل اتکا |
| impression | ایمپرشن | نمایش |
| tanvin | allowed in established words | nowhere (اصلا، معمولا) |
| digits in Latin names | Latin (GA4) | Persian, except a digit attached to a Latin letter |
| percent | «۲۵ درصد» in prose | always «٪» |
| dates | Solar Hijri, Gregorian in brackets when needed | Solar Hijri only, with the month name |

The other general rules (simple verbs, «می‌باشد», «توسط», ZWNJ, punctuation) still apply.

## Use

```bash
python3 tools/term_check.py report.md --profile iranian-ecommerce-reporting
python3 tools/style_check.py report.md --profile iranian-ecommerce-reporting
python3 tools/lookup.py فانل --profile iranian-ecommerce-reporting
```

You can also tell Claude: "write the report following the iranian-ecommerce-reporting profile". It should read `DICTIONARY.md` in full before writing; the tools do not check the sections "Writing rules", "Deliverable shapes" and "Glossary definitions". Terms marked ⚠ are proposals and not final yet.

## Files

| File | What it is | Edit by hand? |
|---|---|---|
| `DICTIONARY.md` | the full standard: words, number and date rules, deliverable shapes, definitions | yes; send proposed changes as an issue or pull request |
| `glossary.csv` | generated from `DICTIONARY.md` for the tools | no; rebuild with `python3 tools/build_profile.py iranian-ecommerce-reporting` |
| `style.json` | rules from `DICTIONARY.md` that a pattern can check | yes |

## Building your own profile from this one

```bash
cp -r profiles/iranian-ecommerce-reporting profiles/my-team
# edit DICTIONARY.md
python3 tools/build_profile.py my-team
```

If it must not be published, put it in `private/profiles/` instead of `profiles/`; git ignores that folder.
