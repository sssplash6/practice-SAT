"""Corrected siblings from the trap review (meeting 2026-12-07, task 5).

Each one replaces its parent in serving (`satbank/serving.py`, REPLACED); the
parent keeps generating by template and seed, so saved questions regenerate
exactly. A sibling keeps the parent's mathematics, stems, tier and format and
changes only how its wrong answers are chosen:

  * the key is never the one option the others are built around (the
    midpoint of "angle + k" and "angle - k", the centre of 2z and z/2, the one
    "No additional information" against three measurements);
  * named mistakes sit on both sides of the key, so its place among the
    ascending options moves (A to D each 15% to 35% of seeds 0 to 999);
  * no option is an angle a triangle cannot have.

Where the parent's figure or stem code is long, the sibling calls the parent
with `sibling=<its own name>`, which changes only the wrong answers, the
template name and the `kind`.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..figures import Fig, P, polar
from ..kit import both_sides, whole
from .bluebook_kinds import transversal_algebra
from .similar import similar_angle
from .triangles import TRIOS, finish, isosceles_cross

__all__ = ["similar_angle_alt1", "three_lines_point_alt1", "similar_needed_alt1",
           "angle_possible_alt1", "isosceles_cross_alt1", "transversal_algebra_alt1",
           "similar_sufficient_alt1"]


def _angle(v):
    """A whole number of degrees that an angle between two lines can be."""
    w = whole(v)
    return w if w is not None and float(w) < 180 else None


def similar_angle_alt1(rng: random.Random, seed: int, **kw) -> Item:
    """`similar_angle` with its wrong answers on both sides of the key."""
    return similar_angle(rng, seed, sibling="lat.similar_angle_alt1", **kw)


def isosceles_cross_alt1(rng: random.Random, seed: int, **kw) -> Item:
    """`isosceles_cross` with its wrong answers on both sides of the key."""
    return isosceles_cross(rng, seed, sibling="lat.isosceles_cross_alt1", **kw)


def transversal_algebra_alt1(rng: random.Random, seed: int, **kw) -> Item:
    """`transversal_algebra` with its wrong answers on both sides of the key."""
    return transversal_algebra(rng, seed, sibling="lat.transversal_algebra_alt1",
                               **kw)


# ================================================ three lines, one crossing

# key at A, B, C, D: the mistakes below z are fewer, so the lower places are
# helped
THREE_LINES_PLACES = (2, 3, 4, 6)


def three_lines_point_alt1(rng: random.Random, seed: int, *, x=None, y=None,
                           labels=None, fmt="mcq", unit=False) -> Item:
    """`three_lines_point` without the key as the centre of 2z and z/2.

    The parent's pool printed 2z and z/2 beside z in most draws (its fourth
    mistake, 180 - z, is the same number as x + y), so z was the option the
    other two are double and half of. This one adds the mistakes of
    subtracting only one given angle and of subtracting one from the other,
    never prints 2z beside z/2, and draws z before x and y so that an obtuse z
    is as common as an acute one.
    """
    if x is None or y is None:
        # z first, so an obtuse z (where x + y lands below the key) is as
        # common as an acute one
        z = rng.randrange(20, 141)
        x = rng.randrange(20, 161 - z)
        y = 180 - z - x
    z = 180 - x - y
    if z < 15 or x < 15 or y < 15:
        raise ItemError("one of the three angles is too small to mark")
    key = E(z)
    pt = labels or rng.choice(["P", "Q", "O", "V", "T"])
    pool = [
        Mis("added the two given measures instead of subtracting them from "
            "180 degrees", _angle(x + y)),
        Mis("took what was left of a full turn after counting each given angle "
            "twice, forgetting that the third angle also occurs twice",
            _angle(360 - 2 * x - 2 * y)),
        Mis("halved the angle that was left", _angle(z / 2)),
        Mis("subtracted only x from 180 degrees and forgot to subtract y",
            _angle(180 - x)),
        Mis("subtracted only y from 180 degrees and forgot to subtract x",
            _angle(180 - y)),
        Mis("subtracted one given measure from the other", _angle(abs(x - y))),
        Mis("used 90 degrees for the straight angle instead of 180",
            _angle(90 - x - y)),
    ]
    mistakes = both_sides(key, pool, rng, THREE_LINES_PLACES)
    o = P(0, 0)
    dirs = (0.0, float(z), float(180 - x))
    fig = Fig()
    for d in dirs:
        fig.seg(polar(o, d, 1.0), polar(o, d + 180, 1.0))
    fig.name(o, pt, 100, gap=12)
    fig.angle(o, polar(o, 180, .5), polar(o, 180 - x, .5), "x°", r=24)
    fig.angle(o, polar(o, 0, .5), polar(o, z, .5), "z°", r=24)
    fig.angle(o, polar(o, 180 + z, .5), polar(o, 360 - x, .5), "y°", r=24)
    stem = (f"In the figure, three lines intersect at point {pt}. If x = {x} and "
            f"y = {y}, what is the value of z ?")
    rationale = (f"The three marked angles together make a straight angle, so "
                 f"z = 180 − {x} − {y} = {z}.")
    params = {"kind": "lat_three_lines_point_alt1", "x": x, "y": y}
    return finish("lat.three_lines_point_alt1", "angles at a point", "easy", seed,
                  stem, key, mistakes, rng, rationale, unit=unit,
                  figure=fig.render(), params=params, fmt=fmt)


# ======================================= what more is needed to decide similarity

NEEDED_FRAMES = {"two": 3, "one": 4, "none": 4}
NONE_NEEDED = "No additional information is needed"


def similar_needed_alt1(rng: random.Random, seed: int, *, frame=None, a=None, b=None,
                        names=None, partner=None) -> Item:
    """`similar_needed` where "No additional information is needed" is not
    always the key.

    The parent gave both triangles the same two angles in every draw, so its
    key was always the one option that is not a measurement. Here the stem
    gives two angles in each triangle (nothing more is needed), two in one and
    one in the other (one more angle of the second triangle is needed), or one
    in each (an angle of each is needed), and "No additional information is
    needed" is printed every time, so it is the answer only when it is right.
    """
    frame = frame or rng.choices(sorted(NEEDED_FRAMES),
                                 [NEEDED_FRAMES[f] for f in sorted(NEEDED_FRAMES)])[0]
    a = a or rng.randrange(20, 90)
    b = b or rng.randrange(20, 160 - a)
    if a + b >= 175 or abs(a - b) < 6:
        raise ItemError("these two angles do not make a readable triangle")
    D, Ee, F = tuple(names or ("D", "E", "F"))
    R, S, T = tuple(partner or ("R", "S", "T"))
    c = 180 - a - b
    ask = None

    def measure(v):
        return f"The measure of angle {v}"

    def both(u, v):
        return f"The measure of angle {u} and the measure of angle {v}"

    first = (f"In triangle {D}{Ee}{F}, the measure of angle {D} is {a}°"
             + (f" and the measure of angle {Ee} is {b}°. " if frame != "none" else ". "))
    second = (f"In triangle {R}{S}{T}, the measure of angle {R} is {a}°"
              + (f" and the measure of angle {S} is {b}°. " if frame == "two" else ". "))
    if frame == "two":
        key = NONE_NEEDED
        wrong = [
            Mis(f"thought angle {F} was needed, but angles {D} and {Ee} already fix "
                f"it at {c}°", measure(F)),
            Mis(f"thought angle {T} was needed, but angles {R} and {S} already fix "
                f"it at {c}°", measure(T)),
            Mis(f"thought both third angles were needed, but each is already {c}°, "
                "and two pairs of equal angles make the triangles similar", both(F, T)),
        ]
        rationale = (f"Two pairs of equal angles are enough for similarity, and both "
                     f"third angles are already {c}°, so the two triangles are "
                     f"similar as they stand.")
    elif frame == "one":
        ask = rng.choice([S, T])
        key = measure(ask)
        wrong = [
            Mis(f"asked for angle {F}, which angles {D} and {Ee} already fix at {c}°; "
                f"the angle still unknown is in triangle {R}{S}{T}", measure(F)),
            Mis("looked for a side length, but similarity is decided by the angles, "
                "and one side says nothing about them", f"The length of side {R}{S}"),
            Mis(f"took one pair of equal angles as enough, but triangle {R}{S}{T} "
                "needs a second known angle before the two can be compared",
                NONE_NEEDED),
        ]
        rationale = (f"Triangle {D}{Ee}{F} is fixed at {a}°, {b}° and {c}°. Triangle "
                     f"{R}{S}{T} has only angle {R} known, so the measure of angle "
                     f"{ask} is needed; with it, all three of its angles are known "
                     f"and the two triangles can be compared.")
    else:
        key = both(Ee, S)
        wrong = [
            Mis(f"asked for a second angle of triangle {D}{Ee}{F} only, which leaves "
                f"triangle {R}{S}{T} with one known angle", both(Ee, F)),
            Mis(f"asked for a second angle of triangle {R}{S}{T} only, which leaves "
                f"triangle {D}{Ee}{F} with one known angle", measure(S)),
            Mis("took one pair of equal angles as enough, but each triangle needs a "
                "second known angle before the two can be compared", NONE_NEEDED),
        ]
        rationale = (f"Each triangle has only one known angle, {a}°. The measures of "
                     f"angles {Ee} and {S} fix all three angles of both triangles, "
                     f"and then the two can be compared.")
    stem = (first + second + "Which of the following additional pieces of information "
            f"is needed to determine whether triangle {D}{Ee}{F} is similar to "
            f"triangle {R}{S}{T}?")
    choices, reasons, letter = assemble_text(key, wrong, rng)
    params = {"kind": "lat_similar_needed_alt1", "frame": frame, "a": a, "b": b,
              "names": [D, Ee, F], "partner": [R, S, T],
              "ask": ask if frame == "one" else None}
    return Item("lat.similar_needed_alt1", "the angle-angle similarity test", "medium",
                seed, stem, "mcq", E(c), letter, rationale, choices, reasons,
                list(choices), params=params)


# ================================ which measure could a second angle have?

# key at A, B, C, D (the place is reachable only when the draw has that many
# mistakes below the key)
POSSIBLE_PLACES = (2, 2, 2, 8)


def angle_possible_alt1(rng: random.Random, seed: int, *, a=None, b=None, names=None,
                        style=None) -> Item:
    """`angle_possible` with a bound on both sides of the answer.

    In the parent only one option was under 180 - a, so the answer was always
    the smallest option (choice A in every draw), and 180 itself was offered as
    the measure of a triangle's angle. Here the triangle is acute, which bounds
    angle B from both sides: above 90 - a, so that angle C stays acute, and
    below 90. The wrong answers are the mistakes on either side: a measure that
    leaves angle C right or obtuse, and a measure that is itself right or
    obtuse or leaves nothing for angle C.
    """
    a = a or rng.randrange(25, 81)
    lo = 90 - a
    b = b or rng.randrange(lo + 1, 90)
    if not lo < b < 90:
        raise ItemError("this measure would not leave an acute triangle")
    names = tuple(names or rng.choice(TRIOS))
    style = style or rng.choice(["symbol", "word"])
    A, B, C = names
    under = lo - rng.randrange(1, min(11, lo))
    over = 90 + rng.randrange(1, 90 - a)
    pool = [
        Mis(f"took the complement of angle {A}, which leaves angle {C} a right angle",
            _angle(lo)),
        Mis(f"chose a measure that leaves angle {C} at 180° − {a}° − {under}° = "
            f"{180 - a - under}°, which is obtuse", _angle(under)),
        Mis(f"assumed angle {B} equals angle {A}, which leaves angle {C} at "
            f"{180 - 2 * a}°, not acute", _angle(a) if a <= lo else None),
        Mis("chose a right angle, but every angle of an acute triangle is less than "
            "90°", _angle(90)),
        Mis("chose an obtuse angle, but an acute triangle has none", _angle(over)),
        Mis(f"subtracted angle {A} from 180° and gave all of it to angle {B}, leaving "
            f"nothing for angle {C}", _angle(180 - a)),
    ]
    mistakes = both_sides(E(b), pool, rng, POSSIBLE_PLACES)
    tri = "△" if style == "symbol" else "triangle "
    ang = "∠" if style == "symbol" else "angle "
    stem = (f"In {tri}{''.join(names)}, the measure of {ang}{A} is {a}°. If "
            f"{tri}{''.join(names)} is acute, which of the following could be the "
            f"measure, in degrees, of {ang}{B}?")
    rationale = (f"Every angle of an acute triangle is less than 90°, so {ang}{B} < 90, "
                 f"and {ang}{C} = 180 − {a} − {ang}{B} < 90 needs {ang}{B} > {lo}. "
                 f"Only {b} is between {lo} and 90.")
    params = {"kind": "lat_angle_possible_alt1", "a": a, "b": b}
    return finish("lat.angle_possible_alt1", "the angle sum of a triangle", "medium",
                  seed, stem, E(b), mistakes, rng, rationale, params=params, fmt="mcq")


# ================================ what proves two triangles similar (one answer)

def similar_sufficient_alt1(rng: random.Random, seed: int, *, a=None, m=None, k=None,
                            side=None, short=None, names=None,
                            partner=None) -> Item:
    """`similar_sufficient` with exactly one option that proves similarity.

    The parent had two right answers in some draws. When m = 180 - 2a, the
    angles offered for M and S (m and a) give triangle RST the angles a, a and
    180 - 2a, which are the angles of triangle LMN as a set (wrong only if the
    similarity is read in vertex order); those draws are refused here. And when
    the side MN opposite the given angle was at least LN, the side-side-angle
    option fixes the shape of both triangles, so it proves similarity too. Here
    MN is shorter than LN but longer than LN sin L, as in the official item's
    ambiguous case: side-side-angle then fits two triangles (angle M acute or
    obtuse), so that option proves nothing.
    """
    a = a or rng.randrange(30, 90)
    m = m or rng.randrange(20, 130 - a)
    k = k or rng.randrange(2, 6)
    short = short or rng.randrange(6, 30)
    low = math.floor(short * math.sin(math.radians(a))) + 1
    if side is None:
        if low >= short:
            raise ItemError("no whole side length fits two different triangles")
        side = rng.randrange(low, short)
    third = 180 - a - m
    if third < 15 or m < 15 or abs(m - third) < 6:
        raise ItemError("the two remaining angles are too close to tell apart")
    if a in (m, third):
        # angles a, a and 180 - 2a for triangle RST would then match triangle
        # LMN, in vertex order (a = m) or as a set (a = third)
        raise ItemError("this draw makes one of the wrong options sufficient too")
    if not low <= side < short:
        raise ItemError("side-side-angle would fix the triangle, or fit none")
    L, M, N = tuple(names or ("L", "M", "N"))
    R, S, T = tuple(partner or ("R", "S", "T"))
    key_text = (f"The measures of angles {M} and {T} are {m}° and "
                f"{third}°, respectively.")
    wrong = [
        Mis(f"took equal sides as proof, but {R}{T} is {k} times {L}{N}, so "
            f"{M}{N} = {S}{T} rules similarity out",
            f"{M}{N} = {side} and {S}{T} = {side}"),
        Mis(f"matched the ratio {k} with sides opposite the equal angles, but that "
            f"is side-side-angle: with {L}{N} = {short} and {M}{N} = {side}, angle "
            f"{M} could be acute or obtuse, so the shapes are not fixed",
            f"{M}{N} = {side} and {S}{T} = {side * k}"),
        Mis(f"gave angle {S} the {a}° of angle {R}, but angle {S} corresponds to "
            f"angle {M} and would have to be {m}°",
            f"The measures of angles {M} and {S} are {m}° and {a}°, "
            f"respectively."),
    ]
    stem = (f"In triangles {L}{M}{N} and {R}{S}{T}, angles {L} and {R} each have "
            f"measure {a}°, {L}{N} = {short}, and {R}{T} = {short * k}. Which "
            f"additional piece of information is sufficient to prove that triangle "
            f"{L}{M}{N} is similar to triangle {R}{S}{T}?")
    rationale = (f"Angle {M} = {m}° makes angle {N} = {third}°, and angle "
                 f"{T} = {third}° with angle {R} = {a}° makes angle {S} = "
                 f"{m}°, so the two triangles agree in all three angles.")
    choices, reasons, letter = assemble_text(key_text, wrong, rng)
    params = {"kind": "lat_similar_sufficient_alt1", "a": a, "m": m, "k": k,
              "side": side, "short": short, "names": [L, M, N],
              "partner": [R, S, T]}
    return Item("lat.similar_sufficient_alt1", "what proves two triangles similar",
                "hard", seed, stem, "mcq", E(third), letter, rationale, choices,
                reasons, list(choices), params=params)
