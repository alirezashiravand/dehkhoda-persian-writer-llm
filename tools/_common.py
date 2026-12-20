"""Shared helpers for the persian-writer-dehkhoda tools (stdlib only)."""

import csv
import functools
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAINS_DIR = os.path.join(ROOT, "domains")
PROFILES_DIR = os.path.join(ROOT, "profiles")
# Organisation profiles that must not be published live here; the folder is in .gitignore.
PRIVATE_PROFILES_DIR = os.path.join(ROOT, "private", "profiles")


def profile_dir(name):
    """Folder of a profile: private/profiles/NAME wins over profiles/NAME."""
    for base in (PRIVATE_PROFILES_DIR, PROFILES_DIR):
        path = os.path.join(base, name)
        if os.path.isdir(path):
            return path
    return os.path.join(PROFILES_DIR, name)

ZWNJ = "‌"
# Arabic-script letters (Persian included). ZWNJ is deliberately not in here.
FA = "؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿"
FA_LETTER = "[" + FA + "]"
NOT_FA_BEFORE = "(?<![" + FA + "])"
NOT_FA_AFTER = "(?![" + FA + "])"

POLICIES = ("translate", "keep", "both-first")
# Profiles may also use "strict": every non-preferred form is a warning, even if used consistently.
PROFILE_POLICIES = POLICIES + ("strict",)
REQUIRED_COLUMNS = ("en", "fa", "variants", "policy", "note", "example")


EZAFE = "\u0654"


def normalize_chars(text):
    """Map Arabic ي/ك/ى to Persian ی/ک so matching is not fooled by them."""
    return text.replace("ي", "ی").replace("ك", "ک").replace("ى", "ی")


def mask_code(text):
    """Replace code, inline `code` and ignored regions with "_", keeping offsets and newlines."""
    def blank(m):
        return re.sub(r"[^\n]", "_", m.group(0))

    # Regions the writer asked the tools to skip (same markers as fix.py).
    text = re.sub(r"<!-- dehkhoda-ignore-start -->.*?<!-- dehkhoda-ignore-end -->", blank, text, flags=re.S)
    text = re.sub(r"<!-- dehkhoda-ignore-next-line -->[^\n]*\n[^\n]*", blank, text)
    text = re.sub(r"```.*?```", blank, text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", blank, text, flags=re.S)
    text = re.sub(r"`[^`\n]+`", blank, text)
    return text


def line_col(text, offset):
    line = text.count("\n", 0, offset) + 1
    col = offset - (text.rfind("\n", 0, offset) + 1) + 1
    return line, col


def list_domains():
    if not os.path.isdir(DOMAINS_DIR):
        return []
    return sorted(
        d for d in os.listdir(DOMAINS_DIR)
        if os.path.isfile(os.path.join(DOMAINS_DIR, d, "glossary.csv"))
    )


def canonical(form):
    """Same word written differently (case, space/ZWNJ/hyphen, Arabic letters) -> same key."""
    return re.sub(r"[\s\u200c\-\u0654]+", "", normalize_chars(form)).lower()


def list_profiles():
    names = set()
    for base in (PROFILES_DIR, PRIVATE_PROFILES_DIR):
        if os.path.isdir(base):
            names.update(d for d in os.listdir(base) if os.path.isfile(os.path.join(base, d, "glossary.csv")))
    return sorted(names)


def _read_csv(path, label):
    out = []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            entry = {k: (row.get(k) or "").strip() for k in REQUIRED_COLUMNS}
            entry["variants"] = [v.strip() for v in entry["variants"].split("|") if v.strip()]
            entry["domain"] = label
            out.append(entry)
    return out


def load_glossary(domains=None, profile=None):
    """Return a list of entry dicts; each has 'domain' and 'variants' as a list.

    With a profile, the profile's entries come first and any domain entry that
    shares a form with them is dropped: the house standard overrides the defaults.
    """
    entries = []
    taken = set()
    if profile:
        path = os.path.join(profile_dir(profile), "glossary.csv")
        if not os.path.isfile(path):
            raise SystemExit("unknown profile: %s (have: %s)" % (profile, ", ".join(list_profiles()) or "none"))
        entries = _read_csv(path, "profile:" + profile)
        for e in entries:
            taken.update(canonical(f) for f in [e["fa"], e["en"]] + e["variants"] if f)
    for domain in domains or list_domains():
        path = os.path.join(DOMAINS_DIR, domain, "glossary.csv")
        if not os.path.isfile(path):
            raise SystemExit("unknown domain: %s (have: %s)" % (domain, ", ".join(list_domains())))
        for e in _read_csv(path, domain):
            if taken and any(canonical(f) in taken for f in [e["fa"], e["en"]] + e["variants"] if f):
                continue
            entries.append(e)
    return entries


def load_profile_style(profile):
    """Optional profiles/NAME/style.json: {"disable": [message substrings], "extra": [[cat, sev, regex, msg, fix], ...]}."""
    if not profile:
        return {"disable": [], "extra": []}
    path = os.path.join(profile_dir(profile), "style.json")
    if not os.path.isfile(path):
        return {"disable": [], "extra": []}
    import json
    data = json.load(open(path, encoding="utf-8"))
    return {"disable": data.get("disable", []), "extra": data.get("extra", [])}


def is_latin(s):
    return bool(re.search(r"[A-Za-z]", s)) and not re.search(FA_LETTER, s)


# Suffixes that may attach to a Persian term and still count as the term.
_FA_SUFFIX = r"(?:" + ZWNJ + r"?(?:هایی|هایم|هایت|هایش|هایمان|هایتان|هایشان|ها|ای|ی|ام|ات|اش|ش|مان|تان|شان))?"


@functools.lru_cache(maxsize=None)
def term_pattern(form):
    """Regex for one glossary form: tolerant of space/ZWNJ inside, bounded outside."""
    form = normalize_chars(form)
    if is_latin(form):
        parts = [re.escape(p) for p in re.split(r"[\s\-]+", form) if p]
        body = r"[\s\-]?".join(parts)
        if len(parts) == 1:
            # A single English word that is part of a longer English name («SQL Server»,
            # «Data Warehouse», «dbt Docs/Tests») is not the stand-alone term.
            return re.compile(
                r"(?<![A-Za-z0-9])(?<![A-Za-z0-9] )(?<![A-Za-z0-9]/)(?<![A-Za-z0-9]-)"
                + body + r"(?:s|es)?(?![A-Za-z0-9])(?! [A-Za-z])(?!/[A-Za-z])(?!-[A-Za-z])", re.I)
        return re.compile(r"(?<![A-Za-z0-9])" + body + r"(?:s|es)?(?![A-Za-z0-9])", re.I)
    parts = [p for p in re.split(r"[\s" + ZWNJ + r"]+", form.replace(EZAFE, "")) if p]
    sep = r"[\s" + ZWNJ + r"]*"
    # Ezafe after silent «ه» may be written «نسخهٔ جدید»، «نسخه‌ی جدید» or «نسخه جدید».
    ezafe = "(?:" + EZAFE + "|" + ZWNJ + "ی)?"
    body = "".join(re.escape(p) + ((ezafe if p.endswith("ه") else "") + sep if i < len(parts) - 1 else "")
                   for i, p in enumerate(parts))
    # Left boundary also rejects ZWNJ so «لیست» does not match inside «چک‌لیست».
    # Right boundary also rejects ZWNJ + letter so «گیت» does not match inside «گیت‌هاب».
    return re.compile("(?<![" + FA + ZWNJ + "])" + body + _FA_SUFFIX + NOT_FA_AFTER + "(?!" + ZWNJ + "[" + FA + "])")
