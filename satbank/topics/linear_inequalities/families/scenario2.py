"""Scenario-driven siblings, wave 2 (task 3 of spec/meeting-2026-12-07/TASKS.md, WAVE2.md): a parent's
mathematics and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Same pattern as families/scenario.py (wave 1), kept in its own file
so that the two can be reviewed apart; the few helpers they share are copied, not imported.

  ineq.model_system_alt1    a system of two constraints on two kinds of item (two_item, cases whose items are
                            bought or loaded: measure cost, weight or mass). easy: at least N items and a total
                            at most a limit (the parent's count_cost frame, official 1.11 shape); medium: a total
                            at most a limit and one count at least k times the other (the parent's laundry
                            frame, official 2.6 shape). Parent ineq.model_system.
  ineq.pair_max_alt4        the most of the larger kind when at least N items must be included and the total
                            is capped (two_item, same cases), medium MCQ. Parent ineq.pair_max, which serves as
                            its corrected sibling ineq.pair_max_alt2; the wrong answers are that sibling's
                            named pool (traps._pair_pool), picked with traps.spread_pick.
  ineq.interpret_alt1       what one piece of a modelled inequality means (parent ineq.interpret). hard: one
                            term of a x + b y <= c read as a total (two_item, cases priced in dollars); easy: an
                            ordered pair read back as a length and a width under a perimeter limit (shape,
                            rectangle cases).

Wave-2 families of this topic left without a sibling, and why:
  ineq.which_interval       the situation is a scientist's naming threshold for a species ("long-lived", "heavy");
                            no structure carries a category word with a threshold, and the data_set cases
                            describe one measured group, not four kinds compared against a cut-off.
  ineq.allowable_dimension  the situation is the shipping rule itself (perimeter of the base plus the height,
                            with the length a multiple of the width); shape cases give an object's sizes, not a
                            restriction that combines them, so a case would add only a noun.
  ineq.range_solve          a symbolic base pay x plus a percent of a second amount, held between multiples of x;
                            percent cases change one amount by a percent and initial_rate cases have a numeric
                            fixed amount and a unit rate, so neither carries the shape.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis
from ....scenarios import draw, fill, pick, units
from .kit import FLIP, LONG, Q, dec, num, rel, sent, text_choices, value_choices
from .traps import _pair_pool, spread_pick

__all__ = ["model_system_scn", "pair_max_scn", "interpret_scn"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped

LOADS = ("cost", "weight", "mass")      # two_item measures whose items are bought or loaded, not sold
KWORD = {2: "twice", 3: "three times", 4: "four times"}
# how often each letter is the key follows from how many named mistakes sit below it (options ascend);
# these cases leave fewer mistakes below the key than the corrected sibling's, so D needs more weight
PAIR_SPREAD = (1, 1, 1.5, 6)
PREFIX = "the number of "


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _only(case_id):
    return lambda c: case_id is None or c.id == case_id


def _step(v: Q) -> int:
    return 50 if v >= 1000 else 10 if v >= 100 else 5 if v >= 20 else 1


def _up(v: Q) -> Q:
    """A round limit at or just above the combination drawn."""
    s = _step(v)
    return Q(math.ceil(v / s) * s)


def _named(case) -> bool:
    return (case.text["a_def"].startswith(PREFIX) and case.text["b_def"].startswith(PREFIX))


def _plural(case, which: str) -> str:
    """'the number of floor tiles bought' -> 'floor tiles bought'."""
    return case.text[f"{which}_def"][len(PREFIX):]


def _coef(unit: str, A: Q, B: Q):
    cents = unit == "dollar" and (A.denominator != 1 or B.denominator != 1)

    def c(x) -> str:
        # a dollar amount with cents prints to the cent (2.50x), a whole one bare (20y)
        return f"{float(x):.2f}" if cents and Q(x).denominator != 1 else dec(x)
    return c, cents


def _two(rng, case, a, b, na, nb):
    A = Q(a) if a is not None else draw(rng, case, "price_a")
    B = Q(b) if b is not None else draw(rng, case, "price_b")
    if not A < B:
        raise ItemError("the a item is the cheaper or lighter one")
    NA = int(na) if na is not None else int(draw(rng, case, "n_a"))
    NB = int(nb) if nb is not None else int(draw(rng, case, "n_b"))
    u = case.roles["n_a"].letter or "x"
    v = case.roles["n_b"].letter or "y"
    if u == v:
        raise ItemError("the two counts need two letters")
    return A, B, NA, NB, u, v


def _in_total(case, total: Q) -> None:
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= total <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")


def _amounts(case, A: Q, B: Q) -> str:
    m, unit = case.text["measure"], case.roles["price_a"].unit
    return (f"The {m} of each {case.text['a_one']} is {units.qty(A, unit)}, and the {m} of each "
            f"{case.text['b_one']} is {units.qty(B, unit)}.")


# ------------------------------------------------- ineq.model_system_alt1

def _join(rows: list[str]) -> str:
    return ", ".join(rows)


def model_system_scn(rng: random.Random, seed: int, *, case_id=None, a=None, b=None, na=None, nb=None,
                     frame=None, k=None) -> Item:
    """Two constraints at once on two kinds of item, printed as a system (parent: model_system)."""
    case = pick(rng, "two_item", upto=WAVE,
                where=lambda c: c.text["measure"] in LOADS and _named(c) and _only(case_id)(c))
    A, B, NA, NB, u, v = _two(rng, case, a, b, na, nb)
    if 1 in (A, B):
        raise ItemError("an amount of 1 would print as 1x in the inequalities")         # (review)
    frame = frame or rng.choice(["count_cost", "ratio", "ratio"])
    unit, m = case.roles["price_a"].unit, case.text["measure"]
    c, cents = _coef(unit, A, B)
    cost = f"{c(A)}{u} + {c(B)}{v}"
    cap = _up(A * NA + B * NB)
    _in_total(case, cap)
    lim = f"{m} limit"
    let = f"Let {u} represent {case.text['a_def']}, and let {v} represent {case.text['b_def']}."
    if frame == "count_cost":
        least = Q(max(2, (NA + NB) // 5 * 5 if NA + NB >= 10 else NA + NB))
        if cap == least:
            raise ItemError("a count equal to the limit makes the swapped rows the key again")
        if cap <= least * A * Q(11, 10):
            raise ItemError("the limit has to leave some loads and refuse others")
        count = rel(f"{u} + {v}", ">=", num(least))
        within = rel(cost, "<=", num(cap))
        key = _join([count, within])
        wrong = [
            Mis(f"read the {lim} as an amount that has to be reached rather than a cap",
                _join([count, rel(cost, ">=", num(cap))])),
            Mis(f"attached the count to the {m}s and the {lim} to the plain total",
                _join([rel(cost, "<=", num(least)), rel(f"{u} + {v}", ">=", num(cap))])),
            Mis(f"read the minimum number of items as a cap and the {lim} as a total to be reached",
                _join([rel(f"{u} + {v}", "<=", num(least)), rel(cost, ">=", num(cap))])),
            Mis("read the minimum number of items as a cap",
                _join([rel(f"{u} + {v}", "<=", num(least)), within]))]
        stem = (f"{fill(case, 'setup')} {_amounts(case, A, B)} There must be at least {num(least)} of these "
                f"items in all, and their total {m} can be no more than {units.qty(cap, unit)}. {let} Which "
                f"of the following systems of inequalities represents this situation?")
        rationale = (f"At least {num(least)} items in all is {count}, and a total {m} that cannot go over "
                     f"{units.qty(cap, unit)} is {within}.")
        P = {"frame": "count_cost", "least": _r(least)}
        tier = "easy"
    else:
        k = int(k) if k is not None else rng.choice([2, 3, 4])
        row1 = rel(cost, "<=", num(cap))
        row2 = rel(u, ">=", f"{k}{v}")
        other = rel(f"{k}{u}", ">=", v)
        scaled = f"{c(k * A)}{u} + {c(B)}{v}"
        key = _join([row1, row2])
        wrong = [
            Mis(f"applied the condition of at least {KWORD[k]} as many to the wrong kind of item",
                _join([row1, other])),
            Mis(f"multiplied the {m} of one {case.text['a_one']} by {k} instead of its count",
                _join([rel(scaled, "<=", num(cap)), row2])),
            Mis(f"multiplied the {m} by {k} and applied the condition to the wrong kind of item",
                _join([rel(scaled, "<=", num(cap)), other])),
            Mis(f"read the {lim} as an amount that has to be reached",
                _join([rel(cost, FLIP["<="], num(cap)), row2]))]
        stem = (f"{fill(case, 'setup')} {_amounts(case, A, B)} The total {m} can be no more than "
                f"{units.qty(cap, unit)}, and {case.text['a_def']} must be at least {KWORD[k]} "
                f"{case.text['b_def']}. {let} Which of the following systems of inequalities best represents "
                f"this situation?")
        rationale = (f"A total {m} of at most {units.qty(cap, unit)} is {row1}, and at least {KWORD[k]} as many "
                     f"of the first kind as of the second is {row2}.")
        P = {"frame": "ratio", "k": k}
        tier = "medium"
    P.update({"kind": "ineq_model_system_alt1", "a": _r(A), "b": _r(B), "cap": _r(cap), "u": u, "v": v,
              "cents": cents, "case": case.id})
    ch, why, letter = text_choices(key, wrong, rng)
    return Item("ineq.model_system_alt1", "modelling a system of constraints", tier, seed, sent(stem), "mcq",
                E(0), letter, rationale, ch, why, list(ch), params=P)


# ------------------------------------------------------ ineq.pair_max_alt4

def pair_max_scn(rng: random.Random, seed: int, *, case_id=None, a=None, b=None, na=None, nb=None) -> Item:
    """The most of the larger kind under a floor on the count and a cap on the total (parent: pair_max,
    served as pair_max_alt2, whose named pool this uses)."""
    case = pick(rng, "two_item", upto=WAVE,
                where=lambda c: c.text["measure"] in LOADS and _named(c) and _only(case_id)(c))
    A, B, NA, NB, u, v = _two(rng, case, a, b, na, nb)
    least = NA + NB
    cap = _up(A * NA + B * NB)
    _in_total(case, cap)
    if cap <= A * least:
        raise ItemError("the lightest possible load already breaks the cap")
    edge = (cap - A * least) / (B - A)
    key = min(math.floor(edge), least)
    if key < 2 or key >= least:
        raise ItemError("the cap has to bite before the count does")
    unit, m = case.roles["price_a"].unit, case.text["measure"]
    bigs, smalls = _plural(case, "b"), _plural(case, "a")
    words = dict(bigs=bigs, smalls=smalls, lim=f"{m} limit", bigamt=f"{m} of one {case.text['b_one']}",
                 amts=f"{m}es" if m.endswith("s") else f"{m}s", things="items")
    # a count a hundred times the key (the other kind, in a case with hundreds of small items) reads as a
    # misprint rather than a mistake, so it is left out
    cands = [(val, why) for val, why in _pair_pool(A, B, least, cap, key, words) if val < 100 * key]
    picked = spread_pick(key, cands, rng, PAIR_SPREAD)
    stem = sent(f"{fill(case, 'setup')} {_amounts(case, A, B)} There must be at least {num(least)} of these "
                f"items in all, and their total {m} can be at most {units.qty(cap, unit)}. What is the greatest "
                f"possible number of {bigs}?")
    rationale = (f"With all {num(least)} items of the first kind, the total {m} is {units.qty(A * least, unit)}, "
                 f"and each swap to the second kind adds {units.qty(B - A, unit)}. The limit leaves "
                 f"{units.qty(cap - A * least, unit)} for swaps, so at most {num(key)} of the items can be of the "
                 f"second kind.")
    P = {"kind": "ineq_pair_max_alt4", "w1": _r(A), "w2": _r(B), "least": least, "cap": _r(cap),
         "case": case.id}
    ex = E(key)
    ch, tex, wh, letter = value_choices(ex, picked, rng)
    return Item("ineq.pair_max_alt4", "the most of one kind under two constraints", "medium", seed, stem,
                "mcq", ex, letter, rationale, ch, wh, tex, params=P)


# ------------------------------------------------------ ineq.interpret_alt1

def _term(rng, case_id, kw) -> tuple:
    case = pick(rng, "two_item", upto=WAVE,
                where=lambda c: c.roles["price_a"].unit == "dollar" and _named(c) and _only(case_id)(c))
    A, B, NA, NB, u, v = _two(rng, case, kw.get("a"), kw.get("b"), kw.get("na"), kw.get("nb"))
    if 1 in (A, B):
        raise ItemError("an amount of 1 would print as 1x in the inequality")           # (review)
    total = _up(A * NA + B * NB)
    _in_total(case, total)
    piece = kw.get("piece") or rng.choice(["first", "second"])
    m = case.text["measure"]
    c, cents = _coef("dollar", A, B)
    # (review) a buyer's spending has a cap, as in the parent ("will spend at most"); money a seller takes in
    # has a goal rather than a cap, so those cases read "at least"
    buyer = m == "cost" or case.text["a_def"].endswith(" bought")
    op, word = ("<=", "at most") if buyer else (">=", "at least")
    displayed = rel(f"{c(A)}{u} + {c(B)}{v}", op, num(total))
    pa, pb = _plural(case, "a"), _plural(case, "b")
    one_a, one_b = case.text["a_one"], case.text["b_one"]
    coef, var, item, alt, one, one_alt = ((B, v, pb, pa, one_b, one_a) if piece == "second"
                                         else (A, u, pa, pb, one_a, one_b))
    shown = f"{c(coef)}{var}"
    key = f"The total {m}, in dollars, of the {item}"
    wrong = [
        Mis(f"read {shown} as the {m} of one {one} rather than as that {m} times the number of them",
            f"The {m}, in dollars, of each {one}"),
        Mis(f"read {shown} as the {m} of one item and attached it to the other kind of item",
            f"The {m}, in dollars, of each {one_alt}"),
        Mis("attached the term to the other kind of item", f"The total {m}, in dollars, of the {alt}"),
        Mis("read the whole left side rather than the one term asked about",
            f"The total {m}, in dollars, of the {pa} and the {pb} together"),
        Mis(f"read {shown} as a number of items rather than an amount of money", f"The number of {item}")]
    stem = (f"{displayed}\n{fill(case, 'setup')} The given inequality represents the situation in which the "
            f"total {m} is {word} {units.qty(total, 'dollar')}, where {u} is "
            f"{case.text['a_def']} and {v} is {case.text['b_def']}. Which of the following is the best "
            f"interpretation of {shown} in this context?")
    rationale = (f"Each {one} has a {m} of {units.qty(coef, 'dollar')}, and {var} is how many there are, so "
                 f"{shown} is the {m} of all of them together, not the {m} of one.")
    P = {"shape": "term", "a": _r(A), "b": _r(B), "total": _r(total), "op": op, "piece": piece, "u": u, "v": v,
         "measure": m, "item": item, "cents": cents, "case": case.id}
    return key, wrong, stem, P, rationale, "hard"


def _pair(rng, case_id, kw) -> tuple:
    case = pick(rng, "shape", upto=WAVE,
                where=lambda c: c.extra.get("shape") == "rectangle" and _only(case_id)(c))
    first = Q(kw["first"]) if kw.get("first") is not None else draw(rng, case, "length")
    second = Q(kw["second"]) if kw.get("second") is not None else draw(rng, case, "width")
    if first <= second:
        raise ItemError("a rectangle is named length first, so it is the longer")
    unit = case.roles["length"].unit
    perim = 2 * (first + second)
    cap = Q(kw["cap"]) if kw.get("cap") is not None else _up(perim + _step(perim) * rng.randint(1, 3))
    op = "<="
    if not perim < cap:
        raise ItemError("the pair given has to satisfy the inequality, off the boundary")
    what = case.text["what"]
    u, v = "ℓ", "w"
    displayed = rel(f"2{u} + 2{v}", op, num(cap))
    many = units.unit(unit).many

    def say(a, b, relation) -> str:
        return (f"If {what} has a length of {units.qty(a, unit)} and a width of {units.qty(b, unit)}, its "
                f"perimeter is {LONG[relation]} {units.qty(cap, unit)}.")

    key = say(first, second, op)
    wrong = [
        Mis(f"read the pair in the other order, although the stem names {u} first", say(second, first, op)),
        Mis("read the pair in the other order and turned the relation round", say(second, first, FLIP[op])),
        Mis("turned the relation round, so the cap became a floor", say(first, second, FLIP[op])),
        Mis(f"read the perimeter as exactly {units.qty(cap, unit)} rather than as a limit it may not pass",
            f"If {what} has a length of {units.qty(first, unit)} and a width of {units.qty(second, unit)}, its "
            f"perimeter is {units.qty(cap, unit)}.")]
    stem = (f"{displayed}\nThe length of {what} is {u} {many}, and its width is {v} {many}. The inequality "
            f"gives the possible values of {u} and {v} for which the perimeter of {what} is {LONG[op]} "
            f"{units.qty(cap, unit)}. Which statement is the best interpretation of ({u}, {v}) = "
            f"({dec(first)}, {dec(second)}) in this context?")
    rationale = (f"The stem names {u} first, so {dec(first)} is the length and {dec(second)} is the width; the "
                 f"perimeter is then {dec(perim)} {many}, which is {LONG[op]} {num(cap)}.")
    P = {"shape": "pair", "first": _r(first), "second": _r(second), "cap": _r(cap), "op": op, "what": what,
         "one": units.unit(unit).one, "many": many, "case": case.id}
    return key, wrong, stem, P, rationale, "easy"


def interpret_scn(rng: random.Random, seed: int, *, case_id=None, shape=None, **kw) -> Item:
    """What one piece of a modelled inequality means, in words (parent: interpret)."""
    if shape is None and case_id is not None:
        shape = "pair" if case_id.startswith("sh.") else "term"
    shape = shape or rng.choice(["term", "pair"])
    key, wrong, stem, P, rationale, tier = {"term": _term, "pair": _pair}[shape](rng, case_id, kw)
    P["kind"] = "ineq_interpret_alt1"
    ch, why, letter = text_choices(key, wrong, rng)
    return Item("ineq.interpret_alt1", "reading a modelled inequality back into words", tier, seed, sent(stem),
                "mcq", E(0), letter, rationale, ch, why, list(ch), params=P)
