"""Helpers for the math wave m2 templates of this topic.

Nothing written before m2 imports this module, so nothing here can change an
older template's items.

`offer` chooses which named wrong answers an item prints. The options are
always printed in ascending order, so the key's letter is fixed by how many of
the printed wrong answers lie below it. A pool whose mistakes all overshoot the
key would put the key on A in every draw, and a student learns to guess A. So
each m2 pool names real mistakes on both sides of the key, and `offer` draws
how many of the three printed ones come from below it. Every printed wrong
answer is still a named misconception; no filler is ever added.
"""

from __future__ import annotations

import random
from fractions import Fraction

from ....exact import MINUS, Exact
from ....item import ItemError, Mis

__all__ = ["offer", "num_text", "terminating", "spr_or_mcq"]


def terminating(v: Exact, places: int = 2) -> bool:
    """A rational value whose decimal stops within `places` digits."""
    if not v.is_rational:
        return False
    return (v.coef * 10 ** places).denominator == 1


def num_text(v: Exact) -> str:
    """A value as the page prints it: 1,568 or 2,345.5, never a fraction for
    a decimal that stops, and every digit kept (a `%g` format drops digits
    past the sixth)."""
    if not v.is_rational or v.coef.denominator == 1:
        return v.plain()
    f = v.coef
    d = f.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return v.plain()
    sign = MINUS if f < 0 else ""
    f = abs(f)
    whole = f.numerator // f.denominator
    frac = f - whole
    digits = ""
    while frac:
        frac *= 10
        digit = frac.numerator // frac.denominator
        digits += str(digit)
        frac -= digit
    return f"{sign}{whole:,}.{digits}"


def _printable(v: Exact, places: int | None) -> bool:
    """Whether a wrong answer prints the way the SAT prints its options.

    `places=None` takes any value; otherwise the rational part (the
    coefficient of π, for a value in π) must stop within `places` decimals.
    """
    if places is None:
        return True
    return (v.coef * 10 ** places).denominator == 1


def offer(key: Exact, pool: dict[str, Mis], rng: random.Random, *, places: int | None = 2,
          text=None) -> list[Mis]:
    """Three named wrong answers from `pool`, drawn from both sides of the key.

    Values that are not positive, repeat the key or another option, print the
    same as one, or would print as an awkward decimal are left out. The number
    taken from below the key is drawn from what the pool allows.
    """
    show = text or (lambda v: v.plain())
    seen, printed = {key}, {show(key)}
    below: list[Mis] = []
    above: list[Mis] = []
    for m in pool.values():
        if m is None or m.value is None:
            continue
        v = m.value
        if not isinstance(v, Exact) or float(v) <= 0 or v in seen or not _printable(v, places):
            continue
        t = show(v)
        if t in printed:
            continue
        seen.add(v)
        printed.add(t)
        (below if float(v) < float(key) else above).append(m)
    lo, hi = max(0, 3 - len(above)), min(3, len(below))
    if lo > hi:
        raise ItemError("fewer than three named wrong answers")
    n = rng.randint(lo, hi)
    return rng.sample(below, n) + rng.sample(above, 3 - n)


def spr_or_mcq(rng: random.Random, fmt, p_spr: float) -> str:
    return fmt or ("spr" if rng.random() < p_spr else "mcq")


def frac(x) -> Fraction:
    return Fraction(x)
