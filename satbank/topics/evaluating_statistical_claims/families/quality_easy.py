"""Easy siblings of `esc.sample_quality`, modelled on official item 1.1.

Item 1.1 is the easy shape of this topic: a group wants the opinion of a whole
population, asks only some part of it, and the question is "Which of the
following is true about the survey?" One step decides it: the sample was not
drawn at random from the population the question is about, so it does not
represent that population. The three wrong statements are the ones 1.1
prints: reading the sample's result as the population's, asking for more of
the group already asked, and asking for only the group left out.

* `esc.sample_quality_easy1`: the sample is one subgroup of the population
  (1.1 itself). Some studies draw that subgroup at random, which earns nothing
  for the whole population.
* `esc.sample_quality_easy2`: the sample chose itself (a call-in or online
  poll, comment cards) or was whoever happened to be at one place.

The statements, their misconceptions and the rule that decides them are the
parent's (`method.SAYS`, `method.WHY_METHOD`, `method._verdict`), imported and
never changed. The true statement is one of three ways the parent says the
method is unsound, so the key is not always the same sentence.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .method import SAYS, SOUND, _fill, _verdict

__all__ = ["sample_quality_easy1", "sample_quality_easy2", "EASY_SUBGROUP",
           "EASY_SELF"]

# the parent's three ways to say an unsound method is unsound
UNSOUND = ("biased", "not_random", "random_remedy")
DISTRACT = ("pop_majority", "more_sub", "only_other")

EASY_SUBGROUP: dict[str, dict] = {
    "lunch": dict(
        method="subgroup", study="student council’s survey", poll="survey",
        pop_all="all the students at the school", pop_short="students at the school",
        stance="in favor of a later lunch period",
        sub="students who are on sports teams",
        othersub="students who are not on sports teams",
        draw="The student council at a high school wanted to know whether the "
             "students at the school would like a later lunch period. The council "
             "surveyed {n} students who are on the school’s sports teams. Most of "
             "the students surveyed said they would like a later lunch period.",
        ask="Which of the following is true about the {study}?",
        nrange=(40, 120), nstep=10),
    "bike_lanes": dict(
        method="subgroup", study="transportation office’s survey", poll="survey",
        pop_all="all city residents", pop_short="city residents",
        stance="in favor of the new bicycle lanes",
        sub="residents who ride bicycles", othersub="residents who do not ride "
                                                    "bicycles",
        draw="A city’s transportation office wanted to learn whether city residents "
             "support adding bicycle lanes to Main Street. The office surveyed {n} "
             "residents who ride their bicycles to work. Of those surveyed, {pct}% "
             "supported the new lanes.",
        ask="Which of the following is true about the {study}?",
        nrange=(100, 400), nstep=50),
    "weekend_clinic": dict(
        method="subgroup", study="medical center’s survey", poll="survey",
        pop_all="all the adults in the county", pop_short="adults in the county",
        stance="likely to use a weekend clinic",
        sub="adults who are already patients of the center",
        othersub="adults who are not patients of the center",
        draw="A medical center wanted to know whether the adults in its county "
             "would use a new weekend clinic. It surveyed {n} adults selected at "
             "random from its current patients, and most of the adults surveyed "
             "said they would use the weekend clinic.",
        ask="Which of the following is true about the {study}?",
        nrange=(200, 600), nstep=50),
    "market": dict(
        method="subgroup", study="organizers’ survey", poll="survey",
        pop_all="all the residents of the town", pop_short="residents of the town",
        stance="in favor of later market hours",
        sub="residents who already shop at the market",
        othersub="residents who have never shopped at the market",
        draw="The organizers of a farmers’ market wanted to know whether the "
             "residents of their town would like the market to stay open later. "
             "They surveyed {n} residents who were shopping at the market one "
             "Saturday. Of those surveyed, {pct}% said the market should stay open "
             "later.",
        ask="Which of the following statements about the {study} is true?",
        nrange=(60, 180), nstep=20),
    "ice_rink": dict(
        method="subgroup", study="recreation department’s survey", poll="survey",
        pop_all="all the residents of the town", pop_short="residents of the town",
        stance="willing to pay a fee to use the ice rink",
        sub="residents who play hockey", othersub="residents who do not play hockey",
        draw="A town’s recreation department wanted to find out whether residents "
             "would pay a fee to use a new ice rink. The department surveyed {n} "
             "residents who belong to the local hockey club. Of those surveyed, "
             "{pct}% said they would pay the fee.",
        ask="Which of the following is true about the {study}?",
        nrange=(50, 150), nstep=10),
    "sculpture": dict(
        method="subgroup", study="museum’s survey", poll="survey",
        pop_all="all the residents of the city", pop_short="residents of the city",
        stance="in favor of the sculpture garden",
        sub="residents who are members of the museum",
        othersub="residents who are not members of the museum",
        draw="An art museum wanted to learn whether the people who live in its city "
             "would support a new sculpture garden in the city park. The museum "
             "surveyed {n} people selected at random from its members, and most of "
             "those surveyed supported the garden.",
        ask="Which of the following is true about the {study}?",
        nrange=(100, 500), nstep=50),
    "workweek": dict(
        method="subgroup", study="company’s survey", poll="survey",
        pop_all="all the employees of the company",
        pop_short="employees of the company",
        stance="in favor of a four-day workweek",
        sub="employees from the sales department",
        othersub="employees from outside the sales department",
        draw="A company wanted to measure how all of its employees feel about "
             "switching to a four-day workweek. It surveyed {n} employees who work "
             "in its sales department. Most of the employees surveyed said they "
             "would like the change.",
        ask="Which of the following is true about the {study}?",
        nrange=(40, 160), nstep=20),
    "shuttle": dict(
        method="subgroup", study="park service’s survey", poll="survey",
        pop_all="all the visitors to the park", pop_short="visitors to the park",
        stance="in favor of a shuttle bus",
        sub="visitors who arrived on a tour bus",
        othersub="visitors who arrived by car",
        draw="A national park wanted to know whether its visitors would like a "
             "shuttle bus to replace private cars on the main road. Park staff "
             "surveyed {n} visitors as they stepped off tour buses at the visitor "
             "center. Of those surveyed, {pct}% favored the shuttle bus.",
        ask="Which of the following is true about the {study}?",
        nrange=(100, 300), nstep=25),
}

EASY_SELF: dict[str, dict] = {
    "radio": dict(
        method="self_selected", study="radio poll", poll="poll",
        pop_all="all the residents of the city", pop_short="residents of the city",
        stance="in favor of building the stadium",
        sub="listeners of the station",
        othersub="residents who do not listen to the station",
        draw="A radio host wanted to know whether the residents of the city support "
             "building a new stadium, so the host asked listeners to call the "
             "station with their opinion. Of the {n} listeners who called, {pct}% "
             "said the city should build it.",
        ask="Which of the following is true about the {study}?",
        nrange=(150, 600), nstep=50),
    "calendar": dict(
        method="self_selected", study="district’s online poll", poll="poll",
        pop_all="all the families in the district", pop_short="families in the "
                                                              "district",
        stance="in favor of starting the school year later",
        sub="families who visit the district’s website",
        othersub="families who do not visit the district’s website",
        draw="A school district posted an online poll asking families whether the "
             "school year should start a week later. Of the {n} families who chose "
             "to answer, {pct}% said it should.",
        ask="Which of the following is true about the {study}?",
        nrange=(200, 900), nstep=50),
    "hotel": dict(
        method="self_selected", study="hotel’s comment cards", poll="survey",
        pop_all="all the hotel’s guests", pop_short="the hotel’s guests",
        stance="pleased with their stay",
        sub="guests who return comment cards",
        othersub="guests who do not return comment cards",
        draw="A hotel wanted to know how pleased its guests are with their stays. "
             "It left a comment card in every room, asking guests to rate their "
             "stay. Of the {n} guests who returned a card, {pct}% rated their stay "
             "as excellent.",
        ask="Which of the following is true about the {study}?",
        nrange=(80, 320), nstep=20),
    "coffee_shop": dict(
        method="convenience", study="reporter’s survey", poll="survey",
        pop_all="all the voters in the city", pop_short="voters in the city",
        stance="in favor of the parks tax",
        sub="customers of the coffee shop",
        othersub="voters who never visit the coffee shop",
        draw="To learn how the voters in a city feel about a new tax to pay for "
             "parks, a reporter asked {n} customers at one downtown coffee shop. "
             "Of the customers asked, {pct}% said they support the tax.",
        ask="Which of the following is true about the {study}?",
        nrange=(30, 90), nstep=10),
    "gym": dict(
        method="convenience", study="researcher’s survey", poll="survey",
        pop_all="all the adults in the town", pop_short="adults in the town",
        stance="regular exercisers",
        sub="adults who use the fitness center",
        othersub="adults who never exercise",
        draw="To estimate how many adults in a town exercise at least three times "
             "a week, a researcher surveyed {n} adults as they left the town’s "
             "fitness center. Of those surveyed, {pct}% said they exercise at "
             "least three times a week.",
        ask="Which of the following is true about the {study}?",
        nrange=(40, 120), nstep=10),
    "toll_road": dict(
        method="convenience", study="planner’s survey", poll="survey",
        pop_all="all the residents of the county", pop_short="residents of the "
                                                             "county",
        stance="against the toll road",
        sub="drivers who stop at the gas station",
        othersub="residents who do not drive",
        draw="A planner wanted to know how the residents of a county feel about a "
             "proposed toll road. She surveyed {n} drivers at a gas station next to "
             "the highway, and {pct}% of them said they were against the toll "
             "road.",
        ask="Which of the following is true about the {study}?",
        nrange=(50, 150), nstep=10),
    "concert": dict(
        method="self_selected", study="orchestra’s text poll", poll="poll",
        pop_all="all the orchestra’s season ticket holders",
        pop_short="the orchestra’s season ticket holders",
        stance="in favor of more modern music",
        sub="audience members who send a text vote",
        othersub="season ticket holders who do not send text messages",
        draw="An orchestra wanted to know whether its season ticket holders would "
             "like more modern music next season. During one concert, it invited "
             "audience members to text a vote. Of the {n} audience members who "
             "texted a vote, {pct}% voted yes.",
        ask="Which of the following is true about the {study}?",
        nrange=(100, 400), nstep=20),
}


def _easy(rng, seed, name, book, ctx, n, pct, key) -> Item:
    d = book[ctx] if ctx is not None else book[rng.choice(sorted(book))]
    sound = SOUND[d["method"]]
    if sound:
        raise ItemError("an easy study here is one whose sample is unsound")
    lo, hi = d["nrange"]
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, d["nstep"])
    pct = int(pct) if pct is not None else rng.randrange(60, 90)
    key = key if key is not None else UNSOUND[rng.randrange(len(UNSOUND))]
    if key not in UNSOUND:
        raise ItemError(f"{key!r} is not a statement about an unsound method")
    extra = dict(n=n, pct=pct)
    names = list(DISTRACT) + [key]

    printed, true_ones = [], []
    for nm in names:
        s = SAYS[nm]
        text = _fill(s["text"], d, extra)
        holds = _verdict(nm, sound) if s["method"] else False
        printed.append((nm, text))
        if holds:
            true_ones.append(nm)
    if true_ones != [key]:
        raise ItemError(f"{len(true_ones)} of the four statements are true")
    key_text = next(t for nm, t in printed if nm == key)
    wrong = []
    for nm, text in printed:
        if nm == key:
            continue
        why = SAYS[nm]["why"]
        why = why[sound] if isinstance(why, dict) else why
        wrong.append(Mis(why, text))
    choices, reasons, letter = assemble_text(key_text, wrong, rng)

    how = {"subgroup": "drawn only from one part of the population",
           "convenience": "whoever happened to be in one place",
           "self_selected": "whoever chose to answer"}[d["method"]]
    why = (f"The sample was {how}, not selected at random from {d['pop_all']}, so "
           f"it cannot be trusted to represent {d['pop_all']}. {key_text}")
    stem = _fill(d["draw"], d, extra) + " " + _fill(d["ask"], d, extra)
    P = dict(kind=name, study=[k for k, v in book.items() if v is d][0],
             method=d["method"], n=n, says=names,
             statements=[t for _, t in printed], ask="true_about",
             texts=list(choices))
    return Item(name, "evaluating a statistical claim", "easy", seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)


def sample_quality_easy1(rng: random.Random, seed: int, *, ctx=None, n=None,
                         pct=None, key=None) -> Item:
    """A sample of one subgroup, asked about the whole population (item 1.1)."""
    return _easy(rng, seed, "esc.sample_quality_easy1", EASY_SUBGROUP, ctx, n, pct,
                 key)


def sample_quality_easy2(rng: random.Random, seed: int, *, ctx=None, n=None,
                         pct=None, key=None) -> Item:
    """A sample that chose itself, or whoever was at hand."""
    return _easy(rng, seed, "esc.sample_quality_easy2", EASY_SELF, ctx, n, pct, key)
