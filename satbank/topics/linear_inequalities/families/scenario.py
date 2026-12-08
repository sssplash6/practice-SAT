"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md): a parent's mathematics and named
wrong answers, with the situation drawn from the shared scenario library (satbank/scenarios), one case per
seed. The pattern is le2.coefficient_gridin_alt2 (linear_equations_in_two_variables/families/scenario.py).

  ineq.whole_number_bound_alt2   fixed + per x n against a limit, the greatest or least whole n (budget).
                                 Parent ineq.whole_number_bound, which serves as its corrected sibling
                                 ineq.whole_number_bound_alt1; the wrong answers are that sibling's names.
                                 easy: an "at least" goal, the least whole n (official 1.16), or an "at most"
                                 limit with the whole-number cue (1.9); medium: an "at most" limit on things
                                 counted one by one, the greatest n, no cue at all (2.12, 2.16, Bluebook
                                 t10.m1.7; hours, miles and pounds always get the cue); hard: the first count
                                 past the limit, or the last one short of the goal, under a strict inequality
                                 with the break-even count as a trap (3.3). Each tier as a grid-in or MCQ.
  ineq.budget_max_grid_alt2      fixed + per x n at most a limit, the greatest whole n, easy grid-in (budget).
                                 Parent ineq.budget_max_grid (official 1.9 shape).
  ineq.model_one_var_easy2_alt1  which inequality is fixed + per x n against the limit, easy MCQ (budget).
                                 Parent ineq.model_one_var_easy2 (Bluebook t10.m1.3), the member of the
                                 ineq.model_one_var family whose mathematics the budget cases carry.
  ineq.model_two_var_alt2        which inequality is a x + b y against a total, easy MCQ (two_item).
                                 Parent ineq.model_two_var (official 1.7, the "store" frame).
  ineq.band_scale_alt4           a range times a positive amount gives a range of y, MCQ (rate). easy: x runs
                                 over a range at one rate (official 1.14); medium: the rate runs over a range
                                 for a fixed x (2.8). Parent ineq.band_scale, which serves as
                                 ineq.band_scale_alt2; the wrong answers are that sibling's product-band names.

As in the pattern: the case comes from `pick(rng, structure, upto=WAVE)` with any narrowing independent of the
rng; every number is drawn from the case's own ranges with the same rng and the parent's rejections apply;
the stem is the case's text slots plus this module's own question sentence; params carry `case` and every
number the audit needs, and the audit never reads the case. Nothing here edits or shares a mutable list with
an existing template; the helpers imported from traps.py are called, never changed.
"""

from __future__ import annotations

import math
import random
import re

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....scenarios import draw, fill, pick, printed, units
from ....scenarios.names import NAMES
from .kit import (FLIP, MINUS, Q, WORD, band, dec, num, rel, sent, side, term,
                  text_choices, value_choices)
from .traps import spread_pick

__all__ = ["whole_number_bound_scn", "budget_max_scn", "fee_rate_scn",
           "two_item_scn", "band_scale_scn"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _only(case_id):
    return lambda c: case_id is None or c.id == case_id


def _budget_values(rng, case, fixed, per, limit) -> dict:
    vals = {"fixed": Q(fixed) if fixed is not None else draw(rng, case, "fixed"),
            "per": Q(per) if per is not None else draw(rng, case, "per"),
            "limit": Q(limit) if limit is not None else draw(rng, case, "limit")}
    if vals["per"] <= 0 or vals["fixed"] < 0:
        raise ItemError("the amount per unit has to be positive")
    if vals["limit"] <= vals["fixed"] + vals["per"]:
        raise ItemError("the limit has to leave room for more than one unit")
    return vals


def _n_range(case, key: int) -> None:
    """The case's n range is the span of answers it believes; refuse a draw outside it."""
    n = case.roles["n"]
    if n.lo is not None and not Q(str(n.lo)) <= key <= Q(str(n.hi)):
        raise ItemError("the answer falls outside what this situation believes")


def _spend_ok(case, total) -> None:
    lo, hi = case.limits.get("spend", (None, None))
    if lo is not None and not Q(str(lo)) <= total <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")


def _person(rng, case) -> dict:
    """A case that names a person writes {name} in its text; the template fills it from the shared pool
    (scenarios/names.py) with its own rng, and only for such a case, so other draws are unchanged."""
    if any("{name}" in s for s in case.text.values()):
        return {"name": rng.choice(NAMES)}
    return {}


def _n_is(case, who: dict) -> tuple:
    """The letter for n and the sentence that says exactly what it counts, from the case's n_def ("the
    number of passenger cars added to the train", not "cars"), so a fixed part that is itself one of the
    same kind of thing (the first car, the boxes already in the machine) is never counted twice."""
    x = case.roles["n"].letter or "n"
    return x, f"Let {x} be {fill(case, 'n_def', **who)}."


def _words(case) -> dict:
    r = case.roles
    return {"fixed": f"the {r['fixed'].label}", "per": f"the {r['per'].label}",
            "one": r["per"].per or "unit", "many": case.text["n_many"]}


# ---------------------------------------------- ineq.whole_number_bound_alt2

# (op, want, tier) for an unflipped and a flipped question, by the case's sense
FRAMES = {("at most", False): ("<=", "greatest", "medium"),
          ("at least", False): (">=", "least", "easy"),
          ("at most", True): (">", "least", "hard"),
          ("at least", True): ("<", "greatest", "hard")}
# how often the key's letter is A, B, C or D follows from how many of the three
# mistakes shown sit below it (the options print in ascending order)
BOUND_SPREAD = {"<=": (0.3, 0.8, 1.5, 10), ">=": (1, 1, 1, 1.3), ">": (1, 0.8, 0.8, 2),
                "<": (0.8, 0.8, 1.5, 5)}


def _bound_cands(op: str, F: Q, R: Q, L: Q, key: int, w: dict) -> list:
    """(value, name) for every mistake this question invites, named as the corrected sibling
    ineq.whole_number_bound_alt1 names them, in this case's own words."""
    edge = (L - F) / R
    exact = edge.denominator == 1
    fixed, per, one, many = w["fixed"], w["per"], w["one"], w["many"]
    if op == "<=":
        out = [] if exact else [(math.ceil(edge), "rounded the quotient up instead of down")]
        out += [(math.floor(L / R), f"left {fixed} out of the total"),
                (math.ceil(L / R), f"left {fixed} out and rounded up"),
                (math.floor((L + F) / R), f"added {fixed} to the limit instead of subtracting it"),
                (math.floor(L / (R + F)), f"counted {fixed} again for every {one}"),
                (math.floor((L - F) / F) if F else None,
                 f"divided what was left by {fixed} instead of by {per}"),
                (L - F if (L - F).denominator == 1 else None,
                 f"subtracted {fixed} but did not divide by {per}")]
        whole = math.floor(L / R) - math.ceil(F / R)
        if whole == key - 1:
            out.append((whole, f"turned {fixed} into a whole number of {many}, rounding up, "
                               f"before subtracting it"))
        return out
    if op == ">=":
        out = [] if exact else [(math.floor(edge), "rounded the quotient down instead of up")]
        return out + [
            (math.ceil(L / R), f"left {fixed} out of the total"),
            (math.ceil((L + F) / R), f"added {fixed} to the required total instead of subtracting it"),
            (math.ceil(L / (R + F)), f"counted {fixed} again for every {one}"),
            (math.ceil((L - F) / F) if F else None,
             f"divided what was left by {fixed} instead of by {per}"),
            (L - F if (L - F).denominator == 1 else None,
             f"subtracted {fixed} but did not divide by {per}"),
            (math.ceil(F / R), f"divided {fixed} by {per} instead of dividing what was still needed")]
    if op == ">":
        out = [(key - 1, f"gave the number of {many} at which the total exactly equals the limit")
               if exact else
               (key - 1, f"gave the greatest number of {many} within the limit instead of the least "
                         f"number past it"),
               (math.floor(L / R) + 1, f"left {fixed} out of the total"),
               (math.floor((L + F) / R) + 1, f"added {fixed} to the limit instead of subtracting it"),
               (math.floor(L / (R + F)) + 1, f"counted {fixed} again for every {one}"),
               (math.floor((L - F) / F) + 1 if F else None,
                f"divided what was left by {fixed} instead of by {per}")]
        if not exact:
            out.append((key + 1, f"rounded the quotient up and then added one more {one}"))
        return out
    # "<": the greatest count that still falls short of the goal
    out = [(key + 1, f"gave the number of {many} at which the total exactly equals the requirement")
           if exact else
           (key + 1, f"gave the least number of {many} that meets the requirement instead of the "
                     f"greatest number that falls short"),
           (math.ceil(L / R) - 1, f"left {fixed} out of the total"),
           (math.ceil((L + F) / R) - 1, f"added {fixed} to the required total instead of subtracting it"),
           (math.ceil(L / (R + F)) - 1, f"counted {fixed} again for every {one}"),
           (math.ceil((L - F) / F) - 1 if F else None,
            f"divided what was left by {fixed} instead of by {per}")]
    if not exact:
        out.append((key - 1, f"rounded the quotient down and then took away one more {one}"))
    return out


def whole_number_bound_scn(rng: random.Random, seed: int, *, case_id=None, fixed=None, per=None,
                           limit=None, flip=None, fmt=None) -> Item:
    """fixed + per x n against a limit, answered by a whole number, in a scenario-library situation."""
    case = pick(rng, "budget", upto=WAVE, where=_only(case_id))
    vals = _budget_values(rng, case, fixed, per, limit)
    who = _person(rng, case)
    flip = (rng.random() < 1 / 3) if flip is None else bool(flip)
    fmt = fmt or rng.choice(["spr", "mcq"])
    F, R, L = vals["fixed"], vals["per"], vals["limit"]
    sense = case.extra.get("sense", "at most")
    op, want, tier = FRAMES[(sense, flip)]
    # an "at most" limit asked directly is easy with the whole-number cue (official 1.9, the parent's
    # rental frame) and medium with no cue at all (2.12, 2.16, the trailer and venue frames). Only
    # things counted one by one can go without the cue: "the greatest number of hours" (or miles, or
    # pounds) is not a whole number, so those cases always print it and stay easy (review 2026-12-07)
    counted = case.roles["n"].unit == "count"
    cue = op == "<=" and (not counted or rng.random() < 0.4)
    if cue:
        tier = "easy"
    edge = (L - F) / R
    exact = edge.denominator == 1
    if op in ("<=", ">=") and exact:
        raise ItemError("an exact fit hides the rounding the item is about")
    key = {"<=": math.floor(edge), ">=": math.ceil(edge),
           ">": math.floor(edge) + 1, "<": math.ceil(edge) - 1}[op]
    if key < 1:
        raise ItemError("the answer has to be a positive count")
    _n_range(case, key)
    _spend_ok(case, F + R * key)
    w = _words(case)
    many = w["many"]
    shown = printed(case, "limit", L)
    x, let = _n_is(case, who)
    ask = {"<=": (f"If {x} must be a whole number, what is the greatest value of {x} that keeps the total "
                  f"within this limit?") if cue else
                 f"What is the greatest possible value of {x} that keeps the total within this limit?",
           ">=": f"What is the least whole-number value of {x} needed to meet this requirement?",
           ">": f"What is the least whole-number value of {x} for which the total would be more than "
                f"{shown}?",
           "<": f"What is the greatest whole-number value of {x} for which the total would still be less "
                f"than {shown}?"}[op]
    stem = sent(f"{fill(case, 'setup', vals, **who)} {fill(case, 'limit_def', vals, **who)} {let} {ask}")
    near = key + 1 if want == "greatest" else key - 1
    at = lambda k: printed(case, "limit", F + R * k)                # noqa: E731
    rationale = (f"The total for n {many} is {dec(F)} + {dec(R)}n, and the condition is "
                 f"{rel(side([(R, 'n')], F, decimal=True, const_first=True), op, dec(L))}. With "
                 f"n = {num(key)} the total is {at(key)}, which meets it, and with n = {num(near)} it is "
                 f"{at(near)}, which does not, so the {want} whole number that works is {num(key)}.")
    P = {"kind": "ineq_whole_bound_alt2", "fee": _r(F), "rate": _r(R), "limit": _r(L),
         "scale": [1, 1], "op": op, "want": want, "case": case.id}
    ex = E(key)
    cands = _bound_cands(op, F, R, L, key, w)
    if fmt == "spr":
        named = [Mis(why, E(v)) for v, why in cands if v is not None and v >= 1 and v != key]
        return Item("ineq.whole_number_bound_alt2", "a whole-number bound", tier, seed, stem, "spr", ex,
                    ex.gridin(), rationale, params=P, spr_mistakes=gridin_mistakes(ex, named))
    # a printed 1 (the fixed amount counted again for every unit, or what was left divided by the fixed
    # amount, when the fixed amount dwarfs the amount per unit) reads as a throwaway beside a key of 20 or
    # 60, so an option needs at least 2 once the key is past 2 (review 2026-12-07)
    picked = spread_pick(key, cands, rng, BOUND_SPREAD[op], least=2 if key > 2 else 1)
    ch, tex, wh, letter = value_choices(ex, picked, rng)
    return Item("ineq.whole_number_bound_alt2", "a whole-number bound", tier, seed, stem, "mcq", ex,
                letter, rationale, ch, wh, tex, params=P)


# ------------------------------------------------ ineq.budget_max_grid_alt2

def budget_max_scn(rng: random.Random, seed: int, *, case_id=None, fixed=None, per=None,
                   limit=None) -> Item:
    """fixed + per x n at most a limit, the greatest whole n, as a grid-in (parent: budget_max)."""
    case = pick(rng, "budget", upto=WAVE,
                where=lambda c: c.extra.get("sense") == "at most" and _only(case_id)(c))
    vals = _budget_values(rng, case, fixed, per, limit)
    who = _person(rng, case)
    F, R, L = vals["fixed"], vals["per"], vals["limit"]
    edge = (L - F) / R
    if edge.denominator == 1:
        raise ItemError("an exact fit makes rounding up no mistake")
    count = math.floor(edge)
    if count < 1:
        raise ItemError("the limit has to cover the fixed amount and at least one unit")
    _n_range(case, count)
    _spend_ok(case, F + R * count)
    w = _words(case)
    many = w["many"]
    # the parent's own cue ("the greatest whole number of tickets"): without it the greatest number of
    # hours, miles or pounds within the limit is the unrounded quotient, not the key (review 2026-12-07)
    x, let = _n_is(case, who)
    stem = sent(f"{fill(case, 'setup', vals, **who)} {fill(case, 'limit_def', vals, **who)} {let} What is "
                f"the greatest whole-number value of {x} possible within this limit?")
    key = E(count)
    rationale = (f"After {w['fixed']}, {printed(case, 'limit', L - F)} remains. Dividing by "
                 f"{printed(case, 'per', R)} per {w['one']} gives a number between {num(count)} and "
                 f"{num(count + 1)}, and rounding down gives {num(count)}.")
    P = {"kind": "ineq_supply_budget_alt2", "fee": _r(F), "rate": _r(R), "limit": _r(L),
         "scale": [1, 1], "op": "<=", "want": "greatest", "case": case.id}
    pool = [Mis(f"ignored {w['fixed']}", E(math.floor(L / R))),
            Mis(f"rounded the number of {many} up instead of down", E(count + 1))]
    if (L - F).denominator == 1:
        pool.append(Mis(f"subtracted {w['fixed']} but did not divide by {w['per']}", E(L - F)))
    return Item("ineq.budget_max_grid_alt2", "integer solutions to inequalities", "easy", seed, stem,
                "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, pool))


# -------------------------------------------- ineq.model_one_var_easy2_alt1

def fee_rate_scn(rng: random.Random, seed: int, *, case_id=None, fixed=None, per=None, limit=None,
                 wrongs=None) -> Item:
    """Which inequality is fixed + per x n against the limit (parent: model_one_var_easy2)."""
    case = pick(rng, "budget", upto=WAVE, where=_only(case_id))
    vals = _budget_values(rng, case, fixed, per, limit)
    F, R, L = vals["fixed"], vals["per"], vals["limit"]
    if F == R or F == 0 or L <= F + 2 * R:
        raise ItemError("the limit has to leave room for several units")
    if F == 1:
        # "1t" prints as "t", so the two options that multiply by the fixed amount would not show it
        raise ItemError("a fixed amount of 1 hides the mistake two options name")
    # a wrong option whose boundary lands on the key's would be a second right answer
    if (L - F) / R in (L / F, (L - R) / F):
        raise ItemError("a wrong option would allow exactly the key's values")
    who = _person(rng, case)
    sense = case.extra.get("sense", "at most")
    op = "<=" if sense == "at most" else ">="
    var = case.roles["n"].letter or "n"
    w = _words(case)

    def with_fee(c, r):
        return side([(r, var)], c, decimal=True, const_first=True)

    key = rel(with_fee(F, R), op, dec(L))
    limit_w = "a maximum" if op == "<=" else "a minimum"
    other = "a minimum" if op == "<=" else "a maximum"
    pool = {
        "no_fee": Mis(f"left {w['fixed']} out of the total", rel(term(R, var, True), op, dec(L))),
        "swapped": Mis(f"multiplied {var} by {w['fixed']} instead of by {w['per']}",
                       rel(with_fee(R, F), op, dec(L))),
        "fee_only": Mis(f"multiplied {var} by {w['fixed']} and left {w['per']} out",
                        rel(term(F, var, True), op, dec(L))),
        "flip": Mis(f"read the limit as {other} instead of {limit_w}",
                    rel(with_fee(F, R), FLIP[op], dec(L))),
    }
    if wrongs is not None:
        mistakes = [pool[k] for k in wrongs]
    else:
        keys = list(pool)
        rng.shuffle(keys)
        mistakes = [pool[k] for k in keys]
    stem = sent(f"{fill(case, 'setup', vals, **who)} {fill(case, 'limit_def', vals, **who)} Which inequality "
                f"represents this situation, where {var} is {fill(case, 'n_def', **who)}?")
    rationale = (f"{w['fixed'][0].upper()}{w['fixed'][1:]} is counted once, {dec(F)}, and {w['per']} once "
                 f"for each {w['one']}, {term(R, var, True)}; together they have to be {WORD[op]} "
                 f"{dec(L)}, so {key}.")
    P = {"kind": "ineq_fee_rate_alt1", "fee": _r(F), "rate": _r(R), "cap": _r(L), "op": op,
         "var": var, "case": case.id}
    ch, wh, letter = text_choices(key, mistakes, rng)
    return Item("ineq.model_one_var_easy2_alt1", "modelling a constraint", "easy", seed, stem, "mcq",
                E(0), letter, rationale, ch, wh, list(ch), params=P)


# ------------------------------------------------- ineq.model_two_var_alt2

# the preposition after the measure: "the price for each of", "the weight of each of", "the number of
# calories in each of"
PREP = {"weight": "of", "mass": "of", "amount": "of", "number of calories": "in"}
# a total the story sets as a goal to reach; every other measure here is a budget or a capacity
GOALS = ("number of points",)


def _cap_word(op: str) -> str:
    return "a maximum" if op in ("<", "<=") else "a minimum"


def _flip_reason(op: str) -> str:
    return f"read the limit as {_cap_word(FLIP[op])} instead of {_cap_word(op)}"


def _nice(v: Q) -> Q:
    """A round bound below the combination drawn, the size of number a stem states as a limit."""
    step = 50 if v >= 1000 else 10 if v >= 100 else 5 if v >= 20 else 1
    return Q(math.floor(v / step) * step)


def two_item_scn(rng: random.Random, seed: int, *, case_id=None, a=None, b=None, na=None, nb=None,
                 op=None) -> Item:
    """Two unit amounts and one bound, a x + b y against a total (parent: model_two_var)."""
    # a coin's "value" of $20 for a half-dollar needs a dealer's framing the case does not give (blind
    # solve, 2026-12-07), so value cases are left out
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: c.text["measure"] != "value" and _only(case_id)(c))
    A = Q(a) if a is not None else draw(rng, case, "price_a")
    B = Q(b) if b is not None else draw(rng, case, "price_b")
    if A == B:
        raise ItemError("two equal rates make the swapped option the key")
    NA = int(na) if na is not None else int(draw(rng, case, "n_a"))
    NB = int(nb) if nb is not None else int(draw(rng, case, "n_b"))
    total = _nice(A * NA + B * NB)
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= total <= Q(str(hi)) or total <= max(A, B):
        raise ItemError("the total is outside what this situation takes in")
    m = case.text["measure"]
    # the direction comes from the story: points are a goal to reach, money, weight and calories a limit
    op = op or rng.choice([">=", ">"] if m in GOALS else ["<=", "<"])
    u = case.roles["n_a"].letter or "x"
    v = case.roles["n_b"].letter or "y"
    if u == v:
        raise ItemError("the two counts need two letters")
    unit = case.roles["price_a"].unit
    cents = unit == "dollar" and (A.denominator != 1 or B.denominator != 1)

    def c(x) -> str:
        # a dollar amount with cents prints to the cent (2.50x), a whole one bare (20y), and 1 not at all
        if x == 1:
            return ""
        return f"{float(x):.2f}" if cents and x.denominator != 1 else dec(x)

    def lhs(x, y) -> str:
        return f"{c(x)}{u} + {c(y)}{v}"

    def amount(x) -> str:
        # "53", not "53 calories", after "the number of calories"
        return units.number(x) if m.startswith("number of") else units.qty(x, unit)

    key = rel(lhs(A, B), op, num(total))
    prep = PREP.get(m, "for")
    pa, pb = (case.text[k][len("the number of "):] if case.text[k].startswith("the number of ")
              else case.text[k] for k in ("a_def", "b_def"))
    swap = f"swapped the {m} {prep} the {pa} with the {m} {prep} the {pb}"
    wrong = [Mis(f"{swap} and {_flip_reason(op)}", rel(lhs(B, A), FLIP[op], num(total))),
             Mis(_flip_reason(op), rel(lhs(A, B), FLIP[op], num(total))),
             Mis(swap, rel(lhs(B, A), op, num(total)))]
    stem = sent(f"{fill(case, 'setup')} The {m} {prep} each of the {pa} is {amount(A)}, and the {m} {prep} each "
                f"of the {pb} is {amount(B)}. The total {m} {prep} the {pa} and the {pb} must be {WORD[op]} "
                f"{amount(total)}. Which inequality represents this situation, where {u} is {case.text['a_def']} "
                f"and {v} is {case.text['b_def']}?")
    rationale = (f"The {pa} come to {lhs(A, B).split(' + ')[0]} and the {pb} to {lhs(A, B).split(' + ')[1]}; "
                 f"together they have to be {WORD[op]} {num(total)}, so {key}.")
    P = {"kind": "ineq_model_two_alt2", "a": _r(A), "b": _r(B), "total": _r(total), "op": op, "u": u,
         "v": v, "cents": cents, "case": case.id}
    ch, wh, letter = text_choices(key, wrong, rng)
    return Item("ineq.model_two_var_alt2", "modelling a constraint", "easy", seed, stem, "mcq", E(0),
                letter, rationale, ch, wh, list(ch), params=P)


# ---------------------------------------------------- ineq.band_scale_alt4

# (op, order) by tier. easy is official 1.14 (the parent's granite frame): a range of x, strict, times
# one rate. medium is official 2.8 (the whale frame): the amount per unit runs over a range ("72 to 77
# miles each day") and the number of units is fixed ("in 16 days"); the review of 2026-12-07 found the
# first draft's medium frame was 1.14 again in other words, so medium now carries 2.8's structure.
BAND_FRAMES = {"easy": ("<", "rate_first"), "medium": ("<=", "band_first")}
# a setup that calls its rate steady or constant cannot carry a range of rates
FIXED_RATE = ("steady", "constant")


def _denom(text: str) -> str:
    return f"({text})" if "/" in text else text


def _rate_span(case, lo: Q, hi: Q) -> str:
    """'40 to 60', '$65 to $125', '9 to 12 miles': a range of the case's rate as the setup prints it."""
    unit = case.roles["rate"].unit
    if unit == "dollar":
        return f"{units.qty(lo, unit)} to {units.qty(hi, unit)}"
    return f"{units.number(lo)} to {units.qty(hi, unit)}"


def band_scale_scn(rng: random.Random, seed: int, *, case_id=None, rate=None, lo=None, hi=None,
                   tier=None) -> Item:
    """A range times a positive amount gives a range of y (parent: band_scale, served as band_scale_alt2,
    whose product-band wrong answers these are). easy: x runs over a range at one rate; medium: the
    rate runs over a range for a fixed x. In params, as in the parent, lo and hi are the ends of the
    range and `rate` is the one fixed amount they are multiplied by."""
    case = pick(rng, "rate", upto=WAVE, where=_only(case_id))
    fixed_rate = any(w in case.text["setup"] for w in FIXED_RATE)
    tier = tier or ("easy" if fixed_rate else rng.choice(["easy", "medium", "medium"]))
    if tier == "medium" and fixed_rate:
        raise ItemError("this situation's rate is steady, so it cannot run over a range")
    op, order = BAND_FRAMES[tier]
    if tier == "easy":
        R = Q(rate) if rate is not None else draw(rng, case, "rate")
        e1 = Q(lo) if lo is not None else draw(rng, case, "x")
        e2 = Q(hi) if hi is not None else draw(rng, case, "x")
    else:
        R = Q(rate) if rate is not None else draw(rng, case, "x")
        e1 = Q(lo) if lo is not None else draw(rng, case, "rate")
        e2 = Q(hi) if hi is not None else draw(rng, case, "rate")
    lo, hi = min(e1, e2), max(e1, e2)
    if lo == hi or lo <= 0 or R <= 0:
        raise ItemError("the range has to have a positive width")
    if tier == "medium" and hi > lo * Q(3, 2):
        raise ItemError("one situation's rate does not range that widely")
    if R == 1 or lo * hi == 1:
        raise ItemError("a multiplier of 1 (or ends that are reciprocals) makes a wrong band equal the key")
    ylo, yhi = case.limits.get("y", (None, None))
    if ylo is not None and not Q(str(ylo)) <= R * lo < R * hi <= Q(str(yhi)):
        raise ItemError("the total is outside what this situation allows")
    var = case.roles["y"].letter or "y"
    r = dec(R)

    def prod(x) -> str:
        return f"{r}({dec(x)})" if order == "rate_first" else f"({dec(x)})({r})"

    def plus(x) -> str:
        return f"{r} + {dec(x)}" if order == "rate_first" else f"{dec(x)} + {r}"

    key = band(prod(lo), op, var, op, prod(hi))
    x_def = case.text["x_def"]
    # what the range in the stem measures, for the student who scales y along with it
    ranged = x_def if tier == "easy" else f"the {case.roles['rate'].label}"
    pool = {
        "all_parts": Mis(f"multiplied all three parts by {r}, {var} included, as if {var} were {ranged}",
                         band(prod(lo), op, f"{r}{var}", op, prod(hi))),
        "reversed": Mis(f"turned the two ends round, as if multiplying by {r} reversed the inequality",
                        band(prod(hi), op, var, op, prod(lo))),
        "add": Mis("added the two quantities instead of multiplying them",
                   band(plus(lo), op, var, op, plus(hi))),
        "divide": Mis("divided by the quantity that should have been multiplied, which also turns the two "
                      "ends round", band(f"{r}/{_denom(dec(hi))}", op, var, op, f"{r}/{_denom(dec(lo))}")),
        "band_on_total": Mis(f"multiplied {var} by {r} instead of multiplying the two ends of the range "
                             f"by {r}", band(dec(lo), op, f"{r}{var}", op, dec(hi))),
    }
    if R > hi:
        pool["subtract"] = Mis("subtracted the two quantities instead of multiplying them",
                               band(f"{r} {MINUS} {dec(hi)}", op, var, op, f"{r} {MINUS} {dec(lo)}"))
    if tier == "medium":
        # official 2.8's option C, "72 ≤ 16 + x ≤ 77" (the parent's total_added)
        pool["total_added"] = Mis(f"added {r} to {var} instead of multiplying the two ends of the range "
                                  f"by {r}", band(dec(lo), op, f"{r} + {var}", op, dec(hi)))
    # the key prints as a product; so does at least one wrong option, so the key is never the only product
    first = rng.choice(["all_parts", "reversed"])
    rest = [k for k in pool if k != first]
    rng.shuffle(rest)
    ask = (f"Which inequality represents all possible values of {var}, where {var} is "
           f"{case.text['y_def']}?")
    # y measured inside a container ("the volume of water, in gallons, in the tub") is rate times x only
    # if the container starts empty, so the stem says so (blind solve, 2026-12-07)
    inside = re.search(r", in [a-z ]+, in (the [a-z]+)$", case.text["y_def"])
    if inside:
        ask = f"Assume {inside.group(1)} is empty at the start. {ask}"
    if tier == "easy":
        stem = sent(f"{fill(case, 'setup', {'rate': R})} Suppose {x_def} is more than {dec(lo)} but less "
                    f"than {dec(hi)}. {ask}")
        rationale = (f"{var} is {r} times {x_def}, so the smallest total is {prod(lo)} and the largest is "
                     f"{prod(hi)}; multiplying by a positive number keeps the two ends in order, so {key}.")
    else:
        stem = sent(f"{fill(case, 'setup', rate=_rate_span(case, lo, hi))} Suppose {x_def} is {r}. {ask}")
        rationale = (f"{var} is {r} times the {case.roles['rate'].label}, which is from {dec(lo)} to "
                     f"{dec(hi)}, so the smallest total is {prod(lo)} and the largest is {prod(hi)}; "
                     f"multiplying by a positive number keeps the two ends in order, so {key}.")
    P = {"kind": "ineq_band_scale_alt4", "shape": "product", "op": op, "var": var, "lo": _r(lo),
         "hi": _r(hi), "rate": _r(R), "order": order, "decimal": True, "case": case.id}
    ch, why, letter = text_choices(key, [pool[first]] + [pool[k] for k in rest], rng)
    return Item("ineq.band_scale_alt4", "carrying a range through a rate", tier, seed, stem, "mcq", E(0),
                letter, rationale, ch, why, list(ch), params=P)
