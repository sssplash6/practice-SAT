"""`esc.sampling_method_supply_alt2`: the corrected sibling of
`esc.sampling_method_supply_alt1` (meeting 2026-12-07, task 5).

The parent's question, studies, stems and tiers, word for word: which way of
choosing about n members of a population split into parts of very different
sizes is least likely to produce selection bias. Its trouble was the options.
At easy the key was the only one that said "all" (the list of all members);
at medium it was the only one that said how the sample is shared out, and so
the longest option by 50 characters or more. A student could pick it without
knowing what a fair sample is.

Here the wrong answers are the same named misconceptions, written so that the
words the key used to own are shared:

* easy: the key draws at random from the list of everyone. The wrong answers
  are three of: replies from whoever chose to answer, whoever was at hand, a
  random draw from the list of one part (the largest), and a random draw from
  a list of everyone who did something that bears on the question. Two of
  those last are random draws from a list of all of some group, so "random",
  "list" and "all" no longer point at the key.
* medium: the key draws at random from each part in proportion to its size.
  One wrong answer always shares out the sample the same way but lets whoever
  is at hand fill it (a quota sample), so the proportional wording is no
  longer the key's alone; the other two are two of: equal counts from parts
  of different sizes, one part alone, whoever replies.

The key is the method that gives every member of the population a route into
the sample at its fair weight, and `audit.py` and `option_check.py` decide it
from the printed methods without being told.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .supply_alt import POLLS

__all__ = ["sampling_method_alt2", "MORE"]

# The mistake a student makes by choosing each biased method ("you ...").
WHY = {
    "voluntary": "trusted replies from people who chose to answer, although they "
                 "can differ from those who did not",
    "convenience": "trusted whoever was at hand in one place to stand for the whole "
                   "population",
    "subgroup": "let one part of the population stand for all of it, although no "
                "one from the other parts could be chosen",
    "partial_list": "chose at random, but from a list that covers only part of the "
                    "population",
    "unequal_strata": "took the same number from each part, although the parts "
                      "differ in size, so the small parts count too much",
    "quota_convenience": "kept each part at its share, but let whoever was at hand "
                         "fill each share instead of choosing at random",
}

# Per study: one part's full list (subgroup), a list of everyone who did
# something that bears on the question (partial_list), and the quota sample
# filled by whoever is at hand (quota_convenience). The rest is the parent's.
MORE: dict[str, dict] = {
    "library": dict(
        subgroup="Randomly select {n} cardholders from the list of all cardholders "
                 "of the largest branch.",
        partial_list="Randomly select {n} cardholders from a list of all the "
                     "cardholders who borrowed an e-book last month.",
        quota_convenience="From each branch, survey the first cardholders who walk "
                          "in on a Saturday, with the number from each branch in "
                          "proportion to its share of all the library’s "
                          "cardholders, for {n} in all."),
    "flu_shot": dict(
        subgroup="Randomly select {n} adults from the list of all adult residents "
                 "of the largest town.",
        partial_list="Randomly select {n} adults from a list of all the adults who "
                     "visited a county clinic last year.",
        quota_convenience="From each town, survey the first adults who walk into a "
                          "pharmacy, with the number from each town in proportion "
                          "to its share of all the county’s adults, for {n} in "
                          "all."),
    "parents": dict(
        subgroup="Randomly select {n} parents from the list of all parents at the "
                 "largest school.",
        partial_list="Randomly select {n} parents from a list of all the parents "
                     "who came to last year’s open house.",
        quota_convenience="From each school, survey the first parents who arrive at "
                          "a school concert, with the number from each school in "
                          "proportion to its share of all the district’s parents, "
                          "for {n} in all."),
    "workweek": dict(
        subgroup="Randomly select {n} employees from the list of all employees at "
                 "the largest office.",
        partial_list="Randomly select {n} employees from a list of all the "
                     "employees who already work from home one day a week.",
        quota_convenience="From each office, survey the first employees who arrive "
                          "on Monday, with the number from each office in "
                          "proportion to its share of all the company’s employees, "
                          "for {n} in all."),
    "coop": dict(
        subgroup="Randomly select {n} members from the list of all members in the "
                 "largest county.",
        partial_list="Randomly select {n} members from a list of all the members "
                     "who planted soybeans this year.",
        quota_convenience="From each county, ask the first members who stop by the "
                          "cooperative’s office, with the number from each county "
                          "in proportion to its share of all the cooperative’s "
                          "members, for {n} in all."),
    "museum": dict(
        subgroup="Randomly select {n} members from the list of all members at the "
                 "highest level.",
        partial_list="Randomly select {n} members from a list of all the members "
                     "who came to an exhibit opening this year.",
        quota_convenience="From each level, survey the first members who arrive at "
                          "the next evening lecture, with the number from each "
                          "level in proportion to its share of all the museum’s "
                          "members, for {n} in all."),
    "league": dict(
        subgroup="Randomly select {n} players from the list of all players in the "
                 "oldest division.",
        partial_list="Randomly select {n} players from a list of all the players "
                     "who play in the league’s Sunday games.",
        quota_convenience="From each division, survey the first players who arrive "
                          "at the fields one Saturday, with the number from each "
                          "division in proportion to its share of all the league’s "
                          "players, for {n} in all."),
    "airline": dict(
        subgroup="Randomly select {n} members from the list of all members at the "
                 "top level.",
        partial_list="Randomly select {n} members from a list of all the members "
                     "who flew with the airline last month.",
        quota_convenience="From each level, survey members waiting at one gate of "
                          "the airline’s busiest airport, with the number from each "
                          "level in proportion to its share of all the program’s "
                          "members, for {n} in all."),
    "utility": dict(
        subgroup="Randomly select {n} customers from the list of all customers in "
                 "the largest service area.",
        partial_list="Randomly select {n} customers from a list of all the "
                     "customers who pay their bills online.",
        quota_convenience="From each service area, survey the first customers who "
                          "visit the company’s office downtown, with the number "
                          "from each service area in proportion to its share of "
                          "all the company’s customers, for {n} in all."),
}
assert set(MORE) == set(POLLS)

EASY_WRONG = ("voluntary", "convenience", "subgroup", "partial_list")
MEDIUM_WRONG = ("unequal_strata", "subgroup", "voluntary")


def _text(ctx: str, tag: str) -> str:
    if tag in MORE[ctx]:
        return MORE[ctx][tag]
    if tag == "unequal_strata":
        # the parent's sentence, with the total said, as the key says it
        return POLLS[ctx][tag].replace(", although", ", for {n} in all, although")
    return POLLS[ctx][tag]


def sampling_method_alt2(rng: random.Random, seed: int, *, ctx=None) -> Item:
    """Which way of choosing the sample gives the whole population a fair route in."""
    tier = "easy" if seed % 2 == 0 else "medium"
    ctx = ctx if ctx is not None else rng.choice(sorted(POLLS))
    d = POLLS[ctx]
    k = rng.randint(*d["k"])
    lo, hi = d["nrange"]
    n = rng.randrange(lo, hi + 1, d["nstep"])
    if n % k:
        raise ItemError("the sample does not split evenly over the parts")
    at = dict(n=n, k=k, per=n // k)
    if tier == "easy":
        tags = ["random_population"] + rng.sample(EASY_WRONG, 3)
    else:
        tags = (["stratified_population", "quota_convenience"]
                + rng.sample(MEDIUM_WRONG, 2))
    options = [(tag, _text(ctx, tag).format(**at)) for tag in tags]
    key_text = options[0][1]
    choices, reasons, letter = assemble_text(
        key_text, [Mis(WHY[tag], text) for tag, text in options[1:]], rng)
    why = ("Every member of the target population needs a route into the sample, "
           + ("so the sample should be drawn at random from a list of everyone. "
              if tier == "easy" else
              "each part must keep its share of the population, and the members "
              "from each part must be chosen at random. ")
           + key_text)
    return Item(
        "esc.sampling_method_supply_alt2", "representative samples", tier, seed,
        d["stem"].format(**at), "mcq", E(0), letter, why, choices, reasons,
        params={"kind": "esc_supply_method_alt2", "methods": tags,
                "whole": d["whole"], "texts": choices},
    )
