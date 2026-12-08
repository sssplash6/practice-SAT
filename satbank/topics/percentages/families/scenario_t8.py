"""Scenario-driven siblings, group T8 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics, difficulty labels and formats, and takes its situation from the shared
scenario library (satbank/scenarios), one case per seed, as le2.coefficient_gridin_alt2 does.

  pct.growth_factor_alt1   percent   one increase as the number the start is multiplied by (medium MCQ and
                                     grid-in), or that increase followed by a second (hard MCQ). Parent:
                                     kinds.py growth_factor (Bluebook t9.m2.16, t6.m1.22).

The parent's key sat on C on 48% of draws and never on A (its first three wrong answers fall on fixed sides of
the key), so, as the task 5 corrected siblings do, the pool is wider (every entry a named mistake that gives
exactly its value) and `pick3.three` chooses which three print, with the key's place drawn so each letter is the
key 15% to 35% of the time.

Only increase cases (sign +1) are read: the stem asks for the number the start is multiplied by after an
increase. The case's setup states the start and the percent; the question sentence is this file's own. The
two-increase frame reads only prices, fees, wages and bills in dollars whose percent is a change over time (not a
tip, tax, markup or interest), and says the amount "was raised again".
"""

from __future__ import annotations

import random

from ....item import ItemError
from ....scenarios import draw, fill, pick
from ..values import Q, dec, mcq, places_needed, q, spr
from .kinds import _mcq4
from .pick3 import three

__all__ = ["growth_factor_alt1"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped

# the key's place (0 to 3 wrong answers below it), tilted where the pool makes a place rare; measured over
# seeds 0 to 999 so each letter is the key 15% to 35% of the time
WEIGHTS_ONE = (2.4, 0.8, 0.8, 1.4)
WEIGHTS_TWO = (2.4, 0.8, 0.8, 1.4)


def _p(v) -> str:
    return dec(v, places_needed(v))


def _three(rng, key, pool, **kw):
    """pick3.three, drawn again while the key is the only option under 2: beside 2.45, 5 and 9 a factor of
    1.12 is found by its size alone (blind solve, meeting 2026-12-07)."""
    try:
        for _ in range(40):
            picked = three(rng, key, pool, **kw)
            if any(Q(v) < 2 for _, v in picked):
                return picked
    except ValueError as exc:
        raise ItemError(str(exc)) from None
    raise ItemError("every fair set of options leaves the key alone under 2")


def _subj(phrase: str) -> str:
    """A quantity as the subject of "is": close an aside it ends on ("the total bill, including the tip,")."""
    return phrase + "," if phrase.count(",") % 2 == 1 else phrase


def _ok(case) -> bool:
    return case.sign == 1


def _raised_again(case) -> bool:
    """A price, fee, wage or bill in dollars: a second raise later on is part of the story ("Later, that
    amount was raised again"), where a second rise of a rainfall or a herd would have no reason."""
    return _changes(case) and case.roles["base"].unit == "dollar"


def _changes(case) -> bool:
    """A percent that is a change over time (a price, a count, a rate going up), which a second increase can
    follow; a tip, a tax, a fee, a markup or interest is a share added once ("that increase were followed by a
    second increase" does not read after "a tip equal to 24% of the bill")."""
    return case.roles["pct"].kind.startswith(("percent.change", "percent.growth"))


def growth_factor_alt1(rng: random.Random, seed: int, *, case_id=None, frame=None, base=None, pcts=None,
                       fmt=None):
    """The number the starting amount is multiplied by after the case's increase, or after it and a second."""
    case = pick(rng, "percent", upto=WAVE, where=lambda c: _ok(c) and (case_id is None or c.id == case_id))
    # the frame is fixed by the seed alone (its own stream): a two-increase seed redraws until it lands on a
    # price, so the parent's one hard draw in three is kept
    frame = frame or random.Random(f"pct.growth_factor_alt1#{seed}").choice(["one", "one", "two"])
    if frame == "two" and not _raised_again(case):
        raise ItemError("only a price, fee, wage or bill is raised a second time")
    b = q(base) if base is not None else draw(rng, case, "base")
    setup = None
    if frame == "one":
        (p,) = tuple(q(v) for v in pcts) if pcts else (draw(rng, case, "pct"),)
        setup = fill(case, "setup", {"base": b, "pct": p})
        f = 1 + p / 100
        key = f
        stem = (f"{setup} If {_subj(case.text['new_def'])} is k times {case.text['base_def']}, what is the value "
                f"of k ?")
        pool = {
            "change_only": ("gave only the increase as a decimal, leaving off the 1 for "
                            "the starting amount", p / 100),
            "decimal_slip": ("moved the decimal point one place when converting the "
                             "percent, and left off the 1 as well", p / 10),
            "factor_decimal_slip": (f"moved the decimal point one place, using "
                                    f"{_p(1 + p / 10)} for an increase of {_p(10 * p)}% "
                                    f"rather than {_p(f)} for {_p(p)}%", 1 + p / 10),
            "wrong_direction": ("subtracted the increase instead of adding it", 1 - p / 100),
            "percent_itself": ("used the percent itself as the multiplier", p),
            "percent_plus_one": ("added the 1 for the starting amount to the percent without "
                                 "writing the percent as a decimal", 1 + p),
            "small_slip": (f"moved the decimal point three places instead of two, using "
                           f"{_p(1 + p / 1000)} for an increase of {_p(p)}%",
                           # offered only where it prints exactly at the options' two places
                           1 + p / 1000 if (p / 10).denominator == 1 else None),
        }
        used, difficulty, places = (p,), "medium", None
        rationale = f"An increase of {_p(p)}% multiplies by 1 + {_p(p / 100)} = {_p(f)}."
    else:
        if pcts:
            p1, p2 = (q(v) for v in pcts)
        else:
            p1, p2 = draw(rng, case, "pct"), draw(rng, case, "pct")
        setup = fill(case, "setup", {"base": b, "pct": p1})
        f1, f2 = 1 + p1 / 100, 1 + p2 / 100
        key = f1 * f2
        if (key * 10000).denominator != 1:
            raise ItemError("the factor must print exactly at four places")
        stem = (f"{setup} Later, that amount was raised again, by another {_p(p2)}%. After both increases, "
                f"the amount is m times {case.text['base_def']}. What is the value of m ?")
        pool = {
            "percents_multiplied": ("multiplied the two percents and wrote the product as "
                                    "a decimal", p1 * p2 / 100),
            "changes_multiplied_plus_one": ("multiplied the two increases as decimals and "
                                            "added 1, instead of multiplying the two "
                                            "factors", 1 + p1 * p2 / 10000),
            "changes_added": ("added the two percents instead of multiplying the two "
                              "factors", 1 + (p1 + p2) / 100),
            "first_only": ("applied the first increase only", f1),
            "second_only": ("applied the second increase only", f2 if f2 != f1 else None),
            "factors_added": (f"added the two factors, {_p(f1)} + {_p(f2)}, instead of "
                              "multiplying them", f1 + f2),
            "both_decimal_slip": (f"moved the decimal point one place in both percents, "
                                  f"multiplying {_p(1 + p1 / 10)} by {_p(1 + p2 / 10)}",
                                  (1 + p1 / 10) * (1 + p2 / 10)),
        }
        used, difficulty, places = (p1, p2), "hard", 4
        rationale = (f"The two increases multiply by {_p(f1)} and by {_p(f2)}, and "
                     f"{_p(f1)} x {_p(f2)} = {dec(key, 4)}.")
    P = {"kind": "pct_growth_factor_alt1", "pcts": [float(v) for v in used], "base": float(b),
         "case": case.id}
    skill = "a percent increase as a multiplier"
    if places == 4:
        if fmt == "spr":
            raise ItemError("two increases make a factor too long to grid")
        picked = _three(rng, key, pool, step=Q(1, 10000), weights=WEIGHTS_TWO)
        return _mcq4("pct.growth_factor_alt1", skill, difficulty, seed, stem, key, picked,
                     rng, rationale, P)
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        mistakes = [v for v in pool.values() if v[1] is not None and v[1] > 0]
        return spr("pct.growth_factor_alt1", skill, difficulty, seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    picked = _three(rng, key, pool, weights=WEIGHTS_ONE)
    return mcq("pct.growth_factor_alt1", skill, difficulty, seed, stem, key, picked, rng,
               rationale, params=P)
