"""Scenario-driven siblings, wave 3 of task 3, group W3g (spec/meeting-2026-12-07/scenarios/WAVE3.md).

  circle.equal_area_square_alt2   shape (circle cases)   the side length or perimeter of a square with the same
                                                         area as a real circular object (hard MCQ). Parent:
                                                         special.py `equal_area_square`, REPLACED in serving by
                                                         traps_t5.py `equal_area_square_alt1`, whose named pool,
                                                         names and key placement (`fair`) this sibling keeps.

A circle case's setup prints the object and its radius ("The rotating platform of a carousel ... is a circle with
a radius of 20 feet."), so the circle is always handed over by its radius here: the parent's other givens
(diameter, area, circumference) would need a sentence the case does not have. The question sentence is this file's
own and names the object by the case's `what` phrase.

context.formula_solve is not given a sibling: its stem gives a vessel's volume and a supplied formula V = aπk³/b
and asks for the height k, and every cylinder case's only setup sentence prints the object's radius and height,
which hands the answer over; no other structure carries a supplied volume formula.
"""

from __future__ import annotations

import random

from ....exact import E, PI
from ....item import Item, ItemError, Mis
from ....scenarios import draw, fill, pick, units
from ..kit import pick as pick_named
from .special import _assemble_radicals, _look, _radical_pi
from .traps_t5 import fair

__all__ = ["equal_area_square_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _circle(case) -> bool:
    return case.extra.get("shape") == "circle" and "{radius}" in case.text["setup"]


def equal_area_square_alt2(rng: random.Random, seed: int, *, case_id=None, r=None, ask=None,
                           wrongs=None) -> Item:
    """A square with the same area as a real circular object: its side r√π, or its perimeter 4r√π."""
    case = pick(rng, "shape", upto=WAVE, where=lambda c: _circle(c) and (case_id is None or c.id == case_id))
    rv = r if r is not None else draw(rng, case, "radius")
    if rv != int(rv):
        raise ItemError("the parent's radius is a whole number")
    r = E(int(rv))
    ask = ask or rng.choice(["side", "side", "perimeter"])
    side = (PI * r ** 2).sqrt()
    if side is None:
        raise ItemError("side is not expressible exactly")
    key = side if ask == "side" else E(4) * side
    u = units.unit(case.roles["radius"].unit)
    want = "side length" if ask == "side" else "perimeter"
    setup, what = fill(case, "setup", {"radius": int(rv)}), case.text["what"]
    stem = setup + " " + rng.choice([
        f"What is the {want}, in {u.many}, of a square that has the same area as {what}?",
        f"A square has the same area as {what}. What is the {want}, in {u.many}, of the square?",
        f"What is the {want}, in {u.many}, of a square whose area is equal to the area of {what}?",
    ])
    m = E(1) if ask == "side" else E(4)
    each = "" if ask == "side" else ", then multiplied by 4"
    # traps_t5.equal_area_square_alt1's pool for a circle given by its radius
    pool = {
        "other_measure": Mis("gave the perimeter instead of one side" if ask == "side"
                             else "gave one side instead of the perimeter",
                             E(4) * side if ask == "side" else side),
        "equal_perimeter": Mis("made the square's perimeter equal to the circle's "
                               "circumference instead of making the areas equal",
                               PI * r / E(2) * m),
        "root_r_only": Mis(f"took the square root of r² but not of π{each}", PI * r * m),
        "circumference": Mis(f"used the circumference of the circle as the side{each}",
                             E(2) * PI * r * m),
        "radius_as_side": Mis(f"used the radius as the side length{each}", r * m),
        "sqrt_pi_r": Mis(f"found the area as πr, forgetting to square the radius, and "
                         f"took the square root{each}", (PI * r).sqrt() * m),
    }
    if ask == "perimeter":
        pool["circle_area"] = Mis("gave the area of the circle", PI * r ** 2)
    rationale = (f"The circle has area π({r.plain()})² = {(PI * r ** 2).plain()}; a square of that "
                 f"area has side {side.plain()}"
                 + (f", so its perimeter is {key.plain()}." if ask == "perimeter" else "."))
    P = {"kind": "equal_area_square_alt2", "r": float(r), "ask": ask, "case": case.id}

    def looks_shared(mis):
        texts = [_radical_pi(v) for v in [key] + [x.value for x in mis]]
        return len(set(texts)) == 4 and [_look(t) for t in texts].count(_look(texts[0])) > 1

    mis = pick_named(pool, wrongs) if wrongs else fair(key, pool, rng, places=None, max_den=4, text=_radical_pi,
                                                       same_form=False, accept=looks_shared,
                                                       lean=(1.4, 1.1, 1, 0.75))
    choices, latex, reasons, letter = _assemble_radicals(key, mis, rng)
    return Item("GEO.circle.equal_area_square", "circle and square area", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)
