"""`esc.generalize_table_alt1`: the table question in new situations.

The mathematics is `esc.generalize_table` exactly. The units were selected at
random from one population, a two-way table reports only part of the sample,
and the question asks for the largest population the results reach. The
answer is the sampling frame; the wrong answers are the same three the parent
prints (a population read off the table's column, the whole sample, and the
part of the sample the table reports), named by the parent's own `_why`.

What changes is the study: the situations are new, and so are the sentence
frames. The parent's catalogue (`world.TABLES`) is left untouched, because the
parent draws from it with `rng.choice`; these contexts live in `TABLES_ALT`,
and the band arithmetic is this file's own so that each situation can carry
realistic numbers.
"""

from __future__ import annotations

import random

from ....item import ItemError
from ..world import Dim, Scope, Val
from .scope import _build

__all__ = ["generalize_table_alt", "TABLES_ALT"]

TABLES_ALT: dict[str, Scope] = {}


def _add(sc: Scope, spec: dict) -> Scope:
    TABLES_ALT[sc.key] = sc
    sc.extra.update(spec)
    return sc


def _top(frag: str) -> Dim:
    return Dim("top", "post", {"high": Val("any", frag), "any": Val(None, "")})


def _place(frag: str, stem: str) -> Dim:
    return Dim("place", "place", {"place": Val(None, frag, stem)})


# Each context: the study sentences (with {n}, {m}, {cut}), the table's row and
# column labels, and the ranges its numbers come from. `cut` is the lower edge
# of the rows, `step` how far the second row starts above it; `lo` is the lower
# edge of the columns (a range and a step), `width` the columns' band width.

_add(Scope(
    key="alt_reefs", pronoun="that",
    unit="reefs", article="All ",
    dims=(_top(" that had {hi} or more fish species"),
          _place(" in the marine park", "all the reefs in a certain marine park")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "To learn whether the depth of a coral reef is related to the "
                    "number of fish species living on it, a marine biologist "
                    "selected {n} reefs at random from {frm}. The table summarizes "
                    "the data for the {m} reefs in the sample that were at least "
                    "{cut} meters deep."},
    ask="Which of the following is the largest population to which the results of "
        "the study can be generalized?",
    frame={"top": "any", "place": "place"},
    sample="The {n} reefs in the sample",
    subsample="The {m} reefs in the sample that were at least {cut} meters deep",
    nrange=(40, 80), nstep=5),
    dict(rowhead="Depth", rows=("{cut} to {cut2} meters", "More than {cut2} meters"),
         cols=("{lo} to {mid} species", "{hi} or more species"),
         cut=(8, 12), step=(4, 6), lo=(8, 16, 2), width=(8, 10, 12)))

_add(Scope(
    key="alt_restaurants", pronoun="that",
    unit="restaurants", article="All ",
    dims=(_top(" that received {hi} or more online reviews per month"),
          _place(" in the city", "all the restaurants in a certain city")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "For a study of whether the number of years a restaurant has "
                    "been open is related to the number of online reviews it "
                    "receives each month, {n} restaurants were selected at random "
                    "from {frm}. Of the restaurants in the sample, {m} had been open "
                    "for at least {cut} years, and their data are shown in the "
                    "table."},
    ask="Which of the following is the largest population to which the results of "
        "the study can be generalized?",
    frame={"top": "any", "place": "place"},
    sample="The {n} restaurants in the sample",
    subsample="The {m} restaurants in the sample that had been open for at least "
              "{cut} years",
    nrange=(50, 90), nstep=5),
    dict(rowhead="Years open", rows=("{cut} to {cut2} years", "More than {cut2} years"),
         cols=("{lo} to {mid} reviews", "{hi} or more reviews"),
         cut=(6, 10), step=(4, 6), lo=(10, 30, 5), width=(10, 15, 20)))

_add(Scope(
    key="alt_homework",
    unit="students", article="All ",
    dims=(_top(" who spend {hi} or more hours on homework each week"),
          _place(" at the high school", "all the students at a certain high school")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "Each of {n} students selected at random from {frm} reported "
                    "how many hours they sleep on a school night and how many hours "
                    "they spend on homework each week. The table shows the "
                    "responses of the {m} students in the sample who sleep at least "
                    "{cut} hours on a school night."},
    ask="Based on the design of the study, what is the largest population to which "
        "its results can be applied?",
    frame={"top": "any", "place": "place"},
    sample="The {n} students in the sample",
    subsample="The {m} students in the sample who sleep at least {cut} hours on a "
              "school night",
    nrange=(60, 120), nstep=10),
    dict(rowhead="Hours of sleep", rows=("{cut} to {cut2} hours", "More than {cut2} hours"),
         cols=("{lo} to {mid} hours of homework", "{hi} or more hours of homework"),
         cut=(7, 7), step=(1, 1), lo=(2, 5, 1), width=(5, 6, 8)))

_add(Scope(
    key="alt_soccer",
    unit="players", article="All ",
    dims=(_top(" who scored {hi} or more goals in the season"),
          _place(" in the league", "all the players in the league")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "In a regional youth soccer league, a coach wanted to know "
                    "whether players with more seasons of experience score more "
                    "goals. She selected {n} players at random from {frm}. The table "
                    "gives the season totals for the {m} players in the sample who "
                    "had played for at least {cut} seasons."},
    ask="What is the largest group to which the results of the study can be "
        "generalized?",
    frame={"top": "any", "place": "place"},
    sample="The {n} players in the sample",
    subsample="The {m} players in the sample who had played for at least {cut} "
              "seasons",
    nrange=(40, 80), nstep=5),
    dict(rowhead="Seasons played", rows=("{cut} to {cut2} seasons",
                                         "More than {cut2} seasons"),
         cols=("{lo} to {mid} goals", "{hi} or more goals"),
         cut=(3, 4), step=(2, 3), lo=(0, 2, 1), width=(4, 5, 6)))

_add(Scope(
    key="alt_farms", pronoun="that",
    unit="farms", article="All ",
    dims=(_top(" that produced {hi} or more bushels of corn per acre"),
          _place(" in the county", "all the farms in a certain county")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "Researchers measured the rainfall and the corn yield on {n} "
                    "farms selected at random from {frm}. The table shows the "
                    "results for the {m} farms in the sample that received at least "
                    "{cut} inches of rain during the growing season."},
    ask="Which of the following is the largest population to which the results of "
        "the study can be generalized?",
    frame={"top": "any", "place": "place"},
    sample="The {n} farms in the sample",
    subsample="The {m} farms in the sample that received at least {cut} inches of "
              "rain during the growing season",
    nrange=(50, 90), nstep=5),
    dict(rowhead="Rainfall", rows=("{cut} to {cut2} inches", "More than {cut2} inches"),
         cols=("{lo} to {mid} bushels per acre", "{hi} or more bushels per acre"),
         cut=(12, 16), step=(3, 4), lo=(120, 150, 10), width=(30, 40)))

_add(Scope(
    key="alt_parks", pronoun="that",
    unit="parks", article="All ",
    dims=(_top(" that had {hi} or more visitors on a typical Saturday"),
          _place(" in the city", "all the parks in the city")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "A city’s parks department randomly selected {n} parks from "
                    "{frm}. For each park, the department recorded its area and the "
                    "number of visitors on a typical Saturday. The table shows these "
                    "data for the {m} parks in the sample that cover at least {cut} "
                    "acres."},
    ask="Which of the following is the largest population to which the results can "
        "be applied?",
    frame={"top": "any", "place": "place"},
    sample="The {n} parks in the sample",
    subsample="The {m} parks in the sample that cover at least {cut} acres",
    nrange=(50, 80), nstep=5),
    dict(rowhead="Area", rows=("{cut} to {cut2} acres", "More than {cut2} acres"),
         cols=("{lo} to {mid} visitors", "{hi} or more visitors"),
         cut=(4, 8), step=(4, 6), lo=(100, 300, 50), width=(100, 150, 200)))

_add(Scope(
    key="alt_music",
    unit="students", article="All ",
    dims=(_top(" who practiced {hi} or more hours each week"),
          _place(" at the music school", "all the students enrolled at the school")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "Do music students who have taken lessons for more years practice "
                    "longer each week? To find out, a music school selected {n} "
                    "students at random from {frm}. The table shows the data for the "
                    "{m} students in the sample who had taken lessons for at least "
                    "{cut} years."},
    ask="What is the largest group to which the results of the study can be "
        "generalized?",
    frame={"top": "any", "place": "place"},
    sample="The {n} students in the sample",
    subsample="The {m} students in the sample who had taken lessons for at least "
              "{cut} years",
    nrange=(50, 90), nstep=5),
    dict(rowhead="Years of lessons", rows=("{cut} to {cut2} years",
                                           "More than {cut2} years"),
         cols=("{lo} to {mid} hours per week", "{hi} or more hours per week"),
         cut=(4, 6), step=(2, 3), lo=(1, 3, 1), width=(4, 5, 6)))

_add(Scope(
    key="alt_subway",
    unit="riders", article="All ",
    dims=(_top(" who took {hi} or more subway trips in the month"),
          _place(" with a monthly pass for the subway",
                 "all the riders with a monthly pass for the city’s subway")),
    order=("pre", "unit", "place", "post"),
    draw={"random": "A transit agency randomly selected {n} riders from {frm}. "
                    "Each rider in the sample reported the distance from home to "
                    "work and the number of subway trips taken in one month. The "
                    "table gives the data for the {m} riders in the sample who live "
                    "at least {cut} miles from work."},
    ask="Which of the following is the largest population to which the results of "
        "the survey can be applied?",
    frame={"top": "any", "place": "place"},
    sample="The {n} riders in the sample",
    subsample="The {m} riders in the sample who live at least {cut} miles from work",
    nrange=(60, 100), nstep=5),
    dict(rowhead="Distance from work", rows=("{cut} to {cut2} miles",
                                             "More than {cut2} miles"),
         cols=("{lo} to {mid} trips", "{hi} or more trips"),
         cut=(5, 8), step=(3, 5), lo=(20, 30, 2), width=(10, 15, 20)))


def generalize_table_alt(rng: random.Random, seed: int, *, ctx=None, n=None,
                         cut=None, cut2=None, lo=None, width=None, counts=None,
                         wrongs=None, tier="hard"):
    """The largest population a study reaches, with a table of part of its sample."""
    sc = (TABLES_ALT[ctx] if ctx is not None
          else TABLES_ALT[rng.choice(sorted(TABLES_ALT))])
    e = sc.extra
    cut = int(cut) if cut is not None else rng.randint(*e["cut"])
    cut2 = int(cut2) if cut2 is not None else cut + rng.randint(*e["step"])
    a0, a1, astep = e["lo"]
    lo = int(lo) if lo is not None else rng.randrange(a0, a1 + 1, astep)
    width = int(width) if width is not None else rng.choice(e["width"])
    hi = lo + width
    mid = hi - 1
    if not cut < cut2 or not lo < mid < hi:
        raise ItemError("the table's bands must not overlap")

    if counts is None:
        counts = (rng.randrange(3, 10), rng.randrange(2, 8),
                  rng.randrange(2, 8), rng.randrange(6, 20))
    a, b, c, d = (int(v) for v in counts)
    m = a + b + c + d
    lo_n, hi_n = sc.nrange
    n = (int(n) if n is not None
         else rng.randrange(max(lo_n, (m + 5 + sc.nstep - 1) // sc.nstep * sc.nstep),
                            hi_n + 1, sc.nstep))
    if n <= m:
        raise ItemError("the table reports a part of the sample, so it is smaller")
    if min(a + b, c + d, a + c, b + d) <= 0:
        raise ItemError("an empty row or column in the table")

    extra = dict(cut=cut, cut2=cut2, lo=lo, mid=mid, hi=hi, m=m)
    frame = dict(sc.frame)
    stem = (sc.draw["random"].format(n=n, frm=sc.dim("place").values["place"].stem,
                                     **extra)
            + " " + sc.ask)
    col1, col2 = (s.format(**extra) for s in e["cols"])
    row1, row2 = (s.format(**extra) for s in e["rows"])
    table = [[e["rowhead"], col1, col2, "Total"],
             [row1, str(a), str(b), str(a + b)],
             [row2, str(c), str(d), str(c + d)],
             ["Total", str(a + c), str(b + d), str(m)]]
    return _build(sc, rng, seed, "esc.generalize_table_alt1", tier, n, "random",
                  frame, wrongs, extra, stem, table=table)
