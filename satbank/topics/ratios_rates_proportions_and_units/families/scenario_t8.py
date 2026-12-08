"""Scenario-driven siblings, group T8 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics, difficulty label and named wrong answers, and takes its situation from the
shared scenario library (satbank/scenarios), one case per seed, as le2.coefficient_gridin_alt2 does.

  rr.rate_expression_alt2     rate   an amount ax over a time t1*y, carried to t2*y (medium MCQ).
                                     Parent: kinds.py rate_expression (Bluebook t9.m1.18).
  rr.coverage_equation_alt2   rate   one unit of x gives c of y; the same job done k times, as an equation
                                     (medium MCQ). Parent: kinds.py coverage_equation (Bluebook t9.m1.25): the
                                     parent's coats are the case's job repeated on each of k days.
  rr.rate_convert_alt1        rate   a case's rate per second, minute or hour, asked per another of the three
                                     (medium MCQ and grid-in). Parent: rates.py rate_convert, its "rate" frame
                                     (wave 2 of task 3). The parent's key sat on B or D on 89% of draws, so the
                                     three printed wrong answers come from both sides of the key (as values.spread).

The case gives the situation: its actor and scene, the two quantities (x_def, y_def) and, for the coverage
sibling, the rate itself, drawn from the case's own range. The question sentence is this file's own, so the
question is worded the same way whatever the case. params carry `case` and every number the audit needs; the
audit never reads the case.
"""

from __future__ import annotations

import random
import re

from ....item import ItemError
from ....scenarios import draw, fill, pick
from ....scenarios import units
from ..values import Q, dec, mcq, places_needed, spr, text_mcq
from .kinds import _coef_x, pick as pick_wrongs
from .rates import NEXT_UP, SECONDS

__all__ = ["rate_expression_alt2", "coverage_equation_alt2", "rate_convert_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _subj(phrase: str) -> str:
    """A quantity followed by more of the sentence: close an aside it ends on ("the depth of new snow, in
    inches,"), but not a phrase whose aside is already closed ("the volume of water, in gallons, in the tub")."""
    return phrase + "," if phrase.count(",") % 2 == 1 else phrase


def _held(case) -> bool:
    """A rate that holds for a while ("the number of minutes the heart keeps this rate"): its x_def leans on a
    "this rate" the template's own sentences never state, and it is not a job done again on another day."""
    return "this rate" not in case.text["x_def"]


# ================================================== rr.rate_expression_alt2

def _rx_ok(case) -> bool:
    """A quantity that takes "is" ("the teller's earnings ... is" does not read)."""
    return "earnings" not in case.text["y_def"] and _held(case)


def rate_expression_alt2(rng: random.Random, seed: int, *, case_id=None, a=None, t1=None, t2=None,
                         wrongs=None):
    """rr.rate_expression in a scenario-library situation: ax of y_def in t1*y of x_def, then t2*y.

    The numbers multiply the letters x and y, so they stay the parent's coefficients (12 to 150 and 2 to 15);
    the case supplies the two quantities and who is working."""
    case = pick(rng, "rate", upto=WAVE, where=lambda c: _rx_ok(c) and (case_id is None or c.id == case_id))
    a = int(a) if a is not None else rng.randrange(12, 151)
    t1 = int(t1) if t1 is not None else rng.randrange(2, 10)
    t2 = int(t2) if t2 is not None else rng.randrange(2, 16)
    if t1 == t2:
        raise ItemError("the same time twice asks nothing")
    k = Q(a * t2, t1)
    if k.denominator == 1:
        raise ItemError("a whole coefficient makes the key the only option without a bar")
    xd, yd = case.text["x_def"], case.text["y_def"]
    stem = (f"{_cap(case.actor)} {case.scene}. When {xd} is {t1}y, {_subj(yd)} is {a}x. At the same rate, "
            f"which expression represents {_subj(yd)} when {xd} is {t2}y?")
    key = _coef_x(k)
    P = {"kind": "rr_rate_expression_alt2", "a": a, "t1": t1, "t2": t2, "case": case.id}
    pool = {
        "divided": (f"divided {t2} by {a} × {t1} instead of multiplying {a} by "
                    f"{t2}/{t1}", _coef_x(Q(t2, a * t1))),
        "inverted_time": (f"scaled by {t1}/{t2} instead of {t2}/{t1}, the ratio upside down",
                          _coef_x(Q(a * t1, t2))),
        "reciprocal": ("turned the coefficient of the right expression upside down",
                       _coef_x(Q(t1, a * t2))),
        "one_unit": (f"found the amount for {xd} equal to y and stopped",
                     _coef_x(Q(a, t1))),
    }
    wrong = pick_wrongs(pool, ["divided", "inverted_time", "reciprocal", "one_unit"], wrongs)
    rationale = (f"The rate is {a}x ÷ {t1}y = ({a}/{t1})(x/y), and "
                 f"for {t2}y that comes to ({a}/{t1})(x/y) × {t2}y = {key}; the y "
                 f"cancels.")
    return text_mcq("rr.rate_expression_alt2", "a rate written in two variables", "medium",
                    seed, stem, key, wrong, rng, rationale, params=P)


# ================================================ rr.coverage_equation_alt2

_K_WORD = {2: "two", 3: "three"}
_BAD_LETTERS = set("ilo")          # read as 1 or 0 in an equation


def _co_ok(case) -> bool:
    """The parent's coverage, generalized: each unit of x gives `rate` of y, and the asked total of x is a count
    ("the number of ...") of a unit that can run on several days. Money rates are left out: a price per unit
    asked backwards from a repeated bill is not this item. The rate must have a whole value that two divides,
    as the parent's coverage divides by its coats."""
    r = case.roles["rate"]
    return (case.text["x_def"].startswith("the number of ") and r.unit != "dollar" and _held(case)
            and r.per not in ("day", "week") and any(v.denominator == 1 and v % 2 == 0 for v in r.grid())
            and bool(case.roles["x"].letter) and bool(case.roles["y"].letter))


def coverage_equation_alt2(rng: random.Random, seed: int, *, case_id=None, c=None, k=None, wrongs=None):
    """rr.coverage_equation in a scenario-library situation: c of y per unit of x; W of y on each of k days;
    the total x over the k days, as an equation."""
    case = pick(rng, "rate", upto=WAVE, where=lambda cs: _co_ok(cs) and (case_id is None or cs.id == case_id))
    c = Q(c) if c is not None else draw(rng, case, "rate")
    k = int(k) if k is not None else rng.choice([2, 2, 3])
    if c.denominator != 1:
        raise ItemError("the parent's coverage is a whole number")
    if k == 3 and "weekend" in case.text["setup"]:
        raise ItemError("a weekend has two days")
    c = int(c)
    if c % k or c // k < 2:
        raise ItemError("the coverage per coat should divide evenly, into more than 1")
    o, w = case.roles["x"].letter.upper(), case.roles["y"].letter.upper()
    if o == w or {o.lower(), w.lower()} & _BAD_LETTERS:
        raise ItemError("the two letters must differ and not read as digits")
    kw = _K_WORD[k]
    xd = case.text["x_def"]
    stem = (f"{fill(case, 'setup', {'rate': c})} On each of {kw} days, {_subj(case.text['y_def'])} is {w}. Which "
            f"equation represents {o}, the total {xd[len('the '):]} over the {kw} days?")
    key = f"{o} = {w}/{c // k}"
    P = {"kind": "rr_coverage_equation_alt2", "c": c, "k": k, "out": o, "var": w, "case": case.id}
    pool = {
        "once": (f"found the total for one day, not {kw} days", f"{o} = {w}/{c}"),
        "times": (f"multiplied {w} by the rate instead of dividing by it", f"{o} = {c}{w}"),
        "times_coats": ("multiplied by the rate and by the number of days",
                        f"{o} = {c * k}{w}"),
        "over_coats": (f"divided the rate by the number of days, then multiplied {w} by it",
                       f"{o} = {c // k}{w}"),
        "divided_more": ("divided by the number of days instead of multiplying by it",
                         f"{o} = {w}/{c * k}"),
    }
    wrong = pick_wrongs(pool, ["once", "times", "times_coats", "divided_more"], wrongs)
    rationale = (f"Over {kw} days the total is {k}{w}, and each unit gives {c:,}, so "
                 f"{o} = {k}{w}/{c} = {w}/{c // k}.")
    return text_mcq("rr.coverage_equation_alt2", "a rate written as an equation", "medium",
                    seed, stem, key, wrong, rng, rationale, params=P)


# ===================================================== rr.rate_convert_alt1

_TIMES = ("second", "minute", "hour")
# the key's place (named mistakes below it), measured over seeds 0 to 999 so each letter is the key 15% to 35%
W_CONVERT = (1.0, 0.8, 1.0, 3)


def _spread3(key, mistakes, rng: random.Random, weights) -> list:
    """values.spread, copied, with options at up to three decimals (the places an option of this template
    prints, as the key may need them): three named wrong answers split at the key so its letter is not fixed."""
    k = Q(key)
    seen, below, above = {k}, [], []
    for reason, value in mistakes:
        if value is None:
            continue
        v = Q(value)
        if v <= 0 or v in seen or (v * 1000).denominator != 1:
            continue
        seen.add(v)
        (below if v < k else above).append((reason, v))
    counts = [b for b in range(4) if b <= len(below) and 3 - b <= len(above)]
    if not counts:
        raise ItemError("the pool cannot name three wrong answers")
    b = rng.choices(counts, [weights[c] for c in counts])[0]
    for _ in range(30):
        picked = rng.sample(below, b) + rng.sample(above, 3 - b)
        # the key alone with (or without) a decimal point is found by its look, and the page would then print
        # every option at three places ("270.000"), so such a set is drawn again
        if any((v.denominator == 1) == (k.denominator == 1) for _, v in picked):
            return picked
    raise ItemError("every set of three leaves the key alone in its look")


def _counted(case):
    """The thing a count rate counts, as its setup names it right after the rate ("{rate} bottles per minute"
    gives "bottles", "{rate} small bales" gives "bales"); None where the setup words it otherwise, or counts
    heartbeats ("times")."""
    r = case.roles["rate"]
    m = re.search(r"\{rate\} ([a-z]+(?: [a-z]+)?) per " + r.per + r"\b", case.text["setup"])
    return m.group(1).split()[-1] if m and m.group(1) != "times" else None


def _cv_ok(case) -> bool:
    """A rate per unit of time whose amount has a unit to name ("miles per minute"), or a count rate whose
    setup names what it counts ("bottles per minute")."""
    r = case.roles["rate"]
    if r.per not in _TIMES or r.unit == "percent":
        return False
    return r.unit != "count" or _counted(case) is not None


def _art(word: str) -> str:
    return "an" if word == "hour" else "a"


def rate_convert_alt1(rng: random.Random, seed: int, *, case_id=None, value=None, per_to=None, fmt=None):
    """The case's rate, timed in another unit of time: the parent's "rate" frame."""
    case = pick(rng, "rate", upto=WAVE, where=lambda c: _cv_ok(c) and (case_id is None or c.id == case_id))
    per_from = case.roles["rate"].per
    # an hourly rate is asked per minute, not per second: a bus at 0.0125 miles per second is no one's number
    per_to = per_to or rng.choice([u for u in _TIMES if u != per_from and {u, per_from} != {"hour", "second"}])
    value = Q(value) if value is not None else draw(rng, case, "rate")
    factor = Q(1)
    scale = SECONDS[per_to] / SECONDS[per_from]
    key = value * scale
    money = case.roles["rate"].unit == "dollar"
    if money and (key * 100).denominator != 1:
        raise ItemError("a rate in dollars has to land on a whole cent")
    if key <= 0:
        raise ItemError("a rate has to be positive")
    if places_needed(key, 7) > 3:
        raise ItemError("the converted rate needs more than three decimal places")
    many = _counted(case) if case.roles["rate"].unit == "count" else units.unit(case.roles["rate"].unit).many
    stem = f"{fill(case, 'setup', {'rate': value})} What is this rate, in {many} per {per_to}?"
    P = {"kind": "rr_rate_convert_alt1", "value": [value.numerator, value.denominator],
         "per_from": per_from, "per_to": per_to, "factor": [1, 1], "places": None, "case": case.id}
    _big, _small = (per_to, per_from) if SECONDS[per_to] > SECONDS[per_from] else (per_from, per_to)
    mid = NEXT_UP.get(per_from) if SECONDS[per_to] > SECONDS[per_from] else None
    if mid and SECONDS[mid] >= SECONDS[per_to]:
        mid = None
    pool = {
        "mid": (f"converted as far as {per_from}s in {_art(mid)} {mid} and stopped there"
                if mid else "", value * factor * SECONDS[mid] / SECONDS[per_from]
                if mid else None),
        "sum_factors": ("added the two conversions instead of multiplying them",
                        value * factor * (SECONDS[mid] / SECONDS[per_from]
                                          + SECONDS[per_to] / SECONDS[mid])
                        if mid else None),
        "unconverted": (f"gave the rate per {per_from} without converting it", value),
        "slip_down": ("moved the decimal point one place", key / 10),
        "slip_up": ("moved the decimal point one place the other way", key * 10),
        "added": (f"added the conversion factor instead of {'multiplying' if scale > 1 else 'dividing'} by it",
                  value * factor + (scale if scale > 1 else 1 / scale)),
        "hundred": (f"treated {_art(_big)} {_big} as 100 {_small}s, {'multiplying' if scale > 1 else 'dividing'} "
                    f"by 100 instead of by 60",
                    value * 100 if scale > 1 else value / 100),
        "twice": ("converted twice over, applying the same factor again",
                  value * factor * scale * scale),
        "inverted": (f"used the whole conversion upside down, multiplying by "
                     f"{dec(1 / scale, places_needed(1 / scale, 3))} where the "
                     f"rate had to be divided by it" if scale < 1 else
                     f"used the whole conversion upside down, dividing by "
                     f"{dec(scale, places_needed(scale, 3))} where the rate had "
                     f"to be multiplied by it", value / scale),
    }
    mistakes = [(why, v) for why, v in pool.values() if v is not None]
    up = SECONDS[per_to] / SECONDS[per_from]
    n_per = dec(max(up, 1 / up), 0)
    rationale = (f"There are {n_per} {_small}s in {_art(_big)} {_big}, so a rate "
                 f"per {per_from} is {'multiplied' if up > 1 else 'divided'} by "
                 f"{n_per} to become a rate per {per_to}: {dec(value, places_needed(value))} "
                 f"{'×' if up > 1 else '÷'} {n_per} = {dec(key, places_needed(key, 3))}.")
    skill = "converting the units of a rate"
    fmt = fmt or ("spr" if rng.random() < 0.35 else "mcq")
    if fmt == "spr":
        return spr("rr.rate_convert_alt1", skill, "medium", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    picked = _spread3(key, mistakes, rng, W_CONVERT)
    return mcq("rr.rate_convert_alt1", skill, "medium", seed, stem, key, picked, rng,
               rationale, params=P)
