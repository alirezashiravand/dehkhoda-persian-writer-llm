"""Persian word list and light morphology, shared by spell_check, fix and style_check.

The data is hazm's word and verb lists (MIT), see data/README.md. Everything is loaded
lazily and cached, so tools that never ask about words pay nothing.
"""
import functools
import gzip
import os
import re

from _common import ROOT, ZWNJ

DATA = os.path.join(ROOT, "data")
LETTERS = "اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهیءئؤأۀ"

# Suffixes that attach to nouns and adjectives (longest first).
NOUN_SUFFIXES = sorted("""
ها های هایی هایم هایت هایش هایمان هایتان هایشان
ترین تر تری
ام ات اش مان تان شان یم یت یش م ت ش
ای ایی یی ی ان ست
""".split(), key=len, reverse=True)
PREFIXES = sorted("بی نا پر باز هم فرا پیش پس کم خوش بد بر فرو درون برون غیر".split(), key=len, reverse=True)
COPULA = {"بود", "باش", "است", "هست", "نیست", "استن"}
VERB_PREFIXES = ("نمی" + ZWNJ, "می" + ZWNJ, "نمی", "می", "ن", "ب")
VERB_ENDINGS = sorted("م ی د یم ید ند ه ن ست ام ای ایم اید اند".split(), key=len, reverse=True)


@functools.lru_cache(maxsize=None)
def words(path=None):
    """Return {word: (frequency, tags)} from the bundled list or a custom file."""
    path = path or os.path.join(DATA, "words.tsv.gz")
    opener = gzip.open if path.endswith(".gz") else open
    out = {}
    with opener(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            freq = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 1
            tags = frozenset(parts[2].split(",")) if len(parts) > 2 else frozenset()
            out[parts[0]] = (freq, tags)
    return out


@functools.lru_cache(maxsize=None)
def supplement():
    """Our own additions: loanwords and technical words common in Persian writing."""
    path = os.path.join(DATA, "words-extra.txt")
    if not os.path.isfile(path):
        return frozenset()
    with open(path, encoding="utf-8") as fh:
        return frozenset(l.strip() for l in fh if l.strip() and not l.startswith("#"))


@functools.lru_cache(maxsize=None)
def verb_stems():
    """Set of past and present verb stems."""
    stems = set()
    with open(os.path.join(DATA, "verbs.txt"), encoding="utf-8") as fh:
        for line in fh:
            for stem in line.strip().split("#"):
                if stem:
                    stems.add(stem)
    return stems


def freq(word):
    return words().get(word, (0, frozenset()))[0]


def tags(word):
    return words().get(word, (0, frozenset()))[1]


def _strip_noun(word):
    yield word
    for suf in NOUN_SUFFIXES:
        for sep in (ZWNJ, ""):
            if word.endswith(sep + suf) and len(word) - len(sep + suf) >= 2:
                base = word[: -len(sep + suf)]
                yield base
                for suf2 in NOUN_SUFFIXES:
                    for sep2 in (ZWNJ, ""):
                        if base.endswith(sep2 + suf2) and len(base) - len(sep2 + suf2) >= 2:
                            yield base[: -len(sep2 + suf2)]


def is_verb(word):
    stems = verb_stems() | COPULA
    candidates = [word] + [word[len(p):] for p in VERB_PREFIXES if word.startswith(p) and len(word) > len(p) + 1]
    # glide before a stem that starts with «آ»: «نیاور» = ن + آور، «بیاید» = ب + آی
    candidates += ["آ" + c[1:] for c in candidates[1:] if c.startswith("ی") and len(c) > 2]
    for rest in candidates:
        if rest in stems:
            return True
        for end in VERB_ENDINGS:
            for sep in ("", ZWNJ, "ی"):
                tail = sep + end
                if rest.endswith(tail) and rest[: -len(tail)] in stems:
                    return True
        # infinitive and participle of a past stem: «کردن»، «کرده»
        if (rest.endswith("ن") or rest.endswith("ه")) and rest[:-1] in stems:
            return True
    return False


@functools.lru_cache(maxsize=200000)
def known(word, extra=frozenset()):
    """True if the word, or the word without common affixes, is in the list or is a verb form."""
    extra = extra | supplement()
    if word in extra:
        return True
    lexicon = words()
    # Tanvin: the list may store «واقعاً» while the text drops the mark, or the reverse.
    if word.endswith("ا") and word + "\u064b" in lexicon:
        return True
    if any(base in lexicon or base in extra for base in _strip_noun(word)):
        return True
    if is_verb(word):
        return True
    for pre in PREFIXES:
        rest = word[len(pre):].lstrip(ZWNJ)
        if word.startswith(pre) and len(rest) >= 3 and (rest in lexicon or is_verb(rest)
                                                         or any(b in lexicon for b in _strip_noun(rest))):
            return True
    if ZWNJ in word:
        return all(part in lexicon or part in NOUN_SUFFIXES or part in extra or is_verb(part)
                   or any(b in lexicon for b in _strip_noun(part))
                   for part in word.split(ZWNJ) if part)
    return False


def edits1(word):
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes = [a + b[1:] for a, b in splits if b]
    swaps = [a + b[1] + b[0] + b[2:] for a, b in splits if len(b) > 1]
    replaces = [a + c + b[1:] for a, b in splits if b for c in LETTERS]
    inserts = [a + c + b for a, b in splits for c in LETTERS]
    return set(deletes + swaps + replaces + inserts)


def suggest(word, limit=3):
    """Closest known words, most frequent first: edit distance 1, then a split into two words."""
    lexicon = words()
    cands = {w for w in edits1(word) if w in lexicon} if len(word) >= 3 else set()
    ranked = sorted(cands, key=lambda w: -lexicon[w][0])[:limit]
    if len(ranked) < limit and len(word) >= 4:
        splits = []
        for i in range(2, len(word) - 1):
            a, b = word[:i], word[i:]
            if a in lexicon and b in lexicon and lexicon[a][0] > 1000 and lexicon[b][0] > 1000:
                splits.append((min(lexicon[a][0], lexicon[b][0]), a + " " + b))
        ranked += [s for _, s in sorted(splits, reverse=True)][: limit - len(ranked)]
    return ranked


WORD_RE = re.compile("[" + LETTERS + "ًٌٍَُِّْٰٔ" + ZWNJ + "]+")
