"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each template here replaces one parent in serving (`satbank/serving.py`, REPLACED). The parent still generates by
(template, seed), so saved questions regenerate exactly; nothing here edits it.

  sstat.scale_two_way_alt3  replaces sstat.scale_two_way (families/estimate.py)

The parent's grid-in asks for "the best estimate" of a count and keys the estimate rounded to a whole number, but
the exact value N * col / n is whole in only a few draws (14 of 400) and the stem never says to round, so a student
who types the exact value (269.09) is marked wrong by server/scoring.py grid_equal against "269". The sibling calls
its parent with the same rng, so the table, the numbers, the stem, the tier and the format are the parent's, and
adds the SAT's own sentence "(Round your answer to the nearest whole number.)" whenever the exact estimate is not
whole, as the scenario variant sstat.scale_two_way_alt2 (families/scenario_w3.py) does. The rounded key stays
within the grid's five characters. option_check.read_scale_two_way_alt3 refuses a draw that rounds without saying
so.
"""

from __future__ import annotations

import dataclasses
import random
from fractions import Fraction as Q

from ....item import Item, ItemError
from ..values import dec, places_needed
from .estimate import scale_two_way

__all__ = ["scale_two_way_alt3", "ROUND"]

ROUND = " (Round your answer to the nearest whole number.)"


def scale_two_way_alt3(rng: random.Random, seed: int, **kw) -> Item:
    """The parent's two-way table scaled to the population, asked rounded when the estimate is not whole."""
    it = scale_two_way(rng, seed, **kw)
    p = it.params
    n = sum(sum(r) for r in p["counts"])
    col = sum(r[p["focus"]] for r in p["counts"])
    exact = Q(p["N"] * col, n)
    if len(it.answer) > 5:
        raise ItemError("the rounded estimate does not fit the grid")
    name = "sstat.scale_two_way_alt3"
    stem, why = it.stem, it.rationale
    if exact.denominator != 1:
        stem += ROUND
        places = places_needed(exact, 2)
        about = "" if (exact * 10 ** places).denominator == 1 else "about "
        asked = it.table[0][1 + p["focus"]].lower()
        why = (f"{col:,} of the {n:,} in the sample answered {asked}, and {col:,}/{n:,} of {p['N']:,} is "
               f"{about}{dec(exact, places)}, which rounds to {dec(Q(it.answer), 0)}.")
    return dataclasses.replace(it, template=name, stem=stem, rationale=why, params=dict(p, kind=name))
