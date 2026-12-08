"""Corrected siblings for eight Circles templates (meeting 2026-12-07, task 5).

Each sibling here asks what its parent asks, with the parent's stems, tiers and
formats, and serves in the parent's place (satbank/serving.py REPLACED). The
parent keeps generating by template and seed for saved questions. What
changes is the trap pool:

  arc_fraction        the key was the hub of x2, /2 and x4 and keyed B; a
                      fraction above 1 could print
  arc_hard1           the key was the hub of x2, x3 and x4 in a quarter of
                      the draws
  diameter_endpoints  the key r sat under 2r and r squared, keyed A
  diameters_arcs      the key sat in the middle of an even spread, keyed B
  radian_sum          three of four traps were smaller than the key, keyed C
  right_chord         every trap but one was larger than the key, keyed A
  sector, sector_alt1 (as sector_alt2, sector_alt3) asked for the angle, 85%
                      of draws printed a central angle above 360 degrees
                      (the inverted ratio, or the radius left unsquared),
                      which a student crosses off without the mathematics

Every trap is still a named misconception, now drawn from both sides of the
key: `_pick` plans how many of the three sit below the key (which is what
decides its letter, since options print in ascending order) and refuses a
trio in which the key is the hub of the others, the midpoint of two, the
middle of an even spread, far from the rest, or alone in its printed form.

Nothing here calls a helper a parent calls, so no parent's draws can move:
the constants are copied (sector_alt3 reads sector_alt1's table of situations,
which is data), the pools are new lists, and every rng call is local.
"""

from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction as F

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ....shapes import UNITS
from ..figures import circle_with_points
from ..render import MINUS, num, pi_back, pi_style, point, standard_equation
from .context import SECTORS

__all__ = ["arc_fraction_alt1", "arc_hard1_alt1", "diameter_endpoints_alt1",
           "diameters_arcs_alt1", "radian_sum_alt1", "right_chord_alt1", "sector_alt2",
           "sector_alt3"]


# ================================================= choosing a fair trio

SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01, -1, -2, -0.5)


def _related(a: float, b: float) -> bool:
    """b is a one-step transform of a: x2, /2, x3, x10, sign, reciprocal, square."""
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, abs(k)) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9 or abs(a * b + 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b)) or abs(a - b * b) < 1e-9 * max(1, abs(a)))


def _tell(key, wrong) -> str:
    """What singles the key out of the four without the mathematics, or ''."""
    vals = [key] + list(wrong)
    f = [float(v) for v in vals]
    edges = [sum(_related(f[i], f[j]) for j in range(4) if j != i) for i in range(4)]
    if edges[0] >= 2 and all(e < edges[0] for e in edges[1:]):
        return "the key is the hub the others are simple transforms of"
    if any(abs(f[0] - (f[i] + f[j]) / 2) <= 1e-9 * max(1, abs(f[0]))
           for i in range(1, 4) for j in range(i + 1, 4)):
        return "the key is the midpoint of two options"
    s = sorted(f)
    d = [s[i + 1] - s[i] for i in range(3)]
    if all(abs(x - d[0]) <= 1e-9 * max(1, abs(d[0])) for x in d) and f[0] in s[1:3]:
        return "the key is in the middle of an even spread"
    rest = f[1:]
    if max(rest) > min(rest) and min(abs(f[0] - x) for x in rest) >= 3 * (max(rest) - min(rest)) * (1 - 1e-9):
        return "the key sits far from the other three"
    forms = [v.form for v in vals]
    if forms.count(forms[0]) == 1 and max(forms[1:].count(x) for x in forms[1:]) > 1:
        return "the key is alone in its printed form"
    return ""


def _pick(rng: random.Random, key, pool: list[Mis], weights, cap=None,
          fair_first: bool = False) -> list[Mis]:
    """Three named wrong answers, `n` of them below the key with chance weights[n].

    Options print in ascending order, so n decides the key's letter. A trio
    with a tell (see `_tell`) is refused and another tried; when no trio for
    the planned n is fair, the draw is refused and the registry draws again.
    `cap` drops a wrong answer at or above it (a fraction of a whole above 1).
    `fair_first` lists every fair trio first and plans n only among the places
    that have one, for a pool where a planned place is often unfair (sectors).
    """
    seen, lo, hi = {key}, [], []
    for m in pool:
        v = m.value
        if v is None or v in seen or float(v) <= 0 or (cap is not None and float(v) >= cap):
            continue
        seen.add(v)
        (lo if float(v) < float(key) else hi).append(m)
    feasible = [n for n in range(4) if weights[n] and n <= len(lo) and 3 - n <= len(hi)]
    if not feasible:
        raise ItemError("the pool cannot put the key in any planned place")
    if fair_first:
        fair = {n: [list(x) + list(y) for x in itertools.combinations(lo, n)
                    for y in itertools.combinations(hi, 3 - n)
                    if not _tell(key, [m.value for m in x + y])] for n in feasible}
        places = [n for n in feasible if fair[n]]
        if not places:
            raise ItemError("every trio gives the key away")
        n = rng.choices(places, weights=[weights[i] for i in places])[0]
        return rng.choice(fair[n])
    n = rng.choices(feasible, weights=[weights[i] for i in feasible])[0]
    for _ in range(24):
        picked = rng.sample(lo, n) + rng.sample(hi, 3 - n)
        if not _tell(key, [m.value for m in picked]):
            return picked
    raise ItemError("every trio for this place gives the key away")


# ========================================= what share of the circle (hard)

FRAC_PAIRS = (("A", "B"), ("A", "C"), ("B", "C"), ("M", "N"), ("P", "Q"), ("R", "S"),
              ("J", "K"), ("X", "Y"))


def arc_fraction_alt1(rng: random.Random, seed: int) -> Item:
    """arc_fraction with traps on both sides of the key and none above 1."""
    fmt = "spr" if rng.random() < 0.6 else "mcq"
    a, b = rng.choice(FRAC_PAIRS)
    r = rng.randint(1, 24)
    frac = F(rng.choice([1, 1, 2, 3, 5, 7]), rng.choice([3, 4, 5, 6, 8, 9, 10, 12]))
    if not 0 < frac < 1 or frac == F(1, 2):
        raise ItemError("the arc must be a proper part of the circle, and not a half")
    R = E(r)
    length = E(2) * PI * R * E(frac)
    key = E(frac)
    pool = [
        Mis("divided by πr, half the circumference, instead of by 2πr", key * E(2)),
        Mis("used the diameter as the radius, so the circumference came out twice as long",
            key / E(2)),
        Mis("gave the share the rest of the circle takes up", E(1) - key),
        Mis("compared the arc with the rest of the circle instead of with the whole circle",
            key / (E(1) - key)),
        Mis("divided the arc length by the area, πr², instead of by the circumference",
            key * E(2) / R),
    ]
    stem = rng.choice([
        f"Points {a} and {b} lie on a circle with radius {R.plain()}, and arc {a}{b} has "
        f"length {length.plain()}. What fraction of the circumference of the circle is the "
        f"length of arc {a}{b} ?",
        f"On a circle with radius {R.plain()}, arc {a}{b} has length {length.plain()}. What "
        f"fraction of the circumference of the circle is the length of arc {a}{b} ?",
    ])
    rationale = (f"The circumference is 2π({R.plain()}) = {(E(2) * PI * R).plain()}, so "
                 f"the arc is {length.plain()} ÷ {(E(2) * PI * R).plain()} = "
                 f"{key.plain()} of it.")
    P = {"kind": "circles_arc_fraction_alt1", "r": float(r), "num": frac.numerator,
         "den": frac.denominator, "length": float(length)}
    if fmt == "spr":
        return Item("circles.arc_fraction_alt1", "arc as a share of the circle", "hard", seed,
                    stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _pick(rng, key, pool, (1, 1, 1, 1), cap=1)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.arc_fraction_alt1", "arc as a share of the circle", "hard", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================================= arc and degree measure (hard)

HARD_UNITS = (None, ("inches", "inch"), ("centimeters", "centimeter"),
              ("feet", "foot"), ("meters", "meter"))
HARD_PAIRS = (("A", "B"), ("A", "C"), ("M", "N"), ("P", "Q"), ("R", "S"), ("J", "K"))
HARD_ANGLES = (20, 24, 30, 36, 40, 45, 60, 72, 80, 90, 120, 135, 144, 150)


def _amount(text: str, unit) -> str:
    return f"{text} {unit[0]}" if unit else text


def _in(noun: str, unit, square: bool = False) -> str:
    if not unit:
        return f"the {noun}"
    return f"the {noun}, in {'square ' if square else ''}{unit[0]},"


def arc_hard1_alt1(rng: random.Random, seed: int) -> Item:
    """arc_hard1 with no trio that makes the key the hub of the others."""
    theta = rng.choice(HARD_ANGLES)
    r = rng.randint(3, 30)
    length = E(F(r * theta, 180), 1)
    if length.coef.denominator > 2:
        raise ItemError("an arc printed with a denominator over 2 is not SAT-tidy")
    unit = rng.choice(HARD_UNITS)
    a, b = rng.choice(HARD_PAIRS)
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
        weights = (0, 1, 2, 6)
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
        weights = (3, 1, 1, 0)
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
    P = {"kind": "circles_arc_hard1_alt1", "theta": theta, "length": float(length),
         "ask": ask}
    if fmt == "spr":
        return Item("circles.arc_hard1_alt1", "arc length", "hard", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pool))
    picked = _pick(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.arc_hard1_alt1", "arc length", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ===================================== the radius from a diameter's ends

# a diameter along a grid line, or a slanted one along a Pythagorean triple
ENDS_LEGS = ((0, 1), (1, 0), (0, 1), (1, 0), (3, 4), (4, 3), (5, 12), (12, 5))


def diameter_endpoints_alt1(rng: random.Random, seed: int) -> Item:
    """diameter_endpoints with traps below the radius as well as above it."""
    lx, ly = rng.choice(ENDS_LEGS)
    t = rng.randint(4, 24) if lx * ly == 0 else rng.randint(1, 4)
    sx, sy = rng.choice([1, -1]), rng.choice([1, -1])
    x1, y1 = rng.randint(-12, 12), rng.randint(-12, 12)
    x2, y2 = x1 + sx * lx * t, y1 + sy * ly * t
    d2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
    d = math.isqrt(d2)
    if d * d != d2 or d % 2 or (x1 + x2) % 2 or (y1 + y2) % 2:
        raise ItemError("the radius and the center should be whole numbers")
    h, k, r = (x1 + x2) // 2, (y1 + y2) // 2, d // 2
    level = "easy" if x1 == x2 or y1 == y2 else "medium"
    fmt = "spr" if rng.random() < 0.5 else "mcq"
    key = E(r)
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    pool = [
        Mis("gave the length of the diameter, not the radius", E(d)),
        Mis("gave r², not r", E(r * r)),
        Mis(f"took {abs(h)}, from the center's x-coordinate, for the radius",
            E(abs(h)) if h else None),
        Mis(f"took {abs(k)}, from the center's y-coordinate, for the radius",
            E(abs(k)) if k else None),
        Mis("added the changes in x and y instead of using the distance formula",
            E(F(dx + dy, 2)) if dx + dy != d else None),
        Mis(f"halved only the change in x, {dx}, leaving out the change in y",
            E(F(dx, 2)) if dx and dy else None),
        Mis(f"halved only the change in y, {dy}, leaving out the change in x",
            E(F(dy, 2)) if dx and dy else None),
    ]
    stem = (f"A circle in the xy-plane has a diameter with endpoints {point(x1, y1)} and "
            f"{point(x2, y2)}. An equation of this circle is "
            f"{standard_equation(h, k, 'r²')}, where r is a positive constant. What is the "
            f"value of r ?")
    rationale = (f"The diameter has length √(({num(x2)} {MINUS} {num(x1)})² + ({num(y2)} "
                 f"{MINUS} {num(y1)})²) = {d}, so the radius is {r}.")
    P = {"kind": "circles_diameter_endpoints_alt1", "ends": [x1, y1, x2, y2]}
    if fmt == "spr":
        return Item("circles.diameter_endpoints_alt1", "the equation of a circle", level, seed,
                    stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, [m for m in pool if m.value is not None]))
    picked = _pick(rng, key, pool, (2, 2, 3, 6))
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.diameter_endpoints_alt1", "the equation of a circle", level, seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ========================================= two diameters cut four arcs

ARC_LABELS = (("P", "Q", "R", "S"), ("A", "B", "C", "D"), ("J", "K", "L", "M"),
              ("W", "X", "Y", "Z"))
TIMES = {2: "twice", 3: "three times", 4: "four times", 5: "five times"}


def diameters_arcs_alt1(rng: random.Random, seed: int) -> Item:
    """diameters_arcs with traps on both sides of the key and no even spread."""
    m = rng.choice([2, 3, 4, 5])
    whole = 2 * (m + 1) * rng.randint(1, 30)
    p, q, r, s = rng.choice(ARC_LABELS)
    ask = rng.choice(["far", "far", "near"])
    small = F(whole, 2 * (m + 1))
    big = m * small
    C = E(whole, 1)
    if ask == "far":          # arc QR, equal to arc PS
        named, key = f"{q}{r}", E(big, 1)
        pool = [
            Mis(f"gave arc {p}{q}, which equals arc {r}{s}, not arc {q}{r}", E(small, 1)),
            Mis("treated the diameters as perpendicular and gave a quarter of the "
                "circumference", C / E(4)),
            Mis(f"divided the half circle by {m}, not {m + 1}, to find arc {p}{q}, then "
                f"gave the rest of the half circle", C * E(F(m - 1, 2 * m))),
            Mis(f"split the whole circle, not a half circle, in the ratio 1 to {m} and gave "
                f"the shorter part", C * E(F(1, m + 1))),
            Mis("gave half the circumference", C / E(2)),
            Mis(f"split the whole circle, not a half circle, in the ratio 1 to {m}",
                C * E(F(m, m + 1))),
            Mis("gave the whole circumference", C),
        ]
        weights = (1, 1, 3, 3)
    else:                     # arc RS, equal to arc PQ
        named, key = f"{r}{s}", E(small, 1)
        pool = [
            Mis(f"took arcs {p}{q} and {p}{s} to make up a quarter of the circle instead of "
                f"a half", E(small / 2, 1)),
            Mis(f"gave arc {p}{s}, which equals arc {q}{r}, not arc {r}{s}", E(big, 1)),
            Mis(f"divided the half circle by {m}, not {m + 1}, to find arc {p}{q}",
                C * E(F(1, 2 * m))),
            Mis("treated the diameters as perpendicular and gave a quarter of the "
                "circumference", C / E(4)),
            Mis("gave half the circumference", C / E(2)),
            Mis(f"split the whole circle, not a half circle, in the ratio 1 to {m}",
                C * E(F(1, m + 1))),
        ]
        weights = (1, 1, 0, 0)
    times = TIMES[m]
    theta = 180 / (m + 1)                 # arc PQ, drawn to scale
    pts = {q: 270 + theta / 2, p: 270 - theta / 2}
    pts[r], pts[s] = (pts[p] + 180) % 360, (pts[q] + 180) % 360
    fig = circle_with_points(pts, diameters=(p, q))
    stem = (f"The circle shown has center O, circumference {C.plain()}, and diameters {p}{r} "
            f"and {q}{s}. The length of arc {p}{s} is {times} the length of arc {p}{q}. What "
            f"is the length of arc {named} ?")
    rationale = (f"Arcs {p}{q} and {p}{s} make up half the circle, {(C / E(2)).plain()}, in "
                 f"the ratio 1 to {m}, so arc {p}{q} is {E(small, 1).plain()} and arc {p}{s} "
                 f"is {E(big, 1).plain()}. Vertical angles at O make arc {named} equal to arc "
                 f"{p + s if ask == 'far' else p + q}, {key.plain()}.")
    P = {"kind": "circles_diameters_arcs_alt1", "whole": whole, "ratio": m, "ask": ask}
    picked = _pick(rng, key, pool, weights)
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.diameters_arcs_alt1", "arcs of a circle", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, figure=fig, params=P)


# ======================================= an angle in radians, then degrees

RADIAN_DENOMS = (2, 3, 4, 5, 6, 9, 10, 12, 18)
RADIAN_LABELS = (("R", "T"), ("A", "B"), ("P", "Q"), ("X", "Y"), ("J", "K"))


def _whole(v: F):
    """A trap in degrees prints only as a whole number, as the key does."""
    return E(v) if v.denominator == 1 and v > 0 else None


def radian_sum_alt1(rng: random.Random, seed: int) -> Item:
    """radian_sum with traps above the key as well as below it."""
    first = F(rng.randint(1, 11), rng.choice(RADIAN_DENOMS))
    extra = F(rng.randint(1, 11), rng.choice(RADIAN_DENOMS))
    # a difference is refused more often (it must stay positive), so it is drawn more
    sense = rng.choice(["greater", "less", "less"])
    a, b = rng.choice(RADIAN_LABELS)
    if first.denominator == 1 or extra.denominator == 1:
        raise ItemError("each measure should be a fraction of pi")
    total = first + extra if sense == "greater" else first - extra
    deg = 180 * total
    if deg.denominator != 1 or (180 * first).denominator != 1 or (180 * extra).denominator \
            != 1 or deg <= 0:
        raise ItemError("the measures must be whole positive numbers of degrees")
    key = E(deg)
    other = first - extra if sense == "greater" else first + extra
    fa, fb, ea, eb = first.numerator, first.denominator, extra.numerator, extra.denominator
    if sense == "greater":
        mediant = F(180 * (fa + ea), fb + eb)
        med_why = "added the numerators and added the denominators of the two fractions"
    else:
        mediant = F(180 * (fa - ea), fb - eb) if fb != eb else F(0)
        med_why = "subtracted the numerators and subtracted the denominators of the fractions"
    pool = [
        Mis("converted only the amount by which the angles differ", _whole(180 * extra)),
        Mis(f"gave the measure of angle {a} instead of angle {b}", _whole(180 * first)),
        Mis("multiplied by 360/π instead of 180/π", _whole(2 * deg)),
        Mis("subtracted instead of adding" if sense == "greater"
            else "added instead of subtracting", _whole(180 * other)),
        Mis("took π radians to be 90 degrees instead of 180", _whole(deg / 2)),
        Mis("gave the rest of a full turn, 360° minus the angle",
            _whole(360 - deg) if deg < 360 else None),
        Mis(med_why, _whole(mediant)),
    ]
    stem = (f"The measure of angle {a} is {pi_back(E(first, 1))} radians. The measure of "
            f"angle {b} is {pi_back(E(extra, 1))} radians {sense} than the measure of angle "
            f"{a}. What is the measure of angle {b}, in degrees?")
    rationale = (f"Angle {b} measures {pi_back(E(first, 1))} {'+' if sense == 'greater' else MINUS}"
                 f" {pi_back(E(extra, 1))} = {pi_back(E(total, 1))} radians, and multiplying "
                 f"by 180/π gives {key.plain()} degrees.")
    P = {"kind": "circles_radian_sum_alt1", "first": [first.numerator, first.denominator],
         "extra": [extra.numerator, extra.denominator], "sense": sense}
    # a sum has few traps above it and a difference few below, so each sense
    # takes the letters the other cannot reach easily
    picked = _pick(rng, key, pool, (0, 2, 1, 1) if sense == "greater" else (3, 3, 1, 0))
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.radian_sum_alt1", "radians to degrees", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# ============================================== a right angle at the center

def _squarefree(n: int) -> bool:
    return all(n % (p * p) for p in range(2, int(math.isqrt(n)) + 1))


def _signed(v) -> str:
    return f"+ {num(v)}" if v >= 0 else f"{MINUS} {num(-v)}"


def _surd(v):
    """A trap prints only as a radical, as the key does."""
    return v if v.rad != 1 else None


def right_chord_alt1(rng: random.Random, seed: int) -> Item:
    """right_chord with traps below the chord as well as above it."""
    p = rng.randint(1, 9)
    q = rng.randint(2, 150)
    flip = rng.random() < 0.3
    sx = rng.choice([1, 1, -1])
    sy = rng.choice([1, 1, -1])
    if not _squarefree(q) or q == 1:
        raise ItemError("the root in the coordinate should not simplify")
    r2 = p * p + q
    key = E(1, 0, 2 * r2)
    if key.rad == 1:
        raise ItemError("the chord came out rational")
    pool = [
        Mis("gave the radius instead of the chord", _surd(E(1, 0, r2))),
        Mis(f"used only the offset {p} as the radius before multiplying by √2",
            _surd(E(p, 0, 2))),
        Mis(f"used only the offset √{q} as the radius before multiplying by √2",
            _surd(E(1, 0, 2 * q))),
        Mis(f"did not square the offset {p} in the distance formula",
            _surd(E(1, 0, 2 * (p + q))) if p > 1 else None),
        Mis("doubled the root in the coordinate as if it were the radius and AB were a "
            "diameter", _surd(E(2, 0, q))),
        Mis("used r², not r, as the radius before multiplying by √2", _surd(E(r2, 0, 2))),
        Mis("used r² as the radius and the √3 of a 30-60-90 triangle", _surd(E(r2, 0, 3))),
        Mis("treated AB as a diameter", _surd(E(2, 0, r2))),
    ]
    root = f"{'+' if sy > 0 else MINUS} √{q}"
    a_pt = (f"(h {root}, k {_signed(sx * p)})" if flip
            else f"(h {_signed(sx * p)}, k {root})")
    stem = (f"In the xy-plane, a circle has center C with coordinates (h, k). Points A and B "
            f"lie on the circle. Point A has coordinates {a_pt}, and ∠ACB is a right angle. "
            f"What is the length of AB ?")
    rationale = (f"The radius CA is √({p}² + (√{q})²) = √{r2}. CA and CB are radii at a right "
                 f"angle, so AB = √{r2} · √2 = {key.plain()}.")
    P = {"kind": "circles_right_chord_alt1", "p": p, "q": q}
    picked = _pick(rng, key, pool, (1, 1, 1, 1))
    choices, latex, reasons, letter = assemble(key, picked, rng, named_only=True)
    return Item("circles.right_chord_alt1", "chords and central angles", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# =================================================================== sectors

SECTOR_ANGLES = (10, 15, 18, 20, 24, 30, 36, 40, 45, 50, 60, 72, 75, 80, 90, 100, 108,
                 120, 135, 140, 144, 150, 160, 180, 200, 210, 216, 225, 240, 270, 300, 315,
                 330)
_CM, _IN, _M, _FT, _U = UNITS
SECTOR_UNITS = (None, _CM, _IN, _M, _FT)


def _degrees(v: F):
    """An angle trap prints only as a whole number of degrees inside a full turn."""
    return E(v) if v.denominator == 1 and 0 < v < 360 else None


def _sector_pool(ask: str, r, theta: int, key) -> tuple[list[Mis], tuple]:
    """The named wrong answers for a sector's area or its central angle, and the
    chance weights of 0 to 3 of them printing below the key."""
    frac = F(theta, 360)
    if ask == "area":
        whole = PI * r ** 2
        return [
            Mis("found the arc length, not the sector area", E(2) * PI * r * E(frac)),
            Mis("forgot to square the radius", PI * r * E(frac)),
            Mis("took the radius for the diameter, so used half of it in the area formula",
                key / E(4)),
            Mis("found the area of the whole circle", whole),
            Mis("gave the area of the rest of the circle", whole - key),
            Mis("used the diameter in place of the radius", PI * (E(2) * r) ** 2 * E(frac)),
            Mis("used 180 degrees for a whole circle", key * E(2)),
        ], (3, 2, 2, 16)
    rr = int(r.coef)
    return [
        Mis("used 180 degrees for a whole circle", _degrees(F(theta, 2))),
        Mis("used the diameter in place of the radius when finding the circle's area",
            _degrees(F(theta, 4))),
        Mis("gave the sector's share of the circle as a percent, not in degrees",
            _degrees(F(100 * theta, 360))),
        Mis("gave the rest of the circle, 360 degrees minus the sector's angle",
            _degrees(F(360 - theta))),
        Mis("compared the sector with half the circle's area instead of the whole",
            _degrees(F(2 * theta))),
        Mis("did not square the radius when finding the whole circle's area",
            _degrees(F(theta * rr))),
        Mis("divided by the circumference instead of by the area",
            _degrees(F(theta * rr, 2))),
    ], (3, 2, 2, 16)


def sector_alt2(rng: random.Random, seed: int) -> Item:
    """arc.sector with no central angle beyond a full turn among the options."""
    theta = rng.choice(SECTOR_ANGLES)
    r = E(rng.randint(2, 24))
    ask = rng.choice(["area", "area", "angle"])
    fmt = "spr" if rng.random() < 0.3 else "mcq"
    unit = rng.choice(SECTOR_UNITS)
    frac = F(theta, 360)
    whole = PI * r ** 2
    area = whole * E(frac)

    def amount(text: str) -> str:
        return (f"{text} {unit.noun if text == '1' else unit.many()}" if unit else text)

    if ask == "area":
        key = area
        area_units = (f"the area, in square {unit.many()}," if unit else "the area")
        stem = rng.choice([
            f"A sector of a circle with a radius of {amount(r.plain())} has a central "
            f"angle measuring {theta}°. What is {area_units} of this sector?",
            f"In a circle with a radius of {amount(r.plain())}, a sector has a central "
            f"angle of {theta}°. What is {area_units} of the sector?",
        ])
        rationale = (f"The sector is {theta}/360 of the circle, whose area is "
                     f"{whole.plain()}, so the sector has area {key.plain()}.")
    else:
        key = E(theta)
        stem = rng.choice([
            f"A sector of a circle with a radius of {r.plain()} has an area of "
            f"{area.plain()}. What is the measure, in degrees, of the central angle of this "
            f"sector?",
            f"In a circle with a radius of {r.plain()}, a sector has an area of "
            f"{area.plain()}. What is the measure, in degrees, of the sector's central angle?",
        ])
        rationale = (f"The whole circle has area {whole.plain()}, so the sector is "
                     f"{frac.numerator}/{frac.denominator} of it and its central angle is "
                     f"{theta} degrees.")
    pool, weights = _sector_pool(ask, r, theta, key)
    P = {"kind": "circles_sector_alt2", "r": float(r), "theta": theta, "ask": ask,
         "area": float(area)}
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("an area with pi in it cannot be entered in a grid-in")
        return Item("circles.sector_alt2", "sector area", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, [m for m in pool if m.value is not None]))
    picked = _pick(rng, key, pool, weights, fair_first=True)
    choices, latex, reasons, letter = assemble(key, picked, rng, fmt_value=pi_style("back"),
                                               named_only=True)
    return Item("circles.sector_alt2", "sector area", "medium", seed, stem, "mcq", key, letter,
                rationale, choices, reasons, latex, params=P)


def sector_alt3(rng: random.Random, seed: int) -> Item:
    """context.sector_alt1 (a sector in a situation) with the same correction."""
    site = rng.choice(SECTORS)
    unit = site["unit"]
    theta = rng.choice(site["angles"])
    r = E(rng.randint(*site["r"]))
    ask = rng.choice(["area", "area", "angle"])
    fmt = "spr" if rng.random() < 0.3 else "mcq"
    frac = F(theta, 360)
    whole = PI * r ** 2
    area = whole * E(frac)
    if ask == "area":
        key = area
        stem = site["area"](r.plain(), theta, unit)
        rationale = (f"The sector is {theta}/360 of the circle, whose area is "
                     f"{whole.plain()}, so the sector has area {key.plain()}.")
    else:
        key = E(theta)
        stem = site["angle"](r.plain(), area.plain(), unit)
        rationale = (f"The whole circle has area {whole.plain()}, so the sector is "
                     f"{frac.numerator}/{frac.denominator} of it and its central angle is "
                     f"{theta} degrees.")
    pool, _ = _sector_pool(ask, r, theta, key)
    # the situations' radii run larger than arc.sector's, so a fair trio with the
    # key last is rarer, and it is taken nearly whenever there is one
    weights = (3, 2, 2, 60)
    P = {"kind": "circles_sector_alt3", "r": float(r), "theta": theta, "ask": ask,
         "area": float(area)}
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("an area with pi in it cannot be entered in a grid-in")
        return Item("circles.sector_alt3", "sector area", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, [m for m in pool if m.value is not None]))
    picked = _pick(rng, key, pool, weights, fair_first=True)
    choices, latex, reasons, letter = assemble(key, picked, rng, fmt_value=pi_style("back"),
                                               named_only=True)
    return Item("circles.sector_alt3", "sector area", "medium", seed, stem, "mcq", key, letter,
                rationale, choices, reasons, latex, params=P)
