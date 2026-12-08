"""Math wave m2: second and third wordings, and two more kinds of hard question.

  ovd.line_read_alt1, _alt2       the parent's question (which x-value sits lowest, or
                                  highest, on a line graph of one variable's
                                  distribution) in new situations: ages, shoe sizes,
                                  trout lengths, quiz scores, heights, trunk diameters
  ovd.hist_mean_gap_alt1, _alt2   the parent's question (how close, or how far apart,
                                  can two means be when the values hide in intervals)
                                  in new situations: orchards, bowling, typing,
                                  batteries, basketball, tomatoes
  ovd.freq_stat_hard1             a frequency table whose frequencies are a, 2a, 3a, ...
                                  for an unknown positive integer a (official item 3.2):
                                  the key insight is that a cancels
  ovd.table_stat_hard1            the median of a few rows of a table against the stated
                                  median of the whole population (official item 3.8)

Nothing here is called by an older template, and nothing older is edited: the
line graph and histogram builders are copies of the parents' under new names,
taking a frame of their own, with the parents' named wrong answers.

The key letter. Options print in ascending order, so where the key falls
depends on which three wrong answers are shown. `spread_pick` chooses three
named ones so that the key lands on each letter about equally often over many
draws; every option is still a named mistake, and the order is still ascending.
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis
from ....plot import chart_series, histograms
from ..common import count_word, mean, median, num_str, ordinal, q, round_to, values_line
from .kinds import nth_point

__all__ = ["line_read_alt1", "line_read_alt2", "hist_mean_gap_alt1",
           "hist_mean_gap_alt2", "freq_stat_hard1", "table_stat_hard1", "spread_pick"]


# ------------------------------------------------------------ the options

def _surface(text: str) -> tuple:
    return ("/" in text, "." in text, text.strip().startswith("-"))


def spread_pick(rng: random.Random, key, pool: list[Mis], show, zero_ok: bool = False,
                tilt=(1, 1, 1, 1)):
    """Four options, ascending, the key and three named wrong answers.

    The first wrong answer in `pool` order wins when two print the same. Of
    every usable set of three, one is drawn so that each letter the key can
    reach is equally likely, and so that the key is never the only option of
    its printed shape (the only decimal among whole numbers). `tilt` is for a
    question whose key is small beside most of its wrong answers, so that few
    draws can put it late in the list: a later letter, when it is reachable,
    is then weighted up (`tilt` holds a weight per letter) to even out the
    letters overall.
    """
    kv = q(key)
    seen, usable = {show(kv)}, []
    for m in pool:
        if m.value is None:
            continue
        v = q(m.value)
        if v < 0 or (v == 0 and not zero_ok) or v == kv:
            continue
        s = show(v)
        if s in seen:
            continue
        seen.add(s)
        usable.append((v, m.reason))
    want = _surface(show(kv))
    by_pos: dict[int, list] = {}
    for combo in itertools.combinations(usable, 3):
        if want not in [_surface(show(v)) for v, _ in combo]:
            continue
        by_pos.setdefault(sum(1 for v, _ in combo if v < kv), []).append(combo)
    if not by_pos:
        raise ItemError("fewer than three named wrong answers fit this draw")
    reach = sorted(by_pos)
    pos = rng.choices(reach, weights=[tilt[p] for p in reach])[0]
    combo = rng.choice(by_pos[pos])
    opts = sorted([(kv, "")] + list(combo), key=lambda t: t[0])
    choices = [show(v) for v, _ in opts]
    if len(set(choices)) != 4:
        raise ItemError(f"two options print the same: {choices}")
    letter = "ABCD"[[v for v, _ in opts].index(kv)]
    return choices, list(choices), [r for _, r in opts], letter


# ============================================== ovd.line_read alternates (easy)
#
# As in the parent, each graph is the distribution of one variable (an age, a
# size, a year made), not a quantity tracked over time. `span` bounds the
# plotted values, `gap` is how far the extreme point sits from every other
# point: at least two gridlines, so the lowest (or highest) point is plain
# (one gridline for a "peak" frame, whose neighbors fall away from the peak).
# A frame with "shape": "peak" is a measurement (a size, a length, a score)
# whose counts rise to one most common value and fall away on both sides, so
# its graph is drawn that way and asks only for the most common value: the
# least common one of such a shape sits at an end of the graph.

LINE_ALT1 = [
    {"intro": "At a charity run, the organizers recorded the age, in years, of each "
              "runner from {x0} to {x1} years old. The line graph shows the number of "
              "these runners at each age.",
     "xlabel": "Age (years)", "ylabel": "Number of runners", "at": "age {x}",
     "count": (8, 10), "start": (18, 30), "span": (3, 34), "top": 35, "ystep": 5,
     "gap": 10,
     "least": "Which age has the fewest runners?",
     "most": "Which age has the most runners?"},
    {"intro": "A shoe store sorted the pairs of running shoes it sold in one month by "
              "shoe size, from size {x0} to size {x1}. The line graph shows the number "
              "of pairs sold in each size.",
     "xlabel": "Shoe size", "ylabel": "Number of pairs sold", "at": "size {x}",
     "count": (8, 9), "start": (4, 6), "span": (2, 44), "top": 45, "ystep": 5,
     "gap": 5, "shape": "peak",
     "most": "In which shoe size did the store sell the most pairs?"},
    {"intro": "During a fishing derby, a park ranger measured the length, to the nearest "
              "inch, of each trout caught in a lake. The line graph shows how many of "
              "the trout had each length from {x0} to {x1} inches.",
     "xlabel": "Length (inches)", "ylabel": "Number of trout", "at": "{x} inches",
     "count": (8, 10), "start": (7, 10), "span": (2, 38), "top": 40, "ystep": 5,
     "gap": 5, "shape": "peak",
     "most": "Which length, in inches, was the most common among the trout?"},
]

LINE_ALT2 = [
    {"intro": "Each student in a statistics course took a quiz that was scored from "
              "{x0} to {x1} points, in whole points. The line graph shows the number of "
              "students who earned each score.",
     "xlabel": "Score (points)", "ylabel": "Number of students", "at": "a score of {x}",
     "count": (9, 10), "start": (1, 1), "span": (1, 24), "top": 25, "ystep": 2,
     "gap": 2, "shape": "peak",
     "most": "Which score was earned by the most students?"},
    {"intro": "For a garden contest, the height of each sunflower entered was measured "
              "to the nearest foot. The line graph shows how many of the sunflowers had "
              "each height from {x0} to {x1} feet.",
     "xlabel": "Height (feet)", "ylabel": "Number of sunflowers", "at": "{x} feet",
     "count": (8, 9), "start": (3, 4), "span": (1, 29), "top": 30, "ystep": 2,
     "gap": 2, "shape": "peak",
     "most": "Which height, in feet, is the most common among the sunflowers?"},
    {"intro": "Of the bicycles in a city's bike-share program, the line graph shows the "
              "number that were manufactured in each year from {x0} to {x1}.",
     "xlabel": "Year manufactured", "ylabel": "Number of bicycles", "at": "{x}",
     "count": (8, 10), "start": (2008, 2014), "span": (20, 148), "top": 150,
     "ystep": 10, "gap": 20,
     "least": "In which year was the smallest number of the program's bicycles "
              "manufactured?",
     "most": "In which year was the greatest number of the program's bicycles "
             "manufactured?"},
    {"intro": "A tree farm measured the trunk diameter, to the nearest inch, of each "
              "pine tree in one field. The line graph shows the number of trees with each "
              "diameter from {x0} to {x1} inches.",
     "xlabel": "Trunk diameter (inches)", "ylabel": "Number of trees",
     "at": "{x} inches", "count": (8, 10), "start": (4, 8), "span": (5, 95),
     "top": 100, "ystep": 10, "gap": 10, "shape": "peak",
     "most": "For which trunk diameter, in inches, does the field have the most trees?"},
]


TILT_PEAK = (3, 1, 1, 3)        # spread_pick's weights, measured over seeds 0 to 999


def _line_read_frame(rng: random.Random, seed: int, name: str, kind: str,
                     frames: list[dict]) -> Item:
    """The parent ovd.line_read, drawn in a frame of its own."""
    fr = rng.choice(frames)
    ask = rng.choice(["least", "most"]) if "least" in fr else "most"
    n = rng.randint(*fr["count"])
    x0 = rng.randint(*fr["start"])
    xs = list(range(x0, x0 + n))
    lo, hi = fr["span"]
    gap, third = fr["gap"], (hi - lo) // 3
    ext = rng.randrange(n)
    if fr.get("shape") == "peak":
        # one most common value, falling away gently on one side and steeply on
        # the other, as a skewed measurement does
        ext = rng.randrange(1, n - 1)
        e = rng.randint(hi - third, hi)
        vals = [lo] * n
        drop = max(2, (hi - lo) // n)
        soft = rng.choice([-1, 1])
        g = rng.randint(gap, gap + 2)
        steep = rng.randint(g + drop + 1, g + drop + 1 + third // 2)
        for way in (-1, 1):
            v, i = e - (g if way == soft else steep), ext + way
            while 0 <= i < n:
                vals[i] = max(lo, v)
                v -= rng.randint(1, drop) if way == soft else rng.randint(drop, 2 * drop)
                i += way
    elif ask == "least":
        e = rng.randint(lo, lo + third)
        vals = [rng.randint(e + gap, hi) for _ in xs]
    else:
        e = rng.randint(hi - third, hi)
        vals = [rng.randint(lo, e - gap) for _ in xs]
    vals[ext] = e
    vals = [F(v) for v in vals]
    sign = 1 if ask == "least" else -1
    ranked = sorted(range(n), key=lambda i: sign * vals[i])
    first, second = ranked[0], ranked[1]
    if abs(vals[first] - vals[second]) < gap:
        raise ItemError("the extreme point is too close to the next one to tell apart")
    x = xs[first]
    pt, other = ("lowest", "highest") if ask == "least" else ("highest", "lowest")
    # the parent's named wrong answers, in the parent's words
    cands = [
        Mis(f"read the point just to the left of the {pt} one",
            E(x - 1) if first > 0 else None),
        Mis(f"read the point just to the right of the {pt} one",
            E(x + 1) if first < n - 1 else None),
        Mis(nth_point(vals, ranked, 1, pt), E(xs[second])),
        Mis(nth_point(vals, ranked, 2, pt),
            E(xs[ranked[2]]) if vals[ranked[2]] != vals[second] else None),
        Mis("read the first point on the graph instead of comparing the heights of the "
            "points", E(xs[0]) if first != 0 else None),
        Mis("read the last point on the graph instead of comparing the heights of the "
            "points", E(xs[-1]) if first != n - 1 else None),
        Mis(f"picked the {other} point instead",
            E(xs[ranked[-1]]) if vals[ranked[-1]] != vals[ranked[-2]] else None),
    ]
    # a peak's wrong answers crowd around it, so few draws can put the key
    # first or last: those letters are weighted up when a draw can reach them
    choices, latex, reasons, letter = spread_pick(
        rng, E(x), cands, lambda v: str(int(v)),
        tilt=TILT_PEAK if fr.get("shape") == "peak" else (1, 1, 1, 1))
    figure = chart_series(list(zip(xs, vals)), x0=xs[0], x1=xs[-1], y0=0, y1=fr["top"],
                          xstep=1, ystep=fr["ystep"], xgroup=False, xlabel=fr["xlabel"],
                          ylabel=fr["ylabel"], width=460)
    stem = f"{fr['intro'].format(x0=xs[0], x1=xs[-1])} {fr[ask]}"
    P = {"kind": kind, "years": xs, "values": [float(v) for v in vals], "ask": ask}
    rationale = (f"The {pt} point on the graph is at {fr['at'].format(x=x)}, where the "
                 f"graph shows {num_str(vals[first])}; every other point is "
                 f"{'higher' if ask == 'least' else 'lower'}.")
    return Item(name, "reading a line graph", "easy", seed, stem, "mcq", E(x), letter,
                rationale, choices, reasons, latex, figure=figure, params=P)


def line_read_alt1(rng: random.Random, seed: int) -> Item:
    return _line_read_frame(rng, seed, "ovd.line_read_alt1", "ovd_line_read_alt1",
                            LINE_ALT1)


def line_read_alt2(rng: random.Random, seed: int) -> Item:
    return _line_read_frame(rng, seed, "ovd.line_read_alt2", "ovd_line_read_alt2",
                            LINE_ALT2)


# ========================================== ovd.hist_mean_gap alternates (hard)
#
# Every frame says the values are whole numbers and that an interval holds its
# left endpoint but not its right one: the question cannot be answered without
# both. `up` is the data set drawn higher on the scale, when the story fixes it.

GAP_ALT1 = [
    {"intro": "An agronomist counted the apples on each of {n} trees in orchard A and "
              "on each of {n} trees in orchard B. The histograms summarize the two sets "
              "of counts; each interval includes its left endpoint but not its right "
              "endpoint.",
     "titles": ("Orchard A", "Orchard B"),
     "names": ("orchard A", "orchard B"), "value": "count", "xlabel": "Number of apples",
     "start": (100, 180), "widths": (10, 20), "up": None, "unit": "",
     "smallest": "What is the smallest possible difference between the mean number of "
                 "apples per tree in orchard A and the mean number in orchard B?",
     "largest": "What is the largest possible difference between the mean number of "
                "apples per tree in orchard A and the mean number in orchard B?"},
    {"intro": "Each of the {n} bowlers in a league bowled one game in the first week of "
              "the season and one game in the final week. Every score is a whole number, "
              "and in the histograms of the scores, an interval such as {e0} to {e1} "
              "includes {e0} but not {e1}.",
     "titles": ("First week", "Final week"),
     "names": ("first-week", "final-week"), "value": "score", "xlabel": "Score", "start": (90, 140),
     "widths": (10, 20), "up": 1, "unit": "points",
     "smallest": "Based on the histograms, what is the least possible difference, in "
                 "points, between the mean score in the final week and the mean score "
                 "in the first week?",
     "largest": "Based on the histograms, what is the greatest possible difference, in "
                "points, between the mean score in the final week and the mean score "
                "in the first week?"},
    {"intro": "Before and after a typing course, each of {n} students took a one-minute "
              "typing test, and the number of words each student typed was recorded. "
              "In the histograms, each interval includes its lower endpoint but not its "
              "upper endpoint.",
     "titles": ("Before the course", "After the course"),
     "names": ("before-course", "after-course"), "value": "count", "xlabel": "Words typed",
     "start": (20, 40), "widths": (5, 10), "up": 1, "unit": "words",
     "smallest": "What is the minimum possible difference, in words, between the mean "
                 "number of words typed after the course and the mean number typed "
                 "before it?",
     "largest": "What is the maximum possible difference, in words, between the mean "
                "number of words typed after the course and the mean number typed "
                "before it?"},
]

GAP_ALT2 = [
    {"intro": "An engineer tested {n} batteries of type A and {n} batteries of type B, "
              "recording how long each battery lasted to the nearest whole hour. In "
              "each histogram, an interval includes its left endpoint but not its "
              "right endpoint.",
     "titles": ("Type A", "Type B"),
     "names": ("type A", "type B"), "value": "battery life", "xlabel": "Battery life (hours)",
     "start": (20, 60), "widths": (5, 10), "up": None, "unit": "hours",
     "smallest": "What is the smallest possible difference, in hours, between the mean "
                 "battery life of the type A batteries and that of the type B "
                 "batteries?",
     "largest": "What is the largest possible difference, in hours, between the mean "
                "battery life of the type A batteries and that of the type B "
                "batteries?"},
    {"intro": "Two basketball teams each played {n} games in a season. The histograms "
              "summarize the number of points each team scored per game, where an "
              "interval such as {e0} to {e1} includes {e0} but not {e1}.",
     "titles": ("Team A", "Team B"),
     "names": ("team A", "team B"), "value": "score", "xlabel": "Points scored", "start": (50, 75),
     "widths": (5, 10), "up": None, "unit": "points",
     "smallest": "Based on the histograms, which of the following is the least possible "
                 "difference between the two teams' mean numbers of points per game?",
     "largest": "Based on the histograms, which of the following is the greatest "
                "possible difference between the two teams' mean numbers of points per "
                "game?"},
    {"intro": "To compare two greenhouses, a grower weighed {n} tomatoes from each one, "
              "rounding each mass to the nearest gram. Each interval in the histograms "
              "includes its left endpoint but not its right endpoint.",
     "titles": ("Greenhouse 1", "Greenhouse 2"),
     "names": ("greenhouse 1", "greenhouse 2"), "value": "mass", "xlabel": "Mass (grams)",
     "start": (100, 160), "widths": (10, 20), "up": None, "unit": "grams",
     "smallest": "What is the smallest possible difference, in grams, between the mean "
                 "mass of the tomatoes from greenhouse 1 and the mean mass of the "
                 "tomatoes from greenhouse 2?",
     "largest": "What is the largest possible difference, in grams, between the mean "
                "mass of the tomatoes from greenhouse 1 and the mean mass of the "
                "tomatoes from greenhouse 2?"},
]


def _hist_gap_frame(rng: random.Random, seed: int, name: str, kind: str,
                    frames: list[dict]) -> Item:
    """The parent ovd.hist_mean_gap, drawn in a frame of its own."""
    fr = rng.choice(frames)
    ask = rng.choice(["smallest", "largest"])
    width = rng.choice(fr["widths"])
    start = rng.randint(*fr["start"]) // width * width
    s = rng.choice([1, 2])
    occupied = [rng.randint(2, 12) for _ in range(rng.randint(3, 4))]
    low, high = occupied + [0] * s, [0] * s + occupied
    up = fr["up"] if fr["up"] is not None else rng.randrange(2)
    counts_a, counts_b = (low, high) if up == 1 else (high, low)
    n = sum(occupied)
    edges = [start + i * width for i in range(len(counts_a) + 1)]

    def bounds(counts):
        return (F(sum(edges[i] * c for i, c in enumerate(counts)), n),
                F(sum((edges[i + 1] - 1) * c for i, c in enumerate(counts)), n))

    (alo, ahi), (blo, bhi) = bounds(counts_a), bounds(counts_b)
    small = max(F(0), alo - bhi, blo - ahi)
    large = max(ahi - blo, bhi - alo)
    key = small if ask == "smallest" else large
    if key.denominator != 1:
        raise ItemError("the answer is not a whole number")
    shift = abs(F(sum(e * c for e, c in zip(edges, counts_a)), n)
                - F(sum(e * c for e, c in zip(edges, counts_b)), n))
    # the parent's four named wrong answers, then the one the official item's
    # 0 stands for: letting a value reach the right endpoint its interval leaves out
    cands = [
        Mis("used the distance the intervals moved, as if every value sat at the same "
            "place in its interval", E(shift)),
        Mis("gave the number of values in each data set", E(n)),
        Mis("found the largest possible difference instead" if ask == "smallest" else
            "found the smallest possible difference instead",
            E(large if ask == "smallest" else small)),
        Mis("gave the room inside one interval, one less than its width", E(width - 1)),
        Mis("let a value equal the right endpoint of its interval, which the interval "
            "does not include", E(shift - width if ask == "smallest" else shift + width)),
    ]
    choices, latex, reasons, letter = spread_pick(rng, E(key), cands, num_str,
                                                  zero_ok=True)
    ta, tb = fr["titles"]
    figure = histograms(edges, [counts_a, counts_b], [ta, tb], xlabel=fr["xlabel"])
    stem = (f"{fr['intro'].format(n=n, e0=edges[0], e1=edges[1])} {fr[ask]}")
    P = {"kind": kind, "ask": ask, "edges": edges, "counts_a": list(counts_a),
         "counts_b": list(counts_b)}
    na, nb = fr["names"]
    hi_t, lo_t = (nb, na) if up == 1 else (na, nb)
    moved = "one interval" if s == 1 else f"{count_word(s)} intervals"
    v = fr["value"]
    rationale = (f"The {hi_t} histogram is the {lo_t} histogram moved {moved}, or "
                 f"{num_str(shift)}, to the right. Each {v} is a whole number from the "
                 f"left endpoint of its interval up to {width - 1} more than that, so the "
                 f"means are closest when every {hi_t} {v} is as low as its interval "
                 f"allows and every {lo_t} {v} is as high as possible: "
                 f"{num_str(shift)} − {width - 1} = {num_str(small)}. They are farthest "
                 f"apart the other way round: {num_str(shift)} + {width - 1} = "
                 f"{num_str(large)}.")
    return Item(name, "what a histogram allows", "hard", seed, stem, "mcq", E(key),
                letter, rationale, choices, reasons, latex, figure=figure, params=P)


def hist_mean_gap_alt1(rng: random.Random, seed: int) -> Item:
    return _hist_gap_frame(rng, seed, "ovd.hist_mean_gap_alt1",
                           "ovd_hist_mean_gap_alt1", GAP_ALT1)


def hist_mean_gap_alt2(rng: random.Random, seed: int) -> Item:
    return _hist_gap_frame(rng, seed, "ovd.hist_mean_gap_alt2",
                           "ovd_hist_mean_gap_alt2", GAP_ALT2)


# ================================================ ovd.freq_stat_hard1 (hard)
#
# Official item 3.2: the frequencies are a, 2a, 3a, ... for a positive integer a
# the stem never fixes. Every frequency scales together, so the mean and the
# median do not depend on a; seeing that is the whole question. Only wrong
# answers that do not depend on a either can be printed.

def _run(lo, hi, k_lo, k_hi, step=1):
    """k values from lo to hi (a step apart at the least), the values a table lists."""
    def draw(rng):
        return sorted(rng.sample(range(lo, hi + 1, step), rng.randint(k_lo, k_hi)))
    return draw


SYM_FRAMES = [
    {"intro": "A librarian recorded the number of books each member of a reading club "
              "borrowed in March. The frequency table summarizes the data, where {v} is "
              "a positive integer.",
     "head": "Number of books", "stat": "the {s} number of books borrowed",
     "short": "the {s} number", "values": _run(0, 8, 4, 5)},
    {"intro": "For a science project, students planted 10 seeds in each of several pots "
              "and counted how many seeds sprouted in each pot. In the table that "
              "summarizes the counts, {v} is a positive integer.",
     "head": "Seeds sprouted", "stat": "the {s} number of seeds that sprouted per pot",
     "short": "the {s} number", "values": _run(2, 10, 4, 6)},
    {"intro": "The table shows the distribution of the number of goals a soccer team "
              "scored in each of its games last season. Each frequency is written in "
              "terms of {v}, where {v} is a positive integer.",
     "head": "Goals scored", "stat": "the {s} number of goals scored per game",
     "short": "the {s} number", "values": _run(0, 6, 4, 5)},
    {"intro": "Each household on a street reported how many people live in it. In the "
              "frequency table of these reports, {v} represents a positive integer.",
     "head": "Number of people", "stat": "the {s} number of people per household",
     "short": "the {s} number", "values": _run(1, 8, 4, 6)},
    {"intro": "A quality inspector measured the length, in millimeters, of each bolt in "
              "a bin of assorted bolts. The frequencies in the table are given in terms of {v}, where "
              "{v} is a positive integer.",
     "head": "Length (millimeters)", "stat": "the {s} length of the bolts",
     "short": "the {s} length", "values": _run(20, 40, 4, 5, step=2)},
    {"intro": "During one month, a dental clinic recorded the number of cavities found "
              "at each patient's checkup. In the frequency table, {v} is a positive "
              "integer.",
     "head": "Number of cavities", "stat": "the {s} number of cavities per patient",
     "short": "the {s} number", "values": _run(0, 5, 4, 5)},
    {"intro": "A quiz was scored in whole points, and the frequency table shows how many "
              "students earned each score, where {v} is a positive integer.",
     "head": "Score (points)", "stat": "the {s} score", "short": "the {s} score",
     "values": _run(3, 10, 4, 6)},
]

SYM_LETTERS = ("a", "a", "k", "n")
TILT_FREQ = (1, 1, 3, 10)       # spread_pick's weights, measured over seeds 0 to 999
TILT_GAP = (1, 0.8, 1.5, 3)     # the same, for the mean against the median


def _expand_sym(values, coefs, a=1) -> list[F]:
    out: list[F] = []
    for v, c in zip(values, coefs):
        out += [F(v)] * (c * a)
    return out


def _short(v: F) -> bool:
    """A whole number or a decimal of at most two places."""
    return (v * 100).denominator == 1


def freq_stat_hard1(rng: random.Random, seed: int) -> Item:
    fr = rng.choice(SYM_FRAMES)
    ask = rng.choice(["gap", "gap", "mean", "median"])
    var = rng.choice(SYM_LETTERS)
    values = fr["values"](rng)
    coefs = [rng.randint(1, 4) for _ in values]
    data = _expand_sym(values, coefs)
    mu, med = mean(data), median(data)
    for a in (2, 3, 5):
        scaled = _expand_sym(values, coefs, a)
        if mean(scaled) != mu or median(scaled) != med:
            raise ItemError("the answer moves with the unknown")
    vals = [F(v) for v in values]
    top = max(coefs)
    mo = vals[coefs.index(top)] if coefs.count(top) == 1 else None
    stat = lambda s: fr["stat"].format(s=s)
    short = lambda s: fr["short"].format(s=s)
    unweighted = mean(vals)
    if ask == "gap":
        if mu == med:
            raise ItemError("the mean equals the median")
        big, small = ("mean", "median") if mu > med else ("median", "mean")
        key = abs(mu - med)
        below = [v for v in vals if v < med]
        above = [v for v in vals if v > med]
        # Only the measure the question names first is offered on its own:
        # printing the mean, the median and their difference side by side
        # would let a student find the key without the table.
        cands = [
            Mis("assumed the mean and the median are equal, as they are when the "
                "frequencies are symmetric", F(0)),
            Mis("ignored the frequencies and compared the mean and the median of the "
                "values listed in the table", abs(unweighted - median(vals))),
            Mis("averaged the values in the table without weighting them by their "
                "frequencies, then compared that with the median", abs(unweighted - med)),
            Mis("used the value in the middle row of the table as the median, ignoring "
                "the frequencies", abs(mu - median(vals))),
            Mis("compared the mean with the most common value instead of the median",
                abs(mu - mo) if mo is not None else None),
            Mis(f"reported the {big} itself, not the difference", mu if big == "mean"
                else med),
            Mis("compared the greatest value with the median instead of the mean",
                abs(vals[-1] - med)),
            Mis("used the value in the row above the median's row as the median",
                abs(mu - below[-1]) if below else None),
            Mis("used the middle of the range of values as the median",
                abs(mu - (vals[0] + vals[-1]) / 2)),
            Mis("used the value in the row below the median's row as the median",
                abs(mu - above[0]) if above else None),
        ]
        question = rng.choice([f"How much greater is {stat(big)} than {short(small)}?",
                               f"By how much does {stat(big)} exceed {short(small)}?"])
        rationale = (f"Because every frequency is a multiple of {var}, the data are {var} "
                     f"copies of the data with frequencies {', '.join(map(str, coefs))}, "
                     f"so {var} does not change the mean or the median. With {var} = 1 "
                     f"there are {sum(coefs)} values totaling {num_str(sum(data, F(0)))}, "
                     f"so the mean is {num_str(mu)}; the median is {num_str(med)}. The "
                     f"{big} is greater by {num_str(key)}.")
        P_ask = f"{big}_minus_{small}"
    else:
        key = mu if ask == "mean" else med
        other = med if ask == "mean" else mu
        cands = [
            Mis("averaged the values themselves, forgetting the frequencies", unweighted),
            Mis("read the value in the middle row of the table instead of the middle of "
                "the data", median(vals)),
            Mis("read the value with the greatest frequency instead", mo),
            Mis(f"found the {'median' if ask == 'mean' else 'mean'} instead", other),
            Mis("averaged only the least and the greatest values",
                (vals[0] + vals[-1]) / 2),
            # a mean or a median lies between the least and the greatest value,
            # so a range below every value would be ruled out on sight
            Mis("found the range of the values instead",
                vals[-1] - vals[0] if vals[-1] - vals[0] >= vals[0] else None),
        ]
        if ask == "median":
            lower = [v for v in vals if v < med]
            upper = [v for v in vals if v > med]
            cands += [
                Mis("stopped one row short when counting down the frequencies to the "
                    "middle value", lower[-1] if lower else None),
                Mis("went one row too far when counting down the frequencies to the "
                    "middle value", upper[0] if upper else None),
            ]
        question = f"What is {stat(ask)}?"
        if ask == "mean":
            how = (f"With {var} = 1 there are {sum(coefs)} values totaling "
                   f"{num_str(sum(data, F(0)))}, so the mean is {num_str(mu)}.")
        else:
            how = (f"With {var} = 1 there are {sum(coefs)} values, and counting down the "
                   f"frequencies, the middle of them is {num_str(med)}.")
        rationale = (f"Because every frequency is a multiple of {var}, the answer is the "
                     f"same for every positive integer {var}. {how}")
        P_ask = ask
    if not _short(key):
        raise ItemError("the answer is not a short decimal")
    mistakes = [Mis(m.reason, E(m.value)) for m in cands
                if m.value is not None and _short(F(m.value))]
    choices, latex, reasons, letter = spread_pick(rng, E(key), mistakes, num_str,
                                                  zero_ok=ask == "gap",
                                                  tilt=TILT_GAP if ask == "gap"
                                                  else TILT_FREQ)
    table = [[fr["head"], "Frequency"]] + [
        [num_str(v), var if c == 1 else f"{c}{var}"] for v, c in zip(vals, coefs)]
    stem = f"{fr['intro'].format(v=var)} {question}"
    P = {"kind": "ovd_freq_stat_hard1", "values": [float(v) for v in vals],
         "coefs": list(coefs), "ask": P_ask}
    return Item("ovd.freq_stat_hard1", "frequency table", "hard", seed, stem, "mcq",
                E(key), letter, rationale, choices, reasons, latex, table=table,
                params=P)


# =============================================== ovd.table_stat_hard1 (hard)
#
# Official item 3.8: a table prints a handful of members of a larger group, in
# no order, and the stem states the median of the whole group. The question is
# the gap between the two medians: sort, find the middle row, subtract. The
# whole group's size is even, so its median is the mean of two tenths and ends
# in 0 or 5 hundredths.

MED_FRAMES = [
    {"intro": "A state has {N} counties. The table shows the percent of households with "
              "high-speed internet service in {nw} of these counties. The median percent "
              "for all {N} counties is {ref}%.",
     "label": "County {L}", "corner": "County", "head": "Percent of households",
     "suffix": "%", "N": (40, 90), "range": (620, 940), "reach": 50,
     "thing": "percent", "units": "counties"},
    {"intro": "A weather service has {N} stations in a region. The table shows the "
              "rainfall, in inches, measured in July at {nw} of the stations. For all "
              "{N} stations, the median July rainfall was {ref} inches.",
     "label": "Station {i}", "corner": "Station", "head": "Rainfall (inches)",
     "suffix": "", "N": (24, 60), "range": (12, 68), "reach": 16,
     "thing": "July rainfall", "units": "stations"},
    {"intro": "A coach timed each of the {N} runners on a track team in the 400-meter "
              "dash. The table shows the times, in seconds, of {nw} of the runners. The "
              "median time for all {N} runners was {ref} seconds.",
     "label": "Runner {i}", "corner": "Runner", "head": "Time (seconds)", "suffix": "",
     "N": (24, 40), "range": (520, 690), "reach": 40,
     "thing": "time", "units": "runners"},
    {"intro": "A testing lab measured the battery life, in hours, of {N} phone "
              "models. The table gives the results for {nw} of the models. The median "
              "battery life of all {N} models was {ref} hours.",
     "label": "Model {L}", "corner": "Phone model", "head": "Battery life (hours)",
     "suffix": "", "N": (30, 80), "range": (90, 230), "reach": 40,
     "thing": "battery life", "units": "models"},
]

TILT_TABLE = (1, 2, 3, 9)     # spread_pick's weights, measured over seeds 0 to 999

MED_ASKS = [
    "What is the difference between the median {thing} for the {nw} {units} in the "
    "table and the median {thing} for all {N} {units}?",
    "By how much does the median {thing} of the {nw} {units} shown in the table differ "
    "from the median for all {N} {units}?",
]


def table_stat_hard1(rng: random.Random, seed: int) -> Item:
    fr = rng.choice(MED_FRAMES)
    n = rng.choice([7, 7, 9])
    N = rng.randrange(fr["N"][0], fr["N"][1] + 1, 2)
    tenths = rng.sample(range(fr["range"][0], fr["range"][1] + 1), n)
    vals = [F(t, 10) for t in tenths]
    s = sorted(vals)
    mid = n // 2
    med = s[mid]
    # as in 3.8, the whole group's median sits near this one, within about two
    # places of it in the ordered list; it moves 0.05 at a time
    side = rng.choice([1, -1])
    if rng.random() < 0.7 and mean(vals) != med:
        side = 1 if mean(vals) > med else -1            # toward the table's mean
    step = abs(s[mid + 2 * side] - med)
    off = round_to(step * F(rng.randint(10, 200), 100) * 20, 0) / 20
    if not 0 < off <= F(fr["reach"], 20):
        raise ItemError("the stated median is too far from this one")
    ref = med + side * off
    if ref <= 0:
        raise ItemError("a median that is not positive")
    key = abs(med - ref)
    nw = str(n)
    if rng.random() < 0.5:
        ask = rng.choice(MED_ASKS).format(thing=fr["thing"], nw=n, units=fr["units"],
                                          N=N)
        P_ask = "difference"
    else:
        table_side = f"the {n} {fr['units']} in the table"
        all_side = f"all {N} {fr['units']}"
        hi, lo_ = (all_side, table_side) if ref > med else (table_side, all_side)
        ask = (f"How much greater is the median {fr['thing']} for {hi} than the median "
               f"{fr['thing']} for {lo_}?")
        P_ask = "all_minus_table" if ref > med else "table_minus_all"

    def gap(v):
        return abs(round_to(v, 2) - ref)

    cands = [
        Mis(f"found the mean of the {n} {fr['units']} instead of their median, then "
            f"took the difference", gap(mean(vals))),
        Mis("took the middle row of the table without putting the values in order "
            "first", gap(vals[mid])),
        Mis("averaged the middle value with the one below it, as if the count were even",
            gap((s[mid - 1] + s[mid]) / 2)),
        Mis("averaged the middle value with the one above it, as if the count were even",
            gap((s[mid] + s[mid + 1]) / 2)),
        Mis("stopped one value short when counting in to the middle of the ordered "
            "values", gap(s[mid - 1])),
        Mis("counted one value past the middle of the ordered values", gap(s[mid + 1])),
        Mis(f"compared the least value in the table, not the median, with the median "
            f"for all {N} {fr['units']}", gap(s[0])),
        Mis(f"compared the greatest value in the table, not the median, with the median "
            f"for all {N} {fr['units']}", gap(s[-1])),
    ]
    suffix = fr["suffix"]
    choices, latex, reasons, letter = spread_pick(
        rng, E(key), cands, lambda v: num_str(v) + suffix, tilt=TILT_TABLE)
    letters = "ABCDEFGHI"
    labels = [fr["label"].format(L=letters[i], i=i + 1) for i in range(n)]
    table = [[fr["corner"], fr["head"]]] + [[labels[i], num_str(vals[i], 1) + suffix]
                                            for i in range(n)]
    stem = (f"{fr['intro'].format(N=N, nw=nw, ref=num_str(ref))} {ask}")
    P = {"kind": "ovd_table_stat_hard1", "values": [float(v) for v in vals],
         "reference": float(ref), "ask": P_ask}
    rationale = (f"In order, the {n} values in the table are "
                 f"{values_line(s, 1)}, so their median is the {ordinal(mid + 1)} "
                 f"value, {num_str(med, 1)}{suffix}. The median for all {N} "
                 f"{fr['units']} is {num_str(ref)}{suffix}, and the two medians differ "
                 f"by {num_str(key)}{suffix}.")
    return Item("ovd.table_stat_hard1", "median from a table", "hard", seed, stem, "mcq",
                E(key), letter, rationale, choices, reasons, latex, table=table, params=P)
