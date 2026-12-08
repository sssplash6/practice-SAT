"""Systems printed the way the Bluebook practice tests print them.

The older families print an equation in one of two shapes: standard form, or
one letter on its own on the left. The Bluebook tests also print `6x − 63 = y`,
`3x + 6 = 4y`, `x + y + y = 155`, `s + 7r = 27` with the pair asked as (r, s),
and brackets that are themselves the unknowns, `(x − 2) − 4(y + 7) = 117`. An
equation here is a list of terms on each side, so any of those layouts prints
exactly as written, in any two letters.

Three templates:
  * `solve_arranged` (easy): one equation fixes a letter outright, or the second
    equation repeats the first with one more term; one step to the answer.
  * `solve_eliminate` (medium or hard): the two equations share a term, or carry
    opposite multiples of one letter, so adding or subtracting removes it.
  * `bracket_pair` (hard): the unknowns are two brackets, and the question asks
    for a multiple of one bracket, so solving for x is the long way round.

The generators solve by substitution or by one elimination step; `audit.py`
re-derives every answer by Cramer's rule from the packed terms.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..kit import (MINUS, choices, coef, dec, displayed, griddable, gridin_pool,
                   join, num, pick, q, sent)

__all__ = ["solve_arranged", "solve_eliminate", "bracket_pair"]

LETTERS = [("x", "y"), ("x", "y"), ("x", "y"), ("r", "s"), ("a", "b"), ("s", "t"),
           ("m", "n"), ("p", "q"), ("u", "v"), ("c", "d"), ("j", "k"), ("w", "z")]


# ------------------------------------------------------------ printing terms

def _side(terms) -> str:
    """Terms in the order given: [(6, 'x'), (−63, None)] prints '6x − 63'."""
    parts = [coef(c, v) if v else num(c) for c, v in terms]
    return join(parts)


def _eq(eq) -> str:
    left, right = eq
    return f"{_side(left)} = {_side(right)}"


def _norm(eq) -> tuple:
    left, right = eq
    return ([(q(c), v) for c, v in left], [(q(c), v) for c, v in right])


def _reduce(eq, u: str, v: str) -> tuple:
    """(A, B, C) with A·u + B·v = C: letters gathered left, numbers right."""
    left, right = eq
    A = sum((c for c, w in left if w == u), Q(0)) - sum((c for c, w in right if w == u), Q(0))
    B = sum((c for c, w in left if w == v), Q(0)) - sum((c for c, w in right if w == v), Q(0))
    C = sum((c for c, w in right if w is None), Q(0)) - sum((c for c, w in left if w is None), Q(0))
    return A, B, C


def _solve(e1, e2, u, v) -> tuple:
    """Substitution: isolate whichever letter one equation fixes or nearly fixes."""
    (a1, b1, c1), (a2, b2, c2) = _reduce(e1, u, v), _reduce(e2, u, v)
    if a1 * b2 - a2 * b1 == 0:
        raise ItemError("the two equations do not cross at a single point")
    if b1 == 0:
        x = c1 / a1
        return x, (c2 - a2 * x) / b2
    if b2 == 0:
        x = c2 / a2
        return x, (c1 - a1 * x) / b1
    # v = (c1 − a1·u)/b1 into the second
    x = (c2 - b2 * c1 / b1) / (a2 - b2 * a1 / b1)
    return x, (c1 - a1 * x) / b1


def _pack(eq) -> list:
    left, right = eq
    return [[[q(c).numerator, q(c).denominator], w] for c, w in left], \
           [[[q(c).numerator, q(c).denominator], w] for c, w in right]


def _pt(a, b) -> str:
    return f"({num(a)}, {num(b)})"


def _whole(v):
    return v if v is not None and q(v).denominator == 1 else None


FRAMES = {
    "solution_value": "The solution to the given system of equations is ({u}, {v}). "
                      "What is the value of {ask}?",
    "if_solution": "If ({u}, {v}) is the solution to the given system of equations, "
                   "what is the value of {ask}?",
    "satisfies": "The ordered pair ({u}, {v}) satisfies the given system of "
                 "equations. What is the value of {ask}?",
}
PAIR_FRAMES = {
    "what_solution": "What is the solution ({u}, {v}) to the given system of "
                     "equations?",
    "which_pair": "Which ordered pair ({u}, {v}) is the solution to the given system "
                  "of equations?",
}


def _numeric_item(name, skill, difficulty, seed, stem, key, rationale, pool, P, rng,
                  fmt, wrongs, drop=()):
    keyx = E(key)
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this answer could not be entered in the grid")
        return Item(name, skill, difficulty, seed, stem, "spr", keyx, keyx.gridin(),
                    rationale, params=P, spr_mistakes=gridin_pool(keyx, pool, drop))
    if wrongs is None:
        wrongs = [w for w in pool if w not in drop]
        rng.shuffle(wrongs)
    ch, tex, why, letter = choices(keyx, pick(pool, wrongs), rng)
    return Item(name, skill, difficulty, seed, stem, "mcq", keyx, letter, rationale,
                ch, why, tex, params=P)


# ------------------------------------------- one step: a value, or a repeat

def solve_arranged(rng: random.Random, seed: int, *, shape=None, letters=None,
                   e1=None, e2=None, ask=None, fmt=None, frame=None, wrongs=None,
                   difficulty="easy") -> Item:
    """One equation fixes a letter, or repeats the other with one more term."""
    shape = shape or rng.choice(["value_then", "value_then", "repeat"])
    u, v = letters or LETTERS[rng.randrange(len(LETTERS))]

    if shape == "value_then":
        if e1 is None or e2 is None:
            w, o = (u, v) if rng.random() < 0.5 else (v, u)
            w0 = Q(rng.randint(2, 15))
            a = Q(rng.choice([1, 1, 2, 3, 4, 5, 10]))
            fix = ([(a, w)], [(a * w0, None)])
            o0 = Q(rng.choice([i for i in range(-9, 25) if i]))
            cw = Q(rng.choice([i for i in range(-9, 10) if i not in (0, 1, -1)]))
            co = Q(rng.choice([1, 1, 1, 2, 3, 4]))
            form = rng.choice(["std_other_first", "std_fixed_first", "const_left"])
            if form == "const_left":
                K = co * o0 - cw * w0
                if K == 0:
                    raise ItemError("no constant to move")
                two = ([(cw, w), (K, None)], [(co, o)])
            elif form == "std_other_first":
                two = ([(co, o), (cw, w)], [(co * o0 + cw * w0, None)])
            else:
                two = ([(cw, w), (co, o)], [(cw * w0 + co * o0, None)])
            e1, e2 = (fix, two) if rng.random() < 0.5 else (two, fix)
        e1, e2 = _norm(e1), _norm(e2)
        fixing = [e for e in (e1, e2) if len(e[0]) == 1 and len(e[1]) == 1
                  and e[1][0][1] is None and e[0][0][1] is not None]
        if len(fixing) != 1:
            raise ItemError("exactly one equation should fix a letter outright")
        fix = fixing[0]
        two = e2 if fix is e1 else e1
        a, w = fix[0][0]
        o = v if w == u else u
        w0 = fix[1][0][0] / a
        A_w, A_o, C = _reduce(two, w, o)
        if A_o == 0:
            raise ItemError("the second equation must hold the other letter")
        o0 = (C - A_w * w0) / A_o
        if o0 == 0 or o0 == w0 or o0.denominator != 1 or w0.denominator != 1:
            raise ItemError("the pair should be two different whole numbers")
        ask = ask or (rng.choice(["pair", o, o, o]))
        if ask not in ("pair", o):
            raise ItemError("asking for the letter that is already given says nothing")
        consts = [(c, i) for i, side_ in enumerate(two) for c, t in side_ if t is None]
        K = consts[0][0] if len(consts) == 1 else None
        # the sign of the constant read the wrong way: flipping it where it is
        # printed moves C by twice its size
        const_slip = None
        if K is not None:
            flipped = C + 2 * K if consts[0][1] == 0 else C - 2 * K
            const_slip = (flipped - A_w * w0) / A_o
        # moving the w-term is a step only when it shares a side with the other
        # letter; the slip is to move it without changing its sign
        same_side = any(any(t == w for c, t in side_) and any(t == o for c, t in side_)
                        for side_ in two)
        term_slip = (C + A_w * w0) / A_o if same_side else None
        vals = (lambda oo: (w0, oo) if w == u else (oo, w0))     # noqa: E731
        key_u, key_v = vals(o0)
        stem_eqs = (_eq(e1), _eq(e2))
        P = {"kind": "sys_arranged", "shape": shape, "u": u, "v": v,
             "e1": _pack(e1), "e2": _pack(e2), "ask": ask}
        rationale = sent((f"The equation {_eq(fix)} gives {w} = {num(w0)}. "
                          if a != 1 else "") + f"Putting "
                         f"{num(w0)} in place of {w} in {_eq(two)} leaves "
                         f"{coef(A_o, o)} = {num(C - A_w * w0)}"
                         + (f", so {o} = {num(o0)}" if A_o != 1 else "")
                         + (f", and the solution is {_pt(key_u, key_v)}."
                            if ask == "pair" else "."))
        if ask == "pair":
            frame = frame or rng.choice(list(PAIR_FRAMES))
            stem = displayed(*stem_eqs, sent(PAIR_FRAMES[frame].format(u=u, v=v)))
            key = _pt(key_u, key_v)
            cu, cv = vals(abs(K)) if K is not None else (None, None)
            su, sv = vals(term_slip) if term_slip is not None else (None, None)
            pool = {
                "swap": Mis("wrote the two values in the wrong order",
                            _pt(key_v, key_u)),
                "const_as": Mis(f"took the constant {num(abs(K)) if K else ''} in the "
                                f"other equation as the value of {o}",
                                _pt(cu, cv) if K is not None and abs(K) != o0 else None),
                "const_swap": Mis(f"took the constant in the other equation as the "
                                  f"value of {o} and wrote the pair in the wrong order",
                                  _pt(cv, cu) if K is not None and abs(K) != o0
                                  and cu != cv else None),
                "term_sign": Mis(f"moved the {w}-term across the equals sign without "
                                 "changing its sign",
                                 _pt(su, sv) if term_slip is not None
                                 and term_slip.denominator == 1
                                 and term_slip != o0 else None),
                "flip_sign": Mis(f"lost the sign of {o} when dividing",
                                 _pt(*vals(-o0))),
            }
            if wrongs is None:
                wrongs = list(pool)
                rng.shuffle(wrongs)
            ch, why, letter = assemble_text(key, pick(pool, wrongs), rng)
            return Item("sys.solve_arranged", "a system printed as it comes",
                        difficulty, seed, stem, "mcq", E(1), letter, rationale, ch,
                        why, ch, params=P)
        frame = frame or rng.choice(list(FRAMES))
        stem = displayed(*stem_eqs, sent(FRAMES[frame].format(u=u, v=v, ask=o)))
        key = o0
        pool = {
            "other": Mis(f"found {w} and reported it instead", w0),
            "negate": Mis("lost the sign of the answer when dividing", -o0),
            "fixed_const": Mis(f"took the number in the equation for {w} as the answer",
                               a * w0 if a != 1 else None),
            "fixed_coef": Mis(f"read the coefficient of {w} as the answer",
                              a if a not in (1, -1) else None),
            "printed_const": Mis("read the constant in the other equation as the answer",
                                 abs(K) if K is not None else None),
            "term_sign": Mis(f"moved the {w}-term across the equals sign without "
                             "changing its sign", _whole(term_slip)),
            "const_sign": Mis("used the wrong sign for the constant in the other "
                              "equation", _whole(const_slip)),
            "no_divide": Mis(f"stopped before dividing by the coefficient of {o}",
                             A_o * o0 if A_o not in (1, -1) else None),
        }
        fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
        return _numeric_item("sys.solve_arranged", "a system printed as it comes",
                             difficulty, seed, stem, key, rationale, pool, P, rng, fmt,
                             wrongs)

    if shape != "repeat":
        raise ItemError(f"unknown shape {shape!r}")
    if e1 is None or e2 is None:
        u0 = Q(rng.randint(5, 120))
        v0 = Q(rng.randint(5, 120))
        twice = rng.choice([u, v])
        e1 = ([(1, u), (1, v)], [(u0 + v0, None)])
        if twice == v:
            e2 = ([(1, u), (1, v), (1, v)], [(u0 + 2 * v0, None)])
        else:
            e2 = ([(1, u), (1, u), (1, v)], [(2 * u0 + v0, None)])
    e1, e2 = _norm(e1), _norm(e2)
    x0, y0 = _solve(e1, e2, u, v)
    if x0 <= 0 or y0 <= 0 or x0 == y0 or x0.denominator != 1 or y0.denominator != 1:
        raise ItemError("the pair should be two different positive whole numbers")
    A2, B2, C2 = _reduce(e2, u, v)
    A1, B1, C1 = _reduce(e1, u, v)
    extra = v if B2 - B1 == 1 else u
    if not ((A2 - A1, B2 - B1) in ((0, 1), (1, 0)) and (A1, B1) == (1, 1)):
        raise ItemError("the second equation should repeat the first with one more term")
    ask = ask or rng.choice([u, v, extra])
    if ask not in (u, v):
        raise ItemError(f"unknown ask {ask!r}")
    key = x0 if ask == u else y0
    other_l = v if ask == u else u
    frame = frame or rng.choice(list(FRAMES))
    stem = displayed(_eq(e1), _eq(e2), sent(FRAMES[frame].format(u=u, v=v, ask=ask)))
    gap = C2 - C1
    pool = {
        "other": Mis(f"found {other_l} and reported it instead",
                     y0 if ask == u else x0),
        "half_gap": Mis(f"split the difference between the two totals across both "
                        f"{extra}-terms", _whole(gap / 2) if gap / 2 != key else None),
        "second_total": Mis("read the second total as the answer", C2),
        "first_total": Mis("read the first total as the answer", C1),
        "negate": Mis("subtracted the equations in the wrong order", -key),
    }
    P = {"kind": "sys_arranged", "shape": shape, "u": u, "v": v, "e1": _pack(e1),
         "e2": _pack(e2), "ask": ask}
    rest = u if extra == v else v
    rest_val = x0 if rest == u else y0
    rationale = sent(f"The second equation is the first with one more {extra}, so "
                     f"taking {_eq(e1)} away from it leaves {extra} = {num(gap)}, and "
                     f"then {rest} = {num(rest_val)}.")
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    return _numeric_item("sys.solve_arranged", "a system printed as it comes",
                         difficulty, seed, stem, key, rationale, pool, P, rng, fmt,
                         wrongs)


# ----------------------------------- one addition or subtraction removes a letter

def solve_eliminate(rng: random.Random, seed: int, *, shape=None, letters=None,
                    e1=None, e2=None, ask=None, k=None, fmt=None, frame=None,
                    wrongs=None, difficulty=None) -> Item:
    """A shared term (subtract) or opposite multiples of one letter (add)."""
    shape = shape or rng.choice(["match", "match", "opposite"])
    if shape == "match":
        u, v = letters or LETTERS[rng.randrange(len(LETTERS))]
        if e1 is None or e2 is None:
            x0 = Q(rng.choice([i for i in range(-9, 40) if i]))
            y0 = Q(rng.choice([i for i in range(1, 40)]))
            a = Q(rng.randint(2, 9))
            b1 = Q(rng.randint(2, 12))
            b2 = Q(rng.choice([i for i in range(1, 12) if i != int(b1)]))
            form = rng.choice(["std", "const_with_letter"])
            if form == "std":
                e1 = ([(a, u), (b1, v)], [(a * x0 + b1 * y0, None)])
                e2 = ([(a, u), (b2, v)], [(a * x0 + b2 * y0, None)])
            else:
                k1, k2 = b1 * y0 - a * x0, b2 * y0 - a * x0
                if k1 == 0 or k2 == 0:
                    raise ItemError("no constant to print beside the letter")
                e1 = ([(a, u), (k1, None)], [(b1, v)])
                e2 = ([(a, u), (k2, None)], [(b2, v)])
        e1, e2 = _norm(e1), _norm(e2)
        (a1, b1, c1), (a2, b2, c2) = _reduce(e1, u, v), _reduce(e2, u, v)
        if a1 != a2 or a1 == 0 or b1 == b2:
            raise ItemError("the two equations should share the same multiple of one letter")
        x0, y0 = _solve(e1, e2, u, v)
        if y0.denominator != 1 or y0 == 0 or x0 == y0:
            raise ItemError("the letter subtraction leaves should come out whole")
        ask = ask or rng.choice([v, v, u])
        key = y0 if ask == v else x0
        if key.denominator > 20:
            raise ItemError("the answer would not print cleanly")
        frame = frame or rng.choice(list(FRAMES))
        stem = displayed(_eq(e1), _eq(e2), sent(FRAMES[frame].format(u=u, v=v,
                                                                     ask=ask)))
        db, dc = b1 - b2, c1 - c2
        pool = {
            "other": Mis(f"found {u if ask == v else v} and reported it instead",
                         x0 if ask == v else y0),
            "no_divide": Mis(f"subtracted the equations and stopped before dividing by "
                             f"the coefficient of {v} that was left",
                             dc if ask == v and db not in (1, -1) else None),
            "add_eqs": Mis("added the equations instead of subtracting them",
                           (c1 + c2) / (b1 + b2) if ask == v and b1 + b2 else None),
            "negate": Mis("subtracted one side in the wrong order", -key),
            "rhs_diff": Mis("subtracted the two constants and reported that",
                            dc if ask != v else None),
            "drop_u": Mis(f"ignored the {u}-term and divided the first constant by "
                          f"the coefficient of {v}",
                          c1 / b1 if ask == v and (c1 / b1).denominator == 1 else None),
        }
        P = {"kind": "sys_eliminate", "shape": shape, "u": u, "v": v,
             "e1": _pack(e1), "e2": _pack(e2), "ask": ask, "k": [1, 1]}
        rationale = sent(f"Both equations contain {coef(a1, u)}, so subtracting the "
                         f"second equation from the first removes {u} and leaves "
                         f"{coef(db, v)} = {num(dc)}; then {v} = {num(y0)} and "
                         f"{u} = {num(x0)}.")
        difficulty = difficulty or "medium"
        fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
        return _numeric_item("sys.solve_eliminate", "one step removes a letter",
                             difficulty, seed, stem, key, rationale, pool, P, rng, fmt,
                             wrongs)

    if shape != "opposite":
        raise ItemError(f"unknown shape {shape!r}")
    # p·y = m1·x + b1 and −p·y = m2·x + b2: adding removes y
    u, v = letters or ("x", "y")
    if e1 is None or e2 is None:
        p = Q(rng.choice([2, 3, 4, 5]))
        m1 = Q(rng.choice([i for i in range(-9, 13) if i]))
        m2 = Q(rng.choice([i for i in range(-9, 13) if i and i != -int(m1)]))
        b1 = Q(rng.choice([i for i in range(-30, 31) if i]))
        b2 = Q(rng.choice([i for i in range(-30, 31) if i]))
        e1 = ([(p, v)], [(m1, u), (b1, None)])
        e2 = ([(-p, v)], [(m2, u), (b2, None)])
    e1, e2 = _norm(e1), _norm(e2)
    (a1, b1_, c1), (a2, b2_, c2) = _reduce(e1, u, v), _reduce(e2, u, v)
    if b1_ + b2_ != 0 or b1_ == 0:
        raise ItemError("the two letter terms should be opposites")
    # adding the printed equations: 0 = msum·x + (c1 + c2), so msum·x = −(c1 + c2)
    msum = -(a1 + a2)
    if msum == 0:
        raise ItemError("adding would remove both letters")
    x0 = (c1 + c2) / (a1 + a2)
    if x0 == 0:
        raise ItemError("a zero value gives the question away")
    if k is None:
        k = Q(x0.denominator * rng.choice([1, 2, 3])) if x0.denominator != 1 \
            else Q(rng.choice([2, 3, 4, 5, 6]))
    k = q(k)
    key = k * x0
    if key.denominator != 1 or k in (0, 1):
        raise ItemError("the multiple asked for should come out whole")
    ask = "kx"
    label = coef(k, u)
    frame = frame or rng.choice(list(FRAMES))
    stem = displayed(_eq(e1), _eq(e2), sent(FRAMES[frame].format(u=u, v=v,
                                                                 ask=label)))
    lone = msum * x0                          # the value adding the equations leaves
    pool = {
        "elim_value": Mis(f"stopped at the value of {coef(msum, u)} that adding the "
                          "equations leaves", lone if lone != key else None),
        "neg_elim": Mis(f"lost a sign moving the constants and stopped at "
                        f"{coef(msum, u)}", -lone if -lone != key else None),
        "negate": Mis("lost the sign when moving the constants across", -key),
        "x_only": Mis(f"found {u} and did not multiply by {num(k)}",
                      x0 if x0 != key else None),
        "k_only": Mis(f"reported the multiplier {num(k)} from the question", k),
    }
    P = {"kind": "sys_eliminate", "shape": shape, "u": u, "v": v, "e1": _pack(e1),
         "e2": _pack(e2), "ask": ask, "k": [k.numerator, k.denominator]}
    rationale = sent(f"Adding the two equations removes {v} and leaves 0 = "
                     f"{_side([(msum, u), (c1 + c2, None)])}, so {coef(msum, u)} = "
                     f"{num(lone)}, {u} = {num(x0)}, and {label} = {num(key)}.")
    difficulty = difficulty or "hard"
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    return _numeric_item("sys.solve_eliminate", "one step removes a letter",
                         difficulty, seed, stem, key, rationale, pool, P, rng, fmt,
                         wrongs)


# ------------------------------------------------ the brackets are the unknowns

def _bracket(var: str, shift) -> str:
    shift = q(shift)
    return f"({var} {MINUS} {num(-shift)})" if shift < 0 else f"({var} + {num(shift)})"


def bracket_pair(rng: random.Random, seed: int, *, h=None, j=None, kk=None, c1=None,
                 c2=None, mult=None, ask=None, fmt=None, wrongs=None) -> Item:
    """(x + h) − kk(y + j) = c1 and (x + h) + kk(y + j) = c2; a multiple of one bracket."""
    h = Q(int(h) if h is not None else rng.choice([i for i in range(-9, 10) if i]))
    j = Q(int(j) if j is not None else rng.choice([i for i in range(-9, 10) if i]))
    kk = Q(int(kk) if kk is not None else rng.choice([2, 3, 4, 5, 6]))
    ask = ask or rng.choice(["x_br", "x_br", "y_br"])
    mult = Q(int(mult) if mult is not None else rng.choice([2, 3, 4, 5, 6]))
    if c1 is None or c2 is None:
        U = Q(rng.randint(10, 400), rng.choice([1, 2]))
        W = Q(rng.randint(5, 120), rng.choice([1, 1, 2]))
        c1, c2 = U - kk * W, U + kk * W
    c1, c2 = q(c1), q(c2)
    if c1.denominator != 1 or c2.denominator != 1:
        raise ItemError("the printed totals should be whole numbers")
    U, W = (c1 + c2) / 2, (c2 - c1) / (2 * kk)
    if U == 0 or W == 0:
        raise ItemError("a bracket worth zero gives the question away")
    xb, yb = _bracket("x", h), _bracket("y", j)
    eq1 = f"{xb} {MINUS} {num(kk)}{yb} = {num(c1)}"
    eq2 = f"{xb} + {num(kk)}{yb} = {num(c2)}"
    target, val, sym = (xb, U, h) if ask == "x_br" else (yb, W, j)
    key = mult * val
    if key.denominator != 1:
        raise ItemError("the multiple asked for should come out whole")
    label = f"{num(mult)}{target}"
    stem = displayed(eq1, eq2,
                     sent(f"The solution to the given system of equations is (x, y). "
                          f"What is the value of {label}?"))
    letter = "x" if ask == "x_br" else "y"
    pool = {
        "bracket_only": Mis(f"found {target} and did not multiply by {num(mult)}", val),
        "letter_value": Mis(f"solved for {letter} and multiplied that by {num(mult)} "
                            "instead of the bracket", mult * (val - sym)),
        "no_halve": Mis("combined the equations and forgot to divide by 2",
                        2 * key),
        "wrong_combine": Mis((f"subtracted the equations instead of adding them, found "
                              f"{num(kk)}{yb} and used it as {xb}") if ask == "x_br"
                             else (f"added the equations instead of subtracting them, "
                                   f"found {xb} and used it as {num(kk)}{yb}"),
                             mult * (W * kk if ask == "x_br" else U / kk)),
        "negate": Mis("lost a sign while combining the equations", -key),
    }
    P = {"kind": "sys_bracket_pair", "h": _p(h), "j": _p(j), "kk": _p(kk),
         "c1": _p(c1), "c2": _p(c2), "mult": _p(mult), "ask": ask}
    if ask == "x_br":
        how = (f"Adding the two equations removes the {yb}-terms and leaves "
               f"2{xb} = {num(c1 + c2)}, so {xb} = {dec(U)}")
    else:
        how = (f"Subtracting the first equation from the second removes {xb} and "
               f"leaves {num(2 * kk)}{yb} = {num(c2 - c1)}, so {yb} = {dec(W)}")
    rationale = sent(f"{how} and {label} = {num(key)}.")
    fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
    return _numeric_item("sys.bracket_pair", "brackets as the unknowns", "hard", seed,
                         stem, key, rationale, pool, P, rng, fmt, wrongs)


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]
