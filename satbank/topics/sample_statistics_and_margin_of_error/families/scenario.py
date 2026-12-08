"""Scenario-driven siblings, group T7 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics, difficulty label, format and named wrong answers, and takes its situation from
the shared scenario library (satbank/scenarios, structure `survey`, wave s1), one case per seed, as the pattern in
satbank/topics/linear_equations_in_two_variables/families/scenario.py does.

  sstat.sample_percent_grid_alt2        k of the n units in a random sample have the trait: what percent of the
                                        sample is that (easy, grid-in). Parent: supply.py `sample_percent`.
  sstat.population_estimate_grid_alt2   p% of a random sample has the trait: about how many of the N units of the
                                        population have it (easy, grid-in). Parent: supply.py
                                        `population_estimate`.
  sstat.scale_count_alt4                k of the n units in a random sample have the trait: the best estimate of
                                        how many of the N units have it (easy MCQ). Parent: estimate.py
                                        `scale_count`; it is REPLACED in serving by traps_alt.py
                                        `scale_count_alt2`, so the wrong answers come from that corrected pool,
                                        chosen the same way (the key's letter drawn first, named mistakes on
                                        both sides of it).

Every case is picked with `pick(rng, "survey", upto=WAVE, where=...)`; the narrowing reads case fields only. Every
number comes from the case's own ranges (sample, population, share); params carry `case` and every number the
audit needs, and the audit never reads the case.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....item import assemble
from ....scenarios import draw, fill, pick, units
from ..values import Num, dec, q
from .estimate import _spread
from .traps_alt import _count_pool, _hold_letter, _pick_count

__all__ = ["sample_percent_alt2", "population_estimate_alt2", "scale_count_alt4"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _case(rng, ok, case_id):
    return pick(rng, "survey", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _n(v) -> str:
    return units.number(v)


def sample_percent_alt2(rng: random.Random, seed: int, *, case_id=None, n=None, pct=None) -> Item:
    """k of n in a random sample, as a percent of the sample, in a scenario-library situation."""
    case = _case(rng, lambda c: True, case_id)
    N = draw(rng, case, "population")
    n = Q(n) if n is not None else draw(rng, case, "sample")
    pct = Q(pct) if pct is not None else draw(rng, case, "share")
    if not n < N:
        raise ItemError("the sample must be smaller than the population")
    count = n * pct / 100
    if count.denominator != 1:
        raise ItemError("the count in the sample has to be a whole number")
    if not 2 <= count < n:
        raise ItemError("the count must be a plural part of the sample")
    if pct == 50:
        raise ItemError("the share and its complement would print the same answer")
    many, trait = case.text["member_many"], case.text["trait"]
    stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(count)} "
            f"{trait}. What percent of the {many} in the sample {trait}?")
    key = E(int(pct))
    why = f"The sample percentage is {_n(count)}/{_n(n)} × 100 = {_n(pct)}."
    P = {"kind": "sstat_supply_percent_alt2", "n": int(n), "count": int(count), "population": int(N),
         "case": case.id}
    return Item("sstat.sample_percent_grid_alt2", "sample statistics", "easy", seed, stem,
                "spr", key, key.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(key, [
                    Mis("gave the number in the sample rather than the percentage", E(int(count))),
                    Mis("gave the percent of the sample that the question leaves out", E(int(100 - pct))),
                    Mis("used the fraction as a percentage without multiplying by 100", E(pct / 100)),
                ]))


def population_estimate_alt2(rng: random.Random, seed: int, *, case_id=None, n=None, population=None,
                             pct=None) -> Item:
    """A random sample's percent applied to the stated population, in a scenario-library situation."""
    case = _case(rng, lambda c: True, case_id)
    N = Q(population) if population is not None else draw(rng, case, "population")
    n = Q(n) if n is not None else draw(rng, case, "sample")
    pct = Q(pct) if pct is not None else draw(rng, case, "share")
    if not n < N:
        raise ItemError("the sample must be smaller than the population")
    if (n * pct / 100).denominator != 1:
        raise ItemError("the share of the sample has to be a whole number of units")
    est = N * pct / 100
    if est.denominator != 1:
        raise ItemError("the estimate has to be a whole number")
    if pct == 50:
        raise ItemError("the estimate and its complement would print the same answer")
    key = E(int(est))
    if len(key.gridin()) > 5:
        raise ItemError("the estimate does not fit the grid")
    many, trait = case.text["member_many"], case.text["trait"]
    stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(pct)}% "
            f"{trait}. Based on this sample, about how many of the {_n(N)} {many} {trait}?")
    why = f"Estimate {_n(pct)}% of {_n(N)}: {_n(N)} × {_n(pct)}/100 = {_n(est)}."
    P = {"kind": "sstat_supply_estimate_alt2", "population": int(N), "percent": int(pct), "n": int(n),
         "case": case.id}
    return Item("sstat.population_estimate_grid_alt2", "using a sample estimate", "easy", seed, stem,
                "spr", key, key.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(key, [
                    Mis("gave the percent as a count", E(int(pct))),
                    Mis("estimated the part of the population the question leaves out", E(int(N - est))),
                    Mis("treated the percent as a whole-number multiplier", E(int(N * pct))),
                ]))


def scale_count_alt4(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """k of n in a random sample, scaled up to the population, in a scenario-library situation."""
    def build(want):
        case = _case(rng, lambda c: True, case_id)
        N = int(draw(rng, case, "population"))
        n = int(draw(rng, case, "sample"))
        pct = draw(rng, case, "share")
        k = n * pct / 100
        if k.denominator != 1:
            raise ItemError("the count in the sample has to be a whole number")
        k = int(k)
        if not 2 <= k < n < N:
            raise ItemError("the sample is a proper part of the population, and the count a plural part of it")
        key = N * Q(k, n)
        if key.denominator != 1:
            raise ItemError("the estimate has to be a whole number of units")
        pool = _count_pool(N, n, k, key, "in the sample")
        mistakes = _pick_count(rng, key, pool, want)
        choices, latex, reasons, letter = assemble(Num(key), mistakes, rng, named_only=True)
        vals = [q(c.replace(",", "")) for c in choices]
        best = min(vals, key=lambda v: abs(v - key))
        if sum(1 for v in vals if abs(v - key) == abs(best - key)) != 1 or best != key:
            raise ItemError("the keyed option is not the one closest to the estimate")
        _spread(vals)
        many, trait = case.text["member_many"], case.text["trait"]
        stem = (f"{fill(case, 'setup', {'sample': n, 'population': N})} Of these {_n(n)} {many}, {_n(k)} "
                f"{trait}. Based on this sample, which of the following is the best estimate of how many of the "
                f"{_n(N)} {many} {trait}?")
        why = f"{k} of {n} is {Q(k, n)}, so the estimate for {N:,} is {dec(key, 0)}."
        P = dict(kind="sstat.scale_count_alt4", case=case.id, N=N, n=n, k=k, base=str(N), choices=list(choices))
        return Item("sstat.scale_count_alt4", "sample statistics and margin of error", "easy", seed, stem, "mcq",
                    Num(key), letter, why, choices, reasons, latex, params=P)
    return _hold_letter(rng, build)
