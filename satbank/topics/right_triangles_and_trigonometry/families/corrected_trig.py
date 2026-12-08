"""Corrected trig-ratio siblings (meeting 2026-12-07, task 5: "review the traps").

The parents print a sine or a cosine above 1 as a named wrong option (113/71
for "added the labelled leg to the hypotenuse", 71/42 for the reciprocal). The
sine and cosine of an acute angle lie between 0 and 1, so a student strikes
those options on sight and the trap tests nothing. These siblings keep the
parents' triangles, stems, tiers and formats and the named mistakes that stay
below 1, add the honest ones that do (cosine or tangent for sine, the other
acute angle's ratios, now printed as radicals where the third side is one),
and pick three with `kit.assemble_fair`, so the key is never a giveaway and
its letter varies.

    rtt.trig_ratio_alt1        for trig_ratio
    rtt.trig_ratio_easy1_alt1  for trig_ratio_easy1

A tangent can exceed 1, so a tangent question keeps its wrong values above 1.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E, Exact
from ....item import Item, ItemError, Mis, gridin_mistakes
from ..figures import right_triangle
from ..kit import TRIPLES, assemble_fair, attempt, exact_leg
from .corrected import _fresh
from .ratios import ANGLE_LETTERS, FN_NAME, TRIOS

__all__ = ["trig_ratio_alt1", "trig_ratio_easy1_alt1"]


def _printable(v):
    """A positive ratio a page can print: a fraction, or a fraction times a root
    no longer than the ones the stems print (√105, 4√195)."""
    if not isinstance(v, Exact) or float(v) <= 0:
        return None
    return v if v.is_rational or v.rad < 1000 else None


def _fair_pool(fn: str, pool: dict) -> list[Mis]:
    """The named mistakes that can print: no sine or cosine of 1 or more."""
    out = []
    for m in pool.values():
        if m is None or m.value is None:
            continue
        if fn in ("sin", "cos") and float(m.value) >= 1:
            continue
        out.append(m)
    return out


# the format follows the seed, so a redrawn multiple-choice draw never turns
# into a grid-in and the parent's share of each format holds
def _fmt(seed: int, spr_share: float) -> str:
    return "spr" if random.Random(seed * 7919 + 11).random() < spr_share else "mcq"


# how often 0, 1, 2 or 3 wrong options sit below the key; a sine near 1 has
# few honest values between it and 1, so the draws lean the other way
LEAN = (1.5, 1, 1, 1)


# ================================================= a ratio read off a triangle

def trig_ratio_alt1(rng: random.Random, seed: int) -> Item:
    """rtt.trig_ratio, drawn the same way, with no sine or cosine above 1."""
    c = rng.randint(5, 90)
    q_leg = rng.randint(2, c - 1)
    p_leg = exact_leg(c, q_leg)
    mode = rng.choice(["two_sides", "two_sides", "triple", "third_side"])
    if mode == "triple" and not p_leg.is_integer:
        raise ItemError("all three sides are labelled, so all three must be whole")
    layout = rng.choice(["left", "right"])
    fmt = _fmt(seed, 0.3)
    hyp_e, q_e = E(c), E(q_leg)
    if not 0.125 <= float(p_leg) / q_leg <= 8.0:
        raise ItemError("a triangle this thin cannot be drawn legibly")
    ratios = {
        ("sin", "p"): q_e / hyp_e, ("cos", "p"): p_leg / hyp_e,
        ("tan", "p"): q_e / p_leg,
        ("sin", "q"): p_leg / hyp_e, ("cos", "q"): q_e / hyp_e,
        ("tan", "q"): p_leg / q_e,
    }
    if mode == "triple":
        at = rng.choice(["p", "q"])
        fn = rng.choice(["sin", "cos", "tan"])
    else:
        at, fn = "p", "sin"
    key = ratios[(fn, at)]
    if not key.is_rational:
        raise ItemError("this ratio is not a ratio the student can write down")

    trio = rng.choice(TRIOS)
    use_names = mode in ("third_side", "triple")
    mark = None if use_names else rng.choice(ANGLE_LETTERS)
    sides = {"hyp": str(c)}
    if mode == "two_sides":
        sides["q"] = str(q_leg)
    elif mode == "triple":
        sides["q"] = str(q_leg)
        sides["p"] = p_leg.plain()
    named = {"rt": trio[0], "p": trio[1], "q": trio[2]} if use_names else None
    angles = None if use_names else {at: f"{mark}°"}
    fig = right_triangle(float(p_leg), float(q_leg), layout=layout, sides=sides,
                         names=named, angles=angles, note=True)

    spoken = f"{fn} {trio[1] if at == 'p' else trio[2]}" if use_names else f"{fn} {mark}°"
    if mode == "third_side":
        side_name = "".join(sorted((trio[0], trio[1])))
        stem = (f"In the triangle shown, {side_name} = {p_leg.plain()}. "
                f"What is the value of {spoken} ?")
    else:
        stem = rng.choice([
            f"In the right triangle shown, what is the value of {spoken} ?",
            f"In the triangle shown, what is the value of {spoken} ?",
            f"In the figure above, what is the value of {spoken} ?",
        ])
    _fresh(stem)

    other_at = "q" if at == "p" else "p"
    named_sides = {"sin": ("the opposite leg", "the hypotenuse"),
                   "cos": ("the adjacent leg", "the hypotenuse"),
                   "tan": ("the opposite leg", "the adjacent leg")}[fn]
    pool = {}
    for g in ("sin", "cos", "tan"):
        if g != fn:
            pool[g] = Mis(f"used {FN_NAME[g]} where the question asks for {FN_NAME[fn]}",
                          _printable(ratios[(g, at)]))
    pool["reciprocal"] = Mis(f"took the reciprocal, dividing {named_sides[1]} by "
                             f"{named_sides[0]}", _printable(E(1) / key))
    pool["complement"] = Mis("found the complement's ratio, using the other acute angle",
                             _printable(ratios[(fn, other_at)]))
    for g in ("sin", "cos", "tan"):
        if g != fn:
            pool[f"other_{g}"] = Mis(f"used the {FN_NAME[g]} of the other acute angle where "
                                     f"the question asks for the {FN_NAME[fn]} of this one",
                                     _printable(ratios[(g, other_at)]))
    role = "opposite" if (fn, at) == ("sin", "p") else "adjacent"
    q_seg = "".join(sorted((trio[0], trio[2])))
    if mode == "two_sides":
        diff_name = (f"subtracted the labelled leg from the hypotenuse and used the "
                     f"result as the {role} leg")
        sum_name = (f"added the labelled leg to the hypotenuse and used the result as "
                    f"the {role} leg")
        unit_name = f"used 1 as the {role} leg instead of the labelled leg"
    elif mode == "third_side":
        diff_name = (f"found {q_seg}, subtracted it from the hypotenuse and used the "
                     f"result as {q_seg}")
        sum_name = (f"found {q_seg}, added it to the hypotenuse and used the result "
                    f"as {q_seg}")
        unit_name = f"took the unknown leg {q_seg} to be 1"
    else:
        diff_name = (f"put the hypotenuse minus the side of length {q_leg} over the "
                     "hypotenuse")
        sum_name = (f"put the hypotenuse plus the side of length {q_leg} over the "
                    "hypotenuse")
        unit_name = "put 1 over the hypotenuse"
    pool["diff_over_hyp"] = Mis(diff_name, _printable(E(c - q_leg) / hyp_e))
    pool["sum_over_hyp"] = Mis(sum_name, _printable(E(c + q_leg) / hyp_e))
    pool["unit_leg"] = Mis(unit_name, _printable(E(1) / hyp_e))
    pool["hyp_over_sum"] = Mis("divided the hypotenuse by the sum of the two legs",
                               _printable(attempt(lambda: hyp_e / (q_e + p_leg))))

    rationale = (f"{named_sides[0].capitalize()} is "
                 f"{(q_e if (fn, at) in (('sin', 'p'), ('cos', 'q'), ('tan', 'p')) else p_leg).plain()}"
                 f" and {named_sides[1]} is "
                 f"{(hyp_e if fn != 'tan' else (p_leg if at == 'p' else q_e)).plain()}, "
                 f"so {spoken} = {key.plain()}.")
    P = {"kind": "rtt_trig_ratio_t5", "hyp": c, "leg": q_leg, "fn": fn, "at": at}
    if fmt == "spr":
        # a typed answer is named by value, so the parent's grid-in names stay:
        # the rational routes only, and none that needs a side never stated
        spr = {k: m for k, m in pool.items()
               if k in ("sin", "cos", "tan", "reciprocal", "complement", "diff_over_hyp",
                        "sum_over_hyp", "unit_leg")
               and m.value is not None and m.value.is_rational}
        if mode in ("triple", "third_side"):
            spr.pop("diff_over_hyp", None)
            spr.pop("sum_over_hyp", None)
        if mode == "triple":
            spr.pop("unit_leg", None)
        return Item("rtt.trig_ratio_alt1", "trigonometric ratios", "medium", seed, stem,
                    "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, list(spr.values())))
    choices, latex, reasons, letter_ = assemble_fair(key, _fair_pool(fn, pool), rng,
                                                     lean=LEAN)
    return Item("rtt.trig_ratio_alt1", "trigonometric ratios", "medium", seed, stem, "mcq",
                key, letter_, rationale, choices, reasons, latex, figure=fig, params=P)


# =========================================== a ratio read off a figure (1.3)

def trig_ratio_easy1_alt1(rng: random.Random, seed: int) -> Item:
    """rtt.trig_ratio_easy1, drawn the same way, with no sine or cosine above 1."""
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
    if not 1 / 6 <= p_leg / q_leg <= 6:
        raise ItemError("a triangle this thin cannot carry a readable angle mark")
    fmt = _fmt(seed, 0.25)
    fig = right_triangle(float(p_leg), float(q_leg), layout=rng.choice(["left", "right"]),
                         sides=sides, angles={at: f"{mark}°"}, note=True)
    spoken = f"{fn} {mark}°"
    stem = rng.choice([
        f"In the right triangle shown, what is the value of {spoken} ?",
        f"In the triangle shown, what is the value of {spoken} ?",
    ])
    _fresh(stem)
    if fn == "tan":
        key = E(Q(opp, adj))
        pool = {
            "reciprocal": Mis("took the reciprocal, dividing the adjacent leg by the "
                              "opposite leg", E(Q(adj, opp))),
            "sin": Mis("used sine where the question asks for tangent", E(Q(opp, c))),
            "cos": Mis("used cosine where the question asks for tangent", E(Q(adj, c))),
            "hyp_over_opp": Mis("divided the hypotenuse by the opposite leg",
                                E(Q(c, opp))),
            "hyp_over_adj": Mis("divided the hypotenuse by the adjacent leg",
                                E(Q(c, adj))),
        }
        rationale = (f"The leg opposite the angle is {opp} and the adjacent leg is {adj}, "
                     f"so {spoken} = {opp}/{adj}" +
                     (f" = {key.plain()}." if key.plain() != f"{opp}/{adj}" else "."))
        spr_keys = ("reciprocal", "sin", "cos", "hyp_over_opp")
    else:
        leg = q_leg
        key = E(Q(leg, c))
        third = E(1, 0, c * c - leg * leg)                  # the unlabelled leg
        named = "the opposite leg" if fn == "sin" else "the adjacent leg"
        unnamed = "the adjacent leg" if fn == "sin" else "the opposite leg"
        other_fn = "cos" if fn == "sin" else "sin"
        pool = {
            "reciprocal": Mis(f"took the reciprocal, dividing the hypotenuse by {named}",
                              E(Q(c, leg))),
            "diff_over_hyp": Mis(f"subtracted the labelled leg from the hypotenuse and "
                                 f"used the result as {named}", E(Q(c - leg, c))),
            "sum_over_hyp": Mis(f"added the labelled leg to the hypotenuse and used the "
                                f"result as {named}", E(Q(c + leg, c))),
            "unit_leg": Mis(f"used 1 as {named} instead of the labelled leg",
                            E(Q(1, c))),
            "other": Mis(f"used {FN_NAME[other_fn]} where the question asks for "
                         f"{FN_NAME[fn]}", _printable(third / E(c))),
            # one leg over the other: tangent for a sine question, its reciprocal
            # for a cosine question, and the other way round
            "leg_over_other": Mis((f"used tangent where the question asks for sine, "
                                   f"dividing {named} by {unnamed}") if fn == "sin" else
                                  (f"divided {named} by {unnamed} instead of by the "
                                   f"hypotenuse"), _printable(E(leg) / third)),
            "other_over_leg": Mis((f"used tangent where the question asks for cosine, "
                                   f"dividing {unnamed} by {named}") if fn == "cos" else
                                  (f"divided {unnamed} by {named} instead of putting "
                                   f"{named} over the hypotenuse"),
                                  _printable(third / E(leg))),
        }
        rationale = (f"{named[0].upper()}{named[1:]} is {leg} and the hypotenuse is {c}, "
                     f"so {spoken} = {leg}/{c}" +
                     (f" = {key.plain()}." if key.plain() != f"{leg}/{c}" else "."))
        spr_keys = ("reciprocal", "diff_over_hyp", "sum_over_hyp", "unit_leg", "other")
    P = {"kind": "rtt_trig_easy_t5", "hyp": c, "leg": q_leg, "fn": fn, "at": at}
    if fmt == "spr":
        mistakes = [pool[k] for k in spr_keys
                    if pool[k].value is not None and pool[k].value.is_rational]
        return Item("rtt.trig_ratio_easy1_alt1", "trigonometric ratios", "easy", seed,
                    stem, "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, mistakes))
    choices, latex, reasons, letter = assemble_fair(key, _fair_pool(fn, pool), rng,
                                                    lean=LEAN)
    return Item("rtt.trig_ratio_easy1_alt1", "trigonometric ratios", "easy", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, figure=fig,
                params=P)
