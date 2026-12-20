"""Add the ezafe mark (U+0654, «نسخهٔ جدید») after a silent «ه» inside the preferred
Persian form of every domain glossary entry (profiles keep their own spelling). Idempotent. Run after editing a glossary.

    python3 scripts/mark_ezafe.py          # rewrite glossaries in place
    python3 scripts/mark_ezafe.py --check  # exit 1 if any form still needs the mark
"""
import csv
import glob
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZWNJ = "\u200c"
MARK = "\u0654"
NO_EZAFE_BEFORE = {"به", "با", "در", "از", "تا", "و"}
NOT_NOUNS = {"به", "به‌مثابه", "که", "نه"}


def needs_mark(word, nxt):
    return (word.endswith("ه") and len(word) > 1 and word[-2] not in "اوی" + ZWNJ
            and word not in NOT_NOUNS and nxt not in NO_EZAFE_BEFORE)


def mark(form):
    words = form.split(" ")
    out = []
    for i, w in enumerate(words):
        if i < len(words) - 1 and needs_mark(w, words[i + 1]):
            w += MARK
        out.append(w)
    return " ".join(out)


def files():
    # Profiles are an organisation's own standard and may spell ezafe differently.
    return sorted(glob.glob(os.path.join(ROOT, "domains", "*", "glossary.csv")))


def main():
    check = "--check" in sys.argv
    missing = []
    for path in files():
        with open(path, encoding="utf-8", newline="") as f:
            rows = list(csv.reader(f))
        changed = False
        for row in rows[1:]:
            new = mark(row[1])
            if new != row[1]:
                missing.append((os.path.relpath(path, ROOT), row[1]))
                row[1] = new
                changed = True
        if changed and not check:
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerows(rows)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(buf.getvalue())
    if check and missing:
        for p, form in missing:
            print("%s: «%s» needs the ezafe mark" % (p, form))
        sys.exit(1)
    print("%d forms %s" % (len(missing), "need marking" if check else "marked"))


if __name__ == "__main__":
    main()
