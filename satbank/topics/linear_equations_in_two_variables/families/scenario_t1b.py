"""Scenario-driven siblings, task 3 wave 2 for this topic (spec/meeting-2026-12-07/scenarios/WAVE2.md).

Same contract as scenario_t1.py (the parent's mathematics, frames, tiers and named wrong answers; the situation from
the scenario library, one case per seed). The small helpers are copied rather than imported, so a change to
scenario_t1.py never moves these templates.

  le2.interpret_excess_alt3           initial_rate  what k means in y - ax = k (easy MCQ). Family le2.interpret_excess;
                                                    built on the corrected le2.interpret_excess_alt2 (the four
                                                    readings: a count, the whole of y, the term ax, the constant)
  le2.interpret_constant_alt1_alt2    two_item      what a whole term ax or by stands for (easy MCQ).
                                                    Parent le2.interpret_constant_alt1 (bb.py)
  le2.substitute_alt2                 two_item      one count given, the other asked (easy MCQ and grid-in).
                                                    Parent le2.substitute (solve.py), its standard-form frames
  le2.interpret_point_alt2            two_item      what (x, y) = (X, Y) says (easy MCQ, the parent's pair frame)
                                      shape         what a point on a perimeter line says (medium MCQ, the
                                                    parent's graph frame). Parent le2.interpret_point
  le2.coef_gap_mcq_alt4               two_item      how much more one item is worth (medium MCQ). Family
                                                    le2.coef_gap_mcq; built on the corrected le2.coef_gap_mcq_alt2
                                                    (its pool and its way of drawing the gap so the key lands at
                                                    every letter)

le2.material_table is not here: its item is a table of four rock types with two rates each, and no structure
carries four kinds of one thing.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....scenarios import draw, fill, pick, units
from ..common import MINUS, choose, coef_text, dec, ex, numtext, q, sig, std_text, text_item

__all__ = ["interpret_excess_alt3", "interpret_constant_alt1_alt2", "substitute_alt2", "interpret_point_alt2",
           "coef_gap_mcq_alt4"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ helpers (copies, see the docstring)

def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _case(rng, structure, ok, case_id):
    return pick(rng, structure, upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _of(meas: str) -> str:
    """'the price of each ticket' but 'the fee for each license', 'the charge for each cleaning' (reviewer)."""
    return "for" if meas.split()[-1] in ("fee", "charge", "toll", "rate") else "of"


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _in_limits(case, name, v) -> bool:
    lo, hi = case.limits.get(name, (0, 10 ** 9))
    return Q(str(lo)) <= v <= Q(str(hi))


def _whole(rng, case, role) -> Q:
    grid = [v for v in case.roles[role].grid() if v.denominator == 1]
    if not grid:
        raise ItemError(f"{case.id}: {role} has no whole-number value")
    return grid[rng.randrange(len(grid))]


def _ti_ok(case) -> bool:
    """Both items measured in one printable unit, a measure that reads 'the <measure> of each <item>', and
    definitions that are counts ('the number of ...'), so a term's amount can be named from them."""
    ua, ub = case.roles["price_a"].unit, case.roles["price_b"].unit
    m = case.text.get("measure", "")
    return (ua == ub and ua not in ("count", "percent") and bool(m) and not m.startswith("number")
            and m.split()[-1] != "value"     # a coin's "value" needs a collector's framing (blind solve)
            and case.text["a_def"].startswith("the number of ") and case.text["b_def"].startswith("the number of "))


def _money(case) -> bool:
    return case.roles["price_a"].unit == "dollar"


def _unit(case):
    return units.unit(case.roles["price_a"].unit)


def _total_label(case) -> str:
    if _money(case):
        return "total amount of money"
    m = case.text["measure"]
    return m if m.startswith("total") else f"total {m}"


_SYMBOL = {"gram": "g", "meter": "m", "second": "s", "hour": "h", "liter": "l", "kilogram": "k"}


def _letters(role_a, role_b, other_units=()):
    """The case's letters, unless they read as the axes swapped, as a pronoun, or as the unit symbol of another
    quantity on the page (g for figurines beside grams, blind solve)."""
    u, v = role_a.letter, role_b.letter
    if not (len(u) == 1 and len(v) == 1 and u.isalpha() and v.isalpha() and u != v) or {u, v} & {"a", "i", "I"}:
        return "x", "y"
    if u == "y" or v == "x":
        return "x", "y"
    for letter, role in ((u, role_a), (v, role_b)):
        if letter != _SYMBOL.get(role.unit) and letter in {_SYMBOL.get(n_) for n_ in other_units}:
            return "x", "y"
    return u, v


def _eq_places(case, *vals):
    """Two places for money with cents; any other unit prints its own shortest decimal (no '31.00 pounds')."""
    if all(Q(v).denominator == 1 for v in vals) or case.roles["price_a"].unit != "dollar":
        return None
    return 2


def _spread(key, mistakes, rng, prefer=None):
    """Which three named mistakes print (as in scenario_t1.py): the number below the key is drawn among the counts
    the pool can make, then the mistakes; options stay ascending and no filler is used."""
    seen, below, above = {float(key)}, [], []
    for m in mistakes:
        if m.value is None:
            continue
        v = float(m.value)
        if any(abs(v - o) < 1e-9 for o in seen) or v <= 0:
            continue
        if not float(key) / 50 < v < float(key) * 50:
            continue
        seen.add(v)
        (below if v < float(key) else above).append(m)
    feas = [p for p in range(4) if p <= len(below) and 3 - p <= len(above)]
    if not feas:
        raise ItemError("too few named mistakes to print three")
    weights = [(prefer or {}).get(p, 1) for p in feas]
    p = rng.choices(feas, weights)[0]
    return rng.sample(below, p) + rng.sample(above, 3 - p)


def _spread_off_page(key, mistakes, rng, page, prefer, reroll_unless_last=0.0, span=50):
    """As _spread, but never three wrong options that are all numbers the stem prints (review): the triple is
    drawn among those with at least one worked-out number, by how many of them fall below the key."""
    from itertools import combinations
    seen, ok = {float(key)}, []
    for m in mistakes:
        if m.value is None:
            continue
        v = float(m.value)
        if any(abs(v - o) < 1e-9 for o in seen) or v <= 0 or not float(key) / span < v < float(key) * span:
            continue
        seen.add(v)
        ok.append(m)
    byp = {}
    for trio in combinations(ok, 3):
        if all(q(m.value) in page for m in trio):
            continue
        byp.setdefault(sum(float(m.value) < float(key) for m in trio), []).append(trio)
    if not byp:
        raise ItemError("every wrong option would be a number the stem prints")
    # few draws can print three worked-out-or-printed numbers below the key with one worked out, so a draw that
    # cannot is drawn again this often (the numbers change, not the options' order)
    if 3 not in byp and rng.random() < reroll_unless_last:
        raise ItemError("drawn again so the key can sit last often enough")
    feas = sorted(byp)
    p = rng.choices(feas, [prefer.get(x, 1) for x in feas])[0]
    return list(byp[p][rng.randrange(len(byp[p]))])


def _things(def_: str) -> str:
    """'the number of cartons of eggs sold' -> 'cartons of eggs sold'."""
    return def_[len("the number of "):]


# ================================================== le2.interpret_excess_alt3

def _ir_ok(case) -> bool:
    return case.sign == 1 and case.roles["fixed"].unit == case.roles["rate"].unit


def interpret_excess_alt3(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """y - ax = k: y is the whole amount, ax the part that comes from x, so k is the part that does not."""
    case = _case(rng, "initial_rate", _ir_ok, case_id)
    A, K = draw(rng, case, "rate"), draw(rng, case, "fixed")
    if A <= 0 or K <= 0 or A == K:
        raise ItemError("the rate and the constant must be different positive amounts")
    X, Y = _letters(case.roles["x"], case.roles["y"], (case.roles["fixed"].unit, case.roles["rate"].unit))
    money = case.roles["rate"].unit == "dollar"

    def n(v):
        v = Q(v)
        return dec(v, 2) if money and v.denominator != 1 else dec(v)
    eq = f"{Y} {MINUS} {X if A == 1 else n(A) + X} = {n(K)}"
    fixed, xdef, ydef = case.roles["fixed"].label, case.text["x_def"], case.text["y_def"]
    # (review) the case's setup sentence, not only its scene: x_def and y_def name things the setup introduces
    # ("the number of workdays since the break", "since then"), and without it those nouns have no referent.
    # The setup prints the constant as the fee or starting amount it is; the options still have to be read.
    xmid = xdef + "," if re.search(r", in [a-z ]+$", xdef) else xdef        # 'the length of the trip, in miles,'
    stem = (f"{fill(case, 'setup', {'fixed': K, 'rate': A})} The equation {eq} represents this situation, where "
            f"{X} is {xmid} and {Y} is {ydef}. What is the best interpretation of {n(K)} in this context?")
    term = X if A == 1 else n(A) + X
    # 'the total charge, in dollars' closes its aside before more words follow it
    ymid = ydef + "," if re.search(r", in [a-z ]+$", ydef) else ydef
    opts = {"count": _cap(xdef),
            "bought": f"{_cap(ymid)} for any value of {X}",
            "used": f"The part of {Y} that depends on {X}",
            "diff": f"{_cap(ymid)} when {X} is zero"}
    named = {"count": f"read the constant as {xdef}, but that number is {X}",
             "bought": f"read the constant as all of {Y}, which changes as {X} changes",
             "used": f"read the constant as the part of {Y} that comes from {X}, but that is the term {term}"}
    wrong = [Mis(named[r_], (opts[r_], sig(r_))) for r_ in ("count", "bought", "used")]
    why = (f"{term} is the part of {Y} that grows with {X}, and {Y} is all of it, so {eq} says {n(K)} is the "
           f"part that does not depend on {X}: the value of {Y} when {X} is zero, the {fixed}.")
    P = {"kind": "le2_excess_alt3", "a": _r(A), "k": _r(K), "case": case.id}
    return text_item("le2.interpret_excess_alt3", "reading a constant term", "easy", seed, stem, opts["diff"],
                     sig("diff"), wrong, rng, P, why)


# ================================================== le2.interpret_constant_alt1_alt2

def interpret_constant_alt1_alt2(rng: random.Random, seed: int, *, case_id=None, which=None) -> Item:
    """What a whole term ax or by stands for: an amount, not a count."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    A, B = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    which = which or rng.choice(["y", "y", "x"])
    if A <= 0 or 4 * B < 5 * A:
        raise ItemError("the second item has to be worth clearly more than the first")
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    if (B if which == "y" else A) == 1:
        raise ItemError("a term with coefficient 1 would print as 1x")                     # (review)
    places = _eq_places(case, A, B)
    eq = std_text(A, B, C, "x", "y", "dec", places, rhs=dec(C, 0 if C.denominator == 1 else 2))
    term = f"{dec(B if which == 'y' else A, places)}{which}"
    meas, unit = case.text["measure"], _unit(case)
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents this "
            f"situation, where x is {case.text['a_def']} and y is {case.text['b_def']}. Which is the best "
            f"interpretation of {term} in this context?")

    def o(kind, var):
        d_ = case.text["a_def" if var == "x" else "b_def"]
        text = (f"The total {meas}, in {unit.many}, of all the {_things(d_)}" if kind == "amount" else _cap(d_))
        return text, sig(kind, var)
    other = "x" if which == "y" else "y"
    key, ks = o("amount", which)
    wrong = [Mis("read the term as belonging to the other item", o("amount", other)),
             Mis(f"gave the count of items, which is {which} alone, rather than their {meas} together",
                 o("count", which)),
             Mis(f"gave the count of the other item rather than the {meas} of these", o("count", other))]
    why = (f"Each item counted by {which} has a {meas} of {dec(B if which == 'y' else A, places)}, so {term} is the "
           f"{meas} of all of them together.")
    P = {"kind": "le2_const_alt1_alt2", "mode": "term", "which": which, "a": _r(A), "b": _r(B), "c": _r(C),
         "case": case.id}
    return text_item("le2.interpret_constant_alt1_alt2", "reading a constant term", "easy", seed, stem, key, ks,
                     wrong, rng, P, why)


# ================================================== le2.substitute_alt2

def substitute_alt2(rng: random.Random, seed: int, *, case_id=None, fmt=None) -> Item:
    """A printed equation ax + by = c, one count given, the other asked for."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    fmt = fmt or rng.choice(["mcq", "mcq", "mcq", "mcq", "mcq", "spr", "spr", "spr"])   # the parent's 5 to 3
    # (review) the numbers are drawn again inside the case and format, so a rejected draw does not move the
    # parent's 5 to 3 share of formats
    err = None
    for _ in range(30):
        try:
            return _substitute_alt2_once(rng, seed, case, fmt)
        except ItemError as e:
            err = e
    raise err


def _substitute_alt2_once(rng, seed, case, fmt) -> Item:
    A, B = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    if A <= 0 or B <= A:
        raise ItemError("the a item is the cheaper one")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    # the asked count is the larger of the two in three draws of four: then the stated count is a named mistake
    # below the key, which the count-sized key otherwise rarely has
    larger = "y" if NB > NA else "x"
    solve = larger if rng.random() < 0.75 else ("x" if larger == "y" else "y")
    u, v = _letters(case.roles["n_a"], case.roles["n_b"], (case.roles["price_a"].unit,))
    places = _eq_places(case, A, B)
    eq = std_text(A, B, C, u, v, "dec", places, rhs=dec(C, 0 if C.denominator == 1 else 2))
    if solve == "y":
        g, key, coef_known, coef_ask = Q(NA), Q(NB), A, B
        gdef, hdef = case.text["a_def"], case.text["b_def"]
    else:
        g, key, coef_known, coef_ask = Q(NB), Q(NA), B, A
        gdef, hdef = case.text["b_def"], case.text["a_def"]
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents this "
            f"situation, where {u} is {case.text['a_def']} and {v} is {case.text['b_def']}. If {gdef} was "
            f"{numtext(g)}, what was {hdef}?")
    part, left = coef_known * g, C - coef_known * g
    mcq = fmt == "mcq"
    cands = [("gave the number the question already states", g),
             ("divided the total by what one of them accounts for without first taking off the other kind",
              C / coef_ask),
             ("took the other kind off the total but never divided by what one of them accounts for", left),
             ("subtracted the number of the other kind rather than what they account for", (C - g) / coef_ask),
             ("gave the total itself", C if mcq else None),
             ("divided the total by the two values added together, as though the two counts were equal",
              C / (A + B) if mcq else None),
             ("divided by the other kind's coefficient", left / coef_known),
             # (review) a worked-out number that can fall below the key, so the key can sit last without the
             # three wrong options all being numbers the stem prints
             ("put the stated number in for the wrong letter and solved for the other one",
              (C - coef_ask * g) / coef_known),
             ("gave what one of them accounts for rather than how many there are", coef_ask if mcq else None),
             ("gave what one of the other kind accounts for", coef_known if mcq else None),
             ("halved the total, as though the two kinds came in equal numbers", C / 2 if mcq else None)]
    seen, mistakes = {key}, []
    values = [q(x) for _, x in cands if x is not None]
    for reason, x in cands:
        if x is None:
            continue
        x = q(x)
        # a count: a wrong count that is not whole is no slip a student makes; a grid-in value two routes give
        # cannot say which route was taken
        if x in seen or x.denominator != 1 or x <= 0 or (not mcq and values.count(x) > 1):
            continue
        seen.add(x)
        mistakes.append(Mis(reason, ex(x)))
    why = (f"The {numtext(g)} of the given kind account for {dec(part)} of the {dec(C)}, which leaves {dec(left)} "
           f"for the other kind at {dec(coef_ask)} each: {numtext(key)}.")
    P = {"kind": "le2_substitute_alt2", "form": "standard", "solve": solve, "a": _r(A), "b": _r(B), "c": _r(C),
         "given": _r(g), "case": case.id}
    keyx = ex(key)
    if not mcq:
        if len(keyx.gridin()) > 6:
            raise ItemError("the answer does not fit a grid-in")
        return Item("le2.substitute_alt2", "substituting into a two-variable equation", "easy", seed, stem, "spr",
                    keyx, keyx.gridin(), why, params=P, spr_mistakes=gridin_mistakes(keyx, mistakes))
    # the asked count is usually smaller than the total, the coefficients and their quotients, so fewer named
    # mistakes fall below it: a draw that can print two or three below is taken that way more often
    # (review) three wrong options that are all numbers the stem prints (the stated count, the total, a
    # coefficient) leave the key as the one new number, found without the mathematics: at least one wrong option
    # must be a number the student has to work out
    picked = _spread_off_page(key, mistakes, rng, {q(g), q(C), q(coef_ask), q(coef_known)},
                              prefer={0: 2, 1: 1, 2: 3, 3: 30}, reroll_unless_last=0.7, span=12)
    choices, latex, reasons, letter = choose(keyx, picked, rng, signed=True, fillers="shift", named_only=True,
                                             fmt_value=lambda x_: numtext(q(x_)))
    return Item("le2.substitute_alt2", "substituting into a two-variable equation", "easy", seed, stem, "mcq", keyx,
                letter, why, choices, reasons, latex, params=P)


# ================================================== le2.interpret_point_alt2

def _rect_ok(case) -> bool:
    """A rectangle whose half perimeter stays small enough for a unit grid (the parent's figure)."""
    if case.extra.get("shape") != "rectangle":
        return False
    L, W = case.roles["length"], case.roles["width"]
    return L.unit == W.unit and Q(str(L.hi)) + Q(str(W.hi)) <= 36 and Q(str(L.step)).denominator == 1 \
        and Q(str(W.step)).denominator == 1


def interpret_point_alt2(rng: random.Random, seed: int, *, case_id=None, mode=None) -> Item:
    """What an ordered pair says about the two quantities it pairs up."""
    mode = mode or rng.choice(["pair", "graph"])
    if mode == "pair":
        case = _case(rng, "two_item", _ti_ok, case_id)
        A, B = draw(rng, case, "price_a"), draw(rng, case, "price_b")
        X, Y = Q(int(draw(rng, case, "n_a"))), Q(int(draw(rng, case, "n_b")))
        if X == Y:
            raise ItemError("the two counts must differ, or swapping them shows nothing")
        if not A < B:
            raise ItemError("the a item is the cheaper one")
        C = A * X + B * Y
        if not _in_limits(case, "total", C):
            raise ItemError("the total is outside what this situation takes in")
        places = _eq_places(case, A, B)
        eq = std_text(A, B, C, "x", "y", "dec", places, rhs=dec(C, 0 if C.denominator == 1 else 2))
        adef, bdef = case.text["a_def"], case.text["b_def"]
        xs, ys = numtext(X), numtext(Y)
        tot = _total_label(case)
        unit = case.roles["price_a"].unit
        stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents "
                f"this situation, where x is {adef} and y is {bdef}. What is the best interpretation of "
                f"(x, y) = ({xs}, {ys}) in this context?")
        opts = [(("xy", "yn"), f"If {adef} was {xs}, then {bdef} was {ys}."),
                (("xy", "total"), f"If {adef} was {xs}, then the {tot} was {units.qty(Y, unit)}."),
                (("yx", "yn"), f"If {adef} was {ys}, then {bdef} was {xs}."),
                (("yx", "total"), f"If {adef} was {ys}, then the {tot} was {units.qty(X, unit)}.")]
        want = ("xy", "yn")
        named = {("xy", "total"): "read the second coordinate as the total, though y is a count",
                 ("yx", "yn"): "read the pair in the wrong order, taking the first coordinate for y",
                 ("yx", "total"): "read the pair in the wrong order and the second coordinate as the total"}
        why = (f"x is listed first, so {xs} is {adef}; the pair then says what y, {bdef}, goes with it.")
        P = {"kind": "le2_point_alt2", "mode": mode, "a": _r(A), "b": _r(B), "x": _r(X), "y": _r(Y), "c": _r(C),
             "case": case.id}
        key = next(t for r_, t in opts if r_ == want)
        wrong = [Mis(named[r_], (t, sig(*r_))) for r_, t in opts if r_ != want]
        return text_item("le2.interpret_point_alt2", "reading an ordered pair", "easy", seed, stem, key,
                         sig(*want), wrong, rng, P, why)

    case = _case(rng, "shape", _rect_ok, case_id)
    X, Y = Q(int(draw(rng, case, "length"))), Q(int(draw(rng, case, "width")))
    half = X + Y
    if X <= 0 or Y <= 0 or X == Y:
        raise ItemError("the rectangle needs two different whole side lengths")
    if not _in_limits(case, "area", X * Y):
        raise ItemError("the area is outside what this object takes")
    P2 = 2 * half
    hi = int(half) + 2
    fig = coordinate_grid(0, hi, 0, hi, points=[(int(X), int(Y))], segments=[((0, int(half)), (int(half), 0))],
                          step=2 if hi <= 24 else 4)
    u = units.unit(case.roles["length"].unit)
    xs, ys = numtext(X), numtext(Y)
    what = case.text["what"]
    stem = (f"The graph in the xy-plane models the possible combinations of length x, in {u.many}, and width y, in "
            f"{u.many}, for {what} if it is a rectangle with a perimeter of {units.qty(P2, u.one)}. Which statement "
            f"is the best interpretation of the point ({xs}, {ys}) in this context?")
    q_ = lambda v: units.qty(v, u.one)                                                    # noqa: E731
    opts = [(("direct", "xy"), f"The length is {q_(X)}, and the width is {q_(Y)}."),
            (("direct", "yx"), f"The length is {q_(Y)}, and the width is {q_(X)}."),
            (("less", "yx"), f"The length is {q_(Y)} less than the perimeter, and the width is {q_(X)} less than "
                             f"the perimeter."),
            (("less", "xy"), f"The length is {q_(X)} less than the perimeter, and the width is {q_(Y)} less than "
                             f"the perimeter.")]
    want = ("direct", "xy")
    named = {("direct", "yx"): "read the coordinates in the wrong order, giving the width first",
             ("less", "yx"): "read the coordinates in the wrong order and as amounts short of the perimeter rather "
                             "than as the lengths themselves",
             ("less", "xy"): "read each coordinate as how far the side falls short of the perimeter rather than as "
                             "the side itself"}
    why = (f"The axes are the length and the width themselves, so a point on the line reads off directly: "
           f"x = {xs} goes with y = {ys}, and the two do give a perimeter of {units.qty(P2, u.one)}.")
    Pp = {"kind": "le2_point_alt2", "mode": mode, "x": _r(X), "y": _r(Y), "p": _r(P2), "case": case.id}
    key = next(t for r_, t in opts if r_ == want)
    wrong = [Mis(named[r_], (t, sig(*r_))) for r_, t in opts if r_ != want]
    return text_item("le2.interpret_point_alt2", "reading a point on a graph", "medium", seed, stem, key,
                     sig(*want), wrong, rng, Pp, why, figure=fig)


# ================================================== le2.coef_gap_mcq_alt4

GAP_WEIGHTS = {"low": 1, "mid": 1, "high": 1, "multiple": 3}


def _gap_kind(a, b):
    """Where the key b - a lands among the named wrong answers (le2.coef_gap_mcq_alt2's cases)."""
    if a < b < 2 * a:
        return "low"
    if 2 * a < b < 3 * a and (a + b) % 2 == 0:
        return "mid"
    if b > 3 * a and (a + b) % 2 == 0 and b % a != 0:
        return "high"
    if b % a == 0 and 4 <= b // a < a and (a + b) % 2 == 0:
        return "multiple"
    return None


def coef_gap_mcq_alt4(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """How much more the second item is worth than the first, read off the equation, with the key spread over
    the letters the way le2.coef_gap_mcq_alt2 spreads it: the case of the gap is drawn first, then the values."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    ga = [v for v in case.roles["price_a"].grid() if v.denominator == 1]
    gb = [v for v in case.roles["price_b"].grid() if v.denominator == 1]
    table = {}
    for a in ga:
        for b in gb:
            k = _gap_kind(int(a), int(b))
            if k:
                table.setdefault(k, []).append((a, b))
    if not table:
        raise ItemError("no two whole values of this case make a gap the pool can surround")
    live = sorted(table)
    # a gap that is a whole multiple of the smaller value is the one case that puts the key last (D), and few
    # cases' ranges hold one, so it is drawn more often where it is possible (the role GAP_WEIGHTS plays in alt2)
    kind = rng.choices(live, [GAP_WEIGHTS[k] for k in live])[0]
    A, B = table[kind][rng.randrange(len(table[kind]))]
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    u, v = _letters(case.roles["n_a"], case.roles["n_b"], (case.roles["price_a"].unit,))
    eq = std_text(A, B, C, u, v)
    meas, unit = case.text["measure"], _unit(case)
    a1, b1 = case.text["a_one"], case.text["b_one"]
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents this "
            f"situation, where {u} is {case.text['a_def']} and {v} is {case.text['b_def']}. How many more "
            f"{unit.many} is the {meas} {_of(meas)} each {b1} than the {meas} {_of(meas)} each {a1}?")
    key = B - A
    pool = {"big": Mis(f"gave the {meas} {_of(meas)} each {b1}, not how much more it is", ex(B)),
            "small": Mis(f"gave the {meas} {_of(meas)} each {a1}", ex(A)),
            "sum": Mis(f"added the two {meas} values instead of subtracting", ex(A + B)),
            "avg": Mis(f"averaged the two {meas} values instead of subtracting", ex((A + B) / 2)),
            "ratio": Mis(f"divided the two {meas} values, which says how many times as much, not how many more",
                         ex(B / A))}
    if kind == "low":
        order = ["big", "small", "sum"]
    elif kind == "mid":
        order = ["small"] + rng.sample(["big", "sum", "avg"], 3)
    elif kind == "high":
        order = ["small", "avg", rng.choice(["big", "sum"])]
    else:
        order = ["ratio", "small", "avg"]
    mistakes = [pool[k] for k in order]
    mistakes = [m for m in mistakes if float(m.value) > 0 and m.value != ex(key) and q(m.value).denominator == 1][:3]
    if len({m.value for m in mistakes}) < 3:
        raise ItemError("too few distinct wrong answers")
    why = (f"{u} counts the {_things(case.text['a_def'])} and {v} the {_things(case.text['b_def'])}, so "
           f"{numtext(A)} and {numtext(B)} are the {meas} values of one of each; the difference is "
           f"{units.qty(key, case.roles['price_a'].unit)}.")
    P = {"kind": "le2_coef_gap_alt4", "a": _r(A), "b": _r(B), "c": _r(C), "case": case.id}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True, fillers="shift", named_only=True,
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.coef_gap_mcq_alt4", "reading a coefficient", "medium", seed, stem, "mcq", ex(key), letter, why,
                choices, reasons, latex, params=P)
