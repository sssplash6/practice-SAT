"""Math wave m1: second wordings for the one-sentence templates, and two easy ones.

Every template here is new, so none of them can move an item a student has
already saved. Each `_alt1` keeps its parent's mathematics, its parent's named
wrong answers and its parent's difficulty, and puts the same question into a
set of situations with their own sentence structures:

    table_constant_alt1   a proportional table from a map, a recipe, a van,
                          a wage, a garden, a spring, a dose, tickets, a printer
    dimension_shift_alt1  one amount changes and the other must keep the ratio:
                          a flag, a dressing, mortar, a field trip, fertilizer,
                          a mural, a sports drink, a salt solution
    multiple_alt1         y = rx read at two multiples of k, for a price, a wage,
                          a pump, a runner, a copier, electricity, seeds, paint
    table_unit_price_alt1 a unit price compared from a two-row table: data
                          plans, detergent, paint, fertilizer, ink, train passes,
                          fitness classes, rice
    growth_table_alt1     a table of "time per unit" rates and how far apart two
                          rows end up: runners, candles, sediment, hoses, grass,
                          stalactites, rain, pond ice
    cube_density_alt1     the mass of a cube from its density: ice, gold,
                          concrete, granite, cork, beeswax, aluminum, steel

and two easy templates, modelled on the official easy items (one step, friendly
numbers, a direct question):

    equivalent_easy1      a stated ratio scaled by a whole number
    cube_density_easy1    mass from density and volume, or density from mass
                          and volume
"""

from __future__ import annotations

import random

from ....item import Item, ItemError, unit_word
from .ratios import _two_steps
from ..values import (Q, dec, mcq, places_needed, q, snap, spr, spread, text_mcq,
                      unambiguous)

__all__ = ["table_constant_alt1", "dimension_shift_alt1", "multiple_alt1",
           "table_unit_price_alt1", "growth_table_alt1", "cube_density_alt1",
           "equivalent_easy1", "cube_density_easy1"]


def _show(v) -> str:
    """A value at its own length, up to two decimals: 24, 4.5, 37.5."""
    return dec(v, places_needed(v))


def _ratio_text(v) -> str:
    v = q(v)
    return f"{v.numerator} : {v.denominator}"


_WORKERS = [("Priya", "she", "her"), ("Marcus", "he", "his"), ("Ingrid", "she", "her"),
            ("Tomas", "he", "his"), ("Yara", "she", "her"), ("Leon", "he", "his")]


# ===================================================== TABLE CONSTANT, ALT 1

# x heading, y heading, x one, x many, y noun, ratios, x draw range, step,
# last-row range, stem
TC_FRAMES = [
    dict(x="Distance on map (centimeters)", y="Actual distance (kilometers)",
         one="centimeter", many="centimeters", yn="kilometers",
         ratios=[2, 4, 5, 10, 25], xs=(1, 12), step=1, last=(13, 40),
         stem="A road map is drawn to scale. The table shows four distances "
              "measured on the map and the actual distance each one represents. "
              "If the actual distance is proportional to the distance on the map, "
              "what is the value of {u}?"),
    dict(x="Loaves of bread", y="Cups of flour", one="loaf", many="loaves",
         yn="cups of flour", ratios=[3, 4, Q(5, 2), Q(7, 2)], xs=(1, 12), step=2,
         last=(13, 30),
         stem="A bakery uses the same amount of flour in every loaf of bread it "
              "bakes. Based on the table, which shows the flour needed for "
              "different numbers of loaves, what is the value of {u}?"),
    dict(x="Fuel used (gallons)", y="Distance traveled (miles)", one="gallon",
         many="gallons", yn="miles", ratios=[18, 20, 24, 25, 30], xs=(1, 12),
         step=1, last=(13, 30),
         stem="The table shows the distance a delivery van traveled and the "
              "amount of fuel it used on each of four trips. The ratio of "
              "distance traveled to fuel used was the same on every trip. What "
              "is the value of {u}?"),
    dict(x="Hours worked", y="Pay (dollars)", one="hour", many="hours",
         yn="dollars", ratios=[12, 14, 15, 16, 18, 20], xs=(1, 12), step=1,
         last=(13, 40), worker=True,
         stem="{who} earns the same amount for every hour {she} works at the "
              "city library. The table shows {her} pay for several weeks with "
              "different numbers of hours. What is the value of {u}?"),
    dict(x="Rows planted", y="Tomato plants", one="row", many="rows",
         yn="plants", ratios=[4, 5, 6, 8, 10, 12], xs=(1, 12), step=1,
         last=(13, 40),
         stem="Volunteers at a community garden plant tomatoes in rows, and "
              "every row has the same number of plants. According to the table, "
              "what is the value of {u}?"),
    dict(x="Mass (grams)", y="Stretch (millimeters)", one="gram", many="grams",
         yn="millimeters", ratios=[Q(1, 2), Q(1, 4), Q(1, 5), Q(3, 4)], xs=(1, 8),
         step=20, last=(9, 15),
         stem="In a physics lab, students hang objects of different masses from a "
              "spring and measure how far the spring stretches. The stretch is "
              "proportional to the mass. What is the value of {u} in the table?"),
    dict(x="Patient mass (kilograms)", y="Dose (milligrams)", one="kilogram",
         many="kilograms", yn="milligrams", ratios=[2, 3, 4, 5, 10], xs=(2, 12),
         step=5, last=(13, 20),
         stem="For a certain medicine, a doctor prescribes a dose that is "
              "proportional to the patient's body mass. The table shows the dose "
              "for patients of four different masses. What is the value of {u}?"),
    dict(x="Tickets sold", y="Money collected (dollars)", one="ticket",
         many="tickets", yn="dollars", ratios=[6, 8, 9, 12, 15], xs=(1, 12), step=1,
         last=(13, 90),
         stem="Every ticket to the school play costs the same amount. The table "
              "shows the total money collected for several numbers of tickets "
              "sold. What is the value of {u}?"),
    dict(x="Time (minutes)", y="Pages printed", one="minute", many="minutes",
         yn="pages", ratios=[15, 20, 24, 30, 40], xs=(1, 12), step=1,
         last=(13, 30),
         stem="When the printer in a school office is running, the number of "
              "pages it prints is proportional to the time, in minutes, it has "
              "been printing. What is the value of {u} in the table?"),
]


def table_constant_alt1(rng: random.Random, seed: int, *, frame=None, ratio=None,
                        xs=None, last=None, fmt=None) -> Item:
    """rr.table_constant in a situation: a proportional table, one entry missing."""
    fr = TC_FRAMES[frame] if frame is not None else rng.choice(TC_FRAMES)
    ratio = q(ratio) if ratio is not None else q(rng.choice(fr["ratios"]))
    lo, hi = fr["xs"]
    xs = list(xs) if xs else [v * fr["step"] for v in sorted(rng.sample(range(lo, hi + 1), 3))]
    llo, lhi = fr["last"]
    last = q(last) if last is not None else q(rng.randrange(llo, lhi + 1) * fr["step"])
    u = rng.choice(["k", "n", "p", "w"])
    if ratio <= 0 or ratio == 1:
        raise ItemError("a constant ratio of 1 makes the table say nothing")
    if last in xs:
        raise ItemError("the missing row repeats a row already in the table")
    key = last * ratio
    if key.denominator != 1 or any((q(v) * ratio).denominator != 1 for v in xs):
        raise ItemError("the table would print a fraction")
    who, she, her = rng.choice(_WORKERS)
    stem = fr["stem"].format(u=u, who=who, she=she, her=her)
    rows = [[fr["x"], fr["y"]]] + [[dec(v, 0), dec(q(v) * ratio, 0)] for v in xs]
    rows.append([dec(last, 0), u])
    P = {"kind": "rr_table_constant_alt1",
         "ratio": [ratio.numerator, ratio.denominator],
         "last": float(last), "xs": [float(v) for v in xs]}

    def per(v) -> str:
        return f"{dec(v, 0)} {unit_word(v, fr['one'], fr['many'])}"

    yn = fr["yn"]
    # with a ratio of 2, half the key is the given row's own number, which reads
    # as "repeated the number" rather than as the halving it is meant to name
    mistakes = [
        ("halved the constant ratio", key / 2 if ratio != 2 else None),
        (f"subtracted the {yn} for {per(xs[0])} from {dec(last, 0)}, an additive "
         "comparison where the table is multiplicative", last - q(xs[0]) * ratio),
        (f"subtracted the {yn} for {per(xs[1])} from {dec(last, 0)} instead of "
         "multiplying by the constant ratio", last - q(xs[1]) * ratio),
        (f"added the constant ratio to {dec(last, 0)} rather than multiplying by it",
         last + ratio),
        ("divided by the constant ratio instead of multiplying", _tidy(last / ratio)),
        ("treated the difference between the two columns as constant instead of "
         "their ratio", last + q(xs[-1]) * ratio - q(xs[-1])),
    ]
    r = dec(ratio, places_needed(ratio))
    rationale = (f"Every row has the same ratio: {yn} ÷ {fr['many']} = {r}. So "
                 f"{u} = {dec(last, 0)} × {r} = {dec(key, 0)}.")
    skill = "a constant ratio in a table"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("rr.table_constant_alt1", skill, "easy", seed, stem, key,
                   rationale, mistakes=mistakes, params=P, table=rows)
    # mistakes above the key, so its letter varies: the first row's entry, or
    # the change between two rows (two pairs at most, so one slip is not
    # offered three times), taken as the amount for each one; the entry equals
    # the key when it stands on 1, and is then dropped
    ys = [q(v) * ratio for v in xs]
    over = [(f"took the {yn} for {per(xs[0])}, which is {dec(ys[0], 0)}, as the "
             f"amount for each {fr['one']}", last * ys[0])]
    for i, j in _two_steps(xs, rng):
        over.append((f"took the change in {yn} from {per(xs[i])} to "
                     f"{per(xs[j])}, which is {dec(ys[j] - ys[i], 0)}, as the "
                     f"amount for each {fr['one']} without dividing by the "
                     f"change in {fr['many']}", last * (ys[j] - ys[i])))
    mistakes = spread(key, mistakes + over, rng, weights=(2, 1, 1, 1))
    return mcq("rr.table_constant_alt1", skill, "easy", seed, stem, key, mistakes,
               rng, rationale, params=P, table=rows)


# ==================================================== DIMENSION SHIFT, ALT 1

# The stem names the ratio first-to-second, then changes the second amount and
# asks how the first must change. (one, many) is the unit of the first amount,
# which the options carry; (b_one, b_many) is the unit of the change.
DS_FRAMES = [
    dict(ratios=[(3, 2), (5, 3), (7, 4), (8, 5), (19, 10), (5, 2)], change=(2, 24),
         step=1, one="inch", many="inches", b_one="inch", b_many="inches",
         count=False,
         up="The ratio of the length to the width of a rectangular flag is {a} to "
            "{b}. A school orders a new flag that has the same length-to-width "
            "ratio as its old flag and is {c} {cu} wider. Compared with the old "
            "flag, how must the length of the new flag change?",
         down="The ratio of the length to the width of a rectangular flag is {a} "
              "to {b}. A school orders a new flag that has the same length-to-width "
              "ratio as its old flag and is {c} {cu} narrower. Compared with the "
              "old flag, how must the length of the new flag change?"),
    dict(ratios=[(3, 1), (4, 1), (5, 2), (2, 1), (7, 2)], change=(1, 8), step=1,
         one="tablespoon", many="tablespoons", b_one="tablespoon",
         b_many="tablespoons", count=False,
         up="A cook mixes olive oil and vinegar for a salad dressing so that the "
            "ratio of oil to vinegar, by volume, is {a} to {b}. If the cook adds "
            "{c} more {cu} of vinegar, how must the amount of oil change to keep "
            "the same ratio?"),
    dict(ratios=[(3, 1), (2, 1), (5, 2), (4, 1), (6, 1)], change=(1, 10), step=5,
         one="kilogram", many="kilograms", b_one="kilogram", b_many="kilograms",
         count=False,
         up="A construction crew makes mortar in which the ratio of sand to "
            "cement, by mass, is {a} to {b}. The next batch will use {c} {cu} more "
            "cement than the last one. How must the amount of sand change so "
            "that the mortar has the same ratio?",
         down="A construction crew makes mortar in which the ratio of sand to "
              "cement, by mass, is {a} to {b}. The next batch will use {c} {cu} "
              "less cement than the last one. How must the amount of sand change "
              "so that the mortar has the same ratio?"),
    dict(ratios=[(8, 1), (10, 1), (12, 1), (15, 1), (6, 1)], change=(1, 5), step=1,
         one="student", many="students", b_one="chaperone", b_many="chaperones",
         count=True,
         up="For a museum field trip, a school requires the ratio of students to "
            "adult chaperones to be {a} to {b}. If {c} more {cu} sign up for the "
            "trip, how must the number of students on the trip change to keep "
            "this ratio?",
         down="For a museum field trip, a school requires the ratio of students "
              "to adult chaperones to be {a} to {b}. If {c} {cu} cancel, how must "
              "the number of students on the trip change to keep this ratio?"),
    dict(ratios=[(16, 1), (20, 1), (10, 1), (25, 2), (15, 2)], change=(1, 6),
         step=1, one="liter", many="liters", b_one="liter", b_many="liters",
         count=False,
         up="A farmer dilutes liquid fertilizer with water so that the ratio of "
            "water to fertilizer in the sprayer tank is {a} to {b} by volume. If "
            "the farmer puts in {c} more {cu} of fertilizer, how must the amount "
            "of water change to keep this ratio?",
         down="A farmer dilutes liquid fertilizer with water so that the ratio "
              "of water to fertilizer in the sprayer tank is {a} to {b} by volume. "
              "If the farmer uses {c} fewer {cu} of fertilizer, how must the "
              "amount of water change to keep this ratio?"),
    dict(ratios=[(2, 5), (3, 4), (3, 5), (4, 7), (5, 8), (2, 3)], change=(1, 8),
         step=1, one="foot", many="feet", b_one="foot", b_many="feet", count=False,
         up="An artist is planning a rectangular mural in which the ratio of the "
            "mural's height to its width is {a} to {b}. The wall has room for the "
            "mural to be {c} {cu} wider than first planned. If the mural keeps "
            "the same ratio, how must its height change?",
         down="An artist is planning a rectangular mural in which the ratio of "
              "the mural's height to its width is {a} to {b}. The artist decides "
              "to make the mural {c} {cu} narrower than first planned. If the "
              "mural keeps the same ratio, how must its height change?"),
    dict(ratios=[(16, 1), (12, 1), (20, 1), (8, 1), (24, 1)], change=(1, 5),
         step=1, one="ounce", many="ounces", b_one="scoop", b_many="scoops",
         count=False,
         up="A coach makes a sports drink in which the ratio of ounces of water "
            "to scoops of powder is {a} to {b}. If the coach uses {c} more {cu} "
            "of powder for a larger cooler, how must the amount of water change "
            "to keep the same ratio?"),
    dict(ratios=[(25, 2), (20, 1), (50, 3), (9, 1), (40, 3)], change=(1, 12),
         step=1, one="gram", many="grams", b_one="gram", b_many="grams",
         count=False,
         up="In a chemistry class, a student makes a salt solution in which the "
            "ratio of the mass of water to the mass of salt is {a} to {b}. If the "
            "student adds {c} more {cu} of salt, how must the mass of water "
            "change to keep the same ratio?"),
]


def dimension_shift_alt1(rng: random.Random, seed: int, *, frame=None, a=None,
                         b=None, change=None, up=None) -> Item:
    """rr.dimension_shift in a situation: one amount changes, the other keeps the ratio."""
    fr = DS_FRAMES[frame] if frame is not None else rng.choice(DS_FRAMES)
    if a is None:
        a, b = rng.choice(fr["ratios"])
    a, b = q(a), q(b)
    lo, hi = fr["change"]
    change = q(change) if change is not None else q(rng.randrange(lo, hi + 1) * fr["step"])
    if up is None:
        up = True if "down" not in fr else rng.random() < 0.65
    if a == b or change <= 0:
        raise ItemError("a ratio of 1 to 1, or no change, asks nothing")
    ratio = a / b
    shift = ratio * change
    if places_needed(shift, 3) > 2 or shift >= 1000:
        raise ItemError("the matching change does not print in two decimals")
    if fr["count"] and shift.denominator != 1:
        raise ItemError("a count has to change by a whole number")
    stem = fr["up" if up else "down"].format(
        a=dec(a, 0), b=dec(b, 0), c=dec(change, 0),
        cu=unit_word(change, fr["b_one"], fr["b_many"]))
    P = {"kind": "rr_dimension_shift_alt1", "a": float(a), "b": float(b),
         "change": float(change), "up": up, "one": fr["one"], "many": fr["many"]}

    def says(way: str, v) -> str | None:
        v = q(v)
        if places_needed(v, 3) > 2 or (fr["count"] and v.denominator != 1):
            return None
        return f"It must {way} by {_show(v)} {unit_word(v, fr['one'], fr['many'])}."

    same = "increase" if up else "decrease"
    opposite = "decrease" if up else "increase"
    key = says(same, shift)
    wrong = [
        ("scaled by the right factor but sent the other amount the wrong way",
         says(opposite, shift)),
        ("changed the other amount by the same number, comparing the two by "
         "subtraction rather than by their ratio", says(same, change)),
        ("did both: the same number, and the wrong direction",
         says(opposite, change)),
        (f"used the ratio upside down, {dec(b, 0)} to {dec(a, 0)}",
         says(same, change / ratio)),
    ]
    rt = dec(a, 0) if b == 1 else f"{dec(a, 0)}/{dec(b, 0)}"
    rationale = (f"The ratio holds only if both amounts scale by the same factor. "
                 f"A ratio of {dec(a, 0)} to {dec(b, 0)} makes the first amount {rt} "
                 f"times the second, so a change of {dec(change, 0)} in the second "
                 f"needs a change of {rt} × {dec(change, 0)} = {_show(shift)} in the "
                 f"first, in the same direction.")
    return text_mcq("rr.dimension_shift_alt1", "a ratio kept while one amount changes",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)


# ============================================================ MULTIPLE, ALT 1

# rate draw (low, high, step, places), stem; {r} is the rate, {big} and {small}
# the two multiples of k. "X is how many times Y" asks X/Y, and so does "how
# many times Y is X"; both orders appear.
MU_FRAMES = [
    dict(rate=(149, 499, 50, 2),
         stem="At a farmers market, grapes cost ${r} per pound, so the cost "
              "C, in dollars, of p pounds of grapes is given by C = {r}p. For any "
              "positive constant k, the cost of {big}k pounds of grapes is how "
              "many times the cost of {small}k pounds of grapes?"),
    dict(rate=(12, 24, 1, 0),
         stem="A lifeguard is paid ${r} per hour. The equation P = {r}h "
              "gives the lifeguard's pay P, in dollars, for h hours of work. If k "
              "is a positive constant, how many times the pay for {small}k hours "
              "is the pay for {big}k hours?"),
    dict(rate=(8, 25, 1, 0),
         stem="The equation V = {r}m gives the volume V, in gallons, of water a "
              "pump removes from a flooded basement in m minutes. For any positive "
              "constant k, the volume of water removed in {big}k minutes is how "
              "many times the volume removed in {small}k minutes?"),
    dict(rate=(90, 130, 1, 0),
         stem="A runner burns about {r} calories for each mile she runs, so the "
              "equation E = {r}x estimates the number of calories, E, she burns "
              "running x miles. Let k be a positive constant. According to this "
              "estimate, the number of calories she burns running {big}k miles is "
              "how many times the number she burns running {small}k miles?"),
    dict(rate=(30, 60, 1, 0),
         stem="A school's copier prints {r} pages per minute, so N = {r}t is the "
              "number of pages it prints in t minutes. If k is a positive "
              "constant, how many times the number of pages printed in {small}k "
              "minutes is the number printed in {big}k minutes?"),
    dict(rate=(11, 29, 1, 2),
         stem="An electric company charges ${r} for each kilowatt-hour of "
              "electricity a household uses. The charge C, in dollars, for w "
              "kilowatt-hours is C = {r}w. For any positive constant k, the charge "
              "for {big}k kilowatt-hours is how many times the charge for {small}k "
              "kilowatt-hours?"),
    dict(rate=(6, 14, 1, 0),
         stem="A machine plants corn at a rate of {r} seeds per meter of row. The "
              "number of seeds S planted in a row x meters long is S = {r}x. For a "
              "positive constant k, a row {big}k meters long gets how many times as "
              "many seeds as a row {small}k meters long?"),
    dict(rate=(60, 120, 5, 0),
         stem="A muralist uses {r} milliliters of paint for every square foot of "
              "wall. The amount of paint A, in milliliters, needed for s square "
              "feet of wall is A = {r}s. For any positive constant k, how many times "
              "the paint needed for {small}k square feet is the paint needed for "
              "{big}k square feet?"),
]


def multiple_alt1(rng: random.Random, seed: int, *, frame=None, rate=None,
                  big=None, small=None) -> Item:
    """rr.multiple in a situation: y = rx at two multiples of the same constant."""
    fr = MU_FRAMES[frame] if frame is not None else rng.choice(MU_FRAMES)
    lo, hi, step, places = fr["rate"]
    if rate is None:
        rate = q(rng.randrange(lo, hi + 1, step))
        if places:
            rate = rate / 10 ** places
    rate = q(rate)
    small = int(small) if small is not None else rng.randrange(2, 8)
    big = int(big) if big is not None else small * rng.randrange(2, 7)
    if small <= 0 or big <= small or big % small:
        raise ItemError("the two multiples have to divide")
    times = big // small
    stem = fr["stem"].format(r=dec(rate, places), big=big, small=small)
    key = f"{times}"
    P = {"kind": "rr_multiple_alt1", "rate": float(rate), "big": big,
         "small": small, "var": "k"}
    wrong = [
        ("subtracted the two multiples instead of dividing them", f"{big - small}"),
        ("kept the k, which cancels when one amount is divided by the other",
         f"{times}k"),
        ("subtracted the multiples and kept the k as well", f"{big - small}k"),
        ("multiplied the two multiples instead of dividing one by the other",
         f"{big * small}"),
    ]
    r = dec(rate, places)
    rationale = (f"The relationship is proportional, so the two amounts are "
                 f"{r} × {big}k and {r} × {small}k. Dividing one by the other "
                 f"gives {big} ÷ {small} = {times}; the {r} and the k both cancel.")
    return text_mcq("rr.multiple_alt1", "reading a proportional model at two inputs",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)


# ===================================================== TABLE UNIT PRICE, ALT 1

# rows (first, second), headings, (unit one, unit many), amount draw
# (low, high, step), unit price band in cents, stem with {one} and {two}
TU_FRAMES = [
    dict(rows=("Plan A", "Plan B"), bulk=True,
         head=("Plan", "Data per month", "Monthly cost"),
         unit=("gigabyte", "gigabytes"), amounts=(2, 20, 1), band=(100, 800),
         stem="A phone company offers the two monthly data plans shown in the "
              "table. What is the ratio of the cost per gigabyte of data for Plan "
              "A to the cost per gigabyte of data for Plan B?"),
    dict(rows=("Small bottle", "Large bottle"), lower=True, bulk=True,
         head=("Detergent", "Loads washed", "Price"), unit=("load", "loads"),
         amounts=(16, 96, 8), band=(10, 40),
         stem="A store sells laundry detergent in two bottle sizes. Based on the "
              "table, what is the ratio of the price per load for the small bottle "
              "to the price per load for the large bottle?"),
    dict(rows=("Brand R", "Brand T"), head=("Paint", "Area covered", "Cost per can"),
         unit=("square foot", "square feet"), amounts=(200, 450, 25), band=(5, 20),
         stem="A painter compares one can each of two brands of paint. The table "
              "gives the area that one can of each brand covers and its cost. What "
              "is the ratio of the cost per square foot for Brand R to the cost per "
              "square foot for Brand T?"),
    dict(rows=("Bag X", "Bag Y"), head=("Fertilizer", "Weight", "Price"),
         unit=("pound", "pounds"), amounts=(5, 50, 5), band=(40, 200),
         stem="A garden center sells fertilizer in the two bags listed in the "
              "table. What is the ratio of the price per pound of Bag X to the "
              "price per pound of Bag Y?"),
    dict(rows=("Standard cartridge", "High-yield cartridge"), lower=True, bulk=True,
         head=("Ink cartridge", "Pages printed", "Price"), unit=("page", "pages"),
         amounts=(200, 1500, 50), band=(2, 12),
         stem="The table shows how many pages each of two printer ink cartridges "
              "can print and what each cartridge costs. What is the ratio of the "
              "cost per page for the standard cartridge to the cost per page for "
              "the high-yield cartridge?"),
    dict(rows=("Weekly pass", "Monthly pass"), lower=True, bulk=True,
         head=("Train pass", "Rides included", "Price"), unit=("ride", "rides"),
         amounts=(8, 60, 2), band=(150, 400),
         stem="A commuter train line sells the two passes described in the table. "
              "What is the ratio of the cost per ride with the weekly pass to the "
              "cost per ride with the monthly pass?"),
    dict(rows=("Peak Fitness", "Core Studio"),
         head=("Fitness studio", "Classes included", "Price"), unit=("class", "classes"),
         amounts=(4, 30, 1), band=(500, 2500),
         stem="Two fitness studios sell packages of exercise classes, as shown in "
              "the table. What is the ratio of the price per class at Peak Fitness "
              "to the price per class at Core Studio?"),
    dict(rows=("Small sack", "Large sack"), lower=True, bulk=True,
         head=("Rice", "Weight", "Price"),
         unit=("kilogram", "kilograms"), amounts=(2, 25, 1), band=(150, 500),
         stem="A grocery store sells rice in two sizes of sack. What is the ratio "
              "of the price per kilogram of rice in the small sack to the price per "
              "kilogram of rice in the large sack?"),
]

_PRICE_RATIOS = [(1, 2), (2, 1), (2, 3), (3, 2), (3, 4), (4, 3), (4, 5), (5, 4),
                 (5, 6), (6, 5), (3, 5), (5, 3), (5, 8), (8, 5), (7, 8), (8, 7),
                 (9, 10), (10, 9), (1, 3), (3, 1)]


def table_unit_price_alt1(rng: random.Random, seed: int, *, frame=None,
                          amounts=None, costs=None) -> Item:
    """rr.table_unit_price in a situation: two unit prices from a two-row table."""
    fr = TU_FRAMES[frame] if frame is not None else rng.choice(TU_FRAMES)
    one, many = fr["unit"]
    if amounts is None:
        lo, hi, step = fr["amounts"]
        a1, a2 = sorted(rng.sample(range(lo, hi + 1, step), 2))
        p, r = rng.choice([pr for pr in _PRICE_RATIOS if pr[0] > pr[1]]
                          if fr.get("bulk") else _PRICE_RATIOS)
        blo, bhi = fr["band"]
        slo, shi = -(-blo // min(p, r)), bhi // max(p, r)
        if slo > shi:
            raise ItemError("no unit price in the band keeps this ratio")
        s = rng.randrange(slo, shi + 1)
        c1, c2 = p * s * a1, r * s * a2                       # cents
    else:
        a1, a2 = amounts
        c1, c2 = (int(q(c) * 100) for c in costs)
    a1, a2, c1, c2 = int(a1), int(a2), int(c1), int(c2)
    if min(a1, a2, c1, c2) <= 0 or a1 == a2:
        raise ItemError("every entry has to be positive, and the amounts different")
    if max(c1, c2) > 99_999:
        raise ItemError("a price this large is not a price")
    want = Q(c1 * a2, c2 * a1)
    if want == 1 or max(want.numerator, want.denominator) > 12:
        raise ItemError("a ratio this unwieldy is not what the item is testing")
    # a larger bottle, sack, cartridge, pass or plan is sold as the better deal:
    # it holds clearly more, costs more in all and less for each unit (review,
    # math wave m1)
    if fr.get("bulk") and (want <= 1 or 2 * a2 < 3 * a1 or c2 <= c1):
        raise ItemError("the bigger package would not be the cheaper one per unit")
    key = _ratio_text(want)
    table = [list(fr["head"]),
             [fr["rows"][0], f"{a1:,} {unit_word(a1, one, many)}", f"${dec(Q(c1, 100), 2)}"],
             [fr["rows"][1], f"{a2:,} {unit_word(a2, one, many)}", f"${dec(Q(c2, 100), 2)}"]]
    P = {"kind": "rr_table_unit_price_alt1", "a1": a1, "a2": a2, "c1": c1, "c2": c2}
    pool = [
        ("gave the ratio the other way round", 1 / want),
        ("compared the two amounts and never brought the costs in", Q(a1, a2)),
        ("compared the two costs the other way round, ignoring the amounts",
         Q(c2, c1)),
        ("compared the two costs, ignoring how much each one includes", Q(c1, c2)),
        ("multiplied each cost by its amount instead of dividing",
         Q(c1 * a1, c2 * a2)),
    ]
    wrong = []
    for why, v in pool:
        if v == want or max(v.numerator, v.denominator) > 200:
            continue
        wrong.append((why, _ratio_text(v)))
    n1, n2 = (f"the {r.lower()}" if fr.get("lower") else r for r in fr["rows"])
    rationale = (f"The cost per {one} is ${dec(Q(c1, 100), 2)} ÷ {a1:,} = "
                 f"${dec(Q(c1, 100 * a1), 2)} for {n1} and ${dec(Q(c2, 100), 2)} ÷ "
                 f"{a2:,} = ${dec(Q(c2, 100 * a2), 2)} for {n2}, and those two divide "
                 f"to {key}.")
    return text_mcq("rr.table_unit_price_alt1", "unit prices compared from a table",
                    "medium", seed, fr["stem"], key, wrong, rng, rationale, params=P,
                    table=table)


# ======================================================== GROWTH TABLE, ALT 1

# Each table gives a time per unit (minutes per mile, years per centimeter):
# the rate is its reciprocal, which is the whole point of the parent item.
# rows, headings, time unit, distance unit (one, many), time draw, start draw,
# sign (+1 grows, -1 shrinks), what the rounding mistake rounds, stem
_RUNNERS = [("Ana", 6), ("Brent", Q(13, 2)), ("Chloe", 7), ("Dev", Q(15, 2)),
            ("Elena", 8), ("Farid", Q(17, 2)), ("Grace", 9), ("Hiro", 10),
            ("Imani", Q(11, 2)), ("Jonah", Q(19, 2))]
_CANDLES = [("Beeswax", 35), ("Soy", 30), ("Paraffin", Q(45, 2)), ("Palm wax", Q(55, 2)),
            ("Coconut wax", Q(65, 2)), ("Bayberry", 25), ("Stearin", Q(75, 2)),
            ("Tallow", 20)]
_LAKES = [("Lake Arden", Q(5, 2)), ("Lake Birch", 4), ("Lake Cobalt", 5),
          ("Lake Dunmore", 6), ("Lake Elway", 8), ("Lake Fenn", 10),
          ("Lake Garnet", Q(25, 2)), ("Lake Holt", Q(15, 2))]
_HOSES = [("Hose A", 4), ("Hose B", 5), ("Hose C", 6), ("Hose D", Q(15, 2)),
          ("Hose E", 8), ("Hose F", 10), ("Hose G", 12), ("Hose H", 15)]
_GRASSES = [("Bermuda", Q(5, 2)), ("Fescue", 4), ("Ryegrass", Q(7, 2)),
            ("Bluegrass", 5), ("Zoysia", 7), ("St. Augustine", 3),
            ("Bentgrass", Q(9, 2)), ("Buffalo grass", 8)]
_CAVES = [("Ash Cave", 4), ("Bear Cave", 5), ("Crystal Cave", 6), ("Dove Cave", 8),
          ("Echo Cave", 10), ("Fox Cave", Q(25, 2)), ("Granite Cave", 15),
          ("Hollow Cave", 20)]
_TOWNS = [("Alston", 6), ("Brookfield", Q(15, 2)), ("Carver", 8), ("Delmar", 10),
          ("Easton", 12), ("Fairview", 15), ("Glendale", 20), ("Hartley", 24)]
_PONDS = [("Mill Pond", 1), ("Heron Pond", Q(5, 4)), ("Willow Pond", Q(3, 2)),
          ("Cedar Pond", 2), ("Otter Pond", Q(5, 2)), ("Lily Pond", 3),
          ("Stone Pond", 4), ("Maple Pond", 5)]

GT_FRAMES = [
    dict(rows=_RUNNERS, head=("Runner", "Pace (minutes per mile)"), time="minutes",
         d=("mile", "miles"), t=(10, 60), start=(1, 3), sign=1, thing="distance run",
         stem="The table shows the steady pace, in minutes per mile, at which each "
              "runner on a track team runs a long race. {A} and {B} pass the "
              "{s}-mile marker at the same moment and keep running at their own "
              "paces. Which of the following is closest to the distance, in miles, "
              "between {A} and {B} {T} minutes later?"),
    dict(rows=_CANDLES, head=("Type of candle", "Burn time (minutes per centimeter)"),
         time="minutes", d=("centimeter", "centimeters"), t=(60, 300), start=(20, 30),
         sign=-1, thing="height",
         stem="A candle maker records how long each type of candle in the table "
              "takes to burn down 1 centimeter. A {a} candle and a {b} candle are "
              "each {s} centimeters tall, and both are lit at the same time. Which "
              "of the following is closest to the difference, in centimeters, "
              "between their heights {T} minutes later?"),
    dict(rows=_LAKES, head=("Lake", "Build-up time (years per centimeter)"),
         time="years", d=("centimeter", "centimeters"), t=(10, 80), start=(20, 60),
         sign=1, thing="depth",
         stem="Scientists measured how many years it takes for 1 centimeter of "
              "sediment to build up on the bottom of each lake in the table. At one "
              "spot in {A} and one spot in {B}, the sediment is now {s} centimeters "
              "deep. If the sediment keeps building up at these rates, which of the "
              "following is closest to the difference, in centimeters, between the "
              "two depths {T} years from now?"),
    dict(rows=_HOSES, head=("Hose", "Fill time (seconds per inch)"), time="seconds",
         d=("inch", "inches"), t=(30, 120), start=(2, 6), sign=1, thing="water depth",
         stem="Each hose in the table fills an identical tank at a steady rate, and "
              "the table gives the number of seconds each hose takes to raise the "
              "water level in its tank by 1 inch. The tank filled by {A} and the "
              "tank filled by {B} both hold water {s} inches deep right now. Which "
              "of the following is closest to the difference, in inches, between "
              "the water depths in these two tanks {T} seconds from now?"),
    dict(rows=_GRASSES, head=("Type of grass", "Growth time (days per inch)"),
         time="days", d=("inch", "inches"), t=(7, 30), start=(2, 3), sign=1,
         thing="height",
         stem="A landscaper keeps track of how many days each type of grass in the "
              "table takes to grow 1 inch taller. A {A} lawn and a {B} lawn are both "
              "mowed to a height of {s} inches on the same day. Which of the "
              "following is closest to the difference, in inches, between the "
              "heights of the two lawns {T} days later?"),
    dict(rows=_CAVES, head=("Cave", "Growth time (years per millimeter)"),
         time="years", d=("millimeter", "millimeters"), t=(20, 100), start=(30, 90),
         sign=1, thing="length",
         stem="For each cave in the table, the average number of years it takes a "
              "stalactite to grow 1 millimeter longer is given. A stalactite in {A} "
              "and a stalactite in {B} are each {s} millimeters long today. Which of "
              "the following is closest to the difference, in millimeters, between "
              "their lengths {T} years from now?"),
    dict(rows=_TOWNS, head=("Town", "Rainfall time (minutes per millimeter)"),
         time="minutes", d=("millimeter", "millimeters"), t=(60, 180), start=(2, 10),
         sign=1, thing="rainfall",
         stem="During a storm, rain fell at a steady rate in each town listed in "
              "the table, which gives the number of minutes it took for 1 "
              "millimeter of rain to fall there. At noon, the rain gauges in {A} "
              "and {B} each held {s} millimeters of rain. Which of the following is "
              "closest to the difference, in millimeters, between the amounts in "
              "the two gauges {T} minutes after noon?"),
    dict(rows=_PONDS, head=("Pond", "Freezing time (days per centimeter)"),
         time="days", d=("centimeter", "centimeters"), t=(4, 15), start=(3, 8),
         sign=1, thing="ice thickness",
         stem="During a cold spell, the ice on each pond in the table thickens at a "
              "steady rate, and the table gives the number of days it takes for "
              "the ice to become 1 centimeter thicker. On Monday, the ice on {A} "
              "and the ice on {B} were each {s} centimeters thick. Which of the "
              "following is closest to the difference, in centimeters, between the "
              "thicknesses of the ice on these two ponds {T} days later?"),
]


def _ceil(v, step) -> Q:
    """Up to the next multiple of `step`, which is not how rounding works."""
    k = q(v) / q(step)
    n = k.numerator // k.denominator
    return q(step) * (n + (1 if k > n else 0))


def growth_table_alt1(rng: random.Random, seed: int, *, frame=None, fast=None,
                      slow=None, time=None, start=None) -> Item:
    """rr.growth_table in a situation: a table of time-per-unit rates, two rows apart."""
    fr = GT_FRAMES[frame] if frame is not None else rng.choice(GT_FRAMES)
    rows = rng.sample(fr["rows"], 6)
    factors = {n: q(g) for n, g in fr["rows"]}
    names = [n for n, _ in rows]
    fast = fast or rng.choice(names)
    slow = slow or rng.choice([n for n in names if factors[n] != factors[fast]])
    if fast not in names or slow not in names:
        raise ItemError("that row is not in the table")
    gf, gs = factors[fast], factors[slow]
    if gf == gs:
        raise ItemError("two rows with one rate move alike")
    if gs < gf:
        gf, gs, fast, slow = gs, gf, slow, fast          # `fast` has the smaller time
    T = int(time) if time is not None else rng.randrange(fr["t"][0], fr["t"][1] + 1)
    s = int(start) if start is not None else rng.randrange(fr["start"][0], fr["start"][1] + 1)
    sign = fr["sign"]
    if sign < 0 and s - Q(T) / gf <= 0:
        raise ItemError("the candle would burn out")
    exact = T * (Q(1) / gf - Q(1) / gs)
    key = unambiguous(exact, Q(1, 10))
    if key <= 0:
        raise ItemError("the two rows would not separate")
    one, many = fr["d"]
    # the two names are printed in a random order, the first one capitalized when
    # it opens a sentence; the lower-case form is for "a soy candle"
    A, B = (fast, slow) if rng.random() < 0.5 else (slow, fast)
    stem = fr["stem"].format(A=A, B=B, a=A.lower(), b=B.lower(), s=s, T=T)
    table = [list(fr["head"])] + [[n, dec(g, places_needed(g))] for n, g in rows]
    P = {"kind": "rr_growth_table_alt1", "fast": [gf.numerator, gf.denominator],
         "slow": [gs.numerator, gs.denominator], "years": T, "start": s}
    p_fast, p_slow = s + sign * Q(T) / gf, s + sign * Q(T) / gs
    what = fr["thing"]
    tone = fr["time"][:-1]
    mistakes = [
        (f"rounded each {what} to a whole number of {many} before subtracting",
         abs(snap(p_fast, 1) - snap(p_slow, 1))),
        (f"rounded each {what} up to the next tenth of a {one} instead of to the "
         "nearest one", abs(_ceil(p_fast, Q(1, 10)) - _ceil(p_slow, Q(1, 10)))),
        (f"gave the change for {fast} alone, never subtracting the change for {slow}",
         Q(T) / gf),
        (f"divided the {fr['time']} by the difference of the two table values",
         Q(T) / (gs - gf)),
        (f"read the table values as {many} per {tone} rather than "
         f"{fr['time']} per {one}", T * (gs - gf)),
        (f"gave the change for {slow} alone, never subtracting it from the change "
         f"for {fast}", Q(T) / gs),
        ("subtracted the two table values and never used the time",
         gs - gf),
    ]
    # a wrong answer far off the scale of the question (a thousand millimeters of
    # rain against a key of 11) is not an option anyone weighs, so it gives way
    # to the next one; and the draw goes back unless three named ones remain
    mistakes = [(why, v if v <= 100 else None) for why, v in mistakes]
    shown = {snap(v, Q(1, 10)) for _, v in mistakes if v is not None}
    shown = {v for v in shown if v > 0 and v != key}
    if len(shown) < 3:
        raise ItemError("fewer than three named wrong answers survive rounding")
    rationale = (f"A table value of g means g {fr['time']} for each {one}, so the "
                 f"rate is 1 ÷ g {many} per {tone}. In {T} {fr['time']}, "
                 f"{fast} changes by {T} ÷ {_show(gf)} = "
                 f"{dec(Q(T) / gf, places_needed(Q(T) / gf, 3))} {many} and {slow} "
                 f"by {T} ÷ {_show(gs)} = {dec(Q(T) / gs, places_needed(Q(T) / gs, 3))} "
                 f"{many}, a difference of about {dec(key, 1)} {many}; the starting "
                 f"{s} {many} is the same for both and cancels.")
    return mcq("rr.growth_table_alt1", "a rate read from a table", "hard", seed, stem,
               key, mistakes, rng, rationale, places=1, params=P, table=table)


# ======================================================== CUBE DENSITY, ALT 1

# density draw (low, high, step, places shown), mass unit, edge unit (one, many),
# edge draw (low, high, step, places shown), stem with {d} and {e}
CD_FRAMES = [
    dict(density=(917, 917, 1, 0), munit="kilograms", eunit="meters",
         edge=(40, 150, 1, 2),
         stem="An ice sculptor begins with a solid cube of ice. Each edge of the "
              "cube is {e} meters long, and the ice has a density of {d} kilograms "
              "per cubic meter. To the nearest whole number, what is the mass, in "
              "kilograms, of the cube of ice?"),
    dict(density=(193, 193, 1, 1), munit="grams", eunit="centimeters",
         edge=(11, 30, 1, 1),
         stem="A jeweler casts a small cube of pure gold with an edge length of {e} "
              "centimeters. The density of gold is {d} grams per cubic centimeter. "
              "To the nearest whole number, what is the mass, in grams, of the gold "
              "cube?"),
    dict(density=(2300, 2500, 10, 0), munit="kilograms", eunit="meters",
         edge=(30, 120, 5, 2),
         stem="A construction company makes cube-shaped concrete blocks to use as "
              "counterweights. The concrete has a density of {d} kilograms per "
              "cubic meter, and each edge of a block is {e} meters long. To the "
              "nearest whole number, what is the mass, in kilograms, of one block?"),
    dict(density=(260, 280, 1, 2), munit="grams", eunit="centimeters",
         edge=(20, 60, 1, 1),
         stem="A geology student cuts a cube from a sample of granite and measures "
              "each edge of the cube as {e} centimeters. The granite has a density "
              "of {d} grams per cubic centimeter. To the nearest whole number, what "
              "is the mass, in grams, of the cube?"),
    dict(density=(220, 260, 10, 0), munit="kilograms", eunit="meters",
         edge=(30, 60, 2, 2),
         stem="A craft supplier sells cork in blocks shaped like cubes. The cork "
              "has a density of {d} kilograms per cubic meter, and each block has "
              "edges {e} meters long. To the nearest whole number, what is the "
              "mass, in kilograms, of one block?"),
    dict(density=(95, 97, 1, 2), munit="grams", eunit="centimeters",
         edge=(40, 95, 5, 1),
         stem="A beekeeper pours melted beeswax into a cube-shaped mold. When the "
              "wax hardens, each edge of the cube is {e} centimeters long. If "
              "beeswax has a density of {d} grams per cubic centimeter, what is the "
              "mass, in grams, of the beeswax cube, to the nearest whole number?"),
    dict(density=(270, 270, 1, 2), munit="grams", eunit="centimeters",
         edge=(20, 80, 5, 1),
         stem="A machine shop mills a solid cube of aluminum with edges {e} "
              "centimeters long. Aluminum has a density of {d} grams per cubic "
              "centimeter. What is the mass of the cube, to the nearest whole "
              "number of grams?"),
    dict(density=(775, 805, 1, 2), munit="grams", eunit="centimeters",
         edge=(15, 50, 5, 1),
         stem="A blacksmith forges a steel cube for a sculpture. Each edge of the "
              "cube measures {e} centimeters, and the steel has a density of {d} "
              "grams per cubic centimeter. To the nearest whole number, what is the "
              "mass, in grams, of the steel cube?"),
]


def cube_density_alt1(rng: random.Random, seed: int, *, frame=None, density=None,
                      edge=None, fmt=None) -> Item:
    """rr.cube_density (mass asked) in a situation: density times the cube's volume."""
    fr = CD_FRAMES[frame] if frame is not None else rng.choice(CD_FRAMES)
    dlo, dhi, dstep, dp = fr["density"]
    elo, ehi, estep, ep = fr["edge"]
    density = q(density) if density is not None else \
        q(rng.randrange(dlo, dhi + 1, dstep)) / 10 ** dp
    edge = q(edge) if edge is not None else q(rng.randrange(elo, ehi + 1, estep)) / 10 ** ep
    if density <= 0 or edge <= 0 or edge == 1:
        raise ItemError("a unit edge makes the mass equal the density")
    exact = density * edge ** 3
    # "to the nearest whole number" needs one nearest whole number
    key = unambiguous(exact, Q(1))
    stem = fr["stem"].format(d=dec(density, dp), e=dec(edge, ep))
    eunits = fr["eunit"]
    P = {"kind": "rr_cube_density_alt1", "ask": "mass", "density": float(density),
         "mass": 0.0, "edge": [edge.numerator, edge.denominator], "places": 0}
    mistakes = [
        ("multiplied by the edge instead of by the volume, so two of the three "
         "dimensions were never used", density * edge),
        ("divided by the edge where the density multiplies by the volume",
         density / edge),
        ("divided by the volume instead of multiplying by it", density / edge ** 3),
        ("multiplied by the area of one face rather than the volume",
         density * edge ** 2),
        ("multiplied the edge by 3 instead of cubing it", density * 3 * edge),
        ("multiplied by the surface area of the cube rather than its volume",
         density * 6 * edge ** 2),
    ]
    # the parent's three print in a fixed order, and with an edge over 1 every one
    # of them is smaller than the key, which a student can spot without any
    # arithmetic; the order after the first is drawn, so the key moves about
    rest = mistakes[1:]
    rng.shuffle(rest)
    mistakes = mistakes[:1] + rest
    vol = edge ** 3
    rationale = (f"The cube's volume is {dec(edge, ep)}³ = "
                 f"{dec(vol, places_needed(vol, 6))} cubic {eunits}, and each cubic "
                 f"{eunits[:-1]} has a mass of {dec(density, dp)} {fr['munit']}, so "
                 f"the mass is {dec(density, dp)} × {dec(vol, places_needed(vol, 6))} "
                 f"= {dec(exact, places_needed(exact, 6))}, which is {dec(key, 0)} to "
                 f"the nearest whole number.")
    skill = "the mass of a cube from its density"
    fmt = fmt or ("spr" if rng.random() < 0.4 else "mcq")
    if fmt == "spr":
        return spr("rr.cube_density_alt1", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, round_to=Q(1), params=P)
    return mcq("rr.cube_density_alt1", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, places=0, round_to=Q(1), params=P)


# ========================================================= EQUIVALENT, EASY 1

# c pairs with the given amount, d with the answer. Each stem prints the two
# terms of the ratio and the given amount, each followed by its own noun.
EQ_FRAMES = [
    dict(c=[2, 3, 4, 5], d=[5, 10, 15, 20, 25, 50], f=(2, 8),
         stem="On a road map, {c} centimeters represent an actual distance of {d} "
              "kilometers. What actual distance, in kilometers, do {first} "
              "centimeters on the map represent?"),
    dict(c=[2, 3], d=[3, 4, 5], f=(2, 6),
         stem="A recipe calls for {c} cups of rice for every {d} cups of water. How "
              "many cups of water are needed for {first} cups of rice?"),
    dict(c=[2, 3, 4, 5], d=[3, 5, 7, 9], f=(2, 8),
         stem="To mix a shade of orange paint, an artist uses {c} drops of red paint "
              "for every {d} drops of yellow paint. How many drops of yellow paint "
              "should the artist use with {first} drops of red paint?"),
    dict(c=[4, 5, 8, 10], d=[3, 4, 7], f=(2, 10), made=True,
         stem="A basketball player makes {d} of every {c} free throws she attempts. "
              "At this rate, how many free throws will she make if she attempts "
              "{first} free throws?"),
    dict(c=[3, 4, 5, 6], d=[5, 6, 8, 9, 10], f=(2, 10),
         stem="A train travels at a constant speed, covering {d} kilometers every {c} "
              "minutes. At this speed, how many kilometers does the train travel in "
              "{first} minutes?"),
    dict(c=[2, 3, 4, 5], d=[5, 6, 8, 10], f=(2, 6),
         stem="A nurse mixes {c} milliliters of medicine with {d} milliliters of "
              "water. How many milliliters of water should the nurse mix with "
              "{first} milliliters of medicine to keep the same ratio?"),
    dict(c=[2, 3, 4, 5], d=[2, 3], f=(2, 8),
         stem="A farmer plants {c} rows of corn for every {d} rows of beans. If the "
              "farmer plants {first} rows of corn, how many rows of beans will the "
              "farmer plant?"),
    dict(c=[2, 3, 4, 5], d=[5, 10, 15, 20, 25], f=(2, 6),
         stem="A sugar solution has {c} grams of sugar for every {d} grams of water. "
              "How many grams of water are in a sample of the solution that "
              "contains {first} grams of sugar?"),
]


def _whole(v):
    v = q(v)
    return v if v.denominator == 1 and v > 0 else None


def equivalent_easy1(rng: random.Random, seed: int, *, frame=None, c=None, d=None,
                     f=None, fmt=None) -> Item:
    """An easy rr.equivalent: a stated ratio scaled up by a whole number."""
    fr = EQ_FRAMES[frame] if frame is not None else rng.choice(EQ_FRAMES)
    c = q(c) if c is not None else q(rng.choice(fr["c"]))
    d = q(d) if d is not None else q(rng.choice(fr["d"]))
    f = q(f) if f is not None else q(rng.randrange(fr["f"][0], fr["f"][1] + 1))
    if c == d or f < 2:
        raise ItemError("a ratio of c to c, or no scaling, asks nothing")
    if fr.get("made") and d >= c:
        raise ItemError("a player cannot make more free throws than she attempts")
    first = c * f
    key = d * f
    stem = fr["stem"].format(c=dec(c, 0), d=dec(d, 0), first=dec(first, 0))
    P = {"kind": "rr_equivalent_easy1", "ask": "term", "first": float(first),
         "c": float(c), "d": float(d), "n": 0.0}
    mistakes = [
        (f"crossed the ratio the wrong way, multiplying by {dec(c, 0)} and dividing "
         f"by {dec(d, 0)}", _whole(first * c / d)),
        ("added on the difference between the two given terms instead of scaling",
         _whole(first + (d - c))),
        (f"gave the term {dec(d, 0)} from the ratio unchanged", d),
        (f"applied the scale factor to {dec(first, 0)} instead of to {dec(d, 0)}",
         _whole(first * first / c)),
        (f"added {dec(first, 0)} to {dec(d, 0)} instead of scaling", first + d),
    ]
    rationale = (f"{dec(first, 0)} is {dec(f, 0)} times {dec(c, 0)}, so the other "
                 f"amount is {dec(f, 0)} times {dec(d, 0)}: {dec(f, 0)} × "
                 f"{dec(d, 0)} = {dec(key, 0)}.")
    skill = "equivalent ratios"
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("rr.equivalent_easy1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.equivalent_easy1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ======================================================= CUBE DENSITY, EASY 1

# ask, density draw (values), volume draw (values), mass unit, volume unit
# (one, many), stem with {d}, {v} and {m}
CE_FRAMES = [
    dict(ask="mass", d=[7, 8, 9, 10, 11, 12], v=list(range(2, 13)), munit="grams",
         vunit="centimeter",
         stem="A sample of a metal has a volume of {v} cubic centimeters. The "
              "density of the metal is {d} grams per cubic centimeter. What is the "
              "mass, in grams, of the sample?"),
    dict(ask="mass", d=[100, 150, 200, 250, 300], v=list(range(2, 13)),
         munit="kilograms", vunit="meter",
         stem="After a storm, a pile of fresh snow has a volume of {v} cubic "
              "meters. If the snow has a density of {d} kilograms per cubic meter, "
              "what is the mass, in kilograms, of the pile?"),
    dict(ask="mass", d=list(range(1500, 1701, 50)), v=list(range(5, 16)),
         munit="kilograms", vunit="meter",
         stem="A dump truck carries {v} cubic meters of sand. The sand has a "
              "density of {d} kilograms per cubic meter. What is the mass, in "
              "kilograms, of the sand in the truck?"),
    dict(ask="mass", d=[1000], v=[2, 4, 5, 8, 10, 16, 20, 25, 40], munit="kilograms",
         vunit="meter",
         stem="A water tank holds {v} cubic meters of water, and water has a "
              "density of {d} kilograms per cubic meter. What is the mass, in "
              "kilograms, of the water in the tank?"),
    dict(ask="density", d=[Q(5, 2), Q(13, 5), Q(27, 10), 3, Q(16, 5)],
         v=list(range(10, 201, 10)), munit="grams", vunit="centimeter",
         stem="A rock has a mass of {m} grams and a volume of {v} cubic "
              "centimeters. What is the density of the rock, in grams per cubic "
              "centimeter?"),
    dict(ask="density", d=[25, 30, 35, 40], v=[Q(1, 5), Q(2, 5), Q(1, 2), Q(4, 5), 1, 2],
         munit="kilograms", vunit="meter",
         stem="A block of packing foam has a volume of {v} cubic meters and a mass "
              "of {m} kilograms. What is the density of the foam, in kilograms per "
              "cubic meter?"),
    dict(ask="density", d=[Q(34, 25), Q(69, 50), Q(7, 5), Q(71, 50), Q(36, 25)],
         v=list(range(100, 501, 50)), munit="grams", vunit="centimeter",
         stem="A jar holds {v} cubic centimeters of honey, and the honey has a mass "
              "of {m} grams. What is the density of the honey, in grams per cubic "
              "centimeter?"),
]


def _tidy(v):
    """A wrong value only if it is positive and prints in two decimals or fewer."""
    v = q(v)
    return v if v > 0 and places_needed(v, 3) <= 2 else None


def _near(v, key):
    """A wrong value the way it prints beside this key: exactly when it ends
    within two decimals, otherwise rounded to the key's own precision and at
    least to tenths, as the source prints 0.3 for 1,760 / 5,104 beside a key of
    2.9 (Bluebook t4.m2.2). None when it rounds away to nothing."""
    v = q(v)
    if v <= 0:
        return None
    if places_needed(v, 3) <= 2:
        return v
    s = snap(v, Q(1, 10 ** max(1, places_needed(key, 3))))
    return s if s > 0 else None


def cube_density_easy1(rng: random.Random, seed: int, *, frame=None, density=None,
                       volume=None, fmt=None) -> Item:
    """An easy rr.cube_density: one step between mass, density and volume."""
    fr = CE_FRAMES[frame] if frame is not None else rng.choice(CE_FRAMES)
    d = q(density) if density is not None else q(rng.choice(fr["d"]))
    v = q(volume) if volume is not None else q(rng.choice(fr["v"]))
    if d <= 0 or v <= 0 or v == 1:
        raise ItemError("a volume of 1 makes the mass equal the density")
    m = d * v
    if m.denominator != 1:
        raise ItemError("the mass has to print as a whole number")
    stem = fr["stem"].format(d=dec(d, places_needed(d)), v=dec(v, places_needed(v)),
                             m=dec(m, 0))
    vu = fr["vunit"]
    if fr["ask"] == "mass":
        key = m
        mistakes = [
            ("divided the density by the volume instead of multiplying",
             _near(d / v, m)),
            ("divided the volume by the density, the rate upside down",
             _near(v / d, m)),
            ("added the density and the volume instead of multiplying", d + v),
            ("subtracted the volume from the density instead of multiplying",
             _tidy(d - v)),
        ]
        rationale = (f"Density is mass per cubic {vu}, so the mass is the density "
                     f"times the volume: {dec(d, places_needed(d))} × "
                     f"{dec(v, places_needed(v))} = {dec(m, 0)} {fr['munit']}.")
        skill = "a mass from a density"
    else:
        key = d
        # the product is a real slip, but 60,750 grams per cubic centimeter for
        # a rock is off any scale a student weighs, so it only fills in when it
        # stays near the others (review, math wave m1)
        mistakes = [
            ("divided the volume by the mass, the rate upside down", _near(v / m, d)),
            ("subtracted the volume from the mass instead of dividing", _tidy(m - v)),
            ("added the mass and the volume instead of dividing", m + v),
            ("multiplied the mass by the volume instead of dividing",
             m * v if m * v <= 1000 else None),
        ]
        rationale = (f"Density is mass per cubic {vu}, so the density is the mass "
                     f"divided by the volume: {dec(m, 0)} ÷ "
                     f"{dec(v, places_needed(v))} = {dec(d, places_needed(d))}.")
        skill = "a density from a mass and a volume"
    if len({w for _, w in mistakes if w is not None and w != key}) < 3:
        raise ItemError("fewer than three named wrong answers print cleanly")
    P = {"kind": "rr_cube_density_easy1", "ask": fr["ask"], "density": float(d),
         "volume": float(v), "mass": float(m)}
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("rr.cube_density_easy1", skill, "easy", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("rr.cube_density_easy1", skill, "easy", seed, stem, key, mistakes, rng,
               rationale, params=P)
