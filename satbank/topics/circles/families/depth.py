"""Difficulty depth for Circles (math wave m2).

The topic drew 28% hard at the start of m2. The six hard templates here each
take a skill the official items show and add the step or the insight that the
hard official items add to it:

  arc_hard1                 an arc and its degree measure give the circle's
                            radius or area, not just its circumference (3.7, 3.10)
  arc_pair_hard1            the other arc of 3.1, with the central angle given
                            in radians (3.1, 2.4)
  diameters_arcs_hard1      t9.m1.12 run backwards: one arc's length gives the
                            circumference or the radius
  inscribed_square_hard1    t9.m2.24 with areas: the square's area is 2r²
  axis_tangent_hard1        t10.m1.23 with the equation in general form and the
                            constant unknown (3.2, 3.9)
  diameter_endpoints_hard1  t10.m2.20 carried through to a coefficient of the
                            expanded equation (3.9)

and two easy templates keep the easy share above 30% once the hard ones are
in: the center as the midpoint of a diameter (t10.m2.20) and a point read off
a circle in standard form (1.2, 2.7).

None of these calls a helper an older template calls except the shared
spelling functions in render.py and the figure drawer in figures.py, which
only read their arguments; every pool here is a new list.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as F

from ....exact import E, PI
from ....expr import sign_join
from ....item import Item, ItemError, Mis, assemble, assemble_text, gridin_mistakes
from ..figures import circle_with_points
from ..render import MINUS, coef_term, num, pi_back, point, standard_equation

__all__ = ["arc_hard1", "arc_pair_hard1", "diameters_arcs_hard1",
           "inscribed_square_hard1", "axis_tangent_hard1", "diameter_endpoints_hard1",
           "diameter_endpoints_easy1", "point_on_easy1"]

# (plural, singular); None prints no unit at all, as several official items do
DEPTH_UNITS = (None, ("inches", "inch"), ("centimeters", "centimeter"),
               ("feet", "foot"), ("meters", "meter"))
DEPTH_PAIRS = (("A", "B"), ("A", "C"), ("M", "N"), ("P", "Q"), ("R", "S"), ("J", "K"))


def _spread(rng: random.Random, key, pool: list[Mis], weights, signed: bool = False,
            must: Mis | None = None) -> list[Mis]:
    """Three named wrong answers, some below the key and some above it.

    Options print in ascending order, so how many of the three sit below the
    key decides its letter. `weights[n]` is how often n of them sit below;
    each template sets it so that, over its asks, every letter is keyed about
    a quarter of the time. Every option is still a named misconception.
    `must`, when given, is a wrong answer from the pool that always prints.
    """
    seen, lo, hi = {key}, [], []
    for m in pool:
        if m.value is None or m.value in seen or (not signed and float(m.value) <= 0):
            continue
        seen.add(m.value)
        (lo if float(m.value) < float(key) else hi).append(m)
    if must is not None:
        if must not in lo and must not in hi:
            raise ItemError("the wrong answer that must print is not in the pool")
        low = must in lo
        (lo if low else hi).remove(must)
        feasible = [n for n in range(4) if (n >= 1 if low else n <= 2)
                    and n - low <= len(lo) and 3 - n - (not low) <= len(hi) and weights[n]]
        if not feasible:
            raise ItemError("the pool cannot put the key in any planned place")
        n = rng.choices(feasible, weights=[weights[i] for i in feasible])[0]
        for _ in range(12):
            picked = [must] + rng.sample(lo, n - low) + rng.sample(hi, 3 - n - (not low))
            if not signed or any((float(m.value) < 0) == (float(key) < 0) for m in picked):
                return picked
        raise ItemError("no choice of wrong answers shares the key's sign")
    feasible = [n for n in range(4) if n <= len(lo) and 3 - n <= len(hi) and weights[n]]
    if not feasible:
        raise ItemError("the pool cannot put the key in any planned place")
    n = rng.choices(feasible, weights=[weights[i] for i in feasible])[0]
    for _ in range(12):
        picked = rng.sample(lo, n) + rng.sample(hi, 3 - n)
        # a signed key is never the only option of its sign (item.assemble's
        # rule); choosing so here keeps assemble from swapping one out
        if not signed or any((float(m.value) < 0) == (float(key) < 0) for m in picked):
            return picked
    raise ItemError("no choice of wrong answers shares the key's sign")


def _par(v) -> str:
    """A number as it sits inside a sum: 3, or (−3) when negative."""
    return f"({num(v)})" if v < 0 else num(v)


def _amount(text: str, unit) -> str:
    return f"{text} {unit[0]}" if unit else text


def _in(noun: str, unit, square: bool = False) -> str:
    """'the area, in square inches,' or plain 'the area' when no unit prints."""
    if not unit:
        return f"the {noun}"
    return f"the {noun}, in {'square ' if square else ''}{unit[0]},"


# ============================================= arc and degree measure (hard)

HARD_ANGLES = (20, 24, 30, 36, 40, 45, 60, 72, 80, 90, 120, 135, 144, 150)


def arc_hard1(rng: random.Random, seed: int) -> Item:
    """An arc's length and degree measure give the radius or the area (3.7, 3.10).

    3.7 stops at the circumference; this goes on to the radius, or through it
    to the area, which is where the mistakes about which formula to use come in.
    """
    theta = rng.choice(HARD_ANGLES)
    r = rng.randint(3, 30)
    length = E(F(r * theta, 180), 1)
    if length.coef.denominator > 2:
        raise ItemError("an arc printed with a denominator over 2 is not SAT-tidy")
    unit = rng.choice(DEPTH_UNITS)
    a, b = rng.choice(DEPTH_PAIRS)
    ask = rng.choice(["area", "radius"])
    fmt = "spr" if ask == "radius" and rng.random() < 0.3 else "mcq"
    R = E(r)
    if ask == "area":
        key = PI * R ** 2
        pool = [
            Mis("gave the area of the sector the arc bounds, not of the whole circle",
                key * E(F(theta, 360))),
            Mis("used 180° for a whole circle, so the radius came out half as long",
                PI * (R / E(2)) ** 2),
            Mis("gave the circumference, not the area", E(2) * PI * R),
            Mis("found the radius and stopped", R),
            Mis("used the diameter in the area formula in place of the radius",
                PI * (E(2) * R) ** 2),
            Mis("mixed up the two formulas and used 2πr² for the area", E(2) * PI * R ** 2),
        ]
        weights = (0, 1, 1, 2)
        asked = f"What is {_in('area', unit, square=True)} of the circle?"
    else:
        key = R
        pool = [
            Mis("used 180° for a whole circle, so the circumference came out half as long",
                R / E(2)),
            Mis("divided the arc length by π and stopped", length / PI),
            Mis("gave the diameter, not the radius", E(2) * R),
            Mis("found the circumference and stopped", E(2) * PI * R),
            Mis("gave the area of the circle, not its radius", PI * R ** 2),
        ]
        weights = (2, 1, 1, 0)
        asked = f"What is {_in('radius', unit)} of the circle?"
    say = _amount(length.plain(), unit)
    stem = rng.choice([
        f"Points {a} and {b} lie on a circle with center O. The measure of arc {a}{b} is "
        f"{theta}°, and the length of arc {a}{b} is {say}. {asked}",
        f"On a circle, an arc with a central angle of {theta}° has a length of {say}. {asked}",
        f"In a circle with center O, central angle {a}O{b} measures {theta}° and cuts off "
        f"an arc {a}{b} of length {say}. {asked}",
    ])
    C = E(2) * PI * R
    rationale = (f"The arc is {theta}/360 of the circle, so the circumference is "
                 f"{length.plain()} ÷ ({theta}/360) = {C.plain()}. Then 2πr = {C.plain()} "
                 f"gives r = {r}" + (f", and the area is π({r})² = {key.plain()}."
                                     if ask == "area" else "."))
    P = {"kind": "circles_arc_hard1", "theta": theta, "length": float(length), "ask": ask}
    if fmt == "spr":
        return Item("circles.arc_hard1", "arc length", "hard", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _spread(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.arc_hard1", "arc length", "hard", seed, stem, "mcq", key, letter,
                rationale, choices, reasons, latex, params=P)


# ================================== the other arc, angle in radians (hard)

# central angles under a half turn, as fractions of pi
RADIAN_ANGLES = (F(1, 6), F(1, 5), F(1, 4), F(1, 3), F(2, 5), F(5, 12), F(1, 2), F(7, 12),
                 F(3, 5), F(2, 3), F(3, 4), F(4, 5), F(5, 6), F(2, 9), F(4, 9), F(5, 9),
                 F(7, 9), F(3, 10), F(7, 10))


def arc_pair_hard1(rng: random.Random, seed: int) -> Item:
    """3.1 with the central angle in radians: one arc gives the other.

    The angle has to be read as a share of 2π, not of 360 (2.4 is the radian
    side of the same circle), and either arc can be the one given.
    """
    c = rng.choice(RADIAN_ANGLES)
    a_, b_ = c.numerator, c.denominator
    ask = rng.choice(["major", "minor"])
    t = rng.randint(1, 9)
    with_pi = rng.random() < 0.6
    unit = rng.choice(DEPTH_UNITS)
    u = E(t, 1) if with_pi else E(t)
    whole = u * E(2 * b_)
    minor, major = u * E(a_), u * E(2 * b_ - a_)
    if ask == "major":
        given, key = minor, major
        pool = [
            Mis("gave the whole circumference instead of the rest of the circle", whole),
            Mis("added the given arc to the circumference instead of subtracting it",
                whole + given),
            Mis("gave the arc that was already given", given),
            Mis("halved the circumference instead of subtracting the given arc",
                whole / E(2)),
            Mis("used π radians for a whole turn, so the circle came out half as long",
                whole / E(2) - given),
            Mis("halved the remaining arc", key / E(2)),
        ]
        weights = (0, 1, 1, 2)
    else:
        given, key = major, minor
        pool = [
            Mis("gave the whole circumference instead of the rest of the circle", whole),
            Mis("gave the arc that was already given", given),
            Mis("halved the circumference instead of subtracting the given arc",
                whole / E(2)),
            Mis("halved the remaining arc", key / E(2)),
            Mis("took the angle's share of the given arc instead of the whole circle",
                given * E(F(a_, 2 * b_))),
        ]
        weights = (2, 1, 1, 0)
    p, q, s, d = rng.choice([("A", "B", "C", "D"), ("P", "Q", "R", "S"), ("J", "K", "L", "M"),
                             ("E", "F", "G", "H")])
    # p and s bound the marked minor arc, d lies on it, q on the major arc
    deg = 180 * c
    start = rng.choice((20, 40, 60, 110, 135, 150, 200, 250, 300, 340))
    fig = circle_with_points({p: start, q: (start + 180 + float(deg) / 2) % 360,
                              s: (start + float(deg)) % 360,
                              d: (start + float(deg) / 2) % 360},
                             radii=(p, s), angle=(p, s), angle_label=None)
    angle = pi_back(E(c, 1))
    minor_name, major_name = f"{p}{d}{s}", f"{p}{q}{s}"
    have, want = (minor_name, major_name) if ask == "major" else (major_name, minor_name)
    say = _amount(given.plain(), unit)
    stem = rng.choice([
        f"In the circle shown, O is the center and the measure of angle {p}O{s} is {angle} "
        f"radians. The length of arc {have} is {say}. What is {_in('length', unit)} of arc "
        f"{want} ?",
        f"The circle shown has center O. Angle {p}O{s} has a measure of {angle} radians, and "
        f"arc {have} has a length of {say}. What is {_in('length', unit)} of arc {want} ?",
    ])
    f = F(a_, 2 * b_)
    if ask == "major":
        rationale = (f"A full turn is 2π radians, so arc {minor_name} is ({angle}) ÷ 2π = "
                     f"{f.numerator}/{f.denominator} of the circle. The circumference is "
                     f"{given.plain()} ÷ ({f.numerator}/{f.denominator}) = {whole.plain()}, so "
                     f"arc {want} is {whole.plain()} {MINUS} {given.plain()} = {key.plain()}.")
    else:
        g = 1 - f
        rationale = (f"A full turn is 2π radians, so arc {minor_name} is ({angle}) ÷ 2π = "
                     f"{f.numerator}/{f.denominator} of the circle and arc {have} is the other "
                     f"{g.numerator}/{g.denominator}. The circumference is {given.plain()} ÷ "
                     f"({g.numerator}/{g.denominator}) = {whole.plain()}, so arc {want} is "
                     f"{whole.plain()} {MINUS} {given.plain()} = {key.plain()}.")
    P = {"kind": "circles_arc_pair_hard1", "num": a_, "den": b_, "given": float(given),
         "ask": ask}
    if not with_pi and rng.random() < 0.3:
        return Item("circles.arc_pair_hard1", "arcs of a circle", "hard", seed, stem, "spr",
                    key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _spread(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.arc_pair_hard1", "arcs of a circle", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, figure=fig, params=P)


# ===================================== two diameters, run backwards (hard)

TIMES_WORD = {2: "twice as long as", 3: "three times as long as", 4: "four times as long as",
              5: "five times as long as"}


def diameters_arcs_hard1(rng: random.Random, seed: int) -> Item:
    """t9.m1.12 backwards: the length of one of the four arcs gives the circle.

    The arc whose length is printed is not one of the two the ratio names, so
    the vertical angles at O have to carry it across first.
    """
    m = rng.choice([2, 3, 4, 5])
    t = rng.randint(1, 15)
    p, q, r, s = rng.choice([("P", "Q", "R", "S"), ("A", "B", "C", "D"), ("J", "K", "L", "M"),
                             ("W", "X", "Y", "Z")])
    # the near arc (equal to the short arc of the ratio) leaves every wrong
    # circumference below the key, so it is given only when the radius is asked
    ask = rng.choice(["circumference", "radius"])
    given_which = "far" if ask == "circumference" or rng.random() < 0.6 else "near"
    unit = rng.choice(DEPTH_UNITS)
    small = E(t, 1)
    C = small * E(2 * (m + 1))
    G = small * E(m) if given_which == "far" else small
    named = f"{q}{r}" if given_which == "far" else f"{r}{s}"
    # the arc the student must not confuse it with
    other = f"{p}{q}" if given_which == "far" else f"{p}{s}"
    # read as the other arc of the ratio: the far arc taken for the short one,
    # or the near arc taken for the long one
    confused = (G * E(2 * (m + 1)) if given_which == "far" else G * E(F(2 * (m + 1), m)))
    two_pi = E(2) * PI
    if ask == "circumference":
        key = C
        pool = [
            Mis(f"treated arc {named} as half the circle", E(2) * G),
            Mis("found the length of the half circle and stopped", C / E(2)),
            Mis(f"took arc {named} to be as long as arc {other}", confused),
            Mis("assumed the four arcs are equal", E(4) * G),
            Mis(f"added arcs {p}{q}, {p}{s}, and {named} and left out the fourth arc",
                C / E(2) + G),
        ]
        asked = f"What is {_in('circumference', unit)} of the circle?"
    else:
        key = C / two_pi
        pool = [
            Mis(f"treated arc {named} as half the circle before dividing by 2π",
                E(2) * G / two_pi),
            Mis("divided the half circle, not the whole circle, by 2π", C / E(2) / two_pi),
            Mis(f"took arc {named} to be as long as arc {other}", confused / two_pi),
            Mis("assumed the four arcs are equal", E(4) * G / two_pi),
            Mis("gave the circumference instead of the radius", C),
            Mis("gave the diameter instead of the radius", E(2) * key),
            Mis("divided the circumference by π only, which gives the diameter", C / PI),
        ]
        asked = f"What is {_in('radius', unit)} of the circle?"
    # where the key can sit: far and circumference B to D, far and radius A to
    # C, near and radius B to D; these weights key each letter about a quarter
    weights = {("circumference", "far"): (0, 2, 2, 3), ("radius", "far"): (7, 1, 1, 0),
               ("radius", "near"): (0, 3, 3, 2)}[(ask, given_which)]
    theta = 180 / (m + 1)
    pts = {q: 270 + theta / 2, p: 270 - theta / 2}
    pts[r], pts[s] = (pts[p] + 180) % 360, (pts[q] + 180) % 360
    fig = circle_with_points(pts, diameters=(p, q))
    say = _amount(G.plain(), unit)
    stem = rng.choice([
        f"In the circle shown, {p}{r} and {q}{s} are diameters that meet at the center O. Arc "
        f"{p}{s} is {TIMES_WORD[m]} arc {p}{q}, and arc {named} has a length of {say}. "
        f"{asked}",
        f"Diameters {p}{r} and {q}{s} of the circle shown intersect at its center, O. The "
        f"length of arc {named} is {say}, and arc {p}{s} is {TIMES_WORD[m]} arc {p}{q}. "
        f"{asked}",
    ])
    half = C / E(2)
    rationale = (f"Vertical angles at O make arc {q}{r} equal to arc {p}{s} and arc {r}{s} equal "
                 f"to arc {p}{q}, so arc {p}{q} is {small.plain()}. Arcs {p}{q} and {p}{s} "
                 f"make a half circle, {small.plain()} + {(small * E(m)).plain()} = "
                 f"{half.plain()}, so the circumference is {C.plain()}"
                 + (f" and the radius is {C.plain()} ÷ 2π = {key.plain()}."
                    if ask == "radius" else "."))
    P = {"kind": "circles_diameters_arcs_hard1", "ratio": m, "given": float(G),
         "which": given_which, "ask": ask}
    if ask == "radius" and rng.random() < 0.3:
        return Item("circles.diameters_arcs_hard1", "arcs of a circle", "hard", seed, stem,
                    "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _spread(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.diameters_arcs_hard1", "arcs of a circle", "hard", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, figure=fig, params=P)


# ========================================= a square in a circle, by area (hard)

def inscribed_square_hard1(rng: random.Random, seed: int) -> Item:
    """t9.m2.24 with areas: the square's diagonal is a diameter, so its area is 2r².

    Neither area is ever needed as a length; the insight is that the square's
    area is half the square of its diagonal.
    """
    ask = rng.choice(["square", "circle"])
    unit = rng.choice(DEPTH_UNITS)
    if ask == "square":
        R = rng.choice([v for v in range(4, 121) if v % 2 == 0 or round(v ** 0.5) ** 2 == v])
        key = E(2 * R)
        pool = [
            Mis("took the side of the square to be the radius", E(R)),
            Mis("took the diagonal of the square to be the radius, not the diameter",
                E(F(R, 2))),
            Mis("found the side length of the square, not its area", E(1, 0, 2 * R)),
            Mis("took the side of the square to be the diameter", E(4 * R)),
            Mis("gave the area of the circle", E(R, 1)),
            Mis("multiplied the diameter by √2 to get the side instead of dividing by √2",
                E(8 * R)),
        ]
        weights = (3, 1, 1, 1)
        given = f"The area of the circle is {num(R)}π" + (f" square {unit[0]}" if unit else "")
        asked = f"What is {_in('area', unit, square=True)} of the square?"
        rationale = (f"πr² = {num(R)}π, so r² = {num(R)}. The diagonal of the square is a "
                     f"diameter, 2r, and a square's area is half the square of its diagonal: "
                     f"(2r)²/2 = 2r² = {num(2 * R)}.")
        P = {"kind": "circles_inscribed_square_hard1", "ask": "square", "given": R}
    else:
        u = rng.randint(2, 60)
        S = 2 * u
        key = E(u, 1)
        pool = [
            Mis("took the radius to be half the side of the square", E(F(u, 2), 1)),
            Mis("found r², not the area of the circle", E(u)),
            Mis("found the circumference of the circle, not its area", E(2, 1, u)),
            Mis("took the radius to be the side of the square", E(S, 1)),
            Mis("took the radius to be the diagonal of the square, not half of it",
                E(2 * S, 1)),
        ]
        weights = (0, 1, 1, 1)
        given = f"The area of the square is {num(S)}" + (f" square {unit[0]}" if unit else "")
        asked = f"What is {_in('area', unit, square=True)} of the circle?"
        rationale = (f"The square's diagonal d is a diameter, and the square's area is d²/2 = "
                     f"{num(S)}, so d² = {num(2 * S)} and r² = d²/4 = {num(u)}. The circle's "
                     f"area is πr² = {key.plain()}.")
        P = {"kind": "circles_inscribed_square_hard1", "ask": "circle", "given": S}
    stem = rng.choice([
        f"A square is inscribed in a circle. {given}. {asked}",
        f"All four vertices of a square lie on a circle. {given}. {asked}",
        f"A circle passes through each vertex of a square. {given}. {asked}",
    ])
    picked = _spread(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.inscribed_square_hard1", "polygons inscribed in a circle", "hard",
                seed, stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================== touching an axis, constant unknown (hard)

def _general_lhs(h: int, k: int) -> str:
    """x² − 2hx + y² − 2ky, the left side 3.2 prints."""
    return sign_join([t for t in ("x²", coef_term(-2 * h, "x"), "y²", coef_term(-2 * k, "y"))
                      if t]).replace("-", MINUS)


def axis_tangent_hard1(rng: random.Random, seed: int) -> Item:
    """x² + 10x + y² − 6y = k is tangent to the x-axis: what is k (t10.m1.23, 3.2)?

    Completing the square gives the center, touching the axis once makes the
    radius the center's distance to that axis, and the constant is what is
    left: k = r² − h² − k².
    """
    h = rng.choice([i for i in range(-9, 10) if i])
    k = rng.choice([i for i in range(-9, 10) if i])
    if abs(h) == abs(k):
        raise ItemError("a center as far from both axes touches both")
    axis = rng.choice(["x", "y"])
    d = abs(k) if axis == "x" else abs(h)          # distance to the touched axis
    o = abs(h) if axis == "x" else abs(k)
    if d < 2:
        raise ItemError("a radius of 1 makes r and r² the same")
    sym = rng.choice(["k", "c", "m"])
    s2 = h * h + k * k
    key = E(d * d - s2)
    other_axis = "y" if axis == "x" else "x"
    wrong_axis = Mis(f"used the distance from the center to the {other_axis}-axis as the "
                     f"radius", E(o * o - s2))
    pool = [
        wrong_axis,
        Mis("did not move the completing-the-square constants, so set the constant equal "
            "to r²", E(d * d)),
        Mis("added the completing-the-square constants to r² instead of subtracting them",
            E(d * d + s2)),
        Mis("used r instead of r²", E(d - s2)),
        Mis("added the squares of the whole x- and y-coefficients instead of the squares of "
            "their halves", E(d * d - 4 * s2)),
        Mis("made the circle pass through the origin instead of touching the axis", E(0)),
        Mis("moved only one of the two completing-the-square constants to the right side",
            E(d * d - o * o)),
    ]
    lhs = _general_lhs(h, k)
    eq = f"{lhs} = {sym}"
    touch = rng.choice([f"is tangent to the {axis}-axis",
                        f"intersects the {axis}-axis at exactly one point",
                        f"touches the {axis}-axis at exactly one point"])
    stem = rng.choice([
        f"{eq}\nIn the xy-plane, the graph of the given equation is a circle that {touch}. "
        f"If {sym} is a constant, what is the value of {sym} ?",
        f"The graph of {eq} in the xy-plane is a circle, where {sym} is a constant. The "
        f"circle {touch}. What is the value of {sym} ?",
        f"In the xy-plane, the circle with equation {eq} {touch}. What is the value of the "
        f"constant {sym} ?",
    ])
    rationale = (f"Completing both squares gives {standard_equation(h, k, f'{sym} + {s2}')}, "
                 f"so the center is {point(h, k)}. A circle meets the {axis}-axis once when "
                 f"its radius equals the center's distance to that axis, {d}, so {sym} + {s2} "
                 f"= {d}² and {sym} = {key.plain()}.")
    P = {"kind": "circles_axis_tangent_hard1", "d": -2 * h, "e": -2 * k, "axis": axis}
    if rng.random() < 0.3:
        return Item("circles.axis_tangent_hard1", "circles and the axes", "hard", seed, stem,
                    "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    # nearer the touched axis than the other one, every wrong answer above the
    # key is positive, so the key sits B to D; farther, it sits A to C. The
    # other axis's answer always prints: the key is minus a square, and so is
    # that one, so telling the two apart is the question, not the shape
    picked = _spread(rng, key, pool, (0, 1, 1, 2) if d > o else (2, 1, 1, 0), signed=True,
                     must=wrong_axis)
    choices, latex, reasons, letter = assemble(key, picked, rng, signed=True,
                                               named_only=True)
    return Item("circles.axis_tangent_hard1", "circles and the axes", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# =============================== a diameter's ends, expanded form (hard)

def _diameter(rng: random.Random):
    """A center and half a diameter, both whole; the ends inside -15..15."""
    h, k = rng.randint(-8, 8), rng.randint(-8, 8)
    u, v = rng.randint(-7, 7), rng.randint(-7, 7)
    if u == 0 and v == 0:
        raise ItemError("a diameter needs two different ends")
    ends = (h - u, k - v, h + u, k + v)
    if any(abs(c) > 15 for c in ends):
        raise ItemError("an end falls off the grid this topic prints")
    return h, k, u, v, ends


def diameter_endpoints_hard1(rng: random.Random, seed: int) -> Item:
    """The ends of a diameter, then a coefficient of x² + y² + ax + by + c = 0
    (t10.m2.20 carried through to 3.9)."""
    h, k, u, v, (x1, y1, x2, y2) = _diameter(rng)
    if h == 0 or k == 0 or u == 0 or v == 0:
        raise ItemError("a slanted diameter whose center is off both axes")
    r2 = u * u + v * v
    s2 = h * h + k * k
    coef = rng.choice(["c", "c", "a", "b"])
    if coef == "c":
        key = E(s2 - r2)
        rr = math.isqrt(r2)
        pool = [
            Mis("used the square of the diameter's length as r²", E(s2 - 4 * r2)),
            Mis("halved the square of the diameter's length instead of dividing it by 4",
                E(s2 - 2 * r2)),
            Mis("took the subtraction the wrong way round", E(r2 - s2)),
            Mis("added r² instead of subtracting it", E(s2 + r2)),
            Mis("left r² out of the constant term", E(s2)),
            Mis("subtracted r instead of r²", E(s2 - rr) if rr * rr == r2 else None),
        ]
    else:
        base, side, end = (h, k, x1) if coef == "a" else (k, h, y1)
        key = E(-2 * base)
        pool = [
            Mis("did not change the sign when expanding the square", E(2 * base)),
            Mis("forgot to double the center's coordinate", E(-base)),
            Mis("used the center's other coordinate", E(-2 * side)),
            Mis("added the two ends' coordinates without halving, so the center came out "
                "twice as far from the origin", E(-4 * base)),
            Mis("used an endpoint of the diameter as the center", E(-2 * end)),
        ]
    stem = rng.choice([
        f"In the xy-plane, the points {point(x1, y1)} and {point(x2, y2)} are the endpoints "
        f"of a diameter of a circle. The equation of the circle can be written as "
        f"x² + y² + ax + by + c = 0, where a, b, and c are constants. What is the value of "
        f"{coef} ?",
        f"A circle in the xy-plane has a diameter whose endpoints are {point(x1, y1)} and "
        f"{point(x2, y2)}. When the equation of the circle is written in the form "
        f"x² + y² + ax + by + c = 0, where a, b, and c are constants, what is the value of "
        f"{coef} ?",
    ])
    expanded = sign_join([t for t in ("x²", "y²", coef_term(-2 * h, "x"),
                                      coef_term(-2 * k, "y"), coef_term(s2 - r2, "")) if t])
    rationale = (f"The center is the midpoint, {point(h, k)}, and r² is the squared distance "
                 f"from it to an end: ({num(u)})² + ({num(v)})² = {r2}. Expanding "
                 f"{standard_equation(h, k, str(r2))} gives {expanded.replace('-', MINUS)} = 0, "
                 f"so {coef} = {key.plain()}.")
    P = {"kind": "circles_diameter_endpoints_hard1", "ends": [x1, y1, x2, y2], "coef": coef}
    pool = [m for m in pool if m.value is not None]
    if rng.random() < 0.35:
        return Item("circles.diameter_endpoints_hard1", "the equation of a circle", "hard",
                    seed, stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _spread(rng, key, pool, (4, 1, 1, 2), signed=True)
    choices, latex, reasons, letter = assemble(key, picked, rng, signed=True,
                                               named_only=True)
    return Item("circles.diameter_endpoints_hard1", "the equation of a circle", "hard", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ===================================== the center from a diameter (easy)

def diameter_endpoints_easy1(rng: random.Random, seed: int) -> Item:
    """A diameter's ends give the center: their midpoint (t10.m2.20)."""
    h, k, u, v, (x1, y1, x2, y2) = _diameter(rng)
    if h == k or (u, v) in ((h, k), (2 * h, 2 * k)) or (2 * u, 2 * v) == (h, k):
        raise ItemError("two of the offered points would coincide")
    key_text = point(h, k)
    pool = [
        Mis("subtracted the coordinates instead of adding them before halving", point(u, v)),
        Mis("added the coordinates but did not divide by 2", point(2 * h, 2 * k)),
        Mis("swapped the x- and y-coordinates of the center", point(k, h)),
        Mis("found the change in each coordinate from one end to the other", point(2 * u, 2 * v)),
    ]
    pool = [m for m in pool if m.value != key_text]
    picked = rng.sample(pool, 3)
    stem = rng.choice([
        f"In the xy-plane, the points {point(x1, y1)} and {point(x2, y2)} are the endpoints of "
        f"a diameter of a circle. What are the coordinates of the center of the circle?",
        f"A diameter of a circle in the xy-plane has endpoints {point(x1, y1)} and "
        f"{point(x2, y2)}. Which point is the center of the circle?",
        f"Segment AB is a diameter of a circle in the xy-plane. Point A is at {point(x1, y1)}, "
        f"and point B is at {point(x2, y2)}. What is the center of the circle?",
    ])
    rationale = (f"The center of a circle is the midpoint of any diameter: "
                 f"(({num(x1)} + {_par(x2)})/2, ({num(y1)} + {_par(y2)})/2) = {key_text}.")
    P = {"kind": "circles_diameter_endpoints_easy1", "ends": [x1, y1, x2, y2]}
    choices, reasons, letter = assemble_text(key_text, picked, rng)
    return Item("circles.diameter_endpoints_easy1", "the equation of a circle", "easy", seed,
                stem, "mcq", E(0), letter, rationale, choices, reasons, choices, params=P)


# ===================================== a point on a circle, read off (easy)

def point_on_easy1(rng: random.Random, seed: int) -> Item:
    """(x − h)² + (y − k)² = r²: which point is on it? One radius along an axis (1.2, 2.7)."""
    h = rng.choice([i for i in range(-9, 10) if i])
    k = rng.choice([i for i in range(-9, 10) if i])
    r = rng.randint(2, 9)
    sx, sy = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    key_pt = (h + sx * r, k + sy * r)

    def on(p) -> bool:
        return (p[0] - h) ** 2 + (p[1] - k) ** 2 == r * r

    pool = [
        ("gave the center of the circle, which is inside it", (h, k)),
        ("moved r² from the center instead of r", (h + sx * r * r, k + sy * r * r)),
        ("read the center with the signs printed in the equation",
         (-h + sx * r, -k + sy * r)),
        ("moved r along both axes at once, which is r√2 from the center",
         (h + r, k + r)),
        ("moved the diameter, not the radius, from the center",
         (h + sx * 2 * r, k + sy * 2 * r)),
    ]
    good = []
    for why, p in pool:
        if on(p) or p == key_pt or any(p == q for _, q in good):
            continue
        good.append((why, p))
    if len(good) < 3:
        raise ItemError("not three off-circle points")
    chosen = rng.sample(good, 3)
    picked = [Mis(why, point(*p)) for why, p in chosen]
    eq = standard_equation(h, k, num(r * r))
    stem = rng.choice([
        f"{eq}\nThe graph of the given equation in the xy-plane is a circle. Which of the "
        f"following points lies on the circle?",
        f"In the xy-plane, which of the following points lies on the circle with equation "
        f"{eq} ?",
        f"A circle in the xy-plane has equation {eq}. Which point is on the circle?",
    ])
    rationale = (f"The center is {point(h, k)} and the radius is √{num(r * r)} = {r}. Moving "
                 f"{r} {'horizontally' if sx else 'vertically'} from the center reaches "
                 f"{point(*key_pt)}, and ({num(key_pt[0])} {MINUS} {_par(h)})² + "
                 f"({num(key_pt[1])} {MINUS} {_par(k)})² = {r * r}.")
    P = {"kind": "circles_point_on_easy1", "h": h, "k": k, "r2": r * r,
         "points": [list(key_pt)] + [list(p) for _, p in chosen]}
    choices, reasons, letter = assemble_text(point(*key_pt), picked, rng)
    return Item("circles.point_on_easy1", "points on a circle", "easy", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)
