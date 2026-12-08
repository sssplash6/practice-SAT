"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md, group T5): the corrected parent's
mathematics and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  prob.freq_grouped_alt5        of those at least a, what fraction are at least b (medium, MCQ and grid-in);
                                data_set cases. Parent prob.freq_grouped (official 2.9), served through its
                                corrected sibling prob.freq_grouped_alt3, whose pool (`traps._grouped_pool`)
                                and key placement (`traps._place`) this uses.
  prob.two_way.joint_alt2       P(row and column) off a two-way table (medium, MCQ and grid-in); survey cases.
                                Parent prob.two_way.joint, served through its corrected sibling joint_alt1,
                                whose named mistakes this prints.
  prob.two_way.conditional_alt2 P(A | B) off a two-way table (medium, MCQ and grid-in); survey cases. Parent
                                prob.two_way.conditional, served through its corrected sibling
                                conditional_alt1 (families/fictional.py), whose named mistakes this prints.
  prob.two_way.cell_from_total_alt2  one cell of the table recovered from the stated sample size (easy, MCQ);
                                survey cases. Parent prob.two_way.cell_from_total, served through its
                                corrected sibling cell_from_total_alt1, whose named mistakes this prints.
  prob.count_from_prob_alt1     the count with the trait from the sample size and a stated probability (easy,
                                MCQ and grid-in); survey cases. Parent prob.count_from_prob ("single" mode).
  prob.two_way.grouped_alt1     P(A | B) where A or B merges two of three rounds (hard, MCQ and grid-in); survey
                                cases. Parent prob.two_way.grouped.

A survey case gives a random sample, its members and one yes-or-no trait. The two-way table crosses that trait
with the template's own second category: the sample was chosen in two or three rounds (or weeks), and the table
counts, for each round, the members with the trait (Yes) and without it (No). Every count comes from the case:
the grand total is the case's sample size, and the share with the trait stays inside the case's share range.
Questions name the trait only through the case's plural phrase ("that have curled wings"), so no verb is ever
conjugated for a phrase the case wrote in the plural.

The case never reaches the audit: params carry the cells, the event and the condition (audit.two_way) or the
counts and the cuts (audit.grouped), and `case` for the record.
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as Q

from ....item import ItemError
from ....scenarios import draw, fill, pick, units
from ..values import count as COUNT
from ..values import griddable, mcq, ratio, spr
from ..world import Event, Table, meet
from .traps import GRID_NOTE, _as_spr, _fmt, _grouped_pool, _place
from .twoway import PLACES, SURFACES, guard_surface, render, _closest
from .simple import _dp
from .variety import _salt

__all__ = ["freq_grouped_alt5", "joint_alt2", "conditional_alt2", "cell_from_total_alt2",
           "count_from_prob_alt1", "grouped_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ====================================================== prob.freq_grouped_alt5 (data_set)

# measure nouns that read after "a" in "with a weight of at least 700 pounds"
NOUNS = ("weight", "time", "length", "distance", "mass", "height", "depth", "price", "fee", "rent",
         "donation", "speed", "score", "area", "use", "temperature", "attendance", "audience", "life")
WIDTHS = (2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000)


def _plural_label(case) -> bool:
    """'calls', 'passengers', 'orders packed': a count printed as 'at least 30 calls'."""
    w = case.roles["value"].label.split()[0]
    return w.endswith("s") and not w.endswith("ss")


def _grouped_case(case) -> bool:
    """A case whose single values are whole numbers above 0, whose measure names its unit the way the case's
    unit prints, and whose label reads in one of the two question shapes."""
    v = case.roles["value"]
    if any(Q(str(x)).denominator != 1 for x in (v.lo, v.hi, v.step)) or Q(str(v.lo)) <= 0:
        return False
    u = units.unit(v.unit)
    if v.unit != "count" and f", in {u.many}," not in case.text["measure"]:
        return False
    return _plural_label(case) or v.label.split()[-1] in NOUNS


def _amount(case, x) -> str:
    v = case.roles["value"]
    return units.number(x) if v.unit == "count" else units.qty(x, v.unit)


def _hav(case, x) -> str:
    """'at least 30 calls' or 'a weight of at least 700 pounds'."""
    lab = case.roles["value"].label
    if _plural_label(case):
        return f"at least {units.number(x)} {lab}"
    return f"{units.an(lab)} {lab} of at least {_amount(case, x)}"


def _lvl(case, x) -> str:
    """The cut on its own, for the wrong answers' names: '30 calls', '700 pounds', 'a score of 70'."""
    lab = case.roles["value"].label
    if _plural_label(case):
        return f"{units.number(x)} {lab}"
    if case.roles["value"].unit == "count":
        return f"{units.an(lab)} {lab} of {units.number(x)}"
    return units.qty(x, case.roles["value"].unit)


def freq_grouped_alt5(rng: random.Random, seed: int, *, case_id=None, n=None, bands=None, width=None,
                      start=None, counts=None, cut=None, cut2=None, frame=None, total_row=None, fmt=None,
                      tier="medium"):
    """Of the members at or above one cut, what fraction are at or above a higher cut? A table of ordered
    intervals of one measurement, from a data_set case."""
    name = "prob.freq_grouped_alt5"
    _salt(rng, 5)
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _grouped_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi, step = int(Q(str(v.lo))), int(Q(str(v.hi))), int(Q(str(v.step)))
    bands = bands or rng.randint(5, 7)
    N = int(n) if n is not None else int(draw(rng, case, "n"))
    if N < bands + 2:
        raise ItemError("too few members to fill every interval")
    span = hi - lo
    widths = [w for w in WIDTHS if w % step == 0 and bands * w <= span + 1 and 2 * bands * w >= span]
    if width is None:
        if not widths:
            raise ItemError("no interval width fits this measurement's range")
        width = rng.choice(widths)
    starts = list(range(-(-lo // width) * width, hi + 2 - bands * width, width))
    if start is None:
        if not starts:
            raise ItemError("the intervals do not fit inside the believable values")
        start = rng.choice(starts)
    if counts is None:
        cuts_at = sorted(rng.sample(range(1, N), bands - 1))
        counts = [b - a for a, b in zip([0] + cuts_at, cuts_at + [N])]
    if len(counts) != bands or bands < 4 or sum(counts) != N or min(counts) < 1:
        raise ItemError("the counts do not fill the intervals")
    lows = [start + i * width for i in range(bands)]
    if lows[0] < lo or lows[-1] + width - 1 > hi:
        raise ItemError("the intervals run past the believable values")
    labels = [f"{a:,}–{a + width - 1:,}" for a in lows]
    cut = rng.randrange(1, bands - 2) if cut is None else cut
    cut2 = rng.randrange(cut + 1, bands - 1) if cut2 is None else cut2
    if not 0 <= cut < cut2 < bands:
        raise ItemError("the two cuts do not order")
    den, num = sum(counts[cut:]), sum(counts[cut2:])
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    a, b = lows[cut], lows[cut2]
    frame = frame or rng.choice(("of", "if"))
    total_row = rng.random() < 0.4 if total_row is None else total_row
    fmt = _fmt(name, seed, fmt)

    one, many = case.text["member_one"], case.text["member_many"]
    pool = _grouped_pool(counts, cut, cut2, labels, one, many, _lvl(case, a), _lvl(case, b))
    intro = f"{fill(case, 'setup', {'n': N})} The frequency table summarizes {case.text['measure']}."
    if v.label.split()[-1] == one:
        # the measure is the member itself ("the amount of each donation"): "the donations of at least $125"
        with_a, had_b = f"of at least {_amount(case, a)}", f"was at least {_amount(case, b)}"
        had_b_pl = f"were at least {_amount(case, b)}"
    else:
        with_a, had_b = f"with {_hav(case, a)}", f"had {_hav(case, b)}"
        had_b_pl = had_b
    if frame == "of":
        ask = f"Of the {many} {with_a}, what fraction {had_b_pl}?"
    else:
        ask = (f"If one of the {many} {with_a} is selected at random, what is the probability that the "
               f"selected {one} {had_b}?")
    stem = f"{intro} {ask}"
    key = ratio(num, den)
    what = "fraction" if frame == "of" else "probability"
    rationale = (f"{den:,} of the {many} are in the intervals from {a:,} up, and {num:,} of those are in the "
                 f"intervals from {b:,} up, so the {what} is {key.plain()}.")
    lab = v.label[0].upper() + v.label[1:]
    head = lab if (_plural_label(case) or v.unit == "count") else f"{lab} ({units.unit(v.unit).many})"
    rows = [[head, f"Number of {many}"]] + [[t, f"{k:,}"] for t, k in zip(labels, counts)]
    if total_row:
        rows.append(["Total", f"{N:,}"])
    P = {"kind": "prob_grouped_alt5", "counts": list(counts), "cut": cut, "cut2": cut2, "case": case.id}
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "frequency table", tier, seed, stem + GRID_NOTE, Q(num, den), rationale,
                   params=P, table=rows, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "frequency table", tier, seed, stem, key, chosen, rng, rationale, params=P, table=rows)


# ================================================ prob.two_way.joint_alt2 / conditional_alt2 (survey)

_PLACE = {0: "whole percent", 1: "tenth of a percent", 2: "hundredth of a percent"}
# the template's own second category; "weeks" was tried and dropped: many setups already name the period
# ("during one week", "this spring"), so only rounds of choosing fit every case
SPLITS = {"round": ("Round", "chosen in {k} rounds")}
WORDS = {2: "two", 3: "three"}


class _Survey:
    """A survey case's sample laid out as a two-way table: rows Yes / No (the trait), columns the rounds."""

    def __init__(self, rng, case, k, split, N, share):
        self.case, self.k, self.split = case, k, split
        self.one, self.many, self.trait = case.text["member_one"], case.text["member_many"], case.text["trait"]
        head, _ = SPLITS[split]
        self.cols = [f"{head} {j + 1}" for j in range(k)]
        self.word = split                                   # "round" -> "chosen in round 2"
        # round sizes: whole tens where the sample allows, none under half an even share
        unit = 10 if N % 10 == 0 else 5 if N % 5 == 0 else 1
        m = N // unit
        if m < 4 * k:
            raise ItemError("the sample is too small to split into rounds")
        while True:
            cuts_at = sorted(rng.sample(range(1, m), k - 1))
            parts = [b - a for a, b in zip([0] + cuts_at, cuts_at + [m])]
            if min(parts) * 2 * k >= m:
                break
        sizes = [p * unit for p in parts]
        yes = []
        for s in sizes:
            jit = max(1, s // 25)
            y = round(Q(s * share, 100)) + rng.randint(-jit, jit)
            if not 1 <= y <= s - 1:
                raise ItemError("a round has every member, or none, with the trait")
            yes.append(y)
        Y = sum(yes)
        r = case.roles["share"]
        if not Q(str(r.lo)) <= Q(100 * Y, N) <= Q(str(r.hi)):
            raise ItemError("the sample's share with the trait left the case's believable range")
        self.T = Table([yes, [s - y for s, y in zip(sizes, yes)]])
        self.N = N

    # the English: every phrase is plural, so the case's plural trait never needs a singular verb
    def chosen(self, j):
        return f"chosen in {self.word} {j + 1}"

    def g_col(self, j):
        return f"{self.many} {self.chosen(j)}"

    def g_yes(self):
        return f"{self.many} that {self.trait}"

    def printed(self, margins):
        head = [""] + self.cols + (["Total"] if margins else [])
        out = [head]
        for i, lab in enumerate(("Yes", "No")):
            row = [lab] + [f"{v:,}" for v in self.T.cells[i]]
            if margins:
                row.append(f"{self.T.row_total(i):,}")
            out.append(row)
        if margins:
            out.append(["Total"] + [f"{self.T.col_total(j):,}" for j in range(self.k)] + [f"{self.N:,}"])
        return out

    def intro(self, population):
        _, how = SPLITS[self.split]
        setup = fill(self.case, "setup", {"sample": self.N, "population": population})
        return (f"{setup} The {self.many} were {how.format(k=WORDS[self.k])}. The table shows how many were "
                f"{'chosen in each ' + self.split}, sorted by whether they {self.trait} (Yes) or not (No).")


def _survey(rng, seed, name, case_id, k, split, sample, share, population):
    case = pick(rng, "survey", upto=WAVE, where=lambda c: case_id is None or c.id == case_id)
    N = int(sample) if sample is not None else int(draw(rng, case, "sample"))
    share = Q(share) if share is not None else draw(rng, case, "share")
    pop = int(population) if population is not None else int(draw(rng, case, "population"))
    if not N < pop:
        raise ItemError("the sample is not smaller than the population")
    k = k or rng.choice((2, 3))
    split = split or rng.choice(sorted(SPLITS))
    return _Survey(rng, case, k, split, N, share), pop


def _params(kind, S, ev, given, surface, places, approx=False):
    return {"kind": kind, "case": S.case.id, "cells": [list(r) for r in S.T.cells],
            "ev_rows": None if ev.rows is None else list(ev.rows),
            "ev_cols": None if ev.cols is None else list(ev.cols),
            "gv_rows": None if given.rows is None else list(given.rows),
            "gv_cols": None if given.cols is None else list(given.cols),
            "surface": surface, "places": places, "approx": bool(approx)}


def _surface(rng, fmt, surface, places):
    if fmt == "spr":
        return "reduced", 0
    surface = surface or rng.choice(SURFACES)
    return surface, PLACES.get(surface, 0) if places is None else places


def joint_alt2(rng: random.Random, seed: int, *, case_id=None, k=None, split=None, sample=None, share=None,
               population=None, cj=None, surface=None, places=None, frame=None, margins=None, fmt=None,
               tier="medium"):
    """P(Yes and round j): one cell over the whole sample."""
    name = "prob.two_way.joint_alt2"
    _salt(rng, 3)
    S, pop = _survey(rng, seed, name, case_id, k, split, sample, share, population)
    T, N = S.T, S.N
    fmt = _fmt(name, seed, fmt)
    margins = rng.random() < 0.75 if margins is None else margins
    cj = rng.randrange(S.k) if cj is None else cj
    ev = Event(rows=(0,), cols=(cj,))
    surface, places = _surface(rng, fmt, surface, places)
    num = T.count(ev)
    rt, ct = T.row_total(0), T.col_total(cj)
    guard_surface(num, N, surface, places, False)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    rg, cg = S.g_yes(), S.g_col(cj)
    pool = [
        ("over_row", f"divided by the number of {rg} instead of by all {N:,} {S.many}", val(num, rt)),
        ("over_col", f"divided by the number of {cg} instead of by all {N:,} {S.many}", val(num, ct)),
        ("row", f"used the number of {rg}, ignoring the second condition", val(rt, N)),
        ("col", f"used the number of {cg}, ignoring the first condition", val(ct, N)),
        ("union", f"counted the {S.many} that are in the Yes row or the {S.cols[cj]} column rather than "
                  f"in both", val(rt + ct - num, N)),
        ("sum", f"added the two totals without subtracting the {S.many} counted twice", val(rt + ct, N)),
        ("not", f"found the probability of the complement, the {N - num:,} {S.many} outside that cell",
         val(N - num, N)),
    ]
    near = [(0, j) for j in range(S.k) if j != cj] + [(1, cj)]
    far = [(1, j) for j in range(S.k) if j != cj]
    for i, j in near + far:
        pool.append((f"cell{i}{j}", f"read the cell for {('Yes', 'No')[i]} and {S.cols[j]} instead",
                     val(T.cells[i][j], N)))

    frame = frame or rng.choice(("fraction", "select"))
    if surface == "percent":
        frame = "fraction"                  # a rounded percent is asked only where the stem says it is rounded
    if frame == "fraction":
        lead = (f"To the nearest {_PLACE[places]}, what percent" if surface == "percent"
                else "What fraction")
        ask = f"{lead} of the {N:,} {S.many} were {S.chosen(cj)} and {S.trait}?"
    else:
        ask = (f"If one of the {N:,} {S.many} is selected at random, what is the probability that the "
               f"selected {S.one} is one of the {S.word} {cj + 1} {S.many} that {S.trait}?")
    stem = f"{S.intro(pop)} {ask}"
    key = render(num, N, surface, places)
    P = _params("prob_joint_alt2", S, ev, Event(), surface, places)
    rationale = (f"The cell for Yes and {S.cols[cj]} holds {num:,} of the {N:,} {S.many}, so the "
                 f"{'percent' if surface == 'percent' else 'probability'} is {key.plain()}.")
    table = S.printed(margins)
    if fmt == "spr":
        if not griddable(Q(num, N)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, N), rationale,
                   params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale, params=P, table=table)


HEDGED = ("select",)


def conditional_alt2(rng: random.Random, seed: int, *, case_id=None, k=None, split=None, sample=None,
                     share=None, population=None, given=None, cj=None, surface=None, places=None, frame=None,
                     margins=None, fmt=None, approx=None, tier="medium"):
    """P(Yes | round j) or P(round j | Yes)."""
    name = "prob.two_way.conditional_alt2"
    _salt(rng, 4)
    S, pop = _survey(rng, seed, name, case_id, k, split, sample, share, population)
    T, N = S.T, S.N
    fmt = _fmt(name, seed, fmt)
    margins = rng.random() < 0.75 if margins is None else margins
    cj = rng.randrange(S.k) if cj is None else cj
    given = given or rng.choice(("col", "row"))         # col: given round j, is it Yes?  row: given Yes, round j?
    E = Event(rows=(0,)) if given == "col" else Event(cols=(cj,))
    G = Event(cols=(cj,)) if given == "col" else Event(rows=(0,))
    num, den = T.count(meet(E, G)), T.count(G)
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    surface, places = _surface(rng, fmt, surface, places)
    frame = frame or rng.choice(("fraction", "select"))
    if surface == "percent":
        frame = "fraction"                  # a rounded percent is asked only where the stem says it is rounded
    if approx is None:
        approx = surface == "decimal" and fmt == "mcq" and frame in HEDGED and rng.random() < 0.45
    if approx and (surface != "decimal" or frame not in HEDGED):
        raise ItemError("only a decimal answer under a frame that can say 'closest to' is offered as the "
                        "closest of four")
    guard_surface(num, den, surface, places, approx)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    n_ev = T.count(E)
    if given == "col":
        cdg, evg = S.g_col(cj), S.g_yes()
        cond_all = f"found the fraction of all {N:,} {S.many} that were {S.chosen(cj)}"
        others = [("row", 1, "No", "Yes")]                       # the event's own axis: the No row
        ins = [(j, S.cols[j]) for j in range(S.k) if j != cj]    # the condition's axis: other rounds
    else:
        cdg, evg = S.g_yes(), S.g_col(cj)
        cond_all = f"found the fraction of all {N:,} {S.many} that {S.trait}"
        others = [("col", j, S.cols[j], S.cols[cj]) for j in range(S.k) if j != cj]
        ins = [(1, "No")]
    pool = [
        ("joint", f"divided by all {N:,} {S.many} instead of by the {den:,} {cdg}", val(num, N)),
        ("reverse", f"divided by the number of {evg} instead of by the number of {cdg} (the conditional the "
                    f"other way round)", val(num, n_ev)),
        ("event_over_grand", f"used the number of {evg} over all {N:,} {S.many}, ignoring the condition",
         val(n_ev, N)),
        ("complement_in", f"found the fraction of the {cdg} in the No row" if given == "col" else
                          f"found the fraction of the {cdg} outside the {S.cols[cj]} column", val(den - num, den)),
        ("cond_over_grand", cond_all, val(den, N)),
        ("count_as_percent", f"reported the count {num:,} itself as the percent",
         val(num, 100) if surface == "percent" else None),
    ]
    for axis, i, lab, mine in others:
        o = Event(rows=(i,)) if axis == "row" else Event(cols=(i,))
        kk = T.count(meet(o, G))
        word = "row" if axis == "row" else "column"
        pool.append((f"other{i}", f"read the {lab} {word} rather than the {mine} {word}", val(kk, den)))
        pool.append((f"over_other{i}", f"divided by the count for {lab} instead of by the total for the "
                                       f"{cdg}", val(num, kk)))
        pool.append((f"diff{i}", f"subtracted the counts for {mine} and {lab} in the given group instead of "
                                 f"using one of them", val(abs(num - kk), den)))
    for i, lab in ins:
        o = Event(cols=(i,)) if given == "col" else Event(rows=(i,))
        pool.append((f"in{i}", f"answered the question for the {lab} group instead",
                     val(T.count(meet(E, o)), T.count(o))))

    prob = "which of the following is closest to the probability" if approx else "what is the probability"
    if surface == "percent":
        lead = f"To the nearest {_PLACE[places]}, what percent"
    else:
        lead = "What fraction"
    if given == "col":
        if frame == "fraction":
            ask = f"{lead} of the {S.g_col(cj)} {S.trait}?"
        else:
            ask = (f"If one of the {S.g_col(cj)} is selected at random, {prob} that the selected {S.one} is "
                   f"one of those that {S.trait}?")
    else:
        if frame == "fraction":
            ask = (f"Of the {S.g_yes()}, {lead[0].lower() + lead[1:]} were {S.chosen(cj)}?"
                   if surface != "percent" else f"{lead} of the {S.g_yes()} were {S.chosen(cj)}?")
        else:
            ask = (f"If one of the {S.g_yes()} is selected at random, {prob} that the selected {S.one} was "
                   f"{S.chosen(cj)}?")
    stem = f"{S.intro(pop)} {ask}"
    key = render(num, den, surface, places)
    P = _params("prob_conditional_alt2", S, E, G, surface, places, approx)
    tail = (f"and {num:,}/{den:,} is closest to {key.plain()}." if approx else
            f"so the {'percent' if surface == 'percent' else 'probability'} is {key.plain()}.")
    rationale = f"There are {den:,} {cdg}, and {num:,} of them are in the {('Yes row' if given == 'col' else S.cols[cj] + ' column')}, {tail}"
    table = S.printed(margins)
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, den), rationale,
                   params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool, mag_ok=("count_as_percent",))
    item = mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale, params=P, table=table)
    if approx:
        _closest(Q(num, den), item)
    return item


# ======================================== prob.two_way.cell_from_total_alt2 (survey, extra coverage)

def cell_from_total_alt2(rng: random.Random, seed: int, *, case_id=None, k=None, split=None, sample=None,
                         share=None, population=None, hc=None, tier="easy"):
    """The sample size is in the stem and one Yes cell is printed as a question mark: how many is it?
    Parent prob.two_way.cell_from_total, served through its corrected sibling cell_from_total_alt1
    (families/traps.py), whose named mistakes this prints. Only a Yes cell is hidden, so the question names it
    with the case's plural trait ("How many of the cows chosen in round 2 show ...?")."""
    name = "prob.two_way.cell_from_total_alt2"
    _salt(rng, 6)
    S, pop = _survey(rng, seed, name, case_id, k, split, sample, share, population)
    T, N = S.T, S.N
    hr = 0
    hc = rng.randrange(S.k) if hc is None else hc
    x = T.cells[hr][hc]
    shown = {3: "three", 5: "five"}[2 * S.k - 1]

    def val(v):
        return COUNT(v) if v is not None and 0 < v and v != x else None

    other_row = T.row_total(1)
    pool = [("sum_others", f"gave the total of the {shown} cells that are printed", val(N - x)),
            ("minus_row", f"subtracted only the total of the No row from {N:,}", val(N - other_row)),
            ("minus_cell", f"subtracted only the cell for No and {S.cols[hc]} from {N:,}",
             val(N - T.cells[1][hc]))]
    if S.k == 2:
        oc = 1 - hc
        pool.append(("minus_col", f"subtracted only the total of the {S.cols[oc]} column from {N:,}", val(N - T.col_total(oc))))
        d = T.cells[1][oc]
        pool.append(("twice", f"subtracted both the No row total and the {S.cols[oc]} column total from {N:,}, "
                              f"taking away the {d:,} twice",
                     val(N - other_row - T.col_total(oc))))
    pool.append(("minus_same_row", f"subtracted only the rest of the Yes row from {N:,}",
                 val(N - (T.row_total(0) - x))))
    near = [(1, hc)] + [(0, j) for j in range(S.k) if j != hc]
    far = [(1, j) for j in range(S.k) if j != hc]
    for i, j in near + far:
        pool.append((f"cell{i}{j}", f"gave the printed count for {('Yes', 'No')[i]} and {S.cols[j]} instead of "
                                    f"the missing one", val(T.cells[i][j])))
    cellsn = 2 * S.k
    pool.append(("half", f"split the {N:,} {S.many} evenly among the {S.k} columns",
                 val(N // S.k) if N % S.k == 0 else None))
    pool.append(("even", f"split the {N:,} {S.many} evenly among the {cellsn} cells of the table",
                 val(N // cellsn) if N % cellsn == 0 else None))

    stem = f"{S.intro(pop)} How many of the {S.g_col(hc)} {S.trait}?"
    P = {"kind": "prob_cell_total_alt2", "case": S.case.id, "cells": [list(r) for r in T.cells],
         "hr": hr, "hc": hc}
    rationale = (f"The other cells account for {N - x:,} of the {N:,} {S.many}, so the missing cell is "
                 f"{N:,} − {N - x:,} = {x:,}.")
    table = S.printed(False)
    table[1][1 + hc] = "?"
    printed = [t for t, _, _ in pool if t.startswith("cell")]
    clash = [("half", "even")] + list(itertools.combinations(printed, 2))
    chosen = _place(name, seed, COUNT(x), pool, conflicts=clash, prob=False)
    return mcq(name, "two-way table", tier, seed, stem, COUNT(x), chosen, rng, rationale, params=P, table=table)


# ============================================ prob.count_from_prob_alt1 (survey, extra coverage)

def count_from_prob_alt1(rng: random.Random, seed: int, *, case_id=None, sample=None, share=None,
                         population=None, fmt=None, tier="easy"):
    """The sample size and the probability that a selected member has the trait are given; how many have it?
    Parent prob.count_from_prob (families/simple.py, its "single" mode), whose named pool this keeps; the key's
    letter is placed by the seed (`traps._place`)."""
    name = "prob.count_from_prob_alt1"
    _salt(rng, 8)
    case = pick(rng, "survey", upto=WAVE, where=lambda c: case_id is None or c.id == case_id)
    N = int(sample) if sample is not None else int(draw(rng, case, "sample"))
    pct = Q(share) if share is not None else draw(rng, case, "share")
    pop = int(population) if population is not None else int(draw(rng, case, "population"))
    if not N < pop:
        raise ItemError("the sample is not smaller than the population")
    p = pct / 100
    key = p * N
    if key.denominator != 1 or not 0 < key < N:
        raise ItemError("this probability does not give a whole number of members")
    key = int(key)
    fmt = _fmt(name, seed, fmt)
    one, many, trait = case.text["member_one"], case.text["member_many"], case.text["trait"]
    ps = _dp(p)
    digits = int(ps.replace("0.", "").lstrip("0") or "0")
    stem = (f"{fill(case, 'setup', {'sample': N, 'population': pop})} If one of the {N:,} {many} is selected at "
            f"random, the probability that the selected {one} is one of those that {trait} is {ps}. How many of "
            f"the {N:,} {many} {trait}?")
    P = {"kind": "prob_count_alt1", "mode": "single", "n": N, "p": [p.numerator, p.denominator], "p2": None,
         "case": case.id}
    rationale = f"{ps} of {N:,} is {key:,}."

    def val(v):
        return COUNT(v) if v is not None and 0 < v < N and v != key else None

    pool = [
        ("prob_as_count", f"read the probability {ps} as a count of {digits:,}", val(digits)),
        ("complement", f"found how many of the {many} are not among those that {trait}", val(N - key)),
        ("total_minus_digits", f"subtracted the digits of {ps} from the total {N:,}", val(N - digits)),
        ("tenth", "took one tenth of the total", val(N // 10) if N % 10 == 0 else None),
        ("half_of_key", "halved the answer", val(key // 2) if key % 2 == 0 else None),
    ]
    if fmt == "spr":
        return spr(name, "counting", tier, seed, stem, key, rationale, params=P,
                   mistakes=[(why, v) for _, why, v in pool if v is not None])
    chosen = _place(name, seed, COUNT(key), pool, prob=False)
    return mcq(name, "counting", tier, seed, stem, COUNT(key), chosen, rng, rationale, params=P)


# ================================================ prob.two_way.grouped_alt1 (survey, extra coverage)

def grouped_alt1(rng: random.Random, seed: int, *, case_id=None, sample=None, share=None, population=None,
                 given=None, pair=None, surface=None, places=None, frame=None, margins=None, fmt=None,
                 approx=None, tier="hard"):
    """P(Yes | chosen in either of two rounds) or P(either of two rounds | Yes), off a three-round table: the
    condition or the event merges two printed columns. Parent prob.two_way.grouped (families/twoway.py), whose
    named mistakes (the conditional's, plus using one part of the merged group) this prints, the key's letter
    placed by the seed."""
    name = "prob.two_way.grouped_alt1"
    _salt(rng, 9)
    S, pop = _survey(rng, seed, name, case_id, 3, "round", sample, share, population)
    T, N = S.T, S.N
    fmt = _fmt(name, seed, fmt)
    margins = rng.random() < 0.75 if margins is None else margins
    pair = tuple(pair) if pair is not None else tuple(sorted(rng.sample(range(3), 2)))
    rounds = f"round {pair[0] + 1} or round {pair[1] + 1}"
    labs = f"{S.cols[pair[0]]} and {S.cols[pair[1]]}"
    given = given or rng.choice(("col", "row"))
    E = Event(rows=(0,)) if given == "col" else Event(cols=pair)
    G = Event(cols=pair) if given == "col" else Event(rows=(0,))
    num, den = T.count(meet(E, G)), T.count(G)
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    surface, places = _surface(rng, fmt, surface, places)
    frame = frame or rng.choice(("fraction", "select"))
    if surface == "percent":
        frame = "fraction"
    if approx is None:
        approx = surface == "decimal" and fmt == "mcq" and frame in HEDGED and rng.random() < 0.45
    if approx and (surface != "decimal" or frame not in HEDGED):
        raise ItemError("only a decimal answer under a frame that can say 'closest to' is offered as the "
                        "closest of four")
    guard_surface(num, den, surface, places, approx)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    n_ev = T.count(E)
    u_many = f"{S.many} chosen in {rounds}"
    cdg, evg = (u_many, S.g_yes()) if given == "col" else (S.g_yes(), u_many)
    pool = [
        ("joint", f"divided by all {N:,} {S.many} instead of by the {den:,} {cdg}", val(num, N)),
        ("reverse", f"divided by the number of {evg} instead of by the number of {cdg} (the conditional the "
                    f"other way round)", val(num, n_ev)),
        ("event_over_grand", f"used the number of {evg} over all {N:,} {S.many}, ignoring the condition",
         val(n_ev, N)),
        ("complement_in", f"found the fraction of the {cdg} in the No row" if given == "col" else
                          f"found the fraction of the {cdg} outside the {labs} columns", val(den - num, den)),
        ("cond_over_grand", f"found the fraction of all {N:,} {S.many} that were chosen in {rounds}"
                            if given == "col" else f"found the fraction of all {N:,} {S.many} that {S.trait}",
         val(den, N)),
        ("count_as_percent", f"reported the count {num:,} itself as the percent",
         val(num, 100) if surface == "percent" else None),
    ]
    for j in pair:
        if given == "col":
            pool.append((f"single{j}", f"used only the {S.cols[j]} part of the group the condition covers",
                         val(T.cells[0][j], T.col_total(j))))
        else:
            pool.append((f"part{j}", f"counted only the {S.cols[j]} column of the two rounds the question "
                                     f"names", val(T.cells[0][j], den)))
    rest = next(j for j in range(3) if j not in pair)
    if given == "col":
        pool.append(("in_rest", f"answered the question for the {S.cols[rest]} group instead",
                     val(T.cells[0][rest], T.col_total(rest))))
    else:
        pool.append(("other_rest", f"counted the {S.cols[rest]} column instead of the {labs} columns",
                     val(T.cells[0][rest], den)))
        pool.append(("in_no", "answered the question for the No group instead",
                     val(T.count(Event(rows=(1,), cols=pair)), T.row_total(1))))

    prob = "which of the following is closest to the probability" if approx else "what is the probability"
    lead = f"To the nearest {_PLACE[places]}, what percent" if surface == "percent" else "What fraction"
    if given == "col":
        ask = (f"{lead} of the {u_many} {S.trait}?" if frame == "fraction" else
               f"If one of the {u_many} is selected at random, {prob} that the selected {S.one} is one of "
               f"those that {S.trait}?")
    else:
        ask = (f"{lead} of the {S.g_yes()} were chosen in {rounds}?" if frame == "fraction" else
               f"If one of the {S.g_yes()} is selected at random, {prob} that the selected {S.one} was "
               f"chosen in {rounds}?")
    stem = f"{S.intro(pop)} {ask}"
    key = render(num, den, surface, places)
    P = _params("prob_grouped_two_way_alt1", S, E, G, surface, places, approx)
    tail = (f"and {num:,}/{den:,} is closest to {key.plain()}." if approx else
            f"so the {'percent' if surface == 'percent' else 'probability'} is {key.plain()}.")
    rationale = (f"There are {den:,} {cdg}, and {num:,} of them are in the "
                 f"{'Yes row' if given == 'col' else labs + ' columns'}, {tail}")
    table = S.printed(margins)
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, den), rationale,
                   params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool, mag_ok=("count_as_percent",))
    item = mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale, params=P, table=table)
    if approx:
        _closest(Q(num, den), item)
    return item
