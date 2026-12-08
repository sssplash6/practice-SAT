"""Scenario-driven siblings, group T8 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics, difficulty labels, formats and named wrong answers, and takes its situation
from the shared scenario library (satbank/scenarios), one case per seed, as le2.coefficient_gridin_alt2 does.

  sys.relation_pair_alt2       two_item   one count is k times the other and their difference is given (medium
                                          MCQ, either count asked), or one is d more than k times the other and
                                          their sum is given (hard grid-in). Parent: context.py relation_pair,
                                          REPLACED in serving by corrected.py relation_pair_alt1, whose named
                                          wrong answers and key spread this sibling keeps.
  sys.model_total_value_alt1   two_item   a count and a money total as a system (easy MCQ). Parent: model.py
                                          model_total_value, whose named pool this sibling keeps.
  sys.relation_pair_easy1_alt2 two_item   one count is k times the other and their total is given; either count
                                          (easy MCQ). Parent: depth.py relation_pair_easy1 (wave 2 of task 3),
                                          whose pool and key placement this sibling keeps.
  sys.model_relation_alt1      two_item   one count is k times the other and their total is given, as a system
                                          (easy MCQ). Parent: model.py model_relation, its "times_total" frame
                                          (the parent's other frame is bare number mathematics, a number x and a
                                          number y, which a situation would only rename).

The case gives the seller, the two items, their prices and how many of each (each from the case's own range);
the question sentences are this file's own. params carry `case` and every number the audit needs; the audit
never reads the case.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....scenarios import draw, fill, pick, units
from ..kit import MINUS, choices, dec, ex, num, opt_pair, q, sent, std
from .corrected import _numeric_item
from .model import _lhs, _scaled, _term

__all__ = ["relation_pair_alt2", "model_total_value_alt1", "relation_pair_easy1_alt2", "model_relation_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _again(phrase: str) -> str:
    """A count named a second time: "a team" becomes "the team" (blind solve, meeting 2026-12-07)."""
    return re.sub(r"\b(?:a|an) ", "the ", phrase)


def _told(case) -> bool:
    """A count whose words point back at a time only the case's total sentence names ("rented that night");
    the relation templates do not print that sentence."""
    return _counted(case) and not any(re.search(r"\bthat (?:night|day|week|month|morning|evening)\b",
                                                case.text[k]) for k in ("a_def", "b_def"))


def _counted(case) -> bool:
    """Both counts are named "the number of ...", so a sentence can say what each one was."""
    return case.text["a_def"].startswith("the number of ") and case.text["b_def"].startswith("the number of ")


# ================================================== sys.relation_pair_alt2

# the key's place (0 to 3 named mistakes below it), per asked count, measured over seeds 0 to 999 so each letter
# is the key 15% to 35% of the time: below the larger count sit at most three mistakes, below the smaller two
W_FIRST = (0.7, 0.4, 1, 30)
W_SECOND = (0.25, 0.35, 3, 1)


def _sides(case):
    """(big, small): the item the case sells more of is the multiple."""
    big_a = case.roles["n_a"].hi >= case.roles["n_b"].hi
    return ("a", "b") if big_a else ("b", "a")


def relation_pair_alt2(rng: random.Random, seed: int, *, case_id=None, link=None, k=None, d=None, small=None,
                       ask=None) -> Item:
    """One count is k times the other (plus d); their difference (MCQ) or their sum (grid-in) is given."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _told(c) and (case_id is None or c.id == case_id))
    # the format and the asked count are fixed by the seed alone (their own stream), so a draw thrown back below
    # never moves a seed to the other format: the parent's half and half is kept
    fixed = random.Random(f"sys.relation_pair_alt2#{seed}")
    link = link or ("difference" if fixed.random() < 0.5 else "sum")
    ask = ask or ("first" if fixed.random() < 0.5 else "second")
    big, sm = _sides(case)
    bdef, sdef = case.text[f"{big}_def"], case.text[f"{sm}_def"]
    s = Q(int(small)) if small is not None else draw(rng, case, f"n_{sm}")
    bigrole = case.roles[f"n_{big}"]
    if link == "difference":
        k = Q(int(k) if k is not None else rng.randint(3, 6))
        d = Q(0)
        first, second = k * s, s
        g = first - second
    else:
        k = Q(int(k) if k is not None else rng.randint(2, 6))
        d = Q(int(d) if d is not None else rng.randint(1, 12))
        first, second = k * s + d, s
        g = first + second
    if not Q(bigrole.lo) <= first <= Q(bigrole.hi):
        raise ItemError("the larger count is outside what this situation sells")
    if g < 12:
        raise ItemError("a stated total or difference this small is solved by guessing")
    setup = fill(case, "setup")
    if link == "difference":
        key = first if ask == "first" else second
        stem = sent(f"{setup} {_cap(bdef)} was {num(k)} times {sdef}, and {_again(bdef)} was {num(g)} more "
                    f"than {_again(sdef)}. What was {_again(bdef) if ask == 'first' else _again(sdef)}?")
        pool = [
            Mis("reported the stated difference itself", g),
            Mis("found the other group instead", second if ask == "first" else first),
            Mis("found both groups and added them", first + second),
            Mis("took the stated difference as the smaller group and multiplied it by "
                f"{num(k)}", k * g),
        ]
        if ask == "second":
            pool += [Mis(f"divided the stated difference by {num(k)} instead of by one less "
                         f"than {num(k)}", g / k),
                     Mis("added the two groups instead of subtracting them, dividing the "
                         f"stated difference by one more than {num(k)}", g / (k + 1))]
        else:
            pool += [Mis("added the two groups instead of subtracting them, dividing the "
                         f"stated difference by one more than {num(k)}, then multiplied by "
                         f"{num(k)}", k * g / (k + 1)),
                     Mis("took the stated difference as the smaller group and added the "
                         "difference to it", 2 * g)]
        if ask == "second" and g % k and g % (k + 1):
            # both named slips below the smaller count would print fractions of an item, so the key would be
            # the smallest option on every such draw
            raise ItemError("no named mistake lands below the smaller count")
        P = {"kind": "sys_relation_pair_alt2", "link": "difference", "ask": ask, "k": _p(k), "d": _p(0),
             "g": _p(g), "case": case.id}
        rationale = sent(f"If s is the smaller count, the larger is {num(k)}s, so "
                         f"{num(k)}s {MINUS} s = {num(g)}. That gives {num(k - 1)}s = "
                         f"{num(g)}, so the smaller count is {num(second)} and the larger is "
                         f"{num(first)}.")
        return _numeric_item("sys.relation_pair_alt2", "a multiple and a total", "medium",
                             seed, stem, "mcq", key, rationale, P, pool, rng,
                             W_FIRST if ask == "first" else W_SECOND, whole=True, positive=True)
    stem = sent(f"{setup} {_cap(bdef)} and {sdef} have a sum of {num(g)}. If x is {_again(bdef)} and y is "
                f"{_again(sdef)}, "
                f"the value of x is {num(d)} more than {num(k)} times the value of y. What is the value of x?")
    keyx = ex(first)
    P = {"kind": "sys_relation_pair_alt2", "link": "sum", "ask": "first", "k": _p(k), "d": _p(d), "g": _p(g),
         "case": case.id}
    rationale = sent(f"Writing x as {num(k)} times y plus {num(d)} and adding leaves {num(k + 1)} times y "
                     f"equal to {num(g - d)}, so y is {num(second)} and x is {num(first)}.")
    # the parent's grid-in names one typed slip for a stated sum; its others are worded for a difference
    return Item("sys.relation_pair_alt2", "a multiple and a total", "hard", seed, stem,
                "spr", keyx, keyx.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(keyx, [Mis("counted the other quantity instead", ex(second))]))


# ============================================== sys.model_total_value_alt1

_NOT_LETTERS = set("aio")          # read as words or digits beside the sentence
_FOR = {"fee", "charge", "toll", "registration fee", "amount"}     # "the fee for each", not "of each"
# the parent's pool holds three pairs of options that are one system written two ways (the same equation with
# its terms or its two equations in the other order); offering both of a pair lets a student cross off two
# options at once, so the three wrong answers are drawn from one of each (plus "count_as_total", added)
_DISTINCT = ["swap_prices", "swap_totals", "swap_prices_totals", "product_total", "product_and_count",
             "revenues_equal"]


def _money(case) -> bool:
    return (_counted(case) and case.roles["price_a"].unit == "dollar" and case.roles["price_b"].unit == "dollar"
            and not case.text["measure"].startswith("number"))


def model_total_value_alt1(rng: random.Random, seed: int, *, case_id=None, pa=None, pb=None, na=None,
                           nb=None) -> Item:
    """x + y = a count, p x + q y = a money total, in a scenario-library situation: which pair says that?"""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _money(c) and (case_id is None or c.id == case_id))
    p = q(pa) if pa is not None else draw(rng, case, "price_a")
    qq = q(pb) if pb is not None else draw(rng, case, "price_b")
    x0 = int(na) if na is not None else int(draw(rng, case, "n_a"))
    y0 = int(nb) if nb is not None else int(draw(rng, case, "n_b"))
    if p == qq:
        raise ItemError("two equal prices make the swapped option identical")
    n = x0 + y0
    t = p * x0 + qq * y0
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= t <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")
    if t == n:
        raise ItemError("equal totals would make two options read the same")
    vx, vy = case.roles["n_a"].letter, case.roles["n_b"].letter
    if vx == vy or {vx, vy} & _NOT_LETTERS or len(vx) != 1 or len(vy) != 1:
        raise ItemError("the case's two letters must differ and read as letters")
    style = "dec" if p.denominator != 1 or qq.denominator != 1 or t.denominator != 1 else "frac"
    m = case.text["measure"]
    of = "for" if m in _FOR else "of"
    usd = lambda v: units.qty(v, "dollar")                                  # noqa: E731
    stem = sent(f"{fill(case, 'setup')} The {m} {of} each {case.text['a_one']} is {usd(p)}, and the {m} {of} each "
                f"{case.text['b_one']} is {usd(qq)}. {fill(case, 'total_def', {'total': t})} The sum of "
                f"{case.text['a_def']} and {case.text['b_def']} is {num(n)}. If {vx} is {_again(case.text['a_def'])} "
                f"and {vy} is {_again(case.text['b_def'])}, which system of equations represents this situation?")

    count = lambda total: std(1, 1, total, vx, vy, style=style)            # noqa: E731
    value = lambda a, b, total: std(a, b, total, vx, vy, style=style)      # noqa: E731

    def build(first_is_count, a, b, ct, vt, swapped=None):
        if swapped is None:
            v = value(a, b, vt)
        else:                       # the same swap, printed second unknown first
            v = std(swapped[0], swapped[1], vt, vy, vx, style=style)
        c = count(ct)
        return opt_pair(c, v) if first_is_count else opt_pair(v, c)

    first_count = True              # the parent's order, count first
    key = build(first_count, p, qq, n, t)
    prod = f"{num(n)}({num(t) if style == 'frac' else dec(t)})"
    tw = "money total"
    pool = {
        "swap_prices": Mis("swapped the two prices, so each unknown carries the "
                           "other one's price",
                           build(first_count, qq, p, n, t)),
        "swap_vars": Mis("swapped the two prices and wrote the second unknown first",
                         build(first_count, None, None, n, t,
                               swapped=(p, qq))),
        "swap_vars_totals": Mis("swapped the two prices and also swapped the two "
                                "totals",
                                build(first_count, None, None, t, n,
                                      swapped=(p, qq))),
        "swap_totals": Mis(f"used the {tw} as the number of items and the number "
                           f"of items as the {tw}", build(first_count, p, qq, t, n)),
        "swap_prices_totals": Mis("swapped the two prices and also swapped the two "
                                  "totals", build(first_count, qq, p, t, n)),
        "reorder_swap": Mis("gave each equation the other equation's total",
                            build(not first_count, p, qq, t, n)),
        "swap_prices_reorder": Mis("swapped the two prices and gave each equation the "
                                   "other equation's total",
                                   build(not first_count, qq, p, t, n)),
        "product_total": Mis(f"multiplied the {tw} by the number of items instead "
                             "of leaving it as the total",
                             opt_pair(count(n),
                                      f"{_lhs(p, qq, vx, vy, style)} = {prod}")),
        "product_and_count": Mis(f"multiplied the {tw} by the number of items and "
                                 f"used that {tw} as the number of items",
                                 opt_pair(count(t),
                                          f"{_lhs(p, qq, vx, vy, style)} = {prod}")),
        "count_as_total": Mis("put the number of items on the right of the money equation as well",
                              opt_pair(count(n), value(p, qq, n))),
        "revenues_equal": Mis("set the amounts taken in for the two items equal and used the "
                              "number of items as the coefficient of each unknown",
                              opt_pair(f"{_term(p, vx, style)} = {_term(qq, vy, style)}",
                                       std(n, n, t, vx, vy, style=style))),
    }
    P = {"kind": "sys_model_total_alt1", "n": n, "p": _p(p), "q": _p(qq), "t": _p(t), "order": "count_first",
         "vx": vx, "vy": vy, "style": style, "case": case.id}
    rationale = sent(f"Counting the items gives {count(n)}, and adding up what they "
                     f"cost gives {value(p, qq, t)}, because {vx} of them cost "
                     f"{usd(p)} each and {vy} of them cost {usd(qq)} each.")
    # the stem states the count, so two or three of the wrong answers keep "x + y = n" and miss the money
    # equation (blind solve, meeting 2026-12-07: the key alone carried the stated sum)
    keep = ["swap_prices", "product_total", "count_as_total"]
    n_keep = rng.choice([2, 3])
    rest = [k for k in _DISTINCT if k not in keep]
    names = rng.sample(keep, n_keep) + rng.sample(rest, 3 - n_keep)
    ch, why, letter = assemble_text(key, [pool[k] for k in names], rng)
    return Item("sys.model_total_value_alt1", "modelling a count and a total", "easy",
                seed, stem, "mcq", ex(1), letter, rationale, ch, why, ch, params=P)


# ============================================== sys.relation_pair_easy1_alt2

_K_WORD = {2: "twice", 3: "3 times", 4: "4 times", 5: "5 times"}


def relation_pair_easy1_alt2(rng: random.Random, seed: int, *, case_id=None, k=None, small=None,
                             ask=None) -> Item:
    """One count is k times the other and the total is given; one of the counts (the parent's _easy, with the
    situation from a two_item case)."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _told(c) and (case_id is None or c.id == case_id))
    big, sm = _sides(case)
    bdef, sdef = case.text[f"{big}_def"], case.text[f"{sm}_def"]
    ask = ask or rng.choice(["first", "first", "first", "second"])
    # how many named wrong answers print below the key when the larger count is asked, as the parent: 3 (key D)
    # needs g/k and g/2 whole and different, so k is not 2 and the smaller count is a multiple of k; 2 (key C)
    # needs g/2 whole
    below = rng.choice([1, 2, 3]) if ask == "first" else 0
    if k is None:
        k = rng.choice([3, 4, 5] if below == 3 else [2, 3, 4, 5])
    k = Q(int(k))
    if small is None:
        step = int(k) if below == 3 else (2 if below == 2 and int(k) % 2 == 0 else 1)
        grid = [int(v) for v in case.roles[f"n_{sm}"].grid() if int(v) % step == 0]
        if not grid:
            raise ItemError("no count in this situation's range fits")
        small = rng.choice(grid)
    small = Q(int(small))
    bigv = k * small
    bigrole = case.roles[f"n_{big}"]
    if not Q(bigrole.lo) <= bigv <= Q(bigrole.hi):
        raise ItemError("the larger count is outside what this situation sells")
    g = bigv + small
    key = bigv if ask == "first" else small
    kt = _K_WORD[int(k)]
    stem = sent(f"{fill(case, 'setup')} Together, {bdef} and {sdef} added up to {num(g)}. {_cap(_again(bdef))} "
                f"was {kt} {_again(sdef)}. What was {_again(bdef) if ask == 'first' else _again(sdef)}?")

    def whole(v):
        v = q(v)
        return v if v.denominator == 1 and v > 0 and v != key else None
    pool = {
        "other": Mis("found the smaller count instead" if ask == "first" else
                     f"found the larger count, the one that is {kt} the other, "
                     "instead", small if ask == "first" else bigv),
        "over_k": Mis(f"divided the total by {num(k)} instead of by {num(k + 1)}, "
                      "forgetting that the total includes both counts",
                      whole(g / k)),
        "half": Mis("split the total evenly between the two counts", whole(g / 2)),
        "total": Mis("gave the total for both counts", g),
        "minus_k": Mis(f"subtracted {num(k)} from the total instead of dividing",
                       whole(g - k)),
        "k_total": Mis(f"multiplied the total by {num(k)} instead of dividing it",
                       g * k),
    }
    seen, lower, above = {key}, [], []
    names = list(pool)
    rng.shuffle(names)
    for nm in names:
        v = pool[nm].value
        if v is None or v in seen or (ask == "second" and nm == "k_total"):
            continue
        seen.add(v)
        (lower if v < key else above).append(nm)
    if ask == "first":
        j = 3 - below                     # wrong answers above the key: D, C, B
        if len(above) < j or len(lower) < below:
            raise ItemError("not enough named wrong answers on one side")
        wrongs = lower[:below] + above[:j]
    else:
        if len(above) < 3:
            raise ItemError("not enough named wrong answers above the key")
        wrongs = above[:3]
    mis = [pool[w] for w in wrongs if pool[w].value is not None]
    P = {"kind": "sys_relation_easy1_alt2", "k": _p(k), "g": _p(g), "ask": ask, "case": case.id}
    rationale = sent(f"The larger count is {num(k)} times the smaller, so together "
                     f"they make {num(k + 1)} times the smaller: {num(k + 1)} times "
                     f"the smaller is {num(g)}, the smaller count is {num(small)}, "
                     f"and the larger is {num(bigv)}.")
    keyx = ex(key)
    ch, tex, why, letter = choices(keyx, mis, rng)
    return Item("sys.relation_pair_easy1_alt2", "a multiple and a total", "easy", seed, stem, "mcq", keyx,
                letter, rationale, ch, why, tex, params=P)


# ================================================= sys.model_relation_alt1

def model_relation_alt1(rng: random.Random, seed: int, *, case_id=None, k=None, small=None) -> Item:
    """One count is k times the other and the total is given, in a two_item case: which system says that?"""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _told(c) and (case_id is None or c.id == case_id))
    big, sm = _sides(case)
    bdef, sdef = case.text[f"{big}_def"], case.text[f"{sm}_def"]
    k = int(k) if k is not None else rng.randint(2, 9)
    s_ = int(small) if small is not None else int(draw(rng, case, f"n_{sm}"))
    bigv = k * s_
    bigrole = case.roles[f"n_{big}"]
    if not Q(bigrole.lo) <= bigv <= Q(bigrole.hi):
        raise ItemError("the larger count is outside what this situation sells")
    total = bigv + s_
    if k == total:
        raise ItemError("the multiplier and the total would make two options match")
    vx, vy = case.roles[f"n_{big}"].letter, case.roles[f"n_{sm}"].letter
    if vx == vy or {vx, vy} & _NOT_LETTERS or len(vx) != 1 or len(vy) != 1:
        raise ItemError("the case's two letters must differ and read as letters")
    stem = sent(f"{fill(case, 'setup')} {_cap(bdef)} was {k} times {sdef}, and the two numbers added up to "
                f"{num(total)}. If {vx} is {_again(bdef)} and {vy} is {_again(sdef)}, which system of equations "
                f"represents this "
                f"situation?")
    pair = lambda a, b: opt_pair(f"{a}", f"{b}")                     # noqa: E731
    first = lambda m, w: f"{vx} = {_scaled(m, vy)}" if w else \
        f"{vy} = {_scaled(m, vx)}"                                   # noqa: E731
    second = lambda tt: std(1, 1, tt, vx, vy)                        # noqa: E731
    key = pair(first(k, True), second(total))
    pool = {
        "reverse": Mis("made the smaller quantity the multiple of the larger one",
                       pair(first(k, False), second(total))),
        "swap_numbers": Mis("used the total as the multiplier and the multiplier "
                            "as the total", pair(first(total, True), second(k))),
        "reverse_swap": Mis("reversed the multiple and also swapped the "
                            "multiplier with the total",
                            pair(first(total, False), second(k))),
        "sum_as_multiple": Mis("wrote the total as a multiple instead of a sum",
                               pair(first(k, True), f"{vx} = {_scaled(total, vy)}")),
        "k_more": Mis(f"read \"{k} times\" as \"{k} more than\"",
                      pair(f"{vx} = {vy} + {k}", second(total))),
        "times_more": Mis(f"read \"{k} times\" as \"{k} times more than\", adding {vy} to {k}{vy}",
                          pair(f"{vx} = {_scaled(k + 1, vy)}", second(total))),
    }
    P = {"kind": "sys_model_relation_alt1", "shape": "times_total", "k": k, "total": total, "add": 0, "gap": 0,
         "vx": vx, "vy": vy, "case": case.id}
    rationale = sent(f"'{k} times' gives {first(k, True)}, and 'added up to' "
                     f"gives {second(total)}.")
    # the stem states the sum, so an option set where only the key carries it is solved by form (blind solve,
    # meeting 2026-12-07): two or three of the wrong answers keep the stated sum and miss the multiple
    keep = ["reverse", "k_more", "times_more"]
    n_keep = rng.choice([2, 3])
    names = rng.sample(keep, n_keep) + rng.sample(["swap_numbers", "reverse_swap", "sum_as_multiple"], 3 - n_keep)
    ch, why, letter = assemble_text(key, [pool[n] for n in names], rng)
    return Item("sys.model_relation_alt1", "modelling a stated relation", "easy", seed,
                stem, "mcq", ex(1), letter, rationale, ch, why, ch, params=P)
