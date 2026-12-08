"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each sibling keeps its parent's mathematics, stems, tiers and formats and
replaces the parent in serving (`satbank/serving.py`, REPLACED). The parent is
untouched and still regenerates saved questions by template and seed. What the
sibling changes is which named wrong answers print, so that the key cannot be
found without the mathematics:

  lin.affine_conversion_alt2   every named slip of the change question was
                               larger than the key, so the key was A in every
                               draw, and two of them printed 100 times the key
  lin.combine_alt1             two slips under the key and one over: key C in
                               86% of draws
  lin.inner_scale_alt1         key only B or C, and in a quarter of draws the
                               midpoint of two other options
  lin.x_intercept_alt1         the key could be the only negative point; one
                               slip's name described a step it is not
  lin.model_value_easy1_alt1   every slip under the total: key D in every draw
  lin.model_value_easy2_alt1   key B in 91% of draws, and a count of 7/2
  lin.slope_of_rule_alt1       the draining rate under its three slips: key A
                               in 75% of draws

The rule for every multiple choice here: a pool of named mistakes on both
sides of the key, a draw of how many print under it, and a refusal of any
trio whose pattern points at the key (`_fair`). Grid-ins and the branches with
nothing wrong are the parent's own code, retagged.
"""

from __future__ import annotations

import functools
import itertools
import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis
from ....plot import _ticks, line_graph
from ...linear_functions.common import (MINUS, choose, coef_text, dec, ex, lin_text, money,
                                        numtext, q)
from . import basic as B
from . import define as D
from . import easy as EZ
from . import graph as G
from . import printed as BB
from . import symbolic as S

__all__ = ["affine_conversion_alt2", "combine_alt1", "inner_scale_alt1", "x_intercept_alt1",
           "model_value_easy1_alt1", "model_value_easy2_alt1", "slope_of_rule_alt1",
           "graph_read_alt1"]


# ------------------------------------------------------------------ helpers

SIMPLE = {Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10), Q(1, 100),
          Q(-1), Q(-2), Q(-1, 2)}


def _related(a: Q, b: Q) -> bool:
    """b is a simple transform of a: x2, /2, x10, sign, reciprocal, square."""
    if a == 0 or b == 0:
        return False
    return b / a in SIMPLE or a * b in (1, -1) or b == a * a or a == b * b


def _fair(values: list[Q], key: Q) -> bool:
    """False when the four values point at the key by their pattern alone: the
    key the midpoint of two others, the middle of an evenly spaced set, or the
    one option the others are simple transforms of."""
    others = [v for v in values if v != key]
    if any(x + y == 2 * key for x, y in itertools.combinations(others, 2)):
        return False
    s = sorted(values)
    if s[1] - s[0] == s[2] - s[1] == s[3] - s[2] and key in (s[1], s[2]):
        return False
    edges = [sum(_related(a, b) for b in values if b != a) for a in values]
    top = max(edges)
    return not (top >= 2 and edges.count(top) == 1 and values[edges.index(top)] == key)


def _spread(key: Q, pool: list[Mis], rng: random.Random, printed, under: int) -> list[Mis]:
    """Three named slips, `under` of them below the key and the rest above it.

    The pool is read in order and a slip that prints like the key or like an
    earlier slip is dropped. A draw whose pool cannot put `under` slips below
    the key is refused, so the key's letter follows `under` and not the pool.
    """
    seen, below, above = {printed(key)}, [], []
    for m in pool:
        if m.value is None or m.value == key:
            continue
        text = printed(m.value)
        if text in seen:
            continue
        seen.add(text)
        (below if m.value < key else above).append(m)
    if len(below) < under or len(above) < 3 - under:
        raise ItemError("too few named slips on one side of the key for this letter")
    for _ in range(12):
        pick = rng.sample(below, under) + rng.sample(above, 3 - under)
        if _fair([key] + [m.value for m in pick], key):
            return pick
    raise ItemError("every trio of named slips points at the key")


def _under(rng: random.Random, weights=(1, 1, 1, 1)) -> int:
    """How many options print under the key: the key's letter is A plus this."""
    return rng.choices(range(4), weights=weights)[0]


def _options(key: Q, picked: list[Mis], rng, fmt_value=None, signed=True):
    return choose(ex(key), [Mis(m.reason, ex(m.value)) for m in picked], rng,
                  fmt_value=fmt_value, signed=signed, fillers="shift", named_only=True)


def _as(item: Item, template: str, kind: str) -> Item:
    """A parent's own item under the sibling's name and kind."""
    item.template = template
    item.params = dict(item.params, kind=kind)
    return item


def _plain(v) -> str:
    return ex(v).plain()


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """The stems the topic's official reproductions print, flattened the way
    server/drill.py pinned() flattens them."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(_flat(src.build(random.Random(0)).stem))
        except Exception:                                           # noqa: BLE001
            continue
    return frozenset(out)


def _flat(stem: str) -> str:
    return re.sub(r"\s+", " ", str(stem).lower()).strip()


def _fresh(fn):
    """Refuse a draw that reproduces an official stem: practice never serves one
    (server/drill.py pinned()), so a sibling that made one would make nothing."""
    @functools.wraps(fn)
    def run(rng, seed, **kw):
        item = fn(rng, seed, **kw)
        if _flat(item.stem) in _official_stems():
            raise ItemError("the draw reproduces an official stem")
        return item
    return run


# ------------------------------------------------ a scaled conversion, change

@_fresh
def affine_conversion_alt2(rng: random.Random, seed: int, *, delta=None, ask=None,
                           target=None, fmt=None) -> Item:
    """lin.affine_conversion with slips on both sides of the scaled change."""
    ask = ask or rng.choice(["change", "inverse"])
    fmt = fmt or ("mcq" if ask == "change" else "spr")
    if ask != "change" or fmt != "mcq":
        return _as(S.affine_conversion(rng, seed, ctx=0, delta=delta, ask=ask,
                                       target=target, fmt=fmt),
                   "lin.affine_conversion_alt2", "lf_affine_alt2")
    d = S.CONV_CTX[0]
    p, qd, s, t = q(d["p"]), q(d["qd"]), q(d["s"]), q(d["t"])
    scale = p / qd
    delta = q(delta) if delta is not None else Q(rng.randrange(50, 1500, 10), 100)
    key = scale * delta
    stem = d["text"].format(p=numtext(p), qd=numtext(qd), s=numtext(s, "dec"),
                            t=numtext(t), delta=dec(delta, 2))
    dt, sc, rc = dec(delta, 2), f"{numtext(p)}/{numtext(qd)}", f"{numtext(qd)}/{numtext(p)}"
    pool = [Mis(f"multiplied {dt} by {rc} instead of by {sc}", delta / scale),
            Mis(f"gave the change in kelvins, {dt}, without converting it", delta),
            Mis(f"divided {dt} by {numtext(qd)} but did not multiply by {numtext(p)}",
                delta / qd),
            Mis("added the constant term to a difference that does not need it", key + t),
            Mis(f"added {numtext(t)} to {dt} without multiplying by {sc}", delta + t),
            Mis(f"multiplied {dt} by {numtext(p)} but did not divide by {numtext(qd)}",
                delta * p)]
    fmt_value = lambda v: dec(v, 2)                                  # noqa: E731
    picked = _spread(key, pool, rng, fmt_value, _under(rng))
    choices, latex, reasons, letter = _options(key, picked, rng, fmt_value=fmt_value)
    rationale = (f"A change of {dec(delta, 2)} scales by {numtext(p)}/{numtext(qd)}, "
                 f"giving {dec(key, 2)}.")
    P = {"kind": "lf_affine_alt2", "ask": "change", "p": [p.numerator, p.denominator],
         "qd": [qd.numerator, qd.denominator], "s": [s.numerator, s.denominator],
         "t": [t.numerator, t.denominator],
         "delta": [delta.numerator, delta.denominator], "places": 2}
    return Item("lin.affine_conversion_alt2", "a scaled linear conversion", "hard", seed,
                stem, "mcq", ex(key), letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------------------- combine

@_fresh
def combine_alt1(rng: random.Random, seed: int, *, mode=None, fmt="mcq") -> Item:
    """lin.combine with slips on both sides of the combined value."""
    if fmt != "mcq":
        return _as(B.combine(rng, seed, mode=mode, fmt=fmt), "lin.combine_alt1",
                   "lf_combine_alt1")
    mode = mode or rng.choice(["same_function", "two_functions"])
    if mode == "same_function":
        c, d = Q(rng.randint(1, 12)), Q(rng.randint(2, 8))
        p, qv = Q(rng.randint(5, 20)), Q(rng.randint(1, 4))
        key = (p - qv) / d
        stem = (f"f(x) = (x + {numtext(c)})/{numtext(d)} For the function f defined above, "
                f"what is the value of f({numtext(p)}) {MINUS} f({numtext(qv)}) ?")
        P_, Q_, C_, D_ = numtext(p), numtext(qv), numtext(c), numtext(d)
        pool = [Mis("added the denominators when subtracting the fractions",
                    (p - qv) / (2 * d)),
                Mis(f"found f({Q_}) {MINUS} f({P_}) instead of f({P_}) {MINUS} f({Q_})",
                    (qv - p) / d),
                Mis(f"left the + {C_} out of f({P_}) but subtracted it with f({Q_})",
                    (p - qv - c) / d),
                Mis("added the two values instead of subtracting them",
                    (p + qv + 2 * c) / d),
                Mis(f"subtracted the inputs without dividing by {D_}", p - qv),
                Mis(f"found f({P_} {MINUS} {Q_}) instead of f({P_}) {MINUS} f({Q_})",
                    (p - qv + c) / d),
                Mis(f"found f({P_}) and did not subtract f({Q_})", (p + c) / d)]
        rationale = (f"f({P_}) = {numtext((p + c) / d)} and f({Q_}) = "
                     f"{numtext((qv + c) / d)}, so the difference is {numtext(key)}.")
        P = {"kind": "lf_combine_alt1", "mode": mode, "c": [c.numerator, c.denominator],
             "d": [d.numerator, d.denominator], "p": [p.numerator, p.denominator],
             "q": [qv.numerator, qv.denominator]}
    else:
        c, d = Q(rng.randint(2, 15)), Q(rng.randint(2, 15))
        p, af, bg = Q(rng.randint(2, 9)), Q(rng.randint(2, 6)), Q(1)
        key = af * (p + c) - d * p
        stem = (f"If f(x) = x + {numtext(c)} and g(x) = {coef_text(d, 'x')}, what is the "
                f"value of {numtext(af)}f({numtext(p)}) {MINUS} g({numtext(p)})?")
        A_, P_, D_ = numtext(af), numtext(p), numtext(d)
        pool = [Mis(f"left the factor {A_} off f({P_})", (p + c) - d * p),
                Mis(f"multiplied the input {P_} by {A_} instead of multiplying f({P_}) "
                    f"by {A_}", af * p + c - d * p),
                Mis(f"multiplied g({P_}) by {A_} as well", af * (p + c) - af * d * p),
                Mis("added the two values instead of subtracting them",
                    af * (p + c) + d * p),
                Mis(f"subtracted {D_}, the coefficient of g, instead of g({P_})",
                    af * (p + c) - d),
                Mis(f"read {D_}x as {D_} + x when finding g({P_})",
                    af * (p + c) - (d + p))]
        rationale = (f"f({P_}) = {numtext(p + c)} and g({P_}) = {numtext(d * p)}, so the "
                     f"value is {numtext(key)}.")
        P = {"kind": "lf_combine_alt1", "mode": mode, "c": [c.numerator, c.denominator],
             "d": [d.numerator, d.denominator], "p": [p.numerator, p.denominator],
             "af": [af.numerator, af.denominator], "bg": [bg.numerator, bg.denominator]}
    picked = _spread(key, pool, rng, _plain, _under(rng))
    choices, latex, reasons, letter = _options(key, picked, rng)
    return Item("lin.combine_alt1", "combining function values", "medium", seed, stem,
                "mcq", ex(key), letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------------------------- inner_scale

@_fresh
def inner_scale_alt1(rng: random.Random, seed: int, *, ask=None, fmt=None) -> Item:
    """lin.inner_scale with slips on both sides of f(k).

    With x + d and d > 0 most slips fall under the key, with d < 0 most fall
    over it; the letter weights are set so that, once the draws a sign cannot
    serve are refused, each letter keys about a quarter of the items.
    """
    ask = ask or rng.choice(["value", "constant"])
    fmt = fmt or ("mcq" if ask == "value" else "spr")
    if ask != "value" or fmt != "mcq":
        return _as(B.inner_scale(rng, seed, ask=ask, fmt=fmt), "lin.inner_scale_alt1",
                   "lf_inner_alt1")
    d = Q(rng.choice([rng.randint(-12, -2), rng.randint(2, 12)]))
    c, t = Q(rng.randint(2, 9)), Q(rng.randint(1, 9))
    k = c * t
    key = t + d
    stem = (f"For the function f, if f({coef_text(c, 'x')}) = {lin_text(1, d)} for all "
            f"values of x, what is the value of f({numtext(k)}) ?")
    tail = f"{numtext(k)} {MINUS} {numtext(-d)}" if d < 0 else f"{numtext(k)} + {numtext(d)}"
    pool = [Mis("substituted the argument directly, ignoring the scale factor", k + d),
            Mis("gave the value of x that makes the argument match", t),
            Mis("used the constant term as the value", d),
            Mis("multiplied by the scale factor instead of dividing", k * c + d),
            Mis("added the constant instead of subtracting it" if d < 0
                else "subtracted the constant instead of adding it", t - d),
            Mis(f"divided all of {tail} by {numtext(c)}", (k + d) / c)]
    picked = _spread(key, pool, rng, _plain, _under(rng, (1.6, 0.37, 0.9, 1.1)))
    choices, latex, reasons, letter = _options(key, picked, rng)
    rationale = (f"{coef_text(c, 'x')} = {numtext(k)} when x = {numtext(t)}, so "
                 f"f({numtext(k)}) = {numtext(t)} + ({numtext(d)}) = {numtext(key)}.")
    P = {"kind": "lf_inner_alt1", "ask": "value", "c": [c.numerator, c.denominator],
         "d": [d.numerator, d.denominator], "k": [k.numerator, k.denominator]}
    return Item("lin.inner_scale_alt1", "a function of a scaled argument", "hard", seed,
                stem, "mcq", ex(key), letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------------------------- x-intercept

@_fresh
def x_intercept_alt1(rng: random.Random, seed: int, *, given=None, fmt=None) -> Item:
    """lin.x_intercept whose table question always shows the key's sign twice."""
    given = given or rng.choice(["slope_intercept", "sum", "table"])
    fmt = fmt or ("mcq" if given == "table" else "spr")
    if given != "table" or fmt != "mcq":
        return _as(D.x_intercept(rng, seed, given=given, fmt=fmt), "lin.x_intercept_alt1",
                   "lf_x_intercept_alt1")
    name = rng.choice(D.NAMES)
    m = Q(rng.choice([rng.randint(2, 6), rng.randint(-6, -2)]))
    b = Q(rng.randint(-40, 40))
    x0 = Q(rng.randint(-12, 6))
    xs = [x0 + i for i in range(4)]
    ys = [m * x + b for x in xs]
    if b == 0 or any(y == 0 for y in ys):
        raise ItemError("the table must not give the intercept away")
    key = -b / m
    if key.denominator != 1 or (b / m).denominator != 1:
        raise ItemError("every option must be a lattice point on the x-axis")
    table = [["x"] + [numtext(v) for v in xs], [f"{name}(x)"] + [numtext(v) for v in ys]]
    stem = (f"The table above shows some values of x and their corresponding values "
            f"{name}(x) for the linear function {name}. What is the x-intercept of the "
            f"graph of y = {name}(x) in the xy-plane?")
    pool = [("divided without changing the sign", b / m),
            ("changed the sign of the y-intercept but did not divide by the slope", -b),
            ("gave the y-intercept as the x-intercept", b),
            ("gave the slope as the x-intercept", m)]
    pool = [(r, v) for r, v in pool if v != key]
    for _ in range(12):
        trio = rng.sample(pool, 3) if len(pool) >= 3 else []
        vals = [v for _, v in trio]
        if len(set(vals)) == 3 and any((v < 0) == (key < 0) for v in vals):
            break
    else:
        raise ItemError("no trio of slips shares the key's sign")

    def pt(v):
        return (f"({numtext(v)}, 0)", [v.numerator, v.denominator, 0, 1])
    P = {"kind": "lf_x_intercept_alt1", "given": "table", "m": [m.numerator, m.denominator],
         "b": [b.numerator, b.denominator], "as_point": True,
         "xs": [[v.numerator, v.denominator] for v in xs],
         "ys": [[v.numerator, v.denominator] for v in ys]}
    rationale = (f"The table gives {name}(x) = {lin_text(m, b)}, which is zero at "
                 f"x = {numtext(key)}.")
    return D._text_item("lin.x_intercept_alt1", "the x-intercept of a line", "hard", seed,
                        stem, f"({numtext(key)}, 0)", [key.numerator, key.denominator, 0, 1],
                        [Mis(r, pt(v)) for r, v in trio], rng, P, rationale, table=table)


# ------------------------------------------- a fee plus a rate, forward

@_fresh
def model_value_easy1_alt1(rng: random.Random, seed: int, *, ctx=None, fmt=None) -> Item:
    """lin.model_value_easy1 with slips over the total as well as under it."""
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt != "mcq":
        return _as(EZ.model_value_easy1(rng, seed, ctx=ctx, fmt=fmt),
                   "lin.model_value_easy1_alt1", "lf_model_value_easy1_alt1")
    d = EZ.VALUE_EASY[rng.randrange(len(EZ.VALUE_EASY))] if ctx is None else EZ.VALUE_EASY[ctx]
    lo, hi, sb = d["b"]
    b = Q(rng.randint(lo, hi) * d.get("bmul", 1), sb)
    if d["money"]:
        lo, hi, sm, step = d["m"]
        m = Q(rng.randrange(lo, hi + 1, step), sm)
    else:
        m = Q(rng.randint(d["m"][0], d["m"][1]))
    x = Q(rng.randint(*d["x"]))
    key = b + m * x
    shown = (lambda v: money(v)[1:]) if d["money"] else numtext
    stem = d["text"].format(b=shown(b), m=shown(m), x=numtext(x))
    pool = [Mis("added a single unit's worth instead of all of them", b + m),
            Mis("added the rate and the number of units instead of multiplying them",
                b + m + x),
            Mis("subtracted the total change instead of adding it", b - m * x),
            Mis("left out the starting amount", m * x),
            Mis("gave the starting amount", b),
            Mis("added the number of units in place of the total change", b + x),
            Mis("counted one fewer unit than the question asks for", b + m * (x - 1)),
            Mis("added the rate to the starting amount before multiplying", (b + m) * x),
            Mis("counted one more unit than the question asks for", b + m * (x + 1)),
            Mis("swapped the starting amount and the rate", m + b * x)]
    pool = [mi for mi in pool if mi.value > 0]
    fmt_value = money if d["money"] else None
    picked = _spread(key, pool, rng, fmt_value or _plain, _under(rng))
    choices, latex, reasons, letter = _options(key, picked, rng, fmt_value=fmt_value,
                                               signed=False)
    P = {"kind": "lf_model_value_easy1_alt1", "direction": "forward",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator],
         "x": [x.numerator, x.denominator], "approx": False, "money": d["money"]}
    if d["money"]:
        P["places"] = 2
    rationale = f"{shown(b)} + {shown(m)} × {numtext(x)} = {shown(key)}."
    return Item("lin.model_value_easy1_alt1", "evaluating a linear model", "easy", seed,
                stem, "mcq", ex(key), letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------- a fee plus a rate, backwards

@_fresh
def model_value_easy2_alt1(rng: random.Random, seed: int, *, ctx=None, fmt=None) -> Item:
    """lin.model_value_easy2 with whole-number slips on both sides of the count.

    Whole-number slips under the count are scarce when the total is large beside
    the count (a kayak, an electrician, a savings account), so the key's letter
    is drawn first and the situation and numbers are redrawn here until they can
    serve it. Refusing the draw instead would let the grid-in branch, which is
    never refused, take more than its quarter of the items.
    """
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt != "mcq":
        return _as(EZ.model_value_easy2(rng, seed, ctx=ctx, fmt=fmt),
                   "lin.model_value_easy2_alt1", "lf_model_value_easy2_alt1")
    under = _under(rng)
    for _ in range(80):
        try:
            return _inverse_count(rng, seed, ctx, under)
        except ItemError:
            continue
    raise ItemError("no situation served the drawn letter")


def _inverse_count(rng: random.Random, seed: int, ctx, under: int) -> Item:
    d = EZ.INVERSE_EASY[rng.randrange(len(EZ.INVERSE_EASY))] if ctx is None \
        else EZ.INVERSE_EASY[ctx]
    b, m, x = (Q(rng.randint(*d[k])) for k in ("b", "m", "x"))
    if b == m:
        raise ItemError("the fixed amount and the rate must differ")
    total = b + m * x
    stem = d["text"].format(b=numtext(b), m=numtext(m), total=numtext(total))
    key = x
    M_, B_, T_ = numtext(m), numtext(b), numtext(total)
    # the names quote the stem's own numbers: "the fixed amount" is a fee in one
    # situation and a starting height in another
    pool = [Mis("divided the whole total by the rate without first removing the fixed "
                "amount", total / m),
            Mis(f"added {B_} to {T_} instead of subtracting it", (total + b) / m),
            Mis(f"subtracted {B_} but did not divide by {M_}", total - b),
            Mis(f"subtracted {M_} instead of dividing by it", total - b - m),
            Mis(f"solved {T_} = {B_} + {M_}(n {MINUS} 1), as if the first unit came with "
                f"the {B_}", x + 1),
            Mis(f"divided {B_} by {M_} instead of {T_} {MINUS} {B_}", b / m),
            Mis(f"subtracted {B_} twice before dividing by {M_}", (total - 2 * b) / m),
            Mis(f"divided {T_} {MINUS} {B_} by {B_} instead of by {M_}", (total - b) / b),
            Mis(f"divided {T_} by {B_} + {M_}", total / (b + m)),
            Mis(f"subtracted {B_} + {M_} instead of {B_} before dividing by {M_}", x - 1),
            Mis(f"swapped {B_} and {M_}, solving {T_} = {M_} + {B_}n", (total - m) / b)]
    # a count is a whole number, so a slip that does not land on one is left out
    # rather than printed as 7/2 or rounded into a number no route gives
    pool = [mi for mi in pool if mi.value > 0 and mi.value.denominator == 1]
    picked = _spread(key, pool, rng, _plain, under)
    choices, latex, reasons, letter = _options(key, picked, rng, signed=False)
    P = {"kind": "lf_model_value_easy2_alt1", "direction": "inverse",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator],
         "x": [x.numerator, x.denominator], "approx": False, "money": False}
    rationale = (f"{numtext(total)} − {numtext(b)} = {numtext(total - b)}, and "
                 f"{numtext(total - b)} ÷ {M_} = {numtext(key)}.")
    return Item("lin.model_value_easy2_alt1", "solving a linear model for its input", "easy",
                seed, stem, "mcq", ex(key), letter, rationale, choices, reasons, latex,
                params=P)


# ------------------------------------------------- the slope a rule prints

@_fresh
def slope_of_rule_alt1(rng: random.Random, seed: int, *, mode=None, fmt=None) -> Item:
    """lin.slope_of_rule with the key's letter drawn before the slips.

    A draining rate has few slips under it (the sign kept; the rate inverted,
    but only where the answer is not a count of pages or gallons, which 1/7
    would not be) and three over it; a parallel slope's slips are its sign,
    reciprocal and negative reciprocal, which sit under a positive slope. So
    the letter is drawn first and the kind of rule and its numbers are redrawn
    here until they can serve it, which leaves the grid-in share where the
    parent has it.
    """
    mode0 = mode or rng.choice(["parallel", "drain", "drain"])
    if fmt is None and mode0 == "parallel" and rng.random() < 0.6:
        fmt = "spr"
    if (fmt or "mcq") != "mcq":
        return _as(BB.slope_of_rule(rng, seed, mode=mode0, fmt=fmt), "lin.slope_of_rule_alt1",
                   "lf_slope_of_rule_alt1")
    under = _under(rng)
    for _ in range(80):
        try:
            return _rule_mcq(rng, seed, mode or rng.choice(["parallel", "drain", "drain"]),
                             under)
        except ItemError:
            continue
    raise ItemError("no rule served the drawn letter")


def _rule_mcq(rng: random.Random, seed: int, mode: str, under: int) -> Item:
    if mode == "parallel":
        name = rng.choice(BB.NAMES)
        m = Q(rng.choice([rng.randint(2, 9), rng.randint(-9, -2),
                          Q(rng.randint(1, 5), rng.randint(2, 7))]))
        b = Q(rng.choice([rng.randint(-12, -1), rng.randint(1, 12)]))
        if m == b or m == -b:
            raise ItemError("the slope and the constant must be told apart")
        line = rng.choice(["j", "k", "p"])
        stem = (f"{name}(x) = {lin_text(m, b)} For the given function {name}, the graph of "
                f"y = {name}(x) in the xy-plane is parallel to line {line}. What is the "
                f"slope of line {line}?")
        key = m
        pool = [Mis("gave the constant term instead of the slope", b),
                Mis("gave the slope of a perpendicular line", -1 / m),
                Mis("changed the sign of the slope", -m),
                Mis("inverted the slope", 1 / m)]
        P = {"kind": "lf_slope_of_rule_alt1", "mode": mode, "m": BB._frac(m), "b": BB._frac(b)}
        rationale = (f"Parallel lines have the same slope, and y = {lin_text(m, b)} has "
                     f"slope {numtext(m)}.")
    else:
        d = BB.SLOPE_RULE_CTX[rng.randrange(len(BB.SLOPE_RULE_CTX))]
        name = rng.choice(d["names"])
        m = Q(rng.randint(*d["mrange"]))
        b = m * rng.randint(max(2, d["brange"][0] // int(m)), d["brange"][1] // int(m))
        if b <= m:
            raise ItemError("the starting amount must be larger than the rate")
        stem = d["stem"].format(n=name, b=numtext(b), m=numtext(m))
        key = m
        pool = [Mis("kept the negative sign of the coefficient", -m),
                # 1/m pages, or gallons, is no count; milliliters can be a fraction
                Mis("inverted the rate", 1 / m if "how many" not in stem else None),
                Mis("gave the starting amount instead of the rate", b),
                Mis("gave the amount left after one unit of time", b - m),
                Mis("gave the time until the amount runs out", b / m)]
        P = {"kind": "lf_slope_of_rule_alt1", "mode": mode, "m": BB._frac(-m),
             "b": BB._frac(b)}
        rationale = (f"The coefficient of t is {MINUS}{numtext(m)}, so the amount falls by "
                     f"{numtext(m)} each unit of time.")
    picked = _spread(key, pool, rng, _plain, under)
    shown = {mis.value for mis in picked}
    if -key in shown and 1 / key in shown and -1 / key not in shown:
        # -m and 1/m beside m, without -1/m, make m the one option the other two
        # are built from (task 5 review)
        raise ItemError("the key is the centre of its sign and its reciprocal")
    choices, latex, reasons, letter = _options(key, picked, rng)
    return Item("lin.slope_of_rule_alt1", "the slope of a linear rule", "easy", seed, stem,
                "mcq", ex(key), letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------- reading a drawn line

VALUE_FRAMES = [i for i, d in enumerate(G.READ_CTX) if d["ask"] == "value"]


@_fresh
def graph_read_alt1(rng: random.Random, seed: int, *, ctx=None) -> Item:
    """lin.graph_read's value questions, with slips on both sides of the value.

    Only the value questions: the rate and equation stems print no number of
    their own, so every draw of them is an official stem that practice never
    serves, and what the parent really served was these two. A slip within half
    a gridline of the key is the same reading printed twice and is left out, as
    the parent does; so is one 100 times the key or more, which no reader of
    the picture takes for it.
    """
    i = rng.choice(VALUE_FRAMES) if ctx is None else ctx
    d = G.READ_CTX[i]
    if d["ask"] != "value":
        raise ItemError("the sibling serves the value questions only")
    # the hydrogen line has room only for the middle two letters, so the outer
    # two are drawn a little more often to keep each near a quarter
    under = _under(rng, (1.25, 1, 0.8, 1.1))
    m = Q(rng.randint(*d["mrange"]), d.get("mscale", 1))
    b = Q(0) if d.get("proportional") else Q(rng.randint(*d["brange"]))
    x0, x1 = d["x0"], d["x1"]
    pts = [(x0, m * x0 + b), (x1, m * x1 + b)]
    fig = line_graph(pts, d["xlabel"], d["ylabel"])
    ys = [float(pt[1]) for pt in pts]
    ticks = _ticks(min(min(ys), 0.0), max(ys) * 1.1 or 1.0)
    tol = (float(ticks[1] - ticks[0]) if len(ticks) > 1 else (max(ys) or 1.0)) / 2
    lo, hi = d["xrange"]
    x = Q(rng.randrange(lo, hi + 1, d.get("xstep", 1)))
    key = m * x + b
    stem = d["stem"].format(x=numtext(x))
    xt = _ticks(x0, x1)
    step = Q(str(xt[1] - xt[0])) if len(xt) > 1 else Q(1)
    X = numtext(x)
    pool = [Mis(f"read the line at x = {numtext(x - step)} instead of x = {X}",
                m * (x - step) + b if x - step >= x0 else None),
            Mis(f"read the line at x = {numtext(x + step)} instead of x = {X}",
                m * (x + step) + b if x + step <= x1 else None),
            Mis("read the value where the line meets the vertical axis", m * x0 + b),
            Mis(f"read the line at its right end, x = {numtext(x1)}, instead of at "
                f"x = {X}", m * x1 + b),
            Mis("gave the rate rather than the value at that input", m),
            Mis(f"multiplied the value at x = {numtext(x0)} by {numtext(x / x0)}, as if "
                f"the line went through the origin", (m * x0 + b) * x / x0)]
    pool = [mi for mi in pool if mi.value is not None and mi.value > 0
            and abs(float(mi.value) - float(key)) >= tol and Q(1, 100) < mi.value / key < 100]
    picked = _spread(key, pool, rng, _plain, under)
    choices, latex, reasons, letter = _options(key, picked, rng)
    P = {"kind": "lf_graph_read_alt1", "ask": "value", "m": [m.numerator, m.denominator],
         "b": [b.numerator, b.denominator], "x": [x.numerator, x.denominator]}
    rationale = (f"The line has slope {numtext(m)} and passes through "
                 f"(0, {numtext(b)}), so at x = {X} the value is {numtext(key)}.")
    return Item("lin.graph_read_alt1", "reading a value off a graph", "easy", seed, stem,
                "mcq", ex(key), letter, rationale, choices, reasons, latex, figure=fig,
                params=P)
