"""Corrected siblings, one percent in one step (meeting 2026-12-07, task 5).

Each template here replaces its parent in serving (`satbank/serving.py`,
REPLACED). The parent still generates by (template, seed) for saved questions.
The mathematics, stems, tiers and formats are the parent's; what changed is
which named wrong answers print:

    find_percent_alt1        the parent printed 850%, 247% or 400% for a share of
                             a whole: a percent of a whole above 100 is ruled out
                             on sight. The pool now holds only values of 100 or
                             less, and gains "gave the decimal, not the percent".
    find_percent_easy1_alt1  the same, in the easy situations
    of_easy1_alt1            the key was B on 70% of draws; the pool gains
                             "divided the whole by the percent", and no option is
                             a fraction of a person
    result_of_increase_alt1  the key was the smallest option on 80% of draws; the
                             pool gains the three ways of leaving the percent
                             unconverted that land below x

`pick3.three` chooses the three that print (see its docstring).
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ..values import Q, dec, mcq, places_needed, q, spr, unambiguous
from .basic import INVENTORY, PCTS
from .easy import PARTS, SHARES
from .pick3 import coin, three

__all__ = ["find_percent_alt1", "find_percent_easy1_alt1", "of_easy1_alt1",
           "result_of_increase_alt1"]


# How often each place of the key (0 to 3 wrong answers below it) is drawn when
# a fair trio exists for it, measured over seeds 0 to 999 so each letter is the
# key 15% to 35% of the time. A pool that seldom reaches a place weighs it more.
WEIGHTS = {
    "pct.find_percent_alt1": (5, 4.8, 4.7, 0.5),
    "pct.find_percent_easy1_alt1": (5, 2, 2.2, 0.5),
    "pct.of_easy1_alt1": (4, 3.4, 3.6, 5),
    "pct.result_of_increase_alt1": (1.7, 1.75, 1.5, 5),
}


def _p(v) -> str:
    return dec(v, places_needed(v))


def _three(rng, key, pool, **kw):
    try:
        return three(rng, key, pool, **kw)
    except ValueError as exc:
        raise ItemError(str(exc)) from None


def _share_pool(key, part, whole, noun=None):
    """The wrong percents a student gives for "what percent of the whole is the
    part", each 100 or less: a share of a whole above 100% is no trap at all."""
    leaves_out = (f"found the percent of the {noun} the question leaves out instead"
                  if noun else "found the percent that are not counted instead")
    scaled = ((whole - part) / 1000 if whole % 1000 == 0 and part % 1000 == 0
              and 0 < whole - part <= 100000 else None)
    return {
        "complement": (leaves_out, 100 - key),
        "part_as_percent": ("read the part itself as the percent", part),
        "difference": ("subtracted the part from the whole and read the difference as "
                       "the percent", whole - part),
        "difference_in_thousands": ("subtracted the part from the whole and read the "
                                    "difference, in the thousands the counts are "
                                    "written in, as the percent", scaled),
        "as_decimal": (f"gave the decimal {dec(part / whole, places_needed(part / whole, 4))} "
                       "without converting it to a percent",
                       _fits(key / 100)),
        "ten_times": ("moved the decimal point one place", key * 10),
        "tenth": ("moved the decimal point one place the other way", _fits(key / 10)),
        "halved": ("halved the percent", _fits(key / 2)),
        "doubled": ("doubled the percent", key * 2),
    }


def _fits(v):
    """A value only if it prints exactly in two decimals: 2.496% printed as 2.5% is
    no longer what moving the decimal point gives."""
    return v if places_needed(v, 6) <= 2 else None


# ----------------------------------------------------------- FIND PERCENT ALT 1

def find_percent_alt1(rng: random.Random, seed: int, *, part=None, whole=None, frame=None,
                      fmt=None, places=None, ctx=None) -> Item:
    """What percent of the whole the part is (the parent's four frames)."""
    frame = frame or rng.choice(["what_percentage_of", "of_n_things",
                                 "is_p_percent_of", "nearest_whole"])
    whole = q(whole) if whole is not None else q(rng.randrange(20, 900, 5))
    if part is None:
        part = whole * q(rng.choice(PCTS)) / 100
        if part.denominator != 1:
            part = q(round(float(part)))
    part = q(part)
    if part <= 0 or part >= whole:
        raise ItemError("the part has to be a share of the whole, smaller than it")
    key = 100 * part / whole
    difficulty = "easy"

    if frame == "what_percentage_of":
        stem = f"What percentage of {dec(whole, 0)} is {dec(part, 0)}?"
    elif frame == "of_n_things":
        noun, holder, kind, adj = ctx or rng.choice(INVENTORY)
        stem = (f"Of {dec(whole, 0)} {noun}, {dec(part, 0)} are {kind}. What percentage of "
                f"the {noun} are {kind}?")
    elif frame == "is_p_percent_of":
        stem = f"{dec(part, 0)} is p% of {dec(whole, 0)}. What is the value of p ?"
    else:                                                      # nearest_whole
        noun, holder, kind, adj = ctx or rng.choice(INVENTORY)
        places = 0 if places is None else places
        key = unambiguous(key, 1)
        stem = (f"A shipment contains {dec(whole, 0)} {noun}, of which {dec(part, 0)} "
                f"are {kind}. To the nearest whole percent, what percent of the {noun} "
                f"in the shipment are {kind}?")
        difficulty = "medium"

    if places is None and places_needed(key, 6) > 2:
        raise ItemError("this percent does not print in two decimals")
    if places is not None:
        key = unambiguous(key, Q(1, 10) ** places)
    P = {"kind": "pct_find_alt1", "part": float(part), "whole": float(whole),
         "round": float(places) if places is not None else None}
    pool = _share_pool(key, part, whole)
    if places is not None:
        # a decimal such as 0.85 does not survive "to the nearest whole percent"
        pool["as_decimal"] = (pool["as_decimal"][0], None)
    exact = 100 * part / whole
    rationale = (f"{dec(part, places_needed(part))} out of {dec(whole, places_needed(whole))} is "
                 f"{dec(part, places_needed(part))}/{dec(whole, places_needed(whole))} = "
                 f"{dec(exact, places_needed(exact, 4))}%"
                 + (f", which is {dec(key, places_needed(key, 4))}% to the nearest whole "
                    "percent." if exact != key else "."))
    step = Q(1, 10) ** places if places is not None else Q(1, 100)
    picked = _three(rng, key, pool, step=step, keep=lambda v: v <= 100,
                    weights=WEIGHTS["pct.find_percent_alt1"], lone=0.4)
    fmt = fmt or ("spr" if coin("pct.find_percent_alt1", seed) < 0.3 else "mcq")
    if fmt == "spr":
        mistakes = [v for v in pool.values() if v[1] is not None]
        return spr("pct.find_percent_alt1", "a part as a percent", difficulty, seed, stem,
                   key, rationale, mistakes=mistakes, params=P)
    return mcq("pct.find_percent_alt1", "a part as a percent", difficulty, seed, stem, key,
               picked, rng, rationale, style="percent", places=places, params=P)


# ------------------------------------------------------ FIND PERCENT EASY 1 ALT 1

def find_percent_easy1_alt1(rng: random.Random, seed: int, *, part=None, whole=None,
                            ctx=None, fmt=None) -> Item:
    """What percent of a whole a part is, in a situation."""
    text, wholes, noun, pcts = SHARES[ctx] if ctx is not None else rng.choice(SHARES)
    whole = q(whole if whole is not None else rng.choice(wholes))
    part = q(part if part is not None else whole * rng.choice(pcts) / 100)
    if part.denominator != 1 or whole.denominator != 1 or not 2 <= part < whole:
        raise ItemError("the part has to be a whole count, at least 2, smaller than the "
                        "whole")
    key = 100 * part / whole
    if key.denominator != 1:
        raise ItemError("an easy item asks for a whole number of percent")

    stem = text.format(part=dec(part, 0), whole=dec(whole, 0))
    P = {"kind": "pct_find_easy1_alt1", "part": float(part), "whole": float(whole),
         "round": None}
    pool = _share_pool(key, part, whole, noun)
    rationale = (f"{dec(part, 0)} out of {dec(whole, 0)} is {dec(part, 0)}/{dec(whole, 0)} "
                 f"= {_p(key)}%.")
    skill = "a part as a percent"
    picked = _three(rng, key, pool, keep=lambda v: v <= 100,
                    weights=WEIGHTS["pct.find_percent_easy1_alt1"], lone=0.4)
    fmt = fmt or ("spr" if coin("pct.find_percent_easy1_alt1", seed) < 0.25 else "mcq")
    if fmt == "spr":
        mistakes = [v for v in pool.values() if v[1] is not None]
        return spr("pct.find_percent_easy1_alt1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.find_percent_easy1_alt1", skill, "easy", seed, stem, key, picked, rng,
               rationale, style="percent", params=P)


# ------------------------------------------------------------- OF EASY 1 ALT 1

def of_easy1_alt1(rng: random.Random, seed: int, *, pct=None, n=None, ctx=None,
                  fmt=None) -> Item:
    """`p`% of `n` in a situation: the part is missing and the whole and the percent
    are given."""
    text, (lo, hi, step), pcts, noun = PARTS[ctx] if ctx is not None else rng.choice(PARTS)
    pct = q(pct if pct is not None else rng.choice(pcts))
    n = q(n if n is not None else rng.randrange(lo, hi, step))
    part = n * pct / 100
    if part.denominator != 1 or part <= 0:
        raise ItemError("the part has to come out a whole count")

    stem = text.format(n=dec(n, 0), pct=_p(pct))
    P = {"kind": "pct_of_easy1_alt1", "p": float(pct), "n": float(n), "frame": "situation",
         "round_to": None}
    pool = {
        "complement": ("found the part that is not counted instead of the part asked for",
                       n - part),
        "whole_less_percent": (f"subtracted the percent as though it were a count of {noun}",
                               n - pct),
        "percent_itself": ("gave the percent itself as the answer", pct),
        "part_less_percent": ("subtracted the percent from the part after finding it",
                              part - pct),
        "whole_plus_part": ("added the part to the whole instead of reporting the part",
                            n + part),
        "ten_times": (f"moved the decimal point one place, using {_p(pct * 10)}% of the "
                      "whole", 10 * part),
        "tenth_of_part": (f"moved the decimal point one place the other way, using "
                          f"{dec(pct / 10, places_needed(pct / 10, 3))}% of the whole",
                          part / 10),
        "whole_over_percent": (f"divided {dec(n, 0)} by {_p(pct)} instead of multiplying by "
                               f"{_p(pct)}%", n / pct),
    }
    rationale = (f"{_p(pct)}% of {dec(n, 0)} is {_p(pct)}/100 x {dec(n, 0)} = "
                 f"{dec(part, 0)}.")
    skill = "percent of a number"
    # a count of seats, musicians or seeds: no option is a fraction of one
    picked = _three(rng, part, pool, keep=lambda v: v.denominator == 1,
                    weights=WEIGHTS["pct.of_easy1_alt1"])
    fmt = fmt or ("spr" if coin("pct.of_easy1_alt1", seed) < 0.22 else "mcq")
    if fmt == "spr":
        mistakes = [v for v in pool.values() if v[1] is not None]
        return spr("pct.of_easy1_alt1", skill, "easy", seed, stem, part, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.of_easy1_alt1", skill, "easy", seed, stem, part, picked, rng, rationale,
               params=P)


# ------------------------------------------------------ RESULT OF INCREASE ALT 1

BIG = [100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 1100, 1200, 1500, 1800, 1900]


def result_of_increase_alt1(rng: random.Random, seed: int, *, result=None, pct=None,
                            fmt=None) -> Item:
    """x increased by p% (often more than 100%) gives a stated result; find x."""
    pct = q(pct if pct is not None else rng.choice(BIG))
    factor = 1 + pct / 100
    drawn = result is None
    if drawn:                                # build from x, so x comes out whole
        result = q(rng.randrange(4, 80)) * factor
    result = q(result)
    key = result / factor
    if key.denominator != 1 or result.denominator != 1 or key <= 0:
        raise ItemError("both the quantity and the result have to be whole numbers")
    if drawn and (result * 100 / pct).denominator != 1:
        raise ItemError("the divided-by-the-percent slip has to be a whole number")

    stem = (f"The result of increasing the quantity x by {dec(pct, 0)}% is "
            f"{dec(result, 0)}. What is the value of x ?")
    m = pct / 100
    pool = {
        "percent_as_multiple": (f"read an increase of {dec(pct, 0)}% as {_p(m)} times x "
                                f"rather than {_p(factor)} times x, and divided by {_p(m)}",
                                result / m),
        "multiplied_by_percent": (f"multiplied the result by {_p(m)} instead of dividing it",
                                  result * m),
        "multiplied_by_factor": (f"multiplied the result by {_p(factor)} instead of "
                                 "dividing by it", result * factor),
        "percent_less_result": ("subtracted the result from the percent as though both "
                                "were counts", pct - result if pct > result else None),
        "result_less_percent": ("subtracted the percent from the result as though it were "
                                "a count", result - pct if result > pct else None),
        "tenth_of_percent": (f"read {dec(pct, 0)}% as {_p(m / 10)} rather than {_p(m)}, and "
                             f"divided by {_p(1 + m / 10)}", result / (1 + m / 10)),
        "ten_times_percent": (f"read {dec(pct, 0)}% as {_p(10 * m)} rather than {_p(m)}, and "
                              f"divided by {_p(1 + 10 * m)}", result / (1 + 10 * m)),
        "unconverted_percent": (f"divided the result by {dec(pct, 0)} without converting "
                                "the percent to a decimal", result / pct),
        "factor_as_increase": (f"took the increase to be {_p(factor)} times x rather than "
                               f"{_p(m)} times x, and divided by {_p(factor + 1)}",
                               result / (factor + 1)),
        "unconverted_factor": (f"divided the result by 100 + {dec(pct, 0)} = "
                               f"{dec(100 + pct, 0)} without converting the percent to a "
                               "decimal", result / (100 + pct)),
    }
    P = {"kind": "pct_result_of_increase_alt1", "result": float(result), "p": float(pct)}
    rationale = (f"Increasing x by {dec(pct, 0)}% gives x + {_p(m)}x = {_p(factor)}x, so "
                 f"{_p(factor)}x = {dec(result, 0)} and x = {dec(key, 0)}.")
    skill = "undoing an increase of more than 100%"
    picked = _three(rng, key, pool, weights=WEIGHTS["pct.result_of_increase_alt1"])
    fmt = fmt or ("spr" if coin("pct.result_of_increase_alt1", seed) < 0.3 else "mcq")
    if fmt == "spr":
        mistakes = [v for v in pool.values() if v[1] is not None]
        return spr("pct.result_of_increase_alt1", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.result_of_increase_alt1", skill, "hard", seed, stem, key, picked, rng,
               rationale, params=P)
