"""Corrected siblings that never print an unnamed filler (meeting 2026-12-07, task 5).

`distribute` and `then_value` hand `assemble` their named pool, and on the rare
draw where the pool's values collapse onto the key or onto each other (a key of
-24 beside "moved the constants without changing their signs" at 24, an asked
expression whose constant cancels the solution) the gap was patched with
`near-miss arithmetic slip`, the key plus or minus one, which a student reads as
"a nearby value, not tied to a specific mistake". Each sibling serves in place
of its parent (`satbank/serving.py`, REPLACED); the parent still generates by
(template, seed) for saved questions.

The bodies are the parents', copied, with the same stems, tiers, formats and
named pools (the parents' own pool builders, `_dist_mistakes` and
`_then_mistakes`). What changed is which three print: `traps.spread` chooses
three named mistakes that give nothing away, with the key's place among the four
drawn first, so no filler is ever needed and each letter is the key 15% to 35%
of the time; a draw with no fair three is thrown back.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError
from . import forms
from .algebra import (DIST_SHAPES, SOLVE_FRAMES, _dist_mistakes, _stem, _then_gridin,
                      _then_mistakes)
from .kit import VARS, choices, griddable, num, sent, side, spr_mistakes, term
from .traps import spread

__all__ = ["distribute_alt1", "then_value_alt1"]

# key at A, B, C, D: how often a place is drawn when a fair three exists for it
DIST_WEIGHTS = (1, 0.8, 0.8, 2.5)
THEN_WEIGHTS = (1, 1, 1, 1)


def distribute_alt1(rng: random.Random, seed: int, *, shape=None, var=None, frame=None,
                    fmt=None, decimal=False, **kw) -> Item:
    """`lin1.distribute`: a linear equation with a bracket to expand first."""
    shape = shape or rng.choice(DIST_SHAPES)
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(SOLVE_FRAMES)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    p = kw if kw else forms.draw_shape(rng, shape)
    forms.nice(shape, p)
    A, C = forms.collapse(shape, p)
    key = C / A
    if key == 0:
        raise ItemError("a zero solution makes half the distractors collapse")
    if fmt == "spr" and not griddable(key, loose=decimal):
        raise ItemError("this grid-in answer would not be enterable")
    mistakes = _dist_mistakes(shape, p, A, C, key, gridin=fmt == "spr")
    eq = forms.render(shape, p, var, decimal)
    stem = _stem(frame, eq, var)
    P = {"kind": "lin1_distribute_alt1", "shape": shape, "p": forms.params_of(shape, p)}
    rationale = f"{eq} gathers to {term(A, var)} = {num(C)}, so {var} = {num(key)}."
    ex = E(key)
    name = "lin1.distribute_alt1"
    if fmt == "spr":
        return Item(name, "linear equation", "medium", seed, stem, "spr", ex, ex.gridin(),
                    rationale, params=P, spr_mistakes=spr_mistakes(ex, mistakes))
    trio = spread(key, mistakes, rng, weights=DIST_WEIGHTS)
    ch, tex, why, letter = choices(ex, trio, rng)
    return Item(name, "linear equation", "medium", seed, stem, "mcq", ex, letter,
                rationale, ch, why, tex, params=P)


def then_value_alt1(rng: random.Random, seed: int, *, shape=None, var=None, m=None, k=None,
                    fmt=None, frame="if_value", cf_expr=False, decimal=False, **kw) -> Item:
    """`lin1.then_value`: solve the equation, then evaluate m*v + k."""
    shape = shape or rng.choice(["standard", "standard", "over", "paren_sum", "paren_both"])
    var = var or rng.choice(VARS)
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    p = kw if kw else forms.draw_shape(rng, shape)
    forms.nice(shape, p)
    A, C = forms.collapse(shape, p)
    x0 = C / A
    m = Q(rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12, 15])) if m is None else Q(m)
    k = Q(rng.randint(-20, 20)) if k is None else Q(k)
    if m == 0:
        raise ItemError("the asked expression must still contain the unknown")
    key = m * x0 + k
    if key == x0 or key == 0:
        raise ItemError("the asked expression is the unknown itself")
    if fmt == "spr" and not griddable(key):
        raise ItemError("this grid-in answer would not be enterable")

    expr = side(m, k, var, const_first=cf_expr, decimal=decimal)
    eq = forms.render(shape, p, var, decimal)
    if frame == "if_value":
        stem = sent(f"If {eq}, what is the value of {expr}?")
    else:
        stem = sent(f"{eq} If {var} is the solution to the equation above, "
                    f"what is the value of {expr}?")
    P = {"kind": "lin1_then_value_alt1", "shape": shape, "p": forms.params_of(shape, p),
         "m": float(m), "k": float(k)}
    rationale = f"{eq} gives {var} = {num(x0)}, so {expr} = {num(key)}."
    ex = E(key)
    name = "lin1.then_value_alt1"
    if fmt == "spr":
        named = _then_gridin(p, shape, A, x0, m, k, expr, var, term(m, var, decimal))
        return Item(name, "linear equation", "easy", seed, stem, "spr", ex, ex.gridin(),
                    rationale, params=P, spr_mistakes=spr_mistakes(ex, named))
    mistakes = _then_mistakes(p, shape, A, C, x0, m, k, expr, var)
    trio = spread(key, mistakes, rng, weights=THEN_WEIGHTS)
    ch, tex, why, letter = choices(ex, trio, rng)
    return Item(name, "linear equation", "medium", seed, stem, "mcq", ex, letter,
                rationale, ch, why, tex, params=P)
