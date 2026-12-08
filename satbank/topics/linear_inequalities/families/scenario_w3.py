"""Scenario-driven siblings, wave 3 (task 3 of spec/meeting-2026-12-07/TASKS.md, scenarios/WAVE3.md, row W3e):
a parent's mathematics and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Same pattern as families/scenario.py and scenario2.py; the few helpers
they share are copied here, not imported, so the files can be reviewed apart.

  ineq.band_from_extremes_alt2  the least and greatest recorded values bound every recorded value (data_set),
                                easy MCQ. Parent ineq.band_from_extremes (official 1.11, 1.15); the wrong answers
                                are the named pool of the parent and of its sibling ineq.band_from_extremes_alt1.
  ineq.band_formula_alt2        a fixed amount plus a rate times a count, with one of the two factors running over
                                a range: the range of the total (initial_rate, growing cases), medium MCQ. Parent
                                ineq.band_formula (official 2.6: the rate runs over a range for a fixed count;
                                2.7: the count runs over a range at one rate); the parent's named pool.
  ineq.value_in_range_alt2      which printed value a range allows (data_set), easy MCQ: one member's value inside
                                an inclusive range (official 1.5's shape), or the total of the whole group when
                                each member lies in a range (1.3's shape, measures that add up). Parent
                                ineq.value_in_range, which serves as its corrected sibling
                                ineq.value_in_range_alt1; the wrong answers are that sibling's names, picked with
                                traps.spread_pick.

As in the pattern: the case comes from `pick(rng, structure, upto=WAVE)` with any narrowing read off case fields
only; every number is drawn from the case's own ranges with the same rng and the parent's rejections apply; the
stem is the case's text plus this module's own question sentence; params carry `case` and every number the
audit needs, and the audit never reads the case.
"""

from __future__ import annotations

import random
import re

from ....exact import E
from ....item import Item, ItemError, Mis
from ....scenarios import draw, fill, pick, units
from .kit import Q, band, dec, rel, sent, text_choices, value_choices
from .traps import gives_away, spread_pick

__all__ = ["band_extremes_w3", "band_formula_w3", "value_in_range_w3"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _only(case_id):
    return lambda c: case_id is None or c.id == case_id


# ------------------------------------------------------------------ data_set helpers

_PREP = r"(?:of|for|in|on|at|from)"


def _head(case) -> str | None:
    """The measure without its 'each <member>' tail, ready for 'the minimum ...' and 'the total ...':
    'the weight, in pounds, of each pumpkin' -> 'weight, in pounds,'; 'the number of calls answered in each
    shift' -> 'number of calls answered'; 'the time, in seconds, each swimmer took' -> 'time, in seconds,'.
    None when the tail is not cut off by a comma or a preposition ('the number of people who attended each
    class' would leave 'who attended' hanging)."""
    m, one = case.text["measure"], case.text["member_one"]
    if not m.startswith("the ") or m.count(f"each {one}") != 1:
        return None
    body = m[4:]
    cut = re.search(rf"(,?)\s+(?:({_PREP})\s+)?each {re.escape(one)}\b", body)
    if cut is None or not (cut.group(1) or cut.group(2)):
        return None
    head = body[:cut.start()]
    if "," in head and not cut.group(1):
        return None                 # 'price, in dollars, of one gallon ...' keeps its own commas
    return head + ("," if cut.group(1) else "")


def _wide(case, lo: Q, hi: Q) -> bool:
    """A group's least and greatest values span at least a quarter of the case's own range (reviewer: 42 and 46
    pounds as the lightest and heaviest of a shelter's dogs, or 207 and 211 yards as the shortest and longest of
    a range's drives, is no group a reader believes)."""
    v = case.roles["value"]
    if v.lo is None or v.hi is None:
        return True
    return hi - lo >= (Q(str(v.hi)) - Q(str(v.lo))) / 4


_PRESENT = re.compile(r"\b(has|have|gives|give|shows|show|lists|sells|is|are|keeps|records|counts|weighs|measures|"
                      r"offers)\b")
_PAST = re.compile(r"\b(\w+ed|kept|took|gave|had|was|were|sold|ran|made|found|caught|grew|laid|got|held|hit|swam|did|"
                   r"drove|brought|bought|paid|spent|wrote|read|sent|told)\b")


def _was(case) -> str:
    """'is' after a setup told in the present ('A furniture store has 22 sofas on display'), else 'was'
    (reviewer: the tense agrees)."""
    s = case.text["setup"]
    a, b = _PRESENT.search(s), _PAST.search(s)
    return "is" if a is not None and (b is None or a.start() < b.start()) else "was"


def _ds_ok(case) -> bool:
    return _head(case) is not None and case.roles["value"].lo is not None


def _any(case, words: str) -> str:
    """The measure with 'each <member>' replaced: 'the weight, in pounds, of any one of these pumpkins'."""
    return case.text["measure"].replace(f"each {case.text['member_one']}", words, 1)


# a letter for the measured value, from its label's first word; never a pronoun, a vowel that reads as a word,
# or a letter that looks like a digit
_NO_LETTER = set("aeilo")


def _letter(case) -> str:
    c = case.roles["value"].label.strip()[:1].lower()
    return c if c.isalpha() and c not in _NO_LETTER else "x"


def _places(case, *vals) -> int:
    """Decimal places the values print with: dollars with cents at two, anything else at the most any value
    needs, so the two ends of a range print alike (12.5 and 14.0, not 14)."""
    def need(v):
        v, k = Q(v), 0
        while (v * 10 ** k).denominator != 1:
            k += 1
        return k
    k = max(need(v) for v in vals)
    if case.roles["value"].unit == "dollar" and k:
        return 2
    return k


def _show(v, places: int) -> str:
    """A value as the page prints it; zero is bare (0 ≤ x, not 0.0 ≤ x)."""
    return units.number(Q(v), places) if places and Q(v) != 0 else units.number(Q(v))


# ---------------------------------------------- ineq.band_from_extremes_alt2

# the wrong answers that carry both recorded values, by set (each has two or three; see band_extremes_w3)
BOTH_SETS = (("lo_only", "hi_only", "strict"), ("lo_only", "hi_only"), ("strict", "reversed"),
             ("lo_only", "reversed"), ("hi_only", "reversed"))


def band_extremes_w3(rng: random.Random, seed: int, *, case_id=None, lo=None, hi=None, ask=None,
                     wrongs=None) -> Item:
    """The least and greatest of a group's recorded values bound every value (parent: band_from_extremes)."""
    case = pick(rng, "data_set", upto=WAVE, where=lambda c: _ds_ok(c) and _only(case_id)(c))
    lo = Q(lo) if lo is not None else draw(rng, case, "value")
    hi = Q(hi) if hi is not None else draw(rng, case, "value")
    lo, hi = min(lo, hi), max(lo, hi)
    step = Q(str(case.roles["value"].step))
    if hi - lo < 3 * step or lo <= 0 or not _wide(case, lo, hi):
        raise ItemError("the largest recorded value has to beat the smallest by a few steps")
    var = _letter(case)
    k = _places(case, lo, hi, lo + hi, hi - lo)
    s = lambda v: _show(v, k)                                                   # noqa: E731

    def span(a, b, op="<="):
        return band(s(a), op, var, op, s(b))

    key = span(lo, hi)
    singles = {
        "hi_floor": Mis("kept only the largest recorded value and read it as a floor rather than as the top of "
                        "the range", rel(var, ">=", s(hi))),
        "lo_cap": Mis("kept only the smallest recorded value and read it as a cap rather than as the bottom of "
                      "the range", rel(var, "<=", s(lo))),
        "sum_floor": Mis("added the two recorded values instead of using them as the two ends of the range",
                         rel(var, ">=", s(lo + hi))),
        "diff_cap": Mis("subtracted the smallest recorded value from the largest and used the difference as a "
                        "cap", rel(var, "<=", s(hi - lo))),
    }
    # wrong answers that print both recorded values, with the mistake in the signs or the order (blind solve:
    # when the key was the one option carrying both numbers, it could be picked by matching numbers)
    both = {
        "strict": Mis("left both recorded values out of the range, although each of them was recorded and so is "
                      "possible", span(lo, hi, "<")),
        "lo_only": Mis("left the largest recorded value out of the range, although it was recorded and so is "
                       "possible", band(s(lo), "<=", var, "<", s(hi))),
        "hi_only": Mis("left the smallest recorded value out of the range, although it was recorded and so is "
                       "possible", band(s(lo), "<", var, "<=", s(hi))),
        "reversed": Mis("put the largest recorded value at the bottom of the range and the smallest at the top",
                        span(hi, lo)),
    }
    others = {
        **singles,
        "zero_lo": Mis("used zero as the bottom of the range and the smallest recorded value as the top",
                       span(Q(0), lo)),
        "sum_band": Mis("used the largest recorded value as the bottom of the range and the sum of the two as the "
                        "top", span(hi, lo + hi)),
    }
    pool = {**both, **others}
    if wrongs:
        wrong = [pool[w] for w in wrongs]
    else:
        # at least two wrong answers print both recorded values; the sets are chosen so that no sign or order
        # is the key's alone (the two half-open ranges, or one of them or the strict range beside the reversed one)
        combo = list(rng.choice(BOTH_SETS))
        if len(combo) < 3:
            combo.append(rng.choice(sorted(others)))
        wrong = [pool[w] for w in combo]
    head, many = _head(case), case.text["member_many"]
    n = draw(rng, case, "n")
    ask = ask or rng.choice(["represents", "must"])
    was = _was(case)
    said = f"Of these {many}, the minimum {head} {was} {s(lo)}, and the maximum {was} {s(hi)}."
    if ask == "represents":
        q = f"Which inequality represents this situation, where {var} is {_any(case, f'any one of these {many}')}?"
    else:
        q = f"If {var} is {_any(case, f'any one of these {many}')}, which inequality must be true?"
    stem = sent(f"{fill(case, 'setup', {'n': n})} {said} {q}")
    P = {"kind": "ineq_band_extremes_alt2", "lo": _r(lo), "hi": _r(hi), "var": var, "places": k, "ask": ask,
         "n": int(n), "case": case.id}
    rationale = (f"Every recorded value is at least the smallest, {s(lo)}, and at most the largest, {s(hi)}; both "
                 f"were recorded, so both ends belong to the range and {key}.")
    ch, why, letter = text_choices(key, wrong, rng)
    return Item("ineq.band_from_extremes_alt2", "a range read off two records", "easy", seed, stem, "mcq", E(0),
                letter, rationale, ch, why, list(ch), params=P)


# ---------------------------------------------- ineq.band_formula_alt2

# a setup that calls its rate steady or constant cannot carry a range of rates
FIXED_RATE = ("steady", "constant")


def _ir_ok(case) -> bool:
    """A starting amount plus a rate that grows the total (the parent adds), the two in one unit, definitions
    with no placeholders of their own."""
    r = case.roles
    defs = case.text["x_def"] + " " + case.text["y_def"]
    return (case.sign == 1 and r["fixed"].unit == r["rate"].unit and r["x"].lo is not None
            and "{" not in defs and not _DANGLING.search(defs))


# definitions that point back at something only the setup says ("since then", "since the break"): this stem
# prints them after the setup, but a reader of the question sentence alone must still know what they count from
_DANGLING = re.compile(r"\b(since then|from now|since the break|first night|second day)\b")


def _y_letter(case) -> str:
    Y = case.roles["y"].letter
    if len(Y) != 1 or not Y.isalpha() or Y in ("a", "i", "I", "l", "o", "O"):
        return "y"
    return Y


def _rate_span(case, lo: Q, hi: Q) -> str:
    """'$40 to $60', '3 to 5 gallons': a range of the case's rate as the setup prints one rate."""
    unit = case.roles["rate"].unit
    if unit == "dollar":
        return f"{units.qty(lo, unit)} to {units.qty(hi, unit)}"
    return f"{units.number(lo)} to {units.qty(hi, unit)}"


# the two forms of the parent. "count" is official 2.7's (the heart-rate frame): the count runs over a range at
# one rate. "rate" is official 2.6's (the elephant frame): the rate runs over a range for one count.
FORMULA_OPS = {"count": ("<", "<="), "rate": ("<=",)}


def band_formula_w3(rng: random.Random, seed: int, *, case_id=None, form=None, op=None, lo=None, hi=None,
                    mult=None, off=None, picks=None) -> Item:
    """value = off + mult x t, with t between two numbers: the band on value (parent: band_formula)."""
    case = pick(rng, "initial_rate", upto=WAVE, where=lambda c: _ir_ok(c) and _only(case_id)(c))
    steady = any(w in case.text["setup"] for w in FIXED_RATE)
    form = form or ("count" if steady else rng.choice(["count", "rate"]))
    if form == "rate" and steady:
        raise ItemError("this situation's rate is steady, so it cannot run over a range")
    # "more than 3 but less than 5 rooms" is 4 rooms: a whole count takes the inclusive wording only (reviewer)
    ops = ("<=",) if form == "count" and case.roles["x"].whole else FORMULA_OPS[form]
    op = op or rng.choice(ops)
    off = Q(off) if off is not None else draw(rng, case, "fixed")
    ranged, single = ("x", "rate") if form == "count" else ("rate", "x")
    e1 = Q(lo) if lo is not None else draw(rng, case, ranged)
    e2 = Q(hi) if hi is not None else draw(rng, case, ranged)
    lo, hi = min(e1, e2), max(e1, e2)
    mult = Q(mult) if mult is not None else draw(rng, case, single)
    if hi <= lo or mult <= 0 or off <= 0 or mult == 1:
        raise ItemError("the band has to have a positive width")
    if form == "count" and hi - lo < (3 if op == "<" else 2) * Q(str(case.roles["x"].step)):
        raise ItemError("a range of counts needs room between its ends")
    if form == "rate" and hi > lo * Q(3, 2):
        raise ItemError("one situation's rate does not range that widely")
    ends = [off + mult * lo, off + mult * hi]
    if any(v.denominator != 1 for v in ends):
        raise ItemError("both ends of the band have to come out whole")
    ylo, yhi = case.limits.get("y", (None, None))
    if ylo is not None and not Q(str(ylo)) <= ends[0] < ends[1] <= Q(str(yhi)):
        raise ItemError("the total is outside what this situation allows")
    var = _y_letter(case)

    def span(a, b):
        a, b = (a, b) if a <= b else (b, a)
        return band(dec(a), op, var, op, dec(b))

    key = span(*ends)
    word = f"the {case.roles['fixed'].label}"
    pool = {
        "no_offset": (mult * lo, mult * hi, f"left {word} out of both ends of the range"),
        "offset_lower": (off + mult * lo, mult * hi,
                         f"added {word} at the bottom of the range but not at the top"),
        "offset_upper": (mult * lo, off + mult * hi,
                         f"added {word} at the top of the range but not at the bottom"),
        # a fixed amount times the ends lands far from any total once the fixed amount is large; past five times
        # the key's top it is no answer a student would weigh, so it is not offered
        "offset_times": (None if off * hi > 5 * ends[1] else off * lo, off * hi,
                         f"multiplied {word} by each end of the range instead of adding the amount the rate "
                         f"builds up"),
        "shifted": ((off + mult * (lo - 1), off + mult * (hi - 1), "used one unit less at each end of the range")
                    if lo > 1 else None),
    }
    if picks is None:
        # one one-sided slip, never both: with both on the page each end of the key would print twice and the
        # key would be the option the others are built from
        side = rng.choice(["offset_lower", "offset_upper"])
        if side == "offset_lower" and off + mult * lo > mult * hi:
            # the fixed amount at the bottom only would print above the top (195 and 655 sorted to
            # "195 ≤ C ≤ 655", whose name then says the opposite of what the page shows); the top-only slip keeps
            # its order (reviewer)
            side = "offset_upper"
        picks = ["no_offset", side] + rng.sample(["offset_times", "shifted"], 2)
        rng.shuffle(picks)
    wrong = []
    for name in picks:
        got = pool.get(name)
        if got is None or got[0] is None or any(Q(v).denominator != 1 for v in got[:2]) or got[0] == got[1]:
            continue
        wrong.append(Mis(got[2], span(got[0], got[1])))
    if len(wrong) < 3:
        raise ItemError("this band does not admit three distinct distractors")
    x_def, y_def = case.text["x_def"], case.text["y_def"]
    money = case.roles["rate"].unit == "dollar"

    def amt(v) -> str:
        """An amount in the explanation: dollars with cents print both places (7.50, not 7.5)."""
        return units.number(Q(v), 2) if money and Q(v).denominator != 1 else dec(v)
    ask = f"Which inequality represents all possible values of {var}, where {var} is {y_def}?"
    if form == "count":
        words = {"<": f"more than {dec(lo)} but less than {dec(hi)}",
                 "<=": f"at least {dec(lo)} and at most {dec(hi)}"}[op]
        stem = sent(f"{fill(case, 'setup', {'fixed': off, 'rate': mult})} Suppose {x_def} is {words}. {ask}")
        rationale = (f"{var} is {amt(off)} plus {amt(mult)} times {x_def}, so the smallest it can be is {amt(off)} + "
                     f"{amt(mult)}({dec(lo)}) = {dec(ends[0])} and the largest is {amt(off)} + {amt(mult)}({dec(hi)}) "
                     f"= {dec(ends[1])}; the multiplier is positive, so the ends keep their order and {key}.")
    else:
        stem = sent(f"{fill(case, 'setup', {'fixed': off}, rate=_rate_span(case, lo, hi))} Suppose {x_def} is "
                    f"{dec(mult)}. {ask}")
        rationale = (f"{var} is {amt(off)} plus {dec(mult)} times the {case.roles['rate'].label}, which is from "
                     f"{amt(lo)} to {amt(hi)}, so the smallest it can be is {amt(off)} + {dec(mult)}({amt(lo)}) = "
                     f"{dec(ends[0])} and the largest is {amt(off)} + {dec(mult)}({amt(hi)}) = {dec(ends[1])}; the "
                     f"multiplier is positive, so the ends keep their order and {key}.")
    P = {"kind": "ineq_band_formula_alt2", "op": op, "var": var, "form": form, "lo": _r(lo), "hi": _r(hi),
         "mult": _r(mult), "off": _r(off), "case": case.id}
    ch, why, letter = text_choices(key, wrong, rng)
    return Item("ineq.band_formula_alt2", "a range carried through a formula", "medium", seed, stem, "mcq", E(0),
                letter, rationale, ch, why, list(ch), params=P)


# ---------------------------------------------- ineq.value_in_range_alt2

# values that add up to a meaningful total: a mass, a volume, a count, money, an area, energy (not a time, a
# temperature, a speed, a score or an average)
_ADDS = ("mass", "volume", "count", "money", "area", "energy_kwh")
_NOT_ADDED = ("average", "per ", "speed", "score", " of one ")


def _adds_up(case) -> bool:
    v = case.roles["value"]
    m = case.text["measure"]
    return (units.unit(v.unit).dim in _ADDS and not any(w in m for w in _NOT_ADDED)
            and Q(str(v.step)).denominator == 1)


def _one_end(v: Q, lo: Q, hi: Q, show, low: str, high: str) -> str:
    """A value outside the range passes one of its two ends: the slip is checking only that end (the corrected
    sibling's names)."""
    if v < lo:
        return (f"checked only that {show(v)} is at most {high}, {show(hi)}, and not that it reaches {low}, "
                f"{show(lo)}")
    return (f"checked only that {show(v)} is at least {low}, {show(lo)}, and not that it stays within {high}, "
            f"{show(hi)}")


# how often each letter is the key follows from how many of the three wrong values sit below it (options print
# in ascending order); one weight per count 0 to 3
SINGLE_WEIGHTS = (1, 1, 1, 2.2)
TOTAL_WEIGHTS = (2.2, 1, 1, 2)


def value_in_range_w3(rng: random.Random, seed: int, *, case_id=None, frame=None, lo=None, hi=None,
                      inside=None) -> Item:
    """A quantity lies in a range; which of four printed values could it be (parent: value_in_range, served as
    value_in_range_alt1)?"""
    case = pick(rng, "data_set", upto=WAVE, where=lambda c: _ds_ok(c) and _only(case_id)(c))
    frame = frame or (rng.choice(["single", "total"]) if _adds_up(case) else "single")
    if frame == "total" and not _adds_up(case):
        raise ItemError("these values do not add up to a total")
    step = Q(str(case.roles["value"].step))
    lo = Q(lo) if lo is not None else draw(rng, case, "value")
    hi = Q(hi) if hi is not None else draw(rng, case, "value")
    lo, hi = min(lo, hi), max(lo, hi)
    if hi - lo < 3 * step or lo <= 0 or not _wide(case, lo, hi):
        raise ItemError("the range has to leave room for a value strictly inside it")
    head, one, many = _head(case), case.text["member_one"], case.text["member_many"]
    n = int(draw(rng, case, "n"))
    setup = fill(case, "setup", {"n": n})
    if frame == "single":
        width = int((hi - lo) / step)
        key = Q(inside) if inside is not None else lo + step * rng.randint(1, width - 1)
        b_lo, b_hi, count = lo, hi, 1
        k = _places(case, lo, hi, key, step)
        show = lambda v: _show(v, k)                                            # noqa: E731
        offs = rng.sample(range(1, 16), 6)
        cands = [(lo - o * step, None) for o in offs[:3]] + [(hi + o * step, None) for o in offs[3:]]
        cands = [(v, _one_end(v, lo, hi, show, "the lower end", "the upper end")) for v, _ in cands]
        stem = sent(f"{setup} For each of these {many}, the {head} {_was(case)} between {show(lo)} and {show(hi)}, "
                    f"inclusive. Which of the following could be {_any(case, f'one of these {many}')}?")
        lead = f"Every value from {show(lo)} to {show(hi)} is possible"
        weights = SINGLE_WEIGHTS
    else:
        b_lo, b_hi, count = n * lo, n * hi, n
        width = int(b_hi - b_lo)
        key = Q(inside) if inside is not None else b_lo + rng.randint(1, width - 1)
        k = 0
        show = lambda v: _show(v, 0)                                            # noqa: E731
        ends_ = ("the least possible total", "the greatest possible total")
        d1, d2 = rng.randint(1, max(1, width // 3)), rng.randint(1, max(1, width // 3))
        cands = [
            (hi, f"gave the greatest value for one {one}, {show(hi)}, instead of a total for {n} {many}"),
            (lo, f"gave the least value for one {one}, {show(lo)}, instead of a total for {n} {many}"),
            (n + hi, f"added the number of {many} to the greatest value for one {one}, {n} + {show(hi)}, "
                     f"instead of multiplying"),
            (n + lo, f"added the number of {many} to the least value for one {one}, {n} + {show(lo)}, instead "
                     f"of multiplying"),
            (lo * hi, f"multiplied the least and the greatest values for one {one}, {show(lo)} × {show(hi)}"),
            (n * (hi - lo), f"multiplied the number of {many} by the difference between the greatest and the "
                            f"least values for one {one}, {n} × {show(hi - lo)}"),
            (n * (lo + hi), f"multiplied the number of {many} by the sum of the least and the greatest values for "
                            f"one {one}, {n} × {show(lo + hi)}"),
            (b_lo - d1, _one_end(b_lo - d1, b_lo, b_hi, show, *ends_)),
            (b_hi + d2, _one_end(b_hi + d2, b_lo, b_hi, show, *ends_)),
        ]
        stem = sent(f"{setup} For each of these {many}, the {head} {_was(case)} at least {show(lo)} but no more than "
                    f"{show(hi)}. Which of the following could be the total {head} for all {n} {many}?")
        lead = f"The total for {n} {many} lies between {show(b_lo)} and {show(b_hi)}"
        weights = TOTAL_WEIGHTS
    cands = [(Q(v), w) for v, w in cands if not b_lo <= Q(v) <= b_hi]
    picked = spread_pick(key, cands, rng, weights, least=step if frame == "single" else 1)
    wv = [Q(m_.value.coef) for m_ in picked]
    if frame == "single" and inside is None and (all(v > hi for v in wv) or all(v < lo for v in wv)):
        # all three wrong values on one side: a key from anywhere inside the range would stand apart from them
        # (7 against 19, 24 and 28), so it sits a few steps inside the end they face, as official 1.5's 97.9 sits
        # inside 97.8 (reviewer). Every candidate lies outside the range, so their sides do not change.
        j = rng.randint(1, min(width - 1, 3))
        key = hi - j * step if wv[0] > hi else lo + j * step
        if gives_away(key, wv) is not None:
            raise ItemError("the three wrong values give the key away")
    fmt_v = lambda x: show(Q(x.coef))                                           # noqa: E731
    ch, tex, wh, letter = value_choices(E(key), picked, rng, fmt_value=fmt_v)
    shown = {fmt_v(E(v)): v for v in [key] + [Q(m.value.coef) for m in picked]}
    P = {"kind": "ineq_value_in_range_alt2", "frame": frame, "lo": _r(lo), "hi": _r(hi), "n": count,
         "opts": [[c, _r(shown[c])] for c in ch], "case": case.id}
    rationale = f"{lead}, and {ch['ABCD'.index(letter)]} is the only one of the four printed values in that range."
    return Item("ineq.value_in_range_alt2", "a value a range allows", "easy", seed, stem, "mcq", E(key), letter,
                rationale, ch, wh, tex, params=P)
