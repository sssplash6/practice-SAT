"""Scenario-driven sibling, task 3 wave 2 (spec/meeting-2026-12-07/scenarios/WAVE2.md): the parent's mathematics,
difficulty and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  lin1.expression_in_terms_alt1   an expression in terms of one variable (easy, MCQ, expression options). Parent
                                  lin1.expression_in_terms (families/context.py), two of its four shapes:
                                    unit_rate  a rate times the variable; rate cases (any unit: a price per
                                               pound, bottles per minute, miles per hour);
                                    two_kinds  N things of two kinds, x of the dearer one: (p - q)x + qN;
                                               two_item cases whose counts are things sold at two prices.
                                  The parent's other two shapes are a person's count of collectibles and a
                                  rectangle whose sides are unknown; no structure gives either (a shape case
                                  prints its sides), so they stay in the parent.

params carry `case` and every number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....scenarios import draw, fill, pick, units
from .kit import sent

__all__ = ["expression_in_terms_alt1"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped

_SOLD = re.compile(r"^the number of (.+) sold$")
_BAD_LETTERS = {"a", "i", "e", "o"}       # a letter that reads as an English word or a constant


def _n(v) -> str:
    """A coefficient as the options print it: 12, 0.25, 4.5, 1,950."""
    return units.number(Q(v))


def _cap(s: str) -> str:
    return s[0].upper() + s[1:]


def _rate_ok(case) -> bool:
    x = case.roles["x"]
    return bool(x.letter) and x.letter.lower() not in _BAD_LETTERS and "{" not in case.text["y_def"] \
        and "{" not in case.text["x_def"]


def _sold_ok(case) -> bool:
    # 'pounds of oyster mushrooms' are not things counted one by one, so "a total of N" would not read true
    return (bool(_SOLD.match(case.text["a_def"]) and _SOLD.match(case.text["b_def"]))
            and not case.text["a_def"].startswith("the number of pounds")
            and case.text["measure"] == "price" and case.roles["price_a"].unit == "dollar")


def _unit_rate(rng, case):
    rate = draw(rng, case, "rate")
    if rate <= 0 or rate == 1:
        raise ItemError("a rate of 1 prints the key as 1x")
    v = case.roles["x"].letter
    r = _n(rate)
    stem = (f"{fill(case, 'setup', {'rate': rate})} If {v} is {case.text['x_def']}, which of the following "
            f"expressions represents {case.text['y_def']}?")
    key = f"{r}{v}"
    mistakes = [Mis(f"added the rate, {r}, to {v} instead of multiplying", f"{r} + {v}"),
                Mis(f"divided the rate, {r}, by {v}", f"{r}/{v}"),
                Mis(f"divided {v} by the rate, {r}", f"{v}/{r}")]
    return stem, key, mistakes, {"shape": "unit_rate", "price": [rate.numerator, rate.denominator], "var": v}


def _two_kinds(rng, case):
    pa, pb = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    if not pa < pb:
        raise ItemError("the b item must be the dearer one")
    na, nb = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    N = na + nb
    total = pa * na + pb * nb
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= total <= Q(str(hi)):
        raise ItemError("the day's sales are outside what this situation takes in")
    if (pb - pa) == pa or pa * N == pb - pa:
        raise ItemError("two printed numbers would coincide")
    v = "x"
    many_a, many_b = _SOLD.match(case.text["a_def"]).group(1), _SOLD.match(case.text["b_def"]).group(1)
    # the two kinds are named by the case's own plurals, never "items" (a car wash sells washes; blind solve
    # W2small, Q165 and Q167)
    stem = (f"{fill(case, 'setup')} On one day, a total of {N:,} {many_a} and {many_b} were sold. Each "
            f"{case.text['a_one']} sold for {units.qty(pa, 'dollar')}, and each {case.text['b_one']} sold for "
            f"{units.qty(pb, 'dollar')}. If {v} is {case.text['b_def']} that day, which of the following expressions "
            f"represents the total amount, in dollars, of that day's sales of {many_a} and {many_b}?")
    key = f"{_n(pb - pa)}{v} + {_n(pa * N)}"
    mistakes = [
        Mis(f"counted the {N:,} sales and forgot the two different prices", f"{N:,}{v}"),
        Mis("added the two prices and applied the sum to the dearer kind only", f"{_n(pa + pb)}{v}"),
        Mis("added the two prices instead of subtracting one from the other", f"{_n(pa + pb)}{v} + {_n(pa * N)}"),
    ]
    P = {"shape": "two_kinds", "n": N, "p": [pb.numerator, pb.denominator], "q": [pa.numerator, pa.denominator],
         "var": v}
    return stem, key, mistakes, P


def expression_in_terms_alt1(rng: random.Random, seed: int, *, case_id=None, shape=None) -> Item:
    """An expression in terms of one variable, in a scenario-library situation."""
    shape = shape or rng.choice(["unit_rate", "two_kinds"])
    if shape == "unit_rate":
        case = pick(rng, "rate", upto=WAVE, where=lambda c: _rate_ok(c) and (case_id is None or c.id == case_id))
        stem, key, mistakes, P = _unit_rate(rng, case)
    else:
        case = pick(rng, "two_item", upto=WAVE, where=lambda c: _sold_ok(c) and (case_id is None or c.id == case_id))
        stem, key, mistakes, P = _two_kinds(rng, case)
    if len({key} | {m.value for m in mistakes}) != 4:
        raise ItemError("two options would read the same")
    P.update({"kind": "lin1_expression_alt1", "case": case.id})
    ch, why, letter = assemble_text(key, mistakes, rng)
    return Item("lin1.expression_in_terms_alt1", "modelling", "easy", seed, sent(stem), "mcq",
                E(1), letter, f"In terms of {P['var']} the total is {key}.", ch, why, ch, params=P)
