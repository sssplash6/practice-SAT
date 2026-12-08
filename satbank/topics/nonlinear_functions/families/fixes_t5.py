"""Corrected siblings for the trap review (meeting 2026-12-07, task 5), second batch. The first batch is
families/t5_alts.py.

Each template here replaces one parent in serving (`satbank/serving.py`, REPLACED). The parent still generates by
(template, seed), so saved questions regenerate exactly; nothing here edits it.

  nlfunc.y_intercept_easy2_alt3  replaces nlfunc.y_intercept_easy2 (families/bb_easy.py)

A review found that the parent's multiple-choice frame, the y-intercept of a(b)^x + c, offers the base, the
constant and the coefficient: all three printed in the rule, so the key (0, a + c) was the one option a student
could not find on the page (189 of 189 multiple-choice draws in seeds 0 to 399). The sibling draws the parent's
numbers in the parent's rng order and always offers the parent's fourth named slip, the coefficient times the base
plus c, with two of the three printed readings, as the scenario variant nlfunc.y_intercept_easy2_alt2
(families/scenario_w3.py) does. A draw where that slip lands on a printed number is refused, since it would hand
the giveaway back. A negative coefficient prints as the SAT prints it, −4(4)^x, not (−4)(4)^x.

The grid-in frame (the starting value of y = A(a)^x) was never the problem: it is the parent's item, renamed.
option_check.check_y_intercept_easy2_alt3 enforces that some wrong option is not printed in the rule.
"""

from __future__ import annotations

import random
import re

from ....item import ItemError
from ..common import MINUS
from .bb_easy import y_intercept_easy2
from .t5_alts import _renamed

__all__ = ["y_intercept_easy2_alt3"]


def y_intercept_easy2_alt3(rng: random.Random, seed: int, *, mode=None, a=None, base=None, c=None, ctx=None,
                           wrongs=None) -> object:
    """The value at x = 0: of a(b)^x + c as a point, with a wrong option not printed in the rule, or of a
    model's coefficient (the parent's grid-in)."""
    name = "nlfunc.y_intercept_easy2_alt3"
    mode = mode or rng.choice(["expo_shift", "initial"])
    if mode == "initial":
        return _renamed(y_intercept_easy2(rng, seed, mode="initial", a=a, ctx=ctx), name)
    # the parent's draws, in the parent's order
    a = int(a if a is not None else rng.choice([-1, 1]) * rng.randint(2, 12))
    base = int(base if base is not None else rng.randint(2, 6))
    c = int(c if c is not None else rng.randint(-30, 30))
    if a * base + c in (a, -a, base, -base, c, -c):
        raise ItemError("the coefficient-times-base slip lands on a number the rule prints")
    wrongs = list(wrongs) if wrongs else ["times_base"] + rng.sample(["base", "constant", "coef"], 3)
    item = _renamed(y_intercept_easy2(rng, seed, mode="expo_shift", a=a, base=base, c=c, wrongs=wrongs), name)
    item.stem = re.sub(rf"= \(({MINUS}\d+)\)\(", r"= \1(", item.stem)
    return item
