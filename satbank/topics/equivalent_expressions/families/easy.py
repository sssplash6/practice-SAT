"""Easy one-step rewrites, modelled on the official easy items 1.4, 1.17 and
1.23: multiply monomials, read one constant off a one-step identity, and turn a
unit-fraction exponent into a root or back.

Each template keeps its wrong answers as a named pool ({key: reason}), so a
caller can name the three it wants with `wrongs=`, and a free draw takes three
of them in a shuffled order. Nothing here is shared with an older template:
the pools, the variable lists and the frames picked from are this file's own,
so no older template's rng stream or output can move.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble
from ..render import Q, mono, power, root, sent
from .kit import Slip, frame_stem, text_item

__all__ = ["monomial_product_easy", "match_constant_easy", "radical_form_easy"]

EASY_TRIPLES = [("x", "y", "z"), ("a", "b", "c"), ("p", "q", "r"), ("u", "v", "w"),
                ("j", "k", "n")]
EASY_VARS = ["x", "n", "p", "t", "w", "y", "z", "a"]
EASY_LETTERS = ["a", "b", "c", "k", "r"]
MATCH_VARS = ["x", "n", "p", "t", "w", "y", "z"]     # no a: a, b, c read as constants
EASY_FRAMES = ["which", "which_of_short", "which_expressions", "given", "above"]
ROOT_FRAMES = ["which", "which_of_short", "which_expressions"]


def _order(pool: dict, wrongs, rng: random.Random, first=None) -> list:
    """The pool keys in the order the options are tried: the caller's, or shuffled.

    `first` is a key a free draw always offers, so that the key never stands
    alone in its surface form (a lone radical among plain terms).
    """
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return list(wrongs)
    keys = [k for k in pool if k != first]
    rng.shuffle(keys)
    return ([first] if first else []) + keys


# ----------------------------------------------------- MONOMIAL_POWER_EASY1

def monomial_product_easy(rng: random.Random, seed: int, *, shape=None, names=None,
                          frame=None, a=None, b=None, m=None, n=None,
                          wrongs=None) -> Item:
    """Two or three monomials multiplied: coefficients multiply, exponents add."""
    shape = shape or rng.choice(["one_var", "two_var", "three"])
    X, Y, Z = names or rng.choice(EASY_TRIPLES)
    frame = frame or rng.choice(EASY_FRAMES)
    a = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if a is None else a)
    b = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10]) if b is None else b)
    if a == b:
        raise ItemError("two equal coefficients make the slips coincide")

    if shape == "one_var":                           # (a·Xᵐ)(b·Xⁿ)
        m = int(rng.choice([1, 2, 3, 4]) if m is None else m)
        n = int(rng.choice([1, 2, 3, 5]) if n is None else n)
        if m * n == m + n:
            raise ItemError("adding and multiplying the exponents would agree")
        expr = f"({mono(a, [(X, m)])})({mono(b, [(X, n)])})"
        show = (lambda t: mono(t[0], [(X, t[1])]))
        key = (a * b, m + n)
        pool = {
            "add_coefs": Slip("added the coefficients instead of multiplying them",
                              (a + b, m + n)),
            "mult_exps": Slip("multiplied the exponents instead of adding them",
                              (a * b, m * n)),
            "add_both": Slip("added the coefficients and multiplied the exponents",
                             (a + b, m * n)),
            "kept_exp": Slip("kept the larger exponent instead of adding the two",
                             (a * b, max(m, n))),
        }
        why = (f"Multiply the coefficients, {a} × {b} = {a * b}, and add the "
               f"exponents of {X}, {m} + {n} = {m + n}.")
        vs = [X]
    elif shape == "two_var":                         # (a·XY)(b·X)
        expr = f"({mono(a, [(X, 1), (Y, 1)])})({mono(b, [(X, 1)])})"
        show = (lambda t: mono(t[0], [(X, t[1]), (Y, t[2])]))
        key = (a * b, 2, 1)
        pool = {
            "add_coefs": Slip("added the coefficients instead of multiplying them",
                              (a + b, 2, 1)),
            "no_exps": Slip("multiplied the coefficients but added none of the "
                            "exponents", (a * b, 1, 1)),
            "squared_all": Slip(f"squared {Y} as well, though only one factor "
                                f"contains it", (a * b, 2, 2)),
            "one_var": Slip("added every exponent into one variable",
                            (a * b, 3, 0)),
        }
        why = (f"Multiply the coefficients, {a} × {b} = {a * b}; {X} · {X} is "
               f"{power(X, 2)} and {Y} appears once.")
        vs = sorted([X, Y])
    else:                                            # (a·YZ)(Y)(b·Z), item 1.17
        expr = f"({mono(a, [(Y, 1), (Z, 1)])})({Y})({mono(b, [(Z, 1)])})"
        show = (lambda t: mono(t[0], [(Y, t[1]), (Z, t[2])]))
        key = (a * b, 2, 2)
        pool = {
            "half_exps": Slip(f"added the exponents of {Y} but left {Z} alone",
                              (a * b, 2, 1)),
            "no_exps": Slip("multiplied the coefficients but added none of the "
                            "exponents", (a * b, 1, 1)),
            "add_coefs": Slip("added the three coefficients instead of multiplying "
                              "them", (a + b + 1, 1, 1)),
            "one_var": Slip("added every exponent into one variable",
                            (a * b, 4, 0)),
        }
        why = (f"The coefficients multiply, {a} × {b} = {a * b}, and {Y} and {Z} "
               f"each appear twice, giving {mono(a * b, [(Y, 2), (Z, 2)])}.")
        vs = sorted([Y, Z])

    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    stem = frame_stem(frame, expr)
    P = {"kind": "eqx_monomial_product_easy", "expr": expr, "vars": vs}
    return text_item("eqx.monomial_power_easy1", "exponent rules", "easy", seed,
                     stem, why, key, show, slips, rng, P)


# ----------------------------------------------------- MATCH_CONSTANT_EASY1

def match_constant_easy(rng: random.Random, seed: int, *, shape=None, var=None,
                        letter=None, c=None, k=None, wrongs=None) -> Item:
    """One-step identity, one missing constant, four printed numbers."""
    shape = shape or rng.choice(["factor_out", "inside", "outside"])
    var = var or rng.choice(MATCH_VARS)
    letter = letter or rng.choice([l for l in EASY_LETTERS if l != var])
    if letter == var:
        raise ItemError("the constant and the variable need different letters")

    if shape == "factor_out":                        # c·v² + @v ≡ v(c·v + k), item 1.4
        c = Q(rng.choice([2, 3, 4, 5, 6, 7]) if c is None else c)
        k = Q(rng.choice([3, 5, 7, 9, 11, 13, 15]) if k is None else k)
        lhs = f"{mono(c, [(var, 2)])} + {letter}{var}"
        rhs = f"{var}({mono(c, [(var, 1)])} + {mono(k, [])})"
        key = k
        sq = power(var, 2)
        pool = {
            "leading": Mis(f"reported the coefficient of {sq} instead", E(c)),
            "double": Mis(f"doubled the coefficient of {sq}", E(2 * c)),
            "gap": Mis(f"took twice the coefficient of {sq} away from the number "
                       f"inside the parentheses", E(k - 2 * c)),
            "product": Mis("multiplied the two numbers in the factored form",
                           E(c * k)),
        }
        why = (f"{rhs} multiplies out to {mono(c, [(var, 2)])} + "
               f"{mono(k, [(var, 1)])}, so {letter}{var} has to be "
               f"{mono(k, [(var, 1)])}.")
    elif shape == "inside":                          # c(v + @) ≡ c·v + c·k
        c = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if c is None else c)
        k = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 11, 12]) if k is None else k)
        lhs = f"{mono(c, [])}({var} + {letter})"
        rhs = f"{mono(c, [(var, 1)])} + {mono(c * k, [])}"
        key = k
        pool = {
            "constant": Mis(f"reported the constant term {mono(c * k, [])} instead "
                            f"of dividing it by {mono(c, [])}", E(c * k)),
            "subtract": Mis(f"subtracted {mono(c, [])} from the constant term "
                            f"instead of dividing by it", E(c * k - c)),
            "outside": Mis("reported the number outside the parentheses", E(c)),
            "add": Mis(f"added {mono(c, [])} to the constant term instead of "
                       f"dividing by it", E(c * k + c)),
        }
        why = (f"{lhs} distributes to {mono(c, [(var, 1)])} + {mono(c, [])}"
               f"{letter}, so {mono(c, [])}{letter} = {mono(c * k, [])} and "
               f"{letter} = {mono(k, [])}.")
    else:                                            # @(v + k) ≡ c·v + c·k
        c = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if c is None else c)
        k = Q(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 11, 12]) if k is None else k)
        lhs = f"{letter}({var} + {mono(k, [])})"
        rhs = f"{mono(c, [(var, 1)])} + {mono(c * k, [])}"
        key = c
        pool = {
            "inside": Mis("reported the number inside the parentheses", E(k)),
            "constant": Mis(f"reported the constant term {mono(c * k, [])} instead "
                            f"of the coefficient of {var}", E(c * k)),
            "difference": Mis("subtracted the number inside the parentheses from "
                              "the constant term", E(c * k - k)),
            "sum": Mis(f"added the coefficient of {var} and the number inside the "
                       f"parentheses", E(c + k)),
        }
        why = (f"{lhs} distributes to {letter}{var} + {mono(k, [])}{letter}, and "
               f"matching the {var}-terms gives {letter} = {mono(c, [])}.")

    stem = sent(f"The expression {lhs} is equivalent to {rhs} for some constant "
                f"{letter}. What is the value of {letter} ?")
    picked = [pool[w] for w in _order(pool, wrongs, rng)]
    ex = E(key)
    if len({ex, *(m.value for m in picked[:3])}) != 4 or any(
            m.value <= E(0) for m in picked[:3]):
        raise ItemError("the three wrong answers must be distinct positive numbers")
    ch, tex, reasons, ltr = assemble(ex, picked[:3], rng, signed=True,
                                     fillers="shift", named_only=True)
    params = {"kind": "eqx_match_constant_easy", "shape": "affine", "vars": [var],
              "lhs": lhs, "rhs": rhs, "letter": letter}
    return Item("eqx.match_constant_easy1", "equivalent expressions", "easy", seed,
                stem, "mcq", ex, ltr, why, ch, reasons, tex, params=params)


# ------------------------------------------------------ RADICAL_FORM_EASY1

_ORD = {2: "square", 3: "cube", 4: "fourth", 5: "fifth", 6: "sixth",
        7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh",
        12: "twelfth"}


def radical_form_easy(rng: random.Random, seed: int, *, shape=None, var=None,
                      n=None, frame=None, wrongs=None) -> Item:
    """An exponent of 1/n written as a root, or a root written as a power."""
    shape = shape or rng.choice(["to_root", "to_power"])
    var = var or rng.choice(EASY_VARS)
    frame = frame or rng.choice(ROOT_FRAMES)
    n = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) if n is None else n)

    if shape == "to_root":                           # x^(1/n), item 1.23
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
        }
        why = f"The {_ORD[n]} root of {var} is {var} to the power 1/{n}, {key}."

    # the one wrong answer that shares the key's look: a radical beside the
    # radical key, a quotient beside the fractional exponent
    anchor = "inside" if shape == "to_root" else "divide"
    slips = [pool[k] for k in _order(pool, wrongs, rng, first=anchor)]
    stem = frame_stem(frame, f"{expr}, where {var} > 0")
    P = {"kind": "eqx_radical_form_easy", "expr": expr, "vars": [var]}
    return text_item("eqx.radical_form_easy1", "exponent rules", "easy", seed, stem,
                     why, key, (lambda s: s), slips, rng, P)
