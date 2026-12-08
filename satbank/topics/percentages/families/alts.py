"""Wave m1 siblings: an original template's mathematics in new situations.

Each template here is `<original>_alt1`. It keeps the original's mathematics,
its named wrong answers and its difficulty label per frame, and moves the
question into situations the original never visits, each with its own
sentence structure: farms, power plants, museums, clinics, ferries,
reservoirs, a geology class, a radio contest.

    percent_table_alt1     a count out of a stated total, from a table of percents
    reverse_alt1           the whole from a part, from an increase, from a remainder
    repeated_rate_alt1     one period's rate held steady over several periods
    remainder_total_alt1   three groups as percents, the fourth as a count
    conclusion_alt1        two voting channels and the one conclusion they support

Nothing here is called by an original template, and nothing an original
template calls has been changed: the shared `values` helpers are only called.
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ..values import Q, dec, mcq, pick, places_needed, q, snap, spr, text_mcq

__all__ = ["percent_table_alt1", "reverse_alt1", "repeated_rate_alt1",
           "remainder_total_alt1", "conclusion_alt1"]


def _p(v) -> str:
    return dec(v, places_needed(v))


# ------------------------------------------------------- PERCENT TABLE ALT 1

# Every scenario keeps "Other" last and never asks about it, so the question
# always names its rows in words the table prints.
TABLES = [
    {"head": ["Crop", "Percent of acreage"],
     "cats": ["Corn", "Soybeans", "Wheat", "Alfalfa", "Oats", "Other"],
     "join": {"Corn": "corn", "Soybeans": "soybeans", "Wheat": "wheat",
              "Alfalfa": "alfalfa", "Oats": "oats"},
     "lead": ("A farm cooperative planted {total} acres of cropland this season. The "
              "table shows the percent of those acres planted with each crop."),
     "ask": "According to the table, how many acres were planted with {cats}?",
     "neg": "According to the table, how many acres were not planted with {cats}?",
     "unit": "acres", "totals": (800, 9000)},
    {"head": ["Source", "Percent of electricity generated"],
     "cats": ["Natural gas", "Wind", "Solar", "Hydroelectric", "Nuclear", "Other"],
     "join": {"Natural gas": "natural gas", "Wind": "wind", "Solar": "solar panels",
              "Hydroelectric": "hydroelectric dams", "Nuclear": "nuclear plants"},
     "lead": ("Last month, a power company generated {total} megawatt-hours of "
              "electricity. The percent generated from each source is shown in the "
              "table."),
     "ask": "How many megawatt-hours of electricity did the company generate from {cats}?",
     "neg": "How many megawatt-hours of electricity did not come from {cats}?",
     "unit": "megawatt-hours", "totals": (2000, 40000)},
    {"head": ["Ticket type", "Percent of tickets sold"],
     "cats": ["Adult", "Student", "Senior", "Child", "Member", "Other"],
     "join": {"Adult": "adult", "Student": "student", "Senior": "senior",
              "Child": "child", "Member": "member"},
     "lead": ("Over one weekend, an art museum sold {total} admission tickets. The "
              "table shows what percent of the tickets sold were of each type."),
     "ask": "Based on the table, how many of the tickets sold were {cats} tickets?",
     "neg": "Based on the table, how many of the tickets sold were {cats} tickets?",
     "nor": True,
     "unit": "tickets", "totals": (600, 5000)},
    {"head": ["Species", "Percent of birds"],
     "cats": ["Sparrow", "Finch", "Chickadee", "Cardinal", "Blue jay", "Other"],
     "join": {"Sparrow": "sparrows", "Finch": "finches", "Chickadee": "chickadees",
              "Cardinal": "cardinals", "Blue jay": "blue jays"},
     "lead": ("A biologist identified the species of every bird that visited a feeder "
              "during one month, {total} birds in all. The results are summarized in "
              "the table."),
     "ask": "How many of the birds that visited the feeder were {cats}?",
     "neg": "How many of the birds that visited the feeder were {cats}?", "nor": True,
     "unit": "birds", "totals": (300, 2500)},
    {"head": ["Category", "Percent of budget"],
     "cats": ["Housing", "Food", "Transportation", "Savings", "Utilities", "Other"],
     "join": {"Housing": "housing", "Food": "food", "Transportation": "transportation",
              "Savings": "savings", "Utilities": "utilities"},
     "lead": ("The Okafor family has a monthly budget of ${total}. The table shows the "
              "percent of the budget the family sets aside for each category."),
     "ask": "How many dollars does the family set aside each month for {cats}?",
     "neg": "How many dollars of the monthly budget are not set aside for {cats}?",
     "unit": "dollars", "totals": (2000, 9000)},
    {"head": ["Elective", "Percent of students"],
     "cats": ["Art", "Music", "Drama", "Robotics", "Journalism", "Other"],
     "join": {"Art": "art", "Music": "music", "Drama": "drama", "Robotics": "robotics",
              "Journalism": "journalism"},
     "lead": ("Each student at a high school chose one elective for next year. The "
              "table summarizes the choices made by the school's {total} students."),
     "ask": "How many of the students chose {cats}?",
     "neg": "How many of the students did not choose {cats}?",
     "unit": "students", "totals": (400, 3000)},
    {"head": ["Reason for visit", "Percent of patients"],
     "cats": ["Injury", "Fever", "Breathing trouble", "Stomach pain", "Chest pain",
              "Other"],
     "join": {"Injury": "an injury", "Fever": "a fever",
              "Breathing trouble": "breathing trouble", "Stomach pain": "stomach pain",
              "Chest pain": "chest pain"},
     "lead": ("A hospital's emergency department treated {total} patients last month. "
              "The table shows the percent of those patients who came in for each "
              "reason."),
     "ask": "Based on the table, how many of the patients came in for {cats}?",
     "neg": "Based on the table, how many of the patients did not come in for {cats}?",
     "unit": "patients", "totals": (1000, 9000)},
    {"head": ["Material", "Percent of material processed"],
     "cats": ["Paper", "Cardboard", "Glass", "Plastic", "Metal", "Other"],
     "join": {"Paper": "paper", "Cardboard": "cardboard", "Glass": "glass",
              "Plastic": "plastic", "Metal": "metal"},
     "lead": ("Last year, a city's recycling center processed {total} tons of material. "
              "The table shows the percent of that material of each kind."),
     "ask": "How many tons of the material processed were {cats}?",
     "neg": "How many tons of the material processed were {cats}?", "nor": True,
     "unit": "tons", "totals": (1000, 20000)},
]


def percent_table_alt1(rng: random.Random, seed: int, *, scenario=None, pcts=None,
                       total=None, picks=None, fmt=None, ask=None, wrongs=None) -> Item:
    """The table holds percents; the item wants a count out of a stated total."""
    sc = TABLES[scenario] if scenario is not None else rng.choice(TABLES)
    cats = sc["cats"]
    if pcts is None:
        while True:
            pcts = [rng.randrange(2, 40) for _ in cats[:-1]]
            if 75 <= sum(pcts) <= 97:
                break
        pcts.append(100 - sum(pcts))
    pcts = [q(p) for p in pcts]
    if sum(pcts) != 100:
        raise ItemError("the percentages in the table have to total 100")
    lo, hi = sc["totals"]
    total = q(total if total is not None else rng.randrange(lo, hi, 100))
    ask = ask or rng.choice(["two", "two", "one", "neither"])
    picks = picks or (rng.sample(range(len(cats) - 1), 2) if ask != "one"
                      else [rng.randrange(len(cats) - 1)])
    share = sum(pcts[i] for i in picks)
    key = total * share / 100 if ask != "neither" else total * (100 - share) / 100
    if key.denominator != 1 or key <= 0:
        raise ItemError("a count has to come out whole")

    words = [sc["join"][cats[i]] for i in picks]
    if ask == "neither" and sc.get("nor"):     # "were neither paper nor glass"
        named = ("neither " + " nor ".join(words)) if len(words) > 1 else "not " + words[0]
    else:                                      # "did not choose either art or music"
        named = ("either " + " or ".join(words)) if len(words) > 1 else words[0]
    question = (sc["neg"] if ask == "neither" else sc["ask"]).format(cats=named)
    stem = sc["lead"].format(total=dec(total, 0)) + " " + question
    table = [list(sc["head"])] + [[cats[i], _p(pcts[i]) + "%"] for i in range(len(cats))]
    P = {"kind": "pct_percent_table_alt1", "pcts": [float(p) for p in pcts],
         "total": float(total), "picks": list(picks), "ask": ask}

    unit, first = sc["unit"], picks[0]
    shown = share if ask != "neither" else 100 - share
    two = len(picks) > 1
    pool = {
        "the_percentage": (f"gave the percentage rather than the number of {unit} it "
                           "stands for", shown),
        "left_out": (f"found the {unit} the question leaves out rather than the {unit} it "
                     "asks about",
                     total * (100 - share) / 100 if ask != "neither" else total * share / 100),
        "first_row_alone": (f"used the {cats[first]} row alone",
                            total * pcts[first] / 100 if two else None),
        "percents_multiplied": ("multiplied the two percentages instead of adding them",
                                snap(total * pcts[picks[0]] * pcts[picks[-1]] / 10000, 1)
                                if two else None),
        "decimal_slip": ("moved the decimal point one place when converting the percent",
                         None if two else snap(total * pcts[first] / 1000, 1)),
        "percent_as_count": ("subtracted the percent from the total as though it were a "
                             "count", None if two else total - pcts[first]),
    }
    order = ["first_row_alone", "percents_multiplied", "the_percentage", "left_out",
             "decimal_slip", "percent_as_count"]
    mistakes = pick(pool, order, wrongs)
    rationale = f"{_p(shown)}% of {dec(total, 0)} is {dec(key, 0)}."
    skill = "a count from a table of percents"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("pct.percent_table_alt1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P, table=table)
    return mcq("pct.percent_table_alt1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, params=P, table=table)


# ------------------------------------------------------------- REVERSE ALT 1
#
# Three frames with the original's weights and difficulty labels: a part is a
# stated percent of an unknown whole (easy), an unknown grew by a percent to a
# stated result (medium), and a stated remainder is what is left after a
# percent was taken away (hard). Each situation is a (stem, percents, range of
# the unknown) triple; the unknown is drawn first so every count is whole.

PART_OF = [
    ("The {result} students in a school's marching band make up {pct}% of all the "
     "students at the school. How many students attend the school?",
     [4, 5, 8, 10, 12, 15, 16, 20, 25], (200, 2400, 25)),
    ("So far, {result} tickets have been sold for a concert, which is {pct}% of the seats "
     "in the concert hall. If each ticket is for one seat, how many seats are in the "
     "hall?", [20, 25, 30, 40, 45, 60, 64, 75, 80, 90], (400, 3000, 50)),
    ("A soil sample contains {result} grams of sand. If the sand is {pct}% of the mass of "
     "the sample, what is the mass of the sample, in grams?",
     [20, 25, 30, 35, 40, 45, 50, 60, 64, 70, 75, 80], (100, 1000, 10)),
    ("A charity has raised ${result} so far, which is {pct}% of its fundraising goal. "
     "What is the charity's fundraising goal, in dollars?",
     [10, 20, 25, 40, 50, 60, 75, 80, 90], (2000, 60000, 500)),
    ("Maya has hiked {result} kilometers along a trail. That distance is {pct}% of the "
     "length of the trail. How long is the trail, in kilometers?",
     [10, 20, 25, 30, 40, 50, 60, 75, 80], (10, 80, 5)),
    ("A reservoir now holds {result} million gallons of water. This amount is {pct}% of "
     "the reservoir's capacity. What is the capacity of the reservoir, in millions of "
     "gallons?", [40, 45, 55, 60, 64, 72, 75, 80, 85, 90, 92, 95], (100, 1000, 20)),
]

INCREASED_TO = [
    ("A bike shop raised the price of a helmet by {pct}%. After the increase, the helmet "
     "costs ${result}. What was the price of the helmet, in dollars, before the increase?",
     [4, 5, 8, 10, 12, 15, 20, 25], (20, 300, 5)),
    ("Over the past decade, the population of a town increased by {pct}% to {result} "
     "residents. What was the population of the town a decade ago?",
     [4, 5, 6, 8, 10, 12, 15, 20, 25], (1000, 30000, 100)),
    ("This year, a food bank collected {pct}% more cans of food than it did last year. If "
     "the food bank collected {result} cans this year, how many cans did it collect last "
     "year?", [5, 6, 8, 10, 12, 15, 20, 25], (400, 9000, 20)),
    ("During one month, the height of a tomato plant increased by {pct}%, reaching "
     "{result} centimeters. What was the height of the plant, in centimeters, at the "
     "start of the month?", [10, 12, 15, 20, 25], (20, 120, 1)),
    ("Attendance at a science museum rose {pct}% from last year to this year, when "
     "{result} people visited. How many people visited the museum last year?",
     [4, 5, 6, 8, 10, 12, 15, 20], (5000, 90000, 500)),
]

# (stem, question for the original, question for the part removed, noun,
#  what the student gives back when reporting the removed part, percents)
REMOVED = [
    ("After {pct}% of the water in a tank was drained, {result} gallons of water remained "
     "in the tank.", "How many gallons of water were in the tank before any was drained?",
     "How many gallons of water were drained from the tank?", "gallons of water",
     "drained", [10, 20, 25, 30, 40, 50, 60, 75, 80]),
    ("On the first day of sales, {pct}% of the tickets for a play were sold, leaving "
     "{result} tickets still available.",
     "How many tickets for the play were available before the first day of sales?",
     "How many tickets were sold on the first day?", "tickets", "sold",
     [10, 20, 25, 30, 40, 50, 60, 75]),
    ("A farmer picked {pct}% of the pumpkins in a field, and {result} pumpkins were left "
     "in the field.", "How many pumpkins were in the field before the farmer began "
     "picking?", "How many pumpkins did the farmer pick?", "pumpkins", "picked",
     [20, 25, 30, 40, 50, 60, 75, 80]),
    ("A library gave away {pct}% of its old magazines at a sale and kept the remaining "
     "{result} magazines.", "How many old magazines did the library have before the "
     "sale?", "How many old magazines did the library give away?", "magazines",
     "given away", [10, 20, 25, 30, 40, 50, 60, 75, 80]),
]


def reverse_alt1(rng: random.Random, seed: int, *, result=None, pct=None, frame=None,
                 fmt=None, ask="original", round_to=None, places=None, ctx=None,
                 wrongs=None) -> Item:
    """The whole is missing: the item gives a part of it, all of it plus more, or
    what is left of it."""
    frame = frame or rng.choice(["is_p_of", "is_p_of", "increased_to", "removed_remained"])
    style = "plain"

    if frame == "is_p_of":
        text, pcts, (lo, hi, step) = PART_OF[ctx] if ctx is not None else rng.choice(PART_OF)
        pct = q(pct if pct is not None else rng.choice(pcts))
        if result is None:                    # build from the whole, so it comes out whole
            result = q(rng.randrange(lo, hi, step)) * pct / 100
        result = q(result)
        key = 100 * result / pct
        if result.denominator != 1 or key.denominator != 1:
            raise ItemError("both the part and the whole have to be whole numbers")
        stem = text.format(result=dec(result, 0), pct=_p(pct))
        order = ["part_over_percent", "part_less_percent", "part_plus_percent",
                 "percent_of_part", "halved"]
        difficulty = "easy"
        noun = "items"
    elif frame == "increased_to":
        text, pcts, (lo, hi, step) = (INCREASED_TO[ctx] if ctx is not None
                                      else rng.choice(INCREASED_TO))
        pct = q(pct if pct is not None else rng.choice(pcts))
        if result is None:                    # build from the start, so it comes back whole
            result = q(rng.randrange(lo, hi, step)) * (1 + pct / 100)
        result = q(result)
        key = result / (1 + pct / 100)
        round_to = round_to if round_to is not None else 1
        if result.denominator != 1 or key.denominator != 1:
            raise ItemError("the value before the increase has to be a whole number")
        stem = text.format(result=dec(result, 0), pct=_p(pct))
        order = ["increase_again", "decrease_instead", "decimal_multiplier",
                 "result_less_percent", "result_over_percent"]
        difficulty = "medium"
        noun = "items"
    else:                                                      # removed_remained
        text, q_orig, q_removed, noun, gone, pcts = (REMOVED[ctx] if ctx is not None
                                                     else rng.choice(REMOVED))
        pct = q(pct if pct is not None else rng.choice(pcts))
        result = q(result if result is not None else rng.randrange(40, 900, 4))
        original = result / (1 - pct / 100)
        if original.denominator != 1:
            raise ItemError("the original amount has to be a whole number")
        key = original - result if ask == "removed" else original
        round_to = round_to if round_to is not None else 1
        stem = (text.format(result=dec(result, 0), pct=_p(pct)) + " "
                + (q_removed if ask == "removed" else q_orig))
        order = (["the_original", "percent_of_remainder", "divided_by_the_percent",
                  "percent_as_count"] if ask == "removed" else
                 ["divided_by_the_percent", "added_the_percent_back", "the_removed",
                  "percent_as_count"])
        difficulty = "hard"

    if key <= 0:
        raise ItemError("the original has to be a positive amount")
    P = {"kind": "pct_reverse_alt1", "result": float(result), "p": float(pct),
         "frame": frame, "ask": ask, "round_to": float(round_to) if round_to else None}
    original = result / (1 - pct / 100) if frame == "removed_remained" else None
    pool = {
        "part_over_percent": ("divided the part by the percent and stopped, leaving the "
                              "100 out", result / pct),
        "part_less_percent": ("subtracted the percent from the part as though both were "
                              "counts", result - pct),
        "part_plus_percent": ("added the percent to the part as though both were counts",
                              result + pct),
        "percent_of_part": ("took the percent of the part instead of dividing by it",
                            result * pct / 100),
        "halved": ("treated the part as half of the whole", 2 * result),
        "increase_again": (f"increased by {_p(pct)}% again instead of undoing the "
                           "increase", result * (1 + pct / 100)),
        "decrease_instead": (f"took {_p(pct)}% off the result instead of dividing by the "
                             "increase", result * (1 - pct / 100)),
        "result_less_percent": ("subtracted the percent from the result as a count",
                                result - pct),
        "result_over_percent": ("divided the result by the percent", result / pct),
        "decimal_multiplier": (f"wrote {_p(pct)}% as "
                               f"{dec(pct / 10, places_needed(pct / 10, 3))} instead of "
                               f"{dec(pct / 100, places_needed(pct / 100, 3))}, dividing by "
                               f"{dec(1 + pct / 10, places_needed(1 + pct / 10, 3))} rather "
                               f"than by {dec(1 + pct / 100, places_needed(1 + pct / 100, 3))}",
                               result / (1 + pct / 10)
                               if frame == "increased_to" and pct < 10 else None),
        "the_original": (f"gave the original number of {noun} instead of the number "
                         f"{gone if frame == 'removed_remained' else 'removed'}", original),
        "the_removed": (f"gave the number of {noun} "
                        f"{gone if frame == 'removed_remained' else 'removed'} instead of "
                        "the number there were to begin with",
                        original - result if original else None),
        "added_the_percent_back": (f"added {_p(pct)}% of what remained back on instead of "
                                   "dividing by the percent that was left",
                                   result * (1 + pct / 100)),
        "percent_of_remainder": (f"took {_p(pct)}% of what remained rather than of the "
                                 "original amount", result * pct / 100),
        "divided_by_the_percent": (f"divided by {dec(pct / 100, places_needed(pct / 100, 3))} "
                                   f"instead of by "
                                   f"{dec(1 - pct / 100, places_needed(1 - pct / 100, 3))}",
                                   result * 100 / pct),
        "percent_as_count": ("subtracted the percent from the remaining amount as though "
                             "it were a count", result - pct),
    }
    mistakes = [(why, snap(value, round_to) if round_to else value)
                for why, value in pick(pool, order, wrongs) if value >= 0]

    if frame == "removed_remained":
        rationale = (f"The {dec(result, 0)} that remained are {_p(100 - pct)}% of the "
                     f"original, so there were {dec(original, places_needed(original, 4))} "
                     f"to begin with"
                     + (f" and {dec(key, places_needed(key, 4))} were {gone}."
                        if ask == "removed" else "."))
    elif frame == "increased_to":
        rationale = (f"The original value times {dec(1 + pct / 100, places_needed(1 + pct / 100, 4))} "
                     f"is {dec(result, 0)}, so the original value is "
                     f"{dec(result, 0)}/{dec(1 + pct / 100, places_needed(1 + pct / 100, 4))} = "
                     f"{dec(key, places_needed(key, 4))}.")
    else:
        rationale = (f"{dec(result, 0)} is {_p(pct)}% of the whole, so the whole is "
                     f"100 x {dec(result, 0)}/{_p(pct)} = {dec(key, places_needed(key, 4))}.")
    skill = "the whole from a part"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("pct.reverse_alt1", skill, difficulty, seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.reverse_alt1", skill, difficulty, seed, stem, key, mistakes, rng,
               rationale, style=style, places=places, signed=True, params=P)


# ------------------------------------------------------- REPEATED RATE ALT 1
#
# A first period is described in full, the same amount and the same percent
# hold for the next k periods, and the question wants the total over all k + 1.
# Each scenario: the stem, the period word, what is being counted, what the
# complement is, the total that the percent is taken of, its range and step,
# the percents and the possible k.

PERIODS = [
    {"stem": ("In its first month of service, a new airline route carried {units} "
              "passengers, and {pct}% of the passengers checked more than one bag. If the "
              "number of passengers and this percent stay the same for each of the next "
              "{k} months, how many passengers on the route will check more than one bag "
              "during the {k1}-month period?"),
     "period": "month", "asked": "passengers who checked more than one bag",
     "other": "passengers who checked one bag or none", "whole": "passengers carried",
     "units": (2000, 40000, 500), "pcts": [4, 5, 8, 10, 12, 15, 20, 25],
     "ks": [3, 4, 5, 8, 11]},
    {"stem": ("On the first day of a production run, a factory filled {units} bottles, and "
              "{pct}% of them were rejected by quality inspectors. The factory expects to "
              "fill the same number of bottles each day, with the same percent rejected, "
              "for the next {k} days. How many bottles in all does the factory expect to "
              "be rejected over the {k1} days of the run?"),
     "period": "day", "asked": "bottles rejected", "other": "bottles that passed inspection",
     "whole": "bottles filled", "units": (5000, 60000, 1000), "pcts": [1, 2, 3, 4, 5],
     "ks": [4, 5, 6, 9]},
    {"stem": ("A city collected {units} tons of household waste in the first week of a new "
              "program, and {pct}% of that waste was recycled. Suppose the amount collected "
              "and the percent recycled are the same in each of the following {k} weeks. "
              "How many tons of waste will be recycled over the {k1} weeks?"),
     "period": "week", "asked": "tons recycled", "other": "tons not recycled",
     "whole": "tons collected", "units": (200, 2000, 20),
     "pcts": [20, 25, 30, 35, 40, 45], "ks": [3, 5, 7, 11]},
    {"stem": ("During its first week online, a store's website had {units} visitors, and "
              "{pct}% of the visitors made a purchase. The store predicts the same number "
              "of visitors, with the same percent making a purchase, in each of the next "
              "{k} weeks. According to this prediction, how many visitors will make a "
              "purchase during the {k1}-week period?"),
     "period": "week", "asked": "visitors who made a purchase",
     "other": "visitors who did not make a purchase", "whole": "visitors",
     "units": (10000, 200000, 1000), "pcts": [2, 3, 4, 5, 6, 8], "ks": [3, 4, 5, 7]},
    {"stem": ("A dairy farm produced {units} gallons of milk in the first week of May, and "
              "{pct}% of the milk was used to make cheese. If milk production and the "
              "percent used for cheese stay the same for each of the next {k} weeks, how "
              "many gallons of milk will be used to make cheese during the {k1}-week "
              "period?"),
     "period": "week", "asked": "gallons used for cheese",
     "other": "gallons not used for cheese", "whole": "gallons produced",
     "units": (2000, 30000, 100), "pcts": [10, 15, 20, 25, 30, 40], "ks": [3]},
    {"stem": ("In the first month after a library opened a self-checkout station, patrons "
              "checked out {units} books at the station, and {pct}% of those checkouts "
              "needed help from a staff member. If the number of checkouts and the percent "
              "needing help stay the same for each of the next {k} months, how many "
              "checkouts will need help during the {k1}-month period?"),
     "period": "month", "asked": "checkouts that needed help",
     "other": "checkouts that needed no help", "whole": "checkouts",
     "units": (500, 8000, 100), "pcts": [4, 5, 6, 8, 10, 12, 15], "ks": [3, 5, 6, 11]},
    {"stem": ("A health clinic gave {units} flu vaccinations in the first week of its fall "
              "campaign, and {pct}% of them were given to people over the age of "
              "sixty-five. The clinic plans to give the same number of vaccinations each "
              "week, with the same percent going to people over sixty-five, for the next "
              "{k} weeks. How many vaccinations will go to people over sixty-five during "
              "the {k1}-week campaign?"),
     "period": "week", "asked": "vaccinations for people over sixty-five",
     "other": "vaccinations for people sixty-five or younger", "whole": "vaccinations",
     "units": (200, 3000, 20), "pcts": [20, 25, 30, 35, 40, 45, 50], "ks": [3, 5, 7]},
    {"stem": ("A ferry carried {units} vehicles during its first month of operation, and "
              "{pct}% of those vehicles were trucks. If the ferry carries the same number "
              "of vehicles each month, with the same percent of them trucks, for the next "
              "{k} months, how many trucks will it carry over the {k1}-month period?"),
     "period": "month", "asked": "trucks", "other": "vehicles that were not trucks",
     "whole": "vehicles carried", "units": (1000, 20000, 100),
     "pcts": [5, 10, 12, 15, 20, 25, 30], "ks": [3, 5, 8, 11]},
]


def repeated_rate_alt1(rng: random.Random, seed: int, *, units=None, pct=None,
                       months=None, ctx=None, fmt=None, wrongs=None) -> Item:
    """One period's rate held steady across several periods: the percent, then the
    count, then the count again for every period."""
    sc = PERIODS[ctx] if ctx is not None else rng.choice(PERIODS)
    lo, hi, step = sc["units"]
    units = q(units if units is not None else rng.randrange(lo, hi, step))
    pct = q(pct if pct is not None else rng.choice(sc["pcts"]))
    k = months or rng.choice(sc["ks"])
    per = units * pct / 100
    key = per * (k + 1)
    if per.denominator != 1:
        raise ItemError("a count for one period has to come out whole")

    stem = sc["stem"].format(units=dec(units, 0), pct=_p(pct), k=k, k1=k + 1)
    period = sc["period"]
    P = {"kind": "pct_repeated_alt1", "units": float(units), "p": float(pct), "months": k}
    pool = {
        "single_period": (f"gave the number of {sc['asked']} for a single {period}", per),
        "later_only": (f"counted only the {k} later {period}s and left out the first",
                       per * k),
        "the_complement": (f"found the number of {sc['other']} rather than the number "
                           f"of {sc['asked']}",
                           units * (1 - pct / 100) * (k + 1)),
        "the_whole_amount": (f"gave the number of {sc['whole']} over the period instead "
                             f"of the number of {sc['asked']}", units * (k + 1)),
    }
    order = ["single_period", "later_only", "the_complement", "the_whole_amount"]
    mistakes = pick(pool, order, wrongs)
    rationale = (f"{_p(pct)}% of {dec(units, 0)} is {dec(per, 0)} each {period}, and "
                 f"{dec(per, 0)} x {k + 1} = {dec(key, 0)}.")
    skill = "a rate repeated over a period"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("pct.repeated_rate_alt1", skill, "medium", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.repeated_rate_alt1", skill, "medium", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ----------------------------------------------------- REMAINDER TOTAL ALT 1
#
# Four groups: three are given as percents and the fourth as a count. Each
# scenario writes its own sentences; `unit` is what one of the count stands
# for and `scale` is the size of one step of the count (a club budget is
# counted in tens of dollars, a garden in single plots).

GROUPS = [
    {"stem": ("In a community garden, {p0}% of the plots are used to grow vegetables, "
              "{p1}% are used to grow flowers, and {p2}% are used to grow herbs. The "
              "remaining {left} plots are used to grow fruit."),
     "difference": "How many more plots are used to grow flowers than are used to grow herbs?",
     "total": "How many plots are in the community garden?",
     "one_group": "How many plots are used to grow flowers?",
     "whole": "all the plots in the garden", "unit": "plots", "scale": 1,
     "rem": "the {left} remaining plots", "counts": "counts of plots",
     "count": "a count of plots"},
    {"stem": ("A hiking club spent {p0}% of its annual budget on transportation, {p1}% on "
              "equipment, and {p2}% on trail maps and guidebooks. The club spent the "
              "remaining ${left} on first-aid supplies."),
     "difference": ("How many more dollars did the club spend on equipment than on trail "
                    "maps and guidebooks?"),
     "total": "What was the club's annual budget, in dollars?",
     "one_group": "How many dollars did the club spend on equipment?",
     "whole": "the whole budget", "unit": "dollars", "scale": 10,
     "rem": "the remaining ${left}", "counts": "amounts in dollars",
     "count": "an amount in dollars"},
    {"stem": ("A geology class sorted the rocks it collected on a field trip. Of the rocks, "
              "{p0}% were igneous, {p1}% were sedimentary, and {p2}% were metamorphic. The "
              "other {left} rocks could not be identified."),
     "difference": ("How many more sedimentary rocks than metamorphic rocks did the class "
                    "collect?"),
     "total": "How many rocks did the class collect in all?",
     "one_group": "How many of the rocks were sedimentary?",
     "whole": "all the rocks collected", "unit": "rocks", "scale": 1,
     "rem": "the {left} rocks that could not be identified", "counts": "counts of rocks",
     "count": "a count of rocks"},
    {"stem": ("An art gallery's current exhibit includes oil paintings, watercolors, "
              "sculptures, and photographs. Oil paintings make up {p0}% of the works, "
              "watercolors make up {p1}%, and sculptures make up {p2}%. The exhibit also "
              "includes {left} photographs."),
     "difference": "How many more watercolors than sculptures are in the exhibit?",
     "total": "How many works are in the exhibit?",
     "one_group": "How many watercolors are in the exhibit?",
     "whole": "all the works in the exhibit", "unit": "works", "scale": 1,
     "rem": "the {left} photographs", "counts": "counts of works",
     "count": "a count of works"},
    {"stem": ("On a morning train, {p0}% of the passengers were commuting to work, {p1}% "
              "were students, and {p2}% were tourists. The remaining {left} passengers were "
              "traveling for some other reason."),
     "difference": "How many more students than tourists were on the train?",
     "total": "How many passengers were on the train?",
     "one_group": "How many students were on the train?",
     "whole": "all the passengers on the train", "unit": "passengers", "scale": 1,
     "rem": "the {left} remaining passengers", "counts": "counts of passengers",
     "count": "a count of passengers"},
    {"stem": ("Every volunteer at a hospital works in exactly one area: {p0}% work at the "
              "information desk, {p1}% work in the gift shop, {p2}% help in the children's "
              "ward, and the other {left} volunteers deliver mail and flowers to patients."),
     "difference": ("How many more volunteers work in the gift shop than help in the "
                    "children's ward?"),
     "total": "How many volunteers does the hospital have?",
     "one_group": "How many volunteers work in the gift shop?",
     "whole": "all the volunteers", "unit": "volunteers", "scale": 1,
     "rem": "the {left} volunteers who deliver mail and flowers", "counts": "counts of volunteers",
     "count": "a count of volunteers"},
    {"stem": ("Of the children who signed up for a city's youth sports program, {p0}% chose "
              "soccer, {p1}% chose basketball, and {p2}% chose swimming. The remaining "
              "{left} children chose tennis."),
     "difference": "How many more children chose basketball than chose swimming?",
     "total": "How many children signed up for the program?",
     "one_group": "How many children chose basketball?",
     "whole": "all the children in the program", "unit": "children", "scale": 1,
     "rem": "the {left} children who chose tennis", "counts": "counts of children",
     "count": "a count of children"},
]


def remainder_total_alt1(rng: random.Random, seed: int, *, pcts=None, left=None, ask=None,
                         fmt=None, ctx=None, wrongs=None) -> Item:
    """Three groups are given as percents and the fourth as a count."""
    ask = ask or rng.choice(["difference", "total", "one_group"])
    sc = GROUPS[ctx] if ctx is not None else rng.choice(GROUPS)
    if pcts is None:
        while True:
            pcts = tuple(rng.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 50])
                         for _ in range(3))
            if 40 <= sum(pcts) <= 90 and pcts[1] != pcts[2]:
                break
    pcts = tuple(q(p) for p in pcts)
    rest = 100 - sum(pcts)
    if rest <= 0:
        raise ItemError("the groups given already use up the whole")
    left = q(left if left is not None else rng.randrange(2, 40) * sc["scale"])
    total = left * 100 / rest
    if total.denominator != 1:
        raise ItemError("the whole has to be a whole number")
    counts = [total * p / 100 for p in pcts]
    if any(c.denominator != 1 for c in counts):
        raise ItemError("each group has to be a whole number")
    key = {"difference": counts[1] - counts[2], "total": total,
           "one_group": counts[1]}[ask]
    if key <= 0:
        raise ItemError("the comparison has to come out positive")

    stem = sc["stem"].format(p0=_p(pcts[0]), p1=_p(pcts[1]), p2=_p(pcts[2]),
                             left=dec(left, 0)) + " " + sc[ask]
    P = {"kind": "pct_remainder_alt1", "pcts": [float(p) for p in pcts],
         "left": float(left), "ask": ask}
    unit, whole = sc["unit"], sc["whole"]
    rem = sc["rem"].format(left=dec(left, 0))
    pool = {
        "the_whole": (f"gave the total for {whole} rather than the group asked about",
                      total if ask != "total" else None),
        "left_as_whole": (f"treated {rem} as {whole}",
                          left * abs(pcts[1] - pcts[2]) / 100 if ask == "difference"
                          else left * pcts[1] / 100 if ask == "one_group" else None),
        "left_out": (f"added up only the groups given as percentages, leaving out {rem}",
                     total - left if ask == "total" else None),
        "percents_as_counts": (f"read the percentages as {sc['counts']}", sum(pcts)),
        "percents_subtracted": (f"subtracted the two percentages and read the difference "
                                f"as {sc['count']}", abs(pcts[1] - pcts[2])
                                if ask == "difference" else None),
        "groups_added": ("added the two groups instead of comparing them",
                         counts[1] + counts[2] if ask == "difference" else None),
        "percent_as_count": (f"read the {_p(pcts[1])}% as {sc['count']}",
                             pcts[1] if ask == "one_group" else None),
        "applied_to_left": (f"applied {_p(pcts[1])}% to {rem} rather than to {whole}",
                            left * pcts[1] / 100 if ask == "one_group" else None),
        "divided_by_given": (f"divided {rem} by the percentages that were given rather "
                             "than by the percentage they are",
                             left * 100 / sum(pcts) if ask == "total" else None),
        "rest_as_count": (f"read the {_p(rest)}% left over as {sc['count']}",
                          rest if ask == "total" else None),
    }
    order = {"difference": ["percents_subtracted", "groups_added", "the_whole",
                            "left_as_whole", "percents_as_counts"],
             "one_group": ["percent_as_count", "applied_to_left", "the_whole",
                           "left_as_whole", "percents_as_counts"],
             "total": ["divided_by_given", "rest_as_count", "left_out",
                       "percents_as_counts"]}[ask]
    mistakes = pick(pool, order, wrongs)
    rationale = (f"The other groups make up {_p(sum(pcts))}%, so {rem} are {_p(rest)}% "
                 f"of the total, which is {dec(left, 0)} x 100/{_p(rest)} = {dec(total, 0)}"
                 + (f", and {dec(counts[1], 0)} - {dec(counts[2], 0)} = {dec(key, 0)}."
                    if ask == "difference" else
                    f", and {_p(pcts[1])}% of {dec(total, 0)} is {dec(key, 0)}."
                    if ask == "one_group" else "."))
    skill = "a total from the leftover share"
    fmt = fmt or ("spr" if rng.random() < 0.45 else "mcq")
    if fmt == "spr":
        return spr("pct.remainder_total_alt1", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.remainder_total_alt1", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ---------------------------------------------------------- CONCLUSION ALT 1
#
# The original's mathematics and its four wrong conclusions, in other votes.
# Each scenario opens in its own words; the figures then follow in one order
# (the share who voted, the share of votes cast one way, the two rates), and
# the rates are always reported as "of the votes cast <channel>".

POLLS = [
    {"open": ("Students at a middle school chose a new mascot by voting for one of two "
              "finalists, the Hawks or the Foxes. Each student could vote either online or "
              "on a paper ballot in the school library, and the finalist receiving more "
              "than 50% of the votes would win."),
     "turnout": "About {t}% of the students voted, and {s}% of the votes were cast online.",
     "who": "students", "name": "the Foxes", "use_a": "online", "use_b": "in the library",
     "phr_a": "voting online", "phr_b": "voting in the library", "trait": "younger"},
    {"open": ("A radio station asked its listeners to pick the song of the summer from two "
              "finalists, Song 1 and Song 2. Listeners could vote by phone or on the "
              "station's website, and the song with more than 50% of the votes would be "
              "the winner."),
     "turnout": ("An estimated {t}% of the station's listeners voted. Of the votes, {s}% "
                 "were cast by phone."),
     "who": "listeners", "name": "Song 2", "use_a": "by phone", "use_b": "on the website",
     "phr_a": "voting by phone", "phr_b": "voting on the website", "trait": "older"},
    {"open": ("Fans of a soccer league chose the league's most valuable player from two "
              "finalists, a goalkeeper and a striker. Votes could be cast through the "
              "league's app or at a stadium kiosk, and the player receiving more than 50% "
              "of the votes would win the award."),
     "turnout": ("Only {t}% of the league's fans voted, and {s}% of all the votes were cast "
                 "through the app."),
     "who": "fans", "name": "the striker", "use_a": "through the app",
     "use_b": "at a stadium kiosk", "phr_a": "voting through the app",
     "phr_b": "voting at a stadium kiosk", "trait": "younger"},
    {"open": ("A city asked its residents to choose between two designs, Design A and "
              "Design B, for a mural on the new library. Residents could vote at a public "
              "meeting or through the city's website, and the design receiving more than "
              "50% of the votes would be painted."),
     "turnout": ("About {t}% of the city's residents took part, and {s}% of the votes were "
                 "cast at the meeting."),
     "who": "residents", "name": "Design B", "use_a": "at the meeting",
     "use_b": "through the website", "phr_a": "voting at the meeting",
     "phr_b": "voting through the website", "trait": "older"},
    {"open": ("At a science fair, visitors voted for one of two finalist projects, Project 1 "
              "and Project 2, to receive the People's Choice award. A visitor could vote on a tablet at the "
              "entrance or on a paper slip, and the project with more than 50% of the votes "
              "would win."),
     "turnout": ("Roughly {t}% of the visitors cast a vote. Of the votes, {s}% were cast on "
                 "a tablet."),
     "who": "visitors", "name": "Project 2", "use_a": "on a tablet",
     "use_b": "on a paper slip", "phr_a": "voting on a tablet",
     "phr_b": "voting on a paper slip", "trait": "younger"},
    {"open": ("Two candidates, Jordan and Avery, ran for student council president at a "
              "high school. Students could vote in the cafeteria or in their homerooms, "
              "and a candidate needed more than 50% of the votes to win."),
     "turnout": ("Of the school's students, {t}% voted, and {s}% of the votes were cast in "
                 "the cafeteria."),
     "who": "students", "name": "Jordan", "use_a": "in the cafeteria",
     "use_b": "in homerooms", "phr_a": "voting in the cafeteria",
     "phr_b": "voting in homerooms", "trait": "older"},
    {"open": ("Residents of a neighborhood voted to name a new park, choosing between "
              "Willow Park and Heron Park. Ballots could be returned by mail or at the "
              "community center, and the name with more than 50% of the votes would be "
              "used."),
     "turnout": ("Ballots were returned by {t}% of the residents, and {s}% of the votes "
                 "were cast by mail."),
     "who": "residents", "name": "Heron Park", "use_a": "by mail",
     "use_b": "at the community center", "phr_a": "voting by mail",
     "phr_b": "voting at the community center", "trait": "older"},
    {"open": ("Members of a public library chose the book the whole town would read this "
              "spring, a mystery novel or a memoir. Members could vote at the front desk or "
              "on the library's website, and the book with more than 50% of the votes would "
              "be chosen."),
     "turnout": ("About {t}% of the library's members voted, and {s}% of the votes were "
                 "cast at the front desk."),
     "who": "members", "name": "the memoir", "use_a": "at the front desk",
     "use_b": "on the website", "phr_a": "voting at the front desk",
     "phr_b": "voting on the website", "trait": "younger"},
]


def conclusion_alt1(rng: random.Random, seed: int, *, turnout=None, split=None,
                    rate_a=None, rate_b=None, ctx=None, wrongs=None) -> Item:
    """Percentages of a vote, and the one statement they actually support."""
    c = POLLS[ctx] if ctx is not None else rng.choice(POLLS)
    who, name = c["who"], c["name"]
    turnout = q(turnout if turnout is not None else rng.choice([5, 8, 10, 12, 15, 20, 25]))
    split = q(split if split is not None else rng.choice([20, 25, 30, 35, 40, 45]))
    rate_a = q(rate_a if rate_a is not None else rng.choice([55, 60, 65, 70, 75, 80]))
    rate_b = q(rate_b if rate_b is not None else rng.choice([20, 25, 30, 35, 40, 45]))
    overall = split * rate_a / 100 + (100 - split) * rate_b / 100
    if rate_a <= 50 or rate_b >= 50 or overall >= 50:
        raise ItemError("the numbers have to leave the trailing choice behind overall")

    subject = name[0].upper() + name[1:]
    stem = (f"{c['open']} {c['turnout'].format(t=dec(turnout, 0), s=dec(split, 0))} "
            f"{subject} received {dec(rate_a, 0)}% of the votes cast {c['use_a']} and "
            f"{dec(rate_b, 0)}% of the votes cast {c['use_b']}. Based on this information, "
            f"which of the following is an accurate conclusion?")
    key = (f"{who.capitalize()} {c['phr_a']} were more likely to prefer {name} than were "
           f"{who} {c['phr_b']}.")
    pool = {
        "all_had_voted": (f"extended a result about the {who} who voted to the {who} who "
                          "did not vote",
                          f"If all {who} had voted, {name} would have won."),
        "one_channel_for_all": (f"assumed the {dec(rate_a, 0)}% rate among one channel's "
                                "voters would hold for everybody who voted",
                                f"If all {who} who voted had voted {c['use_a']} instead of "
                                f"{c['use_b']}, {name} would have won."),
        "younger": ("invented a difference between the two groups that the survey "
                    "collected no data on",
                    f"{who.capitalize()} {c['phr_a']} were likely to be {c['trait']} than "
                    f"{who} {c['phr_b']}."),
        "half_of_everybody": (f"read the two rates as shares of all the {who} rather than "
                              "of the votes cast through each channel",
                              f"More than half of all {who} preferred {name}."),
    }
    order = ["all_had_voted", "one_channel_for_all", "younger", "half_of_everybody"]
    wrong = pick(pool, order if wrongs is not None else rng.sample(order, len(order)),
                 wrongs)
    P = {"kind": "pct_conclusion_alt1", "who": who, "name": name, "phr_a": c["phr_a"],
         "phr_b": c["phr_b"], "rate_a": float(rate_a), "rate_b": float(rate_b),
         "split": float(split)}
    rationale = (f"{dec(rate_a, 0)}% of one group and {dec(rate_b, 0)}% of the other "
                 f"preferred {name}, so the preference is stronger among {who} "
                 f"{c['phr_a']}; overall {name} took {dec(overall, places_needed(overall, 2))}% "
                 f"of the votes cast, which is not a majority.")
    return text_mcq("pct.conclusion_alt1", "reading a conclusion from percentages",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)
