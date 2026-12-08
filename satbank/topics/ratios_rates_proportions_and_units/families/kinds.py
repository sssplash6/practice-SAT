"""Math wave m1, item C2: the shapes the Bluebook practice tests ask that no
original template of this topic asks.

    partner_alt1         a part-to-part ratio, one part given: line segments, a
                         punch recipe, a school, an orchard (t6.m2.9)
    convert_alt1         one length factor in a story: a swim, a hike, a cable
                         spool, an object's speed (t4.m2.2, t10.m2.1)
    area_convert         an area carried to a smaller unit, the factor squared,
                         whole or decimal factors (t9.m2.23, t11.m2.27)
    ratio_expression     a ratio 1 to b, one group counted as a letter, the other
                         as an expression (t5.m1.17)
    rate_expression      an amount in terms of x over a time in terms of y, the
                         amount for another time (t9.m1.18)
    coverage_equation    a coverage rate used for more than one coat, as an
                         equation (t9.m1.25)
    accel_convert        a rate per second squared in another distance unit per
                         minute squared (t7.m2.26)
    pop_density_easy1    a count over an area: raccoons, deer, a town, bison
                         (t7.m2.4)
    part_rate            a fraction of a weekly or monthly amount, carried over
                         several periods (t6.m2.13)

Every wrong answer comes from a named pool, so a Bluebook item can name the
three it printed (`wrongs=[...]`), and a free draw takes the pool's own order.
"""

from __future__ import annotations

import random

from ....item import Item, ItemError, unit_word
from ..values import Q, dec, mcq, places_needed, q, spr, text_mcq, unambiguous

__all__ = ["partner_alt1", "convert_alt1", "area_convert", "ratio_expression",
           "rate_expression", "coverage_equation", "accel_convert",
           "pop_density_easy1", "part_rate"]


def pick(pool: dict, order: list, wrongs=None) -> list:
    """The named wrong answers: the caller's `wrongs` first, in its order, then
    the template's own order, then anything else in the pool."""
    keys = list(wrongs or [])
    for k in list(order) + list(pool):
        if k not in keys:
            keys.append(k)
    missing = [k for k in (wrongs or []) if k not in pool]
    if missing:
        raise KeyError(f"no such wrong answer in the pool: {missing}")
    return [pool[k] for k in keys if pool[k][1] is not None]


def _to_precision(key) -> Q:
    """The rounding step the key itself prints at: 2.9 rounds its wrong answers
    to tenths, 192 to whole numbers."""
    return Q(1, 10 ** places_needed(key, 3))


def _an_num(v) -> str:
    """'a' or 'an' before a whole number, by how it is read: an 83-square-mile
    area, an 11-square-mile area, a 131-square-mile area."""
    s = str(abs(int(q(v))))
    return "an" if s[0] == "8" or (len(s) % 3 == 2 and s[:2] in ("11", "18")) else "a"


def _whole(v):
    v = q(v)
    return v if v.denominator == 1 and v > 0 else None


# ============================================================== PARTNER, ALT 1

PA_FRAMES = [
    dict(ratios=[(6, 1), (5, 1), (4, 1), (3, 2), (5, 3), (7, 2), (8, 3), (1, 4), (2, 5)],
         seg=True,
         stem="The ratio of the length of line segment {P} to the length of line "
              "segment {Q} is {a} to {b}. If the length of line segment {G} is {n} "
              "{u}, what is the length, in {u}, of line segment {W}?"),
    dict(ratios=[(3, 2), (2, 1), (4, 3), (5, 2), (3, 1)], one="juice",
         two="sparkling water",
         stem="In a punch recipe, the ratio of cups of juice to cups of sparkling "
              "water is {a} to {b}. If {n} cups of {G} are used, how many cups of "
              "{W} are used?"),
    dict(ratios=[(15, 1), (18, 1), (20, 1), (24, 1), (25, 2), (16, 1)],
         one="students", two="teachers",
         stem="At a school, the ratio of students to teachers is {a} to {b}. If "
              "there are {n} {G} at the school, how many {W} are there?"),
    dict(ratios=[(7, 3), (5, 2), (4, 1), (9, 4), (3, 2)], one="apple trees",
         two="pear trees",
         stem="In an orchard, the ratio of apple trees to pear trees is {a} to {b}. "
              "There are {n} {G} in the orchard. How many {W} are in the orchard?"),
]

SEGMENTS = [("XY", "ZV"), ("AB", "CD"), ("PQ", "RS"), ("JK", "LM"), ("EF", "GH")]


def partner_alt1(rng: random.Random, seed: int, *, frame=None, a=None, b=None,
                 n=None, given: str | None = None, seg=None, unit=None, fmt=None,
                 wrongs=None) -> Item:
    """rr.partner in more situations: a ratio a to b, one quantity given."""
    fr = PA_FRAMES[frame] if frame is not None else rng.choice(PA_FRAMES)
    if a is None:
        a, b = rng.choice(fr["ratios"])
    a, b = q(a), q(b)
    given = given or rng.choice(["first", "second"])
    mine, theirs = (a, b) if given == "first" else (b, a)
    if a == b:
        raise ItemError("a ratio of a to a asks nothing")
    n = q(n) if n is not None else mine * rng.randrange(2, 20)
    mult = n / mine
    if mult.denominator != 1 or mult < 1:
        raise ItemError("the given amount is not a whole number of ratio units")
    key = theirs * mult
    if key == n:
        raise ItemError("the two amounts would be equal")
    if fr.get("seg"):
        P_, Q_ = seg or rng.choice(SEGMENTS)
        u = unit or rng.choice(["inches", "centimeters", "feet"])
        G, W = (P_, Q_) if given == "first" else (Q_, P_)
        stem = fr["stem"].format(P=P_, Q=Q_, a=dec(a, 0), b=dec(b, 0), n=dec(n, 0),
                                 u=u, G=G, W=W)
    else:
        G, W = (fr["one"], fr["two"]) if given == "first" else (fr["two"], fr["one"])
        stem = fr["stem"].format(a=dec(a, 0), b=dec(b, 0), n=dec(n, 0), G=G, W=W)
    P = {"kind": "rr_partner_alt1", "a": [a.numerator, a.denominator],
         "b": [b.numerator, b.denominator], "n": [n.numerator, n.denominator],
         "given": given}
    pool = {
        "inverted": (f"multiplied by {dec(mine, 0)} and divided by {dec(theirs, 0)}, "
                     "the ratio upside down", _whole(n * mine / theirs)),
        # with a term of 1 there is no division to skip, so the slip is not this
        "minus_term": (f"subtracted {dec(mine, 0)} from {dec(n, 0)} instead of "
                       "dividing by it", _whole(n - mine) if mine != 1 else None),
        "repeated": ("repeated the number the item already gave", n),
        "sum": ("found the two quantities together instead of the one asked for",
                n + key),
        "difference": ("took the difference of the two quantities", abs(n - key)),
        "term": ("gave a term of the ratio itself rather than the quantity it scales",
                 max(a, b)),
    }
    mistakes = pick(pool, ["inverted", "minus_term", "repeated", "sum"], wrongs)
    rationale = (f"{dec(a, 0)} to {dec(b, 0)} means every {dec(a, 0)} goes with "
                 f"{dec(b, 0)}. Since {dec(n, 0)} ÷ {dec(mine, 0)} = "
                 f"{dec(mult, 0)}, the other quantity is {dec(mult, 0)} × "
                 f"{dec(theirs, 0)} = {dec(key, 0)}.")
    skill = "scaling a part-to-part ratio"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("rr.partner_alt1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.partner_alt1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ============================================================== CONVERT, ALT 1

# (plural small, singular small, singular big, plural big, factor)
LENGTH_UNITS = [
    ("inches", "inch", "yard", "yards", 36),
    ("inches", "inch", "foot", "feet", 12),
    ("feet", "foot", "yard", "yards", 3),
    ("yards", "yard", "mile", "miles", 1760),
    ("centimeters", "centimeter", "meter", "meters", 100),
    ("meters", "meter", "kilometer", "kilometers", 1000),
    ("millimeters", "millimeter", "meter", "meters", 1000),
]
SWIM_UNITS = [LENGTH_UNITS[3], LENGTH_UNITS[5], LENGTH_UNITS[2]]
SWIMMERS = ["fish", "dolphin", "sea turtle", "seal", "salmon"]

CV_FRAMES = {
    "swim": ("easy", "A {who} swam a distance of {n} {f}. How far did the {who} swim, "
                     "in {t} ({said})?"),
    "hike": ("easy", "A hiker walked {n} {f} along a trail. How far did the hiker "
                     "walk, in {t} ({said})?"),
    "cable": ("easy", "A spool holds {n} {f} of electrical cable. How many {t} of "
                      "cable does the spool hold ({said})?"),
    "speed": ("medium", "An object's speed is {n} {f} per {per}. What is the object's "
                        "speed, in {t} per {per} ({said})?"),
}


def convert_alt1(rng: random.Random, seed: int, *, frame=None, n=None, op=None,
                 units=None, who=None, fmt=None, wrongs=None) -> Item:
    """rr.convert in a story: one stated length factor, applied once."""
    frame = frame or rng.choice(list(CV_FRAMES))
    difficulty, text = CV_FRAMES[frame]
    pool_units = SWIM_UNITS if frame in ("swim", "hike") else LENGTH_UNITS
    small, small1, big1, big, f = units or rng.choice(pool_units)
    f = q(f)
    op = op or rng.choice(["mul", "div"])
    if n is None:
        if op == "mul":
            n = q(rng.randrange(2, 400))
        else:
            k = q(rng.randrange(2, 200)) / (10 if rng.random() < 0.5 else 1)
            n = k * f
    n = q(n)
    if n <= 0 or n.denominator != 1:
        raise ItemError("the measure given has to be a whole number")
    key = n * f if op == "mul" else n / f
    if places_needed(key, 7) > 3:
        raise ItemError("the converted measure does not print in three decimals")
    from_u, to_u = (big, small) if op == "mul" else (small, big)
    said = f"1 {big1} = {dec(f, 0)} {small}"
    per = "hour" if f > 100 else "second"
    stem = text.format(who=who or rng.choice(SWIMMERS), n=dec(n, 0), f=from_u,
                       t=to_u, said=said, per=per)
    P = {"kind": "rr_convert_alt1", "n": [n.numerator, n.denominator],
         "factor": int(f), "op": op, "power": 1}
    pool = {
        "add": (f"added the {dec(f, 0)} instead of multiplying or dividing by it",
                n + f),
        "subtract": ("subtracted the two numbers, treating a conversion as a "
                     "difference", abs(n - f) if n != f else None),
        "inverted": (f"divided by {dec(f, 0)} where each {big1} is {dec(f, 0)} "
                     f"{small} and so multiplies" if op == "mul" else
                     f"multiplied by {dec(f, 0)} where {dec(f, 0)} {small} make one "
                     f"{big1} and so divide", n / f if op == "mul" else n * f),
        "reciprocal": (f"divided the {dec(f, 0)} by the measure rather than the "
                       f"measure by the {dec(f, 0)}", f / n),
        "factor_less": (f"used {dec(f - 1, 0)} {small} to the {big1} rather than "
                        f"{dec(f, 0)}", n * (f - 1) if op == "mul" else None),
    }
    order = (["add", "subtract", "inverted", "factor_less"] if op == "mul"
             else ["inverted", "subtract", "reciprocal", "add"])
    # a wrong answer prints at the key's precision, so 264 / 100 = 2.64 prints
    # as 3 beside 26,400: its name then says the rounding as well (task 5)
    step = _to_precision(key)
    for k, (why, v) in list(pool.items()):
        if v is not None and (q(v) / step).denominator != 1:
            pool[k] = (f"{why}, then rounded", v)
    mistakes = pick(pool, order, wrongs)
    rationale = (f"Each {big1} is {dec(f, 0)} {small}, so "
                 + (f"a number of {big} multiplies by {dec(f, 0)} to give {small}: "
                    f"{dec(n, 0)} × {dec(f, 0)} = {dec(key, places_needed(key, 3))}."
                    if op == "mul" else
                    f"the {small} divide by {dec(f, 0)} to give {big}: {dec(n, 0)} ÷ "
                    f"{dec(f, 0)} = {dec(key, places_needed(key, 3))}."))
    skill = "converting between two units" if frame != "speed" else \
        "converting the units of a rate"
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if fmt == "spr":
        return spr("rr.convert_alt1", skill, difficulty, seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.convert_alt1", skill, difficulty, seed, stem, key, mistakes, rng,
               rationale, round_to=_to_precision(key), params=P)


# ================================================================ AREA CONVERT

# (plural big, singular big, plural small, factor)
AREA_WHOLE = [("miles", "mile", "yards", 1760), ("kilometers", "kilometer", "meters", 1000),
              ("feet", "foot", "inches", 12), ("yards", "yard", "feet", 3),
              ("meters", "meter", "centimeters", 100)]
AREA_DECIMAL = [("nautical miles", "nautical mile", "kilometers", Q(1852, 1000)),
                ("inches", "inch", "centimeters", Q(254, 100)),
                ("miles", "mile", "kilometers", Q(1609, 1000)),
                ("feet", "foot", "meters", Q(3048, 10000)),
                ("yards", "yard", "meters", Q(9144, 10000))]

AC_FRAMES = {
    "town": (AREA_WHOLE[:2], "A certain town has an area of {n} square {big}. What is "
                             "the area, in square {small}, of this town ({said})?"),
    "farm": (AREA_WHOLE[:2], "A farm covers {n} square {big}. What is the area of the "
                             "farm, in square {small} ({said})?"),
    "rug": (AREA_WHOLE[2:], "A rectangular rug has an area of {n} square {big}. What "
                            "is the area of the rug, in square {small} ({said})?"),
    "equiv_k": (AREA_DECIMAL, "An area of {n} square {big} is equivalent to k square "
                              "{small}. To the nearest tenth, what is the value of k "
                              "({said})?"),
}


def area_convert(rng: random.Random, seed: int, *, frame=None, n=None, units=None,
                 n_places=None, fmt=None, wrongs=None) -> Item:
    """An area in a larger unit carried to a smaller one: the factor, squared."""
    frame = frame or rng.choice(list(AC_FRAMES))
    choices, text = AC_FRAMES[frame]
    big, big1, small, f = units or rng.choice(choices)
    f = q(f)
    rounded = frame == "equiv_k"
    if n is None:
        if frame == "rug":
            # a rug of 6 to 60 square feet, but at most about 15 square yards or
            # 12 square meters: a 60-square-meter rug is a floor (review, m1)
            n = q(rng.randrange(6, 60) if big == "feet" else rng.randrange(2, 13))
        elif rounded:
            n = q(rng.randrange(10, 99)) if rng.random() < 0.5 else \
                q(rng.randrange(101, 999)) / 10
        else:
            n = q(rng.randrange(101, 999)) / 100
    n = q(n)
    if n <= 0:
        raise ItemError("an area has to be positive")
    exact = n * f ** 2
    key = unambiguous(exact, Q(1, 10)) if rounded else exact
    if not rounded and places_needed(key, 7) > 3:
        raise ItemError("the area does not print exactly")
    shown_n = dec(n, n_places if n_places is not None else places_needed(n, 3))
    shown_f = dec(f, places_needed(f, 4))
    said = f"1 {big1} = {shown_f} {small}"
    stem = text.format(n=shown_n, big=big, small=small, said=said)
    P = {"kind": "rr_area_convert", "n": float(n), "factor": float(f),
         "places": 1 if rounded else None}
    pool = {
        "once": (f"multiplied by {shown_f} once, as though an area converted like a "
                 "length", n * f),
        "reciprocal_once": (f"divided {shown_f} by the area, and only once",
                            f / n),
        "reciprocal_squared": (f"divided {shown_f}² by the area rather than "
                               f"multiplying the area by it", f ** 2 / n),
        "inverted": (f"divided by {shown_f}² where each square {big1} is "
                     f"{shown_f}² square {small} and so multiplies", n / f ** 2),
        "doubled": (f"multiplied by 2 × {shown_f}, doubling the factor instead of "
                    "squaring it", n * 2 * f),
    }
    mistakes = pick(pool, ["once", "reciprocal_once", "reciprocal_squared",
                           "inverted", "doubled"], wrongs)
    sq = f ** 2
    rationale = (f"Each {big1} is {shown_f} {small}, so each square {big1} is "
                 f"{shown_f} × {shown_f} = {dec(sq, places_needed(sq, 8))} square "
                 f"{small}. The area is {shown_n} × {dec(sq, places_needed(sq, 8))} = "
                 f"{dec(exact, places_needed(exact, 8))} square {small}"
                 + (f", which is {dec(key, 1)} to the nearest tenth." if rounded else "."))
    skill = "converting between two units of area"
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    step = Q(1, 10) if rounded else _to_precision(key)
    if fmt == "spr":
        return spr("rr.area_convert", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, round_to=step if rounded else None, params=P)
    return mcq("rr.area_convert", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, places=1 if rounded else None, round_to=step, params=P)


# ============================================================ RATIO EXPRESSION

RE_FRAMES = [
    dict(b=(10, 30), one="coaches", two="athletes",
         stem="At a particular track meet, the ratio of coaches to athletes is 1 to "
              "{b}. If there are {v} {G} at the track meet, which of the following "
              "expressions represents the number of {W} at the track meet?"),
    dict(b=(5, 12), one="counselors", two="campers",
         stem="At a summer camp, the ratio of counselors to campers is 1 to {b}. If "
              "there are {v} {G} at the camp, which expression represents the number "
              "of {W} at the camp?"),
    dict(b=(8, 15), one="roosters", two="hens",
         stem="On a farm, the ratio of roosters to hens is 1 to {b}. If the farm has "
              "{v} {G}, which expression represents the number of {W} on the farm?"),
    dict(b=(30, 50), one="buses", two="students",
         stem="For a school trip, the ratio of buses to students is 1 to {b}. If "
              "there are {v} {G} on the trip, which of the following expressions "
              "represents the number of {W} on the trip?"),
]


def ratio_expression(rng: random.Random, seed: int, *, frame=None, b=None,
                     given: str | None = None, var=None, wrongs=None) -> Item:
    """A ratio 1 to b with one group counted as a letter: the other, as an expression."""
    fr = RE_FRAMES[frame] if frame is not None else rng.choice(RE_FRAMES)
    b = int(b) if b is not None else rng.randrange(fr["b"][0], fr["b"][1] + 1)
    given = given or ("first" if rng.random() < 0.7 else "second")
    v = var or rng.choice(["x", "n", "k"])
    if b < 2:
        raise ItemError("a ratio of 1 to 1 makes the two groups equal")
    G, W = (fr["one"], fr["two"]) if given == "first" else (fr["two"], fr["one"])
    stem = fr["stem"].format(b=b, v=v, G=G, W=W)
    times, over = f"{b}{v}", f"{v}/{b}"
    key = times if given == "first" else over
    P = {"kind": "rr_ratio_expression", "b": b, "given": given, "var": v}
    pool = {
        "divided": (f"divided by {b} where each of the {G} goes with {b} {W} and so "
                    "multiplies", over),
        "multiplied": (f"multiplied by {b} where {b} of the {G} go with each of the "
                       f"{W} and so divide", times),
        "added": (f"added {b} instead of scaling by it", f"{v} + {b}"),
        "subtracted": (f"subtracted {b} instead of scaling by it", f"{v} − {b}"),
        "reciprocal": (f"divided {b} by {v}, the expression upside down", f"{b}/{v}"),
    }
    del pool["multiplied" if given == "first" else "divided"]
    order = ["divided", "added", "reciprocal"] if given == "first" else \
        ["multiplied", "subtracted", "reciprocal"]
    wrong = pick(pool, order, wrongs)
    rationale = (f"1 to {b} means {b} {fr['two']} for every one of the "
                 f"{fr['one']}, so " +
                 (f"{v} {fr['one']} go with {b} × {v} = {b}{v} {fr['two']}."
                  if given == "first" else
                  f"{v} {fr['two']} go with {v} ÷ {b} = {v}/{b} {fr['one']}."))
    return text_mcq("rr.ratio_expression", "a ratio written as an expression", "easy",
                    seed, stem, key, wrong, rng, rationale, params=P)


# ============================================================= RATE EXPRESSION

RX_FRAMES = [
    "A landscaper uses a hose that puts {a}x ounces of water in a bucket in {t1}y "
    "minutes. Which expression represents the number of ounces of water the hose "
    "puts in the bucket in {t2}y minutes at this rate?",
    "A printer prints {a}x pages in {t1}y minutes. Which expression represents the "
    "number of pages the printer prints in {t2}y minutes at this rate?",
    "A bakery makes {a}x loaves of bread in {t1}y hours. At this rate, which "
    "expression represents the number of loaves the bakery makes in {t2}y hours?",
]


def _coef_x(c) -> str:
    """792x/5, the way the option prints a fraction times x; 12x when whole."""
    c = q(c)
    top = "x" if c.numerator == 1 else f"{c.numerator}x"
    return top if c.denominator == 1 else f"{top}/{c.denominator}"


def rate_expression(rng: random.Random, seed: int, *, frame=None, a=None, t1=None,
                    t2=None, wrongs=None) -> Item:
    """An amount ax over a time t1*y, carried to another time t2*y."""
    text = RX_FRAMES[frame] if frame is not None else rng.choice(RX_FRAMES)
    a = int(a) if a is not None else rng.randrange(12, 151)
    t1 = int(t1) if t1 is not None else rng.randrange(2, 10)
    t2 = int(t2) if t2 is not None else rng.randrange(2, 16)
    if t1 == t2:
        raise ItemError("the same time twice asks nothing")
    k = Q(a * t2, t1)
    if k.denominator == 1:
        raise ItemError("a whole coefficient makes the key the only option without a bar")
    stem = text.format(a=a, t1=t1, t2=t2)
    key = _coef_x(k)
    P = {"kind": "rr_rate_expression", "a": a, "t1": t1, "t2": t2}
    pool = {
        "divided": (f"divided {t2} by {a} × {t1} instead of multiplying {a} by "
                    f"{t2}/{t1}", _coef_x(Q(t2, a * t1))),
        "inverted_time": (f"scaled by {t1}/{t2}, the time ratio upside down",
                          _coef_x(Q(a * t1, t2))),
        "reciprocal": ("turned the coefficient of the right expression upside down",
                       _coef_x(Q(t1, a * t2))),
        "one_unit": (f"found the amount for one unit of time and stopped",
                     _coef_x(Q(a, t1))),
    }
    wrong = pick(pool, ["divided", "inverted_time", "reciprocal", "one_unit"], wrongs)
    rationale = (f"The rate is {a}x ÷ {t1}y = ({a}/{t1})(x/y) per unit of time, and "
                 f"in {t2}y that comes to ({a}/{t1})(x/y) × {t2}y = {key}; the y "
                 f"cancels.")
    return text_mcq("rr.rate_expression", "a rate written in two variables", "medium",
                    seed, stem, key, wrong, rng, rationale, params=P)


# =========================================================== COVERAGE EQUATION

CO_FRAMES = [
    dict(c=(150, 400, 10), out="S", var="w",
         stem="One gallon of stain will cover {c} square feet of a surface. A yard "
              "has a total fence area of w square feet. Which equation represents "
              "the total amount of stain S, in gallons, needed to stain the fence in "
              "this yard {times}?"),
    dict(c=(250, 450, 10), out="P", var="A",
         stem="One can of paint covers {c} square feet. The walls of a room have a "
              "total area of A square feet. Which equation represents the number of "
              "cans of paint, P, needed to give the walls {coats}?"),
    dict(c=(1000, 5000, 100), out="B", var="L",
         stem="One bag of grass seed covers {c} square feet of lawn. A park has a "
              "lawn area of L square feet. Which equation represents the number of "
              "bags of seed, B, needed to seed the whole lawn {times}?"),
]
_TIMES = {2: ("twice", "two coats of paint"), 3: ("three times", "three coats of paint")}


def coverage_equation(rng: random.Random, seed: int, *, frame=None, c=None, k=None,
                      wrongs=None) -> Item:
    """One unit covers c square feet; k coats of an area w, as an equation."""
    fr = CO_FRAMES[frame] if frame is not None else rng.choice(CO_FRAMES)
    lo, hi, step = fr["c"]
    c = int(c) if c is not None else rng.randrange(lo, hi + 1, step)
    k = int(k) if k is not None else rng.choice([2, 2, 3])
    if c % k:
        raise ItemError("the coverage per coat should divide evenly")
    o, w = fr["out"], fr["var"]
    times, coats = _TIMES[k]
    stem = fr["stem"].format(c=f"{c:,}", times=times, coats=coats)
    key = f"{o} = {w}/{c // k}"
    P = {"kind": "rr_coverage_equation", "c": c, "k": k, "out": o, "var": w}
    pool = {
        "once": (f"found the amount for one coat, not {k}", f"{o} = {w}/{c}"),
        "times": ("multiplied the area by the coverage instead of dividing",
                  f"{o} = {c}{w}"),
        "times_coats": ("multiplied by the coverage and by the number of coats",
                        f"{o} = {c * k}{w}"),
        "over_coats": ("divided the coverage by the number of coats, then multiplied "
                       "the area by it", f"{o} = {c // k}{w}"),
        "divided_more": ("divided by the number of coats instead of multiplying by it",
                         f"{o} = {w}/{c * k}"),
    }
    wrong = pick(pool, ["once", "times", "times_coats", "divided_more"], wrongs)
    rationale = (f"{k} coats cover the area {k} times, {k}{w} square feet in all, and "
                 f"each unit covers {c:,}, so {o} = {k}{w}/{c} = {w}/{c // k}.")
    return text_mcq("rr.coverage_equation", "a rate written as an equation", "medium",
                    seed, stem, key, wrong, rng, rationale, params=P)


# ============================================================== ACCEL CONVERT

AX_FRAMES = [
    dict(v=(10, 99), small="meters", big="mile", bigs="miles", D=1609,
         stem="The speed of a vehicle is increasing at a rate of {v} meters per "
              "second squared. What is this rate, in miles per minute squared, "
              "rounded to the nearest tenth? (Use 1 mile = 1,609 meters.)"),
    dict(v=(5, 40), small="feet", big="meter", bigs="meters", D=Q(328, 100),
         stem="An elevator's speed increases at a rate of {v} feet per second "
              "squared. What is this rate, in meters per minute squared, rounded to "
              "the nearest tenth? (Use 1 meter = 3.28 feet.)"),
    dict(v=(5, 30), small="meters", big="kilometer", bigs="kilometers", D=1000,
         stem="A cyclist speeds up at a rate of {v} meters per second squared. What "
              "is this rate, in kilometers per minute squared, rounded to the nearest "
              "tenth? (Use 1 kilometer = 1,000 meters.)"),
]


def accel_convert(rng: random.Random, seed: int, *, frame=None, v=None, fmt=None,
                  wrongs=None) -> Item:
    """A rate per second squared, carried to another distance unit per minute squared."""
    fr = AX_FRAMES[frame] if frame is not None else rng.choice(AX_FRAMES)
    v = q(v) if v is not None else q(rng.randrange(fr["v"][0], fr["v"][1] + 1)) / 10
    if v <= 0:
        raise ItemError("a rate has to be positive")
    D, T = q(fr["D"]), q(60)
    Ds = dec(D, places_needed(D, 4))
    exact = v * T ** 2 / D
    key = unambiguous(exact, Q(1, 10))
    stem = fr["stem"].format(v=dec(v, 1))
    P = {"kind": "rr_accel_convert", "v": float(v), "D": float(D), "T": 60}
    pool = {
        "time_once": ("converted the seconds to minutes only once, though the time "
                      "is squared", v * T / D),
        "both_wrong": (f"multiplied by {Ds} and divided by 60: the distance factor "
                       "upside down and the time used once", v * D / T),
        "factor_over": (f"divided {Ds} by the rate", D / v),
        "no_distance": (f"converted the time and never the {fr['small']}", v * T ** 2),
        "distance_inverted": (f"multiplied by {Ds} where {fr['small']} divide into "
                              f"{fr['bigs']}", v * T ** 2 * D),
    }
    mistakes = pick(pool, ["time_once", "both_wrong", "factor_over", "no_distance"],
                    wrongs)
    rationale = (f"A minute is 60 seconds, so a minute squared is 60² = 3,600 seconds "
                 f"squared, and the rate multiplies by 3,600; each {fr['big']} is "
                 f"{Ds} {fr['small']}, so it divides by {Ds}: {dec(v, 1)} × 3,600 ÷ "
                 f"{Ds} = {dec(exact, places_needed(exact, 3))}, or {dec(key, 1)} to "
                 f"the nearest tenth.")
    skill = "converting both units of a rate"
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if fmt == "spr":
        return spr("rr.accel_convert", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, round_to=Q(1, 10), params=P)
    return mcq("rr.accel_convert", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, places=1, params=P)


# ========================================================== POP DENSITY, EASY 1

PD_FRAMES = [
    dict(area=(40, 300), d=(5, 40), unit="mile",
         stem="The number of raccoons in {an} {a}-square-mile area is estimated to be "
              "{n}. What is the estimated population density, in raccoons per square "
              "mile, of this area?"),
    dict(area=(20, 200), d=(10, 50), unit="mile",
         stem="A wildlife survey counted {n} white-tailed deer in a forest with an "
              "area of {a} square miles. What is the population density of deer in "
              "the forest, in deer per square mile?"),
    dict(area=(5, 60), d=(500, 4000), dstep=50, unit="mile",
         stem="A town has a population of {n} people and an area of {a} square "
              "miles. What is the population density of the town, in people per "
              "square mile?"),
    dict(area=(50, 400), d=(2, 8), unit="kilometer",
         stem="A nature preserve with an area of {a} square kilometers is home to an "
              "estimated {n} bison. What is the estimated population density, in "
              "bison per square kilometer, of the preserve?"),
]


def pop_density_easy1(rng: random.Random, seed: int, *, frame=None, area=None,
                      count=None, fmt=None, wrongs=None) -> Item:
    """An easy rr.pop_density: a count over an area, the density asked."""
    fr = PD_FRAMES[frame] if frame is not None else rng.choice(PD_FRAMES)
    a = q(area) if area is not None else q(rng.randrange(fr["area"][0], fr["area"][1] + 1))
    if count is None:
        d = q(rng.randrange(fr["d"][0], fr["d"][1] + 1, fr.get("dstep", 1)))
        count = a * d
    n = q(count)
    key = n / a
    if key.denominator != 1 or key <= 1 or a <= 1:
        raise ItemError("the density has to be a whole number above 1")
    stem = fr["stem"].format(a=dec(a, 0), n=dec(n, 0), an=_an_num(a))
    P = {"kind": "rr_pop_density_easy1", "area": float(a), "count": float(n)}
    pool = {
        "area": (f"gave the area, not the number per square {fr['unit']}", a),
        "inverted": ("divided the area by the count, the rate upside down",
                     a / n if places_needed(a / n, 4) <= 3 else None),
        "subtract": ("subtracted the area from the count", n - a if n > a else None),
        "add": ("added the area and the count", n + a),
    }
    mistakes = pick(pool, ["area", "inverted", "subtract", "add"], wrongs)
    rationale = (f"Population density is the count divided by the area: "
                 f"{dec(n, 0)} ÷ {dec(a, 0)} = {dec(key, 0)} per square {fr['unit']}.")
    skill = "a population density"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("rr.pop_density_easy1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.pop_density_easy1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ================================================================== PART RATE

PR_FRAMES = [
    dict(base=(120, 400), period="week", money=True,
         stem="{who} saves {p}/{q} of the ${A} {she} earns each week from {her} job. "
              "If {who} continues to save at this rate, how much money, in dollars, "
              "will {who} save in {n} weeks?"),
    dict(base=(120, 600), period="week", money=False,
         stem="A farm sells {p}/{q} of the {A} eggs its hens lay each week. At this "
              "rate, how many eggs will the farm sell in {n} weeks?"),
    dict(base=(60, 500), period="month", money=False,
         stem="A school recycles {p}/{q} of the {A} pounds of paper it uses each "
              "month. At this rate, how many pounds of paper will the school recycle "
              "in {n} months?"),
]
_FRACTIONS = [(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (2, 5), (3, 5), (3, 8), (5, 8)]
_SAVERS = [("Brian", "he", "his"), ("Lucia", "she", "her"), ("Omar", "he", "his"),
           ("Keiko", "she", "her"), ("Dante", "he", "his")]


def part_rate(rng: random.Random, seed: int, *, frame=None, frac=None, base=None,
              periods=None, who=None, fmt=None, wrongs=None) -> Item:
    """A fraction of a weekly or monthly amount, carried over several periods."""
    fr = PR_FRAMES[frame] if frame is not None else rng.choice(PR_FRAMES)
    p, qd = frac or rng.choice(_FRACTIONS)
    f = Q(p, qd)
    if base is None:
        lo, hi = fr["base"]
        base = qd * rng.randrange(-(-lo // qd), hi // qd + 1)
    A = q(base)
    n = int(periods) if periods is not None else rng.randrange(3, 13)
    if A * f != int(A * f) or n < 2 or not 0 < f < 1:
        raise ItemError("one period's part has to be a whole number")
    key = A * f * n
    name, she, her = who or rng.choice(_SAVERS)
    stem = fr["stem"].format(who=name, she=she, her=her, p=p, q=qd, A=dec(A, 0), n=n)
    P = {"kind": "rr_part_rate", "p": p, "q": qd, "base": float(A), "periods": n}
    per = fr["period"]
    pool = {
        "one_period": (f"found one {per}'s amount and stopped", A * f),
        "complement": (f"found the part not kept, 1 − {p}/{qd} of the total",
                       (1 - f) * A * n),
        "whole": (f"never took the {p}/{qd}", A * n),
        "inverted": (f"divided by {p}/{qd} instead of multiplying by it",
                     A * n / f if (A * n / f).denominator == 1 else None),
    }
    mistakes = pick(pool, ["one_period", "complement", "whole", "inverted"], wrongs)
    rationale = (f"Each {per}, {p}/{qd} of {dec(A, 0)} is {dec(A * f, 0)}, and over "
                 f"{n} {per}s that is {dec(A * f, 0)} × {n} = {dec(key, 0)}.")
    skill = "a fractional rate carried over time"
    fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
    if fmt == "spr":
        return spr("rr.part_rate", skill, "medium", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.part_rate", skill, "medium", seed, stem, key, mistakes, rng,
               rationale, style="money" if fr["money"] else "plain", params=P)
