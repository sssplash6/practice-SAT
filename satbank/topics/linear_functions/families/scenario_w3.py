"""Scenario-driven siblings, task 3 wave 3 (spec/meeting-2026-12-07/scenarios/WAVE3.md, group W3c): each keeps
its parent's mathematics, difficulty, formats and named wrong answers, and draws its situation from the scenario
library (satbank/scenarios), wave s1, one case per seed.

  lin.tiered_from_total_alt2  a charge for the first k units, a constant charge for each unit after that, and one
                              total: the linear function (hard, multiple choice, equation options). Parent
                              lin.tiered_from_total (families/printed.py, Bluebook t10.m1.26); its pool, named in
                              the case's own unit. Structure initial_rate: the case's start b, rate m and an input n
                              drawn from its ranges, a block k drawn from the same input range, so the block costs
                              b + mk and the total is b + mn, and the key is f(x) = mx + b.
  lin.shift_constant_alt2     f(x) = s(x - a) + y1 through two stated values of f: a is the first value's input
                              (hard, grid-in). Parent lin.shift_constant (Bluebook t11.m1.27). Structure
                              initial_rate: s is the case's rate (with its sign), the two inputs come from its x
                              range and the values from its start.
  lin.from_table_med1_alt1    three readings of a proportional relationship whose inputs print with decimals; the
                              equation (medium, multiple choice). Parent lin.from_table_med1 (families/m2.py), the
                              medium word-problem member of the lin.from_table family (lin.from_table itself is bare
                              mathematics in its free draws). Structure rate: the rate is the case's, the inputs are
                              three draws from its x range that print with the same number of decimal places.

Skipped from the W3c list: lin.per_unit_model. Its rate is stated as "1 unit for every N units" (a boiling point
that drops 1 degree every N feet) or as coverage over k coats; no structure's cases state a rate that way (17 of 113
initial_rate cases have any unit fraction on their rate grid, mostly money and pints), so the sibling would have to
restate the case's rate in words of its own.

The pattern is le2.coefficient_gridin_alt2 (linear_equations_in_two_variables/families/scenario.py): the case comes
from `pick(rng, structure, upto=WAVE, where=...)`, narrowed on case fields only; every number is drawn from the
case's own ranges (`draw`), then the parent's rejections and the case's `limits` apply; the stem is the case's words
plus this module's own question sentence; params carry `case` (the id) and every number the audit needs, and the
audit never reads the case. The three stems print numbers the case's `setup` would give away (its rate is the key
or the unknown), so they open with the case's actor and scene and use its definitions instead of its setup.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ....scenarios import draw, pick, units
from ...linear_functions.common import MINUS, coef_text, dec, ex, numtext
from .define import _text_item, pair, sig

__all__ = ["tiered_from_total_alt2", "shift_constant_alt2", "from_table_med1_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped (a later wave is a new template)

WORD = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}

# A definition that points back into a setup these stems do not print ("that month", "since the delivery") cannot
# stand on its own after the actor and scene. The T4 list (families/scenario.py) plus the "that ..." family.
_BACKREF = re.compile(r"\b(since then|second day|first night|the break|the plan|the instructions"
                      r"|the food drive|since the delivery|the pump was|the shift change|the test and"
                      r"|that (?:day|week|month|year|night|trip|season))\b")


# ------------------------------------------------------------------ helpers

def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _intro(case) -> str:
    """'A farmer rents a tractor from an equipment yard.': who and what, with no numbers."""
    return f"{_cap(case.actor)} {case.scene}."


def _mid(phrase: str) -> str:
    """A definition used mid-sentence closes its own aside: 'the length of the ride, in minutes,' before 'and'."""
    i = phrase.rfind(", ")
    return phrase + "," if i >= 0 and re.match(r", (in|as) ", phrase[i:]) else phrase


# A person or thing the definitions name with "the" ("the golfer's total cost", "the customer pays") that the actor
# and scene never named: the case's setup introduces it, and these stems do not print the setup (review W3c).
_AGENT = re.compile(r"\bthe ([a-z-]+)(?:'s\b| (?:pays|plays|buys|rents|makes|uses|works|sells|delivers|takes"
                    r"|charges|harvests|spends)\b)")


def _named(case) -> bool:
    intro = f"{case.actor} {case.scene}".lower()
    return all(w in intro for w in _AGENT.findall(case.text["x_def"] + " " + case.text["y_def"]))


def _standalone(case) -> bool:
    return not _BACKREF.search(case.text["x_def"] + " " + case.text["y_def"]) and _named(case)


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _n(v) -> str:
    """A bare number as the page prints it: 1,250, 3.5, 0.25."""
    return units.number(Q(v))


def _cents(v) -> str:
    """A dollar amount without its sign: 12 whole, 14.50 and 0.25 to the cent."""
    v = Q(v)
    if (v * 100).denominator != 1:
        raise ItemError("no fraction of a cent")
    return units.number(v, 0 if v.denominator == 1 else 2)


def _whole_grid(role) -> bool:
    return all(v.denominator == 1 for v in role.grid())


def _plural(per: str, n) -> str:
    """The rate's own unit after a count; a unit the table does not know (sheep, lesson) by the T4 rule."""
    try:
        return units.word(n, per)
    except KeyError:
        if Q(n) == 1:
            return per
        return {"person": "people", "sheep": "sheep", "copy": "copies", "lunch": "lunches",
                "coffee": "coffees", "bucket": "buckets"}.get(per, per + "s")


def _count_word(k: int) -> str:
    return WORD.get(k, _n(k))


# ===================================================== lin.tiered_from_total_alt2

# the amount is a charge someone pays (not pay earned, money raised or a balance saved), so "a fixed charge for each
# additional unit" reads true
_CHARGED = re.compile(r"\b(cost|charge|price|fare|bill|pays|paid)\b")


def _tiered_ok(case) -> bool:
    r = case.roles
    return (case.sign > 0 and r["fixed"].unit == r["rate"].unit == r["y"].unit == "dollar"
            and bool(r["rate"].per) and "in dollars" in case.text["y_def"] and _standalone(case)
            and _CHARGED.search(case.text["y_def"])
            and _whole_grid(r["x"]) and len(r["x"].grid()) >= 4)


def _undollar(phrase: str) -> str:
    """'the total cost, in dollars, of renting the tractor' -> 'the total cost of renting the tractor', for a
    sentence that prints the amount with its dollar sign."""
    phrase = re.sub(r", in dollars, ", " ", phrase)
    return re.sub(r", in dollars$", "", phrase)


def _lin(m: Q, b: Q) -> str:
    """'f(x) = 30x + 45', 'f(x) = 0.25x + 14.50', 'f(x) = x + 12', 'f(x) = 52x' in dollars."""
    head = "x" if m == 1 else f"{_cents(m)}x"
    return f"f(x) = {head}" + (f" + {_cents(b)}" if b else "")


def tiered_from_total_alt2(rng: random.Random, seed: int, *, case_id=None, wrongs=None) -> Item:
    """A charge for the first k units, an unknown charge for each unit after that, and one total."""
    case = pick(rng, "initial_rate", upto=WAVE,
                where=lambda c: _tiered_ok(c) and (case_id is None or c.id == case_id))
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    k, n = int(draw(rng, case, "x")), int(draw(rng, case, "x"))
    if k < 2 or n < max(k + 2, 2 * k):
        raise ItemError("the block must cover at least two units and at most half the stated total's units")
    if k > 5 and k % 5:
        raise ItemError("a block of more than five units is a round number, as a price list prints it")
    if m == b or b <= 0:
        raise ItemError("the start and the rate must be told apart, and the start must be a charge")
    F = b + m * k                      # the charge for the first k units
    T = b + m * n                       # the total for n units
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    if not Q(str(lo)) <= T <= Q(str(hi)):
        raise ItemError("the total is outside what this situation allows")
    avg = T / n
    if (avg * 100).denominator != 1 or avg == m:
        raise ItemError("the average-rate slip must print to the cent")
    per = case.roles["rate"].per
    pers = _plural(per, 2)
    core = _undollar(case.text["y_def"])
    subj = core + "," if ", " in core else core     # an aside left at the end closes before "is" (", including ...,")
    stem = (f"{_intro(case)} {_cap(subj)} is {units.money(F)} for the first {_count_word(k)} {pers} plus a fixed "
            f"charge for each additional {per}. For {_n(n)} {pers}, {subj} is {units.money(T)}. Which function f "
            f"gives {case.text['y_def']}, where x is {_mid(case.text['x_def'])} and x ≥ {_n(k)}?")

    def L(mm, bb):
        return pair(_lin(mm, bb), mm, bb)
    pool = {"fee_const": Mis(f"used the charge for the first {_count_word(k)} {pers} as the constant term",
                             L(m, F)),
            "average": Mis(f"charged every {per} at the average rate, {units.money(T)} ÷ {_n(n)}", L(avg, 0)),
            "average_fee": Mis(f"used the average rate and added the charge for the first {_count_word(k)} "
                               f"{pers}", L(avg, F)),
            "no_const": Mis("left out the fixed part of the cost", L(m, 0)),
            "average_const": Mis(f"found the fixed part correctly but charged every {per} at the average rate, "
                                 f"{units.money(T)} ÷ {_n(n)}", L(avg, b))}
    # The parent's first three routes put the block's charge or 0 in every wrong constant, so the key was always the
    # one option whose constant was neither (40 of 40 in the blind solve). One wrong option now carries the key's
    # constant with the average rate, and at most one carries the block's charge, so neither the slope nor the
    # constant singles the key out.
    # (every pair holds a route at the key's own rate, so the rate does not single the key out either)
    pairs = [("fee_const", "average"), ("fee_const", "no_const"), ("average_fee", "no_const"),
             ("average", "no_const")]
    order = list(wrongs) if wrongs else ["average_const", *rng.choice(pairs)]
    P = {"kind": "lf_tiered_from_total_alt2", "F": _r(F), "k": k, "n": n, "T": _r(T), "case": case.id}
    rationale = (f"The {_n(n)} {MINUS} {_n(k)} = {_n(n - k)} additional {pers} cost {units.money(T)} {MINUS} "
                 f"{units.money(F)} = {units.money(T - F)}, so each costs {units.money(m)}, and "
                 f"f(x) = {_cents(F)} + {_cents(m)}(x {MINUS} {_n(k)}), which is {_lin(m, b)[7:]}.")
    return _text_item("lin.tiered_from_total_alt2", "a two-part cost model from a total", "hard", seed, stem,
                      _lin(m, b), sig(m, b), [pool[w] for w in order], rng, P, rationale)


# ======================================================= lin.shift_constant_alt2

def _shift_ok(case) -> bool:
    r = case.roles
    return (r["fixed"].unit == r["rate"].unit == r["y"].unit and bool(r["rate"].per) and _standalone(case)
            and len(r["x"].grid()) >= 3)


def _amount(case, v) -> str:
    """A value of y as the equation prints it: dollars to the cent when not whole, anything else bare."""
    return _cents(v) if case.roles["y"].unit == "dollar" else _n(v)


def _slope(case, s: Q) -> str:
    body = _cents(abs(s)) if case.roles["y"].unit == "dollar" else _n(abs(s))
    return (MINUS if s < 0 else "") + body


def shift_constant_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """f(x) = s(x - a) + y1 through two stated values of f: a is the first value's input."""
    case = pick(rng, "initial_rate", upto=WAVE,
                where=lambda c: _shift_ok(c) and (case_id is None or c.id == case_id))
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    x1, x2 = draw(rng, case, "x"), draw(rng, case, "x")
    if not 0 < x1 < x2:
        raise ItemError("two distinct inputs, the first one smaller")
    s = case.sign * m
    if abs(s) == 1:
        raise ItemError("a slope of 1 would print as 1(x - a)")
    y1, y2 = b + s * x1, b + s * x2
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    if not all(v > 0 and Q(str(lo)) <= v <= Q(str(hi)) for v in (y1, y2)):
        raise ItemError("a stated value is outside what this situation allows")
    unit = case.roles["y"].unit
    if unit == "count" and (y1.denominator != 1 or y2.denominator != 1):
        raise ItemError("a count must come out whole")
    if unit == "dollar" and ((y1 * 100).denominator != 1 or (y2 * 100).denominator != 1):
        raise ItemError("no half-cent")
    keyx = ex(x1)
    if len(keyx.gridin()) > 5:
        raise ItemError("the input does not fit a grid-in")
    if len({x1, x2, y1}) < 3:
        raise ItemError("the slips must differ from the key")
    s_text = _slope(case, s)
    stem = (f"{_intro(case)} The linear function f models {case.text['y_def']}, where x is "
            f"{case.text['x_def']}. According to the model, f({_n(x1)}) = {_amount(case, y1)} and "
            f"f({_n(x2)}) = {_amount(case, y2)}. The equation f(x) = {s_text}(x {MINUS} a) + {_amount(case, y1)} "
            f"defines f, where a is a constant. What is the value of a?")
    mistakes = [Mis("used the input from the second value of f", x2),
                Mis("gave the constant term instead of the input", y1),
                Mis("left out the constant term when solving", x1 - y1 / s),
                Mis("multiplied by the slope instead of dividing by it", x1 - s * y1)]
    P = {"kind": "lf_shift_constant_alt2", "s": _r(s), "x1": _r(x1), "y1": _r(y1), "x2": _r(x2), "y2": _r(y2),
         "case": case.id}
    rationale = (f"At x = {_n(x1)} the function equals {_amount(case, y1)}, so {s_text}({_n(x1)} {MINUS} a) = 0 "
                 f"and a = {_n(x1)}.")
    named = [Mis(mi.reason, ex(mi.value)) for mi in mistakes]
    return Item("lin.shift_constant_alt2", "a constant in a point-slope rule", "hard", seed, stem, "spr", keyx,
                keyx.gridin(), rationale, params=P, spr_mistakes=gridin_mistakes(keyx, named))


# ====================================================== lin.from_table_med1_alt1

def _places(v: Q) -> int:
    p = 0
    while (v * 10 ** p).denominator != 1:
        p += 1
        if p > 3:
            return 9
    return p


def _decimal_inputs(role) -> bool:
    """At least three values on the x grid print with one and the same number of decimal places."""
    by = {}
    for v in role.grid():
        p = _places(v)
        if 1 <= p <= 2 and v > 0:
            by[p] = by.get(p, 0) + 1
    return any(c >= 3 for c in by.values())


def _letters_ok(case) -> bool:
    X, Y = case.roles["x"].letter, case.roles["y"].letter
    return (len(X) == 1 and len(Y) == 1 and X.isalpha() and Y.isalpha() and X.lower() != Y.lower()
            and not {X.lower(), Y.lower()} & {"a", "i", "e", "o"})


def _table_ok(case) -> bool:
    return (_decimal_inputs(case.roles["x"]) and _letters_ok(case) and _standalone(case)
            and any(v.denominator == 1 and v > 1 for v in case.roles["rate"].grid()))


def _head(role) -> str:
    """'Time (hours)', 'Bottles filled': a short column title from the role's label and unit."""
    label = _cap(role.label)
    if role.unit == "count":
        return label
    u = units.unit(role.unit)
    return f"{label} ({'dollars' if role.unit == 'dollar' else u.many})"


def from_table_med1_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Three decimal readings of a proportional relationship; the equation."""
    case = pick(rng, "rate", upto=WAVE, where=lambda c: _table_ok(c) and (case_id is None or c.id == case_id))
    m = draw(rng, case, "rate")
    if m.denominator != 1 or m <= 1:
        raise ItemError("the constant of proportionality is a whole number, as in the parent")
    xs: list[Q] = []
    p = None
    for _ in range(40):
        v = draw(rng, case, "x")
        vp = _places(v)
        if v <= 0 or not 1 <= vp <= 2 or v in xs or (p is not None and vp != p):
            continue
        p = vp
        xs.append(v)
        if len(xs) == 3:
            break
    if len(xs) < 3:
        raise ItemError("too few readings print to the table's precision")
    xs.sort()
    den = 10 ** p
    ys = [m * x for x in xs]
    if any(y.denominator != 1 for y in ys):
        raise ItemError("the readings must be whole numbers")
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    if not all(Q(str(lo)) <= y <= Q(str(hi)) for y in ys):
        raise ItemError("a reading is outside what this situation allows")
    X, Y = case.roles["x"].letter, case.roles["y"].letter
    table = [[_head(case.roles["x"]), _head(case.roles["y"])]] + [[dec(x), numtext(y)] for x, y in zip(xs, ys)]
    dy = ys[1] - ys[0]
    slip = m / den

    def T(v):
        return pair(f"{Y} = {coef_text(v, X)}", v, 0)
    pool = {"decimal": Mis("ignored the decimal point in the inputs", T(slip)),
            "decimal_inv": Mis("ignored the decimal point in the inputs and inverted the ratio", T(1 / slip)),
            "first_output": Mis("used the first output as the constant of proportionality", T(ys[0])),
            "change": Mis("used the change in the outputs as the constant of proportionality", T(dy)),
            "inverted": Mis("inverted the constant of proportionality", T(1 / m))}
    key = f"{Y} = {coef_text(m, X)}"
    # the key must not be the only option of its shape (a whole coefficient among three fractions), so one wrong
    # answer of the key's own shape goes first (the parent's rule)
    order = sorted(pool)
    rng.shuffle(order)
    alike = [k for k in order if ("/" in pool[k].value[0]) == ("/" in key) and pool[k].value[1] != sig(m, 0)]
    if not alike:
        raise ItemError("no named wrong answer shares the key's shape")
    lead = rng.choice(alike)
    wrong = [pool[lead]] + [pool[k] for k in order if k != lead]
    stem = (f"{_intro(case)} The table shows three values of {X}, {case.text['x_def']}, and the "
            f"corresponding values of {Y}, {case.text['y_def']}. The relationship between {X} and {Y} is "
            f"proportional. Which equation represents this relationship?")
    P = {"kind": "lf_from_table_med1_alt1", "mode": "proportional", "xs": [_r(v) for v in xs],
         "ys": [_r(v) for v in ys], "case": case.id}
    rationale = (f"Each output divided by its input is {_n(m)}, for example {numtext(ys[0])} ÷ {dec(xs[0])} = "
                 f"{_n(m)}, so {key}.")
    return _text_item("lin.from_table_med1_alt1", "a line from a table", "medium", seed, stem, key, sig(m, 0),
                      wrong, rng, P, rationale, table=table)
