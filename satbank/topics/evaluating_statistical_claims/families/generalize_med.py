"""`esc.generalize_med1`: the medium tier of `esc.generalize`, modelled on item 2.2.

Item 2.2 is the medium shape of the scope question. A survey draws its sample
at random from one group in one place (history professors at the California
State Universities), and the four options are that group and the three ways
to stretch it: drop the trait, widen the place, or both. There is no sample
size among the options, no convenience sample and no random assignment: one
translation, from the sampling sentence to the population it names.

The mathematics is the parent's exactly: a result reaches the population the
units were randomly selected from, and the key is the unique largest licensed
population (`scope._candidates` and `scope._largest`, imported and unchanged).
The parent's catalogue (`world.SCOPES`) is left alone because the parent draws
from it with `rng.choice`; these studies live in `GEN_MED`.

What the medium shape adds to the parent's wrong answers:

* a sibling trait (soccer coaches when swim coaches were sampled), a group
  the sample was never drawn from, at the sampled place or a wider one;
* a frame with no trait at all (any coach at the county's high schools), so a
  narrower group that the sample does speak for is a wrong answer too.

`_why_med` names those mistakes; it is the parent's `_why` with the two new
cases told apart, copied rather than edited.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..world import (Dim, Scope, Val, canon, descends, option_phrase, plainest,
                     unit_phrase)
from .scope import _candidates, _largest

__all__ = ["generalize_med1", "GEN_MED"]

GEN_MED: dict[str, Scope] = {}


def _add(sc: Scope) -> Scope:
    GEN_MED[sc.key] = sc
    return sc


def _trait(name: str, a: tuple[str, str], b: tuple[str, str]) -> Dim:
    """A trait with two sibling values and the value with no trait at all."""
    return Dim(name, "pre", {a[0]: Val("any", a[1]), b[0]: Val("any", b[1]),
                             "any": Val(None, "")})


def _place(narrow: tuple[str, str], wide: tuple[str, str]) -> Dim:
    """The place sampled (option fragment, stem phrase) and the wider place."""
    return Dim("place", "place", {"narrow": Val("wide", *narrow),
                                  "wide": Val(None, *wide)})


# Each study samples at random from the narrow place; the wide place is only
# ever printed in an option. Its stem phrase is never printed, so it is a
# phrase no stem contains.

_add(Scope(
    key="med_coaches",
    unit="coaches", article="All ",
    dims=(_trait("sport", ("soccer", "soccer "), ("swim", "swim ")),
          _place((" at the high schools in the county",
                  "the high schools in a certain county"),
                 (" at the high schools in the state",
                  "every high school across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "A state athletic association wanted to know how many hours "
                    "per week high school teams practice. It surveyed {n} {pop} "
                    "selected at random from {frm}."},
    ask="survey", frame={"sport": "soccer", "place": "narrow"},
    nrange=(40, 120), nstep=10))

_add(Scope(
    key="med_farmers",
    unit="farmers", article="All ",
    dims=(_trait("crop", ("dairy", "dairy "), ("wheat", "wheat ")),
          _place((" in the county", "those registered in a certain county"),
                 (" in the state", "every farm across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "An agricultural extension office selected {n} {pop} at random "
                    "from {frm} and asked each one how much water the farm used "
                    "during the summer."},
    ask="survey", frame={"crop": "dairy", "place": "narrow"},
    nrange=(50, 150), nstep=10))

_add(Scope(
    key="med_trees", pronoun="that",
    unit="trees", article="All ",
    dims=(_trait("species", ("oak", "oak "), ("maple", "maple ")),
          _place((" in the national park", "a certain national park"),
                 (" in the state", "every forest across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "To study how quickly trees grow, a forester measured the trunk "
                    "widths of {n} {pop} selected at random from {frm}. Each tree "
                    "was measured again one year later."},
    ask="study", frame={"species": "oak", "place": "narrow"},
    nrange=(30, 90), nstep=5))

_add(Scope(
    key="med_teachers",
    unit="teachers", article="All ",
    dims=(_trait("subject", ("math", "mathematics "), ("science", "science ")),
          _place((" in the school district", "a large school district"),
                 (" in the state", "every school district across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "A researcher studying class sizes chose a random sample of {n} "
                    "{pop} from {frm}. Each teacher reported the number of students "
                    "in their largest class."},
    ask="survey", frame={"subject": "math", "place": "narrow"},
    nrange=(40, 100), nstep=10))

_add(Scope(
    key="med_drivers",
    unit="drivers", article="All ",
    # with no vehicle named the group is professional drivers, not anyone who
    # drives in the city, so that value prints "professional"
    dims=(Dim("vehicle", "pre", {"bus": Val("any", "bus "), "taxi": Val("any", "taxi "),
                                 "any": Val(None, "professional ")}),
          _place((" in the city", "a certain city"),
                 (" in the country", "every city across the whole country"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "How many hours do people who drive for a living spend behind "
                    "the wheel on a typical day? To find out, a transportation "
                    "researcher randomly selected {n} {pop} working in {frm}."},
    ask="survey", frame={"vehicle": "bus", "place": "narrow"},
    nrange=(60, 180), nstep=20))

_add(Scope(
    key="med_museums", pronoun="that",
    unit="museums", article="All ",
    dims=(_trait("collection", ("art", "art "), ("science", "science ")),
          _place((" in the state", "the museums in a certain state"),
                 (" in the United States", "every museum across the whole country"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "Researchers recorded the number of visitors in one year at "
                    "each of {n} {pop} selected at random from {frm}."},
    ask="study", frame={"collection": "art", "place": "narrow"},
    nrange=(20, 60), nstep=5))

_add(Scope(
    key="med_restaurants", pronoun="that",
    unit="restaurants", article="All ",
    dims=(_trait("ownership", ("family", "family-owned "), ("chain", "chain ")),
          _place((" in the county", "those operating in a certain county"),
                 (" in the state", "every restaurant across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "An economic development office randomly selected {n} {pop} "
                    "from {frm}, and the manager of each one reported how many "
                    "workers the restaurant had hired in the past year."},
    ask="survey", frame={"ownership": "family", "place": "narrow"},
    nrange=(30, 90), nstep=5))

_add(Scope(
    key="med_students",
    unit="students", article="All ",
    dims=(_trait("major", ("engineering", "engineering "), ("nursing", "nursing ")),
          _place((" at the university", "a large public university"),
                 (" at all universities in the state",
                  "every university across the whole state"))),
    order=("pre", "unit", "post", "place"),
    draw={"random": "As part of a study of student loans, {n} {pop} were selected "
                    "at random from {frm} and asked how much they had borrowed to "
                    "pay for college."},
    ask="study", frame={"major": "engineering", "place": "narrow"},
    nrange=(80, 200), nstep=20))


# The question sentence, in three forms; {kind} is "survey" or "study".
ASKS = (
    "What is the largest population to which the results of the {kind} can be "
    "generalized?",
    "Which of the following is the largest population to which the results of the "
    "{kind} can be applied?",
    "Based on the design of the {kind}, what is the largest group to which its "
    "results can be generalized?",
)


def _relation(dim: Dim, cand: str, frame: str) -> str:
    """How one dimension of an option sits against the frame's value."""
    if cand == frame:
        return "same"
    if descends(dim, frame, cand):
        return "wider"
    if descends(dim, cand, frame):
        return "narrower"
    return "apart"


def _why_med(sc: Scope, cand: dict, frame: dict) -> str:
    """The mistake a student makes by choosing this population."""
    cs, cf = canon(sc, cand["spec"]), canon(sc, frame)
    rel = {d.slot: _relation(d, cs[d.name], cf[d.name]) for d in sc.dims}
    trait, place = rel["pre"], rel["place"]
    if place == "wider" and trait == "wider":
        return ("generalized past the sampling frame twice over, to a wider group in "
                "a wider place than the one sampled")
    if place == "wider" and trait == "narrower":
        return ("narrowed the group the sample was drawn from, and then generalized "
                "past the place it was drawn from")
    if place == "wider" and trait == "apart":
        return ("applied the result to a group the sample was never drawn from, in "
                "a wider place than the one sampled")
    if place == "wider":
        return ("generalized past the sampling frame: the units were drawn from one "
                "place, so the result stops there")
    if trait == "apart":
        return ("applied the result to a group the sample was never drawn from, "
                "rather than to the group it was drawn from")
    if trait == "wider":
        return ("dropped the trait the units were selected on and generalized to the "
                "whole group")
    if trait == "narrower":
        return ("named a population the sample can speak for, but not the largest "
                "one it can speak for")
    raise ItemError("this option is the sampling frame itself")


def generalize_med1(rng: random.Random, seed: int, *, ctx=None, n=None, frame=None,
                    ask=None, wrongs=None, tier="medium") -> Item:
    """The largest population a random sample's results reach (item 2.2's shape)."""
    sc = GEN_MED[ctx] if ctx is not None else GEN_MED[rng.choice(sorted(GEN_MED))]
    trait = next(d for d in sc.dims if d.slot == "pre")
    if frame is None:
        values = list(trait.values)                 # two siblings, then "any"
        frame = {trait.name: values[rng.choice((0, 0, 1, 1, 2))], "place": "narrow"}
    frame = dict(frame)
    if set(frame) != {d.name for d in sc.dims}:
        raise ItemError("a frame names one value for every dimension")
    lo, hi = sc.nrange
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, sc.nstep)
    ask = ASKS[rng.randrange(len(ASKS)) if ask is None else int(ask)]

    pop = unit_phrase(sc, plainest(sc, frame))
    stem = (sc.draw["random"].format(n=n, pop=pop,
                                     frm=sc.dim("place").values[frame["place"]].stem)
            + " " + ask.format(kind=sc.ask))

    cand = _candidates(sc, n, {})
    key = _largest(sc, list(cand.values()), frame, True)
    if key is None:
        raise ItemError("no single largest population among the printed ones")
    key_id = next(k for k, v in cand.items() if v is key)
    if wrongs is None:
        # three different mistakes, and at most one option about a group the
        # sample was never drawn from (two of those would answer each other)
        pool = [k for k in cand if k != key_id]
        rng.shuffle(pool)
        picked, said, apart = [], set(), 0
        for w in pool:
            why = _why_med(sc, cand[w], frame)
            far = "never drawn from" in why
            if why in said or (far and apart):
                continue
            picked.append(w)
            said.add(why)
            apart += far
        picked = picked[:3]
    else:
        for w in wrongs:
            if w not in cand:
                raise ItemError(f"{sc.key} cannot print the option {w!r}")
            if w == key_id:
                raise ItemError(f"{w!r} is the population this study licenses; "
                                "it cannot be printed as a wrong answer")
        picked = list(wrongs)
    if len(picked) != 3:
        raise ItemError("need exactly three wrong populations")

    wrong = [Mis(_why_med(sc, cand[w], frame), cand[w]["text"]) for w in picked]
    choices, reasons, letter = assemble_text(key["text"], wrong, rng)
    if len(set(choices)) != 4:
        raise ItemError("two options name the same population")

    frame_text = option_phrase(sc, plainest(sc, frame))
    frame_text = frame_text[0].lower() + frame_text[1:]
    why = (f"The {sc.unit} were selected at random from {frame_text}, so the results "
           f"reach that population and no wider one.")
    P = dict(kind="esc.generalize_med1", scope=sc.key, n=n, method="random",
             frame=dict(frame), texts=list(choices), extra={})
    return Item("esc.generalize_med1", "evaluating a statistical claim", tier, seed,
                stem, "mcq", E(0), letter, why, choices, reasons, list(choices),
                params=P)
