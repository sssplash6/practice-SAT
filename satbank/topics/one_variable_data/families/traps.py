"""Corrected siblings from the trap review (meeting 2026-12-07, task 5).

Each template here asks exactly its parent's mathematics, in the parent's
stems, tiers and formats, with the parent's named wrong answers, and replaces
the parent in serving (satbank/serving.py REPLACED). The parent still
generates by (template, seed), so saved questions regenerate unchanged.

  ovd.line_read_alt3       replaces ovd.line_read: the parent offered the
                           points either side of the extreme together, so the
                           key was the midpoint of two options in half the
                           draws
  ovd.sd_compare_alt2      replace ovd.sd_compare and ovd.sd_compare_alt1: from
  ovd.sd_compare_alt3      a summary table the key was the longest sentence by
                           a wide margin; the wrong sentences now speak of the
                           same members at the same length, and the median
                           sentence names the group the spread points at
  ovd.box_read_alt1        replaces ovd.box_read: the parent's three wrong
                           readings were nearly always one below and two
                           above the key, so the key sat at C in 70% of draws
  ovd.unknown_value_alt1   replaces ovd.unknown_value: the NOT-possible x was
                           always the least option (key A in 70% of draws)
  ovd.mean_totals_alt1     replaces ovd.mean_totals: every wrong answer was
                           smaller than the key, which sat at D in 70% of draws;
                           the numbers now suit their story (no 56-year mean
                           service, no 160-point player)

`fair_pick` chooses the three named wrong answers. Of every usable set of
three it keeps those that give nothing away (the key is never the midpoint
of two options, the middle of four evenly spaced ones, the one option the
others are simple multiples of, nor an outlier) and, among those, draws the
key's letter evenly over the letters the draw can reach.
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import _ticks, boxplot, chart_series
from ..common import clean, listing, num_str, q, values_line
from .boxes import BOX_CONTEXTS, PART_PLACE, PART_WORD, box_read_pool
from .compare import SD_HIST, SD_SUMMARY, _one, _text_item
from .traps2 import sd_hist
from .alts import SD_ASKS, SD_FRAMES, SD_HIST_FRAMES
from .kinds import LINE_FRAMES, nth_point as _nth
from .means import REMOVE_CONTEXTS, _num_item, mean_totals, unknown_value

__all__ = ["fair_pick", "line_read_alt3", "sd_compare_alt2", "sd_compare_alt3",
           "box_read_alt1", "mean_totals_alt1", "unknown_value_alt1"]


def _rekind(item: Item, kind: str) -> Item:
    item.params = dict(item.params)
    item.params["kind"] = kind
    return item


# ------------------------------------------------------------ the options

def _surface(text: str) -> tuple:
    return ("/" in text, "." in text, text.strip().startswith("-"))


_SIMPLE = (F(2), F(3), F(4), F(10), F(100), F(1, 2), F(1, 3), F(1, 4), F(1, 10),
           F(1, 100), F(-1), F(-2), F(-1, 2))


def _related(a: F, b: F) -> bool:
    if a == 0 or b == 0:
        return False
    return b / a in _SIMPLE or a * b in (1, -1) or b == a * a or a == b * b


def gives_away(key: F, vals: list[F]) -> bool:
    """Whether four numeric options point at the key without any mathematics."""
    others = [v for v in vals if v != key]
    s = sorted(vals)
    gaps = [s[i + 1] - s[i] for i in range(3)]
    if gaps[0] > 0 and len(set(gaps)) == 1 and key in (s[1], s[2]):
        return True                                       # evenly spaced, key inside
    if any(key * 2 == a + b for a, b in itertools.combinations(others, 2)):
        return True                                       # the midpoint of two
    edges = {v: sum(_related(v, w) for w in vals if w != v) for v in vals}
    top = max(edges.values())
    if top >= 2 and edges[key] == top and list(edges.values()).count(top) == 1:
        return True                                       # the hub of the others
    spread = max(others) - min(others)
    if spread > 0 and min(abs(key - w) for w in others) >= 3 * spread:
        return True                                       # far from the other three
    return False


def fair_pick(rng: random.Random, key, pool: list[Mis], show, zero_ok: bool = False,
              tilt=(1, 1, 1, 1), min_gap=0):
    """Four options, ascending: the key and three named wrong answers.

    The first wrong answer in `pool` order wins when two print the same. Only
    sets of three that give nothing away are used (`gives_away`), and the key
    is never the only option of its printed shape. The key's letter is drawn
    evenly over the letters this draw can reach, weighted by `tilt`. No two
    options are closer than `min_gap` (a chart's reading resolution).
    """
    kv = q(key)
    seen, usable = {show(kv)}, []
    for m in pool:
        if m.value is None:
            continue
        v = q(m.value)
        if v < 0 or (v == 0 and not zero_ok) or v == kv:
            continue
        s = show(v)
        if s in seen:
            continue
        seen.add(s)
        usable.append((v, m.reason))
    want = _surface(show(kv))
    by_pos: dict[int, list] = {}
    for combo in itertools.combinations(usable, 3):
        if want not in [_surface(show(v)) for v, _ in combo]:
            continue
        four = sorted([kv] + [v for v, _ in combo])
        if gives_away(kv, four) or any(b - a < min_gap for a, b in zip(four, four[1:])):
            continue
        by_pos.setdefault(sum(1 for v, _ in combo if v < kv), []).append(combo)
    if not by_pos:
        raise ItemError("no three named wrong answers that keep the key hidden")
    reach = sorted(by_pos)
    pos = rng.choices(reach, weights=[tilt[p] for p in reach])[0]
    combo = rng.choice(by_pos[pos])
    opts = sorted([(kv, "")] + list(combo), key=lambda t: t[0])
    choices = [show(v) for v, _ in opts]
    if len(set(choices)) != 4:
        raise ItemError(f"two options print the same: {choices}")
    letter = "ABCD"[[v for v, _ in opts].index(kv)]
    return choices, list(choices), [r for _, r in opts], letter


# =================================================== ovd.line_read_alt3 (easy)

def line_read_alt3(rng: random.Random, seed: int) -> Item:
    """The parent ovd.line_read: its frames, its draws, its named wrong years."""
    fr = rng.choice(LINE_FRAMES)
    ask = rng.choice(["least", "most"])
    n = rng.randint(8, 10)
    y0 = rng.randint(*fr["start"])
    years = list(range(y0, y0 + n))
    vals = [F(rng.randint(*fr["span"])) for _ in years]
    if fr["ylabel"].startswith("Percent") and sum(vals) > 100:
        raise ItemError("the percents of one whole add to more than 100")
    sign = 1 if ask == "least" else -1
    ranked = sorted(range(n), key=lambda i: sign * vals[i])
    first, second = ranked[0], ranked[1]
    if abs(vals[first] - vals[second]) < fr["gap"]:
        raise ItemError("the extreme point is too close to the next one to tell apart")
    year = years[first]
    pt, other = ("lowest", "highest") if ask == "least" else ("highest", "lowest")
    pool = [
        Mis(f"read the point just to the left of the {pt} one",
            E(year - 1) if first > 0 else None),
        Mis(f"read the point just to the right of the {pt} one",
            E(year + 1) if first < n - 1 else None),
        Mis(_nth(vals, ranked, 1, pt), E(years[second])),
        Mis(_nth(vals, ranked, 2, pt),
            E(years[ranked[2]]) if vals[ranked[2]] != vals[second] else None),
        Mis("read the first point on the graph instead of comparing the heights of the "
            "points", E(years[0]) if first != 0 else None),
        Mis("read the last point on the graph instead of comparing the heights of the "
            "points", E(years[-1]) if first != n - 1 else None),
        Mis(f"picked the {other} point instead",
            E(years[ranked[-1]]) if vals[ranked[-1]] != vals[ranked[-2]] else None),
    ]
    choices, latex, reasons, letter = fair_pick(rng, E(year), pool,
                                                lambda v: str(int(v)), tilt=LINE_TILT)
    figure = chart_series(list(zip(years, vals)), x0=years[0], x1=years[-1], y0=0,
                          y1=fr["top"], xstep=1, ystep=fr["ystep"], xgroup=False,
                          xlabel=fr["xlabel"], ylabel=fr["ylabel"], width=460)
    stem = f"{fr['intro']} {fr[ask]}"
    P = {"kind": "ovd_line_read_alt3", "years": years,
         "values": [float(v) for v in vals], "ask": ask}
    rationale = (f"The {pt} point on the graph is at {year}, where the value is "
                 f"{num_str(vals[first])}.")
    return Item("ovd.line_read_alt3", "reading a line graph", "easy", seed, stem, "mcq",
                E(year), letter, rationale, choices, reasons, latex, figure=figure,
                params=P)


LINE_TILT = (1, 1, 1, 1)


# ======================================== ovd.sd_compare_alt2, _alt3 (medium)

def _sd_summary(rng: random.Random, seed: int, *, ctx: dict, n, mu, sd_a, sd_b,
                intro: str, ask_phrase: str, kind: str) -> Item:
    """The parent's summary-table item, its four sentences of a length.

    The key is the parent's sentence word for word (the audit rebuilds it from
    `claim`). Each wrong sentence speaks of the same members in the same frame,
    so no option stands out by its length.
    """
    ga, gb = "A", "B"
    if q(sd_a) == q(sd_b):
        raise ItemError("the two standard deviations are equal")
    wide, narrow = (gb, ga) if q(sd_b) > q(sd_a) else (ga, gb)
    quantity, member = ctx["quantity"], ctx["member"]
    table = [["Group", "Sample size", f"Mean ({ctx['unit']})",
              f"Standard deviation ({ctx['unit']})"],
             [ga, num_str(q(n)), num_str(q(mu)), num_str(q(sd_a))],
             [gb, num_str(q(n)), num_str(q(mu)), num_str(q(sd_b))]]
    claim = (f"The {quantity} of the {member} in Group {{wide}} had a larger spread "
             f"than the {quantity} of the {member} in Group {{narrow}}.")
    key = claim.format(wide=wide, narrow=narrow)
    one = _one(quantity)
    distractors = [
        Mis("read the equal means and equal sample sizes as meaning the two data sets "
            "are the same",
            f"The {quantity} of the {member} in Group {ga} were identical to the "
            f"{quantity} of the {member} in Group {gb}."),
        Mis("read the larger standard deviation as naming the single most extreme "
            "value",
            f"Group {wide} contained the {ctx['super']} {ctx['one']} of all the "
            f"{member} in the two groups."),
        Mis(f"took the larger standard deviation of Group {wide} as a sign of a "
            f"greater median",
            f"The median {one} of the {member} in Group {wide} was greater than the "
            f"median {one} of the {member} in Group {narrow}."),
    ]
    options, reasons, letter = assemble_text(key, distractors, rng)
    P = {"kind": kind, "presentation": "summary", "n": int(n), "mu": float(q(mu)),
         "sd_a": float(q(sd_a)), "sd_b": float(q(sd_b)), "groups": [ga, gb],
         "claim": claim}
    rationale = (f"Both groups have the same mean, so the only difference the table "
                 f"reports is the spread: {num_str(q(sd_b))} against "
                 f"{num_str(q(sd_a))}.")
    return _text_item("ovd.spread.summary", "comparing spread", "medium", seed,
                      f"{intro} {ask_phrase}", options, reasons, letter, rationale, P,
                      table=table)


def sd_compare_alt2(rng: random.Random, seed: int) -> Item:
    """The parent ovd.sd_compare: a summary table or two histograms."""
    presentation = rng.choice(["summary", "histograms"])
    if presentation == "histograms":
        # the packed group is drawn (traps2.sd_hist): the parent always packed A
        return sd_hist(rng, seed, ctx=rng.choice(SD_HIST), intro=None, ask_phrase=None,
                       kind="ovd_sd_compare_alt2")
    ctx = rng.choice(SD_SUMMARY)
    n = rng.choice([500, 1000, 1500, 2000, 2500])
    mu = rng.randint(60, 200)
    sd_a = round(rng.uniform(4, 12), 1)
    sd_b = round(float(sd_a) + rng.uniform(2, 9), 1)
    if rng.random() < 0.5:
        # either group may be the wider one, or "Group B" is the answer every time
        sd_a, sd_b = sd_b, sd_a
    # the parent's own opening is the official item's word for word, so practice
    # skips it (server/drill.py pinned); this one names what was measured
    return _sd_summary(rng, seed, ctx=ctx, n=n, mu=mu, sd_a=sd_a, sd_b=sd_b,
                       intro=f"The table below summarizes the {ctx['quantity']}, in "
                             f"{ctx['unit']}, of the {ctx['member']} in two independent "
                             f"samples.",
                       ask_phrase="Which statement is true based on the table?",
                       kind="ovd_sd_compare_alt2")


def sd_compare_alt3(rng: random.Random, seed: int) -> Item:
    """The parent ovd.sd_compare_alt1: its situations and its wordings."""
    frames = [("summary", f) for f in SD_FRAMES] + [("histograms", f)
                                                     for f in SD_HIST_FRAMES]
    how, fr = rng.choice(frames)
    if how == "histograms":
        return sd_hist(rng, seed, ctx=fr, intro=fr["intro"],
                       ask_phrase=rng.choice(SD_ASKS["histograms"]).format(
                           thing=fr["thing"]),
                       kind="ovd_sd_compare_alt3")
    sd_a = rng.randint(fr["sd"][0] * 10, fr["sd"][1] * 10) / 10
    sd_b = round(sd_a + rng.randint(fr["gap"][0] * 10, fr["gap"][1] * 10) / 10, 1)
    if rng.random() < 0.5:
        sd_a, sd_b = sd_b, sd_a
    return _sd_summary(rng, seed, ctx=fr["ctx"], n=rng.choice(fr["n"]),
                       mu=rng.randint(*fr["mu"]), sd_a=sd_a, sd_b=sd_b,
                       intro=fr["intro"], ask_phrase=rng.choice(SD_ASKS["summary"]),
                       kind="ovd_sd_compare_alt3")


# ================================================= ovd.box_read_alt1 (medium)

BOX_TILT = (4, 1, 1, 4)      # fair_pick weights, measured over seeds 0 to 999


def box_read_alt1(rng: random.Random, seed: int) -> Item:
    """The parent ovd.box_read: one value read off a box plot."""
    ask = rng.choice(["median", "median", "q1", "q3"])
    ctx = rng.choice(BOX_CONTEXTS)
    lo = rng.randint(1, 40) * rng.choice([1, 10, 100])
    gaps = [rng.randint(2, 9) * max(1, lo // 8) for _ in range(4)]
    s = [F(lo)]
    for g in gaps:
        s.append(s[-1] + g)
    n = rng.choice([9, 11, 13, 15, 17, 19, 21])
    key = E(s[["least", "q1", "median", "q3", "greatest"].index(ask)])
    # two options closer than half a gridline of the drawn axis cannot be told
    # apart by reading the picture (the parent allowed a 25th of the span)
    span = s[4] - s[0]
    ticks = _ticks(float(s[0] - span * F(12, 100)), float(s[4] + span * F(12, 100)))
    gap = q(round((ticks[1] - ticks[0]) / 2, 6)) if len(ticks) > 1 else span / 25
    cands = box_read_pool(s, ask)
    if ask != "median":
        # a quartile is read off the drawing, so the wrong answers are the other
        # marks on it, the median line first; the parent's halfway values are
        # the source's wrong answers for a median and no one computes them here
        for k in ("midrange", "q1_hi_mid", "box_mid"):
            cands.pop(k)
        cands = {"median": Mis(f"read the line inside the box, the median, instead of "
                               f"{PART_PLACE[ask]}", E(s[2])), **cands}
    pool = list(cands.values())
    choices, latex, reasons, letter = fair_pick(rng, key, pool, num_str, tilt=BOX_TILT,
                                                min_gap=gap)
    figure = boxplot(*[float(v) for v in s], xlabel=ctx["axis"])
    closest = rng.random() < 0.5
    quantity = ctx["quantity"] + ("," if ", in " in ctx["quantity"] else "")
    head = f"The {quantity} in {n} {ctx['things']} is summarized in the box plot above."
    named = (f"the median {ctx['short']}" if ask == "median"
             else f"the {PART_WORD[ask]} of the {ctx.get('plural', ctx['short'])}")
    question = (f"Which of the following is closest to {named}?" if closest
                else f"What is {named}?")
    P = {"kind": "ovd_box_read_alt1", "summary": [float(v) for v in s], "ask": ask}
    rationale = (f"The box plot marks {', '.join(num_str(v) for v in s[:4])} and "
                 f"{num_str(s[4])}, so the {PART_WORD[ask]} is {num_str(q(key))}.")
    return Item(f"ovd.box.{ask}", "reading a box plot", "medium", seed,
                f"{head} {question}", "mcq", key, letter, rationale, choices, reasons,
                latex, figure=figure, params=P)


# ============================================== ovd.mean_totals_alt1 (hard)

# (count, mean, largest believable removed value, whole totals) per story, in
# REMOVE_CONTEXTS order: a basketball game, a company's staff, an orchard
REMOVE_RANGES = [
    {"n": (8, 15), "m1": (6, 18), "cap": 45, "whole": True},
    {"n": (6, 25), "m1": (4, 16), "cap": 42, "whole": False},
    {"n": (6, 25), "m1": (10, 24), "cap": 40, "whole": False},
]

TOTALS_TILT = (6, 1, 1, 1)    # fair_pick weights, measured over seeds 0 to 999


def mean_totals_alt1(rng: random.Random, seed: int) -> Item:
    """The parent ovd.mean_totals: a value removed (multiple choice) or two
    groups combined (grid-in, the parent's own item)."""
    mode = rng.choice(["removed", "combined"])
    if mode == "combined":
        return _rekind(mean_totals(rng, seed, mode="combined"), "ovd_mean_totals_alt1")
    i = rng.randrange(len(REMOVE_CONTEXTS))
    ctx, rg = REMOVE_CONTEXTS[i], REMOVE_RANGES[i]
    n = rng.randint(*rg["n"])
    m1 = F(rng.randint(*rg["m1"])) + F(rng.choice([0, 5]), 10)
    drop = F(rng.randint(1, 6)) / rng.choice([1, 2, 4])
    m2 = m1 - drop
    if 2 * drop > m1:
        raise ItemError("a mean that falls by more than half is not this story")
    key_v = n * m1 - (n - 1) * m2
    if key_v > rg["cap"]:
        raise ItemError("a removed value no reader would believe")
    if rg["whole"] and ((n * m1).denominator != 1 or ((n - 1) * m2).denominator != 1):
        raise ItemError("points scored add up to whole numbers")
    key = E(clean(key_v))
    pool = [
        Mis("reported how far the mean fell, not the value that was taken away",
            E(m1 - m2)),
        Mis("multiplied the fall in the mean by one less than the original count",
            E((n - 1) * (m1 - m2))),
        Mis(f"subtracted {n} times the new mean instead of {n - 1} times",
            E(n * m1 - n * m2)),
        Mis("swapped the two counts, using one fewer for the original group",
            E((n - 1) * m1 - n * m2)),
        Mis("reported the original mean", E(m1)),
        Mis("reported the new mean", E(m2)),
        Mis("added the two means", E(m1 + m2)),
        Mis(f"found the total of all {n} values and stopped", E(n * m1)),
        Mis(f"found the total of the {n - 1} values that remain instead of the one "
            f"taken away", E((n - 1) * m2)),
    ]
    choices, latex, reasons, letter = fair_pick(rng, key, pool, num_str, tilt=TOTALS_TILT)
    fill = {"n": n, "k": n - 1, "m1": num_str(m1), "m2": num_str(m2)}
    stem = (ctx["opening"].format(**fill) + " " + ctx["change"].format(**fill) + " "
            + ctx["ask"].format(**fill))
    P = {"kind": "ovd_mean_totals_alt1", "mode": "removed", "n": int(n),
         "m1": float(m1), "m2": float(m2)}
    rationale = (f"The {n} values total {num_str(n * m1)} and the {n - 1} that remain "
                 f"total {num_str((n - 1) * m2)}, a difference of "
                 f"{num_str(q(key.coef))}.")
    return Item("ovd.mean.removed", "mean and total", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ============================================== ovd.unknown_value_alt1 (medium/hard)

# where the one impossible value sits among the three that work, as the key's
# letter: below them all (A), between the least two (B), between the greatest
# two (C), above them all (D). Weighted towards B because the equal-means frame,
# served as its parent serves it, almost never puts its key at B (measured over
# seeds 0 to 999).
UNKNOWN_PLACES = (1, 6, 3, 1)


def unknown_value_alt1(rng: random.Random, seed: int) -> Item:
    """The parent ovd.unknown_value, its three frames, where the NOT-possible
    value of x is not always the least option.

    In the parent's mean-equals-median frame the impossible value was always a
    little below the three that work, so the key was choice A in every draw of
    that frame (and the template's key was A in 70% of draws). Here it may also
    fall between two of them or above them all; every value other than the
    three that work is impossible, so the mathematics is unchanged.
    """
    mode = rng.choice(["equal_means", "mean_equals_median", "integer_mean"])
    if mode != "mean_equals_median":
        return _rekind(unknown_value(rng, seed, mode=mode), "ovd_unknown_value_alt1")
    base = rng.randint(8, 40)
    values = sorted({base + rng.randint(0, 9) for _ in range(6)})[:4]
    k = sorted(q(v) for v in values)
    if len(k) != 4:
        raise ItemError("this item shows four values and one unknown")
    S = sum(k, F(0))
    low, mid, high = 5 * k[1] - S, S / 4, 5 * k[2] - S
    works = []
    if low <= k[1]:
        works.append((low, f"{num_str(low)} is {'below' if low < k[1] else 'equal to'} "
                           f"{num_str(k[1])}, so the median is {num_str(k[1])}, and "
                           f"the mean is {num_str(k[1])} too"))
    if k[1] <= mid <= k[2]:
        works.append((mid, f"{num_str(mid)} is between {num_str(k[1])} and "
                           f"{num_str(k[2])}, so it is the median itself, and the mean "
                           f"is {num_str(mid)} too"))
    if high >= k[2]:
        works.append((high, f"{num_str(high)} is "
                            f"{'above' if high > k[2] else 'equal to'} {num_str(k[2])}, "
                            f"so the median is {num_str(k[2])}, and the mean is "
                            f"{num_str(k[2])} too"))
    if len(works) < 3 or len({v for v, _ in works}) < 3:
        raise ItemError("this list does not give three separate possible values")
    ok = sorted(v for v, _ in works)
    place = rng.choices(range(4), weights=UNKNOWN_PLACES)[0]
    lo_b = [F(1), ok[0], ok[1], ok[2]][place]
    hi_b = [ok[0], ok[1], ok[2], ok[2] + 10][place]
    whole = [F(v) for v in range(int(lo_b) + 1, int(hi_b) + 1) if lo_b < v < hi_b]
    # never a midpoint of two possible values, and never a number the list
    # already shows (that would single the key out as a repeat)
    whole = [v for v in whole if v not in k
             and all(2 * v != a + b for a, b in itertools.combinations(ok, 2))]
    if place == 0:
        whole = whole[-8:]                      # a little below, as the parent has it
    if place == 3:
        whole = whole[:8]
    if not whole:
        raise ItemError("no whole number fits between these two possible values")
    key = E(rng.choice(whole))
    if any(q(key.coef) == v for v in ok) or key.coef <= 0:
        raise ItemError("the value offered as impossible is in fact possible")
    mistakes = [Mis(f"ruled out x = {num_str(v)}, which works: {why}", E(v))
                for v, why in works]
    stem = (f"{values_line(values)}, x\n"
            "The mean and the median of the five numbers above are equal. Which of the "
            "following is NOT a possible value of x ?")
    P = {"kind": "ovd_unknown_value_alt1", "mode": "mean_equals_median",
         "values": [float(v) for v in k], "wrong": float(key.coef)}
    rationale = (f"x can be {listing([num_str(v) for v in ok])}, depending on where it "
                 f"falls in the order; {num_str(key.coef)} is not one of them.")
    return _num_item(rng, "ovd.unknown.mean_equals_median", "mean and median together",
                     "hard", seed, stem, "mcq", key, mistakes, rationale, P)
