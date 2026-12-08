"""Easy tier (math wave m1), modelled on the official easy items.

Each template is one step with a direct question, the way set 1 of the
official items reads:

* `special_triangle_easy1` is item 1.2: a 45°-45°-90° triangle with one leg
  labelled, and the other leg asked. The two legs are equal; that is the step.
* `trig_ratio_easy1` is item 1.3: the two sides a ratio needs are labelled on
  the figure, so the ratio is read straight off it.
* `similar_ratio_easy1` is item 1.4: a ratio stated at one angle and asked at
  the corresponding angle of a similar triangle, so it is the same number.

Figures are drawn to scale by `figures.right_triangle` (read-only), so the
topic's `option_check.py` reads them back exactly as it reads the originals.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E, Exact
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..figures import right_triangle
from ..kit import TRIPLES, pick

__all__ = ["special_triangle_easy1", "trig_ratio_easy1", "similar_ratio_easy1"]

LETTERS = ("a", "b", "c", "h", "k", "m", "n", "x", "y", "z")
ANGLE_LETTERS = ("x", "y", "z", "a", "b", "t", "w")
FN_NAME = {"sin": "sine", "cos": "cosine", "tan": "tangent"}
PAIRS = ((("A", "B", "C"), ("D", "E", "F")), (("A", "B", "C"), ("X", "Y", "Z")),
         (("P", "Q", "R"), ("S", "T", "U")), (("J", "K", "L"), ("M", "N", "P")),
         (("R", "S", "T"), ("U", "V", "W")), (("D", "E", "F"), ("G", "H", "J")))


def _rational(v):
    return v if isinstance(v, Exact) and v.is_rational and float(v) > 0 else None


# ======================================== 45-45-90: the other leg (item 1.2)

def special_triangle_easy1(rng: random.Random, seed: int) -> Item:
    n = rng.randint(2, 60)
    if n == 45:
        raise ItemError("a leg of 45 beside 45° angles reads as a trick")
    given = rng.choice(["p", "q"])
    ask = "q" if given == "p" else "p"
    letter = rng.choice(LETTERS)
    mark = rng.choice(["p", "q", "both"])
    angles = {k: "45°" for k in (("p", "q") if mark == "both" else (mark,))}
    fig = right_triangle(float(n), float(n), layout=rng.choice(["left", "right"]),
                         sides={given: str(n), ask: letter}, angles=angles, note=True)
    stem = rng.choice([
        f"In the triangle shown, what is the value of {letter} ?",
        f"In the right triangle shown, what is the value of {letter} ?",
    ])
    key = E(n)
    pool = {
        "angle_measure": Mis("gave the measure of the marked angle instead of the "
                             "length of the side", E(45)),
        "double": Mis("doubled the given side", E(2 * n)),
        "sum_with_angle": Mis("added the given length and the marked angle measure",
                              E(n + 45)),
        "half": Mis("halved the given side", E(Q(n, 2))),
        "hypotenuse": Mis("gave the hypotenuse instead of the other leg",
                          E(n, 0, 2)),
    }
    rationale = (f"The acute angles are both 45°, so the triangle is isosceles and its "
                 f"two legs are equal: {letter} = {n}.")
    P = {"kind": "rtt_special_easy", "alpha": 45, "given": given, "value": float(n),
         "ask": ask}
    if rng.random() < 0.25:
        return Item("rtt.special_triangle_easy1", "special right triangles", "easy",
                    seed, stem, "spr", key, key.gridin(), rationale, figure=fig,
                    params=P, spr_mistakes=gridin_mistakes(key, pick(pool)))
    choices, latex, reasons, letter_ = assemble(key, pick(pool), rng)
    return Item("rtt.special_triangle_easy1", "special right triangles", "easy", seed,
                stem, "mcq", key, letter_, rationale, choices, reasons, latex,
                figure=fig, params=P)


# =========================================== a ratio read off a figure (1.3)

def trig_ratio_easy1(rng: random.Random, seed: int) -> Item:
    """sin at p and cos at q both use the labelled leg q over the hypotenuse;
    tan labels all three sides of a scaled triple and asks opposite over adjacent."""
    fn = rng.choice(["sin", "cos", "tan"])
    mark = rng.choice(ANGLE_LETTERS)
    if fn == "tan":
        u, v, w = rng.choice(TRIPLES[:8])
        k = rng.randint(1, 4)
        p_leg, q_leg, c = (u * k, v * k, w * k) if rng.random() < 0.5 else \
            (v * k, u * k, w * k)
        at = rng.choice(["p", "q"])
        sides = {"p": str(p_leg), "q": str(q_leg), "hyp": str(c)}
        opp, adj = (q_leg, p_leg) if at == "p" else (p_leg, q_leg)
    else:
        c = rng.randint(5, 90)
        q_leg = rng.randint(2, c - 1)
        p_leg = math.sqrt(c * c - q_leg * q_leg)
        at = "p" if fn == "sin" else "q"
        sides = {"q": str(q_leg), "hyp": str(c)}
        opp = q_leg if fn == "sin" else None
        adj = q_leg if fn == "cos" else None
    if not 1 / 6 <= p_leg / q_leg <= 6:
        raise ItemError("a triangle this thin cannot carry a readable angle mark")
    fig = right_triangle(float(p_leg), float(q_leg), layout=rng.choice(["left", "right"]),
                         sides=sides, angles={at: f"{mark}°"}, note=True)
    spoken = f"{fn} {mark}°"
    stem = rng.choice([
        f"In the right triangle shown, what is the value of {spoken} ?",
        f"In the triangle shown, what is the value of {spoken} ?",
    ])
    hyp_e = E(c)
    if fn == "tan":
        key = E(Q(opp, adj))
        pool = {
            "reciprocal": Mis("took the reciprocal, dividing the adjacent leg by the "
                              "opposite leg", E(Q(adj, opp))),
            "sin": Mis("used sine where the question asks for tangent", E(Q(opp, c))),
            "cos": Mis("used cosine where the question asks for tangent", E(Q(adj, c))),
            "hyp_over_opp": Mis("divided the hypotenuse by the opposite leg",
                                E(Q(c, opp))),
        }
        rationale = (f"The leg opposite the angle is {opp} and the adjacent leg is {adj}, "
                     f"so {spoken} = {opp}/{adj}" +
                     (f" = {key.plain()}." if key.plain() != f"{opp}/{adj}" else "."))
    else:
        leg = q_leg
        key = E(Q(leg, c))
        other = E(1, 0, c * c - leg * leg) / hyp_e       # the unlabelled leg's ratio
        named = "the opposite leg" if fn == "sin" else "the adjacent leg"
        pool = {
            "reciprocal": Mis(f"took the reciprocal, dividing the hypotenuse by {named}",
                              E(Q(c, leg))),
            # the labelled leg is the one the ratio uses, so these replace it
            "diff_over_hyp": Mis(f"subtracted the labelled leg from the hypotenuse and "
                                 f"used the result as {named}", E(Q(c - leg, c))),
            "sum_over_hyp": Mis(f"added the labelled leg to the hypotenuse and used the "
                                f"result as {named}", E(Q(c + leg, c))),
            "unit_leg": Mis(f"used 1 as {named} instead of the labelled leg",
                            E(Q(1, c))),
            "other": Mis(f"used {FN_NAME['cos' if fn == 'sin' else 'sin']} where the "
                         f"question asks for {FN_NAME[fn]}", _rational(other)),
        }
        rationale = (f"{named[0].upper()}{named[1:]} is {leg} and the hypotenuse is {c}, "
                     f"so {spoken} = {leg}/{c}" +
                     (f" = {key.plain()}." if key.plain() != f"{leg}/{c}" else "."))
    P = {"kind": "rtt_trig_easy", "hyp": c, "leg": q_leg, "fn": fn, "at": at}
    mistakes = [m for m in pick(pool) if m.value is not None]
    if rng.random() < 0.25:
        return Item("rtt.trig_ratio_easy1", "trigonometric ratios", "easy", seed, stem,
                    "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, mistakes))
    choices, latex, reasons, letter = assemble(key, mistakes, rng)
    return Item("rtt.trig_ratio_easy1", "trigonometric ratios", "easy", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, figure=fig,
                params=P)


# ================================= the corresponding angle keeps its ratio (1.4)

def similar_ratio_easy1(rng: random.Random, seed: int) -> Item:
    fn = rng.choice(["sin", "cos", "tan"])
    at = rng.choice(["A", "B"])
    first, second = rng.choice(PAIRS)
    A, B, C = first
    D, Eq, F_ = second
    if rng.random() < 0.5:
        u, v, w = rng.choice(TRIPLES[:10])
        p, q = {"sin": (u, w), "cos": (v, w), "tan": (u, v)}[fn]
        if rng.random() < 0.5:
            p, q = ((v, w) if fn == "sin" else (u, w) if fn == "cos" else (v, u))
    else:
        q = rng.randint(3, 40)
        p = rng.randint(1, q - 1) if fn != "tan" else rng.randint(1, 40)
        if math.gcd(p, q) != 1 or p == q:
            raise ItemError("the ratio is printed in lowest terms")
    given, asked = (A, D) if at == "A" else (B, Eq)
    key = E(Q(p, q))
    stem = rng.choice([
        f"Triangle {A}{B}{C} is similar to triangle {D}{Eq}{F_}, where angle {A} "
        f"corresponds to angle {D}, and angles {C} and {F_} are right angles. If "
        f"{fn} {given} = {p}/{q}, what is the value of {fn} {asked} ?",
        f"Triangle {A}{B}{C} is similar to triangle {D}{Eq}{F_}, where angle {A} "
        f"corresponds to angle {D} and angles {C} and {F_} are right angles. If "
        f"{fn} {given} = {p}/{q}, what is the value of {fn} {asked} ?",
    ])
    # the ratio at the other acute angle, when it is one a student can write
    if fn == "tan":
        other = E(Q(q, p))
    else:
        other = _rational(E(1, 0, q * q - p * p) / E(q))
    pool = {
        "reciprocal": Mis("took the reciprocal of the ratio", E(Q(q, p))),
        "complement": Mis("found the complement's ratio, using the other acute angle",
                          other),
        "third_by_subtracting": Mis("took the third side to be the difference of the "
                                    "two given lengths", E(Q(q - p, q))
                                    if q > p and fn != "tan" else None),
        "sum_denominator": Mis("added the two given lengths for the hypotenuse",
                               E(Q(p, p + q))),
        "swapped_sum": Mis("swapped the two lengths and added them for the hypotenuse",
                           E(Q(q, p + q))),
    }
    rationale = (f"Corresponding angles of similar triangles are equal, so angle "
                 f"{asked} has the same measure as angle {given}, and "
                 f"{fn} {asked} = {fn} {given} = {key.plain()}.")
    P = {"kind": "rtt_similar_easy", "given_fn": fn, "given_at": at, "p": p, "q": q,
         "ask_fn": fn, "ask_at": "D" if at == "A" else "E"}
    mistakes = [m for m in pick(pool) if m.value is not None]
    if rng.random() < 0.3:
        if fn == "tan":
            mistakes = [m for m in mistakes if m not in
                        (pool["sum_denominator"], pool["swapped_sum"])]
        return Item("rtt.similar_ratio_easy1", "similar right triangles", "easy", seed,
                    stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, mistakes))
    choices, latex, reasons, letter = assemble(key, mistakes, rng)
    return Item("rtt.similar_ratio_easy1", "similar right triangles", "easy", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)
