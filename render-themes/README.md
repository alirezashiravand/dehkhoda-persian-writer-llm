# Themes

A theme is a `theme.json` file that overrides the CSS variables of `tools/render.css` and, if needed, brings its own font.

```json
{
  "name": "my-team",
  "font_family": "MyFont",
  "font_files": [{"path": "MyFont.woff2", "weight": "100 900"}],
  "vars": {"--accent": "#7a3ff2", "--dark": "#1f1535"}
}
```

- Public theme: `render-themes/<name>/theme.json`. An organisation theme that must not be published (brand colours and fonts): `private/themes/<name>/theme.json`; git ignores that folder.
- Use: `python3 tools/make_deck.py deck.json --theme my-team`, or `"theme": "my-team"` in the spec itself. `make_report.py` and `make_docx.py` take the same option.
- Common variables: `--accent`, `--dark` (cover and message box background), `--ink` to `--ink-4` (text), `--fill` and `--rule` (background and lines), `--s1` to `--s3` (chart series).
- Do not change the status colours (`--good`, `--watch`, `--bad`); they mean the same in every output.
- Put a font in the public repository only if you have the right to distribute it.
