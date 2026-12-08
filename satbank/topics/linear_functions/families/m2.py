"""Wave m2: wording siblings for the m1 word problems, and medium depth.

Nothing here edits or calls an existing template, and no pool or context list
of an existing template is shared or extended: every situation list below is
this module's own. The parents' output at every old seed is untouched.

Wording siblings (same mathematics, same named wrong answers, same tier):

  lin.fee_and_rate_alt1        a fee plus a rate, as an equation         easy
  lin.tiered_from_total_alt1   a block fee, the rate from one total      hard
  lin.shift_constant_alt1      a in s(x - a) + y1 from two readings      hard

Medium depth (the official medium items show each skill at that tier):

  lin.x_intercept_med1          the x-intercept from slope and intercept  (2.28)
  lin.from_table_med1           y = kx from a table of decimal readings  (2.27)
  lin.context_two_points_med1   the model from two dated readings        (2.18, 2.11)
  lin.model_change              how much a model changes between inputs  (2.6, 2.16)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ...linear_functions.common import (MINUS, choose, coef_text, dec, ex, lin_text,
                                        numtext, q, year_text)
from .define import _text_item, pair, sig
from .printed import _frac, _numeric, _pick

__all__ = ["fee_and_rate_alt1", "tiered_from_total_alt1", "shift_constant_alt1",
           "x_intercept_med1", "from_table_med1", "context_two_points_med1",
           "model_change"]

WORD = {2: "two", 3: "three", 4: "four"}


# ======================================= a fee plus a rate, retold (easy)
#
# The rate is always printed as "$m per ..." or "$m for each ...", and the fee
# never is, which is how the option reader tells the two apart.

FEE_ALT = [
    dict(text="A climbing gym charges new members a one-time sign-up fee of ${b} and "
              "${m} per month. Which equation gives the total amount A, in dollars, that a "
              "new member pays for the first n months of membership?",
         lhs="A", var="n", mrange=(35, 90), brange=(25, 99)),
    dict(text="For a class field trip, a bus company charges ${b} to provide the bus, and "
              "a science museum charges ${m} for each student. Which equation represents "
              "the total cost C, in dollars, of the trip for s students?",
         lhs="C", var="s", mrange=(8, 25), brange=(150, 400)),
    dict(text="A plumber charges a service call fee of ${b} plus ${m} per hour of work. "
              "Which equation gives the total charge T, in dollars, for a repair that "
              "takes h hours?",
         lhs="T", var="h", mrange=(60, 120), brange=(40, 150)),
    dict(text="A farm supply store rents out a garden tiller for ${m} per day. The store "
              "also charges ${b} to deliver the tiller, and this charge is paid only once. "
              "Which equation represents the total cost c, in dollars, of renting the "
              "tiller for d days, including delivery?",
         lhs="c", var="d", mrange=(25, 70), brange=(15, 60)),
    dict(text="At a physical therapy clinic, a new patient pays ${b} for a first "
              "evaluation and then ${m} for each therapy session. Which equation gives the "
              "total amount P, in dollars, that a new patient pays for the evaluation and "
              "x sessions?",
         lhs="P", var="x", mrange=(40, 110), brange=(80, 200)),
    dict(text="Students in a pottery class pay ${m} for each class they attend plus a "
              "materials fee of ${b} that is charged once. If a student attends k classes, "
              "which equation gives the student's total cost y, in dollars?",
         lhs="y", var="k", mrange=(15, 40), brange=(20, 60)),
    dict(text="Renting the hall at a community center costs ${m} per hour, and a cleaning "
              "fee of ${b} is added to every rental. Which equation represents the cost C, "
              "in dollars, of renting the hall for t hours?",
         lhs="C", var="t", mrange=(40, 150), brange=(50, 200)),
    dict(text="To host a website, a company charges ${m} per month after a one-time setup "
              "fee of ${b}. Which function f gives the total cost f(x), in dollars, of "
              "hosting a website for x months?",
         lhs="f(x)", var="x", mrange=(8, 30), brange=(25, 100)),
]


def fee_and_rate_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                      wrongs=None) -> Item:
    """A rate per unit plus a one-time fee, written as an equation."""
    d = FEE_ALT[rng.randrange(len(FEE_ALT))] if ctx is None else FEE_ALT[ctx]
    m = q(m if m is not None else rng.randint(*d["mrange"]))
    b = q(b if b is not None else rng.randint(*d["brange"]))
    if m == b:
        raise ItemError("the rate and the fee must differ")
    lhs, v = d["lhs"], d["var"]
    stem = d["text"].format(m=numtext(m), b=numtext(b))
    key = f"{lhs} = {lin_text(m, b, v)}"
    pool = {"factored": Mis("multiplied the fee by the rate as well",
                            pair(f"{lhs} = {numtext(m)}({lin_text(1, b, v)})", m, m * b)),
            "swapped_factored": Mis("swapped the rate and the fee and multiplied both",
                                    pair(f"{lhs} = {numtext(b)}({lin_text(1, m, v)})",
                                         b, b * m)),
            "swapped": Mis("swapped the rate and the fee",
                           pair(f"{lhs} = {lin_text(b, m, v)}", b, m)),
            "minus": Mis("subtracted the fee instead of adding it",
                         pair(f"{lhs} = {lin_text(m, -b, v)}", m, -b))}
    P = {"kind": "lf_fee_and_rate_alt1", "m": _frac(m), "b": _frac(b)}
    rationale = f"The rate multiplies the number of units and the fee is added once: {key}."
    return _text_item("lin.fee_and_rate_alt1", "a linear model from a description", "easy",
                      seed, stem, key, sig(m, b),
                      _pick(pool, wrongs, ["factored", "swapped_factored", "swapped",
                                           "minus"]), rng, P, rationale)


# =========================== a block fee and the rate from one total, retold (hard)
#
# Every frame prints the block fee as the first dollar amount and the total as
# the second, the block length as a word ("first two hours") and the stated
# length as digits, and ends "where x ≥ k".

TOTAL_ALT = [
    dict(text="An ice rink charges a hockey club ${F} for the first {kw} hours of ice time "
              "and a fixed rate for each hour after that. Last month the club rented {n} "
              "hours of ice time for a total of ${T}. Which function f gives the club's "
              "cost, in dollars, for x hours of ice time, where x ≥ {k}?",
         F=(200, 500, 10), r=(80, 180, 5), unit="hour"),
    dict(text="A crane rental company bills ${F} for the first {kw} days of a rental, and "
              "each additional day is billed at the same daily rate. A builder who kept a "
              "crane for {n} days paid ${T}. Which function f gives the cost, in dollars, "
              "of keeping the crane for x days, where x ≥ {k}?",
         F=(1500, 4000, 100), r=(300, 900, 50), unit="day"),
    dict(text="A photographer's wedding package costs ${F} and covers the first {kw} hours "
              "of an event. Every hour beyond that costs the same additional amount. A "
              "couple booked the photographer for {n} hours and paid ${T} in all. Which "
              "function f gives the cost, in dollars, of booking the photographer for x "
              "hours, where x ≥ {k}?",
         F=(800, 2000, 50), r=(100, 300, 25), unit="hour"),
    dict(text="A tutoring center charges ${F} for a student's first {kw} sessions and a set "
              "fee for each session after those. One family paid ${T} for {n} sessions. "
              "Which function f gives the total charge, in dollars, for x sessions, where "
              "x ≥ {k}?",
         F=(120, 300, 10), r=(25, 70, 5), unit="session"),
    dict(text="To harvest a field, a crew charges a farmer ${F} for the first {kw} hours of "
              "work and then a constant amount for every additional hour. For a harvest "
              "that took {n} hours, the crew charged ${T}. Which function f gives the "
              "crew's charge, in dollars, for x hours of work, where x ≥ {k}?",
         F=(300, 800, 20), r=(60, 150, 5), unit="hour"),
    dict(text="For a school trip, a charter bus company charges ${F} for the first {kw} "
              "hours and an hourly rate for each hour after that. The school's trip lasted "
              "{n} hours and cost ${T}. Which function f gives the cost, in dollars, of a "
              "trip that lasts x hours, where x ≥ {k}?",
         F=(400, 900, 25), r=(60, 140, 5), unit="hour"),
]


def tiered_from_total_alt1(rng: random.Random, seed: int, *, ctx=None, F=None, k=None,
                           n=None, r=None, wrongs=None) -> Item:
    """A fee for the first k units, an unknown rate after that, and one total."""
    d = TOTAL_ALT[rng.randrange(len(TOTAL_ALT))] if ctx is None else TOTAL_ALT[ctx]
    k = int(k if k is not None else rng.choice([2, 3]))
    F = q(F if F is not None else rng.randrange(d["F"][0], d["F"][1] + 1, d["F"][2]))
    r = q(r if r is not None else rng.randrange(d["r"][0], d["r"][1] + 1, d["r"][2]))
    n = int(n if n is not None else rng.randint(k + 2, k + 6))
    T = F + r * (n - k)
    const = F - r * k
    if const <= 0:
        raise ItemError("the fixed part of the model must stay positive")
    avg = T / n
    if avg.denominator != 1:
        raise ItemError("the average-rate slip should print as a whole-dollar rate")
    stem = d["text"].format(F=numtext(F), kw=WORD[k], k=k, n=n, T=numtext(T))

    def L(mm, bb):
        return pair(f"f(x) = {lin_text(mm, bb)}", mm, bb)
    u = d["unit"]
    pool = {"fee_const": Mis(f"used the fee for the first {u}s as the constant term",
                             L(r, F)),
            "average": Mis(f"charged every {u} at the average rate", L(avg, 0)),
            "average_fee": Mis(f"used the average rate and added the fee for the first "
                               f"{u}s", L(avg, F)),
            "no_const": Mis("left out the fixed part of the cost", L(r, 0))}
    P = {"kind": "lf_tiered_from_total_alt1", "F": _frac(F), "k": k, "n": n,
         "T": _frac(T)}
    rationale = (f"The {n} {MINUS} {k} = {n - k} extra {u}s cost {numtext(T)} {MINUS} "
                 f"{numtext(F)} = {numtext(T - F)}, so the rate is {numtext(r)} and "
                 f"f(x) = {numtext(F)} + {numtext(r)}(x {MINUS} {k}) = {lin_text(r, const)}.")
    return _text_item("lin.tiered_from_total_alt1", "a two-part cost model from a total",
                      "hard", seed, stem, f"f(x) = {lin_text(r, const)}", sig(r, const),
                      _pick(pool, wrongs, ["fee_const", "average", "average_fee",
                                           "no_const"]), rng, P, rationale)


# ============================= a in s(x - a) + y1 from two readings, retold (hard)

SHIFT_ALT = [
    dict(text="An agronomist uses the linear function f to predict the yield of a "
              "cornfield, in bushels per acre, from the rainfall during the growing season, "
              "for 10 to 40 inches of rainfall. The function predicts a yield of {y1} "
              "bushels per acre for {x1} inches of rainfall and {y2} bushels per acre for "
              "{x2} inches. If f(x) = {s}(x − a) + {y1}, where x is the rainfall, in "
              "inches, and a is a constant, what is the value of a?",
         mul=(3, 8), x1=(11, 30), dx=(2, 10), y1=(90, 160), top=40),
    dict(text="During a treadmill test, a runner's heart rate, in beats per minute, is "
              "modeled by the linear function h of the treadmill speed, for speeds from 4 "
              "to 12 miles per hour. The model gives a heart rate of {y1} beats per minute "
              "at {x1} miles per hour and {y2} beats per minute at {x2} miles per hour. "
              "The function can be written as h(x) = {s}(x − a) + {y1}, where x is the "
              "speed, in miles per hour, and a is a constant. What is the value of a?",
         mul=(6, 12), x1=(4, 8), dx=(1, 4), y1=(105, 150), top=12),
    dict(text="A bakery predicts its weekly profit, in dollars, with the linear function "
              "P, where P(x) is the profit for a week in which it sells x loaves of bread, "
              "for 100 to 1,500 loaves. The function predicts a profit of ${y1} for {x1} "
              "loaves and ${y2} for {x2} loaves. If P(x) = {s}(x − a) + {y1}, where a is a "
              "constant, what is the value of a?",
         mul=(2, 4), x1=(150, 900), dx=(50, 400), y1=(100, 1500), top=1500,
         below_revenue=True),
    dict(text="An engineer models the temperature, in degrees Celsius (°C), of an electric "
              "motor as a linear function T of the number of minutes x the motor has been "
              "running, for 10 to 90 minutes. The model gives a temperature of {y1}°C "
              "after {x1} minutes and {y2}°C after {x2} minutes. When the model is written "
              "as T(x) = {s}(x − a) + {y1}, where a is a constant, what is the value of a?",
         inv=(2, 5), x1=(10, 45), dy=(4, 15), y1=(30, 60), top=90),
    dict(text="For masses from 50 to 900 grams, the length, in millimeters, of a hanging "
              "spring is a linear function g of the mass x, in grams, attached to it. The "
              "spring is {y1} millimeters long with a {x1}-gram mass attached and {y2} "
              "millimeters long with a {x2}-gram mass attached. The equation "
              "g(x) = {s}(x − a) + {y1} defines g, where a is a constant. What is the "
              "value of a?",
         inv=(4, 10), x1=(50, 400), dy=(10, 50), y1=(100, 200), top=900),
    dict(text="In a chemistry lab, the volume of a gas sample, in milliliters, is modeled "
              "by a linear function V of its temperature x, in kelvins, for temperatures "
              "from 250 to 400 kelvins. The model predicts a volume of {y1} milliliters at "
              "{x1} kelvins and {y2} milliliters at {x2} kelvins. If "
              "V(x) = {s}(x − a) + {y1}, where a is a constant, what is the value of a?",
         inv=(2, 3), x1=(260, 340), dy=(5, 25), y1=(120, 200), top=400),
]


def shift_constant_alt1(rng: random.Random, seed: int, *, ctx=None, x1=None, x2=None,
                        y1=None, s=None, fmt="spr") -> Item:
    """f(x) = s(x - a) + y1 through two stated readings: a is the first reading's input."""
    d = SHIFT_ALT[rng.randrange(len(SHIFT_ALT))] if ctx is None else SHIFT_ALT[ctx]
    if s is not None:
        s = q(s)
    elif "inv" in d:
        s = Q(1, rng.randint(*d["inv"]))
    else:
        s = q(rng.randint(*d["mul"]))
    x1 = q(x1 if x1 is not None else rng.randint(*d["x1"]))
    y1 = q(y1 if y1 is not None else rng.randint(*d["y1"]))
    if x2 is None:
        if "dy" in d:
            x2 = x1 + rng.randint(*d["dy"]) / s
        else:
            x2 = x1 + rng.randint(*d["dx"])
    x2 = q(x2)
    y2 = y1 + s * (x2 - x1)
    if x2 > d["top"] or y2.denominator != 1 or x2.denominator != 1:
        raise ItemError("the second reading must be a whole number inside the range")
    if d.get("below_revenue") and y1 >= s * x1:
        raise ItemError("a profit cannot exceed what the loaves sell for")
    s_text = (f"(1/{s.denominator})" if s.numerator == 1 and s.denominator != 1
              else numtext(s))
    stem = d["text"].format(x1=numtext(x1), x2=numtext(x2), y1=numtext(y1),
                            y2=numtext(y2), s=s_text)
    mistakes = [Mis("used the input from the second reading", x2),
                Mis("gave the constant term instead of the input", y1),
                Mis("left out the constant term when solving", x1 - y1 / s),
                Mis("multiplied by the scale instead of dividing by it", x1 - s * y1)]
    P = {"kind": "lf_shift_constant_alt1", "s": _frac(s), "x1": _frac(x1),
         "y1": _frac(y1), "x2": _frac(x2), "y2": _frac(y2)}
    rationale = (f"At x = {numtext(x1)} the function equals {numtext(y1)}, so "
                 f"{s_text}({numtext(x1)} {MINUS} a) = 0 and a = {numtext(x1)}.")
    return _numeric("lin.shift_constant_alt1", "a constant in a point-slope rule", "hard",
                    seed, stem, x1, mistakes, rng, P, rationale, fmt)


# ============================== the x-intercept from slope and intercept (medium)
#
# Official 2.28 (medium) asks for the x-coordinate of the x-intercept of a line
# given its slope and y-intercept; the parent mixes that with two hard routes.

def _xpt(x, y):
    x, y = q(x), q(y)
    return (f"({numtext(x)}, {numtext(y)})",
            [x.numerator, x.denominator, y.numerator, y.denominator])


def x_intercept_med1(rng: random.Random, seed: int, *, m=None, b=None, frame=None,
                     name=None) -> Item:
    """Where a line given by its slope and y-intercept meets the x-axis."""
    frame = frame or rng.choice(["line_spr", "rule_spr", "line_mcq", "rule_mcq"])
    name = name or rng.choice(["f", "g", "h", "p"])
    m = q(m if m is not None else rng.choice([rng.randint(2, 12), rng.randint(-12, -2)]))
    if b is None:
        if frame.endswith("mcq"):
            x0 = rng.choice([rng.randint(-15, -1), rng.randint(1, 15)])
            b = -m * x0
        else:
            b = rng.choice([rng.randint(-90, -2), rng.randint(2, 90)])
    b = q(b)
    if m == 0 or b == 0:
        raise ItemError("the line must cross both axes away from the origin")
    key = -b / m
    if key.denominator > 4 or abs(b) > 150:
        raise ItemError("the intercept should be a friendly number")
    rule = lin_text(m, b)
    if frame == "line_spr":
        stem = (f"Line p in the xy-plane has a slope of {numtext(m)} and crosses the "
                f"y-axis at (0, {numtext(b)}). At what x-coordinate does line p cross the "
                f"x-axis?")
    elif frame == "rule_spr":
        stem = (f"The function {name} is defined by {name}(x) = {rule}. The graph of "
                f"y = {name}(x) in the xy-plane crosses the x-axis at the point (r, 0). "
                f"What is the value of r?")
    elif frame == "line_mcq":
        stem = (f"For the linear function {name}, the graph of y = {name}(x) in the "
                f"xy-plane has a slope of {numtext(m)} and a y-intercept at "
                f"(0, {numtext(b)}). Which point is the x-intercept of the graph?")
    else:
        stem = (f"The graph of {name}(x) = {rule} is a line in the xy-plane. At which "
                f"point does this line cross the x-axis?")
    P = {"kind": "lf_x_intercept_med1", "given": "slope_intercept",
         "m": [m.numerator, m.denominator], "b": [b.numerator, b.denominator]}
    rationale = f"Setting {rule} equal to 0 gives x = {numtext(key)}."
    keyx = ex(key)
    if frame.endswith("spr"):
        return Item("lin.x_intercept_med1", "the x-intercept of a line", "medium", seed,
                    stem, "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, [
                        Mis("gave the y-intercept as the x-intercept", ex(b)),
                        Mis("gave the slope as the x-intercept", ex(m)),
                        Mis("divided without changing the sign", ex(b / m))]))
    if key.denominator != 1:
        raise ItemError("every option must be a lattice point")
    P["as_point"] = True
    rest = [Mis("gave the y-intercept instead of the x-intercept", _xpt(0, b)),
            Mis("gave the y-intercept's value as the x-coordinate", _xpt(b, 0)),
            Mis("swapped the coordinates of the x-intercept", _xpt(0, key)),
            Mis("gave the slope as the x-coordinate", _xpt(m, 0))]
    rng.shuffle(rest)
    wrong = [Mis("divided without changing the sign", _xpt(b / m, 0))] + rest
    return _text_item("lin.x_intercept_med1", "the x-intercept of a line", "medium", seed,
                      stem, _xpt(key, 0)[0], _xpt(key, 0)[1], wrong, rng, P, rationale)


# ========================= y = kx from a table of decimal readings (medium)
#
# Official 2.27 (medium): the inputs are decimals, so the constant comes from a
# division, and the printed slips are the inverted ratio and the ratio taken
# with the decimal point ignored. Every input prints exactly `places` decimal
# places, so "ignored the decimal point" is one consistent wrong ratio.

TABLE_MED = [
    dict(text="A cyclist rides at a steady pace. The table shows the time t, in minutes, "
              "that the cyclist takes to ride each of three distances d, in kilometers. "
              "Which equation could represent the linear relationship between t and d?",
         labels=["Distance (kilometers)", "Time (minutes)"], var="d", dep="t",
         ks=[2, 4, 5], den=10, j=(11, 160)),
    dict(text="At a deli, the price of sliced cheese is proportional to its weight. The "
              "table gives the price p, in dollars, of three orders of cheese with weight "
              "w, in pounds. Which equation represents the relationship between p and w?",
         labels=["Weight (pounds)", "Price (dollars)"], var="w", dep="p",
         ks=[8, 12, 16, 20, 24], den=100, j=(15, 300)),
    dict(text="The mass of a copper wire is proportional to its length. The table shows "
              "the mass w, in grams, of three pieces of the same wire with lengths of s "
              "meters. Which equation could relate w and s?",
         labels=["Length (meters)", "Mass (grams)"], var="s", dep="w",
         ks=[4, 5, 20, 25], den=100, j=(12, 250)),
    dict(text="A farmer sprays liquid fertilizer on several fields at the same rate. The "
              "table lists the area a, in acres, of each field and the amount g, in "
              "gallons, of fertilizer used on it. Which equation represents the linear "
              "relationship between g and a?",
         labels=["Area (acres)", "Fertilizer (gallons)"], var="a", dep="g",
         ks=[15, 20, 25, 30, 35, 40], den=10, j=(2, 60)),
    dict(text="A pump fills a storage tank with water at a constant rate. The table shows "
              "the volume v, in liters, of water pumped into the tank h hours after the "
              "pump was turned on. Which equation could represent this relationship?",
         labels=["Time (hours)", "Volume (liters)"], var="h", dep="v",
         ks=[120, 160, 200, 240, 300], den=100, j=(25, 375), jstep=25),
]


def from_table_med1(rng: random.Random, seed: int, *, ctx=None, m=None, js=None) -> Item:
    """Three decimal readings of a proportional relationship; the equation."""
    d = TABLE_MED[rng.randrange(len(TABLE_MED))] if ctx is None else TABLE_MED[ctx]
    m = q(m if m is not None else rng.choice(d["ks"]))
    den = d["den"]
    if js is None:
        cands = [j for j in range(d["j"][0], d["j"][1] + 1, d.get("jstep", 1))
                 if j % 10 and (m * j) % den == 0]
        if len(cands) < 3:
            raise ItemError("too few readings print to the table's precision")
        js = sorted(rng.sample(cands, 3))
    xs = [Q(j, den) for j in js]
    ys = [m * x for x in xs]
    if any(y.denominator != 1 for y in ys):
        raise ItemError("the readings must be whole numbers")
    var, dep = d["var"], d["dep"]
    table = [list(d["labels"])] + [[dec(x), numtext(y)] for x, y in zip(xs, ys)]
    dy = ys[1] - ys[0]
    slip = m / den

    def T(v):
        return pair(f"{dep} = {coef_text(v, var)}", v, 0)
    pool = {"decimal": Mis("ignored the decimal point in the inputs", T(slip)),
            "decimal_inv": Mis("ignored the decimal point in the inputs and inverted the "
                               "ratio", T(1 / slip)),
            "first_output": Mis("used the first output as the constant of "
                                "proportionality", T(ys[0])),
            "change": Mis("used the change in the outputs as the constant of "
                          "proportionality", T(dy))}
    pool["inverted"] = Mis("inverted the constant of proportionality", T(1 / m))
    key = f"{dep} = {coef_text(m, var)}"
    # the key must not be the only option of its shape (a whole coefficient among
    # three fractions), so one wrong answer of the key's own shape goes first
    order = sorted(pool)
    rng.shuffle(order)
    alike = [k for k in order if ("/" in pool[k].value[0]) == ("/" in key)
             and pool[k].value[1] != sig(m, 0)]
    if not alike:
        raise ItemError("no named wrong answer shares the key's shape")
    first = rng.choice(alike)
    wrong = [pool[first]] + [pool[k] for k in order if k != first]
    P = {"kind": "lf_from_table_med1", "mode": "proportional",
         "xs": [_frac(v) for v in xs], "ys": [_frac(v) for v in ys]}
    rationale = (f"Each output divided by its input is {numtext(m)}, for example "
                 f"{numtext(ys[0])} ÷ {dec(xs[0])} = {numtext(m)}, so {key}.")
    return _text_item("lin.from_table_med1", "a line from a table", "medium", seed, d["text"],
                      key, sig(m, 0), wrong, rng, P, rationale, table=table)


# ========================= the model from two dated readings (medium)
#
# Official 2.18 (medium): two readings, the first at the reference year, and a
# whole number of years between them, so the rate is one division. Every
# sentence form reads "<v1> <unit> in <y1> and <v2> <unit> in <y2>".

MODEL_MED = [
    dict(text="The table shows the number of students enrolled at a community college in "
              "{y1} and in {y2}. If the enrollment changed at a constant rate, which "
              "function E models the enrollment t years after {y1}?",
         table=("Year", "Enrollment"), lhs="E(t)", order="var_second",
         years=(2000, 2012), gaps=[5, 10], v1=(3000, 9000),
         rates=[v for v in range(-90, 125, 5) if abs(v) >= 20]),
    dict(text="A national forest covered {v1} square kilometers in {y1} and {v2} square "
              "kilometers in {y2}. Assuming the area changed at a constant rate, which "
              "function f models the area, in square kilometers, of the forest t years "
              "after {y1}?",
         lhs="f(t)", order="var_first", years=(1990, 2004), gaps=[10, 20],
         v1=(1000, 3000), rates=list(range(-15, -1))),
    dict(text="A glacier was {v1} kilometers long in {y1} and {v2} kilometers long in "
              "{y2}. If the length decreased at a constant rate, which function L models "
              "the length of the glacier, in kilometers, t years after {y1}?",
         lhs="L(t)", order="var_second", years=(1980, 2000), gaps=[10, 20],
         v1=(50, 120), vscale=10, rates=[Q(-k, 100) for k in range(2, 9)]),
    dict(text="The table gives the number of farms in a county in two different years. "
              "Assuming the number of farms decreased at a constant rate, which function F "
              "models the number of farms in the county t years after {y1}?",
         table=("Year", "Number of farms"), lhs="F(t)", order="var_second",
         years=(1995, 2010), gaps=[4, 5, 8, 10], v1=(800, 2000),
         rates=list(range(-30, -4))),
    dict(text="At a mountain observatory, the concentration of carbon dioxide in the air "
              "was {v1} parts per million in {y1} and {v2} parts per million in {y2}. If "
              "the concentration increased at a constant rate, which function C models "
              "the concentration, in parts per million, t years after {y1}?",
         lhs="C(t)", order="var_second", years=(1985, 2008), gaps=[5, 10],
         v1=(345, 385), rates=[Q(3, 2), Q(9, 5), Q(2), Q(11, 5), Q(12, 5), Q(5, 2)]),
    dict(text="The table shows the average attendance per game for a minor league baseball "
              "team in two seasons. If the average attendance increased at a constant "
              "rate, which function A models the average attendance t years after {y1}?",
         table=("Year", "Average attendance"), lhs="A(t)", order="var_first",
         years=(2004, 2016), gaps=[4, 5, 6, 8], v1=(2500, 5000),
         rates=list(range(40, 260, 10))),
]


def context_two_points_med1(rng: random.Random, seed: int, *, ctx=None, x1=None, gap=None,
                            y1=None, rate=None) -> Item:
    """Two dated readings; the linear model in years after the first."""
    d = MODEL_MED[rng.randrange(len(MODEL_MED))] if ctx is None else MODEL_MED[ctx]
    x1 = int(x1 if x1 is not None else rng.randint(*d["years"]))
    gap = int(gap if gap is not None else rng.choice(d["gaps"]))
    x2 = x1 + gap
    y1 = q(y1) if y1 is not None else Q(rng.randint(*d["v1"]), d.get("vscale", 1))
    m = q(rate if rate is not None else rng.choice(d["rates"]))
    y2 = y1 + m * gap
    if m == 0 or y2 <= 0:
        raise ItemError("the two readings must differ and stay positive")
    lhs, order, var = d["lhs"], d["order"], "t"
    key = f"{lhs} = {lin_text(m, y1, var, 'dec', None, order)}"

    def T(mm, bb):
        return pair(f"{lhs} = {lin_text(mm, bb, var, 'dec', None, order)}", mm, bb)

    def shifted(c):
        c = q(c)
        body = (f"{numtext(y1, 'dec')} {'+' if c > 0 else MINUS} "
                f"{numtext(abs(c), 'dec')}({var} {MINUS} {year_text(x1)})")
        return pair(f"{lhs} = {body}", c, y1 - c * x1)
    pool = [Mis("did not divide the change by the number of years", T(m * gap, y1)),
            Mis("changed the sign of the rate of change", T(-m, y1)),
            Mis("used the later reading as the starting amount", T(m, y2)),
            Mis("used the year itself as the input", shifted(m)),
            Mis("used the year itself as the input and did not divide the change",
                shifted(m * gap))]
    rng.shuffle(pool)
    table = None
    if d.get("table"):
        table = [list(d["table"]), [year_text(x1), numtext(y1, "dec")],
                 [year_text(x2), numtext(y2, "dec")]]
    stem = d["text"].format(y1=year_text(x1), y2=year_text(x2), v1=numtext(y1, "dec"),
                            v2=numtext(y2, "dec"))
    P = {"kind": "lf_two_points_ctx_med1", "ask": "model", "x1": x1, "x2": x2,
         "y1": _frac(y1), "y2": _frac(y2)}
    rationale = (f"The amount changes by {numtext(y2 - y1, 'dec')} over {gap} years, a rate "
                 f"of {numtext(m, 'dec')} per year, starting from {numtext(y1, 'dec')} in "
                 f"{year_text(x1)}, so {key}.")
    return _text_item("lin.context_two_points_med1", "a linear model from two readings",
                      "medium", seed, stem, key, sig(m, y1), pool, rng, P, rationale,
                      table=table)


# ======================= how much a model changes between two inputs (medium)
#
# Official 2.6 (medium) asks for f(9) - f(1); here the rule models a situation,
# so the item is that subtraction plus the translation from words. The
# question is always the last sentence, and its only numbers are the larger
# input and then the smaller one.

CHANGE_CTX = [
    dict(text="A biologist uses the function h(x) = {rule} to estimate the height, in "
              "centimeters, of a sunflower x days after it sprouts, for 10 ≤ x ≤ 60. "
              "According to the model, how many centimeters taller is the sunflower {x2} "
              "days after it sprouts than {x1} days after it sprouts?",
         var="x", ms=[Q(4, 5), Q(6, 5), Q(3, 2), Q(2), Q(5, 2), Q(3)], b=(4, 20),
         xs=(10, 60, 1)),
    dict(text="The function C(x) = {rule} gives the cost, in dollars, for a print shop to "
              "make x posters. According to the function, how much more does it cost, in "
              "dollars, to make {x2} posters than to make {x1} posters?",
         var="x", ms=list(range(3, 19)), b=(150, 400), xs=(20, 200, 10)),
    dict(text="A train leaves a station, and d(t) = {rule} gives its distance, in miles, "
              "from a city t hours after it leaves. According to the model, how many miles "
              "farther from the city is the train {x2} hours after it leaves than {x1} "
              "hours after it leaves?",
         var="t", ms=list(range(45, 85, 5)), b=(10, 60), xs=(2, 9, 1)),
    dict(text="The equation w = {rule} estimates the weight w, in pounds, of a puppy x "
              "weeks after it is born, for 2 ≤ x ≤ 20. Based on the estimate, how many more "
              "pounds does the puppy weigh at {x2} weeks than at {x1} weeks?",
         var="x", ms=[Q(3, 2), Q(2), Q(5, 2), Q(3), Q(7, 2)], b=(2, 9), xs=(2, 20, 1)),
    dict(text="An orchard manager uses the function n(x) = {rule} to estimate the number "
              "of bushels of apples a crew of x workers picks in a day, for 5 ≤ x ≤ 30. "
              "According to the estimate, how many more bushels does a crew of {x2} "
              "workers pick than a crew of {x1} workers?",
         var="x", ms=list(range(30, 65, 5)), b=(20, 150), xs=(5, 30, 1)),
    dict(text="The function P(x) = {rule} models the air pressure, in pounds per square "
              "inch, inside a car tire when the outside temperature is x degrees "
              "Fahrenheit (°F), for 20 ≤ x ≤ 100. According to the model, how much "
              "greater, in pounds per square inch, is the pressure at {x2}°F than at "
              "{x1}°F?",
         var="x", ms=[Q(1, 10)], b=(24, 34), xs=(20, 100, 5)),
    dict(text="The function f(x) = {rule} gives the number of books a town library expects "
              "to own x months from now. According to the function, how many more books "
              "will the library own {x2} months from now than {x1} months from now?",
         var="x", ms=list(range(20, 61)), b=(1200, 5000), xs=(2, 36, 1)),
    dict(text="During a basketball season, the function p(x) = {rule} models the total "
              "number of career points a player has scored after she plays x games of the "
              "season. Based on the model, how many more career points will she have after "
              "{x2} games than after {x1} games?",
         var="x", ms=list(range(8, 26)), b=(50, 400), xs=(2, 30, 1)),
]


def _spread(named: list[Mis], key, rng) -> list[Mis]:
    """Three named wrong answers from both sides of the key: the rng first chooses
    how many sit above it (the house pattern of `lines_angles_and_triangles`), so
    the key's place among the ascending options varies."""
    below, above, seen = [], [], {key}
    for m in named:
        if m.value in seen or m.value <= 0:
            continue
        seen.add(m.value)
        (below if m.value < key else above).append(m)
    lo, hi = max(0, 3 - len(below)), min(3, len(above))
    if lo > hi:
        raise ItemError("fewer than three different named wrong answers")
    n_above = rng.choice(range(lo, hi + 1))
    rng.shuffle(below)
    rng.shuffle(above)
    return below[:3 - n_above] + above[:n_above]


def model_change(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, x1=None,
                 x2=None, fmt=None) -> Item:
    """f(x) = mx + b in context: how much more is f at x2 than at x1?"""
    d = CHANGE_CTX[rng.randrange(len(CHANGE_CTX))] if ctx is None else CHANGE_CTX[ctx]
    m = q(m if m is not None else rng.choice(d["ms"]))
    b = q(b if b is not None else rng.randint(*d["b"]))
    lo, hi, step = d["xs"]
    if x1 is None or x2 is None:
        x1, x2 = sorted(rng.sample(range(lo, hi + 1, step), 2))
    x1, x2 = q(x1), q(x2)
    if x2 - x1 < 2 or m <= 0 or b <= 0:
        raise ItemError("the model must rise between two inputs at least 2 apart")
    gap = x2 - x1
    key = m * gap
    f1, f2 = m * x1 + b, m * x2 + b
    if any(v.denominator not in (1, 2, 4, 5, 10) for v in (key, f1, f2)):
        raise ItemError("every value must print as a short decimal")
    if key.denominator != 1 and rng.random() < 0.7:
        raise ItemError("keep most answers whole")
    stem = d["text"].format(rule=lin_text(m, b, d["var"], "dec"), x1=numtext(x1),
                            x2=numtext(x2))
    pool = [Mis("found the value of the model at the larger input only", f2),
            Mis("found the value of the model at the smaller input only", f1),
            Mis("evaluated the model at the difference of the two inputs", key + b),
            Mis("did not distribute the negative sign to the constant term of the smaller "
                "value", key + 2 * b),
            Mis("added the two values of the model instead of subtracting them", f1 + f2),
            Mis("gave the change in the input instead of the change in the model", gap),
            Mis("gave the change for an increase of 1 in the input", m),
            Mis("added the rate and the change in the input instead of multiplying them",
                m + gap),
            Mis("multiplied the rate by the smaller input only", m * x1),
            Mis("multiplied the rate by the larger input only", m * x2)]
    P = {"kind": "lf_model_change", "m": _frac(m), "b": _frac(b), "x1": _frac(x1),
         "x2": _frac(x2)}
    rationale = (f"The constant term cancels in the difference: {dec(m)}({numtext(x2)}) "
                 f"{MINUS} {dec(m)}({numtext(x1)}) = {dec(m)}({numtext(gap)}) = "
                 f"{numtext(key, 'dec')}.")
    keyx = ex(key)
    named = [Mis(p.reason, ex(p.value)) for p in pool]
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if fmt == "mcq":
        named = _spread(named, keyx, rng)
    if fmt == "spr":
        return Item("lin.model_change", "the change in a linear model", "medium", seed,
                    stem, "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, named))
    choices, latex, reasons, letter = choose(keyx, named, rng, signed=False,
                                             fillers="shift", named_only=True,
                                             fmt_value=lambda v: numtext(v, "dec"))
    return Item("lin.model_change", "the change in a linear model", "medium", seed, stem,
                "mcq", keyx, letter, rationale, choices, reasons, latex, params=P)
