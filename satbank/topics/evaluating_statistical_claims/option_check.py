"""Decide all four printed options from the printed page, and check only one holds.

`satbank check` asks whether the key is right. It never asks whether a
*distractor* is also right -- and in a topic whose options are sentences, that
is the whole risk: an item that offers both "the sampling method is flawed"
and "the survey sample is biased" under a convenience sample has two correct
answers and passes all seven checks.

It is also the only check that can catch the failure this topic was rejected
for twice. A template that has been *told* the answer and an audit that has
been told the same answer agree with each other forever. This script is not
told: it reads the stem to find out how the units were chosen and what was
reported, reads the four options to find out what each of them claims, and
applies the rules itself.

    PYTHONPATH=. python3 satbank/topics/evaluating_statistical_claims/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 800 --template esc.generalize
    PYTHONPATH=. python3 .../option_check.py --selftest   # show the checks can fail

What it takes from the engine: `generate` and `ItemError`, nothing else -- no
template, no solver, no `audit.py`. What it takes from the topic: the study
catalogues, as **vocabulary and containment facts** only (that a school lies
in a county, that this scenario's population is called "all city residents").
Those cannot be recovered from the page by any reader, in the same way that
Two-Variable Data's checker cannot recover a scatterplot's units from its
pixels. Which option a study licenses is decided here, from the page, every
time -- and `--selftest` proves that each of those decisions can fail.
"""

from __future__ import annotations

import argparse
import re
import sys

from satbank.item import ItemError
from satbank.registry import generate
from satbank.topics.evaluating_statistical_claims.families.claims import INFER
from satbank.topics.evaluating_statistical_claims.families.conclude import TRIALS
from satbank.topics.evaluating_statistical_claims.families.method import STUDIES
from satbank.topics.evaluating_statistical_claims.families.quality_easy import (
    EASY_SELF, EASY_SUBGROUP)
from satbank.topics.evaluating_statistical_claims.families.supply_alt import POLLS
from satbank.topics.evaluating_statistical_claims.families.table_alt import TABLES_ALT
from satbank.topics.evaluating_statistical_claims.families.table_wide import (
    TABLES_ALT_WIDE, TABLES_WIDE)
from satbank.topics.evaluating_statistical_claims.families.generalize_med import GEN_MED
from satbank.topics.evaluating_statistical_claims.families.inference_med import (
    INFER_MED)
from satbank.topics.evaluating_statistical_claims.world import SCOPES, TABLES

ROMAN = ("I", "II", "III")


class Unreadable(Exception):
    """The printed item is not something this reader understands.

    Raised rather than swallowed: a reader that quietly stops reading reports
    no defects, which is indistinguishable from an item with none.
    """


class Defect(Exception):
    """The printed item has no single defensible answer, or the wrong one."""


def keyed(item) -> str:
    return item.choices["ABCD".index(item.answer)]


def _one(hits: list, what: str, item) -> str:
    if len(hits) != 1:
        raise Defect(f"{len(hits)} of the four options {what}: {hits}")
    return hits[0]


def _is_key(hit: str, item, why: str) -> None:
    if hit != keyed(item):
        raise Defect(f"the option that {why} is {hit!r}, but the key is "
                     f"{keyed(item)!r}")


def numbers(text: str) -> list[int]:
    return [int(t.replace(",", "")) for t in re.findall(r"\d[\d,]*", text)]


# ------------------------------------------------------------- the scope pair
#
# Read off the page: how the units were chosen, the population they were
# chosen from, and what population each option names. Then the rule --
# random selection reaches the frame, anything else reaches only the units
# measured -- and the answer is the largest option the study reaches.

RANDOM_WORDS = re.compile(r"\bat random\b|\brandomly selected\b|\brandom sample\b")
NOT_RANDOM_WORDS = re.compile(r"\bwas formed\b|\bvolunteered\b")


def _selection(stem: str) -> bool:
    """True when the page says the units were selected at random."""
    yes, no = bool(RANDOM_WORDS.search(stem)), bool(NOT_RANDOM_WORDS.search(stem))
    if yes == no:
        raise Unreadable(f"the stem says neither or both of random and not: {stem!r}")
    return yes


def _rx(frag: str) -> re.Pattern:
    """A fragment as a pattern, with its numeric slot left open.

    The catalogue writes "that scored {hi} or more points"; the page prints a
    number there, and the reader must match what the page printed rather than
    fill the slot in from the parameters.
    """
    return re.compile(re.escape(frag).replace(r"\{hi\}", r"\d+")
                      .replace(r"\{cut\}", r"\d+"))


def _place_in(sc, stem: str):
    """Which place the stem says the units were drawn from, and where it says it.

    Every place the catalogue knows is looked for; a phrase that sits inside a
    longer one that also matched is not a separate match, and of what is left
    the last one is the one the sampling sentence names.
    """
    dim = sc.dim("place")
    found = []
    for value, val in dim.values.items():
        for m in re.finditer(re.escape(val.stem), stem):
            found.append((m.start(), m.end(), value))
    keep = [f for f in found
            if not any(g is not f and g[0] <= f[0] and f[1] <= g[1] for g in found)]
    if not keep:
        raise Unreadable("the stem names no place this context knows")
    keep.sort()
    return keep[-1][2], keep[-1][0]


def _frame(sc, stem: str) -> dict:
    """The population the stem says the sample was drawn from."""
    place, at = _place_in(sc, stem)
    start = stem.rfind(". ", 0, at) + 1
    window = stem[start:at]
    spec = {"place": place}
    for d in sc.dims:
        if d.slot == "place":
            continue
        hit = [v for v, val in d.values.items()
               if val.frag and _rx(val.frag).search(window)]
        if len(hit) > 1:
            raise Unreadable(f"the stem names two values of {d.name!r}")
        spec[d.name] = hit[0] if hit else next(v for v, val in d.values.items()
                                               if val.parent is None)
    return spec


def _up(dim, value):
    out, v = [], value
    while v is not None:
        out.append(v)
        v = dim.values[v].parent
    return out


def _shut(sc, spec: dict) -> dict:
    out = dict(spec)
    for _ in range(len(sc.dims) + 1):
        was = dict(out)
        for d in sc.dims:
            for other, val in sc.implies.get((d.name, out[d.name]), {}).items():
                if out[other] in _up(sc.dim(other), val):
                    out[other] = val
        if was == out:
            break
    return out


def _in(sc, a: dict, b: dict) -> bool:
    a, b = _shut(sc, a), _shut(sc, b)
    return all(b[d.name] in _up(d, a[d.name]) for d in sc.dims)


def _option_population(sc, text: str):
    """The population an option names, or None when it names measured units.

    The sentence is taken apart: the article, the unit noun and one fragment
    per dimension have to account for every word of it. An option that has
    lost a qualifier parses to a different population; one that gained a word
    leaves a remainder and is refused.
    """
    if not text.startswith(sc.article):
        return None
    rest = text[len(sc.article):]
    if sc.unit not in rest:
        return None
    rest = rest.replace(sc.unit, "", 1)
    spec = {}
    for d in sc.dims:
        hit = [v for v, val in d.values.items()
               if val.frag and _rx(val.frag).search(rest)]
        if len(hit) > 1:
            raise Unreadable(f"{text!r} names two values of {d.name!r}")
        if hit:
            spec[d.name] = hit[0]
            rest = _rx(d.values[hit[0]].frag).sub("", rest, count=1)
        else:
            spec[d.name] = next(v for v, val in d.values.items()
                                if val.parent is None)
    return spec if not rest.strip() else None


def _check_table(item) -> None:
    """The table has to add up, and to report the part of the sample the stem
    says it reports."""
    rows = item.table
    body = [[int(c.replace(",", "")) for c in r[1:]] for r in rows[1:]]
    for r in body:
        if r[-1] != sum(r[:-1]):
            raise Defect(f"a table row does not add up: {r}")
    for j in range(len(body[0])):
        if body[-1][j] != sum(r[j] for r in body[:-1]):
            raise Defect(f"table column {j} does not add up")
    total = body[-1][-1]
    said = re.search(r"information for the ([\d,]+) ", item.stem)
    if said is None or int(said.group(1).replace(",", "")) != total:
        raise Defect("the stem and the table disagree about how many units the "
                     "table reports")


def _check_table_alt(item) -> None:
    """The same, for the alt wordings: the table adds up, and the sentence that
    introduces the table names its total as the first number it prints."""
    rows = item.table
    body = [[int(c.replace(",", "")) for c in r[1:]] for r in rows[1:]]
    for r in body:
        if r[-1] != sum(r[:-1]):
            raise Defect(f"a table row does not add up: {r}")
    for j in range(len(body[0])):
        if body[-1][j] != sum(r[j] for r in body[:-1]):
            raise Defect(f"table column {j} does not add up")
    said = [s for s in re.split(r"(?<=[.?]) ", item.stem) if "table" in s]
    if len(said) != 1 or not numbers(said[0]):
        raise Unreadable("no single sentence introduces the table")
    if numbers(said[0])[0] != body[-1][-1]:
        raise Defect("the stem and the table disagree about how many units the "
                     "table reports")


def read_scope(item, book=None, check_table=None) -> None:
    # which study the page describes, found by its own wording -- the item's
    # parameters are not consulted anywhere in this reader
    _, sc = _context(book or {**SCOPES, **TABLES}, item.stem, lambda d: d.draw)
    at_random = _selection(item.stem)
    frame = _frame(sc, item.stem)
    if item.table:
        (check_table or _check_table)(item)

    _, at = _place_in(sc, item.stem)
    start = item.stem.rfind(". ", 0, at) + 1
    told = numbers(item.stem[start:at])
    read = []
    for text in item.choices:
        spec = _option_population(sc, text)
        size = None
        if spec is None:
            got = numbers(text)
            if not got:
                raise Unreadable(f"{text!r} names neither a population nor a group")
            size = got[0]
        read.append(dict(text=text, spec=spec, size=size))

    same = [_shut(sc, r["spec"]) for r in read if r["spec"]]
    if len(same) != len({tuple(sorted(x.items())) for x in same}):
        raise Defect(f"two options name the same population: {item.choices}")
    measured = [r for r in read if r["spec"] is None]
    if measured and told and max(r["size"] for r in measured) != told[0]:
        raise Defect(f"the largest group of measured units is "
                     f"{max(r['size'] for r in measured)}, but the stem sampled "
                     f"{told[0]}")

    def reaches(a, b) -> bool:
        if a is b:
            return True
        if b["spec"] is None:
            return a["spec"] is None and a["size"] <= b["size"]
        if a["spec"] is None:
            return _in(sc, frame, b["spec"])
        return _in(sc, a["spec"], b["spec"])

    live = [r for r in read
            if r["spec"] is None or (at_random and _in(sc, r["spec"], frame))]
    top = [r["text"] for r in live if all(reaches(o, r) for o in live)]
    _is_key(_one(top, "is the largest population the study reaches", item),
            item, "is the largest population the study reaches")


# ------------------------------------------------- what one sample establishes

OF_ALL = re.compile(r"^Of all\b")
IF_ANOTHER = re.compile(r"^If another\b")
IF_OTHER = re.compile(r"^If [\d,]+ .*\bfrom a different\b")
OF_THE = re.compile(r"^Of the ([\d,]+) \w+ surveyed, ([\d,]+)(%| percent)?[ ,]")
OVER_HALF = re.compile(r"^More than half of the ([\d,]+) \w+ surveyed\b")


def _subset(label: str) -> tuple:
    if label in ("Neither", "None"):
        return ()
    return tuple(sorted(ROMAN.index(r) for r in re.findall(r"\bI+\b", label)))


def read_must_be_true(item) -> None:
    head, *lines = item.stem.split("\n")
    if not lines:
        raise Unreadable("no numbered statements in the stem")
    # not \b after the sign: a per-cent sign is not a word character, so a
    # word boundary after it never matches and the reader would stop reading
    said = re.search(r"(\d[\d,]*)(%| percent)(?!\w)", head)
    if said is None:
        raise Unreadable("the stem reports no percentage")
    pct = int(said.group(1).replace(",", ""))
    sample = numbers(head)
    if not sample:
        raise Unreadable("the stem reports no sample size")
    n = sample[0]

    truth = []
    for i, raw in enumerate(lines):
        line = re.sub(r"^(?:[IV]+|\d+)\.\s*", "", raw)
        if OF_ALL.match(line) or IF_ANOTHER.match(line) or IF_OTHER.match(line):
            holds = False               # a sample estimates; it does not fix
        elif OVER_HALF.match(line):
            holds = pct > 50
        else:
            m = OF_THE.match(line)
            if m is None:
                raise Unreadable(f"no rule for the statement {line!r}")
            if int(m.group(1).replace(",", "")) != n:
                raise Defect(f"statement {ROMAN[i]} reports a sample of "
                             f"{m.group(1)}, but {n} were surveyed")
            value = int(m.group(2).replace(",", ""))
            holds = value == pct if m.group(3) else value * 100 == pct * n
        if holds:
            truth.append(i)
    want = tuple(truth)

    seen = [_subset(c) for c in item.choices]
    if len(set(seen)) != 4:
        raise Defect(f"two options name the same set of statements: {item.choices}")
    hits = [c for c, s in zip(item.choices, seen) if s == want]
    _is_key(_one(hits, "name the statements that must be true", item),
            item, "names exactly the statements that must be true")


# ------------------------------------------------------- the drawn inference

MOST = re.compile(r"^Most (?P<pop>.+?) will (?P<verb>.+)\.$")
ATLEAST = re.compile(r"^At least (?P<p>[\d.]+)% of (?P<pop>.+?) will (?P<verb>.+)\.$")
EVERY = re.compile(r"^All (?P<pop>.+?) will (?P<verb>.+)\.$")


def _fits(text: str, stem: str) -> bool:
    """Does the printed stem carry every slot-free chunk of this wording, in order?

    A stem that drifted from the wording it was built out of matches nothing,
    so the reader refuses it rather than guessing which study it describes.
    """
    chunks = [c.strip() for c in re.split(r"\{\w+\}", text) if len(c.strip()) > 20]
    at = 0
    for c in chunks:
        at = stem.find(c, at)
        if at < 0:
            return False
    return bool(chunks)


def _context(book: dict, stem: str, get=lambda d: d["draw"]):
    """Which catalogue entry the printed stem came from."""
    out = []
    for name, d in book.items():
        texts = get(d)
        texts = texts if isinstance(texts, dict) else {None: texts}
        if any(_fits(t, stem) for t in texts.values()):
            out.append((name, d))
    if len(out) != 1:
        raise Unreadable(f"{len(out)} catalogue entries match this stem")
    return out[0]


def read_inference(item) -> None:
    _, d = _context(INFER, item.stem)
    said = re.search(r"Of those surveyed, (\d+)% said they (.+?)\.", item.stem)
    if said is None:
        raise Unreadable("the stem reports no result")
    pct, phrase = int(said.group(1)), said.group(2)
    if phrase not in d["said"]:
        raise Unreadable(f"{phrase!r} is not a response this study offers")
    reported = d["verb"][d["said"].index(phrase)]
    other = d["verb"][1 - d["said"].index(phrase)]
    major = reported if pct > 50 else other

    hits = []
    for text in item.choices:
        m = MOST.match(text)
        if not (m or ATLEAST.match(text) or EVERY.match(text)):
            raise Unreadable(f"{text!r} is not an inference this reader knows")
        if m and m.group("pop") == d["frame"] and m.group("verb") == major:
            hits.append(text)
    _is_key(_one(hits, "the study licenses", item), item, "the study licenses")


# -------------------------------------------------- what the method supports

SAYS = (
    ("not_flawed", re.compile(r"^The sampling method is not flawed\b")),
    ("flawed", re.compile(r"^The sampling method is flawed\b")),
    ("biased", re.compile(r"^The survey sample is biased\b")),
    ("not_random", re.compile(r"^Those who responded to the \w+ were not a random "
                              r"sample\b")),
    ("random_remedy", re.compile(r"^The survey sample should have been selected at "
                                 r"random\b")),
)
NOT_METHOD = (
    ("pop_value", re.compile(r"^(It shows that the majority of|The mean |The level )")),
    ("too_small", re.compile(r"^A determination about .* the sample size is too "
                             r"small\.$")),
    ("remedy_sub", re.compile(r"^The survey sample should have (included more|"
                              r"consisted entirely of)\b")),
    ("pct_sum", re.compile(r"^The percentages do not add up to 100%")),
    ("not_fifty", re.compile(r"^There were not 50% ")),
    ("more_time", re.compile(r"^The show did not allow viewers enough time\b")),
)


def read_sample_quality(item, book=None) -> None:
    name, d = _context(book or STUDIES, item.stem)
    pop = d["pop_all"]
    # the rule, read off the page: the estimate is unbiased exactly when the
    # page says the units were selected at random from the population asked about
    m = re.search(r"at random from ([^.]*)", item.stem)
    sound = bool(m) and m.group(1).startswith(pop)
    explains = "best explains why the results are unlikely to represent" in item.stem

    hits = []
    for text in item.choices:
        kind = next((k for k, rx in SAYS if rx.match(text)), None)
        if kind is not None:
            if (kind == "not_flawed") == sound:
                hits.append(text)
            continue
        other = next((k for k, rx in NOT_METHOD if rx.match(text)), None)
        if other is None:
            raise Unreadable(f"no rule for the statement {text!r}")
        # true of the responses, and silent about who was asked -- so it can
        # only be printed where the question asks for an explanation
        if other == "not_fifty" and not explains:
            raise Defect(f"{text!r} is true as printed, and the question does not "
                         f"ask for an explanation, so the item has two answers")
    _is_key(_one(hits, "hold of this sampling method", item),
            item, "holds of this sampling method")


def read_sample_quality_remedy(item, book) -> None:
    """The corrected easy siblings: the same reading, and a remedy "selected at
    random from F" counts only when F is the population the stem asks about
    (a random draw from the group already asked is no remedy)."""
    name, d = _context(book, item.stem)
    pop = d["pop_all"]
    m = re.search(r"at random from ([^.]*)", item.stem)
    sound = bool(m) and m.group(1).startswith(pop)
    hits = []
    for text in item.choices:
        kind = next((k for k, rx in SAYS if rx.match(text)), None)
        if kind == "random_remedy":
            frame = re.match(r"^The survey sample should have been selected at "
                             r"random from (.+)\.$", text)
            if frame is None:
                raise Unreadable(f"no population in the remedy {text!r}")
            if frame.group(1) != pop:
                continue                    # random, but from the wrong group
        if kind is not None:
            if (kind == "not_flawed") == sound:
                hits.append(text)
            continue
        if next((k for k, rx in NOT_METHOD if rx.match(text)), None) is None:
            raise Unreadable(f"no rule for the statement {text!r}")
    _is_key(_one(hits, "hold of this sampling method", item),
            item, "holds of this sampling method")


# ------------------------------------------------- association against cause

CAUSE = re.compile(r"^The (.+) causes an increase in (.+) for (?P<pop>.+)\.$")
ASSOC = re.compile(r"^There is an association between the (.+) and an increase "
                   r"in (.+) for (?P<pop>.+)\.$")
ASSIGNED = re.compile(r"\brandomly assigned them to two groups\b")
CHOSEN = re.compile(r"\bselected [\d,]+ \w+ at random from\b")


def read_conclusion(item) -> None:
    _, d = _context(TRIALS, item.stem)
    assigned = bool(ASSIGNED.search(item.stem))
    at_random = bool(CHOSEN.search(item.stem))
    reach = 1 if at_random else 0
    n = numbers(item.stem)[0]
    level = {d["sample"].format(n=n): 0, d["frame"]: 1, d["wider"]: 2}

    read = []
    for text in item.choices:
        c, a = CAUSE.match(text), ASSOC.match(text)
        if not (c or a):
            raise Unreadable(f"{text!r} is neither a causal nor an associative claim")
        pop = (c or a).group("pop")
        if pop not in level:
            raise Unreadable(f"{text!r} is about a group the stem never names")
        read.append((1 if c else 0, level[pop], text))
    live = [r for r in read if r[1] <= reach and (assigned or r[0] == 0)]
    top = [r[2] for r in live if all(r[0] >= o[0] and r[1] >= o[1] for o in live)]
    _is_key(_one(top, "is the strongest conclusion the design supports", item),
            item, "is the strongest conclusion the design supports")


# ------------------------------------------- the two supply alts (wave m1)

SEL_RANDOM = re.compile(r"\bat random from\b|\brandom sample\b|\brandomly selected\b")
SEL_OTHER = re.compile(r"\bvolunteer(?:ed|s)?\b|\bsigned (?:up|them up)\b|\boffered\b")
ASG_RANDOM = re.compile(r"\brandomly assigned\b|\bassigned\b[^.]*?\bat random\b")
ASG_OTHER = re.compile(r"\b(?:choose|chose|decided|picked) which\b")
CAUSE_YES = re.compile(r"^The [\w ]+ may have caused the difference\b")
CAUSE_NO = re.compile(r"\bcausation is not supported\.$|^Neither causation\b")
REACH_YES = re.compile(r"\bmay apply to (?P<pop>[^,.]+)")
REACH_NO = re.compile(r"\bgeneralizing to (?P<pop>.+?) is not supported\.$|"
                      r"^Neither causation nor generalizing to (?P<pop2>.+?) is "
                      r"supported\.$")


def _exactly_one(stem: str, yes: re.Pattern, no: re.Pattern, what: str) -> bool:
    y, n = bool(yes.search(stem)), bool(no.search(stem))
    if y == n:
        raise Unreadable(f"the stem says neither or both of random and not {what}")
    return y


def read_supply_conclusion_alt(item) -> None:
    """Random selection earns the population, random assignment earns a cause;
    each option makes one claim of each kind, and the design decides both."""
    selected = _exactly_one(item.stem, SEL_RANDOM, SEL_OTHER, "selection")
    assigned = _exactly_one(item.stem, ASG_RANDOM, ASG_OTHER, "assignment")
    hits, pops = [], set()
    for text in item.choices:
        cause = (bool(CAUSE_YES.search(text)), bool(CAUSE_NO.search(text)))
        ry, rn = REACH_YES.search(text), REACH_NO.search(text)
        if cause[0] == cause[1] or bool(ry) == bool(rn):
            raise Unreadable(f"{text!r} does not make one claim of each kind")
        pops.add(ry.group("pop") if ry else (rn.group("pop") or rn.group("pop2")))
        if cause[0] == assigned and bool(ry) == selected:
            hits.append(text)
    if len(pops) != 1:
        raise Defect(f"the options name different populations: {sorted(pops)}")
    _is_key(_one(hits, "fit the design", item), item, "fits the design")


NOT_RANDOM_METHOD = re.compile(r"^(Survey|Post|Email|Announce|Print|Place|Leave|"
                               r"Add|Ask)\b")


def read_sampling_method_alt(item) -> None:
    """Unbiased means drawn at random from a list of everyone, or from every part
    in proportion to its size; read each printed method for which it is."""
    _, d = _context(POLLS, item.stem, lambda d: d["stem"])
    whole = re.compile(r"\bfrom " + re.escape(d["whole"]) + r"\.$")
    hits = []
    for text in item.choices:
        if NOT_RANDOM_METHOD.match(text):
            if "random" in text.lower():
                raise Unreadable(f"{text!r} mixes a handy sample with a random one")
            continue
        if not text.startswith("Randomly select "):
            raise Unreadable(f"no rule for the method {text!r}")
        each = " from each " in text
        if (whole.search(text) and not each) or (
                each and "in proportion to its share" in text
                and not text.endswith(" only.")):
            hits.append(text)
    _is_key(_one(hits, "give every member a fair route in", item), item,
            "gives every member of the population a fair route into the sample")


def read_sampling_method_alt2(item) -> None:
    """The same rule for the corrected sibling, whose wrong methods also draw at
    random (from one part's list, or a list of only some members) or share the
    sample out by size (a quota filled by whoever is at hand). Only a random
    draw from the list of everyone, or a random draw from every part in
    proportion to its size, is fair."""
    _, d = _context(POLLS, item.stem, lambda d: d["stem"])
    whole = re.compile(r"\bfrom " + re.escape(d["whole"]) + r"\.$")
    hits = []
    for text in item.choices:
        if not text.startswith("Randomly select "):
            if "random" in text.lower():
                raise Unreadable(f"{text!r} mixes a handy sample with a random one")
            continue                    # whoever replies or is at hand, however shared
        each = " from each " in text
        if (whole.search(text) and not each) or (
                each and "in proportion to its share" in text
                and not text.endswith(" only.")):
            hits.append(text)
    _is_key(_one(hits, "give every member a fair route in", item), item,
            "gives every member of the population a fair route into the sample")


# ------------------------------------------- wave m2: the medium tier

SAID_COUNT = re.compile(r"(\d[\d,]*)(?: of the ([\d,]+) \w+)? said they (.+?)\.")


def read_inference_med1(item) -> None:
    """The count decides the majority; the frame decides the group; only "most"
    of the sampled group, in the majority's direction, is licensed."""
    _, d = _context(INFER_MED, item.stem)
    n = numbers(item.stem)[0]
    said = SAID_COUNT.search(item.stem)
    if said is None:
        raise Unreadable("the stem reports no count")
    k = int(said.group(1).replace(",", ""))
    if said.group(2) and int(said.group(2).replace(",", "")) != n:
        raise Defect("the count is out of a different number than were sampled")
    if not 0 < k < n:
        raise Defect(f"{k} of {n} is not a part of the sample")
    if 2 * k == n:
        raise Defect("an even split supports no majority")
    phrase = said.group(3)
    if phrase not in d["said"]:
        raise Unreadable(f"{phrase!r} is not a response this study offers")
    i = d["said"].index(phrase)
    major = d["verb"][i] if 2 * k > n else d["verb"][1 - i]

    hits = []
    for text in item.choices:
        m = MOST.match(text)
        if not (m or ATLEAST.match(text) or EVERY.match(text)):
            raise Unreadable(f"{text!r} is not an inference this reader knows")
        if m and m.group("pop") == d["frame"] and m.group("verb") == major:
            hits.append(text)
    _is_key(_one(hits, "the study licenses", item), item, "the study licenses")


M_FALSE = (re.compile(r"^The mean .* for all\b"), re.compile(r"^If another\b"),
           re.compile(r"^If [\d,]+ \w+ were selected at random from (?:the harvest at )?"
                      r"a different\b"),
           re.compile(r"^Each of the\b"))
M_SAME = re.compile(r"^The mean .* for the ([\d,]+) \w+ in the sample is "
                    r"(\d[\d,]*(?:\.\d+)?)\.$")
M_SOME = re.compile(r"^At least one of the ([\d,]+) \w+ in the sample \D*?"
                    r"(\d[\d,]*(?:\.\d+)?) [^\d]*\b(?:or more|or longer)\b")
M_EST = re.compile(r"^The sample’s mean is an estimate of the mean .* for all\b"
                   r"(?!.*\bdifferent\b)")
M_TOTAL = re.compile(r"^Together, the ([\d,]+) \w+ in the sample \D*?"
                     r"(\d[\d,]*(?:\.\d+)?) [^\d]*\.$")


def read_mean_claims(item) -> None:
    """Statements about one random sample's mean, each decided from the page."""
    from fractions import Fraction
    head, *lines = item.stem.split("\n")
    if not lines:
        raise Unreadable("no numbered statements in the stem")
    n = numbers(head)[0]
    means = re.findall(r"(?<![\d,.])(\d[\d,]*\.\d+)(?![\d])", head)
    if len(means) != 1:
        raise Unreadable(f"the stem reports {len(means)} decimal means")
    mean = Fraction(means[0].replace(",", ""))

    def val(t: str) -> Fraction:
        return Fraction(t.replace(",", ""))

    truth = []
    for i, raw in enumerate(lines):
        line = re.sub(r"^(?:[IV]+|\d+)\.\s*", "", raw)
        if any(rx.match(line) for rx in M_FALSE):
            holds = False           # estimate, not fact; nothing about one unit
        elif M_EST.match(line):
            holds = True            # a random sample's mean estimates its population's
        else:
            same, some, tot = M_SAME.match(line), M_SOME.match(line), M_TOTAL.match(line)
            got = same or some or tot
            if got is None:
                raise Unreadable(f"no rule for the statement {line!r}")
            if int(val(got.group(1))) != n:
                raise Defect(f"statement {ROMAN[i]} is about {got.group(1)} units, "
                             f"but {n} were sampled")
            if same:
                holds = val(same.group(2)) == mean
            elif some:
                holds = val(some.group(2)) <= mean
            else:
                holds = val(tot.group(2)) == n * mean
        if holds:
            truth.append(i)
    seen = [_subset(c) for c in item.choices]
    if len(set(seen)) != 4:
        raise Defect(f"two options name the same set of statements: {item.choices}")
    hits = [c for c, sub in zip(item.choices, seen) if sub == tuple(truth)]
    _is_key(_one(hits, "name the statements that must be true", item),
            item, "names exactly the statements that must be true")


READERS = {
    "esc.generalize": (read_scope, "the largest population the study reaches"),
    "esc.generalize_table": (read_scope, "the same, with the table read back"),
    "esc.must_be_true": (read_must_be_true, "which statements a sample establishes"),
    "esc.inference": (read_inference, "the inference the frame and majority allow"),
    "esc.sample_quality": (read_sample_quality, "what the sampling method supports"),
    "esc.conclusion": (read_conclusion, "association or cause, and for whom"),
    "esc.generalize_table_alt1": (
        lambda item: read_scope(item, TABLES_ALT, _check_table_alt),
        "the table question in new studies"),
    "esc.study_conclusion_supply_alt1": (read_supply_conclusion_alt,
                                         "cause from assignment, reach from selection"),
    "esc.sampling_method_supply_alt1": (read_sampling_method_alt,
                                        "the unbiased way to choose the sample"),
    "esc.sample_quality_easy1": (
        lambda item: read_sample_quality(item, EASY_SUBGROUP),
        "a subgroup sample, as in item 1.1"),
    "esc.sample_quality_easy2": (
        lambda item: read_sample_quality(item, EASY_SELF),
        "a self-selected or convenience sample"),
    "esc.generalize_med1": (lambda item: read_scope(item, GEN_MED),
                            "item 2.2's shape: the frame and its stretches"),
    "esc.inference_med1": (read_inference_med1,
                           "the licensed inference, from a count"),
    "esc.mean_claims": (read_mean_claims, "which statements about a mean must hold"),
    # meeting 2026-12-07 task 5: the corrected siblings
    "esc.generalize_table_alt2": (
        lambda item: read_scope(item, TABLES_WIDE, _check_table),
        "the table question, with a population wider than the frame"),
    "esc.generalize_table_alt3": (
        lambda item: read_scope(item, TABLES_ALT_WIDE, _check_table_alt),
        "the same, in the alt1 studies"),
    "esc.sampling_method_supply_alt2": (read_sampling_method_alt2,
                                        "the fair way to choose, among look-alikes"),
    "esc.sample_quality_easy1_alt1": (
        lambda item: read_sample_quality_remedy(item, EASY_SUBGROUP),
        "item 1.1's shape, with a random draw from the wrong group"),
    "esc.sample_quality_easy2_alt1": (
        lambda item: read_sample_quality_remedy(item, EASY_SELF),
        "the same, for a self-selected or convenience sample"),
}


# ------------------------------------ meeting 2026-12-07 task 3: scenario siblings
#
# The stem is a scenario-library setup or the template's own account of how the
# sample was taken, a result sentence, and the question. No catalogue is read:
# the page prints how many units the sample was drawn from, and every option
# must name exactly that group, so the reader takes the frame off the page.

_RESULT = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<p>\d+)% (?P<t>[^.]+)\. ")
_NOT_RANDOM_HOW = re.compile(r"\b(could be reached|chose to answer|most recent|on the list|easiest to "
                             r"reach)\b")


def _random_page(stem: str) -> bool:
    """How the sample was taken, read off the page: at random, or not."""
    yes = bool(re.search(r"\brandom(ly)?\b", stem))
    no = bool(_NOT_RANDOM_HOW.search(stem))
    if yes == no:
        raise Unreadable(f"the stem says neither or both of random and not: {stem!r}")
    return yes


def _result(stem: str):
    m = _RESULT.search(stem)
    if not m:
        raise Unreadable("the stem reports no result for the sample")
    n = int(m.group("n").replace(",", ""))
    before = [v for v in numbers(stem[:m.start()]) if v > n]
    if len(before) != 1:
        raise Unreadable("the stem does not print one population larger than the sample")
    if n not in numbers(stem[:m.start()]):
        raise Unreadable("the result names a sample the stem never drew")
    return n, before[0], int(m.group("p")), m.group("many"), m.group("t")


_INFER_ALT = re.compile(r"^(?P<q>Most of|Fewer than half of|At least \d+% of|At most \d+% of|All of|None of) "
                        r"the (?P<N>[\d,]+) (?P<rest>.+)\.$")


def read_inference_alt1(item) -> None:
    """Random selection from the N units the page prints licenses a claim about
    those N only, in the sample's majority direction, and no stronger than
    "most" or "fewer than half"."""
    if not _random_page(item.stem):
        raise Defect("the inference item's sample is not random, so no inference is licensed")
    n, N, pct, many, trait = _result(item.stem)
    hits = []
    for text in item.choices:
        m = _INFER_ALT.match(text)
        if not m or m.group("rest") != f"{many} {trait}":
            raise Unreadable(f"{text!r} is not an inference about the sampled units and the trait")
        if int(m.group("N").replace(",", "")) != N:
            raise Defect(f"{text!r} names a group the sample was not drawn from")
        if (m.group("q") == "Most of" and pct > 50) or (m.group("q") == "Fewer than half of" and pct < 50):
            hits.append(text)
    _is_key(_one(hits, "the sample licenses", item), item, "the sample licenses")


_COUNT = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<k>[\d,]+) (?P<t>[^.]+)\. (Which|Based)")


def read_inference_med1_alt1(item) -> None:
    """The count decides the majority; the frame the setup prints decides the
    group; only "most" or "fewer than half" of that group is licensed."""
    if not _random_page(item.stem):
        raise Defect("the inference item's sample is not random, so no inference is licensed")
    m = _COUNT.search(item.stem)
    if not m:
        raise Unreadable("the stem reports no count of the sample")
    n, k = int(m.group("n").replace(",", "")), int(m.group("k").replace(",", ""))
    head = numbers(item.stem[:m.start()])
    big = [v for v in head if v > n]
    if n not in head or len(big) != 1:
        raise Unreadable("the setup does not print the sample and one population")
    N, many, trait = big[0], m.group("many"), m.group("t")
    hits = []
    for text in item.choices:
        o = _INFER_ALT.match(text)
        if not o or o.group("rest") != f"{many} {trait}":
            raise Unreadable(f"{text!r} is not an inference about the sampled units and the trait")
        if int(o.group("N").replace(",", "")) != N:
            raise Defect(f"{text!r} names a group the sample was not drawn from")
        if (o.group("q") == "Most of" and 2 * k > n) or (o.group("q") == "Fewer than half of" and 2 * k < n):
            hits.append(text)
    _is_key(_one(hits, "the sample licenses", item), item, "the sample licenses")


def read_must_be_true_alt1(item) -> None:
    """Each numbered statement judged from the page: about all the population or
    any other sample, it need not hold; about the sample, it is arithmetic on the
    printed sample size and percent."""
    head, *lines = item.stem.split("\n")
    if not lines:
        raise Unreadable("no numbered statements in the stem")
    m = _RESULT.search(head + " ")
    if not m:
        raise Unreadable("the stem reports no result for the sample")
    n, pct = int(m.group("n").replace(",", "")), int(m.group("p"))
    truth = []
    for i, raw in enumerate(lines):
        line = re.sub(r"^[IV]+\.\s*", "", raw)
        if line.startswith("Of all ") or line.startswith("In any other random sample "):
            holds = False
        elif line.startswith("More than half of the "):
            if numbers(line)[0] != n:
                raise Defect(f"statement {ROMAN[i]} names a sample the stem never drew")
            holds = pct > 50
        else:
            s = re.match(r"^Of the ([\d,]+) .+? in the sample, ([\d,]+)(%?) ", line)
            if s is None:
                raise Unreadable(f"no rule for the statement {line!r}")
            if int(s.group(1).replace(",", "")) != n:
                raise Defect(f"statement {ROMAN[i]} reports a sample of {s.group(1)}, but {n} were drawn")
            v = int(s.group(2).replace(",", ""))
            holds = v == pct if s.group(3) else v * 100 == pct * n
        if holds:
            truth.append(i)
    seen = [_subset(c) for c in item.choices]
    if len(set(seen)) != 4:
        raise Defect(f"two options name the same set of statements: {item.choices}")
    hits = [c for c, sub in zip(item.choices, seen) if sub == tuple(truth)]
    _is_key(_one(hits, "name the statements that must be true", item),
            item, "names exactly the statements that must be true")


def read_sample_quality_easy1_alt2(item) -> None:
    """The population is the one the stem asks about; the sample came from one
    age group. A statement about the method holds when the method is unsound
    (and a remedy only when it draws at random from the whole population, not
    from an age group), and nothing said about the sample's answers or about
    other groups explains anything."""
    pm = re.search(r"what percent of the [\d,]+ (.+?) ", item.stem)
    if not pm:
        raise Unreadable("the stem names no population")
    sound = bool(re.search(r"\bat random\b", item.stem))
    if sound or not re.search(r"\bsurveyed [\d,]+ .+? from the \w+ age group\.", item.stem):
        raise Unreadable("the stem does not draw its sample from one age group")
    hits = []
    for text in item.choices:
        m = re.match(r"^(The survey sample is biased because it is not representative of|Those who responded "
                     r"to the survey were not a random sample of|The survey sample should have been selected "
                     r"at random from) all the (.+)\.$", text)
        if m:
            if " age group" not in m.group(2):
                if not m.group(2).startswith(pm.group(1)):
                    raise Defect(f"{text!r} is about a population the stem does not name")
                hits.append(text)
            elif not m.group(1).startswith("The survey sample should have been selected"):
                raise Unreadable(f"no rule for the statement {text!r}")
        elif not re.match(r"^(The survey sample should have (consisted entirely of|included more) |It shows "
                          r"that (most|fewer than half|half) of )", text):
            raise Unreadable(f"no rule for the statement {text!r}")
    _is_key(_one(hits, "hold of this sampling method", item), item, "holds of this sampling method")


_QUALITY_ALT = (
    ("not_flawed", re.compile(r"^The sampling method is not flawed and is likely to produce an unbiased "
                              r"estimate of this percent for all (?P<N>[\d,]+) ")),
    ("flawed", re.compile(r"^The sampling method is flawed and may produce a biased estimate of this "
                          r"percent for all (?P<N>[\d,]+) ")),
    ("pop_value", re.compile(r"^Of all (?P<N>[\d,]+) .+, \d+% ")),
    ("too_small", re.compile(r"^No conclusion should be drawn about all (?P<N>[\d,]+) .+ because the sample "
                             r"size is too small\.$")),
)


def read_sample_quality_alt1(item) -> None:
    """Only a statement about how the units were chosen can hold, and which one
    holds is settled by whether the page says they were chosen at random."""
    sound = _random_page(item.stem)
    n, N, pct, many, trait = _result(item.stem)
    hits = []
    for text in item.choices:
        kind = m = None
        for k, rx in _QUALITY_ALT:
            m = rx.match(text)
            if m:
                kind = k
                break
        if kind is None:
            raise Unreadable(f"no rule for the statement {text!r}")
        if int(m.group("N").replace(",", "")) != N:
            raise Defect(f"{text!r} is about a population the stem does not name")
        if kind in ("flawed", "not_flawed") and (kind == "not_flawed") == sound:
            hits.append(text)
    _is_key(_one(hits, "hold of this sampling method", item), item, "holds of this sampling method")


def read_sampling_method_alt3(item) -> None:
    """Fair means drawn at random from the list of all N the stem names, or at
    random from every age group in proportion to its share of those N."""
    m = re.search(r"what percent of the (?P<N>[\d,]+) ", item.stem)
    if not m:
        raise Unreadable("the stem names no population")
    whole = re.compile(r" from the list of all " + re.escape(m.group("N")) + r" [^.]+\.$")
    hits = []
    for text in item.choices:
        if not text.startswith("Randomly select "):
            if "random" in text.lower():
                raise Unreadable(f"{text!r} mixes a handy sample with a random one")
            continue                    # whoever replies or can be reached, however shared
        each = " from each " in text
        if (whole.search(text) and not each) or (
                each and "in proportion to its share of all " + m.group("N") in text):
            hits.append(text)
    _is_key(_one(hits, "give every member a fair route in", item), item,
            "gives every member of the population a fair route into the sample")


_GEN_POP = re.compile(r"Records show that these .+? fall into \d+ age groups\.")


def read_generalize_alt1(item) -> None:
    """A random draw from one age group reaches that age group; volunteers reach
    only the people who answered. The population, the age group sampled and the
    method are read off the page."""
    stem = item.stem
    random_ = bool(re.search(r"\bat random from the (\w+) age group\b", stem))
    volunteer = bool(re.search(r"\bvolunteered\b", stem))
    if random_ == volunteer:
        raise Unreadable("the stem says neither or both of random and volunteered")
    g = re.search(r"\b(?:at random from|invited the .+? in) the (\w+) age group\b", stem)
    pop = re.search(r"what percent of the ([\d,]+) ", stem)
    ans = re.search(r"Of the ([\d,]+) .+? who answered, ", stem)
    if not (g and pop and ans and _GEN_POP.search(stem)):
        raise Unreadable("the stem does not say who was sampled from what")
    hits = []
    for text in item.choices:
        if text.endswith(" who answered"):
            if numbers(text) != numbers(ans.group(1)):
                raise Defect(f"{text!r} is not the sample the stem reports")
            names = "sample"
        elif text.startswith("All the ") and text.endswith(" age group"):
            names = "frame" if text.endswith(f" the {g.group(1)} age group") else "other"
        elif text.startswith(f"All of the {pop.group(1)} "):
            names = "whole"
        else:
            raise Unreadable(f"{text!r} names no group the page describes")
        if names == ("frame" if random_ else "sample"):
            hits.append(text)
    _is_key(_one(hits, "are the largest group the survey reaches", item), item,
            "is the largest group the survey reaches")


READERS.update({
    "esc.inference_alt1": (read_inference_alt1, "the inference a random sample's majority allows"),
    "esc.inference_med1_alt1": (read_inference_med1_alt1, "the same, the majority worked out from a count"),
    "esc.sample_quality_alt1": (read_sample_quality_alt1, "what the printed method supports"),
    "esc.sampling_method_supply_alt3": (read_sampling_method_alt3, "the fair way to choose, among look-alikes"),
    "esc.generalize_alt1": (read_generalize_alt1, "the largest group a one-age-group sample reaches"),
    "esc.must_be_true_alt1": (read_must_be_true_alt1, "which statements a scenario sample establishes"),
    "esc.sample_quality_easy1_alt2": (read_sample_quality_easy1_alt2, "one age group asked for the whole"),
})


# ----------------------------------------------------------------- the driver

def sweep(name: str, draws: int, verbose: bool = False) -> tuple[int, list[str]]:
    reader = READERS[name][0]
    made, bad = 0, []
    for seed in range(draws):
        try:
            item = generate(name, seed)
        except ItemError:
            continue
        made += 1
        try:
            reader(item)
        except (Defect, Unreadable) as exc:
            bad.append(f"seed {seed}: {type(exc).__name__}: {exc}\n"
                       + item.pretty(show_reasons=False))
    return made, bad


def sources() -> tuple[int, list[str]]:
    """The eleven official items, read the same way.

    The sweep above covers what a free draw can reach, and one configuration
    it cannot: `check._prose` reads a bare "None" as an unrendered
    placeholder, so a free three-statement draw never lands on the empty
    answer, and item 2.3 -- whose three statements are all false -- would
    otherwise go unread.
    """
    import random as _r
    from satbank.topic import load_topics
    topic = load_topics()["evaluating_statistical_claims"]
    bad = []
    for src in topic.sources:
        item = src.build(_r.Random(0))
        try:
            READERS[item.template][0](item)
        except (Defect, Unreadable) as exc:
            bad.append(f"{src.id}: {type(exc).__name__}: {exc}")
    return len(topic.sources), bad


def _prove(label: str, build) -> bool:
    """Run a reader over a deliberately broken item and report what it caught."""
    try:
        build()
    except (Defect, Unreadable) as exc:
        print(f"  ok   {label}\n         caught: {exc}")
        return True
    print(f"  FAIL {label}\n         the reader passed an item it should refuse")
    return False


def selftest() -> int:
    """Eight injected faults. A check nobody has seen fail is worth nothing."""
    ok = True
    SCHOOL = dict(ctx="announcements", n=40, k=32, method="random",
                  wrongs=["sample", "any,school", "fourth,county"])

    def keyed_to(item, pick):
        item.answer = "ABCD"[next(i for i, c in enumerate(item.choices) if pick(c))]
        return item

    def swap(item, pick, text):
        item.choices = list(item.choices)
        item.choices[next(i for i, c in enumerate(item.choices) if pick(c))] = text
        return item

    # 1 -- the error this topic exists to test, keyed: past the sampling frame
    ok &= _prove("a scope item keyed to the population past the frame",
                 lambda: read_scope(keyed_to(generate("esc.generalize", 0, **SCHOOL),
                                             lambda c: "county" in c)))

    # 2 -- the stem's sampling method rewritten, the key left where it was
    def convenience_stem():
        item = generate("esc.generalize", 0, **SCHOOL)
        item.stem = item.stem.replace(
            "was selected at random from a certain school",
            "was formed from the students who arrived earliest at a certain school")
        read_scope(item)
    ok &= _prove("a scope item whose stem no longer samples at random",
                 convenience_stem)

    # 3 -- an option loses the qualifier that made it a different population
    ok &= _prove("a scope option that lost its qualifier in the rendering",
                 lambda: read_scope(swap(generate("esc.generalize", 0, **SCHOOL),
                                         lambda c: c == "All fourth-grade students "
                                                        "at the school",
                                         "All students at the school")))

    # 4 -- a headcount in a numbered statement that no longer matches the report
    def bad_count():
        item = generate("esc.must_be_true", 0, ctx="concession", n=200, p=87,
                        stmts=["population_exact", "count_sample"])
        item.stem = item.stem.replace("174 said", "176 said")
        read_must_be_true(item)
    ok &= _prove("a must-be-true item whose printed count stopped matching",
                 bad_count)

    # 5 -- two statements about the method that are both true
    ok &= _prove("a method item with two true verdicts on the page",
                 lambda: read_sample_quality(
                     swap(generate("esc.sample_quality", 0, ctx="playground", n=20,
                                   mean=24),
                          lambda c: c.startswith("A determination"),
                          "The survey sample is biased because it is not "
                          "representative of all the households in the community.")))

    # 6 -- a statement that is true of the responses and silent about the
    # method, on a page that asks which statement must be true
    ok &= _prove("a second true statement smuggled into a must-be-true item",
                 lambda: read_sample_quality(
                     swap(generate("esc.sample_quality", 0, ctx="playground", n=20,
                                   mean=24),
                          lambda c: c.startswith("A determination"),
                          "There were not 50% \u201cYes\u201d responses and 50% "
                          "\u201cNo\u201d responses.")))

    # 7 -- an observational study, keyed to the causal claim: the page never
    # says anything was randomly assigned
    ok &= _prove("a causal conclusion keyed where nothing was randomly assigned",
                 lambda: read_conclusion(keyed_to(
                     generate("esc.conclusion", 0, ctx="sleep_app", n=80, weeks=6,
                              selection="random", assignment=False,
                              wrongs=["cause_frame", "cause_wider",
                                      "association_wider"]),
                     lambda c: c == "The sleep app causes an increase in "
                                    "nightly sleep for the members of the health "
                                    "center.")))

    # 9 -- a table that no longer reports what the stem says it reports
    def bent_table():
        item = generate("esc.generalize_table", 0, ctx="trivia", n=55, cut=3,
                        cut2=5, lo=6, mid=13, hi=14, counts=(6, 4, 4, 26),
                        wrongs=["high,tournament", "sample", "subsample"])
        item.table = [list(r) for r in item.table]
        item.table[1][1] = "9"
        read_scope(item)
    ok &= _prove("a two-way table whose cells stopped adding up", bent_table)

    # 8 -- an inference keyed to the option that fixes the population's value
    ok &= _prove("an inference keyed to the option that fixes the population value",
                 lambda: read_inference(keyed_to(
                     generate("esc.inference", 0, ctx="book_movie", n=200, p=95,
                              said=0, wrongs=["frame_strong", "read_strong",
                                              "opposite_group"]),
                     lambda c: c.startswith("At least 95% of people who like"))))
    # ---- wave m1: the new templates' readers, each shown failing

    # 10 -- the table alt keyed to the whole sample instead of the frame
    ok &= _prove("a table-alt item keyed to the sample, not the population",
                 lambda: read_scope(keyed_to(
                     generate("esc.generalize_table_alt1", 0, ctx="alt_farms"),
                     lambda c: c.startswith("The ") and "in the sample" in c
                     and "received" not in c), TABLES_ALT, _check_table_alt))

    # 11 -- the table alt's stem and table stop agreeing on the table's total
    def alt_table_total():
        item = generate("esc.generalize_table_alt1", 0, ctx="alt_reefs")
        m = item.table[-1][-1]
        item.stem = item.stem.replace(f"for the {m} reefs", f"for the {int(m) + 1} reefs")
        read_scope(item, TABLES_ALT, _check_table_alt)
    ok &= _prove("a table-alt stem that names the wrong table total", alt_table_total)

    # 12 -- the conclusion alt's stem stops assigning at random; key left alone
    def no_assignment():
        item = generate("esc.study_conclusion_supply_alt1", 1, ctx="exercise",
                        selected=True, assigned=True)
        item.stem = item.stem.replace("randomly assigned each patient to one of the "
                                      "two plans", "let each patient choose which "
                                      "plan to follow")
        read_supply_conclusion_alt(item)
    ok &= _prove("a conclusion-alt stem rewritten to an observational design",
                 no_assignment)

    # 13 -- the sampling alt keyed to equal counts from parts of different sizes
    ok &= _prove("a sampling-alt item keyed to equal counts per part",
                 lambda: read_sampling_method_alt(keyed_to(
                     generate("esc.sampling_method_supply_alt1", 1, ctx="library"),
                     lambda c: "although" in c)))

    # 14 -- a second true statement about the method on an easy item
    ok &= _prove("an easy method item with a second true statement",
                 lambda: read_sample_quality(swap(
                     generate("esc.sample_quality_easy1", 0, ctx="lunch",
                              key="biased"),
                     lambda c: c.startswith("It shows"),
                     "The survey sample should have been selected at random from "
                     "all the students at the school."), EASY_SUBGROUP))
    # ---- wave m2: the medium tier's readers, each shown failing

    # 15 -- item 2.2's shape keyed to the frame stretched to the wider place
    ok &= _prove("a medium scope item keyed past the sampling frame",
                 lambda: read_scope(keyed_to(
                     generate("esc.generalize_med1", 0, ctx="med_coaches", n=60,
                              frame={"sport": "soccer", "place": "narrow"}),
                     lambda c: c == "All soccer coaches at the high schools in the "
                                    "state"), GEN_MED))

    # 16 -- the count rewritten so the other response is the majority; the key
    # (and the options) left where they were
    def flipped_count():
        item = generate("esc.inference_med1", 0, ctx="airline", n=200, p=30, said=0)
        item.stem = item.stem.replace("60 of the 200", "140 of the 200")
        read_inference_med1(item)
    ok &= _prove("a count-based inference whose count changed sides", flipped_count)

    # 17 -- a total that no longer matches the mean and the sample size
    def bent_total():
        item = generate("esc.mean_claims", 0, ctx="sleep", n=50, m10=72,
                        stmts=["total", "pop_mean"], slip=0)
        item.stem = item.stem.replace("a total of 360 hours", "a total of 362 hours")
        read_mean_claims(item)
    ok &= _prove("a mean item whose printed total stopped matching", bent_total)

    # 18 -- a second statement made true: the sample mean restated, keyed as false
    def restated():
        item = generate("esc.mean_claims", 0, ctx="water", n=100, m10=982,
                        stmts=["pop_mean", "all_equal"])
        item.stem = item.stem.replace(
            "II. Each of the 100 households in the sample uses 98.2 gallons of water "
            "per day.",
            "II. The mean water use, in gallons per day, for the 100 households in "
            "the sample is 98.2.")
        read_mean_claims(item)
    ok &= _prove("a mean item with a true statement swapped in, key unchanged",
                 restated)

    # 19 -- the true estimate statement replaced by the sampled population's
    # exact mean, key unchanged (the estimate is the only true statement)
    def estimate_made_exact():
        item = generate("esc.mean_claims", 0, ctx="trout", n=50, m10=234,
                        stmts=["estimate", "other_mean"])
        item.stem = item.stem.replace(
            "I. The sample’s mean is an estimate of the mean length, in "
            "centimeters, for all the trout in the lake.",
            "I. The mean length, in centimeters, for all the trout in the lake is "
            "23.4.")
        read_mean_claims(item)
    ok &= _prove("a mean item whose true estimate became an exact claim",
                 estimate_made_exact)

    # 20 to 23 -- the task-5 corrected siblings, each keyed to the misconception
    # it was written to add (meeting 2026-12-07)
    ok &= _prove("a wide table item keyed to the population past the frame",
                 lambda: READERS["esc.generalize_table_alt2"][0](keyed_to(
                     generate("esc.generalize_table_alt2", 0),
                     lambda c: "all clinics" in c or "in the state" in c)))
    ok &= _prove("an alt3 table item keyed to the population past the frame",
                 lambda: READERS["esc.generalize_table_alt3"][0](keyed_to(
                     generate("esc.generalize_table_alt3", 1),
                     lambda c: "in the state" in c)))
    ok &= _prove("a sampling-method item keyed to the quota of whoever is at hand",
                 lambda: read_sampling_method_alt2(keyed_to(
                     generate("esc.sampling_method_supply_alt2", 1),
                     lambda c: c.startswith("From each "))))
    ok &= _prove("an easy item keyed to a random draw from the group asked",
                 lambda: READERS["esc.sample_quality_easy1_alt1"][0](keyed_to(
                     generate("esc.sample_quality_easy1_alt1", 0),
                     lambda c: "already patients" in c and "random" in c)))

    # 24 to 27 -- the task-3 scenario siblings (meeting 2026-12-07)
    def first(name, pick, attr="choices"):
        for seed in range(200):
            item = generate(name, seed)
            if any(pick(c) for c in item.choices):
                return item
        raise AssertionError(f"no draw of {name} prints the option the fault needs")

    ok &= _prove("a scenario inference keyed to 'at least / at most' the sample's percent",
                 lambda: read_inference_alt1(keyed_to(
                     first("esc.inference_alt1", lambda c: c.startswith("At ")),
                     lambda c: c.startswith("At "))))
    def other_population():
        item = first("esc.inference_alt1", lambda c: c.startswith("All of"))
        wrong = next(c for c in item.choices if c.startswith("All of"))
        swap(item, lambda c: c == wrong, re.sub(r"the ([\d,]+)", r"the 1\1", wrong, count=1))
        read_inference_alt1(item)
    ok &= _prove("a scenario inference whose option names another population", other_population)

    def minority_as_majority():
        """A minority count's draw with its count raised past half of the sample, key left alone."""
        for seed in range(200):
            item = generate("esc.inference_med1_alt1", seed)
            m = _COUNT.search(item.stem)
            n, k = int(m.group("n").replace(",", "")), int(m.group("k").replace(",", ""))
            if 2 * k < n:
                break
        item.stem = item.stem[:m.start("k")] + f"{n - k:,}" + item.stem[m.end("k"):]
        read_inference_med1_alt1(item)
    ok &= _prove("a scenario count inference whose count crossed half, key unchanged", minority_as_majority)

    def count_off():
        """A true count statement made one off, key unchanged."""
        for seed in range(300):
            item = generate("esc.must_be_true_alt1", seed)
            hit = [ln for ln in item.stem.split("\n")[1:]
                   if re.match(r"^[IV]+\. Of the [\d,]+ .+? in the sample, [\d,]+ ", ln)]
            if hit:
                break
        ln = hit[0]
        s_ = re.match(r"^([IV]+\. Of the [\d,]+ .+? in the sample, )([\d,]+)", ln)
        bent = s_.group(1) + f"{int(s_.group(2).replace(',', '')) + 1:,}" + ln[s_.end():]
        item.stem = item.stem.replace(ln, bent)
        read_must_be_true_alt1(item)
    ok &= _prove("a scenario must-be-true item whose count statement is one off, key unchanged", count_off)

    ok &= _prove("a scenario easy sample-quality item keyed to the random draw from the group asked",
                 lambda: read_sample_quality_easy1_alt2(keyed_to(
                     generate("esc.sample_quality_easy1_alt2", 0),
                     lambda c: c.startswith("The survey sample should have been selected at random from all the "))))

    def random_made_handy():
        """A random draw's page rewritten as whoever could be reached, key left
        on 'not flawed'."""
        item = generate("esc.sample_quality_alt1", 0, method="random")
        m = _RESULT.search(item.stem)
        N = max(numbers(item.stem[:m.start()]))
        item.stem = (f"A survey was planned for all {N:,} of them. Only the first {m.group('n')} "
                     f"{m.group('many')} who could be reached were included in the sample. "
                     + item.stem[m.start():])
        read_sample_quality_alt1(item)
    ok &= _prove("a scenario sample-quality item whose sample stopped being random, key unchanged",
                 random_made_handy)
    ok &= _prove("a scenario sample-quality item keyed to 'too small'",
                 lambda: read_sample_quality_alt1(keyed_to(
                     generate("esc.sample_quality_alt1", 0),
                     lambda c: c.startswith("No conclusion"))))
    def volunteers_made_random():
        """A volunteer draw's page rewritten as a random draw, key left on the sample."""
        item = generate("esc.generalize_alt1", 0, method="volunteer")
        m = re.search(r"invited the (.+?) in the (\w+) age group to answer a survey, and ([\d,]+) of them "
                      r"volunteered\.", item.stem)
        item.stem = item.stem.replace(m.group(0), f"selected {m.group(3)} {m.group(1)} at random from the "
                                                  f"{m.group(2)} age group and surveyed them.")
        read_generalize_alt1(item)
    ok &= _prove("a scenario generalize item whose volunteers became a random draw, key unchanged",
                 volunteers_made_random)
    ok &= _prove("a scenario generalize item keyed to the whole population",
                 lambda: read_generalize_alt1(keyed_to(
                     generate("esc.generalize_alt1", 1, method="random"),
                     lambda c: re.match(r"^All of the [\d,]+ ", c))))
    ok &= _prove("a scenario sampling-method item keyed to the quota of whoever is at hand",
                 lambda: read_sampling_method_alt3(keyed_to(
                     generate("esc.sampling_method_supply_alt3", 1),
                     lambda c: c.startswith("From each "))))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--draws", type=int, default=400)
    ap.add_argument("--template", default=None)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    names = [args.template] if args.template else list(READERS)
    worst = 0
    for name in names:
        made, bad = sweep(name, args.draws)
        note = READERS[name][1]
        print(f"  {'ok ' if not bad else 'FAIL'}  {name:24} {made:5,} items, "
              f"{len(bad)} defects   ({note})")
        for b in bad[:3]:
            print("\n" + b + "\n")
        worst |= 1 if bad else 0
    if not args.template:
        made, bad = sources()
        print(f"  {'ok ' if not bad else 'FAIL'}  {'the official items':24} "
              f"{made:5,} items, {len(bad)} defects   (read the same way)")
        for b in bad:
            print("         - " + b)
        worst |= 1 if bad else 0
    return worst


if __name__ == "__main__":
    sys.exit(main())
