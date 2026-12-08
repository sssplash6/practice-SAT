"""Scenario-driven siblings, wave 3 of task 3 (spec/meeting-2026-12-07/scenarios/WAVE3.md, row W3a): the parent's
mathematics and named wrong answers, with the situation drawn from the shared scenario library (the data_set
structure, wave s1), one case per seed.

  ovd.sd_compare_alt4      a summary table (sample size, mean, standard deviation) of one measurement on two
                           groups, or two histograms of it: which statement about the spread is true (medium).
                           Parent ovd.sd_compare, served as its corrected sibling ovd.sd_compare_alt2, whose
                           sentence shapes and names this keeps.
  ovd.table_stat_alt2      a table of each member's value: its mean, median or range (medium), or a frequency
                           table of the values and the sum of two of its rows (easy). Parent ovd.table_stat,
                           served as ovd.table_stat_alt1, whose whole named pool this draws from.
  ovd.freq_choose_alt2     four data sets as options: the frequency table that is the listed data, the one with
                           the greatest mean (hard), or the one whose mean is greater than its median (medium).
                           Parent ovd.freq_choose.
  ovd.reason_center_alt1   what the total of the values settles (easy), and which value could be the median
                           when only three bands are counted (medium). Parent ovd.reason_center.
  ovd.mean_totals_alt2     the greatest value from the mean before and after it is removed (hard, MCQ), and the
                           mean of two groups put together (hard, grid-in). Parent ovd.mean_totals, served as
                           ovd.mean_totals_alt1, whose pool this keeps.
  ovd.grouped_median_alt1  a grouped frequency table of the measurement: which value could be the median
                           (medium). Parent ovd.grouped_median.

Every value printed lies inside the case's value range and on its step, and every group size is the case's n (or
inside its range). A case is used only where its measure fits (see the `_*_case` filters). Nothing older calls into
this file and it edits nothing older; the helpers it imports (`centre_candidates`, `_shape_mistakes`, `fair_pick`,
`_table_text`, `_greatest_mean_why`, `expand`) are called as they are.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes, numeral
from ....plot import histograms
from ....scenarios import draw, fill, pick, units
from ..common import clean, count_word, mean, median, num_str, ordinal, q, spread, values_line
from .basic import _shape_mistakes, centre_candidates
from .traps import fair_pick, gives_away

__all__ = ["sd_compare_alt4", "table_stat_alt2", "freq_choose_alt2", "reason_center_alt1",
           "mean_totals_alt2", "grouped_median_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------ which cases fit (copies of scenario.py's helpers,
# so a later edit there never moves these draws)

def _f(x) -> F:
    return F(str(x))


def _span(case) -> F:
    v = case.roles["value"]
    return _f(v.hi) - _f(v.lo)


def _unit_named(case) -> bool:
    """The value's unit is the one the case's `measure` phrase gives (", in pounds,"), or a bare count."""
    u = case.roles["value"].unit
    if u == "count":
        return True
    many = units.unit(u).many
    return f", in {many}," in case.text["measure"] or case.text["measure"].startswith(f"the number of {many} ")


def _whole_case(case) -> bool:
    v = case.roles["value"]
    return all(_f(x).denominator == 1 for x in (v.lo, v.hi, v.step)) and _unit_named(case)


def _unit_phrase(case) -> str:
    u = case.roles["value"].unit
    return "" if u == "count" else f", in {units.unit(u).many},"


def _axis(case) -> str:
    v = case.roles["value"]
    label = v.label[:1].upper() + v.label[1:]
    many = "" if v.unit == "count" else units.unit(v.unit).many
    # review (W3a blind solve): a label that is its own unit prints once ("Calories", not "Calories (calories)")
    return label if v.unit == "count" or v.label.lower() == many else f"{label} ({many})"


def _qty(case, v) -> str:
    return units.qty(v, case.roles["value"].unit)


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _n_range(case) -> tuple[int, int]:
    nv = case.roles["n"]
    return int(_f(nv.lo)), int(_f(nv.hi))


def _draw_until(rng: random.Random, case, role: str, ok, tries: int = 0) -> F:
    """A value of one role from the case's own range (on its step) that `ok` accepts, each such value equally
    likely: a case with a narrow fit keeps its share of the draws instead of losing it to a refused draw."""
    fits = [x for x in case.roles[role].grid() if ok(x)]
    if not fits:
        raise ItemError(f"no {role} in {case.id}'s range fits this draw")
    return fits[rng.randrange(len(fits))]


def _split(rng: random.Random, n: int, parts: int, least: int, most: int) -> list[int]:
    """n members shared among `parts` places, each holding least..most."""
    if not least * parts <= n <= most * parts:
        raise ItemError(f"{n} members cannot fill {parts} places with {least} to {most} each")
    out = [least] * parts
    for _ in range(n - least * parts):
        open_ = [i for i in range(parts) if out[i] < most]
        out[rng.choice(open_)] += 1
    return out


NICE = [F(1, 2), F(1), F(2), F(4), F(5), F(10), F(15), F(20), F(25), F(50), F(100), F(200), F(250), F(500)]


def _widths(case, k: int) -> list[F]:
    """Interval widths on the case's step for k intervals inside its value range, covering half of it or more."""
    v = case.roles["value"]
    step, sp = _f(v.step), _span(case)
    return [w for w in NICE if (w / step).denominator == 1 and k * w <= sp and 2 * k * w >= sp]


def _aligned_start(rng: random.Random, case, w: F, k: int) -> F:
    """The first edge: a value of the case's range on a multiple of the width (or any, if none is), with all k
    intervals inside the range."""
    v = case.roles["value"]
    hi = _f(v.hi)
    grid = case.roles["value"].grid()
    fits = [x for x in grid if x + k * w - _f(v.step) <= hi]
    aligned = [x for x in fits if (x / w).denominator == 1]
    pool = aligned or fits
    if not pool:
        raise ItemError("no first edge fits")
    return pool[rng.randrange(len(pool))]


# =========================================================== ovd.sd_compare_alt4 (medium)
#
# Parent ovd.sd_compare (compare.py), served as ovd.sd_compare_alt2 (traps.py): a summary table of two groups with
# the same size and the same mean and different standard deviations (which statement is true), or two histograms,
# one packed into its middle bins and one piled at both ends (which standard deviation is greater). The corrected
# sibling's four sentences of a length and its names; group A is the case's group of n, group B the same
# measurement on other members of the same kind.

def _sd_case(case) -> bool:
    return _unit_named(case) and _span(case) >= 5 and _n_range(case)[1] >= 14 and bool(_widths(case, 7))


def _bin_sd(mids, counts) -> F:
    total = sum(counts)
    mu = sum(m * c for m, c in zip(mids, counts)) / total
    return sum(c * (m - mu) ** 2 for m, c in zip(mids, counts)) / total


def _packed(rng: random.Random, n: int) -> list[int]:
    """n values in the three middle bins of seven, the middle one the tallest."""
    a, c = rng.randint(n // 5, n // 3), rng.randint(n // 5, n // 3)
    b = n - a - c
    if min(a, c) < 1 or b <= max(a, c):
        raise ItemError("the packed histogram has no peak")
    return [0, 0, a, b, c, 0, 0]


def _ends(rng: random.Random, n: int) -> list[int]:
    """n values piled at both ends of seven bins, few in the middle."""
    w = [rng.randint(5, 7), rng.randint(3, 4), rng.randint(1, 2), rng.randint(0, 1),
         rng.randint(1, 2), rng.randint(3, 4), rng.randint(5, 7)]
    tot = sum(w)
    out = [n * x // tot for x in w]
    order = sorted(range(7), key=lambda i: (-w[i], i))
    for i in range(n - sum(out)):
        out[order[i % 7]] += 1
    if min(out[0], out[6]) < 2:
        raise ItemError("too few values to pile at the ends")
    return out


def sd_compare_alt4(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two groups, one measurement: which statement about their spread is true?"""
    case = pick(rng, "data_set", upto=WAVE, where=lambda c: _sd_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi, sp = _f(v.lo), _f(v.hi), _span(case)
    many, one = case.text["member_many"], case.text["member_one"]
    presentation = rng.choice(["summary", "histograms"])
    if presentation == "summary":
        n = int(draw(rng, case, "n"))
        # a sample mean carries a tenth (11.4 minutes), as a measured mean does
        money = v.unit == "dollar"
        # money prints to the cent (a mean of $5.27), any other mean to a tenth
        mu = (_draw_until(rng, case, "value", lambda x: lo + sp / 4 <= x <= hi - sp / 4)
              + (F(rng.randint(1, 99), 100) if money else F(rng.randint(1, 9), 10)))
        places = (2 if money else 1) if sp < 200 else 0
        shown = (lambda x: num_str(x, 2)) if money else num_str
        sd_a = F(str(round(rng.uniform(float(sp) / 14, float(sp) / 7), places)))
        sd_b = F(str(round(float(sd_a) + rng.uniform(float(sp) / 20, float(sp) / 6), places)))
        if rng.random() < 0.5:
            sd_a, sd_b = sd_b, sd_a          # either group may be the wider one
        if sd_a == sd_b or min(sd_a, sd_b) <= 0:
            raise ItemError("the two standard deviations print the same")
        wide, narrow = ("B", "A") if sd_b > sd_a else ("A", "B")
        u = "" if v.unit == "count" else f" ({units.unit(v.unit).many})"
        table = [["Group", "Sample size", f"Mean{u}", f"Standard deviation{u}"],
                 ["A", num_str(n), shown(mu), shown(sd_a)],
                 ["B", num_str(n), shown(mu), shown(sd_b)]]
        claim = "The data for group {wide} had a larger spread than the data for group {narrow}."
        key = claim.format(wide=wide, narrow=narrow)
        # the corrected sibling's three named wrong sentences, said of this case's members
        distractors = [
            Mis("read the equal means and equal sample sizes as meaning the two data sets are the same",
                "The data for group A were identical to the data for group B."),
            Mis("read the larger standard deviation as naming the single most extreme value",
                f"Group {wide} contained the {one} with the greatest data value of all {num_str(2 * n)} "
                f"{many}."),
            Mis(f"took the larger standard deviation of group {wide} as a sign of a greater median",
                f"The median of the data for group {wide} was greater than the median of the data for group "
                f"{narrow}."),
        ]
        options, reasons, letter = assemble_text(key, distractors, rng)
        # review (W3a blind solve): "30 other class members" when they are not in her class; group B is a
        # second sample of the same kind of member
        stem = (f"{fill(case, 'setup', {'n': n})} Group A consists of these {many}, and group B consists of a "
                f"second sample of {units.qty(n, 'count')} {many}. The table summarizes {case.text['measure']} in "
                f"the two groups. Which statement is true based on the table?")
        P = {"kind": "ovd_sd_compare_alt4", "presentation": "summary", "n": n, "mu": float(mu),
             "sd_a": float(sd_a), "sd_b": float(sd_b), "groups": ["A", "B"], "claim": claim, "case": case.id}
        rationale = (f"Both groups have the same size and the same mean, so the only difference the table "
                     f"reports is the spread: a standard deviation of {shown(max(sd_a, sd_b))} for group "
                     f"{wide} against {shown(min(sd_a, sd_b))} for group {narrow}.")
        return Item("ovd.sd_compare_alt4", "comparing spread", "medium", seed, stem, "mcq", E(0), letter,
                    rationale, options, reasons, list(options), table=table, params=P)

    w = rng.choice(_widths(case, 7))
    start = _aligned_start(rng, case, w, 7)
    edges = [start + i * w for i in range(8)]
    n_a = int(_draw_until(rng, case, "n", lambda x: 14 <= x <= 60))
    n_b = int(_draw_until(rng, case, "n", lambda x: 14 <= x <= 60))
    a_packed = rng.random() < 0.5
    counts_a = _packed(rng, n_a) if a_packed else _ends(rng, n_a)
    counts_b = _ends(rng, n_b) if a_packed else _packed(rng, n_b)
    packed, ends = (counts_a, counts_b) if a_packed else (counts_b, counts_a)
    mids = [(edges[i] + edges[i + 1]) / 2 for i in range(7)]
    if _bin_sd(mids, ends) < 4 * _bin_sd(mids, packed):          # the parent's sd ratio of 2, as variances
        raise ItemError("the two spreads are too close to call from a picture")
    figure = histograms([float(e) for e in edges], [counts_a, counts_b], ["Group A", "Group B"],
                        xlabel=_axis(case))
    if re.search(r'text-anchor="end">[^<]*\.\d', figure):
        # review (task 3, W3a): a frequency axis ticked 0, 2.5, 5, 7.5 counts members in halves
        raise ItemError("the frequency axis would be ticked at fractions of a member")
    narrow, wide = ("group A", "group B") if a_packed else ("group B", "group A")
    rel, wrong = ("less", "greater") if a_packed else ("greater", "less")
    say = ("The standard deviation of the data for group A is {} than the standard deviation of the data for "
           "group B.")
    if max(packed) > max(ends):
        backwards = (f"read the taller bars as the wider spread: the values for {narrow} are packed together, "
                     f"not spread out")
    else:
        backwards = (f"took the bars rising in the middle, for {narrow}, as the wider spread, when the values "
                     f"piled at both ends, for {wide}, sit farther from their mean")
    distractors = [
        Mis(backwards, say.format(wrong)),
        Mis("read the two axes as identical and concluded the spreads must match; standard deviation measures "
            "distance from the mean, not the width of the axis",
            "The standard deviation of the data for group A is equal to the standard deviation of the data for "
            "group B."),
        Mis("assumed a histogram cannot settle which distribution is more spread out",
            "There is not enough information to compare the standard deviations."),
    ]
    options, reasons, letter = assemble_text(say.format(rel), distractors, rng)
    stem = (f"{fill(case, 'setup', {'n': n_a})} Group A consists of these {many}, and group B consists of a "
            f"second sample of {units.qty(n_b, 'count')} {many}. The histograms summarize {case.text['measure']} "
            f"in the two groups. Which statement best compares the standard deviations of the data for the two "
            f"groups?")
    P = {"kind": "ovd_sd_compare_alt4", "presentation": "histograms", "edges": [float(e) for e in edges],
         "counts_a": list(counts_a), "counts_b": list(counts_b), "groups": ["group A", "group B"],
         "claim": ("The standard deviation of the data for group A is {rel} the standard deviation of the data "
                   "for group B."), "case": case.id}
    rationale = (f"The values for {narrow} sit in the middle bins, while {wide} piles its values at both ends, "
                 f"so the values for {wide} are further from their mean on average.")
    return Item("ovd.sd_compare_alt4", "comparing spread", "medium", seed, stem, "mcq", E(0), letter, rationale,
                options, reasons, list(options), figure=figure, params=P)


# =========================================================== ovd.table_stat_alt2 (medium, easy)
#
# Parent ovd.table_stat (basic.py), served as ovd.table_stat_alt1 (fillers.py): a table of values and its mean,
# median or range (medium), or the sum of two rows of a frequency table (easy). The parent's question mix, its
# whole named pool (centre_candidates, cut by _shape_mistakes) and, for the two rows, the corrected sibling's
# five names. The wrong answers are chosen by fair_pick (traps.py). Money is left out: a mean of prices would
# print as a decimal of a dollar without its cents.

def _table_case(case) -> bool:
    return (_unit_named(case) and case.roles["value"].unit != "dollar" and _n_range(case)[0] <= 11
            and _span(case) >= 4 * _f(case.roles["value"].step))


TILT_TABLE = {"mean": (1.5, 1, 1, 1), "median": (1.6, 1, 1, 1.1), "range": (1.6, 1, 1, 1.3),
              "pair_sum": (1, 1, 1, 1.6)}


def _pair_rows(rng: random.Random, seed: int, case) -> Item:
    v = case.roles["value"]
    step, hi = _f(v.step), _f(v.hi)
    k = rng.randint(4, 6)
    # review (W3a blind solve): 27 exam scores all between 90 and 93 is no class; the rows span a fifth of the
    # case's range or more
    ds = [m * step for m in (1, 2, 4, 5, 10, 20, 25, 50, 100)
          if _span(case) / 5 <= (k - 1) * m * step <= _span(case)]
    if not ds:
        raise ItemError("the table's values do not fit inside this measurement's range")
    d = rng.choice(ds)
    start = _draw_until(rng, case, "value", lambda x: x + (k - 1) * d <= hi)
    vals = [start + i * d for i in range(k)]
    n = int(_draw_until(rng, case, "n", lambda x: 2 * k <= x <= min(60, 12 * k)))
    counts = _split(rng, n, k, 1, 12)
    i, j = sorted(rng.sample(range(k), 2))
    key = counts[i] + counts[j]
    big, small = (i, j) if counts[i] >= counts[j] else (j, i)
    one = case.text["member_one"]
    pool = [
        Mis(f"read only the row for {_qty(case, vals[big])}", E(counts[big])),
        Mis("subtracted the two frequencies instead of adding them", E(abs(counts[i] - counts[j]))),
        Mis(f"counted every {one} with some other value", E(n - key)),
        Mis(f"read only the row for {_qty(case, vals[small])}", E(counts[small])),
        Mis("added every row of the table, not just the two asked about", E(n)),
    ]
    choices, latex, reasons, letter = fair_pick(rng, F(key), pool, num_str, tilt=TILT_TABLE["pair_sum"])
    many = case.text["member_many"]
    table = ([[_axis(case), f"Number of {many}"]] + [[num_str(x), str(c)] for x, c in zip(vals, counts)]
             + [["Total", str(n)]])
    stem = (f"{fill(case, 'setup', {'n': n})} The frequency table summarizes {case.text['measure']}. For how many "
            f"of the {many} was the value recorded either {_qty(case, vals[i])} or {_qty(case, vals[j])}?")
    P = {"kind": "ovd_table_stat_alt2", "values": [float(c) for c in counts], "stat": "pair_sum",
         "pair": [i, j], "rounding": None, "reference": None, "places": None, "prefix": "", "suffix": "",
         "case": case.id}
    rationale = f"The two rows hold {counts[i]} and {counts[j]} {many}, and {counts[i]} + {counts[j]} = {key}."
    return Item("ovd.table_stat_alt2", "reading a frequency table", "easy", seed, stem, "mcq", E(key), letter,
                rationale, choices, reasons, latex, table=table, params=P)


def _prints(v) -> bool:
    try:
        clean(q(v), places=2)
    except ItemError:
        return False
    return True


def table_stat_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """A statistic read out of a printed table, in a scenario-library situation."""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _table_case(c) and (case_id is None or c.id == case_id))
    stat = rng.choice(["mean", "median", "median", "range", "pair_sum"])
    if stat == "pair_sum":
        return _pair_rows(rng, seed, case)
    n = int(_draw_until(rng, case, "n", lambda x: 5 <= x <= 11 and (stat != "median" or x % 2 == 1)))
    vals = [draw(rng, case, "value") for _ in range(n)]
    raw = {"mean": mean, "median": median, "range": spread}[stat](vals)
    key = clean(raw, places=2)
    if key <= 0 or len(set(vals)) < 3:
        raise ItemError("a table this flat asks nothing")
    # only wrong values this test would print (a whole number or a short decimal, never 824/11), as the
    # corrected sibling's `_prints` keeps them
    mistakes = [m for m in _shape_mistakes(centre_candidates(vals, stat), key, stat) if _prints(m.value)]
    choices, latex, reasons, letter = fair_pick(rng, key, mistakes, num_str, tilt=TILT_TABLE[stat])
    one, many = case.text["member_one"], case.text["member_many"]
    labels = [str(i + 1) for i in range(n)]
    layout = rng.choice(["rows", "columns"]) if n <= 7 else "rows"
    if layout == "rows":
        table = [[_cap(one), _axis(case)]] + [[labels[i], num_str(x)] for i, x in enumerate(vals)]
    else:
        table = [[_cap(one)] + labels, [_axis(case)] + [num_str(x) for x in vals]]
    # the group size in words (at most eleven): the table lists values, not counts, so it must not read as a
    # total the table's cells add up to
    stem = (f"{fill(case, 'setup', {}, n=count_word(n))} The table shows {case.text['measure']}. What is the "
            f"{stat}{_unit_phrase(case)} of the {count_word(n)} values in the table?")
    P = {"kind": "ovd_table_stat_alt2", "values": [float(x) for x in vals], "stat": stat, "rounding": None,
         "reference": None, "places": None, "prefix": "", "suffix": "", "case": case.id}
    s = sorted(vals)
    if stat == "mean":
        rationale = (f"The {n} values total {num_str(sum(vals, F(0)))}, and {num_str(sum(vals, F(0)))} divided "
                     f"by {n} is {num_str(key)}.")
    elif stat == "median":
        rationale = f"In order the values are {values_line(s)}, so the middle of the {n} values is {num_str(key)}."
    else:
        rationale = (f"The greatest value is {num_str(s[-1])} and the least is {num_str(s[0])}, so the range is "
                     f"{num_str(key)}.")
    return Item("ovd.table_stat_alt2", f"{stat} from a table", "medium", seed, stem, "mcq", E(key), letter,
                rationale, choices, reasons, latex, table=table, params=P)


# =========================================================== ovd.freq_choose_alt2 (hard, medium)
#
# Parent ovd.freq_choose (freq.py): four data sets as options. The frequency table that is the listed data (hard),
# the table with the greatest mean (hard; the parent's rising, flat and two cupped tables), or the list whose mean
# is greater than its median (medium). The parent's option texts and named wrong answers. The listed data are the
# case's group of n; the four tables and lists are four groups of the case's members, each inside its n range.

def _choose_case(case) -> bool:
    lo, hi = _n_range(case)
    return (_whole_case(case) and case.roles["value"].unit != "dollar" and lo <= 11 and hi >= 12
            and _span(case) >= 10 * _f(case.roles["value"].step) and _f(case.roles["value"].hi) < 1000
            # the four-records frame prints the measure without the setup, so it must not lean on a thing only
            # the setup introduces ("the time, in seconds, the tablet took")
            and ", the " not in case.text["measure"])


def _table_text(values, freqs) -> str:
    return ", ".join(f"{num_str(q(v))} (frequency {int(f)})" for v, f in zip(values, freqs))


def _four_records(case) -> str:
    # review (W3a blind solve): four separate groups of members, whose sizes may differ (as the parent's four
    # data sets), not four records of one group
    return f"{_cap(case.actor)} recorded {case.text['measure']} in four different groups of {case.text['member_many']}."


def _skewed_lists(rng: random.Random, case, k: int):
    """Four lists of k values from the case's range: a long right tail (the key), a long left tail, every value
    the same, and evenly spaced values."""
    v = case.roles["value"]
    lo, hi, step = _f(v.lo), _f(v.hi), _f(v.step)
    s = step * rng.choice([1, 1, 2, 5])
    far = rng.randint(4, 8)
    if (2 + far) * s > hi - lo:
        raise ItemError("no room for a long tail in this range")
    # right tail: most values at the bottom, one far above
    x0 = _draw_until(rng, case, "value", lambda x: x + (2 + far) * s <= hi)
    a = k // 2 + 1
    right = sorted([x0] * a + [x0 + s] * (k - a - 2) + [x0 + 2 * s] + [x0 + (2 + far) * s])
    # left tail: most values at the top, one far below (drawn on its own)
    far2 = rng.randint(4, 8)
    y0 = _draw_until(rng, case, "value", lambda x: x - (2 + far2) * s >= lo and x <= hi)
    left = sorted([y0] * a + [y0 - s] * (k - a - 2) + [y0 - 2 * s] + [y0 - (2 + far2) * s])
    flat = [_draw_until(rng, case, "value", lambda x: True)] * k
    e = s * rng.choice([1, 2])
    z0 = _draw_until(rng, case, "value", lambda x: x + (k - 1) * e <= hi)
    even = [z0 + i * e for i in range(k)]
    return right, left, flat, even


def _distinct_counts(k: int, n: int) -> list[list[int]]:
    """Every list of k different counts from 2 to 6 (in any order) that adds up to n."""
    import itertools
    out = [list(p) for c in itertools.combinations(range(2, 7), k) if sum(c) == n
           for p in itertools.permutations(c)]
    if not out:
        raise ItemError(f"no {k} different counts add up to {n}")
    return out


def freq_choose_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Four data sets as options, one property that picks out exactly one, in a scenario-library situation."""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _choose_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi, step = _f(v.lo), _f(v.hi), _f(v.step)
    nlo, nhi = _n_range(case)
    ask = rng.choice(["match_list", "greatest_mean", "mean_over_median"])
    many = case.text["member_many"]

    if ask == "mean_over_median":
        k = rng.choice([x for x in (7, 9, 11) if nlo <= x <= nhi] or [0])
        if not k:
            raise ItemError("no list length fits this group size")
        right, left, flat, even = _skewed_lists(rng, case, k)
        shaped = [right, left, flat, even]
        ok = [i for i, lst in enumerate(shaped) if mean(lst) > median(lst)]
        if ok != [0] or len({tuple(x) for x in shaped}) != 4:
            raise ItemError("not exactly one list has its mean above its median")
        # the parent's names for the three lists that are not the key
        distractors = [
            Mis("read the tail the wrong way round: the low values here pull the mean below the median, "
                "not above it", values_line(left)),
            Mis("missed that when every value is the same, the mean and the median are the same number, so "
                "neither is greater", values_line(flat)),
            Mis("missed that values spaced evenly about their middle make the mean and the median equal",
                values_line(even)),
        ]
        key = values_line(right)
        stem = (f"{fill(case, 'setup', {'n': k})} Each of the following is a possible list of these {k} values. "
                f"For which list is the mean greater than the median?")
        options, reasons, letter = assemble_text(key, distractors, rng)
        # the gate reads a list of whole numbers as one long number, and wants those in ascending order
        order = sorted(range(4), key=lambda i: numeral(options[i]) or 0)
        options, reasons = [options[i] for i in order], [reasons[i] for i in order]
        letter = "ABCD"[[reasons[i] for i in range(4)].index("")]
        P = {"kind": "ovd_freq_choose_alt2", "ask": ask, "lists": [[float(x) for x in lst] for lst in shaped],
             "case": case.id}
        rationale = (f"Its mean is {num_str(mean(right))} and its median is {num_str(median(right))}: the one "
                     f"value far above the rest pulls the mean up. The other three have a mean at or below "
                     f"their median.")
        return Item("ovd.freq_choose_alt2", "shape of a distribution", "medium", seed, stem, "mcq", E(0), letter,
                    rationale, options, reasons, list(options), params=P)

    if ask == "match_list":
        k = rng.randint(3, 4)
        # distinct frequencies, so the columns read the other way round are still a table of k values
        n = int(_draw_until(rng, case, "n", lambda x: k * (k + 3) // 2 <= x <= min(k * (13 - k) // 2, 20)))
        fs = rng.choice([c for c in _distinct_counts(k, n)])
        d = step * rng.choice([1, 1, 2, 5])
        start = _draw_until(rng, case, "value", lambda x: x + 12 * d <= hi)
        offs = sorted(rng.sample(range(13), k))
        vals = [start + o * d for o in offs]
        data = [x for x, c in zip(vals, fs) for _ in range(c)]
        if len(set(fs)) == 1 or any(x == f for x, f in zip(vals, fs)):
            raise ItemError("a value equal to its own frequency reads the same both ways round")
        key = _table_text(vals, fs)
        # the parent's four named wrong answers
        distractors = [
            Mis("swapped the two columns, reading each count as a data value", _table_text(fs, vals)),
            Mis("multiplied each value by how many times it appears instead of counting the appearances",
                _table_text(vals, [x * f for x, f in zip(vals, fs)])),
            Mis("multiplied each value by its count and then swapped the columns",
                _table_text([x * f for x, f in zip(vals, fs)], vals)),
            Mis("counted how many values are at least as large as each one, not how many equal it",
                _table_text(vals, [sum(fs[i:]) for i in range(k)])),
        ]
        stem = (f"{fill(case, 'setup', {'n': n})} The list shows {case.text['measure']}.\n{values_line(data)}\n"
                f"Which of the following correctly lists each value in the data and its frequency?")
        options, reasons, letter = assemble_text(key, distractors, rng)
        rationale = ", ".join(f"{num_str(x)} appears {c} times" for x, c in zip(vals, fs)) + "."
        P = {"kind": "ovd_freq_choose_alt2", "ask": ask, "data": [float(x) for x in data],
             "values": [float(x) for x in vals], "freqs": list(fs), "case": case.id}
        return Item("ovd.freq_choose_alt2", "reading a frequency table", "hard", seed, stem, "mcq", E(0), letter,
                    rationale, options, reasons, list(options), params=P)

    from .freq import _greatest_mean_why, expand
    k = rng.choice([4, 4, 5])
    d = step * rng.choice([1, 2, 5, 10])
    start = _draw_until(rng, case, "value", lambda x: x + (k - 1) * d <= hi)
    vals = [start + i * d for i in range(k)]
    f = rng.randint(2, 6)
    g, h = rng.randint(f + 1, f + 4), rng.randint(f + 1, f + 4)
    rising = [f + i for i in range(k)]
    flat = [g] * k
    cup_a = [h + 1] + [h] * (k - 2) + [h + 1]
    cup_b = [h + 2] + [h - 1] * (k - 2) + [h + 2]
    tables = {"rising": rising, "flat": flat, "cup_a": cup_a, "cup_b": cup_b}
    if len({tuple(t) for t in tables.values()}) != 4:
        raise ItemError("two of the four tables are the same")
    if not all(nlo <= sum(t) <= nhi for t in tables.values()):
        raise ItemError("a group size outside this case's range")
    means = [mean(expand(vals, t)) for t in tables.values()]
    if means[0] <= max(means[1:]):
        raise ItemError("the rising table does not have the greatest mean")
    why = _greatest_mean_why(vals, tables)
    key = _table_text(vals, rising)
    distractors = [Mis(why["flat"], _table_text(vals, flat)), Mis(why["cup_a"], _table_text(vals, cup_a)),
                   Mis(why["cup_b"], _table_text(vals, cup_b))]
    stem = (f"{_four_records(case)} Each of the following lists the values for one group and their "
            f"frequencies. Which group's data have the greatest mean?")
    options, reasons, letter = assemble_text(key, distractors, rng)
    rationale = (f"Only one list gives the larger values the larger frequencies; its mean is "
                 f"{num_str(means[0])}, against {', '.join(num_str(m) for m in means[1:])} for the others.")
    P = {"kind": "ovd_freq_choose_alt2", "ask": ask, "values": [float(x) for x in vals], "rising": rising,
         "flat": flat, "cup_a": cup_a, "cup_b": cup_b, "case": case.id}
    return Item("ovd.freq_choose_alt2", "reading a frequency table", "hard", seed, stem, "mcq", E(0), letter,
                rationale, options, reasons, list(options), params=P)


# =========================================================== ovd.reason_center_alt1 (easy, medium)
#
# Parent ovd.reason_center (means.py): what a total settles (easy: only the average), and which value could be
# the median when only the counts below, between and above two bounds are given (medium). The parent's names,
# said of the case's members. The three bands hold the case's group of n; every option is a value of the case's
# range on its step. Which band holds the median is drawn first, so the key's letter is spread (a key in the
# lowest band is always the least option, one in the highest band the greatest).

def _reason_case(case) -> bool:
    return _whole_case(case) and _span(case) >= 12 * _f(case.roles["value"].step) and _n_range(case)[1] >= 9


BAND_WEIGHTS = (0.27, 0.46, 0.27)


def reason_center_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """What a total, or three counted bands, do and do not settle, in a scenario-library situation."""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _reason_case(c) and (case_id is None or c.id == case_id))
    mode = rng.choice(["calculable", "median_interval"])
    one, many = case.text["member_one"], case.text["member_many"]
    v = case.roles["value"]
    lo, hi, step = _f(v.lo), _f(v.hi), _f(v.step)

    if mode == "calculable":
        n = int(draw(rng, case, "n"))
        total = sum((draw(rng, case, "value") for _ in range(n)), F(0))

        def opt(word):
            return f"The {word} of the values for the {n} {many}"
        key = opt("average")
        distractors = [
            Mis(f"assumed the total settles the median, but the median needs each {one}'s own value",
                opt("median")),
            Mis(f"assumed the total settles the greatest value, but it cannot say how large any one {one}'s "
                f"value is", opt("greatest")),
            Mis(f"assumed the total settles the least value, but it cannot say how small any one {one}'s value "
                f"is", opt("least")),
        ]
        # a sum of temperatures or of speeds is no temperature or speed: it prints bare
        bare = v.unit != "count" and units.unit(v.unit).dim in ("temperature", "speed")
        stem = (f"{fill(case, 'setup', {'n': n})} The {n} values recorded add up to "
                f"{num_str(total) if bare else _qty(case, total)}. Which of the following can be calculated from "
                f"this information?")
        options, reasons, letter = assemble_text(key, distractors, rng)
        P = {"kind": "ovd_reason_center_alt1", "mode": "calculable", "n": n, "total": float(total),
             "claim": f"The {{word}} of the values for the {n} {many}", "case": case.id}
        rationale = (f"Dividing the total by {n} gives the average; nothing else here can be recovered without "
                     f"each {one}'s own value.")
        return Item("ovd.reason_center_alt1", "what a total settles", "easy", seed, stem, "mcq", E(0), letter,
                    rationale, options, reasons, list(options), params=P)

    band = rng.choices([0, 1, 2], BAND_WEIGHTS)[0]
    N = int(_draw_until(rng, case, "n", lambda x: x % 2 == 1 and 9 <= x <= 45))
    pos = (N + 1) // 2
    for _ in range(40):
        counts = _split(rng, N, 3, 2, N)
        got = 0 if pos <= counts[0] else (1 if pos <= counts[0] + counts[1] else 2)
        if got == band:
            break
    else:
        raise ItemError("no split of the group puts the median in this band")
    # bounds on the grid with at least three steps below, between and above them
    b1 = _draw_until(rng, case, "value", lambda x: x >= lo + 3 * step and x <= hi - 9 * step)
    b2 = _draw_until(rng, case, "value", lambda x: x >= b1 + 4 * step and x <= hi - 3 * step)
    grid = v.grid()
    inner = {0: [x for x in grid if x < b1 - step],
             1: [x for x in grid if b1 + step <= x <= b2 - step],
             2: [x for x in grid if x > b2 + step]}
    key = rng.choice(inner[band])
    c0, c1, c2 = counts
    nth = f"the {ordinal(pos)} of the {N} values"
    below = f"the {c0} {many} below {_qty(case, b1)}"
    middle = f"the {c1} {many} from {_qty(case, b1)} to {_qty(case, b2)}"
    above = f"the {c2} {many} above {_qty(case, b2)}"
    where = [below, middle, above][band]
    pool = {
        "from_low": Mis(f"picked a value from {below}, but {nth} is past them", rng.choice(inner[0])),
        "from_mid": Mis(f"picked a value from {middle}, but {nth} is among {where}", rng.choice(inner[1])),
        "from_high": Mis(f"picked a value from {above}, but {nth} is not among them", rng.choice(inner[2])),
        "b1": Mis(f"read “less than {_qty(case, b1)}” as including {_qty(case, b1)} itself", b1),
        "b2": Mis(f"read “more than {_qty(case, b2)}” as including {_qty(case, b2)} itself", b2),
        "past_b1": Mis(f"stepped just below the least value {middle} can hold", b1 - step),
        "past_b2": Mis(f"stepped just past the greatest value {middle} can hold", b2 + step),
    }
    if band == 0:
        names = ["b1", "from_mid", "from_high"]
    elif band == 2:
        names = ["from_low", "from_mid", "b2"]
    else:
        lows, highs = ["from_low", "past_b1"], ["from_high", "past_b2"]
        names = rng.choice([[rng.choice(lows)] + highs, lows + [rng.choice(highs)]])
    wrong = [pool[k] for k in names]
    vals = [key] + [m.value for m in wrong]
    if len(set(vals)) != 4:
        raise ItemError("two options are the same value")
    if gives_away(key, sorted(vals)):
        raise ItemError("the options point at the key")
    opts = sorted([(key, "")] + [(m.value, m.reason) for m in wrong], key=lambda t: t[0])
    choices = [num_str(x) for x, _ in opts]
    letter = "ABCD"[[x for x, _ in opts].index(key)]
    sents = (f"Of the {N} values recorded, {c0} were less than {_qty(case, b1)}, {c1} were at least "
             f"{_qty(case, b1)} but no more than {_qty(case, b2)}, and {c2} were more than {_qty(case, b2)}.")
    stem = (f"{fill(case, 'setup', {'n': N})} {sents} Which of the following could be the "
            f"median{_unit_phrase(case)} of the {N} values?")
    P = {"kind": "ovd_reason_center_alt1", "mode": "median_interval", "counts": list(counts),
         "bounds": [float(b1), float(b2)], "options": [float(key)] + [float(m.value) for m in wrong],
         "case": case.id}
    rationale = f"With {N} values the median is the {ordinal(pos)} one in order, which is among {where}."
    return Item("ovd.reason_center_alt1", "where a median must lie", "medium", seed, stem, "mcq", E(key), letter,
                rationale, choices, [r for _, r in opts], list(choices), params=P)


# =========================================================== ovd.mean_totals_alt2 (hard)
#
# Parent ovd.mean_totals (means.py), served as ovd.mean_totals_alt1 (traps.py): the greatest value found from the
# mean before and after it is removed (MCQ, with the corrected sibling's nine named wrong answers and fair_pick),
# or the mean of two groups put together (grid-in, the parent's own names). The removed value is a value of the
# case's range above both means; the two group means are values of the case's range.

def _totals_case(case) -> bool:
    return _unit_named(case) and _n_range(case)[1] >= 8 and _span(case) >= 8 * _f(case.roles["value"].step)


TILT_TOTALS = (1, 1, 1, 1)


def _money_str(v) -> str:
    """A dollar amount as an option prints it: whole dollars bare, anything else to the cent."""
    return num_str(v) if q(v).denominator == 1 else num_str(v, 2)


def mean_totals_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """total = mean x count, run backwards (a value removed) or forwards (two groups put together)."""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _totals_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi, sp = _f(v.lo), _f(v.hi), _span(case)
    many = case.text["member_many"]
    mode = rng.choice(["removed", "combined"])
    if mode == "removed":
        n = int(_draw_until(rng, case, "n", lambda x: x >= 6))
        x = _draw_until(rng, case, "value", lambda y: y >= lo + sp * F(3, 5))
        m2 = _draw_until(rng, case, "value",
                         lambda y: lo + sp / 4 <= y <= hi - sp / 4 and y < x
                         and ((x - y) / n * 100).denominator == 1)
        m1 = m2 + (x - m2) / n
        key = clean(x)
        pool = [
            Mis("reported how far the mean fell, not the value that was taken away", E(m1 - m2)),
            Mis("multiplied the fall in the mean by one less than the original count", E((n - 1) * (m1 - m2))),
            Mis(f"subtracted {n} times the new mean instead of {n - 1} times", E(n * m1 - n * m2)),
            Mis("swapped the two counts, using one fewer for the original group", E((n - 1) * m1 - n * m2)),
            Mis("reported the original mean", E(m1)),
            Mis("reported the new mean", E(m2)),
            Mis("added the two means", E(m1 + m2)),
            Mis(f"found the total of all {n} values and stopped", E(n * m1)),
            Mis(f"found the total of the {n - 1} values that remain instead of the one taken away",
                E((n - 1) * m2)),
        ]
        # a wrong value a hundredth of the key or less (the fall in a mean of hundreds) is no believable answer
        pool = [m for m in pool if q(m.value) * 100 > key]
        # money options print to the cent when they are not whole dollars (1,412.50, never 1,412.5)
        show = _money_str if v.unit == "dollar" else num_str
        choices, latex, reasons, letter = fair_pick(rng, key, pool, show, tilt=TILT_TOTALS)
        stem = (f"{fill(case, 'setup', {'n': n})} The mean of these {n} values is {_qty(case, m1)}. When the "
                f"greatest of the values is removed, the mean of the remaining {n - 1} values is "
                f"{_qty(case, m2)}. What is the greatest of the {n} values{_unit_phrase(case).rstrip(',')}?")
        P = {"kind": "ovd_mean_totals_alt2", "mode": "removed", "n": n, "m1": float(m1), "m2": float(m2),
             "case": case.id}
        rationale = (f"The {n} values total {num_str(n * m1)} and the {n - 1} that remain total "
                     f"{num_str((n - 1) * m2)}, a difference of {num_str(key)}.")
        return Item("ovd.mean_totals_alt2", "mean and total", "hard", seed, stem, "mcq", E(key), letter,
                    rationale, choices, reasons, latex, params=P)

    n = int(_draw_until(rng, case, "n", lambda y: y >= 8))
    n1 = rng.randint(3, n - 3)
    n2 = n - n1
    # review (W3a blind solve): a group's mean sits in the middle half of the single values' range (no mean
    # typing speed of 83 words per minute on a 35 to 95 scale)
    m1 = _draw_until(rng, case, "value", lambda y: lo + sp / 4 <= y <= hi - sp / 4)
    m2 = _draw_until(rng, case, "value",
                     lambda y: lo + sp / 4 <= y <= hi - sp / 4 and y != m1
                     and ((n1 * m1 + n2 * y) / n * 100).denominator == 1)
    key = E(clean((n1 * m1 + n2 * m2) / n, places=2))
    if not key.is_rational:
        raise ItemError("a grid-in answer must be enterable as digits")
    entry = key.gridin()
    if len(entry) > (6 if entry.startswith("-") else 5):
        # review (W3a blind solve): 1481.25 is 7 characters; a grid-in holds 5 (6 with a minus sign)
        raise ItemError(f"the grid-in entry {entry} does not fit")
    mistakes = [
        Mis("averaged the two means without weighting them by the number of values in each group",
            E((m1 + m2) / 2)),
        Mis("weighted each mean by the other group's count", E((n2 * m1 + n1 * m2) / n)),
        Mis("added the two means", E(m1 + m2)),
        Mis(f"reported the mean of the {n1} {many} alone", E(m1)),
        Mis(f"reported the mean of the other {n2} {many} alone", E(m2)),
    ]
    stem = (f"{fill(case, 'setup', {'n': n})} For {n1} of the {many}, the mean of the values is {_qty(case, m1)}. "
            f"For the other {n2} {many}, the mean of the values is {_qty(case, m2)}. What is the "
            f"mean{_unit_phrase(case)} of all {n} values?")
    P = {"kind": "ovd_mean_totals_alt2", "mode": "combined", "n1": n1, "n2": n2, "m1": float(m1),
         "m2": float(m2), "case": case.id}
    total = n1 * m1 + n2 * m2
    rationale = (f"The two groups total {num_str(n1 * m1)} and {num_str(n2 * m2)}, so all {n} values total "
                 f"{num_str(total)}, and the mean is {num_str(total)} ÷ {n} = {num_str(q(key.coef))}.")
    return Item("ovd.mean_totals_alt2", "combining two data sets", "hard", seed, stem, "spr", key, key.gridin(),
                rationale, params=P, spr_mistakes=gridin_mistakes(key, mistakes))


# =========================================================== ovd.grouped_median_alt1 (medium)
#
# Parent ovd.grouped_median (kinds.py): a grouped frequency table hides every value, but the row that holds the
# median does not. The parent's four to six intervals, its counts of 1 to 8 a row, an odd total, one option per
# row and its named wrong answers. The intervals lie inside the case's value range, each option is a value on the
# case's step, and the total is the case's n. How many options sit below the key is drawn first among the
# placements the table allows, so the key's letter is spread.

def _grouped_case(case) -> bool:
    return _whole_case(case) and any(_widths(case, k) for k in (4, 5, 6)) and _n_range(case)[0] <= 41


TILT_GROUPED = (12, 1, 1, 12)


def grouped_median_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Which value could be the median of a grouped frequency table, in a scenario-library situation?"""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _grouped_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    step = _f(v.step)
    k = rng.choice([x for x in (4, 5, 6) if _widths(case, x)])
    w = rng.choice(_widths(case, k))
    if w < 2 * step:
        raise ItemError("an interval one value wide is not a grouped table")
    start = _aligned_start(rng, case, w, k)
    N = int(_draw_until(rng, case, "n", lambda x: x % 2 == 1 and k <= x <= 8 * k))
    counts = _split(rng, N, k, 1, 8)
    pos = (N + 1) // 2
    run, m = 0, 0
    for i, c in enumerate(counts):
        run += c
        if run >= pos:
            m = i
            break
    lows = [start + i * w for i in range(k)]
    labels = [f"{num_str(a)} to {num_str(a + w - 1)}" for a in lows]
    can = [p for p in range(4) if p <= m and 3 - p <= k - 1 - m]
    place = rng.choices(can, [TILT_GROUPED[p] for p in can])[0]
    rows = sorted(rng.sample(range(m), place) + rng.sample(range(m + 1, k), 3 - place))

    def value_in(i):
        return lows[i] + step * rng.randrange(int(w / step))
    key = value_in(m)
    opts = {i: value_in(i) for i in rows}
    many = case.text["member_many"]
    mistakes = []
    for i in rows:
        if k % 2 and i == k // 2:
            why = (f"took the middle row of the table, {labels[i]}, as the median's row instead of counting to "
                   f"the {ordinal(pos)} of the {N} values")
        elif counts[i] == max(counts) and counts.count(max(counts)) == 1:
            why = f"picked a value from the row with the most {many}"
        elif i < m:
            why = f"stopped counting too soon: the {ordinal(pos)} of the {N} values is past the {labels[i]} row"
        else:
            why = f"counted past the {ordinal(pos)} of the {N} values, into the {labels[i]} row"
        mistakes.append(Mis(why, E(opts[i])))
    vals = sorted([key] + list(opts.values()))
    if gives_away(key, vals):
        raise ItemError("the options point at the key")
    pairs = sorted([(key, "")] + [(q(mm.value), mm.reason) for mm in mistakes], key=lambda t: t[0])
    choices = [num_str(x) for x, _ in pairs]
    letter = "ABCD"[[x for x, _ in pairs].index(key)]
    table = [[_axis(case), f"Number of {many}"]] + [[labels[i], str(counts[i])] for i in range(k)]
    stem = (f"{fill(case, 'setup', {'n': N})} The table summarizes {case.text['measure']}.\nWhich of the "
            f"following could be the median{_unit_phrase(case)} of these {N} values?")
    P = {"kind": "ovd_grouped_median_alt1", "start": float(start), "width": float(w), "counts": list(counts),
         "options": [float(x) for x, _ in pairs], "case": case.id}
    rationale = (f"With {N} values the median is the {ordinal(pos)} in order. Counting down the table, the "
                 f"{ordinal(pos)} value falls in the {labels[m]} row, and {num_str(key)} is the only option in "
                 f"that row.")
    return Item("ovd.grouped_median_alt1", "where a median must lie", "medium", seed, stem, "mcq", E(key), letter,
                rationale, choices, [r for _, r in pairs], list(choices), table=table, params=P)
