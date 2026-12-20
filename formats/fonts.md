# Fonts

`assets/fonts/` holds two free font families (SIL OFL 1.1):

| Font | Weights | Use |
|---|---|---|
| Vazirmatn | Regular, Medium, Bold, Black | text, interfaces, tables, documents. The default for everything |
| Vazirmatn FD | Regular, Bold | the same font, but it draws Latin digits as Persian; for tables and data that must stay computable |
| Lalezar | Regular | large headlines, covers, posters. **Never for body text** |

Other Vazirmatn weights (Thin to ExtraBold) and the variable version are in the [Vazirmatn repository](https://github.com/rastikerdar/vazirmatn).

## Install

```bash
python3 scripts/install_fonts.py          # into the user font folder (macOS, Linux, Windows)
python3 scripts/install_fonts.py --list   # only show what would be installed where
```

After installing, close and reopen Word, PowerPoint and LibreOffice.

## Choosing

- **One font family for the whole document.** Headlines may be Lalezar; everything else Vazirmatn.
- **Set the Persian and Latin fonts separately** (in Word: the Complex Script font; in CSS: the order of `font-family`). Vazirmatn has Latin letters too, so it can be both.
- **Size:** at the same point size Persian looks smaller than Latin. Use 11 to 12 pt for document text and 16 px or more on the web.
- **The old "B" fonts** (B Nazanin, B Mitra) have no clear licence and are not suitable for publishing. Vazirmatn, Sahel, Shabnam and Estedad are free.
- **Ship the document with its font:** PDF embeds fonts; in Word and PowerPoint either embed the font or tell the recipient which font is needed.
