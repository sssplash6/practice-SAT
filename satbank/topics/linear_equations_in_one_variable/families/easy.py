"""The easy tier (math wave m1, work item B).

Thirty of the topic's sixty-five official items are easy, but most of them are
reproduced by templates whose free draws are medium, so a student asking for
easy practice got one easy draw in six. These templates are modelled on the
official easy items themselves: one step, friendly numbers, a direct question.

  context_part_easy1      a total and one part are given; find the other part
                          (1.6, the flags)
  context_rate_easy2      equal groups or a constant rate; one division (1.7,
                          8x = 88, told as a situation)
  then_value_easy1        the asked expression is the given one, scaled or
                          shifted (1.18, 1.23, 1.25, 1.30)
  count_solutions_easy1   one solution, none, or every number, at a glance
                          (1.8)
  identity_constant_easy1 match the two sides of an identity (1.17)
  model_easy1             which equation says this sentence (1.26, 1.5)
  distribute_easy1        one bracket, then solve (1.21, 1.11)

Each keeps its wrong answers as a named pool, so a caller can name the three it
wants, and never lets `assemble` patch a short pool with unnamed near-misses.
Nothing here calls a helper an existing template calls in a way that could
change it: the kit's renderers are read-only.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .kit import (VARS, choices, count_reasons, eq_of, frame_stem, griddable, num,
                  paren, pick, sent, side, spr_mistakes, term)

__all__ = ["context_part", "context_rate", "then_value_easy", "count_solutions_easy",
           "identity_constant_easy", "model_easy", "distribute_easy"]

NAMES = ["Ana", "Jamal", "Priya", "Luis", "Mei", "Owen", "Fatima", "Carlos", "Hana",
         "Ben"]


def _named(key, pool: dict, wrongs) -> list[Mis]:
    """The pool's misconceptions, minus any that land on the key or repeat one.

    Fewer than three left would let `assemble` fill the gap with an arithmetic
    near-miss nobody can explain to the student who picked it, so the draw is
    refused instead.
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


def _finish(name: str, skill: str, seed: int, stem: str, fmt: str, key, mistakes,
            rationale: str, P: dict, rng: random.Random) -> Item:
    ex = E(Q(key))
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this grid-in answer would not be enterable")
        return Item(name, skill, "easy", seed, stem, "spr", ex, ex.gridin(), rationale,
                    params=P, spr_mistakes=spr_mistakes(ex, mistakes))
    ch, tex, why, letter = choices(ex, mistakes, rng)
    return Item(name, skill, "easy", seed, stem, "mcq", ex, letter, rationale, ch, why,
                tex, params=P)


# ------------------------------------------------- a total and one of its parts

PART_SCENES = ["shirts", "bus", "trail", "bicycle", "game", "rain", "seeds", "charity"]

PART_POOL = {
    "part": "reported the part that was given instead of the part asked for",
    "total": "reported the total given in the problem",
    "sum": "added the two numbers instead of subtracting",
}


def context_part(rng: random.Random, seed: int, *, scene=None, fmt=None, wrongs=None,
                 **kw) -> Item:
    """total = part + unknown: one subtraction."""
    scene = scene or rng.choice(PART_SCENES)
    g = lambda k_, d: Q(kw[k_]) if k_ in kw else Q(d)                   # noqa: E731
    name = kw.get("name", rng.choice(NAMES))

    if scene == "shirts":
        total, part = g("total", rng.randint(20, 60)), g("part", rng.randint(6, 45))
        c1, c2 = rng.sample(["red", "white", "blue", "green", "gray"], 2)
        stem = (f"A club ordered {num(total)} T-shirts for its members, and each shirt "
                f"was either {c1} or {c2}. Of the shirts ordered, {num(part)} were {c1}. "
                f"How many {c2} shirts did the club order?")
    elif scene == "bus":
        part, total = g("part", rng.randint(8, 30)), g("total", rng.randint(15, 52))
        stem = (f"A city bus had {num(part)} passengers when it left a station. At the "
                f"next stop, some passengers got on the bus and no passengers got off. "
                f"The bus then had {num(total)} passengers. How many passengers got on "
                f"the bus at that stop?")
    elif scene == "trail":
        total, part = g("total", rng.randint(8, 30)), g("part", rng.randint(2, 25))
        stem = (f"A hiking trail is {num(total)} kilometers (km) long. A hiker has "
                f"already walked {num(part)} km of the trail. How many more kilometers "
                f"must the hiker walk to finish the trail?")
    elif scene == "bicycle":
        total = g("total", 5 * rng.randint(24, 90))
        part = g("part", 5 * rng.randint(4, 80))
        stem = (f"{name} wants to buy a bicycle that costs ${num(total)}. So far, {name} "
                f"has saved ${num(part)}. How many more dollars does {name} need to save "
                f"to buy the bicycle?")
    elif scene == "game":
        total, part = g("total", rng.randint(40, 110)), g("part", rng.randint(15, 60))
        stem = (f"A basketball team scored {num(total)} points in a game. The team scored "
                f"{num(part)} points in the first half of the game. How many points did "
                f"the team score in the second half?")
    elif scene == "rain":
        total, part = g("total", rng.randint(12, 90)), g("part", rng.randint(4, 70))
        stem = (f"A weather station recorded a total of {num(total)} millimeters (mm) of "
                f"rain over two days. On the first day, the station recorded {num(part)} "
                f"mm of rain. How many millimeters of rain did the station record on the "
                f"second day?")
    elif scene == "charity":                            # Bluebook t7.m2.1
        total, part = g("total", rng.randint(40, 300)), g("part", rng.randint(10, 250))
        stem = (f"A total of {num(total)} people contributed to a charity event as either "
                f"a donor or a volunteer. {num(part)} people contributed as a donor. How "
                f"many people contributed as a volunteer?")
    else:                                               # seeds
        total, part = g("total", 10 * rng.randint(5, 30)), g("part", rng.randint(20, 250))
        stem = (f"A community garden received a donation of {num(total)} seed packets. "
                f"The gardeners planted the seeds from {num(part)} of the packets in the "
                f"spring and saved the rest for the fall. How many seed packets did the "
                f"gardeners save for the fall?")
    if not 0 < part < total:
        raise ItemError("the part must be smaller than the total")
    key = total - part
    if key < 3:
        raise ItemError("one or two left over is no question")
    if key == part:
        raise ItemError("the two parts are equal, so one wrong answer is the key")
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    pool = {"part": Mis(PART_POOL["part"], part), "total": Mis(PART_POOL["total"], total),
            "sum": Mis(PART_POOL["sum"], total + part)}
    P = {"kind": "lin1_context_part", "scene": scene, "total": float(total),
         "part": float(part)}
    rationale = (f"The two parts make up the whole, so {num(part)} + u = {num(total)}, "
                 f"where u is the part asked for, and u = {num(total)} − {num(part)} = "
                 f"{num(key)}.")
    return _finish("lin1.context_solve_easy1", "linear equation in context", seed,
                   sent(stem), fmt, key, _named(key, pool, wrongs), rationale, P, rng)


# -------------------------------------------------- equal groups, a constant rate

RATE_SCENES = ["printer", "tickets", "boxes", "cyclist", "laps", "bulbs"]

RATE_POOL = {
    "sub_rate": "subtracted the rate from the total instead of dividing by it",
    "add_rate": "added the rate to the total instead of dividing by it",
    "times_rate": "multiplied by the rate instead of dividing by it",
    "total": "reported the total given in the problem",
}


def context_rate(rng: random.Random, seed: int, *, scene=None, fmt=None, wrongs=None,
                 **kw) -> Item:
    """rate * unknown = total: one division."""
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
    if total * r > 9999:
        # 704 against 11 is an option a student might reach; a seven-digit
        # product against 19 is crossed out without any algebra
        del pool["times_rate"]
    P = {"kind": "lin1_context_rate", "scene": scene, "rate": float(r),
         "total": float(total)}
    rationale = (f"{num(r)}u = {num(total)}, where u is the number asked for, so "
                 f"u = {num(total)} ÷ {num(r)} = {num(u)}.")
    return _finish("lin1.context_solve_easy2", "linear equation in context", seed,
                   sent(stem), fmt, u, _named(u, pool, wrongs), rationale, P, rng)


# ------------------------------------------- the asked expression, from the given

THEN_SHAPES = ["scale", "shift", "times", "divide", "scale_shift"]


def then_value_easy(rng: random.Random, seed: int, *, shape=None, var=None, a=None,
                    b=None, d=None, m=None, k=None, frame=None, fmt=None,
                    wrongs=None) -> Item:
    """The asked expression is a multiple or a shift of the given side."""
    shape = shape or rng.choice(THEN_SHAPES)
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(["if_value", "if_value", "displayed_then"])
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if shape == "scale":                        # a*v = d, ask (m*a)*v
        a = Q(rng.randint(2, 9) if a is None else a)
        d = Q(a * rng.randint(2, 12) if d is None else d)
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
        }
        why = (f"{eq} gives {term(a, var)} = {num(d - b)}, so {expr} = {num(d - b)}"
               f"{' + ' if k > 0 else ' − '}{num(abs(k))} = {num(key)}.")
    elif shape == "scale_shift":                # a*v + b = d, ask (m*a)*v + m*b
        a = Q(rng.randint(2, 6) if a is None else a)
        b = Q(rng.choice([i for i in range(-9, 13) if i]) if b is None else b)
        d = Q(a * rng.randint(1, 10) + b if d is None else d)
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
        d = Q(b + rng.randint(2, 40) if d is None else d)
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
    P = {"kind": "lin1_then_easy", "shape": shape, "a": float(a), "b": float(b),
         "d": float(d), "m": float(m or 0), "k": float(k)}
    return _finish("lin1.then_value_easy1", "linear equation", seed, stem, fmt, key,
                   _named(key, pool, wrongs), why, P, rng)


# ------------------------------------------------ how many solutions, at a glance

COUNT_WORDS = {
    "text": {"one": "Exactly one", "many": "Infinitely many", "none": "Zero",
             "two": "Exactly two"},
    "digit": {"one": "Exactly 1", "many": "Infinitely many", "none": "None",
              "two": "Exactly 3"},
}


def count_solutions_easy(rng: random.Random, seed: int, *, outcome=None, var=None,
                         words=None, frame=None, a=None, b=None, c=None,
                         flip=None, mirror=None) -> Item:
    """The equation is short enough to see its solution set without solving."""
    outcome = outcome or rng.choice(["one", "one", "none", "many"])
    var = var or rng.choice(VARS)
    # "None" as an option reads to the prose check as an unrendered value, so
    # free draws spell the counts out, as the parent's free draws do
    words = words or "text"
    frame = frame or rng.choice(["inline", "above", "given"])
    flip = rng.random() < 0.4 if flip is None else flip
    # The same side printed twice (Bluebook t10.m2.12 prints 66x = 66x): every
    # value works, and seeing that without moving a term is the whole item.
    mirror = (outcome == "many" and rng.random() < 0.3) if mirror is None else mirror
    a = Q(rng.randint(2, 9) if a is None else a)
    b = Q(rng.choice([i for i in range(-12, 16) if i]) if b is None else b)
    if outcome == "one":                        # a*v + b = c
        c = Q(a * rng.randint(-4, 9) + b if c is None else c)
        lhs, rhs = side(a, b, var), num(c)
        m1, k1, m2, k2 = a, b, Q(0), c
    elif outcome == "none":                     # a*v + b = a*v + c
        c = Q(b + rng.choice([-7, -5, -3, -2, 2, 3, 5, 7]) if c is None else c)
        if c == b:
            raise ItemError("equal constants make an identity")
        lhs, rhs = side(a, b, var), side(a, c, var)
        m1, k1, m2, k2 = a, b, a, c
    elif mirror:                                # a*v + b = a*v + b
        c = b
        lhs = rhs = side(a, b, var)
        m1, k1, m2, k2 = a, b, a, b
    else:                                       # a(v + b) = a*v + a*b
        c = Q(a * b if c is None else c)
        lhs, rhs = paren(a, side(1, b, var)), side(a, c, var)
        m1, k1, m2, k2 = a, a * b, a, c
    if flip:
        lhs, rhs = rhs, lhs
        m1, k1, m2, k2 = m2, k2, m1, k1
    eq = eq_of(lhs, rhs)
    truth = "one" if m1 != m2 else ("many" if k1 == k2 else "none")
    if truth != outcome:
        raise ItemError("the draw does not have the solution set it was asked for")
    w = COUNT_WORDS[words]
    stem = sent({"inline": f"How many solutions does the equation {eq} have?",
                 "above": f"{eq} How many solutions exist to the equation shown above?",
                 "given": f"{eq} How many solutions does the given equation have?"}[frame])
    names = count_reasons(truth, var, w["two"], one_sided=0 in (m1, m2))
    mistakes = [Mis(names[t], w[t]) for t in ("one", "none", "many", "two")
                if t != truth]
    ch, why, letter = assemble_text(w[truth], mistakes, rng)
    said = {"one": "exactly one solution", "none": "no solution",
            "many": "infinitely many solutions"}[truth]
    if truth == "one":
        rationale = (f"The unknown appears on one side only, so {eq} has exactly one "
                     f"solution, {var} = {num((k2 - k1) / (m1 - m2))}.")
    elif truth == "none":
        rationale = (f"Subtracting {term(a, var)} from both sides leaves {num(k1)} = "
                     f"{num(k2)}, which is false, so the equation has {said}.")
    elif mirror:
        rationale = (f"The two sides are the same expression, so every value of {var} "
                     f"works: the equation has {said}.")
    else:
        rationale = (f"Distributing gives {side(a, a * b, var)} on both sides, so every "
                     f"value of {var} works: the equation has {said}.")
    P = {"kind": "lin1_count_easy", "words": words, "m1": float(m1), "k1": float(k1),
         "m2": float(m2), "k2": float(k2)}
    return Item("lin1.count_solutions_easy1", "solution set", "easy", seed, stem, "mcq",
                E(1), letter, rationale, ch, why, ch, params=P)


# ------------------------------------------- the constant that makes an identity

CONSTS = ["k", "a", "b", "c", "r", "s"]


def identity_constant_easy(rng: random.Random, seed: int, *, shape=None, var=None,
                           letter=None, a=None, c=None, flip=None, fmt=None,
                           wrongs=None) -> Item:
    """Infinitely many solutions: the two sides must match term by term."""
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
        }
        P = {"shape": shape, "a": float(a), "c": float(c)}
    if flip:
        lhs, rhs = rhs, lhs
    eq = eq_of(lhs, rhs)
    stem = sent(f"{eq} In the given equation, {letter} is a constant. If the equation has "
                f"infinitely many solutions, what is the value of {letter}?")
    P.update({"kind": "lin1_identity_easy", "flip": bool(flip)})
    what = "constant terms" if shape == "const" else "coefficients of " + var
    rationale = (f"The equation is true for every {var} only when the two sides are the "
                 f"same expression, so the {what} must match: {letter} = {num(key)}.")
    if fmt == "spr" and key.denominator != 1:
        raise ItemError("this grid-in answer would not be enterable")
    return _finish("lin1.identity_constant_easy1", "solution set", seed, stem, fmt, key,
                   _named(key, pool, wrongs), rationale, P, rng)


def sign_free(head: str, c: Q) -> str:
    """'kx + 5' or 'kx − 5': a letter term, then a signed constant."""
    return f"{head} + {num(c)}" if c > 0 else f"{head} − {num(-c)}"


# ------------------------------------------------- which equation says the words

MODEL_SHAPES = ["times", "more_than", "less_than", "tickets", "boxes"]


def model_easy(rng: random.Random, seed: int, *, shape=None, var=None, a=None, t=None,
               wrongs=None) -> Item:
    """One operation, translated: which equation represents the sentence?"""
    shape = shape or rng.choice(MODEL_SHAPES)
    var = var or rng.choice(["x", "n", "y", "p", "t"])
    name = rng.choice(NAMES)
    if shape == "times":                        # a*v = t
        a = Q(rng.randint(3, 12) if a is None else a)
        t = Q(a * rng.randint(2, 15) if t is None else t)
        stem = f"{num(a)} times a number {var} is equal to {num(t)}."
        key = f"{num(a)}{var} = {num(t)}"
        root = t / a
        pool = {
            "added": (Mis("added the number instead of multiplying by it",
                          f"{var} + {num(a)} = {num(t)}"), t - a),
            "divided": (Mis("divided by the number instead of multiplying by it",
                            f"{var}/{num(a)} = {num(t)}"), t * a),
            "swapped": (Mis("swapped the multiplier and the result",
                            f"{num(t)}{var} = {num(a)}"), a / t),
        }
    elif shape == "more_than":                  # v + a = t
        a = Q(rng.randint(3, 25) if a is None else a)
        t = Q(a + rng.randint(2, 60) if t is None else t)
        stem = f"{num(a)} more than a number {var} is {num(t)}."
        key = f"{var} + {num(a)} = {num(t)}"
        root = t - a
        pool = {
            "multiplied": (Mis("multiplied by the number instead of adding it",
                               f"{num(a)}{var} = {num(t)}"), t / a),
            "subtracted": (Mis("read \"more than\" as a subtraction",
                               f"{var} − {num(a)} = {num(t)}"), t + a),
            "swapped": (Mis("swapped the number added and the result",
                            f"{var} + {num(t)} = {num(a)}"), a - t),
        }
    elif shape == "less_than":                  # v - a = t
        a = Q(rng.randint(3, 25) if a is None else a)
        t = Q(rng.randint(2, 60) if t is None else t)
        stem = f"{num(a)} less than a number {var} is {num(t)}."
        key = f"{var} − {num(a)} = {num(t)}"
        root = t + a
        pool = {
            "reversed": (Mis("subtracted the number from the given amount instead of "
                             "the other way round", f"{num(a)} − {var} = {num(t)}"), a - t),
            "added": (Mis("read \"less than\" as an addition",
                          f"{var} + {num(a)} = {num(t)}"), t - a),
            "multiplied": (Mis("multiplied by the number instead of subtracting it",
                               f"{num(a)}{var} = {num(t)}"), t / a),
        }
    elif shape == "tickets":                    # a*v = t, in dollars
        a = Q(rng.randint(4, 20) if a is None else a)
        t = Q(a * rng.randint(2, 12) if t is None else t)
        stem = (f"Each ticket to a science museum costs ${num(a)}. {name} spent a total "
                f"of ${num(t)} on {var} tickets to the museum.")
        key = f"{num(a)}{var} = {num(t)}"
        root = t / a
        pool = {
            "added": (Mis("added the price to the number of tickets instead of "
                          "multiplying", f"{var} + {num(a)} = {num(t)}"), t - a),
            "divided": (Mis("divided the number of tickets by the price",
                            f"{var}/{num(a)} = {num(t)}"), t * a),
            "swapped": (Mis("multiplied the number of tickets by the total instead of "
                            "by the price", f"{num(t)}{var} = {num(a)}"), a / t),
        }
    else:                                       # boxes: a*v = t
        a = Q(rng.choice([6, 8, 10, 12, 20, 24]) if a is None else a)
        t = Q(a * rng.randint(3, 20) if t is None else t)
        stem = (f"A teacher has {var} boxes of pencils. Each box holds {num(a)} pencils, "
                f"and the teacher has {num(t)} pencils in all.")
        key = f"{num(a)}{var} = {num(t)}"
        root = t / a
        pool = {
            "added": (Mis("added the pencils in one box to the number of boxes instead "
                          "of multiplying", f"{var} + {num(a)} = {num(t)}"), t - a),
            "divided": (Mis("divided the number of boxes by the pencils in each box",
                            f"{var}/{num(a)} = {num(t)}"), t * a),
            "swapped": (Mis("multiplied the number of boxes by the total instead of by "
                            "the pencils in each box", f"{num(t)}{var} = {num(a)}"),
                        a / t),
        }
    if a == t:
        raise ItemError("two options would read the same")
    # Two equations with the same solution say the same thing about the number,
    # however differently they print, so a wrong one that shares the key's
    # solution would be a second right answer.
    if any(r_ == root for _, r_ in pool.values()):
        raise ItemError("a wrong equation would have the same solution as the key")
    keys = list(pool) if wrongs is None else list(wrongs)
    mistakes = [pool[k][0] for k in keys]
    ch, why, letter = assemble_text(key, mistakes, rng)
    stem = sent(f"{stem} Which equation represents this situation?")
    P = {"kind": "lin1_model_easy", "shape": shape, "var": var, "a": float(a),
         "t": float(t)}
    rationale = f"The sentence says exactly {key}, which gives {var} = {num(root)}."
    return Item("lin1.model_context_easy1", "modelling", "easy", seed, stem, "mcq",
                E(1), letter, rationale, ch, why, ch, params=P)


# ---------------------------------------------------------- one bracket, then solve

DIST_FRAMES = ["displayed", "satisfies", "solution_to", "value_solution", "if_value"]


def distribute_easy(rng: random.Random, seed: int, *, var=None, a=None, b=None,
                    c=None, flip=None, frame=None, fmt=None, wrongs=None) -> Item:
    """a(v + b) = c: one bracket, friendly numbers, a whole-number answer."""
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(DIST_FRAMES)
    flip = rng.random() < 0.25 if flip is None else flip
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    a = Q(rng.randint(2, 9) if a is None else a)
    b = Q(rng.choice([i for i in range(-9, 10) if i]) if b is None else b)
    c = Q(a * (rng.randint(1, 15) + b) if c is None else c)
    x0 = c / a - b
    if x0 == 0 or c == 0 or x0.denominator != 1:
        raise ItemError("a zero or fractional answer is not an easy item")
    left, right = paren(a, side(1, b, var)), num(c)
    eq = eq_of(right, left) if flip else eq_of(left, right)
    pool = {
        "no_undo": Mis("divided by the number outside the parentheses but did not "
                       "undo the number inside", c / a),
        "partial": Mis("multiplied only the unknown by the number outside the "
                       "parentheses", (c - b) / a),
        "wrong_way": Mis("added the number inside the parentheses instead of "
                         "subtracting it" if b > 0 else
                         "subtracted the number inside the parentheses instead of "
                         "adding it", c / a + b),
        "times": Mis("multiplied by the number outside the parentheses instead of "
                     "dividing", c * a - b),
    }
    stem = frame_stem(frame, eq, var)
    P = {"kind": "lin1_distribute_easy", "a": float(a), "b": float(b), "c": float(c)}
    rationale = (f"Dividing both sides by {num(a)} gives {side(1, b, var)} = {num(c / a)}, "
                 f"so {var} = {num(x0)}.")
    return _finish("lin1.distribute_easy1", "linear equation", seed, stem, fmt, x0,
                   _named(x0, pool, wrongs), rationale, P, rng)
