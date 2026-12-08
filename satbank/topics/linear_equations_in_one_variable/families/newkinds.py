"""New kinds of question found in the Bluebook practice tests 4 to 11 (math wave
m1, work item C2).

Each of these is a question no earlier template could print: the shape of the
equation, the thing asked for, or the situation differs from every one of the
official items the topic was built from. Each has its own kind, a named pool
of wrong answers (a source item names the three it printed, in printed order)
and situations beyond the one Bluebook used.

  times_more            m times as many, and d more: the smaller amount (t4.m2.15)
  no_solution_coef      a*v + k*L*v = d has no solution: L (t4.m2.17)
  grouped_sum           (v + a) + b = c (t6.m1.1)
  context_decrease      a supply used up at a constant rate (t6.m1.10, t8.m2.15)
  same_solution         which equation has the same solution (t6.m2.10, t9.m1.2,
                        t11.m1.2)
  model_fixed_rate      a fixed amount plus a rate: which equation (t7.m1.4,
                        t9.m1.9)
  combined_total        one amount is m times the other plus a; their total
                        (t7.m1.21)
  chunk_expression      the unknown sits only in one bracketed expression on
                        both sides, and that expression is asked (t8.m2.16)
  context_two_items     two kinds of item bought for one total (t10.m2.13)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .kit import (VARS, choices, eq_of, frame_stem, griddable, num, paren, pick,
                  sent, side, spr_mistakes, term)

__all__ = ["times_more", "no_solution_coef", "grouped_sum", "context_decrease",
           "same_solution", "model_fixed_rate", "combined_total", "chunk_expression",
           "context_two_items"]

MINUS = "\N{MINUS SIGN}"

PEOPLE = [("Vivian", "she"), ("Marcus", "he"), ("Lorenzo", "he"), ("Aiko", "she"),
          ("Devon", "he"), ("Rosa", "she"), ("Imani", "she"), ("Felix", "he")]


def _named(key, pool: dict, wrongs) -> list[Mis]:
    """The pool's misconceptions, minus any on the key or repeating another.

    Fewer than three left would let `assemble` patch the gap with unnamed
    near-misses, so the draw is refused instead.
    """
    out, seen = [], {Q(key)}
    for m in pick(pool, wrongs):
        v = Q(m.value)
        if v in seen:
            continue
        seen.add(v)
        out.append(Mis(m.reason, E(v)))
    if len(out) < 3:
        raise ItemError("fewer than three named wrong answers")
    return out


def _finish(name: str, skill: str, difficulty: str, seed: int, stem: str, fmt: str,
            key, mistakes, rationale: str, P: dict, rng: random.Random,
            positive: bool = False, whole: bool = False) -> Item:
    ex = E(Q(key))
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this grid-in answer would not be enterable")
        named = [m for m in mistakes if not positive or float(m.value) > 0]
        return Item(name, skill, difficulty, seed, stem, "spr", ex, ex.gridin(),
                    rationale, params=P, spr_mistakes=spr_mistakes(ex, named))
    if positive:
        # a count or a length of time: an option at or below zero is crossed out
        # without any algebra, and in a free draw so is 1,100/3 visitors. A
        # source item keeps the fractions it names, as the page printed them.
        mistakes = [m for m in mistakes if float(m.value) > 0 and
                    (not whole or Q(m.value.coef).denominator == 1)]
        if len(mistakes) < 3:
            raise ItemError("fewer than three usable wrong answers")
    ch, tex, why, letter = choices(ex, mistakes, rng)
    return Item(name, skill, difficulty, seed, stem, "mcq", ex, letter, rationale, ch,
                why, tex, params=P)


def _text_options(key: str, pool: dict, wrongs) -> list[Mis]:
    keys = list(pool) if wrongs is None else list(wrongs)
    for k in keys:
        if k not in pool:
            raise ItemError(f"no misconception named {k!r}")
    return [pool[k] for k in keys if pool[k].value is not None and pool[k].value != key]


def _cents(v) -> str:
    """A price as a receipt prints it: 16, 1.90, 9.60."""
    v = Q(v)
    if v.denominator == 1:
        return num(v)
    if (v * 100).denominator != 1:
        raise ItemError("a price must be whole cents")
    return f"{float(v):,.2f}"


# --------------------------------------------- m times as many, and d more

MORE_SCENES = ["vote", "survey", "bookstore", "steps", "tickets"]


def times_more(rng: random.Random, seed: int, *, scene=None, m=None, d=None,
               thing=None, fmt=None, wrongs=None) -> Item:
    """m*x - x = d: the smaller of the two amounts."""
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
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    pool = {
        "difference": Mis("reported the difference instead of the smaller amount", d),
        "larger": Mis("found the larger amount instead of the smaller one", m * x),
        "times_difference": Mis("multiplied the difference by the multiple", m * d),
        "over_multiple": Mis("divided the difference by the multiple instead of by one "
                             "less than it", d / m),
        "total": Mis("found the two amounts together", (m + 1) * x),
    }
    P = {"kind": "lin1_times_more", "scene": scene, "m": float(m), "d": float(d)}
    rationale = (f"If x is the smaller amount, the larger is {num(m)}x, and {num(m)}x − x "
                 f"= {num(d)}, so {num(m - 1)}x = {num(d)} and x = {num(x)}." if m > 2 else
                 f"If x is the smaller amount, the larger is 2x, and 2x − x = {num(d)}, "
                 f"so x = {num(x)}.")
    return _finish("lin1.times_more", "linear equation in context", "medium", seed,
                   sent(stem), fmt, x, _named(x, pool, wrongs), rationale, P, rng,
                   positive=True, whole=wrongs is None)


# ---------------------------------- a*v + k*L*v = d: the L that leaves no solution

LETTERS = ["p", "k", "a", "b", "c", "r"]


def no_solution_coef(rng: random.Random, seed: int, *, var=None, letter=None, a=None,
                     k=None, d=None, first=None, fmt=None, wrongs=None) -> Item:
    """The two v-terms must cancel and leave a false statement."""
    var = var or rng.choice(["x", "n", "t", "w", "y"])
    letter = letter or rng.choice([l for l in LETTERS if l != var])
    a = Q(rng.choice([i for i in range(-9, 10) if abs(i) >= 2]) if a is None else a)
    k = Q(rng.choice([4, 6, 8, 10, 12, 14, 15, 18, 20, 21, 24, 28]) if k is None else k)
    d = Q(rng.choice([i for i in range(-60, 100) if i]) if d is None else d)
    first = (rng.random() < 0.7) if first is None else first   # a*v printed first
    key = -a / k
    a_term, l_term = term(a, var), f"{num(k)}{letter}{var}"
    if first:
        lhs = f"{a_term} + {l_term}"
    else:
        lhs = (f"{l_term} + {a_term}" if a > 0 else
               f"{l_term} {MINUS} {term(-a, var)}")
    eq = eq_of(lhs, num(d))
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    pool = {
        "zero": Mis("set the constant equal to zero, which leaves an equation with "
                    "exactly one solution", Q(0)),
        "rhs_over_both": Mis("divided the right side by both coefficients instead of "
                             "making the coefficients of the unknown cancel",
                             d / (k * abs(a))),
        "rhs_over_k": Mis("divided the right side by the number multiplying the "
                          "constant", d / k),
        "kept_sign": Mis("made the two coefficients equal instead of opposite", a / k),
        "inverted": Mis("inverted the ratio of the two coefficients", -k / a),
    }
    stem = sent(f"{eq} In the given equation, {letter} is a constant. The equation has "
                f"no solution. What is the value of {letter}?")
    P = {"kind": "lin1_no_solution_coef", "a": float(a), "k": float(k), "d": float(d)}
    rationale = (f"Gathering the terms in {var} gives ({num(a)} + {num(k)}{letter}){var} = "
                 f"{num(d)}. With {num(d)} on the right, there is no solution only when "
                 f"the coefficient is 0, so {letter} = {num(key)}.")
    if fmt == "spr" and key.denominator > 1000:
        raise ItemError("this grid-in answer would not be enterable")
    ex = E(key)
    mistakes = _named(key, pool, wrongs)
    if fmt == "spr":
        return Item("lin1.no_solution_coef", "solution set", "medium", seed, stem, "spr",
                    ex, ex.gridin(), rationale, params=P,
                    spr_mistakes=spr_mistakes(ex, mistakes))
    ch, tex, why, ltr = choices(ex, mistakes, rng)
    return Item("lin1.no_solution_coef", "solution set", "medium", seed, stem, "mcq",
                ex, ltr, rationale, ch, why, tex, params=P)


# ------------------------------------------------------------ (v + a) + b = c

GROUP_FRAMES = ["displayed", "satisfies", "solution_to", "value_solution", "if_value"]


def grouped_sum(rng: random.Random, seed: int, *, var=None, a=None, b=None, c=None,
                order=None, frame=None, fmt=None, wrongs=None) -> Item:
    """A bracket that needs no distributing: two numbers to move across."""
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(GROUP_FRAMES)
    order = order or rng.choice(["after", "after", "before"])
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    a = Q(rng.choice([i for i in range(-9, 13) if i]) if a is None else a)
    b = Q(rng.choice([i for i in range(-9, 16) if i]) if b is None else b)
    c = Q(rng.randint(-10, 40) if c is None else c)
    key = c - b - a
    if key == 0 or a == b:
        raise ItemError("a zero answer or two equal numbers collapse the distractors")
    group = f"({side(1, a, var)})"
    if order == "after":
        lhs = f"{group} + {num(b)}" if b > 0 else f"{group} {MINUS} {num(-b)}"
    else:
        if b < 0:
            raise ItemError("a negative number does not lead the sum")
        lhs = f"{num(b)} + {group}"
    eq = eq_of(lhs, num(c))
    stem = frame_stem(frame, eq, var)
    pool = {
        "inner_sign": Mis("moved the number inside the parentheses across the equals "
                          "sign without changing its sign", c - b + a),
        "outer_sign": Mis("moved the number outside the parentheses across the equals "
                          "sign without changing its sign", c + b - a),
        "both_signs": Mis("moved both numbers across the equals sign without changing "
                          "their signs", c + b + a),
        "stopped": Mis(f"solved for {side(1, a, var)} instead of {var}", c - b),
        "reversed": Mis("subtracted the wrong way round, taking the right side from "
                        "the number outside the parentheses", b - c - a),
    }
    P = {"kind": "lin1_grouped", "a": float(a), "b": float(b), "c": float(c)}
    rationale = (f"Taking {num(b)} from both sides gives {side(1, a, var)} = {num(c - b)}, "
                 f"so {var} = {num(key)}.")
    return _finish("lin1.grouped_sum", "linear equation", "easy", seed, stem, fmt, key,
                   _named(key, pool, wrongs), rationale, P, rng)


# ------------------------------------------- a supply used up at a constant rate

DECREASE_PER = ["cups", "paper", "hay", "fuel"]
DECREASE_EVERY = ["bowl", "ice", "barrel"]


def context_decrease(rng: random.Random, seed: int, *, scene=None, start=None,
                     rate=None, left=None, fmt=None, wrongs=None) -> Item:
    """start - rate*u = left, or a loss of 1 unit every `rate` periods."""
    scene = scene or rng.choice(DECREASE_PER + DECREASE_EVERY)
    g = lambda v, d: Q(v) if v is not None else Q(d)                    # noqa: E731
    every = scene in DECREASE_EVERY
    if scene == "cups":
        r = g(rate, rng.choice([40, 50, 60, 70, 80, 90, 120]))
        u = rng.randint(10, 60)
        s0 = g(start, r * rng.randint(u + 10, u + 60))
        L = g(left, s0 - r * u)
        stem = (f"A manager is responsible for ordering supplies for a shaved ice shop. "
                f"The shop's inventory starts with {num(s0)} paper cups, and the manager "
                f"estimates that {num(r)} of these paper cups are used each day. Based "
                f"on this estimate, in how many days will the supply of paper cups reach "
                f"{num(L)}?")
    elif scene == "paper":
        r = g(rate, rng.choice([80, 100, 120, 150, 200, 250]))
        u = rng.randint(5, 30)
        s0 = g(start, r * rng.randint(u + 5, u + 40))
        L = g(left, s0 - r * u)
        stem = (f"An office has {num(s0)} sheets of printer paper. The office uses about "
                f"{num(r)} sheets each day. At this rate, after how many days will the "
                f"office have {num(L)} sheets of printer paper left?")
    elif scene == "hay":
        r = g(rate, rng.randint(6, 25))
        u = rng.randint(8, 40)
        s0 = g(start, r * rng.randint(u + 5, u + 30))
        L = g(left, s0 - r * u)
        stem = (f"At the start of winter, a farm had {num(s0)} bales of hay. The farmer "
                f"feeds {num(r)} bales of hay to the cattle each day. If no hay is added, "
                f"after how many days will the farm have {num(L)} bales of hay?")
    elif scene == "fuel":
        r = g(rate, rng.randint(2, 6))
        u = rng.randint(3, 15)
        s0 = g(start, r * rng.randint(u + 3, u + 12))
        L = g(left, s0 - r * u)
        stem = (f"A generator starts with {num(s0)} gallons of fuel in its tank and uses "
                f"{num(r)} gallons of fuel each hour while it runs. After how many hours "
                f"of running will {num(L)} gallons of fuel remain in the tank?")
    elif scene == "bowl":
        r = g(rate, rng.randint(2, 7))
        s0 = g(start, rng.randint(12, 40))
        L = g(left, rng.randint(2, int(s0) - 2))
        stem = (f"A bowl contains {num(s0)} ounces of water. When the bowl is uncovered, "
                f"the amount of water in the bowl decreases by 1 ounce every {num(r)} "
                f"days. If {num(L)} ounces of water remain in this bowl, for how many days "
                f"has it been uncovered?")
    elif scene == "ice":
        r = g(rate, rng.randint(2, 6))
        s0 = g(start, rng.randint(15, 50))
        # at most 15 pounds melted, so the block lasts days in a cooler, not weeks
        L = g(left, rng.randint(max(3, int(s0) - 15), int(s0) - 3))
        stem = (f"A block of ice packed in a cooler weighs {num(s0)} pounds. As it melts, "
                f"its weight decreases by 1 pound every {num(r)} hours. If the block now "
                f"weighs {num(L)} pounds, for how many hours has it been melting?")
    else:                                               # barrel
        r = g(rate, rng.randint(3, 12))
        s0 = g(start, 5 * rng.randint(6, 16))
        L = g(left, rng.randint(5, int(s0) - 4))
        stem = (f"A rain barrel held {num(s0)} gallons of water when it sprang a small "
                f"leak. Through the leak, the barrel loses 1 gallon of water every "
                f"{num(r)} hours. If {num(L)} gallons of water are left in the barrel, "
                f"for how many hours has the barrel been leaking?")
    if not 0 < L < s0:
        raise ItemError("the supply must have gone down and not run out")
    used = s0 - L
    key = used * r if every else used / r
    if key.denominator != 1 or key <= 1:
        raise ItemError("the time must come out as a whole number")
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if every:
        pool = {
            "per_time": Mis("divided by the time for each unit instead of multiplying",
                            used / r),
            "sub_time": Mis("subtracted the time for each unit instead of multiplying "
                            "by it", used - r),
            "remaining": Mis("worked out the time for the amount left instead of the "
                             "amount used up", L * r),
            "used_up": Mis("found the amount used up and stopped", used),
            "start": Mis("worked out the time for the starting amount instead of the "
                         "amount used up", s0 * r),
        }
    else:
        # free draws start and end on whole multiples of the rate, so these
        # wrong answers are whole numbers of days, as a student's would be
        pool = {
            "remaining": Mis("worked out the time for the amount left instead of the "
                             "amount used up", L / r),
            "start": Mis("worked out the time for the starting amount instead of the "
                         "amount used up", s0 / r),
            "added": Mis("added the amount left to the starting amount instead of "
                         "subtracting it", (s0 + L) / r),
            "used_up": Mis("found the amount used up and stopped", used),
        }
    P = {"kind": "lin1_context_decrease", "scene": scene, "every": every,
         "start": float(s0), "rate": float(r), "left": float(L)}
    if every:
        rationale = (f"{num(s0)} − {num(L)} = {num(used)} units were lost, at 1 unit "
                     f"every {num(r)} periods, so the time is {num(used)} × {num(r)} = "
                     f"{num(key)}.")
    else:
        rationale = (f"{num(s0)} − {num(r)}u = {num(L)} gives {num(r)}u = {num(used)}, "
                     f"so u = {num(key)}.")
    return _finish("lin1.context_decrease", "linear equation in context", "medium", seed,
                   sent(stem), fmt, key, _named(key, pool, wrongs), rationale, P, rng,
                   positive=True, whole=wrongs is None)


# --------------------------------------- which equation has the same solution

def same_solution(rng: random.Random, seed: int, *, shape=None, var=None, a=None,
                  b=None, d=None, p=None, q=None, wrongs=None) -> Item:
    """One step of solving, done right, gives the equation with the same solution."""
    shape = shape or rng.choice(["move", "move", "divide"])
    var = var or rng.choice(VARS)
    if shape == "move":                         # a*v + b = d  ->  a*v = d - b
        a = Q(rng.randint(2, 20) if a is None else a)
        b = Q(rng.randint(1, 40) if b is None else b)
        d = Q(rng.randint(int(b) + 2, 250) if d is None else d)
        eq = eq_of(side(a, b, var), num(d))
        tv = term(a, var)
        key_eq, root = eq_of(tv, num(d - b)), (d - b) / a
        pool = {
            "constant": (Mis("set the variable term equal to the constant instead of "
                             "moving it", eq_of(tv, num(b))), b / a),
            "twice": (Mis("subtracted the constant from both sides and then again from "
                          "the right side", eq_of(tv, num(d - 2 * b))), (d - 2 * b) / a),
            "rhs": (Mis("dropped the constant without changing the right side",
                        eq_of(tv, num(d))), d / a),
            "coef_plus_const": (Mis("added the coefficient and the constant",
                                    eq_of(tv, num(a + b))), (a + b) / a),
            "negated": (Mis("changed the sign of the whole right side when moving the "
                            "constant", eq_of(tv, num(b - d))), (b - d) / a),
            "added": (Mis("added the constant to the right side instead of subtracting "
                          "it", eq_of(tv, num(d + b))), (d + b) / a),
        }
        P = {"shape": shape, "a": float(a), "b": float(b), "d": float(d)}
        why = (f"Subtracting {num(b)} from both sides of {eq} gives {key_eq}, which has "
               f"the same solution.")
    else:                                       # a(p*v + q) = d  ->  p*v + q = d/a
        a = Q(rng.randint(2, 9) if a is None else a)
        p = Q(rng.randint(2, 6) if p is None else p)
        q = Q(rng.choice([i for i in range(-9, 10) if i]) if q is None else q)
        d = Q(a * rng.choice([i for i in range(-12, 25) if i]) if d is None else d)
        if d % a or a == p:
            raise ItemError("the right side must divide by the factor outside")
        inner = side(p, q, var)
        eq = eq_of(paren(a, inner), num(d))
        key_eq, root = eq_of(inner, num(d / a)), (d / a - q) / p
        pool = {
            "sub_factor": (Mis("subtracted the factor outside the parentheses from the "
                               "right side instead of dividing by it",
                               eq_of(inner, num(d - a))), (d - a - q) / p),
            "const_only": (Mis("multiplied only the constant inside the parentheses by "
                               "the factor", eq_of(side(p, a * q, var), num(d))),
                           (d - a * q) / p),
            "const_only_add": (Mis("multiplied only the constant by the factor and "
                                   "added the factor to the right side",
                                   eq_of(side(p, a * q, var), num(d + a))),
                               (d + a - a * q) / p),
            "times_factor": (Mis("multiplied the right side by the factor instead of "
                                 "dividing", eq_of(inner, num(d * a))), (d * a - q) / p),
        }
        P = {"shape": shape, "a": float(a), "p": float(p), "q": float(q), "d": float(d)}
        why = (f"Dividing both sides of {eq} by {num(a)} gives {key_eq}, which has the "
               f"same solution.")
    keys = list(pool) if wrongs is None else list(wrongs)
    for k_ in keys:
        if k_ not in pool:
            raise ItemError(f"no misconception named {k_!r}")
    # An equivalent equation is one with the same solution, so a wrong option is
    # only wrong if its solution moves.
    mistakes = [pool[k_][0] for k_ in keys if pool[k_][1] != root and pool[k_][0].value
                != key_eq]
    stem = sent(f"{eq} Which equation has the same solution as the given equation?")
    ch, rs, letter = assemble_text(key_eq, mistakes, rng)
    P.update({"kind": "lin1_same_solution", "var": var})
    return Item("lin1.same_solution", "linear equation", "easy", seed, stem, "mcq",
                E(1), letter, why, ch, rs, ch, params=P)


# ----------------------------------------- a fixed amount plus a rate: the model

FIXED_SCENES = ["grocery", "payments", "taxi", "parking", "plumber"]


def model_fixed_rate(rng: random.Random, seed: int, *, scene=None, var=None, f=None,
                     r=None, total=None, name=None, thing=None, wrongs=None) -> Item:
    """fixed + rate*v = total. Which equation, not which number."""
    scene = scene or rng.choice(FIXED_SCENES)
    # p for pounds and payments, as the official items print; a letter that
    # names the quantity elsewhere
    var = var or {"taxi": "m", "parking": "h", "plumber": "h"}.get(scene, "p")
    who = name or rng.choice(PEOPLE)[0]
    g = lambda v, dflt: Q(v) if v is not None else Q(dflt)              # noqa: E731
    if scene == "grocery":
        f = g(f, rng.randint(2, 6))
        r = g(r, Q(rng.randint(25, 80) * 5, 100))
        u = Q(rng.randint(2, 8), rng.choice([1, 2]))
        T = g(total, f + r * u)
        stem = (f"{who} purchased a box of cereal and some strawberries at the grocery "
                f"store. {who} paid ${_cents(f)} for the box of cereal and ${_cents(r)} "
                f"per pound for the strawberries. If {who} paid a total of ${_cents(T)} "
                f"for the box of cereal and the strawberries, which of the following "
                f"equations can be used to find {var}, the number of pounds of "
                f"strawberries {who} purchased? (Assume there is no sales tax.)")
    elif scene == "payments":
        f = g(f, rng.randint(20, 90))
        r = g(r, rng.randint(10, 40))
        u = Q(rng.randint(3, 12))
        T = g(total, f + r * u)
        thing = thing or rng.choice(["microscope", "guitar", "laptop", "bicycle"])
        stem = (f"{who} paid a total of ${_cents(T)} for a {thing} by making a down "
                f"payment of ${_cents(f)} plus {var} monthly payments of ${_cents(r)} "
                f"each. Which of the following equations represents this situation?")
    elif scene == "taxi":
        f = g(f, Q(rng.randint(5, 16) * 25, 100))
        r = g(r, Q(rng.randint(30, 70) * 5, 100))
        u = Q(rng.randint(3, 15))
        T = g(total, f + r * u)
        stem = (f"A taxi ride costs ${_cents(f)} plus ${_cents(r)} for each mile driven. "
                f"{who}'s taxi ride cost a total of ${_cents(T)}. Which equation can be "
                f"used to find {var}, the number of miles {who} rode in the taxi?")
    elif scene == "parking":
        f = g(f, rng.randint(2, 8))
        r = g(r, Q(rng.choice([150, 175, 200, 225, 250, 300]), 100))
        u = Q(rng.randint(2, 9))
        T = g(total, f + r * u)
        stem = (f"A parking garage charges ${_cents(f)} to enter plus ${_cents(r)} for "
                f"each hour a car is parked. {who} paid ${_cents(T)} to park in the "
                f"garage. Which equation represents this situation, where {var} is the "
                f"number of hours {who} parked in the garage?")
    else:                                               # plumber
        f = g(f, 5 * rng.randint(8, 24))
        r = g(r, 5 * rng.randint(9, 20))
        u = Q(rng.randint(2, 6))
        T = g(total, f + r * u)
        stem = (f"A plumber charges a fee of ${_cents(f)} for each visit plus "
                f"${_cents(r)} per hour of work. The plumber's bill for one visit was "
                f"${_cents(T)}. Which equation can be used to find {var}, the number of "
                f"hours the plumber worked on that visit?")
    if f == r:
        raise ItemError("the fixed amount and the rate must differ")
    F, R, Tt = _cents(f), _cents(r), _cents(T)
    root = (T - f) / r
    key = f"{R}{var} + {F} = {Tt}"
    pool = {
        "sub_fixed": (Mis("subtracted the fixed amount instead of adding it",
                          f"{R}{var} {MINUS} {F} = {Tt}"), (T + f) / r),
        "swapped": (Mis("swapped the fixed amount and the rate",
                        f"{F}{var} + {R} = {Tt}"), (T - r) / f),
        "swapped_sub": (Mis("swapped the fixed amount and the rate, and subtracted",
                            f"{F}{var} {MINUS} {R} = {Tt}"), (T + r) / f),
        "swapped_first": (Mis("multiplied the fixed amount by the unknown and added "
                              "the rate once", f"{R} + {F}{var} = {Tt}"), (T - r) / f),
        "reversed": (Mis("multiplied the fixed amount by the unknown and took it away "
                         "from the rate", f"{R} {MINUS} {F}{var} = {Tt}"), (r - T) / f),
    }
    keys = ["sub_fixed", "swapped", "swapped_sub"] if wrongs is None else list(wrongs)
    for k_ in keys:
        if k_ not in pool:
            raise ItemError(f"no misconception named {k_!r}")
    if any(pool[k_][1] == root for k_ in keys):
        raise ItemError("a wrong equation would have the same solution as the key")
    ch, rs, letter = assemble_text(key, [pool[k_][0] for k_ in keys], rng)
    P = {"kind": "lin1_model_fixed_rate", "scene": scene, "var": var, "f": float(f),
         "r": float(r), "total": float(T)}
    rationale = (f"The rate is paid once for each unit, giving {R}{var}, and the fixed "
                 f"${F} is paid once, so {key}.")
    return Item("lin1.model_fixed_rate", "modelling", "easy", seed, sent(stem), "mcq",
                E(1), letter, rationale, ch, rs, ch, params=P)


# ------------------------------------ one amount m times the other plus a: total

TOTAL_SCENES = ["cars", "library", "bakery", "park"]


def combined_total(rng: random.Random, seed: int, *, scene=None, m=None, a=None,
                   x=None, fmt=None, wrongs=None) -> Item:
    """x + (m*x + a) = total: the smaller amount."""
    scene = scene or rng.choice(TOTAL_SCENES)
    m = Q(rng.randint(2, 5) if m is None else m)
    a = Q(rng.randint(3, 40) if a is None else a)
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
    }
    P = {"kind": "lin1_combined_total", "scene": scene, "m": float(m), "a": float(a),
         "total": float(T)}
    rationale = (f"If x is the smaller amount, the other is {num(m)}x + {num(a)}, so "
                 f"x + {num(m)}x + {num(a)} = {num(T)}, {num(m + 1)}x = {num(T - a)} and "
                 f"x = {num(x)}.")
    return _finish("lin1.combined_total", "linear equation in context", "medium", seed,
                   sent(stem), fmt, x, _named(x, pool, wrongs), rationale, P, rng,
                   positive=True, whole=wrongs is None)


# ------------------------- a(E) + b = c(E) + d, with E = p - q*v, and E is asked

def chunk_expression(rng: random.Random, seed: int, *, var=None, p=None, q=None,
                     a=None, b=None, c=None, d=None, lead=None, fmt=None,
                     wrongs=None) -> Item:
    """The unknown appears only inside one expression, so solve for the expression."""
    var = var or rng.choice(VARS)
    lead = rng.random() < 0.6 if lead is None else lead     # p - q*v, else q*v + p
    p = Q(rng.randint(1, 12) if p is None else p)
    q = Q(rng.randint(2, 7) if q is None else q)
    a = Q(rng.randint(3, 12) if a is None else a)
    c = Q(rng.choice([i for i in range(2, 12) if i != int(a)]) if c is None else c)
    if a == c:
        raise ItemError("the expression cancels")
    if b is None or d is None:
        x0 = Q(rng.choice([i for i in range(-8, 9) if i]))
        e0 = (p - q * x0) if lead else (q * x0 + p)
        b = Q(rng.randint(-15, 20))
        d = b + (a - c) * e0
    b, d = Q(b), Q(d)
    e0 = (d - b) / (a - c)
    x0 = (p - e0) / q if lead else (e0 - p) / q
    if e0 == 0 or x0 == 0 or abs(e0) == abs(x0):
        raise ItemError("the expression and the unknown must differ")
    inner = (f"{num(p)} {MINUS} {term(q, var)}" if lead else side(q, p, var))

    def with_const(coef, k):
        head = paren(coef, inner)
        if k == 0:
            return head
        return f"{head} + {num(k)}" if k > 0 else f"{head} {MINUS} {num(-k)}"

    eq = eq_of(with_const(a, b), with_const(c, d))
    stem = sent(f"If {eq}, what is the value of {inner}?")
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    pool = {
        "sign": Mis(f"changed the sign of the value of {inner}", -e0),
        "solved": Mis(f"solved for {var} but the question asked for {inner}", x0),
        "neg_solved": Mis(f"solved for {var} and changed its sign", -x0),
        "added_consts": Mis("added the two constants instead of subtracting one from "
                            "the other", (d + b) / (a - c)),
        "added_coefs": Mis("added the two coefficients of the expression instead of "
                           "subtracting", (d - b) / (a + c)),
    }
    P = {"kind": "lin1_chunk_expr", "lead": bool(lead), "p": float(p), "q": float(q),
         "a": float(a), "b": float(b), "c": float(c), "d": float(d)}
    shift = f"{num(d)} − {num(b)}" if b >= 0 else f"{num(d)} + {num(-b)}"
    rationale = (f"Treat {inner} as one quantity: {num(a)} of it minus {num(c)} of it is "
                 f"{shift}, so {paren(a - c, inner)} = {num(d - b)} and "
                 f"{inner} = {num(e0)}.")
    return _finish("lin1.chunk_expression", "linear equation", "medium", seed, stem,
                   fmt, e0, _named(e0, pool, wrongs), rationale, P, rng)


# ----------------------------------- two kinds of item bought for one total

TWO_SCENES = ["party", "supplies", "garden", "snacks"]


def context_two_items(rng: random.Random, seed: int, *, scene=None, p1=None, n1=None,
                      p2=None, total=None, name=None, fmt=None, wrongs=None) -> Item:
    """p1*n1 + p2*u = total: the count of the second item."""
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
    }
    P = {"kind": "lin1_context_two_items", "scene": scene, "p1": float(p1),
         "n1": float(n1), "p2": float(p2), "total": float(T)}
    rationale = (f"The first item cost {num(n1)} × ${num(p1)} = ${num(p1 * n1)}, which "
                 f"leaves ${num(T - p1 * n1)} for the second, at ${num(p2)} each: "
                 f"{num(key)}.")
    return _finish("lin1.context_two_items", "linear equation in context", "easy", seed,
                   sent(stem), fmt, key, _named(key, pool, wrongs), rationale, P, rng,
                   positive=True, whole=wrongs is None)
