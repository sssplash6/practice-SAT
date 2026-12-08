"""Wave m1 siblings: new situations for three templates whose stems all opened
the same way.

* `freq_grouped_alt1`, `_alt2`: the conditional read off a table of ordered
  intervals ("of those at least a, what fraction are at least b?"), set in
  new places and asked three ways.
* `nearest_row_alt1`, `_alt2`: which row of one column comes closest to a
  stated fraction of that column's total, its options the row labels.
* `percent_columns_alt1`, `_alt2`: column percentages plus a stated ratio
  between the two column sizes.

Each sibling asks the same mathematics as its parent and offers the same
named wrong answers. The scenarios live here and only here: adding them to
`world.TWO_WAY`, `freq.GROUPED` or `derived.PCT` would move every existing
template's `rng.choice(sorted(...))` and change what an old seed makes. For
the same reason nothing in this file calls a helper that an old template
calls, except the pure `order_of` and the value constructors in `values`.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError, unit_word
from ..values import grid, griddable, mcq, pick, ratio, roll_fmt, spr, text_mcq
from .simple import order_of

GRID_NOTE = " (Express your answer as a decimal or fraction, not as a percent.)"


def _salt(rng: random.Random, k: int) -> None:
    """Move a sibling off its twin's random stream. Two siblings share one
    generator body, so without this seed s of _alt1 and of _alt2 would print
    the same numbers in different clothes."""
    for _ in range(k):
        rng.random()


# ===================================================== prob.freq_grouped_alt

class GCtx:
    """A one-way table of ordered intervals and the English for a cut through it.

    `has` is the predicate a unit meets when it lies at or above a cut, with
    {x} for the cut: "weighed at least {x} pounds", or a (plural, singular)
    pair where the verb agrees: ("were at least {x} years old", "was at least
    {x} years old"). `lvl` names the cut on its own for the distractor
    reasons: "{x} pounds".
    """

    def __init__(self, key, head, chead, intro, unit, units, rel, has, lvl, shapes,
                 lo, hi, top, frames=("of", "if", "will")):
        self.key, self.head, self.chead, self.intro = key, head, chead, intro
        self.unit, self.units, self.rel, self.lvl = unit, units, rel, lvl
        self.has_pl, self.has_sg = (has, has) if isinstance(has, str) else has
        self.shapes = shapes            # (start, width) pairs that read naturally
        self.lo, self.hi, self.top = lo, hi, top
        self.frames = frames


def _ask(c: GCtx, frame: str, a: int, b: int) -> str:
    ha, hb = c.has_pl.format(x=f"{a:,}"), c.has_pl.format(x=f"{b:,}")
    hs = c.has_sg.format(x=f"{b:,}")
    if frame == "of":
        return f"Of the {c.units} {c.rel} {ha}, what fraction {hb}?"
    if frame == "if":
        return (f"If one of the {c.units} {c.rel} {ha} is selected at random, what is "
                f"the probability that the selected {c.unit} {hs}?")
    if frame == "will":
        return (f"One of the {c.units} {c.rel} {ha} will be selected at random. What "
                f"is the probability that this {c.unit} {hs}?")
    raise ItemError(f"no question frame named {frame!r}")


GROUPED_ALT1 = {c.key: c for c in [
    GCtx("bears", "Weight (pounds)", "Number of bears",
         "A wildlife biologist weighed each of the {n} black bears captured for a "
         "study. The table shows how many of the bears had a weight, in pounds, "
         "within each interval.",
         "bear", "bears", "that", "weighed at least {x} pounds", "{x} pounds",
         [(100, 25), (125, 25), (150, 25), (100, 50), (150, 50)], 1, 14, 449),
    GCtx("runners", "Age (years)", "Number of runners",
         "The frequency table shows the ages, in years, of the {n} runners who "
         "finished a city's spring road race.",
         "runner", "runners", "who",
         ("were at least {x} years old", "was at least {x} years old"), "age {x}",
         [(20, 5), (25, 5), (30, 5), (20, 10)], 3, 30, 89),
    GCtx("sunflowers", "Height (centimeters)", "Number of plants",
         "For a science project, a class measured the height, in centimeters, of "
         "each of the {n} sunflower plants in the school garden.",
         "plant", "plants", "that",
         ("were at least {x} centimeters tall", "was at least {x} centimeters tall"),
         "{x} centimeters", [(100, 20), (120, 20), (140, 20), (150, 25)], 1, 12, 349),
    GCtx("pumpkins", "Weight (pounds)", "Number of pumpkins",
         "A farm weighed every pumpkin it harvested this fall. The {n} pumpkins are "
         "sorted by weight, in pounds, in the table.",
         "pumpkin", "pumpkins", "that", "weighed at least {x} pounds", "{x} pounds",
         [(5, 5), (10, 5), (10, 10)], 4, 40, 89),
]}

GROUPED_ALT2 = {c.key: c for c in [
    GCtx("commute", "Commute (minutes)", "Number of employees",
         "Each of the {n} employees at a company reported how long, in minutes, "
         "the trip to work usually takes. The results are shown in the frequency "
         "table.",
         "employee", "employees", "who", "had a commute of at least {x} minutes",
         "{x} minutes", [(5, 5), (10, 5), (10, 10)], 2, 25, 89),
    GCtx("novels", "Length (pages)", "Number of novels",
         "A school librarian counted the pages in each novel on the summer reading "
         "list. The table shows the number of novels whose length, in pages, is "
         "within each interval.",
         "novel", "novels", "that", ("have at least {x} pages", "has at least {x} pages"),
         "{x} pages",
         [(100, 50), (150, 50), (200, 50)], 1, 12, 599),
    GCtx("flights", "Distance (miles)", "Number of flights",
         "An airline sorted the {n} nonstop flights that left one airport last week "
         "by the distance, in miles, that each flight traveled.",
         "flight", "flights", "that", "traveled at least {x} miles", "{x} miles",
         [(200, 100), (300, 100), (400, 100), (500, 250)], 3, 25, 2499),
    GCtx("batteries", "Life (hours)", "Number of batteries",
         "An engineer tested a sample of {n} batteries and recorded how many hours "
         "each battery lasted before it ran down. The results are shown in the "
         "table.",
         "battery", "batteries", "that", "lasted at least {x} hours", "{x} hours",
         [(10, 2), (12, 2), (10, 5), (15, 5)], 1, 15, 59),
]}


def _grouped_alt(name, kind, scenarios, salt, rng, seed, *, scenario=None, shape=None,
                 bands=None, counts=None, cut=None, cut2=None, frame=None,
                 total_row=None, fmt=None, wrongs=None, tier="medium"):
    _salt(rng, salt)
    c = scenarios[scenario] if scenario else scenarios[rng.choice(sorted(scenarios))]
    start, width = shape or rng.choice(c.shapes)
    bands = bands or rng.randint(5, 7)
    counts = counts or [rng.randint(c.lo, c.hi) for _ in range(bands)]
    if len(counts) != bands or bands < 4:
        raise ItemError("a grouped table needs at least four intervals")
    lows = [start + i * width for i in range(bands)]
    if lows[-1] + width - 1 > c.top:
        raise ItemError("the intervals run past what this measurement plausibly reaches")
    labels = [f"{lo:,}–{lo + width - 1:,}" for lo in lows]

    cut = rng.randrange(1, bands - 2) if cut is None else cut
    cut2 = rng.randrange(cut + 1, bands - 1) if cut2 is None else cut2
    if not 0 <= cut < cut2 < bands:
        raise ItemError("the two cuts do not order")
    den = sum(counts[cut:])
    num = sum(counts[cut2:])
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    N = sum(counts)
    a, b = lows[cut], lows[cut2]
    A, B = c.lvl.format(x=f"{a:,}"), c.lvl.format(x=f"{b:,}")
    frame = frame or rng.choice(c.frames)
    total_row = rng.random() < 0.4 if total_row is None else total_row
    fmt = roll_fmt(rng, fmt)

    band = sum(counts[cut:cut2])
    # the parent's pool, word for word in what each mistake is
    pool = {
        "joint": (f"divided by all {N:,} {c.units} instead of by the {den:,} at or "
                  f"above {A}", (num, N)),
        # task 5 (2026-12-07): the band is the units from A up to B, not all below B
        "band": (f"divided by the {band:,} {unit_word(band, c.unit, c.units)} at or "
                 f"above {A} but below {B} instead of by the {den:,} at or above {A}",
                 (num, band)),
        "complement_in": (f"counted the {c.units} at or above {A} but below {B} "
                          f"rather than the ones at or above {B}", (den - num, den)),
        "reverse": (f"inverted the fraction, dividing the {den:,} at or above {A} by "
                    f"the {num:,} at or above {B}", (den, num)),
        "one_band": (f"used only the single interval beginning at {B}",
                     (counts[cut2], den)),
        "above_over_all": (f"used the {num:,} at or above {B} over all {N:,} "
                           f"{c.units} and ignored the condition", (num, N)),
    }
    stem = f"{c.intro.format(n=f'{N:,}')} {_ask(c, frame, a, b)}"
    key = ratio(num, den)
    P = {"kind": kind, "counts": list(counts), "cut": cut, "cut2": cut2}
    what = "fraction" if frame == "of" else "probability"
    value = key.plain()
    if fmt == "spr" and griddable(Q(num, den)) and grid(Q(num, den)) != value:
        value = f"{value}, or {grid(Q(num, den))}"      # the entry the key holds
    rationale = (f"{den:,} {c.units} are at or above {A}, and {num:,} of those are at "
                 f"or above {B}, so the {what} is {value}.")
    rows = [[c.head, c.chead]] + [[lab, f"{k:,}"] for lab, k in zip(labels, counts)]
    if total_row:
        rows.append(["Total", f"{N:,}"])
    mistakes = [(why, ratio(x, y)) for why, (x, y) in
                pick(pool, wrongs or order_of(pool, ["joint", "band",
                                                     "complement_in"]), wrongs) if y]
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "frequency table", tier, seed, stem + GRID_NOTE, Q(num, den),
                   rationale, params=P, table=rows, mistakes=mistakes)
    return mcq(name, "frequency table", tier, seed, stem, key, mistakes, rng,
               rationale, params=P, table=rows)


def freq_grouped_alt1(rng: random.Random, seed: int, **kw):
    """Of those at least a, what fraction are at least b? Bears, runners,
    sunflowers and pumpkins."""
    return _grouped_alt("prob.freq_grouped_alt1", "prob_grouped_alt1", GROUPED_ALT1,
                        0, rng, seed, **kw)


def freq_grouped_alt2(rng: random.Random, seed: int, **kw):
    """Of those at least a, what fraction are at least b? Commutes, novels,
    flights and batteries."""
    return _grouped_alt("prob.freq_grouped_alt2", "prob_grouped_alt2", GROUPED_ALT2,
                        1, rng, seed, **kw)


# ====================================================== prob.two_way.nearest_row_alt

FRAC_NAMES = {Q(1, 2): "one half", Q(1, 3): "one third", Q(1, 4): "one fourth",
              Q(2, 3): "two thirds", Q(1, 5): "one fifth", Q(3, 4): "three fourths"}


class NCtx:
    """A four-row, two-column table of counts. Each column carries its printed
    label and a plural phrase that names it in a sentence ("juvenile turtles");
    `ask` is the question with {col} and {frac}."""

    def __init__(self, key, intro, units, row_head, rows, cols, ask, ranges):
        self.key, self.intro, self.units = key, intro, units
        self.row_head, self.rows, self.cols, self.ask = row_head, rows, cols, ask
        self.ranges = ranges            # (lo, hi) per column


NEAR_ALT1 = {c.key: c for c in [
    NCtx("turtles",
         "A marine biologist tagged {n} sea turtles at four beaches and recorded "
         "whether each turtle was a juvenile or an adult.",
         "turtles", "Beach", ["Sandy Point", "Turtle Cove", "Palm Bay", "Shell Beach"],
         [("Juvenile", "juvenile turtles"), ("Adult", "adult turtles")],
         "At which beach is the number of {col} tagged closest to {frac} of the total "
         "number of {col} tagged?", [(8, 60), (8, 60)]),
    NCtx("goals",
         "The table shows the number of goals scored by each of the four teams in a "
         "youth soccer league during one season, sorted by the half of the game in "
         "which each goal was scored.",
         "goals", "Team", ["Comets", "Falcons", "Rockets", "Tigers"],
         [("First half", "goals scored in the first half"),
          ("Second half", "goals scored in the second half")],
         "Which team's number of {col} is closest to {frac} of the league's total "
         "number of {col}?", [(6, 40), (6, 40)]),
    NCtx("orchards",
         "A farm cooperative recorded the number of crates of apples shipped from "
         "each of its four orchards in October and whether the apples were organic "
         "or conventional.",
         "crates", "Orchard", ["Hillside", "Creekside", "Meadowbrook", "Ridgeview"],
         [("Organic", "crates of organic apples"),
          ("Conventional", "crates of conventional apples")],
         "Which orchard shipped a number of {col} closest to {frac} of the total "
         "number of {col} shipped?", [(20, 150), (20, 150)]),
    NCtx("clinics",
         "A county health department counted the flu vaccines given at four of its "
         "clinics on one Saturday, sorted by whether each vaccine was given in the "
         "morning or in the afternoon.",
         "vaccines", "Clinic", ["Northside", "Southside", "Lakeview", "Downtown"],
         [("Morning", "vaccines given in the morning"),
          ("Afternoon", "vaccines given in the afternoon")],
         "For which clinic is the number of {col} closest to {frac} of all the "
         "{col} at the four clinics?", [(10, 90), (10, 90)]),
    NCtx("trips",
         "A travel agency sorted the {n} trips it booked last summer by destination "
         "and by whether each trip was booked online or by phone.",
         "trips", "Destination", ["Canada", "Mexico", "Italy", "Japan"],
         [("Online", "trips booked online"), ("By phone", "trips booked by phone")],
         "For which destination is the number of {col} closest to {frac} of the "
         "total number of {col}?", [(10, 80), (10, 80)]),
]}

NEAR_ALT2 = {c.key: c for c in [
    NCtx("bands",
         "A school's music department recorded the instrument played by each of the "
         "{n} students in its two bands.",
         "students", "Instrument", ["Flute", "Clarinet", "Trumpet", "Drums"],
         [("Concert band", "students in the concert band"),
          ("Marching band", "students in the marching band")],
         "Which instrument is played by a number of {col} that is closest to {frac} "
         "of all the {col}?", [(4, 40), (4, 40)]),
    NCtx("museum",
         "A museum counted the visitors to four of its galleries on one Saturday and "
         "recorded whether each visitor was an adult or a child.",
         "visitors", "Gallery", ["Sculpture", "Photography", "Modern art", "Textiles"],
         [("Adult", "adult visitors"), ("Child", "child visitors")],
         "Which gallery had a number of {col} closest to {frac} of the total number "
         "of {col} that day?", [(15, 120), (15, 120)]),
    NCtx("machines",
         "A factory inspected the {n} parts made on its four machines during one "
         "shift and recorded whether each part passed or failed inspection.",
         "parts", "Machine", ["Machine A", "Machine B", "Machine C", "Machine D"],
         [("Passed", "parts that passed inspection"),
          ("Failed", "parts that failed inspection")],
         "Which machine made a number of {col} that is closest to {frac} of all the "
         "{col} during the shift?", [(100, 240), (2, 15)]),
    NCtx("store",
         "A clothing store sorted the {n} items it sold during a weekend sale by type "
         "of item and by whether each item was bought in the store or online.",
         "items", "Item", ["Shirts", "Jeans", "Jackets", "Shoes"],
         [("In store", "items bought in the store"), ("Online", "items bought online")],
         "For which type of item is the number of {col} closest to {frac} of the "
         "total number of {col}?", [(10, 90), (10, 90)]),
    NCtx("cleanups",
         "A city recorded the {n} volunteers who helped at four park cleanups last "
         "spring and whether each volunteer was new or returning.",
         "volunteers", "Park", ["Oak Park", "Elm Park", "Cedar Park", "Maple Park"],
         [("New", "new volunteers"), ("Returning", "returning volunteers")],
         "At which park is the number of {col} closest to {frac} of all the {col} "
         "at the four cleanups?", [(6, 50), (6, 50)]),
]}


def _printed(c: NCtx, cells) -> list[list[str]]:
    """Header, four rows and a Total row, every margin a sum of the cells."""
    nc = len(c.cols)
    out = [[c.row_head] + [lab for lab, _ in c.cols] + ["Total"]]
    for lab, r in zip(c.rows, cells):
        out.append([lab] + [f"{v:,}" for v in r] + [f"{sum(r):,}"])
    out.append(["Total"] + [f"{sum(r[j] for r in cells):,}" for j in range(nc)]
               + [f"{sum(map(sum, cells)):,}"])
    return out


def _near(vals, t) -> int:
    d = [abs(Q(v) - t) for v in vals]
    best = min(d)
    if d.count(best) != 1:
        raise ItemError("two rows are equally close, so there is no single nearest row")
    return d.index(best)


def _nearest_alt(name, kind, scenarios, salt, rng, seed, *, scenario=None, cells=None,
                 cj=None, frac=None, tier="medium"):
    _salt(rng, salt)
    c = scenarios[scenario] if scenario else scenarios[rng.choice(sorted(scenarios))]
    nr, nc = len(c.rows), len(c.cols)
    if cells is None:
        cells = [[rng.randint(*c.ranges[j]) for j in range(nc)] for _ in range(nr)]
    if len(cells) != nr or any(len(r) != nc for r in cells) or \
            any(v < 1 for r in cells for v in r):
        raise ItemError("the cells do not fit this scenario's table")
    cj = rng.randrange(nc) if cj is None else cj
    frac = Q(frac) if frac else rng.choice(sorted(FRAC_NAMES))
    fw = FRAC_NAMES[frac]
    lab, phrase = c.cols[cj]
    other = 1 - cj
    lab, olab = lab.lower(), c.cols[other][0].lower()
    colv = [r[cj] for r in cells]
    rowt = [sum(r) for r in cells]
    col_total, total = sum(colv), sum(rowt)
    target = frac * col_total

    key_i = _near(colv, target)
    gaps = sorted(abs(Q(v) - target) for v in colv)
    if gaps[1] < 2 * gaps[0]:
        raise ItemError("the two nearest rows are too close together for one of "
                        "them to be the answer")
    # the parent's six mistakes, in the parent's order
    rules = [
        (_near(rowt, target),
         f"compared the total for each row with {fw} of the {lab} column instead of "
         f"comparing only the {lab} counts"),
        (_near([r[other] for r in cells], target),
         # task 5 (2026-12-07): the target stays a fraction of THIS column
         f"compared the {olab} counts, instead of the {lab} counts, with {fw} of the "
         f"{lab} total"),
        (_near(colv, frac * total),
         f"took {fw} of all {total:,} {c.units} instead of {fw} of the "
         f"{col_total:,} {phrase}"),
        (_near(colv, frac * target),
         f"divided by {frac.denominator} a second time" if frac.numerator == 1 else
         f"took {fw} of the {lab} total twice"),
        (max(range(nr), key=lambda i: colv[i]),
         f"chose the largest group rather than the one nearest {fw} of the column"),
        (_near([Q(colv[i]) - frac * rowt[i] for i in range(nr)], 0),
         f"compared each {lab} count with {fw} of its own row total instead of {fw} "
         f"of the {lab} column"),
    ]
    reasons: dict[int, str] = {}
    for i, why in rules:
        if i != key_i and i not in reasons:
            reasons[i] = why
    missing = [i for i in range(nr) if i != key_i and i not in reasons]
    if missing:
        raise ItemError(f"no named mistake lands on the row labelled "
                        f"{c.rows[missing[0]]}, so it would print as padding")

    stem = f"{c.intro.format(n=f'{total:,}')} {c.ask.format(col=phrase, frac=fw)}"
    P = {"kind": kind, "rows": list(c.rows), "cells": [list(r) for r in cells],
         "cj": cj, "frac": [frac.numerator, frac.denominator]}
    tv = f"{target.numerator:,}" if target.denominator == 1 else \
        f"{float(target):.2f}".rstrip("0").rstrip(".")
    gv = f"{gaps[0].numerator:,}" if gaps[0].denominator == 1 else \
        f"{float(gaps[0]):.2f}".rstrip("0").rstrip(".")
    rationale = (f"{fw.capitalize()} of the {col_total:,} {phrase} is {tv}. "
                 f"The {c.rows[key_i]} row has {colv[key_i]:,}, which is {gv} away "
                 f"from that, and every other row is further.")
    wrong = [(reasons[i], c.rows[i]) for i in range(nr) if i != key_i]
    return text_mcq(name, "two-way table", tier, seed, stem, c.rows[key_i], wrong, rng,
                    rationale, params=P, table=_printed(c, cells))


def nearest_row_alt1(rng: random.Random, seed: int, **kw):
    """Which row comes closest to a fraction of its column? Turtles, goals,
    orchards, clinics and trips."""
    return _nearest_alt("prob.two_way.nearest_row_alt1", "prob_nearest_row_alt1",
                        NEAR_ALT1, 0, rng, seed, **kw)


def nearest_row_alt2(rng: random.Random, seed: int, **kw):
    """Which row comes closest to a fraction of its column? Bands, a museum,
    machines, a store and park cleanups."""
    return _nearest_alt("prob.two_way.nearest_row_alt2", "prob_nearest_row_alt2",
                        NEAR_ALT2, 1, rng, seed, **kw)


# =================================================== prob.two_way.percent_columns_alt

class PCtx:
    """Column percentages for two groups, the smaller group printed first.

    `rows` pairs each printed label with the words a question uses for it;
    `ratio` states that the second group is {mult} the size of the first and
    `ask` conditions on a row ({row}) and asks for the second group.
    """

    def __init__(self, key, intro, head, rows, cols, ratio_txt, ask, units, groups):
        self.key, self.intro, self.head, self.rows, self.cols = key, intro, head, rows, cols
        self.ratio, self.ask, self.units, self.groups = ratio_txt, ask, units, groups


PCT_ALT1 = {c.key: c for c in [
    PCtx("schools",
         "The table shows how the students at two high schools, Lincoln High School "
         "and Roosevelt High School, usually get to school, as a percent of each "
         "school's students.",
         "Way of getting to school",
         [("Bus", "rides a bus"), ("Car", "rides in a car"),
          ("Bicycle", "rides a bicycle"), ("Walk", "walks")],
         ["Lincoln", "Roosevelt"],
         "Roosevelt High School has {mult} as many students as Lincoln High School.",
         "If a student at one of the two schools who {row} to school is selected at "
         "random, what is the probability that the student attends Roosevelt High "
         "School?", "students", "schools"),
    PCtx("orchards",
         "A farm grows apples in two orchards. The table shows the distribution of "
         "the apple trees by variety, in percent, for each orchard.",
         "Variety",
         [("Fuji", "Fuji"), ("Gala", "Gala"), ("Honeycrisp", "Honeycrisp"),
          ("McIntosh", "McIntosh")],
         ["East orchard", "West orchard"],
         "The west orchard has {mult} as many apple trees as the east orchard.",
         "If one of the {row} trees in the two orchards is selected at random, what "
         "is the probability that the tree is in the west orchard?", "trees",
         "orchards"),
    PCtx("bakery",
         "A bakery sells bread at its downtown shop and at a weekend farmers market. "
         "The table shows the distribution of the loaves it sold last month by type "
         "of bread, in percent, at each location.",
         "Type of bread",
         [("Wheat", "wheat"), ("Rye", "rye"), ("Sourdough", "sourdough"),
          ("White", "white")],
         ["Downtown shop", "Farmers market"],
         "Last month, the bakery sold {mult} as many loaves at the farmers market as "
         "at the downtown shop.",
         "If a loaf of {row} bread sold last month is selected at random, what is the "
         "probability that it was sold at the farmers market?", "loaves", "locations"),
    PCtx("marshes",
         "A biologist counted the wading birds at two marshes and recorded the "
         "species of each bird. The table shows the distribution of species, in "
         "percent, at each marsh.",
         "Species",
         [("Heron", "herons"), ("Egret", "egrets"), ("Stork", "storks"),
          ("Crane", "cranes")],
         ["North marsh", "South marsh"],
         "The number of birds counted at the south marsh was {mult} the number "
         "counted at the north marsh.",
         "If one of the {row} counted at the two marshes is selected at random, what "
         "is the probability that it was counted at the south marsh?", "birds",
         "marshes"),
]}

PCT_ALT2 = {c.key: c for c in [
    PCtx("classes",
         "A community center asked adults and teenagers to choose the one new class "
         "they would most like it to offer. The table shows the distribution of "
         "choices, in percent, for each age group.",
         "Class",
         [("Cooking", "cooking"), ("Dance", "dance"), ("Painting", "painting"),
          ("Yoga", "yoga")],
         ["Teenagers", "Adults"],
         "{Mult} as many adults as teenagers answered the question.",
         "If a person who chose {row} is selected at random, what is the probability "
         "that the person is an adult?", "people", "age groups"),
    PCtx("leagues",
         "Every player in a city's adult soccer league and in its youth soccer league "
         "voted for one color for next season's jerseys. The table shows the "
         "distribution of votes, in percent, for each league.",
         "Jersey color",
         [("Blue", "blue"), ("Green", "green"), ("Red", "red"),
          ("Yellow", "yellow")],
         ["Adult league", "Youth league"],
         "The youth league has {mult} as many players as the adult league.",
         "If a player in the two leagues who voted for {row} is selected at random, "
         "what is the probability that the player is in the youth league?", "players",
         "leagues"),
    PCtx("snacks",
         "An airline asked passengers on its morning flights and on its evening "
         "flights to choose the one snack they would most like to be served. The "
         "table shows the distribution of choices, in percent, for each group of "
         "flights.",
         "Snack",
         [("Pretzels", "pretzels"), ("Crackers", "crackers"), ("Cookies", "cookies"),
          ("Fruit", "fruit")],
         ["Morning", "Evening"],
         "The number of passengers surveyed on evening flights was {mult} the number "
         "surveyed on morning flights.",
         "If a surveyed passenger who chose {row} is selected at random, what is the "
         "probability that the passenger was on an evening flight?", "passengers",
         "groups of flights"),
    PCtx("festival",
         "An arts festival asked visitors on Saturday and on Sunday which one exhibit "
         "they liked best. The table shows the distribution of answers, in percent, "
         "for each day.",
         "Exhibit",
         [("Pottery", "pottery"), ("Painting", "painting"),
          ("Photography", "photography"), ("Sculpture", "sculpture")],
         ["Saturday", "Sunday"],
         "{Mult} as many visitors answered on Sunday as on Saturday.",
         "If a visitor who liked the {row} exhibit best is selected at random, what "
         "is the probability that the visitor answered on Sunday?", "visitors",
         "days"),
]}

MULT_WORDS = {2: "twice", 3: "three times", 4: "four times"}


def _split100(rng: random.Random, k: int) -> list[int]:
    """k percentages, each a multiple of 5 and at least 5, totalling 100."""
    parts = [1] * k
    for _ in range(20 - k):
        parts[rng.randrange(k)] += 1
    return [p * 5 for p in parts]


def _percent_alt(name, kind, scenarios, salt, rng, seed, *, scenario=None, first=None,
                 second=None, mult=None, idx=None, tier="hard"):
    _salt(rng, salt)
    c = scenarios[scenario] if scenario else scenarios[rng.choice(sorted(scenarios))]
    k = len(c.rows)
    mult = mult or rng.choice(sorted(MULT_WORDS))
    first = list(first) if first else _split100(rng, k)
    second = list(second) if second else _split100(rng, k)
    if len(first) != k or len(second) != k or sum(first) != 100 or sum(second) != 100:
        raise ItemError("each column of percentages must total 100")
    idx = rng.randrange(k) if idx is None else idx
    a, b = first[idx], second[idx]
    if a == 0 and b == 0:
        raise ItemError("nobody is in this row, so the condition is empty")
    num, den = b * mult, a + b * mult
    if not 0 < Q(num, den) < 1 or not griddable(Q(num, den)):
        raise ItemError("this probability is 0, 1, or not enterable in five characters")

    table = [[c.head] + list(c.cols)]
    for (lab, _), x, y in zip(c.rows, first, second):
        table.append([lab, f"{x}%", f"{y}%"])
    table.append(["Total", "100%", "100%"])
    mw = MULT_WORDS[mult]
    ratio_s = c.ratio.format(mult=mw, Mult=mw.capitalize())
    stem = f"{c.intro} {ratio_s} {c.ask.format(row=c.rows[idx][1])}{GRID_NOTE}"
    P = {"kind": kind, "first": first, "second": second, "mult": mult, "idx": idx}
    key = Q(num, den)
    small, big = c.cols
    rationale = (f"For every 100 {c.units} in the {small} column there are {mult} × 100 "
                 f"in the {big} column, so the counts in the {c.rows[idx][0]} row are "
                 f"in the ratio {a} to {b} × {mult} = {b * mult}, and the probability "
                 f"is {grid(key)}.")
    return spr(name, "two-way table", tier, seed, stem, key, rationale, params=P,
               table=table, mistakes=[
                   (f"treated the two {c.groups} as equal-sized groups", Q(b, a + b)),
                   (f"put the {small} count in the numerator despite asking for "
                    f"{big}", Q(a, den)),
                   (f"divided the {big} count by the {small} count alone", Q(num, a)),
               ])


def percent_columns_alt1(rng: random.Random, seed: int, **kw):
    """Column percentages and a ratio of group sizes. Schools, orchards, a bakery
    and marshes."""
    return _percent_alt("prob.two_way.percent_columns_alt1",
                        "prob_percent_columns_alt1", PCT_ALT1, 0, rng, seed, **kw)


def percent_columns_alt2(rng: random.Random, seed: int, **kw):
    """Column percentages and a ratio of group sizes. Classes, soccer leagues,
    airline snacks and an arts festival."""
    return _percent_alt("prob.two_way.percent_columns_alt2",
                        "prob_percent_columns_alt2", PCT_ALT2, 1, rng, seed, **kw)


# ====================================================== prob.two_way.marginal_alt1
#
# Bluebook t10.m1.8 prints a four-by-three table (mascot votes by grade), a
# shape no `world.TWO_WAY` scenario has. The scenarios here are built with
# world's own `_ctx` and `cat`, but never `_add`ed, so `TWO_WAY` and every old
# template's draw are untouched. The question, the pool and the arithmetic are
# the parent's: P(one row, or one column) over the whole table.

from ..world import Event, Table, _ctx, cat                          # noqa: E402
from .twoway import (SURFACES as TW_SURFACES, free, grid_exact,      # noqa: E402
                     guard_surface, params_of, render, sentence)

BIG = {c.key: c for c in [
    _ctx("mascot",
         "The table gives the distribution of votes for a new school mascot and grade "
         "level for {n} students.",
         "student", "students",
         "If one of these students is selected at random,", "the selected student",
         [cat("Badger", "a student whose vote for the new mascot was for a badger",
              "voted for a badger", "students who voted for a badger",
              "voted for a badger"),
          cat("Lion", "a student whose vote for the new mascot was for a lion",
              "voted for a lion", "students who voted for a lion", "voted for a lion"),
          cat("Longhorn", "a student whose vote for the new mascot was for a longhorn",
              "voted for a longhorn", "students who voted for a longhorn",
              "voted for a longhorn"),
          cat("Tiger", "a student whose vote for the new mascot was for a tiger",
              "voted for a tiger", "students who voted for a tiger",
              "voted for a tiger")],
         [cat("Sixth", "a student in the sixth grade", "is in the sixth grade",
              "students in the sixth grade", "are in the sixth grade"),
          cat("Seventh", "a student in the seventh grade", "is in the seventh grade",
              "students in the seventh grade", "are in the seventh grade"),
          cat("Eighth", "a student in the eighth grade", "is in the eighth grade",
              "students in the eighth grade", "are in the eighth grade")],
         row_head="Mascot", col_head="Grade level", lo=2, hi=12),
    _ctx("library",
         "A library sorted the {n} books checked out on three days last week by type "
         "of book, as shown in the table.",
         "book", "books",
         "If one of these books is selected at random,", "the selected book",
         [cat("Fiction", "a fiction book", "is a fiction book", "fiction books",
              "are fiction books"),
          cat("Biography", "a biography", "is a biography", "biographies",
              "are biographies"),
          cat("Science", "a science book", "is a science book", "science books",
              "are science books"),
          cat("History", "a history book", "is a history book", "history books",
              "are history books")],
         [cat("Monday", "a book checked out on Monday", "was checked out on Monday",
              "books checked out on Monday", "were checked out on Monday"),
          cat("Wednesday", "a book checked out on Wednesday",
              "was checked out on Wednesday", "books checked out on Wednesday",
              "were checked out on Wednesday"),
          cat("Friday", "a book checked out on Friday", "was checked out on Friday",
              "books checked out on Friday", "were checked out on Friday")],
         row_head="Type of book", lo=6, hi=40),
    _ctx("garden",
         "A community garden counted the {n} vegetable plants growing in three of its "
         "beds. The table shows the type of each plant and the bed it grows in.",
         "plant", "plants",
         "If one of these plants is selected at random,", "the selected plant",
         [cat("Tomato", "a tomato plant", "is a tomato plant", "tomato plants",
              "are tomato plants"),
          cat("Pepper", "a pepper plant", "is a pepper plant", "pepper plants",
              "are pepper plants"),
          cat("Bean", "a bean plant", "is a bean plant", "bean plants",
              "are bean plants")],
         [cat("North bed", "a plant in the north bed", "grows in the north bed",
              "plants in the north bed", "grow in the north bed"),
          cat("Middle bed", "a plant in the middle bed", "grows in the middle bed",
              "plants in the middle bed", "grow in the middle bed"),
          cat("South bed", "a plant in the south bed", "grows in the south bed",
              "plants in the south bed", "grow in the south bed")],
         row_head="Type of plant", lo=3, hi=25),
    _ctx("tickets",
         "A theater sold {n} tickets for three performances of a play. The table shows "
         "the number of each type of ticket sold for each performance.",
         "ticket", "tickets",
         "If one of these tickets is selected at random,", "the selected ticket",
         [cat("Adult", "an adult ticket", "is an adult ticket", "adult tickets",
              "are adult tickets"),
          cat("Student", "a student ticket", "is a student ticket", "student tickets",
              "are student tickets"),
          cat("Senior", "a senior ticket", "is a senior ticket", "senior tickets",
              "are senior tickets")],
         [cat("Friday", "a ticket for the Friday performance",
              "is for the Friday performance", "tickets for the Friday performance",
              "are for the Friday performance"),
          cat("Saturday", "a ticket for the Saturday performance",
              "is for the Saturday performance", "tickets for the Saturday performance",
              "are for the Saturday performance"),
          cat("Sunday", "a ticket for the Sunday performance",
              "is for the Sunday performance", "tickets for the Sunday performance",
              "are for the Sunday performance")],
         row_head="Type of ticket", lo=10, hi=80),
]}


def marginal_alt1(rng: random.Random, seed: int, *, scenario=None, cells=None,
                  axis=None, idx=None, surface=None, places=None, frame=None,
                  margins=None, fmt=None, wrongs=None, tier="easy"):
    """P(one category) over every unit of a larger table: mascot votes by grade,
    library checkouts by day, garden beds, theater tickets."""
    c = BIG[scenario] if scenario else BIG[rng.choice(sorted(BIG))]
    if cells is None:
        cells = [[rng.randint(c.lo, c.hi) for _ in c.cols] for _ in c.rows]
    T = Table(cells)
    if T.nr != len(c.rows) or T.nc != len(c.cols):
        raise ItemError(f"{c.key} has {len(c.rows)}x{len(c.cols)} categories but the "
                        f"cells are {T.nr}x{T.nc}")
    margins, fmt = free(rng, margins, fmt)
    axis = axis or rng.choice(("row", "col"))
    sels = c.rows if axis == "row" else c.cols
    idx = rng.randrange(len(sels)) if idx is None else idx
    sel = sels[idx]
    ev = Event(rows=sel.idx) if axis == "row" else Event(cols=sel.idx)
    surface, places = grid_exact(fmt, surface or rng.choice(TW_SURFACES), places)
    num, N = T.count(ev), T.total
    if not 0 < num < N:
        raise ItemError("a probability of 0 or 1 is not what this question asks")
    guard_surface(num, N, surface, places, False)

    # the parent's pool, mistake for mistake
    pool = {"not": (f"found the probability of the complement, the {N - num:,} "
                    f"{c.units} the question does not count", (N - num, N)),
            "one": (f"treated the answer as one {c.unit} out of the {N:,}", (1, N))}
    for i, r in enumerate(c.rows):
        pool[f"row{i}"] = (f"used the number of {r.g} instead of the number of "
                           f"{sel.g}", (T.row_total(i), N))
        pool[f"row{i}/"] = (f"divided the number of {sel.g} by the number of {r.g} "
                            f"instead of by the {N:,} {c.units}", (num, T.row_total(i)))
    for j, col in enumerate(c.cols):
        pool[f"col{j}"] = (f"used the number of {col.g} instead of the number of "
                           f"{sel.g}", (T.col_total(j), N))
        pool[f"col{j}/"] = (f"divided the number of {sel.g} by the number of {col.g} "
                            f"instead of by the {N:,} {c.units}", (num, T.col_total(j)))
    for i in range(T.nr):
        for j in range(T.nc):
            v = T.cells[i][j]
            pool[f"cell{i}{j}"] = (f"read a single cell of the table, {c.rows[i].label} "
                                   f"and {c.cols[j].label}, instead of a whole total",
                                   (v, N))
            pool[f"cell{i}{j}/row"] = (f"read a single cell and divided by the total "
                                       f"for its own row instead of by the {N:,} "
                                       f"{c.units}", (v, T.row_total(i)))
            pool[f"cell{i}{j}/col"] = (f"read a single cell and divided by the total "
                                       f"for its own column instead of by the {N:,} "
                                       f"{c.units}", (v, T.col_total(j)))
    pool.pop(f"{axis}{idx}", None)
    pool.pop(f"{axis}{idx}/", None)
    other = "col" if axis == "row" else "row"
    order = wrongs or order_of(pool, [f"{other}0", f"{other}1", "not", "one",
                                      f"{axis}{(idx + 1) % len(sels)}"])
    frame = frame or rng.choice(("pred", "noun"))
    ask = (f"what is the probability of selecting {sel.n}?" if frame == "noun"
           else f"what is the probability that {c.subject} {sel.p}?")
    stem = f"{c.intro.format(n=f'{N:,}')} {sentence(c.select, ask)}"
    key = render(num, N, surface, places)
    P = params_of("prob_marginal_alt1", c, T, ev, Event(), surface, places)
    rationale = (f"{num:,} of the {N:,} {c.units} {sel.plural()}, so the probability "
                 f"is {key.plain()}.")
    table = T.printed(c, margins=margins)
    mistakes = [(why, render(a, b, surface, places))
                for why, (a, b) in pick(pool, order, wrongs) if b]
    name = "prob.two_way.marginal_alt1"
    if fmt == "spr":
        if not griddable(Q(num, N)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, N),
                   rationale, params=P, table=table, mistakes=mistakes)
    return mcq(name, "two-way table", tier, seed, stem, key, mistakes, rng, rationale,
               params=P, table=table)


# ============================================================ prob.three_groups
#
# Bluebook t5.m2.12: every unit is in one of three groups, two probabilities
# are stated, and the count in the third group is asked, as multiple choice.
# `count_from_prob`'s third mode asks the same as a grid-in only, so this is
# the multiple-choice kind with its own named pool.

from ..values import count as COUNT                                  # noqa: E402

THREE = {
    "theater": ("At a movie theater, there are a total of {n} customers. Each customer "
                "is located in either theater A, theater B, or theater C. If one of "
                "these customers is selected at random, the probability of selecting a "
                "customer who is located in theater A is {p}, and the probability of "
                "selecting a customer who is located in theater B is {p2}. How many "
                "customers are located in theater C?",
                "customers", ("theater A", "theater B", "theater C")),
    "lunch": ("A school has a total of {n} students, and each student eats lunch "
              "during the first, second, or third lunch period. If a student is "
              "selected at random, the probability that the student eats during the "
              "first period is {p} and the probability that the student eats during "
              "the second period is {p2}. How many students eat during the third "
              "period?",
              "students", ("the first period", "the second period", "the third period")),
    "race": ("A total of {n} runners signed up for a road race, and each runner "
             "entered either the 5-kilometer race, the 10-kilometer race, or the half "
             "marathon. For a runner selected at random, the probability that the "
             "runner entered the 5-kilometer race is {p}, and the probability that "
             "the runner entered the 10-kilometer race is {p2}. How many runners "
             "entered the half marathon?",
             "runners", ("the 5-kilometer race", "the 10-kilometer race",
                         "the half marathon")),
    "garage": ("At noon, a parking garage held a total of {n} cars, each parked on the "
               "upper, middle, or lower level. If one of these cars is chosen at "
               "random, the probability that it is on the upper level is {p}, and the "
               "probability that it is on the middle level is {p2}. How many of the "
               "cars are on the lower level?",
               "cars", ("the upper level", "the middle level", "the lower level")),
}


def _dec(v: Q) -> str:
    """0.48, 0.3: a probability as the stem prints it."""
    for k in range(1, 5):
        if (v * 10 ** k).denominator == 1:
            return f"{float(v):.{k}f}"
    raise ItemError("this probability does not print as a short decimal")


def three_groups(rng: random.Random, seed: int, *, scenario=None, n=None, p=None,
                 p2=None, wrongs=None, tier="medium"):
    """Two of three group probabilities are stated; how many are in the third?"""
    key_s = scenario or rng.choice(sorted(THREE))
    text, units, names = THREE[key_s]
    n = n or rng.choice([150, 200, 250, 300, 350, 400, 450, 500, 600])
    p = Q(p) if p is not None else Q(rng.randint(15, 60), 100)
    p2 = Q(p2) if p2 is not None else Q(rng.randint(10, 45), 100)
    rest = 1 - p - p2
    if rest <= 0 or p == p2:
        raise ItemError("the three groups must be nonempty and the two stated "
                        "probabilities different")
    a, b, key = p * n, p2 * n, rest * n
    if any(v.denominator != 1 for v in (a, b, key)):
        raise ItemError("the three groups do not split into whole numbers")
    a, b, key = int(a), int(b), int(key)
    digits = (rest * 100) if (rest * 100).denominator == 1 else None
    first, second, third = names
    pool = {
        "rest_as_count": (f"found the probability {_dec(rest)} for {third} and read "
                          f"it as a count", int(digits) if digits else None),
        "second": (f"gave the number for {second} instead of {third}", b),
        "first": (f"gave the number for {first} instead of {third}", a),
        "first_two": (f"gave the number for {first} and {second} together, "
                      f"{a:,} + {b:,}", a + b),
        "difference": (f"multiplied the difference of the two stated probabilities by "
                       f"{n:,}", int((p - p2) * n) if p > p2 else None),
    }
    for k, (why, v) in list(pool.items()):
        if v is not None and (v <= 0 or v == key):
            pool[k] = (why, None)
    stem = text.format(n=f"{n:,}", p=_dec(p), p2=_dec(p2))
    P = {"kind": "prob_three_groups", "n": n, "p": [p.numerator, p.denominator],
         "p2": [p2.numerator, p2.denominator]}
    rationale = (f"The probability for {third} is 1 − {_dec(p)} − {_dec(p2)} = "
                 f"{_dec(rest)}, and {_dec(rest)} of {n:,} is {key:,}.")
    mistakes = [(why, COUNT(v)) for why, v in
                pick(pool, wrongs or order_of(pool, ["rest_as_count", "second",
                                                     "first_two"]), wrongs) if v]
    return mcq("prob.three_groups", "counting", tier, seed, stem, COUNT(key), mistakes,
               rng, rationale, params=P)
