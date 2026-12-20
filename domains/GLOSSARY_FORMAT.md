# Glossary format

Each domain has one `glossary.csv` (UTF-8, ASCII comma as separator, header in the first row).

| Column | Required | Description |
|---|---|---|
| `en` | yes | the English term, lower case unless a proper noun or an acronym |
| `fa` | yes | the **preferred** Persian equivalent in this skill. For `keep`, the Latin form itself |
| `variants` | no | other forms seen in real texts that should be normalised to `fa`; separated by `\|` |
| `policy` | yes | `translate`, `keep` or `both-first` |
| `note` | no | usage note, difference in meaning, common trap |
| `example` | no | one natural example sentence |

## Policies

- `translate`: the Persian equivalent is established; always write it. Forms in `variants` (including English and transliteration) are consistency errors.
- `keep`: a proper noun, an acronym, or a term Iranian specialists always say in Latin. Write it in Latin; do not transliterate.
- `both-first`: first use «معادل فارسی (English)», then `fa` only. If the reader is a specialist and the equivalent has not settled, the common transliteration may be used through the whole text instead of `fa`, but only one of the two.

## Adding a term

1. Check whether another domain has it (`python3 tools/lookup.py <term>`). Put a shared term in the domain it belongs to most.
2. Choose `fa` by the most common form in today's professional writing in that field, not by the dictionary alone.
3. If the Academy of Persian Language has approved a different equivalent, mention it in `note`.
4. List in `variants` only forms that really occur in texts.
5. After editing: `python3 -m unittest discover tests` (it also checks that the CSV files are sound), then `python3 scripts/mark_ezafe.py`.
