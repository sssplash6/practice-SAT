"""Scenario-driven siblings, wave 3 of task 3, group W3g (spec/meeting-2026-12-07/scenarios/WAVE3.md).

Each keeps its parent's mathematics, difficulty label, format and named wrong answers, and takes its situation from
the shared scenario library (satbank/scenarios, structure `survey`, wave s1), one case per seed, as
satbank/topics/linear_equations_in_two_variables/families/scenario.py does.

  sstat.count_interval_alt1   k of the n units in a random sample have the trait, and the percent of the population
                              with it is estimated with a margin of error: which conclusion? (medium MCQ). Parent:
                              depth.py `count_interval`; its eight named statements, chosen the same way (the
                              interval and the complement's interval always print), each judged by
                              `study.supported` against the study the page describes.
  sstat.count_claim_alt2      k of the n units in a random sample have the trait: is the scaled-up count an estimate
                              or a certainty? (medium MCQ). Parent: interpret.py `count_claim`; its four sentences
                              (best estimate or certainty, right count or the population divided by k).
  sstat.scale_two_way_alt2    a two-way table of the sample (the round each unit was chosen in, by whether it has
                              the trait), scaled to the population (medium grid-in). Parent: estimate.py
                              `scale_two_way`; its three named typed slips.

A survey case gives a random sample from a stated population and one trait, a plural verb phrase in any tense
("support building the skate park", "were delivered late"). So no sentence here puts a verb or a modal in front of
the trait: the count sentences put the number last ("... is 240.", "... must be exactly 240."), and a relative clause
("residents who support ...") carries the trait. The relative pronoun is "who" for people and "that" otherwise; a
member word this file does not know as a person gets "that", which reads correctly for both.

Every case is picked with `pick(rng, "survey", upto=WAVE, where=...)`; the narrowing reads case fields only. Every
number comes from the case's own ranges (sample, population, share); params carry `case` and every number the
audit needs, and the audit never reads the case.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....scenarios import draw, fill, pick, units
from ..study import Band, Claim, Only, Outside, Study, supported
from ..values import Num, dec, grid, snap, unambiguous
from .depth import _draw_counts, _pc, _d

__all__ = ["count_interval_alt1", "count_claim_alt2", "scale_two_way_alt2", "PEOPLE"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped

# member words that name people, so a relative clause takes "who"; any other word takes "that"
PEOPLE = frozenset({
    "adult", "bowler", "camper", "card holder", "client", "concertgoer", "customer", "donor", "driver",
    "employee", "finisher", "guest", "learner", "meal plan holder", "member", "passenger", "patient",
    "pass holder", "permit holder", "player", "resident", "rider", "shopper", "student", "subscriber",
    "swimmer", "ticket buyer", "traveler", "user", "visitor", "worker", "voter", "parent", "teacher",
    "volunteer", "attendee", "commuter", "fan", "homeowner", "tenant", "athlete", "nurse", "doctor",
    "runner", "cyclist", "hiker", "angler", "borrower", "buyer", "owner", "renter", "viewer", "reader",
    "listener", "caller", "diner", "spectator", "participant", "respondent", "child", "person", "farmer",
})


def _n(v) -> str:
    return units.number(v)


def _who(case) -> str:
    return "who" if case.text["member_one"] in PEOPLE else "that"


def _plain_trait(case) -> bool:
    """A trait with no word the count sentences read as a modality ("must", "exactly") and no digit, so the last
    number of a sentence is always the count it states."""
    t = case.text["trait"].lower().split()
    return not ({"must", "exactly", "certainly"} & set(t)) and not any(ch.isdigit() for ch in case.text["trait"])


def _case(rng, case_id):
    return pick(rng, "survey", upto=WAVE, where=lambda c: _plain_trait(c) and (case_id is None or c.id == case_id))


def _whole_share(rng, case, tries: int = 30):
    """(N, n, share, k): a population, a sample and a whole-percent share whose count k = n share / 100 is a
    whole number, all from the case's own ranges."""
    for _ in range(tries):
        N = int(draw(rng, case, "population"))
        n = int(draw(rng, case, "sample"))
        share = draw(rng, case, "share")
        k = Q(n) * share / 100
        if k.denominator == 1 and 2 <= k < n < N:
            return N, n, share, int(k)
    raise ItemError("no whole count of the sample in this case's ranges")


# ======================================================== sstat.count_interval_alt1

def count_interval_alt1(rng: random.Random, seed: int, *, case_id=None, population=None, n=None, k=None,
                        m=None, options=None) -> Item:
    """k of n in a random sample and a margin of error, in a scenario-library situation: which conclusion?"""
    case = _case(rng, case_id)
    if n is None or k is None:
        N, n, _, k = _whole_share(rng, case)
    else:
        N = int(population) if population is not None else int(draw(rng, case, "population"))
    if population is not None:
        N = int(population)
    if not int(n) < N:
        raise ItemError("the sample must be smaller than the population")
    n, k, p, m = _draw_counts(rng, None, n, k, m)
    lo, hi = p - m, p + m
    # the page states the population's size; a count sentence is judged against it, and still never holds,
    # since the count printed is the sample's own count plus or minus the margin
    st = Study("percent", p, m, n=n, random=True, size=N)
    many, trait, who = case.text["member_many"], case.text["trait"], _who(case)
    S = f"the percent of all {_n(N)} {many} {who} {trait}"
    count_np = f"the number of the {_n(N)} {many} {who} {trait}"
    Cap = S[0].upper() + S[1:]
    cl, ch = 100 - p - m, 100 - p + m
    built = {
        "interval": (f"Plausible values of {S} are between {_pc(lo)} and {_pc(hi)}.",
                     Claim("parameter", "frame", "plausible", Band(lo, hi)), ""),
        "half_margin": (f"Plausible values of {S} are between {_pc(p - m / 2)} and {_pc(p + m / 2)}.",
                        Claim("parameter", "frame", "plausible", Band(p - m / 2, p + m / 2)),
                        "read the margin of error as the width of the whole interval and split it between the "
                        "two sides"),
        "complement": (f"Plausible values of {S} are between {_pc(cl)} and {_pc(ch)}.",
                       Claim("parameter", "frame", "plausible", Band(cl, ch)),
                       "built the interval around the percent of the sample without the trait instead of the percent with it"),
        "point_exact": (f"{Cap} is exactly {_pc(p)}.",
                        Claim("parameter", "frame", "certain", Only(p)),
                        "read the sample percent as the exact population percent, which no single sample can "
                        "settle"),
        "count_band": (f"Plausible values of {count_np} are between {k - int(m):,} and {k + int(m):,}.",
                       Claim("count", "frame", "plausible", Band(Q(k) - m, Q(k) + m)),
                       "applied the margin of error to the count in the sample instead of to the percent"),
        "plausible_above": (f"It is plausible that {S} is greater than {_pc(hi)}.",
                            Claim("parameter", "frame", "plausible", Band(hi, None)),
                            "offered values above the interval as plausible, though the margin of error is where "
                            "the plausible values stop"),
        "plausible_below": (f"It is plausible that {S} is less than {_pc(lo)}.",
                            Claim("parameter", "frame", "plausible", Band(None, lo)),
                            "offered values below the interval as plausible, though the margin of error is where "
                            "the plausible values stop"),
        "outside": (f"{Cap} is less than {_pc(lo)} or greater than {_pc(hi)}.",
                    Claim("parameter", "frame", "plausible", Outside(lo, hi)),
                    "turned the interval inside out and ruled out exactly the values the margin of error makes "
                    "plausible"),
    }
    if options is None:
        others = sorted(nm for nm in built if nm not in ("interval", "complement"))
        rng.shuffle(others)
        options = ["interval", "complement"] + others[:2]
    specs = list(options)
    if len(specs) != 4 or len(set(specs)) != 4 or any(s not in built for s in specs):
        raise ItemError("an item prints four different named statements")
    good = [s for s in specs if supported(st, built[s][1])]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the four printed statements are supported by this study")
    key = good[0]
    wrong = [Mis(built[s][2], built[s][0]) for s in specs if s != key]
    choices, reasons, letter = assemble_text(built[key][0], wrong, rng)
    if len(set(choices)) != 4:
        raise ItemError("two options print the same sentence")
    setup = fill(case, "setup", {"sample": n, "population": N})
    stem = (f"{setup} Of these {_n(n)} {many}, {_n(k)} {trait}. These results were used to estimate {S}, with an "
            f"associated margin of error of {_d(m)}%. Which of the following is the most appropriate conclusion?")
    why = (f"The sample percent is {k:,} out of {n:,}, which is {_pc(p)}. With a margin of error of {_pc(m)}, "
           f"plausible values of {S} run from {_pc(lo)} to {_pc(hi)}.")
    P = dict(kind="sstat.count_interval_alt1", case=case.id, N=N, n=n, k=k, margin=str(m), pct_np=S,
             count_np=count_np, texts=list(choices), specs=specs)
    return Item("sstat.count_interval_alt1", "sample statistics and margin of error", "medium", seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)


# ========================================================== sstat.count_claim_alt2

WHY_CLAIM = {
    "best_wrong": "divided the population by the number of {members} in the sample with the trait instead of "
                  "scaling by the share of the sample that had it",
    "must_right": "read a scaled-up estimate as a count the sample makes certain, when one sample only estimates it",
    "must_wrong": "divided instead of scaling, and then read the result as a count the sample makes certain",
}


def count_claim_alt2(rng: random.Random, seed: int, *, case_id=None, population=None, n=None, k=None,
                     options=None) -> Item:
    """A scaled-up count from a random sample, as an estimate or as a certainty, in a scenario-library situation."""
    case = _case(rng, case_id)
    if n is None or k is None:
        N, n, _, k = _whole_share(rng, case)
    else:
        n, k = int(n), int(k)
        N = int(draw(rng, case, "population"))
    if population is not None:
        N = int(population)
    if not 5 <= k < n < N:
        raise ItemError("the sample is a proper part of the population, and the count a plural part of it")
    right = Q(N * k, n)
    if right.denominator != 1:
        raise ItemError("the scaled-up count has to be a whole number of units")
    other = Q(N, k)
    if other.denominator != 1 or other == right:
        raise ItemError("the divided-instead-of-multiplied slip is not a whole number")
    many, trait, who = case.text["member_many"], case.text["trait"], _who(case)
    group = f"the number of the {_n(N)} {many} {who} {trait}"
    st = Study("proportion", Q(k, n), None, n=n, random=True, size=N)

    def sentence(v, certain):
        if certain:
            text = f"{group[0].upper() + group[1:]} must be exactly {_n(v)}."
        else:
            text = f"The best estimate for {group} is {_n(v)}."
        return text, Claim("count", "frame", "certain" if certain else "approximate", Only(Q(v)))

    specs = list(options) if options is not None else ["best_right", "best_wrong", "must_right", "must_wrong"]
    if len(specs) != 4 or len(set(specs)) != 4:
        raise ItemError("this template prints its four sentences once each")
    vals = {"right": right, "wrong": other}
    printed = []
    for spec in specs:
        head, _, which = spec.partition("_")
        if head not in ("best", "must") or which not in vals:
            raise ItemError(f"no count sentence named {spec!r}")
        text, claim = sentence(vals[which], head == "must")
        printed.append((spec, text, claim, WHY_CLAIM.get(spec, "").format(members=many)))
    if len({t for _, t, _, _ in printed}) != 4:
        raise ItemError("two of the four count sentences print the same")
    good = [x for x in printed if supported(st, x[2])]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the printed statements are supported")
    key = good[0]
    wrong = [Mis(w, t) for s, t, _, w in printed if s != key[0]]
    choices, reasons, letter = assemble_text(key[1], wrong, rng)
    setup = fill(case, "setup", {"sample": n, "population": N})
    stem = (f"{setup} Of these {_n(n)} {many}, {_n(k)} {trait}. Which of the following is the most appropriate "
            f"conclusion about the {_n(N)} {many}?")
    why = (f"The sample is {k:,} of {n:,}, so the best estimate for the population of {N:,} is {int(right):,}. One "
           f"sample estimates that count; it cannot make it certain.")
    P = dict(kind="sstat.count_claim_alt2", case=case.id, n=n, k=k, size=N, estimate=str(Q(k, n)),
             texts=list(choices), specs=list(specs))
    return Item("sstat.count_claim_alt2", "sample statistics and margin of error", "medium", seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)


# ========================================================= sstat.scale_two_way_alt2

def _rounds(rng, n: int, share: Q) -> list[list[int]]:
    """The sample split into two rounds of choosing, each row [with the trait, without it]; round sizes in whole
    tens where the sample allows, neither under a quarter of the sample."""
    unit = 10 if n % 10 == 0 else 5 if n % 5 == 0 else 1
    m = n // unit
    if m < 8:
        raise ItemError("the sample is too small to split into two rounds")
    cut = rng.randrange((m + 3) // 4, m - (m + 3) // 4 + 1)
    sizes = [cut * unit, n - cut * unit]
    rows = []
    for s in sizes:
        jit = max(1, s // 25)
        y = round(Q(s) * share / 100) + rng.randint(-jit, jit)
        if not 1 <= y <= s - 1:
            raise ItemError("a round has every member, or none, with the trait")
        rows.append([y, s - y])
    return rows


def scale_two_way_alt2(rng: random.Random, seed: int, *, case_id=None, population=None, counts=None) -> Item:
    """A two-way table of a random sample, scaled to the population, in a scenario-library situation."""
    case = _case(rng, case_id)
    N = int(population) if population is not None else int(draw(rng, case, "population"))
    if counts is None:
        n = int(draw(rng, case, "sample"))
        share = draw(rng, case, "share")
        counts = _rounds(rng, n, share)
    counts = [[int(c) for c in row] for row in counts]
    n = sum(sum(r) for r in counts)
    col = sum(r[0] for r in counts)
    if not 0 < col < n:
        raise ItemError("the column has to be a proper part of the sample")
    r = case.roles["share"]
    if not Q(str(r.lo)) <= Q(100 * col, n) <= Q(str(r.hi)):
        raise ItemError("the sample's share with the trait left the case's believable range")
    if N <= n:
        raise ItemError("the population is larger than the sample")
    exact = Q(N * col, n)
    key = unambiguous(exact, 1)
    if len(grid(key)) > 5:
        raise ItemError("the estimate does not fit the grid")
    # a scaled count that is not whole is asked for rounded, in the SAT's own words, so 269.09 typed for 269 is
    # wrong by the stem and not by a convention the page never stated
    rounded = "" if exact.denominator == 1 else " (Round your answer to the nearest whole number.)"
    many, trait, who = case.text["member_many"], case.text["trait"], _who(case)
    table = [["", "Yes", "No"]] + [[f"Round {i + 1}"] + [f"{c:,}" for c in row] for i, row in enumerate(counts)]
    setup = fill(case, "setup", {"sample": n, "population": N})
    stem = (f"{setup} The {many} were chosen in two rounds. The table shows how many were chosen in each round, "
            f"sorted by whether they {trait} (Yes) or not (No). Based on the table, what is the best estimate of the "
            f"number of the {_n(N)} {many} {who} {trait}?{rounded}")
    why = f"{col:,} of the {n:,} in the sample answered yes, and {col:,}/{n:,} of {N:,} is {dec(key, 0)}."
    P = dict(kind="sstat.scale_two_way_alt2", case=case.id, N=N, counts=counts, focus=0)
    return Item("sstat.scale_two_way_alt2", "sample statistics and margin of error", "medium", seed, stem, "spr",
                Num(key), grid(key), why, table=table, params=P,
                spr_mistakes=gridin_mistakes(Num(key), [
                    Mis("reported the count in the sample instead of scaling to the population", Num(col)),
                    Mis("scaled the other response column instead of the asked-for column",
                        Num(snap(Q(N * (n - col), n), 1))),
                    Mis("scaled only the population outside the sample", Num(snap(Q((N - n) * col, n), 1))),
                ]))
