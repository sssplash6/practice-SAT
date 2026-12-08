"""Corrected siblings for the traps review (meeting 2026-12-07, task 5).

Each template here replaces a parent in serving (`satbank/serving.py`, REPLACED)
and keeps the parent's mathematics, stems, tiers and formats. What changes is
which named wrong answers print:

  * a trio that lets the key be found without the mathematics is refused: the
    key as the midpoint of two options, the hub the others are x2, /2, sign or
    reciprocal transforms of, the middle of an evenly spaced set, an outlier,
    the only option that is negative (or a fraction, or a decimal), or an
    option 100 times off the key;
  * the key's letter is spread: options print in ascending order, so the letter
    is the number of printed wrong answers below the key, and each pool names
    misconceptions on both sides of it, so the trio is chosen for a drawn
    place rather than always landing on A.

Every printed option is still a named misconception; nothing here invents a
filler value or shuffles a letter. The parents still generate by template and
seed for saved questions, so none of them is changed.
"""

from __future__ import annotations

import itertools
import random
import re
from fractions import Fraction as Q
from math import gcd

from ....exact import E, Exact
from ....item import Item, ItemError, Mis, hands_the_key_over
from .context import GROUPS, STREETS
from .easy import CONSTS, NAMES, RATE_POOL, RATE_SCENES, THEN_SHAPES, sign_free
from .kit import (VARS, choices, dec, eq_of, griddable, money, num, sent, side, sign_join,
                  spr_mistakes, term)
from .newkinds import MORE_SCENES, PEOPLE, TOTAL_SCENES, TWO_SCENES

MINUS = "\N{MINUS SIGN}"
# a name that says why its option is far from the key (the audit's own rule)
EXPLAINS_SIZE = re.compile(r"unit|convert|percent|%|100|1,?000|squar|cub|power|exponent|minute|"
                           r"hour|second|scale|decimal|place|per |thousand|million|cent|²|³|"
                           r"factor|times|multipl|divid|inver|recipro|upside|root|area|volume|"
                           r"ratio|rate|growth|compound|year", re.I)
SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01, -1, -2, -0.5)


# ------------------------------------------------------- what gives a key away

def _related(a: float, b: float) -> bool:
    """b is a one-step transform of a: x2, /2, x3, x10, sign, reciprocal, square."""
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, abs(k)) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9 or abs(a * b + 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b)) or abs(a - b * b) < 1e-9 * max(1, abs(a)))


def _features(text: str) -> set[str]:
    t = text.strip()
    f = set()
    if t.startswith(("-", MINUS)):
        f.add("negative")
    if "/" in t:
        f.add("fraction")
    if re.search(r"\d\.\d", t):
        f.add("decimal")
    return f


def gives_away(vals: list[float], texts: list[str], ki: int,
               sized: tuple = ()) -> str | None:
    """Why these four options let a student find option `ki` without solving,
    or None. The same signals `tools/trap_audit_math.py` counts, read for the
    key only; `sized` marks the options whose names say why they are far off."""
    key = vals[ki]
    rest = [v for i, v in enumerate(vals) if i != ki]
    if any(key and v and (abs(v / key) >= 100 or abs(v / key) <= 0.01)
           for i, v in enumerate(vals) if i != ki and i not in sized):
        return "an option 100 times off the key"
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a) for a in range(4)]
    top = max(edges)
    if top >= 2 and edges.count(top) == 1 and edges.index(top) == ki:
        return "the key is the hub"
    s = sorted(vals)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and all(abs(x - d[0]) <= 1e-9 * max(1, abs(d[0])) for x in d) \
            and key in (s[1], s[2]):
        return "evenly spaced around the key"
    spread = max(rest) - min(rest)
    if spread > 0 and min(abs(key - x) for x in rest) >= 3 * spread:
        return "the key is an outlier"
    for b, c in itertools.combinations(rest, 2):
        if abs(key - (b + c) / 2) <= 1e-9 * max(1, abs(key)):
            return "the key is a midpoint"
    feats = [_features(t) for t in texts]
    for feat in ("negative", "fraction", "decimal"):
        has = [feat in f for f in feats]
        if (has[ki] and sum(has) == 1) or (not has[ki] and sum(has) == 3):
            return f"the key is the odd one out ({feat})"
    if hands_the_key_over(texts, "ABCD"[ki]):
        return "the key is alone in its printed shape"
    return None


# ------------------------------------------------------------- the picking

def finish(name: str, skill: str, difficulty: str, seed: int, stem: str, fmt: str, key,
           mistakes: list[Mis], rationale: str, P: dict, rng: random.Random,
           weights: tuple = (1, 1, 1, 1), fmt_value=None, loose: bool = False,
           given=(), max_frac: int = 3) -> Item:
    """A grid-in names every distinct slip; a multiple-choice item prints the
    trio `spread` chooses."""
    key = Q(key)
    ex = E(key)
    named, seen = [], {key}
    for m in mistakes:
        if m.value is None:
            continue
        v = Q(m.value.coef) if isinstance(m.value, Exact) else Q(m.value)
        if v not in seen:
            seen.add(v)
            named.append(Mis(m.reason, E(v)))
    if fmt == "spr":
        if not griddable(key, loose=loose):
            raise ItemError("this grid-in answer would not be enterable")
        return Item(name, skill, difficulty, seed, stem, "spr", ex, ex.gridin(), rationale,
                    params=P, spr_mistakes=spr_mistakes(ex, named))
    trio = spread(key, named, rng, fmt_value=fmt_value, weights=weights, given=given,
                  max_frac=max_frac)
    ch, tex, why, letter = choices(ex, trio, rng, fmt_value=fmt_value)
    return Item(name, skill, difficulty, seed, stem, "mcq", ex, letter, rationale, ch, why,
                tex, params=P)



def spread(key, pool: list[Mis], rng: random.Random, fmt_value=None,
           weights: tuple = (1, 1, 1, 1), given=(), max_frac: int = 3,
           max_given: int = 1) -> list[Mis]:
    """Three named wrong answers that give nothing away, with the key at a
    drawn place among the four ascending options.

    The place is drawn from the ones this pool can make, in proportion to
    `weights`, so a template whose pool reaches an end only now and then can
    weight that end up. `given` holds the numbers the stem prints: a trio may
    repeat at most one of them, since three options read straight off the page
    leave the one computed value standing out. Raises ItemError when no trio
    is clean.
    """
    given = {Q(g) for g in given}
    k = Q(key)
    show = (lambda v: fmt_value(E(v))) if fmt_value else (lambda v: E(v).plain())
    usable, seen = [], {k}
    for m in pool:
        if m.value is None:
            continue
        v = Q(m.value.coef) if isinstance(m.value, Exact) else Q(m.value)
        if v in seen:
            continue
        seen.add(v)
        usable.append((m.reason, v))
    key_text = show(k)
    by_place: dict[int, list] = {}
    for trio in itertools.combinations(usable, 3):
        opts = sorted([(k, key_text)] + [(v, show(v)) for _, v in trio])
        texts = [t for _, t in opts]
        if len(set(texts)) != 4:
            continue
        if not any((v < 0) == (k < 0) for _, v in trio):
            continue
        if sum(1 for _, v in trio if v in given) > max_given:
            continue
        if sum(1 for _, v in trio if v.denominator != 1) > max_frac:
            continue
        ki = [v for v, _ in opts].index(k)
        sized = tuple(i for i, (v, _) in enumerate(opts)
                      if any(v == w and EXPLAINS_SIZE.search(r) for r, w in trio))
        if gives_away([float(v) for v, _ in opts], texts, ki, sized):
            continue
        by_place.setdefault(ki, []).append(trio)
    if not by_place:
        raise ItemError("no trio of named wrong answers leaves the key unfindable")
    places = sorted(by_place)
    place = rng.choices(places, weights=[weights[p] for p in places])[0]
    trios = by_place[place]
    if k.denominator == 1:
        # a whole-number key keeps as few fractions beside it as the place allows:
        # a fraction can be crossed out as a count without any algebra
        least = min(sum(v.denominator != 1 for _, v in t) for t in trios)
        trios = [t for t in trios if sum(v.denominator != 1 for _, v in t) == least]
    trio = rng.choice(trios)
    return [Mis(r, E(v)) for r, v in trio]


# ================================================================ lin1.chunk

def chunk_alt(rng: random.Random, seed: int, *, shape=None, var=None, ask=None,
              fmt=None, frame=None):
    """lin1.chunk, corrected: the solved-for-v answer and the bracket's number
    moved the wrong way sit symmetrically about the key, so the trio that
    printed both made the key their midpoint in half the draws."""
    from ....item import Item
    from .algebra import CHUNK_SHAPES, _chunk_gridin, _chunk_mistakes
    from .kit import VARS, choices, eq_of, griddable, num, paren, sent, side, sign_join, \
        spr_mistakes
    shape = shape or rng.choice(CHUNK_SHAPES)
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["chunk", "chunk", "var", "term"])
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    c = Q(rng.choice([i for i in range(-12, 13) if i]))
    inner = side(1, c, var)
    a = b = d = e = None
    if shape == "two_left":                     # a(v+c) + b(v+c) = d
        a = Q(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        b = Q(rng.choice([-9, -8, -7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7]))
        d = Q(rng.choice([i for i in range(-40, 41) if i]))
        if a + b == 0:
            raise ItemError("the bracket cancels")
        u, coef = d / (a + b), a + b
        eq = eq_of(sign_join([paren(a, inner), paren(b, inner)]), num(d))
        wrong_coef = a - b
    elif shape == "two_sides":                  # a(v+c) = b(v+c) + d
        a = Q(rng.choice([3, 4, 5, 6, 7, 8, 9]))
        b = Q(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        d = Q(rng.choice([i for i in range(-40, 41) if i]))
        if a == b:
            raise ItemError("the bracket cancels")
        u, coef = d / (a - b), a - b
        eq = eq_of(paren(a, inner), sign_join([paren(b, inner), num(d)]))
        wrong_coef = a + b
    else:                                       # e = d + a(v+c)
        a = Q(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        d = Q(rng.randint(-30, 40))
        e = Q(rng.choice([i for i in range(-60, 81) if i]))
        if e == d:
            raise ItemError("the bracket would be zero")
        u, coef = (e - d) / a, a
        eq = eq_of(num(e), sign_join([num(d), paren(a, inner)]))
        wrong_coef = None
    v0 = u - c
    key = {"chunk": u, "var": v0, "term": coef * u}[ask]
    asked = {"chunk": inner, "var": var, "term": paren(coef, inner)}[ask]
    if key == 0 or v0 == 0 or u == 0:
        raise ItemError("a zero here collapses the distractors")
    frame = frame or rng.choice(["if_value", "displayed"])
    if ask == "var" and frame == "displayed":
        stem = sent(f"{eq} What value of {var} is the solution to the given equation?")
    elif frame == "displayed":
        stem = sent(f"{eq} What is the value of {asked}?")
    else:
        stem = sent(f"If {eq}, what is the value of {asked}?")
    if fmt == "spr" and not griddable(key):
        raise ItemError("this grid-in answer would not be enterable")
    P = {"kind": "lin1_chunk_alt1", "shape": shape, "ask": ask, "a": float(a),
         "b": float(b) if b is not None else 0.0, "c": float(c), "d": float(d),
         "e": float(e) if e is not None else 0.0}
    rationale = (f"The unknown appears only inside {inner}, so {eq} gives "
                 f"{inner} = {num(u)}"
                 + ("." if asked == inner else f", and {asked} = {num(key)}."))
    ex = E(key)
    if fmt == "spr":
        named = _chunk_gridin(ask, asked, u, v0, c, coef, d, a, b, wrong_coef, var, inner)
        return Item("lin1.chunk_alt1", "linear equation", "medium", seed, stem, "spr",
                    ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, named))
    pool = _chunk_mistakes(ask, u, v0, c, coef, d, e, shape, wrong_coef, var, inner, a, b)
    ch, tex, why, letter = choices(ex, spread(key, [Mis(m.reason, E(Q(m.value)))
                                                     for m in pool], rng), rng)
    return Item("lin1.chunk_alt1", "linear equation", "medium", seed, stem, "mcq", ex,
                letter, rationale, ch, why, tex, params=P)


# =========================================================== lin1.reciprocal

def reciprocal_alt(rng: random.Random, seed: int, *, var=None, fmt=None):
    """lin1.reciprocal, corrected: x/a = b, asked a/x.

    The parent's key 1/b was the reciprocal of one option and a fraction of
    two more, and every named mistake but one was larger than it, so it was
    the smallest option (A) in 35 draws of 37. Here the pool adds the slips
    that land below the key -- leaving the numerator out (1/x), and solving
    for x by dividing (a^2/b) or by adding (a/(a + b)) -- and the given value
    may be negative, as an SAT equation's may, so the slips spread to both
    sides of the key.
    """
    from ....item import Item
    from .kit import VARS, choices, eq_of, griddable, num, over, sent, spr_mistakes
    var = var or rng.choice(VARS)
    a = Q(rng.randint(2, 20))
    b = Q(rng.randint(2, 40)) * (-1 if rng.random() < 0.4 else 1)
    c = a
    x = a * b
    key = c / x
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    if fmt == "spr" and not griddable(key):
        raise ItemError("this grid-in answer would not be enterable")
    eq = eq_of(over(1, a, var), num(b))
    asked = f"{num(c)}/{var}"
    stem = sent(f"If {eq}, what is the value of {asked}?")
    P = {"kind": "lin1_reciprocal_alt1", "a": float(a), "b": float(b), "c": float(c)}
    rationale = f"{eq} gives {var} = {num(x)}, so {asked} = {num(key)}."
    ex = E(key)
    named = [Mis(f"inverted the quotient and reported {var} over the numerator", x / c),
             Mis(f"used the given value in place of {var}", c / b),
             Mis(f"used the denominator in place of {var}", c / a),
             Mis(f"reported {var} rather than the quotient asked for", x),
             Mis(f"left out the numerator and found 1/{var}", 1 / x),
             Mis(f"solved for {var} by dividing by {num(a)} instead of multiplying",
                 c / (b / a)),
             Mis(f"solved for {var} by adding {num(a)} instead of multiplying",
                 c / (b + a) if b + a else None)]
    if fmt == "spr":
        return Item("lin1.reciprocal_alt1", "linear equation", "medium", seed, stem, "spr",
                    ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, [m for m in named if m.value is not None]))
    pool = named + [Mis(f"solved for {var} by dividing instead of multiplying, and "
                        f"reported {var}", b / a)]
    trio = spread(key, [m for m in pool if m.value is not None], rng,
                  weights=(0.7, 0.7, 2.5, 4))
    ch, tex, why, letter = choices(ex, trio, rng)
    return Item("lin1.reciprocal_alt1", "linear equation", "medium", seed, stem, "mcq", ex,
                letter, rationale, ch, why, tex, params=P)


# ===================================================== lin1.identity_constant

def identity_constant_alt(rng: random.Random, seed: int, *, shape=None, var=None,
                          letter=None, other=None, fmt=None):
    """lin1.identity_constant, corrected: the key was the hub its own sign, its
    double and its multiple by the coefficient are built from, so a student
    could pick the option the others orbit. The trio is now chosen so that no
    option is the centre, with the key on either side of the slips."""
    from ....item import Item
    from .kit import VARS, choices, eq_of, num, sent, side, sign_join, spr_mistakes, term

    shape = shape or rng.choice(["same_coef", "factor", "over_minus"])
    var = var or rng.choice(VARS)
    letter = letter or rng.choice([l for l in CONSTS if l != var])
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    added = None
    if shape == "same_coef":                    # a*v + L = a*v + c
        a = Q(rng.randint(2, 15))
        c = Q(rng.choice([i for i in range(-20, 31) if i]))
        key = c
        eq = eq_of(sign_join([term(a, var), letter]), side(a, c, var))
        detail = f"{letter} is a constant"
        P = {"a": float(a), "b": 0.0, "c": float(c), "d": 1.0, "f": 1.0, "g": 0.0}
        mistakes = [Mis("changed the sign of the constant when matching the two sides", -c),
                    Mis("divided the constant by the coefficient of the unknown", c / a),
                    Mis("multiplied the constant by the coefficient of the unknown", c * a),
                    Mis("added the coefficient to the constant", c + a),
                    Mis("reported the coefficient of the unknown instead", a),
                    Mis("subtracted the coefficient from the constant", c - a)]
    elif shape == "factor":                     # a*v + b = L(v + c)   with b = a*c
        a = Q(rng.randint(2, 12))
        c = Q(rng.choice([i for i in range(-15, 16) if i]))
        b = a * c
        key = a
        eq = eq_of(side(a, b, var), f"{letter}({side(1, c, var)})")
        detail = f"{letter} is a constant"
        P = {"a": float(a), "b": float(b), "c": float(c), "d": 1.0, "f": 1.0, "g": 0.0}
        added = Mis(f"matched the {var}-terms and the constants separately, got {num(a)} "
                    f"from each, and added the two", b / c + a)
        mistakes = [Mis("reported the constant term instead of the coefficient", b),
                    Mis("reported the number inside the parentheses", c),
                    added,
                    Mis("added the two numbers on the left", a + b),
                    Mis("changed the sign of the coefficient", -a),
                    Mis("subtracted the number inside the parentheses from the "
                        "coefficient", a - c)]
    else:                                       # (a*v + b)/d - L/f = g(v - c)
        a = Q(rng.choice([4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 24]))
        d = Q(rng.choice([2, 3, 4, 5, 6]))
        b = Q(rng.choice([i for i in range(-40, 41) if i]))
        f = Q(rng.choice([3, 4, 5, 7, 9, 11, 13]))
        c = Q(rng.choice([i for i in range(-12, 13) if i]))
        gl = other or rng.choice([l for l in CONSTS if l not in (var, letter)])
        if (a % d) != 0 or (b % d) != 0:
            raise ItemError("the quotient must print as whole numbers")
        key = f * (b / d + (a / d) * c)
        if key <= 0 or key.denominator != 1:
            raise ItemError("the stem promises a positive whole constant")
        eq = (f"({side(a, b, var)})/{num(d)} - {letter}/{num(f)} = "
              f"{gl}({side(1, -c, var)})")
        detail = f"{letter} and {gl} are constants, and {letter} > 0"
        P = {"a": float(a), "b": float(b), "c": float(c), "d": float(d),
             "f": float(f), "g": 0.0}
        mistakes = [Mis("matched the constants but left out the term the bracket "
                        "contributes", f * b / d),
                    Mis("used the wrong sign for the number inside the parentheses",
                        f * (b / d - (a / d) * c)),
                    Mis("forgot to multiply by the denominator under the constant",
                        b / d + (a / d) * c),
                    Mis(f"found {gl} = {num(a / d)} by matching the coefficients of {var} "
                        f"and reported it as {letter}", a / d),
                    # a third slip that is always positive, so the shape can still
                    # print three options beside "r > 0" (reviewer, 2026-12-07)
                    Mis(f"undid the division by {num(f)} by adding {num(f)} instead of "
                        f"multiplying by it", key / f + f)]
    stem = sent(f"{eq} In the given equation, {detail}. If the equation has infinitely "
                f"many solutions, what is the value of {letter}?")
    P.update({"kind": "lin1_identity_constant_alt1", "shape": shape})
    rationale = (f"The two sides can only agree for every {var} if {letter} = "
                 f"{num(key)}.")
    ex = E(key)
    if fmt == "spr":
        if ex.coef.denominator > 1000:
            raise ItemError("this grid-in answer would not be enterable")
        return Item("lin1.identity_constant_alt1", "solution set", "medium", seed, stem,
                    "spr", ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, [m for m in mistakes
                                                   if m is not added and m.value is not None]))
    # over_minus says the constant is positive, so a value of 0 or less is crossed
    # out on sight (reviewer fix, 2026-12-07)
    trio = spread(key, [Mis(m.reason, E(Q(m.value))) for m in mistakes
                        if m.value is not None
                        and (shape != "over_minus" or Q(m.value) > 0)],
                  rng, weights=(4, 1, 1, 4))
    ch, tex, why, ltr = choices(ex, trio, rng)
    return Item("lin1.identity_constant_alt1", "solution set", "medium", seed, stem, "mcq",
                ex, ltr, rationale, ch, why, tex, params=P)


# ===================================================== lin1.then_value_easy1

THEN_WEIGHTS = (8, 1, 0.8, 1.6)


def then_value_easy_alt(rng: random.Random, seed: int, *, shape=None, var=None, a=None,
                        b=None, d=None, m=None, k=None, frame=None, fmt=None,
                        wrongs=None) -> Item:
    """lin1.then_value_easy1, corrected: the asked expression is a multiple or a
    shift of the given side. Its pools put the key midway between two named
    slips (the constant added and the constant subtracted) in a quarter of the
    draws; the trio is now chosen so the key is no option's midpoint and its
    place among the four is spread."""
    shape = shape or rng.choice(THEN_SHAPES)
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(["if_value", "if_value", "displayed_then"])
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if shape == "scale":                        # a*v = d, ask (m*a)*v
        a = Q(rng.randint(2, 9) if a is None else a)
        # the given side may be negative, as the SAT's often is; then the asked
        # multiple is the smallest option rather than always the largest
        d = Q(a * rng.randint(2, 12) * rng.choice([1, 1, -1]) if d is None else d)
        m = Q(rng.randint(2, 5) if m is None else m)
        b, k = Q(0), Q(0)
        x0 = d / a
        coef = m * a
        eq = eq_of(term(a, var), num(d))
        expr = term(coef, var)
        key = m * d
        pool = {
            "solved": Mis(f"solved for {var} but the question asked for {expr}", x0),
            "ratio_times_x": Mis(f"multiplied {var} by the ratio of the two coefficients "
                                 f"instead of by {num(coef)}", m * x0),
            "ratio_plus_x": Mis("added the ratio of the coefficients instead of "
                                "multiplying by it", x0 + m),
            "ratio_plus_rhs": Mis("added the ratio of the coefficients to the number on "
                                  "the right instead of multiplying", d + m),
            # slips that land above the key, so it is not always the largest
            "times_new": Mis(f"multiplied the number on the right by {num(coef)}, the new "
                             f"coefficient, instead of by {num(m)}", d * coef),
            "times_old": Mis(f"multiplied the number on the right by {num(a)}, the given "
                             f"coefficient, instead of by {num(m)}",
                             d * a if a != m else None),
        }
        why = (f"{expr} is {num(m)} times {term(a, var)}, so {expr} = {num(m)}({num(d)}) "
               f"= {num(key)}.")
    elif shape == "shift":                      # a*v + b = d, ask a*v + k
        a = Q(rng.randint(2, 9) if a is None else a)
        x0 = Q(rng.randint(2, 12))
        b = Q(rng.choice([i for i in range(-15, 16) if i]) if b is None else b)
        d = Q(a * x0 + b if d is None else d)
        x0 = (d - b) / a
        k = Q(rng.choice([i for i in range(-20, 21) if i and i != b]) if k is None else k)
        if k == b:
            raise ItemError("the asked expression is the given side")
        eq = eq_of(side(a, b, var), num(d))
        expr = side(a, k, var)
        key = d - b + k
        pool = {
            "solved": Mis(f"solved for {var} but the question asked for {expr}", x0),
            "x_plus_k": Mis(f"used {var} in place of {term(a, var)}", x0 + k),
            "rhs_plus_k": Mis("applied the new constant to the number on the right "
                              "without first removing the equation's own constant",
                              d + k),
            "wrong_sign": Mis("subtracted the constant instead of adding it" if k > 0
                              else "added the constant instead of subtracting it",
                              d - b - k),
            "added_b": Mis((f"added {num(b)} to {num(d)} instead of subtracting it" if b > 0
                            else f"subtracted {num(-b)} from {num(d)} instead of adding it")
                           + f" when finding {term(a, var)}", d + b + k),
        }
        why = (f"{eq} gives {term(a, var)} = {num(d - b)}, so {expr} = {num(d - b)}"
               f"{' + ' if k > 0 else ' − '}{num(abs(k))} = {num(key)}.")
    elif shape == "scale_shift":                # a*v + b = d, ask (m*a)*v + m*b
        a = Q(rng.randint(2, 6) if a is None else a)
        b = Q(rng.choice([i for i in range(-9, 13) if i]) if b is None else b)
        d = Q(a * rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) + b
              if d is None else d)
        m = Q(rng.randint(2, 5) if m is None else m)
        k = m * b
        x0 = (d - b) / a
        eq = eq_of(side(a, b, var), num(d))
        expr = side(m * a, k, var)
        key = m * d
        pool = {
            "no_const": Mis(f"left the constant out and found {term(m * a, var)} only",
                            m * (d - b)),
            "added_again": Mis("multiplied the right side and then added the new "
                               "constant on top", m * d + k),
            "solved": Mis(f"solved for {var} but the question asked for {expr}", x0),
            "rhs_plus_k": Mis("added the new constant to the number on the right instead "
                              "of multiplying", d + k),
            "times_new": Mis(f"multiplied the number on the right by {num(m * a)}, the new "
                             f"coefficient, instead of by {num(m)}", m * a * d),
        }
        why = (f"{expr} is {num(m)}({side(a, b, var)}), so it equals {num(m)}({num(d)}) "
               f"= {num(key)}.")
    elif shape == "divide":                     # a*v + a*k = d, ask v + k
        a = Q(rng.randint(2, 9) if a is None else a)
        k = Q(rng.choice([i for i in range(-15, 16) if i]) if k is None else k)
        d = Q(a * rng.choice([i for i in range(-12, 16) if i]) if d is None else d)
        b, m = a * k, Q(1)
        x0 = (d - b) / a
        eq = eq_of(side(a, b, var), num(d))
        expr = side(1, k, var)
        key = d / a
        pool = {
            "rhs": Mis(f"reported the value of {side(a, b, var)}, not {expr}", d),
            "solved": Mis(f"solved for {var} but the question asked for {expr}", x0),
            "neg_solved": Mis(f"solved for {var} and changed its sign", -x0),
            "rhs_plus_k": Mis("divided the right side by the coefficient and then added "
                              "the new constant to it", d / a + k),
        }
        why = (f"Every term of {eq} is a multiple of {num(a)}, so dividing by {num(a)} "
               f"gives {expr} = {num(key)}.")
    else:                                       # v + b = d, ask m*v + m*b
        a = Q(1)
        b = Q(rng.randint(2, 20) if b is None else b)
        d = Q(b + rng.randint(2, 40) * rng.choice([1, 1, -1]) if d is None else d)
        m = Q(rng.randint(2, 8) if m is None else m)
        k = m * b
        x0 = d - b
        eq = eq_of(side(1, b, var, const_first=True), num(d))
        expr = side(m, k, var, const_first=True)
        key = m * d
        pool = {
            "solved": Mis(f"solved for {var} but the question asked for {expr}", x0),
            "no_const": Mis("left the constant term out of the expression", m * x0),
            "no_coef": Mis(f"dropped the coefficient and used {var} in place of "
                           f"{term(m, var)}", x0 + k),
            "rhs_plus_const": Mis("added the constant to the number on the right instead "
                                  "of multiplying", d + k),
            "added_again": Mis(f"multiplied the number on the right by {num(m)} and then "
                               f"added {num(k)} on top", m * d + k),
        }
        why = (f"{expr} is {num(m)}({side(1, b, var, const_first=True)}), so it equals "
               f"{num(m)}({num(d)}) = {num(key)}.")
    if key == x0 or key == 0 or x0 == 0:
        raise ItemError("the asked expression would be the unknown itself")
    if frame == "if_value":
        stem = sent(f"If {eq}, what is the value of {expr}?")
    else:
        stem = sent(f"{eq} If {var} is the solution to the equation above, what is the "
                    f"value of {expr}?")
    P = {"kind": "lin1_then_easy_alt1", "shape": shape, "a": float(a), "b": float(b),
         "d": float(d), "m": float(m or 0), "k": float(k)}
    return finish("lin1.then_value_easy1_alt1", "linear equation", "easy", seed, stem, fmt,
                  key, list(pool.values()), why, P, rng, weights=THEN_WEIGHTS)


# ===================================================== lin1.context_two_items

TWO_WEIGHTS = (0.6, 0.6, 1.6, 6)


def context_two_items_alt(rng: random.Random, seed: int, *, scene=None, p1=None, n1=None,
                          p2=None, total=None, name=None, fmt=None, wrongs=None) -> Item:
    """lin1.context_two_items, corrected: p1*n1 + p2*u = total, the count of the
    second item. Every named slip in the parent lands above the key, so the key
    was always the smallest option (A in 19 draws of 19); the pool now also
    names the slips that land below it."""
    scene = scene or rng.choice(TWO_SCENES)
    who, she = (name, "she") if name else rng.choice(PEOPLE)
    g = lambda v, dflt: Q(v) if v is not None else Q(dflt)              # noqa: E731
    if scene == "party":
        p1, n1, p2 = g(p1, rng.randint(2, 6)), g(n1, rng.randint(3, 12)), g(p2, rng.randint(1, 3))
        u = rng.randint(6, 48)
        T = g(total, p1 * n1 + p2 * u)
        each2 = "each cupcake cost $1" if p2 == 1 else f"each cupcake cost ${num(p2)}"
        stem = (f"{who} bought party hats and cupcakes for ${num(T)}. Each package of "
                f"party hats cost ${num(p1)}, and {each2}. If {who} bought {num(n1)} "
                f"packages of party hats, how many cupcakes did {she} buy?")
    elif scene == "supplies":
        p1, n1, p2 = g(p1, rng.randint(3, 9)), g(n1, rng.randint(2, 8)), g(p2, rng.randint(1, 4))
        u = rng.randint(4, 30)
        T = g(total, p1 * n1 + p2 * u)
        stem = (f"{who} spent ${num(T)} on notebooks and pens for a class. Each notebook "
                f"cost ${num(p1)}, and each pen cost ${num(p2)}. If {who} bought "
                f"{num(n1)} notebooks, how many pens did {she} buy?")
    elif scene == "garden":
        p1, n1, p2 = g(p1, rng.randint(8, 25)), g(n1, rng.randint(2, 6)), g(p2, rng.randint(2, 5))
        u = rng.randint(5, 40)
        T = g(total, p1 * n1 + p2 * u)
        stem = (f"For a garden, {who} bought {num(n1)} bags of soil and some flower "
                f"plants and spent ${num(T)} in all. Each bag of soil cost ${num(p1)}, and "
                f"each flower plant cost ${num(p2)}. How many flower plants did {who} "
                f"buy?")
    else:                                               # snacks
        p1, n1, p2 = g(p1, rng.randint(3, 8)), g(n1, rng.randint(2, 10)), g(p2, rng.randint(1, 3))
        u = rng.randint(5, 40)
        T = g(total, p1 * n1 + p2 * u)
        stem = (f"A coach spent ${num(T)} on snacks for a team. The coach bought "
                f"{num(n1)} boxes of granola bars for ${num(p1)} each and spent the rest on "
                f"bottles of water that cost ${num(p2)} each. How many bottles of water "
                f"did the coach buy?")
    key = (T - p1 * n1) / p2
    if key <= 1 or key.denominator != 1 or p1 == p2 or n1 == p1:
        raise ItemError("the count must be a whole number, and the numbers distinct")
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    pool = {
        "sub_count": Mis("subtracted how many of the first item were bought instead of "
                         "what they cost", (T - n1) / p2),
        "sub_price": Mis("subtracted the price of one of the first items instead of "
                         "the cost of all of them", (T - p1) / p2),
        "no_first": Mis("left the first item out of the total", T / p2),
        "added": Mis("added the cost of the first item instead of subtracting it",
                     (T + p1 * n1) / p2),
        "spent": Mis("found the money spent on the second item and stopped",
                     T - p1 * n1),
        "all_items": Mis("counted the items of both kinds together", key + n1),
        # below the key
        "first_count": Mis("reported the number of the first item bought", n1),
        "divide_first": Mis("divided the total by the second price before taking off "
                            "the cost of the first item", T / p2 - p1 * n1),
        "wrong_price": Mis("divided the money left by the price of the first item "
                           "instead of the second", (T - p1 * n1) / p1),
        "both_prices": Mis("divided the money left by the two prices added together",
                           (T - p1 * n1) / (p1 + p2)),
        "first_cost": Mis("found what the first item cost in all and stopped", p1 * n1),
        "first_price": Mis("reported the price of one of the first items", p1),
        "first_over": Mis("divided what the first item cost by the price of the second "
                          "instead of dividing the money left", p1 * n1 / p2),
    }
    P = {"kind": "lin1_context_two_items_alt1", "scene": scene, "p1": float(p1),
         "n1": float(n1), "p2": float(p2), "total": float(T)}
    rationale = (f"The first item cost {num(n1)} × ${num(p1)} = ${num(p1 * n1)}, which "
                 f"leaves ${num(T - p1 * n1)} for the second, at ${num(p2)} each: "
                 f"{num(key)}.")
    named = [m for m in pool.values() if m.value is not None and Q(m.value) > 0
             and Q(m.value).denominator == 1]
    return finish("lin1.context_two_items_alt1", "linear equation in context", "easy",
                  seed, sent(stem), fmt, key, named, rationale, P, rng,
                  weights=TWO_WEIGHTS, given=(T, p1, n1, p2))


# ======================================================= lin1.combined_total

TOTAL_WEIGHTS = (1, 0.6, 1.3, 1.4)


def combined_total_alt(rng: random.Random, seed: int, *, scene=None, m=None, a=None,
                       x=None, fmt=None, wrongs=None) -> Item:
    """lin1.combined_total, corrected: x + (m*x + a) = total, the smaller amount.
    Every slip the parent names overshoots, so the key was always option A;
    the pool now names the slips that undershoot too."""
    scene = scene or rng.choice(TOTAL_SCENES)
    m = Q(rng.randint(2, 5) if m is None else m)
    # an extra amount that m + 1 divides keeps the undershooting slips whole
    # numbers, so they can print beside a whole-number key
    a = Q((rng.randint(3, 40) if rng.random() < 0.4 else
           int(m + 1) * rng.randint(1, 40 // int(m + 1))) if a is None else a)
    if scene == "cars":
        x = Q(rng.randint(20, 120) if x is None else x)
        T = x + m * x + a
        stem = (f"In August, a car dealer completed {num(a)} more than {num(m)} times the "
                f"number of sales the car dealer completed in September. In August and "
                f"September, the car dealer completed {num(T)} sales. How many sales did "
                f"the car dealer complete in September?")
    elif scene == "library":
        x = Q(rng.randint(40, 300) if x is None else x)
        T = x + m * x + a
        stem = (f"During a summer reading program, the number of books students read in "
                f"July was {num(a)} more than {num(m)} times the number they read in "
                f"June. The students read {num(T)} books in June and July combined. How "
                f"many books did the students read in June?")
    elif scene == "bakery":
        x = Q(rng.randint(30, 150) if x is None else x)
        T = x + m * x + a
        stem = (f"A bakery sold {num(T)} muffins over a weekend. The number of muffins "
                f"sold on Saturday was {num(a)} more than {num(m)} times the number sold "
                f"on Sunday. How many muffins did the bakery sell on Sunday?")
    else:                                               # park
        x = Q(rng.randint(100, 900) if x is None else x)
        T = x + m * x + a
        stem = (f"A state park had {num(T)} visitors on a Saturday and Sunday. The number "
                f"of visitors on Saturday was {num(a)} more than {num(m)} times the "
                f"number of visitors on Sunday. How many visitors did the park have on "
                f"Sunday?")
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    pool = {
        "no_plus_one": Mis("divided by the multiple, leaving the smaller amount itself "
                           "out of the total", (T - a) / m),
        "larger": Mis("found the larger amount instead of the smaller one", m * x + a),
        "added_const": Mis("added the extra amount instead of subtracting it",
                           (T + a) / (m + 1)),
        "no_const": Mis("left the extra amount out", T / (m + 1)),
        "no_divide": Mis("took the extra amount off the total and stopped", T - a),
        # below the key
        "bracket": Mis(f"multiplied the extra {num(a)} by {num(m)} as well, as if the "
                       f"larger amount were {num(m)}(x + {num(a)})", (T - m * a) / (m + 1)),
        "divide_first": Mis(f"divided the total by {num(m + 1)} before taking off the extra "
                            f"amount", T / (m + 1) - a),
        "extra": Mis("reported the extra amount given in the problem", a),
    }
    P = {"kind": "lin1_combined_total_alt1", "scene": scene, "m": float(m), "a": float(a),
         "total": float(T)}
    rationale = (f"If x is the smaller amount, the other is {num(m)}x + {num(a)}, so "
                 f"x + {num(m)}x + {num(a)} = {num(T)}, {num(m + 1)}x = {num(T - a)} and "
                 f"x = {num(x)}.")
    named = [mm for mm in pool.values() if mm.value is not None and Q(mm.value) > 0
             and Q(mm.value).denominator == 1]
    return finish("lin1.combined_total_alt1", "linear equation in context", "medium", seed,
                  sent(stem), fmt, x, named, rationale, P, rng, weights=TOTAL_WEIGHTS,
                  given=(T, a, m))


# =========================================================== lin1.times_more

MORE_WEIGHTS = (0.7, 1, 1, 5)


def times_more_alt(rng: random.Random, seed: int, *, scene=None, m=None, d=None,
                   thing=None, fmt=None, wrongs=None) -> Item:
    """lin1.times_more, corrected: m*x - x = d, the smaller of the two amounts.
    The parent's slips mostly overshoot, so the key was A in 25 draws of 30;
    the pool now names the undershooting ones as well, and the smaller amount
    is often a multiple of m(m + 1) so they come out whole."""
    scene = scene or rng.choice(MORE_SCENES)
    m = Q(rng.randint(2, 6) if m is None else m)
    if m <= 1:
        raise ItemError("the larger amount must be a multiple above 1")
    times = "twice as many" if m == 2 else f"{num(m)} times as many"
    if scene == "vote":
        x = Q(500 * rng.randint(2, 40)) if d is None else Q(d) / (m - 1)
        d = (m - 1) * x
        thing = thing or rng.choice(["library", "park", "community pool",
                                     "recreation center"])
        stem = (f"A proposal for a new {thing} was included on an election ballot. A "
                f"radio show stated that {times} people voted in favor of the proposal "
                f"as people who voted against it. A social media post reported that "
                f"{num(d)} more people voted in favor of the proposal than voted "
                f"against it. Based on these data, how many people voted against the "
                f"proposal?")
    elif scene == "survey":
        x = Q(rng.randint(12, 150)) if d is None else Q(d) / (m - 1)
        d = (m - 1) * x
        stem = (f"Biologists surveying a lake counted {times} bluegill as bass. They "
                f"counted {num(d)} more bluegill than bass. How many bass did the "
                f"biologists count?")
    elif scene == "bookstore":
        x = Q(rng.randint(30, 400)) if d is None else Q(d) / (m - 1)
        d = (m - 1) * x
        stem = (f"Last month a bookstore sold {times} paperback books as hardcover "
                f"books, and it sold {num(d)} more paperback books than hardcover books. "
                f"How many hardcover books did the bookstore sell last month?")
    elif scene == "steps":
        x = Q(100 * rng.randint(15, 60)) if d is None else Q(d) / (m - 1)
        d = (m - 1) * x
        stem = (f"On Saturday, Rosa walked {times} steps as she walked on Friday. She "
                f"walked {num(d)} more steps on Saturday than on Friday. How many steps "
                f"did Rosa walk on Friday?")
    else:                                               # tickets
        x = Q(rng.randint(20, 250)) if d is None else Q(d) / (m - 1)
        d = (m - 1) * x
        stem = (f"For one performance, a theater sold {times} student tickets as adult "
                f"tickets. The theater sold {num(d)} more student tickets than adult "
                f"tickets. How many adult tickets did the theater sell for the "
                f"performance?")
    if x.denominator != 1 or x <= 0:
        raise ItemError("the smaller amount must be a whole count")
    if rng.random() < 0.6:
        step = int(m * (m + 1))
        if scene in ("vote", "steps"):
            step = step * 100 // gcd(step, 100)
        x2 = -(-x // step) * step
        d2 = (m - 1) * x2
        stem = stem.replace(f"{num(d)} more", f"{num(d2)} more")
        x, d = x2, d2
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    pool = {
        "difference": Mis("reported the difference instead of the smaller amount", d),
        "larger": Mis("found the larger amount instead of the smaller one", m * x),
        "times_difference": Mis("multiplied the difference by the multiple", m * d),
        "over_multiple": Mis("divided the difference by the multiple instead of by one "
                             "less than it", d / m),
        "total": Mis("found the two amounts together", (m + 1) * x),
        # below the key
        "as_total": Mis("treated the difference as the total of the two amounts",
                        d / (m + 1)),
        # a multiple of 2 beside 19,200 voters is crossed out on sight (reviewer
        # fix, 2026-12-07: the spread guard let it through because its name says
        # "multiple"), so it prints only within a hundredth of the answer
        "multiple": Mis("reported the multiple given in the problem",
                        m if x < 100 * m else None),
    }
    P = {"kind": "lin1_times_more_alt1", "scene": scene, "m": float(m), "d": float(d)}
    rationale = (f"If x is the smaller amount, the larger is {num(m)}x, and {num(m)}x − x "
                 f"= {num(d)}, so {num(m - 1)}x = {num(d)} and x = {num(x)}." if m > 2 else
                 f"If x is the smaller amount, the larger is 2x, and 2x − x = {num(d)}, "
                 f"so x = {num(x)}.")
    named = [mm for mm in pool.values() if mm.value is not None and Q(mm.value) > 0
             and Q(mm.value).denominator == 1]
    return finish("lin1.times_more_alt1", "linear equation in context", "medium", seed,
                  sent(stem), fmt, x, named, rationale, P, rng, weights=MORE_WEIGHTS,
                  given=(d, m))


# =================================================== lin1.context_solve_easy2

RATE_WEIGHTS = (1, 6, 1, 1)
UNIT_RATE = {"printer": "minutes per page", "tickets": "tickets per dollar",
             "boxes": "boxes per can", "cyclist": "hours per mile",
             "laps": "laps per meter", "bulbs": "rows per bulb"}


def context_rate_alt(rng: random.Random, seed: int, *, scene=None, fmt=None, wrongs=None,
                     **kw) -> Item:
    """lin1.context_solve_easy2, corrected: rate * unknown = total, one division.
    Every slip the parent names (subtract, add or multiply by the rate, report
    the total) is larger than the answer, so the key was A in every draw; the
    pool now names the slips that land below it too: reporting the rate,
    dividing the wrong way round, and stopping at the unit rate.

    The last two are fractions beside a whole-number count, and a fraction in a
    "how many" question is crossed out without any algebra. Reviewer ruling
    (2026-12-07, lead: avoiding a giveaway beats letter balance): they stay in
    the grid-in's named slips, where a student can type them, but never print
    as options. A one-division item has no other honest whole-number slip below
    its answer than the rate itself, so the key is A, or B when the rate is
    below the answer; RATE_WEIGHTS prefers B whenever a fair trio allows it."""
    scene = scene or rng.choice(RATE_SCENES)
    g = lambda k_, d: Q(kw[k_]) if k_ in kw else Q(d)                   # noqa: E731
    name = kw.get("name", rng.choice(NAMES))

    if scene == "printer":
        r, u = g("rate", rng.randint(8, 40)), g("count", rng.randint(3, 25))
        stem = (f"An office printer prints {num(r)} pages per minute. At this rate, how "
                f"many minutes will it take the printer to print {num(r * u)} pages?")
    elif scene == "tickets":
        r, u = g("rate", rng.randint(5, 18)), g("count", rng.randint(3, 12))
        stem = (f"Tickets to a school concert cost ${num(r)} each. {name} paid "
                f"${num(r * u)} for tickets to the concert. How many tickets did {name} "
                f"buy?")
    elif scene == "boxes":
        r, u = g("rate", rng.choice([6, 8, 12, 18, 24, 30])), g("count", rng.randint(4, 40))
        stem = (f"A food bank volunteer packed {num(r * u)} cans of soup into boxes. Each "
                f"box holds {num(r)} cans, and every box the volunteer packed was full. "
                f"How many boxes did the volunteer pack?")
    elif scene == "cyclist":
        r, u = g("rate", rng.randint(8, 20)), g("count", rng.randint(2, 8))
        stem = (f"A cyclist rides at a constant speed of {num(r)} miles per hour. How "
                f"many hours will it take the cyclist to ride {num(r * u)} miles?")
    elif scene == "laps":
        r = g("rate", rng.choice([200, 250, 400, 500]))
        u = g("count", rng.randint(3, 25))
        stem = (f"One lap around a running track is {num(r)} meters. How many laps must "
                f"a runner complete to run a total of {num(r * u)} meters?")
    else:                                               # bulbs
        r, u = g("rate", rng.randint(6, 15)), g("count", rng.randint(4, 20))
        stem = (f"A gardener planted {num(r * u)} tulip bulbs in rows, with {num(r)} "
                f"bulbs in each row. How many rows of tulip bulbs did the gardener "
                f"plant?")
    total = r * u
    if r == u or u < 2:
        raise ItemError("the rate and the answer must differ")
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    pool = {"sub_rate": Mis(RATE_POOL["sub_rate"], total - r),
            "add_rate": Mis(RATE_POOL["add_rate"], total + r),
            "times_rate": Mis(RATE_POOL["times_rate"], total * r),
            "total": Mis(RATE_POOL["total"], total)}
    names = UNIT_RATE[scene]
    pool.update({
        "rate": Mis("reported the rate given in the problem", r),
        "inverted": Mis("divided the rate by the total instead of the total by the rate",
                        r / total),
        "unit": Mis(f"found the {names} and stopped", 1 / r),
    })
    if fmt == "mcq":
        # no fraction beside a whole-number count (see the docstring)
        del pool["inverted"], pool["unit"]
    if total * r > 9999:
        # 704 against 11 is an option a student might reach; a seven-digit
        # product against 19 is crossed out without any algebra
        del pool["times_rate"]
    P = {"kind": "lin1_context_rate_alt1", "scene": scene, "rate": float(r),
         "total": float(total)}
    rationale = (f"{num(r)}u = {num(total)}, where u is the number asked for, so "
                 f"u = {num(total)} ÷ {num(r)} = {num(u)}.")
    return finish("lin1.context_solve_easy2_alt1", "linear equation in context", "easy",
                  seed, sent(stem), fmt, u, list(pool.values()), rationale, P, rng,
                  weights=RATE_WEIGHTS, given=(r, total))


# =============================================== lin1.identity_constant_easy1

ID_WEIGHTS = (3, 1, 0.6, 1.6)


def identity_constant_easy_alt(rng: random.Random, seed: int, *, shape=None, var=None,
                               letter=None, a=None, c=None, flip=None, fmt=None,
                               wrongs=None) -> Item:
    """lin1.identity_constant_easy1, corrected: infinitely many solutions, so
    the two sides must match term by term. The parent printed the key second
    in 23 draws of 26; the trio is now chosen for a drawn place, with a slip
    on each side of the key, and never around the key as a hub."""
    shape = shape or rng.choice(["const", "const", "coef"])
    var = var or rng.choice(VARS)
    letter = letter or rng.choice([l for l in CONSTS if l != var])
    flip = rng.random() < 0.3 if flip is None else flip
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    a = Q(rng.randint(2, 12) if a is None else a)
    c = Q(rng.choice([i for i in range(-15, 26) if i]) if c is None else c)
    if shape == "const":                        # a*v + L = a*v + c
        lhs = f"{term(a, var)} + {letter}"
        rhs = side(a, c, var)
        key = c
        pool = {
            "sign": Mis("changed the sign of the constant when matching the two sides",
                        -c),
            "times_a": Mis("multiplied the constant by the coefficient of the unknown",
                           c * a),
            "plus_a": Mis("added the coefficient to the constant", c + a),
            "coef": Mis("reported the coefficient of the unknown instead", a),
            "over_a": Mis("divided the constant by the coefficient of the unknown",
                          c / a),
            "minus_a": Mis("subtracted the coefficient from the constant", c - a),
        }
        P = {"shape": shape, "a": float(a), "c": float(c)}
    else:                                       # L*v + c = a*v + c
        if a == c or a == -c:
            raise ItemError("the coefficient and the constant must differ")
        lhs = sign_free(f"{letter}{var}", c)
        rhs = side(a, c, var)
        key = a
        pool = {
            "const": Mis("reported the constant term instead of the coefficient", c),
            "sign": Mis("changed the sign of the coefficient", -a),
            "sum": Mis("added the coefficient and the constant", a + c),
            "times": Mis("multiplied the coefficient by the constant", a * c),
            "minus_c": Mis("subtracted the constant from the coefficient", a - c),
        }
        P = {"shape": shape, "a": float(a), "c": float(c)}
    if flip:
        lhs, rhs = rhs, lhs
    eq = eq_of(lhs, rhs)
    stem = sent(f"{eq} In the given equation, {letter} is a constant. If the equation has "
                f"infinitely many solutions, what is the value of {letter}?")
    P.update({"kind": "lin1_identity_easy_alt1", "flip": bool(flip)})
    what = "constant terms" if shape == "const" else "coefficients of " + var
    rationale = (f"The equation is true for every {var} only when the two sides are the "
                 f"same expression, so the {what} must match: {letter} = {num(key)}.")
    if fmt == "spr" and key.denominator != 1:
        raise ItemError("this grid-in answer would not be enterable")
    return finish("lin1.identity_constant_easy1_alt1", "solution set", "easy", seed, stem,
                  fmt, key, list(pool.values()), rationale, P, rng, weights=ID_WEIGHTS)


# ================================================= lin1.no_solution_constant

NOSOL_WEIGHTS = (1.2, 0.7, 0.9, 3)


def no_solution_constant_alt(rng: random.Random, seed: int, *, shape=None, var=None,
                             letter=None, fmt=None, a=None, b=None, c=None, d=None,
                             p=None, q=None) -> Item:
    """lin1.no_solution_constant, corrected: no solution pins the coefficient;
    find the constant that does it. The parent printed the key second in 20
    draws of 27; the trio is now chosen for a drawn place, and the fraction
    shape names two slips that land below its small key."""
    shape = shape or rng.choice(["coef_zero", "match_coef"])
    var = var or rng.choice(VARS)
    letter = letter or rng.choice([l for l in CONSTS if l != var])
    fmt = fmt or ("spr" if rng.random() < 0.35 else "mcq")

    if shape == "coef_zero":                    # (L - c)v = d
        c = Q(rng.choice([i for i in range(-15, 16) if i]) if c is None else c)
        d = Q(rng.choice([i for i in range(-20, 41) if i]) if d is None else d)
        key = c
        eq = eq_of(f"({side(1, -c, letter)}){var}", num(d))
        detail = f"{letter} is a constant"
        P = {"a": 0.0, "b": 0.0, "c": float(c), "d": float(d), "p": 0.0, "q": 1.0}
        mistakes = [Mis("divided the right-hand value by the constant in the "
                        "parentheses", d / c if c else None),
                    Mis("added the constant in the parentheses to the right-hand value",
                        c + d),
                    Mis("subtracted the constant in the parentheses from the "
                        "right-hand value", d - c),
                    Mis("reported the right-hand value", d),
                    Mis("changed the sign of the constant in the parentheses", -c),
                    # Every one of the five above is read off the right-hand
                    # value, so its sign follows d rather than the key's. When d
                    # falls the other way the key is left standing alone -- the
                    # only negative, or the only whole number among fractions --
                    # and the draw is refused; 888 of every 3,000 were.
                    # The one below is read off the parentheses instead, so it
                    # carries the key's sign whichever way d falls, and it is a
                    # mistake the equation really admits: carry d across the
                    # equals sign and set the parentheses equal to it, and you
                    # name the constant for which the equation solves at -1 -- an
                    # equation with one solution, not an empty one. It is
                    # appended rather than inserted, so a draw whose first three
                    # already print well keeps exactly those three (2.4 among
                    # them), and this one prints only where one of the five was
                    # leaving the key alone.
                    Mis("carried the right-hand value across the equals sign and "
                        "then set the parentheses equal to it", c - d)]
        # The parentheses print (L - 7) or (L + 7), and a student works with
        # the 7 on the page, so a grid-in names the first three from |c|: for
        # c < 0 the signed c turns each of them into another slip. Dividing by
        # a 1 changes nothing, so that d is left to "reported the right-hand value".
        pc = abs(c)
        gridin = [Mis(mistakes[0].reason, d / pc if pc not in (0, 1) else None),
                  Mis(mistakes[1].reason, pc + d),
                  Mis(mistakes[2].reason, d - pc)] + mistakes[3:]
        if c < 0:
            # (L + 7) prints the 7 the names speak of, so with c = -7 the signed
            # c + d is the 7 taken off d and d - c is the 7 added to it (reviewer
            # fix, 2026-12-07: the names had the two the wrong way round)
            mistakes[:3] = [
                Mis(f"divided the right-hand value by {num(c)}, the value of {letter} "
                    f"that makes the parentheses zero", mistakes[0].value),
                Mis("subtracted the constant in the parentheses from the right-hand "
                    "value", mistakes[1].value),
                Mis("added the constant in the parentheses to the right-hand value",
                    mistakes[2].value)]
    else:                                       # a(L*v + b) = (p/q)v + d
        a = Q(rng.randint(2, 9) if a is None else a)
        b = Q(rng.choice([i for i in range(-20, 21) if i]) if b is None else b)
        q = Q(rng.choice([3, 5, 7, 9, 11, 13, 17, 19]) if q is None else q)
        p = Q(rng.choice([i for i in range(2, 90) if i % int(q)]) if p is None else p)
        d = Q(rng.choice([i for i in range(-30, 61) if i]) if d is None else d)
        if a * b == d:
            raise ItemError("with these numbers the equation is an identity, not empty")
        key = p / (q * a)
        eq = eq_of(f"{num(a)}({sign_join([letter + var, num(b)])})",
                   side(Q(p) / q, d, var))
        detail = f"{letter} is a constant"
        P = {"a": float(a), "b": float(b), "c": 0.0, "d": float(d),
             "p": float(p), "q": float(q)}
        mistakes = [Mis("matched the coefficients but forgot the number outside the "
                        "parentheses", p / q),
                    Mis("multiplied by the number outside the parentheses instead of "
                        "dividing by it", p * a / q),
                    Mis("inverted the fraction", q / (p * a) if p else None),
                    Mis("used the constant term instead of the coefficient", b),
                    Mis(f"set {num(a)}{letter} + {num(p)}/{num(q)} equal to zero instead "
                        f"of setting the two coefficients equal", -p / (q * a)),
                    Mis("divided the constant on the right by the number outside the "
                        "parentheses instead of matching the coefficients", d / a)]
        gridin = mistakes

    stem = sent(f"{eq} In the given equation, {detail}. If the equation has no "
                f"solution, what is the value of {letter}?")
    P.update({"kind": "lin1_no_solution_constant_alt1", "shape": shape})
    rationale = (f"The equation is contradictory only when the two coefficients of "
                 f"{var} agree, which needs {letter} = {num(key)}.")
    ex = E(key)
    if fmt == "spr":
        if ex.coef.denominator > 1000:
            raise ItemError("this grid-in answer would not be enterable")
        return Item("lin1.no_solution_constant_alt1", "solution set", "hard", seed, stem,
                    "spr", ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, gridin))
    trio = spread(key, [Mis(m.reason, E(Q(m.value))) for m in mistakes
                        if m.value is not None], rng, weights=NOSOL_WEIGHTS)
    ch, tex, why, ltr = choices(ex, trio, rng)
    return Item("lin1.no_solution_constant_alt1", "solution set", "hard", seed, stem, "mcq",
                ex, ltr, rationale, ch, why, tex, params=P)


# ===================================================== lin1.percent_original

PCT_WEIGHTS = (1, 1, 1, 1)


def percent_original_alt(rng: random.Random, seed: int, *, group=None, target=None,
                         d1=None, d2=None, price=None, rents=None, prices=None,
                         streets=None) -> Item:
    """lin1.percent_original, corrected: two discounts in a row, and the
    original price they came off. Three of the parent's five slips undershoot
    and the key printed third (C) in 37 draws of 40; the pool now names slips
    on both sides, and refuses a draw whose exact price sits on a half hundred,
    since the options print to the nearest hundred."""
    group = group or rng.choice(GROUPS)
    streets = list(streets) if streets else sorted(rng.sample(STREETS, 5))
    target = target or rng.choice(streets)
    if target not in streets:
        raise ItemError("the property asked about is not in the table")
    d1 = Q(d1 if d1 is not None else rng.choice([10, 15, 20, 25, 30, 35, 40, 45, 50]), 100)
    d2 = Q(d2 if d2 is not None else rng.choice([5, 10, 15, 20, 25, 30]), 100)
    if d1 == d2:
        raise ItemError("two equal discounts make two options identical")
    prices = list(prices) if prices else sorted(
        rng.sample([n * 1000 for n in range(60, 480, 2)], 5))
    rents = list(rents) if rents else [round(p * 0.0074 / 5) * 5 for p in prices]
    paid = Q(price if price is not None else prices[streets.index(target)])

    def to_hundred(v):
        return Q(round(float(v) / 100) * 100)

    exact = paid / ((1 - d1) * (1 - d2))
    if (exact / 100 - Q(1, 2)).denominator == 1:
        raise ItemError("the original price sits halfway between two printed hundreds")
    key = to_hundred(exact)
    p1, p2 = num(d1 * 100), num(d2 * 100)
    wrong = [(f"undid only the {p1}% discount and left out the additional {p2}%",
              to_hundred(paid / (1 - d1))),
             (f"undid only the additional {p2}% discount and left out the {p1}%",
              to_hundred(paid / (1 - d2))),
             (f"divided by {dec(d1)} as if {p1}% were the share paid, and left out the "
              f"additional {p2}% discount", to_hundred(paid / d1)),
             ("added the two discounts and took them off once",
              to_hundred(paid / (1 - d1 - d2)) if d1 + d2 < 1 else None),
             (f"multiplied the price paid by {dec(1 - d1)} and {dec(1 - d2)} instead of "
              f"dividing by them", to_hundred(paid * (1 - d1) * (1 - d2))),
             (f"divided by {dec(d1)} as if {p1}% were the share paid, then undid the "
              f"{p2}% correctly", to_hundred(paid / (d1 * (1 - d2)))),
             (f"divided by {dec(d2)} as if {p2}% were the share paid, after undoing the "
              f"{p1}% correctly", to_hundred(paid / ((1 - d1) * d2))),
             (f"added {p1}% and then {p2}% back onto the price paid instead of dividing",
              to_hundred(paid * (1 + d1) * (1 + d2))),
             (f"added {num((d1 + d2) * 100)}% of the price paid back onto it",
              to_hundred(paid * (1 + d1 + d2)))]
    table = [["Property address", "Purchase price (dollars)", "Monthly rental price (dollars)"]]
    for s, p_, r_ in zip(streets, prices, rents):
        table.append([s, f"{int(p_):,}", f"{int(r_):,}"])
    stem = (f"The {group} invested in the five different properties listed in the table "
            f"above. The table shows the amount, in dollars, the company paid for each "
            f"property and the corresponding monthly rental price, in dollars, the "
            f"company charges for the property at each of the five locations. {group} "
            f"purchased the {target} property and received a {num(d1 * 100)}% discount "
            f"off the original price along with an additional {num(d2 * 100)}% off the "
            f"discounted price for purchasing the property in cash. Which of the "
            f"following best approximates the original price, in dollars, of the "
            f"{target} property?")
    P = {"kind": "lin1_percent_original_alt1", "paid": float(paid), "d1": float(d1),
         "d2": float(d2)}
    mistakes = [Mis(w, E(v)) for w, v in wrong if v is not None and v != key]
    ex = E(key)
    fv = lambda v: money(v.coef, cents=False)                         # noqa: E731
    ch, tex, why, letter = choices(ex, spread(key, mistakes, rng, fmt_value=fv,
                                              weights=PCT_WEIGHTS), rng, fmt_value=fv)
    rationale = (f"The company paid {money(paid, cents=False)} for "
                 f"(1 - {dec(d1)})(1 - {dec(d2)}) of the original price, so the original "
                 f"price was about {money(key, cents=False)}.")
    return Item("lin1.percent_original_alt1", "linear equation in context", "hard", seed,
                sent(stem), "mcq", ex, letter, rationale, ch, why, tex, table=table,
                params=P)


# ======================================================== lin1.context_solve

CONTEXT_WEIGHTS = (0.2, 0.15, 1.5, 40)
# scenes whose answer is a count, a whole number of hours, or a whole-dollar
# price: a fraction beside it is crossed out without any algebra (the coupon's
# price is always whole dollars, and 111/4 dollars printed as a fraction was the
# odd one out; reviewer fix, 2026-12-07)
WHOLE_SCENES = ("membership", "books", "museum", "flags", "coupon")


def context_solve_alt(rng: random.Random, seed: int, *, scene=None, fmt=None):
    """lin1.context_solve, corrected: a sentence that becomes m*u + k = total.

    The parent named its wrong answers in one voice for every scene, so a
    coupon's "added the fixed amount" was a subtraction and a candle's options
    ran out and were patched with an unnamed near-miss (156 against 157); it
    also printed 56/3 months and 92/5 children. Here every option comes from
    the scene's own named routes (the ones its grid-in already used), a count
    keeps whole-number options, and the trio is chosen for a drawn place.
    """
    from .context import SCENES, _context_gridin, _scene
    from .kit import plainly
    scene = scene or rng.choice(SCENES)
    s = _scene(rng, scene, {})
    m, k, total = Q(s["m"]), Q(s["k"]), Q(s["total"])
    if m == 0:
        raise ItemError("no rate to divide by")
    key = (total - k) / m
    if key <= 0:
        raise ItemError("a count or a price has to come out positive")
    fmt = fmt or ("spr" if rng.random() < 0.35 else "mcq")
    P = {"kind": "lin1_context_alt1", "scene": scene, "m": float(m), "k": float(k),
         "total": float(total), "money": bool(s.get("money")) and fmt == "mcq"}
    u = "u" if m == 1 else ("-u" if m == -1 else f"{plainly(m)}u")
    if m < 0 and k != 0:
        u = f"{plainly(k)} - {plainly(-m)}u"
    elif k > 0:
        u = f"{u} + {plainly(k)}"
    elif k < 0:
        u = f"{u} - {plainly(-k)}"
    rationale = (f"The sentence gives {u} = {plainly(total)}, where u is the unknown, "
                 f"so u = {plainly(key)}.")
    ex = E(key)
    words = SCENE_WORDS.get(scene, {})
    named = [Mis(words.get(x.reason, x.reason), x.value)
             for x in _context_gridin(s, m, k, total)]
    if fmt == "spr":
        if ex.coef.denominator > 1000:
            raise ItemError("this grid-in answer would not be enterable")
        return Item("lin1.context_solve_alt1", "linear equation in context", "medium", seed,
                    sent(s["stem"]), "spr", ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, named))
    pool = [Mis(why, E(Q(v))) for why, v in s.get("extra", [])] + named
    pool += [Mis(why, E(Q(v))) for why, v in _context_more(scene, s, m, k, total)]
    pool = [Mis(words.get(x.reason, x.reason), x.value) for x in pool]
    if scene in ("auger", "candle"):
        # hours can be a fraction, but not one like 8,300/121
        pool = [x for x in pool if Q(x.value.coef).denominator <= 4]
    lo, hi = key / 25, key * 25
    pool = [x for x in pool if lo <= Q(x.value.coef) <= hi and
            (scene not in WHOLE_SCENES or Q(x.value.coef).denominator == 1) and
            (scene != "coupon" or (Q(x.value.coef) * 100).denominator == 1)]
    fv = (lambda v: money(v.coef)) if s.get("money") else None
    # three wrong options read straight off the page leave the one computed value
    # standing out, so at most two of them are printed numbers (reviewer fix,
    # 2026-12-07: 8 MCQ draws in 186 printed three)
    page = {Q(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", s["stem"])}
    trio = spread(key, pool, rng, fmt_value=fv, weights=CONTEXT_WEIGHTS, given=page,
                  max_given=2)
    ch, tex, why, letter = choices(ex, trio, rng, fmt_value=fv)
    return Item("lin1.context_solve_alt1", "linear equation in context", "medium", seed,
                sent(s["stem"]), "mcq", ex, letter, rationale, ch, why, tex, params=P)


# The grid-in pool's generic names, in each scene's own words (the values are
# the same routes; "the fixed amount" and "the rate" are what the page calls the
# enrollment fee and the monthly fee, the leftover and the share, and so on).
_ADD = "added the fixed amount instead of subtracting it"
_SUB = "subtracted the fixed amount instead of adding it back"
_FIX = "reported the fixed amount given in the problem"
_NODIV = "forgot to divide by the rate"
SCENE_WORDS = {
    "membership": {_ADD: "added the enrollment fee instead of subtracting it",
                   _FIX: "reported the enrollment fee given in the problem",
                   _NODIV: "took off the enrollment fee but did not divide by the "
                           "monthly fee"},
    "books": {_ADD: "added the leftover instead of subtracting it",
              _FIX: "reported the number left over",
              _NODIV: "took off the leftover but did not divide by the number each "
                      "child gets"},
    "coupon": {_SUB: "subtracted the coupon instead of adding it back",
               _FIX: "reported the coupon amount given in the problem",
               _NODIV: "added the coupon back but did not divide by the number bought"},
    "museum": {_SUB: "subtracted the expenses instead of adding them back",
               _FIX: "reported the daily expenses given in the problem",
               _NODIV: "added the expenses back but did not divide by the revenue for "
                       "each rental"},
    "flags": {_ADD: "added the flags of the other colour to the total instead of "
                    "subtracting them"},
    "isosceles": {_ADD: "added the two congruent sides to the perimeter instead of "
                        "subtracting them"},
    "plant": {_ADD: "added the total growth instead of subtracting it"},
}


def _context_more(scene: str, s: dict, m: Q, k: Q, total: Q) -> list[tuple]:
    """Slips the parent's pool leaves out, most of them landing below the key,
    each read off the numbers the scene prints."""
    extra = {why: Q(v) for why, v in s.get("extra", [])}
    if scene == "membership":            # rate*u + fee = total
        return [("added the enrollment fee to the monthly fee and divided the total "
                 "by that", total / (m + k)),
                ("reported the monthly fee given in the problem", m)]
    if scene == "books":                 # each*u + left = total
        return [("divided the total by the number each child gets before taking off "
                 "the leftover", total / m - k)]
    if scene == "overtime":              # wage*(base + 1.5(worked - base)) = total
        worked = total / extra["divided by the hours worked, ignoring the overtime rate"]
        over = worked - 8
        return [("counted every hour worked at 1.5 times the regular wage",
                 total / (worked * Q(3, 2))),
                ("applied 2 times the wage to the overtime hours instead of 1.5 times",
                 total / (8 + 2 * over))]
    if scene == "plant":                 # start + rate*days = total
        days = Q(re.search(r"for the next (\d+) days", s["stem"]).group(1))
        rate = k / days
        return [("counted one more day of growth than the study had",
                 total - rate * (days + 1)),
                ("counted one day of growth fewer than the study had",
                 total - rate * (days - 1))]
    if scene == "auger":                 # start - r*u = left, read once after t1 hours
        t2_minus = extra["found the extra hours after the first reading instead of the "
                         "total"]
        t2_plus = extra["added the first reading's hours on top of the total"]
        t1, t2, r = (t2_plus - t2_minus) / 2, (t2_plus + t2_minus) / 2, -m
        return [("reported the hours of the first reading", t1),
                ("divided the bushels removed in all by the bushels removed by the first "
                 "reading, and stopped", t2 / t1),
                ("found the hours to empty the whole bin", k / r)]
    if scene == "museum":                # per*u - costs = profit
        return [("reported the revenue for one rental", m),
                ("subtracted the expenses from the profit and did not divide",
                 total + k)]
    if scene == "isosceles":             # third + 2*leg = perimeter
        return [("reported the length of one of the congruent sides", k / 2),
                ("split the perimeter evenly among the three sides", total / 3)]
    if scene == "flags":                 # one + other = total
        return [("split the flags evenly between the two colours", total / 2)]
    if scene == "coupon":                # n*price - off = total
        return [("reported the number of items bought", m)]
    return []


# ======================================================= lin1.count_solutions

def count_solutions_alt(rng: random.Random, seed: int, **kw) -> Item:
    """lin1.count_solutions, corrected (reviewer, meeting 2026-12-07): when the
    plain style drew 0 for both coefficients the parent printed an equation with
    no unknown in it, such as 21 = 18, asked how many solutions it has, and named
    a slip about variable terms that are not there. Those draws are refused;
    every other draw, its options and their names are the parent's."""
    from .structure import count_solutions
    it = count_solutions(rng, seed, **kw)
    p = it.params
    if p["style"] == "plain" and p["a"] == 0 and p["c"] == 0:
        raise ItemError("an equation with no unknown in it has nothing to count")
    it.template = "lin1.count_solutions_alt1"
    it.params = {**p, "kind": "lin1_count_alt1"}
    return it
