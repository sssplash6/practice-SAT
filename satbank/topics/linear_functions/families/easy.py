"""Easy siblings (`_easy<k>`), modelled on the official easy items.

The official easy tier (items 1.1 to 1.39) is one step, friendly numbers and a
direct question: what the 16 in d = 16t means (1.3, 1.9), what the 33 in
f(x) = 33 − 0.18x means (1.27, 1.37), what P(30) = 550 says (1.19), the total
for a fee plus a per-unit charge (1.18, 1.28) and the number of units a total
implies (1.10). The parent templates reproduce those items but label every
draw medium; these siblings carry the same shapes in new situations and are
labelled easy. No parent is changed.

  lin.interpret_slope_easy1     y = mx, what m means
  lin.interpret_constant_easy1  f(x) = b ± mx, what b means
  lin.interpret_constant_easy2  P(t) = b + mt, what P(t0) = v says
  lin.model_value_easy1         a fee plus a rate, evaluated
  lin.model_value_easy2         a fee plus a rate, run back for the count
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ...linear_functions.common import choose, dec, ex, money, numtext, q, year_text
from .interpret import CONST_WHY, SLOPE_WHY, _role_item

__all__ = ["interpret_slope_easy1", "interpret_constant_easy1", "interpret_constant_easy2",
           "model_value_easy1", "model_value_easy2"]


# ------------------------------------------------- what the rate means

SLOPE_EASY = [
    dict(stem="p = {m}t The equation gives the number of pages, p, that an office printer "
              "prints in t minutes. Which of the following is the best interpretation of "
              "{m} in this context?",
         roles=lambda m, b: {
             "rate": f"The printer prints {m} pages per minute.",
             "total": f"The printer prints a total of {m} pages.",
             "total_expr": f"The printer prints a total of {m}t pages.",
             "inverted": f"The printer prints 1/{m} of a page per minute."},
         order=["total", "total_expr", "inverted"], mrange=(12, 60)),
    dict(stem="A garden hose fills a wading pool with water at a constant rate. The "
              "equation g = {m}t gives the number of gallons of water, g, in the pool t "
              "minutes after the hose was turned on. What does {m} represent in this "
              "equation?",
         roles=lambda m, b: {
             "rate": f"The hose adds {m} gallons of water to the pool each minute.",
             "total": f"The pool holds a total of {m} gallons of water.",
             "duration": f"It takes {m} minutes to fill the pool.",
             "inverted": f"The hose adds 1/{m} of a gallon of water to the pool each "
                         f"minute."},
         order=["total", "duration", "inverted"], mrange=(4, 15)),
    dict(stem="Tickets to a school play all cost the same amount. The total cost c, in "
              "dollars, of n tickets is given by c = {m}n. Which of the following is the "
              "best interpretation of {m} in this context?",
         roles=lambda m, b: {
             "rate": f"Each ticket costs ${m}.",
             "total": f"The total cost of all the tickets is ${m}.",
             "count": f"The school sold {m} tickets.",
             "total_expr": f"The total cost of the tickets is ${m}n."},
         order=["total", "count", "total_expr"], mrange=(5, 18)),
    dict(stem="d = {m}h A cyclist rides at a constant speed on a long, flat road. The "
              "equation gives the distance d, in miles, the cyclist has ridden after h "
              "hours. What is the best interpretation of {m} in this context?",
         roles=lambda m, b: {
             "rate": f"The cyclist rides at a speed of {m} miles per hour.",
             "total": f"The cyclist rides a total of {m} miles.",
             "duration": f"The cyclist rides for {m} hours.",
             "inverted": f"The cyclist rides at a speed of 1/{m} of a mile per hour."},
         order=["total", "duration", "inverted"], mrange=(9, 22)),
    dict(stem="On a farm, each goat eats the same amount of hay every day. The equation "
              "w = {m}d gives the weight w, in pounds, of hay that one goat eats in d "
              "days. What does {m} represent in this equation?",
         roles=lambda m, b: {
             "rate": f"One goat eats {m} pounds of hay each day.",
             "total": f"One goat eats a total of {m} pounds of hay.",
             "total_expr": f"One goat eats a total of {m}d pounds of hay.",
             "duration": f"One goat eats hay for {m} days."},
         order=["total", "total_expr", "duration"], mrange=(3, 9)),
    dict(stem="Hana deposited a fixed amount into her bank account each month. The "
              "function f(t) = {b} + {m}t gives the amount, in dollars, in Hana\u2019s bank "
              "account after t monthly deposits. What is the best interpretation of {m} in "
              "this context?",
         roles=lambda m, b: {
             "rate": f"With each monthly deposit, the amount in Hana\u2019s bank account "
                     f"increased by ${m}.",
             "start_as_rate": f"Before Hana made any monthly deposits, the amount in her "
                              f"bank account was ${m}.",
             "after_one": f"After 1 monthly deposit, the amount in Hana\u2019s bank account "
                          f"was ${m}.",
             "count": f"Hana made a total of {m} monthly deposits."},
         order=["start_as_rate", "after_one", "count"], mrange=(10, 60), brange=(50, 400)),
]

EASY_SLOPE_WHY = dict(SLOPE_WHY, start_as_rate="read the rate as the starting amount",
                      after_one="read the rate as the amount after one step")


def interpret_slope_easy1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                          wrongs=None) -> Item:
    """y = mx (or b + mx) in a situation: the coefficient is the amount per one unit."""
    d = SLOPE_EASY[rng.randrange(len(SLOPE_EASY))] if ctx is None else SLOPE_EASY[ctx]
    m = q(m if m is not None else rng.randint(*d["mrange"]))
    b = q(b if b is not None else (rng.randint(*d["brange"]) if "brange" in d else 0))
    if b == m:
        raise ItemError("the rate and the constant must be told apart")
    roles = d["roles"](numtext(m), numtext(b))
    stem = d["stem"].format(m=numtext(m), b=numtext(b))
    P = {"kind": "lf_interpret_slope_easy1", "ask": "slope",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator]}
    rationale = (f"The equation multiplies the input by {numtext(m)}, so {numtext(m)} is "
                 f"the amount for each one unit of the input.")
    extra = [(k, EASY_SLOPE_WHY[k]) for k in (wrongs or d["order"])]
    return _role_item("lin.interpret_slope_easy1", "interpreting a rate of change", "easy",
                      seed, stem, P, roles, "rate", rng, extra, rationale)


# --------------------------------------------- what the starting value means

CONST_EASY = [
    dict(stem="The function f(x) = {b} − {m}x gives the estimated number of gallons of "
              "water in a rain barrel x days after a storm ended. What is the best "
              "interpretation of {b} in this context?",
         roles={
             "start": "The estimated number of gallons of water in the barrel when the "
                      "storm ended",
             "rate": "The estimated number of gallons of water used from the barrel each "
                     "day",
             "zero_time": "The estimated number of days until the barrel is empty",
             "difference": "The estimated total number of gallons of water used from the "
                           "barrel"},
         order=["rate", "zero_time", "difference"], b=(40, 80, 1), m=(3, 12, 2)),
    dict(stem="Jamal opened a savings account and deposits the same amount each week. The "
              "function f(x) = {b} + {m}x gives the amount of money, in dollars, in the "
              "account x weeks after he opened it. Which of the following is the best "
              "interpretation of {b} in this context?",
         roles={
             "start": "The amount of money, in dollars, in the account when Jamal opened "
                      "it",
             "rate": "The amount of money, in dollars, Jamal deposits each week",
             "end": "The amount of money, in dollars, in the account at the end of the "
                    "year",
             "difference": "The total amount of money, in dollars, Jamal deposits in the "
                           "first year"},
         order=["rate", "end", "difference"], b=(50, 400, 1), m=(10, 40, 1)),
    dict(stem="A tree was planted in a park. The function h(t) = {b} + {m}t gives the "
              "estimated height, in feet, of the tree t years after it was planted. What "
              "does {b} represent in this context?",
         roles={
             "start": "The estimated height, in feet, of the tree when it was planted",
             "rate": "The estimated number of feet the tree grows each year",
             "end": "The estimated height, in feet, of the tree when it is fully grown",
             "difference": "The estimated number of feet the tree grows in all"},
         order=["rate", "end", "difference"], b=(30, 90, 10), m=(8, 30, 10)),
    dict(stem="f(x) = {b} − {m}x The function f gives the estimated amount of fuel, in "
              "gallons, in a delivery truck's tank after the truck has been driven x "
              "miles. What is the best interpretation of {b} in this context?",
         roles={
             "start": "The estimated amount of fuel, in gallons, in the tank before the "
                      "truck was driven",
             "rate": "The estimated amount of fuel, in gallons, the truck uses for each "
                     "mile it is driven",
             "zero_time": "The estimated number of miles the truck can be driven before "
                          "the tank is empty",
             "end": "The estimated amount of fuel, in gallons, in the tank at the end of "
                    "the trip"},
         order=["rate", "zero_time", "end"], b=(30, 60, 1), m=(8, 20, 100)),
    dict(stem="During one winter, the function f(x) = {b} + {m}x gave the estimated "
              "thickness, in centimeters, of the ice on a pond x days after December 1. "
              "Which of the following is the best interpretation of {b} in this context?",
         roles={
             "start": "The estimated thickness, in centimeters, of the ice on December 1",
             "rate": "The estimated increase in the thickness, in centimeters, of the ice "
                     "each day",
             "end": "The estimated thickness, in centimeters, of the ice at the end of the "
                    "winter",
             "difference": "The estimated total increase in the thickness, in "
                           "centimeters, of the ice during the winter"},
         order=["rate", "end", "difference"], b=(2, 12, 1), m=(2, 9, 10)),
    dict(stem="The function f defined by f(t) = {m}t + {b} gives the estimated length, in "
              "inches, of a vine plant t months after Tavon purchased it. Which of the "
              "following is the best interpretation of {b} in this context?",
         roles=lambda b: {
             "start": f"The estimated length of the vine plant was {b} inches when Tavon "
                      f"purchased it.",
             "duration": f"Tavon will keep the vine plant for {b} months.",
             "rate_b": f"The vine plant is expected to grow {b} inches each month.",
             "maximum": f"The vine plant is expected to grow to a maximum length of {b} "
                        f"inches."},
         order=["duration", "rate_b", "maximum"], b=(3, 15, 1), m=(5, 20, 1)),
    dict(stem="f(x) = {m}x + {b} The function f gives the estimated height, in feet, of a "
              "willow tree x years after its height was first measured. Which statement is "
              "the best interpretation of {b} in this context?",
         roles=lambda b: {
             "start": f"The estimated height of the tree was {b} feet when it was first "
                      f"measured.",
             "duration": f"The tree will be measured each year for {b} years.",
             "maximum": f"The tree is estimated to grow to a maximum height of {b} feet.",
             "rate_b": f"The estimated height of the tree increased by {b} feet each year."},
         order=["duration", "maximum", "rate_b"], b=(2, 12, 1), m=(2, 9, 1)),
]

EASY_CONST_WHY = dict(CONST_WHY, duration="read the constant term as how long the model "
                                          "lasts",
                      rate_b="read the constant term as the rate of change",
                      maximum="read the constant term as the largest value")


def interpret_constant_easy1(rng: random.Random, seed: int, *, ctx=None, b=None,
                             m=None, wrongs=None) -> Item:
    """f(x) = b ± mx in a situation: b is the amount when x = 0."""
    d = CONST_EASY[rng.randrange(len(CONST_EASY))] if ctx is None else CONST_EASY[ctx]
    lo, hi, sb = d["b"]
    b = q(b) if b is not None else Q(rng.randint(lo, hi), 1 if sb == 1 else sb)
    lo, hi, sm = d["m"]
    m = q(m) if m is not None else Q(rng.randint(lo, hi), sm)
    if b == m or m <= 0:
        raise ItemError("the constant and the rate must be told apart")
    stem = d["stem"].format(b=numtext(b, "dec"), m=numtext(m, "dec"))
    roles = d["roles"](numtext(b, "dec")) if callable(d["roles"]) else dict(d["roles"])
    extra = [(k, EASY_CONST_WHY[k]) for k in (wrongs or d["order"])]
    P = {"kind": "lf_interpret_constant_easy1", "mode": "start", "ask": "start"}
    rationale = (f"At x = 0 the model gives {numtext(b, 'dec')}, which is the amount at the "
                 f"start.")
    return _role_item("lin.interpret_constant_easy1", "interpreting a constant term", "easy",
                      seed, stem, P, roles, "start", rng, extra, rationale)


# ------------------------------------------------ what a stated value says

POINT_EASY = [
    dict(stem="T(x) = {b} + {m}x The function T models the number of trees in a city park "
              "x years after {y0}. Which of the following is the best interpretation of "
              "the statement T({t}) = {v}?",
         say=lambda n, yr: f"The model predicts that the park has {n} trees in {yr}.",
         b=(150, 600), m=(5, 25)),
    dict(stem="A city keeps track of the number of electric cars registered there. The "
              "function E(t) = {b} + {m}t estimates the number of electric cars registered "
              "in the city t years after {y0}. What does E({t}) = {v} mean in this "
              "context?",
         say=lambda n, yr: f"The model estimates that {n} electric cars are registered in "
                           f"the city in {yr}.",
         b=(200, 900), m=(20, 80), y0=(2005, 2020)),
    dict(stem="The membership of a hiking club is modeled by M(t) = {b} + {m}t, where M(t) "
              "is the number of members t years after {y0}. Which of the following best "
              "describes the meaning of M({t}) = {v}?",
         say=lambda n, yr: f"The club is predicted to have {n} members in {yr}.",
         b=(40, 150), m=(3, 12)),
    dict(stem="A college estimates its enrollment with the function S(n) = {b} + {m}n, "
              "where S(n) is the number of students enrolled n years after {y0}. Which of "
              "the following is the best interpretation of S({t}) = {v}?",
         say=lambda n, yr: f"The college is estimated to have {n} students enrolled in "
                           f"{yr}.",
         b=(1200, 4000), m=(30, 120)),
]


def interpret_constant_easy2(rng: random.Random, seed: int, *, ctx=None, b=None, m=None,
                             y0=None, t=None) -> Item:
    """P(t0) = v read back as a value in a year, as official item 1.19 asks."""
    d = POINT_EASY[rng.randrange(len(POINT_EASY))] if ctx is None else POINT_EASY[ctx]
    b = q(b if b is not None else rng.randint(*d["b"]))
    m = q(m if m is not None else rng.randint(*d["m"]))
    y0 = int(y0 if y0 is not None else rng.randrange(*d.get("y0", (1960, 2000)), 5))
    t = int(t if t is not None else rng.randrange(5, 30, 5))
    v = b + m * t
    year, wrong_year = y0 + t, 2000 + t
    if year == wrong_year or t == v:
        raise ItemError("the two years must differ and the input must not be the value")
    say = d["say"]
    roles = {"value_year": say(numtext(v), year_text(year)),
             "value_wrong_year": say(numtext(v), year_text(wrong_year)),
             "input_year": say(numtext(t), year_text(year)),
             "input_wrong_year": say(numtext(t), year_text(wrong_year))}
    stem = d["stem"].format(b=numtext(b), m=numtext(m), y0=year_text(y0), t=numtext(t),
                            v=numtext(v))
    extra = [("input_year", "read the input as the value of the function"),
             ("input_wrong_year", "read the input as the value and as the year"),
             ("value_wrong_year", "read the input as the year rather than as years after "
                                  "the starting year")]
    P = {"kind": "lf_interpret_constant_easy2", "mode": "point", "ask": "value_year"}
    rationale = (f"The input counts years from {year_text(y0)}, so {numtext(t)} is the year "
                 f"{year_text(year)}, and the function's value then is {numtext(v)}.")
    return _role_item("lin.interpret_constant_easy2", "interpreting a function value", "easy",
                      seed, stem, P, roles, "value_year", rng, extra, rationale)


# ----------------------------------------------- a fee plus a rate, forward

VALUE_EASY = [
    dict(text="A bike shop charges ${b} to rent a bike plus ${m} for each hour the bike is "
              "rented. What is the total cost to rent a bike for {x} hours?",
         money=True, b=(5, 15, 1), m=(250, 600, 100, 25), x=(2, 8)),
    dict(text="A climbing gym charges a one-time membership fee of ${b} and ${m} for each "
              "visit. How much, in dollars, will a new member pay in all for the "
              "membership fee and {x} visits?",
         money=False, b=(20, 60, 1), m=(8, 20, 1, 1), x=(3, 12)),
    dict(text="A sunflower seedling is {b} centimeters (cm) tall and grows {m} cm each "
              "week. If it keeps growing at this rate, how tall, in cm, will the seedling "
              "be after {x} weeks?",
         money=False, b=(5, 20, 1), m=(2, 6, 1, 1), x=(3, 10)),
    dict(text="A class has already raised ${b} for a field trip. The class will raise ${m} "
              "more for each car it washes at a car wash. How much money, in dollars, will "
              "the class have raised in all after washing {x} cars?",
         money=False, b=(80, 300, 1), m=(5, 12, 1, 1), x=(10, 40)),
    dict(text="A swimming pool contains {b} gallons of water. Water is pumped into the pool "
              "at a rate of {m} gallons per minute. How many gallons of water will be in "
              "the pool after {x} minutes?",
         money=False, b=(10, 50, 1), bmul=100, m=(20, 60, 1, 1), x=(10, 45)),
    dict(text="On the first day of a semester, a film club has {b} members. Each day after "
              "the first day of the semester, {m} new members join the film club. If no "
              "members leave the film club, how many total members will the film club have "
              "{x} days after the first day of the semester?",
         money=False, b=(20, 120, 1), m=(3, 15, 1, 1), x=(2, 9)),
    dict(text="A bus is traveling at a constant speed along a straight portion of road. The "
              "equation d = {m}t gives the distance d, in feet from a road marker, that the "
              "bus will be t seconds after passing the marker. How many feet from the "
              "marker will the bus be {x} seconds after passing the marker?",
         money=False, b=(0, 0, 1), m=(20, 60, 1, 1), x=(2, 9)),
    dict(text="s = {b} + {m}t The equation gives the speed s, in miles per hour, of a "
              "certain car t seconds after it began to accelerate. What is the speed, in "
              "miles per hour, of the car {x} seconds after it began to accelerate?",
         money=False, b=(20, 50, 1), m=(2, 6, 1, 1), x=(3, 8)),
]


def model_value_easy1(rng: random.Random, seed: int, *, ctx=None, b=None, m=None, x=None,
                      fmt=None, wrongs=None) -> Item:
    """A starting amount plus a rate times a count, as items 1.18 and 1.28 ask."""
    d = VALUE_EASY[rng.randrange(len(VALUE_EASY))] if ctx is None else VALUE_EASY[ctx]
    lo, hi, sb = d["b"]
    b = q(b) if b is not None else Q(rng.randint(lo, hi) * d.get("bmul", 1), sb)
    if d["money"]:
        lo, hi, sm, step = d["m"]
        m = q(m) if m is not None else Q(rng.randrange(lo, hi + 1, step), sm)
    else:
        m = q(m) if m is not None else Q(rng.randint(d["m"][0], d["m"][1]))
    x = q(x if x is not None else rng.randint(*d["x"]))
    key = b + m * x
    shown = (lambda v: money(v)[1:]) if d["money"] else numtext
    stem = d["text"].format(b=shown(b), m=shown(m), x=numtext(x))
    # the parent's "steps" pool, value for value, then the slips Bluebook prints
    pool = {"one_unit": ("added a single unit's worth instead of all of them", b + m),
            "count_added": ("added the number of units instead of multiplying by the rate",
                            b + m + x),
            "subtracted": ("subtracted the total change instead of adding it", b - m * x),
            "no_start": ("left out the starting amount", m * x),
            "start": ("gave the starting amount", b),
            "count_for_rate": ("added the number of units in place of the total change",
                               b + x),
            "grouped": ("added the rate to the starting amount before multiplying",
                        (b + m) * x),
            "one_more": ("counted one more unit than the question asks for",
                         b + m * (x + 1))}
    order = wrongs or ["one_unit", "count_added", "subtracted", "no_start"]
    mistakes = [Mis(pool[k][0], ex(pool[k][1])) for k in order
                if pool[k][1] > 0 and pool[k][1] != key]
    P = {"kind": "lf_model_value_easy1", "direction": "forward",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator],
         "x": [x.numerator, x.denominator], "approx": False, "money": False}
    rationale = (f"{shown(b)} + {shown(m)} × {numtext(x)} = {shown(key)}.")
    keyx = ex(key)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return Item("lin.model_value_easy1", "evaluating a linear model", "easy", seed, stem,
                    "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, mistakes))
    P["money"] = d["money"]
    if d["money"]:
        P["places"] = 2
    choices, latex, reasons, letter = choose(keyx, mistakes, rng,
                                             fmt_value=money if d["money"] else None,
                                             signed=False, fillers="shift", named_only=True)
    return Item("lin.model_value_easy1", "evaluating a linear model", "easy", seed, stem,
                "mcq", keyx, letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------- a fee plus a rate, backwards

INVERSE_EASY = [
    dict(text="C = {b} + {m}h The equation gives the total cost C, in dollars, to rent a "
              "kayak for h hours, where {b} is a one-time safety fee. Mia paid ${total} to "
              "rent a kayak. For how many hours did she rent it?",
         b=(10, 30), m=(12, 25), x=(2, 8)),
    dict(text="An electrician charges a service fee of ${b} plus ${m} for each hour of "
              "work. The total charge for one job was ${total}. How many hours did the "
              "electrician work on this job?",
         b=(50, 120), m=(45, 95), x=(2, 9)),
    dict(text="Kai has ${b} in a savings account and plans to add ${m} at the end of each "
              "week. The equation S = {b} + {m}w gives the amount S, in dollars, in the "
              "account after w weeks. After how many weeks will Kai have ${total} in the "
              "account?",
         b=(40, 300), m=(10, 35), x=(3, 12)),
    dict(text="A bean plant was {b} centimeters (cm) tall at the start of an experiment "
              "and grew {m} cm each day. The equation h = {b} + {m}d gives its height h, "
              "in cm, d days after the start. After how many days was the plant {total} cm "
              "tall?",
         b=(4, 15), m=(2, 5), x=(3, 12)),
    dict(text="f(x) = {b} + {m}x The function f represents the total cost, in dollars, of "
              "attending an arcade when x games are played. How many games can be played for "
              "a total cost of ${total}?",
         b=(5, 25), m=(2, 6), x=(4, 15)),
]


def model_value_easy2(rng: random.Random, seed: int, *, ctx=None, b=None, m=None, x=None,
                      fmt=None) -> Item:
    """A total read back to the count that produced it, as item 1.10 asks."""
    d = INVERSE_EASY[rng.randrange(len(INVERSE_EASY))] if ctx is None else INVERSE_EASY[ctx]
    b = q(b if b is not None else rng.randint(*d["b"]))
    m = q(m if m is not None else rng.randint(*d["m"]))
    x = q(x if x is not None else rng.randint(*d["x"]))
    if b == m:
        raise ItemError("the fixed amount and the rate must differ")
    total = b + m * x
    stem = d["text"].format(b=numtext(b), m=numtext(m), total=numtext(total))
    key = x
    # the parent's inverse pool, value for value
    mistakes = [Mis("divided the whole total by the rate without first removing the fixed "
                    "amount", q(round(total / m))),
                Mis("halved the remaining amount before dividing", (total - b) / (2 * m)),
                Mis("subtracted the rate instead of dividing by it", total - b - m),
                Mis("divided the fixed amount by the rate instead", q(round(b / m)))]
    spr = [Mis(mistakes[0].reason, total / m)] + mistakes[1:3] + [
        Mis(mistakes[3].reason, b / m)]
    mistakes = [Mis(r.reason, ex(r.value)) for r in mistakes if r.value > 0]
    spr = [Mis(r.reason, ex(r.value)) for r in spr if r.value > 0]
    P = {"kind": "lf_model_value_easy2", "direction": "inverse",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator],
         "x": [x.numerator, x.denominator], "approx": False, "money": False}
    rationale = (f"{numtext(total)} − {numtext(b)} = {numtext(total - b)}, and "
                 f"{numtext(total - b)} ÷ {numtext(m)} = {numtext(key)}.")
    keyx = ex(key)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return Item("lin.model_value_easy2", "solving a linear model for its input", "easy",
                    seed, stem, "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, spr))
    choices, latex, reasons, letter = choose(keyx, mistakes, rng, signed=False,
                                             fillers="shift", named_only=True)
    return Item("lin.model_value_easy2", "solving a linear model for its input", "easy",
                seed, stem, "mcq", keyx, letter, rationale, choices, reasons, latex,
                params=P)
