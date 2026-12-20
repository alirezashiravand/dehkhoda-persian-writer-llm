# Persian HTML, CSS and Markdown

## Base

```html
<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/vazirmatn@33.0.3/Vazirmatn-font-face.css">
  <style>
    body { font-family: Vazirmatn, Tahoma, sans-serif; line-height: 1.9; }
    pre, code { direction: ltr; text-align: left; font-family: ui-monospace, monospace; }
    h1, h2 { font-family: Lalezar, Vazirmatn, sans-serif; font-weight: normal; }
  </style>
</head>
```

- `dir="rtl"` and `lang="fa"` on `<html>`, not only on `<body>`. `lang` affects line breaking, screen readers and font selection.
- **Line height** a little more than for English: 1.8 to 2.
- **CSS logical properties** instead of left and right: `margin-inline-start`, `padding-inline-end`, `text-align: start`, `border-inline-start`. The same CSS works on an English page.
- No **letter-spacing**; it breaks the joins. No **font-style: italic**.
- **Persian digits:** write them as Persian digits in text. For data that must stay Latin but look Persian, use the `Vazirmatn FD` font.

## Mixed text

- A Latin word, number or username inside a Persian sentence: wrap it in `<bdi>` so the punctuation around it does not move: `کاربر <bdi>ali_99</bdi> وارد شد.`
- User content whose language you do not know: `dir="auto"` on the element, or `unicode-bidi: plaintext` in CSS.
- **Code blocks** are always `direction: ltr`.
- **Directional icons** (next and back arrows) are mirrored on a right-to-left page: `[dir="rtl"] .icon-next { transform: scaleX(-1); }`. Icons without direction (magnifier, star) are not.

## Forms

- An `input` whose content is always Latin (email, card number, URL): `dir="ltr"`, with a Persian label.
- Store phone numbers in Latin digits and display them in Persian; users type either, so convert input to Latin before saving.

## Markdown (GitHub, README, docs)

GitHub and most Markdown renderers take the direction of each paragraph from its **first strong character**. A paragraph that starts with a Latin word or a number («Python زبانی…») is shown left-to-right.

- Start the sentence with a Persian word: «زبان Python…».
- Or insert the invisible right-to-left mark (RLM): `python3 tools/fix.py README.md --bidi --write`.
- A Markdown table on GitHub is always left-to-right; if column order matters, put first the column the reader should see first, or write the table as HTML with `dir="rtl"`.

## Check

```bash
python3 tools/check_file.py page.html
```

The tool checks `dir` and `lang`, the Persian font, letter-spacing, italics and the direction of code blocks. Then look at the page in a browser, at phone width too.
