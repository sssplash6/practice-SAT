"""Scenario-driven sibling, task 3 wave 2 (spec/meeting-2026-12-07/scenarios/WAVE2.md): the served parent's
mathematics and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  rr.rate_product_alt2   a rate multiplied by an amount, with one unit conversion; rate cases.
                           convert   (easy, MCQ and grid-in) the parent's "recipe" frame: rate times amount, then
                                     the result carried to a larger unit the stem states (16 ounces in a pound
                                     there; 1,000 milliliters in a liter, 12 inches in a foot, 1,000 megabytes in
                                     a gigabyte here; not paint coverage in square yards, which nobody uses and
                                     whose few whole-hundredth draws repeated within 40 seeds).
                           long_run  (hard, MCQ and grid-in) the parent's "power_hours" frame: a rate run for a
                                     stated time in the next larger time unit, so the time is converted before
                                     it multiplies (60 minutes in an hour, 60 seconds in a minute). Multiple
                                     choice runs only half times (1.5 hours): only they have honest slips above
                                     the key (1.5 hours read as 150 minutes, or as 1 hour 50 minutes).
                         Parent rr.rate_product (families/rates.py), REPLACED in serving by the corrected sibling
                         rr.rate_product_alt1 (families/traps.py), whose named mistakes (the rate alone, the time
                         divided where it multiplies, stopped before converting, the conversion the wrong way,
                         the two numbers added) and two-sided key placement (`traps._choose`) this keeps. The
                         parent's third frame (a density times a price, medium) needs two rates of one situation,
                         which no structure gives; it is 5% of the parent's draws and none of the 18 seeds
                         serving surveys, so it stays with the parent.

params carry `case` and every number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random

from ....item import ItemError
from ....scenarios import draw, fill, pick, units
from ..values import Q, dec, mcq, places_needed, spr
from .traps import _choose

__all__ = ["rate_product_alt2"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped

# the larger unit a result is carried to, and how many of the case's unit make one
BIGGER = {"milliliter": ("liter", 1000), "inch": ("foot", 12),
          "megabyte": ("gigabyte", 1000)}
# the wrong factor a student reaches for (the parent's "divided by 12 rather than by 16"), and why
SLIP = {"milliliter": (100, "used 100 milliliters in a liter, as for centimeters in a meter"),
        "inch": (10, "used 10 inches in a foot, as though the units were metric"),
        "megabyte": (100, "used 100 megabytes in a gigabyte instead of 1,000")}
# the larger time unit a run is stated in, and how many of the rate's time unit make one
LONGER = {"minute": ("hour", 60), "second": ("minute", 60)}
# frame and format are fixed by the seed, in a cycle of ten, so a refused draw (the convert frame refuses about
# three in four: a key of whole hundredths, 1 or more) never moves the mix and any ten seeds make every
# (difficulty, format) the parent makes: long_run (hard) on 4 of 10, grid-in on 3 of 10, hard grid-in on 1.
# The multiple-choice key letters need both frames (only convert puts the key on A, only long_run on D).
LONG_SLOTS = (0, 3, 6, 8)
SPR_SLOTS = (1, 6, 9)
KEY_WEIGHTS = (3, 1, 1, 5)


def _conv_ok(case) -> bool:
    y = case.roles["y"].unit
    return (case.roles["rate"].unit == y and y in BIGGER and f"in {units.unit(y).many}" in case.text["y_def"]
            and "{" not in case.text["x_def"] + case.text["y_def"])


def _long_ok(case) -> bool:
    r, x = case.roles["rate"], case.roles["x"]
    return (r.per in LONGER and x.unit == r.per and r.unit != "dollar" and Q(str(x.hi)) >= LONGER[r.per][1]
            and "{" not in case.text["y_def"])


def _n(v) -> str:
    return dec(v, places_needed(v, 3))


def _convert(rng, case):
    r, x = draw(rng, case, "rate"), draw(rng, case, "x")
    u = units.unit(case.roles["y"].unit)
    bname, F = BIGGER[u.one]
    big = units.unit(bname)
    amount = r * x
    lo, hi = case.limits.get("y", (0, 10 ** 9))
    if not Q(str(lo)) <= amount <= Q(str(hi)):
        raise ItemError("the amount is outside what this situation holds")
    key = amount / F
    if key < 1 or (key * 100).denominator != 1:
        raise ItemError(f"the amount does not come to a whole number of hundredths of a {big.one}, 1 or more")
    ydef = case.text["y_def"].replace(f"in {u.many}", f"in {big.many}")
    stem = (f"{fill(case, 'setup', {'rate': r})} If {case.text['x_def']} is {_n(x)}, what is {ydef} "
            f"(1 {big.one} = {units.number(F)} {u.many})?")
    mistakes = [
        (f"found the {big.many} per {units.unit(case.roles['rate'].per).one} and stopped, never multiplying by "
         f"the {_n(x)}", r / F),
        (f"divided the {_n(x)} by {units.number(F)}, never using the rate of {_n(r)}", x / F),
        (SLIP[u.one][1], amount / SLIP[u.one][0]),
        ("added the two given numbers" if r + x <= 60 * key else None, r + x if r + x <= 60 * key else None),
        (f"stopped at the {u.many} and never divided by the {units.number(F)} {u.many} in a {big.one}", amount),
        # the conversion the wrong way: offered only for a small factor, as the parent's 16 (a factor of 1,000
        # the wrong way prints a number nobody would weigh)
        (f"multiplied by {units.number(F)} where the {u.many} had to be divided by it" if F <= 16 else None,
         amount * F if F <= 16 else None),
    ]
    rationale = (f"At {_n(r)} for each of the {_n(x)}, the amount is {_n(r)} × {_n(x)} = {_n(amount)} {u.many}, "
                 f"and each {big.one} is {units.number(F)} {u.many}, so it is divided by {units.number(F)}: "
                 f"{_n(key)} {big.many}.")
    P = {"frame": "convert", "rate": [r.numerator, r.denominator], "x": [x.numerator, x.denominator], "factor": F}
    return "easy", "a rate with a unit conversion", stem, key, mistakes, rationale, P


def _long_run(rng, case, halves=False):
    r = draw(rng, case, "rate")
    xr = case.roles["x"]
    lname, F = LONGER[case.roles["rate"].per]
    small = units.unit(case.roles["rate"].per)
    longs = [t for t in (Q(3, 2), Q(2), Q(5, 2), Q(3), Q(4), Q(5))
             if Q(str(xr.lo)) <= t * F <= Q(str(xr.hi)) and (t.denominator == 2 or not halves)]
    if not longs:
        raise ItemError("no run in the larger time unit fits this situation")
    t = longs[rng.randrange(len(longs))]
    key = r * t * F
    lo, hi = case.limits.get("y", (0, 10 ** 9))
    if not Q(str(lo)) <= key <= Q(str(hi)):
        raise ItemError("the amount is outside what this situation holds")
    if key.denominator != 1:
        raise ItemError("the amount should be a whole number")
    T = units.qty(t, lname)
    stem = (f"{fill(case, 'setup', {'rate': r})} At this rate, what is {case.text['y_def']} in {T} "
            f"(1 {lname} = {F} {small.many})?")
    half = t.denominator == 2
    mistakes = [
        (f"gave the rate itself, never multiplying by the {T} it ran for", r),
        (f"divided by the {T} where the time multiplies", r / t),
        (f"multiplied by the {T} but never converted the {lname}s to {small.many}", r * t),
        (f"divided by {F} where the {lname}s had to be multiplied by it", r * t / F),
        (f"left out the half {lname} and used only {units.qty(int(t), lname)}" if half else None,
         r * int(t) * F if half else None),
        # above the key: a half time read as a decimal (1.5 hours as 150 minutes, or as 1 hour 50 minutes); a
        # whole time has no honest slip above the key, so multiple choice draws only half times (`halves`)
        (f"read {T} as {units.number(t * 100)} {small.many}, as though the time were a decimal" if half else None,
         r * t * 100 if half else None),
        (f"read {T} as {int(t)} {lname}{'s' if int(t) != 1 else ''} 50 {small.many}" if half else None,
         r * (int(t) * F + 50) if half else None),
    ]
    rationale = (f"Each {lname} is {F} {small.many}, so {T} is {_n(t * F)} {small.many}, and at {_n(r)} each "
                 f"{small.one} the amount is {_n(r)} × {_n(t * F)} = {_n(key)}.")
    P = {"frame": "long_run", "rate": [r.numerator, r.denominator], "x": [t.numerator, t.denominator], "factor": F}
    return "hard", "multiplying a rate by a time", stem, key, mistakes, rationale, P


def rate_product_alt2(rng: random.Random, seed: int, *, case_id=None, frame=None, fmt=None) -> Item:
    """A rate times an amount with one unit conversion, in a scenario-library situation."""
    frame = frame or ("long_run" if seed % 10 in LONG_SLOTS else "convert")
    fmt = fmt or ("spr" if seed % 10 in SPR_SLOTS else "mcq")
    ok = _long_ok if frame == "long_run" else _conv_ok
    case = pick(rng, "rate", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))
    if frame == "long_run":
        tier, skill, stem, key, mistakes, rationale, P = _long_run(rng, case, halves=fmt == "mcq")
    else:
        tier, skill, stem, key, mistakes, rationale, P = _convert(rng, case)
    mistakes = [(why, v) for why, v in mistakes if why is not None and v is not None]
    P.update({"kind": "rr_rate_product_alt2", "case": case.id})
    name = "rr.rate_product_alt2"
    if fmt == "spr":
        if len(dec(key, places_needed(key, 3)).replace(",", "")) > 5:
            raise ItemError("the answer does not fit the grid")
        return spr(name, skill, tier, seed, stem, key, rationale, mistakes=mistakes, params=P)
    # a key above every slip is a giveaway unless a near slip sits under it, which only a half time has
    picked = _choose(key, mistakes, rng, KEY_WEIGHTS, 3)
    return mcq(name, skill, tier, seed, stem, key, picked, rng, rationale, params=P)
