"""Wording siblings (`_alt1`) for the four originals whose situations were few.

Each sibling keeps its parent's mathematics, its parent's named wrong answers
and its parent's difficulty labels, and changes only the situation and the
sentence that carries it. Nothing here edits or calls a parent template; the
parents' output at every old seed is untouched.

  lin.affine_conversion_alt1      (p/q)(x - s) + t: a change, or a value back
  lin.interpret_x_intercept_alt1  y = b - mx: what it means to reach zero
  lin.tiered_cost_alt1            first units at one price, the rest at another
  lin.unit_relation_alt1          a table in two units: a factor, or a solve
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ...linear_functions.common import (MINUS, choose, coef_text, dec, ex, lin_text, money,
                                        numtext, q)
from .define import _text_item, pair, sig
from .interpret import XINT_WHY, _role_item

__all__ = ["affine_conversion_alt1", "interpret_x_intercept_alt1", "tiered_cost_alt1",
           "unit_relation_alt1"]


# ============================================== a scaled conversion, retold
#
# Every context is a rule of the form scale * (x - s) + t with s and t both
# non-zero, so each of the parent's named slips (keeping t, swapping x and s,
# inverting the scale) is a different number. `delta` stays below `s`, which
# keeps every wrong answer positive: a money option must never print a minus.

def _fk_change(rng):
    j = rng.randint(4, 35)
    return Q(9 * j, 10)                      # a rise in degrees F that is j/2 kelvins


def _fk_target(rng):
    return Q(27315, 100) + rng.randint(-120, 120)


AFFINE_ALT = [
    dict(name="fahrenheit_to_kelvin", scale=Q(5, 9), s=Q(32), t=Q(27315, 100),
         scale_text="(5/9)", money=False,
         change="A weather station records the air temperature in degrees Fahrenheit (°F), "
                "and a researcher converts each reading to kelvins with the function "
                "K(x) = (5/9)(x − 32) + 273.15, where x is the reading in °F. Between noon "
                "and 3:00 p.m. one day, the temperature rose by {delta} °F. By how many "
                "kelvins did the temperature rise?",
         inverse="In a laboratory, the equation k = 5(f − 32)/9 + 273.15 gives the "
                 "temperature k, in kelvins, that is equivalent to a temperature of f "
                 "degrees Fahrenheit. A sample of gas is kept at {value} kelvins. What is "
                 "the temperature of the sample, in degrees Fahrenheit?",
         delta=_fk_change, target=_fk_target, vplaces=2),
    dict(name="overtime_pay", money=True, s=Q(40),
         wage=(14, 30),
         change="Each week, Renee earns ${w} per hour for her first 40 hours of work and "
                "${rate} per hour for each hour after that. Her pay, in dollars, for a week "
                "in which she works h hours, where h ≥ 40, is P(h) = {rate}(h − 40) + {t}. "
                "Renee worked {delta} more hours this week than last week, and she worked "
                "more than 40 hours in each of the two weeks. How much more did Renee earn "
                "this week than last week?",
         inverse="Renee is paid ${w} per hour for the first 40 hours she works in a week "
                 "and ${rate} per hour for every hour after 40. The function "
                 "P(h) = {rate}(h − 40) + {t} gives her pay, in dollars, for a week in which "
                 "she works h hours, where h ≥ 40. One week, Renee's pay was ${value}. How "
                 "many hours did she work that week?"),
    dict(name="phone_plan", money=True, s=None,
         change="A cell phone plan includes {s} minutes of calls each month for ${t}. For a "
                "month in which a customer uses m minutes of calls, where m > {s}, the cost "
                "of the plan, in dollars, is C(m) = {rate}(m − {s}) + {t}. In June, Omar "
                "used {delta} more minutes of calls than he did in May, and he used more "
                "than {s} minutes in each month. How much more did Omar's plan cost in June "
                "than in May?",
         inverse="Omar's cell phone plan costs ${t} for up to {s} minutes of calls in a "
                 "month. When he uses m minutes, where m > {s}, his cost, in dollars, is "
                 "C(m) = {rate}(m − {s}) + {t}. Omar's bill for one month was ${value}. How "
                 "many minutes of calls did he use that month?"),
    dict(name="freight", money=True, s=Q(50),
         change="A freight company charges ${t} to ship a crate that weighs up to {s} "
                "pounds, plus ${rate} for each pound over {s}. The function "
                "S(w) = {rate}(w − {s}) + {t} gives the charge, in dollars, to ship a crate "
                "that weighs w pounds, where w > {s}. Crate A weighs {delta} pounds more "
                "than crate B, and both crates weigh more than {s} pounds. How much more "
                "does it cost to ship crate A than crate B?",
         inverse="The function S(w) = {rate}(w − {s}) + {t} gives the charge, in dollars, "
                 "that a freight company charges to ship a crate that weighs w pounds, "
                 "where w > {s}. The charge to ship one crate was ${value}. What is the "
                 "weight, in pounds, of the crate?"),
    dict(name="electricity", money=True, s=None,
         change="An electric company charges ${t} for the first {s} kilowatt-hours (kWh) of "
                "electricity a household uses in a month and ${rate} for each kWh after "
                "that. For a month in which a household uses x kWh, where x > {s}, the "
                "charge, in dollars, is E(x) = {rate}(x − {s}) + {t}. If a household's use "
                "rises by {delta} kWh from one month to the next, and it uses more than {s} "
                "kWh in both months, by how many dollars does its charge increase?",
         inverse="E(x) = {rate}(x − {s}) + {t} The function E gives the monthly charge, in "
                 "dollars, for a household that uses x kilowatt-hours (kWh) of electricity, "
                 "where x > {s}. A household's charge for one month was ${value}. How many "
                 "kWh of electricity did the household use that month?"),
]


def _affine_numbers(d, rng):
    """scale, s, t and the printed texts for one draw of a pricing context."""
    if d["name"] == "overtime_pay":
        w = rng.randrange(d["wage"][0], d["wage"][1] + 1, 2)
        scale = Q(3 * w, 2)
        return dict(scale=scale, s=Q(40), t=Q(40 * w), w=numtext(w), rate=numtext(scale))
    if d["name"] == "phone_plan":
        s = Q(rng.choice([300, 400, 500]))
        t = Q(rng.randrange(30, 61, 5))
        scale = Q(rng.choice([10, 15, 20, 25]), 100)
    elif d["name"] == "freight":
        s = Q(50)
        t = Q(rng.randint(24, 60))
        scale = Q(rng.randrange(40, 125, 5), 100)
    else:
        s = Q(rng.choice([500, 600, 800]))
        t = Q(rng.randrange(4500, 9001, 25), 100)
        scale = Q(rng.randint(12, 24), 100)
    return dict(scale=scale, s=s, t=t, rate=dec(scale, 2))


def affine_conversion_alt1(rng: random.Random, seed: int, *, ctx=None, ask=None,
                           delta=None, target=None, fmt=None) -> Item:
    """The parent's scaled conversion, in five new situations."""
    d = AFFINE_ALT[rng.randrange(len(AFFINE_ALT))] if ctx is None else AFFINE_ALT[ctx]
    ask = ask or rng.choice(["change", "inverse"])
    if d["name"] == "fahrenheit_to_kelvin":
        scale, s, t = d["scale"], d["s"], d["t"]
        texts = dict(s=numtext(s), t=numtext(t, "dec"))
    else:
        nums = _affine_numbers(d, rng)
        scale, s, t = nums["scale"], nums["s"], nums["t"]
        texts = dict(s=numtext(s), t=_amount(t), rate=nums["rate"],
                     w=nums.get("w", ""))
    fmt_value = money if d["money"] else (lambda v: dec(v, 2))
    if ask == "change":
        if delta is not None:
            delta = q(delta)
        elif d["name"] == "fahrenheit_to_kelvin":
            delta = d["delta"](rng)
        elif d["name"] == "overtime_pay":
            delta = Q(rng.randint(1, 19), 2)
        elif d["name"] == "phone_plan":
            delta = Q(rng.randrange(10, int(s) - 50, 5))
        elif d["name"] == "freight":
            delta = Q(rng.randint(3, int(s) - 5))
        else:
            delta = Q(rng.randrange(20, int(s) - 100, 10))
        if not 0 < delta < s:
            raise ItemError("the change must stay below the threshold")
        key = scale * delta
        stem = d["change"].format(delta=numtext(delta, "dec"), **texts)
        # the parent's pool, value for value. scale*(s - delta) is the change put
        # into the formula with its subtraction written the wrong way round, and
        # the names say so with this draw's own numbers
        dt, st, tt = numtext(delta, "dec"), texts["s"], texts["t"]
        backwards = f"computed {st} {MINUS} {dt} instead of {dt} {MINUS} {st}"
        mistakes = [Mis("added the constant term to a difference that does not need it",
                        key + t),
                    Mis(f"substituted the change, {dt}, into the formula, {backwards}, "
                        f"and left off the + {tt}", scale * (s - delta)),
                    Mis(f"substituted the change, {dt}, into the formula but {backwards}",
                        scale * (s - delta) + t),
                    Mis("inverted the scale factor", delta / scale)]
        if d["money"]:
            if any((v * 100).denominator != 1 for v in [key] + [m.value for m in mistakes[:3]]):
                raise ItemError("the key and the main slips must be whole numbers of cents")
            # a dollar amount divided by a rate in dollars per unit is rarely a whole
            # number of cents; that one slip is left out rather than printed rounded
            mistakes = [m for m in mistakes if (m.value * 100).denominator == 1]
        rate_text = d.get("scale_text", "").strip("()") or texts["rate"]
        rationale = (f"Only the change matters, and a change of {numtext(delta, 'dec')} is "
                     f"multiplied by {rate_text}, giving {fmt_value(key)}.")
        P = {"kind": "lf_affine_alt1", "ask": ask, "ctx": d["name"],
             "p": [scale.numerator, scale.denominator], "qd": [1, 1],
             "s": [s.numerator, s.denominator], "t": [t.numerator, t.denominator],
             "delta": [delta.numerator, delta.denominator]}
        fmt = fmt or "mcq"
    else:
        if target is not None:
            target = q(target)
            key = (target - t) / scale + s
        elif d["name"] == "fahrenheit_to_kelvin":
            target = d["target"](rng)
            key = (target - t) / scale + s
        else:
            if d["name"] == "overtime_pay":
                over = Q(rng.randint(1, 40), 2)
            elif d["name"] == "phone_plan":
                over = Q(rng.randint(8, 400))
            elif d["name"] == "freight":
                over = Q(rng.randint(2, 180))
            else:
                over = Q(rng.randint(15, 900))
            key = s + over
            target = t + scale * over
        if d["money"] and (target * 100).denominator != 1:
            raise ItemError("a printed charge must be exact to the cent")
        if d["name"] == "fahrenheit_to_kelvin":
            value_text = dec(target, 2)
        else:
            # a whole-dollar charge prints as $1,118, any other as $98.27
            value_text = _amount(target)
        stem = d["inverse"].format(value=value_text, **texts)
        mistakes = [Mis("added the constant term instead of subtracting it",
                        (target + t) / scale + s),
                    Mis("left the shift out", (target - t) / scale),
                    Mis("inverted the scale factor", (target - t) * scale + s)]
        rationale = (f"Subtract {texts['t']}, divide by the rate, then add back "
                     f"{texts['s']}: the answer is {numtext(key, 'dec')}.")
        P = {"kind": "lf_affine_alt1", "ask": ask, "ctx": d["name"],
             "p": [scale.numerator, scale.denominator], "qd": [1, 1],
             "s": [s.numerator, s.denominator], "t": [t.numerator, t.denominator],
             "target": [target.numerator, target.denominator]}
        fmt = fmt or "spr"
    keyx = ex(key)
    mistakes = [Mis(m.reason, ex(m.value)) for m in mistakes]
    if fmt == "spr":
        if not keyx.is_rational or not _terminates(key) or len(keyx.gridin()) > 8:
            raise ItemError("the answer does not fit a grid-in")
        return Item("lin.affine_conversion_alt1", "a scaled linear conversion", "hard", seed,
                    stem, "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, mistakes))
    choices, latex, reasons, letter = choose(keyx, mistakes, rng, fmt_value=fmt_value,
                                             signed=True, fillers="shift", named_only=True)
    if len(set(choices)) < 4:
        raise ItemError("two options print the same amount")
    return Item("lin.affine_conversion_alt1", "a scaled linear conversion", "hard", seed,
                stem, "mcq", keyx, letter, rationale, choices, reasons, latex, params=P)


def _amount(v: Q) -> str:
    """A dollar amount in a stem: $79 when whole, $76.50 when it has cents."""
    return numtext(v) if v.denominator == 1 else money(v)[1:]


def _terminates(v: Q) -> bool:
    d = v.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


# =========================================== reaching zero, in new settings
#
# The key states when the quantity runs out. Where that time is not a whole
# number it is printed to a tenth with "about", and a draw whose exact time
# sits half-way between two tenths is refused (the closest/nearest guard).

XINT_ALT = [
    dict(stem="The function f(x) = {b} − {m}x models the percent of battery charge "
              "remaining on Priya's phone x hours after she unplugged it. If y = f(x) is "
              "graphed in the xy-plane, which of the following is the best interpretation "
              "of the x-intercept of the graph?",
         roles=lambda b, m, xi, ab: {
             "time": f"The phone's battery will run out {ab}{xi} hours after it was "
                     f"unplugged.",
             "rate_wrong_units": f"The phone loses {ab}{xi} percent of its charge each "
                                 f"hour.",
             "rate": f"The phone loses {m} percent of its charge each hour.",
             "initial": f"The phone had {b} percent of its charge when it was unplugged."},
         order=["rate_wrong_units", "rate", "initial"], brange=(60, 100), mrange=(6, 15)),
    dict(stem="A candle burns down at a constant rate after it is lit. The equation "
              "y = {b} − {m}x gives the height y, in centimeters (cm), of the candle x "
              "hours after it was lit. What does the x-intercept of the graph of this "
              "equation in the xy-plane represent?",
         roles=lambda b, m, xi, ab: {
             "time": f"The candle will burn out {ab}{xi} hours after it was lit.",
             "rate_wrong_units": f"The height of the candle decreases by {ab}{xi} cm "
                                 f"each hour.",
             "rate": f"The height of the candle decreases by {m} cm each hour.",
             "initial": f"The candle was {b} cm tall when it was lit."},
         order=["rate_wrong_units", "rate", "initial"], brange=(15, 40), mrange=(2, 5)),
    dict(stem="On March 1, a food bank had {b} pounds of rice in storage. The food bank "
              "gives out the same amount of rice each day, and the equation y = {b} − {m}x "
              "models the number of pounds of rice, y, remaining x days after March 1. "
              "Which of the following is the best interpretation of the x-intercept of the "
              "graph of this equation in the xy-plane?",
         roles=lambda b, m, xi, ab: {
             "time": f"The food bank will run out of rice {ab}{xi} days after March 1.",
             "rate_wrong_units": f"The food bank gives out {ab}{xi} pounds of rice each "
                                 f"day.",
             "rate": f"The food bank gives out {m} pounds of rice each day.",
             "initial": f"The food bank had {b} pounds of rice on March 1."},
         order=["rate_wrong_units", "rate", "initial"], brange=(400, 1500),
         mrange=(25, 90)),
    dict(stem="A small airplane began its descent to a runway. The equation y = {b} − {m}x "
              "gives the airplane's height y, in feet, above the runway x minutes after it "
              "began its descent. If the equation is graphed in the xy-plane, what is the "
              "best interpretation of the x-intercept of the graph?",
         roles=lambda b, m, xi, ab: {
             "time": f"The airplane will reach the runway {ab}{xi} minutes after it began "
                     f"its descent.",
             "rate_wrong_units": f"The airplane descends {ab}{xi} feet each minute.",
             "rate": f"The airplane descends {m} feet each minute.",
             "initial": f"The airplane was {b} feet above the runway when it began its "
                        f"descent."},
         order=["rate_wrong_units", "rate", "initial"], brange=(30, 90), bscale=100,
         mrange=(8, 18), mscale=50),
    dict(stem="On a mountain trail, the depth of the snow, in inches, x days after the "
              "start of a warm spell is modeled by f(x) = {b} − {m}x. In the xy-plane, the "
              "graph of y = f(x) is a line. What is the best interpretation of the "
              "x-coordinate of the x-intercept of this graph?",
         roles=lambda b, m, xi, ab: {
             "time": f"The snow on the trail will be completely melted {ab}{xi} days after "
                     f"the warm spell began.",
             "rate_wrong_units": f"The depth of the snow decreases by {ab}{xi} inches "
                                 f"each day.",
             "rate": f"The depth of the snow decreases by {m} inches each day.",
             "initial": f"The snow was {b} inches deep at the start of the warm spell."},
         order=["rate_wrong_units", "rate", "initial"], brange=(18, 60), mrange=(2, 7)),
    dict(stem="A train's brakes were applied as it approached a station. The speed y, in "
              "meters per second, of the train x seconds after the brakes were applied is "
              "given by y = {b} − {m}x. In the xy-plane, the graph of this equation is a "
              "line. Which of the following is the best interpretation of the x-coordinate "
              "of the line's x-intercept?",
         roles=lambda b, m, xi, ab: {
             "time": "The number of seconds it took the train to stop after the brakes "
                     "were applied",
             "initial": "The speed of the train, in meters per second, when the brakes "
                        "were applied",
             "rate": "The decrease in the speed of the train, in meters per second, during "
                     "each second after the brakes were applied",
             "distance": "The distance, in meters, the train traveled from the time the "
                         "brakes were applied until it stopped"},
         order=["initial", "rate", "distance"], brange=(12, 30), mrange=(1, 4)),
]


def interpret_x_intercept_alt1(rng: random.Random, seed: int, *, ctx=None, b=None,
                               m=None) -> Item:
    """What it means for the modelled quantity to reach zero, in six new settings."""
    d = XINT_ALT[rng.randrange(len(XINT_ALT))] if ctx is None else XINT_ALT[ctx]
    b = q(b if b is not None else rng.randint(*d["brange"]) * d.get("bscale", 1))
    m = q(m if m is not None else rng.randint(*d["mrange"]) * d.get("mscale", 1))
    if m <= 0 or b == m or b <= m:
        raise ItemError("the rate must be positive and smaller than the starting amount")
    xi = b / m
    if xi.denominator == 1:
        shown, about = numtext(xi), ""
    else:
        tenths = xi * 10
        if tenths - (tenths.numerator // tenths.denominator) == Q(1, 2):
            raise ItemError("the time sits half-way between two printable tenths")
        # 18.5 is exact and prints without "about"; 11.14... prints as about 11.1
        shown = dec(Q(round(tenths), 10))
        about = "" if tenths.denominator == 1 else "about "
    roles = d["roles"](numtext(b), numtext(m), shown, about)
    stem = d["stem"].format(b=numtext(b), m=numtext(m))
    extra = [(k, XINT_WHY[k]) for k in d["order"]]
    P = {"kind": "lf_interpret_x_intercept_alt1", "ask": "time",
         "b": [b.numerator, b.denominator], "m": [m.numerator, m.denominator]}
    rationale = (f"y = 0 when x = {numtext(b)}/{numtext(m)}, "
                 f"{'about ' if about else ''}{shown}, the moment the quantity runs out.")
    return _role_item("lin.interpret_x_intercept_alt1", "interpreting an x-intercept",
                      "medium", seed, stem, P, roles, "time", rng, extra, rationale)


# ===================================================== a two-rate price list

TIER_ALT = [
    dict(text="Parking in a city garage costs ${a} for the first hour and ${b} for each "
              "additional hour. Which equation gives the cost y, in dollars, to park in the "
              "garage for x hours, where x is a positive integer and x ≤ 12?",
         lhs="y", var="x", unit="hour", block=1, arange=(6, 18)),
    dict(text="A courier charges ${a} for the first pound of a package's weight and ${b} "
              "for each additional pound. Which function C gives the charge, in dollars, to "
              "deliver a package that weighs w pounds, where w is a positive integer?",
         lhs="C(w)", var="w", unit="pound", block=1, arange=(8, 22), brange=(2, 6)),
    dict(text="At a bowling alley, a player pays ${a} for the first game and ${b} for each "
              "additional game played on the same day. Which function g gives the total "
              "amount, in dollars, a player pays for n games in one day, where n is a "
              "positive integer?",
         lhs="g(n)", var="n", unit="game", block=1, arange=(5, 12)),
    dict(text="A screen-printing shop charges ${a} per shirt for the first {k} shirts in an "
              "order and ${b} for each additional shirt. Which function f gives the total "
              "charge, in dollars, for an order of n shirts, where n ≥ {k}?",
         lhs="f(n)", var="n", unit="shirt", block=None, arange=(9, 25), krange=(10, 50, 5)),
    dict(text="Marco is buying fence posts for a farm. A supplier sells the posts for ${a} "
              "each for the first {k} posts and ${b} for each additional post in the same "
              "order. Which equation gives the total cost y, in dollars, of x posts, where "
              "x ≥ {k}?",
         lhs="y", var="x", unit="post", block=None, arange=(6, 20), krange=(20, 100, 10)),
    dict(text="To reserve seats for a school trip to a concert, a ticket office charges "
              "${a} per student for the first {k} students and ${b} for each additional "
              "student. Which function T gives the total cost, in dollars, of tickets for s "
              "students, where s ≥ {k}?",
         lhs="T(s)", var="s", unit="student", block=None, arange=(15, 45),
         krange=(15, 40, 5)),
    dict(text="The cost of renting a carpet cleaner is ${a} for the first day and ${b} for "
              "each additional day. Which of the following functions gives the cost C(d), "
              "in dollars, of renting the carpet cleaner for d days, where d is a positive "
              "integer?",
         lhs="C(d)", var="d", unit="day", block=1, arange=(30, 90)),
]


def tiered_cost_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                     k=None, wrongs=None) -> Item:
    """The first unit (or block) at one price, every later unit at a lower one."""
    d = TIER_ALT[rng.randrange(len(TIER_ALT))] if ctx is None else TIER_ALT[ctx]
    a = int(a if a is not None else rng.randint(*d["arange"]))
    b = int(b if b is not None else rng.randint(*d["brange"]) if "brange" in d else
            rng.randint(max(2, a // 3), a - 1))
    if d["block"] == 1:
        k = 1
    elif k is None:
        lo, hi, step = d["krange"]
        k = rng.randrange(lo, hi + 1, step)
    k = int(k)
    if b >= a or b <= 0:
        raise ItemError("the additional-unit price must be lower and positive")
    lhs, var, u = d["lhs"], d["var"], d["unit"]
    const = k * (a - b)
    stem = d["text"].format(a=numtext(a), b=numtext(b), k=numtext(k))
    key = f"{lhs} = {lin_text(b, const, var)}"
    if k == 1:
        pool = {"rate_minus": Mis(f"used the first {u}'s price as the rate and subtracted "
                                  f"the rest", pair(f"{lhs} = {lin_text(a, -b, var)}", a, -b)),
                "rate_plus": Mis(f"used the first {u}'s price as the rate and added the "
                                 f"rest", pair(f"{lhs} = {lin_text(a, b, var)}", a, b)),
                "first_const": Mis(f"used the first {u}'s price as the constant term",
                                   pair(f"{lhs} = {lin_text(b, a, var)}", b, a)),
                "flat": Mis(f"charged every {u} at the additional-{u} price",
                            pair(f"{lhs} = {coef_text(b, var)}", b, 0)),
                "rate_both": Mis(f"used the first {u}'s price as the rate and added both "
                                 f"prices", pair(f"{lhs} = {lin_text(a, a + b, var)}",
                                                 a, a + b))}
        default = ["rate_minus", "rate_plus", "first_const", "flat"]
    else:
        pool = {"block_again": Mis(f"charged the whole first block again on top of every "
                                   f"{u}", pair(f"{lhs} = {lin_text(b, k * a, var)}",
                                                b, k * a)),
                "sum_rate": Mis("added the two prices into the rate and subtracted the "
                                "block", pair(f"{lhs} = {lin_text(a + b, -k * b, var)}",
                                              a + b, -k * b)),
                "first_const": Mis(f"used the per-{u} price of the first block as the "
                                   f"constant term", pair(f"{lhs} = {lin_text(b, a, var)}",
                                                          b, a)),
                "flat": Mis(f"charged every {u} at the additional-{u} price",
                            pair(f"{lhs} = {coef_text(b, var)}", b, 0))}
        default = ["block_again", "sum_rate", "first_const", "flat"]
    wrongs = [pool[w] for w in (wrongs or default)]
    P = {"kind": "lf_tiered_alt1", "a": a, "b": b, "k": k}
    rationale = (f"The first {numtext(k)} cost {numtext(k * a)} and each of the remaining "
                 f"{var} {MINUS} {numtext(k)} costs {numtext(b)}, so the total is "
                 f"{key}.")
    return _text_item("lin.tiered_cost_alt1", "a two-rate cost model", "hard", seed, stem,
                      key, sig(b, const), wrongs, rng, P, rationale)


# ================================================ a table in two units, again
#
# The parent's table is energy per gram of three macronutrients. These are
# four other tables that list the same things in two units, with the first and
# third rows equal in the first unit, so the "solve" question has the same
# shape: total = A*u + B*v + A*w, solved for v.

UNIT_ALT = [
    dict(name="exercise", factor=Q(4184, 1000),
         head=["Activity", "Food calories per minute", "Kilojoules per minute"],
         rows=["Swimming", "Running", "Cycling"], letters=("s", "r", "c"), pair=("x", "k"),
         cal=(7, 10), top=14,
         ratio="A fitness tracker can report energy in food calories or in kilojoules. "
               "The table shows the typical energy an adult uses per minute during three "
               "activities, in both units. Based on the table, which equation best "
               "relates a number of food calories, x, to the equivalent number of "
               "kilojoules, k?",
         solve="Dana's workouts last week used a total of {total} food calories: s "
               "minutes of swimming, r minutes of running, and c minutes of cycling. Based "
               "on the food calories per minute in the table, which of the following "
               "expresses r in terms of s and c?"),
    dict(name="trails", factor=Q(1609344, 1000000),
         head=["Trail", "Length (miles)", "Length (kilometers)"],
         rows=["Aspen Trail", "Birch Trail", "Cedar Trail"], letters=("a", "b", "c"),
         pair=("x", "k"), cal=(2, 5), top=12,
         ratio="A park's trail map lists the length of each trail in miles and in "
               "kilometers, as shown in the table. If x miles is equivalent to k "
               "kilometers, which of the following best represents the relationship "
               "between x and k?",
         solve="Over one summer, Jordan ran a total of {total} miles on the three trails "
               "in the table, running the Aspen Trail a times, the Birch Trail b times, and "
               "the Cedar Trail c times. Which of the following expresses b in terms of a "
               "and c?"),
    dict(name="studio", factor=Q(36, 10),
         head=["Machine", "Energy per hour (kWh)", "Energy per hour (MJ)"],
         rows=["Grinder", "Kiln", "Saw"], letters=("g", "k", "s"), pair=("x", "j"),
         cal=(2, 6), top=14,
         ratio="The energy a machine uses can be measured in kilowatt-hours (kWh) or in "
               "megajoules (MJ). The table shows the energy used per hour by three "
               "machines in a school art studio. If x kWh is equivalent to j MJ, which of "
               "the following best represents the relationship between x and j?",
         solve="In one month, the three machines in the table used a total of {total} "
               "kilowatt-hours (kWh) of energy. The grinder ran for g hours, the kiln ran "
               "for k hours, and the saw ran for s hours. Which of the following expresses "
               "k in terms of g and s?"),
    dict(name="pantry", factor=Q(220462, 100000),
         head=["Bag", "Mass (kilograms)", "Weight (pounds)"],
         rows=["Rice", "Flour", "Sugar"], letters=("r", "f", "s"), pair=("m", "p"),
         cal=(2, 6), top=14,
         ratio="Bags of food at a store are labeled with both their mass, in kilograms, "
               "and their weight, in pounds. The table shows the labels on three bags. If "
               "a bag with a mass of m kilograms has a weight of p pounds, which of the "
               "following best represents the relationship between m and p?",
         solve="A food pantry received {total} kilograms of food in r bags of rice, f bags "
               "of flour, and s bags of sugar, each bag the size shown in the table. Which "
               "of the following expresses f in terms of r and s?"),
]


def unit_relation_alt1(rng: random.Random, seed: int, *, ctx=None, mode=None, cal=None,
                       fat=None, total=None) -> Item:
    """A two-unit table: the conversion factor, or one count in terms of two others."""
    d = UNIT_ALT[rng.randrange(len(UNIT_ALT))] if ctx is None else UNIT_ALT[ctx]
    mode = mode or rng.choices(["solve", "ratio"], weights=[7, 3])[0]
    cal = int(cal if cal is not None else rng.randint(*d["cal"]))
    fat = int(fat if fat is not None else rng.randint(cal + 2, d["top"]))
    second = [q(round(float(d["factor"] * v), 1)) for v in (cal, fat, cal)]
    table = [list(d["head"])] + [
        [d["rows"][i], dec(q(v), 1), dec(second[i], 1)]
        for i, v in enumerate((cal, fat, cal))]
    u, w = d["pair"]
    if mode == "ratio":
        r = q(round(float(second[0] / cal), 1))
        inv = q(round(float(cal / second[0]), 2))
        if r == inv or r == 0:
            raise ItemError("the factor and its reciprocal must differ")
        mid = q(round(float(second[1] / fat), 1))
        key = f"{w} = {dec(r)}{u}"
        wrongs = [Mis("inverted the conversion factor",
                      (f"{w} = {dec(inv)}{u}", ["k_eq", inv.numerator, inv.denominator])),
                  Mis("wrote the conversion the wrong way round",
                      (f"{u} = {dec(r)}{w}", ["x_eq", r.numerator, r.denominator])),
                  Mis("multiplied the two quantities instead of relating them",
                      (f"{u}{w} = {dec(r)}", ["prod", r.numerator, r.denominator])),
                  Mis("used the middle row's factor instead of a shared one",
                      (f"{w} = {dec(mid)}{u}", ["k_eq", mid.numerator, mid.denominator]))]
        P = {"kind": "lf_unit_relation_alt1", "mode": mode, "ctx": d["name"], "cal": cal,
             "fat": fat, "kj0": [second[0].numerator, second[0].denominator]}
        rationale = (f"{cal} in the first unit is {dec(second[0], 1)} in the second, so "
                     f"{w} is about {dec(r)} times {u}.")
        return _text_item("lin.unit_relation_alt1", "a conversion from a table", "medium",
                          seed, d["ratio"], key, ["k_eq", r.numerator, r.denominator],
                          wrongs, rng, P, rationale, table=table)

    total = int(total if total is not None else rng.randrange(cal * fat, 40 * fat, fat))
    if total % fat:
        raise ItemError("the total must divide by the middle row for a tidy constant")
    const, frac = Q(total, fat), Q(cal, fat)
    one, two, three = d["letters"]
    stem = d["solve"].format(total=numtext(total))
    key = f"{two} = {numtext(const)} {MINUS} ({numtext(frac)})({one} + {three})"
    wrongs = [Mis("added the other two terms instead of subtracting them",
                  (f"{two} = {numtext(const)} + ({numtext(frac)})({one} + {three})",
                   ["s", const.numerator, const.denominator, 1, frac.numerator,
                    frac.denominator, "sum"])),
              Mis(f"subtracted the {three} term instead of adding it",
                  (f"{two} = {numtext(const)} {MINUS} ({numtext(frac)})({one} {MINUS} "
                   f"{three})",
                   ["s", const.numerator, const.denominator, -1, frac.numerator,
                    frac.denominator, "diff"])),
              Mis("inverted the ratio of the two values in the table and added",
                  (f"{two} = {numtext(const)} + ({numtext(1 / frac)})({one} + {three})",
                   ["s", const.numerator, const.denominator, 1, (1 / frac).numerator,
                    (1 / frac).denominator, "sum"])),
              Mis("inverted the ratio of the two values in the table",
                  (f"{two} = {numtext(const)} {MINUS} ({numtext(1 / frac)})({one} + "
                   f"{three})",
                   ["s", const.numerator, const.denominator, -1, (1 / frac).numerator,
                    (1 / frac).denominator, "sum"]))]
    P = {"kind": "lf_unit_relation_alt1", "mode": "solve", "ctx": d["name"], "cal": cal,
         "fat": fat, "total": total}
    rationale = (f"{numtext(total)} = {cal}{one} + {fat}{two} + {cal}{three} rearranges to "
                 f"{key}.")
    return _text_item("lin.unit_relation_alt1", "solving a linear relation for one variable",
                      "hard", seed, stem, key,
                      ["s", const.numerator, const.denominator, -1, frac.numerator,
                       frac.denominator, "sum"], wrongs, rng, P, rationale, table=table)
