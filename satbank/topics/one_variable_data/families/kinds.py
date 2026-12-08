"""New kinds of question from the Bluebook practice tests 4 to 11 (math wave m1, C2).

Each is a shape no older template could reproduce:

  ovd.table_gap        how much greater one row of a table is than another (easy)
  ovd.line_read        the year a line graph is lowest or highest (easy)
  ovd.grouped_median   which value could be the median of a grouped table (medium)
  ovd.dot_pair         two dot plots: their spreads, or what must be equal (medium, hard)
  ovd.hist_mean_gap    the smallest or largest gap two histograms allow between
                       two means (hard)
  ovd.append_compare   one value added to a table, a frequency table or a histogram:
                       what happens to the mean and the median (medium, hard)

Every chart is drawn from the numbers the answer is computed from.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ....plot import chart_series, dotplot, histograms
from ..common import assemble_num, mean, median, num_str, ordinal, q
from .compare import ONE_TWO, one_two_options

__all__ = ["table_gap", "line_read", "grouped_median", "dot_pair", "hist_mean_gap",
           "append_compare", "paired_dots"]

FILLER = "near-miss arithmetic slip"


def _pick(cands: dict, wrongs) -> list[Mis]:
    order = list(wrongs) if wrongs else list(cands)
    return [cands[k] for k in order if k in cands and cands[k].value is not None]


def _num_mcq(rng, name, skill, difficulty, seed, stem, key, mistakes, rationale, params,
             table=None, figure=None) -> Item:
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng)
    if any(r == FILLER for r in reasons):
        raise ItemError("a distractor with no named misconception")
    return Item(name, skill, difficulty, seed, stem, "mcq", key, letter, rationale,
                choices, reasons, latex, table=table, figure=figure, params=params)


def _text_mcq(name, skill, difficulty, seed, stem, options, reasons, letter, rationale,
              params, table=None, figure=None) -> Item:
    return Item(name, skill, difficulty, seed, stem, "mcq", E(0), letter, rationale,
                options, reasons, list(options), table=table, figure=figure,
                params=params)


def _variance(xs) -> F:
    mu = mean(xs)
    return sum(((q(x) - mu) ** 2 for x in xs), F(0)) / len(xs)


# =================================================== ovd.table_gap (easy)

GAP_FRAMES = [
    {"intro": "For a certain region, the table shows the average number of store "
              "employees in 2016 by type of store.",
     "corner": "Type of store", "head": "Average number of employees",
     "rows": [("Warehouse store", "warehouse stores", 250, 400),
              ("Department store", "department stores", 150, 240),
              ("Supermarket", "supermarkets", 60, 140),
              ("Convenience store", "convenience stores", 5, 30)],
     "ask": "Based on the table, how much greater was the average number of store "
            "employees in {a} than in {b}?"},
    {"intro": "The table shows the number of students enrolled in each of four "
              "after-school clubs.",
     "corner": "Club", "head": "Number of students",
     "rows": [("Chess club", "the chess club", 10, 40),
              ("Robotics club", "the robotics club", 10, 40),
              ("Drama club", "the drama club", 20, 60),
              ("Art club", "the art club", 10, 50)],
     "ask": "How many more students are enrolled in {a} than in {b}?"},
    {"intro": "The table shows the length, in miles, of each trail in a state park.",
     "corner": "Trail", "head": "Length (miles)",
     "rows": [("Ridge Trail", "the Ridge Trail", 3, 14),
              ("Lake Trail", "the Lake Trail", 1, 8),
              ("Pine Trail", "the Pine Trail", 2, 10),
              ("Canyon Trail", "the Canyon Trail", 4, 16)],
     "ask": "How many miles longer is {a} than {b}?"},
    {"intro": "The table gives the number of tickets a theater sold for each of its "
              "shows last weekend.",
     "corner": "Show", "head": "Tickets sold",
     "rows": [("Friday evening", "the Friday evening show", 150, 450),
              ("Saturday matinee", "the Saturday matinee", 100, 350),
              ("Saturday evening", "the Saturday evening show", 250, 500),
              ("Sunday matinee", "the Sunday matinee", 100, 300)],
     "ask": "How many more tickets did the theater sell for {a} than for {b}?"},
    {"intro": "The table shows the number of trees of each type planted in a city park.",
     "corner": "Type of tree", "head": "Number of trees",
     "rows": [("Oak", "oak trees", 20, 90), ("Maple", "maple trees", 20, 90),
              ("Pine", "pine trees", 10, 60), ("Birch", "birch trees", 5, 40)],
     "ask": "How many more {a} than {b} were planted in the park?"},
]


def table_gap(rng: random.Random, seed: int, *, rows=None, values=None, a=None, b=None,
              intro=None, corner=None, head=None, ask_phrase=None, wrongs=None) -> Item:
    """One row of a table less another: the difference, not a statistic."""
    fr = rng.choice(GAP_FRAMES)
    if rows is None:
        k = rng.choice([3, 4])
        picked = sorted(rng.sample(range(len(fr["rows"])), k))
        rows = [fr["rows"][i][:2] for i in picked]
        values = [rng.randint(*fr["rows"][i][2:]) for i in picked]
        a, b = rng.sample(range(k), 2)
        if values[a] < values[b]:
            a, b = b, a
    vals = [q(v) for v in values]
    k = len(vals)
    if len(set(vals)) != k or vals[a] <= vals[b]:
        raise ItemError("the rows must differ, and the first named must be greater")
    labels = [r[0] for r in rows]
    key = E(vals[a] - vals[b])
    cands = {}
    for z in range(k):
        if z in (a, b):
            continue
        if vals[a] > vals[z]:
            cands[f"a_minus_{z}"] = Mis(f"subtracted the value for {labels[z]} instead "
                                        f"of the value for {labels[b]}",
                                        E(vals[a] - vals[z]))
        if vals[z] > vals[b]:
            cands[f"{z}_minus_b"] = Mis(f"subtracted from the value for {labels[z]} "
                                        f"instead of the value for {labels[a]}",
                                        E(vals[z] - vals[b]))
    cands["sum"] = Mis("added the two values instead of subtracting",
                       E(vals[a] + vals[b]))
    cands["first"] = Mis(f"gave the value for {labels[a]} alone", E(vals[a]))
    cands["second"] = Mis(f"gave the value for {labels[b]} alone", E(vals[b]))
    stem = (f"{intro or fr['intro']} "
            f"{ask_phrase or fr['ask'].format(a=rows[a][1], b=rows[b][1])}")
    table = [[corner or fr["corner"], head or fr["head"]]] + \
            [[labels[i], num_str(vals[i])] for i in range(k)]
    P = {"kind": "ovd_table_gap", "values": [float(v) for v in vals], "a": a, "b": b}
    rationale = (f"The table gives {num_str(vals[a])} for {labels[a]} and "
                 f"{num_str(vals[b])} for {labels[b]}, and {num_str(vals[a])} − "
                 f"{num_str(vals[b])} = {key.plain()}.")
    return _num_mcq(rng, "ovd.table_gap", "reading a table", "easy", seed, stem, key,
                    _pick(cands, wrongs), rationale, P, table=table)


# =================================================== ovd.line_read (easy)

LINE_FRAMES = [
    {"intro": "The line graph shows the percent of cars for sale at a used car lot on a "
              "given day by model year.",
     "xlabel": "Model year", "ylabel": "Percent of cars for sale",
     "span": (2, 15), "top": 16, "ystep": 1, "gap": 2, "start": (2006, 2012),
     "least": "For what model year is the percent of cars for sale the smallest?",
     "most": "For what model year is the percent of cars for sale the greatest?",
     "low": "smallest", "high": "greatest"},
    # Like the source item, each graph is the distribution of one variable that
    # happens to be a year (made, minted, built), not a quantity tracked over time:
    # a reading over time is two_variable_data's tvdata.series_extreme.
    {"intro": "The line graph shows the number of coins in a collection by the year each "
              "coin was minted.",
     "xlabel": "Year minted", "ylabel": "Number of coins",
     "span": (10, 55), "top": 60, "ystep": 5, "gap": 5, "start": (1995, 2012),
     "least": "In which year were the fewest of the coins in the collection minted?",
     "most": "In which year were the most coins in the collection minted?",
     "low": "fewest", "high": "most"},
    {"intro": "The line graph shows the percent of the houses in a town by the year each "
              "house was built.",
     "xlabel": "Year built", "ylabel": "Percent of houses",
     "span": (3, 14), "top": 16, "ystep": 1, "gap": 2, "start": (1990, 2008),
     "least": "For what year built is the percent of the town's houses the smallest?",
     "most": "For what year built is the percent of the town's houses the greatest?",
     "low": "smallest", "high": "greatest"},
    {"intro": "The line graph shows the number of books in a school library's science "
              "section by year of publication.",
     "xlabel": "Year of publication", "ylabel": "Number of books",
     "span": (20, 70), "top": 80, "ystep": 10, "gap": 6, "start": (2005, 2014),
     "least": "For which year of publication does the science section have the fewest "
              "books?",
     "most": "For which year of publication does the science section have the most "
             "books?",
     "low": "fewest", "high": "most"},
]


def nth_point(vals, ranked, i: int, pt: str) -> str:
    """'picked the second highest point', or, when another point is just as
    high, 'picked one of the points tied for second highest' (meeting
    2026-12-07, task 5)."""
    word = {1: "second", 2: "third"}[i]
    if sum(1 for v in vals if v == vals[ranked[i]]) > 1:
        return f"picked one of the points tied for {word} {pt}"
    return f"picked the {word} {pt} point"


def line_read(rng: random.Random, seed: int, *, years=None, values=None, ask=None,
              frame=None, intro=None, ask_phrase=None, wrongs=None) -> Item:
    """Which year's point sits lowest, or highest, on a line graph."""
    fr = LINE_FRAMES[frame] if frame is not None else rng.choice(LINE_FRAMES)
    ask = ask or rng.choice(["least", "most"])
    if years is None:
        n = rng.randint(8, 10)
        y0 = rng.randint(*fr["start"])
        years = list(range(y0, y0 + n))
        values = [rng.randint(*fr["span"]) for _ in years]
    vals = [q(v) for v in values]
    if fr["ylabel"].startswith("Percent") and sum(vals) > 100:
        raise ItemError("the percents of one whole add to more than 100")
    sign = 1 if ask == "least" else -1
    ranked = sorted(range(len(vals)), key=lambda i: sign * vals[i])
    first, second = ranked[0], ranked[1]
    if abs(vals[first] - vals[second]) < fr["gap"]:
        raise ItemError("the lowest point is too close to the next one to tell apart")
    year = years[first]
    # the reasons speak of the drawn points, which sit lowest or highest
    pt, other = ("lowest", "highest") if ask == "least" else ("highest", "lowest")
    cands = {
        "before": Mis(f"read the point just to the left of the {pt} one",
                      E(year - 1) if first > 0 else None),
        "after": Mis(f"read the point just to the right of the {pt} one",
                     E(year + 1) if first < len(years) - 1 else None),
        "second": Mis(nth_point(vals, ranked, 1, pt),
                      E(years[second])),
        "third": Mis(nth_point(vals, ranked, 2, pt),
                     E(years[ranked[2]]) if vals[ranked[2]] != vals[second] else None),
        "first": Mis("read the first point on the graph instead of comparing the "
                     "heights of the points", E(years[0]) if first != 0 else None),
        "last": Mis("read the last point on the graph instead of comparing the heights "
                    "of the points", E(years[-1]) if first != len(years) - 1 else None),
        "opposite": Mis(f"picked the {other} point instead",
                        E(years[ranked[-1]]) if vals[ranked[-1]] != vals[ranked[-2]]
                        else None),
    }
    mistakes = _pick(cands, wrongs)
    choices, latex, reasons, letter = assemble(E(year), mistakes, rng,
                                               fmt_value=lambda v: str(int(v.coef)))
    if any(r == FILLER for r in reasons) or len(set(choices)) != 4:
        raise ItemError("a year no named mistake explains")
    figure = chart_series(list(zip(years, vals)), x0=years[0], x1=years[-1], y0=0,
                          y1=fr["top"], xstep=1, ystep=fr["ystep"], xgroup=False,
                          xlabel=fr["xlabel"], ylabel=fr["ylabel"], width=460)
    stem = f"{intro or fr['intro']} {ask_phrase or fr[ask]}"
    P = {"kind": "ovd_line_read", "years": list(years), "values": [float(v) for v in vals],
         "ask": ask}
    rationale = (f"The {pt} point on the graph is at {year}, where the value is "
                 f"{num_str(vals[first])}.")
    return Item("ovd.line_read", "reading a line graph", "easy", seed, stem, "mcq",
                E(year), letter, rationale, choices, reasons, latex, figure=figure,
                params=P)


# ============================================== ovd.grouped_median (medium)

GROUP_FRAMES = [
    {"intro": "The table shown summarizes the number of employees at each of the {n} "
              "restaurants in a town.",
     "head": ("Number of employees", "Number of restaurants"), "start": (2, 2),
     "width": 6, "units": "restaurants",
     "ask": "Which of the following could be the median number of employees for the "
            "restaurants in this town?"},
    {"intro": "The table summarizes the ages of the {n} members of a community choir.",
     "head": ("Age (years)", "Number of members"), "start": (15, 20), "width": 10,
     "units": "members",
     "ask": "Which of the following could be the median age, in years, of the members "
            "of the choir?"},
    {"intro": "The table summarizes the number of minutes each of the {n} students in a "
              "class spent reading last night.",
     "head": ("Number of minutes", "Number of students"), "start": (0, 0), "width": 10,
     "units": "students",
     "ask": "Which of the following could be the median number of minutes these "
            "students spent reading?"},
    {"intro": "The table summarizes the scores of the {n} players in a bowling league for "
              "one game.",
     "head": ("Score", "Number of players"), "start": (100, 120), "width": 20,
     "units": "players",
     "ask": "Which of the following could be the median score of the players in the "
            "league?"},
]


def grouped_median(rng: random.Random, seed: int, *, start=None, width=None, counts=None,
                   options=None, frame=None, intro=None, ask_phrase=None) -> Item:
    """A grouped frequency table hides every value; the median's row does not."""
    fr = GROUP_FRAMES[frame] if frame is not None else rng.choice(GROUP_FRAMES)
    width = width or fr["width"]
    if counts is None:
        start = rng.randint(*fr["start"])
        counts = [rng.randint(1, 8) for _ in range(rng.randint(4, 6))]
    k = len(counts)
    N = sum(counts)
    if N % 2 == 0:
        raise ItemError("an even count can put the median between two rows")
    pos = (N + 1) // 2
    run, m = 0, None
    for i, c in enumerate(counts):
        run += c
        if run >= pos:
            m = i
            break
    lows = [start + i * width for i in range(k)]
    labels = [f"{lo} to {lo + width - 1}" for lo in lows]
    if options is None:
        rows = [m] + rng.sample([i for i in range(k) if i != m], min(3, k - 1))
        options = [lows[i] + rng.randint(0, width - 1) for i in rows]
    opts = [q(v) for v in options]
    row_of = []
    for v in opts:
        hit = [i for i in range(k) if lows[i] <= v <= lows[i] + width - 1]
        if len(hit) != 1:
            raise ItemError(f"{v} is in no row of the table")
        row_of.append(hit[0])
    if row_of.count(m) != 1 or len(set(row_of)) != len(row_of):
        raise ItemError("exactly one option must sit in the median's row")
    key = E(opts[row_of.index(m)])
    mistakes = []
    for v, i in zip(opts, row_of):
        if i == m:
            continue
        if k % 2 and i == k // 2:
            # only an odd number of rows has one middle row; with an even number
            # the counting names below say what happened
            why = (f"took the middle row of the table, {labels[i]}, as the median's "
                   f"row instead of counting to the {ordinal(pos)} of the {N} values")
        elif counts[i] == max(counts) and counts.count(max(counts)) == 1:
            why = f"picked a value from the row with the most {fr['units']}"
        elif i < m:
            why = (f"stopped counting too soon: the {ordinal(pos)} of the {N} values is "
                   f"past the {labels[i]} row")
        else:
            why = (f"counted past the {ordinal(pos)} of the {N} values, into the "
                   f"{labels[i]} row")
        mistakes.append(Mis(why, E(v)))
    table = [list(fr["head"])] + [[labels[i], str(counts[i])] for i in range(k)]
    stem = f"{(intro or fr['intro']).format(n=N)}\n{ask_phrase or fr['ask']}"
    P = {"kind": "ovd_grouped_median", "start": start, "width": width,
         "counts": list(counts), "options": [float(v) for v in opts]}
    rationale = (f"With {N} values the median is the {ordinal(pos)} in order. Counting "
                 f"down the table, the {ordinal(pos)} value falls in the {labels[m]} "
                 f"row, and {key.plain()} is the only option in that row.")
    return _num_mcq(rng, "ovd.grouped_median", "where a median must lie", "medium",
                    seed, stem, key, mistakes, rationale, P, table=table)


# ===================================================== ovd.dot_pair

def paired_dots(series, titles, xlabel="") -> str:
    """Two dot plots, one above the other, each on its own number line.

    Each plot's content is lifted out of its own <svg> into a translated group:
    the site's stylesheet sizes every svg inside a figure (height: auto), which
    on a nested svg means 100% of the outer one, so a nested plot would be
    re-centred away from its title.
    """
    svgs = [dotplot([float(v) for v in vals], xlabel=xlabel) for vals in series]
    w = 360
    style, bodies, heights = None, [], []
    for s in svgs:
        head = re.match(r'<svg viewBox="0 0 ([\d.]+) ([\d.]+)"[^>]*>', s)
        if head is None or float(head.group(1)) != w or not s.endswith("</svg>"):
            raise ItemError("a dot plot drawn at another width")
        body = s[head.end():-len("</svg>")]
        css = re.match(r"<style>.*?</style>", body)
        if css:
            style = style or css.group(0)
            body = body[css.end():]
        bodies.append(body)
        heights.append(int(float(head.group(2))))
    total = sum(h + 24 for h in heights)
    out = [f'<svg class="pair" viewBox="0 0 {w} {total}" width="{w}" height="{total}" '
           f'role="img" xmlns="http://www.w3.org/2000/svg">{style or ""}']
    y = 0
    for body, t, h in zip(bodies, titles, heights):
        out.append(f'<text class="ti" x="{w / 2}" y="{y + 15}" text-anchor="middle">'
                   f'{t}</text>')
        out.append(f'<g data-panel="{t}" transform="translate(0,{y + 22})">{body}</g>')
        y += h + 24
    out.append("</svg>")
    return "".join(out)


PAIR_SD_FRAMES = [
    {"intro": "Each of the dot plots shown represents the number of glue sticks brought "
              "in by each student for two classes, class A and class B.",
     "thing": "number of glue sticks brought in by each student", "a": "class A",
     "b": "class B", "xlabel": "Number of glue sticks", "base": (1, 6),
     "ask": "Which statement best compares the standard deviations of the numbers of "
            "glue sticks brought in by each student for these two classes?"},
    {"intro": "The dot plots show the number of hours each member of two book clubs, "
              "club A and club B, spent reading last week.",
     "thing": "number of hours spent reading", "a": "club A", "b": "club B",
     "xlabel": "Number of hours", "base": (2, 8),
     "ask": "Which statement best compares the standard deviations of the numbers of "
            "hours spent reading for the two clubs?"},
    {"intro": "The dot plots show the number of baskets each player on two teams, team A "
              "and team B, made during a practice.",
     "thing": "number of baskets made", "a": "team A", "b": "team B",
     "xlabel": "Number of baskets", "base": (5, 15),
     "ask": "Which of the following correctly compares the standard deviations of the "
            "numbers of baskets made for the two teams?"},
]

PAIR_ONE_TWO_FRAMES = [
    {"intro": "The dot plots represent the distributions of values in data sets A and B.",
     "a": "data set A", "b": "data set B", "xlabel": "Value", "base": (5, 20),
     "s1": "The median of data set A is equal to the median of data set B.",
     "s2": "The standard deviation of data set A is equal to the standard deviation of "
           "data set B.",
     "ask": "Which of the following statements must be true?"},
    {"intro": "The dot plots show the times, rounded to the nearest minute, that the "
              "runners in two age groups, group A and group B, took to finish a 1-mile "
              "race.",
     "a": "group A", "b": "group B", "xlabel": "Time (minutes)", "base": (6, 9),
     "s1": "The median time for group A is equal to the median time for group B.",
     "s2": "The standard deviation of the times for group A is equal to the standard "
           "deviation of the times for group B.",
     "ask": "Which of the following statements must be true?"},
]

SPREAD_MARGIN = F(6, 5)


def _title(name: str) -> str:
    return " ".join(w.capitalize() for w in name.split())


def _draw_pair(rng, base, shape):
    w = rng.choice([4, 5, 6])
    if shape == "symmetric":
        half = [rng.randint(1, 6) for _ in range(w // 2 + 1)]
        ca = half + half[-2::-1] if w % 2 == 0 else half + half[::-1]
        half = [rng.randint(1, 6) for _ in range(len(half))]
        cb = half + half[-2::-1] if w % 2 == 0 else half + half[::-1]
        return base, ca[:w + 1], base, cb[:w + 1]
    ca = [rng.randint(1, 7) for _ in range(w + 1)]
    if shape == "shift":
        return base, ca, base + rng.randint(3, 14), list(ca)
    if shape == "mirror":
        return base, ca, base, ca[::-1]
    return base, ca, base, [rng.randint(1, 7) for _ in range(w + 1)]


def _expand(start, counts):
    return [q(start + i) for i, c in enumerate(counts) for _ in range(int(c))]


def dot_pair(rng: random.Random, seed: int, *, ask=None, start_a=None, counts_a=None,
             start_b=None, counts_b=None, frame=None, intro=None, ask_phrase=None) -> Item:
    """Two dot plots side by side: compare their spreads, or say what must be equal."""
    ask = ask or rng.choice(["sd", "sd", "one_two"])
    frames = PAIR_SD_FRAMES if ask == "sd" else PAIR_ONE_TWO_FRAMES
    fr = frames[frame] if frame is not None else rng.choice(frames)
    if counts_a is None:
        shape = rng.choice(["shift", "other"] if ask == "sd"
                           else ["symmetric", "symmetric", "shift", "mirror", "other"])
        start_a, counts_a, start_b, counts_b = _draw_pair(rng, rng.randint(*fr["base"]),
                                                          shape)
    A, B = _expand(start_a, counts_a), _expand(start_b, counts_b)
    if min(len(A), len(B)) < 5:
        raise ItemError("too few values in a plot")
    va, vb = _variance(A), _variance(B)
    if va != vb and max(va, vb) < min(va, vb) * SPREAD_MARGIN:
        raise ItemError("the two spreads are too close to call from the plots")
    an, bn = fr["a"], fr["b"]
    figure = paired_dots([A, B], [_title(an), _title(bn)], fr["xlabel"])
    P = {"kind": "ovd_dot_pair", "ask": ask, "a": [float(v) for v in A],
         "b": [float(v) for v in B]}
    if ask == "sd":
        rel = "less than" if va < vb else ("greater than" if va > vb else "equal to")
        thing = fr["thing"]

        def sent(r):
            return (f"The standard deviation of the {thing} for {an} is {r} the standard "
                    f"deviation of the {thing} for {bn}.")
        key = sent(rel)
        why = {}
        for r in ("less than", "equal to", "greater than"):
            if r == rel:
                continue
            if rel == "equal to":
                wider = an if r == "greater than" else bn
                why[r] = (f"took {wider} to be more spread out, but the two plots have "
                          f"the same shape, and moving every value by the same amount "
                          f"does not change how far the values sit from the mean"
                          if counts_a == counts_b else
                          f"took {wider} to be more spread out, but one plot is the "
                          f"other turned around, which leaves every distance from the "
                          f"mean the same")
            elif r == "equal to":
                why[r] = ("saw two plots of a similar size and took the spreads to "
                          "match, without comparing how far the values sit from the "
                          "middle")
            else:
                why[r] = ("read the taller columns as the wider spread: values piled "
                          "near the middle are close together, not spread out")
        distractors = [Mis(w, sent(r)) for r, w in why.items()]
        distractors.append(Mis("assumed a dot plot cannot settle which data set is more "
                               "spread out, but every value is shown",
                               "There is not enough information to compare these "
                               "standard deviations."))
        P["claim"] = sent("{rel}")
        options, reasons, letter = assemble_text(key, distractors, rng)
        rationale = ("Every value is shown, so the spreads can be compared directly: "
                     + ("the two plots have the same shape, so the values sit the same "
                        "distances from their means." if rel == "equal to" else
                        f"the values for {an} sit {'closer to' if va < vb else 'further from'} "
                        f"their mean than the values for {bn}."))
        stem = f"{intro or fr['intro']} {ask_phrase or fr['ask']}"
        return _text_mcq("ovd.dot_pair.sd", "comparing spread", "medium", seed, stem,
                         options, reasons, letter, rationale, P, figure=figure)
    truth = (median(A) == median(B), va == vb)
    key = one_two_options(truth)
    def mistake(claim):
        # the reason names each statement the option gets wrong, as the plots show it
        errs = []
        if claim[0] and not truth[0]:
            errs.append("took the medians to be equal, but the middle values of the two "
                        "plots differ")
        if not claim[0] and truth[0]:
            errs.append("decided the medians differ, but both plots have the same middle "
                        "value")
        if claim[1] and not truth[1]:
            errs.append("took the spreads to be equal, but the values of one plot sit "
                        "further from their mean")
        if not claim[1] and truth[1]:
            errs.append("decided the spreads differ, but the values of both plots sit the "
                        "same distances from their means")
        return "; ".join(errs)

    claims = {"I only": (True, False), "II only": (False, True),
              "I and II": (True, True), "Neither I nor II": (False, False)}
    why = {o: mistake(c) for o, c in claims.items() if c != truth}
    stem = (f"{intro or fr['intro']}\n{ask_phrase or fr['ask']}"
            f"\nI. {fr['s1']}\nII. {fr['s2']}")
    options, reasons, letter = assemble_text(
        key, [Mis(why[o], o) for o in ONE_TWO if o != key], rng)
    rationale = (f"The medians are {num_str(median(A))} and {num_str(median(B))}, and the "
                 f"spreads {'are' if truth[1] else 'are not'} the same.")
    P["truth"] = list(truth)
    return _text_mcq("ovd.dot_pair.one_two", "comparing two distributions", "hard", seed,
                     stem, options, reasons, letter, rationale, P, figure=figure)


# =================================================== ovd.hist_mean_gap (hard)

GAP_HIST_FRAMES = [
    {"intro": "Two data sets of {n} integers each are summarized in the histograms "
              "shown. For each of the histograms, the first interval represents the "
              "frequency of integers greater than or equal to {e0}, but less than {e1}. "
              "The second interval represents the frequency of integers greater than or "
              "equal to {e1}, but less than {e2}, and so on.",
     "titles": ("Data Set A", "Data Set B"), "xlabel": "Integer", "start": (10, 30),
     "smallest": "What is the smallest possible difference between the mean of data set "
                 "A and the mean of data set B?",
     "largest": "What is the largest possible difference between the mean of data set A "
                "and the mean of data set B?"},
    {"intro": "The histograms summarize the ages, in whole years, of the {n} members of "
              "each of two hiking clubs, club A and club B. Each interval includes its "
              "left endpoint but not its right endpoint.",
     "titles": ("Club A", "Club B"), "xlabel": "Age (years)", "start": (20, 30),
     "smallest": "What is the smallest possible difference, in years, between the mean "
                 "age of club A and the mean age of club B?",
     "largest": "What is the largest possible difference, in years, between the mean age "
                "of club A and the mean age of club B?"},
    {"intro": "A class of {n} students took two quizzes, quiz A and quiz B, each scored "
              "in whole points. The histograms summarize the scores on each quiz; each "
              "interval includes its left endpoint but not its right endpoint.",
     "titles": ("Quiz A", "Quiz B"), "xlabel": "Score (points)", "start": (40, 50),
     "smallest": "What is the smallest possible difference, in points, between the mean "
                 "score on quiz A and the mean score on quiz B?",
     "largest": "What is the largest possible difference, in points, between the mean "
                "score on quiz A and the mean score on quiz B?"},
]


def hist_mean_gap(rng: random.Random, seed: int, *, ask=None, start=None, width=None,
                  counts_a=None, counts_b=None, frame=None, intro=None,
                  ask_phrase=None) -> Item:
    """Integers hidden in intervals: how close, or how far apart, can two means be?"""
    fr = GAP_HIST_FRAMES[frame] if frame is not None else rng.choice(GAP_HIST_FRAMES)
    ask = ask or rng.choice(["smallest", "smallest", "largest"])
    if counts_a is None:
        width = rng.choice([5, 10])
        start = rng.randint(*fr["start"]) // width * width
        s = rng.choice([1, 2])
        occupied = [rng.randint(2, 12) for _ in range(rng.randint(3, 4))]
        counts_b = occupied + [0] * s
        counts_a = [0] * s + occupied
    if len(counts_a) != len(counts_b):
        raise ItemError("both histograms need the same intervals")
    n = sum(counts_a)
    if n != sum(counts_b):
        raise ItemError("the two data sets must be the same size")
    edges = [start + i * width for i in range(len(counts_a) + 1)]

    def bounds(counts):
        lo = F(sum(edges[i] * c for i, c in enumerate(counts)), n)
        hi = F(sum((edges[i + 1] - 1) * c for i, c in enumerate(counts)), n)
        return lo, hi

    (alo, ahi), (blo, bhi) = bounds(counts_a), bounds(counts_b)
    small = max(F(0), alo - bhi, blo - ahi)
    large = max(ahi - blo, bhi - alo)
    key = E(small if ask == "smallest" else large)
    shift = abs(F(sum(e * c for e, c in zip(edges, counts_a)), n)
                - F(sum(e * c for e, c in zip(edges, counts_b)), n))
    cands = {
        "width": Mis("used the distance the intervals moved, as if every value sat at "
                     "the same place in its interval", E(shift)),
        "count": Mis("gave the number of integers in each data set", E(n)),
        "other": Mis("found the largest possible difference instead"
                     if ask == "smallest" else
                     "found the smallest possible difference instead",
                     E(large if ask == "smallest" else small)),
        "room": Mis("gave the room inside one interval, one less than its width",
                    E(width - 1)),
    }
    if key.coef.denominator != 1:
        raise ItemError("the answer is not a whole number")
    figure = histograms(edges, [counts_a, counts_b], list(fr["titles"]),
                        xlabel=fr["xlabel"])
    stem = (f"{(intro or fr['intro']).format(n=n, e0=edges[0], e1=edges[1], e2=edges[2])}"
            f" {ask_phrase or fr[ask]}")
    P = {"kind": "ovd_hist_mean_gap", "ask": ask, "edges": edges,
         "counts_a": list(counts_a), "counts_b": list(counts_b)}
    rationale = (f"The mean of the first data set is at least {num_str(alo)} and at most "
                 f"{num_str(ahi)}; the second is at least {num_str(blo)} and at most "
                 f"{num_str(bhi)}. So the difference is at least {num_str(small)} and at "
                 f"most {num_str(large)}.")
    return _num_mcq(rng, "ovd.hist_mean_gap", "what a histogram allows", "hard", seed,
                    stem, key, [m for m in cands.values() if m.value is not None
                                and m.value.coef > 0], rationale, P, figure=figure)


# ================================================ ovd.append_compare

MEANS_OPTIONS = {
    "greater": "The mean of the original data set is greater than the mean of the new "
               "data set.",
    "less": "The mean of the original data set is less than the mean of the new data "
            "set.",
    "equal": "The means of both data sets are equal.",
    "unknown": "There is not enough information to compare the means.",
}

TABLE_FRAMES = [
    {"intro": "Five Eretmochelys imbricata, a type of sea turtle, each have a nest. The "
              "table shows an original data set of the number of eggs that each turtle "
              "laid in its nest.\nA sixth nest with {x} eggs is added to create a new "
              "data set.",
     "head": ("Nest", "Number of eggs"), "span": (120, 170)},
    {"intro": "The table shows the number of pages in each of the five books on a summer "
              "reading list. A sixth book with {x} pages is added to the list to create "
              "a new data set.",
     "head": ("Book", "Number of pages"), "span": (180, 420)},
    {"intro": "The table shows the weight, in pounds, of each of the five dogs at a "
              "kennel. A sixth dog with a weight of {x} pounds arrives, and its weight "
              "is added to create a new data set.",
     "head": ("Dog", "Weight (pounds)"), "span": (20, 80)},
]

COMBO = {
    ("greater", "greater"): "The mean of the new data set is greater than the mean of "
                            "the original data set, and the median of the new data set "
                            "is greater than the median of the original data set.",
    ("greater", "equal"): "The mean of the new data set is greater than the mean of the "
                          "original data set, and the medians of the two data sets are "
                          "equal.",
    ("less", "less"): "The mean of the new data set is less than the mean of the "
                      "original data set, and the median of the new data set is less "
                      "than the median of the original data set.",
    ("less", "equal"): "The mean of the new data set is less than the mean of the "
                       "original data set, and the medians of the two data sets are "
                       "equal.",
}

FREQ_APPEND_FRAMES = [
    {"intro": "The frequency table summarizes a data set of the weights, rounded to the "
              "nearest pound, of {n} tortoises. A weight of {x} pounds is added to the "
              "original data set, creating a new data set of the weights, rounded to "
              "the nearest pound, of {n1} tortoises.",
     "head": "Weight (pounds)", "start": (11, 15), "over": 40},
    {"intro": "The frequency table summarizes the number of minutes, rounded to the "
              "nearest minute, that each of {n} students took to finish a puzzle. A time "
              "of {x} minutes is added to the original data set, creating a new data set "
              "of {n1} times.",
     "head": "Time (minutes)", "start": (5, 9), "over": 35},
]

HIST_FRAMES = [
    {"intro": "The histogram summarizes data set A, which represents the number of "
              "points per player earned by {n} players of a game. A new player earns {x} "
              "points playing the game, and this number of points is added to data set A "
              "to create data set B with {n1} values.",
     "per": "number of points per player", "xlabel": "Number of points",
     "width": 10, "floor": 0, "data": (20, 40)},
    {"intro": "The histogram summarizes data set A, the lengths, in centimeters, of {n} "
              "fish caught in a lake. A fish with a length of {x} centimeters is then "
              "caught, and its length is added to data set A to create data set B with "
              "{n1} values.",
     "per": "length", "xlabel": "Length (centimeters)", "width": 5, "floor": 10,
     "data": (20, 30)},
    {"intro": "The histogram summarizes data set A, the number of minutes that each of "
              "{n} employees spends commuting to work. A new employee with a commute of "
              "{x} minutes is hired, and this number of minutes is added to data set A to "
              "create data set B with {n1} values.",
     "per": "commute time", "xlabel": "Commute time (minutes)", "width": 10, "floor": 0,
     "data": (10, 30)},
]


def append_compare(rng: random.Random, seed: int, *, show=None, values=None, freqs=None,
                   start=None, counts=None, x=None, frame=None, intro=None,
                   ask_phrase=None) -> Item:
    """One value joins a data set the item shows. What happens to the centre?"""
    show = show or rng.choice(["table", "freq", "hist"])
    if show == "table":
        return _append_table(rng, seed, values, x, frame, intro, ask_phrase)
    if show == "freq":
        return _append_freq(rng, seed, values, freqs, x, frame, intro, ask_phrase)
    return _append_hist(rng, seed, start, counts, x, frame, intro, ask_phrase)


def _append_table(rng, seed, values, x, frame, intro, ask_phrase) -> Item:
    fr = TABLE_FRAMES[frame] if frame is not None else rng.choice(TABLE_FRAMES)
    if values is None:
        values = [rng.randint(*fr["span"]) for _ in range(5)]
        mu = mean(values)
        where = rng.choice(["below", "above", "inside", "mean"])
        if where == "below":
            x = min(values) - rng.randint(4, 30)
        elif where == "above":
            x = max(values) + rng.randint(4, 30)
        elif where == "mean":
            if mu.denominator != 1:
                raise ItemError("the mean is not a whole number")
            x = int(mu)
        else:
            x = rng.randint(min(values) + 1, max(values) - 1)
    vals, x = [q(v) for v in values], q(x)
    if x <= 0:
        raise ItemError("a count or a measure must be positive")
    mu = mean(vals)
    rel = "greater" if mu > x else ("less" if mu < x else "equal")
    key = MEANS_OPTIONS[rel]
    why = {
        "greater": "read the direction backwards: a new value above the original mean "
                   "raises the mean" if rel == "less" else
                   "assumed any new value moves the mean, but a value equal to the mean "
                   "leaves it where it is",
        "less": "read the direction backwards: a new value below the original mean "
                "lowers the mean" if rel == "greater" else
                "assumed any new value moves the mean, but a value equal to the mean "
                "leaves it where it is",
        "equal": "assumed one value added to five cannot move the mean",
        "unknown": "assumed the new mean cannot be found, but every value is known",
    }
    distractors = [Mis(why[k], t) for k, t in MEANS_OPTIONS.items() if k != rel]
    options, reasons, letter = assemble_text(key, distractors, rng)
    table = [list(fr["head"])] + [[ch, num_str(v)] for ch, v in zip("ABCDE", vals)]
    stem = (f"{(intro or fr['intro']).format(x=num_str(x))} "
            f"{ask_phrase or 'Which of the following correctly compares the means of the two data sets?'}")
    P = {"kind": "ovd_append_compare", "show": "table", "values": [float(v) for v in vals],
         "x": float(x)}
    rationale = (f"The original mean is {num_str(mu)}. The new value, {num_str(x)}, is "
                 + ("below it, so the mean falls." if rel == "greater" else
                    "above it, so the mean rises." if rel == "less" else
                    "equal to it, so the mean is unchanged."))
    return _text_mcq("ovd.append.table", "adding one value", "medium", seed, stem,
                     options, reasons, letter, rationale, P, table=table)


def _append_freq(rng, seed, values, freqs, x, frame, intro, ask_phrase) -> Item:
    fr = FREQ_APPEND_FRAMES[frame] if frame is not None else rng.choice(FREQ_APPEND_FRAMES)
    if values is None:
        k = rng.randint(6, 8)
        s0 = rng.randint(*fr["start"])
        values = list(range(s0, s0 + k))
        freqs = [rng.randint(2, 13) for _ in range(k)]
        if rng.random() < 0.6:
            x = values[-1] + rng.randint(3, fr["over"] - values[-1])
        else:
            x = rng.randint(1, values[0] - 2)
    vals, fs, x = [q(v) for v in values], [int(f) for f in freqs], q(x)
    data = [v for v, f in zip(vals, fs) for _ in range(f)]
    new = data + [x]
    if min(vals[0], x) <= 0 or min(data) < x < max(data):
        raise ItemError("the added value must sit outside the data")
    m_dir = "greater" if mean(new) > mean(data) else "less"
    d_dir = ("equal" if median(new) == median(data) else
             "greater" if median(new) > median(data) else "less")
    if (m_dir, d_dir) not in COMBO:
        raise ItemError("this change is not one of the four the options describe")
    key = COMBO[(m_dir, d_dir)]
    distractors = []
    # each wrong option is named by what it gets wrong (meeting 2026-12-07,
    # task 5): the mean's direction, the median, or both
    side = "above" if m_dir == "greater" else "below"
    mean_slip = (f"read the direction of the mean backwards: a value {side} every other "
                 f"one {'raises' if m_dir == 'greater' else 'lowers'} the mean")
    old_med, new_med = num_str(median(data)), num_str(median(new))
    for (a, b), text in COMBO.items():
        if (a, b) == (m_dir, d_dir):
            continue
        if b == "equal" and d_dir != "equal":
            med_slip = (f"assumed one more value cannot move the median, but here it "
                        f"goes from {old_med} to {new_med}")
        elif b != "equal" and d_dir == "equal":
            med_slip = (f"assumed the median moves whenever a value is added, but here "
                        f"it stays at {old_med}")
        elif b != d_dir:
            med_slip = (f"moved the median the wrong way: here it goes from {old_med} "
                        f"to {new_med}")
        else:
            med_slip = ""
        if a != m_dir and med_slip:
            why = f"{mean_slip}, and {med_slip}"
        elif a != m_dir:
            why = mean_slip
        else:
            why = med_slip
        distractors.append(Mis(why, text))
    options, reasons, letter = assemble_text(key, distractors, rng)
    n = len(data)
    table = [[fr["head"], "Frequency"]] + [[num_str(v), str(f)] for v, f in zip(vals, fs)]
    stem = (f"{(intro or fr['intro']).format(n=n, n1=n + 1, x=num_str(x))} "
            f"{ask_phrase or 'Which statement best compares the mean and median of the new data set to the mean and median of the original data set?'}")
    P = {"kind": "ovd_append_compare", "show": "freq", "values": [float(v) for v in vals],
         "freqs": fs, "x": float(x)}
    rationale = (f"The mean goes from {num_str(mean(data))} to {num_str(mean(new))}, and "
                 f"the median goes from {num_str(median(data))} to {num_str(median(new))}.")
    return _text_mcq("ovd.append.freq", "adding one value", "hard", seed, stem, options,
                     reasons, letter, rationale, P, table=table)


def _hist_median_must(counts, below) -> bool:
    """Whether the two values the median moves between sit in different intervals."""
    n = sum(counts)
    if n % 2 == 0:
        pa, pb = (n // 2, n // 2 + 1)
    else:
        pa, pb = ((n - 1) // 2, (n + 1) // 2) if below else ((n + 1) // 2, (n + 3) // 2)

    def bin_of(pos):
        run = 0
        for i, c in enumerate(counts):
            run += c
            if run >= pos:
                return i
        raise ItemError("a position past the data")

    return bin_of(pa) != bin_of(pb)


def _hist_free_draw(rng, fr):
    """A free draw picks the key first, so each of the four choices is the key about
    as often: each statement names the true direction or the opposite one, and the
    counts are redrawn until the median does or does not have to move, as needed."""
    w, start = fr["width"], fr["floor"]
    target = rng.choice(ONE_TWO)
    med_true = target in ("I only", "I and II")
    mean_true = target in ("II only", "I and II")
    med_flip = False if med_true else rng.random() < 0.5
    want_must = True if med_true else (None if med_flip else False)
    for _ in range(400):
        empty = rng.randint(2, 3)
        filled = [rng.randint(2, 28) for _ in range(rng.randint(3, 4))]
        counts = [0] * empty + filled
        lo_edge, hi_edge = start + empty * w, start + len(counts) * w
        if rng.random() < 0.6:
            x = rng.randint(max(start + 1, 2), lo_edge - 2)   # never "1 minutes"
        else:
            x = hi_edge + rng.randint(2, 15)
        if sum(counts) < 10:
            continue
        if want_must is None or _hist_median_must(counts, x < lo_edge) == want_must:
            return start, counts, x, med_flip, not mean_true
    raise ItemError("no histogram with the wanted median behaviour")


def _append_hist(rng, seed, start, counts, x, frame, intro, ask_phrase) -> Item:
    fr = HIST_FRAMES[frame] if frame is not None else rng.choice(HIST_FRAMES)
    w = fr["width"]
    free = counts is None
    med_flip = mean_flip = False
    if free:
        start, counts, x, med_flip, mean_flip = _hist_free_draw(rng, fr)
    counts = [int(c) for c in counts]
    n = sum(counts)
    if n < 10:
        raise ItemError("too few values")
    edges = [start + i * w for i in range(len(counts) + 1)]
    first = next(i for i, c in enumerate(counts) if c)
    last = max(i for i, c in enumerate(counts) if c)
    x = q(x)
    if edges[first] <= x < edges[last + 1]:
        raise ItemError("the new value must sit outside every interval that holds data")
    below = x < edges[first]
    median_must = _hist_median_must(counts, below)
    rel = "less" if below else "greater"
    other = "greater" if below else "less"
    move = "pulls the mean down" if below else "pulls the mean up"
    per = fr["per"]
    if not free:
        # the official form: both statements name the true direction
        truth = (median_must, True)
        key = one_two_options(truth)
        why = {
            "I only": f"decided the median must move and the mean need not, but a value "
                      f"{'below' if below else 'above'} every other one always {move}",
            "II only": "decided the median could stay where it is, but the two middle "
                       "values sit in different intervals, so the median must move",
            "I and II": "assumed a value outside the data must move the median too, but "
                        "the two middle values can be equal, leaving it where it was",
            "Neither I nor II": "assumed one value among many can move neither measure",
        }
        s1 = (f"The median {per} for data set B is {rel} than the median {per} for data "
              f"set A.")
        s2 = f"The mean {per} for data set B is {rel} than the mean {per} for data set A."
    else:
        d1 = other if med_flip else rel
        d2 = other if mean_flip else rel
        t1 = median_must and not med_flip
        t2 = not mean_flip
        truth = (t1, t2)
        key = one_two_options(truth)
        side = "below" if below else "above"
        # why each statement is true or false, in a student's terms
        if t1:
            e1 = (f"the two middle values sit in different intervals, so the median "
                  f"must {'fall' if below else 'rise'}")
        elif med_flip:
            e1 = (f"a value {side} every other one can never make the median {d1}")
        else:
            e1 = ("the two middle values sit in the same interval and can be equal, so "
                  "the median need not move")
        e2 = (f"a value {side} every other one always {move}" if t2 else
              f"a value {side} every other one {move}, so the mean cannot be {d2}")
        claims = {"I only": (True, False), "II only": (False, True),
                  "I and II": (True, True), "Neither I nor II": (False, False)}
        why = {}
        for o, (c1, c2) in claims.items():
            if (c1, c2) == truth:
                continue
            parts = []
            if c1 != t1:
                parts.append(f"took statement I as true, but {e1}" if c1 else
                             f"missed that statement I must be true: {e1}")
            if c2 != t2:
                parts.append(f"took statement II as true, but {e2}" if c2 else
                             f"missed that statement II must be true: {e2}")
            why[o] = "; also ".join(parts)
        s1 = (f"The median {per} for data set B is {d1} than the median {per} for data "
              f"set A.")
        s2 = f"The mean {per} for data set B is {d2} than the mean {per} for data set A."
    figure = histograms(edges, [counts], ["Data Set A"], xlabel=fr["xlabel"])
    stem = (f"{(intro or fr['intro']).format(n=n, n1=n + 1, x=num_str(x))} "
            f"{ask_phrase or 'Which of the following must be true?'}\nI. {s1}\nII. {s2}")
    options, reasons, letter = assemble_text(
        key, [Mis(why[o], o) for o in ONE_TWO if o != key], rng)
    P = {"kind": "ovd_append_compare", "show": "hist", "edges": edges,
         "counts": counts, "x": float(x)}
    if free:
        P["dirs"] = [d1, d2]
    rationale = (f"A value {'below' if below else 'above'} every other one {move} for "
                 f"certain. The median moves only if the middle values sit in different "
                 f"intervals, and here they {'do' if median_must else 'do not'}.")
    if free:
        rationale = (f"Statement I is {'true' if t1 else 'false' if med_flip else 'not necessarily true'}: {e1}. Statement II "
                     f"is {'true' if t2 else 'false'}: {e2}.")
    return _text_mcq("ovd.append.hist", "adding one value", "hard", seed, stem, options,
                     reasons, letter, rationale, P, figure=figure)
