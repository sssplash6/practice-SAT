"""Corrected siblings (meeting 2026-12-07, task 5: "review the traps before launch").

Each template here REPLACES its parent in serving (`satbank/serving.py`, REPLACED). The parent
keeps generating by (template, seed), so saved questions regenerate exactly; only new draws come
from here. The mathematics, stems, tiers and formats are the parent's; what changes is the set of
wrong answers printed beside the key.

  RADICAL_FORM_EASY1_ALT1  the parent's "root as a power" draws printed the key as the only option
                           with a fractional exponent, so it was findable without the mathematics
                           (22 of 40 draws). Every draw now also prints one wrong answer written as
                           a fractional exponent or a fraction times the variable.
  GROWTH_ROOT_ALT1         the parent's key was option A in every draw: the true n-th root is
                           always below each of its named mistakes. Three named mistakes that land
                           below the key are added, and each draw prints 0, 1, 2 or 3 of them, so
                           the key letter spreads over A to D.
  MATCH_CONSTANT_ALT1      the parent padded 5% of its multiple-choice draws with a "near-miss
                           arithmetic slip" (key + 1), kept three wrong answers no route produces
                           (2c, k - 2c, a/m + m, 2ad: College Board's own numbers, named only by
                           their arithmetic), and keyed A in 36% of draws (the scale shape always).
                           Every pool here is a list of named routes wide enough to need no filler,
                           with wrong answers on both sides of the key.
"""

from __future__ import annotations

import itertools
import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..render import MINUS, Q, join, mono, num, pc, poly, power, root, sent
from .bluebook_kinds import _NTH
from .constants import LETTERS, VARS, _griddable
from .easy import _ORD, EASY_VARS, ROOT_FRAMES
from .kit import Slip, frame_stem, text_item

__all__ = ["radical_form_easy_alt1", "growth_root_alt1", "match_constant_alt1"]


# ------------------------------------------------- RADICAL_FORM_EASY1_ALT1

def radical_form_easy_alt1(rng: random.Random, seed: int, *, shape=None, var=None,
                           n=None, frame=None) -> Item:
    """An exponent of 1/n written as a root, or a root written as a power."""
    shape = shape or rng.choice(["to_root", "to_power"])
    var = var or rng.choice(EASY_VARS)
    frame = frame or rng.choice(ROOT_FRAMES)
    n = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) if n is None else n)

    if shape == "to_root":                           # x^(1/n)
        expr = f"({var})^(1/{n})"
        key = root(n, var)
        pool = {
            "coef": Slip("read the exponent as a coefficient", f"(1/{n}) · {var}"),
            "times": Slip("read the denominator of the exponent as a multiplier",
                          f"{n} · {var}"),
            "inside": Slip("put the denominator of the exponent under the radical "
                           "as a power instead of using it as the index",
                           f"√({power(var, n)})"),
            "power": Slip("used the denominator as the power of the variable",
                          power(var, n)),
        }
        # the radical key always sits beside a second radical
        anchors = ["inside"]
        why = f"An exponent of 1/{n} is the {_ORD[n]} root, so {expr} is {key}."
    else:                                            # ⁿ√x as a power
        expr = root(n, var)
        key = power(var, Q(1, n))
        pool = {
            "power": Slip("used the index of the root as the exponent",
                          power(var, n)),
            "times": Slip("read the index of the root as a multiplier",
                          f"{n} · {var}"),
            "divide": Slip("read the root as division by its index",
                           f"{var}/{n}"),
            "negative": Slip("wrote the index as a negative exponent",
                             power(var, -n)),
            "neg_frac": Slip(f"wrote the root as the power −1/{n}, as if a root "
                             f"were a reciprocal", power(var, Q(-1, n))),
            "coef": Slip(f"read the root as multiplying by 1/{n}",
                         f"(1/{n}) · {var}"),
        }
        anchors = ["neg_frac", "coef"]
        if n != 2:
            pool["half"] = Slip("wrote the root as the power 1/2, as if every root "
                                "were a square root", power(var, Q(1, 2)))
            anchors.append("half")
        why = f"The {_ORD[n]} root of {var} is {var} to the power 1/{n}, {key}."

    # one wrong answer always shares the key's look (a radical beside the
    # radical key; a fractional exponent or a 1/n beside the fractional
    # exponent), so the key is never the only option of its kind
    first = rng.choice(anchors)
    rest = [k for k in pool if k != first]
    rng.shuffle(rest)
    slips = [pool[k] for k in [first] + rest]
    stem = frame_stem(frame, f"{expr}, where {var} > 0")
    P = {"kind": "eqx_radical_form_easy_alt1", "expr": expr, "vars": [var]}
    return text_item("eqx.radical_form_easy1_alt1", "exponent rules", "easy", seed,
                     stem, why, key, (lambda s: s), slips, rng, P)


# ------------------------------------------------------- GROWTH_ROOT_ALT1

def growth_root_alt1(rng: random.Random, seed: int, *, base=None, n=None,
                     fname=None, below=None) -> Item:
    """(B)^(x/n) as (1 + p/100)^x: p is the n-th root of B, less one, in percent.

    `below` is how many of the three wrong answers sit under the key (0 to 3),
    which is the key's letter. Three below is possible for fewer bases than
    none below, and a draw that cannot place the key is redrawn, so a free draw
    asks for the harder positions more often; the weights were measured over
    seeds 0 to 999 to leave each letter near a quarter.
    """
    base = Q(base) if base is not None else Q(rng.randint(110, 260), 100)
    n = int(rng.choice([2, 3, 4, 5, 6]) if n is None else n)
    fname = fname or rng.choice(["f", "g", "h"])
    below = int(rng.choice([0] * 3 + [1] * 3 + [2] * 5 + [3] * 8)
                if below is None else below)
    B = float(base)
    true_p = 100 * (B ** (1 / n) - 1)
    key = round(true_p)
    # "closest to": the true value must not sit on a half, and (below) no other
    # option may come within 3 of the key, so only one option can be nearest
    if abs(true_p - key) > 0.49 or key < 1:
        raise ItemError("the true value is too near a half")

    def opt(v: float):
        r = round(v)
        return E(r) if abs(v - r) <= 0.49 else None

    dec_txt = f"{B:.2f}".rstrip("0").rstrip(".")
    pct = int(round(100 * (B - 1)))
    nth = _NTH[n]
    pool = {
        # above the key
        "per_n": Mis(f"divided the percent increase by {n} instead of taking the "
                     f"{nth} root", opt(100 * (B - 1) / n)),
        "base_n": Mis(f"divided {dec_txt} by {n}", opt(100 * B / n)),
        "whole": Mis(f"used the growth over {n} units of x as the growth per unit",
                     opt(100 * (B - 1))),
        "sqrt": Mis("took a square root instead of the root the exponent calls for",
                    opt(100 * (B ** 0.5 - 1)) if n != 2 else None),
        # below the key
        "factor": Mis(f"took the {nth} root of {dec_txt} and reported the growth "
                      f"factor, about {B ** (1 / n):.2f}, instead of the percent "
                      f"increase", opt(B ** (1 / n))),
        "root_pct": Mis(f"took the {nth} root of the percent increase, {pct}, "
                        f"instead of the {nth} root of {dec_txt}",
                        opt(pct ** (1 / n))),
        "twice": Mis(f"took the {nth} root and then also divided the percent "
                     f"increase by {n}", opt(true_p / n)),
    }
    good = {k: m for k, m in pool.items() if m.value is not None}
    sets = []
    for combo in itertools.combinations(sorted(good), 3):
        vals = [int(float(good[k].value)) for k in combo] + [key]
        if min(abs(x - y) for x, y in itertools.combinations(vals, 2)) < 3:
            continue
        if sum(1 for v in vals[:3] if v < key) == below:
            sets.append(combo)
    if not sets:
        raise ItemError("no three well-spaced wrong answers put the key there")
    picked = [good[k] for k in rng.choice(sets)]
    stem = sent(f"{fname}(x) = ({dec_txt})^(x/{n})\nThe function {fname} is defined by "
                f"the given equation. The equation can be rewritten as {fname}(x) = "
                f"(1 + p/100)^x, where p is a constant. Which of the following is "
                f"closest to the value of p ?")
    ex = E(key)
    ch, tex, reasons, ltr = assemble(ex, picked, rng, named_only=True)
    why = (f"({dec_txt})^(x/{n}) is (({dec_txt})^(1/{n}))^x, and ({dec_txt})^(1/{n}) is "
           f"about {B ** (1 / n):.4f}, so p is about {true_p:.2f}.")
    P = {"kind": "eqx_growth_root_alt1", "base": B, "n": n}
    return Item("eqx.growth_root_alt1", "exponent rules", "hard", seed, stem, "mcq", ex,
                ltr, why, ch, reasons, tex, params=P)


# ---------------------------------------------------- MATCH_CONSTANT_ALT1

def _transform(k: float, x: float) -> bool:
    """Is x the key doubled, halved, tripled, a third, ten times, a tenth,
    negated or inverted?"""
    for f in (2, 0.5, 3, 1 / 3, 10, 0.1, -1):
        if abs(x - k * f) < 1e-9 * max(1.0, abs(x)):
            return True
    return k != 0 and abs(x - 1 / k) < 1e-9 * max(1.0, abs(x))


def _around(key: E, pool: list[Mis], rng: random.Random) -> list[Mis]:
    """Three named wrong answers, with the number of them below the key taken
    uniformly from the counts this pool can make.

    The key is never the only option of its sign or of its printed form, never
    the midpoint of two of the wrong answers, never the hub that two of them
    are a simple transform of (x2, /2, x3, /3, x10, /10, sign, reciprocal), and
    no two options share a value.
    """
    seen, cands = {float(key)}, []
    for m in pool:
        if m.value is None or float(m.value) in seen:
            continue
        seen.add(float(m.value))
        cands.append(m)
    k = float(key)
    groups: dict[int, list] = {}
    for combo in itertools.combinations(cands, 3):
        if not any((float(m.value) < 0) == (k < 0) for m in combo):
            continue
        if not any(m.value.form == key.form for m in combo):
            continue
        vs = [float(m.value) for m in combo]
        if any(abs((x + y) / 2 - k) < 1e-9 for x, y in itertools.combinations(vs, 2)):
            continue
        if sum(1 for x in vs if _transform(k, x)) >= 2:
            continue
        groups.setdefault(sum(1 for m in combo if float(m.value) < k), []).append(combo)
    if not groups:
        raise ItemError("no three named wrong answers fit beside the key")
    return list(rng.choice(groups[rng.choice(sorted(groups))]))


def _whole(v: Q):
    """A route's value, offered only when it comes out whole: a student who
    reaches a fraction for a letter the stem calls a constant would recheck."""
    v = Q(v)
    return E(v) if v.denominator == 1 else None


def _plain(v: Q):
    """A mismatched ratio, offered only while it still reads like an answer:
    27/1300 beside 3/100 is crossed out on sight, which helps nobody."""
    v = Q(v)
    return E(v) if v.denominator <= 60 else None


def match_constant_alt1(rng: random.Random, seed: int, *, shape=None, var=None,
                        letter=None, other=None, fmt=None, a=None, b=None, c=None,
                        d=None, e=None, k=None, m=None, scale=None) -> Item:
    """Two expressions agree for every x; what does the constant have to be?"""
    shape = shape or rng.choice(["factor_out", "factor_pair", "rational", "scale",
                                 "expand_sub", "cubic_pair"])
    var = var or rng.choice(VARS)
    letter = letter or rng.choice([l for l in LETTERS if l != var])
    v2 = mono(1, [(var, 2)])

    if shape == "factor_out":                        # c·v² + @v ≡ v(c·v + k)
        c = Q(rng.choice([2, 3, 4, 5, 6, 7]) if c is None else c)
        k = Q(rng.choice([3, 5, 7, 9, 11, 13, 15]) if k is None else k)
        if k == c:
            raise ItemError("the two numbers must differ")
        lhs = join([mono(c, [(var, 2)]), f"{letter}{var}"])
        rhs = f"{var}({join([mono(c, [(var, 1)]), mono(k, [])])})"
        stem = sent(f"The expression {lhs} is equivalent to {rhs} for some constant "
                    f"{letter}. What is the value of {letter} ?")
        key = k
        mistakes = [
            Mis(f"reported the coefficient of {v2} instead", E(c)),
            Mis("multiplied the two numbers in the factored form", E(c * k)),
            Mis("added the two numbers in the factored form", E(c + k)),
            Mis(f"subtracted the coefficient of {v2} from the number inside the "
                f"parentheses", E(k - c)),
            Mis(f"gave {letter} the opposite sign to the number inside the "
                f"parentheses", E(-k)),
        ]
        why = (f"{rhs} multiplies out to "
               f"{join([mono(c, [(var, 2)]), mono(k, [(var, 1)])])}, so "
               f"{letter}{var} has to be {mono(k, [(var, 1)])}.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "affine", "vars": [var],
                  "lhs": lhs, "rhs": rhs, "letter": letter}
    elif shape == "factor_pair":                     # a·v² + b·v + c ≡ (a·v − d)(v + @)
        a = Q(rng.choice([2, 3, 4, 5]) if a is None else a)
        d = Q(rng.choice([1, 2, 3, 4, 5, 6, 7]) if d is None else d)
        k = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if k is None else k)
        quad = pc([-d * k, a * k - d, a])
        lhs, rhs = poly(quad, var), (f"({join([mono(a, [(var, 1)]), mono(-d, [])])})"
                                     f"({var} + {letter})")
        stem = sent(f"{lhs}\nIf the given expression is rewritten in the form "
                    f"{rhs}, where {letter} is a constant, what is the value of "
                    f"{letter} ?")
        key = k
        mistakes = [
            Mis("reported the constant term of the expression instead", E(-d * k)),
            Mis("divided the constant term by the leading coefficient", E(-d * k / a)),
            Mis("used the number in the first bracket and dropped its minus sign",
                E(d)),
            Mis("reported the coefficient of the middle term",
                E(a * k - d) if a * k != d else None),
            Mis(f"matched the constant terms but solved {num(-d)}{letter} = "
                f"{num(-d * k)} with the wrong sign", E(-k)),
        ]
        why = (f"The two brackets multiply to "
               f"{poly(pc([-d * k, a * k - d, a]), var)} only when {letter} makes "
               f"the constant term {num(-d * k)}.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "affine", "vars": [var],
                  "lhs": lhs, "rhs": rhs, "letter": letter}
    elif shape == "rational":                        # a/(m·v + m·k) ≡ (a/m)/(v + @)
        m = Q(rng.choice([2, 3, 4, 5, 6, 7, 8]) if m is None else m)
        k = Q(rng.choice([2, 3, 5, 6, 7, 8, 9, 10, 11, 12]) if k is None else k)
        a = Q(m * rng.choice([2, 3, 4, 5, 6]) if a is None else a)
        if a % m != 0 or a / m == k:
            raise ItemError("the numerator must reduce to a whole number")
        lhs = f"{num(a)}/({join([mono(m, [(var, 1)]), mono(m * k, [])])})"
        rhs = f"{num(a / m)}/({var} + {letter})"
        stem = sent(f"The expression {lhs} is equivalent to {rhs}, where {letter} is "
                    f"a constant and {var} > 0. What is the value of {letter}?")
        key = k
        mistakes = [
            Mis("multiplied the two numbers in the denominator instead of dividing "
                "the constant by the coefficient", E(m * m * k)),
            Mis("reported the numerator instead of the constant", E(a)),
            Mis("divided the constant by the new numerator instead of by the "
                "coefficient", E(m * k / (a / m))),
            Mis(f"reported the constant in the denominator without dividing it by "
                f"{num(m)}", E(m * k)),
            Mis("reported the new numerator instead of the constant", E(a / m)),
        ]
        why = (f"Dividing the numerator and the denominator by {num(m)} turns "
               f"{lhs} into {num(a / m)} over {join([mono(1, [(var, 1)]), mono(k, [])])}.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "affine", "vars": [var],
                  "lhs": lhs, "rhs": rhs, "letter": letter}
    elif shape == "scale":                           # s(A v² + B v + C), find s
        a = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if a is None else a)
        b = Q(rng.choice([3, 5, 7, 9, 11, 13]) if b is None else b)
        c = Q(rng.choice([6, 11, 13, 17, 19, 23]) if c is None else c)
        scale = Q(rng.choice([Q(9, 100), Q(3, 100), Q(1, 4), Q(1, 2), Q(6, 100),
                              Q(12, 100), Q(15, 100)]) if scale is None else Q(scale))
        lhs = poly(pc([scale * c, scale * b, scale * a]), var, decimal=True)
        rhs = f"{letter}({poly(pc([c, b, a]), var)})"
        stem = sent(f"{lhs}\nThe given expression can be rewritten as {rhs}, where "
                    f"{letter} is a constant. What is the value of {letter}?")
        key = scale
        mistakes = [
            Mis("reported the leading coefficient of the given expression",
                E(scale * a)),
            Mis("divided each coefficient in the parentheses by the given one, the "
                "wrong way round", E(1 / scale)),
            Mis("reported the middle coefficient of the given expression",
                E(scale * b)),
            Mis("reported the constant term of the given expression", E(scale * c)),
            Mis("divided the leading coefficient of the given expression by the "
                "constant term in the parentheses", _plain(scale * a / c)),
            Mis("divided the leading coefficient of the given expression by the "
                "middle coefficient in the parentheses", _plain(scale * a / b)),
            Mis("divided the middle coefficient of the given expression by the "
                "constant term in the parentheses", _plain(scale * b / c)),
        ]
        why = (f"Every coefficient of {lhs} is the matching coefficient of "
               f"{poly(pc([c, b, a]), var)} multiplied by the same number.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "affine", "vars": [var],
                  "lhs": lhs, "rhs": rhs, "letter": letter}
    elif shape == "expand_sub":                      # m(a v² + @v + c) − e·v(@ + d)
        m = Q(rng.choice([2, 3, 4, 5]) if m is None else m)
        a = Q(rng.choice([2, 3, 4, 5]) if a is None else a)
        c = Q(rng.choice([4, 6, 8, 9, 12]) if c is None else c)
        e = Q(rng.choice([8, 12, 16, 20, 24]) if e is None else e)
        d = Q(rng.choice([2, 3, 4, 5, 6]) if d is None else d)
        k = Q(rng.choice([3, 5, 7, 9, 11, 13]) if k is None else k)
        gathered = m * k - e * k - e * d               # the coefficient of v
        lhs = (f"{num(m)}({join([mono(a, [(var, 2)]), f'{letter}{var}', mono(c, [])])}) "
               f"{MINUS} {num(e)}{var}({letter} + {num(d)})")
        rhs = poly(pc([m * c, gathered, m * a]), var)
        stem = sent(f"In the expression {lhs}, {letter} is a constant. This "
                    f"expression is equivalent to the expression {rhs}. What is the "
                    f"value of {letter} ?")
        key = k
        mistakes = [
            Mis(f"reported the coefficient of {var} in the second expression "
                f"without its minus sign", E(abs(gathered))),
            Mis(f"reported the number that multiplies {letter} after gathering, "
                f"without its minus sign", E(e - m)),
            Mis("reported the constant term of the second expression instead of "
                "using the coefficient of the variable", E(m * c)),
            Mis(f"changed the sign of {letter}", E(-k)),
            Mis(f"left {num(e)} times {num(d)} out when gathering the {var}-terms",
                _whole(gathered / (m - e))),
            Mis(f"added {num(e * d)} instead of subtracting it when gathering the "
                f"{var}-terms", _whole((gathered - e * d) / (m - e))),
        ]
        why = (f"Expanding gathers the {var}-terms into "
               f"({num(m)} {MINUS} {num(e)}){letter} {MINUS} {num(e * d)}, and that "
               f"has to equal {num(gathered)}.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "affine", "vars": [var],
                  "lhs": lhs, "rhs": rhs, "letter": letter}
    else:                                            # cubic_pair
        other = other or rng.choice([l for l in LETTERS if l not in (var, letter)])
        a = Q(rng.choice([2, 3, 4, 5, 6]) if a is None else a)
        b = Q(rng.choice([2, 3, 4, 5, 6, 7, 8]) if b is None else b)
        c = Q(rng.choice([2, 3, 4, 5]) if c is None else c)
        d = Q(rng.choice([2, 3, 4, 5, 6]) if d is None else d)
        e = Q(rng.choice([2, 3, 4, 5, 6]) if e is None else e)
        cube = pc([c * e, a * e - c * b, c * d - a * b, a * d])
        lhs = (f"({join([f'{letter}{var}', mono(c, [])])})"
               f"({join([mono(d, [(var, 2)]), f'{MINUS}{other}{var}', mono(e, [])])})")
        rhs = poly(cube, var)
        stem = sent(f"{lhs} = {rhs}\nThe equation above is true for all {var}, where "
                    f"{letter} and {other} are constants. What is the value of "
                    f"{letter}{other} ?")
        key = a * b
        mistakes = [
            Mis(f"multiplied the constant in the first bracket by {other} instead "
                f"of {letter}", E(c * b)),
            Mis("reported the leading coefficient of the cubic", E(a * d)),
            Mis(f"reported {letter} + {other} rather than their product", E(a + b)),
            Mis(f"lost the minus sign in front of {other}{var} when matching the "
                f"{v2}-terms", E(-a * b)),
            Mis("reported the constant term of the cubic", E(c * e)),
            Mis(f"multiplied {letter} by the constant in the second bracket instead "
                f"of by {other}", E(a * e)),
        ]
        why = (f"The leading term forces {letter} = {num(a)}, and the "
               f"{v2}-term then forces {other} = {num(b)}.")
        params = {"kind": "eqx_match_constant_alt1", "shape": "cubic_pair", "var": var,
                  "c": float(c), "d": float(d), "e": float(e), "rhs": rhs,
                  "ask": "product"}
        fmt = fmt or "mcq"

    fmt = fmt or ("spr" if rng.random() < 0.35 else "mcq")
    ex = E(key)
    if fmt == "spr":
        if not _griddable(Q(key)) or key < 0:
            raise ItemError("that constant would not go into a grid-in")
        return Item("eqx.match_constant_alt1", "equivalent expressions", "medium", seed,
                    stem, "spr", ex, ex.gridin(), why, params=params,
                    spr_mistakes=gridin_mistakes(ex, mistakes))
    picked = _around(ex, mistakes, rng)
    ch, tex, reasons, ltr = assemble(ex, picked, rng, signed=True, named_only=True)
    return Item("eqx.match_constant_alt1", "equivalent expressions", "hard", seed, stem,
                "mcq", ex, ltr, why, ch, reasons, tex, params=params)
