"""FACTOR_CONSTANT_ALT1: a corrected sibling (meeting 2026-12-07, task 5: "review the traps").

It REPLACES `eqx.factor_constant` in serving (`satbank/serving.py`, REPLACED); the parent keeps
generating by (template, seed) for saved questions. Same shapes, stems, tier and formats.

The parent keyed A in 61% of its multiple-choice draws and D in none. In the "which could be c"
frame every named mistake (b(b + 1), b² + 2b, b² + 3b) sits above the key b², so b² was always
the smallest of an evenly spaced set; in the difference-of-squares frame the key could not be
D. Here each frame names mistakes on both sides of the key, and a draw prints 0 to 3 of them
below it, so the key letter spreads over A to D. The parent's "multiplied the denominator by the
constant instead of taking a square root" printed the denominator c itself, which no route
produces; it is replaced by three honest routes (k² = d/c, k² = c + d, and c√d for √(cd)).
"""

from __future__ import annotations

import functools
import itertools
import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..render import MINUS, Q, mono, pc, poly, sent

__all__ = ["factor_constant_alt1"]

# how often 0, 1, 2 or 3 wrong options are taken from below the key, per frame; the
# "which could be c" frame has three honest values below b² only for b = 5, 6 and 7,
# so it leans hard toward D, and the difference-of-squares frame leans toward C and D
# to make up the rest; measured over seeds 0 to 999, each letter is near a quarter
LEAN = {"sq_over": (3, 1.2, 1.5, 12), "sq_diff": (1.4, 1, 1.4, 1.6)}

_SIMPLE = (2, 3, 4, 10, 0.5, 1 / 3, 0.25, 0.1)


def _related(a: float, b: float) -> bool:
    """b is a double, half, triple, tenth or square of a, or the other way round."""
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, k) for k in _SIMPLE)
            or abs(b - a * a) < 1e-9 * max(1, b) or abs(a - b * b) < 1e-9 * max(1, a))


def _gives_key_away(vals: list[float], ki: int) -> bool:
    """The key is the midpoint of two options, one of an evenly spaced set (the parent's
    "which could be c" key was always the first of b², b² + b, b² + 2b, b² + 3b), the
    hub the others are simple transforms of, or far from the other three."""
    k = vals[ki]
    rest = [v for i, v in enumerate(vals) if i != ki]
    tol = 1e-9 * max(1.0, abs(k))
    if any(abs(k - (x + y) / 2) <= tol for x, y in itertools.combinations(rest, 2)):
        return True
    s = sorted(vals)
    d = [s[i + 1] - s[i] for i in range(3)]
    if all(abs(x - d[0]) <= 1e-9 * max(1.0, d[0]) for x in d):
        return True
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a) for a in range(4)]
    if edges[ki] >= 2 and edges[ki] >= max(edges):
        return True
    spread = max(rest) - min(rest)
    return spread > 0 and min(abs(k - x) for x in rest) >= 3 * spread


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """This topic's official stems, as the source items print them."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(" ".join(src.build(random.Random(0)).stem.lower().split()))
        except Exception:                                   # noqa: BLE001
            continue
    return frozenset(out)


def _fresh(stem: str) -> str:
    """Practice never serves a copy of an official question (server/drill.py pinned), so
    the sibling never makes one: "(x² − c)/(x − b)" with the letter x is item 3.6."""
    if " ".join(stem.lower().split()) in _official_stems():
        raise ItemError("the stem reproduces an official question")
    return stem


def _fair_three(key, pool: list[Mis], rng: random.Random, lean) -> list[Mis]:
    """Three named mistakes on the sides `lean` favours, none giving the key away."""
    seen, cands = {key}, []
    for m in pool:
        if m.value is None or m.value in seen or float(m.value) <= 0:
            continue
        seen.add(m.value)
        cands.append(m)
    kf = float(key)
    below = [m for m in cands if float(m.value) < kf]
    above = [m for m in cands if float(m.value) > kf]
    splits = [j for j in range(4) if len(below) >= j and len(above) >= 3 - j]
    order = []
    while splits:
        j = rng.choices(splits, weights=[lean[x] for x in splits])[0]
        order.append(j)
        splits.remove(j)
    for j in order:
        sets = [lo + hi for lo in itertools.combinations(below, j)
                for hi in itertools.combinations(above, 3 - j)]
        rng.shuffle(sets)
        for picked in sets:
            if not any(m.value.form == key.form for m in picked):
                continue
            vals = sorted([kf] + [float(m.value) for m in picked])
            if not _gives_key_away(vals, vals.index(kf)):
                return list(picked)
    raise ItemError("no three named mistakes leave the key unguessable")


def factor_constant_alt1(rng: random.Random, seed: int) -> Item:
    """A factorisation with a constant missing, and the constant is the answer."""
    shape = rng.choice(["sq_over", "sq_diff", "cubic_root"])
    var = rng.choice(["x", "n", "t", "w"])

    if shape == "sq_over":
        if var == "x":                  # with x this stem is official item 3.6, never served
            var = rng.choice(["n", "t", "w"])
        letter, other = "c", "b"
        b = rng.randint(2, 9)
        key = Q(b * b)

        def non_square(v: int):
            """Any perfect square could be c (take b = its root), so none is offered."""
            return E(v) if v > 0 and math.isqrt(v) ** 2 != v else None

        expr = f"({var}² {MINUS} {letter})/({var} {MINUS} {other})"
        stem = sent(f"{expr}\nIn the expression above, {other} and {letter} are "
                    f"positive integers. If the expression is equivalent to "
                    f"{var} + {other} and {var} ≠ {other}, which of the following "
                    f"could be the value of {letter} ?")
        mistakes = [
            # above b²: the parent's named mistakes
            Mis("kept the middle terms of the expansion instead of letting them "
                "cancel", non_square(b * b + 2 * b)),
            Mis(f"used {other}({other} + 1) in place of {other}²", non_square(b * b + b)),
            Mis(f"left three copies of {other} behind when expanding",
                non_square(b * b + 3 * b)),
            Mis(f"cubed {other} instead of squaring it", non_square(b ** 3)),
            # below b²
            Mis(f"doubled {other} instead of squaring it", non_square(2 * b)),
            Mis(f"used {other}({other} {MINUS} 1) in place of {other}²",
                non_square(b * b - b)),
            Mis(f"dropped the square, taking ({var} {MINUS} {other})({var} + {other}) "
                f"to be {var}² {MINUS} {other}", non_square(b)),
        ]
        why = (f"({var} {MINUS} {other})({var} + {other}) is {var}² {MINUS} {other}², "
               f"so {letter} has to be a perfect square.")
        params = {"kind": "eqx_factor_constant_alt1", "shape": "sq_over", "var": var,
                  "numerator": f"{var}² − @c", "denominator": f"{var} − @b",
                  "target": f"{var} + @b", "max_b": 60}
        ex = E(key)
    elif shape == "sq_diff":
        letter = "k"
        d = rng.choice([2, 3, 4, 5, 6, 7, 8, 10, 11, 12])
        c = rng.choice([2, 3, 4, 5])
        if int(math.isqrt(c * d)) ** 2 == c * d:
            raise ItemError("a whole-number constant makes three options collapse")
        lead_txt = f"(1/{c})"
        expr = f"{lead_txt}{var}² {MINUS} {d}"
        stem = sent(f"The expression {expr} can be rewritten as "
                    f"{lead_txt}({var} {MINUS} {letter})({var} + {letter}), where "
                    f"{letter} is a positive constant. What is the value of "
                    f"{letter} ?")
        ex = E(1, 0, c * d)
        mistakes = [
            Mis(f"gave {letter}² instead of {letter}", E(c * d)),
            Mis("left the denominator out before taking the square root", E(1, 0, d)),
            Mis("reported the constant term of the expression", E(d)),
            Mis(f"divided {d} by {c} instead of multiplying before taking the square "
                f"root", E(1, 0, Q(d, c))),
            Mis(f"took the square root of {d} but multiplied it by {c} instead of "
                f"by √{c}", E(c, 0, d)),
            Mis(f"added {c} to {d} instead of multiplying before taking the square "
                f"root", E(1, 0, c + d)),
        ]
        why = (f"{lead_txt}({var} {MINUS} {letter})({var} + {letter}) is "
               f"{lead_txt}{var}² {MINUS} {letter}²/{c}, so {letter}² is "
               f"{c} × {d}.")
        params = {"kind": "eqx_factor_constant_alt1", "shape": "sq_diff", "var": var,
                  "expr": expr, "lead": float(Q(1, c))}
    else:                                            # cubic_root, a grid-in
        letter = "b"
        lead = rng.choice([1, 2, 3, 4, 5])
        p = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
        q = rng.choice([5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
        if p >= q:
            raise ItemError("the two factors must differ, smaller one first")
        expr = poly(pc([0, lead * p * q, lead * (p + q), lead]), var)
        stem = sent(f"One of the factors of {expr} is {var} + {letter}, where "
                    f"{letter} is a positive constant. What is the smallest "
                    f"possible value of {letter}?")
        ex = E(p)
        why = (f"{expr} is {mono(lead, [(var, 1)])}"
               f"({var} + {p})({var} + {q}), so {letter} is {p} or {q}.")
        params = {"kind": "eqx_factor_constant_alt1", "shape": "cubic_root", "var": var,
                  "expr": expr, "ask": "smallest"}
        _fresh(stem)
        return Item("eqx.factor_constant_alt1", "factoring", "hard", seed, stem, "spr",
                    ex, ex.gridin(), why, params=params,
                    spr_mistakes=gridin_mistakes(ex, [
                        Mis("chose the larger positive factor instead of the smallest", E(q)),
                        Mis("reported the sum of the two positive factor constants", E(p + q)),
                        Mis("reported the product of the two positive factor constants",
                            E(p * q)),
                    ]))

    # the parent drew a grid-in for a quarter of its difference-of-squares draws and
    # refused every one (the constant is a radical); that draw is refused here too, so
    # the three frames keep the parent's shares
    if shape == "sq_diff" and rng.random() < 0.25:
        raise ItemError("that constant cannot be entered in a grid-in")
    _fresh(stem)
    picked = _fair_three(ex, mistakes, rng, LEAN[shape])
    ch, tex, reasons, letter_ = assemble(ex, picked, rng, signed=False, named_only=True)
    if shape == "sq_over":
        params["candidates"] = [float(str(o).replace(",", "").replace(MINUS, "-"))
                                for o in ch]
    return Item("eqx.factor_constant_alt1", "factoring", "hard", seed, stem, "mcq",
                ex, letter_, why, ch, reasons, tex, params=params)
