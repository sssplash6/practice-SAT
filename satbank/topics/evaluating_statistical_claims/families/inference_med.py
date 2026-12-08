"""`esc.inference_med1`: the medium tier of `esc.inference`.

The parent is item 1.2 (easy): people selected at random from one group react
to something, the stem gives the percentage who answered one way, and the one
inference the survey supports is "Most <the sampled group> will <the majority
response>." The medium items of this topic (2.1, 2.3) ask the same question of
a random sample (what does it establish about the population it came from?)
with one more step between the page and the answer.

Here that step is a translation: the stem reports a count out of the sample
("84 of the 240 passengers said they liked the design"), not a percentage, and
the response it reports is the minority as often as the majority. So a student
has to work out which response the majority gave before the frame rule can
pick the inference, and the "at least" options print the majority's share, a
number the stem never states.

The rules are the parent's and are written again here, not imported: only a
claim about the group the units were drawn from, only in the majority's
direction, and only as strong as "most". The parent's sentences (`QUANT`) and
its six named wrong inferences are kept; the medium shape adds one more, the
right quantifier about the wrong group. The parent's catalogue (`claims.INFER`)
is left alone because the parent draws from it with `rng.choice`; these
surveys live in `INFER_MED`.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .claims import QUANT

__all__ = ["inference_med1", "INFER_MED"]

# Each survey: the sampled group (`frame`), three other groups (a wider one no
# one sampled, a wider one that contains the frame, and the frame's
# complement), the stem with {n}, {k} and {said}, the two responses as the stem
# reports them (`said`) and as an inference states them (`verb`).
INFER_MED: dict[str, dict] = {
    "series": dict(
        unit="subscribers",
        frame="subscribers who finished the first season of the series",
        others=("people who watch television", "subscribers to the streaming service",
                "subscribers who did not finish the first season of the series"),
        draw="A streaming service selected {n} subscribers at random from the "
             "subscribers who finished the first season of a certain series, "
             "showed each of them a preview of the second season, and asked "
             "whether they would watch it. Of the {n} subscribers, {k} said they "
             "{said}.",
        said=("would watch the second season", "would not watch the second season"),
        verb=("watch the second season", "not watch the second season"),
        nrange=(100, 400), nstep=20),
    "bakery": dict(
        unit="customers", frame="members of the bakery’s rewards program",
        others=("people who buy bread", "customers of the bakery",
                "customers who are not members of the rewards program"),
        draw="A bakery selected {n} customers at random from the members of its "
             "rewards program and gave each of them a sample of a new whole-grain "
             "bread. When asked afterward whether they would buy it, {k} of the "
             "{n} customers said they {said}.",
        said=("would buy the bread", "would not buy the bread"),
        verb=("buy the new bread", "not buy the new bread"),
        nrange=(60, 240), nstep=20),
    "bus_schedule": dict(
        unit="parents", frame="parents of students who ride the school bus",
        others=("parents in the state", "parents of students in the district",
                "parents of students who do not ride the school bus"),
        draw="A school district selected {n} parents at random from the parents of "
             "students who ride the school bus. The parents were shown a proposed "
             "bus schedule and asked which of the two schedules they preferred, "
             "and {k} of the {n} parents said they {said}.",
        said=("preferred the proposed schedule", "preferred the current schedule"),
        verb=("prefer the proposed schedule", "prefer the current schedule"),
        nrange=(80, 300), nstep=20),
    "tennis": dict(
        unit="members", frame="members who play in the club’s evening league",
        others=("people who play tennis", "members of the tennis club",
                "members who do not play in the club’s evening league"),
        draw="A tennis club chose {n} members at random from the members who play "
             "in its evening league and asked whether they approve of the new "
             "lights on the courts. Of the {n} members asked, {k} said they {said}.",
        said=("approve of the lights", "disapprove of the lights"),
        verb=("approve of the new lights", "disapprove of the new lights"),
        nrange=(40, 160), nstep=20),
    "phone_update": dict(
        unit="owners",
        frame="owners of the newest model who installed the update",
        others=("people who own a phone", "owners of the newest model",
                "owners of the newest model who did not install the update"),
        draw="A phone maker selected {n} owners at random from the owners of its "
             "newest model who had installed a software update. A week later, "
             "each owner was asked whether the update was helpful or unhelpful, "
             "and {k} of the {n} owners said they {said}.",
        said=("found the update helpful", "found the update unhelpful"),
        verb=("find the update helpful", "find the update unhelpful"),
        nrange=(200, 600), nstep=40),
    "airline": dict(
        unit="passengers",
        frame="passengers who flew in the airline’s premium cabin last month",
        others=("people who travel by air", "passengers of the airline",
                "passengers who did not fly in the airline’s premium cabin last "
                "month"),
        draw="An airline randomly selected {n} passengers from those who flew in "
             "its premium cabin last month and asked each of them whether they "
             "liked or disliked a new seat design. In all, {k} of the {n} "
             "passengers said they {said}.",
        said=("liked the design", "disliked the design"),
        verb=("like the new seat design", "dislike the new seat design"),
        nrange=(100, 300), nstep=20),
    "flu_shot": dict(
        unit="patients",
        frame="patients who received a flu shot at the clinic last fall",
        others=("adults in the city", "patients of the clinic",
                "patients who did not receive a flu shot at the clinic last fall"),
        draw="A clinic selected {n} patients at random from the patients who "
             "received a flu shot there last fall and asked whether they plan to "
             "return for a flu shot this year. Of the {n} patients, {k} said they "
             "{said}.",
        said=("plan to return", "do not plan to return"),
        verb=("return for a flu shot this year", "not return for a flu shot this year"),
        nrange=(100, 400), nstep=20),
    "museum": dict(
        unit="visitors",
        frame="visitors who bought a family membership this year",
        others=("people who visit museums", "visitors to the museum",
                "visitors who did not buy a family membership this year"),
        draw="A science museum selected {n} visitors at random from the visitors "
             "who bought a family membership this year and gave each of them a "
             "preview of a planned exhibit. Asked afterward whether they would come "
             "back once the exhibit opened, {k} of the {n} visitors said they "
             "{said}.",
        said=("would return to see the finished exhibit",
              "would not return to see the finished exhibit"),
        verb=("return to see the finished exhibit",
              "not return to see the finished exhibit"),
        nrange=(120, 360), nstep=40),
}

ASKS = (
    "Which of the following inferences can appropriately be drawn from the survey?",
    "Based on the survey, which of the following inferences is most appropriate?",
    "Which of the following conclusions is best supported by the survey result?",
)

# whole percentages that sit clearly on one side of half
SHARES = (20, 25, 30, 35, 65, 70, 75, 80)


def inference_med1(rng: random.Random, seed: int, *, ctx=None, n=None, p=None,
                   said=None, ask=None, wrongs=None, tier="medium") -> Item:
    """Which inference a random sample supports, from a count rather than a percentage."""
    name = ctx if ctx is not None else rng.choice(sorted(INFER_MED))
    d = INFER_MED[name]
    lo, hi = d["nrange"]
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, d["nstep"])
    p = int(p) if p is not None else rng.choice(SHARES)
    said = rng.randrange(2) if said is None else int(said)
    ask = ASKS[rng.randrange(len(ASKS)) if ask is None else int(ask)]
    k = Q(p, 100) * n
    if k.denominator != 1:
        raise ItemError("the reported share is not a whole number of people")
    k = int(k)
    if n == 100:
        raise ItemError("out of 100 the count is the percentage, and nothing is "
                        "left to translate")
    if 2 * k == n or 40 <= p <= 60:
        raise ItemError("a count this close to half supports no 'most' claim")

    reported, other = d["verb"][said], d["verb"][1 - said]
    major, minor = (reported, other) if 2 * k > n else (other, reported)
    pm = p if 2 * k > n else 100 - p           # the majority's share, in percent

    stem = d["draw"].format(n=f"{n:,}", k=f"{k:,}", said=d["said"][said]) + " " + ask
    key = QUANT["most"].format(pop=d["frame"], verb=major, p=pm)
    pool = {
        "wide_strong": Mis(
            "generalized past the sampling frame, and repeated the sample's "
            "percentage as if it held exactly",
            QUANT["at_least"].format(pop=d["others"][0], verb=major, p=pm)),
        "read_strong": Mis(
            "generalized to a wider group than the one the sample was drawn from, "
            "and repeated the sample's percentage as if it held exactly",
            QUANT["at_least"].format(pop=d["others"][1], verb=major, p=pm)),
        "opposite_group": Mis(
            "swapped the group the sample came from for its complement, and the "
            "response with it",
            QUANT["most"].format(pop=d["others"][2], verb=minor, p=pm)),
        "frame_strong": Mis(
            "kept to the sampling frame but read the sample's percentage as the "
            "population's",
            QUANT["at_least"].format(pop=d["frame"], verb=major, p=pm)),
        "frame_flip": Mis(
            "read the count the stem reports as the majority, although it is less "
            "than half of those surveyed"
            if 2 * k < n else
            "read the minority response of the sample as its majority response",
            QUANT["most"].format(pop=d["frame"], verb=minor, p=pm)),
        "frame_all": Mis(
            "read a majority of the sample as every member of the population",
            QUANT["all"].format(pop=d["frame"], verb=major, p=pm)),
        "wide_most": Mis(
            "kept to “most” but applied it to a wider group than the one the "
            "sample was drawn from",
            QUANT["most"].format(pop=d["others"][1], verb=major, p=pm)),
    }
    names = list(pool) if wrongs is None else list(wrongs)
    if wrongs is None:
        rng.shuffle(names)
    if any(w not in pool for w in names):
        raise ItemError("no such wrong inference")
    wrong = [pool[w] for w in names[:3]]
    if len(wrong) != 3:
        raise ItemError("need three wrong inferences")
    choices, reasons, letter = assemble_text(key, wrong, rng)

    why = (f"{k:,} of the {n:,} {d['unit']} is {p}%, so most of the sample "
           f"({pm}%) would {major}. The {d['unit']} were selected at random from {d['frame']}, so "
           f"only a claim about that group is supported, and one sample estimates "
           f"the group's share rather than fixing it, so only “most” is "
           f"supported.")
    P = dict(kind="esc.inference_med1", ctx=name, n=n, k=k, said=said,
             frame=d["frame"], verbs=list(d["verb"]), texts=list(choices))
    return Item("esc.inference_med1", "evaluating a statistical claim", tier, seed,
                stem, "mcq", E(0), letter, why, choices, reasons, list(choices),
                params=P)
