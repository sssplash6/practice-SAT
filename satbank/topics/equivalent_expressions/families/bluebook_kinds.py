"""New kinds of question found in the Bluebook practice tests 4 to 11.

Each template here exists because a printed Bluebook item could not be rebuilt
by an older template. Every one keeps its wrong answers as a named pool
({key: wrong route}) so `bluebook.py` can name the three an item printed with
`wrongs=[...]`, while a free draw takes three in a shuffled order.

  GCF_COMMON         a common monomial factor taken out of two or three terms
  GCF_CONSTANT       the number in front of a printed factored form (grid-in)
  COMBINE_LIKE_EASY  ax + bx + cy, the unlike term that stays put
  MONOMIAL_EXPONENTS exponents added across a product, subtracted across a quotient
  FACTOR_UNKNOWN     what a factorisation with letters forces to be true
  RATIONAL_REWRITE   two fractions over one denominator, a shared bracket cancelled
  SQUARE_PLUS        (x² + a)² plus or minus (x − b)(x + b)
  EXPONENT_SOLVE     an exponent found by matching powers of one base (grid-in)
  GROWTH_ROOT        (B)^(x/n) rewritten as (1 + p/100)^x, p to the nearest whole
  RADICAL_RESCALE    a^(m/n) as a root whose index and power are both scaled

Nothing here is shared with an older template: the variable lists, the pools
and the frames drawn from are this file's own.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..render import MINUS, Q, join, mono, num, pc, poly, power, root, sent, \
    show_terms, sup, terms
from .kit import Slip, frame_stem, text_item

__all__ = ["gcf_common", "gcf_constant", "combine_like_easy", "monomial_exponents",
           "factor_unknown", "rational_rewrite", "square_plus", "exponent_solve",
           "growth_root", "radical_rescale"]

# no m (read as metres by the structure check) and no e (read as an exponent)
BB_VARS = ["x", "n", "p", "t", "w", "y", "z", "a"]
BB_PAIRS = [("x", "y"), ("a", "b"), ("p", "q"), ("s", "t"), ("u", "v"), ("c", "d"),
            ("j", "k")]
BB_TRIPLES = [("x", "y", "z"), ("a", "b", "c"), ("p", "q", "r"), ("u", "v", "w"),
              ("j", "k", "n")]
BB_FRAMES = ["which", "which_sp", "which_of_short", "which_expressions", "given"]


def _order(pool: dict, wrongs, rng: random.Random, first=None) -> list:
    """Pool keys in the order they are tried: the caller's, or shuffled."""
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return list(wrongs) + [k for k in pool if k not in wrongs]
    keys = [k for k in pool if k != first]
    rng.shuffle(keys)
    return ([first] if first else []) + keys


def _out(coef, powers, inner: str) -> str:
    """A factored form: '2xy(8x²y + 7)', 'x³(5x² − 6x + 8)'."""
    head = mono(coef, powers)
    if head == "1":
        return f"({inner})"
    if head == MINUS + "1":
        return f"{MINUS}({inner})"
    return f"{head}({inner})"


def _fits_grid(v: Q) -> bool:
    """A positive value a student can type: at most five characters."""
    if v <= 0:
        return False
    return len(E(v).gridin()) <= 5


# --------------------------------------------------------------- GCF_COMMON

def gcf_common(rng: random.Random, seed: int, *, shape=None, var=None, var2=None,
               frame=None, A=None, B=None, C=None, a=None, b=None, c=None, d=None,
               g=None, neg=None, wrongs=None) -> Item:
    """A common monomial factor taken out of two terms in two variables, or out of
    three terms in one variable."""
    shape = shape or rng.choice(["two_var", "trinomial"])
    frame = frame or rng.choice(BB_FRAMES)

    if shape == "two_var":                           # A·XᵃYᵇ ± B·XᶜYᵈ
        X, Y = (var, var2) if var2 else rng.choice(BB_PAIRS)
        free = A is None
        g = int(rng.choice([2, 3, 4, 5, 6, 7]) if g is None else g)
        A = int(g * rng.choice([2, 3, 4, 5, 7, 8, 9, 11]) if A is None else A)
        B = int(g * rng.choice([2, 3, 5, 7, 9, 11, 13]) if B is None else B)
        a = int(rng.choice([1, 2, 3, 4]) if a is None else a)
        b = int(rng.choice([1, 2, 3]) if b is None else b)
        c = int(rng.choice([1, 2, 3]) if c is None else c)
        d = int(rng.choice([1, 2, 3, 4]) if d is None else d)
        neg = rng.random() < 0.5 if neg is None else neg
        if A % g or B % g or A == B or (a, b) == (c, d):
            raise ItemError("the outside number must divide both coefficients")
        if free and math.gcd(A // g, B // g) != 1:
            raise ItemError("a free draw takes out the greatest common factor")
        mx, my = min(a, c), min(b, d)
        s = -1 if neg else 1
        al, be = A // g, B // g
        base = [(X, mx), (Y, my)]
        inner = join([mono(al, [(X, a - mx), (Y, b - my)]),
                      mono(s * be, [(X, c - mx), (Y, d - my)])])
        expr = join([mono(A, [(X, a), (Y, b)]), mono(s * B, [(X, c), (Y, d)])])
        key = _out(g, base, inner)
        pool = {
            "second_out": Slip(
                "took the whole second term out as the common factor and divided "
                "the first term only by the common number",
                _out(B, [(X, c), (Y, d)],
                     join([mono(al, [(X, a - mx), (Y, b - my)]), mono(s, [])]))),
            "no_reduce": Slip(
                "divided the coefficients but did not reduce the exponents",
                _out(g, base, join([mono(al, [(X, a), (Y, b)]),
                                    mono(s * be, [(X, c), (Y, d)])]))),
            "no_number": Slip(
                f"took the variables out but left the factor {g} behind",
                _out(1, base, inner)),
            "undivided": Slip(
                f"took {g} out but did not divide the coefficients by it",
                _out(g, base, join([mono(A, [(X, a - mx), (Y, b - my)]),
                                    mono(s * B, [(X, c - mx), (Y, d - my)])]))),
            "drop_y": Slip(
                f"divided {power(Y, my)} out of both terms but left it out of the "
                f"common factor", _out(g, [(X, mx)], inner)),
        }
        why = (f"{mono(g, base)} divides both terms; dividing each term by it "
               f"leaves {inner}.")
        names = sorted([X, Y])
    else:                                            # A·Xᵃ + B·Xᵇ + C·Xᶜ
        X = var or rng.choice(BB_VARS)
        a = int(rng.choice([3, 4, 5, 6]) if a is None else a)
        b = int(a - rng.choice([1, 1, 2]) if b is None else b)
        c = int(b - rng.choice([1, 1, 2]) if c is None else c)
        A = int(rng.choice([2, 3, 4, 5, 7, 9, 11, 13, 17, 23]) if A is None else A)
        B = int(rng.choice([-9, -7, -6, -5, -3, -2, 2, 3, 4, 5, 6, 8])
                if B is None else B)
        C = int(rng.choice([-9, -8, -7, -5, 2, 3, 4, 5, 6, 7, 8, 9, 11])
                if C is None else C)
        if not (a > b > c >= 1) or A < 2 or abs(C) < 2 or abs(B) < 2:
            raise ItemError("three distinct powers and real coefficients are needed")
        if math.gcd(math.gcd(A, abs(B)), abs(C)) != 1 or len({A, abs(B), abs(C)}) < 3:
            raise ItemError("the coefficients must share no factor")
        expr = join([mono(A, [(X, a)]), mono(B, [(X, b)]), mono(C, [(X, c)])])
        inner = join([mono(A, [(X, a - c)]), mono(B, [(X, b - c)]), mono(C, [])])
        key = _out(1, [(X, c)], inner)
        pool = {
            "drop_last": Slip(
                "took out the middle power of the variable and dropped the last term",
                _out(1, [(X, b)], join([mono(A, [(X, a - b)]), mono(B, [])]))),
            "last_out": Slip(
                "took the whole last term out without dividing the other "
                "coefficients by it",
                _out(C, [(X, c)], join([mono(A, [(X, a - c)]), mono(B, [(X, b - c)]),
                                        mono(1, [])]))),
            "last_out_raw": Slip(
                "took the whole last term out and reduced none of the exponents",
                _out(C, [(X, c)], join([mono(A, [(X, a)]), mono(B, [(X, b)]),
                                        mono(1, [])]))),
            "lead_out": Slip(
                "took the leading coefficient out without dividing the other "
                "coefficients by it",
                _out(A, [(X, c)], join([mono(1, [(X, a - c)]), mono(B, [(X, b - c)]),
                                        mono(C, [])]))),
            "sum_out": Slip(
                "added the coefficients and took the sum outside",
                _out(A + B + C, [], join([mono(1, [(X, a)]), mono(1, [(X, b)]),
                                          mono(1, [(X, c)])]))
                if B > 0 and C > 0 else None),
        }
        why = (f"{power(X, c)} is the highest power of {X} in all three terms and "
               f"the coefficients share no factor, so only {power(X, c)} comes out.")
        names = [X]

    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    stem = frame_stem(frame, expr)
    P = {"kind": "eqx_gcf_common", "expr": expr, "vars": names}
    return text_item("eqx.gcf_common", "factoring", "easy", seed, stem, why, key,
                     (lambda t: t), slips, rng, P)


# ------------------------------------------------------------- GCF_CONSTANT

def gcf_constant(rng: random.Random, seed: int, *, var=None, letter=None, r=None,
                 a=None, b=None, m=None, n=None, neg=None) -> Item:
    """A·vᵐ ± B·vⁿ is r·vⁿ(a·vᵐ⁻ⁿ ± b); the grid-in is r."""
    var = var or rng.choice(["x", "y", "t", "w", "z", "n"])
    letter = letter or rng.choice([l for l in ("r", "k", "c", "q") if l != var])
    r = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 11, 12]) if r is None else r)
    a = int(rng.choice([2, 3, 4, 5, 6, 7, 9, 10, 12, 15]) if a is None else a)
    b = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 11]) if b is None else b)
    n = int(rng.choice([1, 2, 3, 4]) if n is None else n)
    m = int(n + rng.choice([1, 1, 2]) if m is None else m)
    neg = rng.random() < 0.6 if neg is None else neg
    if a == b or m <= n:
        raise ItemError("the bracket needs two different terms")
    s = -1 if neg else 1
    A, B = r * a, r * b
    lhs = join([mono(A, [(var, m)]), mono(s * B, [(var, n)])])
    rhs = f"{letter}{power(var, n)}({join([mono(a, [(var, m - n)]), mono(s * b, [])])})"
    stem = sent(f"The expression {lhs} is equivalent to {rhs}, where {letter} is a "
                f"constant. What is the value of {letter} ?")
    key = E(r)
    g = math.gcd(A, B)
    mistakes = [
        Mis(f"used the greatest common factor of {A} and {B} instead of matching "
            f"the given bracket", E(g) if g != r else None),
        Mis(f"subtracted {a} from {A} instead of dividing", E(A - a)),
        Mis(f"divided {a} by {A} instead of {A} by {a}", E(Q(a, A))),
        Mis(f"multiplied {A} by {a} instead of dividing", E(A * a)),
    ]
    why = (f"{letter}{power(var, n)} times {mono(a, [(var, m - n)])} has to be "
           f"{mono(A, [(var, m)])}, so {letter} = {A} ÷ {a} = {r}.")
    params = {"kind": "eqx_gcf_constant", "shape": "affine", "vars": [var],
              "lhs": lhs, "rhs": rhs, "letter": letter}
    return Item("eqx.gcf_constant", "factoring", "easy", seed, stem, "spr", key,
                key.gridin(), why, params=params,
                spr_mistakes=gridin_mistakes(key, mistakes))


# --------------------------------------------------------- COMBINE_LIKE_EASY

def combine_like_easy(rng: random.Random, seed: int, *, shape=None, var=None,
                      var2=None, frame=None, a=None, b=None, c=None,
                      wrongs=None) -> Item:
    """Two like terms and one that is not: ax + bx + cy."""
    shape = shape or rng.choice(["xxy", "xyx"])
    X, Y = (var, var2) if var2 else rng.choice(BB_PAIRS)
    frame = frame or rng.choice(BB_FRAMES)
    a = Q(rng.randint(2, 15) if a is None else a)
    b = Q(rng.randint(2, 15) if b is None else b)
    c = Q(rng.randint(2, 15) if c is None else c)
    if a == b or a + b == c:
        raise ItemError("two of the wrong routes would coincide")
    tx, ty = ((X, 1),), ((Y, 1),)
    if shape == "xxy":
        expr = join([mono(a, [(X, 1)]), mono(b, [(X, 1)]), mono(c, [(Y, 1)])])
    else:
        expr = join([mono(a, [(X, 1)]), mono(c, [(Y, 1)]), mono(b, [(X, 1)])])
    key = terms((tx, a + b), (ty, c))
    pool = {
        "all_first": Slip(f"added every coefficient onto {X}", terms((tx, a + b + c))),
        "all_second": Slip(f"added every coefficient onto {Y}", terms((ty, a + b + c))),
        "multiply": Slip(f"multiplied the two {X}-coefficients instead of adding them",
                         terms((tx, a * b), (ty, c))),
        "subtract": Slip(f"subtracted the two {X}-coefficients instead of adding them",
                         terms((tx, a - b), (ty, c))),
        "both": Slip("added every coefficient and attached both variables",
                     terms((((X, 1), (Y, 1)), a + b + c))),
    }
    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    why = (f"Only the two {X}-terms are alike: {num(a)} + {num(b)} = {num(a + b)}, "
           f"and {mono(c, [(Y, 1)])} stays as it is.")
    stem = frame_stem(frame, expr)
    P = {"kind": "eqx_combine_like_easy", "expr": expr, "vars": sorted([X, Y])}
    return text_item("eqx.combine_like_easy1", "equivalent expressions", "easy", seed,
                     stem, why, key, show_terms, slips, rng, P)


# -------------------------------------------------------- MONOMIAL_EXPONENTS

def monomial_exponents(rng: random.Random, seed: int, *, shape=None, names=None,
                       first=None, second=None, a=None, b=None, c=None, d=None,
                       wrongs=None) -> Item:
    """Exponents across a product of two monomials, or across a quotient."""
    shape = shape or rng.choice(["product", "quotient"])

    if shape == "product":                           # (XᵃYᵇZᶜ)(XᵈYᵉZᶠ)
        X, Y, Z = names or rng.choice(BB_TRIPLES)
        opts = [-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]
        first = tuple(first or [rng.choice(opts) for _ in range(3)])
        second = tuple(second or [rng.choice(opts) for _ in range(3)])
        sums = tuple(p + q for p, q in zip(first, second))
        if 0 in sums or 0 in first or 0 in second:
            raise ItemError("every variable has to survive the product")
        if not any(v < 0 for v in first + second):
            raise ItemError("the product needs a negative exponent")
        vs = (X, Y, Z)
        show = (lambda t: mono(1, list(zip(vs, t))))
        expr = f"({show(first)})({show(second)})"
        key = sums
        pool = {
            "multiply": Slip("multiplied the exponents instead of adding them",
                             tuple(p * q for p, q in zip(first, second))),
            "drop_neg": Slip("treated each negative exponent as positive",
                             tuple(abs(p) + abs(q) for p, q in zip(first, second))),
            "subtract": Slip("subtracted the exponents instead of adding them",
                             tuple(p - q for p, q in zip(first, second))),
            "flip": Slip("added the exponents but changed the sign of each negative "
                         "result", tuple(abs(v) for v in sums)
                         if any(v < 0 for v in sums) else None),
        }
        why = ("Multiplying powers of the same base adds the exponents: "
               + ", ".join(f"{v} gets {num(p)} + {num(q) if q > 0 else f'({num(q)})'}"
                           f" = {num(p + q)}"
                           for v, p, q in zip(vs, first, second)) + ".")
        stem = sent(f"Which expression is equivalent to {expr}, where {X}, {Y}, and "
                    f"{Z} are positive?")
        names_ = sorted(vs)
    else:                                            # (XᵃYᵇ)/(XᶜYᵈ)
        X, Y = (names or rng.choice(BB_PAIRS))[:2]
        c = int(rng.choice([2, 3, 4, 5, 6]) if c is None else c)
        a = int(c * rng.choice([2, 3, 4]) if a is None else a)
        b = int(rng.choice([2, 3, 4, 5, 6, 7]) if b is None else b)
        d = int(b * rng.choice([2, 3, 4]) if d is None else d)
        if names is None and rng.random() < 0.3:
            a += rng.choice([1, 2])                  # not always a multiple of c
        if a <= c or d <= b:
            raise ItemError("one variable must end on top and one underneath")

        def show(t):
            form, p, q = t
            if form == "frac":
                return f"{power(X, p)}/{power(Y, q)}"
            return mono(1, [(X, p), (Y, q)])

        expr = f"({mono(1, [(X, a), (Y, b)])})/({mono(1, [(X, c), (Y, d)])})"
        key = ("frac", a - c, d - b)
        div = a % c == 0 and d % b == 0
        pool = {
            "divide": Slip("divided the exponents instead of subtracting them",
                           ("frac", a // c, d // b) if div else None),
            "numerator": Slip(f"subtracted the exponents but left {Y} in the "
                              f"numerator", ("prod", a - c, d - b)),
            "divide_numerator": Slip(f"divided the exponents and left {Y} in the "
                                     f"numerator", ("prod", a // c, d // b)
                                     if div else None),
            "add": Slip("added the exponents instead of subtracting them",
                        ("frac", a + c, b + d)),
        }
        why = (f"Dividing subtracts the exponents: {X} keeps {a} − {c} = {a - c}, "
               f"and {Y} has {d} − {b} = {d - b} more factors underneath.")
        stem = sent(f"Which expression is equivalent to {expr}, where {X} > 0 and "
                    f"{Y} > 0 ?")
        names_ = sorted([X, Y])

    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    P = {"kind": "eqx_monomial_exponents", "expr": expr, "vars": names_}
    return text_item("eqx.monomial_exponents", "exponent rules", "medium", seed,
                     stem, why, key, show, slips, rng, P)


# ------------------------------------------------------------ FACTOR_UNKNOWN

def factor_unknown(rng: random.Random, seed: int, *, shape=None, L=None, C=None,
                   neg=None, s=None, M=None, b0=None, wrongs=None) -> Item:
    """A factorisation whose numbers are letters: what must be true of them?"""
    shape = shape or rng.choice(["integer", "parameter"])

    if shape == "integer":                           # Lx² + bx ∓ C = (hx + k)(x + j)
        L = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if L is None else L)
        C = int(rng.randint(10, 99) if C is None else C)
        neg = rng.random() < 0.7 if neg is None else neg
        if C % L == 0:
            raise ItemError("then C/h would be an integer too")
        divs = [k for k in range(1, C + 1) if C % k == 0]
        if len(divs) < 4:
            raise ItemError("the constant needs several factor pairs")
        sign = -1 if neg else 1
        ks = [k for k in divs] + [-k for k in divs]
        # some factorisation has to make each wrong option a non-integer
        b_over_h = any(k % L for k in ks)
        b_over_k = any((L * (sign * C // k)) % k for k in ks)
        if not (b_over_h and b_over_k):
            raise ItemError("a wrong option would always be an integer")
        const = f"{MINUS if neg else '+'} {C}"
        stem = sent(f"The expression {L}x² + bx {const}, where b is a constant, can be "
                    f"rewritten as (hx + k)(x + j), where h, k, and j are integer "
                    f"constants. Which of the following must be an integer?")
        key = f"{C}/k"
        pool = {
            "b_h": Slip("assumed b is a multiple of h, but b = hj + k need not be",
                        "b/h"),
            "b_k": Slip("assumed b is a multiple of k, but b = hj + k need not be",
                        "b/k"),
            "c_h": Slip(f"overlooked that h has to be {L}, which does not divide {C}",
                        f"{C}/h"),
        }
        why = (f"Expanding gives hx² + (hj + k)x + kj, so kj = {num(sign * C)} and "
               f"{C}/k = {'j' if sign > 0 else MINUS + 'j'} is an integer; h = {L} does not divide {C}, "
               f"and b = {L}j + k need not be a multiple of h or of k.")
        P = {"kind": "eqx_factor_unknown", "shape": "integer", "lead": L,
             "const": sign * C}
    else:                                            # (x + s·b)(Lx + c)
        L = int(rng.choice([2, 3, 4, 5, 6]) if L is None else L)
        s = int(rng.choice([1, 2, 3]) if s is None else s)
        M = int(s * rng.choice([3, 5, 7, 9, 11, 13]) if M is None else M)
        b0 = int(rng.randint(2, 9) if b0 is None else b0)
        if M % s:
            raise ItemError("the constant coefficient must be a multiple of s")
        cc = M // s
        m0 = cc + L * s * b0

        def valid(mid: int) -> bool:
            q, r_ = divmod(mid - cc, L * s)
            return r_ == 0 and q >= 1

        def show(mid: int) -> str:
            return f"{mono(L, [('x', 2)])} + {mid}x + {M}b"

        fac = f"x + {s}b" if s > 1 else "x + b"
        stem = sent(f"Which of the following expressions has a factor of {fac}, "
                    f"where b is a positive integer constant?")
        cand = {
            "b_zero": ("matched the constant term but the middle coefficient only "
                       "works for b = 0", cc),
            "times_s": (f"multiplied the constant coefficient by {s}", s * M),
            "times_lead": ("multiplied the constant coefficient by the leading "
                           "coefficient", L * M),
            "plus_c": ("added the other factor's constant to the constant "
                       "coefficient", M + cc),
            "no_s": (f"left the {s} in the factor out of the middle term",
                     cc + L * b0),
            "plain": ("used the constant coefficient as the middle coefficient", M),
        }
        pool = {k: Slip(why_, show(v) if v > 0 and not valid(v) and v != m0 else None)
                for k, (why_, v) in cand.items()}
        key = show(m0)
        sb = f"{s}b" if s > 1 else "b"
        why = (f"(x + {sb})({mono(L, [('x', 1)])} + c) = {mono(L, [('x', 2)])} + "
               f"(c + {L * s}b)x + {sb}c, so "
               + (f"{s}c = {M} gives c = {cc}" if s > 1 else f"c = {cc}")
               + ", and the "
               f"middle coefficient {cc} + {L * s}b must come from a positive "
               f"integer b: {m0} = {cc} + {L * s}·{b0}.")
        P = {"kind": "eqx_factor_unknown", "shape": "parameter", "scale": s,
             "lead": L}

    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    return text_item("eqx.factor_unknown", "factoring", "hard", seed, stem, why, key,
                     (lambda t: t), slips, rng, P)


# ---------------------------------------------------------- RATIONAL_REWRITE

def rational_rewrite(rng: random.Random, seed: int, *, shape=None, var=None,
                     var2=None, A=None, B=None, C=None, r=None, a=None, b=None,
                     wrongs=None) -> Item:
    """Two fractions over one denominator, or a shared bracket cancelled."""
    shape = shape or rng.choice(["monomial_sum", "common_bracket", "unsimplified"])

    if shape == "monomial_sum":                      # A·u/w + A·u·w
        U, W = (var, var2) if var2 else rng.choice(
            [("a", "k"), ("b", "n"), ("c", "t"), ("p", "r"), ("x", "y"), ("u", "w")])
        A = int(rng.choice([3, 4, 5, 6, 7, 8, 9, 12, 15, 18, 24, 35, 42, 48])
                if A is None else A)
        expr = f"{A}{U}/{W} + {A}{U}{W}"
        key = f"{A}{U}({W}² + 1)/{W}"
        pool = {
            "add_num": Slip("added the numerators and kept one denominator",
                            f"{2 * A}{U}/{W}"),
            "add_mult": Slip(f"rewrote {A}{U}{W} as {A}{U}{W}²/{W}, then added "
                             f"{A}{U} and {A}{U}{W}² as if they were like terms",
                             f"{2 * A}{U}{W}²/{W}"),
            "no_mult": Slip(f"did not multiply the second term by {W} before "
                            f"adding it over {W}", f"{A}{U}({W} + 1)/{W}"),
            "square_den": Slip(f"multiplied the denominator by {W} as well",
                               f"{A}{U}({W}² + 1)/{W}²"),
        }
        why = (f"{A}{U}{W} is {A}{U}{W}²/{W}, so the two fractions add to "
               f"({A}{U} + {A}{U}{W}²)/{W}, which is {key}.")
        stem = sent(f"Which expression is equivalent to {expr}, where {W} > 0 ?")
        names, diff = sorted([U, W]), "hard"
    elif shape == "common_bracket":                  # (Ax(x − r) − B(x − r))/(Cx − Cr)
        X = var or rng.choice(BB_VARS)
        A = int(rng.choice([4, 5, 6, 7, 8, 9, 10, 11, 12]) if A is None else A)
        B = int(rng.choice([1, 2, 3, 5, 7]) if B is None else B)
        C = int(rng.choice([2, 3, 4, 5]) if C is None else C)
        r = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if r is None else r)
        if A - B < 2 or math.gcd(math.gcd(A, B), C) != 1 or A % C == 0 and B % C == 0:
            raise ItemError("the quotient must not reduce any further")
        br = f"({X} {MINUS} {r})"
        den = f"{C}{X} {MINUS} {C * r}"
        expr = f"({A}{X}{br} {MINUS} {B if B != 1 else ''}{br})/({den})"
        key = f"({A}{X} {MINUS} {B})/{C}"
        pool = {
            "bracket_left": Slip("cancelled the coefficients instead of the shared "
                                 "bracket", f"{br}/{A - B}"),
            "constants_coef": Slip(
                f"multiplied the {r} in each bracket by both coefficients and "
                f"subtracted both products",
                f"({A}{X}² {MINUS} {mono(B, [(X, 1)])} {MINUS} {r * (A + B)})/({den})"),
            "constants_bare": Slip(
                f"multiplied out each bracket but kept only the {r} from each and "
                f"subtracted both",
                f"({A}{X}² {MINUS} {mono(B, [(X, 1)])} {MINUS} {2 * r})/({den})"),
            "no_divide": Slip(f"cancelled the shared bracket but not the factor {C}",
                              f"{A}{X} {MINUS} {B}"),
        }
        why = (f"The numerator is {br}({A}{X} {MINUS} {B}) and the denominator is "
               f"{C}{br}, so the bracket cancels and {key} is left.")
        stem = sent(f"Which expression is equivalent to {expr}, where {X} > {r} ?")
        names, diff = [X], "medium"
    else:                                            # (y + a)/(x − b) + y(x − b)/(x²y − bxy)
        X, Y = (var, var2) if var2 else rng.choice(
            [("x", "y"), ("a", "b"), ("p", "q"), ("s", "t"), ("u", "v")])
        a = int(rng.randint(2, 15) if a is None else a)
        b = int(rng.randint(2, 12) if b is None else b)
        if a == b:
            raise ItemError("the two numbers must differ")
        den = terms((((X, 2), (Y, 1)), 1), (((X, 1), (Y, 1)), -b))
        prod = terms((((X, 3), (Y, 1)), 1), (((X, 2), (Y, 1)), -2 * b),
                     (((X, 1), (Y, 1)), b * b))
        top = terms((((X, 1), (Y, 2)), 1), (((X, 1), (Y, 1)), a + 1), (((Y, 1),), -b))
        expr = (f"({Y} + {a})/({X} {MINUS} {b}) + {Y}({X} {MINUS} {b})/"
                f"({show_terms(den)})")
        frac = (lambda n_, d_: f"({show_terms(n_)})/({show_terms(d_)})")
        key = frac(top, den)
        pool = {
            "add_prod": Slip(
                f"added the numerators without multiplying {b} by {Y}, over the "
                f"product of the denominators",
                frac(terms((((X, 1), (Y, 1)), 1), (((Y, 1),), 1), ((), a - b)), prod)),
            "prod_den": Slip("used the product of the two denominators instead of "
                             "the least common one", frac(top, prod)),
            "add_all": Slip("added the numerators and added the denominators",
                            frac(terms((((X, 1), (Y, 1)), 1), (((Y, 1),), 1 - b),
                                       ((), a)),
                                 terms((((X, 2), (Y, 1)), 1), (((X, 1), (Y, 1)), -b),
                                       (((X, 1),), 1), ((), -b)))),
            "as_one": Slip("treated the second fraction as equal to 1",
                           frac(terms((((X, 1),), 1), (((Y, 1),), 1), ((), a - b)),
                                terms((((X, 1),), 1), ((), -b)))),
        }
        why = (f"{show_terms(den)} is {X}{Y}({X} {MINUS} {b}), so the second fraction "
               f"is 1/{X}; over {show_terms(den)} the first numerator becomes "
               f"{X}{Y}({Y} + {a}) and the second {Y}({X} {MINUS} {b}).")
        stem = sent(f"Which expression is equivalent to {expr} ?")
        names, diff = sorted([X, Y]), "hard"

    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    P = {"kind": "eqx_rational_rewrite", "expr": expr, "vars": names}
    return text_item("eqx.rational_rewrite", "rational expressions", diff, seed,
                     stem, why, key, (lambda t: t), slips, rng, P)


# --------------------------------------------------------------- SQUARE_PLUS

def square_plus(rng: random.Random, seed: int, *, shape=None, var=None, frame=None,
                a=None, b=None, wrongs=None) -> Item:
    """(v² + a)² ± (v − b)(v + b), and the middle term of the square."""
    shape = shape or rng.choice(["plus", "minus"])
    v = var or rng.choice(BB_VARS)
    frame = frame or rng.choice(BB_FRAMES)
    a = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) if a is None else a)
    b = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if b is None else b)
    if a == b:
        raise ItemError("the two numbers must differ")
    sg = 1 if shape == "plus" else -1
    op = "+" if sg > 0 else MINUS
    expr = f"({power(v, 2)} + {a})² {op} ({v} {MINUS} {b})({v} + {b})"
    quart = (lambda mid, const: pc([const, 0, mid, 0, 1]))
    key = quart(2 * a + sg, a * a - sg * b * b)
    if 0 in (2 * a + sg, a * a - sg * b * b):
        raise ItemError("a term would vanish")
    pool = {
        "unsquared_const": Slip(f"did not square the {a} in the first bracket",
                                quart(2 * a + sg, a - sg * b * b)),
        "no_double_no_b": Slip("forgot to double the middle term of the square and "
                               f"dropped the {b * b} from the product",
                               quart(a + sg, a * a)),
        "no_middle_wrong_b": Slip("left out the middle term of the square and gave "
                                  f"{b * b} the wrong sign",
                                  quart(sg, a * a + sg * b * b)),
        "no_middle": Slip("left out the middle term of the square",
                          quart(sg, a * a - sg * b * b)),
        "wrong_b": Slip(f"gave the {b * b} from the product the wrong sign",
                        quart(2 * a + sg, a * a + sg * b * b)),
    }
    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    why = (f"({power(v, 2)} + {a})² is {poly(pc([a * a, 0, 2 * a, 0, 1]), v)} and "
           f"({v} {MINUS} {b})({v} + {b}) is {power(v, 2)} {MINUS} {b * b}; "
           f"collecting gives {poly(key, v)}.")
    stem = frame_stem(frame, expr)
    P = {"kind": "eqx_square_plus", "expr": expr, "vars": [v]}
    return text_item("eqx.square_plus", "equivalent expressions", "medium", seed, stem,
                     why, key, (lambda t: poly(t, v)), slips, rng, P)


# ------------------------------------------------------------ EXPONENT_SOLVE

def exponent_solve(rng: random.Random, seed: int, *, shape=None, base=None, k=None,
                   n=None, m=None, u=None, w=None, a=None, d=None, c=None, q=None,
                   e=None, s=None) -> Item:
    """Powers of one base matched to find an exponent (grid-in)."""
    shape = shape or rng.choice(["root_eq", "chain", "radical_product"])

    if shape == "root_eq":                           # B^(k·c) = ⁿ√(Bᵐ)
        base = int(rng.choice([2, 3, 4, 5, 6, 7, 9, 10]) if base is None else base)
        k = int(rng.choice([2, 3, 4, 5, 6, 8]) if k is None else k)
        n = int(rng.choice([2, 3, 4, 5]) if n is None else n)
        m = int(rng.choice([1, 2, 3, 5, 7, 9, 11]) if m is None else m)
        if math.gcd(m, n) != 1:
            raise ItemError("the root should not simplify")
        rhs = root(n, f"({base}{sup(m)})")
        stem = sent(f"If {base}^({k}c) = {rhs}, what is the value of c ?")
        ans = Q(m, n * k)
        routes = [
            Mis(f"set {k}c equal to {m} without dividing by the index {n}", E(Q(m, k))),
            Mis(f"found {k}c but did not divide by {k}", E(Q(m, n))),
            Mis("inverted the exponent of the root", E(Q(n, m * k))),
            Mis(f"multiplied by {k} instead of dividing", E(Q(m * k, n))),
        ]
        why = (f"{rhs} is {base}^({m}/{n}), so {k}c = {m}/{n} and c = {num(ans)}.")
        P = {"kind": "eqx_exponent_solve", "shape": "root_eq", "base": base, "k": k,
             "n": n, "m": m}
    elif shape == "chain":                           # ⁿ√(pᵐ) = t^(u/w), t = p^(a·n − d)
        n = int(rng.choice([2, 3, 4, 5]) if n is None else n)
        m = int(rng.choice([1, 2, 3, 5, 7]) if m is None else m)
        u = int(rng.choice([2, 3, 5, 7, 9]) if u is None else u)
        w = int(rng.choice([2, 3, 4, 5, 7]) if w is None else w)
        a = int(rng.choice([2, 3, 4, 5]) if a is None else a)
        d = int(rng.choice([1, 2, 3]) if d is None else d)
        if math.gcd(m, n) != 1 or math.gcd(u, w) != 1 or u == w:
            raise ItemError("the exponents should be in lowest terms")
        lhs = root(n, f"(p{sup(m)})") if m > 1 else root(n, "p")
        inner = Q(m, n) * Q(w, u)                      # the exponent of p in t
        ans = (inner + d) / a
        stem = sent(f"{lhs} = t^({u}/{w})\nIn the given equation, p > 1 and t > 1. "
                    f"If t = p^({a}n {MINUS} {d}), where n is a constant, what is the "
                    f"value of n?")
        routes = [
            Mis(f"did not add {d} before dividing by {a}", E(inner / a)),
            Mis(f"multiplied by {u}/{w} instead of dividing by it",
                E((Q(m, n) * Q(u, w) + d) / a)),
            Mis(f"stopped at the value of {a}n {MINUS} {d}", E(inner)),
            Mis(f"subtracted {d} instead of adding it", E((inner - d) / a)),
        ]
        why = (f"{lhs} is p^({m}/{n}), and t^({u}/{w}) is p^(({a}n {MINUS} {d})·{u}/{w}), "
               f"so {a}n {MINUS} {d} = {num(inner)} and n = {num(ans)}.")
        P = {"kind": "eqx_exponent_solve", "shape": "chain", "n": n, "m": m, "u": u,
             "w": w, "a": a, "d": d}
    else:                                            # c·ⁿ√(qⁿx^(ne)) · ˢ√(rˢx)
        c = int(rng.choice([2, 3, 4, 5, 6, 7]) if c is None else c)
        n = int(rng.choice([2, 3, 4, 5]) if n is None else n)
        q = int(rng.choice([2, 3, 4, 5]) if q is None else q)
        e = int(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]) if e is None else e)
        s = int(rng.choice([2, 3, 4, 5, 6, 8]) if s is None else s)
        k = int(rng.choice([2, 3, 4, 5]) if k is None else k)   # the second root's base
        if s == n:
            raise ItemError("the two roots must differ")
        first = root(n, f"({q}{sup(n)}x{sup(n * e)})")
        second = root(s, f"({k}{sup(s)}x)")
        # a raised index against the coefficient would read as a power of it
        # (6⁵√ as 6⁵ times a square root), so the two are kept apart, as in
        # powers._rad_pow's x²·³√x
        expr = f"{c}{'·' if n > 2 else ''}{first} · {second}"
        coef, expo = c * q * k, e + Q(1, s)
        ans = coef + expo
        stem = sent(f"The expression {expr} is equivalent to ax^b, where a and b are "
                    f"positive constants and x > 1. What is the value of a + b ?")
        routes = [
            Mis(f"left the {c} in front out of a", E(q * k + expo)),
            Mis("multiplied the exponents of x instead of adding them",
                E(coef + e * Q(1, s))),
            Mis("did not divide the exponent under the first root by its index",
                E(coef + n * e + Q(1, s))),
            Mis("reported a alone", E(coef)),
        ]
        why = (f"The first root is {q}{power('x', e)}, the second is {k}x^(1/{s}), so a = "
               f"{c}·{q}·{k} = {coef} and b = {e} + 1/{s} = {num(expo)}.")
        P = {"kind": "eqx_exponent_solve", "shape": "radical_product", "c": c, "n": n,
             "q": q, "e": e, "s": s, "k": k}

    if not _fits_grid(ans):
        raise ItemError("that value would not go into a grid-in")
    ex = E(ans)
    return Item("eqx.exponent_solve", "exponent rules", "hard", seed, stem, "spr", ex,
                ex.gridin(), why, params=P, spr_mistakes=gridin_mistakes(ex, routes))


# --------------------------------------------------------------- GROWTH_ROOT

_NTH = {2: "square", 3: "cube", 4: "fourth", 5: "fifth", 6: "sixth"}


def _ordinal(n: int) -> str:
    """9 -> '9th', 81 -> '81st', 112 -> '112th', 121 -> '121st'."""
    if n % 100 in (11, 12, 13):
        return f"{n}th"
    return f"{n}" + {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def growth_root(rng: random.Random, seed: int, *, base=None, n=None, fname=None,
                wrongs=None) -> Item:
    """(B)^(x/n) as (1 + p/100)^x: p is the n-th root of B, less one, in percent."""
    base = Q(base) if base is not None else Q(rng.randint(110, 260), 100)
    n = int(rng.choice([2, 3, 4, 5, 6]) if n is None else n)
    fname = fname or rng.choice(["f", "g", "h"])
    true_p = 100 * (float(base) ** (1 / n) - 1)
    key = round(true_p)
    # "closest to": the true value must not sit on a half, and (below) no other
    # option may come within 3 of the key, so only one option can be nearest
    if abs(true_p - key) > 0.49 or key < 1:
        raise ItemError("the true value is too near a half")

    def opt(v: float):
        r = round(v)
        return E(r) if abs(v - r) <= 0.49 else None

    dec_txt = f"{float(base):.2f}".rstrip("0").rstrip(".")
    b_txt = dec_txt
    pool = {
        "per_n": Mis(f"divided the percent increase by {n} instead of taking the "
                     f"{_NTH[n]} root", opt(100 * (float(base) - 1) / n)),
        "base_n": Mis(f"divided {b_txt} by {n}", opt(100 * float(base) / n)),
        "whole": Mis(f"used the growth over {n} units of x as the growth per unit",
                     opt(100 * (float(base) - 1))),
        "sqrt": Mis("took a square root instead of the root the exponent calls for",
                    opt(100 * (float(base) ** 0.5 - 1)) if n != 2 else None),
    }
    picked = [pool[k] for k in _order(pool, wrongs, rng)]
    good = [mm for mm in picked if mm.value is not None]
    vals = [int(float(mm.value)) for mm in good]
    if len(good) < 3 or len(set(vals[:3] + [key])) < 4 or \
            min(abs(x - y) for x in vals[:3] + [key] for y in vals[:3] + [key]
                if x != y) < 3:
        raise ItemError("the four options must be well apart")
    stem = sent(f"{fname}(x) = ({dec_txt})^(x/{n})\nThe function {fname} is defined by "
                f"the given equation. The equation can be rewritten as {fname}(x) = "
                f"(1 + p/100)^x, where p is a constant. Which of the following is "
                f"closest to the value of p ?")
    ex = E(key)
    ch, tex, reasons, ltr = assemble(ex, good[:3], rng, named_only=True)
    why = (f"({dec_txt})^(x/{n}) is (({dec_txt})^(1/{n}))^x, and ({dec_txt})^(1/{n}) is "
           f"about {float(base) ** (1 / n):.4f}, so p is about {true_p:.2f}.")
    P = {"kind": "eqx_growth_root", "base": float(base), "n": n}
    return Item("eqx.growth_root", "exponent rules", "hard", seed, stem, "mcq", ex,
                ltr, why, ch, reasons, tex, params=P)


# ----------------------------------------------------------- RADICAL_RESCALE

def radical_rescale(rng: random.Random, seed: int, *, var=None, m=None, n=None,
                    wrongs=None) -> Item:
    """a^(m/n) as the (n²)th root of a^(mn): index and power both scaled by n."""
    v = var or rng.choice(BB_VARS)
    n = int(rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) if n is None else n)
    m = int(rng.choice([i for i in range(2, 14) if i != n]) if m is None else m)
    if math.gcd(m, n) != 1 or m in (n, n * n):
        raise ItemError("the exponent must be in lowest terms")
    rad = f"({power(v, m * n)})"
    key = root(n * n, rad)
    pool = {
        "kept_index": Slip(f"raised the power to {m * n} but kept the index {n}",
                           root(n, rad)),
        "square_top": Slip(f"squared the numerator {m} for the index instead of the "
                           f"denominator", root(m * m, rad)),
        "top_index": Slip(f"used the numerator {m} as the index", root(m, rad)),
    }
    slips = [pool[k] for k in _order(pool, wrongs, rng)]
    why = (f"{v}^({m}/{n}) is {v}^({m * n}/{n * n}), and an exponent of "
           f"{m * n}/{n * n} is the {_ordinal(n * n)} root of {power(v, m * n)}.")
    stem = sent(f"Which expression is equivalent to {v}^({m}/{n}), where {v} > 0 ?")
    P = {"kind": "eqx_radical_rescale", "expr": f"{v}^({m}/{n})", "vars": [v]}
    return text_item("eqx.radical_rescale", "exponent rules", "hard", seed, stem, why,
                     key, (lambda t: t), slips, rng, P)
