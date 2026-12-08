"""Corrected siblings of the two easy sample-quality templates (meeting
2026-12-07, task 5).

`esc.sample_quality_easy1` and `esc.sample_quality_easy2` print item 1.1's
shape: the sample came from one part of the population (or chose itself), and
the true statement is one of three ways of saying so. All three name the whole
population ("all city residents"), and none of the three wrong statements
does, so the key was the only option with "all" in it in nine draws of ten. A
student could pick it on that word alone.

These siblings keep the parents' studies, stems, tier and rule, and print one
more named misconception every time, the one that closes that gap:

* "The survey sample should have been selected at random from all the
  <group that was asked>." Choosing at random *within* the group that was
  already asked is still a sample of that group, not of the population. The
  statement reads like the true remedy and names a whole group, so "random"
  and "all" no longer point at the key.

The other two wrong statements are the parents': only the group left out
(always, since its wording carries the "not" that the key's "not
representative" or "not a random sample" would otherwise own), and one of the
sample's result read as the population's or more of the group already asked. Which statement holds is still decided, not stated: a
statement about the method holds exactly when the method is unsound, and a
remedy "selected at random from F" is the remedy only when F is the population
the question is about.

* `esc.sample_quality_easy1_alt1` replaces `esc.sample_quality_easy1`;
* `esc.sample_quality_easy2_alt1` replaces `esc.sample_quality_easy2`.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .method import SAYS, SOUND, _fill, _verdict
from .quality_easy import EASY_SELF, EASY_SUBGROUP, UNSOUND

__all__ = ["sample_quality_easy1_alt1", "sample_quality_easy2_alt1"]

PARENT_WRONG = ("pop_majority", "more_sub", "only_other")

# a random draw from the group that was already asked
RANDOM_SUB = dict(
    text="The survey sample should have been selected at random from all the {sub}.",
    why="made the choice random but kept it within the same group, which still "
        "leaves out the rest of the population")

REMEDY = "The survey sample should have been selected at random from "


def _holds(nm: str, text: str, sound: bool, pop_all: str) -> bool:
    """Is this printed statement true of the study?

    A statement about the method holds exactly when the method is unsound
    (`method._verdict`). A remedy is a remedy only when it reaches the
    population the question is about: a random draw from some other group is
    not one.
    """
    if text.startswith(REMEDY):
        return text == f"{REMEDY}{pop_all}." and not sound
    s = SAYS[nm]
    return _verdict(nm, sound) if s["method"] else False


def _easy_alt(rng, seed, name, book) -> Item:
    ctx = rng.choice(sorted(book))
    d = book[ctx]
    sound = SOUND[d["method"]]
    if sound:
        raise ItemError("an easy study here is one whose sample is unsound")
    lo, hi = d["nrange"]
    n = rng.randrange(lo, hi + 1, d["nstep"])
    pct = rng.randrange(60, 90)
    key = UNSOUND[rng.randrange(len(UNSOUND))]
    extra = dict(n=n, pct=pct)
    # the random draw from the wrong group, the group left out (whose wording
    # carries the "not" the key's "not representative" or "not a random sample"
    # would otherwise own), and one of the other two
    names = ["random_sub", "only_other", rng.choice(PARENT_WRONG[:2]), key]

    printed, true_ones = [], []
    for nm in names:
        text = _fill(RANDOM_SUB["text"] if nm == "random_sub" else SAYS[nm]["text"],
                     d, extra)
        printed.append((nm, text))
        if _holds(nm, text, sound, d["pop_all"]):
            true_ones.append(nm)
    if len(true_ones) != 1:
        raise ItemError(f"{len(true_ones)} of the four statements are true")
    key_name = true_ones[0]
    key_text = next(t for nm, t in printed if nm == key_name)
    wrong = []
    for nm, text in printed:
        if nm == key_name:
            continue
        why = RANDOM_SUB["why"] if nm == "random_sub" else SAYS[nm]["why"]
        why = why[sound] if isinstance(why, dict) else why
        wrong.append(Mis(why, text))
    choices, reasons, letter = assemble_text(key_text, wrong, rng)

    how = {"subgroup": "drawn only from one part of the population",
           "convenience": "whoever happened to be in one place",
           "self_selected": "whoever chose to answer"}[d["method"]]
    why = (f"The sample was {how}, not selected at random from {d['pop_all']}, so "
           f"it cannot be trusted to represent {d['pop_all']}. Choosing at random "
           f"from the same group would not change that. {key_text}")
    stem = _fill(d["draw"], d, extra) + " " + _fill(d["ask"], d, extra)
    P = dict(kind=name, study=ctx, method=d["method"], n=n, says=names,
             pop_all=d["pop_all"], statements=[t for _, t in printed],
             ask="true_about", texts=list(choices))
    return Item(name, "evaluating a statistical claim", "easy", seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)


def sample_quality_easy1_alt1(rng: random.Random, seed: int) -> Item:
    """A sample of one subgroup, asked about the whole population (item 1.1)."""
    return _easy_alt(rng, seed, "esc.sample_quality_easy1_alt1", EASY_SUBGROUP)


def sample_quality_easy2_alt1(rng: random.Random, seed: int) -> Item:
    """A sample that chose itself, or whoever was at hand."""
    return _easy_alt(rng, seed, "esc.sample_quality_easy2_alt1", EASY_SELF)
