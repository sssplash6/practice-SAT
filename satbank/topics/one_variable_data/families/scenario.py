"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md): the parent's mathematics and named
wrong answers, with the situation drawn from the shared scenario library (satbank/scenarios), one case per seed.

  ovd.hist_mean_gap_alt3   two histograms of the same measurement on two groups of the same size, every value a
                           whole number, the second group drawn one or two intervals higher: the smallest or
                           largest possible difference between the two means (hard, MCQ). Parent:
                           ovd.hist_mean_gap (kinds.py), with the pool of its siblings _alt1 and _alt2
                           (depth.py): the parent's four named wrong answers plus the right-endpoint slip.
  ovd.new_data_set_alt2    a dot plot of one group's measurements; data set B adds or subtracts the same amount
                           for every value (medium: the medians and the ranges), or one more member's value, above,
                           below or among them, joins the data (hard: which of the median and the mean grow).
                           Parent: ovd.new_data_set (compare.py), with its named wrong answers for the shift; the
                           added value's names are worked out from the draw, since it may fall on either side.

  More families by traffic (each section below says its parent and what it keeps):
  ovd.dot_pair_alt1        two dot plots: compare the standard deviations (medium) or say which of "equal
                           medians" and "equal standard deviations" is true (hard). Parent ovd.dot_pair.
  ovd.freq_stat_alt2       a frequency table: its mean, median, range, or mean less median (medium). Parent
                           ovd.freq_stat.
  ovd.line_read_alt4       a line graph of how many members have each value: the most or least common value
                           (easy). Parent ovd.line_read, served as its corrected sibling ovd.line_read_alt3,
                           whose names this keeps.
  ovd.box_compare_alt1     two box plots: only the medians can be compared (hard). Parent ovd.box_compare.
  ovd.box_read_alt2        a median or quartile read off one box plot (medium). Parent ovd.box_read, served as
                           its corrected sibling ovd.box_read_alt1, whose names and option rules this keeps.

All read the data_set structure, wave s1 (satbank/scenarios/structures/data_set.py). A case is used only where
its measure fits the parent's mathematics (see `_whole_case`): whole-number values on a whole-number step, and a
unit the case's own `measure` phrase names, so a printed quantity says what the measure says. Every value a
histogram or dot plot can hold lies inside the case's value range, and the group size is the case's n.
Nothing older calls into this file and it edits nothing older; `spread_pick` (depth.py) and `one_two`
(compare.py) are called as they are.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import dotplot, histograms
from ....scenarios import draw, fill, pick, units
from ..common import clean, count_word, mean, median, num_str, q, spread
from .compare import one_two, one_two_options
from .depth import spread_pick

__all__ = ["hist_mean_gap_alt3", "new_data_set_alt2", "dot_pair_alt1", "freq_stat_alt2", "line_read_alt4",
           "box_compare_alt1", "box_read_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------ which cases fit

def _unit_named(case) -> bool:
    """The value's unit is the one the case's `measure` phrase gives (", in pounds,"), or a bare count. A case
    whose measure says "miles per gallon" over a unit of "mile" would print "20 miles" for a fuel economy."""
    u = case.roles["value"].unit
    if u == "count":
        return True
    many = units.unit(u).many
    return f", in {many}," in case.text["measure"] or case.text["measure"].startswith(f"the number of {many} ")


def _whole_case(case) -> bool:
    """Whole-number values on a whole-number step: the histogram's 'every value is a whole number' and the dot
    plot's one-unit marks both need it."""
    v = case.roles["value"]
    return all(F(str(x)).denominator == 1 for x in (v.lo, v.hi, v.step)) and _unit_named(case)


def _unit_phrase(case) -> str:
    """', in pounds,' for a measured value; nothing for a count."""
    u = case.roles["value"].unit
    return "" if u == "count" else f", in {units.unit(u).many},"


def _axis(case) -> str:
    v = case.roles["value"]
    label = v.label[:1].upper() + v.label[1:]
    measure = case.text["measure"]
    if v.unit == "count" and measure.startswith("the number of "):
        # review (task 3): the thing the stem counts ("the number of swimmers at the pool on each day" is
        # "Number of swimmers", not the case's label "Attendance")
        return "Number of " + measure.split()[3]
    many = "" if v.unit == "count" else units.unit(v.unit).many
    # review (task 3): a label that is its own unit prints once ("Calories", not "Calories (calories)")
    return label if v.unit == "count" or v.label.lower() == many else f"{label} ({many})"


def _draw_until(rng: random.Random, case, role: str, ok, tries: int = 30) -> int:
    """A value of one role from the case's own range that `ok` accepts, drawn again (from the same range, with
    the same rng) when it does not: a case with a narrow fit keeps its share of the draws instead of losing it to
    the whole draw being refused and another case picked."""
    for _ in range(tries):
        x = int(draw(rng, case, role))
        if ok(x):
            return x
    raise ItemError(f"no {role} in {case.id}'s range fits this draw")


def _split(rng: random.Random, n: int, parts: int, least: int, most: int) -> list[int]:
    """n members shared among `parts` places, each holding least..most."""
    if not least * parts <= n <= most * parts:
        raise ItemError(f"{n} members cannot fill {parts} places with {least} to {most} each")
    out = [least] * parts
    for _ in range(n - least * parts):
        open_ = [i for i in range(parts) if out[i] < most]
        out[rng.choice(open_)] += 1
    return out


# ================================================= ovd.hist_mean_gap_alt3 (hard)

# Interval widths. Not 2: with room 1 inside an interval, the key always sits midway between the moved distance
# and the right-endpoint slip (largest: 2w - 1 between w and 2w), which hands the key over. The whole scale stays
# within 3,000 so every edge is drawn to well under one unit (the figure's coordinates carry two decimals).
WIDTHS = (5, 10, 20, 25, 50, 100, 200, 250, 500)
SCALE = 3000
TILT_GAP = (1.5, 0.8, 1, 1)     # spread_pick's weights per letter, measured over seeds 0 to 999


def _widths(case, k: int) -> list[int]:
    """Widths on the case's step for k intervals that fit inside its value range and cover a quarter of it."""
    v = case.roles["value"]
    lo, hi, step = int(F(str(v.lo))), int(F(str(v.hi))), int(F(str(v.step)))
    span = hi - lo + 1
    return [w for w in WIDTHS if w % step == 0 and k * w <= min(span, SCALE) and 4 * k * w >= span]


def _gap_case(case) -> bool:
    """A whole-number measurement whose range holds histograms of four to six intervals."""
    return _whole_case(case) and all(_widths(case, k) for k in (4, 5, 6))


def hist_mean_gap_alt3(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Whole numbers hidden in intervals, in a scenario-library situation: how close, or how far apart, can the
    means of two equal-sized groups be?"""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _gap_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi = int(F(str(v.lo))), int(F(str(v.hi)))
    ask = rng.choice(["smallest", "largest"])
    s = rng.choice([1, 2])
    k_occ = rng.choice([3, 4])
    k = k_occ + s
    width = rng.choice(_widths(case, k))
    # every value either histogram can hold lies inside the case's believable values
    start = _draw_until(rng, case, "value",
                        lambda x: lo <= x // width * width and x // width * width + k * width - 1 <= hi)
    start = start // width * width
    n = _draw_until(rng, case, "n", lambda x: 2 * k_occ <= x <= 15 * k_occ)
    occupied = _split(rng, n, k_occ, 2, 15)
    low, high = occupied + [0] * s, [0] * s + occupied
    up = rng.randrange(2)                       # which histogram is drawn higher on the scale
    counts_a, counts_b = (low, high) if up == 1 else (high, low)
    edges = [start + i * width for i in range(k + 1)]

    def bounds(counts):
        return (F(sum(edges[i] * c for i, c in enumerate(counts)), n),
                F(sum((edges[i + 1] - 1) * c for i, c in enumerate(counts)), n))

    (alo, ahi), (blo, bhi) = bounds(counts_a), bounds(counts_b)
    small = max(F(0), alo - bhi, blo - ahi)
    large = max(ahi - blo, bhi - alo)
    key = small if ask == "smallest" else large
    if key.denominator != 1:
        raise ItemError("the answer is not a whole number")
    shift = abs(F(sum(e * c for e, c in zip(edges, counts_a)), n)
                - F(sum(e * c for e, c in zip(edges, counts_b)), n))
    # the parent's four named wrong answers, then the right-endpoint slip its siblings _alt1 and _alt2 add
    cands = [
        Mis("used the distance the intervals moved, as if every value sat at the same "
            "place in its interval", E(shift)),
        Mis("gave the number of values in each data set", E(n)),
        Mis("found the largest possible difference instead" if ask == "smallest" else
            "found the smallest possible difference instead",
            E(large if ask == "smallest" else small)),
        Mis("gave the room inside one interval, one less than its width", E(width - 1)),
        Mis("let a value equal the right endpoint of its interval, which the interval "
            "does not include", E(shift - width if ask == "smallest" else shift + width)),
    ]
    # spread_pick evens the letters each draw can reach; few draws can put the key first, so A is weighted up
    choices, latex, reasons, letter = spread_pick(rng, E(key), cands, num_str, zero_ok=True, tilt=TILT_GAP)
    shown = [F(c.replace(",", "")) for c in choices]
    if any(a + b == 2 * key for a in shown for b in shown if a < key < b):
        raise ItemError("the key sits midway between two printed options")
    rest = [x for x in shown if x != key]
    if max(rest) > min(rest) and min(abs(key - x) for x in rest) >= 3 * (max(rest) - min(rest)):
        # review (task 3): a key of 1 beside 249, 250 and 499 is found by its size alone
        raise ItemError("the key stands far apart from the three other options")
    figure = histograms(edges, [counts_a, counts_b], ["Histogram A", "Histogram B"], xlabel=_axis(case))
    if re.search(r'text-anchor="end">[^<]*\.\d', figure):
        # review (task 3): a frequency axis ticked 0, 2.5, 5, 7.5 counts members in halves
        raise ItemError("the frequency axis would be ticked at fractions of a member")
    many = case.text["member_many"]
    word = "smallest" if ask == "smallest" else "largest"
    stem = (f"{fill(case, 'setup', {'n': n})} Histogram A shows {case.text['measure']}, and histogram B shows "
            f"the same measurement for {units.qty(n, 'count')} other {many}. Every value is a whole number, and "
            f"each interval includes its left endpoint but not its right endpoint. What is the {word} possible "
            f"difference{_unit_phrase(case)} between the mean of the data in histogram A and the mean of the "
            f"data in histogram B?")
    P = {"kind": "ovd_hist_mean_gap_alt3", "ask": ask, "edges": edges, "counts_a": list(counts_a),
         "counts_b": list(counts_b), "case": case.id}
    hi_t, lo_t = ("B", "A") if up == 1 else ("A", "B")
    moved = "one interval" if s == 1 else f"{count_word(s)} intervals"
    rationale = (f"Histogram {hi_t} is histogram {lo_t} moved {moved}, or {num_str(shift)}, to the right. Each "
                 f"value is a whole number from the left endpoint of its interval up to {width - 1} more than "
                 f"that, so the means are closest when every value in histogram {hi_t} is as low as its "
                 f"interval allows and every value in histogram {lo_t} is as high as possible: "
                 f"{num_str(shift)} − {width - 1} = {num_str(small)}. They are farthest apart the other way "
                 f"round: {num_str(shift)} + {width - 1} = {num_str(large)}.")
    return Item("ovd.hist_mean_gap_alt3", "what a histogram allows", "hard", seed, stem, "mcq", E(key),
                letter, rationale, choices, reasons, latex, figure=figure, params=P)


# ================================================== ovd.new_data_set_alt2 (medium, hard)

def _dot_case(case) -> bool:
    """A measurement on a one-unit step whose believable range is narrow enough that five to seven neighbouring
    values make a believable group (a dot plot is drawn with a mark at every whole number)."""
    v = case.roles["value"]
    return _whole_case(case) and int(F(str(v.step))) == 1 and 10 <= int(F(str(v.hi))) - int(F(str(v.lo))) <= 50


def new_data_set_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Data set B is made from data set A, a dot plot of one group's measurements. What happened?"""
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _dot_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    hi = int(F(str(v.hi)))
    nv = case.roles["n"]
    mode = rng.choice(["shift", "append"])
    width = rng.choice([4, 5, 6])
    lo = int(F(str(v.lo)))
    # room above and below the plotted values for data set B or the added value, inside the case's believable
    # values (review, task 3: data set B and the added value may lie on either side)
    base = _draw_until(rng, case, "value", lambda x: lo + 2 <= x and x + width + 2 <= hi)
    # at most 30 dots, so the plot can be read; one more member stays inside the case's group sizes
    n = _draw_until(rng, case, "n", lambda x: width + 1 <= x <= 30 and (mode == "shift" or x < int(F(str(nv.hi)))))
    counts = _split(rng, n, width + 1, 1, 9)
    vals = [q(base + i) for i, c in enumerate(counts) for _ in range(c)]
    unit = v.unit
    figure = dotplot([float(x) for x in vals], xlabel=_axis(case))
    head = f"{fill(case, 'setup', {'n': n})} The dot plot shows {case.text['measure']}."
    P = {"kind": "ovd_new_data_set_alt2", "values": [float(x) for x in vals], "mode": mode, "case": case.id}

    if mode == "shift":
        # review (task 3): up or down, as in the parent, by an amount small beside the case's range (a sixth of
        # it at most), and data set B stays inside the case's believable values
        up = rng.random() < 0.5
        room = hi - (base + width) if up else base - lo
        c = rng.randint(2, max(2, min(room, (hi - lo) // 6)))
        P["c"] = float(c if up else -c)
        rel1 = "greater than" if up else "less than"

        def sent(r1, r2):
            return (f"The median of data set B is {r1} the median of data set A, and the range of data set B is "
                    f"{r2} the range of data set A.")
        key = sent(rel1, "equal to")
        # the parent's three named wrong answers
        did, doing = ("added", "adding") if up else ("subtracted", "subtracting")
        distractors = [
            Mis(f"{did} the constant to the range as well, but moving every value "
                "together leaves the distances between them alone" if up else
                f"{did} the constant from the range as well, but moving every value "
                "together leaves the distances between them alone", sent(rel1, rel1)),
            Mis(f"assumed {doing} a constant {'stretches' if up else 'shrinks'} the data instead of sliding it",
                sent("equal to", rel1)),
            Mis(f"assumed {doing} the same number {'to' if up else 'from'} every value changes nothing at all",
                sent("equal to", "equal to")),
        ]
        P["claim"] = sent("{r1}", "{r2}")
        how = (f"adding {units.qty(c, unit)} to" if up else f"subtracting {units.qty(c, unit)} from")
        stem = (f"{head} These {units.qty(n, 'count')} values form data set A. Data set B is created by {how} "
                f"each of the values in data set A. Which of the following correctly compares the medians and "
                f"the ranges of data sets A and B?")
        options, reasons, letter = assemble_text(key, distractors, rng)
        rationale = (f"Every value moves {'up' if up else 'down'} by {units.qty(c, unit)}, so the median moves "
                     f"with them and the distance from the least value to the greatest does not change.")
        return Item("ovd.new_data_set_alt2", "shifting every value", "medium", seed, stem, "mcq", E(0),
                    letter, rationale, options, reasons, list(options), figure=figure, params=P)

    # review (task 3): the added value lies above the data, below it, or among it, so the mean's direction has
    # to be worked out too
    place = rng.choice(["above", "above", "below", "inside"])
    fits = {"above": lambda x: x >= base + width + 2, "below": lambda x: x <= base - 2,
            "inside": lambda x: base < x < base + width}[place]
    extra = _draw_until(rng, case, "value", fits)
    P["extra"] = float(extra)
    new = vals + [q(extra)]
    if mean(new) == mean(vals):
        raise ItemError("the added value equals the mean, so the mean does not move at all")
    order = ["median", "mean"]
    grew = {"median": median(new) > median(vals), "mean": mean(new) > mean(vals)}
    truth = (grew[order[0]], grew[order[1]])
    key = one_two_options(truth)
    xs = units.qty(extra, unit)

    def mistake(claim):
        errs = []
        if claim[0] and not truth[0]:
            errs.append("took the median to grow, but " + (
                "the value added below the middle pulls the middle of the list down"
                if median(new) < median(vals) else "the middle of the list stays where it was"))
        if not claim[0] and truth[0]:
            errs.append("decided the median does not grow, but the value added above the middle moves the "
                        "middle of the list up")
        if claim[1] and not truth[1]:
            errs.append(f"took the mean to grow, but {xs} is less than the mean of the original data, so it "
                        f"pulls the mean down")
        if not claim[1] and truth[1]:
            errs.append(f"decided the mean does not grow, but {xs} is greater than the mean of the original "
                        f"data, so it pulls the mean up")
        return "; ".join(errs)

    claims = {"I only": (True, False), "II only": (False, True), "I and II": (True, True),
              "Neither I nor II": (False, False)}
    why = {o: mistake(c) for o, c in claims.items() if c != truth}
    stem = (f"{head} Then a data value of {xs} for one more {case.text['member_one']} is "
            f"added, creating a new data set of {units.qty(n + 1, 'count')} values. Which of the following "
            f"measures will be greater for the new data set than for the original data set?"
            f"\nI. The {order[0]} of the data\nII. The {order[1]} of the data")
    options, reasons, letter = one_two(key, why, rng)
    rationale = (f"The median goes from {num_str(median(vals))} to {num_str(median(new))} and the mean from "
                 f"{num_str(mean(vals))} to {num_str(mean(new))}.")
    P["order"] = order
    return Item("ovd.new_data_set_alt2", "adding one value", "hard", seed, stem, "mcq", E(0), letter,
                rationale, options, reasons, list(options), figure=figure, params=P)



# =========================================================== ovd.dot_pair_alt1 (medium, hard)
#
# Parent: ovd.dot_pair (kinds.py): two dot plots, compare their standard deviations (medium) or say which of
# "the medians are equal" and "the standard deviations are equal" is true (hard). The parent's shapes (one plot
# the other moved along, one the other turned around, two symmetric plots, two unrelated plots), its spread
# margin and its named wrong answers; group A is the case's group of n, group B the same measurement on another
# group of the same kind.

def _sizes_ok(case, n: int) -> bool:
    nv = case.roles["n"]
    return int(F(str(nv.lo))) <= n <= min(30, int(F(str(nv.hi))))


def _pair_counts(rng: random.Random, case, shape: str, w: int):
    """Counts per value for groups A and B, each group's size inside the case's n range (and at most 30)."""
    if shape == "symmetric":
        for _ in range(30):
            out = []
            for _g in range(2):
                half = [rng.randint(1, 6) for _ in range(w // 2 + 1)]
                out.append((half + half[-2::-1] if w % 2 == 0 else half + half[::-1])[:w + 1])
            if all(_sizes_ok(case, sum(c)) for c in out):
                return out
        raise ItemError(f"no symmetric pair fits {case.id}'s group sizes")
    n_a = _draw_until(rng, case, "n", lambda x: _sizes_ok(case, x) and w + 1 <= x <= 7 * (w + 1))
    ca = _split(rng, n_a, w + 1, 1, 7)
    if shape == "shift":
        return ca, list(ca)
    if shape == "mirror":
        return ca, ca[::-1]
    n_b = _draw_until(rng, case, "n", lambda x: _sizes_ok(case, x) and w + 1 <= x <= 7 * (w + 1))
    return ca, _split(rng, n_b, w + 1, 1, 7)


def dot_pair_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two dot plots of one measurement on two groups, in a scenario-library situation."""
    from .kinds import SPREAD_MARGIN, _variance, paired_dots
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _dot_case(c) and (case_id is None or c.id == case_id))
    hi = int(F(str(case.roles["value"].hi)))
    ask = rng.choice(["sd", "sd", "one_two"])
    shape = rng.choice(["shift", "other"] if ask == "sd" else ["symmetric", "symmetric", "shift", "mirror", "other"])
    w = rng.choice([4, 5, 6])
    move = rng.randint(3, 14) if shape == "shift" else 0
    base = _draw_until(rng, case, "value", lambda x: x + w + move <= hi)
    ca, cb = _pair_counts(rng, case, shape, w)
    A = [q(base + i) for i, c in enumerate(ca) for _ in range(c)]
    B = [q(base + move + i) for i, c in enumerate(cb) for _ in range(c)]
    if min(len(A), len(B)) < 5:
        raise ItemError("too few values in a plot")
    va, vb = _variance(A), _variance(B)
    if va != vb and max(va, vb) < min(va, vb) * SPREAD_MARGIN:
        raise ItemError("the two spreads are too close to call from the plots")
    an, bn = "group A", "group B"
    figure = paired_dots([A, B], ["Group A", "Group B"], _axis(case))
    head = (f"{fill(case, 'setup', {'n': len(A)})} The dot plot for group A shows {case.text['measure']}, and the "
            f"dot plot for group B shows the same measurement for {units.qty(len(B), 'count')} other "
            f"{case.text['member_many']}.")
    P = {"kind": "ovd_dot_pair_alt1", "ask": ask, "a": [float(x) for x in A], "b": [float(x) for x in B],
         "case": case.id}
    if ask == "sd":
        if va == vb and shape != "shift":
            raise ItemError("equal spreads by chance: the names below explain only a moved plot")
        rel = "less than" if va < vb else ("greater than" if va > vb else "equal to")

        def sent(r):
            return (f"The standard deviation of the data for {an} is {r} the standard deviation of the data "
                    f"for {bn}.")
        key = sent(rel)
        # the parent's named wrong answers
        why = {}
        for r in ("less than", "equal to", "greater than"):
            if r == rel:
                continue
            if rel == "equal to":
                wider = an if r == "greater than" else bn
                why[r] = (f"took {wider} to be more spread out, but the two plots have the same shape, and moving "
                          f"every value by the same amount does not change how far the values sit from the mean")
            elif r == "equal to":
                why[r] = ("saw two plots of a similar size and took the spreads to match, without comparing how "
                          "far the values sit from the middle")
            else:
                why[r] = ("read the taller columns as the wider spread: values piled near the middle are close "
                          "together, not spread out")
        distractors = [Mis(x, sent(r)) for r, x in why.items()]
        distractors.append(Mis("assumed a dot plot cannot settle which data set is more spread out, but every "
                               "value is shown",
                               "There is not enough information to compare these standard deviations."))
        P["claim"] = sent("{rel}")
        options, reasons, letter = assemble_text(key, distractors, rng)
        rationale = ("Every value is shown, so the spreads can be compared directly: "
                     + ("the two plots have the same shape, so the values sit the same distances from their "
                        "means." if rel == "equal to" else
                        f"the values for {an} sit {'closer to' if va < vb else 'further from'} their mean than "
                        f"the values for {bn}."))
        stem = (f"{head} Which statement best compares the standard deviations of the data for the two "
                f"groups?")
        return Item("ovd.dot_pair_alt1", "comparing spread", "medium", seed, stem, "mcq", E(0), letter,
                    rationale, options, reasons, list(options), figure=figure, params=P)
    truth = (median(A) == median(B), va == vb)
    key = one_two_options(truth)

    def mistake(claim):
        # the parent's names: each statement the option gets wrong, as the plots show it
        errs = []
        if claim[0] and not truth[0]:
            errs.append("took the medians to be equal, but the middle values of the two plots differ")
        if not claim[0] and truth[0]:
            errs.append("decided the medians differ, but both plots have the same middle value")
        if claim[1] and not truth[1]:
            errs.append("took the spreads to be equal, but the values of one plot sit further from their mean")
        if not claim[1] and truth[1]:
            errs.append("decided the spreads differ, but the values of both plots sit the same distances from "
                        "their means")
        return "; ".join(errs)

    claims = {"I only": (True, False), "II only": (False, True), "I and II": (True, True),
              "Neither I nor II": (False, False)}
    why = {o: mistake(c) for o, c in claims.items() if c != truth}
    stem = (f"{head}\nWhich of the following statements must be true?"
            f"\nI. The median of the data for {an} is equal to the median of the data for {bn}."
            f"\nII. The standard deviation of the data for {an} is equal to the standard deviation of the data "
            f"for {bn}.")
    options, reasons, letter = one_two(key, why, rng)
    rationale = (f"The medians are {num_str(median(A))} and {num_str(median(B))}, and the spreads "
                 f"{'are' if truth[1] else 'are not'} the same.")
    P["truth"] = list(truth)
    return Item("ovd.dot_pair_alt1", "comparing two distributions", "hard", seed, stem, "mcq", E(0), letter,
                rationale, options, reasons, list(options), figure=figure, params=P)


# =========================================================== ovd.freq_stat_alt2 (medium)
#
# Parent: ovd.freq_stat (freq.py): a frequency table, and its mean, median, range, or how far the mean exceeds
# the median (medium, MCQ). The parent's question mix, its named wrong answers (copied below, so the parent's
# code is untouched) and its rationale. The values are 4 to 7 equally spaced values of the case's measurement
# (on its step, or 2 or 5 times it); for every question but the last, the counts fall down the table and the
# last value sits 3 to 12 steps further out, as in the parent. The three wrong answers are chosen by
# spread_pick (depth.py), so the key's letter is spread over A to D. Money is left out: a mean of prices
# would print as a decimal of a dollar without its cents.

def _no_giveaway(key, choices) -> None:
    """Refuse a draw whose key is the midpoint of two printed options, or the hub two others are simple
    transforms of (twice, half, ten times, a tenth): a student could pick it without the mathematics."""
    key = q(key)
    shown = [q(F(c.replace(",", ""))) for c in choices]
    others = [x for x in shown if x != key]
    if any(a + b == 2 * key for a in others for b in others if a < key < b):
        raise ItemError("the key sits midway between two printed options")
    if key and sum(1 for x in others if x in (2 * key, key / 2, 10 * key, key / 10, 3 * key, key / 3)) >= 2:
        raise ItemError("the key is the hub the other options are made from")


def _short(x) -> bool:
    x = q(x)
    return (x * 100).denominator == 1


def _freq_case(case) -> bool:
    return _whole_case(case) and case.roles["value"].unit != "dollar"


def _freq_pool(ask: str, vals, fs, data) -> list[Mis]:
    """The parent's named wrong answers for this question (freq.py freq_stat), in its order."""
    from .freq import _safe_mode
    mu, med = mean(data), median(data)
    if ask == "mean_minus_median":
        below = [x for x in vals if x < med]
        return [
            Mis(f"subtracted {num_str(below[-1])}, the value just below the median, instead of the median itself"
                if below else "", E(mu - below[-1]) if below else None),
            Mis("compared the greatest value with the median instead of the mean", E(max(vals) - med)),
            Mis("reported the mean itself, not the amount by which it exceeds the median", E(mu)),
            Mis("averaged the values themselves, forgetting the frequencies, then subtracted the median",
                E(mean(vals) - med) if mean(vals) > med else None),
            Mis("reported the median instead of the difference", E(med)),
        ]
    cands = {
        "unweighted_mean": Mis("averaged the values themselves, forgetting the frequencies", E(mean(vals))),
        "middle_row": Mis("read the value in the middle row of the table instead of the middle of the data",
                          E(median(vals))),
        "mode": Mis("read the value with the greatest frequency instead", _safe_mode(data)),
        "mean": Mis("found the mean instead", E(mu)),
        "median": Mis("found the median instead", E(med)),
        "freq_median": Mis("found the median of the frequencies instead of the "
                           + ("values" if ask == "median" else f"{ask} of the values"),
                           E(median([q(f) for f in fs]))),
        "freq_range": Mis("found the range of the frequencies instead of the "
                          + ("values" if ask == "range" else f"{ask} of the values"),
                          E(spread([q(f) for f in fs]))),
        "total": Mis("reported the total of the values instead", E(sum(data, F(0)))),
        "value_range": Mis("found the range of the values instead", E(spread(vals))),
    }
    cands.pop(ask, None)
    return list(cands.values())


# spread_pick's weights per letter, measured over seeds 0 to 999: a mean_minus_median key is small beside its
# wrong answers and lands on A, so the other questions lean the other way
TILT_FREQ = {"mean": (1, 1, 1, 1), "median": (0.7, 1, 1.3, 2), "range": (0.7, 1, 1, 2.5),
             "mean_minus_median": (1, 1, 1, 1)}


def freq_stat_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """The parent's frequency-table question, on a scenario-library measurement."""
    from .freq import _freq_rationale, _freq_table, expand
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _freq_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo, hi, step = int(F(str(v.lo))), int(F(str(v.hi))), int(F(str(v.step)))
    ask = rng.choice(["mean", "median", "mean", "range", "mean_minus_median"])
    skew = ask != "mean_minus_median"
    k = rng.randint(4, 7)
    push = rng.randint(3, 12) if skew else 0
    fits = [m * step for m in (1, 2, 5) if (k - 1 + push) * m * step <= hi - lo]
    if not fits:
        raise ItemError("the table's values do not fit inside this measurement's range")
    d = rng.choice(fits)
    start = _draw_until(rng, case, "value", lambda x: x + (k - 1 + push) * d <= hi)
    vals = [q(start + i * d) for i in range(k)]
    vals[-1] += push * d
    n = _draw_until(rng, case, "n", lambda x: k <= x <= 8 * k)
    fs = _split(rng, n, k, 1, 8)
    rng.shuffle(fs)
    if skew:
        fs = sorted(fs, reverse=True)
    data = expand(vals, fs)
    mu, med = mean(data), median(data)
    if ask == "mean_minus_median" and mu < med:
        raise ItemError("the mean does not exceed the median here")
    key = clean({"mean": mu, "median": med, "range": spread(data), "mean_minus_median": mu - med}[ask])
    if key < 0:
        raise ItemError("a negative answer is not what this question asks for")
    if not _short(key):
        raise ItemError("the answer does not print as a whole number or a short decimal")
    # a wrong answer prints the way an SAT option does: whole, or a decimal of one or two places, never 269/11
    # and no wrong answer a hundred times the key or more, or a hundredth of it or less (the total of 40 values
    # against a range of 9; a frequency of 2 against a median weight of 715 pounds): nobody would choose it
    pool = [m for m in _freq_pool(ask, vals, fs, data) if m.value is not None and _short(q(m.value))
            and key < 100 * q(m.value) and q(m.value) < 100 * key]
    choices, latex, reasons, letter = spread_pick(rng, E(key), pool, num_str, tilt=TILT_FREQ[ask])
    _no_giveaway(key, choices)
    unit = _unit_phrase(case)
    question = {
        "mean": f"What is the mean{unit} of the data shown in the table?",
        "median": f"What is the median{unit} of the data shown in the table?",
        "range": f"What is the range{unit} of the data shown in the table?",
        "mean_minus_median": f"How much greater{unit} is the mean of the data than the median?",
    }[ask]
    stem = (f"{fill(case, 'setup', {'n': n})} The frequency table summarizes {case.text['measure']}. "
            f"{question}")
    table = _freq_table(vals, fs, _axis(case), "Frequency")
    rationale = (f"The {n} values total {num_str(sum(data, F(0)))}, so the mean is {num_str(mu)}; the middle "
                 f"value is {num_str(med)}, so the difference is {num_str(mu - med)}."
                 if ask == "mean_minus_median" else _freq_rationale(ask, data, key, n))
    P = {"kind": "ovd_freq_stat_alt2", "values": [float(x) for x in vals], "freqs": fs, "ask": ask,
         "symbolic": False, "case": case.id}
    return Item("ovd.freq_stat_alt2", "frequency table", "medium", seed, stem, "mcq", E(key), letter,
                rationale, choices, reasons, latex, table=table, params=P)


# =========================================================== ovd.line_read_alt4 (easy)
#
# Parent: ovd.line_read (kinds.py), which serves as its corrected sibling ovd.line_read_alt3 (traps.py,
# satbank/serving.py REPLACED): a line graph of one variable's distribution, the number of members at each value,
# and the value whose point sits highest or lowest (easy, MCQ). The corrected sibling's named wrong answers and
# its fair_pick (no midpoint, evenly spaced, hub or outlier key). Here the values are 8 to 10 neighbouring values
# of the case's measurement on its own step, and the counts add up to the case's group size n. Only cases with
# at most 30 values on their step are used, so a count at each exact value is a believable record (a pumpkin's
# whole pounds, a swimmer's whole seconds), not a scatter of single members over a wide range.

TILT_LINE = (2, 1, 1, 1.2)      # fair_pick's weights per letter, measured over seeds 0 to 999


def _line_case(case) -> bool:
    v = case.roles["value"]
    lo, hi, step = (int(F(str(x))) for x in (v.lo, v.hi, v.step)) if _whole_case(case) else (0, 0, 1)
    return _whole_case(case) and 10 <= (hi - lo) // step <= 30


def line_read_alt4(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """The value whose point is highest, or lowest, on a line graph of a scenario-library distribution."""
    from ....plot import chart_series
    from .kinds import nth_point
    from .traps import fair_pick
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _line_case(c) and (case_id is None or c.id == case_id))
    v, nv = case.roles["value"], case.roles["n"]
    hi, d = int(F(str(v.hi))), int(F(str(v.step)))
    n_lo, n_hi = int(F(str(nv.lo))), int(F(str(nv.hi)))
    ask = rng.choice(["least", "most"])
    npts = rng.randint(8, 10)
    x0 = _draw_until(rng, case, "value", lambda x: x + (npts - 1) * d <= hi)
    xs = [x0 + i * d for i in range(npts)]
    target = _draw_until(rng, case, "n", lambda x: 2 * npts <= x)
    cap = max(4, round(2 * target / npts) - 1)
    sign = 1 if ask == "least" else -1
    for _ in range(40):
        vals = [F(rng.randint(1, cap)) for _ in xs]
        ranked = sorted(range(npts), key=lambda i: sign * vals[i])
        if n_lo <= sum(vals) <= n_hi and abs(vals[ranked[0]] - vals[ranked[1]]) >= 2:
            break
    else:
        raise ItemError("no counts fit this group's size with one plain extreme")
    n = int(sum(vals))
    first, second = ranked[0], ranked[1]
    year = xs[first]
    pt, other = ("lowest", "highest") if ask == "least" else ("highest", "lowest")
    # the corrected sibling's named wrong answers (traps.py line_read_alt3)
    pool = [
        Mis(f"read the point just to the left of the {pt} one", E(year - d) if first > 0 else None),
        Mis(f"read the point just to the right of the {pt} one", E(year + d) if first < npts - 1 else None),
        Mis(nth_point(vals, ranked, 1, pt), E(xs[second])),
        Mis(nth_point(vals, ranked, 2, pt), E(xs[ranked[2]]) if vals[ranked[2]] != vals[second] else None),
        Mis("read the first point on the graph instead of comparing the heights of the points",
            E(xs[0]) if first != 0 else None),
        Mis("read the last point on the graph instead of comparing the heights of the points",
            E(xs[-1]) if first != npts - 1 else None),
        Mis(f"picked the {other} point instead",
            E(xs[ranked[-1]]) if vals[ranked[-1]] != vals[ranked[-2]] else None),
    ]
    choices, latex, reasons, letter = fair_pick(rng, E(year), pool, num_str, tilt=TILT_LINE)
    top = int(max(vals)) + 2
    ystep = 1 if top <= 14 else 2
    top += top % ystep
    figure = chart_series(list(zip(xs, vals)), x0=xs[0], x1=xs[-1], y0=0, y1=top, xstep=d, ystep=ystep,
                          xgroup=False, xlabel=_axis(case), ylabel=f"Number of {case.text['member_many']}",
                          width=460)
    many = case.text["member_many"]
    word = "fewest" if ask == "least" else "most"
    stem = (f"{fill(case, 'setup', {'n': n})} The line graph summarizes {case.text['measure']}, showing the "
            f"number of {many} with each value from {num_str(xs[0])} to {num_str(xs[-1])}. Based on the line "
            f"graph, which value{_unit_phrase(case)} was recorded for the {word} {many}?")
    P = {"kind": "ovd_line_read_alt4", "years": xs, "values": [float(x) for x in vals], "ask": ask,
         "case": case.id}
    rationale = (f"The {pt} point on the graph is at {num_str(year)}, where the count of {many} is "
                 f"{num_str(vals[first])}.")
    return Item("ovd.line_read_alt4", "reading a line graph", "easy", seed, stem, "mcq", E(year), letter,
                rationale, choices, reasons, latex, figure=figure, params=P)


# =========================================================== ovd.box_compare_alt1 (hard)
#
# Parent: ovd.box_compare (boxes.py): two box plots on one scale; only the medians can be compared, and the two
# wrong statements about the means name the feature of the boxes that tempts each (hard, MCQ). The parent's draw
# (group B starts one unit above group A, the other four numbers 1 to 9 units on), its refusals (equal medians;
# boxes far enough apart to order the means too) and its named wrong answers. The unit is the case's step or a
# multiple of it, chosen so the two plots cover between a third of the case's range and all of it.

def _box_units(case) -> list[int]:
    v = case.roles["value"]
    lo, hi, step = (int(F(str(x))) for x in (v.lo, v.hi, v.step))
    return [m * step for m in range(1, 200) if 3 * 10 * m * step >= hi - lo and 10 * m * step <= hi - lo]


def _box_case(case) -> bool:
    """Whole values, and none past 5,000: the drawing's coordinates carry two decimals, so a scale of ten
    thousand steps cannot be read back to the unit (option_check reads every box from its pixels)."""
    return _whole_case(case) and bool(_box_units(case)) and int(F(str(case.roles["value"].hi))) <= 5000


def box_compare_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two box plots of one measurement on two groups, in a scenario-library situation: which statement must be
    true?"""
    from ..charts import paired_boxplot
    from .boxes import _mean_read_why, _means_overlap
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _box_case(c) and (case_id is None or c.id == case_id))
    hi = int(F(str(case.roles["value"].hi)))
    unit = rng.choice(_box_units(case))
    lo = _draw_until(rng, case, "value", lambda x: x + 10 * unit <= hi)
    a = sorted(rng.sample(range(1, 10), 4))
    b = sorted(rng.sample(range(1, 10), 4))
    A = [q(lo)] + [q(lo + o * unit) for o in a]
    B = [q(lo + unit)] + [q(lo + unit + o * unit) for o in b]
    if A[2] == B[2]:
        raise ItemError("the two medians are equal, so no statement must be true")
    if not _means_overlap(A, B):
        raise ItemError("these two box plots order the means as well as the medians")
    n_a = _draw_until(rng, case, "n", lambda x: x >= 5)
    n_b = _draw_until(rng, case, "n", lambda x: x >= 5)
    g1, g2 = "group A", "group B"
    rel = "greater" if A[2] > B[2] else "less"
    other = "less" if rel == "greater" else "greater"

    def sent(stat, r):
        return f"The {stat} of the data for {g1} is {r} than the {stat} of the data for {g2}."
    key = sent("median", rel)
    # the parent's named wrong answers (boxes.py box_compare)
    flipped = {1: "the left edges of the two boxes", 3: "the right edges of the two boxes",
               0: "the ends of the two left whiskers", 4: "the ends of the two right whiskers"}
    same = A[2] > B[2]
    why_rev = next((f"compared {flipped[i]} instead of the lines drawn inside them"
                    for i in (1, 3, 0, 4) if (A[i] > B[i]) != same and A[i] != B[i]),
                   "read the two medians the wrong way round")
    distractors = [
        Mis(why_rev, sent("median", other)),
        Mis(_mean_read_why(A, B, g1, "greater"), sent("mean", "greater")),
        Mis(_mean_read_why(A, B, g1, "less"), sent("mean", "less")),
    ]
    figure = paired_boxplot([[float(x) for x in A], [float(x) for x in B]], ["Group A", "Group B"],
                            xlabel=_axis(case))
    stem = (f"{fill(case, 'setup', {'n': n_a})} The box plot for group A summarizes {case.text['measure']}, and "
            f"the box plot for group B summarizes the same measurement for {units.qty(n_b, 'count')} other "
            f"{case.text['member_many']}. Based on the box plots, which of the following statements must be true?")
    options, reasons, letter = assemble_text(key, distractors, rng)
    P = {"kind": "ovd_box_compare_alt1", "first": [float(x) for x in A], "second": [float(x) for x in B],
         "groups": [g1, g2], "claim": sent("median", "{rel}"), "case": case.id}
    rationale = (f"The line inside the box is at {num_str(A[2])} for {g1} and {num_str(B[2])} for {g2}; no box "
                 f"plot reports a mean.")
    return Item("ovd.box_compare_alt1", "comparing two box plots", "hard", seed, stem, "mcq", E(0), letter,
                rationale, options, reasons, list(options), figure=figure, params=P)


# =========================================================== ovd.box_read_alt2 (medium)
#
# Parent: ovd.box_read (boxes.py), which serves as its corrected sibling ovd.box_read_alt1 (traps.py, satbank/
# serving.py REPLACED): one value (the median, the first quartile or the third quartile) read off a box plot
# (medium, MCQ). The corrected sibling's draw (four gaps of 2 to 9 units), its named wrong readings, its
# fair_pick with options at least half a gridline apart, and its "closest to" or "what is" question. The unit is
# the case's step or a multiple of it, the five numbers lie inside the case's range, and the group size is n.

BOX_TILT2 = (7, 1.6, 1.0, 1.6)  # fair_pick's weights per letter, measured over seeds 0 to 999


def _read_units(case) -> list[int]:
    v = case.roles["value"]
    lo, hi, step = (int(F(str(x))) for x in (v.lo, v.hi, v.step))
    return [m * step for m in range(1, 200) if 8 * m * step <= hi - lo and 3 * 36 * m * step >= hi - lo]


def _read_case(case) -> bool:
    return (_whole_case(case) and bool(_read_units(case)) and int(F(str(case.roles["value"].hi))) <= 5000)


def box_read_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """One value read off a box plot of a scenario-library measurement."""
    from ....plot import _ticks, boxplot
    from .boxes import PART_PLACE, PART_WORD, box_read_pool
    from .traps import fair_pick
    case = pick(rng, "data_set", upto=WAVE,
                where=lambda c: _read_case(c) and (case_id is None or c.id == case_id))
    v = case.roles["value"]
    lo_c, hi = int(F(str(v.lo))), int(F(str(v.hi)))
    ask = rng.choice(["median", "median", "q1", "q3"])
    unit = rng.choice(_read_units(case))
    for _ in range(30):
        gaps = [rng.randint(2, 9) * unit for _ in range(4)]
        if sum(gaps) <= hi - lo_c:
            break
    else:
        raise ItemError("no gaps fit inside this measurement's range")
    lo = _draw_until(rng, case, "value", lambda x: x + sum(gaps) <= hi)
    s = [F(lo)]
    for g in gaps:
        s.append(s[-1] + g)
    n = _draw_until(rng, case, "n", lambda x: x >= 5)
    key = E(s[["least", "q1", "median", "q3", "greatest"].index(ask)])
    span = s[4] - s[0]
    ticks = _ticks(float(s[0] - span * F(12, 100)), float(s[4] + span * F(12, 100)))
    gap = q(round((ticks[1] - ticks[0]) / 2, 6)) if len(ticks) > 1 else span / 25
    # the corrected sibling's named wrong readings (traps.py box_read_alt1)
    cands = box_read_pool(s, ask)
    if ask != "median":
        for k in ("midrange", "q1_hi_mid", "box_mid"):
            cands.pop(k)
        cands = {"median": Mis(f"read the line inside the box, the median, instead of {PART_PLACE[ask]}",
                               E(s[2])), **cands}
    choices, latex, reasons, letter = fair_pick(rng, key, list(cands.values()), num_str, tilt=BOX_TILT2,
                                                min_gap=gap)
    figure = boxplot(*[float(x) for x in s], xlabel=_axis(case))
    # review (task 3): "What is" only when the key sits on a gridline; between gridlines the stem says "closest
    # to" (fair_pick has already kept the options at least half a gridline apart)
    kv = float(s[["least", "q1", "median", "q3", "greatest"].index(ask)])
    on_grid = any(abs(t - kv) < 1e-9 for t in ticks)
    closest = rng.random() < 0.5 or not on_grid
    named = f"the {PART_WORD[ask]}{_unit_phrase(case)} of the data"
    question = f"Which of the following is closest to {named}?" if closest else f"What is {named}?"
    stem = f"{fill(case, 'setup', {'n': n})} The box plot summarizes {case.text['measure']}. {question}"
    P = {"kind": "ovd_box_read_alt2", "summary": [float(x) for x in s], "ask": ask, "case": case.id}
    rationale = (f"The box plot marks {', '.join(num_str(x) for x in s[:4])} and {num_str(s[4])}, so the "
                 f"{PART_WORD[ask]} is {num_str(q(key))}.")
    return Item("ovd.box_read_alt2", "reading a box plot", "medium", seed, stem, "mcq", key, letter, rationale,
                choices, reasons, latex, figure=figure, params=P)
