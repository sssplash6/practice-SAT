"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each template here replaces one parent in serving (`satbank/serving.py`,
REPLACED) because the parent's wrong options gave the key away or kept it on
one letter. The parent still generates by (template, seed), so saved questions
regenerate exactly; nothing here edits it. Each sibling draws the parent's own
question (the parent function is called as it is, so the stem, the numbers,
the key, the tier and the format are the parent's) and then replaces only the
three wrong options with named mistakes chosen so that

* no key is the only option of its kind, the midpoint of two options, the hub
  the others are x2, /2, sign or reciprocal of, or the middle of an evenly
  spaced set, and
* the named mistakes sit on both sides of the key, so that over many draws
  every letter is the key about as often.

`ineq.whole_number_bound_easy3_alt1` is the one exception: its parent only
ever divides exactly, which leaves no named mistake below the key, so it draws
its own numbers with the parent's stems and lets the goal fall between two
multiples of the rate, the way the other whole-number-bound items do.

Every pool is named, every name says the mistake that gives its value, and no
list a parent draws from is touched.
"""

from __future__ import annotations

import dataclasses
import math
import random
import re

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from .alts import PAIR_SCENES, SCALE_ALT, pair_max_alt, band_scale_alt
from .bands import SCALE_SCENES, _denom, band_scale
from .bluebook_kinds import KIND_WHO, RATE_GOAL, _draw
from .counting import (BOUND_NAMES, RANGE_SCENES, pair_max, value_in_range,
                       whole_number_bound)
from .kit import MINUS, Q, band, dec, num, sent, text_choices, value_choices

__all__ = ["band_scale_fix", "band_scale_alt_fix", "pair_max_fix",
           "pair_max_alt_fix", "value_in_range_fix", "whole_number_bound_fix",
           "rate_goal_fix"]


# ---------------------------------------------------- choosing three values

SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10),
          Q(1, 100), Q(-1), Q(-2), Q(-1, 2))


def _related(a: Q, b: Q) -> bool:
    if a == 0 or b == 0:
        return False
    return (b / a in SIMPLE or a * b in (1, -1) or b == a * a or a == b * b)


def gives_away(key: Q, wrong: list) -> str | None:
    """What a test-wise student could find the key by, or None."""
    vals = [key] + list(wrong)
    s = sorted(vals)
    gaps = [s[i + 1] - s[i] for i in range(3)]
    if gaps[0] > 0 and gaps[0] == gaps[1] == gaps[2] and key in (s[1], s[2]):
        return "evenly spaced with the key in the middle"
    for i in range(3):
        for j in range(i + 1, 3):
            if wrong[i] + wrong[j] == 2 * key:
                return "the key is the midpoint of two options"
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a)
             for a in range(4)]
    top = max(edges)
    if top >= 2 and edges.count(top) == 1 and edges[0] == top:
        return "the others are simple multiples of the key"
    if key > 0 and (all(w >= 10 * key for w in wrong) or
                    all(0 <= w * 10 <= key for w in wrong)):
        return "the key is the only option of its size"
    spread = max(wrong) - min(wrong)
    if spread > 0 and min(abs(key - w) for w in wrong) >= 3 * spread:
        return "the key sits far from the other three"
    return None


def _clean(cands, key: Q, least=1) -> list:
    """(value, name) pairs: whole-valued where the key is, distinct, not the
    key, and at least `least`; the first name for a value wins."""
    out, seen = [], {key}
    for v, why in cands:
        if v is None:
            continue
        v = Q(v)
        if v in seen or (least is not None and v < least):
            continue
        seen.add(v)
        out.append((v, why))
    return out


def spread_pick(key, cands, rng: random.Random, weights=(1, 1, 1, 1),
                least=1, tries=16) -> list[Mis]:
    """Three named mistakes, b of them below the key.

    b is drawn among the counts the pool can fill, by `weights`, so that the
    key's letter (the options are printed in ascending order) follows from the
    mistakes shown rather than from where a template happens to put them."""
    key = Q(key)
    cands = _clean(cands, key, least)
    below = [c for c in cands if c[0] < key]
    above = [c for c in cands if c[0] > key]
    feasible = [b for b in range(4) if b <= len(below) and 3 - b <= len(above)]
    if not feasible:
        raise ItemError("too few named mistakes for three wrong options")
    for _ in range(tries):
        b = rng.choices(feasible, weights=[weights[x] for x in feasible])[0]
        pick = rng.sample(below, b) + rng.sample(above, 3 - b)
        if gives_away(key, [v for v, _ in pick]) is None:
            return [Mis(why, E(v)) for v, why in pick]
    raise ItemError("every choice of three named mistakes gives the key away")


def _relabel(it: Item, name: str, kind: str, **changes) -> Item:
    params = dict(it.params, kind=kind)
    params.update(changes.pop("params", {}))
    return dataclasses.replace(it, template=name, params=params, **changes)


def _numeric(it: Item, name: str, kind: str, picked: list[Mis],
             rng: random.Random, fmt_value=None, params=None) -> Item:
    ch, tex, wh, letter = value_choices(it.key, picked, rng,
                                        fmt_value=fmt_value)
    return _relabel(it, name, kind, choices=ch, reasons=wh, latex_choices=tex,
                    answer=letter, params=params or {})


# --------------------------------------- ineq.band_scale_alt2 and _alt3

# what the range in the stem measures, for the student who scales x along
# with it as if x were that quantity
RANGE_IS = {
    "granite": "volume of the slab", "whale": "distance for one day",
    "seawater": "volume of the sample", "florist": "number of hours",
    "train": "time the trip takes", "water": "number of cups for one day",
    "hens": "number of eggs for one week", "cyclist": "distance for one day",
}


def _band_options(it: Item, scene: str, rng: random.Random) -> Item | None:
    """New wrong options for a product band; None for a divided band, whose
    options the trap review left as they are."""
    p = it.params
    if p["shape"] != "product":
        return None
    lo, hi, rate = Q(*p["lo"]), Q(*p["hi"]), Q(*p["rate"])
    var, op, decimal = p["var"], p["op"], p["decimal"]
    show = dec if decimal else num
    r = show(rate)

    def prod(v) -> str:
        return (f"{r}({show(v)})" if p["order"] == "rate_first"
                else f"({show(v)})({r})")

    def plus(v) -> str:
        return (f"{r} + {show(v)}" if p["order"] == "rate_first"
                else f"{show(v)} + {r}")

    key = band(prod(lo), op, var, op, prod(hi))
    scaled = f"{r}{var}"
    pool = {
        "all_parts": Mis(f"multiplied all three parts by {r}, {var} included, "
                         f"as if {var} were the {RANGE_IS[scene]}",
                         band(prod(lo), op, scaled, op, prod(hi))),
        "reversed": Mis(f"turned the two ends round, as if multiplying by {r} "
                        f"reversed the inequality",
                        band(prod(hi), op, var, op, prod(lo))),
        "add": Mis("added the two quantities instead of multiplying them",
                   band(plus(lo), op, var, op, plus(hi))),
        "subtract": Mis("subtracted the two quantities instead of multiplying "
                        "them", band(f"{r} {MINUS} {show(hi)}", op, var, op,
                                     f"{r} {MINUS} {show(lo)}")),
        "divide": Mis("divided by the quantity that should have been "
                      "multiplied, which also turns the two ends round",
                      band(f"{r}/{_denom(show(hi))}", op, var, op,
                           f"{r}/{_denom(show(lo))}")),
        "band_on_total": Mis(f"multiplied {var} by {r} instead of multiplying "
                             f"the two ends of the range by {r}",
                             band(show(lo), op, scaled, op, show(hi))),
    }
    # the key prints as a product; so does at least one wrong option, so the
    # key is never the only product on the page
    first = rng.choice(["all_parts", "reversed"])
    rest = [k for k in pool if k != first]
    rng.shuffle(rest)
    ch, why, letter = text_choices(key, [pool[first]] + [pool[k] for k in rest],
                                   rng)
    return dict(choices=ch, reasons=why, answer=letter, latex_choices=list(ch))


def band_scale_fix(rng: random.Random, seed: int, *, scene=None, **kw) -> Item:
    """ineq.band_scale with a second product among the options (parent:
    band_scale, whose key was the only product printed)."""
    scene = scene or rng.choice(list(SCALE_SCENES))
    it = band_scale(rng, seed, scene=scene, **kw)
    new = _band_options(it, scene, rng) or {}
    return _relabel(it, "ineq.band_scale_alt2", "ineq_band_scale_alt2", **new)


def band_scale_alt_fix(rng: random.Random, seed: int, *, scene=None,
                       **kw) -> Item:
    """ineq.band_scale_alt1 with a second product among the options (parent:
    band_scale_alt1)."""
    scene = scene or rng.choice(list(SCALE_ALT))
    it = band_scale_alt(rng, seed, scene=scene, **kw)
    new = _band_options(it, scene, rng) or {}
    return _relabel(it, "ineq.band_scale_alt3", "ineq_band_scale_alt3", **new)


# ----------------------------------------- ineq.pair_max_alt2 and _alt3

# the smaller kind, by scene, for the student who answers with the wrong count
SMALLS = {"elevator": "lighter crates", "calculators": "basic calculators",
          "quiz": "multiple-choice questions", "fruit": "clementines",
          "orchard": "peach trees", "gallery": "small paintings",
          "camera": "photos", "sprints": "shorter sprints",
          "candles": "small candles"}


def _pair_pool(w1: Q, w2: Q, least: int, cap: Q, key: int, words: dict) -> list:
    """Named counts for "at least `least` items, at most `cap` in all, the most
    of the larger kind"."""
    edge = (cap - w1 * least) / (w2 - w1)
    left = cap - w1 * least
    bigs, smalls, lim = words["bigs"], words["smalls"], words["lim"]
    bigamt, amts, things = words["bigamt"], words["amts"], words["things"]
    out = []
    if edge.denominator != 1:
        out.append((math.ceil(edge), f"rounded the number of {bigs} up instead "
                                     f"of down"))
    else:
        out.append((key - 1, f"kept the total strictly under the {lim} "
                             f"instead of allowing it to equal the {lim}"))
    out += [
        (math.floor(left / w2), f"divided what was left of the {lim} by the "
                                f"{bigamt} rather than by the difference "
                                f"between the two {amts}"),
        (math.floor(cap / w2), f"divided the whole {lim} by the {bigamt} and "
                               f"ignored the least number of {things}"),
        (math.floor(cap / (w2 - w1)), f"divided the whole {lim} by the "
                                      f"difference between the two {amts}, "
                                      f"leaving out the {num(least)} {things} "
                                      f"that must be included"),
        (least - key, f"gave the number of {smalls} in that selection rather "
                      f"than the number of {bigs}"),
        (math.floor(left / (w1 + w2)), f"divided what was left of the {lim} by "
                                       f"the sum of the two {amts} instead of "
                                       f"their difference"),
    ]
    return out


PAIR_WEIGHTS = (1.2, 1, 1, 2.5)


def pair_max_fix(rng: random.Random, seed: int, *, thing="packages",
                 unit="pound", **kw) -> Item:
    """The most of the heavier package (parent: pair_max, whose key sat
    between key - 1 and key + 1 on B or C)."""
    it = pair_max(rng, seed, thing=thing, unit=unit, **kw)
    p = it.params
    w1, w2, cap = Q(*p["w1"]), Q(*p["w2"]), Q(*p["cap"])
    least, key = int(p["least"]), int(it.key.coef)
    words = dict(bigs=f"{num(w2)}-{unit} {thing}",
                 smalls=f"{num(w1)}-{unit} {thing}",
                 lim=f"{num(cap)}-{unit} limit",
                 bigamt=f"weight of one {num(w2)}-{unit} {thing.rstrip('s')}",
                 amts="weights", things=thing)
    picked = spread_pick(key, _pair_pool(w1, w2, least, cap, key, words), rng,
                         PAIR_WEIGHTS)
    return _numeric(it, "ineq.pair_max_alt2", "ineq_pair_max_alt2", picked, rng)


def pair_max_alt_fix(rng: random.Random, seed: int, *, scene=None, fmt=None,
                     **kw) -> Item:
    """The most of the larger kind, in pair_max_alt1's situations (parent:
    pair_max_alt1, whose key was always B or C)."""
    scene = scene or rng.choice(list(PAIR_SCENES))
    d = PAIR_SCENES[scene]
    it = pair_max_alt(rng, seed, scene=scene, fmt=fmt, **kw)
    p = it.params
    w1, w2, cap = Q(*p["w1"]), Q(*p["w2"]), Q(*p["cap"])
    least, key = int(p["least"]), int(it.key.coef)
    words = dict(bigs=d["bigs"], smalls=SMALLS[scene], lim=d["lim"],
                 bigamt=d["bigamt"], amts=d["amts"], things=d["things"])
    cands = _pair_pool(w1, w2, least, cap, key, words)
    if it.fmt == "spr":
        named = [Mis(why, E(v)) for v, why in _clean(cands, Q(key))]
        return _relabel(it, "ineq.pair_max_alt3", "ineq_pair_max_alt3",
                        spr_mistakes=gridin_mistakes(it.key, named))
    picked = spread_pick(key, cands, rng, PAIR_WEIGHTS)
    return _numeric(it, "ineq.pair_max_alt3", "ineq_pair_max_alt3", picked, rng)


# ----------------------------------------------- ineq.value_in_range_alt1

def _one_end(v: Q, lo: Q, hi: Q, show, unit: str) -> str:
    if v < lo:
        return (f"checked only that {show(v)}{unit} is at most the upper end, "
                f"{show(hi)}{unit}, and not that it reaches the lower end, "
                f"{show(lo)}{unit}")
    return (f"checked only that {show(v)}{unit} is at least the lower end, "
            f"{show(lo)}{unit}, and not that it stays within the upper end, "
            f"{show(hi)}{unit}")


RANGE_WEIGHTS = (8, 1, 1, 2)
# the official items' own numbers (sources.py 1.3 and 1.5): a practice draw
# must not reprint an official question
OFFICIAL_RANGES = {("trays", Q(50), Q(60), 4), ("body", Q(489, 5), Q(99), 1)}


def value_in_range_fix(rng: random.Random, seed: int, *, scene=None,
                       **kw) -> Item:
    """A value a range allows (parent: value_in_range, whose key was always B
    or C, and whose tray totals were evenly spaced round the key)."""
    scene = scene or rng.choice(list(RANGE_SCENES))
    d = RANGE_SCENES[scene]
    it = value_in_range(rng, seed, scene=scene, **kw)
    p = it.params
    lo, hi, n = Q(*p["lo"]), Q(*p["hi"]), int(p["n"])
    if (scene, lo, hi, n) in OFFICIAL_RANGES:
        raise ItemError("these are an official item's own numbers")
    key = Q(it.key.coef)
    unit = d.get("unit", "")
    if d["style"] == "count":
        b_lo, b_hi = n * lo, n * hi
        cands = [
            (hi, f"gave the most one tray can hold, {num(hi)}, instead of a "
                 f"total for {num(n)} trays"),
            (lo, f"gave the fewest one tray can hold, {num(lo)}, instead of a "
                 f"total for {num(n)} trays"),
            (n + hi, f"added the number of trays to the most one tray can "
                     f"hold, {num(n)} + {num(hi)}, instead of multiplying"),
            (n + lo, f"added the number of trays to the fewest one tray can "
                     f"hold, {num(n)} + {num(lo)}, instead of multiplying"),
            (lo * hi, f"multiplied the fewest and the most one tray can hold, "
                      f"{num(lo)} × {num(hi)}"),
            (n * (hi - lo), f"multiplied the number of trays by the difference "
                            f"between the most and the fewest, {num(n)} × "
                            f"{num(hi - lo)}"),
            (n * (lo + hi), f"multiplied the number of trays by the sum of the "
                            f"fewest and the most, {num(n)} × {num(lo + hi)}"),
        ]
        cands = [(v, w) for v, w in cands if not b_lo <= v <= b_hi]
        fmt_v = lambda x: num(x.coef)                                # noqa: E731
    else:
        # a reading outside the range passes one of its two ends; the slip is
        # checking only that end. Offsets are tenths of a degree, as printed.
        offs = rng.sample(range(1, 16), 6)
        cands = [(lo - Q(o, 10), None) for o in offs[:3]] + \
                [(hi + Q(o, 10), None) for o in offs[3:]]
        cands = [(v, _one_end(v, lo, hi, dec, unit)) for v, _ in cands]
        fmt_v = lambda x: dec(x.coef) + unit                         # noqa: E731
    picked = spread_pick(key, cands, rng, RANGE_WEIGHTS)
    ch, tex, wh, letter = value_choices(E(key), picked, rng, fmt_value=fmt_v)
    shown = {fmt_v(E(v)): v for v in [key] + [Q(m.value.coef) for m in picked]}
    params = {"opts": [[c, [shown[c].numerator, shown[c].denominator]]
                       for c in ch]}
    lead = it.rationale.split(", and ")[0]
    rationale = (f"{lead}, and {ch['ABCD'.index(letter)]} is the only one of "
                 f"the four printed values in that range.")
    return _relabel(it, "ineq.value_in_range_alt1", "ineq_value_in_range_alt1",
                    choices=ch, reasons=wh, latex_choices=tex, answer=letter,
                    rationale=rationale, params=params)


# ------------------------------------------ ineq.whole_number_bound_alt1

FIXED = {"trailer": "the trailer's weight", "venue": "the onetime fee",
         "rental": "the fixed charge"}
UNITS = {"trailer": "boxes", "venue": "attendees", "rental": "hours",
         "ohm": "batteries", "packages": "packages", "transit": "trips"}
EVERY = {"trailer": "added the trailer's weight to the weight of every box",
         "venue": "charged the onetime fee again for every attendee",
         "rental": "charged the fixed charge again for every hour"}
PER = {"trailer": "the weight of one box", "venue": "the price per attendee",
       "rental": "the hourly price"}
FARM = re.compile(r"earned \$(\d+) per hour for the first (\d+) hours")
BOUND_WEIGHTS = {"shortfall": (0.6, 1, 1, 1), "trailer": (0.3, 1, 3, 3),
                 "farm": (0.3, 1, 2, 4)}


def _round(v: Q, how: str) -> int:
    return math.floor(v) if how == "down" else math.ceil(v)


def _bound_pool(scene: str, it: Item) -> list:
    p = it.params
    fee, rate = Q(*p["fee"]), Q(*p["rate"])
    limit, scale = Q(*p["limit"]), Q(*p["scale"])
    op, want = p["op"], p["want"]
    key = int(it.key.coef)
    edge = (limit / scale - fee) / rate
    exact = edge.denominator == 1
    units = UNITS.get(scene, "units")
    out = []
    if want == "greatest":
        if not exact:
            out.append((math.ceil(edge), "rounded the quotient up instead of "
                                         "down"))
        if fee:
            fixed = FIXED.get(scene, "the fixed amount")
            out += [
                (math.floor(limit / rate), f"left {fixed} out of the total"),
                (math.ceil(limit / rate), f"left {fixed} out and rounded up"),
                (math.floor((limit + fee) / rate),
                 f"added {fixed} to the limit instead of subtracting it"),
                (math.floor(limit / (rate + fee)),
                 EVERY.get(scene, f"added {fixed} to every unit")),
                (math.floor((limit - fee) / fee),
                 f"divided what was left by {fixed} instead of by "
                 f"{PER.get(scene, 'the rate')}"),
            ]
            whole = math.floor(limit / rate) - math.ceil(fee / rate)
            if whole == key - 1:
                out.append((whole, f"turned {fixed} into a whole number of "
                                   f"{units}, rounding up, before subtracting "
                                   f"it"))
        return out
    if scene == "shortfall":
        return [(limit, "used the whole requirement without subtracting the "
                        "hours already logged"),
                (limit + fee, "added the two given amounts instead of "
                              "subtracting them"),
                (fee, "gave the hours already logged rather than the hours "
                      "still needed"),
                (key + 1, f"read \"at least {num(limit)} hours\" as \"more than "
                          f"{num(limit)} hours\"")]
    if scene == "farm":
        m = FARM.search(it.stem)
        first_rate, first_hours = Q(m.group(1)), Q(m.group(2))
        target = limit / scale
        twice = target / (scale * rate)
        times = (limit * scale - fee) / rate
        down = lambda v: "" if v.denominator == 1 else ", then rounded down"  # noqa: E731
        pct = num(scale * 100)
        out = [
            (math.floor(times), "multiplied the target by the savings fraction "
                                "instead of dividing by it" + down(times)),
            (math.ceil((limit - fee) / rate), f"treated all the earnings as "
                                              f"saved, leaving out the {pct}% "
                                              f"savings rate"),
            (math.ceil(target / rate - first_hours),
             f"subtracted the {num(first_hours)} hours already worked instead "
             f"of the ${num(fee)} they earned"),
            (math.ceil(target / first_rate),
             "used the first block's hourly rate for the whole week and left "
             "out the money already earned"),
            (math.ceil(target / rate), "left out the money already earned"),
            (math.floor(twice), "applied the savings fraction twice, once to "
                                "the target and once to the hourly pay, and "
                                "left out the money already earned"
                                + down(twice)),
            (math.ceil((target - fee) / first_rate),
             f"paid the rest of the week at the first rate, ${num(first_rate)}, "
             f"instead of the raised rate, ${num(rate)}"),
        ]
        if not exact:
            out.append((math.floor(edge), "rounded the number of hours down "
                                          "instead of up"))
        return out
    # the grid-in situations, when an option set is asked for
    if not exact:
        out.append((math.floor(edge), "rounded the quotient down instead of "
                                      "up"))
    elif op == ">":
        out.append((edge, "counted the break-even number, where the two costs "
                          "are equal"))
    if scene == "packages":
        out += [(limit, f"gave the number of items needed rather than the "
                        f"number of {units}"),
                (limit - rate, "subtracted the package size from the number "
                               "needed instead of dividing"),
                (limit * rate, "multiplied by the package size instead of "
                               "dividing")]
    return out


def whole_number_bound_fix(rng: random.Random, seed: int, *, scene=None,
                           fmt=None, **kw) -> Item:
    """fee + rate·n against a limit, answered by a whole number (parent:
    whole_number_bound, whose option sets put the key on B)."""
    scene = scene or rng.choice(BOUND_NAMES)
    it = whole_number_bound(rng, seed, scene=scene, fmt=fmt, **kw)
    name, kind = "ineq.whole_number_bound_alt1", "ineq_whole_bound_alt1"
    if it.fmt == "spr":
        return _relabel(it, name, kind)
    picked = spread_pick(int(it.key.coef), _bound_pool(scene, it), rng,
                         BOUND_WEIGHTS.get(scene, (1, 1, 1, 1)))
    return _numeric(it, name, kind, picked, rng)


# ------------------------------------ ineq.whole_number_bound_easy3_alt1

# The parent's situations and stems; the counts reach past the rate in the
# situations where a long stretch is natural, and the goal need not be a whole
# multiple of the rate.
RATE_GOAL_ALT = {
    "hike": dict(rate=(3, 6), times=(3, 10)),
    "bakery": dict(rate=(12, 40, 2), times=(3, 10)),
    "pump": dict(rate=(5, 25, 5), times=(6, 40)),
    "savings": dict(rate=(5, 30, 5), times=(6, 40)),
    "packing": dict(rate=(20, 80, 5), times=(3, 9)),
    "printer": dict(rate=(20, 60, 5), times=(4, 15)),
    "swim": dict(rate=(20, 40, 2), times=(2, 6)),
}
GOAL_WEIGHTS = (1, 0.75, 3, 8)


def rate_goal_fix(rng: random.Random, seed: int, *, scene=None, rate=None,
                  goal=None, who=None) -> Item:
    """rate·t ≥ goal, the least whole t (parent: whole_number_bound_easy3,
    whose four wrong options were all above the key)."""
    scene = scene or rng.choice(list(RATE_GOAL_ALT))
    d, base = RATE_GOAL_ALT[scene], RATE_GOAL[scene]
    rate = int(rate if rate is not None else _draw(rng, d["rate"]))
    if goal is None:
        whole = _draw(rng, d["times"])
        # the goal falls between two multiples of the rate
        goal = rate * whole + rng.randint(1, rate - 1)
    goal = int(goal)
    count = -(-goal // rate)
    if count < 2:
        raise ItemError("the time has to be more than one unit")
    unit = base["unit"]
    rest = goal % rate
    cands = [
        (rate, "gave the rate itself rather than the time it takes"),
        (goal - rate, "subtracted the rate from the goal instead of dividing"),
        (goal, "gave the goal itself rather than the time needed to reach it"),
        (goal * rate, "multiplied the goal by the rate instead of dividing"),
    ]
    if rest:
        cands += [(goal // rate, f"rounded {num(goal)} ÷ {num(rate)} down "
                                 f"instead of up"),
                  (rest, f"gave the remainder of {num(goal)} ÷ {num(rate)} "
                         f"rather than the number of {unit}")]
    else:
        cands.append((count + 1, "read \"at least\" as \"more than\" and "
                                 f"added one more {unit[:-1]}"))
    key = E(count)
    picked = spread_pick(count, cands, rng, GOAL_WEIGHTS)
    who = who or rng.choice(KIND_WHO)
    stem = sent(base["stem"].format(rate=num(rate), goal=num(goal), who=who))
    if rest:
        # time is continuous: with a goal between two multiples of the rate the
        # least time is a fraction, so the question has to ask for whole units
        stem = re.sub(r"\b(minimum|least) number of ", r"\1 whole number of ",
                      stem, count=1)
    rationale = (f"The time t has to satisfy {num(rate)}t ≥ {num(goal)}, so "
                 f"t ≥ {num(goal)}/{num(rate)}"
                 + ("" if not rest else f", which is between {num(count - 1)} "
                                        f"and {num(count)}")
                 + f". The minimum whole number is {num(count)} {unit}.")
    P = {"kind": "ineq_easy_rate_goal_alt1", "rate": rate, "goal": goal,
         "scene": scene}
    ch, tex, wh, letter = value_choices(key, picked, rng)
    return Item("ineq.whole_number_bound_easy3_alt1", "a whole-number bound",
                "easy", seed, stem, "mcq", key, letter, rationale, ch, wh, tex,
                params=P)
