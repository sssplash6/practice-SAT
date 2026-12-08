"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md): the parent's mathematics and wrong
answers, with the situation drawn from the shared scenario library (satbank/scenarios) one case per seed.

  le2.coefficient_gridin_alt2   the price of one item read off a x + b y = c (easy, grid-in); cases from the
                                two_item structure, wave s1. Parent: le2.coefficient_gridin (bb.py), modelled on
                                official 1.1 and 1.30 and Bluebook t5.m1.14.

This is the pattern the template writers copy (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md):

  * the case comes from `pick(rng, structure, upto=WAVE)`, with any narrowing (`where`) independent of the rng;
  * every number is drawn from the case's own ranges with the same rng, then the parent's own rejections apply;
  * the stem is the case's text slots plus this template's own question sentence, so the question is worded
    the same way whatever the case, and the case only changes what the problem is about;
  * params carry `case` (the id) and every number the audit needs; the audit never reads the case;
  * the wrong answers are the parent's named pool, unchanged.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ....scenarios import draw, fill, pick, units
from ..common import dec, ex, std_text

__all__ = ["coefficient_gridin_alt2"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped (a later wave is a new template)


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _money_pair(case) -> bool:
    """Cases whose two numbers are prices in dollars (the parent's question is a price)."""
    return (case.text.get("measure") == "price" and case.roles["price_a"].unit == "dollar"
            and case.roles["price_b"].unit == "dollar")


def coefficient_gridin_alt2(rng: random.Random, seed: int, *, case_id=None, a=None, b=None, na=None, nb=None,
                            which=None) -> Item:
    """The price of one item, which is the number multiplying its variable, in a scenario-library situation."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _money_pair(c) and (case_id is None or c.id == case_id))
    A = Q(a) if a is not None else draw(rng, case, "price_a")
    B = Q(b) if b is not None else draw(rng, case, "price_b")
    if not A < B:
        raise ItemError("the a item is the cheaper one")
    if B - A < Q(60, 100):
        raise ItemError("the two prices must be far enough apart to tell apart")
    NA = int(na) if na is not None else int(draw(rng, case, "n_a"))
    NB = int(nb) if nb is not None else int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= C <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")
    which = which or rng.choice(["x", "y"])
    places = None if A.denominator == 1 and B.denominator == 1 else 2
    eq = std_text(A, B, C, "x", "y", "dec", places, rhs=dec(C, 0 if C.denominator == 1 else 2))
    asked = case.text["a_one"] if which == "x" else case.text["b_one"]
    unit = units.unit(case.roles["price_a"].unit)
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents this "
            f"situation, where x is {case.text['a_def']} and y is {case.text['b_def']}. According to the "
            f"equation, what is the {case.text['measure']}, in {unit.many}, of each {asked}?")
    key = A if which == "x" else B
    other = B if which == "x" else A
    keyx = ex(key)
    if len(keyx.gridin()) > 6:
        raise ItemError("the price does not fit a grid-in")
    why = (f"Each item sold adds its own price to the total, so the number multiplying {which} in {eq} is the "
           f"price of one {asked}: {dec(key, 2)} dollars.")
    P = {"kind": "le2_coef_gridin_alt2", "which": which, "a": _r(A), "b": _r(B), "c": _r(C), "case": case.id}
    return Item("le2.coefficient_gridin_alt2", "reading a coefficient", "easy", seed, stem,
                "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("gave the price of the other item", ex(other)),
                    Mis("added the two prices together", ex(A + B)),
                    Mis("found the difference between the two prices", ex(abs(A - B))),
                ]))

