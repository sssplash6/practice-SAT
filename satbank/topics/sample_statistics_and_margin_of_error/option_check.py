"""Decide every printed option from the printed page, and check exactly one holds.

`satbank check` only ever asks whether the key is right. It never reads a
*wrong* option as mathematics, and in a topic whose options are sentences
about a margin of error that is the whole risk: "the mean is between 4 and 5"
and "it is plausible that the mean is between 4 and 5" are both true, and an
item offering both reaches a student with no defensible answer while passing
all seven checks.

It is also the only check that can catch the failure this topic's sibling was
rejected for twice -- a template that has been told the answer and an audit
that has been told the same answer agree with each other forever. This script
is told nothing. It reads the **printed stem** for the study (how the units
were chosen, what was estimated, with what margin, and whether the page
states the size of the population), reads the **printed table** and re-adds
it, reads the **four printed sentences**, and applies the rule itself.

    PYTHONPATH=. python3 satbank/topics/sample_statistics_and_margin_of_error/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 800 --template sstat.interpret_mean
    PYTHONPATH=. python3 .../option_check.py --selftest   # show the checks can fail

What it takes from the engine: `generate` and `ItemError`. What it takes from
the topic: the scene catalogues, as **vocabulary** -- what this scenario
calls its population, its members and the thing it measured. A page cannot
say that "all largemouth bass in the pond" is a smaller group than "all fish
in the pond"; that is a fact about the world the scenario assumes, of the
same kind as a scatterplot's units. Which sentence a study licenses is
decided here, from the page, every time.

Nothing here imports `study.py`, `claims.py`, `audit.py` or any family
module's logic -- only the scene records that hold the wording.
"""

from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction as Q

from satbank.item import ItemError
from satbank.registry import generate
from satbank.topics.sample_statistics_and_margin_of_error.families.design import (
    DESIGNS, PLAUSIBLE)
from satbank.topics.sample_statistics_and_margin_of_error.families.estimate import (
    FREQ, GROUP, RANGE, SCALE, TWO_WAY)
from satbank.topics.sample_statistics_and_margin_of_error.world import (
    COUNT_SCENES, MEAN_SCENES, PCT_SCENES, SUBGROUP_SCENES, TABLE_SCENES)
from satbank.topics.sample_statistics_and_margin_of_error.world_alt import (
    SUBGROUP_SCENES_ALT, TABLE_SCENES_ALT)

SCENES = {**PCT_SCENES, **MEAN_SCENES, **TABLE_SCENES, **SUBGROUP_SCENES,
          **COUNT_SCENES, **TABLE_SCENES_ALT, **SUBGROUP_SCENES_ALT}


class Unreadable(Exception):
    """The printed item is not something this reader understands.

    Raised, never swallowed. A reader that quietly stops reading reports no
    defects, which prints in exactly the same words as an item that has none.
    """


class Defect(Exception):
    """The printed page has no single defensible answer, or the wrong one."""


def keyed(item) -> str:
    return item.choices["ABCD".index(item.answer)]


# ------------------------------------------------------------ reading numbers

NUM = r"(\d[\d,]*(?:\.\d+)?)"
_NUM = re.compile(r"(?<![\w.])" + NUM)


def Qs(text: str) -> Q:
    return Q(str(text).replace(",", "").replace("%", "").strip())


def nums(text: str) -> list[Q]:
    return [Qs(m) for m in _NUM.findall(text)]


def is_random(stem: str) -> bool:
    """Were the units chosen by the study, or did they choose themselves?"""
    return bool(re.search(r"\b(at random|random sample|randomly|chosen at random)\b",
                          stem, re.I))


def estimate_and_margin(stem: str) -> tuple[Q, Q]:
    """The two numbers the whole subject turns on, off the page.

    The margin is the number the phrase "margin of error" introduces; the
    estimate is the last number printed before that phrase. Every scenario in
    the topic states them in that order, and a stem that does not is refused
    rather than guessed at.
    """
    m = re.search(r"margin of error (?:of|is)\s+" + NUM, stem)
    if not m:
        raise Unreadable("the stem states no margin of error")
    head = stem[:m.start()]
    before = nums(head)
    if not before:
        raise Unreadable("the stem states no estimate before its margin of error")
    return before[-1], Qs(m.group(1))


def stated_population(stem: str) -> Q | None:
    """The size of the population, when the page states one.

    A margin of error is a statement about a percent. It becomes a statement
    about a *number* of members only when the page says how many members
    there are -- which is the only difference between official item 2.7,
    where a count is the answer, and official item 1.4, where a count is a
    distractor. So this is read off the page and never assumed.
    """
    for pat in (r"population of ([\d,]+)", r"total of ([\d,]+)",
                r"bag containing ([\d,]+)", r"crate holding ([\d,]+)",
                r"district has ([\d,]+)", r"A city has ([\d,]+)",
                r"has ([\d,]+) households", r"nursery has ([\d,]+)"):
        m = re.search(pat, stem)
        if m:
            return Qs(m.group(1))
    return None


# ------------------------------------------------------------------ the rule
#
# Written out here for the third time, over sets of this file's own making.
# A set is ("band", lo, hi) with None for an open end, ("only", v),
# ("not", v) or ("outside", lo, hi).

RANK = {"approximate": 0, "plausible": 1, "certain": 2}


def covers(claim, report) -> bool:
    """Does the sentence's assertion cover everything the study leaves open?"""
    k = claim[0]
    if k == "band":
        lo, hi = claim[1], claim[2]
        if report[0] == "band":
            a, b = report[1], report[2]
            return ((lo is None or (a is not None and a >= lo))
                    and (hi is None or (b is not None and b <= hi)))
        if report[0] == "only":
            return ((lo is None or report[1] >= lo)
                    and (hi is None or report[1] <= hi))
    elif k == "only":
        if report[0] == "only":
            return report[1] == claim[1]
        if report[0] == "band":
            return report[1] is not None and report[1] == report[2] == claim[1]
    elif k == "not":
        if report[0] == "only":
            return report[1] != claim[1]
        if report[0] == "band":
            if report[1] is None or report[2] is None:
                return False
            return claim[1] < report[1] or claim[1] > report[2]
    elif k == "outside":
        if report[0] == "only":
            return report[1] < claim[1] or report[1] > claim[2]
        if report[0] == "band":
            if report[2] is not None and report[2] < claim[1]:
                return True
            return report[1] is not None and report[1] > claim[2]
    raise Unreadable(f"cannot compare {claim!r} with {report!r}")


def holds(v, report_set) -> bool:
    """Is the single value `v` one the study leaves plausible?"""
    if report_set[0] == "band":
        lo, hi = report_set[1], report_set[2]
        return (lo is None or v >= lo) and (hi is None or v <= hi)
    if report_set[0] == "only":
        return v == report_set[1]
    raise Unreadable(f"cannot test membership of {report_set!r}")


def study_reports(est: Q, moe: Q | None, random: bool, size: Q | None,
                  percent: bool) -> dict:
    """What the page's study supports. The rule, third writing."""
    out = {("statistic", "sample"): ("certain", ("only", est))}
    if not random:
        return out
    per = Q(1, 100) if percent else Q(1)
    if moe is None:
        out[("parameter", "frame")] = ("approximate", ("only", est))
        if size is not None:
            out[("count", "frame")] = ("approximate", ("only", size * est * per))
        return out
    out[("parameter", "frame")] = ("plausible", ("band", est - moe, est + moe))
    if size is not None:
        out[("count", "frame")] = ("plausible", ("band", (est - moe) * size * per,
                                                 (est + moe) * size * per))
    return out


# -------------------------------------------------------- reading a sentence

def negate(vs):
    k = vs[0]
    if k == "band" and vs[1] is None and vs[2] is not None:
        return ("band", vs[2], None)
    if k == "band" and vs[2] is None and vs[1] is not None:
        return ("band", None, vs[1])
    if k == "band" and vs[1] is not None and vs[2] is not None:
        return ("outside", vs[1], vs[2])
    if k == "only":
        return ("not", vs[1])
    raise Unreadable(f"cannot negate {vs!r}")


def value_set(text: str):
    m = re.search(rf"less than {NUM}[^.]*?or (?:greater|more) than {NUM}", text, re.I)
    if m:
        return ("outside", Qs(m.group(1)), Qs(m.group(2)))
    m = re.search(rf"between {NUM}[^.]*? and {NUM}", text, re.I)
    if m:
        return ("band", Qs(m.group(1)), Qs(m.group(2)))
    m = re.search(rf"(?:greater|more) than {NUM}", text, re.I)
    if m:
        return ("band", Qs(m.group(1)), None)
    m = re.search(rf"(?:less|fewer) than {NUM}", text, re.I)
    if m:
        return ("band", None, Qs(m.group(1)))
    ns = nums(text)
    return ("only", ns[-1]) if ns else None


# a "no conclusion" sentence has to say *why*, and the why has to be a fault
# the page's study actually has. "The sample did not include all the people
# who watch nature shows" is true of every sample ever drawn, so a sentence
# refusing the inference on that ground refuses every inference.
GROUNDS = ((r"chose to take part", "not_random"),
           (r"did not include all", "not_exhaustive"),
           (r"and not just", "mixed_sample"))


def ground_of(text: str) -> str:
    for pat, name in GROUNDS:
        if re.search(pat, text):
            return name
    raise Unreadable(f"a no-conclusion sentence that blames nothing: {text!r}")


def read_sentence(sc, text: str):
    """(aspect, population, modality, value set) for one printed option."""
    if "no conclusion can be made" in text:
        return ("no_conclusion", ground_of(text), "plausible", None)
    body = text
    if sc.trait and sc.trait in body:
        body = body.replace(sc.trait, " ")

    if "are not really" in text:
        where = ("misclassification", "sample")
    elif sc.indiv_sample and text.startswith(sc.indiv_sample):
        where = ("individuals", "sample")
    elif sc.indiv and text.startswith(sc.indiv):
        where = ("individuals", "frame")
    elif sc.did and re.search(rf"\b(all|most|any) ({re.escape(sc.members)}|"
                              rf"{re.escape(sc.member)}) {re.escape(sc.did)}\b", text):
        where = ("individuals", "frame")
    elif sc.count_np and sc.count_np in text:
        where = ("count", "frame")
    elif "wider_all" in sc.extra and sc.extra["wider_all"] in text:
        where = ("parameter", "wider")
    else:
        where = ("parameter", "frame")

    neg = False
    if text.startswith("It is not possible that"):
        modality, neg = "certain", True
    elif "doubtful that" in text:
        modality, neg = "plausible", True
    elif re.search(r"\bexactly\b|\bmust\b", text):
        modality = "certain"
    elif re.search(r"\bapproximately\b", text, re.I):
        modality = "approximate"
    else:
        modality = "plausible"

    vs = value_set(body)
    if neg:
        vs = negate(vs)
    return where + (modality, vs)


def sentence_holds(sc, text: str, rep: dict, random: bool = True) -> bool:
    aspect, pop, modality, vs = read_sentence(sc, text)
    if aspect == "no_conclusion":
        return (("parameter", "frame") not in rep
                and pop == "not_random" and not random)
    r = rep.get((aspect, pop))
    if r is None:
        return False
    if vs is None:
        raise Unreadable(f"no value in a sentence the study speaks to: {text!r}")
    if RANK[modality] > RANK[r[0]]:
        return False
    return covers(vs, r[1])


# ----------------------------------------------------------------- utilities

def key_is_tight(item, claim, report) -> None:
    """A two-sided interval must be *the* interval, not merely a true one.

    Containment is the right test for "is this sentence supported", and it is
    what catches two defensible answers on one page. It is too kind to the
    key, though: "plausible values are between 32.5% and 43.5%" stays true
    when the stem's margin shrinks, so a rendering bug that widened the
    printed endpoints would pass unnoticed. The stems ask for the *best*
    interpretation, and College Board words it "plausible values ... are
    between L and U" -- naming the plausible values rather than bounding
    them -- so the key's two endpoints have to be the study's own.
    """
    if claim is None or claim[0] != "band" or None in (claim[1], claim[2]):
        return
    if report[0] != "band" or None in (report[1], report[2]):
        return
    if (claim[1], claim[2]) != (report[1], report[2]):
        raise Defect(f"the keyed interval runs from {claim[1]} to {claim[2]}, but "
                     f"the study's own interval runs from {report[1]} to "
                     f"{report[2]}; the key is true but it is not the answer")


def exactly_one(item, hits: list[str], what: str) -> None:
    if len(hits) != 1:
        raise Defect(f"{len(hits)} of the four options {what}: {hits}")
    if hits[0] != keyed(item):
        raise Defect(f"the option that {what} is {hits[0]!r}, but the key is "
                     f"{keyed(item)!r}")


def four_distinct(item) -> None:
    if len(item.choices) != 4 or len(set(item.choices)) != 4:
        raise Defect(f"the page does not print four different options: {item.choices}")
    for c in item.choices:
        if "pi" in c.lower() or "π" in c:
            raise Defect(f"the option {c!r} carries the letters 'pi', which the "
                         f"gate's surface check reads as a pi-bearing option")
        # every printed range, right or wrong, has to be a range. A wrong
        # option is still a sentence a student reads, and the gate never
        # reads one: this is how "between 280.00 and 280.00" reached a page.
        for m in re.finditer(rf"between {NUM}[^.]*? and {NUM}", c, re.I):
            lo, hi = Qs(m.group(1)), Qs(m.group(2))
            if lo >= hi:
                raise Defect(f"the option {c!r} prints a range that is not one")


def closed_table(item, n: int | None = None, totals: bool = False) -> list[list[int]]:
    """Re-add the printed table, and say what the body of it holds.

    No gate check reads a table as arithmetic. A row that does not add to its
    own total, or a table that does not add to the sample the stem names, is
    a page a student cannot answer, and it is invisible everywhere else.
    """
    if not item.table:
        raise Unreadable("the item prints no table")
    head, *rows = item.table
    body, rtot = [], []
    for row in rows:
        if totals and row[0] == "Total":
            continue
        cells = [int(str(c).replace(",", "")) for c in row[1:]]
        if totals:
            *cells, tot = cells
            if sum(cells) != tot:
                raise Defect(f"the row {row[0]!r} holds {cells} but prints a "
                             f"total of {tot}")
            rtot.append(tot)
        body.append(cells)
    if totals:
        last = [r for r in rows if r[0] == "Total"]
        if len(last) != 1:
            raise Defect("the table prints no Total row")
        printed = [int(str(c).replace(",", "")) for c in last[0][1:]]
        *cols, grand = printed
        for j, c in enumerate(cols):
            if sum(r[j] for r in body) != c:
                raise Defect(f"column {head[j + 1]!r} holds "
                             f"{[r[j] for r in body]} but prints a total of {c}")
        if sum(rtot) != grand or sum(cols) != grand:
            raise Defect(f"the table's margins do not meet at its grand total "
                         f"{grand}")
    if n is not None and sum(sum(r) for r in body) != n:
        raise Defect(f"the table holds {sum(sum(r) for r in body)} units but the "
                     f"stem names a sample of {n}")
    return body


def snap(v: Q, step: Q = Q(1)) -> Q:
    k = v / step
    w = k.numerator // k.denominator
    return (w + (1 if 2 * (k - w) >= 1 else 0)) * step


# ================================================================== the readers

def read_interpret(item) -> None:
    """The three sentence templates about an estimate and its margin."""
    four_distinct(item)
    sc = SCENES[item.params["scene"]]
    est, moe = estimate_and_margin(item.stem)
    size = stated_population(item.stem)
    rnd = is_random(item.stem)
    rep = study_reports(est, moe, rnd, size, sc.quantity == "percent")
    hits = [c for c in item.choices if sentence_holds(sc, c, rep, rnd)]
    exactly_one(item, hits, "is supported by the study the stem describes")
    aspect, pop, _, vs = read_sentence(sc, hits[0])
    if (aspect, pop) in rep:
        key_is_tight(item, vs, rep[(aspect, pop)][1])


def read_interpret_table(item) -> None:
    """The same, plus the table the stem's estimate was read off."""
    sc = SCENES[item.params["scene"]]
    n = nums(item.stem)[0]
    body = closed_table(item, n=int(n), totals=True)
    rows = [r[0] for r in item.table[1:] if r[0] != "Total"]
    named = [i for i, r in enumerate(rows) if r.lower() in item.stem.lower()]
    if len(named) != 1:
        raise Unreadable(f"the stem names {len(named)} of the table's rows")
    est, _ = estimate_and_margin(item.stem)
    from_table = snap(Q(100 * sum(body[named[0]]), int(n)), Q(1))
    if from_table != est:
        raise Defect(f"the stem says the estimate is {est}% but the table's "
                     f"{rows[named[0]]!r} row is {sum(body[named[0]])} of {int(n)}, "
                     f"which is {from_table}%")
    read_interpret(item)


def read_subgroup(item) -> None:
    """A percent measured on one kind of unit, with no margin of error."""
    four_distinct(item)
    sc = SCENES[item.params["scene"]]
    m = re.search(r"of which " + NUM + "%", item.stem)
    if not m:
        raise Unreadable("the stem does not report a percent of the subgroup")
    est = Qs(m.group(1))
    if re.search(r"margin of error", item.stem):
        raise Unreadable("this reader expects a study with no margin of error")
    rnd = is_random(item.stem)
    rep = study_reports(est, None, rnd, stated_population(item.stem), True)
    hits = [c for c in item.choices if sentence_holds(sc, c, rep, rnd)]
    exactly_one(item, hits, "is supported by the sample the stem describes")


def read_count_claim(item) -> None:
    """Exactly-so against best-estimate, and the two counts."""
    four_distinct(item)
    ns = nums(item.stem)
    m = re.search(r"If ([\d,]+) ", item.stem)
    if not m or len(ns) < 3:
        raise Unreadable("the stem does not state a sample and a population")
    n, k, size = ns[0], ns[1], Qs(m.group(1))
    if not 0 < k < n or size <= n:
        raise Unreadable("the sample is not a proper part of the population")
    right = size * k / n
    hits = []
    for c in item.choices:
        v = nums(c)[-1]
        certain = bool(re.search(r"\bmust\b|\bexactly\b", c, re.I))
        # one sample estimates the count and cannot settle it
        if v == right and not certain:
            hits.append(c)
    exactly_one(item, hits, "states the count the sample estimates, as an estimate")


def read_scale_count(item) -> None:
    """k of n, scaled up: the key must be the option nearest the estimate."""
    four_distinct(item)
    ns = nums(item.stem)
    if len(ns) != 3:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not three")
    N, n, k = max(ns), sorted(ns)[1], min(ns)
    if not (k < n < N):
        raise Unreadable("the three numbers are not a count, a sample and a population")
    exact = N * k / n
    vals = [Qs(c) for c in item.choices]
    if len(set(vals)) != 4:
        raise Defect(f"two options print the same number: {item.choices}")
    best = min(abs(v - exact) for v in vals)
    near = [c for c, v in zip(item.choices, vals) if abs(v - exact) == best]
    exactly_one(item, near, f"is nearest the estimate {float(exact):.2f}")


def read_scale_group(item) -> None:
    """A percent of one class, scaled to every class."""
    four_distinct(item)
    m = re.search(NUM + r" percent", item.stem)
    g = re.search(r"there are ([\d,]+)|carries ([\d,]+)", item.stem)
    if not m or not g:
        raise Unreadable("the stem does not state a percent and a number of groups")
    pct = Qs(m.group(1))
    groups = Qs(g.group(1) or g.group(2))
    size = nums(item.stem)[0]
    exact = (100 - pct) / 100 * size * groups
    vals = [Qs(c) for c in item.choices]
    best = min(abs(v - exact) for v in vals)
    near = [c for c, v in zip(item.choices, vals) if abs(v - exact) == best]
    exactly_one(item, near, f"is nearest the estimate {float(exact):.1f}")


def read_scale_range(item) -> None:
    """The sample mean scaled up, answered by one of four ranges."""
    four_distinct(item)
    t = re.search(r"is ([\d,]+) acres|has ([\d,]+) shelves", item.stem)
    v = re.search(r"are ((?:[\d,]+, )+and [\d,]+)\.", item.stem)
    if not t or not v:
        raise Unreadable("the stem does not state a total and a list of counts")
    total = Qs(t.group(1) or t.group(2))
    vals = nums(v.group(1))
    est = sum(vals) / len(vals) * total
    inside = []
    for c in item.choices:
        parts = c.split(" to ")
        if len(parts) != 2:
            raise Unreadable(f"the option {c!r} is not a range")
        lo, hi = Qs(parts[0]), Qs(parts[1])
        if lo >= hi:
            raise Defect(f"the range {c!r} runs backwards")
        if lo <= est <= hi:
            inside.append(c)
    exactly_one(item, inside, f"contains the estimate {float(est):.1f}")


def read_scale_two_way(item) -> None:
    """A two-way table of a sample, scaled to the population. Grid-in."""
    n = nums(item.stem)[0]
    body = closed_table(item, n=int(n))
    head = item.table[0][1:]
    named = [j for j, h in enumerate(head) if h.lower() in item.stem.lower()]
    if len(named) != 1:
        raise Unreadable(f"the stem names {len(named)} of the table's columns")
    N = re.search(r"total of ([\d,]+)|has ([\d,]+) employees", item.stem)
    if not N:
        raise Unreadable("the stem does not state the size of the population")
    size = Qs(N.group(1) or N.group(2))
    col = sum(r[named[0]] for r in body)
    want = snap(size * col / n)
    if Qs(item.answer) != want:
        raise Defect(f"the table gives {col} of {int(n)} and the stem a population "
                     f"of {int(size)}, so the estimate is {want}; the item answers "
                     f"{item.answer!r}")


def read_scale_frequency(item) -> None:
    """A frequency table, two groups differenced and scaled. Grid-in."""
    n = nums(item.stem)[0]
    body = closed_table(item, n=int(n))
    rows = [r[0] for r in item.table[1:]]
    cut = "and the number of those who"
    if cut not in item.stem:
        raise Unreadable("the stem does not name two groups to difference")
    first, second = item.stem.split(cut, 1)
    plus = [i for i, r in enumerate(rows) if r.lower() in first.lower()]
    minus = [i for i, r in enumerate(rows) if r.lower() in second.lower()]
    if not plus or not minus or set(plus) & set(minus) or \
            len(plus) + len(minus) != len(rows):
        raise Unreadable(f"the stem sorts the table's rows into {plus} and {minus}")
    P = re.search(r"was ([\d,]+) million|has ([\d,]+) thousand", item.stem)
    if not P:
        raise Unreadable("the stem does not state the size of the population")
    scale = Qs(P.group(1) or P.group(2))
    d = sum(body[i][0] for i in plus) - sum(body[i][0] for i in minus)
    want = snap(Q(d) * scale / n)
    if Qs(item.answer) != want:
        raise Defect(f"the table differences to {d} of {int(n)}, so the estimate is "
                     f"{want}; the item answers {item.answer!r}")


def read_plausible_count(item) -> None:
    """Which count, or which range of counts, the margin leaves open."""
    four_distinct(item)
    est, moe = estimate_and_margin(item.stem)
    size = stated_population(item.stem)
    if size is None:
        raise Unreadable("the stem does not state the size of the population")
    rep = study_reports(est, moe, is_random(item.stem), size, True)
    band = rep[("count", "frame")][1]
    hits, tight = [], {}
    for c in item.choices:
        if re.fullmatch(r"[\d,]+", c):                     # a single count
            if holds(Qs(c), band):
                hits.append(c)
            continue
        m = re.fullmatch(r"([\d,]+) < [a-z] < ([\d,]+)", c)
        if m:
            claim = ("band", Qs(m.group(1)), Qs(m.group(2)))
        else:
            m = re.fullmatch(r"[a-z] ([<>]) ([\d,]+)", c)
            if not m:
                raise Unreadable(f"the option {c!r} is neither a count nor a range")
            claim = (("band", Qs(m.group(2)), None) if m.group(1) == ">"
                     else ("band", None, Qs(m.group(2))))
        if covers(claim, band):
            hits.append(c)
            tight[c] = claim
    exactly_one(item, hits, "the margin of error leaves plausible")
    if hits[0] in tight:
        key_is_tight(item, tight[hits[0]], band)


def read_margin_size(item) -> None:
    """Why one of two samples has the wider margin."""
    four_distinct(item)
    if not item.table or len(item.table) != 3:
        raise Unreadable("the item does not print two samples")
    (a, pa, ma), (b, pb, mb) = ([r[0], Qs(r[1]), Qs(r[2])] for r in item.table[1:])
    for p, m in ((pa, ma), (pb, mb)):
        if not 0 < m < 100 or not 0 < p < 100:
            raise Defect(f"the table prints a percent or a margin outside 0 to 100")
    s = re.search(rf"margin of error for sample ([{a}{b}]) is (greater|less) than "
                  rf"the margin of error for sample ([{a}{b}])", item.stem)
    if not s:
        raise Unreadable("the stem does not compare the two margins")
    first, word, second = s.group(1), s.group(2), s.group(3)
    got = {a: ma, b: mb}
    if (got[first] > got[second]) != (word == "greater"):
        raise Defect(f"the stem says sample {first}'s margin is {word} than sample "
                     f"{second}'s, but the table prints {got[first]} and "
                     f"{got[second]}")
    # the method and the population are fixed by the stem, so the sample size
    # is the only thing left that can move the margin, and it moves it down
    hits = []
    for c in item.choices:
        m = re.fullmatch(rf"Sample ([{a}{b}]) had a (smaller|larger) sample size\.",
                         c)
        if not m:
            continue
        mine, other = (ma, mb) if m.group(1) == a else (mb, ma)
        if (m.group(2) == "smaller") == (mine > other):
            hits.append(c)
    exactly_one(item, hits, "states the sample sizes the two margins imply")


# ======================================== the wave m1 siblings' readers
#
# The siblings print the parents' mathematics in other words, so a reader
# here leans on the shape of the numbers rather than on one scenario's
# phrasing: which number is the sample, which the population, read off their
# order or their sizes, as each family's docstring promises.

def read_supply_percent(item) -> None:
    """k of n as a percent, grid-in: the two numbers, smaller over larger."""
    ns = nums(item.stem)
    if len(ns) != 2:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not two")
    k, n = min(ns), max(ns)
    if Qs(item.answer) != 100 * k / n:
        raise Defect(f"{k} of {n} is {float(100 * k / n)}%; the item answers "
                     f"{item.answer!r}")


def read_supply_estimate(item) -> None:
    """A stated percent of a stated population, grid-in."""
    m = re.findall(NUM + r"%", item.stem)
    ns = nums(item.stem)
    if len(m) != 1 or len(ns) != 2:
        raise Unreadable("the stem does not print one percent and one population")
    pct = Qs(m[0])
    pop = [v for v in ns if v != pct]
    if len(pop) != 1:
        raise Unreadable("the population and the percent print as one number")
    if Qs(item.answer) != pop[0] * pct / 100:
        raise Defect(f"{pct}% of {pop[0]} is {pop[0] * pct / 100}; the item "
                     f"answers {item.answer!r}")


def read_supply_lower(item) -> None:
    """The lower end of estimate +- margin, grid-in; the estimate prints first."""
    ns = nums(item.stem)
    if len(ns) != 2:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not two")
    est, moe = ns
    if not re.search(r"margin of error", item.stem) or moe >= est:
        raise Unreadable("the stem does not state an estimate and then its margin")
    if Qs(item.answer) != est - moe:
        raise Defect(f"{est} - {moe} is {est - moe}; the item answers {item.answer!r}")


def read_scale_group_alt(item) -> None:
    """One group's percent scaled to every group: the percent is the number
    before "percent", the number of groups is the last number, and every other
    number is the group's size."""
    four_distinct(item)
    m = re.search(NUM + r" percent", item.stem)
    ns = nums(item.stem)
    if not m or len(ns) < 3:
        raise Unreadable("the stem does not state a percent, a group and a count")
    pct, groups = Qs(m.group(1)), ns[-1]
    rest = [v for v in ns[:-1] if v != pct]
    if not rest or len(set(rest)) != 1:
        raise Unreadable(f"the stem names group sizes {rest}, not one size")
    exact = (100 - pct) / 100 * rest[0] * groups
    vals = [Qs(c) for c in item.choices]
    best = min(abs(v - exact) for v in vals)
    near = [c for c, v in zip(item.choices, vals) if abs(v - exact) == best]
    exactly_one(item, near, f"is nearest the estimate {float(exact):.1f}")


def read_scale_range_alt(item) -> None:
    """The total is the stem's first number; the counts are "a, b, ..., and e"."""
    four_distinct(item)
    v = re.search(r"((?:[\d,]+, )+and [\d,]+)", item.stem)
    if not v:
        raise Unreadable("the stem does not list the sample's counts")
    total = nums(item.stem)[0]
    vals = nums(v.group(1))
    est = sum(vals) / len(vals) * total
    inside = []
    for c in item.choices:
        parts = c.split(" to ")
        if len(parts) != 2:
            raise Unreadable(f"the option {c!r} is not a range")
        lo, hi = Qs(parts[0]), Qs(parts[1])
        if lo >= hi:
            raise Defect(f"the range {c!r} runs backwards")
        if lo <= est <= hi:
            inside.append(c)
    exactly_one(item, inside, f"contains the estimate {float(est):.1f}")


def read_scale_two_way_alt(item) -> None:
    """The sample is the stem's first number and the population its last."""
    ns = nums(item.stem)
    if len(ns) != 2:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not two")
    n, size = ns
    body = closed_table(item, n=int(n))
    head = item.table[0][1:]
    named = [j for j, h in enumerate(head) if h.lower() in item.stem.lower()]
    if len(named) != 1:
        raise Unreadable(f"the stem names {len(named)} of the table's columns")
    col = sum(r[named[0]] for r in body)
    want = snap(size * col / n)
    if Qs(item.answer) != want:
        raise Defect(f"the table gives {col} of {int(n)} and the stem a population "
                     f"of {int(size)}, so the estimate is {want}; the item answers "
                     f"{item.answer!r}")


def read_scale_frequency_alt(item) -> None:
    """The sample is the stem's first number, the population the number before
    "million" or "thousand", and "and the number of" splits the two groups."""
    n = nums(item.stem)[0]
    body = closed_table(item, n=int(n))
    rows = [r[0] for r in item.table[1:]]
    cut = "and the number of"
    if item.stem.count(cut) != 1:
        raise Unreadable("the stem does not name two groups to difference")
    first, second = item.stem.split(cut, 1)
    plus = [i for i, r in enumerate(rows) if r.lower() in first.lower()]
    minus = [i for i, r in enumerate(rows) if r.lower() in second.lower()]
    if not plus or not minus or set(plus) & set(minus) or \
            len(plus) + len(minus) != len(rows):
        raise Unreadable(f"the stem sorts the table's rows into {plus} and {minus}")
    P = re.search(r"([\d,]+) (?:million|thousand)\b", item.stem)
    if not P:
        raise Unreadable("the stem does not state the size of the population")
    scale = Qs(P.group(1))
    d = sum(body[i][0] for i in plus) - sum(body[i][0] for i in minus)
    want = snap(Q(d) * scale / n)
    if Qs(item.answer) != want:
        raise Defect(f"the table differences to {d} of {int(n)}, so the estimate is "
                     f"{want}; the item answers {item.answer!r}")


def read_subgroup_alt(item) -> None:
    """A percent measured on one kind of unit: the only percent the stem prints."""
    four_distinct(item)
    sc = SCENES[item.params["scene"]]
    m = re.findall(NUM + "%", item.stem)
    if len(m) != 1:
        raise Unreadable(f"the stem prints {len(m)} percents, not one")
    if re.search(r"margin of error", item.stem):
        raise Unreadable("this reader expects a study with no margin of error")
    rnd = is_random(item.stem)
    rep = study_reports(Qs(m[0]), None, rnd, None, True)
    hits = [c for c in item.choices if sentence_holds(sc, c, rep, rnd)]
    exactly_one(item, hits, "is supported by the sample the stem describes")


def read_count_claim_alt(item) -> None:
    """Three numbers: the count, the sample and the population, by size."""
    four_distinct(item)
    ns = nums(item.stem)
    if len(ns) != 3:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not three")
    k, n, size = sorted(ns)
    if not 0 < k < n < size:
        raise Unreadable("the sample is not a proper part of the population")
    right = size * k / n
    hits = []
    for c in item.choices:
        v = nums(c)[-1]
        certain = bool(re.search(r"\bmust\b|\bexactly\b", c, re.I))
        if v == right and not certain:
            hits.append(c)
    exactly_one(item, hits, "states the count the sample estimates, as an estimate")


def read_margin_size_alt(item) -> None:
    """Why one of two samples has the wider margin; the label heads the table."""
    four_distinct(item)
    if not item.table or len(item.table) != 3:
        raise Unreadable("the item does not print two samples")
    label = item.table[0][0]
    (a, pa, ma), (b, pb, mb) = ([r[0], Qs(r[1]), Qs(r[2])] for r in item.table[1:])
    for p, m in ((pa, ma), (pb, mb)):
        if not 0 < m < p:
            raise Defect("the table prints an interval that runs below zero")
    who = "|".join(re.escape(x) for x in (a, b))
    s = re.search(rf"margin of error for {re.escape(label.lower())} ({who}) is "
                  rf"(greater|less) than the margin of error for "
                  rf"{re.escape(label.lower())} ({who})", item.stem)
    if not s:
        raise Unreadable("the stem does not compare the two margins")
    first, word, second = s.group(1), s.group(2), s.group(3)
    got = {a: ma, b: mb}
    if (got[first] > got[second]) != (word == "greater"):
        raise Defect(f"the stem says {label} {first}'s margin is {word} than "
                     f"{label} {second}'s, but the table prints {got[first]} and "
                     f"{got[second]}")
    hits = []
    for c in item.choices:
        m = re.fullmatch(rf"{re.escape(label)} ({who}) had a (smaller|larger) "
                         rf"sample size\.", c)
        if not m:
            continue
        mine, other = (ma, mb) if m.group(1) == a else (mb, ma)
        if (m.group(2) == "smaller") == (mine > other):
            hits.append(c)
    exactly_one(item, hits, "states the sample sizes the two margins imply")


# ===================================== the Bluebook new kinds (wave m1, C2)

def read_poll_margin(item) -> None:
    """A two-way poll scaled to an election: the lead is (a - b) / n x N."""
    four_distinct(item)
    if not item.table or len(item.table) != 3:
        raise Unreadable("the item does not print a two-row poll")
    a, b = (Qs(r[1]) for r in item.table[1:])
    ns = nums(item.stem)
    if len(ns) != 2:
        raise Unreadable(f"the stem prints {len(ns)} numbers, not two")
    n, N = ns
    if n != a + b:
        raise Defect(f"the poll's two rows hold {a + b} people but the stem "
                     f"names {n}")
    lead_row = item.table[1][0] if a > b else item.table[2][0]
    if lead_row.lower().replace("for the ", "the ") not in item.stem.lower() and \
            lead_row.lower() not in item.stem.lower():
        raise Unreadable(f"the stem does not ask about the leader {lead_row!r}")
    exact = abs(a - b) * N / n
    vals = [Qs(c) for c in item.choices]
    best = min(abs(v - exact) for v in vals)
    near = [c for c, v in zip(item.choices, vals) if abs(v - exact) == best]
    exactly_one(item, near, f"is the expected margin {float(exact):.1f}")


USD = r"\$(\d[\d,]*\.\d\d)"


def read_mean_money(item) -> None:
    """A mean price and its margin, and four "It is ..." statements."""
    four_distinct(item)
    m = re.search(rf"{USD}, with an associated margin of error of {USD}", item.stem)
    if not m:
        raise Unreadable("the stem does not state a price and its margin")
    est, moe = Qs(m.group(1)), Qs(m.group(2))
    rep = study_reports(est, moe, is_random(item.stem), None, False)
    band = rep[("parameter", "frame")]
    hits, tight = [], {}
    for c in item.choices:
        t = c.replace("$", "")
        if not t.startswith("It is "):
            raise Unreadable(f"the option {c!r} is not a statement about the mean")
        modality = "certain" if re.search(r"\bexactly\b", t) else "plausible"
        vs = value_set(t)
        if vs is None:
            raise Unreadable(f"no value in {c!r}")
        if RANK[modality] <= RANK[band[0]] and covers(vs, band[1]):
            hits.append(c)
            tight[c] = vs
    exactly_one(item, hits, "is supported by the study the stem describes")
    key_is_tight(item, tight[hits[0]], band[1])


READERS = {
    "sstat.scale_count": (read_scale_count, "the option nearest the estimate"),
    "sstat.scale_group": (read_scale_group, "the option nearest the estimate"),
    "sstat.scale_range": (read_scale_range, "the range holding the estimate"),
    "sstat.scale_two_way": (read_scale_two_way, "the table re-added and scaled"),
    "sstat.scale_frequency": (read_scale_frequency, "the table re-added and scaled"),
    "sstat.interpret_mean": (read_interpret, "every sentence judged from the stem"),
    "sstat.interpret_percent": (read_interpret, "every sentence judged from the stem"),
    "sstat.interpret_table": (read_interpret_table, "the table and every sentence"),
    "sstat.subgroup_claim": (read_subgroup, "every sentence, no margin stated"),
    "sstat.count_claim": (read_count_claim, "estimate against certainty"),
    "sstat.plausible_count": (read_plausible_count, "every count and range"),
    "sstat.margin_size": (read_margin_size, "the stem and the table agreeing"),
    "sstat.sample_percent_grid_alt1": (read_supply_percent, "the grid-in from the stem"),
    "sstat.population_estimate_grid_alt1": (read_supply_estimate,
                                            "the grid-in from the stem"),
    "sstat.margin_lower_grid_alt1": (read_supply_lower, "the grid-in from the stem"),
    "sstat.scale_count_alt1": (read_scale_count, "the option nearest the estimate"),
    "sstat.scale_group_alt1": (read_scale_group_alt, "the option nearest the estimate"),
    "sstat.scale_range_alt1": (read_scale_range_alt, "the range holding the estimate"),
    "sstat.scale_two_way_alt1": (read_scale_two_way_alt, "the table re-added and scaled"),
    "sstat.scale_frequency_alt1": (read_scale_frequency_alt,
                                   "the table re-added and scaled"),
    "sstat.interpret_table_alt1": (read_interpret_table, "the table and every sentence"),
    "sstat.subgroup_claim_alt1": (read_subgroup_alt, "every sentence, no margin stated"),
    "sstat.count_claim_alt1": (read_count_claim_alt, "estimate against certainty"),
    "sstat.margin_size_alt1": (read_margin_size_alt, "the stem and the table agreeing"),
    "sstat.poll_margin": (read_poll_margin, "the poll re-added and scaled"),
    "sstat.mean_money": (read_mean_money, "every statement judged from the stem"),
}


# ============================== wave m2 D: medium and hard depth (depth.py)
#
# Read off the printed stem again. What comes from the topic is vocabulary
# only: how each scenario names the mean it estimates, or the count a
# count-shaped sentence is about.

from satbank.topics.sample_statistics_and_margin_of_error.families.depth import (  # noqa: E402
    COUNT_INTERVAL, MEAN_DATA)

_V = r"\d+(?:\.\d+)?"
_LIST = re.compile(rf"({_V}(?:, {_V})+,? and {_V})")


def margin_of(stem: str) -> Q:
    m = re.search(r"margin of error of\s+" + NUM, stem)
    if not m:
        raise Unreadable("the stem states no margin of error")
    return Qs(m.group(1))


def read_interpret_mean_med1(item) -> None:
    """The sample's values printed; their mean plus or minus the margin."""
    four_distinct(item)
    m = _LIST.search(item.stem)
    if not m:
        raise Unreadable("the stem prints no list of sample values")
    vals = [Qs(v) for v in re.split(r",? and |, ", m.group(1))]
    head = nums(item.stem[:m.start()])
    if not head or head[0] != len(vals):
        raise Defect(f"the stem names a sample of {head[:1]} but lists {len(vals)} "
                     f"values")
    moe = margin_of(item.stem)
    mean = sum(vals) / len(vals)
    if not is_random(item.stem):
        raise Unreadable("the sample is not described as random")
    band = ("band", mean - moe, mean + moe)
    subject = MEAN_DATA[item.params["ctx"]]["mean_np"].lower()
    hits, tight = [], {}
    for c in item.choices:
        if subject not in c.lower():
            continue                            # a sentence about individuals
        if re.search(r"\bexactly\b|not possible", c):
            continue                            # certainty a sample never gives
        vs = value_set(c)
        if vs is None:
            raise Unreadable(f"no value in {c!r}")
        if covers(vs, band):
            hits.append(c)
            tight[c] = vs
    exactly_one(item, hits, "is supported by the mean of the printed values")
    key_is_tight(item, tight[hits[0]], band)


def read_lower_med1(item) -> None:
    """The low end of the plausible counts, grid-in: N (e - m) / 100."""
    pcts = [Qs(x) for x in re.findall(NUM + r"%", item.stem)]
    if len(pcts) != 2:
        raise Unreadable(f"the stem prints {len(pcts)} percents, not two")
    e, m = pcts
    if margin_of(item.stem.replace("%", "")) != m:
        raise Unreadable("the second percent is not the margin of error")
    plain = [v for v in nums(re.sub(NUM + r"%", "", item.stem))]
    if len(plain) != 1:
        raise Unreadable(f"the stem prints {len(plain)} counts, not one population")
    want = plain[0] * (e - m) / 100
    if Qs(item.answer) != want:
        raise Defect(f"{e}% - {m}% of {plain[0]} is {want}; the item answers "
                     f"{item.answer!r}")


def _k_n_m(stem: str, count: int):
    moe = margin_of(stem)
    rest = nums(re.sub(r"margin of error of\s+" + NUM, "", stem))
    if len(rest) != count:
        raise Unreadable(f"the stem prints {len(rest)} counts, not {count}")
    return sorted(rest), moe


def read_count_interval(item) -> None:
    """k of n as a percent, then plus or minus the margin."""
    four_distinct(item)
    (k, n), moe = _k_n_m(item.stem, 2)
    if stated_population(item.stem) is not None:
        raise Unreadable("this kind states no population size")
    pct = 100 * k / n
    rep = study_reports(pct, moe, is_random(item.stem), None, True)
    band = rep[("parameter", "frame")][1]
    count_np = COUNT_INTERVAL[item.params["ctx"]]["count_np"]
    hits, tight = [], {}
    for c in item.choices:
        if count_np in c:
            continue        # a count, and the page never says how many there are
        modality = "certain" if re.search(r"\bexactly\b", c) else "plausible"
        vs = value_set(c)
        if vs is None:
            raise Unreadable(f"no value in {c!r}")
        if modality == "plausible" and covers(vs, band):
            hits.append(c)
            tight[c] = vs
    exactly_one(item, hits, "is supported by k of n and the margin")
    key_is_tight(item, tight[hits[0]], band)


def read_count_interval_hard1(item) -> None:
    """k of n, the margin, then the stated population: one count inside."""
    four_distinct(item)
    (k, n, N), moe = _k_n_m(item.stem, 3)
    pct = 100 * k / n
    lo, hi = N * (pct - moe) / 100, N * (pct + moe) / 100
    vals = [Qs(c) for c in item.choices]
    if vals != sorted(vals):
        raise Defect("the counts do not print in ascending order")
    hits = [c for c, v in zip(item.choices, vals) if lo <= v <= hi]
    exactly_one(item, hits, f"lies from {lo} to {hi}")


def _negative(text: str) -> bool:
    return bool(re.search(r"\bnot\b|\bfail to\b", text))


def read_plausible_count_hard1(item) -> None:
    """The range of counts for the group the estimate is *not* about."""
    four_distinct(item)
    pcts = [Qs(x) for x in re.findall(NUM + r"%", item.stem)]
    if len(pcts) != 2:
        raise Unreadable(f"the stem prints {len(pcts)} percents, not two")
    est, moe = pcts
    plain = nums(re.sub(NUM + r"%", "", item.stem))
    if len(plain) != 1:
        raise Unreadable("the stem does not print one population size")
    N = plain[0]
    said = [x for x in re.split(r"(?<=[.?])\s+", item.stem) if "margin of error" in x]
    ask = re.search(r"If ([a-z]) is (.*?), which", item.stem)
    if len(said) != 1 or not ask:
        raise Unreadable("the stem does not state the estimate and define the variable")
    sym = ask.group(1)
    other = _negative(ask.group(2)) != _negative(said[0])
    share = 100 - est if other else est
    band = ("band", N * (share - moe) / 100, N * (share + moe) / 100)
    hits, tight = [], {}
    for c in item.choices:
        m = re.fullmatch(rf"([\d,]+) < {sym} < ([\d,]+)", c)
        if m:
            claim = ("band", Qs(m.group(1)), Qs(m.group(2)))
        else:
            m = re.fullmatch(rf"{sym} ([<>]) ([\d,]+)", c)
            if not m:
                raise Unreadable(f"the option {c!r} is not a range in {sym}")
            claim = (("band", Qs(m.group(2)), None) if m.group(1) == ">"
                     else ("band", None, Qs(m.group(2))))
        if covers(claim, band):
            hits.append(c)
            tight[c] = claim
    exactly_one(item, hits, "covers the plausible counts of the group asked about")
    key_is_tight(item, tight[hits[0]], band)


READERS.update({
    "sstat.interpret_mean_med1": (read_interpret_mean_med1,
                                  "the printed values averaged, every sentence"),
    "sstat.margin_lower_grid_med1": (read_lower_med1, "the grid-in from the stem"),
    "sstat.count_interval": (read_count_interval, "k of n, every sentence"),
    "sstat.count_interval_hard1": (read_count_interval_hard1, "k of n, scaled, every count"),
    "sstat.plausible_count_hard1": (read_plausible_count_hard1,
                                    "the other group's range, every option"),
})


READERS.update({
    # meeting 2026-12-07 task 5: the corrected siblings print their parents'
    # stems, so their parents' readers read them
    "sstat.scale_group_alt2": (read_scale_group_alt, "the option nearest the estimate"),
    "sstat.poll_margin_alt1": (read_poll_margin, "the poll re-added and scaled"),
    "sstat.scale_count_alt2": (read_scale_count, "the option nearest the estimate"),
    "sstat.scale_count_alt3": (read_scale_count, "the option nearest the estimate"),
})


# ============================== meeting 2026-12-07 task 3: scenario siblings
#
# The stem is a scenario-library setup (who chose how many of how many, at
# random) plus the template's own sentences. Read back from the printed page:
# the sample size the result sentence names must be the one the setup printed,
# and the population the question names must be the one the setup printed and
# larger than the sample. Nothing here reads a case.

_SAMPLE_PCT = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<k>[\d,]+) (?P<t>[^.]+)\. "
                         r"What percent of the (?P=many) in the sample (?P=t)\?$")
_SAMPLE_EST = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<p>\d+)% (?P<t>[^.]+)\. Based "
                         r"on this sample, about how many of the (?P<N>[\d,]+) (?P=many) (?P=t)\?$")


def _setup_prints(stem: str, at: int, *values) -> None:
    """Every value must be printed in the setup, before the result sentence."""
    head = nums(stem[:at])
    for v in values:
        if v not in head:
            raise Unreadable(f"{v} is not a number the setup printed")


def read_supply_percent_alt2(item) -> None:
    """k of the n sampled, as a percent of the sample: 100 k / n, grid-in."""
    m = _SAMPLE_PCT.search(item.stem)
    if not m:
        raise Unreadable("the stem reports no count of the sample, or asks something else")
    n, k = Qs(m.group("n")), Qs(m.group("k"))
    _setup_prints(item.stem, m.start(), n)
    if not 0 < k < n:
        raise Defect(f"{k} of {n} is not a part of the sample")
    if Qs(item.answer) != 100 * k / n:
        raise Defect(f"{k} of {n} is {float(100 * k / n)}%; the item answers {item.answer!r}")


def read_supply_estimate_alt2(item) -> None:
    """p% of the sample, applied to the population the setup printed, grid-in."""
    m = _SAMPLE_EST.search(item.stem)
    if not m:
        raise Unreadable("the stem reports no percent of the sample, or asks something else")
    n, p, N = Qs(m.group("n")), Qs(m.group("p")), Qs(m.group("N"))
    _setup_prints(item.stem, m.start(), n, N)
    if not n < N:
        raise Defect(f"the sample of {n} is not smaller than the population of {N}")
    if Qs(item.answer) != N * p / 100:
        raise Defect(f"{p}% of {N} is {N * p / 100}; the item answers {item.answer!r}")


_SAMPLE_SCALE = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<k>[\d,]+) (?P<t>[^.]+)\. Based on "
                           r"this sample, which of the following is the best estimate of how many of the "
                           r"(?P<N>[\d,]+) (?P=many) (?P=t)\?$")


def read_scale_count_alt4(item) -> None:
    """k of the n sampled, scaled to the N the setup printed: the key must be
    the one option nearest N k / n."""
    four_distinct(item)
    m = _SAMPLE_SCALE.search(item.stem)
    if not m:
        raise Unreadable("the stem reports no count of the sample, or asks something else")
    n, k, N = Qs(m.group("n")), Qs(m.group("k")), Qs(m.group("N"))
    _setup_prints(item.stem, m.start(), n, N)
    if not 0 < k < n < N:
        raise Defect(f"{k} of {n} from {N} is not a count, a sample and a population")
    exact = N * k / n
    vals = [Qs(c) for c in item.choices]
    best = min(abs(v - exact) for v in vals)
    near = [c for c, v in zip(item.choices, vals) if abs(v - exact) == best]
    exactly_one(item, near, f"is nearest the estimate {float(exact):.2f}")


READERS.update({
    "sstat.sample_percent_grid_alt2": (read_supply_percent_alt2, "the grid-in from the stem"),
    "sstat.population_estimate_grid_alt2": (read_supply_estimate_alt2, "the grid-in from the stem"),
    "sstat.scale_count_alt4": (read_scale_count_alt4, "the option nearest the estimate"),
})


def _task3_faults() -> bool:
    """The task-3 scenario siblings, each fault proven refused."""
    print("\n  the task-3 scenario siblings:")
    ok = True

    def drift(name, reader, by):
        def run():
            item = generate(name, 0)
            item.answer = str(Qs(item.answer) + by)
            reader(item)
        return run

    def setup_edit(name, reader):
        """The population in the question no longer the one the setup printed."""
        def run():
            item = generate(name, 0)
            m = _SAMPLE_EST.search(item.stem)
            N = m.group("N")
            item.stem = item.stem[:m.start("N")] + N + "0" + item.stem[m.end("N"):]
            item.answer = str(Qs(N + "0") * Qs(m.group("p")) / 100)
            reader(item)
        return run

    ok &= _prove("a scenario sample-percent grid-in one point off its own counts",
                 drift("sstat.sample_percent_grid_alt2", read_supply_percent_alt2, 1))
    ok &= _prove("a scenario population estimate off its own percent",
                 drift("sstat.population_estimate_grid_alt2", read_supply_estimate_alt2, 10))
    ok &= _prove("a scenario estimate for a population the setup never printed",
                 setup_edit("sstat.population_estimate_grid_alt2", read_supply_estimate_alt2))
    ok &= _prove("a scenario scale-up keyed to the count in the sample, not scaled",
                 lambda: read_scale_count_alt4(_rekey_why(
                     generate("sstat.scale_count_alt4", _seed_with("sstat.scale_count_alt4",
                                                                   "gave the number in the sample and")),
                     "gave the number in the sample and")))
    return ok


def _rekey_why(item, prefix: str):
    """Key the option whose misconception starts with `prefix`."""
    hits = [i for i, r in enumerate(item.reasons) if r.startswith(prefix)]
    assert len(hits) == 1, f"the fault found {len(hits)} options for {prefix!r}"
    item.answer = "ABCD"[hits[0]]
    return item


def _bump(item, by=1):
    item.answer = str(Qs(item.answer) + by)
    return item


def _first_value_up(item):
    """Change the first printed sample value, so the list averages elsewhere."""
    first = _LIST.search(item.stem).group(1).split(", ")[0]
    return _edit(item, f"were {first},", f"were {Qs(first) + 2},")


def _m2_faults() -> bool:
    """Injected faults for the wave m2 readers, each one proven caught."""
    ok = True
    g = generate
    MEAN = dict(ctx="trail", options=["interval", "all_individuals",
                                      "median_center", "half_margin"])
    ok &= _prove("m2: a mean item keyed to a sentence about individuals",
                 lambda: read_interpret_mean_med1(_rekey_why(
                     g("sstat.interpret_mean_med1", 3, **MEAN), "applied the")))
    ok &= _prove("m2: a mean item keyed to the median-centred interval",
                 lambda: read_interpret_mean_med1(_rekey_why(
                     g("sstat.interpret_mean_med1", 7, **MEAN), "centered")))
    ok &= _prove("m2: a mean item keyed to half the margin",
                 lambda: read_interpret_mean_med1(_rekey_why(
                     g("sstat.interpret_mean_med1", 7, **MEAN), "read the margin")))
    ok &= _prove("m2: a mean item whose printed list no longer averages to the key",
                 lambda: read_interpret_mean_med1(_first_value_up(
                     g("sstat.interpret_mean_med1", 5, **MEAN))))
    ok &= _prove("m2: the count low end answered one off",
                 lambda: read_lower_med1(_bump(g("sstat.margin_lower_grid_med1", 2))))
    ok &= _prove("m2: the count low end with the stem's margin changed",
                 lambda: (lambda it: read_lower_med1(_edit(
                     it, f"margin of error of {margin_of(it.stem)}%",
                     f"margin of error of {margin_of(it.stem) + 1}%")))(
                     g("sstat.margin_lower_grid_med1", 2)))
    CI = dict(options=["interval", "complement", "half_margin", "count_band"])
    ok &= _prove("m2: k-of-n keyed to the complement's interval",
                 lambda: read_count_interval(_rekey_why(
                     g("sstat.count_interval", 4, **CI), "built")))
    ok &= _prove("m2: k-of-n keyed to the count sentence",
                 lambda: read_count_interval(_rekey_why(
                     g("sstat.count_interval", 4, **CI), "applied")))
    ok &= _prove("m2: k-of-n with the margin in the stem widened",
                 lambda: (lambda it: read_count_interval(_edit(
                     it, f"margin of error of {margin_of(it.stem)}%",
                     f"margin of error of {margin_of(it.stem) + 1}%")))(
                     g("sstat.count_interval", 6)))
    ok &= _prove("m2: a plausible count keyed to a count outside the interval",
                 lambda: read_count_interval_hard1(_rekey_why(
                     g("sstat.count_interval_hard1", 9, below=1), "took a count")))
    ok &= _prove("m2: a plausible count with the sample count changed in the stem",
                 lambda: (lambda it: read_count_interval_hard1(_edit(
                     it, f" {it.params['k']:,} ", f" {it.params['k'] + 9:,} ")))(
                     g("sstat.count_interval_hard1", 9)))
    PH = dict(wrongs=["trait_interval", "one_side", "above_upper"])
    ok &= _prove("m2: the complement range keyed to the estimate's own group",
                 lambda: read_plausible_count_hard1(_rekey_why(
                     g("sstat.plausible_count_hard1", 1, **PH), "found the")))
    ok &= _prove("m2: the complement question with the negation dropped",
                 lambda: read_plausible_count_hard1(_edit(
                     g("sstat.plausible_count_hard1", 0, ctx="eggs", **PH),
                     " that are not cracked,", " that are cracked,")))
    return ok


def sweep(name: str, draws: int):
    made, bad = 0, []
    for seed in range(draws):
        try:
            item = generate(name, seed)
        except ItemError:
            continue
        made += 1
        try:
            READERS[name][0](item)
        except (Defect, Unreadable) as exc:
            bad.append(f"{name} seed {seed}: {type(exc).__name__}: {exc}\n"
                       f"    {item.stem}\n    "
                       + "\n    ".join(f"{'*' if c == keyed(item) else ' '} {c}"
                                       for c in item.choices))
    return made, bad


def sources():
    from satbank.topics.sample_statistics_and_margin_of_error.bluebook import ALL as BB
    from satbank.topics.sample_statistics_and_margin_of_error.sources import ALL
    import random
    made, bad = 0, []
    for s in ALL + BB:
        item = s.build(random.Random(0))
        made += 1
        try:
            READERS[item.template][0](item)
        except (Defect, Unreadable) as exc:
            bad.append(f"{s.id}: {type(exc).__name__}: {exc}")
    return made, bad


# ===================================================================== selftest

def _prove(label: str, run) -> bool:
    try:
        run()
    except (Defect, Unreadable, ItemError) as exc:
        print(f"  ok   {label}\n         caught: {str(exc).splitlines()[0][:150]}")
        return True
    except Exception as exc:                                        # noqa: BLE001
        print(f"  FAIL {label}\n         crashed rather than reported: "
              f"{type(exc).__name__}: {exc}")
        return False
    print(f"  FAIL {label}\n         the reader passed an item it should refuse")
    return False


def _rekey(item, pick):
    hits = [i for i, c in enumerate(item.choices) if pick(c)]
    assert len(hits) == 1, f"the fault did not find one option to key: {item.choices}"
    item.answer = "ABCD"[hits[0]]
    return item


def _swap(item, pick, text):
    hits = [i for i, c in enumerate(item.choices) if pick(c)]
    assert len(hits) == 1, f"the fault did not find one option to swap: {item.choices}"
    assert item.choices[hits[0]] != text, "the fault swapped an option for itself"
    item.choices = list(item.choices)
    item.choices[hits[0]] = text
    return item


def _edit(item, old, new):
    assert old in item.stem, f"the fault's splice {old!r} is not in the stem"
    item.stem = item.stem.replace(old, new)
    return item


MENU = dict(ctx="menu", n=300, est=38, moe="11/2",
            options=["point", "greater_est", "interval", "count_from_sample"])
TEXTING = dict(ctx="texting", counts=[[110, 146], [139, 164], [166, 74]], moe=3,
               options=["error_rate", "not_possible_below", "point_upper",
                        "doubtful:35"])


def _upper(item):
    """The upper endpoint put in place of the lower one."""
    est, moe = nums(item.stem)
    item.answer = str(est + moe)
    return item


def _seed_with(name: str, why_prefix: str) -> int:
    """The first seed whose draw prints the distractor a fault needs."""
    for seed in range(200):
        item = generate(name, seed)
        if sum(r.startswith(why_prefix) for r in item.reasons) == 1:
            return seed
    raise AssertionError(f"no draw of {name} prints {why_prefix!r}")


def _task5_faults() -> bool:
    """The task-5 corrected siblings, each keyed to one of its own named
    distractors and proven refused."""
    print("\n  the task-5 corrected siblings:")
    ok = True
    for name, prefix, reader in (
            ("sstat.scale_group_alt2", "assumed the group splits evenly",
             read_scale_group_alt),
            ("sstat.scale_group_alt2", "found how many", read_scale_group_alt),
            ("sstat.poll_margin_alt1", "found how far the leader's", read_poll_margin),
            ("sstat.poll_margin_alt1", "found the difference in the poll",
             read_poll_margin),
            ("sstat.scale_count_alt2", "estimated the units that did not",
             read_scale_count),
            ("sstat.scale_count_alt3", "gave the number in the sample and",
             read_scale_count)):
        def run(name=name, prefix=prefix, reader=reader):
            item = _rekey_why(generate(name, _seed_with(name, prefix)), prefix)
            reader(item)
        ok &= _prove(f"{name} keyed to the distractor '{prefix} ...'", run)
    return ok


def selftest() -> int:
    """Thirty-seven injected faults, each one proven caught."""
    ok = True

    # 1 -- the point estimate keyed: the mistake the whole topic is about
    ok &= _prove("an interval item keyed to the point estimate",
                 lambda: read_interpret(_rekey(
                     generate("sstat.interpret_percent", 0, **MENU),
                     lambda c: c.endswith("is 38%."))))

    # 2 -- a second true sentence on the page: a wider interval is also
    #      supported, so the page has two defensible answers
    ok &= _prove("a second true sentence smuggled onto an interval page",
                 lambda: read_interpret(_swap(
                     generate("sstat.interpret_percent", 0, **MENU),
                     lambda c: c.startswith("The percent") and c.endswith("is 38%."),
                     "Plausible values of the percent of the students at the "
                     "school who support a menu change are between 30% and 46%.")))

    # 3 -- the stem's margin shrunk, so the printed interval is still true
    #      but is no longer the study's own interval
    ok &= _prove("an interval wider than the stem's own margin allows",
                 lambda: read_interpret(_edit(
                     generate("sstat.interpret_percent", 0, **MENU),
                     "margin of error of 5.5%", "margin of error of 4.5%")))

    # 3b -- and the other way: an interval narrower than the margin, which
    #       leaves out values the study says are plausible
    ok &= _prove("an interval narrower than the stem's own margin",
                 lambda: read_interpret(_edit(
                     generate("sstat.interpret_percent", 0, **MENU),
                     "margin of error of 5.5%", "margin of error of 6.5%")))

    # 4 -- the sample stops being random and the interval is left keyed
    ok &= _prove("an interval keyed on a sample that selected itself",
                 lambda: read_interpret(_edit(
                     generate("sstat.interpret_percent", 0, **MENU),
                     "300 students were selected at random and were asked in a "
                     "survey",
                     "300 students chose to complete a survey")))

    # 5 -- "it is not possible" keyed: the margin read as a bound
    ok &= _prove("a margin read as a bound and keyed",
                 lambda: read_interpret_table(_rekey(
                     generate("sstat.interpret_table", 0, **TEXTING),
                     lambda c: c.startswith("It is not possible"))))

    # 6 -- one cell of the two-way table bent, so the rows stop adding up
    def bent_row():
        item = generate("sstat.interpret_table", 0, **TEXTING)
        item.table = [list(r) for r in item.table]
        assert item.table[3][1] == "166", item.table[3]
        item.table[3][1] = "160"
        read_interpret_table(item)
    ok &= _prove("a two-way table whose rows stopped adding up", bent_row)

    # 7 -- the table re-added consistently, but no longer the percent the
    #      stem quotes: closure alone would not see this
    def moved_row():
        item = generate("sstat.interpret_table", 0, **TEXTING)
        item.table = [list(r) for r in item.table]
        item.table[3] = ["Heavy", "166", "134", "300"]      # 240 -> 300, closed row
        item.table[2] = ["Medium", "139", "104", "243"]     # give the 60 back
        item.table[4] = ["Total", "415", "384", "799"]
        read_interpret_table(item)
    ok &= _prove("a table that adds up but no longer gives the stem's estimate",
                 moved_row)

    # 8 -- a scaled-up count keyed to the count inside the sample
    ok &= _prove("a scale-up item keyed to the sample's own count",
                 lambda: read_scale_count(_rekey(
                     generate("sstat.scale_count", 0, ctx="council", N=50, n=20,
                              k=6, wrongs=["sample_count", "unpolled",
                                           "rate_as_count"]),
                     lambda c: c == "6")))

    # 9 -- a grid-in whose answer drifted from the table it was read off
    def bent_grid():
        item = generate("sstat.scale_two_way", 0, ctx="mayor", N=6000,
                        counts=[[202, 20], [34, 144]])
        assert item.answer == "3540", item.answer
        item.answer = "3550"
        read_scale_two_way(item)
    ok &= _prove("a grid-in that drifted from its own table", bent_grid)

    # 10 -- a second plausible range on the page
    ok &= _prove("two plausible ranges printed together",
                 lambda: read_plausible_count(_swap(
                     generate("sstat.plausible_count", 0, ctx="beads", N=10_000,
                              est=15, moe=2,
                              wrongs=["above_upper", "margin_to_estimate",
                                      "below_lower"]),
                     lambda c: c == "r < 1,300", "1,200 < r < 1,800")))

    # 11 -- the two margins swapped in the table, the key left alone
    def swapped_margins():
        item = generate("sstat.margin_size", 0, ctx="proposition", pcts=(52, 48),
                        moes=("21/5", "8/5"),
                        wrongs=["fewer_lost", "higher_pct", "larger_n"])
        item.table = [list(r) for r in item.table]
        item.table[1][2], item.table[2][2] = item.table[2][2], item.table[1][2]
        read_margin_size(item)
    ok &= _prove("a margin table swapped under its own stem", swapped_margins)

    # 12 -- the count item keyed to the sentence that insists on the count
    ok &= _prove("an estimated count keyed to the sentence that makes it certain",
                 lambda: read_count_claim(_rekey(
                     generate("sstat.count_claim", 0, ctx="fruit", n=80, k=20,
                              size=1500,
                              options=["must_wrong", "must_right", "best_wrong",
                                       "best_right"]),
                     lambda c: c.startswith("Exactly 375"))))

    # 19 -- the right verdict for a reason that would refuse every sample
    def bogus_reason():
        item = generate("sstat.interpret_percent", 24)
        assert item.params["random"] is False, "the seed stopped being a "\
                                               "self-selected draw"
        _swap(item, lambda c: "chose to take part themselves" in c,
              "Since the sample did not include all of the city's residents, no "
              "conclusion can be made.")
        read_interpret(item)
    ok &= _prove("the right verdict on a reason that would refuse every sample",
                 bogus_reason)

    # 20 -- "no conclusion can be made" keyed on a sample chosen at random
    ok &= _prove("a random sample keyed to no conclusion at all",
                 lambda: read_interpret(_rekey(
                     generate("sstat.interpret_percent", 0, ctx="television",
                              n=720, est=32, moe="341/100",
                              options=["more_than_upper", "interval",
                                       "no_conclusion_a", "no_conclusion_b"]),
                     lambda c: c.startswith("Since the sample did not include"))))

    print("\n  the wave m1 siblings, read the way their parents are:")

    def rekey_wrong(name, why_prefix, reader, seed=0):
        """Key a sibling's draw to the distractor its reason names."""
        def run():
            item = generate(name, seed)
            hits = [i for i, r in enumerate(item.reasons) if r.startswith(why_prefix)]
            assert len(hits) == 1, f"no single distractor {why_prefix!r}: {item.reasons}"
            item.answer = "ABCD"[hits[0]]
            reader(item)
        return run

    def drift(name, reader, by, seed=0):
        """Move a sibling grid-in's answer off the value its own page gives."""
        def run():
            item = generate(name, seed)
            item.answer = str(Qs(item.answer) + by)
            reader(item)
        return run

    ok &= _prove("a sample-percent grid-in one point off its own counts",
                 drift("sstat.sample_percent_grid_alt1", read_supply_percent, 1))
    ok &= _prove("a population-estimate grid-in off its own percent",
                 drift("sstat.population_estimate_grid_alt1", read_supply_estimate, 10))
    ok &= _prove("a lower endpoint read as the upper one",
                 lambda: read_supply_lower(_upper(
                     generate("sstat.margin_lower_grid_alt1", 1))))
    ok &= _prove("a scale-up sibling keyed to the sample's own count",
                 rekey_wrong("sstat.scale_count_alt1", "gave the number in the sample",
                             read_scale_count))
    ok &= _prove("a group sibling keyed to the group the question leaves out",
                 rekey_wrong("sstat.scale_group_alt1", "estimated the", read_scale_group_alt))
    ok &= _prove("a range sibling keyed to the smallest count's range",
                 rekey_wrong("sstat.scale_range_alt1", "used the smallest",
                             read_scale_range_alt))
    ok &= _prove("a two-way sibling whose answer drifted from its table",
                 drift("sstat.scale_two_way_alt1", read_scale_two_way_alt, 10))
    ok &= _prove("a frequency sibling whose answer drifted from its table",
                 drift("sstat.scale_frequency_alt1", read_scale_frequency_alt, 1))

    def bent_alt_table():
        item = generate("sstat.interpret_table_alt1", 0)
        item.table = [list(r) for r in item.table]
        item.table[1][1] = str(int(item.table[1][1].replace(",", "")) + 7)
        read_interpret_table(item)
    ok &= _prove("a table sibling whose first row stopped adding up", bent_alt_table)
    ok &= _prove("a subgroup sibling keyed to the wider population",
                 rekey_wrong("sstat.subgroup_claim_alt1", "applied a statistic",
                             read_subgroup_alt, seed=_seed_with(
                                 "sstat.subgroup_claim_alt1", "applied a statistic")))
    ok &= _prove("a count sibling keyed to the sentence that makes it certain",
                 rekey_wrong("sstat.count_claim_alt1", "read a scaled-up estimate",
                             read_count_claim_alt))

    def swapped_alt_margins():
        item = generate("sstat.margin_size_alt1", 0)
        item.table = [list(r) for r in item.table]
        item.table[1][2], item.table[2][2] = item.table[2][2], item.table[1][2]
        read_margin_size_alt(item)
    ok &= _prove("a margin sibling's table swapped under its own stem",
                 swapped_alt_margins)

    print("\n  the Bluebook new kinds:")
    ok &= _prove("a poll item keyed to the difference inside the poll",
                 rekey_wrong("sstat.poll_margin", "found the difference in the poll",
                             read_poll_margin))

    def bent_poll():
        item = generate("sstat.poll_margin", 0, ctx="mayor", a=483, b=320, N=6424,
                        wrongs=["sample_difference", "leader_votes",
                                "pop_minus_sample"])
        item.table = [list(r) for r in item.table]
        item.table[2][1] = "330"
        read_poll_margin(item)
    ok &= _prove("a poll whose rows no longer hold the people polled", bent_poll)
    ok &= _prove("a mean-price item keyed to the interval turned inside out",
                 rekey_wrong("sstat.mean_money", "turned the interval inside out",
                             read_mean_money, seed=_seed_with(
                                 "sstat.mean_money", "turned the interval inside out")))
    ok &= _prove("a mean-price interval wider than the stem's margin",
                 lambda: read_mean_money(_edit(
                     generate("sstat.mean_money", 0, ctx="tomatoes", n=30, est=423,
                              moe=8, options=["interval", "outside", "below_lower",
                                              "above_upper"]),
                     "margin of error of $0.08", "margin of error of $0.06")))

    print("\n  the engine refusing a wrong answer it was asked for:")
    # these call the generators directly rather than through `generate`, which
    # retries an ItemError sixty times and then reports only that it gave up --
    # what has to be seen here is the reason the engine gave
    import random as _r

    from satbank.topics.sample_statistics_and_margin_of_error.families.design import (
        margin_size, plausible_count)
    from satbank.topics.sample_statistics_and_margin_of_error.families.interpret import (
        interpret_percent, interpret_table)

    # 13 -- ask for a page whose supported sentence has been taken away
    ok &= _prove("a source item whose four options hold nothing",
                 lambda: interpret_percent(_r.Random(0), 0, ctx="characteristic",
                                           est="49/100", moe="1/25",
                                           # not "point" beside "point_exact":
                                           # that pair is refused for saying
                                           # the same thing twice, and the
                                           # proof would pass for a reason it
                                           # is not making
                                           options=["plausible_below",
                                                    "point_exact",
                                                    "plausible_above",
                                                    "greater_est"]))

    # 14 -- ask for a page with two supported sentences
    ok &= _prove("a source item asked to print two supported sentences",
                 lambda: interpret_table(_r.Random(0), 0, ctx="texting",
                                         counts=[[110, 146], [139, 164],
                                                 [166, 74]], moe=3,
                                         options=["interval",
                                                  "not_possible_below",
                                                  "point_upper", "doubtful:35"]))

    # 15 -- ask for the licensed range as a wrong answer
    ok &= _prove("a source item asked to print the licensed range as a distractor",
                 lambda: plausible_count(_r.Random(0), 0, ctx="beads", N=10_000,
                                         est=15, moe=2,
                                         wrongs=["interval", "above_upper",
                                                 "below_lower"]))

    # 16 -- ask for the licensed reason as a wrong answer
    ok &= _prove("a source item asked to print the licensed reason as a distractor",
                 lambda: margin_size(_r.Random(0), 0, ctx="proposition",
                                     pcts=(52, 48), moes=("21/5", "8/5"),
                                     wrongs=["smaller_n", "higher_pct",
                                             "larger_n"]))

    # 17 -- a range item keyed to a range the estimate does not fall in
    ok &= _prove("a range item keyed to a range the estimate misses",
                 lambda: read_scale_range(_rekey(
                     generate("sstat.scale_range", 0, ctx="forest", T=253,
                              vals=[51, 59, 45, 52, 73],
                              wrongs=["low", "median", "high"]),
                     lambda c: c == "12,500 to 13,500")))

    # 18 -- the error official item 2.1 exists to test: a statistic measured
    #       on one kind of unit, applied to the whole population
    ok &= _prove("a subgroup statistic keyed to the wider population",
                 lambda: read_subgroup(_rekey(
                     generate("sstat.subgroup_claim", 0, ctx="pond", n=150,
                              est=30,
                              options=["wider_majority", "wider_mean",
                                       "approx_wider", "approx_frame"]),
                     lambda c: c.startswith("Approximately 30% of all fish"))))

    ok &= _m2_faults()
    ok &= _task5_faults()
    ok &= _task3_faults()
    ok &= _w3g_faults()
    ok &= _t5b_faults()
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
        print(f"  {'ok ' if not bad else 'FAIL'}  {name:26} {made:5,} items, "
              f"{len(bad)} defects   ({note})")
        for b in bad[:3]:
            print("\n" + b + "\n")
        worst |= 1 if bad else 0
    if not args.template:
        made, bad = sources()
        print(f"  {'ok ' if not bad else 'FAIL'}  {'official + Bluebook items':26} "
              f"{made:5,} items, {len(bad)} defects   (read the same way)")
        for b in bad:
            print("         - " + b)
        worst |= 1 if bad else 0
    return worst


# ======================== meeting 2026-12-07 task 3 wave 3 (W3g): scenario siblings
#
# Read back from the printed page only: the sample and the population the
# sentences name must be numbers the setup printed; the percent, the margin
# and the counts come off the stem and the table. A pi-word check by word, not
# by letters: a trait like "faster shipping" holds the letters but no pi.

_PI_WORD_W3 = re.compile(r"(?<![A-Za-z])pi(?![A-Za-z])|π")
_W3_RESULT = re.compile(r"Of these (?P<n>[\d,]+) (?P<many>[^,]+?), (?P<k>[\d,]+) (?P<t>[^.]+)\. ")


def _w3_four(item) -> None:
    if len(item.choices) != 4 or len(set(item.choices)) != 4:
        raise Defect(f"the page does not print four different options: {item.choices}")
    for c in item.choices:
        if _PI_WORD_W3.search(c):
            raise Defect(f"the option {c!r} carries pi")
        for m in re.finditer(rf"between {NUM}[^.]*? and {NUM}", c, re.I):
            if Qs(m.group(1)) >= Qs(m.group(2)):
                raise Defect(f"the option {c!r} prints a range that is not one")


def read_count_interval_alt1(item) -> None:
    """k of the n sampled is the percent; plus or minus the margin is what the
    study supports about the percent of the N the setup printed."""
    _w3_four(item)
    m = _W3_RESULT.search(item.stem)
    e = re.search(r"These results were used to estimate the percent of all (?P<N>[\d,]+) .*?, with an "
                  r"associated margin of error of (?P<m>\d+(?:\.\d+)?)%\.", item.stem)
    if not m or not e:
        raise Unreadable("the stem reports no count of the sample, or no estimate and margin")
    n, k, N, moe = Qs(m.group("n")), Qs(m.group("k")), Qs(e.group("N")), Qs(e.group("m"))
    _setup_prints(item.stem, m.start(), n, N)
    if not 0 < k < n < N:
        raise Defect(f"{k} of {n} from {N} is not a count, a sample and a population")
    pct = 100 * k / n
    rep = study_reports(pct, moe, is_random(item.stem), N, True)
    hits = []
    for c in item.choices:
        aspect = "count" if "the number of" in c else "parameter"
        modality = "certain" if re.search(r"\bexactly\b", c) else "plausible"
        vs = value_set(c)
        if vs is None:
            raise Unreadable(f"no value in {c!r}")
        r = rep.get((aspect, "frame"))
        if r and RANK[modality] <= RANK[r[0]] and covers(vs, r[1]):
            hits.append(c)
    exactly_one(item, hits, "is supported by k of n and the margin")
    key_is_tight(item, value_set(hits[0]), rep[("parameter", "frame")][1])


def read_count_claim_alt2(item) -> None:
    """k of the n sampled, scaled to the N the question names: only the best-
    estimate sentence with N k / n holds."""
    _w3_four(item)
    m = _W3_RESULT.search(item.stem)
    q = re.search(r"most appropriate conclusion about the (?P<N>[\d,]+) ", item.stem)
    if not m or not q:
        raise Unreadable("the stem reports no count of the sample, or names no population")
    n, k, N = Qs(m.group("n")), Qs(m.group("k")), Qs(q.group("N"))
    _setup_prints(item.stem, m.start(), n, N)
    if not 0 < k < n < N:
        raise Defect(f"{k} of {n} from {N} is not a count, a sample and a population")
    right = N * k / n
    hits = []
    for c in item.choices:
        v = nums(c)[-1]
        certain = bool(re.search(r"\bmust\b|\bexactly\b", c, re.I))
        if v == right and not certain:
            hits.append(c)
    exactly_one(item, hits, "states the count the sample estimates, as an estimate")


def read_scale_two_way_alt2(item) -> None:
    """The table re-added to the sample the setup printed; the Yes column scaled
    to the population the question names."""
    q = re.search(r"best estimate of the number of the (?P<N>[\d,]+) ", item.stem)
    if not q:
        raise Unreadable("the stem names no population")
    N = Qs(q.group("N"))
    head = nums(item.stem[:item.stem.index("The table shows")])
    if N not in head:
        raise Unreadable(f"{N} is not a number the setup printed")
    if item.table[0][1:] != ["Yes", "No"]:
        raise Unreadable(f"the table is not headed Yes and No: {item.table[0]}")
    body = closed_table(item)
    n = sum(sum(r) for r in body)
    if Q(n) not in head:
        raise Defect(f"the table holds {n} units, a sample the setup never printed")
    col = sum(r[0] for r in body)
    exact = N * col / n
    if 2 * (exact - exact.numerator // exact.denominator) == 1:
        raise Defect(f"the estimate {exact} sits halfway between two whole counts")
    if exact.denominator != 1 and "nearest whole number" not in item.stem:
        raise Defect(f"the estimate is {float(exact):.2f}, not whole, and the stem never says to round it")
    want = snap(exact)
    if Qs(item.answer) != want:
        raise Defect(f"the table gives {col} of {n} and the stem a population of {int(N)}, so the "
                     f"estimate is {want}; the item answers {item.answer!r}")


READERS.update({
    "sstat.count_interval_alt1": (read_count_interval_alt1, "k of n, every sentence"),
    "sstat.count_claim_alt2": (read_count_claim_alt2, "estimate against certainty"),
    "sstat.scale_two_way_alt2": (read_scale_two_way_alt2, "the table re-added and scaled"),
})


def _w3g_faults() -> bool:
    """The wave-3 W3g scenario siblings, each fault proven refused."""
    print("\n  the task-3 wave-3 (W3g) scenario siblings:")
    ok = True
    for name, prefix, reader in (
            ("sstat.count_interval_alt1", "built the interval around", read_count_interval_alt1),
            ("sstat.count_interval_alt1", "applied the margin of error", read_count_interval_alt1),
            ("sstat.count_claim_alt2", "read a scaled-up estimate", read_count_claim_alt2)):
        def run(name=name, prefix=prefix, reader=reader):
            reader(_rekey_why(generate(name, _seed_with(name, prefix)), prefix))
        ok &= _prove(f"{name} keyed to the distractor '{prefix} ...'", run)

    def in_sample():
        item = generate("sstat.scale_two_way_alt2", 0)
        item.answer = str(sum(int(r[1].replace(",", "")) for r in item.table[1:]))
        read_scale_two_way_alt2(item)
    ok &= _prove("sstat.scale_two_way_alt2 keyed to the count in the sample", in_sample)

    def unrounded():
        item = next(it for it in (generate("sstat.scale_two_way_alt2", s) for s in range(200))
                    if "nearest whole number" in it.stem)
        item.stem = item.stem.replace(" (Round your answer to the nearest whole number.)", "")
        read_scale_two_way_alt2(item)
    ok &= _prove("sstat.scale_two_way_alt2 rounded without saying so", unrounded)
    return ok


# ---------------------------------------- task 5 (families/fixes_t5.py)

def read_scale_two_way_alt3(item) -> None:
    """The parent's reading (the table re-added and the asked-for column scaled), and a best estimate that is not
    whole is asked rounded: the key is rounded, so a stem that never says so marks the exact value wrong."""
    read_scale_two_way(item)
    n = nums(item.stem)[0]
    named = [j for j, h in enumerate(item.table[0][1:]) if h.lower() in item.stem.lower()]
    size = re.search(r"total of ([\d,]+)|has ([\d,]+) employees", item.stem)
    N = Qs(size.group(1) or size.group(2))
    col = sum(r[named[0]] for r in closed_table(item, n=int(n)))
    exact = N * col / n
    if exact.denominator != 1 and "nearest whole number" not in item.stem:
        raise Defect(f"the estimate is {float(exact):.2f}, not whole, and the stem never says to round it")
    if len(item.answer) > 5:
        raise Defect(f"the answer {item.answer!r} does not fit the grid")


READERS["sstat.scale_two_way_alt3"] = (read_scale_two_way_alt3, "the table re-added and scaled, rounding asked")


def _t5b_faults() -> bool:
    """Task 5 second batch: each corrected sibling's fault proven refused."""
    print("\n  the task-5 second-batch corrected siblings:")

    def unrounded():
        item = next(it for it in (generate("sstat.scale_two_way_alt3", s) for s in range(200))
                    if "nearest whole number" in it.stem)
        item.stem = item.stem.replace(" (Round your answer to the nearest whole number.)", "")
        read_scale_two_way_alt3(item)
    return _prove("sstat.scale_two_way_alt3 rounded without saying so", unrounded)


if __name__ == "__main__":
    sys.exit(main())
