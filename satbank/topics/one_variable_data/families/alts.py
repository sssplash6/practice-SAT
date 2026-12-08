"""Second wordings for the templates that read the same every time (math wave m1).

Each `_alt1` here asks exactly the mathematics of its parent and names exactly
its parent's wrong answers. Where the parent takes `intro`, `ask_phrase` and
the data as keywords, the alternate draws numbers that suit its own situation
and hands them to the parent, so the misconception pool, the difficulty label
and the rationale are the parent's own and cannot drift from it. The two
grid-in parents take no keywords, so their alternates are written out here in
full, with the parent's three named mistakes.

Nothing in this file is called by an original template, and no original
template's pools, frames or random draws are touched: every alternate only
reads the parent's module.
"""

from __future__ import annotations

import random
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from ..common import num_str
from .compare import compare_sets, new_data_set, sd_compare
from .freq import freq_choose, freq_order, freq_stat, freq_two_groups
from .means import must_be_true

__all__ = ["shifted_mean_alt1", "scaled_range_alt1", "freq_stat_alt1",
           "freq_order_alt1", "freq_two_groups_alt1", "freq_choose_alt1",
           "compare_sets_alt1", "sd_compare_alt1", "new_data_set_alt1",
           "must_be_true_alt1", "FREQ_FRAMES", "draw_table"]


def _rekind(item: Item, kind: str) -> Item:
    item.params = dict(item.params)
    item.params["kind"] = kind
    return item


def _money(v) -> str:
    return "$" + num_str(v)


# ------------------------------------------------- the mean after a shift

SHIFT_MEAN_FRAMES = [
    ((15, 32), (62, 84), (2, 10),
     "A teacher graded a quiz taken by {n} students, and the mean score was {m} "
     "points. The teacher then added {s} bonus points to every student's score. What "
     "is the mean score, in points, after the bonus points are added?"),
    ((6, 14), (15, 28), (1, 3),
     "The mean hourly wage of the {n} employees at a bakery is {m$}. Every employee "
     "then receives a raise of {s$} per hour. What is the new mean hourly wage, in "
     "dollars?"),
    ((7, 30), (41, 88), (1, 4),
     "A weather station recorded the high temperature in a town on each of {n} days, "
     "and the mean of these temperatures was {m} degrees Fahrenheit (°F). The station "
     "later found that its thermometer had read {s}°F too low every day. What is the "
     "mean of the corrected temperatures, in °F?"),
    ((12, 40), (24, 48), (2, 10),
     "The {n} members of a hiking club have a mean age of {m} years. What will the "
     "mean age of these same members be {s} years from now?"),
    ((10, 35), (6, 30), (1, 3),
     "At a post office, {n} packages have a mean weight of {m} pounds. Each package is "
     "then placed in a shipping box that weighs {s} pounds. What is the mean weight, "
     "in pounds, of the packages in their boxes?"),
    ((10, 24), (4, 15), (2, 6),
     "In a science class, {n} bean seedlings had a mean height of {m} centimeters on "
     "Monday. By Friday, each seedling had grown exactly {s} centimeters taller. What "
     "was the mean height, in centimeters, of the seedlings on Friday?"),
    ((8, 16), (58, 80), (1, 3),
     "A stopwatch was started late at a track meet, so each of the {n} times recorded "
     "for one race is {s} seconds too short. The mean of the recorded times is {m} "
     "seconds. What is the mean of the runners' actual times, in seconds?"),
    ((8, 30), (6, 20), (1, 4),
     "A city's {n} bus routes have a mean length of {m} miles. If each route is "
     "extended by {s} miles, what will the mean length of the routes be, in miles?"),
]


def shifted_mean_alt1(rng: random.Random, seed: int) -> Item:
    i = rng.randrange(len(SHIFT_MEAN_FRAMES))
    (n0, n1), (m0, m1), (s0, s1), text = SHIFT_MEAN_FRAMES[i]
    n, m, s = rng.randint(n0, n1), rng.randint(m0, m1), rng.randint(s0, s1)
    stem = (text.replace("{m$}", _money(m)).replace("{s$}", _money(s))
            .format(n=n, m=m, s=s))
    key = E(m + s)
    return Item(
        "ovd.shifted_mean_grid_alt1", "mean of a data set", "easy", seed, stem,
        "spr", key, key.gridin(),
        f"Adding {s} to every value adds {s} to the total for each of the {n} values, "
        f"so the mean goes up by {s}, from {m} to {m + s}.",
        params={"kind": "ovd_supply_shift_mean_alt1", "n": n, "mean": m, "shift": s,
                "frame": i},
        spr_mistakes=gridin_mistakes(key, [
            Mis("left the mean unchanged", E(m)),
            Mis("added the change to the total before dividing by n", E(F(m) + F(s, n))),
            Mis("multiplied the shift by the number of values", E(m + n * s)),
        ]),
    )


# ------------------------------------------------ the range after scaling

SCALE_FRAMES = [
    ((2, 6), (12, 12),
     "The heights of the sunflowers in a garden have a range of {r} feet. Given that "
     "1 foot is equal to 12 inches, what is the range of the heights, in inches?"),
    ((8, 40), (3, 3),
     "The distances of the kicks a football player made in one game have a range of "
     "{r} yards. Given that 1 yard is equal to 3 feet, what is the range of these "
     "distances, in feet?"),
    ((2, 9), (60, 60),
     "The flight times of the routes an airline flies from one airport have a range "
     "of {r} hours. What is the range of these flight times, in minutes?"),
    ((2, 12), (2, 3),
     "The prices of the {n} kinds of notebooks sold at a store have a range of {r$}. "
     "If the store {verb} every price, what is the range of the new prices, in "
     "dollars?"),
    ((50, 400), (2, 6),
     "The amounts of the dry ingredients in a bread recipe have a range of {r} grams. "
     "A baker makes a batch that uses {k} times the amount of each ingredient. What "
     "is the range, in grams, of the amounts in the larger batch?"),
    ((3, 12), (2, 9),
     "On a map, the distances from a town hall to {n} parks have a range of {r} "
     "centimeters. Each centimeter on the map represents {k} kilometers. What is the "
     "range, in kilometers, of the actual distances from the town hall to the parks?"),
    ((2, 9), (1000, 1000),
     "The masses of {n} rock samples a geologist collected have a range of {r} "
     "kilograms. What is the range of the masses, in grams?"),
    ((5, 40), (6, 24),
     "A warehouse ships soup only in full boxes of {k} cans each. The numbers of boxes "
     "it shipped on the days of one week have a range of {r}. What is the range of the "
     "numbers of cans it shipped on those days?"),
]


def scaled_range_alt1(rng: random.Random, seed: int) -> Item:
    i = rng.randrange(len(SCALE_FRAMES))
    (r0, r1), (k0, k1), text = SCALE_FRAMES[i]
    r = rng.randint(r0, r1)
    k = rng.choice([6, 12, 24]) if (k0, k1) == (6, 24) else rng.randint(k0, k1)
    n = rng.randint(5, 15)
    stem = (text.replace("{r$}", _money(r))
            .format(r=r, k=k, n=n, verb={2: "doubles", 3: "triples"}.get(k, "")))
    key = E(r * k)
    return Item(
        "ovd.scaled_range_grid_alt1", "range of a data set", "easy", seed, stem,
        "spr", key, key.gridin(),
        f"Multiplying every value by {k} multiplies the difference between the "
        f"greatest and least values by {k}, so the new range is {r} × {k} = {r * k}.",
        params={"kind": "ovd_supply_scaled_range_alt1", "range": r, "factor": k,
                "frame": i},
        spr_mistakes=gridin_mistakes(key, [
            Mis("left the range unchanged", E(r)),
            Mis("added the factor to the range", E(r + k)),
            Mis("divided the range by the factor", E(F(r, k))),
        ]),
    )


# ----------------------------------------------------- frequency tables
#
# One bank of situations serves the two frequency-table alternates and the easy
# frequency-table template. Each frame says what a row counts, which values it
# can take, and how a question about it is asked.

FREQ_FRAMES = [
    {"intro": "A librarian recorded how many books each of {n} visitors checked out "
              "on Saturday. The frequency table summarizes the results.",
     "head": "Number of books", "pool": list(range(0, 8)),
     "about": "number of books checked out per visitor",
     "plural": "numbers of books checked out",
     "at_least": "How many visitors checked out at least {v} books?",
     "mode": "What number of books was checked out by the most visitors?"},
    {"intro": "The frequency table shows the number of goals a soccer team scored in "
              "each of its {n} games last season.",
     "head": "Number of goals", "pool": list(range(0, 7)),
     "about": "number of goals the team scored per game",
     "plural": "numbers of goals the team scored",
     "at_least": "In how many games did the team score at least {v} goals?",
     "mode": "What number of goals did the team score most often?"},
    {"intro": "In a survey of {n} households, each household reported how many people "
              "live in its home. The results are shown in the frequency table.",
     "head": "Number of people", "pool": list(range(1, 9)),
     "about": "number of people per household",
     "plural": "household sizes reported",
     "at_least": "How many of the households have at least {v} people?",
     "mode": "What household size was reported most often?"},
    {"intro": "A quiz has 10 questions. The frequency table shows how many questions "
              "each student in a class of {n} answered correctly.",
     "head": "Number correct", "pool": list(range(3, 11)),
     "about": "number of questions answered correctly",
     "plural": "numbers of correct answers",
     "at_least": "How many students answered at least {v} questions correctly?",
     "mode": "What number of correct answers occurred most often?"},
    {"intro": "A shoe store sold {n} pairs of running shoes in one week. The frequency "
              "table shows the sizes of the shoes sold.",
     "head": "Shoe size", "pool": [F(12 + i, 2) for i in range(13)],
     "about": "shoe size of the pairs sold", "plural": "shoe sizes sold",
     "at_least": None, "mode": None, "halves": True},
    {"intro": "Each of the {n} employees at an office reported how many days last week "
              "they rode a bicycle to work. The results are summarized in the "
              "frequency table.",
     "head": "Number of days", "pool": list(range(0, 6)),
     "about": "number of days an employee rode a bicycle to work",
     "plural": "numbers of days reported",
     "at_least": "How many employees rode a bicycle to work on at least {v} days?",
     "mode": "What number of days was reported by the most employees?"},
    {"intro": "A farmer planted {n} rows of lettuce and counted how many heads in each "
              "row were ready to pick. The frequency table shows the counts.",
     "head": "Heads ready to pick", "pool": list(range(8, 19)),
     "about": "number of heads ready to pick per row",
     "plural": "numbers of heads ready to pick",
     "at_least": "In how many rows were at least {v} heads ready to pick?",
     "mode": "What number of heads ready to pick occurred in the most rows?"},
    {"intro": "At an art fair, {n} artists each recorded the number of paintings they "
              "sold. The frequency table shows the results.",
     "head": "Paintings sold", "pool": list(range(0, 9)),
     "about": "number of paintings sold per artist",
     "plural": "numbers of paintings sold",
     "at_least": "How many artists sold at least {v} paintings?",
     "mode": "What number of paintings did the most artists sell?"},
    {"intro": "A park ranger counted the eggs in each of {n} robin nests. The "
              "frequency table shows the results.",
     "head": "Number of eggs", "pool": list(range(1, 7)),
     "about": "number of eggs per nest", "plural": "numbers of eggs counted",
     "at_least": "How many nests held at least {v} eggs?",
     "mode": "What number of eggs was found in the most nests?"},
]


def draw_table(rng: random.Random, pool, skew: bool, k=None, top: int = 8):
    """Consecutive values from the frame's pool and a count for each.

    The skewed draw follows the parent's: the counts fall from the first row to
    the last and the last value sits further out, so the data lean right.
    """
    k = k or rng.randint(4, 6)
    if k > len(pool):
        raise ItemError("the pool is too short for this many rows")
    at = rng.randint(0, len(pool) - k)
    idx = list(range(at, at + k))
    freqs = [rng.randint(1, top) for _ in range(k)]
    if skew:
        freqs = sorted(freqs, reverse=True)
        room = len(pool) - 1 - idx[-1]
        if room > 0 and rng.random() < 0.6:
            idx[-1] += rng.randint(1, room)
    return [pool[i] for i in idx], freqs


FREQ_ASKS = {
    "mean": ["What is the mean {about}?",
             "Based on the table, what is the mean {about}?"],
    "median": ["What is the median {about}?",
               "Based on the table, what is the median {about}?"],
    "range": ["What is the range of the {plural}?",
              "Based on the table, what is the range of the {plural}?"],
    "mean_minus_median": ["By how much does the mean of the {plural} exceed the "
                          "median?",
                          "How much greater is the mean of the {plural} than the "
                          "median?"],
}


def freq_stat_alt1(rng: random.Random, seed: int) -> Item:
    ask = rng.choice(["mean", "median", "mean", "range", "mean_minus_median"])
    # a mean of half sizes runs to five decimal places, which no option prints
    fr = rng.choice([f for f in FREQ_FRAMES if not f.get("halves")])
    values, freqs = draw_table(rng, fr["pool"], skew=(ask != "mean_minus_median"))
    n = sum(freqs)
    if ask == "mean_minus_median":
        data = sorted(v for v, f in zip(values, freqs) for _ in range(f))
        mid = data[n // 2] if n % 2 else F(data[n // 2 - 1] + data[n // 2], 2)
        if F(sum(data, F(0)), n) <= mid:
            raise ItemError("the mean does not exceed the median here")
    question = rng.choice(FREQ_ASKS[ask]).format(about=fr["about"], plural=fr["plural"])
    item = freq_stat(rng, seed, values=values, freqs=freqs, ask=ask,
                     context=("", fr["head"], "", "", ""), head_v=fr["head"],
                     intro=fr["intro"].format(n=n), ask_phrase=question)
    return _rekind(item, "ovd_freq_stat_alt1")


ORDER_ASKS = [
    "Which of the following correctly orders the mean, median, and mode of the "
    "{plural}?",
    "Which of the following lists the mean, median, and mode of these data from "
    "least to greatest?",
    "Which of the following correctly compares the mean, median, and mode of the "
    "{plural}?",
]


def freq_order_alt1(rng: random.Random, seed: int) -> Item:
    fr = rng.choice(FREQ_FRAMES)
    values, freqs = draw_table(rng, fr["pool"], skew=True)
    item = freq_order(rng, seed, values=values, freqs=freqs,
                      context=("", fr["head"], "", "", ""), head_v=fr["head"],
                      intro=fr["intro"].format(n=sum(freqs)),
                      ask_phrase=rng.choice(ORDER_ASKS).format(plural=fr["plural"]))
    return _rekind(item, "ovd_freq_order_alt1")


# ------------------------------------------------ two frequency columns

TWO_FRAMES = [
    ("Number of cars", list(range(0, 5)),
     "A survey asked families on two streets how many cars they own. Data set A gives "
     "the responses of the {na} families on Elm Street, and data set B gives the "
     "responses of the {nb} families on Oak Street. The table shows the frequency "
     "distribution of each data set."),
    ("Number correct", list(range(0, 7)),
     "Two classes took the same 6-question quiz. Data set A shows how many questions "
     "each of {na} students in one class answered correctly, and data set B shows the "
     "same for {nb} students in the other class. The frequencies are shown in the "
     "table."),
    ("Number of nights", list(range(1, 8)),
     "A hotel chain recorded how many nights guests stayed at two of its hotels during "
     "one month. Data set A gives the stays of {na} guests at the airport hotel, and "
     "data set B gives the stays of {nb} guests at the beach hotel."),
    ("Shots made", list(range(0, 6)),
     "In a free-throw contest, every player took 5 shots. Data set A shows the number "
     "of shots made by {na} players from the Tigers, and data set B shows the number "
     "made by {nb} players from the Hawks. The table gives the frequency of each "
     "number."),
    ("Hours of sleep", list(range(4, 11)),
     "Researchers asked {na} high school students and {nb} college students how many "
     "hours they slept the night before. Data set A gives the high school students' "
     "answers, and data set B gives the college students' answers."),
    ("Number of visits", list(range(1, 8)),
     "A clinic recorded how many times each patient visited during one year. Data set "
     "A gives the visits of {na} patients who live in the city, and data set B gives "
     "the visits of {nb} patients who live outside the city."),
    ("Number of tomatoes", list(range(2, 13)),
     "A gardener counted the ripe tomatoes on each plant in two garden beds. Data set A "
     "gives the counts from {na} plants in the sunny bed, and data set B gives the "
     "counts from {nb} plants in the shady bed."),
    ("Books borrowed", list(range(0, 6)),
     "A school librarian asked students in two grades how many library books they "
     "borrowed last month. Data set A shows the answers of {na} sixth graders, and "
     "data set B shows the answers of {nb} seventh graders."),
]

TWO_ASKS = {
    "median_difference": [
        "How much greater is the median of data set B than the median of data set A?",
        "The median of data set B is how much greater than the median of data set A?",
        "By how much does the median of data set B exceed the median of data set A?"],
    "compare_means": [
        "Which statement best compares the means of data set A and data set B?",
        "Which of the following is true about the means of the two data sets?"],
}


def freq_two_groups_alt1(rng: random.Random, seed: int) -> Item:
    ask = rng.choice(["median_difference", "compare_means"])
    label, pool, intro = rng.choice(TWO_FRAMES)
    k = rng.randint(4, min(6, len(pool)))
    at = rng.randint(0, len(pool) - k)
    values = pool[at:at + k]
    fa = [rng.randint(0, 9) for _ in range(k)]
    fb = fa[::-1] if rng.random() < 0.5 else [rng.randint(0, 9) for _ in range(k)]
    na, nb = sum(fa), sum(fb)
    if na < 5 or nb < 5:
        raise ItemError("too few values in a data set")
    item = freq_two_groups(rng, seed, values=values, fa=fa, fb=fb, ask=ask,
                           label=label, context=(label, "values", "values", 0, 0, (1,)),
                           intro=intro.format(na=na, nb=nb),
                           ask_phrase=rng.choice(TWO_ASKS[ask]))
    return _rekind(item, "ovd_freq_two_alt1")


# ------------------------------------------- four data sets as the options

MATCH_FRAMES = [
    (list(range(10, 31)),
     "A swim coach recorded the number of laps each swimmer completed during a timed "
     "practice. The results are listed below."),
    (list(range(5, 13)),
     "The ages, in years, of the children at a birthday party are listed below."),
    (list(range(1, 13)),
     "A store manager wrote down how many items each customer bought in the express "
     "lane during one hour. The numbers are listed below."),
]

MATCH_ASKS = [
    "Which of the following correctly lists each value in the data and its frequency?",
    "Which of the following frequency tables correctly represents these data?",
    "Which of the following gives each value in the list and the number of times it "
    "occurs?",
]

MEAN_FRAMES = [
    ((50, 60), (5, 10),
     "Four teams took the same fitness test. Each of the following lists the scores "
     "earned by one team's members and how often each score occurred. Which team's "
     "scores have the greatest mean?"),
    ((2, 4), (2, 2),
     "Four groups of hikers recorded the lengths, in miles, of the trails they hiked "
     "this summer. Each of the following lists one group's trail lengths and their "
     "frequencies. For which group is the mean trail length the greatest?"),
]

SKEW_FRAMES = [
    "A statistics student is looking for a data set whose mean is greater than its "
    "median. Which of the following data sets meets this condition?",
    "A teacher wrote four data sets on the board and asked the class to identify the "
    "one with a mean greater than its median. Which data set should the class "
    "identify?",
]


def freq_choose_alt1(rng: random.Random, seed: int) -> Item:
    frames = ([("match_list", f) for f in MATCH_FRAMES]
              + [("greatest_mean", f) for f in MEAN_FRAMES]
              + [("mean_over_median", f) for f in SKEW_FRAMES])
    ask, fr = rng.choice(frames)
    if ask == "match_list":
        pool, intro = fr
        k = rng.randint(3, 4)
        vals = sorted(rng.sample(pool, k))
        counts = [rng.randint(2, 5) for _ in range(k)]
        data = [v for v, c in zip(vals, counts) for _ in range(c)]
        item = freq_choose(rng, seed, ask=ask, data=data,
                           ask_phrase=rng.choice(MATCH_ASKS))
        item.stem = f"{intro}\n{item.stem}"
    elif ask == "greatest_mean":
        (s0, s1), (t0, t1), text = fr
        start, step = rng.randint(s0, s1), rng.randint(t0, t1)
        k = rng.choice([4, 4, 5])
        values = [start + i * step for i in range(k)]
        if values[-1] > 100:
            raise ItemError("a fitness score above 100")
        f = rng.randint(2, 6)
        item = freq_choose(rng, seed, ask=ask, values=values, f=f,
                           g=rng.randint(f + 1, f + 4), h=rng.randint(f + 1, f + 4),
                           ask_phrase=text)
    else:
        item = freq_choose(rng, seed, ask=ask, ask_phrase=fr)
    return _rekind(item, "ovd_freq_choose_alt1")


# ---------------------------------------------- two data sets side by side

LIST_FRAMES = [
    ((18, 45),
     "A biologist measured the lengths, in centimeters, of {n} fish caught in each of "
     "two lakes. Data set A gives the lengths of the fish from Clear Lake, and data "
     "set B gives the lengths of the fish from Mirror Lake."),
    ((40, 110),
     "Two bakeries recorded how many loaves of bread they sold on each of {n} days. "
     "Data set A is for the first bakery, and data set B is for the second bakery."),
    ((15, 90),
     "Data set A lists the number of minutes {n} students in Ms. Rivera's class spent "
     "on homework last night, and data set B lists the number of minutes {n} students "
     "in Mr. Chen's class spent."),
    ((64, 80),
     "The heights, in inches, of {n} players on a school's basketball team are listed "
     "as data set A, and the heights of {n} players on its volleyball team are listed "
     "as data set B."),
    ((2, 40),
     "A weather station recorded the rainfall, in millimeters, on {n} rainy days in May "
     "and on {n} rainy days in June. Data set A shows the May amounts, and data set B "
     "shows the June amounts."),
    ((55, 95),
     "A nurse measured the resting heart rates, in beats per minute, of {n} patients "
     "at each of two clinics. Data set A gives the heart rates of the patients at the "
     "first clinic, and data set B gives the heart rates at the second clinic."),
]

LIST_ASKS = {
    "means_statement": [
        "Which of the following statements correctly compares the means of data set A "
        "and data set B?",
        "Which statement about the means of the two data sets is true?"],
    "which_differ": [
        "Which statement about the means and medians of the two data sets is true?",
        "Which of the following is true about the means and medians of data sets A "
        "and B?"],
    "one_two": [
        "Which of the following statements are true?",
        "Based on the data, which of the following statements are true?"],
}

MONTHS = ["January", "February", "March", "April", "May", "June", "July"]

TABLE_FRAMES = [
    {"intro": "Two museums counted their visitors, in hundreds, in each of {n} months. "
              "The table shows the results.",
     "rows": ("Art museum", "Science museum"), "corner": "Month", "range": (20, 90),
     "labels": lambda n: MONTHS[:n],
     "s1": "The mean number of visitors to the art museum is greater than the mean "
           "number of visitors to the science museum.",
     "s2": "The median number of visitors to the art museum is greater than the median "
           "number of visitors to the science museum."},
    {"intro": "The table shows the number of points two basketball players, Jada and "
              "Kim, scored in each of {n} games.",
     "rows": ("Jada", "Kim"), "corner": "Game", "range": (6, 30),
     "labels": lambda n: [str(i + 1) for i in range(n)],
     "s1": "The mean number of points Jada scored is greater than the mean number of "
           "points Kim scored.",
     "s2": "The median number of points Jada scored is greater than the median number "
           "of points Kim scored."},
]


def _two_lists(rng, lo, hi, n):
    w = hi - lo
    a = [rng.randint(lo + w // 4, hi) for _ in range(n)]
    b = [rng.randint(lo, hi - w // 4) for _ in range(n)]
    return a, b


def compare_sets_alt1(rng: random.Random, seed: int) -> Item:
    frames = [("list", f) for f in LIST_FRAMES] + [("table", f) for f in TABLE_FRAMES]
    how, fr = rng.choice(frames)
    n = rng.choice([5, 7])
    if how == "table":
        a, b = _two_lists(rng, *fr["range"], n)
        if rng.random() < 0.5:
            a, b = b, a
        item = compare_sets(rng, seed, a=a, b=b, ask="one_two", presentation="table",
                            labels=fr["labels"](n), row_names=fr["rows"],
                            row_label=fr["corner"], intro=fr["intro"].format(n=n),
                            statements=(fr["s1"], fr["s2"]),
                            ask_phrase=rng.choice(LIST_ASKS["one_two"]))
    else:
        (lo, hi), intro = fr
        a, b = _two_lists(rng, lo, hi, n)
        ask = rng.choice(["means_statement", "one_two", "which_differ"])
        item = compare_sets(rng, seed, a=a, b=b, ask=ask, presentation="lists",
                            intro=intro.format(n=n),
                            ask_phrase=rng.choice(LIST_ASKS[ask]))
    return _rekind(item, "ovd_compare_sets_alt1")


# --------------------------------------------------------------- spread

SD_FRAMES = [
    {"ctx": {"title": "Marathon Finish Time", "quantity": "finish times",
             "member": "runners", "one": "runner", "super": "slowest",
             "unit": "minutes"},
     "n": [200, 300, 400, 500], "mu": (225, 290), "sd": (18, 30), "gap": (5, 20),
     "intro": "A running club compared the marathon finish times of members who "
              "followed two different training programs. The table summarizes the "
              "finish times for each group."},
    {"ctx": {"title": "Apple Weight", "quantity": "weights", "member": "apples",
             "one": "apple", "super": "heaviest", "unit": "grams"},
     "n": [120, 150, 200, 250], "mu": (140, 200), "sd": (8, 16), "gap": (3, 10),
     "intro": "An orchard manager weighed apples picked from two groups of trees. The "
              "table summarizes the weights of the apples from each group."},
    {"ctx": {"title": "Reaction Time", "quantity": "reaction times",
             "member": "drivers", "one": "driver", "super": "slowest",
             "unit": "milliseconds"},
     "n": [50, 80, 100, 150], "mu": (220, 320), "sd": (20, 45), "gap": (8, 25),
     "intro": "In a study, two groups of drivers pressed a brake pedal as soon as a "
              "light turned red. The table summarizes the drivers' reaction times."},
    {"ctx": {"title": "Delivery Time", "quantity": "times", "member": "deliveries",
             "one": "delivery", "super": "slowest", "unit": "minutes"},
     "n": [100, 200, 300, 400], "mu": (25, 45), "sd": (3, 8), "gap": (2, 6),
     "intro": "A restaurant timed its deliveries to two neighborhoods during one month. "
              "The table summarizes the delivery times for each group of deliveries."},
]

SD_HIST_FRAMES = [
    {"thing": "wait times", "unit": "minutes", "a": "store A", "b": "store B",
     "lo": 0, "step": 2,
     "intro": "A grocery chain timed how long customers waited in line at two of its "
              "stores. The histograms summarize the wait times, in minutes, at store A "
              "and store B."},
    {"thing": "lengths", "unit": "centimeters", "a": "river A", "b": "river B",
     "lo": 12, "step": 3,
     "intro": "Researchers measured the lengths of trout caught in two rivers. The "
              "histograms show the distributions of the lengths, in centimeters, for "
              "river A and river B."},
    {"thing": "scores", "unit": "points", "a": "school A", "b": "school B",
     "lo": 30, "step": 10,
     "intro": "Students at two schools took the same reading test. The histograms "
              "summarize the scores, in points, for school A and school B."},
]

SD_ASKS = {
    "summary": ["Which statement is true based on the table?",
                "Based on the table, which of the following must be true?"],
    "histograms": ["Which statement best compares the standard deviations of {thing} "
                   "for these two groups?",
                   "Which of the following correctly compares the standard deviations "
                   "of the two distributions?"],
}


def sd_compare_alt1(rng: random.Random, seed: int) -> Item:
    frames = [("summary", f) for f in SD_FRAMES] + [("histograms", f)
                                                     for f in SD_HIST_FRAMES]
    how, fr = rng.choice(frames)
    if how == "summary":
        sd_a = rng.randint(fr["sd"][0] * 10, fr["sd"][1] * 10) / 10
        sd_b = round(sd_a + rng.randint(fr["gap"][0] * 10, fr["gap"][1] * 10) / 10, 1)
        if rng.random() < 0.5:
            sd_a, sd_b = sd_b, sd_a
        item = sd_compare(rng, seed, presentation="summary", n=rng.choice(fr["n"]),
                          mu=rng.randint(*fr["mu"]), sd_a=sd_a, sd_b=sd_b,
                          context=fr["ctx"], intro=fr["intro"],
                          ask_phrase=rng.choice(SD_ASKS["summary"]))
    else:
        item = sd_compare(rng, seed, presentation="histograms", context=fr,
                          intro=fr["intro"],
                          ask_phrase=rng.choice(SD_ASKS["histograms"]).format(
                              thing=fr["thing"]))
    return _rekind(item, "ovd_sd_compare_alt1")


# ------------------------------------------------- a new data set from a plot

DOT_SHIFT_FRAMES = [
    (("push-ups", "students", "student", "students"), (8, 25), (2, 8),
     "A gym teacher recorded how many push-ups each student in a class did in one "
     "minute, and the results are shown in the dot plot as data set A. After a month "
     "of training, every student did exactly {c} more push-ups than before, and these "
     "new numbers form data set B."),
    (("points", "players", "player", "players"), (10, 40), (1, 4),
     "In a video game tournament, the number of points each player scored in the first "
     "round is shown in the dot plot as data set A. Every player then received {c} "
     "bonus points, and the new totals form data set B."),
    (("cakes", "days", "day", "days"), (10, 30), (3, 12),
     "A bakery tracked how many cakes it sold each day last month. Each dot in the dot "
     "plot represents one day, and these numbers are data set A. A manager predicts "
     "that next month the bakery will sell {c} more cakes than this on each day, and "
     "the predicted numbers form data set B."),
    (("seedlings", "trays", "tray", "trays"), (5, 15), (2, 6),
     "At a greenhouse, the number of seedlings growing in each tray is shown in the dot "
     "plot as data set A. A worker then plants {c} more seedlings in every tray, and "
     "the new counts are data set B."),
]

DOT_SHIFT_ASKS = [
    "Which of the following correctly compares the medians and the ranges of data sets "
    "A and B?",
    "How do the median and the range of data set B compare with the median and the "
    "range of data set A?",
]

DOT_APPEND_FRAMES = [
    (("pages", "members", "member", "members"), (12, 30), (2, 10),
     "Members of a book club recorded how many pages they read on Monday, and the "
     "results are shown in the dot plot. A new member, who read {x} pages on Monday, "
     "then joins the club. ",
     "Which of the following will be greater when the new member's number is included "
     "than before it is included?"),
    (("fish", "anglers", "angler", "anglers"), (1, 6), (2, 6),
     "The dot plot shows how many fish each angler at a lake caught on Saturday. Later "
     "that day, one more angler reported catching {x} fish. ",
     "If this angler's catch is added to the data, which of the following will "
     "increase?"),
    (("home runs", "players", "player", "players"), (0, 12), (3, 12),
     "Each dot in the dot plot represents a player on a baseball team and shows the "
     "number of home runs the player hit this season. A player who hit {x} home runs "
     "this season then joins the team. ",
     "Which of the following measures will be greater for the team after this player "
     "joins than before?"),
]


def _dot_values(rng, lo, hi):
    base = rng.randint(lo, hi)
    values = []
    for i in range(rng.choice([4, 5, 6]) + 1):
        values += [base + i] * rng.randint(1, 5)
    rng.shuffle(values)
    return values


def new_data_set_alt1(rng: random.Random, seed: int) -> Item:
    frames = ([("shift", f) for f in DOT_SHIFT_FRAMES]
              + [("append", f) for f in DOT_APPEND_FRAMES])
    mode, fr = rng.choice(frames)
    if mode == "shift":
        ctx, (lo, hi), (c0, c1), intro = fr
        c = rng.randint(c0, c1) * (5 if ctx[0] == "points" else 1)
        item = new_data_set(rng, seed, values=_dot_values(rng, lo, hi), mode="shift",
                            c=c, context=ctx, intro=intro.format(c=c),
                            ask_phrase=rng.choice(DOT_SHIFT_ASKS))
    else:
        ctx, (lo, hi), (x0, x1), intro, ask = fr
        values = _dot_values(rng, lo, hi)
        x = max(values) + rng.randint(x0, x1)
        item = new_data_set(rng, seed, values=values, mode="append", extra=x,
                            context=ctx, intro=intro.format(x=x), ask_phrase=ask)
    return _rekind(item, "ovd_new_data_set_alt1")


# -------------------------------------------------------- must be true

TWO_MEAN_FRAMES = [
    ({"unit": "minutes", "group": "crew", "member": "worker", "members": "workers",
      "doing": "assembled a bookshelf", "time": "assembly time",
      "times": "assembly times", "more": "took more time to assemble the bookshelf",
      "less": "assembled the bookshelf in less time"},
     (180, 300), (5, 40), [6, 8, 10, 12],
     "A furniture company has two crews of {n} workers each. Every worker assembled the "
     "same bookshelf, and each worker's assembly time was recorded. The mean assembly "
     "time for each crew is shown below."),
    ({"unit": "meters", "group": "squad", "member": "athlete", "members": "athletes",
      "doing": "threw a javelin", "time": "throw distance",
      "times": "throw distances", "more": "threw the javelin farther",
      "less": "threw the javelin a shorter distance"},
     (350, 500), (5, 60), [8, 10, 12],
     "Two track squads each have {n} athletes. Each athlete threw a javelin once, and "
     "the distance of each throw was recorded. The mean throw distance for each squad "
     "is shown below."),
    ({"unit": "hours", "group": "class", "member": "student", "members": "students",
      "doing": "volunteered", "time": "volunteer time", "times": "volunteer times",
      "more": "volunteered more hours", "less": "volunteered fewer hours"},
     (40, 90), (3, 25), [20, 24, 28, 30],
     "Each of two classes has {n} students. Last month, every student volunteered at a "
     "food bank, and the number of hours each student volunteered was recorded. The "
     "mean volunteer time for each class is shown below."),
    ({"unit": "miles", "group": "office", "member": "employee", "members": "employees",
      "doing": "commuted", "time": "commute distance", "times": "commute distances",
      "more": "lives farther from work", "less": "lives closer to work"},
     (60, 150), (5, 50), [15, 20, 25, 40],
     "A company asked the {n} employees at each of its two offices how far they travel "
     "to work. The mean commute distance at each office is shown below."),
]

TWO_MEAN_ASKS = ["Which of the following MUST be true?",
                 "Based on these means, which of the following must be true?"]

APPEND_FRAMES = [
    ([24, 28, 30, 32], (50, 65), (80, 92), (100, 0),
     "Each of the {size} students in a class earned a score between {lo} and {hi} "
     "points on a history test. A student who joined the class later earned a score "
     "of {x} points on the same test.",
     "Which of the following must be greater for all of the scores, including the new "
     "student's, than for the original scores?"),
    ([25, 35, 45], (100, 130), (180, 220), (300, 0),
     "A park ranger weighed {size} adult deer, and each one weighed between {lo} and "
     "{hi} pounds. Then the ranger weighed one more adult deer, which weighed {x} "
     "pounds.",
     "Which of the following must be greater for the weights of all the deer than for "
     "the weights of the original group?"),
    ([20, 25, 30], (150, 250), (320, 400), (600, 40),
     "On each of {size} days, a coffee shop sold between {lo} and {hi} cups of coffee. "
     "On the following day, the shop sold {x} cups.",
     "Which of the following must be greater for all of the days than for the original "
     "days?"),
    ([40, 50, 60], (800, 1000), (1200, 1500), (2000, 400),
     "A factory tested {size} light bulbs, and each one lasted between {lo} and {hi} "
     "hours. One more bulb from the same batch lasted {x} hours.",
     "Which of the following must be greater when the last bulb is included than when "
     "it is not?"),
]


def must_be_true_alt1(rng: random.Random, seed: int) -> Item:
    frames = ([("two_means", f) for f in TWO_MEAN_FRAMES]
              + [("append_extreme", f) for f in APPEND_FRAMES])
    mode, fr = rng.choice(frames)
    if mode == "two_means":
        ctx, (m0, m1), (d0, d1), sizes, intro = fr
        n = rng.choice(sizes)
        lo_mean = F(rng.randint(m0, m1), 10)
        hi_mean = lo_mean + F(rng.randint(d0, d1), 10)
        item = must_be_true(rng, seed, mode="two_means", n=n, m1=lo_mean, m2=hi_mean,
                            context=ctx, intro=intro.format(n=n),
                            ask_phrase=rng.choice(TWO_MEAN_ASKS))
    else:
        sizes, (l0, l1), (h0, h1), (top, floor), intro, ask = fr
        size, lo, hi = rng.choice(sizes), rng.randint(l0, l1), rng.randint(h0, h1)
        direction = rng.choice(["below", "above"])
        if direction == "below":
            x = rng.randint(max(floor, lo - 40), lo - 5)
        else:
            if hi + 2 > top:
                raise ItemError("no room above the data for the extra value")
            x = rng.randint(hi + 2, min(top, hi + 40))
        item = must_be_true(rng, seed, mode="append_extreme", size=size, lo=lo, hi=hi,
                            extra=x, direction=direction,
                            intro=intro.format(size=size, lo=num_str(lo),
                                               hi=num_str(hi), x=num_str(x)),
                            ask_phrase=ask)
    return _rekind(item, "ovd_must_be_true_alt1")
