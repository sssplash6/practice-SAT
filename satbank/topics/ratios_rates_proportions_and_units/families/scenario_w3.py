"""Scenario-driven siblings, task 3 wave 3, group W3d (spec/meeting-2026-12-07/scenarios/WAVE3.md): the parent's
mathematics, tiers, formats and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  rr.convert_alt2        one stated conversion factor, applied the way the question asks (parent units.py
                         convert, its frames and tiers):
                           easy    a convert case's measurement in the unit the case asks for, the factor stated
                                   (the parent's "bare" and "object" frames); only cases whose factor is a whole
                                   number one way or the other (not 2.54 centimeters to the inch, not a speed in
                                   two units at once);
                           medium  a rate case's rate per unit of time, its amount carried to another unit with
                                   the time unit kept (the parent's "rate" frame: centimeters to millimeters,
                                   gallons to quarts, feet to yards, miles to yards for a speed of 30 miles an
                                   hour or less, milliliters to liters);
                           hard    a convert case's area in square units, with only the length factor stated, so
                                   it applies twice (the parent's "area" frame).
                         MCQ and grid-in. The parent's pools, with its two "used one more or less" slips
                         computed the way the conversion runs (the parent multiplies in both directions), plus
                         "applied the factor twice" (and three times for an area) so a key has named mistakes
                         on both sides; three are chosen by `traps._choose`. The area frame keeps the parent's
                         two square-root slips (official 3.8 prints both), which fall below the key, so the
                         key is not the smallest option on most draws.
  rr.pop_density_alt1    a total over a rate per unit of extent gives the extent (parent units.py pop_density,
                         its "area" ask: people over people per square mile is square miles). Rate cases whose
                         rate is per pound, per gallon, per mile, per square foot ... (not per unit of time:
                         that is a different item, time from a rate). Easy, MCQ and grid-in. The parent's pool
                         and its extras, the "squared the area" slip only where the answer is an area, plus the
                         division turned upside down.

Not written: rr.cube_density (no structure gives a density or a cube: the shape cases are prisms with no
material, and no convert case is a density).

params carry `case` and every number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re

from ....item import ItemError
from ....scenarios import draw, fill, pick, units
from ..values import Q, dec, grid, mcq, places_needed, root, spr
from .traps import _choose

__all__ = ["convert_alt2", "pop_density_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _coin(name: str, seed: int) -> float:
    """The grid-in or multiple-choice draw, from the seed alone, so a thrown-back draw keeps the parent's share."""
    return random.Random(f"{name}#{seed}").random()


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _subj(phrase: str) -> str:
    return phrase + "," if phrase.count(",") % 2 == 1 else phrase


def _n(v) -> str:
    return dec(v, places_needed(v, 4))


def _fits(v) -> bool:
    return len(grid(v).replace("-", "")) <= 5


def _unpadded(key, wrong) -> bool:
    """False when the key alone is whole (or alone is not) and the topic's printer would then pad all four options
    to two or more decimals: "56.00 cups" reads as money (one padded decimal, "17,136.0", is the source's own)."""
    lone = all((v.denominator == 1) != (key.denominator == 1) for v in wrong)
    return not (lone and max(places_needed(v, 3) for v in [key, *wrong]) >= 2)


# ================================================================== rr.convert_alt2

CV_NAME = "rr.convert_alt2"
CV_SPR = 0.3            # the parent's share of grid-ins
# the unit a rate case's amount is carried to, when its rate is in the key unit (the medium frame)
RATE_TO = {"centimeter": "millimeter", "gallon": "quart", "foot": "yard", "mile": "yard",
           "milliliter": "liter"}
# the key's place (0 to 3 wrong answers below it) per frame, measured over seeds 0 to 999
CV_WEIGHTS = {"easy": (4, 2.5, 0.2, 3), "rate": (6, 5, 0.2, 4), "area": (1, 1.5, 1.5, 2)}


def _whole_factor(src: str, dst: str):
    """(op, F, big, small) when one `big` is a whole number F of `small`; None otherwise."""
    try:
        f = units.convert(1, src, dst)
    except ValueError:
        return None
    if f > 1 and f.denominator == 1:
        return "mul", int(f), src, dst
    if f < 1 and f.numerator == 1:
        return "div", f.denominator, dst, src
    return None


def _easy_ok(case) -> bool:
    src, dst = case.roles["amount"].unit, case.extra.get("to_unit", "")
    return (not (src.startswith("square ") and dst.startswith("square ")) and " per " not in src
            and _whole_factor(src, dst) is not None)


def _area_ok(case) -> bool:
    src, dst = case.roles["amount"].unit, case.extra.get("to_unit", "")
    return (src.startswith("square ") and dst.startswith("square ")
            and _whole_factor(src[7:], dst[7:]) is not None)


def _rate_ok(case) -> bool:
    r = case.roles["rate"]
    if r.unit not in RATE_TO or r.per not in ("second", "minute", "hour", "day", "week"):
        return False
    return r.unit != "mile" or Q(str(r.hi)) <= 30


def convert_alt2(rng: random.Random, seed: int, *, case_id=None, frame=None, n=None, fmt=None):
    """rr.convert in a scenario-library situation: one stated factor, applied once, or twice for an area."""
    # the frame, like the format, is fixed by the seed alone (the parent's shares), so a thrown-back draw keeps
    # it and the 18 seeds serving surveys make every (tier, format) the parent makes
    frame = frame or random.Random(f"{CV_NAME}#frame1#{seed}").choices(["easy", "rate", "area"],
                                                                     weights=[8, 3, 1])[0]
    if frame == "rate":
        case = pick(rng, "rate", upto=WAVE, where=lambda c: _rate_ok(c) and (case_id is None or c.id == case_id))
        role = "rate"
        src = case.roles["rate"].unit
        dst = RATE_TO[src]
        power = 1
    else:
        ok = _area_ok if frame == "area" else _easy_ok
        case = pick(rng, "convert", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))
        role = "amount"
        src, dst = case.roles["amount"].unit, case.extra["to_unit"]
        power = 2 if frame == "area" else 1
    op, F, big, small = _whole_factor(src[7:], dst[7:]) if power == 2 else _whole_factor(src, dst)
    n = Q(n) if n is not None else draw(rng, case, role)
    f = F ** power
    key = n * f if op == "mul" else n / f
    if (key * 1000).denominator != 1:
        raise ItemError("the converted measure needs more than three decimals")
    lo, hi = case.limits.get("converted", (0, 10 ** 12))
    if frame != "rate" and not Q(str(lo)) <= key <= Q(str(hi)):
        raise ItemError("the converted measure is outside this situation's limits")
    to_u = units.unit(dst)
    B, S = units.unit(big), units.unit(small)
    said = f"1 {B.one} = {units.number(F)} {S.many}"
    if frame == "rate":
        per = units.unit(case.roles["rate"].per)
        stem = (f"{fill(case, 'setup', {'rate': n})} What is this rate, in {to_u.many} per {per.one} "
                f"({said})?")
        tier, skill = "medium", "converting the units of a rate"
    else:
        setup = fill(case, 'setup', {'amount': n})
        stem = f"{setup} What is {_each(setup, case.text['what'])}, in {to_u.many} ({said})?"
        tier, skill = (("hard", "converting between two units of area") if frame == "area"
                       else ("easy", "converting between two units"))
    whole = n.denominator == 1
    # the difference of the two numbers, offered only within a factor of 100 of the key either way
    diff = abs(n - f) if whole and n != f and key < abs(n - f) * 100 and abs(n - f) < key * 100 else None
    fF = units.number(F)
    if power == 2:
        pool = [
            (f"divided by {fF} once, as though an area converted like a length", n / F),
            (f"multiplied by {units.number(f)} where {units.number(f)} square {S.many} make one square "
             f"{B.one} and so divide", n * f),
            (f"divided by {fF} three times, as though the measure were a volume", n / F ** 3),
            (f"doubled the {fF} instead of squaring it, dividing by {units.number(2 * F)}", n / (2 * F)),
            (f"squared the {units.number(f)} square {S.many} a second time, dividing by {units.number(f * f)}",
             n / (f * f)),
            # the parent's two square-root slips (official 3.8 prints both), rounded to the hundredth as there
            ("took the square root of the area, which gives a side length rather than an area", root(n, 2, 2)),
            ("took the square root of the converted area as well", root(key, 2, 2)),
        ]
    elif op == "mul":
        pool = [
            (f"added the {fF} instead of multiplying by it", n + f),
            (f"used {units.number(F - 1)} {S.many} to the {B.one} rather than {fF}", n * (F - 1) if 2 < F <= 16 else None),
            (f"used {units.number(F + 1)} {S.many} to the {B.one}", n * (F + 1) if F <= 16 else None),
            ("subtracted the two numbers, treating a conversion as a difference", diff),
            (f"multiplied the measure by itself instead of by {fF}", n * n if n != F else None),
            (f"divided by {fF} where each {B.one} is {fF} {S.many} and so multiplies", n / f),
            (f"multiplied by {fF} twice instead of once", n * f * F),
        ]
    else:
        pool = [
            (f"multiplied by {fF} where {fF} {S.many} make one {B.one} and so divide", n * f),
            ("subtracted the two numbers, treating a conversion as a difference", diff),
            (f"divided the {fF} by the measure rather than the measure by the {fF}", f / n),
            (f"divided by {fF} twice over", n / (f * F)),
            (f"used {units.number(F - 1)} {S.many} to the {B.one} rather than {fF}", n / (F - 1) if 2 < F <= 16 else None),
            (f"used {units.number(F + 1)} {S.many} to the {B.one} rather than {fF}", n / (F + 1) if F <= 16 else None),
        ]
    pool = [(why, v) for why, v in pool if v is not None and v > 0 and v != key and (v * 1000).denominator == 1]
    rationale = (f"Each {B.one} is {fF} {S.many}"
                 + (f", so each square {B.one} is {fF} × {fF} = {units.number(f)} square {S.many}" if power == 2
                    else "")
                 + (f"; the amount in {B.many} multiplies by {units.number(f)}" if op == "mul" else
                    f"; the amount in {S.many} divides by {units.number(f)}")
                 + f": {_n(n)} {'×' if op == 'mul' else '÷'} {units.number(f)} = {_n(key)}.")
    P = {"kind": "rr_convert_alt2", "n": [n.numerator, n.denominator], "factor": F, "op": op, "power": power,
         "frame": frame, "case": case.id}
    fmt = fmt or ("spr" if _coin(CV_NAME, seed) < CV_SPR else "mcq")
    if fmt == "spr":
        if not _fits(key):
            raise ItemError("the converted measure does not fit the grid")
        return spr(CV_NAME, skill, tier, seed, stem, key, rationale, mistakes=pool, params=P)
    # wrong values at no more decimals than the key needs (two at least), so no option prints as 5,750.000
    picked = _choose(key, pool, rng, CV_WEIGHTS[frame], max(2, places_needed(key, 3)), also=_unpadded)
    return mcq(CV_NAME, skill, tier, seed, stem, key, picked, rng, rationale, round_to=Q(1, 1000), params=P)


# =============================================================== rr.pop_density_alt1

PD_NAME = "rr.pop_density_alt1"
PD_SPR = 0.35           # the parent's share of grid-ins
PD_WEIGHTS = (0.8, 0.7, 10, 1.5)  # measured over seeds 0 to 999, with both decimal slips never offered together
TIME = ("second", "minute", "hour", "day", "week", "month", "year")


def _extent_ok(case) -> bool:
    """A rate per unit of extent (per pound, per gallon, per square foot), as a density is per square mile."""
    return case.roles["rate"].per not in TIME and case.roles["x"].lo is not None


def _each(setup: str, what: str) -> str:
    """"trucks whose cargo boxes are 12 feet long ... the length of the cargo box": the setup speaks of many, so
    the question asks about each one."""
    m = re.search(r"\bof the ((?:[a-z-]+ )*([a-z-]+))$", what)
    if m:
        w = m.group(2)
        if re.search(rf"\b{w}e?s\b", setup) and not re.search(rf"\b{w}\b", setup):
            return what[:m.start()] + f"of each {m.group(1)}"
    return what


def _articles(y_def: str, x_def: str) -> tuple[str, str]:
    """The total names the person first, so "the" in the question has an antecedent: "the amount the firm repays
    the employee ... the number of miles an employee drives" swaps to "an employee ... the employee"."""
    for m in re.finditer(r"\b(an?) ([a-z]+)\b", x_def):
        art, w = m.groups()
        if re.search(rf"\bthe {w}\b", y_def):
            y_def = re.sub(rf"\bthe {w}\b", f"{art} {w}", y_def, count=1)
            x_def = re.sub(rf"\b{art} {w}\b", f"the {w}", x_def, count=1)
            return y_def, x_def
    # "the cost of the beans ... pounds of beans a customer buys": the customer comes in with the total, "the cost
    # of the beans a customer buys ... pounds of beans the customer buys"
    m = re.search(r"\b([a-z]+) (an?) ([a-z]+) ([a-z].*)$", x_def)
    if m and y_def.endswith(f" {m.group(1)}") and not re.search(rf"\b{m.group(3)}\b", y_def):
        _, art, w, rest = m.groups()
        y_def = f"{y_def} {art} {w} {rest}"
        x_def = x_def[:m.start(2)] + f"the {w} {rest}"
    return y_def, x_def


def _pd_fair(key, wrong) -> bool:
    """`_unpadded`, and not both decimal slips at once: key, key/10 and key/100 make a run the key always tops."""
    return _unpadded(key, wrong) and not (key / 10 in wrong and key / 100 in wrong)


def pop_density_alt1(rng: random.Random, seed: int, *, case_id=None, rate=None, x=None, fmt=None):
    """rr.pop_density (the extent from a total and a rate per unit of it) in a scenario-library situation."""
    case = pick(rng, "rate", upto=WAVE, where=lambda c: _extent_ok(c) and (case_id is None or c.id == case_id))
    r = Q(rate) if rate is not None else draw(rng, case, "rate")
    k = Q(x) if x is not None else draw(rng, case, "x")
    y = r * k
    yu = case.roles["y"].unit
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    if not Q(str(lo)) <= y <= Q(str(hi)):
        raise ItemError("the total is outside what this situation holds")
    if (y * 100).denominator != 1 or (yu == "count" and y.denominator != 1):
        raise ItemError("the total does not print exactly")
    key = k
    if key == r:
        raise ItemError("the answer would be the rate the stem prints")
    if key <= 1:
        raise ItemError("one unit or less: the total is the rate itself, or a part of it")
    y_def, x_def = case.text["y_def"], case.text["x_def"]
    if "{" in y_def + x_def:
        raise ItemError("a definition leans on a value this template does not state")
    # the total as a plain sentence with its unit ("The cost of the cheese is $45.50."), not a defined variable
    # given a value ("If the cost, in dollars, of the cheese is 45.50"): the ", in dollars," aside goes
    y_def = re.sub(r", in [a-z-]+(?: [a-z-]+)*(?:,|$)", "", y_def)
    shown = units.qty(y, yu, None if yu != "dollar" else (0 if y.denominator == 1 else 2))
    y_def, x_def = _articles(y_def, x_def)
    stem = f"{fill(case, 'setup', {'rate': r})} {_cap(_subj(y_def))} is {shown}. What is {x_def}?"
    per = units.unit(case.roles["rate"].per)
    rs = units.qty(r, case.roles["rate"].unit) if case.roles["rate"].unit != "count" else _n(r)
    area = case.roles["rate"].per.startswith("square ")
    mistakes = [
        ("added the rate to the total, as though a rate were an amount", y + r),
        ("moved the decimal point one place", key / 10),
        (f"squared the answer because the unit is {per.many}, though the division has already produced an area",
         key * key if area else None),
        ("subtracted the rate from the total", abs(y - r) if y != r else None),
        ("multiplied where the total had to be divided by the rate", y * r if y * r < 100 * key else None),
        ("moved the decimal point two places", key / 100),
        (f"gave the rate, {rs} per {per.one}, as the answer", r),
        (f"dropped the final zero of {_n(r)} and divided by {_n(r / 10)}",
         key * 10 if r.denominator == 1 and r % 10 == 0 else None),
        ("divided the rate by the total, turning the division upside down", r / y),
    ]
    mistakes = [(why, v) for why, v in mistakes if v is not None and v > 0 and v != key]
    rationale = (f"The rate is {rs} per {per.one}, so the number of {per.many} is the total divided by the rate: "
                 f"{_n(y)} ÷ {_n(r)} = {_n(key)}.")
    P = {"kind": "rr_pop_density_alt1", "rate": [r.numerator, r.denominator], "total": [y.numerator, y.denominator],
         "case": case.id}
    skill = "an extent from a rate per unit of it"
    fmt = fmt or ("spr" if _coin(PD_NAME, seed) < PD_SPR else "mcq")
    if fmt == "spr":
        if not _fits(key):
            raise ItemError("the answer does not fit the grid")
        return spr(PD_NAME, skill, "easy", seed, stem, key, rationale, mistakes=mistakes, params=P)
    picked = _choose(key, mistakes, rng, PD_WEIGHTS, 2, also=_pd_fair)
    return mcq(PD_NAME, skill, "easy", seed, stem, key, picked, rng, rationale, params=P)
