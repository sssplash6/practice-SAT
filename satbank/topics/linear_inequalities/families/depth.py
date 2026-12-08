"""Difficulty depth for Linear Inequalities (math wave m2, work item D).

Five hard templates and three medium ones. Each hard one is modelled on an
official hard item and asks for more than its parent does in the way the SAT
makes an item hard: one more step, a less direct question, or one insight.

* `ineq.model_system_hard1` (official 3.2): a weight or price cap with decimal
  rates and a "k times as many" condition, in eight new situations.
* `ineq.y_range_from_system_hard1` (official 3.11): the bound on one
  coordinate of a system, where the slope is negative (so the bound on x turns
  round on its way into y), or where two bounds on y squeeze x.
* `ineq.graph_shaded_hard1` (Bluebook t11.m2.10, official 3.11): a shaded
  half-plane whose boundary has a fractional slope, with the options in
  standard form, so the student reads the slope off the grid and reverses the
  relation when the y-term is moved.
* `ineq.interpret_hard1` (official 3.12 and 3.14): what x + 3, or 140(x + 3),
  means in a modelled inequality where one price is given relative to another.
* `ineq.whole_number_bound_hard1` (official 3.3): the least number of uses for
  which a membership with a per-use charge could cost less than paying a price
  that varies; "could" means the dearest price.

The medium ones are new wording for three medium parents, kept to their tier:
`ineq.band_formula_alt1` (official 2.6 and 2.7), `ineq.which_interval_alt1`
(official 2.14) and `ineq.model_one_var_med1` (official 2.9, the payback
shape only).

Nothing here edits an older template, its pools or its helpers. The kit, band
and graph helpers are imported and called as they are; every list a draw picks
from is this file's own, so no older template's rng stream can move.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble
from .bands import _span
from .bluebook_kinds import _strict_reason, _toggle, shaded_svg
from .kit import (FLIP, MINUS, Q, dec, money, num, rel, sent, side, term,
                  text_choices)

__all__ = ["model_system_hard", "y_range_hard", "graph_shaded_hard",
           "interpret_hard", "membership_hard", "band_formula_alt",
           "which_interval_alt", "payback_med"]


def _pick(pool: dict, wrongs, rng: random.Random) -> list:
    """The pool's mistakes in the order they are tried: the caller's, or shuffled."""
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return [pool[w] for w in wrongs]
    keys = list(pool)
    rng.shuffle(keys)
    return [pool[k] for k in keys]


def _usd(v) -> str:
    """$8, $1,250, $3.85: cents only when there are cents."""
    v = Q(v)
    return f"${num(v)}" if v.denominator == 1 else money(v)


def _range(rng: random.Random, spec) -> int:
    """(lo, hi) is inclusive; (lo, stop, step) is a range; a list is a choice."""
    if isinstance(spec, list):
        return rng.choice(spec)
    if len(spec) == 3:
        return rng.randrange(*spec)
    return rng.randint(*spec)


# ------------------------------------------------ ineq.model_system_hard1

KWORD = {2: "twice", 3: "three times", 4: "four times"}

SYSTEM_HARD = {
    "food_bank": dict(
        money=False, per="weight", u="s", v="p", op=">=", capunit="pounds",
        w1=(1400, 2605, 5), w2=(800, 1805, 5), cap=(600, 2420, 20),
        one1="case of soup", pl1="cases of soup", pl2="cases of pasta",
        stem="A food bank is loading a van that can carry no more than {cap} "
             "pounds. Each case of canned soup weighs {w1} pounds, and each "
             "case of pasta weighs {w2} pounds. The food bank wants to load at "
             "least {kword} as many cases of soup as cases of pasta. Which "
             "system of inequalities best represents this situation, where {u} "
             "is the number of cases of soup and {v} is the number of cases of "
             "pasta loaded into the van?"),
    "garden": dict(
        money=False, per="weight", u="m", v="t", op="<=", capunit="pounds",
        w1=(1500, 3005, 5), w2=(1800, 4005, 5), cap=(1500, 5050, 50),
        one1="bag of mulch", pl1="bags of mulch", pl2="bags of topsoil",
        stem="For its spring sale, a garden center will have bags of mulch and "
             "bags of topsoil brought in on one truck, which can carry at most "
             "{cap} pounds. A bag of mulch weighs {w1} pounds and a bag of "
             "topsoil weighs {w2} pounds. The number of bags of mulch can be at "
             "most {kword} the number of bags of topsoil. Let {u} be the number "
             "of bags of mulch and {v} be the number of bags of topsoil, where "
             "{u} and {v} are nonnegative integers. Which of the following "
             "systems of inequalities represents these conditions?"),
    "art": dict(
        money=True, per="price", u="x", v="y", op=">=",
        d1=(3, 11), d2=(1, 5), cap=(80, 405, 5),
        one1="tube of paint", pl1="tubes of paint", pl2="paintbrushes",
        stem="An art teacher can spend no more than ${cap} on tubes of paint "
             "and paintbrushes for a class. Each tube of paint costs ${w1}, and "
             "each paintbrush costs ${w2}. The teacher wants to buy at least "
             "{kword} as many tubes of paint as paintbrushes. If {u} represents "
             "the number of tubes of paint and {v} represents the number of "
             "paintbrushes, which system of inequalities best represents this "
             "situation?"),
    "cafe": dict(
        money=True, per="price", u="c", v="t", op=">=",
        d1=(9, 17), d2=(3, 8), cap=(200, 910, 10),
        one1="bag of coffee beans", pl1="bags of coffee beans",
        pl2="boxes of tea",
        stem="A café owner has a budget of at most ${cap} for an order of bags "
             "of coffee beans and boxes of tea. A bag of coffee beans costs "
             "${w1} and a box of tea costs ${w2}. Because coffee sells faster, "
             "the owner will order at least {kword} as many bags of coffee "
             "beans as boxes of tea. Which of the following systems of "
             "inequalities represents the order, where {u} is the number of "
             "bags of coffee beans and {v} is the number of boxes of tea?"),
    "boat": dict(
        money=False, per="weight", u="b", v="p", op=">=",
        capunit="kilograms",
        w1=(1500, 2505, 5), w2=(1000, 2005, 5), cap=(2000, 8100, 100),
        one1="crate of bananas", pl1="crates of bananas",
        pl2="crates of pineapples",
        stem="A cargo boat can carry a load of at most {cap} kilograms. A "
             "crate of bananas weighs {w1} kilograms, and a crate of pineapples "
             "weighs {w2} kilograms. The shipper requires the number of crates "
             "of bananas to be at least {kword} the number of crates of "
             "pineapples. Let {u} represent the number of crates of bananas and "
             "{v} the number of crates of pineapples on the boat. Which system "
             "of inequalities best represents this situation?"),
    "hike": dict(
        money=False, per="weight", u="e", v="d", op=">=", capunit="ounces",
        w1=(150, 280, 5), w2=(500, 905, 5), cap=(40, 122, 2),
        one1="energy bar", pl1="energy bars", pl2="drink pouches",
        stem="For a day hike, Mateo will pack energy bars and drink pouches "
             "with a combined weight of no more than {cap} ounces. Each energy "
             "bar weighs {w1} ounces, and each drink pouch weighs {w2} ounces. "
             "He wants to pack at least {kword} as many energy bars as drink "
             "pouches. Which system of inequalities represents this situation, "
             "where {u} is the number of energy bars and {v} is the number of "
             "drink pouches Mateo packs?"),
    "library": dict(
        money=True, per="price", u="a", v="h", op="<=",
        d1=(15, 39), d2=(18, 34), cap=(500, 3050, 50),
        one1="audiobook", pl1="audiobooks", pl2="hardcover books",
        stem="A town library has at most ${cap} to spend on new audiobooks and "
             "hardcover books this year. Each audiobook costs ${w1}, and each "
             "hardcover book costs ${w2}. The library will buy no more than "
             "{kword} as many audiobooks as hardcover books. If the library "
             "buys {u} audiobooks and {v} hardcover books, which system of "
             "inequalities describes the possible purchases?"),
    "seed": dict(
        money=True, per="price", u="c", v="s", op="<=",
        d1=(180, 319), d2=(45, 79), cap=(8000, 30500, 500),
        one1="bag of corn seed", pl1="bags of corn seed",
        pl2="bags of soybean seed",
        stem="A farmer will spend no more than ${cap} on bags of corn seed and "
             "bags of soybean seed. A bag of corn seed costs ${w1}, and a bag of "
             "soybean seed costs ${w2}. The farmer plans to buy at most {kword} "
             "as many bags of corn seed as bags of soybean seed. Which of the "
             "following systems of inequalities represents this situation, "
             "where {u} is the number of bags of corn seed and {v} is the "
             "number of bags of soybean seed the farmer buys?"),
}

CENTS = [15, 25, 35, 45, 49, 55, 65, 75, 85, 95, 99]


def model_system_hard(rng: random.Random, seed: int, *, scene=None, k=None,
                      w1=None, w2=None, cap=None, wrongs=None) -> Item:
    """A decimal-rate cap and a k-times-as-many condition (parent:
    model_system, ratio shape; official 3.2)."""
    scene = scene or rng.choice(list(SYSTEM_HARD))
    d = SYSTEM_HARD[scene]
    u, v, op = d["u"], d["v"], d["op"]
    k = int(k or rng.choice([2, 2, 3, 3, 4]))
    if d["money"]:
        w1 = Q(w1) if w1 is not None else Q(100 * _range(rng, d["d1"])
                                            + rng.choice(CENTS), 100)
        w2 = Q(w2) if w2 is not None else Q(100 * _range(rng, d["d2"])
                                            + rng.choice(CENTS), 100)
    else:
        w1 = Q(w1) if w1 is not None else Q(_range(rng, d["w1"]), 100)
        w2 = Q(w2) if w2 is not None else Q(_range(rng, d["w2"]), 100)
    cap = Q(cap if cap is not None else _range(rng, d["cap"]))
    if w1 == w2 or k * w1 == w2:
        raise ItemError("equal rates collapse two of the readings")
    # the cheapest load that meets the condition with one of the second kind
    # has to fit, so the situation is not empty in practice
    if (k * w1 + w2) * (2 if op == ">=" else 1) > cap:
        raise ItemError("the cap leaves almost no load that meets the condition")
    if w1.denominator == 1 or w2.denominator == 1:
        raise ItemError("a whole-number rate hides the decimal step")
    first = side([(w1, u), (w2, v)], decimal=True)
    doubled = side([(k * w1, u), (w2, v)], decimal=True)
    cap_txt = num(cap)
    row1 = rel(first, "<=", cap_txt)
    row2 = rel(u, op, term(k, v))
    other = rel(term(k, u), op, v)
    least = "at least" if op == ">=" else "at most"
    most = "at most" if op == ">=" else "at least"
    key = f"{row1}, {row2}"
    limit = _usd(cap) if d["money"] else f"{cap_txt} {d['capunit']}"
    pool = {
        "other": Mis(f"put the {k} on the wrong variable, so the condition "
                     f"reads as {least} 1/{k} as many {d['pl1']} as "
                     f"{d['pl2']}", f"{row1}, {other}"),
        "times_rate": Mis(f"multiplied the {d['per']} of one {d['one1']} by "
                          f"{k} instead of the number of {d['pl1']}",
                          f"{rel(doubled, '<=', cap_txt)}, {row2}"),
        "times_both": Mis(f"multiplied the {d['per']} of one {d['one1']} by "
                          f"{k} and put the {k} on the wrong variable",
                          f"{rel(doubled, '<=', cap_txt)}, {other}"),
        "cap_flip": Mis(f"read the limit of {limit} as an amount that has to "
                        f"be reached", f"{rel(first, '>=', cap_txt)}, {row2}"),
        "ratio_flip": Mis(f"reversed the condition, writing {most} "
                          f"{KWORD[k]} as many instead of {least} {KWORD[k]} "
                          f"as many",
                          f"{row1}, {rel(u, FLIP[op], term(k, v))}"),
    }
    stem = sent(d["stem"].format(cap=cap_txt, w1=dec(w1), w2=dec(w2),
                                 kword=KWORD[k], u=u, v=v))
    P = {"kind": "ineq_model_system_hard1", "scene": scene, "u": u, "v": v,
         "w1": [w1.numerator, w1.denominator],
         "w2": [w2.numerator, w2.denominator], "k": k, "cap": float(cap),
         "ratio_op": op}
    total = "cost" if d["money"] else "weight"
    rationale = (f"The total {total} is {first}, and it cannot be more than "
                 f"{limit}, so {row1}. {least.capitalize()} {KWORD[k]} as "
                 f"many {d['pl1']} as {d['pl2']} means the number of "
                 f"{d['pl1']} is {least} {k} times the number of {d['pl2']}, "
                 f"so {row2}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.model_system_hard1", "modelling a system of constraints",
                "hard", seed, stem, "mcq", E(0), letter, rationale, ch, wh,
                list(ch), params=P)


# ------------------------------------------- ineq.y_range_from_system_hard1

Y_ASK = {
    "y": ["Which of the following consists of the y-coordinates of all the "
          "points that satisfy the given system of inequalities?",
          "Which inequality describes all the possible values of y for the "
          "points (x, y) that are solutions to the system shown?",
          "The point (x, y) is a solution to the system of inequalities "
          "shown. Which of the following gives every possible value of y?"],
    "x": ["Which of the following consists of the x-coordinates of all the "
          "points that satisfy the given system of inequalities?",
          "For which values of x does the system shown have at least one "
          "solution (x, y)?",
          "The point (x, y) is a solution to the system of inequalities "
          "shown. Which of the following gives every possible value of x?"],
}


def _neg(rng, kw):
    """y against a falling line, x bounded on the side that pushes y the same
    way: the bound on x turns round on its way into y."""
    m = Q(kw.get("m") or rng.randint(2, 6))
    c = Q(kw.get("c") if kw.get("c") is not None else
          rng.choice([i for i in range(-12, 13) if i]))
    n_ = Q(kw.get("n") or rng.randint(2, 5))
    t = Q(kw.get("t") if kw.get("t") is not None else rng.randint(-15, 25))
    side_ = kw.get("side") or rng.choice(["below", "above"])
    xb = t / n_
    K = -m * xb + c
    op = "<" if side_ == "below" else ">"
    xop = ">" if side_ == "below" else "<"
    if xb == 0 or K == 0 or K == xb or t == 0:
        raise ItemError("a zero bound collapses the distractors")
    if xb.denominator != 1 and K.denominator != 1:
        raise ItemError("keep at most one fractional bound")
    row1 = rel("y", op, side([(-m, "x")], c))
    row2 = rel(term(n_, "x"), xop, num(t))
    key = rel("y", op, num(K))
    pool = {
        "x_bound": Mis("reported the bound on x rather than the bound on y",
                       rel("y", op, num(xb))),
        "turned": Mis(f"carried the bound on x into y without turning it "
                      f"round, although the slope, {num(-m)}, is negative",
                      rel("y", FLIP[op], num(K))),
        "no_coef": Mis("added the constant to the bound on x without "
                       "multiplying by the coefficient of x",
                       rel("y", op, num(xb + c))),
        "printed": Mis(f"used the number the second inequality prints, "
                       f"{num(t)}, instead of the bound it gives for x",
                       rel("y", op, num(-m * t + c))),
        "no_const": Mis("multiplied the bound on x by the slope but left the "
                        "constant out", rel("y", op, num(-m * xb))),
        "slope_sign": Mis("dropped the negative sign of the slope",
                          rel("y", op, num(m * xb + c))),
    }
    side_word = "greater" if xop == ">" else "less"
    rationale = (f"{row2} gives x {('>' if xop == '>' else '<')} {num(xb)}. "
                 f"The slope of {side([(-m, 'x')], c)} is negative, so as x "
                 f"gets {side_word} than {num(xb)}, {side([(-m, 'x')], c)} gets "
                 f"{'less' if xop == '>' else 'greater'} than "
                 f"{num(-m)}({num(xb)}) {'+' if c > 0 else MINUS} "
                 f"{num(abs(c))} = {num(K)}. y is "
                 f"{'below' if op == '<' else 'above'} that line, so {key}.")
    P = {"m": float(m), "c": float(c), "n": float(n_), "t": float(t),
         "side": side_}
    return [row1, row2], key, pool, rationale, P, "y"


def _squeeze(rng, kw):
    """y above one line and below another: such a point exists exactly where
    the lower line is under the upper one."""
    a = Q(kw.get("a") if kw.get("a") is not None else
          rng.choice([i for i in range(-5, 6) if i]))
    c = Q(kw.get("c") if kw.get("c") is not None else
          rng.choice([i for i in range(-5, 6) if i]))
    X = Q(kw.get("X") if kw.get("X") is not None else
          rng.choice([i for i in range(-8, 9) if i]))
    b = Q(kw.get("b") if kw.get("b") is not None else
          rng.choice([i for i in range(-9, 10) if i]))
    if a == c:
        raise ItemError("parallel lines leave no single crossing")
    d = b + X * (a - c)
    if d == 0 or abs(d) > 30 or d == b:
        raise ItemError("the second intercept has to be printable and nonzero")
    order = kw.get("order") or rng.choice(["low_first", "up_first"])
    low = rel("y", ">", side([(a, "x")], b))
    up = rel("y", "<", side([(c, "x")], d))
    rows = [low, up] if order == "low_first" else [up, low]
    op = "<" if a > c else ">"
    key = rel("x", op, num(X))
    pool = {
        "direction": Mis((f"divided by {num(a - c)} without reversing the "
                          f"inequality") if a < c else
                         "reversed the inequality although the number divided "
                         "by was positive", rel("x", FLIP[op], num(X))),
        "const_sign": Mis("added the two constants instead of subtracting "
                          "them", rel("x", op, num((d + b) / (a - c)))),
        "slope_sign": Mis(_added_coefs(a + c, op),
                          rel("x", op, num((d - b) / (a + c))) if a + c else
                          None),
        "corner_y": Mis("gave the y-coordinate of the point where the two "
                        "boundary lines cross instead of its x-coordinate",
                        rel("x", op, num(a * X + b))),
    }
    pool = {k_: m_ for k_, m_ in pool.items() if m_.value is not None}
    rationale = (f"A point satisfies both rows exactly when y is above "
                 f"{side([(a, 'x')], b)} and below {side([(c, 'x')], d)}, which "
                 f"is possible only where {side([(a, 'x')], b)} < "
                 f"{side([(c, 'x')], d)}. That is {term(a - c, 'x')} < "
                 f"{num(d - b)}, and "
                 + ("dividing by a negative number reverses the inequality"
                    if a < c else "dividing by a positive number keeps it")
                 + f", so {key}.")
    P = {"a": float(a), "b": float(b), "c": float(c), "d": float(d),
         "order": order}
    return rows, key, pool, rationale, P, "x"


def _added_coefs(total, op: str) -> str:
    """The name for x op (d - b)/(a + c): the coefficients added, and then the
    relation the student would print after dividing by that sum. Dividing by a
    sum whose sign differs from a - c takes a second slip to keep the printed
    direction, and the name says which."""
    head = "added the two coefficients of x instead of subtracting them"
    if not total:
        return head
    keeps = (op == "<") == (total > 0)
    if keeps:
        return head
    if total < 0:
        return (f"{head}, then divided by {num(total)} without reversing the "
                f"inequality")
    return (f"{head}, then reversed the inequality although {num(total)} is "
            f"positive")


def y_range_hard(rng: random.Random, seed: int, *, shape=None, frame=None,
                 wrongs=None, **kw) -> Item:
    """The bound one coordinate of a system's solutions obeys (parent:
    y_range_from_system; official 3.11)."""
    shape = shape or rng.choice(["neg", "squeeze"])
    rows, key, pool, rationale, P, var = {"neg": _neg, "squeeze": _squeeze}[
        shape](rng, kw)
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    asks = Y_ASK[var]
    ask = asks[frame if frame is not None else rng.randrange(len(asks))]
    stem = sent("\n".join(rows) + "\n" + ask)
    P.update({"kind": "ineq_y_range_hard1", "shape": shape, "ask": var})
    return Item("ineq.y_range_from_system_hard1", "reading a bound out of a "
                "system", "hard", seed, stem, "mcq", E(0), letter, rationale,
                ch, wh, list(ch), params=P)


# ------------------------------------------------- ineq.graph_shaded_hard1

GRAPH_ASK = [
    "Which of the following inequalities has the shaded region in the graph "
    "as its set of solutions?",
    "The graph shows the solutions (x, y) to an inequality as a shaded region "
    "in the xy-plane. Which of the following could be that inequality?",
    "All the solutions to an inequality are shown as the shaded region in the "
    "xy-plane. Which inequality is it?",
]


def _standard(slope: Q, b: Q, op: str) -> tuple:
    """y op slope·x + b rewritten as Ax + By op' C, integers, A > 0."""
    t = slope.denominator
    A, B, C = slope.numerator, -t, -t * b
    out = FLIP[op]                       # moving ty to the right: ty ≥ … is … ≤ −ty
    if A < 0:
        A, B, C, out = -A, -B, -C, FLIP[out]
    g = math.gcd(math.gcd(abs(A), abs(B)), abs(int(C)))
    if g > 1:
        A, B, C = A // g, B // g, Q(C) / g
    return A, B, Q(C), out


def _std_text(slope: Q, b: Q, op: str) -> str:
    A, B, C, out = _standard(slope, b, op)
    return rel(side([(A, "x"), (B, "y")]), out, num(C))


def graph_shaded_hard(rng: random.Random, seed: int, *, p=None, q=None, b=None,
                      op=None, frame=None, wrongs=None) -> Item:
    """The shaded half-plane of a fractional-slope boundary, the options in
    standard form (parent: graph_shaded, slanted shape)."""
    q = int(q or rng.choice([2, 3, 3, 4]))
    p = int(p if p is not None else rng.choice([-3, -2, -1, 1, 2, 3]))
    if math.gcd(abs(p), q) != 1:
        raise ItemError("the slope has to be in lowest terms")
    b = Q(b if b is not None else rng.choice([i for i in range(-6, 7) if i]))
    op = op or rng.choice(["<", "<=", ">", ">="])
    m = Q(p, q)
    # two lattice points either side of the y-axis, so the slope can be read
    if not (abs(b + p) <= 9 and abs(b - p) <= 9):
        raise ItemError("the lattice points that show the slope leave the grid")
    if abs(m) == abs(b):
        raise ItemError("the slope and the intercept have to be told apart")
    key = _std_text(m, b, op)
    lifted = _standard(m, b, op)
    pool = {
        "flip": Mis("multiplied through by a negative number without reversing "
                    "the inequality" if p > 0 else
                    "read the shaded side the wrong way round",
                    rel(side([(lifted[0], "x"), (lifted[1], "y")]),
                        FLIP[lifted[3]], num(lifted[2]))),
        "recip": Mis("read the slope as run over rise instead of rise over run",
                     _std_text(Q(q, p), b, op)),
        "slope_sign": Mis("read the slope with the wrong sign",
                          _std_text(-m, b, op)),
        "strict": Mis(_strict_reason(op), _std_text(m, b, _toggle(op))),
        "icpt_sign": Mis("read the y-intercept with the wrong sign",
                         _std_text(m, -b, op)),
    }
    figure = shaded_svg(-10, 10, -10, 10, 1, 2, ("s", m, b), op)
    ask = GRAPH_ASK[frame if frame is not None else rng.randrange(len(GRAPH_ASK))]
    side_word = "above" if op in (">", ">=") else "below"
    style = ("dashed, so the line itself is not included" if op in ("<", ">")
             else "solid, so the line itself is included")
    slope_txt = num(m)
    rationale = (f"The boundary crosses the y-axis at (0, {num(b)}) and passes "
                 f"through ({q}, {num(b + p)}), so its slope is {slope_txt} and "
                 f"it is y = {side([(m, 'x')], b)}. The shading is {side_word} "
                 f"the line, which is {style}, so the region is "
                 f"{rel('y', op, side([(m, 'x')], b))}. Multiplying by {q} and "
                 f"collecting x and y on one side gives {key}.")
    P = {"kind": "ineq_graph_shaded_hard1", "p": p, "q": q, "b": float(b),
         "op": op}
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.graph_shaded_hard1", "reading an inequality off a graph",
                "hard", seed, sent(ask), "mcq", E(0), letter, rationale, ch, wh,
                list(ch), figure=figure, params=P)


# ---------------------------------------------------- ineq.interpret_hard1

# Each scene: two groups, one of which is measured relative to the other
# ("extra" = plain ± g). Counts n1 (extra) and n2 (plain). The option phrases
# all follow one pattern, so a reader can tell what each one claims.
INTERP_HARD = {
    "theater": dict(
        var="x", unit="dollars", qty="price", tqty="amount", sign=1,
        n1=(80, 300, 5), n2=(40, 250, 5), g=(2, 8), x0=(6, 15), step=50,
        op=">=", order="extra",
        root1="adult", root2="student",
        sg1="adult ticket", sg2="student ticket",
        tot1="earned from the {n} adult tickets",
        tot2="earned from the {n} student tickets",
        all="earned from all the tickets",
        count1="The number of adult tickets sold",
        count2="The number of student tickets sold",
        stem="A community theater sold {n1} adult tickets and {n2} student "
             "tickets for a play. Each adult ticket cost ${g} more than each "
             "student ticket, and the theater earned at least ${total} from "
             "these tickets. The inequality {shown} represents this situation, "
             "where {var} is the price, in dollars, of one student ticket. "
             "Which of the following is the best interpretation of {piece} in "
             "this context?"),
    "truck": dict(
        var="w", unit="pounds", qty="weight", tqty="weight", sign=1,
        n1=(8, 30), n2=(15, 60), g=(5, 25), x0=(10, 30), step=10,
        op="<=", order="extra",
        root1="large", root2="small",
        sg1="large box", sg2="small box",
        tot1="of the {n} large boxes", tot2="of the {n} small boxes",
        all="of all the boxes on the truck",
        count1="The number of large boxes on the truck",
        count2="The number of small boxes on the truck",
        stem="A delivery truck will carry {n1} large boxes and {n2} small "
             "boxes. Each large box weighs {g} pounds more than each small box, "
             "and the boxes can weigh at most {total} pounds in all. The "
             "inequality {shown} represents this situation, where {var} is the "
             "weight, in pounds, of one small box. What is the best "
             "interpretation of {piece} in this context?"),
    "bakery": dict(
        var="c", unit="dollars", qty="price", tqty="cost", sign=-1,
        n1=(6, 30), n2=(4, 20), g=(3, 9), x0=(18, 40), step=10,
        op="<=", order="plain",
        root1="pie", root2="cake",
        sg1="pie", sg2="cake",
        tot1="of the {n} pies", tot2="of the {n} cakes",
        all="of the whole order",
        count1="The number of pies in the order",
        count2="The number of cakes in the order",
        stem="A caterer's order of {n2} cakes and {n1} pies must cost no more "
             "than ${total}. Each pie costs ${g} less than each cake. If {var} "
             "is the price, in dollars, of one cake, the inequality {shown} "
             "represents this situation. Which of the following is the best "
             "interpretation of {piece} in this context?"),
    "electrician": dict(
        var="r", unit="dollars", qty="pay", tqty="pay", sign=1,
        n1=(6, 24), n2=(30, 90), g=(4, 15), x0=(28, 45), step=20,
        op=">=", order="plain",
        root1="weekend", root2="weekday",
        sg1="weekend hour", sg2="weekday hour",
        tot1="for the {n} weekend hours", tot2="for the {n} weekday hours",
        all="for all the hours worked last month",
        count1="The number of weekend hours worked",
        count2="The number of weekday hours worked",
        stem="Last month an electrician worked {n2} weekday hours and {n1} "
             "weekend hours and earned at least ${total} for these hours. The "
             "electrician's hourly pay on weekends is ${g} more than on "
             "weekdays. The inequality {shown} represents this situation, where "
             "{var} is the electrician's hourly pay, in dollars, on weekdays. "
             "Which of the following is the best interpretation of {piece} in "
             "this context?"),
    "runner": dict(
        var="d", unit="miles", qty="length", tqty="distance", sign=1,
        n1=(4, 10), n2=(6, 16), g=(2, 7), x0=(3, 6), step=5,
        op=">=", order="extra",
        root1="long", root2="short",
        sg1="long run", sg2="short run",
        tot1="of the {n} long runs", tot2="of the {n} short runs",
        all="of all the runs in the plan",
        count1="The number of long runs in the plan",
        count2="The number of short runs in the plan",
        stem="A runner's plan for one month has {n1} long runs and {n2} short "
             "runs and covers at least {total} miles in all. Each long run is "
             "{g} miles longer than each short run. The inequality {shown} "
             "represents this plan, where {var} is the length, in miles, of one "
             "short run. Which of the following is the best interpretation of "
             "{piece} in this context?"),
    "farm": dict(
        var="p", unit="dollars", qty="price", tqty="amount", sign=1,
        n1=(20, 90), n2=(40, 160), g=(2, 4), x0=(2, 4), step=10,
        op=">=", order="extra",
        root1="cherries", root2="peaches",
        sg1="pound of cherries", sg2="pound of peaches",
        tot1="the stand took in for the {n} pounds of cherries",
        tot2="the stand took in for the {n} pounds of peaches",
        all="the stand took in for all the fruit",
        count1="The number of pounds of cherries sold",
        count2="The number of pounds of peaches sold",
        stem="On Saturday a farm stand sold {n1} pounds of cherries and {n2} "
             "pounds of peaches and took in at least ${total} for this fruit. "
             "A pound of cherries cost ${g} more than a pound of peaches. The "
             "inequality {shown} represents this situation, where {var} is the "
             "price, in dollars, of one pound of peaches. What is the best "
             "interpretation of {piece} in this context?"),
    "cleaning": dict(
        var="t", unit="hours", qty="time", tqty="time", sign=1,
        n1=(3, 12), n2=(5, 20), g=(2, 3), x0=(2, 4), step=5,
        op="<=", order="plain",
        root1="deep", root2="standard",
        sg1="deep cleaning", sg2="standard cleaning",
        tot1="spent on the {n} deep cleanings",
        tot2="spent on the {n} standard cleanings",
        all="spent on all the cleanings this week",
        count1="The number of deep cleanings booked",
        count2="The number of standard cleanings booked",
        stem="This week a cleaning crew has booked {n2} standard cleanings and "
             "{n1} deep cleanings, and it has at most {total} hours of work "
             "time. A deep cleaning takes {g} hours longer than a standard "
             "cleaning. The inequality {shown} represents this situation, where "
             "{var} is the time, in hours, of one standard cleaning. Which of "
             "the following is the best interpretation of {piece} in this "
             "context?"),
}


def _phrases(d: dict, n1, n2) -> dict:
    """What each option claims a piece is, in this scene's own words."""
    u, qty, tqty = d["unit"], d["qty"], d["tqty"]
    one = "for one" if d["qty"] == "pay" else "of one"
    return {
        "unit1": f"The {qty}, in {u}, {one} {d['sg1']}",
        "unit2": f"The {qty}, in {u}, {one} {d['sg2']}",
        "total1": f"The total {tqty}, in {u}, {d['tot1'].format(n=num(n1))}",
        "total2": f"The total {tqty}, in {u}, {d['tot2'].format(n=num(n2))}",
        "all": f"The total {tqty}, in {u}, {d['all']}",
        "count1": d["count1"],
        "count2": d["count2"],
        "gap": (f"The difference, in {u}, between the {qty} {one} "
                f"{d['sg1']} and the {qty} {one} {d['sg2']}"),
    }


def interpret_hard(rng: random.Random, seed: int, *, scene=None, piece=None,
                   n1=None, n2=None, g=None, total=None, wrongs=None) -> Item:
    """What a piece of a two-group inequality means, where one group's rate
    is the other's plus or minus a gap (parent: interpret, term shape)."""
    scene = scene or rng.choice(list(INTERP_HARD))
    d = INTERP_HARD[scene]
    var, sign = d["var"], d["sign"]
    n1 = Q(n1 or _range(rng, d["n1"]))
    n2 = Q(n2 or _range(rng, d["n2"]))
    g = Q(g or _range(rng, d["g"]))
    x0 = Q(_range(rng, d["x0"]))
    if n1 == n2 or g in (n1, n2):
        raise ItemError("two equal numbers make the pieces hard to tell apart")
    if sign < 0 and x0 <= g + 1:
        raise ItemError("the cheaper item has to cost something")
    step = d["step"]
    if total is None:
        exact = n1 * (x0 + sign * g) + n2 * x0
        total = Q(int(exact) // step * step) if d["op"] == ">=" else \
            Q(-(-int(exact) // step) * step)
    total = Q(total)
    if total <= 0:
        raise ItemError("the total has to be positive")
    pm = "+" if sign > 0 else MINUS
    unit_piece = f"{var} {pm} {num(g)}"
    total_piece = f"{num(n1)}({unit_piece})"
    plain_piece = term(n2, var)
    lhs = (f"{total_piece} + {plain_piece}" if d["order"] == "extra"
           else f"{plain_piece} + {total_piece}")
    shown = rel(lhs, d["op"], num(total))
    piece = piece or rng.choice(["unit", "unit", "total", "total", "plain"])
    ph = _phrases(d, n1, n2)
    one = "for one" if d["qty"] == "pay" else "of one"
    more = "more" if sign > 0 else "less"
    if piece == "unit":
        printed, key = unit_piece, ph["unit1"]
        pool = {
            "plain_unit": Mis(f"read {unit_piece} as {var} alone, the "
                              f"{d['qty']} {one} {d['sg2']}", ph["unit2"]),
            "unit_total": Mis(f"read the {d['qty']} {one} {d['sg1']} as the "
                              f"total for all {num(n1)} of them", ph["total1"]),
            "gap": Mis(f"read {unit_piece} as the difference of {num(g)} "
                       f"{d['unit']} between the two groups", ph["gap"]),
            "count": Mis(f"read {unit_piece} as a number of items rather than "
                         f"a {d['qty']}", ph["count1"]),
        }
        why = (f"{var} is the {d['qty']} {one} {d['sg2']}, and each "
               f"{d['sg1']} is {num(g)} {d['unit']} {more}, so {unit_piece} is "
               f"the {d['qty']} {one} {d['sg1']}.")
    elif piece == "total":
        printed, key = total_piece, ph["total1"]
        pool = {
            "unit": Mis(f"read {total_piece} as the {d['qty']} {one} "
                        f"{d['sg1']} rather than that {d['qty']} times the "
                        f"number of them", ph["unit1"]),
            "other": Mis("attached the term to the other group", ph["total2"]),
            "whole": Mis("read the whole left side rather than the one term "
                         "asked about", ph["all"]),
            "count": Mis(f"read {total_piece} as a number of items rather than "
                         f"an amount in {d['unit']}", ph["count1"]),
        }
        why = (f"{unit_piece} is the {d['qty']} {one} {d['sg1']}, and there "
               f"are {num(n1)} of them, so {total_piece} is the total for all "
               f"{num(n1)}.")
    else:
        printed, key = plain_piece, ph["total2"]
        pool = {
            "unit": Mis(f"read {plain_piece} as the {d['qty']} {one} "
                        f"{d['sg2']} rather than that {d['qty']} times the "
                        f"number of them", ph["unit2"]),
            "other": Mis("attached the term to the other group", ph["total1"]),
            "whole": Mis("read the whole left side rather than the one term "
                         "asked about", ph["all"]),
            "count": Mis(f"read {plain_piece} as a number of items rather than "
                         f"an amount in {d['unit']}", ph["count2"]),
        }
        why = (f"{var} is the {d['qty']} {one} {d['sg2']}, and there are "
               f"{num(n2)} of them, so {plain_piece} is the total for all "
               f"{num(n2)}.")
    stem = sent(d["stem"].format(n1=num(n1), n2=num(n2), g=num(g),
                                 total=num(total), shown=shown, var=var,
                                 piece=printed))
    P = {"kind": "ineq_interpret_hard1", "scene": scene, "piece": piece,
         "n1": int(n1), "n2": int(n2), "g": int(g), "sign": sign,
         "var": var, "root1": d["root1"], "root2": d["root2"],
         "unit": d["unit"], "qty": d["qty"], "tqty": d["tqty"],
         "sg1": d["sg1"], "sg2": d["sg2"], "tot1": d["tot1"], "tot2": d["tot2"]}
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.interpret_hard1", "reading a modelled inequality back "
                "into words", "hard", seed, stem, "mcq", E(0), letter, why, ch,
                wh, list(ch), params=P)


# ------------------------------------------- ineq.whole_number_bound_hard1

# Five dollar amounts in every stem, always in this order: the fee, the
# member's charge per use, then the three prices without the membership.
MEMBER_SCENES = {
    "pool": dict(
        deal="membership",
        fee=(40, 155, 5), a=[Q(1), Q(3, 2), Q(2)], hi=(10, 17), step=[1, 2],
        scale=Q(1, 2), cents=True, unit="visits",
        stem="A city pool sells a summer membership for {fee}. Members also "
             "pay {a} for each visit, while nonmembers pay {p1}, {p2}, or {p3} "
             "per visit, depending on the day. What is the least number of "
             "visits for which a summer membership could cost less than "
             "paying as a nonmember?"),
    "yoga": dict(
        deal="plan",
        fee=(20, 65, 5), a=[Q(2), Q(3), Q(4), Q(5)], hi=(12, 20), step=[2, 3],
        scale=Q(1), cents=False, unit="classes",
        stem="A yoga studio offers a monthly plan that costs {fee} plus {a} "
             "per class. Without the plan, a class costs {p1}, {p2}, or {p3}, "
             "depending on its length. For what minimum number of classes in "
             "a month could the monthly plan cost less than paying for each "
             "class without it?"),
    "carshare": dict(
        deal="membership",
        fee=(50, 160, 10), a=[Q(5), Q(6), Q(7), Q(8)], hi=(11, 16),
        step=[1, 2], scale=Q(1), cents=False, unit="hours",
        stem="A car-sharing service charges members an annual fee of {fee} "
             "and {a} per hour of driving. Nonmembers pay {p1}, {p2}, or {p3} "
             "per hour, depending on the type of car. What is the least whole "
             "number of hours of driving in a year for which a membership "
             "could cost less than driving as a nonmember?"),
    "bikeshare": dict(
        deal="pass",
        fee=(60, 155, 5), a=[Q(1, 2), Q(1), Q(5, 4)], hi=(12, 20),
        step=[1, 2], scale=Q(1, 4), cents=True, unit="rides",
        stem="With a bike-share program's annual pass, which costs {fee}, "
             "each ride costs {a}. Riders without the pass pay {p1}, {p2}, or "
             "{p3} per ride, depending on the type of bike. What is the "
             "minimum number of rides in a year for which the annual pass "
             "could cost less than paying for every ride without it?"),
    "museum": dict(
        deal="membership",
        fee=(50, 125, 5), a=[Q(3), Q(4), Q(5)], hi=(12, 20), step=[2, 3],
        scale=Q(1), cents=False, unit="special exhibitions",
        stem="An art museum's annual membership costs {fee}, and members pay "
             "{a} to enter each special exhibition. Visitors without a "
             "membership pay {p1}, {p2}, or {p3} per special exhibition, "
             "depending on the exhibition. What is the least number of special "
             "exhibitions in a year for which a membership could cost less "
             "than paying for each exhibition without one?"),
    "range": dict(
        deal="season card",
        fee=(25, 80, 5), a=[Q(4), Q(5), Q(6)], hi=(10, 15), step=[2],
        scale=Q(1), cents=False, unit="buckets",
        stem="A driving range sells a season card for {fee} that lowers the "
             "price of a bucket of golf balls to {a}. Without the card, a "
             "bucket costs {p1}, {p2}, or {p3}, depending on its size. What is "
             "the smallest number of buckets for which buying the season card "
             "could cost less than buying every bucket without it?"),
}


def _least_over(fee, rate) -> int:
    """The least whole n with fee < rate·n: one past fee/rate, rounded down."""
    return math.floor(fee / rate) + 1


def membership_hard(rng: random.Random, seed: int, *, scene=None, fee=None,
                    a=None, prices=None, wrongs=None) -> Item:
    """fee + a·n < (dearest price)·n, least whole n (parent:
    whole_number_bound, transit scene; official 3.3)."""
    scene = scene or rng.choice(list(MEMBER_SCENES))
    d = MEMBER_SCENES[scene]
    fee = Q(fee if fee is not None else _range(rng, d["fee"]))
    a = Q(a if a is not None else rng.choice(d["a"]))
    if prices is None:
        hi = Q(_range(rng, d["hi"])) * d["scale"]
        st = Q(rng.choice(d["step"])) * d["scale"]
        prices = [hi - 2 * st, hi - st, hi]
    prices = sorted(Q(v) for v in prices)
    lo, mid, hi = prices
    if lo <= a or len(set(prices)) != 3:
        raise ItemError("every price without the membership has to beat the "
                        "member's charge")
    key = _least_over(fee, hi - a)
    edge = fee / (hi - a)
    if not 4 <= key <= 90:
        raise ItemError("the count has to be a sensible whole number")
    deal = d["deal"]
    show = money if d["cents"] else _usd
    pool = {
        "cheapest": Mis(f"compared the {deal} with the cheapest price, "
                        f"which gives the number for which it must cost less, "
                        f"not could", E(_least_over(fee, lo - a))),
        "middle": Mis(f"compared the {deal} with the middle price rather "
                      f"than the highest", E(_least_over(fee, mid - a))),
        "no_rate": Mis(f"left out the {show(a)} still paid for each one with "
                       f"the {deal}", E(_least_over(fee, hi))),
        "below": Mis("counted the break-even number, where the two costs are "
                     "equal" if edge.denominator == 1 else
                     "rounded the quotient down instead of up",
                     E(math.floor(edge))),
        "added": Mis(f"added the {show(a)} paid with the {deal} to the price "
                     f"instead of subtracting it", E(_least_over(fee, hi + a))),
        "cheapest_down": Mis(f"compared the {deal} with the cheapest price "
                             f"and also rounded the quotient down",
                             E(math.floor(fee / (lo - a)))),
    }
    if wrongs is not None:
        picked = _pick(pool, wrongs, rng)
    else:
        # the options are printed in ascending order, so where the key lands is
        # how many of the three named mistakes come out above it; draw that
        # number first, then the mistakes from each side
        seen, above, below = {key}, [], []
        for name in pool:
            v = int(float(pool[name].value))
            if v in seen or v <= 0:
                continue
            seen.add(v)
            (above if v > key else below).append(pool[name])
        options = [j for j in range(4) if j <= len(above) and 3 - j <= len(below)]
        if not options:
            raise ItemError("too few distinct named mistakes")
        j = rng.choice(options)
        rng.shuffle(above)
        rng.shuffle(below)
        picked = above[:j] + below[:3 - j]
    ch, tex, wh, letter = assemble(E(key), picked, rng, signed=True,
                                   fillers="shift", named_only=True)
    if len(set(ch)) != 4:
        raise ItemError("two options print the same way")
    show = money if d["cents"] else _usd
    stem = sent(d["stem"].format(fee=_usd(fee), a=show(a), p1=show(lo),
                                 p2=show(mid), p3=show(hi)))
    unit = d["unit"]
    rationale = (f"The {deal} could cost less only if it beats the highest "
                 f"price, {show(hi)}. With n {unit}, that is {num(fee)} + "
                 f"{term(a, 'n', decimal=True)} < {dec(hi)}n, so {dec(hi - a)}n > {num(fee)} and "
                 f"n > {dec(edge)}. The least whole number that works is "
                 f"{key}.")
    P = {"kind": "ineq_membership_hard1", "scene": scene,
         "fee": [fee.numerator, fee.denominator],
         "a": [a.numerator, a.denominator],
         "prices": [[v.numerator, v.denominator] for v in prices]}
    return Item("ineq.whole_number_bound_hard1", "a whole-number bound", "hard",
                seed, stem, "mcq", E(key), letter, rationale, ch, wh, tex,
                params=P)


# ------------------------------------------------- ineq.band_formula_alt1

FORMULA_ALT = {
    "tank": dict(
        var="w", op="<", decimal=False, word="water already in the tank",
        off=(50, 410, 10), lo=(2, 8), gap=(1, 4), mult=(10, 65, 5),
        stem="A tank already holds {off} gallons of water. A hose then adds "
             "water at a rate of more than {lo} but less than {hi} gallons per "
             "minute for {mult} minutes. Which inequality represents all "
             "possible amounts of water {var}, in gallons, in the tank at the "
             "end of the {mult} minutes?"),
    "savings": dict(
        var="s", op="<=", decimal=False, word="starting balance",
        off=(100, 525, 25), lo=(20, 65, 5), gap=(10, 45, 5), mult=(8, 26),
        stem="{who} has ${off} in a savings account and plans to deposit at "
             "least ${lo} and at most ${hi} each week for the next {mult} "
             "weeks, without taking any money out. Which inequality gives all "
             "possible amounts {var}, in dollars, in the account after the "
             "{mult} weeks?"),
    "sunflower": dict(
        var="h", op="<", decimal=False, word="starting height",
        off=(8, 31), lo=(2, 3), gap=(1, 2), mult=(20, 61),
        stem="When it is planted outdoors, a sunflower seedling is {off} "
             "centimeters tall. Over the next {mult} days, it grows more than "
             "{lo} centimeters but less than {hi} centimeters each day. Which "
             "of the following inequalities represents all possible heights "
             "{var}, in centimeters, of the sunflower at the end of the {mult} "
             "days?"),
    "hike": dict(
        var="e", op="<=", decimal=False, word="starting elevation",
        off=(800, 3100, 100), lo=(500, 950, 50), gap=(100, 450, 50),
        mult=(2, 6),
        stem="A hiker begins a climb at an elevation of {off} feet. For each "
             "of the next {mult} hours, the hiker gains at least {lo} feet and "
             "at most {hi} feet of elevation. Which inequality describes the "
             "hiker's possible elevation {var}, in feet, at the end of the "
             "{mult} hours?"),
    "repair": dict(
        var="C", op="<=", decimal=True, word="fixed fee",
        off=(40, 125, 5), lo=[Q(1), Q(3, 2), Q(2)], gap=[Q(1), Q(3, 2), Q(2)],
        mult=(60, 125, 10),
        formula="{var} = {mult}h + {off}",
        stem="{formula}\nA plumber uses the given formula to find the charge "
             "{var}, in dollars, for a job that takes h hours, including a "
             "fixed fee for the visit. A customer is told that a job will take "
             "from {lo} to {hi} hours. Which inequality gives all possible "
             "charges {var}, in dollars, for this job?"),
    "charity": dict(
        var="T", op="<=", decimal=False, word="amount already raised",
        off=(500, 2100, 100), lo=(20, 61), gap=(10, 31), mult=(25, 105, 5),
        stem="A charity has raised ${off} so far for a new playground. At "
             "least {lo} and at most {hi} more people are expected to give "
             "${mult} each. Which inequality represents the possible total "
             "amount {var}, in dollars, the charity will have raised once "
             "these gifts are in?"),
}

SAVERS = ["Ines", "Marcus", "Keiko", "Ravi", "Talia", "Oscar"]


def band_formula_alt(rng: random.Random, seed: int, *, scene=None, lo=None,
                     hi=None, mult=None, off=None, wrongs=None) -> Item:
    """value = off + mult·t with t in a band: the band on value (parent:
    band_formula)."""
    scene = scene or rng.choice(list(FORMULA_ALT))
    d = FORMULA_ALT[scene]
    var, op, decimal = d["var"], d["op"], d["decimal"]
    lo = Q(lo if lo is not None else _range(rng, d["lo"]))
    hi = Q(hi if hi is not None else lo + _range(rng, d["gap"]))
    mult = Q(mult if mult is not None else _range(rng, d["mult"]))
    off = Q(off if off is not None else _range(rng, d["off"]))
    if hi <= lo or mult <= 0 or off <= 0:
        raise ItemError("the band has to have a positive width")
    ends = [off + mult * lo, off + mult * hi]
    if any(v.denominator != 1 for v in ends):
        raise ItemError("both ends of the band have to come out whole")
    key = _span(ends[0], ends[1], var, op)
    word = d["word"]
    raw = {
        "no_offset": (mult * lo, mult * hi,
                      f"left the {word} out of both ends of the range"),
        "offset_lower": (off + mult * lo, mult * hi,
                         f"added the {word} at the bottom of the range but "
                         f"not at the top"),
        "offset_upper": (mult * lo, off + mult * hi,
                         f"added the {word} at the top of the range but not "
                         f"at the bottom"),
        "offset_times": (off * lo, off * hi,
                         f"multiplied the {word} by each end of the range "
                         f"instead of adding the amount the rate builds up"),
        "times_all": (mult * (off + lo), mult * (off + hi),
                      f"multiplied the {word} by {num(mult)} along with the "
                      f"rate, as if it were added again each time"),
    }
    pool = {}
    for name, (a, b, why) in raw.items():
        if Q(a).denominator != 1 or Q(b).denominator != 1 or Q(a) >= Q(b):
            continue
        if name in ("offset_times", "times_all") and b > 3 * ends[1]:
            continue                  # a total no one would write down
        pool[name] = Mis(why, _span(a, b, var, op))
    if len(pool) < 3:
        raise ItemError("this band does not admit three distinct distractors")
    show = dec if decimal else num
    formula = d.get("formula", "").format(var=var, mult=num(mult), off=num(off))
    stem = sent(d["stem"].format(lo=show(lo), hi=show(hi), var=var,
                                 mult=num(mult), off=num(off), formula=formula,
                                 who=rng.choice(SAVERS)))
    P = {"kind": "ineq_band_formula_alt1", "scene": scene, "op": op, "var": var,
         "lo": [lo.numerator, lo.denominator],
         "hi": [hi.numerator, hi.denominator],
         "mult": [mult.numerator, mult.denominator],
         "off": [off.numerator, off.denominator]}
    rationale = (f"The least possible value is {num(off)} + "
                 f"{num(mult)}({show(lo)}) = {num(ends[0])}, and the greatest "
                 f"is {num(off)} + {num(mult)}({show(hi)}) = {num(ends[1])}; "
                 f"the multiplier is positive, so the ends keep their order "
                 f"and {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.band_formula_alt1", "a range carried through a formula",
                "medium", seed, stem, "mcq", E(0), letter, rationale, ch, wh,
                list(ch), params=P)


# ------------------------------------------------ ineq.which_interval_alt1

# dir "more": the qualifying values lie above the threshold; "less": below.
INTERVAL_ALT = {
    "battery": dict(
        dir="more", var="b", unit="hours", thr=(12, 31), k=1,
        stem="A tech reviewer calls a phone's battery long-lasting if it runs "
             "for more than {thr} hours on a full charge. Each of the following "
             "inequalities gives the possible battery life {var}, in {unit}, "
             "of a different phone model. Which inequality describes a phone "
             "whose battery is long-lasting?"),
    "rain": dict(
        dir="less", var="r", unit="millimeters", thr=(200, 410, 10), k=10,
        stem="A climatologist describes a region as arid if its average annual "
             "rainfall is less than {thr} millimeters. The inequalities below "
             "give the possible average annual rainfall {var}, in {unit}, for "
             "four regions. Which inequality represents a region that is "
             "arid?"),
    "cable": dict(
        dir="more", var="L", unit="kilograms", thr=(800, 3050, 50), k=50,
        stem="An engineer approves a steel cable for a crane only if the load "
             "that breaks the cable is more than {thr} kilograms. For each of "
             "four cables, an inequality gives the possible breaking load "
             "{var}, in {unit}. Which of the following inequalities belongs to "
             "a cable the engineer would approve?"),
    "tempo": dict(
        dir="more", var="t", unit="beats per minute", thr=(100, 141), k=2,
        stem="A music teacher labels a piece as fast if its tempo is more than "
             "{thr} beats per minute. Each inequality below gives the possible "
             "tempos {var}, in {unit}, at which one piece may be played. Which "
             "inequality describes a piece the teacher would label fast?"),
    "sprint": dict(
        dir="less", var="s", unit="seconds", thr=(55, 76), k=1,
        stem="A track coach adds a runner to the relay team if the runner's "
             "400-meter time is less than {thr} seconds. Each of the following "
             "inequalities gives the possible 400-meter times {var}, in "
             "{unit}, of one runner this season. Which inequality describes a "
             "runner the coach would add to the team?"),
    "fuel": dict(
        dir="more", var="m", unit="miles per gallon", thr=(30, 46), k=1,
        stem="A car-buying guide calls a car fuel-efficient if its highway "
             "fuel economy is more than {thr} miles per gallon. The guide gives "
             "each car's possible fuel economy {var}, in {unit}, as an "
             "inequality. Which of these inequalities describes a car the "
             "guide would call fuel-efficient?"),
    "sodium": dict(
        dir="less", var="n", unit="milligrams", thr=(120, 205, 5), k=5,
        stem="A dietitian labels a canned soup low-sodium if one serving "
             "contains less than {thr} milligrams of sodium. Each inequality "
             "below gives the possible amount of sodium {var}, in {unit}, in "
             "one serving of a different soup. Which inequality describes a "
             "soup the dietitian would label low-sodium?"),
}


def which_interval_alt(rng: random.Random, seed: int, *, scene=None, thr=None,
                       wrongs=None) -> Item:
    """Four intervals; only one lies entirely past a threshold (parent:
    which_interval)."""
    scene = scene or rng.choice(list(INTERVAL_ALT))
    d = INTERVAL_ALT[scene]
    var, unit, k = d["var"], d["unit"], d["k"]
    thr = Q(thr if thr is not None else _range(rng, d["thr"]))
    up = d["dir"] == "more"
    s = 1 if up else -1                  # +: past means above the threshold

    def iv(a, b):
        lo, hi = sorted((Q(a), Q(b)))
        return lo, hi

    a = rng.randint(1, 8)
    key = iv(thr + s * k * a, thr + s * k * (a + rng.randint(3, 12)))
    room = int(thr / k) if up else 30         # how far below there is to go
    cut = rng.randint(3, 10)
    deep = rng.randint(6, max(7, min(22, room - 6)))
    straddle = (rng.randint(2, 8), rng.randint(2, 8))
    spans = {
        "at_threshold": iv(thr - s * k * cut, thr),
        "short": iv(thr - s * k * deep, thr - s * k * rng.randint(1, 5)),
        "straddle": iv(thr - s * k * straddle[0], thr + s * k * straddle[1]),
        "far": iv(thr - s * k * (deep + rng.randint(5, 15)),
                  thr - s * k * (deep - rng.randint(2, 5))),
    }
    past = "more than" if up else "less than"
    other = "less than" if up else "more than"
    pool = {}
    for name, (lo, hi) in spans.items():
        if lo <= 0:
            continue
        if name == "straddle":
            a_, b_ = (lo, thr) if up else (thr, hi)
            reason = (f"checked only one end of the interval against "
                      f"{num(thr)}; it also allows the values from {num(a_)} "
                      f"to {num(b_)}")
        elif name == "at_threshold":
            reason = (f"treated an interval that {'ends' if up else 'starts'} "
                      f"at {num(thr)} as {past} {num(thr)}, although none of "
                      f"its values is {past} {num(thr)}")
        else:
            reason = (f"read \"{past} {num(thr)}\" as \"{other} {num(thr)}\" "
                      f"and chose the values from {num(lo)} to {num(hi)}")
        pool[name] = Mis(reason, f"{num(lo)} < {var} < {num(hi)}")
    if key[0] <= 0:
        raise ItemError("the keyed interval reaches zero")
    texts = {v.value for v in pool.values()} | {f"{num(key[0])} < {var} < "
                                                f"{num(key[1])}"}
    if len(pool) < 3 or len(texts) != len(pool) + 1:
        raise ItemError("too few distinct intervals")
    key_txt = f"{num(key[0])} < {var} < {num(key[1])}"
    stem = sent(d["stem"].format(thr=num(thr), var=var, unit=unit))
    ch, wh, letter = text_choices(key_txt, _pick(pool, wrongs, rng), rng)
    P = {"kind": "ineq_which_interval_alt1", "scene": scene, "thr": float(thr),
         "dir": d["dir"], "var": var,
         "spans": [[c, *(float(v) for v in _bounds(c))] for c in ch]}
    rationale = (f"Only {key_txt} keeps every value {past} {num(thr)} {unit}; "
                 f"each of the others allows values that are not.")
    return Item("ineq.which_interval_alt1", "choosing the interval that clears "
                "a threshold", "medium", seed, stem, "mcq", E(0), letter,
                rationale, ch, wh, list(ch), params=P)


def _bounds(text: str) -> tuple:
    lo, _, hi = text.split(" < ")
    return (Q(lo.replace(",", "").replace(MINUS, "-")),
            Q(hi.replace(",", "").replace(MINUS, "-")))


# ------------------------------------------------- ineq.model_one_var_med1

PAYBACK = {
    "led": dict(
        before=(2400, 6020, 20), after=(600, 2020, 20), install=(8000, 30500, 500),
        stem="A school spends ${before} each year to light its gym. Replacing "
             "the gym's lights with LED fixtures would cost ${install}, and "
             "lighting the gym would then cost ${after} each year. Which "
             "inequality can be solved to find {var}, the number of years after "
             "the replacement, for which the total amount saved on lighting "
             "would be greater than the cost of the LED fixtures?"),
    "coffee": dict(
        before=(600, 1520, 20), after=(150, 410, 10), install=(300, 1250, 50),
        stem="Dana spends about ${before} per year on coffee from a café. An "
             "espresso machine costs ${install}, and Dana estimates that making "
             "coffee at home would cost ${after} per year. Which inequality can "
             "be solved to find {var}, the number of years of making coffee at "
             "home for which Dana's total savings would be more than the price "
             "of the machine?"),
    "insulation": dict(
        before=(1400, 3220, 20), after=(700, 1820, 20), install=(3000, 12500, 250),
        stem="Heating a house costs ${before} per year. A contractor can add "
             "insulation for ${install}, after which heating the house is "
             "expected to cost ${after} per year. Which of the following "
             "inequalities can be used to find {var}, the number of years after "
             "the insulation is added, for which the total heating savings "
             "would exceed the cost of the insulation?"),
    "bike": dict(
        before=(900, 2020, 20), after=(100, 410, 10), install=(400, 2050, 50),
        stem="Omar spends ${before} a year on bus fares to get to work. If he "
             "buys a bicycle for ${install}, he expects to spend only ${after} "
             "a year on getting to work, for repairs and gear. Which inequality "
             "can be solved for {var}, the number of years after buying the "
             "bicycle, to find when Omar's total savings would be more than the "
             "price of the bicycle?"),
    "irrigation": dict(
        before=(5000, 15100, 100), after=(2000, 8100, 100),
        install=(15000, 60500, 500),
        stem="A farm pays ${before} per year for water. A drip irrigation "
             "system would cost ${install} to install and would lower the "
             "farm's water bill to ${after} per year. Which inequality could be "
             "solved to find {var}, the number of years after installation for "
             "which the farm's total savings on water would be greater than the "
             "installation cost?"),
    "boiler": dict(
        before=(8000, 20200, 200), after=(4000, 12200, 200),
        install=(40000, 150500, 2500),
        stem="A hotel spends ${before} a year on gas for its hot water. A new "
             "boiler would cost ${install}, and the hotel's yearly gas cost for "
             "hot water would then be ${after}. Which inequality can be solved "
             "to find {var}, the number of years after the new boiler is put "
             "in, for which the total gas savings would exceed the price of the "
             "boiler?"),
}


def payback_med(rng: random.Random, seed: int, *, scene=None, before=None,
                after=None, install=None, var=None, wrongs=None) -> Item:
    """install < (before − after)·t (parent: model_one_var, payback shape;
    official 2.9)."""
    scene = scene or rng.choice(list(PAYBACK))
    d = PAYBACK[scene]
    var = var or rng.choice(["t", "t", "n", "y"])
    before = Q(before if before is not None else _range(rng, d["before"]))
    after = Q(after if after is not None else _range(rng, d["after"]))
    install = Q(install if install is not None else _range(rng, d["install"]))
    if before <= after * Q(5, 4):
        raise ItemError("the new cost has to be clearly lower")
    if before == 2 * after:
        # the yearly saving then equals the new yearly cost, so the option
        # that uses only the new cost describes the key's own set
        raise ItemError("the saving equals the new cost")
    years = install / (before - after)
    if not 1 < years < 40:
        raise ItemError("the payback time has to be sensible")
    saving = f"({num(before)} {MINUS} {num(after)}){var}"
    key = rel(num(install), "<", saving)
    pool = {
        "reversed": Mis("compared the two the wrong way round, so the saving "
                        "never catches the cost up",
                        rel(num(install), ">", saving)),
        "one_year": Mis("took one year's old cost off the price, then set what "
                        "was left against the new yearly cost alone, with the "
                        "comparison the wrong way round",
                        rel(f"{num(install)} {MINUS} {num(before)}", ">",
                            term(after, var))),
        "divided": Mis("divided the two yearly costs instead of subtracting "
                       "them and compared the two sides the wrong way round",
                       rel(num(install), ">",
                                   f"({num(before)}/{num(after)}){var}")),
        "new_only": Mis("used only the new yearly cost as the yearly saving",
                        rel(num(install), "<", term(after, var))),
        "old_only": Mis("used only the old yearly cost as the yearly saving",
                        rel(num(install), "<", term(before, var))),
    }
    stem = sent(d["stem"].format(before=num(before), after=num(after),
                                 install=num(install), var=var))
    P = {"kind": "ineq_model_one_med1", "scene": scene, "before": float(before),
         "after": float(after), "install": float(install), "var": var}
    rationale = (f"Each year saves {num(before)} {MINUS} {num(after)} dollars, "
                 f"so {var} years save {saving}, and that has to be more than "
                 f"the ${num(install)} it costs, so {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.model_one_var_med1", "modelling a constraint", "medium",
                seed, stem, "mcq", E(0), letter, rationale, ch, wh, list(ch),
                params=P)
