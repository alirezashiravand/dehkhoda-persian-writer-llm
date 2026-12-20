# Example profile: example-reporting

A **fictional** profile that demonstrates organisation profiles. Example Co. does not exist.

A profile is the vocabulary and writing standard of one organisation; with `--profile` it overrides the general rules of the skill. This profile, for instance, forbids «محصول» and «پروداکت» and accepts only «کالا», even in a text that is otherwise consistent.

```bash
python3 tools/term_check.py report.md --profile example-reporting
python3 tools/style_check.py report.md --profile example-reporting
python3 tools/lookup.py کالا --profile example-reporting
```

## Building a profile for your organisation

1. Create a folder: `profiles/<name>/` for a public profile, or `private/profiles/<name>/` for one that must not be published (that folder is in `.gitignore`).
2. Write `DICTIONARY.md` with the same table layout: the sections `## Vocabulary` (columns English | Persian | Notes, with forbidden forms after `not:` inside «»), `## Allowed English` and `## Do not use`.
3. Run `python3 tools/build_profile.py <name>` to generate `glossary.csv`.
4. Optional: `style.json` for house style rules (`disable`: general rules you do not want; `extra`: new regex rules).
5. `python3 -m unittest discover tests`.
