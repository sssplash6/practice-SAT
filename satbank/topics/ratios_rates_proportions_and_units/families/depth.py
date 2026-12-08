"""Math wave m2: hard depth (item D) and wording variety (item F).

Every template here is new, so none of them can move an item a student has
already saved. Nothing in kinds.py, ratios.py, rates.py, units.py or
variety.py is edited; the one helper borrowed, `kinds.pick`, is a pure
function.

Wording variety (same mathematics, same named wrong answers, same tier):

    accel_convert_alt1      a rate per second squared in another distance unit
                            per minute squared: a sprinter, a roller coaster, a
                            train, an airplane, a lab cart, a model rocket, a
                            test car, an object dropped on a planet
    rate_expression_alt1    an amount ax over a time t1*y, carried to t2*y: a road
                            crew, a hummingbird, a packaging machine, a cyclist,
                            a food bank, a solar farm, a court reporter, snow
    coverage_equation_alt1  one unit covers c square feet, k coats as an equation:
                            a deck, fertilizer, a gym floor, a roof, salt, primer

Hard, the SAT way (more steps, a less direct question, or one key insight),
each modelled on the official hard items and on the Bluebook shapes:

    rate_expression_hard1   the rate in two variables asked backwards: the time,
                            in terms of y, that an amount takes (t9.m1.18 turned
                            round; 3.4 for the unknown in a chain of rates)
    coverage_equation_hard1 a coverage rate for several coats where the area and
                            the coverage are in different square units, so the
                            factor is squared inside the equation (t9.m1.25 with
                            3.8 and t9.m2.23)
    volume_cost             a volume carried across cubic units, then priced: the
                            factor cubed, then a unit price (3.8 and t9.m2.23 with
                            the cube of 3.5/3.9, and 2.3's price per unit)
    density_convert         a rate per square or cubic unit carried to another
                            unit, where the factor is squared or cubed and sits in
                            the denominator (3.8, 2.17, 3.9)
    scale_area              a map or model scale applied to an area or a volume:
                            the scale squared or cubed (2.5, 3.8)

Medium (two steps, the level of 2.23; reviewed down from hard, since one part
from a difference is the same move as 2.23's change in a ratio):

    ratio_difference        a ratio and the difference of the two amounts: the
                            difference is a - b parts (3.6, 1.3, 2.23)
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ..values import Q, dec, mcq, places_needed, q, snap, spr, spread, text_mcq, \
    unambiguous
from .kinds import pick

__all__ = ["accel_convert_alt1", "rate_expression_alt1", "coverage_equation_alt1",
           "rate_expression_hard1", "coverage_equation_hard1", "volume_cost",
           "density_convert", "scale_area", "ratio_difference"]


def _lin(c, var: str) -> str:
    """A coefficient against a letter the way the Bluebook option prints it:
    792x/5, 12x, x/18, x."""
    c = q(c)
    top = var if c.numerator == 1 else f"{c.numerator}{var}"
    return top if c.denominator == 1 else f"{top}/{c.denominator}"


def _show(v) -> str:
    """A value at its own length, up to three decimals: 24, 4.5, 0.075."""
    return dec(v, places_needed(v, 3))


def _snapped(mistakes, step) -> list:
    """(reason, value) pairs rounded the way the key is, dropping any that round
    to nothing: a $0.00 option is not a wrong answer anyone gives."""
    out = []
    for reason, v in mistakes:
        if v is None:
            continue
        v = snap(v, step) if step is not None else q(v)
        if v > 0:
            out.append((reason, v))
    return out


# =============================================================== ACCEL, ALT 1

_KM = dict(small="meters", big="kilometer", bigs="kilometers", D=Q(1000),
           said="(Use 1 kilometer = 1,000 meters.)")
_MI = dict(small="meters", big="mile", bigs="miles", D=Q(1609),
           said="(Use 1 mile = 1,609 meters.)")
_ME = dict(small="feet", big="meter", bigs="meters", D=Q(328, 100),
           said="(Use 1 meter = 3.28 feet.)")

# surface gravity, in tenths of a meter per second squared
_PLANETS = [("the Moon", 16), ("Mars", 37), ("Mercury", 37), ("Venus", 89),
            ("Saturn", 104), ("Neptune", 112), ("Jupiter", 248), ("Earth", 98)]

AXA_FRAMES = [
    dict(v=(30, 95), u=_KM,
         stem="Leaving the starting blocks, a sprinter accelerates at {v} meters per "
              "second squared. To the nearest tenth, what is this acceleration in "
              "kilometers per minute squared? {said}"),
    dict(v=(80, 150), u=_MI,
         stem="On its launch track, a roller coaster gains speed at a constant {v} "
              "meters per second squared. Rounded to the nearest tenth, what is this "
              "acceleration in miles per minute squared? {said}"),
    dict(v=(5, 15), u=_KM,
         stem="A commuter train pulling out of a station has an acceleration of {v} "
              "meters per second squared. What is the train's acceleration, in "
              "kilometers per minute squared, to the nearest tenth? {said}"),
    dict(v=(20, 45), u=_KM,
         stem="During its takeoff roll, an airplane speeds up at {v} meters per "
              "second squared. What is this acceleration, rounded to the nearest "
              "tenth, in kilometers per minute squared? {said}"),
    dict(v=(10, 60), u=_ME,
         stem="In a physics lab, a cart rolling down a ramp has an acceleration of "
              "{v} feet per second squared. To the nearest tenth, what is the cart's "
              "acceleration in meters per minute squared? {said}"),
    dict(v=(150, 400), u=_KM,
         stem="Shortly after liftoff, a model rocket is accelerating at {v} meters "
              "per second squared. What is the rocket's acceleration in kilometers "
              "per minute squared, to the nearest tenth? {said}"),
    dict(v=(20, 60), u=_MI,
         stem="A test driver measures a car's acceleration on a straight track as "
              "{v} meters per second squared. To the nearest tenth, how many miles "
              "per minute squared is this? {said}"),
    dict(planet=True, u=_KM,
         stem="Near the surface of {p}, a dropped object falls with an acceleration "
              "of about {v} meters per second squared. What is this acceleration in "
              "kilometers per minute squared, to the nearest tenth? {said}"),
]


def accel_convert_alt1(rng: random.Random, seed: int, *, frame=None, v=None,
                       fmt=None, wrongs=None) -> Item:
    """rr.accel_convert in other situations: per second squared to another
    distance unit per minute squared."""
    fr = AXA_FRAMES[frame] if frame is not None else rng.choice(AXA_FRAMES)
    u = fr["u"]
    place = ""
    if fr.get("planet"):
        place, tenths = rng.choice(_PLANETS)
        v = q(v) if v is not None else Q(tenths, 10)
    else:
        v = q(v) if v is not None else q(rng.randrange(fr["v"][0], fr["v"][1] + 1)) / 10
    if v <= 0:
        raise ItemError("a rate has to be positive")
    D, T = u["D"], q(60)
    Ds = dec(D, places_needed(D, 4))
    exact = v * T ** 2 / D
    key = unambiguous(exact, Q(1, 10))
    stem = fr["stem"].format(v=dec(v, 1), p=place, said=u["said"])
    P = {"kind": "rr_accel_convert_alt1", "v": float(v), "D": float(D), "T": 60}
    pool = {
        "time_once": ("converted the seconds to minutes only once, though the time "
                      "is squared", v * T / D),
        "both_wrong": (f"multiplied by {Ds} and divided by 60: the distance factor "
                       "upside down and the time used once", v * D / T),
        "factor_over": (f"divided {Ds} by the rate", D / v),
        "no_distance": (f"converted the time and never the {u['small']}", v * T ** 2),
        "distance_inverted": (f"multiplied by {Ds} where {u['small']} divide into "
                              f"{u['bigs']}", v * T ** 2 * D),
        # the parent's pool sits almost wholly above the key, which keyed B in
        # seven draws of ten; these two are the slips that land below it
        "all_inverted": (f"divided by 3,600 and multiplied by {Ds}: both factors "
                         "upside down", v * D / T ** 2),
        "doubled_60": ("multiplied by 60 × 2 = 120 instead of 60² = 3,600",
                       v * 2 * T / D),
    }
    mistakes = pick(pool, ["time_once", "both_wrong", "factor_over", "no_distance"],
                    wrongs)
    if wrongs is None:
        # a factor of 1,609 the wrong way prints a nine-digit option nobody
        # would weigh, so the inversion of the distance alone stays out here
        mistakes = spread(key, _snapped([m for m in mistakes
                                         if m is not pool["distance_inverted"]],
                                        Q(1, 10)), rng)
    rationale = (f"A minute is 60 seconds, so a minute squared is 60² = 3,600 seconds "
                 f"squared, and the rate multiplies by 3,600; each {u['big']} is "
                 f"{Ds} {u['small']}, so it divides by {Ds}: {dec(v, 1)} × 3,600 ÷ "
                 f"{Ds} = {dec(exact, places_needed(exact, 3))}, or {dec(key, 1)} to "
                 f"the nearest tenth.")
    skill = "converting both units of a rate"
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if fmt == "spr":
        return spr("rr.accel_convert_alt1", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, round_to=Q(1, 10), params=P)
    return mcq("rr.accel_convert_alt1", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, places=1, params=P)


# ===================================================== RATE EXPRESSION, ALT 1

# each frame names the given time before the asked one
RXA_FRAMES = [
    "Working at a constant rate, a road crew paves {a}x square meters of road in "
    "{t1}y hours. Which expression represents the area, in square meters, of road "
    "the crew paves in {t2}y hours?",
    "In {t1}y seconds, a hummingbird's wings beat {a}x times. If the wings keep "
    "beating at this rate, which expression represents the number of wingbeats in "
    "{t2}y seconds?",
    "A packaging machine seals {a}x boxes every {t1}y minutes. At that rate, which "
    "of the following expressions gives the number of boxes the machine seals in "
    "{t2}y minutes?",
    "Riding at a steady speed, a cyclist covers {a}x kilometers in {t1}y hours. "
    "Which expression gives the distance, in kilometers, the cyclist covers in "
    "{t2}y hours at the same speed?",
    "Volunteers at a food bank pack {a}x meal kits in {t1}y hours. If they keep "
    "the same pace, the number of meal kits they pack in {t2}y hours is "
    "represented by which expression?",
    "A solar farm generates {a}x kilowatt-hours of electricity in {t1}y days. "
    "Which expression represents the number of kilowatt-hours the solar farm "
    "generates in {t2}y days at this rate?",
    "The ratio of the number of words a court reporter types to the number of "
    "minutes spent typing is {a}x to {t1}y. At this rate, which expression "
    "represents the number of words the reporter types in {t2}y minutes?",
    "If a snowmaking machine produces {a}x cubic meters of snow in {t1}y hours, "
    "which expression represents the volume of snow, in cubic meters, that it "
    "produces in {t2}y hours at the same rate?",
]


def rate_expression_alt1(rng: random.Random, seed: int, *, frame=None, a=None,
                         t1=None, t2=None, wrongs=None) -> Item:
    """rr.rate_expression in other situations: ax over t1*y, carried to t2*y."""
    text = RXA_FRAMES[frame] if frame is not None else rng.choice(RXA_FRAMES)
    a = int(a) if a is not None else rng.randrange(12, 151)
    t1 = int(t1) if t1 is not None else rng.randrange(2, 10)
    t2 = int(t2) if t2 is not None else rng.randrange(2, 16)
    if t1 == t2:
        raise ItemError("the same time twice asks nothing")
    k = Q(a * t2, t1)
    if k.denominator == 1:
        raise ItemError("a whole coefficient makes the key the only option without a bar")
    stem = text.format(a=a, t1=t1, t2=t2)
    key = _lin(k, "x")
    P = {"kind": "rr_rate_expression_alt1", "a": a, "t1": t1, "t2": t2}
    pool = {
        "divided": (f"divided {t2} by {a} × {t1} instead of multiplying {a} by "
                    f"{t2}/{t1}", _lin(Q(t2, a * t1), "x")),
        "inverted_time": (f"scaled by {t1}/{t2}, the time ratio upside down",
                          _lin(Q(a * t1, t2), "x")),
        "reciprocal": ("turned the coefficient of the right expression upside down",
                       _lin(Q(t1, a * t2), "x")),
        "one_unit": ("found the amount for one unit of time and stopped",
                     _lin(Q(a, t1), "x")),
    }
    wrong = pick(pool, ["divided", "inverted_time", "reciprocal", "one_unit"], wrongs)
    rationale = (f"The rate is {a}x ÷ {t1}y = ({a}/{t1})(x/y) per unit of time, and "
                 f"in {t2}y that comes to ({a}/{t1})(x/y) × {t2}y = {key}; the y "
                 f"cancels.")
    return text_mcq("rr.rate_expression_alt1", "a rate written in two variables",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)


# =================================================== COVERAGE EQUATION, ALT 1

_COAT_WORDS = {
    "coats": {2: "two coats", 3: "three coats"},
    "times": {2: "twice", 3: "three times"},
    "layers": {2: "two layers", 3: "three layers"},
}

COA_FRAMES = [
    dict(c=(200, 400, 25), out="G", var="D", word="coats", one="coat",
         stem="A deck sealant covers {c} square feet per gallon. Kiara will apply "
              "{k} of sealant to a deck with an area of D square feet. Which "
              "equation gives the number of gallons, G, of sealant she needs?"),
    dict(c=(4000, 10000, 500), out="N", var="F", word="times", one="application",
         stem="Each bag of lawn fertilizer treats {c} square feet. During one "
              "season, a groundskeeper fertilizes a field with an area of F square "
              "feet {k}. Which equation represents the number of bags, N, the "
              "groundskeeper uses that season?"),
    dict(c=(350, 500, 10), out="V", var="A", word="coats", one="coat",
         stem="A gym floor with an area of A square feet receives {k} of varnish. "
              "If one gallon of varnish covers {c} square feet, which equation gives "
              "the number of gallons of varnish, V, needed for the floor?"),
    dict(c=(80, 200, 10), out="B", var="R", word="layers", one="layer",
         stem="A roofer applies {k} of waterproof coating to a flat roof whose area "
              "is R square feet. Each bucket of coating covers {c} square feet. "
              "Which equation represents the number of buckets, B, the roofer "
              "needs?"),
    dict(c=(1500, 3000, 100), out="S", var="P", word="times", one="application",
         stem="During a winter storm, a road crew spreads salt over a parking lot "
              "{k}. The lot has an area of P square feet, and one bag of salt covers "
              "{c} square feet. Which equation gives the number of bags of salt, S, "
              "the crew uses?"),
    dict(c=(300, 400, 10), out="Q", var="W", word="coats", one="coat",
         stem="Before painting a mural, an artist covers a wall of W square feet "
              "with {k} of primer. One gallon of primer covers {c} square feet. "
              "Which equation represents the number of gallons of primer, Q, the "
              "artist needs?"),
]


def coverage_equation_alt1(rng: random.Random, seed: int, *, frame=None, c=None,
                           k=None, wrongs=None) -> Item:
    """rr.coverage_equation in other situations: k applications of an area, as
    an equation."""
    fr = COA_FRAMES[frame] if frame is not None else rng.choice(COA_FRAMES)
    lo, hi, step = fr["c"]
    c = int(c) if c is not None else rng.randrange(lo, hi + 1, step)
    k = int(k) if k is not None else rng.choice([2, 2, 3])
    if c % k:
        raise ItemError("the coverage per coat should divide evenly")
    o, w = fr["out"], fr["var"]
    stem = fr["stem"].format(c=f"{c:,}", k=_COAT_WORDS[fr["word"]][k])
    key = f"{o} = {w}/{c // k}"
    P = {"kind": "rr_coverage_equation_alt1", "c": c, "k": k, "out": o, "var": w}
    one = fr["one"]
    pool = {
        "once": (f"found the amount for one {one}, not {k}", f"{o} = {w}/{c}"),
        "times": ("multiplied the area by the coverage instead of dividing",
                  f"{o} = {c}{w}"),
        "times_coats": (f"multiplied by the coverage and by the number of {one}s",
                        f"{o} = {c * k}{w}"),
        "over_coats": (f"divided the coverage by the number of {one}s, then "
                       "multiplied the area by it", f"{o} = {c // k}{w}"),
        "divided_more": (f"divided by the number of {one}s instead of multiplying "
                         "by it", f"{o} = {w}/{c * k}"),
    }
    wrong = pick(pool, ["once", "times", "times_coats", "divided_more"], wrongs)
    rationale = (f"{k} {one}s cover the area {k} times, {k}{w} square feet in all, "
                 f"and each unit covers {c:,}, so {o} = {k}{w}/{c} = {w}/{c // k}.")
    return text_mcq("rr.coverage_equation_alt1", "a rate written as an equation",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)


# ==================================================== RATE EXPRESSION, HARD 1

RXH_FRAMES = [
    "A hose puts {a}x gallons of water into a tank in {t1}y minutes. At this rate, "
    "which expression represents the number of minutes it takes the hose to put "
    "{b}x gallons of water into the tank?",
    "A factory robot assembles {a}x circuit boards in {t1}y hours. Working at the "
    "same rate, which expression represents the number of hours the robot needs "
    "to assemble {b}x circuit boards?",
    "Running at a constant pace, a runner covers {a}x meters in {t1}y minutes. "
    "Which expression gives the number of minutes the runner takes to cover {b}x "
    "meters at this pace?",
    "It takes a bakery {t1}y hours to bake {a}x loaves of bread. At this rate, "
    "which expression represents the number of hours the bakery needs to bake "
    "{b}x loaves?",
    "A copier makes {a}x copies in {t1}y minutes. If the copier keeps working at "
    "this rate, the time, in minutes, it takes to make {b}x copies is given by "
    "which expression?",
]


def rate_expression_hard1(rng: random.Random, seed: int, *, frame=None, a=None,
                          t1=None, b=None, wrongs=None) -> Item:
    """rr.rate_expression asked backwards: ax in t1*y, so how long for bx?

    The amount per unit of time is (a/t1)(x/y); the time for bx is bx divided by
    it, (b*t1/a)y, and the x cancels this time. The question asks for the
    quantity the rate is *per*, which is the step that makes it hard."""
    text = RXH_FRAMES[frame] if frame is not None else rng.choice(RXH_FRAMES)
    a = int(a) if a is not None else rng.randrange(12, 151)
    t1 = int(t1) if t1 is not None else rng.randrange(2, 10)
    b = int(b) if b is not None else rng.randrange(12, 301)
    if a == b:
        raise ItemError("the same amount twice asks nothing")
    k = Q(b * t1, a)
    if k.denominator == 1 or k.denominator > 30:
        raise ItemError("the time should be a fraction of y with a small denominator")
    stem = text.format(a=a, t1=t1, b=b)
    key = _lin(k, "y")
    P = {"kind": "rr_rate_expression_hard1", "a": a, "t1": t1, "b": b}
    pool = {
        "inverted_amount": (f"scaled the time by {a}/{b}, the amounts upside down",
                            _lin(Q(a * t1, b), "y")),
        "kept_x": ("wrote the time with x, the letter of the amount, though the x "
                   "cancels and the time is a number of y's", _lin(k, "x")),
        "reciprocal": (f"divided {a} by {b} × {t1}: the right time turned upside "
                       "down", _lin(Q(a, b * t1), "y")),
        "one_unit": (f"found the time for one x and stopped: {t1}y ÷ {a}",
                     _lin(Q(t1, a), "y")),
        "amount_rate": (f"multiplied {b} by the rate {a}/{t1} instead of dividing "
                        "by it", _lin(Q(a * b, t1), "y")),
    }
    wrong = pick(pool, ["inverted_amount", "kept_x", "reciprocal", "one_unit"],
                 wrongs)
    rest = wrong[1:]
    rng.shuffle(rest)
    wrong = wrong[:1] + rest
    rationale = (f"The rate is {a}x ÷ {t1}y = ({a}/{t1})(x/y). Time is amount ÷ "
                 f"rate, so {b}x takes {b}x ÷ ({a}x/({t1}y)) = ({b} × {t1}/{a})y = "
                 f"{key}; the x cancels.")
    return text_mcq("rr.rate_expression_hard1", "a rate in two variables, asked "
                    "for the time", "hard", seed, stem, key, wrong, rng, rationale,
                    params=P)


# ================================================== COVERAGE EQUATION, HARD 1

# area_unit is the unit the letter is measured in; cover_unit the coverage's
COH_FRAMES = [
    dict(c=(2000, 6000, 250), area_unit="yard", cover_unit="foot", out="B", var="A",
         word="times", one="application",
         stem="A soccer field has an area of A square yards. One bag of fertilizer "
              "covers {c} square feet, and the field is fertilized {k} each season. "
              "Which equation gives the number of bags, B, needed for one season "
              "(1 yard = 3 feet)?"),
    dict(c=(200, 450, 10), area_unit="yard", cover_unit="foot", out="G", var="F",
         word="coats", one="coat",
         stem="Installers measure the floor of a room as F square yards. Before "
              "carpet is laid, the floor gets {k} of a moisture sealant, and each "
              "gallon of sealant covers {c} square feet. Which equation represents "
              "the number of gallons of sealant, G, needed for the floor "
              "(1 yard = 3 feet)?"),
    dict(c=(1500, 4000, 100), area_unit="yard", cover_unit="foot", out="N", var="T",
         word="times", one="application",
         stem="An artificial turf field has an area of T square yards. A crew sprays "
              "the whole field with a cleaning solution {k}, and one tank of the "
              "solution covers {c} square feet. Which equation gives the number of "
              "tanks, N, the crew uses (1 yard = 3 feet)?"),
    dict(c=(6, 16, 1), area_unit="foot", cover_unit="yard", out="L", var="w",
         word="coats", one="coat",
         stem="One liter of wood stain covers {c} square yards. A fence has a total "
              "area of w square feet and will get {k} of stain. Which equation gives "
              "the number of liters of stain, L, needed for the fence "
              "(1 yard = 3 feet)?"),
    # a five-gallon bucket of driveway sealer covers about 250 to 350 square feet
    dict(c=(25, 40, 1), area_unit="foot", cover_unit="yard", out="S", var="E",
         word="coats", one="coat",
         stem="A homeowner will seal a driveway with an area of E square feet, "
              "applying {k} of sealer. Each bucket of sealer covers {c} square "
              "yards. Which equation represents the number of buckets of sealer, S, "
              "the homeowner needs (1 yard = 3 feet)?"),
]


def coverage_equation_hard1(rng: random.Random, seed: int, *, frame=None, c=None,
                            k=None, wrongs=None) -> Item:
    """rr.coverage_equation with the area and the coverage in different square
    units: k applications, and a square yard is 3 × 3 = 9 square feet."""
    fr = COH_FRAMES[frame] if frame is not None else rng.choice(COH_FRAMES)
    lo, hi, step = fr["c"]
    c = int(c) if c is not None else rng.randrange(lo, hi + 1, step)
    k = int(k) if k is not None else rng.choice([2, 2, 3])
    o, w = fr["out"], fr["var"]
    up = fr["area_unit"] == "yard"          # the letter is in the bigger unit
    coef = Q(9 * k, c) if up else Q(k, 9 * c)
    if coef.denominator == 1:
        raise ItemError("a whole coefficient would be the only option without a bar")
    stem = fr["stem"].format(c=f"{c:,}", k=_COAT_WORDS[fr["word"]][k])
    key = f"{o} = {_lin(coef, w)}"
    P = {"kind": "rr_coverage_equation_hard1", "c": c, "k": k, "out": o, "var": w,
         "area_unit": fr["area_unit"], "cover_unit": fr["cover_unit"]}
    one = fr["one"]
    big, small = ("square yards", "square feet")
    if up:
        pool = {
            "linear": ("multiplied by 3, the feet in a yard, though a square yard "
                       "is 3 × 3 = 9 square feet", Q(3 * k, c)),
            "no_convert": (f"used the {big} as though they were {small}", Q(k, c)),
            "once": (f"converted the units but found the amount for one {one}, "
                     f"not {k}", Q(9, c)),
            "inverted_convert": ("divided by 9 where each square yard is 9 square "
                                 "feet and so multiplies", Q(k, 9 * c)),
            "reciprocal": ("divided the coverage by the area instead of the area by "
                           "the coverage", Q(c, 9 * k)),
        }
    else:
        pool = {
            "linear": ("divided by 3, the feet in a yard, though a square yard is "
                       "3 × 3 = 9 square feet", Q(k, 3 * c)),
            "no_convert": (f"used the {small} as though they were {big}", Q(k, c)),
            "once": (f"converted the units but found the amount for one {one}, "
                     f"not {k}", Q(1, 9 * c)),
            "inverted_convert": ("multiplied by 9 where square feet divide by 9 to "
                                 "give square yards", Q(9 * k, c)),
            "reciprocal": ("divided the coverage by the area instead of the area by "
                           "the coverage", Q(9 * c, k)),
        }
    pool = {name: (why, f"{o} = {_lin(v, w)}") for name, (why, v) in pool.items()}
    order = ["linear", "no_convert", "once", "inverted_convert", "reciprocal"]
    if wrongs is None:
        rest = order[1:]
        rng.shuffle(rest)
        order = order[:1] + rest
    wrong = pick(pool, order, wrongs)
    raw = f"{9 * k}{w}/{c}" if up else f"{k}{w}/{9 * c}"
    tail = "" if raw == _lin(coef, w) else f" = {_lin(coef, w)}"
    rationale = (f"{k} {one}s cover {k}{w} square {'yards' if up else 'feet'} in all. "
                 + (f"Each square yard is 3 × 3 = 9 square feet, so that is "
                    f"{9 * k}{w} square feet, and each unit covers {c:,} square feet, "
                    f"so {o} = {9 * k}{w}/{c}{tail}." if up else
                    f"Each unit covers {c} square yards, which is {c} × 9 = {9 * c} "
                    f"square feet, so {o} = {k}{w}/{9 * c}{tail}."))
    return text_mcq("rr.coverage_equation_hard1", "a coverage rate across square "
                    "units, as an equation", "hard", seed, stem, key, wrong, rng,
                    rationale, params=P)


# ================================================================ VOLUME COST

# op "div": the volume is in the small cubic unit and the price per big one;
# op "mul": the volume is in the big unit and the price per small one.
VC_FRAMES = [
    dict(op="div", f=3, big="yard", bigs="yards", small="foot", smalls="feet",
         m=(2, 20, 1, 0), p=(25, 45, 1, 0),
         stem="A landscaper needs {V} cubic feet of mulch to cover a set of garden "
              "beds. A supplier sells mulch for ${p} per cubic yard. What is the cost "
              "of the mulch the landscaper needs (1 yard = 3 feet)?"),
    dict(op="div", f=3, big="yard", bigs="yards", small="foot", smalls="feet",
         m=(2, 12, 1, 0), p=(120, 180, 5, 0),
         stem="To pour a patio, a contractor needs {V} cubic feet of concrete. If "
              "ready-mix concrete costs ${p} per cubic yard, how much will the "
              "concrete for the patio cost (1 yard = 3 feet)?"),
    dict(op="div", f=12, big="foot", bigs="feet", small="inch", smalls="inches",
         m=(2, 16, 1, 2), p=(100, 300, 25, 2),
         stem="A shipping box holds {V} cubic inches of packing peanuts. Packing "
              "peanuts cost ${p} per cubic foot. What is the cost of the packing "
              "peanuts needed to fill the box (1 foot = 12 inches)?"),
    dict(op="mul", f=12, big="foot", bigs="feet", small="inch", smalls="inches",
         m=(1, 8, 1, 2), p=(2, 8, 1, 2),
         stem="A sculptor buys modeling clay for ${p} per cubic inch. How much will "
              "the sculptor pay for a block of clay with a volume of {V} cubic feet "
              "(1 foot = 12 inches)?"),
    dict(op="mul", f=3, big="yard", bigs="yards", small="foot", smalls="feet",
         m=(2, 16, 1, 1), p=(60, 95, 5, 2),
         stem="A garden center sells topsoil for ${p} per cubic foot. A homeowner "
              "orders {V} cubic yards of topsoil. What is the cost of the topsoil "
              "(1 yard = 3 feet)?"),
    dict(op="mul", f=12, big="foot", bigs="feet", small="inch", smalls="inches",
         m=(2, 12, 1, 1), p=(1, 3, 1, 2),
         stem="Spray foam insulation costs ${p} per cubic inch to install. What "
              "would it cost to fill a wall cavity with a volume of {V} cubic feet "
              "with this foam (1 foot = 12 inches)?"),
]


def volume_cost(rng: random.Random, seed: int, *, frame=None, V=None, p=None,
                fmt=None) -> Item:
    """A volume carried across cubic units, then priced.

    The key insight is that a cubic yard is 3 × 3 × 3 = 27 cubic feet (a cubic
    foot 12³ = 1,728 cubic inches), and only then does the price apply."""
    fr = VC_FRAMES[frame] if frame is not None else rng.choice(VC_FRAMES)
    f = q(fr["f"])
    cube = f ** 3
    mlo, mhi, mstep, mkind = fr["m"]
    plo, phi, pstep, pp = fr["p"]
    if p is None:
        p = q(rng.randrange(plo, phi + 1, pstep)) / 10 ** pp
    p = q(p)
    if V is None:
        m = q(rng.randrange(mlo, mhi + 1, mstep)) / (1, 2, 4)[mkind]
        V = m * cube if fr["op"] == "div" else m
    V = q(V)
    if V <= 0 or p <= 0:
        raise ItemError("a volume and a price have to be positive")
    units = V / cube if fr["op"] == "div" else V * cube
    cost = units * p
    if (cost * 100).denominator != 1 or (V * 100).denominator != 1:
        raise ItemError("the cost has to come to a whole number of cents")
    if units == 1 or V == 1:
        raise ItemError("one cubic unit makes the price the answer, and reads "
                        "'1 cubic feet'")
    stem = fr["stem"].format(V=_show(V), p=dec(p, pp))
    P = {"kind": "rr_volume_cost", "op": fr["op"], "f": int(f), "V": float(V),
         "price": float(p)}
    sq, cu = int(f ** 2), int(f ** 3)
    f = int(f)
    big, small, bigs, smalls = fr["big"], fr["small"], fr["bigs"], fr["smalls"]
    if fr["op"] == "div":
        mistakes = [
            (f"divided by {f} only once, as though a cubic {big} were {f} cubic "
             f"{smalls}", V / f * p),
            (f"divided by {f}² = {sq}, the square {smalls} in a square {big}, not the "
             f"{cu:,} cubic {smalls} in a cubic {big}", V / sq * p),
            (f"multiplied the cubic {smalls} by the price per cubic {big} without "
             "converting", V * p),
            (f"multiplied by {cu:,} where cubic {smalls} divide by {cu:,} to give "
             f"cubic {bigs}", V * cu * p),
            (f"found the volume in cubic {bigs} and stopped before using the price",
             units),
        ]
    else:
        mistakes = [
            (f"multiplied by {f} only once, as though a cubic {big} were {f} cubic "
             f"{smalls}", V * f * p),
            (f"multiplied by {f}² = {sq}, the square {smalls} in a square {big}, not "
             f"the {cu:,} cubic {smalls} in a cubic {big}", V * sq * p),
            (f"multiplied the cubic {bigs} by the price per cubic {small} without "
             "converting", V * p),
            (f"divided by {cu:,} where each cubic {big} is {cu:,} cubic {smalls} and "
             "so multiplies", V / cu * p),
            (f"found the volume in cubic {smalls} and stopped before using the "
             "price", units),
        ]
    mistakes = _snapped(mistakes, Q(1, 100))
    rationale = (f"Each {big} is {f} {smalls}, so each cubic {big} is {f} × {f} × {f} "
                 f"= {cu:,} cubic {smalls}. "
                 + (f"{_show(V)} cubic {smalls} is {_show(V)} ÷ {cu:,} = "
                    f"{_show(units)} cubic {bigs}" if fr["op"] == "div" else
                    f"{_show(V)} cubic {bigs} is {_show(V)} × {cu:,} = "
                    f"{_show(units)} cubic {smalls}")
                 + f", and at ${dec(p, pp)} each the cost is "
                   f"${dec(cost, 0 if cost.denominator == 1 else 2)}.")
    skill = "converting a volume between cubic units, then pricing it"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("rr.volume_cost", skill, "hard", seed, stem, cost, rationale,
                   mistakes=mistakes, params=P)
    if fr["op"] == "div":
        # cubic feet times 27 and then priced per cubic yard is a six-figure bill
        # for a patio; nobody weighs it, so it stays out of the four options
        mistakes = [m for m in mistakes if "where cubic" not in m[0]]
    picked = spread(cost, mistakes, rng)
    return mcq("rr.volume_cost", skill, "hard", seed, stem, cost, picked, rng,
               rationale, style="money", params=P)


# ============================================================ DENSITY CONVERT

# op "mul": per small unit to per big unit (more of it in the bigger unit);
# op "div": per big unit to per small unit. `r` is (lo, hi, step, decimals) or
# "fert" (limestone) / "concrete" for the two whose rate is built from the answer.
DC_FRAMES = [
    dict(op="mul", pw=2, f=Q(3), big="yard", small="foot", smalls="feet",
         r=(2, 12, 1, 0), said="(1 yard = 3 feet)",
         stem="A farmer plants lettuce seedlings at a density of {r} seedlings per "
              "square foot. What is this planting density, in seedlings per square "
              "yard {said}?"),
    dict(op="mul", pw=2, f=Q(12), big="foot", small="inch", smalls="inches",
         r=(30, 110, 1, 0), said="(1 foot = 12 inches)",
         stem="The air in a bicycle tire is at a pressure of {r} pounds per square "
              "inch. What is this pressure, in pounds per square foot {said}?"),
    dict(op="mul", pw=3, f=Q(3), big="yard", small="foot", smalls="feet",
         r=(90, 110, 1, 0), said="(1 yard = 3 feet)",
         stem="Dry sand has a density of {r} pounds per cubic foot. What is the "
              "density of dry sand, in pounds per cubic yard {said}?"),
    dict(op="mul", pw=2, f=Q(1609, 1000), big="mile", small="kilometer",
         smalls="kilometers", r=(20, 400, 1, 0), whole=True,
         said="(Use 1 mile = 1.609 kilometers.)",
         stem="A county has a population density of {r} people per square "
              "kilometer. To the nearest whole number, what is the county's "
              "population density in people per square mile? {said}"),
    dict(op="div", pw=2, f=Q(3), big="yard", small="foot", smalls="feet",
         r="fert", said="(1 yard = 3 feet)",
         stem="A lawn-care company spreads powdered limestone at a rate of {r} {lb} "
              "per square yard. What is this rate, in pounds per square foot "
              "{said}?"),
    dict(op="div", pw=3, f=Q(3), big="yard", small="foot", smalls="feet",
         r="concrete", said="(1 yard = 3 feet)",
         stem="A ready-mix plant reports that its concrete has a density of {r} "
              "pounds per cubic yard. What is the density of this concrete, in "
              "pounds per cubic foot {said}?"),
    dict(op="div", pw=2, f=Q(254, 100), big="inch", small="centimeter",
         smalls="centimeters", r=(900, 2500, 1, -2), whole=True,
         said="(1 inch = 2.54 centimeters)",
         stem="A phone screen has {r} pixels per square inch. To the nearest whole "
              "number, how many pixels per square centimeter is this {said}?"),
]

_POWER = {2: "square", 3: "cubic"}


def density_convert(rng: random.Random, seed: int, *, frame=None, r=None,
                    fmt=None) -> Item:
    """A rate per square or cubic unit carried to another unit.

    Two things have to go right: the factor is squared or cubed, and because the
    unit is in the denominator a rate per square foot is *more* per square yard."""
    fr = DC_FRAMES[frame] if frame is not None else rng.choice(DC_FRAMES)
    f, pw, op = fr["f"], fr["pw"], fr["op"]
    fp = f ** pw
    if r is None:
        if fr["r"] == "fert":
            # 0.27 to 1.35 pounds a square yard, 30 to 150 pounds per 1,000
            # square feet: a lime rate, where fertilizer is a tenth of that.
            # A multiple of 0.27 keeps the cubed-factor slip (÷ 27) printable,
            # the one wrong answer below the key.
            r = Q(9 * rng.randrange(3, 16, 3), 100)
        elif fr["r"] == "concrete":
            r = Q(27 * rng.randrange(140, 151))
        else:
            lo, hi, step, places = fr["r"]
            r = q(rng.randrange(lo, hi + 1, step)) / Q(10) ** places
    r = q(r)
    if r <= 0:
        raise ItemError("a rate has to be positive")
    exact = r * fp if op == "mul" else r / fp
    whole = fr.get("whole", False)
    key = unambiguous(exact, Q(1)) if whole else exact
    if not whole and places_needed(key, 7) > 2:
        raise ItemError("the converted rate does not print in two decimals")
    word = _POWER[pw]
    fs = dec(f, places_needed(f, 4))
    fps = dec(fp, places_needed(fp, 8))
    stem = fr["stem"].format(r=_show(r), said=fr["said"],
                             lb="pound" if r < 1 else "pounds")
    P = {"kind": "rr_density_convert", "op": op, "power": pw, "factor": float(f),
         "rate": float(r), "places": 0 if whole else None}
    big, small, smalls = fr["big"], fr["small"], fr["smalls"]
    up = op == "mul"
    other = 3 if pw == 2 else 2
    mistakes = [
        (f"{'multiplied' if up else 'divided'} by {fs} once, as for a length, though "
         f"a {word} {big} is {fs}{'²' if pw == 2 else '³'} {word} {smalls}",
         r * f if up else r / f),
        (f"{'divided' if up else 'multiplied'} by {fps}: a {word} {big} holds "
         f"{fps} {word} {smalls}, so the rate per {word} {big if up else small} is "
         f"{'larger' if up else 'smaller'}, not {'smaller' if up else 'larger'}",
         r / fp if up else r * fp),
        (f"{'multiplied' if up else 'divided'} by {pw} × {fs} instead of {fs} "
         f"{'squared' if pw == 2 else 'cubed'}", r * pw * f if up else r / (pw * f)),
        (f"{'cubed' if other == 3 else 'squared'} the factor, as for "
         f"{'a volume' if other == 3 else 'an area'}, though the rate is per "
         f"{word} {small}", r * f ** other if up else r / f ** other),
        (f"left the rate as it was, {_show(r)} per {word} {small if up else big}, "
         "as though changing the unit changed nothing", r),
    ]
    mistakes = _snapped(mistakes, Q(1) if whole else None)
    rationale = (f"Each {big} is {fs} {smalls}, so each {word} {big} is "
                 f"{fs}{'²' if pw == 2 else '³'} = {fps} {word} {smalls}. "
                 + (f"Every {word} {big} holds {fps} {word} {smalls}, so the rate per "
                    f"{word} {big} is {_show(r)} × {fps} = "
                    if up else
                    f"Each {word} {small} is 1/{fps} of a {word} {big}, so the rate "
                    f"per {word} {small} is {_show(r)} ÷ {fps} = ")
                 + (f"{dec(exact, places_needed(exact, 3))}, or {dec(key, 0)} to the "
                    f"nearest whole number." if whole else f"{_show(key)}."))
    skill = "converting a rate per square or cubic unit"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("rr.density_convert", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, round_to=Q(1) if whole else None, params=P)
    picked = spread(key, mistakes, rng, weights=(1, 2, 2, 1))
    return mcq("rr.density_convert", skill, "hard", seed, stem, key, picked, rng,
               rationale, places=0 if whole else None, params=P)


# ================================================================ SCALE AREA

# op "mul": a map or model measure to the actual one; "div": the reverse.
# `n` draws the given measure: (lo, hi, step, decimals); for "div" it draws the
# answer and the actual measure is built from it, so the answer prints exactly.
SA_FRAMES = [
    dict(doc="map", op="mul", pw=2, mu="inch", mus="inches", au="miles",
         s=[2, 3, 4, 5, 6, 8, 10],
         n=(10, 99, 1, 1),
         stem="On a map, 1 inch represents {s} miles. A lake shown on the map covers "
              "an area of {n} square inches. What is the actual area of the lake, in "
              "square miles?"),
    dict(doc="floor plan", op="mul", pw=2, mu="centimeter", mus="centimeters",
         au="meters", s=[2, 3, 4], act=(40, 150),
         n=(5, 30, 1, 0),
         stem="A floor plan is drawn to a scale in which 1 centimeter represents {s} "
              "meters. A classroom on the plan has an area of {n} square centimeters. "
              "What is the actual area of the classroom, in square meters?"),
    dict(doc="drawing", op="div", pw=2, mu="inch", mus="inches", au="feet",
         s=[4, 5, 10], act=(50, 800),
         n=(15, 80, 5, 1),
         stem="In a scale drawing of a community garden, 1 inch represents {s} feet. "
              "One rectangular plot in the garden has an actual area of {n} square "
              "feet. What is the area of the plot in the drawing, in square inches?"),
    dict(doc="model", op="mul", pw=3, mu="inch", mus="inches", au="feet",
         s=[4, 5, 6, 8, 10],
         n=(10, 80, 1, 0), act=(2000, 100000),
         stem="An architect builds a scale model of a water tower, using a scale of "
              "1 inch to {s} feet. The tank of the model holds {n} cubic inches of "
              "water. How many cubic feet of water does the tank of the actual water "
              "tower hold?",
         back="An architect is building a scale model of a water tower, using a "
              "scale of 1 inch to {s} feet. The tank of the actual tower holds {n} "
              "cubic feet of water. How many cubic inches of water will the tank of "
              "the model hold?"),
    dict(doc="model", op="mul", pw=3, mu="inch", mus="inches", au="feet",
         s=[4, 5, 6, 8, 10],
         n=(20, 90, 1, 0), act=(1000, 100000),
         stem="A museum displays a scale model of a grain silo in which 1 inch "
              "represents {s} feet. The model silo holds {n} cubic inches of grain. "
              "How many cubic feet of grain can the actual silo hold?",
         back="A grain silo holds {n} cubic feet of grain. A museum builds a scale "
              "model of the silo in which 1 inch represents {s} feet. How many cubic "
              "inches of grain can the model silo hold?"),
    dict(doc="map", op="div", pw=2, mu="centimeter", mus="centimeters",
         au="kilometers",
         s=[2, 5, 10], n=(20, 200, 1, 1),
         stem="On a map of a state park, each centimeter represents {s} kilometers. "
              "The park has an actual area of {n} square kilometers. What is the area "
              "of the park on the map, in square centimeters?"),
    dict(doc="plan", op="div", pw=2, mu="inch", mus="inches", au="feet",
         s=[2, 4, 5], act=(60, 500),
         n=(3, 20, 1, 0),
         stem="A landscape designer draws a plan of a backyard in which 1 inch "
              "represents {s} feet. The real patio has an area of {n} square feet. "
              "How many square inches does the patio cover on the plan?"),
]


def scale_area(rng: random.Random, seed: int, *, frame=None, s=None, n=None,
               fmt=None, back=None) -> Item:
    """A scale applied to an area or a volume: the scale squared or cubed.

    The two volume frames also ask the way back (`back`), from the actual
    measure to the model's: every natural slip there lands above the key, as
    every one going forward lands below it, so the key letter moves."""
    fr = SA_FRAMES[frame] if frame is not None else rng.choice(SA_FRAMES)
    pw, op = fr["pw"], fr["op"]
    text = fr["stem"]
    if "back" in fr:
        if back is None:
            # going forward keys D and back keys A; three in ten back keeps
            # the template's letters near a quarter each
            back = rng.random() < 0.3
        if back:
            op, text = "div", fr["back"]
    s = q(s) if s is not None else q(rng.choice(fr["s"]))
    sp = s ** pw
    if n is None:
        lo, hi, step, places = fr["n"]
        drawn = q(rng.randrange(lo, hi + 1, step)) / 10 ** places
        n = drawn if op == "mul" else drawn * sp
    n = q(n)
    if n <= 0 or s <= 1:
        raise ItemError("a scale has to enlarge and a measure has to be positive")
    key = n * sp if op == "mul" else n / sp
    if places_needed(key, 7) > 2 or places_needed(n, 7) > 2:
        raise ItemError("the measures should print in two decimals")
    actual = key if op == "mul" else n
    lo, hi = fr.get("act", (0, None))
    if actual < lo or (hi is not None and actual > hi):
        raise ItemError("the actual classroom, plot, patio or tank would be an "
                        "unrealistic size")
    word = _POWER[pw]
    ss = _show(s)
    stem = text.format(s=ss, n=_show(n))
    P = {"kind": "rr_scale_area", "op": op, "power": pw, "scale": float(s),
         "given": float(n)}
    mu, au, doc = fr["mu"], fr["au"], fr["doc"]
    up = op == "mul"
    sym = "²" if pw == 2 else "³"
    mistakes = [
        (f"{'multiplied' if up else 'divided'} by the scale {ss} once, as for a "
         f"length, though each {word} {mu} stands for {ss}{sym} {word} {au}",
         n * s if up else n / s),
        (f"{'divided' if up else 'multiplied'} by {_show(sp)} instead of "
         f"{'multiplying' if up else 'dividing'}, though the "
         f"{'actual' if up else doc} measure is the "
         f"{'larger' if up else 'smaller'} one", n / sp if up else n * sp),
        (f"{'multiplied' if up else 'divided'} by {pw} × {ss} instead of {ss}{sym}",
         n * pw * s if up else n / (pw * s)),
    ]
    if pw == 2:
        mistakes.append((f"{'multiplied' if up else 'divided'} by {ss}³, as though "
                         "the measure were a volume", n * s ** 3 if up else n / s ** 3))
    else:
        mistakes.append((f"{'multiplied' if up else 'divided'} by {ss}², as though "
                         "the measure were an area", n * s ** 2 if up else n / s ** 2))
    rationale = (f"Each {mu} on the {doc} stands for {ss} "
                 f"{au}, so each {word} {mu} stands for {ss}{sym} = {_show(sp)} "
                 f"{word} {au}. "
                 + (f"The actual measure is {_show(n)} × {_show(sp)} = {_show(key)} "
                    f"{word} {au}." if up else
                    f"The measure on the {doc} is "
                    f"{_show(n)} ÷ {_show(sp)} = {_show(key)} {word} "
                    f"{fr['mus']}."))
    skill = "a scale applied to an area or a volume"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("rr.scale_area", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    picked = spread(key, mistakes, rng, weights=(1, 1.4, 3, 1))
    return mcq("rr.scale_area", skill, "hard", seed, stem, key, picked, rng,
               rationale, params=P)


# ========================================================== RATIO DIFFERENCE

# The larger amount is always named first, so the ratio is a to b with a > b.
# `ask` is the group the question asks for: "one" the larger, "two" the smaller.
RD_FRAMES = [
    dict(ask="two", L="brass players", S="woodwind players",
         Q="the number of woodwind players", m=(2, 12),
         ratios=[(5, 3), (7, 4), (5, 2), (8, 5), (7, 3), (9, 5), (4, 1)],
         stem="In a school band, the ratio of brass players to woodwind players is "
              "{a} to {b}. There are {d} more brass players than woodwind players. "
              "How many woodwind players are in the band?"),
    dict(ask="two", L="oats", S="nuts",
         Q="the weight of the nuts, in ounces,", m=(2, 15),
         ratios=[(5, 2), (7, 3), (9, 4), (4, 1), (8, 3), (11, 5)],
         stem="A granola recipe uses oats and nuts in a ratio of {a} to {b} by "
              "weight. A batch made from this recipe contains {d} ounces more oats "
              "than nuts. How many ounces of nuts are in the batch?"),
    dict(ask="one", L="Alvarez", S="Brooks",
         Q="Alvarez's vote count", m=(5, 40),
         ratios=[(5, 3), (7, 5), (9, 7), (8, 5), (11, 7), (13, 9)],
         stem="In an election for class president, the ratio of votes for Alvarez to "
              "votes for Brooks was {a} to {b}. Alvarez received {d} more votes than "
              "Brooks. How many votes did Alvarez receive?"),
    dict(ask="one", L="tomato plants", S="pepper plants",
         Q="the number of tomato plants", m=(2, 10),
         ratios=[(5, 2), (7, 4), (9, 5), (5, 3), (8, 3), (7, 2)],
         stem="A community garden has tomato plants and pepper plants in a ratio of "
              "{a} to {b}. If the garden has {d} more tomato plants than pepper "
              "plants, how many tomato plants does it have?"),
    dict(ask="two", L="Maya", S="Theo",
         Q="Theo's share, in dollars,", m=(4, 30), money=True,
         ratios=[(5, 3), (7, 3), (9, 5), (3, 1), (7, 5), (8, 5)],
         stem="The cost of a used canoe was split between Maya and Theo in a ratio "
              "of {a} to {b}. Maya paid ${d} more than Theo. How much, in dollars, "
              "did Theo pay?"),
    dict(ask="one", L="gravel", S="cement",
         Q="the volume of gravel, in cubic feet,", m=(2, 9),
         ratios=[(3, 1), (4, 1), (5, 2), (5, 1), (7, 2)],
         stem="A concrete mix contains gravel and cement in a ratio of {a} to {b} by "
              "volume. One load of the mix has {d} cubic feet more gravel than "
              "cement. How many cubic feet of gravel are in the load?"),
]


def ratio_difference(rng: random.Random, seed: int, *, frame=None, a=None, b=None,
                     d=None, fmt=None) -> Item:
    """A ratio a to b and how much larger the first amount is than the second.

    The key insight: the difference is a - b parts of the ratio, so one part is
    the difference divided by a - b, not by a, b or a + b."""
    fr = RD_FRAMES[frame] if frame is not None else rng.choice(RD_FRAMES)
    if a is None:
        a, b = rng.choice(fr["ratios"])
    a, b = int(a), int(b)
    if a - b < 2 or b < 1:
        raise ItemError("with a difference of one part the difference is the part")
    d = q(d) if d is not None else q((a - b) * rng.randrange(fr["m"][0], fr["m"][1] + 1))
    m = d / (a - b)
    if m.denominator != 1 or m < 2:
        raise ItemError("the difference has to be a whole number of parts")
    larger, smaller = a * m, b * m
    key = larger if fr["ask"] == "one" else smaller
    stem = fr["stem"].format(a=a, b=b, d=dec(d, 0))
    P = {"kind": "rr_ratio_difference", "a": a, "b": b, "d": float(d),
         "ask": fr["ask"]}
    L, S = fr["L"], fr["S"]
    asked, other = (L, S) if fr["ask"] == "one" else (S, L)
    t = a if fr["ask"] == "one" else b
    mistakes = [
        (f"found the amount for {other}, not {asked}",
         smaller if fr["ask"] == "one" else larger),
        ("found both amounts together", larger + smaller),
        (f"found one part, {dec(d, 0)} ÷ {a - b}, and stopped", m),
        (f"multiplied the difference {dec(d, 0)} by {t}, as though it were one part",
         d * t),
        (f"divided {dec(d, 0)} by {a + b}, as though it were the total, then "
         f"multiplied by {t}", d * t / (a + b)),
        (f"treated the {dec(d, 0)} as the amount for {L if fr['ask'] == 'two' else S} "
         "and scaled it by the ratio",
         d * b / a if fr["ask"] == "two" else d * a / b),
    ]
    if fr["ask"] == "one":
        mistakes.append(("gave the difference the item states", d))
    if not fr.get("money"):
        # a count of players, plants or votes is whole, and so is every option
        # a student would weigh; a quarter of a player gives itself away
        mistakes = [(why, v) for why, v in mistakes if q(v).denominator == 1]
    rationale = (f"A ratio of {a} to {b} gives {a} parts to {L} for every {b} parts "
                 f"to {S}, so the difference is {a} − {b} = {a - b} parts. Since "
                 f"{a - b} parts are {dec(d, 0)}, one part is {dec(d, 0)} ÷ {a - b} = "
                 f"{dec(m, 0)}, and {fr['Q']} is {t} × {dec(m, 0)} = {dec(key, 0)}.")
    skill = "a ratio and the difference of its two amounts"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("rr.ratio_difference", skill, "medium", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    picked = spread(key, mistakes, rng, weights=(1.2, 0.7, 1.2, 1.6))
    return mcq("rr.ratio_difference", skill, "medium", seed, stem, key, picked, rng,
               rationale, style="money" if fr.get("money") else "plain", params=P)
