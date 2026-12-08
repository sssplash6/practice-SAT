"""Scenario-driven sibling, wave 3 of task 3, group W3g (spec/meeting-2026-12-07/scenarios/WAVE3.md).

  prob.two_way.nearest_row_alt3   which row of one column comes closest to a fraction of that column's total
                                  (medium MCQ); survey cases. Parent prob.two_way.nearest_row (derived.py), its six
                                  named mistakes in the parent's order; a draw is refused unless every wrong row is
                                  the row some named mistake lands on.

A survey case gives a random sample, its members and one yes-or-no trait. As group T5's survey tables do
(families/scenario.py), the table crosses that trait with the template's own second category, the round of choosing:
the sample was chosen in four rounds, and the table counts, for each round, the members with the trait (Yes) and
without it (No), with the margins printed as the parent prints them. The grand total is the case's sample size, and
the share with the trait stays inside the case's share range. The question names a column by its printed label
("in the Yes column"), so no verb is ever conjugated for the case's plural trait phrase. The four options are the
round labels, as the parent's are its row labels, listed in the table's order (Round 1 to Round 4) as the official
item lists its rows.

The case never reaches the audit: params carry the row labels, the cells, the column and the fraction
(audit.nearest_row_labels), and `case` for the record.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError
from ....scenarios import draw, fill, pick
from ..values import PVal, tidy

__all__ = ["nearest_row_alt3"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped

FRAC_NAMES = {Q(1, 2): "one half", Q(1, 3): "one third", Q(1, 4): "one fourth",
              Q(2, 3): "two thirds", Q(1, 5): "one fifth", Q(3, 4): "three fourths"}
ROUNDS = 4
COLS = ("Yes", "No")


def _rounds(rng, n: int, share: Q) -> list[list[int]]:
    """Four rounds of choosing, each row [with the trait, without it]: round sizes in whole fives or tens where the
    sample allows, none under half an even share; each round's count with the trait near the case's share."""
    unit = next(u for u in (10, 5, 1) if n % u == 0 and (n // u >= 4 * ROUNDS or u == 1))
    m = n // unit
    if m < 4 * ROUNDS:
        raise ItemError("the sample is too small to split into four rounds")
    while True:
        cuts = sorted(rng.sample(range(1, m), ROUNDS - 1))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [m])]
        if min(parts) * 2 * ROUNDS >= m:
            break
    rows = []
    for p in parts:
        s = p * unit
        jit = max(1, s // 12)
        y = round(Q(s) * share / 100) + rng.randint(-jit, jit)
        if not 1 <= y <= s - 1:
            raise ItemError("a round has every member, or none, with the trait")
        rows.append([y, s - y])
    return rows


def _near(vals, t) -> int:
    d = [abs(Q(v) - t) for v in vals]
    best = min(d)
    if d.count(best) != 1:
        raise ItemError("two rows are equally close, so there is no single nearest row")
    return d.index(best)


def nearest_row_alt3(rng: random.Random, seed: int, *, case_id=None, sample=None, share=None, population=None,
                     cells=None, cj=None, frac=None, tier="medium"):
    """Which round's count in one column comes closest to a fraction of that column, in a scenario-library
    situation?"""
    name = "prob.two_way.nearest_row_alt3"
    case = pick(rng, "survey", upto=WAVE, where=lambda c: case_id is None or c.id == case_id)
    N = int(sample) if sample is not None else int(draw(rng, case, "sample"))
    sh = Q(share) if share is not None else draw(rng, case, "share")
    pop = int(population) if population is not None else int(draw(rng, case, "population"))
    if not N < pop:
        raise ItemError("the sample is not smaller than the population")
    if cells is None:
        cells = _rounds(rng, N, sh)
    cells = [[int(v) for v in r] for r in cells]
    if len(cells) != ROUNDS or any(len(r) != 2 or min(r) < 1 for r in cells) or sum(map(sum, cells)) != N:
        raise ItemError("the cells do not fit this sample's table")
    yes = sum(r[0] for r in cells)
    rr = case.roles["share"]
    if not Q(str(rr.lo)) <= Q(100 * yes, N) <= Q(str(rr.hi)):
        raise ItemError("the sample's share with the trait left the case's believable range")
    rows = [f"Round {i + 1}" for i in range(ROUNDS)]
    cj = rng.randrange(2) if cj is None else cj
    frac = Q(frac) if frac else rng.choice(sorted(FRAC_NAMES))
    fw = FRAC_NAMES[frac]
    lab, olab = COLS[cj], COLS[1 - cj]
    many = case.text["member_many"]
    colv = [r[cj] for r in cells]
    rowt = [sum(r) for r in cells]
    col_total = sum(colv)
    target = frac * col_total

    key_i = _near(colv, target)
    gaps = sorted(abs(Q(v) - target) for v in colv)
    if gaps[1] < 2 * gaps[0]:
        raise ItemError("the two nearest rows are too close together for one of them to be the answer")
    # the parent's six mistakes, in the parent's order
    rules = [
        (_near(rowt, target),
         f"compared the total for each round with {fw} of the {lab} column instead of comparing only the {lab} "
         f"counts"),
        (_near([r[1 - cj] for r in cells], target),
         f"compared the {olab} counts, instead of the {lab} counts, with {fw} of the {lab} total"),
        (_near(colv, frac * N),
         f"took {fw} of all {N:,} {many} instead of {fw} of the {col_total:,} {many} in the {lab} column"),
        (_near(colv, frac * target),
         f"divided by {frac.denominator} a second time" if frac.numerator == 1 else
         f"took {fw} of the {lab} total twice"),
        (max(range(ROUNDS), key=lambda i: colv[i]),
         f"chose the largest {lab} count rather than the one nearest {fw} of the column"),
        (_near([Q(colv[i]) - frac * rowt[i] for i in range(ROUNDS)], 0),
         f"compared each {lab} count with {fw} of its own round's total instead of {fw} of the {lab} column"),
    ]
    reasons: dict[int, str] = {}
    for i, why in rules:
        if i != key_i and i not in reasons:
            reasons[i] = why
    missing = [i for i in range(ROUNDS) if i != key_i and i not in reasons]
    if missing:
        raise ItemError(f"no named mistake lands on {rows[missing[0]]}, so it would print as padding")

    setup = fill(case, "setup", {"sample": N, "population": pop})
    stem = (f"{setup} The {many} were chosen in four rounds. The table shows how many were chosen in each round, "
            f"sorted by whether they {case.text['trait']} (Yes) or not (No). In which round is the number of {many} "
            f"in the {lab} column closest to {fw} of the total number of {many} in the {lab} column?")
    table = [["Round", "Yes", "No", "Total"]]
    for lab_r, r in zip(rows, cells):
        table.append([lab_r] + [f"{v:,}" for v in r] + [f"{sum(r):,}"])
    table.append(["Total"] + [f"{sum(r[j] for r in cells):,}" for j in range(2)] + [f"{N:,}"])
    P = {"kind": "prob_nearest_row_alt3", "rows": rows, "cells": [list(r) for r in cells], "cj": cj,
         "frac": [frac.numerator, frac.denominator], "case": case.id}
    tv = f"{target.numerator:,}" if target.denominator == 1 else f"{float(target):.2f}".rstrip("0").rstrip(".")
    gv = f"{gaps[0].numerator:,}" if gaps[0].denominator == 1 else f"{float(gaps[0]):.2f}".rstrip("0").rstrip(".")
    rationale = (f"{fw.capitalize()} of the {col_total:,} {many} in the {lab} column is {tv}. {rows[key_i]} has "
                 f"{colv[key_i]:,}, which is {gv} away from that, and every other round is further.")
    # the options are the round labels in the table's own order, as the official item lists its rows; the key's
    # letter is then the key's round, which the cells spread evenly (each round the key 23% to 27% of seeds 0 to 999)
    choices = list(rows)
    why = [reasons.get(i, "") for i in range(ROUNDS)]
    letter = "ABCD"[key_i]
    return Item(name, "two-way table", tier, seed, tidy(stem), "mcq", PVal(0, "0"), letter, tidy(rationale),
                choices, why, list(choices), table=table, params=P)
