"""Easy-tier templates (math wave m1), modelled on the official easy items.

One step each, friendly numbers and a direct question, the way the easy half of
the official set reads: a count read off a frequency table (1.9), a count read
off a dot plot, a total from a mean or a mean from a total (1.3, 1.17), and the
one missing value a stated mean forces (1.2).
"""

from __future__ import annotations

import random
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....plot import bar, dotplot
from ..common import assemble_num, count_word, mean, median, num_str, q
from .alts import FREQ_FRAMES, draw_table

FILLER = "near-miss arithmetic slip"          # what assemble calls an unnamed filler

__all__ = ["freq_stat_easy1", "new_data_set_easy1", "mean_totals_easy1",
           "unknown_value_easy1"]


def _mcq(rng, name, skill, seed, stem, key, mistakes, rationale, params,
         table=None, figure=None, prefix="") -> Item:
    mistakes = [m for m in mistakes if m.value is not None]
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, prefix=prefix)
    if any(r == FILLER for r in reasons):
        # an easy item still owes every wrong answer a mistake a teacher can name
        raise ItemError("a distractor with no named misconception")
    return Item(name, skill, "easy", seed, stem, "mcq", key, letter, rationale,
                choices, reasons, latex, table=table, figure=figure, params=params)


def _spr(name, skill, seed, stem, key, mistakes, rationale, params) -> Item:
    return Item(name, skill, "easy", seed, stem, "spr", key, key.gridin(), rationale,
                params=params,
                spr_mistakes=gridin_mistakes(key, [m for m in mistakes
                                                   if m.value is not None]))


# ------------------------------------------------ a frequency table, read

MAX_ASKS = {      # by the frame's column heading
    "Number of books": "What is the greatest number of books any visitor checked out?",
    "Number of goals": "What is the greatest number of goals the team scored in a game?",
    "Number of people": "What is the greatest number of people reported for a household?",
    "Number correct": "What is the greatest number of questions any student answered "
                      "correctly?",
    "Number of days": "What is the greatest number of days any employee rode a bicycle "
                      "to work?",
    "Heads ready to pick": "What is the greatest number of heads ready to pick in any "
                           "row?",
    "Paintings sold": "What is the greatest number of paintings any artist sold?",
    "Number of eggs": "What is the greatest number of eggs found in a nest?",
}


def freq_stat_easy1(rng: random.Random, seed: int, *, values=None, freqs=None, ask=None,
                    v=None, intro=None, ask_phrase=None, head=None, fmt=None,
                    wrongs=None) -> Item:
    """How many have at least v, which value is most common, or which is greatest."""
    fr = rng.choice([f for f in FREQ_FRAMES if f["at_least"]])
    ask = ask or rng.choice(["at_least", "at_least", "mode", "max"])
    if values is None:
        values, freqs = draw_table(rng, fr["pool"], skew=False, top=9)
        if ask == "max" and rng.random() < 0.5:
            freqs[-1] = 0           # a last row nobody is in: the greatest value is above it
    values, freqs = [q(x) for x in values], [int(f) for f in freqs]
    n = sum(freqs)
    rows = list(zip(values, freqs))
    present = [x for x, f in rows if f > 0]
    if ask == "at_least":
        inner = [x for x in values[1:-1] if x >= 2]
        if v is None:
            if not inner:
                raise ItemError("no threshold inside the table")
            v = rng.choice(inner)
        v = q(v)
        key = E(sum(f for x, f in rows if x >= v))
        cands = {
            "only_row": Mis(f"counted only the row for {num_str(v)}, not the rows above "
                            f"it", E(dict(rows)[v])),
            "more_than": Mis(f"left out the row for {num_str(v)}, reading at least as "
                             f"more than", E(sum(f for x, f in rows if x > v))),
            "below": Mis(f"counted the rows below {num_str(v)} instead of the rows at or "
                         f"above it", E(sum(f for x, f in rows if x < v))),
            "plus_values": Mis("added the values in those rows instead of their "
                               "frequencies", E(sum(x for x, f in rows if x >= v))),
            "total": Mis("counted every row in the table", E(n)),
        }
        question = fr["at_least"].format(v=num_str(v))
        rationale = (f"The rows for {num_str(v)} and above have frequencies "
                     f"{', '.join(str(f) for x, f in rows if x >= v)}, which add to "
                     f"{key.plain()}.")
    elif ask == "mode":
        top = max(freqs)
        if freqs.count(top) != 1:
            raise ItemError("two values tie for the greatest frequency")
        key = E(values[freqs.index(top)])
        low = min(freqs)
        cands = {
            "top_freq": Mis("gave the greatest frequency instead of the value that has "
                            "it", E(top)),
            "max_value": Mis("picked the greatest value in the table", E(max(values))),
            "least_freq": Mis("picked the value with the least frequency",
                              E(values[freqs.index(low)]) if freqs.count(low) == 1
                              else None),
            "middle_row": Mis("picked the value in the middle row of the table",
                              E(values[len(values) // 2])),
        }
        question = fr["mode"]
        rationale = (f"The greatest frequency in the table is {top}, in the row for "
                     f"{key.plain()}.")
    else:
        if not present:
            raise ItemError("an empty table")
        key = E(max(present))
        last = values[-1]
        cands = {
            "empty_row": Mis("read the last row of the table, which has a frequency of "
                             "0, so no value in the data set equals it",
                             E(last) if dict(rows)[last] == 0 else None),
            "top_freq": Mis("gave the greatest frequency instead of a data value",
                            E(max(freqs))),
            "key_freq": Mis("gave the frequency of the greatest value rather than the "
                            "value", E(dict(rows)[max(present)])),
            "mode": Mis("gave the most common value instead of the greatest",
                        E(values[freqs.index(max(freqs))])
                        if freqs.count(max(freqs)) == 1 else None),
            "total": Mis("gave the number of data values instead", E(n)),
        }
        question = MAX_ASKS.get(fr["head"], "What is the greatest value in the data?")
        rationale = (f"The greatest value with a frequency of at least 1 is "
                     f"{key.plain()}.")
    order = list(wrongs) if wrongs else list(cands)
    mistakes = [cands[k] for k in order if k in cands]
    head = head or fr["head"]
    table = [[head, "Frequency"]] + [[num_str(x), str(f)] for x, f in rows]
    stem = f"{intro or fr['intro'].format(n=n)} {ask_phrase or question}"
    P = {"kind": "ovd_freq_easy1", "values": [float(x) for x in values],
         "freqs": list(freqs), "ask": ask, "v": None if v is None else float(v)}
    if fmt == "spr":
        item = _spr("ovd.freq_stat_easy1", "reading a frequency table", seed, stem, key,
                    mistakes, rationale, P)
        item.table = table
        return item
    return _mcq(rng, "ovd.freq_stat_easy1", "reading a frequency table", seed, stem,
                key, mistakes, rationale, P, table=table)


# ----------------------------------------------------- a dot plot, read

DOT_FRAMES = [
    ("goals", "Number of games", (0, 0),
     "The dot plot shows the number of goals a hockey team scored in each of its games "
     "this season.",
     "The bar graph shows the number of games in which a hockey team scored each number of goals this season.",
     {"exactly": "In how many games did the team score exactly {v} goals?",
      "more": "In how many games did the team score more than {v} goals?",
      "mode": "What number of goals did the team score most often?"}),
    ("deliveries", "Number of days", (3, 10),
     "Each dot in the dot plot represents one day and shows how many deliveries a "
     "florist made that day.",
     "The bar graph shows the number of days on which a florist made each number of deliveries last month.",
     {"exactly": "On how many days did the florist make exactly {v} deliveries?",
      "more": "On how many days did the florist make more than {v} deliveries?",
      "mode": "What number of deliveries did the florist make most often?"}),
    ("visits", "Number of students", (0, 1),
     "Each student in a class reported how many times they visited the school library "
     "last month. The results are shown in the dot plot.",
     "Each student in a class reported how many times they visited the school library last month. The bar graph shows the results.",
     {"exactly": "How many students visited the library exactly {v} times?",
      "more": "How many students visited the library more than {v} times?",
      "mode": "What number of library visits is most common among these students?"}),
    ("nests", "Number of trees", (0, 1),
     "Along a trail, a park ranger counted the bird nests in each tree. The dot plot "
     "shows the results.",
     "Along a trail, a park ranger counted the bird nests in each tree. The bar graph shows the results.",
     {"exactly": "How many trees had exactly {v} nests?",
      "more": "How many trees had more than {v} nests?",
      "mode": "What number of nests was found in the most trees?"}),
    ("books", "Number of students", (1, 6),
     "The dot plot shows how many books each student in a reading club finished over "
     "the summer.",
     "The bar graph shows how many books each student in a reading club finished over the summer.",
     {"exactly": "How many students finished exactly {v} books?",
      "more": "How many students finished more than {v} books?",
      "mode": "What number of books did the most students finish?"}),
]


def new_data_set_easy1(rng: random.Random, seed: int, *, counts=None, ask=None, v=None,
                       intro=None, ask_phrase=None, presentation=None, xlabel=None,
                       ylabel=None, wrongs=None) -> Item:
    """Count the dots (or the bar) at a value, above a value, or find the tallest."""
    thing, unit, (b0, b1), intro_t, intro_bars, asks = rng.choice(DOT_FRAMES)
    ask = ask or rng.choice(["exactly", "more", "mode"])
    presentation = presentation or rng.choice(["dots", "dots", "bars"])
    if counts is None:
        base = rng.randint(b0, b1)
        width = rng.choice([4, 5, 6])
        counts = {base + i: rng.randint(1, 6) for i in range(width + 1)}
    counts = {q(x): int(c) for x, c in sorted(counts.items())}
    keys = sorted(counts)
    values = [x for x, c in counts.items() for _ in range(c)]
    total = len(values)
    at = lambda x: counts.get(x, 0)                              # noqa: E731
    word = "bar" if presentation == "bars" else "dots"

    def beside(x, step):
        i = keys.index(x) + step
        return keys[i] if 0 <= i < len(keys) else None

    if ask == "mode":
        top = max(counts.values())
        if list(counts.values()).count(top) != 1:
            raise ItemError("two columns tie for the tallest")
        key = E(next(x for x, c in counts.items() if c == top))
        cands = {
            "top_count": Mis("gave the number of dots in the tallest column instead of "
                             "the value under it" if word == "dots" else
                             "gave the height of the tallest bar instead of the value "
                             "under it", E(top)),
            "max_value": Mis("picked the greatest value on the plot", E(max(values))),
            "min_value": Mis("picked the least value on the plot", E(min(values))),
            "median": Mis("found the median instead of the most common value",
                          E(median(values))),
        }
        rationale = (f"The tallest column, {top}, is above {key.plain()}.")
    else:
        if v is None:
            inner = [x for x in keys[1:-1] if x >= 2]
            if not inner:
                raise ItemError("no value inside the plot to ask about")
            v = rng.choice(inner)
        v = q(v)
        nxt, prev = beside(v, 1), beside(v, -1)
        if ask == "exactly":
            key = E(at(v))
            cands = {
                "next": Mis(f"read the column for the next value, {num_str(nxt)}",
                            E(at(nxt))) if nxt is not None else Mis("", None),
                "prev": Mis(f"read the column for the value before it, {num_str(prev)}",
                            E(at(prev))) if prev is not None else Mis("", None),
                "value": Mis("gave the value itself rather than how many there are",
                             E(v)),
                "at_least": Mis(f"counted {num_str(v)} and every value above it",
                                E(sum(c for x, c in counts.items() if x >= v))),
                "total": Mis("counted everything on the plot", E(total)),
                "tallest_other": Mis("read the tallest of the other columns instead of "
                                     "the one asked about",
                                     E(max(c for x, c in counts.items() if x != v))),
                "shortest": Mis("read the shortest column instead of the one asked "
                                "about", E(min(counts.values()))),
            }
            rationale = f"The column above {num_str(v)} shows {key.plain()}."
        else:
            key = E(sum(c for x, c in counts.items() if x > v))
            cands = {
                "at_least": Mis(f"included {num_str(v)} itself, reading more than as at "
                                f"least", E(sum(c for x, c in counts.items() if x >= v))),
                "below": Mis(f"counted the values below {num_str(v)} instead of above "
                             f"it", E(sum(c for x, c in counts.items() if x < v))),
                "next": Mis(f"counted only the next value, {num_str(nxt)}",
                            E(at(nxt))) if nxt is not None else Mis("", None),
                "total": Mis("counted everything on the plot", E(total)),
            }
            rationale = (f"Adding the columns for every value greater than {num_str(v)} "
                         f"gives {key.plain()}.")
    order = list(wrongs) if wrongs else list(cands)
    mistakes = [cands[k] for k in order if k in cands]
    xlabel = xlabel or f"Number of {thing}"
    if presentation == "bars":
        figure = bar([num_str(x) for x in keys], [counts[x] for x in keys],
                     xlabel=xlabel, ylabel=ylabel or unit)
    else:
        shuffled = list(values)
        rng.shuffle(shuffled)
        figure = dotplot([float(x) for x in shuffled], xlabel=xlabel)
    intro = intro or (intro_bars if presentation == "bars" else intro_t)
    question = ask_phrase or asks[ask].format(v=num_str(v) if v is not None else "")
    stem = f"{intro} {question}"
    P = {"kind": "ovd_dot_easy1", "values": [float(x) for x in values], "ask": ask,
         "v": None if v is None else float(v)}
    return _mcq(rng, "ovd.new_data_set_easy1", "reading a dot plot", seed, stem, key,
                mistakes, rationale, P, figure=figure)


# ------------------------------------------- a total from a mean, and back

TOTAL_FRAMES = [
    ((5, 12), (18, 45), "trips",
     "A city bus made {n} trips on Monday and carried a mean of {m} passengers per "
     "trip. How many passengers did the bus carry in all on Monday?",
     "A city bus carried a total of {t} passengers on {n} trips on Monday. What was "
     "the mean number of passengers per trip?"),
    ((8, 20), (12, 30), "students",
     "At a bake sale, {n} students sold a mean of {m} cookies each. What was the total "
     "number of cookies the students sold?",
     "For a school fund-raiser, {n} students sold a total of {t} cookies. What is the "
     "mean number of cookies sold per student?"),
    ((5, 14), (20, 60), "days",
     "Over {n} days, the hens on a farm laid a mean of {m} eggs per day. How many eggs "
     "did the hens lay in all during those days?",
     "The hens on a farm laid {t} eggs over {n} days. What was the mean number of "
     "eggs laid per day?"),
    ((5, 15), (12, 40), "days",
     "Ana read for {n} days and read a mean of {m} pages per day. What is the total "
     "number of pages Ana read?",
     "Ana read a total of {t} pages over {n} days. What is the mean number of pages "
     "she read per day?"),
    ((4, 12), (8, 25), "weeks",
     "Over {n} weeks, Jordan saved a mean of {m$} per week. How much money, in "
     "dollars, did Jordan save in all?",
     "Jordan saved a total of {t$} over {n} weeks. What is the mean amount, in "
     "dollars, Jordan saved per week?"),
    ((6, 18), (8, 30), "members",
     "The {n} members of a running club ran a mean of {m} miles each last week. What "
     "is the total number of miles the members ran?",
     "The {n} members of a running club ran a total of {t} miles last week. What is "
     "the mean number of miles run per member?"),
]


def mean_totals_easy1(rng: random.Random, seed: int) -> Item:
    """total = mean x count, one way or the other, in one step."""
    (n0, n1), (m0, m1), units, total_text, mean_text = rng.choice(TOTAL_FRAMES)
    ask = rng.choice(["total", "mean"])
    n, m = rng.randint(n0, n1), rng.randint(m0, m1)
    t = n * m
    whole = lambda x: E(x) if q(x).denominator == 1 else None   # noqa: E731
    if ask == "total":
        text = total_text
        key = E(t)
        mistakes = [
            Mis("gave the mean, not the total", E(m)),
            Mis("added the mean and the count instead of multiplying them", E(n + m)),
            Mis(f"multiplied the mean by one fewer than the number of {units}",
                E((n - 1) * m)),
            Mis(f"multiplied the mean by one more than the number of {units}",
                E((n + 1) * m)),
            Mis("divided the mean by the count instead of multiplying",
                whole(F(m, n))),
        ]
        rationale = f"The total is the mean times the count: {m} × {n} = {t}."
    else:
        text = mean_text
        key = E(m)
        mistakes = [
            Mis("subtracted the count from the total instead of dividing", E(t - n)),
            Mis(f"gave the number of {units} instead of the mean", E(n)),
            Mis(f"divided by one more than the number of {units}", whole(F(t, n + 1))),
            Mis(f"divided by one fewer than the number of {units}", whole(F(t, n - 1))),
            Mis("multiplied the total by the count instead of dividing", E(t * n)),
        ]
        rationale = f"The mean is the total divided by the count: {t} ÷ {n} = {m}."
    stem = (text.replace("{m$}", f"${m}").replace("{t$}", f"${num_str(t)}")
            .format(n=n, m=m, t=num_str(t)))
    P = {"kind": "ovd_mean_totals_easy1", "ask": ask, "n": n, "m": m}
    if rng.random() < 0.3:
        return _spr("ovd.mean_totals_easy1", "mean and total", seed, stem, key,
                    mistakes, rationale, P)
    return _mcq(rng, "ovd.mean_totals_easy1", "mean and total", seed, stem, key,
                mistakes, rationale, P)


# ----------------------------------------------- the value a mean forces

MISSING_FRAMES = [
    ((68, 98), "Maya's scores, in points, on {k} history tests are shown, where x is "
               "her score on the last test.",
     "If the mean of the {k} scores is {m} points, what is the value of x?"),
    ((8, 26), "The numbers of points a basketball player scored in her last {k} games "
              "are shown, where x is the number she scored in the last game.",
     "If she scored a mean of {m} points per game in these {k} games, what is the "
     "value of x?"),
    ((40, 80), "The heights, in centimeters, of {k} tomato plants in a garden are "
               "shown, where x is the height of the last plant.",
     "The mean height of the {k} plants is {m} centimeters. What is the value of x?"),
    ((58, 86), "The high temperatures, in degrees Fahrenheit, in a town on {k} days "
               "are shown, where x is the high temperature on the last day.",
     "If the mean high temperature for the {k} days is {m} degrees Fahrenheit, what "
     "is the value of x?"),
    ((30, 80), "The numbers of customers a food truck served on {k} days are shown, "
               "where x is the number served on the last day.",
     "If the food truck served a mean of {m} customers per day on these {k} days, "
     "what is the value of x?"),
]


def unknown_value_easy1(rng: random.Random, seed: int) -> Item:
    """The mean of k values is m; every value but x is shown."""
    (lo, hi), intro, question = rng.choice(MISSING_FRAMES)
    k = rng.choice([4, 5])
    known = [rng.randint(lo, hi) for _ in range(k - 1)]
    m = rng.randint(lo + (hi - lo) // 4, hi - (hi - lo) // 4)
    x = k * m - sum(known)
    if not lo <= x <= hi or x == m:
        raise ItemError("the missing value is out of range, or is the mean itself")
    key = E(x)
    shown = mean(known)
    mistakes = [
        Mis("averaged only the values that are shown",
            E(shown) if shown.denominator == 1 else None),
        Mis("took the missing value to be the mean itself", E(m)),
        Mis(f"multiplied the mean by {k - 1}, the number of values shown, instead of "
            f"by all {k}", E((k - 1) * m - sum(known))
            if (k - 1) * m - sum(known) > 0 else None),
        Mis("found the total the mean requires and stopped", E(k * m)),
        Mis(f"multiplied the mean by {k + 1} instead of by {k}",
            E((k + 1) * m - sum(known))),
    ]
    line = ", ".join(str(v) for v in known) + ", x"
    words = count_word(k)
    stem = (f"{intro.format(k=words)}\n{line}\n"
            f"{question.format(k=words, m=m)}")
    rationale = (f"The {k} values must total {k} × {m} = {k * m}. The values shown "
                 f"total {sum(known)}, so x = {k * m} − {sum(known)} = {x}.")
    P = {"kind": "ovd_unknown_easy1", "known": known, "mean": m}
    return _mcq(rng, "ovd.unknown_value_easy1", "a missing value", seed, stem, key,
                mistakes, rationale, P)
