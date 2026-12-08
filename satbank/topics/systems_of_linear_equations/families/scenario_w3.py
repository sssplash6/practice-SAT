"""Scenario-driven siblings, wave 3 of task 3, group W3g (spec/meeting-2026-12-07/scenarios/WAVE3.md).

Each keeps its parent's mathematics, difficulty labels, formats and named wrong answers, and takes its situation
from the shared scenario library (satbank/scenarios, structure `two_item`, wave s1), one case per seed, as
le2.coefficient_gridin_alt2 does.

  sys.purchase_solve_alt1   two_item   the price (or weight) of each item, the total and how many items in all are
                                       given; how many of one kind (medium MCQ and grid-in), or, on a grid-in with
                                       a money total, the part of the total one kind accounts for. Parent:
                                       context.py `purchase_solve`, its "count_value" shape; its named pool
                                       (the off-by-one pair left out: no working produces key + 1 or key - 1,
                                       as task 5 found for purchase_solve_easy1), the key placed by
                                       corrected.py `spread` so it can sit at any letter.
  sys.model_purchase_alt1   two_item   two customers buy different numbers of the two items for two totals:
                                       which system represents it, with the prices as the unknowns (easy MCQ).
                                       Parent: model.py `model_purchase`, whose named pool and choice of three it
                                       keeps.

The case gives the seller, the two items, their prices (or weights) and how many of each, each from the case's own
range; the question sentences are this file's own. A plural ("cartons of eggs") is taken only where the case's own
a_def confirms it ("the number of cartons of eggs sold"), so no plural is guessed. params carry `case` and every
number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....scenarios import draw, fill, pick, units
from ....scenarios.names import NAMES
from ..kit import num, opt_pair, q, sent, std
from .corrected import _numeric_item

__all__ = ["purchase_solve_alt1", "model_purchase_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped

_FOR = {"fee", "charge", "toll", "registration fee", "amount"}     # "the fee for each", not "of each"
_NOT_LETTERS = set("aio")


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _plural_word(w: str) -> str:
    if w.endswith(("s", "x", "z", "ch", "sh")):
        return w + "es"
    if w.endswith("y") and w[-2:-1] not in "aeiou":
        return w[:-1] + "ies"
    if w.endswith("f"):
        return w[:-1] + "ves"
    return w + "s"


def _plural(one: str) -> str:
    """'carton of eggs' -> 'cartons of eggs', 'sourdough loaf' -> 'sourdough loaves': the head noun is the word
    before the first of/for/in, or the last word."""
    m = re.search(r" (of|for|in) ", one)
    head, tail = (one[:m.start()], one[m.start():]) if m else (one, "")
    words = head.split(" ")
    words[-1] = _plural_word(words[-1])
    return " ".join(words) + tail


def plural_of(case, side: str) -> str | None:
    """The plural of a_one (or b_one), only when the case's own a_def (b_def) prints it."""
    many = _plural(case.text[f"{side}_one"])
    d = case.text[f"{side}_def"]
    return many if re.match(rf"the number of {re.escape(many)}\b", d) else None


def _counted(case) -> bool:
    return case.text["a_def"].startswith("the number of ") and case.text["b_def"].startswith("the number of ")


def _letters(case) -> tuple[str, str]:
    vx, vy = case.roles["n_a"].letter, case.roles["n_b"].letter
    if vx == vy or {vx, vy} & _NOT_LETTERS or len(vx) != 1 or len(vy) != 1 or not (vx + vy).isalpha():
        return "x", "y"
    return vx, vy


# ================================================== sys.purchase_solve_alt1

def _per_item(case) -> bool:
    """Both items measured in one unit, a measure that reads "the price of each ...", a count for each."""
    return (_counted(case) and case.roles["price_a"].unit == case.roles["price_b"].unit
            and not case.text["measure"].startswith("number"))


# the key's place (0 to 3 named mistakes below it), measured over seeds 0 to 999 so each letter is the key
# 15% to 35% of the time
W_COUNT = (1.5, 1.2, 0.8, 0.8)
DROP_TOP = 0.8       # the share of top-only draws thrown back (measured with W_COUNT, seeds 0 to 999)


def purchase_solve_alt1(rng: random.Random, seed: int, *, case_id=None, pa=None, pb=None, na=None, nb=None,
                        fmt=None, ask=None) -> Item:
    """Each item's price, the total and the number of items in all: how many of one kind, or how much for one."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _per_item(c) and (case_id is None or c.id == case_id))
    # the format and the asked quantity come from the seed alone (their own stream), so a draw thrown back below
    # never moves a seed to the other format
    fixed = random.Random(f"sys.purchase_solve_alt1#{seed}")
    fmt = fmt or ("spr" if fixed.random() < 0.35 else "mcq")
    roll = fixed.random()
    p = q(pa) if pa is not None else draw(rng, case, "price_a")
    qq = q(pb) if pb is not None else draw(rng, case, "price_b")
    x0 = Q(int(na) if na is not None else int(draw(rng, case, "n_a")))
    y0 = Q(int(nb) if nb is not None else int(draw(rng, case, "n_b")))
    if p == qq:
        raise ItemError("two equal prices leave nothing to solve")
    n = x0 + y0
    t = p * x0 + qq * y0
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= t <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")
    unit = case.roles["price_a"].unit
    money = unit == "dollar"
    a_many = plural_of(case, "a")
    if ask is None:
        if fmt == "spr" and money and a_many and roll < 0.4:
            ask = "spend_first"
        else:
            ask = "first" if roll < 0.7 else "second"
    if ask == "spend_first" and not (money and a_many):
        raise ItemError("only a money total with a plural it can name splits into dollars for one kind")
    m = case.text["measure"]
    of = "for" if m in _FOR else "of"
    show = lambda v: units.qty(v, unit)                                     # noqa: E731
    a_def, b_def = case.text["a_def"], case.text["b_def"]
    head = (f"{fill(case, 'setup')} The {m} {of} each {case.text['a_one']} is {show(p)}, and the {m} {of} each "
            f"{case.text['b_one']} is {show(qq)}. {fill(case, 'total_def', {'total': t})} {_cap(a_def)} and "
            f"{b_def} add up to {num(n)}.")
    if ask == "spend_first":
        key = p * x0
        question = f"What is the total {m}, in dollars, {of} the {a_many}?"
    else:
        key = x0 if ask == "first" else y0
        question = f"What is {a_def if ask == 'first' else b_def}?"
    stem = sent(f"{head} {question}")
    asked_one = case.text["a_one" if ask != "second" else "b_one"]
    if ask == "spend_first":
        pool = [
            Mis(f"found the number of {a_many} and stopped before multiplying by the {m} {of} each", x0),
            Mis(f"found the total {m} {of} the other kind of item instead", qq * y0),
            Mis(f"multiplied the {m} {of} each {case.text['a_one']} by the combined count of {num(n)}, not only by "
                f"{a_def}", p * n),
        ]
    else:
        pool = [
            Mis(f"split the combined count of {num(n)} evenly between the two kinds", n / 2),
            Mis(f"used the {m} {of} each {case.text['a_one']} as the count instead of solving the system", p),
            Mis(f"used the {m} {of} each {case.text['b_one']} as the count instead of solving the system", qq),
            Mis(f"divided the total by the {m} {of} each {case.text['a_one']} instead of solving the system",
                t / p),
            Mis(f"divided the total by the {m} {of} each {case.text['b_one']} instead of solving the system",
                t / qq),
            Mis(f"found {b_def if ask == 'first' else a_def} instead", y0 if ask == "first" else x0),
            Mis(f"subtracted the combined count of {num(n)} from the total without using the {m}s", t - n),
            Mis(f"divided the total by the combined {m} of one of each kind instead of solving the system",
                t / (p + qq)),
        ]
        # substitution leaves (own - other) x (asked count) = total - other x combined count; each slip below
        # keeps that working but ends it wrongly
        own, oth = (p, qq) if ask == "first" else (qq, p)
        other_one = case.text["b_one" if ask == "first" else "a_one"]
        gap = abs(t - oth * n)
        pool += [
            Mis(f"substituted for the other count but divided by the {m} {of} each {asked_one} instead of by the "
                f"difference between the two {m}s", gap / own),
            Mis(f"substituted for the other count but divided by the {m} {of} each {other_one} instead of by the "
                f"difference between the two {m}s", gap / oth),
            Mis(f"substituted for the other count but added the two {m}s where their difference belongs",
                gap / (own + oth)),
            Mis(f"subtracted the combined count of {num(n)} from the total without first multiplying it by the "
                f"{m} {of} each {other_one}, then divided by the difference between the two {m}s",
                abs(t - n) / abs(own - oth)),
        ]
    # a slip a hundred times off the key is not a trap anyone keeps ($3 offered as a count beside 363 items)
    pool = [mm for mm in pool if key / 30 <= q(mm.value) <= key * 30]
    if ask != "spend_first":
        # a count of one kind is at most the combined count, so a larger option is ruled out at sight
        pool = [mm for mm in pool if q(mm.value) <= n]
    P = {"kind": "sys_purchase_solve_alt1", "shape": "count_value", "n": _p(n), "p": _p(p), "q": _p(qq),
         "t": _p(t), "ask": ask, "case": case.id}
    rationale = sent(f"With x for {a_def} and y for {b_def}, x + y = {num(n)} and "
                     f"{std(p, qq, t, 'x', 'y', style='dec')}. Putting y = {num(n)} − x into the second equation "
                     f"leaves x = {num(x0)}, so y = {num(y0)}."
                     + (f" The {a_many} then account for {show(p)} × {num(x0)} = {show(key)}."
                        if ask == "spend_first" else ""))
    if fmt != "spr":
        # with every count option at most the combined count, the larger count is often above every named slip
        # and could only print as D; most of those draws are thrown back so the key is not the top option by habit
        vals = {q(mm.value) for mm in pool}
        vals = {v for v in vals if v.denominator == 1 and 0 < v != key and v <= max(100, 20 * key)}
        if not any(v > key for v in vals) and rng.random() < DROP_TOP:
            raise ItemError("the key would be the largest option again")
    if fmt == "spr":
        if key.denominator != 1 and (key * 100).denominator != 1:
            raise ItemError("a grid-in answer has to be whole or in cents")
        if len(E(key).gridin().lstrip("-")) > 5:
            raise ItemError("the grid-in answer does not fit the five-character grid")
    return _numeric_item("sys.purchase_solve_alt1", "a system from a purchase", "medium", seed, stem, fmt, key,
                         rationale, P, pool, rng, W_COUNT, whole=True, positive=True)


# ================================================== sys.model_purchase_alt1

# a subscription or a pass for a month or a year is bought one at a time, and a car wash is a service for one car;
# "Kofi bought 3 monthly subscriptions and 6 yearly subscriptions" is not a purchase anyone makes
_ONE_AT_A_TIME = ("subscription", "monthly", "yearly", "wash")
# one customer buys several of an item only when it is cheap (at most $30 at the top of the case's range) or is a
# ticket or seat for each member of a group; 6 pairs of running shoes or 6 serving bowls is not one shopper's purchase
_BULK_TOP = 30
_PER_PERSON = ("ticket", "seat")
# each customer's count of each item; the parent draws 2 to 9, which reads as a stockpile for one shopper
_COUNTS = (2, 6)


def _bulk(case) -> bool:
    """Both items something one customer buys several of."""
    if any(w in case.text[f"{s}_one"] for s in "ab" for w in _ONE_AT_A_TIME):
        return False
    cheap = all(Q(str(case.roles[f"price_{s}"].hi)) <= _BULK_TOP for s in "ab")
    group = all(any(w in case.text[f"{s}_one"] for w in _PER_PERSON) for s in "ab")
    return cheap or group


def _sold_pair(case) -> bool:
    """Two items a seller sells at one price each, both plurals printed by the case itself, each an item one
    customer could buy several of."""
    if not _bulk(case):
        return False
    return (_counted(case) and case.roles["price_a"].unit == "dollar" and case.roles["price_b"].unit == "dollar"
            and case.text["measure"] == "price" and case.text["a_def"].endswith(" sold")
            and case.text["b_def"].endswith(" sold") and plural_of(case, "a") is not None
            and plural_of(case, "b") is not None)


def model_purchase_alt1(rng: random.Random, seed: int, *, case_id=None, p1=None, q1=None, p2=None, q2=None,
                        pa=None, pb=None, wrongs=None) -> Item:
    """Two customers, two goods, two totals, in a scenario-library situation: which pair of equations says that?"""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _sold_pair(c) and (case_id is None or c.id == case_id))
    A = q(pa) if pa is not None else draw(rng, case, "price_a")
    B = q(pb) if pb is not None else draw(rng, case, "price_b")
    p1 = int(p1 if p1 is not None else rng.randint(*_COUNTS))
    q1 = int(q1 if q1 is not None else rng.randint(*_COUNTS))
    p2 = int(p2 if p2 is not None else rng.randint(*_COUNTS))
    q2 = int(q2 if q2 is not None else rng.randint(*_COUNTS))
    if p1 * q2 == p2 * q1:
        raise ItemError("the two purchases say the same thing")
    if len({p1, q1, p2, q2}) < 4:
        raise ItemError("a repeated count would make two options read the same")
    t1, t2 = p1 * A + q1 * B, p2 * A + q2 * B
    if t1 == t2:
        raise ItemError("equal totals would make two options read the same")
    vx, vy = _letters(case)
    style = "dec" if t1.denominator != 1 or t2.denominator != 1 else "frac"
    a_one, b_one = case.text["a_one"], case.text["b_one"]
    a_many, b_many = plural_of(case, "a"), plural_of(case, "b")
    n1, n2 = rng.sample(NAMES, 2)
    usd = lambda v: units.qty(v, "dollar")                                  # noqa: E731
    stem = sent(f"{fill(case, 'setup')} Each {a_one} sells for the same price, and each {b_one} sells for the "
                f"same price. {n1} bought {p1} {a_many} and {q1} {b_many} for a total of {usd(t1)}, and {n2} "
                f"bought {p2} {a_many} and {q2} {b_many} for a total of {usd(t2)}. Which of the following systems "
                f"of equations represents this situation, if {vx} is the price, in dollars, of each {a_one} and "
                f"{vy} is the price, in dollars, of each {b_one}?")

    def sys_(a, b, c, d, e, f):
        # joined by "and": a comma join runs into a total's thousands comma ("= 1,542, 7s + 3r")
        return f"{std(a, b, c, vx, vy, style=style)} and {std(d, e, f, vx, vy, style=style)}"

    key = sys_(p1, q1, t1, p2, q2, t2)
    pool = {
        "transpose": Mis("read the two counts down the columns instead of across the rows, pairing both "
                         f"customers' counts of {a_many} in one equation", sys_(p1, p2, t1, q1, q2, t2)),
        "swap_totals": Mis("gave each purchase the other purchase's total", sys_(p1, q1, t2, p2, q2, t1)),
        "transpose_swap": Mis("read the counts down the columns and gave each equation the other total",
                              sys_(p1, p2, t2, q1, q2, t1)),
        "swap_within": Mis("attached each count to the other item's price", sys_(q1, p1, t1, q2, p2, t2)),
        "total_as_coef1": Mis("put the total where the second count belongs and the second count on the right",
                              sys_(p1, t1, q1, p2, t2, q2)),
        "total_as_coef2": Mis("put the total where the first count belongs and the second count on the right",
                              sys_(t1, p1, q1, t2, p2, q2)),
    }
    names = list(pool) if wrongs is None else list(wrongs)
    P = {"kind": "sys_model_purchase_alt1", "p1": p1, "q1": q1, "t1": _p(t1), "p2": p2, "q2": q2, "t2": _p(t2),
         "vx": vx, "vy": vy, "style": style, "case": case.id}
    rationale = sent(f"Each purchase gives one equation: {p1} at {vx} dollars each and {q1} at {vy} dollars each "
                     f"come to {usd(t1)}, and {p2} and {q2} come to {usd(t2)}.")
    ch, why, letter = assemble_text(key, [pool[k] for k in names if k in pool], rng)
    return Item("sys.model_purchase_alt1", "modelling two purchases", "easy", seed, stem, "mcq", E(1), letter,
                rationale, ch, why, ch, params=P)
