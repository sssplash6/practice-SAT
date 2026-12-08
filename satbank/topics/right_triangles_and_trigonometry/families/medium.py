"""Medium tier (math wave m2): two steps, or one translation from words.

Each template is a sibling of an existing one and keeps that parent's
mathematics and its named wrong answers, with the step the medium tier adds or
removes. Nothing here calls a parent's code; the helpers are written fresh so
no older template's rng stream or pool can move.

    rtt.cofunction_angles_med1   sin U = cos V, one angle a number, the other
                                 (mx + b)°: the complement, then a linear
                                 equation (parent 3.17 is hard, both angles
                                 are expressions; the cofunction step at
                                 medium is official item 2.9)
    rtt.equilateral_radical_med1 an equilateral triangle's height or area from
                                 its side, or its side from its height, written
                                 k√3 (parent t8.m1.27 / t10.m2.27 starts from
                                 the perimeter; the special-triangle altitude
                                 at medium is official item 2.4)
    rtt.ratio_to_side_alt1       one trigonometric ratio and one length, as a
                                 situation: a ladder, a shadow, a zip line, a
                                 ramp, a rafter, a guy wire, a climbing
                                 airplane, an escalator (parent official item
                                 2.8; the situation is the translation)
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..kit import TRIPLES, pick

__all__ = ["cofunction_angles_med1", "equilateral_radical_med1", "ratio_to_side_alt1"]

MINUS = "\N{MINUS SIGN}"


# ======================================== a number and an expression, complementary

ANGLE_PAIRS = (("Q", "R"), ("A", "B"), ("P", "S"), ("X", "Y"), ("J", "K"), ("M", "N"),
               ("F", "G"), ("U", "V"))


def _linear(m: int, b: int) -> str:
    head = "x" if m == 1 else f"{m}x"
    return f"{head} + {b}" if b >= 0 else f"{head} {MINUS} {-b}"


def _whole(num: int, den: int):
    """num/den as an Exact when it is a positive whole number, else None."""
    if den == 0:
        return None
    v = Q(num, den)
    return E(v) if v.denominator == 1 and v > 0 else None


def cofunction_angles_med1(rng: random.Random, seed: int) -> Item:
    """One acute angle measures g degrees, the other (mx + b) degrees.

    sin U = cos V holds for acute angles exactly when they are complementary,
    so mx + b = 90 - g. The parent prints both measures as expressions and
    adds them; here one is a number, so the work is the complement and then
    one linear equation.
    """
    g = rng.randint(12, 78)
    m = rng.choice([1, 2, 2, 3, 3, 4, 5, 6])
    sign = rng.choice([1, 1, -1])
    b = sign * rng.randint(2, 40)
    c = 90 - g                                  # the measure the expression must take
    key = _whole(c - b, m)
    if key is None:
        raise ItemError("x is not a whole positive number")
    if not 0 < m * int(key.coef) + b < 90:
        raise ItemError("the second angle is not acute")
    U, V = rng.choice(ANGLE_PAIRS)
    numeric_first = rng.random() < 0.5
    fn_u, fn_v = rng.choice([("sin", "cos"), ("cos", "sin")])
    expr = _linear(m, b)
    num_name, exp_name = (U, V) if numeric_first else (V, U)
    frame = rng.choice(["for_two", "acute_and", "equation", "measures_if"])
    if frame == "for_two":
        stem = (f"For two acute angles, angle {U} and angle {V}, {fn_u} {U} = {fn_v} {V}. "
                f"The measure of angle {num_name} is {g}°, and the measure of angle "
                f"{exp_name} is ({expr})°. What is the value of x ?")
    elif frame == "acute_and":
        stem = (f"Angles {U} and {V} are acute angles, and {fn_u} {U} = {fn_v} {V}. If "
                f"angle {num_name} measures {g}° and angle {exp_name} measures ({expr})°, "
                f"what is the value of x ?")
    elif frame == "equation":
        left, right = (f"{fn_u}({g}°)", f"{fn_v}(({expr})°)") if numeric_first else \
            (f"{fn_u}(({expr})°)", f"{fn_v}({g}°)")
        stem = (f"In the equation {left} = {right}, the expression {expr} is between 0 "
                f"and 90. What is the value of x ?")
    else:
        stem = (f"Acute angle {num_name} measures {g}°, and acute angle {exp_name} "
                f"measures ({expr})°. If {fn_u} {U} = {fn_v} {V}, what is the value "
                f"of x ?")
    pool = {
        "set_equal": Mis("set the two measures equal instead of complementary",
                         _whole(g - b, m)),
        "supplementary": Mis("made the two angles supplementary instead of "
                             "complementary", _whole(180 - g - b, m)),
        "second_right": Mis("set the expression equal to 90 degrees, leaving out the "
                            "other angle", _whole(90 - b, m)),
        "angle": Mis((f"gave the value of {expr} rather than the value of x"
                      if frame == "equation" else
                      f"gave the measure of angle {exp_name} rather than the value of x"),
                     E(c) if c != key.coef else None),
        "no_divide": Mis(f"stopped at {m}x and did not divide by {m}",
                         _whole(c - b, 1) if m > 1 else None),
        "constant_sign": Mis("moved the constant to the other side without changing "
                             "its sign", _whole(c + b, m)),
    }
    if frame == "equation":
        rationale = (f"The sine of an acute angle equals the cosine of its complement, so "
                     f"{g}° and ({expr})° are complementary: {expr} = 90 {MINUS} {g} = "
                     f"{c}, so x = {key.plain()}.")
    else:
        rationale = (f"For acute angles, {fn_u} {U} = {fn_v} {V} means the angles are "
                     f"complementary, so angle {exp_name} measures 90° {MINUS} {g}° = "
                     f"{c}°. Then {expr} = {c}, so x = {key.plain()}.")
    P = {"kind": "rtt_cofunction_med", "g": g, "m": m, "b": b,
         "first": fn_u if numeric_first else fn_v}
    return Item("rtt.cofunction_angles_med1", "cofunctions", "medium", seed, stem, "spr",
                key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, pick(pool)))


# ============================== the equilateral triangle's k√3, one step shorter

SIGN_SIDES = (24, 30, 36, 48)                    # inches, traffic signs


def equilateral_radical_med1(rng: random.Random, seed: int) -> Item:
    """Height s√3/2 and area s²√3/4 from the side; side 2h/√3 from the height.

    The parent starts from the perimeter and asks the height or a radius; this
    starts from the side or the height, so the work is the 30-60-90 split and,
    for the area, one more product.
    """
    frame = rng.choice(["plain_height", "plain_area", "plain_side", "sign", "tile",
                        "garden", "frame", "quilt"])
    s = h = None
    if frame == "plain_height":
        ask, unit = "height", rng.choice(["centimeters", "inches", "meters", "feet"])
        s = rng.randint(3, 120)
        stem = (f"An equilateral triangle has sides of length {s} {unit}. The height of "
                f"the triangle is k√3 {unit}. What is the value of k ?")
    elif frame == "plain_area":
        ask, unit = "area", rng.choice(["centimeters", "inches", "meters", "feet"])
        s = rng.randint(2, 40)
        stem = (f"Each side of an equilateral triangle is {s} {unit} long. The area of "
                f"the triangle is k√3 square {unit}, where k is a constant. What is the "
                f"value of k ?")
    elif frame == "plain_side":
        ask, unit = "side", rng.choice(["centimeters", "inches", "meters", "feet"])
        h = rng.randint(3, 150)
        stem = (f"The height of an equilateral triangle is {h} {unit}. The length of "
                f"each side of the triangle can be written as k√3 {unit}, where k is a "
                f"constant. What is the value of k ?")
    elif frame == "sign":
        ask, unit = rng.choice(["height", "area"]), "inches"
        s = rng.choice(SIGN_SIDES)
        lead = (f"A traffic sign is shaped like an equilateral triangle with sides "
                f"{s} inches long.")
        stem = (f"{lead} The area of the sign is k√3 square inches. What is the value "
                f"of k ?" if ask == "area" else
                f"{lead} The distance from the top corner of the sign straight down to "
                f"the middle of its bottom edge is k√3 inches. What is the value of k ?")
    elif frame == "tile":
        ask, unit = "side", "centimeters"
        h = rng.randint(4, 30)
        stem = (f"A floor tile is in the shape of an equilateral triangle. The height of "
                f"the tile is {h} centimeters, and each side of the tile is k√3 "
                f"centimeters long. What is the value of k ?")
    elif frame == "garden":
        ask, unit = "area", "feet"
        s = rng.randint(4, 30)
        stem = (f"A garden bed is in the shape of an equilateral triangle with each side "
                f"{s} feet long. The area of the garden bed can be written as k√3 square "
                f"feet. What is the value of k ?")
    elif frame == "frame":
        ask, unit = "height", "meters"
        s = rng.randint(2, 24)
        stem = (f"A steel frame is shaped like an equilateral triangle with sides {s} "
                f"meters long. A straight support runs from the top corner of the frame "
                f"to the midpoint of the bottom side. If the length of the support is "
                f"k√3 meters, what is the value of k ?")
    else:
        ask, unit = rng.choice(["area", "height"]), "inches"
        s = rng.randint(3, 16)
        part = ("its area is k√3 square inches" if ask == "area"
                else "its height is k√3 inches")
        stem = (f"A quilter cuts a piece of fabric in the shape of an equilateral "
                f"triangle with sides {s} inches long, so {part}. What is the value of "
                f"k ?")
    if ask == "height":
        key = E(Q(s, 2))
        mistakes = [
            Mis("divided the side length by √3 instead of multiplying by √3/2",
                E(Q(s, 3))),
            Mis("multiplied the side length by √3, leaving out the 1/2", E(s)),
            Mis("found the area of the triangle instead of its height", E(Q(s * s, 4))),
        ]
        rationale = (f"The height splits the triangle into two right triangles with "
                     f"angles of 30°, 60° and 90°, each with hypotenuse {s} and shorter "
                     f"leg {s}/2, so the height is ({s}/2)√3 and k = {key.plain()}.")
    elif ask == "area":
        key = E(Q(s * s, 4))
        mistakes = [
            Mis("multiplied the base by the height without taking half",
                E(Q(s * s, 2))),
            Mis("found the height of the triangle instead of its area", E(Q(s, 2))),
            Mis("forgot to square the side length in (√3/4)s²", E(Q(s, 4))),
        ]
        rationale = (f"The height is ({s}/2)√3, so the area is (1/2)({s})({s}/2)√3 = "
                     f"({s}²/4)√3, and k = {key.plain()}.")
    else:
        key = E(Q(2 * h, 3))
        mistakes = [
            Mis("divided the height by √3 but left out the factor of 2", E(Q(h, 3))),
            Mis("multiplied the height by √3/2 instead of dividing by it", E(Q(h, 2))),
            Mis("multiplied the height by √3", E(h)),
        ]
        rationale = (f"The height is √3/2 times the side, so the side is {h} ÷ (√3/2) = "
                     f"{2 * h}/√3 = ({2 * h}/3)√3, and k = {key.plain()}.")
    if len(key.gridin()) > 5:
        raise ItemError("the answer does not fit the grid")
    P = {"kind": "rtt_equilateral_med", "ask": ask, "side": s, "height": h}
    return Item("rtt.equilateral_radical_med1", "equilateral triangles", "medium", seed,
                stem, "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, mistakes))


# ========================== a ratio and one length, in a situation (parent 2.8)
#
# In every situation the angle x° sits where the slanted length meets the level
# one: the level length is adjacent, the upright one opposite, the slanted one
# the hypotenuse. Each situation keeps only the triangles whose angle is
# realistic for it (a ladder near 70°, a zip line near 12°) and whose sizes are.

def _story_sets(lo: int, hi: int, angles: tuple[int, int]):
    """(adjacent, opposite, hypotenuse, scale) for every primitive triple, either
    way round, with the angle at the base in range and lo <= hypotenuse <= hi."""
    out = []
    for p, q, w in TRIPLES:
        for adj, opp in ((p, q), (q, p)):
            deg = math.degrees(math.atan2(opp, adj))
            if not angles[0] <= deg <= angles[1]:
                continue
            t = 2                               # a scale of 1 reads the answer off the ratio
            while w * t <= hi:
                if w * t >= lo:
                    out.append((adj, opp, w, t))
                t += 1
    return out


# situation: unit, hypotenuse range, angle range, setup sentence, the clause
# stating each length, and the question asking for each (written lowercase)
STORIES = {
    "ladder": ("feet", (10, 45), (53, 78),
               "A ladder leans against a vertical wall, and the ladder makes an angle "
               "of x° with the level ground.",
               {"hyp": "The ladder is {n} feet long",
                "adj": "The bottom of the ladder is {n} feet from the base of the wall",
                "opp": "The top of the ladder touches the wall {n} feet above the ground"},
               {"hyp": "what is the length of the ladder, in feet?",
                "adj": "how far, in feet, is the bottom of the ladder from the base of the "
                       "wall?",
                "opp": "how far above the ground, in feet, does the top of the ladder "
                       "touch the wall?"}),
    "shadow": ("feet", (15, 100), (25, 65),
               "A vertical flagpole stands on level ground. At a certain time of day, "
               "the line from the tip of the flagpole's shadow to the top of the "
               "flagpole makes an angle of x° with the ground.",
               {"hyp": "The distance from the tip of the shadow to the top of the "
                       "flagpole is {n} feet",
                "adj": "The shadow is {n} feet long",
                "opp": "The flagpole is {n} feet tall"},
               {"hyp": "what is the distance, in feet, from the tip of the shadow to the "
                       "top of the flagpole?",
                "adj": "how long, in feet, is the shadow?",
                "opp": "how tall, in feet, is the flagpole?"}),
    "zip": ("meters", (30, 250), (8, 25),
            "A straight zip line runs from the top of a tower down to an anchor on "
            "level ground, making an angle of x° with the ground.",
            {"hyp": "The zip line is {n} meters long",
             "adj": "The anchor is {n} meters from the base of the tower",
             "opp": "The top of the tower is {n} meters above the ground"},
            {"hyp": "how long, in meters, is the zip line?",
             "adj": "how far, in meters, is the anchor from the base of the tower?",
             "opp": "how far above the ground, in meters, is the top of the tower?"}),
    "ramp": ("inches", (50, 200), (9, 25),
             "A straight ramp runs from level ground up to the back of a moving truck "
             "and makes an angle of x° with the ground.",
             {"hyp": "The ramp is {n} inches long",
              "adj": "The bottom of the ramp is a horizontal distance of {n} inches from "
                     "the truck",
              "opp": "The back of the truck is {n} inches above the ground"},
             {"hyp": "what is the length of the ramp, in inches?",
              "adj": "what is the horizontal distance, in inches, from the bottom of the "
                     "ramp to the truck?",
              "opp": "how high above the ground, in inches, is the back of the truck?"}),
    "rafter": ("feet", (5, 40), (20, 45),
               "A rafter runs in a straight line from the top of an outside wall of a "
               "house up to the peak of the roof, making an angle of x° with the "
               "horizontal.",
               {"hyp": "The rafter is {n} feet long",
                "adj": "The peak is a horizontal distance of {n} feet from the wall",
                "opp": "The peak is {n} feet higher than the top of the wall"},
               {"hyp": "what is the length of the rafter, in feet?",
                "adj": "what is the horizontal distance, in feet, from the wall to the "
                       "peak?",
                "opp": "how much higher, in feet, is the peak than the top of the wall?"}),
    "wire": ("feet", (15, 80), (45, 75),
             "A straight guy wire runs from a point on a vertical utility pole to an "
             "anchor in the level ground. The wire makes an angle of x° with the "
             "ground.",
             {"hyp": "The wire is {n} feet long",
              "adj": "The anchor is {n} feet from the base of the pole",
              "opp": "The wire is attached to the pole {n} feet above the ground"},
             {"hyp": "how long, in feet, is the wire?",
              "adj": "how far, in feet, is the anchor from the base of the pole?",
              "opp": "how far above the ground, in feet, is the wire attached to the "
                     "pole?"}),
    "plane": ("meters", (400, 9000), (6, 17),
              "Shortly after takeoff, an airplane flies in a straight line, climbing at "
              "an angle of x° with the level ground.",
              {"hyp": "The airplane travels {n} meters along its path while climbing",
               "adj": "While climbing, the airplane covers a horizontal distance of {n} "
                      "meters",
               "opp": "The airplane gains {n} meters of altitude while climbing"},
              {"hyp": "how far, in meters, does the airplane travel along its path while "
                      "climbing?",
               "adj": "what horizontal distance, in meters, does the airplane cover while "
                      "climbing?",
               "opp": "how many meters of altitude does the airplane gain while "
                      "climbing?"}),
    "escalator": ("feet", (15, 80), (25, 38),
                  "An escalator connects the first floor of a shopping mall to the "
                  "second floor and rises at an angle of x° with the floor.",
                  {"hyp": "The escalator is {n} feet long",
                   "adj": "The escalator covers a horizontal distance of {n} feet",
                   "opp": "The second floor is {n} feet above the first floor"},
                  {"hyp": "how long, in feet, is the escalator?",
                   "adj": "what horizontal distance, in feet, does the escalator cover?",
                   "opp": "how far above the first floor, in feet, is the second floor?"}),
}
STORY_SETS = {k: _story_sets(*v[1], v[2]) for k, v in STORIES.items()}
# a moving truck's floor is at most about 4 feet (48 inches) off the ground
STORY_SETS["ramp"] = [s for s in STORY_SETS["ramp"] if s[1] * s[3] <= 48]


SIDE_WEIGHT = {0: 1.0, 1: 0.6, 2: 1.0, 3: 1.6}
RATIO_SIDES = {"sin": ("opp", "hyp"), "cos": ("adj", "hyp"), "tan": ("opp", "adj")}


def _both_sides(key, mistakes, rng):
    """Three named mistakes, some below the key and some above it.

    Every candidate is a named mistake; the draw only decides how many of the
    three come from below the key, among the counts the pool can supply, so
    the key is not always the largest or the smallest option.
    """
    seen, low, high = {float(key)}, [], []
    for m in mistakes:
        v = float(m.value)
        if v <= 0 or v in seen or not m.value.is_integer:
            continue
        seen.add(v)
        (low if v < float(key) else high).append(m)
    counts = [n for n in range(4) if n <= len(low) and 3 - n <= len(high)]
    if not counts:
        raise ItemError("the pool cannot name three distinct wrong answers")
    # a key below all three named mistakes, or above all three, needs a pool that
    # can supply them, which is rarer; those counts are offered a little more often
    n = rng.choices(counts, weights=[SIDE_WEIGHT[c] for c in counts])[0]
    rng.shuffle(low)
    rng.shuffle(high)
    return low[:n] + high[:3 - n]


def _whole_or_none(v):
    return v if v.is_integer else None


def ratio_to_side_alt1(rng: random.Random, seed: int) -> Item:
    """Parent rtt.ratio_to_side: the ratio fixes the shape, one length the size."""
    story = rng.choice(sorted(STORIES))
    unit, _, _, setup, says, asks = STORIES[story]
    sets = STORY_SETS[story]
    if not sets:
        raise ItemError("no realistic triangle for this situation")
    u, v, w, t = rng.choice(sets)                # u adjacent, v opposite, w hypotenuse
    adj, opp, hypo = E(u * t), E(v * t), E(w * t)
    length = {"adj": adj, "opp": opp, "hyp": hypo}
    fn = rng.choice(["sin", "cos", "tan"])
    pair = {"sin": (v, w), "cos": (u, w), "tan": (v, u)}[fn]
    given = rng.choice(["adj", "opp", "hyp"])
    ask = rng.choice([k for k in ("adj", "opp", "hyp") if k != given])
    key = length[ask]
    ratio = f"{pair[0]}/{pair[1]}"
    stated = says[given].format(n=f"{int(length[given].coef):,}")
    question = asks[ask]
    if rng.random() < 0.5:
        stem = f"{setup} {stated}, and {fn} x° = {ratio}. {question[0].upper()}{question[1:]}"
    else:
        stem = f"{setup} {stated}. If {fn} x° = {ratio}, {question}"

    pair_part = {"adj": u, "opp": v, "hyp": w}.get
    pool = {
        "hypotenuse": Mis("gave the slanted length, the hypotenuse, instead of the "
                          "length asked for", hypo),
        "given": Mis("gave the length the question states rather than the one it asks "
                     "for", length[given]),
        "hyp_minus_given": Mis("subtracted the given leg from the hypotenuse",
                               hypo - length[given] if "hyp" not in (ask, given)
                               else None),
        "other_leg": Mis("found the other leg instead of the length asked for",
                         next((length[k] for k in ("adj", "opp")
                               if k not in (ask, given)), None)),
        "times_ratio": Mis("multiplied by the ratio where it should have divided",
                           _whole_or_none(length[given] * E(Q(pair[0], pair[1])))),
        "over_ratio": Mis("divided by the ratio where it should have multiplied",
                          _whole_or_none(length[given] / E(Q(pair[0], pair[1])))),
        "scale": Mis("stopped at the scale factor instead of the length", E(t)),
        "no_divide": Mis(f"multiplied the stated length by {pair_part(ask)} but did not "
                         f"divide by {pair_part(given)}",
                         length[given] * E(pair_part(ask))
                         if pair_part(given) > 1 and {given, ask} == set(RATIO_SIDES[fn])
                         else None),
        "no_root": Mis(("added the squares of the two legs but did not take the square "
                        "root") if ask == "hyp" else
                       ("subtracted the squares but did not take the square root"),
                       None if float(key) >= 100 else
                       adj * adj + opp * opp if ask == "hyp" else
                       hypo * hypo - (opp if ask == "adj" else adj) ** 2),
        "legs_sum": Mis("added the two legs to get the slanted length",
                        adj + opp if ask == "hyp" else None),
    }
    part = {"adj": u, "opp": v, "hyp": w}
    rationale = (f"The upright length is opposite the angle x°, the level length is "
                 f"adjacent to it and the slanted length is the hypotenuse, so {fn} x° = "
                 f"{ratio} puts the three in the ratio {v} : {u} : {w}. The stated length "
                 f"is {int(length[given].coef):,} = {t} × {part[given]}, so the lengths are "
                 f"{v * t:,}, {u * t:,} and {w * t:,}, and the answer is {key.plain()}.")
    P = {"kind": "rtt_ratio_story", "u": u, "v": v, "w": w, "t": t, "fn": fn,
         "given": given, "ask": ask, "story": story}
    # multiplying where one should divide needs a ratio that joins the length
    # given to the length asked for; otherwise neither label describes the slip
    if {given, ask} != set(RATIO_SIDES[fn]):
        pool["times_ratio"] = pool["over_ratio"] = None
    if rng.random() < 0.3:
        return Item("rtt.ratio_to_side_alt1", "trigonometric ratios", "medium", seed,
                    stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pick(pool)))
    choices, latex, reasons, letter = assemble(key, _both_sides(key, pick(pool), rng),
                                               rng, named_only=True)
    return Item("rtt.ratio_to_side_alt1", "trigonometric ratios", "medium", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)
