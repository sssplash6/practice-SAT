"""Scenario-driven sibling, task 3 wave 2 (spec/meeting-2026-12-07/scenarios/WAVE2.md): the parent's mathematics
and named wrong answers, with the situation drawn from the shared scenario library (satbank/scenarios), one case
per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  circles.radius_from_circumference_alt3   a round object's circumference as a multiple of π; its radius (easy,
                                           grid-in). Shape cases (circle, and the circular base of a cylinder).
                                           Parent circles.radius_from_circumference (families/supply.py), whose
                                           three named wrong answers (`context._radius_pool`) this keeps.

A shape case's own setup prints the radius, which is the answer here, so the stem never uses it: the case gives
who and what (`actor`, `scene`, `what`) and the radius range, and the sentences are this file's own. params carry
`case` and the π coefficient; the audit never reads the case.
"""

from __future__ import annotations

import random
import re

from ....exact import E
from ....item import Item, ItemError, gridin_mistakes
from ....scenarios import draw, pick, units
from ..render import num
from .context import _radius_pool

__all__ = ["radius_from_circumference_alt3"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped


def _round(case) -> bool:
    """A circle, or a cylinder whose base can be named ('the base of the vase'; not 'the inside of the kiln')."""
    shape = case.extra.get("shape")
    return shape == "circle" or (shape == "cylinder" and not case.text["what"].startswith("the inside"))


def _cap(s: str) -> str:
    return s[0].upper() + s[1:]


def _introduced(case, what: str) -> str:
    """A part the scene has not named is tied to the thing it has: "relines a fountain" then "the basin of the
    fountain", not "the basin" out of nowhere (blind solve W2small, Q127)."""
    m = re.fullmatch(r"the ([a-z]+)", what)
    thing = re.search(r"\ban? ([a-z]+)$", case.scene)
    if m and thing and m.group(1) not in case.scene:
        return f"{what} of the {thing.group(1)}"
    return what


def radius_from_circumference_alt3(rng: random.Random, seed: int, *, case_id=None, r=None, frame=None) -> Item:
    """The radius of a round object whose circumference is printed as a multiple of π."""
    case = pick(rng, "shape", upto=WAVE, where=lambda c: _round(c) and (case_id is None or c.id == case_id))
    r = E(r) if r is not None else E(draw(rng, case, "radius"))
    rv = r.coef
    if rv <= 1:
        raise ItemError("a radius of 1 or less leaves no room for the halved-radius mistake")
    u = units.unit(case.roles["radius"].unit)
    what = case.text["what"]
    part = _introduced(case, what) if case.extra["shape"] == "circle" else f"the base of {what}"
    c = 2 * rv
    frame = frame or rng.choice(("is", "measures"))
    if part.endswith("circle"):
        frame = "measures"          # never "the shaded circle is a circle"
    around = (f"{_cap(part)} is a circle with a circumference of {num(c)}π {u.many}." if frame == "is" else
              f"The distance once around {part} is {num(c)}π {u.many}.")
    stem = f"{_cap(case.actor)} {case.scene}. {around} What is the radius, in {u.many}, of {part}?"
    key = E(rv)
    if len(key.gridin()) > 5:
        raise ItemError("the radius does not fit the grid")
    return Item(
        "circles.radius_from_circumference_alt3", "circle circumference", "easy", seed, stem,
        "spr", key, key.gridin(),
        f"Since C = 2πr, dividing {num(c)}π by 2π gives r = {num(rv)}.",
        params={"kind": "circles_supply_radius_alt3", "pi_coefficient": float(c), "case": case.id},
        spr_mistakes=gridin_mistakes(key, _radius_pool(rv)),
    )
