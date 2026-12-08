"""Corrected siblings that never print an unnamed filler (meeting 2026-12-07, task 5).

Each parent's named pool ran short on some draws, and `assemble` patched it
with `near-miss arithmetic slip` (the key plus or minus one), which a student
reads as "a nearby value, not tied to a specific mistake". Each sibling serves
in place of its parent (`satbank.serving.REPLACED`); the parent keeps
generating by (template, seed) for saved questions.

A sibling calls its parent for the draw, so the equation, stem, rationale, tier
and format are the parent's byte for byte. Only the three wrong answers are
chosen again, from the parent's named mistakes plus a few more, with the key's
place drawn first (`traps_alt._balanced`), and a draw that cannot name three
is thrown back (`_named`), never patched.

    factored_equation_alt1   the product of the solutions of a factored
                             equation; the pool gains "gave only the solution
                             from (x + 3)" for each bracket and, with three
                             brackets, "left the factor (x + 3) out" for each
                             and the coefficient of x of the expanded cubic.
                             The product is the largest number on the page
                             unless a root is 1 or -1, so B and C are weighted
                             up and those draws are served more often than in
                             the parent (about 56% of draws against 32%)
    tangent_point_alt1       where a line of unknown intercept touches a
                             parabola; the pool gains the parabola's own vertex
                             (the line ignored), the slopes added instead of
                             subtracted, and the leading coefficient left out
"""

from __future__ import annotations

import itertools
import random
from dataclasses import replace
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis
from ..kit import choices, join, mono, paren, q
from .bluebook_kinds import _named
from .condition import _sqrt_bound, tangent_point
from .solve import factored_equation
from .traps_alt import _gives_away

__all__ = ["factored_equation_alt1", "tangent_point_alt1"]


def lone_double(key, values) -> bool:
    """The key is the only option that is twice another, or the only one that is
    half another (review, 2026-12-07: "divided by the leading coefficient
    instead of twice it" is always twice the key in `tangent_point_alt1`, and the
    key was its lone half on half the draws)."""
    nums = [q(key)] + [q(v) for v in values]
    pairs = [(i, j) for i in range(4) for j in range(4) if i != j and nums[j] != 0
             and nums[i] == 2 * nums[j]]
    return {i for i, _ in pairs} == {0} or {j for _, j in pairs} == {0}


def _balanced(rng: random.Random, key, pool: dict, weights=(1, 1, 1, 1),
              tie=None) -> dict:
    """`traps_alt._balanced` (the key's place drawn first, then a trio that
    gives nothing away), with two more refusals: the key as the lone doubled or
    halved option, and, when `tie` names a mistake, a trio without it whenever
    one with it is fair (`factored_equation_alt1` keeps the key's negative
    beside it, so the product is not the one largest number on the page)."""
    key = q(key)
    seen = {key}
    below, above = [], []
    for name, m in pool.items():
        if m.value is None:
            continue
        v = q(m.value)
        if v in seen:
            continue
        seen.add(v)
        (below if v < key else above).append(name)
    nb = rng.choices(range(4), weights=weights)[0]
    if nb > len(below) or 3 - nb > len(above):
        raise ItemError("this draw cannot put the key in the letter it drew")
    rng.shuffle(below)
    rng.shuffle(above)
    fair = []
    for lo in itertools.combinations(below, nb):
        for hi in itertools.combinations(above, 3 - nb):
            picked = list(lo) + list(hi)
            vals = [pool[n].value for n in picked]
            if not _gives_away(key, vals) and not lone_double(key, vals):
                fair.append(picked)
    if not fair:
        raise ItemError("every choice of options would point at the key")
    if tie is not None and any(tie in t for t in fair):
        fair = [t for t in fair if tie in t]
    return {n: pool[n] for n in fair[0]}


def _reissue(item: Item, name: str, kind: str, pool: dict, rng, weights,
             tie=None) -> Item:
    """The parent's item under the sibling's name, with three named options."""
    params = dict(item.params, kind=kind)
    if item.fmt != "mcq":
        return replace(item, template=name, params=params)
    picked = _balanced(rng, item.key.coef, pool, weights=weights, tie=tie)
    ch, tex, why, letter = choices(item.key, list(picked.values()), rng)
    return _named(replace(item, template=name, choices=ch, reasons=why,
                          latex_choices=tex, answer=letter, params=params))


def _whole(v):
    """A wrong value prints only as a whole number, as the parents' options do."""
    if v is None:
        return None
    v = q(v)
    return v if v.denominator == 1 else None


# ------------------------------------------------------------ factored equation

FACTORED_WEIGHTS = (1.3, 18, 8, 1.3)


def factored_equation_alt1(rng: random.Random, seed: int, *, fmt="mcq", **kw) -> Item:
    """`nleq.factored_equation` with named wrong answers on both sides of the key."""
    item = factored_equation(rng, seed, fmt=fmt, **kw)
    roots = [Q(n, d) for n, d in item.params["roots"]]
    if item.params["ask"] != "product":
        raise ItemError("the sibling serves the parent's free draws, which ask for the product")
    product, total = Q(1), sum(roots)
    for r in roots:
        product *= r
    brackets = [paren(join(["x", mono(-r, "")])) for r in roots]
    pool = {
        "abs_key": Mis("lost the sign that the negative factor contributes", abs(product)),
        "sum_instead": Mis("added the solutions instead of multiplying them", total),
        "neg_sum": Mis("added the solutions and kept the signs printed in the brackets",
                       -total),
    }
    if len(roots) == 3:
        pool["signs_as_printed"] = Mis("used the numbers as they appear inside the "
                                       "brackets rather than the solutions", -product)
        a, b, c = roots
        pool["x_coef"] = Mis("expanded the brackets and gave the coefficient of x, which "
                             "adds the products of the solutions two at a time",
                             a * b + a * c + b * c)
        for i, br in enumerate(brackets):
            rest = Q(1)
            for j, r in enumerate(roots):
                if j != i:
                    rest *= r
            pool[f"drop{i}"] = Mis(f"left the factor {br} out", rest)
    for i, (br, r) in enumerate(zip(brackets, roots)):
        pool[f"one{i}"] = Mis(f"gave only the solution from the factor {br} instead of "
                              f"the product of all the solutions", r)
    pool = {k: Mis(m.reason, _whole(m.value)) for k, m in pool.items()}
    # with no solution of 1 or -1 the product is the largest number on the page;
    # its negative beside it means size alone does not find it
    tie = None
    if all(abs(r) != 1 for r in roots):
        tie = next((k for k, m in pool.items() if m.value == -product), None)
    return _reissue(item, "nleq.factored_equation_alt1", "nleq_factored_alt1", pool, rng,
                    FACTORED_WEIGHTS, tie=tie)


# ------------------------------------------------------------ tangent point

TANGENT_WEIGHTS = (2, 1, 1, 2)


def tangent_point_alt1(rng: random.Random, seed: int, *, fmt="mcq", **kw) -> Item:
    """`nleq.tangent_point` with named wrong answers on both sides of the key."""
    item = tangent_point(rng, seed, fmt=fmt, **kw)
    p = item.params
    a, b, c, m = (Q(*p[k]) for k in ("a", "b", "c", "m"))
    key = (m - b) / (2 * a)
    root_c = _sqrt_bound(c)
    pool = {
        "negate": Mis("subtracted the two slopes in the wrong order", -key),
        "root_const": Mis("took the square root of the curve's constant term", root_c),
        "neg_root_const": Mis("took the square root of the curve's constant term "
                              "and then changed its sign", -root_c if root_c else None),
        "no_double": Mis("divided by the leading coefficient instead of twice it",
                         (m - b) / a),
        "slope_only": Mis("used the line's slope on its own", m),
        "vertex": Mis("gave the x-coordinate of the parabola's vertex, leaving the "
                      "line's slope out", -b / (2 * a)),
        "add_slopes": Mis("added the line's slope to the x-coefficient instead of "
                          "subtracting it", (m + b) / (2 * a)),
        "no_lead": Mis("divided by 2 and left out the leading coefficient",
                       (m - b) / 2 if a not in (1, -1) else None),
    }
    pool = {k: Mis(v.reason, _whole(v.value)) for k, v in pool.items()}
    return _reissue(item, "nleq.tangent_point_alt1", "nleq_tangent_point_alt1", pool, rng,
                    TANGENT_WEIGHTS)

