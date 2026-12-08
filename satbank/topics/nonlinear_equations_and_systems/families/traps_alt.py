"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each template here replaces its parent in serving (`satbank.serving.REPLACED`);
the parent keeps generating by (template, seed) for saved questions, notes and
reviews. The mathematics, stems, tiers and formats are the parent's. What
changes is how the three wrong answers are chosen and what they are called.

* Numeric parents whose key sat on one letter (`absolute_offset`,
  `radical_equation_easy1`, `radical_value`, `ratio_substitution`,
  `rational_combine`, `square_equation_easy1`, `square_fraction`) and
  `cancel_squares` (its −x, 0, x, 2x option sets were evenly spaced around the
  key): each sibling has a wider pool of named mistakes that falls on both
  sides of the key, and the draw decides how many of its three wrong answers
  sit below the key before it picks them (`_balanced`). The options still print
  in ascending order. A draw whose key would be the hub of the others (x2, /2,
  sign, reciprocal), the middle of an evenly spaced set, the midpoint of two
  others or an outlier is refused and redrawn. Where some situations cannot
  fill a letter (a positive whole number below the key, say), that letter is
  drawn more often (`weights`) so the letters even out over all draws.
  `square_equation_easy1_alt1` draws its key from A to C only: every mistake
  that lands below a side length or a fall time (half of it, a quarter of it,
  its reciprocal) is a simple multiple of the key, so three of them below it
  would make the key the hub of the other three.
* `isolate_factor_alt1`: the parent's key was the only option without a
  bracket in 40% of draws. The sibling offers the parent's own named
  rearrangements in a shuffled order and refuses an option set in which the key
  is the odd one out on any printed feature.
* `solutions_roman_alt1`: the parent printed the same four combinations every
  time, so its key could never be D and was C in three draws of four. The
  sibling prints three wrong combinations chosen from all seven, each named by
  the slips that give exactly it, and draws the key's place first. It never
  shows two one-numeral options (each holds a true solution, so together they
  would spell the key), and each true pair is the key in a third of draws.

Every wrong answer carries the mistake that gives exactly its value, and no
filler reaches a page (`_named`).
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis
from ..kit import (MINUS, ROOT, displayed, eq, join, mono, num, paren, poly, q,
                   sent, sup, text_choices)
from .bluebook_kinds import (COMBOS, ONE_ASKS, ROMAN, VARS, _candidate, _in_combo,
                             _named, _roman_why)
from .easy import DROP_FRAMES, DROPS, SQUARE_FRAMES, SQUARES
from .literal import _draw_factor, isolate_factor
from .solve import ASKS, _exact_root, _other_root, _p, _roots, _value_item

__all__ = ["cancel_squares_alt1", "rational_combine_alt1",
           "radical_equation_easy1_alt1", "square_equation_easy1_alt1",
           "absolute_offset_alt1", "square_fraction_alt1", "radical_value_alt1",
           "ratio_substitution_alt1", "isolate_factor_alt1",
           "solutions_roman_alt1"]


# ------------------------------------------------------------------ helpers

SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01, -1, -2, -0.5)


def _related(a: float, b: float) -> bool:
    """b is a simple transform of a: x2, /2, sign, reciprocal, square..."""
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, abs(k)) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9 or abs(a * b + 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b))
            or abs(a - b * b) < 1e-9 * max(1, abs(a)))


def _gives_away(key, others) -> bool:
    """Would a student find the key from the shape of the four numbers alone?"""
    vals = [float(key)] + [float(v) for v in others]
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a)
             for a in range(4)]
    if edges[0] >= 2 and edges[0] > max(edges[1:]):
        return True                                   # the hub
    s = sorted(vals)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and all(abs(x - d[0]) <= 1e-9 * max(1, abs(d[0])) for x in d) \
            and vals[0] in (s[1], s[2]):
        return True                                   # the middle of a progression
    for b, c in itertools.combinations(vals[1:], 2):
        if abs(vals[0] - (b + c) / 2) <= 1e-9 * max(1, abs(vals[0])):
            return True                               # the midpoint of two others
    rest = vals[1:]
    spread = max(rest) - min(rest)
    if spread > 0 and min(abs(vals[0] - x) for x in rest) >= 3 * spread:
        return True                                   # the outlier
    return False


def _balanced(rng: random.Random, key, pool: dict, forbid=(),
              weights=(1, 1, 1, 1)) -> dict:
    """Three named wrong answers with the key's place drawn first.

    How many of the three sit below the key is drawn from 0 to 3, evenly
    unless `weights` says otherwise (the options print in ascending order, so
    that count is the key's letter); a draw the pool cannot fill, or whose four
    numbers would give the key away, is refused and the registry redraws.
    `weights` lets a template whose situations differ in how many mistakes can
    land below the key even out the letters over all its draws.
    """
    key = q(key)
    seen = {key} | {q(v) for v in forbid if v is not None}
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
    for lo in itertools.combinations(below, nb):
        for hi in itertools.combinations(above, 3 - nb):
            picked = list(lo) + list(hi)
            if not _gives_away(key, [pool[n].value for n in picked]):
                return {n: pool[n] for n in picked}
    raise ItemError("every choice of options would point at the key")


def _offer(template, skill, difficulty, seed, stem, key, pool, rng, rationale, P,
           fmt, forbid=(), weights=(1, 1, 1, 1)):
    """A grid-in names every mistake in the pool; a multiple-choice draw offers
    three of them, balanced about the key."""
    if fmt == "mcq":
        pool = _balanced(rng, key, pool, forbid, weights)
    return _named(_value_item(template, skill, difficulty, seed, stem, key, pool,
                              None, rng, rationale, P, fmt, forbid=forbid))


def _tidy(v, top: int = 12):
    """A wrong value is offered only when it prints as a small fraction."""
    if v is None:
        return None
    v = q(v)
    return v if v.denominator <= top else None


# ======================================= (x + p)(x + r) = (x − p)(x − r) + k

def cancel_squares_alt1(rng: random.Random, seed: int, *, p=None, r=None, k=None,
                        ask="which", fmt="mcq", difficulty="medium") -> Item:
    """The parent's equation; its 0, −x and 2x options no longer bracket the key."""
    p = Q(rng.randint(1, 9)) if p is None else q(p)
    r = Q(rng.randint(1, 9)) if r is None else q(r)
    k = Q(rng.choice([i for i in range(-40, 41) if i])) if k is None else q(k)
    if p + r == 0:
        raise ItemError("the x terms cancel as well, leaving no equation")
    if p == r:
        raise ItemError("the two brackets would print identically")
    S, pr = p + r, p * r
    key = k / (2 * S)
    if key.denominator > 4:
        raise ItemError("the solution would not print cleanly")

    lhs = paren(join(["x", mono(p, "")])) + paren(join(["x", mono(r, "")]))
    rhs = (paren(join(["x", mono(-p, "")])) + paren(join(["x", mono(-r, "")]))
           + (f" + {num(k)}" if k > 0 else f" {MINUS} {num(-k)}"))
    stem = displayed(eq(lhs, rhs), ASKS[ask])
    pool = {
        "zero": Mis("cancelled both sides entirely and concluded that x is zero",
                    Q(0)),
        "minus_p": Mis(f"set the first bracket, x + {num(p)}, equal to zero", -p),
        "minus_r": Mis(f"set the second bracket, x + {num(r)}, equal to zero", -r),
        "no_double": Mis(f"kept only one of the two x terms, solving {mono(S, 'x')} = "
                         f"{num(k)} instead of {mono(2 * S, 'x')} = {num(k)}", k / S),
        "plus_p": Mis(f"set the bracket x {MINUS} {num(p)} on the right equal to "
                      f"zero", p),
        "plus_r": Mis(f"set the bracket x {MINUS} {num(r)} on the right equal to "
                      f"zero", r),
        "no_divide": Mis(f"never divided {num(k)} by {num(2 * S)}", k),
        "half_k": Mis(f"divided {num(k)} by 2 but not by {num(S)}", k / 2),
        "negate": Mis(f"moved the x terms across with the wrong sign, solving "
                      f"{mono(-2 * S, 'x')} = {num(k)}", -key),
        "const_right": Mis(f"expanded (x {MINUS} {num(p)})(x {MINUS} {num(r)}) with "
                           f"the constant {MINUS}{num(pr)} instead of +{num(pr)}",
                           _tidy((k - 2 * pr) / (2 * S))),
        "const_left": Mis(f"expanded (x + {num(p)})(x + {num(r)}) with the constant "
                          f"{MINUS}{num(pr)} instead of +{num(pr)}",
                          _tidy((k + 2 * pr) / (2 * S))),
    }
    P = {"kind": "nleq_cancel_squares_alt1", "p": _p(p), "r": _p(r), "k": _p(k)}
    rationale = sent(f"Both sides carry x², and what is left is "
                     f"{num(2 * S)}x = {num(k)}, so x = {num(key)}.")
    return _offer("nleq.cancel_squares_alt1", "an equation whose squares cancel",
                  difficulty, seed, stem, key, pool, rng, rationale, P, fmt,
                  forbid=[key])


# ============================ Ax²/(x² − h²) − Bx/(x + h) = C/(x − h)

def rational_combine_alt1(rng: random.Random, seed: int, *, A=None, B=None, C=None,
                          h=None, ask="what_value", fmt="mcq",
                          difficulty="hard") -> Item:
    """The parent's equation, with the roots of the cleared quadratic named."""
    h = Q(rng.randint(2, 14)) if h is None else q(h)
    A = Q(rng.randint(2, 14)) if A is None else q(A)
    B = Q(rng.randint(1, 12)) if B is None else q(B)
    C = Q(rng.randint(1, 14)) if C is None else q(C)
    if h <= 0:
        raise ItemError("the two denominators would coincide")
    a2, a1, a0 = A - B, B * h - C, -C * h
    if a2 == 0:
        raise ItemError("the squares cancel, so this is not the intended item")
    roots = _roots(a2, a1, a0)
    if roots is None or len(roots) != 2:
        raise ItemError("this draw does not clear to two printable roots")
    live = [x for x in roots if x != h and x != -h]
    if len(live) != 1:
        raise ItemError("this draw is not an excluded-value item")
    key = live[0]
    dead = [x for x in roots if x not in live][0]
    equation = (f"{mono(A, 'x', 2)}/{paren(poly((-h * h, 0, 1)))} "
                f"{MINUS} {mono(B, 'x')}/{paren(join(['x', mono(h, '')]))} = "
                f"{num(C)}/{paren(join(['x', mono(-h, '')]))}")
    stem = displayed(equation, ASKS[ask])
    # the cleared quadratic is (x − dead)(a2·x − a2·key)
    factor = join([mono(a2, "x"), mono(-a2 * key, "")])
    pool = {
        "excluded": Mis(f"kept x = {num(dead)}, the root of the cleared quadratic "
                        f"that makes a denominator zero", dead),
        "other_excluded": Mis(f"gave x = {num(-dead)}, the other value the "
                              f"denominators forbid", -dead),
        "sign": Mis("added the second fraction instead of subtracting it",
                    _other_root(A + B, -B * h - C, -C * h, h)),
        "negate": Mis("reversed the signs of both roots of the cleared quadratic, "
                      "then dropped the one the denominators forbid", -key),
        "times_lead": Mis(f"multiplied by {num(a2)} instead of dividing by it when "
                          f"solving {factor} = 0",
                          a2 * a2 * key if abs(a2) != 1 else None),
        "no_lead": Mis(f"never divided by {num(a2)} when solving {factor} = 0",
                       a2 * key if abs(a2) != 1 else None),
        "sum": Mis(f"added the two roots of the cleared quadratic, {num(key)} and "
                   f"{num(dead)}, instead of testing them", key + dead),
        "product": Mis(f"multiplied the two roots of the cleared quadratic, "
                       f"{num(key)} and {num(dead)}, instead of testing them",
                       key * dead),
    }
    P = {"kind": "nleq_rational_combine_alt1", "A": _p(A), "B": _p(B), "C": _p(C),
         "h": _p(h)}
    rationale = sent(f"The first denominator is x² {MINUS} {num(h * h)}, so "
                     f"multiplying through by it leaves a quadratic whose roots are "
                     f"{num(roots[0])} and {num(roots[1])}; x = {num(dead)} makes a "
                     f"denominator zero, so the solution is x = {num(key)}.")
    # the forbidden values sit one on each side of the key, and the key is
    # most often small, so the far letters are drawn more often to even out
    return _offer("nleq.rational_combine_alt1", "a rational equation", difficulty,
                  seed, stem, key, pool, rng, rationale, P, fmt,
                  forbid=[key], weights=(1, 1, 0.5, 3))


# ================================================== √(x + b) = c, easy tier

def radical_equation_easy1_alt1(rng: random.Random, seed: int, *, b=None, c=None,
                                ask=None, fmt=None) -> Item:
    """√(x + b) = c: square both sides, then undo one addition."""
    b = rng.randint(1, 30) if b is None else b
    c = rng.randint(2, 12) if c is None else c
    b, c = Q(b), Q(c)
    if c * c - b <= 0:
        raise ItemError("keep the easy tier's answer a positive whole number")
    ask = ask or rng.choice(["what_value", "what_value", "which"])
    fmt = fmt or ("mcq" if ask == "which" else rng.choice(["spr", "spr", "mcq"]))
    key = c * c - b
    B, Cn = num(b), num(c)
    rc = _exact_root(c)
    pool = {
        "no_square": Mis(f"never squared {Cn}, solving x + {B} = {Cn}", c - b),
        "halved": Mis(f"halved {Cn} instead of squaring it", c / 2 - b),
        "doubled": Mis(f"doubled {Cn} instead of squaring it", 2 * c - b),
        "root_of_c": Mis(f"took the square root of {Cn} instead of squaring it",
                         rc - b if rc else None),
        "square_b": Mis(f"squared {B} as well, solving x + {num(b * b)} = "
                        f"{num(c * c)}", c * c - b * b),
        "radical_value": Mis(f"gave the value of the square root, {Cn}, instead of "
                             f"x", c),
        "sign": Mis(f"added {B} instead of subtracting it", c * c + b),
        "no_subtract": Mis(f"squared {Cn} but never subtracted {B}", c * c),
        "moved_out": Mis(f"took {B} out of the radical before squaring, solving "
                         f"{ROOT}x = {Cn} {MINUS} {B}", (c - b) ** 2 if c > b else None),
        "moved_out_plus": Mis(f"took {B} out of the radical and added it to {Cn} "
                              f"before squaring", (c + b) ** 2),
    }
    equation = eq(f"{ROOT}(x + {B})", Cn)
    stem = displayed(equation, ASKS[ask])
    P = {"kind": "nleq_radical_easy1_alt1", "shape": "simple", "a": _p(1),
         "b": _p(b), "c": _p(c), "d": _p(0), "e": _p(0), "ask": ask}
    rationale = sent(f"Squaring both sides gives x + {B} = {num(c * c)}, so "
                     f"x = {num(key)}.")
    return _offer("nleq.radical_equation_easy1_alt1", "a radical equation", "easy",
                  seed, stem, key, pool, rng, rationale, P, fmt)


# ======================== s² = A for a square, 16t² = d for a fall, easy tier

def square_equation_easy1_alt1(rng: random.Random, seed: int, *, story=None,
                               size=None, obj=None, frame=None,
                               fmt=None) -> Item:
    """The parent's two situations, with mistakes that land below the root too."""
    story = story or rng.choice(["square", "square", "drop"])
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    if story == "square":
        name, unit, sides = SQUARES[rng.randrange(len(SQUARES)) if obj is None
                                    else obj]
        side = Q(rng.choice(list(sides)) if size is None else size)
        area = side * side
        frame = rng.randrange(len(SQUARE_FRAMES)) if frame is None else frame
        stem = SQUARE_FRAMES[frame].format(obj=name, unit=unit, A=num(area))
        a, k, key = Q(1), area, side
        A = num(area)
        pool = {
            "constant": Mis("gave the area instead of the side length", area),
            "half_constant": Mis("halved the area instead of taking its square root",
                                 area / 2),
            "perimeter": Mis("divided the area by 4, as if it were the perimeter",
                             area / 4),
            "four_sides": Mis("gave the perimeter of the square instead of one side",
                              4 * side),
            "quarter_root": Mis(f"divided {A} by 4, as for a perimeter, and then took "
                                f"the square root", side / 2),
            "root_quarter": Mis(f"took the square root of {A} and then divided it by "
                                f"4, as for a perimeter", side / 4),
        }
        rationale = (f"The side length is the positive number whose square is "
                     f"{A}, so s = {num(side)}.")
    elif story == "drop":
        name, place, times = DROPS[rng.randrange(len(DROPS)) if obj is None else obj]
        t = Q(rng.choice(list(times)) if size is None else size)
        d = 16 * t * t
        frame = rng.randrange(len(DROP_FRAMES)) if frame is None else frame
        stem = DROP_FRAMES[frame].format(obj=name, place=place, d=num(d))
        a, k, key = Q(16), d, t
        D = num(d)
        pool = {
            "no_root": Mis("divided by 16 but never took the square root", t * t),
            "root_first": Mis("took the square root of the height without dividing "
                              "by 16", 4 * t),
            "half_constant": Mis("divided by 16 and then halved instead of taking "
                                 "the square root", t * t / 2),
            "constant": Mis("gave the height instead of the time", d),
            "quarter": Mis(f"divided {D} by 4 instead of 16 before taking the square "
                           f"root", 2 * t),
            "root_then_16": Mis(f"took the square root of {D} and then divided by "
                                f"16", t / 4),
            "flipped": Mis(f"divided 16 by {D} instead of {D} by 16, then took the "
                           f"square root", 1 / t),
            "root_halved": Mis("took the square root and then also divided by 2, "
                               "undoing the exponent twice", t / 2),
        }
        # every mistake that lands below a fall time is a simple multiple of
        # it, so a draw with all three below would make the key the hub of
        # the others; the key's letter is drawn from A to C
        rationale = (f"Dividing both sides by 16 gives t² = {num(t * t)}, and a time "
                     f"is positive, so t = {num(t)}.")
    else:
        raise ItemError(f"unknown situation {story!r}")
    P = {"kind": "nleq_square_easy1_alt1", "shape": story, "a": _p(a), "h": _p(0),
         "k": _p(k), "spare": _p(0), "ask": "positive"}
    return _offer("nleq.square_equation_easy1_alt1", "undoing a square", "easy",
                  seed, stem, key, pool, rng, rationale, P, fmt,
                  weights=(1, 1, 1.2, 0))


# =========================================================== |v| + c = k

def absolute_offset_alt1(rng: random.Random, seed: int, *, c=None, k=None, ask=None,
                         fmt=None, var=None, difficulty="easy") -> Item:
    """|v| + c = k: subtract c, then either sign of what is left."""
    c = Q(rng.randint(2, 40)) if c is None else q(c)
    k = (c + rng.randint(2, 40)) if k is None else q(k)
    m = k - c
    if m <= 0 or c <= 0:
        raise ItemError("the absolute value has to come to a positive number")
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["which_value", "which_value", "positive",
                             "one_possible"])
    fmt = fmt or ("spr" if ask == "one_possible" else "mcq")
    stem = displayed(f"|{var}| + {num(c)} = {num(k)}", ONE_ASKS[ask])
    K, Cn = num(k), num(c)
    pool = {
        "quotient": Mis(f"divided {K} by {Cn} instead of subtracting", k / c),
        "sum": Mis(f"added {Cn} instead of subtracting it", k + c),
        "neg_sum": Mis(f"added {Cn} instead of subtracting it, so took |{var}| = "
                       f"{num(k + c)}", -(k + c)),
        "k_itself": Mis(f"ignored the {Cn} and took |{var}| = {K}", k),
        "neg_k": Mis(f"ignored the {Cn} and took |{var}| = {K}", -k),
        "c_itself": Mis("reported the number added to the absolute value", c),
        "double_k": Mis("doubled the number on the right instead of subtracting the "
                        "constant", 2 * k),
        "negative": Mis("gave the negative solution when the question asks for the "
                        "positive one", -m if ask == "positive" else None),
    }
    forbid = [m] if ask == "positive" else [m, -m]
    P = {"kind": "nleq_absolute_offset_alt1", "c": _p(c), "k": _p(k), "ask": ask}
    rationale = (f"Subtracting {Cn} from both sides gives |{var}| = {num(m)}, "
                 f"so {var} = {num(m)} or {var} = {num(-m)}.")
    # D needs a positive whole number below the key to keep it company, which
    # only some draws have, so that letter is drawn more often
    return _offer("nleq.absolute_offset_alt1", "an absolute-value equation",
                  difficulty, seed, stem, m, pool, rng, rationale, P, fmt,
                  forbid=forbid, weights=(1, 1, 1, 3))


# ================================================================ x²/d = k

def square_fraction_alt1(rng: random.Random, seed: int, *, d=None, k=None, ask=None,
                         fmt=None, var=None, difficulty="easy") -> Item:
    """x²/d = k: multiply by d, then take a square root."""
    if d is None:
        if rng.random() < 0.7:
            s, t = rng.randint(2, 10), rng.randint(2, 12)
            d, k = s * s, t * t
        else:
            d = rng.choice([2, 3, 5, 6, 7])
            k = d * rng.randint(2, 9) ** 2
    d, k = q(d), q(k)
    root = _exact_root(d * k)
    if root is None or root == 0 or d == 1:
        raise ItemError("x² would not come to a perfect square")
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["a_solution", "a_solution", "positive"])
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    stem = displayed(f"{var}{sup(2)}/{num(d)} = {num(k)}", ONE_ASKS[ask])
    D, K = num(d), num(k)
    rk = _exact_root(k)
    rq = _exact_root(k / d)
    rs = _exact_root(k + d)
    pool = {
        "root_k": Mis("took the square root of the right-hand side without "
                      "multiplying by the denominator first", rk),
        "half_square": Mis("halved the product instead of taking its square root",
                           d * k / 2),
        "no_root": Mis("multiplied by the denominator but never took the square "
                       "root", d * k),
        "divided": Mis("divided by the denominator instead of multiplying by it, "
                       "and never took the square root", k / d),
        "root_divided": Mis("divided by the denominator instead of multiplying by "
                            "it, then took the square root", _tidy(rq) if rq else None),
        "root_times": Mis("took the square root of the right-hand side and then "
                          "multiplied by the denominator", rk * d if rk else None),
        "root_over": Mis("took the square root of the right-hand side and then "
                         "divided by the denominator", _tidy(rk / d) if rk else None),
        "root_sum": Mis(f"added {D} to {K} instead of multiplying, then took the "
                        f"square root", rs),
        "k_itself": Mis(f"never cleared the denominator or took the square root, "
                        f"and gave {K}", k),
    }
    P = {"kind": "nleq_square_fraction_alt1", "d": _p(d), "k": _p(k), "ask": ask}
    rationale = (f"Multiplying both sides by {D} gives {var}² = "
                 f"{num(d * k)}, so {var} = {num(root)} or {var} = {num(-root)}.")
    return _offer("nleq.square_fraction_alt1", "undoing a square", difficulty, seed,
                  stem, root, pool, rng, rationale, P, fmt, forbid=[root, -root],
                  weights=(1, 1, 1, 2))


# ====================================================== c√(ax) = k, then m·x

def radical_value_alt1(rng: random.Random, seed: int, *, c=None, a=None, k=None,
                       m=None, fmt=None, difficulty="medium") -> Item:
    """If c√(ax) = k, what is m·x? Divide, square, then scale."""
    c = Q(rng.randint(2, 6)) if c is None else q(c)
    a = Q(rng.randint(2, 5)) if a is None else q(a)
    if k is None:
        k = c * rng.randint(2, 9)
    k = q(k)
    if m is None:
        m = a * rng.randint(2, 5)
    m = q(m)
    s = k / c
    if s <= 0 or s.denominator != 1 or m == 1:
        raise ItemError("the radical has to come to a whole number")
    x = s * s / a
    key = m * x
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    C, A, K, M = num(c), num(a), num(k), num(m)
    stem = (f"If {C}{ROOT}{paren(mono(a, 'x'))} = {K}, what is the value "
            f"of {mono(m, 'x')} ?")
    pool = {
        "no_divide": Mis(f"never divided by {A}, the coefficient of x under the "
                         f"radical", m * s * s),
        "double_not_square": Mis("doubled the square root instead of squaring it",
                                 m * 2 * s / a),
        "no_square": Mis("never squared the value of the radical", m * s / a),
        "x_only": Mis("found x and stopped there", x),
        "half": Mis(f"multiplied x by {num(m / 2)}, half of {M}", m * x / 2),
        "times_c": Mis(f"multiplied by {C} instead of dividing by it, and never "
                       f"squared", m * c * k / a),
        "no_c": Mis(f"squared both sides without dividing by {C} first", m * k * k / a),
        "c_unsquared": Mis(f"squared {K} but not the {C} in front of the radical",
                           m * k * k / (c * a)),
        "divide_first": Mis(f"divided {num(s)} by {A} before squaring", m * (s / a) ** 2),
    }
    P = {"kind": "nleq_radical_value_alt1", "c": _p(c), "a": _p(a), "k": _p(k),
         "m": _p(m)}
    rationale = (f"Dividing by {C} gives {ROOT}{paren(mono(a, 'x'))} = {num(s)}; "
                 f"squaring gives {mono(a, 'x')} = {num(s * s)}, so x = {num(x)} and "
                 f"{mono(m, 'x')} = {num(key)}.")
    return _offer("nleq.radical_value_alt1", "a radical equation", difficulty, seed,
                  stem, key, pool, rng, rationale, P, fmt)


# ======================================== u/v = r and ku/(nv) = s; find n

RATIO_LETTERS = [("x", "y"), ("a", "b"), ("p", "q"), ("m", "w"), ("s", "t")]


def ratio_substitution_alt1(rng: random.Random, seed: int, *, r=None, k=None,
                            s=None, letters=None, fmt=None,
                            difficulty="medium") -> Item:
    """If u/v = r and ku/(nv) = s, what is n? The ratio replaces u/v whole."""
    u, v = letters or RATIO_LETTERS[rng.randrange(len(RATIO_LETTERS))]
    r = Q(rng.randint(2, 12)) if r is None else q(r)
    if k is None:
        s = Q(rng.randint(2, 12))
        k = s * rng.randint(2, 15)
    k, s = q(k), q(s)
    n = k * r / s
    if n.denominator != 1 or n == 0 or s == 0 or k == r:
        raise ItemError("n has to come out a whole number")
    fmt = fmt or rng.choice(["spr", "spr", "mcq"])
    R, K, Sn = num(r), num(k), num(s)
    stem = (f"If {u}/{v} = {R} and {mono(k, u)}/(n{v}) = {Sn}, what is the "
            f"value of n ?")
    pool = {
        "no_ratio": Mis(f"divided {K} by {Sn} and left out the value of {u}/{v}",
                        k / s),
        "no_divide": Mis(f"multiplied {K} by {R} but never divided by {Sn}", k * r),
        "upside_down": Mis(f"used {v}/{u} in place of {u}/{v}", k / (r * s)),
        "all_product": Mis(f"multiplied by {Sn} instead of dividing by it", k * r * s),
        "ratio_over": Mis(f"divided {R} by {Sn} and left out the {K}",
                          r / s if r != s else None),
        "swapped": Mis(f"divided by {R} and multiplied by {Sn}, the wrong way round",
                       k * s / r),
        "reciprocal": Mis("solved for 1/n and stopped there", s / (k * r)),
        "ratio_times": Mis(f"multiplied {R} by {Sn} and left out the {K}", r * s),
    }
    P = {"kind": "nleq_ratio_substitution_alt1", "r": _p(r), "k": _p(k), "s": _p(s)}
    rationale = (f"{mono(k, u)}/(n{v}) is ({K}/n)({u}/{v}) = ({K}/n)({R}), so "
                 f"{num(k * r)}/n = {Sn} and n = {num(n)}.")
    return _offer("nleq.ratio_substitution_alt1", "a rational equation", difficulty,
                  seed, stem, n, pool, rng, rationale, P, fmt)


# =================================================== left = k·(top)/(bottom)

# the parent's own named rearrangements that a free draw can reach
FACTOR_WRONGS = ["invert", "full_invert", "divide_instead", "divide_instead_flip",
                 "denom_swap", "keep_coef", "product_all", "sum_all", "difference"]


def _looks(text: str) -> tuple:
    """What an equation option looks like at a glance."""
    side = text.split(" = ", 1)[-1]
    return ("/" in side, "(" in side, MINUS in side, "+" in side, side[:1].isdigit())


def _odd_one_out(texts, k: int) -> bool:
    looks = [_looks(t) for t in texts]
    for f in range(len(looks[0])):
        has = [lk[f] for lk in looks]
        if has.count(has[k]) == 1:
            return True
    return False


def isolate_factor_alt1(rng: random.Random, seed: int, *,
                        difficulty="easy") -> Item:
    """The parent's formula and pool; the key never stands out by its look."""
    target, left, k, top, bottom = _draw_factor(rng)
    wrongs = list(FACTOR_WRONGS)
    rng.shuffle(wrongs)
    item = isolate_factor(rng, seed, target=target, left=left, k=k, top=top,
                          bottom=bottom, wrongs=wrongs, difficulty=difficulty)
    if _odd_one_out(item.choices, "ABCD".index(item.answer)):
        raise ItemError("the key would stand out by its look")
    item.template = "nleq.isolate_factor_alt1"
    item.params = dict(item.params, kind="nleq_isolate_factor_alt1")
    return item


# ============================================ which of I, II, III (t8.m1.24)

ALL_COMBOS = ["I only", "II only", "III only"] + COMBOS


def solutions_roman_alt1(rng: random.Random, seed: int, *,
                         difficulty="hard") -> Item:
    """x − r = (x − a)(x − r): the solutions are r and a + 1, never a.

    The key's place among the four printed combinations is drawn first; the
    wrong value goes where that place needs it, and the three wrong
    combinations each keep at least one true solution.
    """
    r = Q(rng.randint(2, 60))
    bad = rng.choice(["a", "a", "a_minus", "r_plus", "neg_r"])
    good = ["a_plus", "r"]
    rng.shuffle(good)
    # where the wrong value stands (`at`) decides which pair is the key, and
    # `before` how many wrong combinations print ahead of it (its letter).
    # The weights give each pair a third of the keys and each letter a
    # quarter, after the refusals below (review, meeting 2026-12-07 task 5)
    at, before = rng.choices([(2, 0), (2, 1), (1, 1), (1, 2), (0, 2), (0, 3)],
                             weights=(15, 5, 10, 15, 6, 30))[0]
    candidates = good[:at] + [bad] + good[at:]
    correct = {i for i, kd in enumerate(candidates) if kd in ("a_plus", "r")}
    key = next(c for c in ALL_COMBOS
               if {i for i in range(3) if _in_combo(ROMAN[i], c)} == correct)
    wrong = []
    for c in ALL_COMBOS:
        chosen = {i for i in range(3) if _in_combo(ROMAN[i], c)}
        if c != key and chosen & correct:
            wrong.append(c)
    ki = ALL_COMBOS.index(key)
    early = [c for c in wrong if ALL_COMBOS.index(c) < ki]
    late = [c for c in wrong if ALL_COMBOS.index(c) > ki]
    if before > len(early) or 3 - before > len(late):
        raise ItemError("this arrangement cannot put the key in the letter it drew")
    shown = rng.sample(early, before) + rng.sample(late, 3 - before)
    # every wrong one-numeral option holds a true solution, so two of them
    # would always join up into the key (review, meeting 2026-12-07 task 5)
    if sum(" and " not in cb and "," not in cb for cb in shown) > 1:
        raise ItemError("two one-numeral options would point at their union")
    reasons = {}
    for c in shown:
        chosen = {i for i in range(3) if _in_combo(ROMAN[i], c)}
        reasons[c] = Mis(_roman_why(candidates, chosen, correct, r), c)
    lines = [f"{ROMAN[i]}. {_candidate(kd, r)}" for i, kd in enumerate(candidates)]
    stem = displayed(eq(join(["x", mono(-r, "")]),
                        paren(join(["x", MINUS + "a"]))
                        + paren(join(["x", mono(-r, "")]))),
                     sent(f"Which of the following are solutions to the given "
                          f"equation, where a is a constant and a > {num(r + 1)} ?"),
                     *lines)
    ch, why_list, _ = text_choices(key, list(reasons.values()), rng, check=False)
    why_map = dict(zip(ch, why_list))
    ch = [c for c in ALL_COMBOS if c in ch]
    why_list = [why_map[c] for c in ch]
    letter = "ABCD"[ch.index(key)]
    P = {"kind": "nleq_solutions_roman_alt1", "r": _p(r),
         "candidates": list(candidates)}
    rationale = (f"Moving x {MINUS} {num(r)} across and factoring gives "
                 f"(x {MINUS} {num(r)})(x {MINUS} (a + 1)) = 0, so the solutions are "
                 f"{num(r)} and a + 1.")
    return Item("nleq.solutions_roman_alt1", "solutions of a factored equation",
                difficulty, seed, sent(stem), "mcq", E(1), letter, sent(rationale),
                ch, why_list, list(ch), params=dict(P, options=list(ch)))
