"""Wave m1 easy tier: one step, friendly numbers, a direct question.

Modelled on the official easy items ("What percentage of 300 is 75?", "There
are 170 blocks in a container. Of these blocks, 10% are green."), but set in
the situations a student meets outside a worksheet: a team's record, a quiz,
a theater's balcony, a bag of trail mix.

    find_percent_easy1   a part and a whole -> the percent
    of_easy1             a whole and a percent -> the part

Each situation gives the two numbers the question needs and no others, and the
percent always comes out a whole number of percent or the part a whole count.
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ..values import dec, mcq, pick, places_needed, q, spr

__all__ = ["find_percent_easy1", "of_easy1"]

FRIENDLY = [5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 75, 80, 90]


def _p(v) -> str:
    return dec(v, places_needed(v))


# ------------------------------------------------------- FIND PERCENT EASY 1

# (stem, possible wholes, the noun the part counts, the percents that are realistic)
SHARES = [
    ("A soccer team won {part} of the {whole} games it played this season. What percent "
     "of its games did the team win?", [12, 16, 20, 24, 28, 32, 36, 40], "games", FRIENDLY),
    ("Jamal answered {part} of the {whole} questions on a science quiz correctly. What "
     "percent of the questions did Jamal answer correctly?", [10, 20, 25, 40, 50],
     "questions", [50, 60, 70, 75, 80, 90]),
    ("A bakery made {whole} muffins on Saturday morning and had sold {part} of them by "
     "noon. What percent of the muffins had been sold by noon?",
     [40, 60, 80, 100, 120, 160, 200, 240], "muffins", FRIENDLY),
    ("A parking garage has {whole} spaces, and {part} of the spaces are reserved for "
     "electric vehicles. What percent of the spaces in the garage are reserved for "
     "electric vehicles?", list(range(100, 820, 20)), "spaces", [5, 10, 15, 20, 25, 30]),
    ("A choir has {whole} members, and {part} of them sing soprano. What percentage of the "
     "choir's members sing soprano?", [20, 40, 60, 80], "members", [15, 20, 25, 30, 40]),
    ("Of the {whole} tomato seedlings a gardener planted in the spring, {part} survived "
     "the first frost. What percentage of the seedlings survived the first frost?",
     [20, 40, 60, 80, 100, 120, 160, 200], "seedlings", FRIENDLY),
    ("A runner completed {part} miles of a {whole}-mile training run before it began to "
     "rain. What percent of the training run had the runner completed?",
     [4, 5, 10, 20], "miles", FRIENDLY),
    ("A town library owns {whole} books, and {part} of them are children's books. What "
     "percent of the library's books are children's books?",
     list(range(2000, 20500, 500)), "books", [10, 15, 20, 25, 30, 40]),
]


def find_percent_easy1(rng: random.Random, seed: int, *, part=None, whole=None, ctx=None,
                       fmt=None, wrongs=None) -> Item:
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
    P = {"kind": "pct_find_easy1", "part": float(part), "whole": float(whole),
         "round": None}
    pool = {
        "complement": (f"found the percent of the {noun} the question leaves out instead",
                       100 - key),
        "part_as_percent": ("read the part itself as the percent",
                            part if part <= 250 else None),
        "difference": ("subtracted the part from the whole and read the difference as "
                       "the percent", whole - part if whole - part <= 250 else None),
        "inverted": ("divided the whole by the part instead of the part by the whole",
                     100 * whole / part if 100 * whole <= 500 * part else None),
        "ten_times": ("moved the decimal point one place", key * 10),
        "tenth": ("moved the decimal point one place the other way", key / 10),
        "halved": ("halved the percent", key / 2),
        "doubled": ("doubled the percent", key * 2),
    }
    order = ["complement", "part_as_percent", "difference", "inverted", "ten_times",
             "tenth", "halved", "doubled"]
    mistakes = pick(pool, order, wrongs)
    rationale = (f"{dec(part, 0)} out of {dec(whole, 0)} is {dec(part, 0)}/{dec(whole, 0)} "
                 f"= {_p(key)}%.")
    skill = "a part as a percent"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("pct.find_percent_easy1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.find_percent_easy1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, style="percent", params=P)


# ---------------------------------------------------------------- OF EASY 1

# (stem, range of the whole, percents, what the part is called)
PARTS = [
    ("A theater has {n} seats, and {pct}% of the seats are in the balcony. How many seats "
     "are in the balcony?", (200, 2000, 50), [10, 15, 20, 25, 30, 40], "seats"),
    ("An orchestra has {n} musicians. If {pct}% of the musicians play string instruments, "
     "how many of the musicians play string instruments?", (40, 120, 20),
     [10, 15, 20, 25, 30, 40, 50, 60, 70, 75], "musicians"),
    ("A farmer planted wheat and corn on {n} acres of land. Wheat was planted on {pct}% of "
     "the acres. On how many acres was wheat planted?", (40, 600, 10), FRIENDLY, "acres"),
    ("A survey asked {n} high school students whether they have a part-time job, and "
     "{pct}% of the students said yes. How many of the students surveyed said yes?",
     (100, 1200, 50), [10, 15, 20, 25, 30, 40, 50, 60], "students"),
    ("A bag of trail mix has a mass of {n} grams, and {pct}% of that mass is peanuts. What "
     "is the mass, in grams, of the peanuts in the bag?", (100, 1000, 50),
     [10, 15, 20, 25, 30, 40, 50], "grams"),
    ("Of the {n} employees at a company, {pct}% work from home at least one day a week. How "
     "many of the employees work from home at least one day a week?", (100, 3000, 100),
     [5, 10, 15, 20, 25, 30, 40, 50, 60], "employees"),
    ("Students set a goal of collecting {n} pounds of food for a food drive. By Friday, "
     "they had collected {pct}% of their goal. How many pounds of food had the students "
     "collected by Friday?", (200, 3000, 100), FRIENDLY, "pounds"),
    ("A city marathon had {n} finishers this year, and {pct}% of the finishers were running "
     "the race for the first time. How many finishers were running the race for the first "
     "time?", (1000, 30000, 500), FRIENDLY, "finishers"),
    # wave m1 C2: the two Bluebook situations (t8.m1.7, t11.m1.6)
    ("Out of {n} seeds that were planted, {pct}% sprouted. How many of these seeds "
     "sprouted?", (100, 1000, 50), [40, 50, 60, 70, 75, 80, 90], "seeds"),
    ("Amara grows cherry tomatoes in her backyard. This year, she harvested {n} cherry "
     "tomatoes and gave {pct}% of them to her neighbor. How many of the harvested cherry "
     "tomatoes did Amara give to her neighbor?", (200, 1500, 50),
     [10, 15, 20, 25, 30, 40, 50], "cherry tomatoes"),
]
SEEDS, CHERRIES = len(PARTS) - 2, len(PARTS) - 1


def of_easy1(rng: random.Random, seed: int, *, pct=None, n=None, ctx=None, fmt=None,
             wrongs=None) -> Item:
    """`p`% of `n` in a situation: the part is missing and the whole and the percent
    are given."""
    text, (lo, hi, step), pcts, noun = PARTS[ctx] if ctx is not None else rng.choice(PARTS)
    pct = q(pct if pct is not None else rng.choice(pcts))
    n = q(n if n is not None else rng.randrange(lo, hi, step))
    part = n * pct / 100
    if part.denominator != 1 or part <= 0:
        raise ItemError("the part has to come out a whole count")

    stem = text.format(n=dec(n, 0), pct=_p(pct))
    P = {"kind": "pct_of_easy1", "p": float(pct), "n": float(n), "frame": "situation",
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
    }
    order = ["complement", "whole_less_percent", "percent_itself", "part_less_percent",
             "whole_plus_part", "ten_times", "tenth_of_part"]
    mistakes = pick(pool, order, wrongs)
    rationale = (f"{_p(pct)}% of {dec(n, 0)} is {_p(pct)}/100 x {dec(n, 0)} = "
                 f"{dec(part, 0)}.")
    skill = "percent of a number"
    fmt = fmt or ("spr" if rng.random() < 0.22 else "mcq")
    if fmt == "spr":
        return spr("pct.of_easy1", skill, "easy", seed, stem, part, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.of_easy1", skill, "easy", seed, stem, part, mistakes, rng, rationale,
               params=P)
