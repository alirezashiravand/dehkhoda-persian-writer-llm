#!/usr/bin/env python3
"""Build a release archive of the skill: dist/persian-writer-dehkhoda.skill (a zip).

The archive holds what a model needs at run time (SKILL.md, core/, domains/, tools/,
public profiles/, formats/, data/, fonts, LICENSE) and leaves out development files (tests, benchmark, evals,
CI, private/). Upload it in Claude (Settings > Capabilities > Skills) or unzip it into
~/.claude/skills/.

    python3 scripts/package.py
"""

import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "persian-writer-dehkhoda"
INCLUDE = ["SKILL.md", "LICENSE", "README.md", "README.fa.md", "core", "domains", "tools", "profiles",
           "formats", "data", "assets", "scripts/install_fonts.py", "modes", "commands", "render-themes", "design",
           "examples/deck.json", "examples/report.json", "examples/components.json"]
SKIP_PARTS = {"__pycache__", ".DS_Store"}


def files():
    for item in INCLUDE:
        path = os.path.join(ROOT, item)
        if os.path.isfile(path):
            yield item
        elif os.path.isdir(path):
            for base, dirs, names in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS)
                for n in sorted(names):
                    if n in SKIP_PARTS or n.endswith(".pyc"):
                        continue
                    yield os.path.relpath(os.path.join(base, n), ROOT)


def main():
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", NAME + ".skill")
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in files():
            zf.write(os.path.join(ROOT, rel), os.path.join(NAME, rel))
            count += 1
    print("%s: %d files, %d KB" % (os.path.relpath(out, ROOT), count, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
