# Word data

| File | What | Source | License |
|---|---|---|---|
| `words.tsv.gz` | ~194,000 Persian words: `word<TAB>frequency<TAB>part-of-speech tags` | `hazm/data/words.dat` from [hazm](https://github.com/roshan-research/hazm) 0.12.1 | MIT, see `LICENSE-hazm.txt` |
| `verbs.txt` | 692 Persian verbs as `past-stem#present-stem` | `hazm/data/verbs.dat` from hazm 0.12.1 | MIT, see `LICENSE-hazm.txt` |

The files are unchanged except that `words.tsv.gz` is gzip-compressed. Used by
`tools/spell_check.py` (unknown words and suggestions), `tools/fix.py` (joined «می» verbs,
repeated letters) and `tools/style_check.py` (missing ezafe after silent «ه»).

To use a larger list, put one word per line (optionally `word<TAB>frequency`) in a file and
pass it with `--dict PATH`.
