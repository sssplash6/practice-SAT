"""Wave m1 siblings: the same mathematics as an original, in new situations.

Each template here is `<original>_alt1` (or `_alt2`) for one original whose
stem had a single sentence frame. The mathematics, the difficulty and the
named wrong answers are the original's; what changes is the situation and the
shape of the sentence. Nothing here is imported by an original template, and
no list or helper an original uses is touched, so the original's items at
every seed are unchanged.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ..common import (MINUS, dec, num, pair, pick, q, sig, text_item, unambiguous,
                      value_item, year)
from ..figures import context_curve

__all__ = ["exp_anchor_alt1", "exp_reach_alt1", "interpret_rate_alt1",
           "graph_context_alt1", "graph_context_alt2", "interpret_value_alt1"]


def _pct(r) -> str:
    r = q(r) * 100
    return (num(r) if r.denominator == 1 else dec(r)) + "%"


def _ctx(pool: list, rng: random.Random, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


# ======================================= exp_anchor: a later reading is given
#
# The reading is always one period after the model's start, and the percent is
# the rise per period, so the coefficient is the reading divided by 1 + r.
# Every number in these stems is either the percent or the reading: a stem
# says "the first week", never "week 1".

ANCHOR_CTX = [
    dict(stem="A biologist is growing a culture of yeast cells. The biologist's model "
              "estimates that the number of yeast cells at the end of each hour is "
              "{pct} more than the number at the end of the previous hour, and that "
              "there are {v} yeast cells at the end of the first hour. Which equation "
              "represents this model, where y is the estimated number of yeast cells "
              "h hours after the culture was started?",
         lhs="y = ", var="h", rates=[50, 75, 125, 150, 200, 250], v=(4, 40, 100)),
    dict(stem="Each week after a new bakery opened, the number of followers of its "
              "social media account was {pct} greater than the number the week "
              "before. One week after the bakery opened, the account had {v} "
              "followers. Which equation gives the number of followers, f, w weeks "
              "after the bakery opened?",
         lhs="f = ", var="w", rates=[20, 25, 40, 50, 60, 75], v=(10, 90, 10)),
    dict(stem="Health officials modeled the number of flu cases in a city during an "
              "outbreak. In the model, the number of cases at the end of each week is "
              "{pct} more than the number at the end of the previous week, and there "
              "are {v} cases at the end of the first week. Which equation represents "
              "the model, where c is the number of cases w weeks after the outbreak "
              "began?",
         lhs="c = ", var="w", rates=[25, 50, 75, 150, 200], v=(8, 60, 10)),
    dict(stem="A pond was stocked with trout. A model predicts that at the end of "
              "each year after the stocking, the number of trout in the pond is {pct} "
              "more than at the end of the previous year. The model also predicts "
              "that there are {v} trout in the pond one year after the stocking. "
              "Which of the following equations represents the model, where n is the "
              "predicted number of trout t years after the pond was stocked?",
         lhs="n = ", var="t", rates=[20, 25, 40, 50], v=(6, 40, 10)),
    dict(stem="The area of a lake covered by an invasive water plant increased by "
              "{pct} each week after a survey of the lake began. One week after the "
              "survey began, the plant covered {v} square meters of the lake. Which "
              "equation gives the area A, in square meters, covered by the plant w "
              "weeks after the survey began?",
         lhs="A = ", var="w", rates=[20, 25, 40, 50, 60], v=(6, 50, 10)),
    dict(stem="A school's online homework site had {v} registered users one month "
              "after the school began tracking them. At the end of each month, the "
              "number of registered users was {pct} more than at the end of the "
              "month before. Which equation models the number of registered users, "
              "u, m months after the school began tracking them?",
         lhs="u = ", var="m", rates=[20, 25, 40, 50, 75], v=(10, 80, 10)),
    dict(stem="When a computer virus was detected, the number of infected computers "
              "was growing quickly. Suppose that the number of infected computers at "
              "the end of each day after the virus was detected was {pct} more than "
              "the number at the end of the day before, and that {v} computers were "
              "infected at the end of the first day. Which equation gives the number "
              "of infected computers, k, d days after the virus was detected?",
         lhs="k = ", var="d", rates=[50, 75, 150, 200, 250], v=(10, 90, 10)),
    dict(stem="A farmer counted the aphids on a plant in a field each day. The number "
              "of aphids at the end of each day was {pct} more than the number at the "
              "end of the previous day, and at the end of the first day of the count "
              "there were {v} aphids on the plant. If p is the number of aphids on "
              "the plant d days after the count began, which equation represents "
              "this situation?",
         lhs="p = ", var="d", rates=[20, 25, 40, 50, 60], v=(6, 40, 10)),
    dict(stem="A start-up company tracked how many customers it had at the end of "
              "each quarter. At the end of each quarter, it had {pct} more customers "
              "than at the end of the previous quarter, and it had {v} customers at "
              "the end of the first quarter it tracked. Which equation models the "
              "number of customers, n, q quarters after the company began tracking "
              "its customers?",
         lhs="n = ", var="q", rates=[25, 40, 50, 60, 75], v=(10, 80, 10)),
]


def exp_anchor_alt1(rng: random.Random, seed: int, *, ctx=None, r=None, v=None,
                    wrongs=None) -> object:
    """exp_anchor in new situations: the count one period in, worked back to t = 0."""
    d = _ctx(ANCHOR_CTX, rng, ctx)
    r = q(r if r is not None else Q(rng.choice(d["rates"]), 100))
    if r == 1:
        raise ItemError("a rise of exactly 100% degenerates one of the options")
    lo, hi, step = d["v"]
    v = int(v if v is not None else rng.randrange(lo, hi) * step)
    factor = 1 + r
    start = q(v) / factor
    if start.denominator != 1 or start <= 0:
        raise ItemError("the starting count must be a whole number")
    lhs, x = d["lhs"], d["var"]
    key = f"{lhs}{num(start)}({dec(factor)})^{x}"
    pool = {
        "wrong_factor": ("read the percent as the factor itself",
                         pair(f"{lhs}{num(start)}({dec(r)})^{x}", start, r)),
        "given_value": ("used the count one period in as the starting count",
                        pair(f"{lhs}{num(v)}({dec(factor)})^{x}", v, factor)),
        "given_wrong": ("used the later count and read the percent as the factor",
                        pair(f"{lhs}{num(v)}({dec(r)})^{x}", v, r)),
        "double": ("doubled the factor instead of adding the percent to 1",
                   pair(f"{lhs}{num(start)}({dec(2 * r)})^{x}", start, 2 * r)),
    }
    order = ["wrong_factor", "given_value", "given_wrong", "double"]
    stem = d["stem"].format(pct=_pct(r), v=num(v))
    why = (f"A rise of {_pct(r)} multiplies by {dec(factor)}, so the starting count "
           f"was {num(v)}/{dec(factor)} = {num(start)}.")
    P = {"kind": "nlf_exp_anchor_alt1", "v": v,
         "factor": [factor.numerator, factor.denominator]}
    return text_item("nlfunc.exp_anchor_alt1", "working an exponential back to its start",
                     "hard", seed, stem, key, sig(start, factor),
                     pick(pool, order, wrongs), rng, P, why)


# ========================================== exp_reach: the equation to solve
#
# The stem prints exactly two numbers besides the percent: the amount now and
# the amount to be reached, and the second is always the larger.

REACH_CTX = [
    dict(stem="Marisol deposits ${a} into a savings account that earns {pct} interest "
              "compounded annually. She makes no other deposits or withdrawals. Which "
              "equation can be used to find the number of years, t, it will take for "
              "the account balance to reach ${b}?",
         a=(2, 19, 500), gap=(1, 6, 500), rates=(2, 7)),
    dict(stem="A hospital had {a} patient visits this year. The hospital expects the "
              "number of patient visits to increase by {pct} each year. Which equation "
              "can be solved to find t, the number of years until the hospital has {b} "
              "patient visits in a year?",
         a=(20, 61, 1000), gap=(2, 9, 2000), rates=(2, 6)),
    dict(stem="A farm harvested {a} bushels of wheat this year. If the size of the "
              "harvest increases by {pct} each year, which equation could be used to "
              "find the number of years, t, until the yearly harvest is {b} bushels?",
         a=(10, 41, 500), gap=(2, 9, 500), rates=(2, 6)),
    dict(stem="This year, {a} runners entered a city marathon. The organizers predict "
              "that the number of entrants will grow by {pct} per year. Which of the "
              "following equations can be used to estimate t, the number of years it "
              "will take for the marathon to have {b} entrants?",
         a=(8, 31, 500), gap=(2, 9, 500), rates=(3, 9)),
    dict(stem="A culture contains {a} bacteria, and the number of bacteria increases "
              "by {pct} every hour. Which equation can be used to find the number of "
              "hours, t, it will take for the culture to contain {b} bacteria?",
         a=(4, 19, 500), gap=(2, 9, 500), rates=(5, 13)),
    dict(stem="A data center currently stores {a} terabytes of data. The amount of "
              "data it stores is expected to grow by {pct} each month. Which equation "
              "can be used to estimate the number of months, t, until the data center "
              "stores {b} terabytes of data?",
         a=(4, 19, 50), gap=(2, 9, 50), rates=(3, 10)),
    dict(stem="Enrollment at a community college is currently {a} students and is "
              "projected to rise by {pct} per year. To estimate how many years, t, it "
              "will take for enrollment to reach {b} students, which of the following "
              "equations could be solved?",
         a=(8, 31, 500), gap=(2, 7, 500), rates=(2, 6)),
    dict(stem="An art museum had {a} visitors last year, and its director predicts "
              "that the number of visitors will increase by {pct} each year. Which "
              "equation can be used to find t, the number of years after last year "
              "until the museum has {b} visitors in a year?",
         a=(40, 121, 1000), gap=(2, 9, 5000), rates=(2, 8)),
    dict(stem="A town library's collection includes {a} books. The library plans to "
              "increase the size of its collection by {pct} each year. Which equation "
              "can be used to find the number of years, t, it will take for the "
              "collection to reach {b} books?",
         a=(12, 41, 1000), gap=(1, 6, 2000), rates=(2, 7)),
]


def exp_reach_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, r=None,
                   wrongs=None) -> object:
    """exp_reach in new situations: which equation would be solved for t?"""
    d = _ctx(REACH_CTX, rng, ctx)
    lo, hi, step = d["a"]
    a = int(a if a is not None else rng.randrange(lo, hi) * step)
    glo, ghi, gstep = d["gap"]
    b = int(b if b is not None else a + rng.randrange(glo, ghi) * gstep)
    rlo, rhi = d["rates"]
    r = q(r if r is not None else Q(rng.randrange(rlo, rhi), 100))
    if b <= a or b > 2 * a:
        raise ItemError("the target must be above the current amount, within doubling")
    factor = 1 + r
    key = f"{num(b)} = {num(a)}({dec(factor, 2)})^t"
    pool = {
        "swapped_raw": ("wrote the equation backwards and used the percent as the "
                        "factor", pair(f"{num(a)} = {num(b)}({dec(r, 2)})^t", a, b, r)),
        "swapped_percent": ("wrote the equation backwards and used the percent as a "
                            "whole number", pair(f"{num(a)} = {num(b)}({num(100 * r)})^t",
                                                 a, b, 100 * r)),
        "raw": ("used the percent itself as the growth factor",
                pair(f"{num(b)} = {num(a)}({dec(r, 2)})^t", b, a, r)),
        "swapped": ("wrote the equation with the two amounts the wrong way round",
                    pair(f"{num(a)} = {num(b)}({dec(factor, 2)})^t", a, b, factor)),
    }
    order = ["swapped_raw", "swapped_percent", "raw", "swapped"]
    why = (f"Starting at {num(a)} and multiplying by {dec(factor, 2)} each period gives "
           f"{num(a)}({dec(factor, 2)})^t, and that reaches {num(b)}.")
    P = {"kind": "nlf_exp_reach_alt1", "a": a, "b": b,
         "factor": [factor.numerator, factor.denominator]}
    return text_item("nlfunc.exp_reach_alt1", "the equation a growth question would solve",
                     "hard", seed, d["stem"].format(a=num(a), b=num(b), pct=_pct(r)),
                     key, sig(b, a, factor), pick(pool, order, wrongs), rng, P, why)


# ==================================== interpret_rate: the unit of d is scaled
#
# One unit of the model's input is `step` of the unit the sentences count in:
# a thousand feet, ten meters, sixty minutes, seven days, a 25-cent rise.

RATE_CTX = [
    dict(stem="P(h) = {a}({b})^h The function P models the air pressure, in inches of "
              "mercury, at an altitude h above sea level, where h is in thousands of "
              "feet. Which of the following does the model predict?",
         say="For every increase of {n} {unit} in altitude, the air pressure decreases "
             "by {x}.",
         step=1000, one="foot", many="feet", a=(29, 31), rates=(3, 6)),
    dict(stem="A scientist models the intensity of sunlight below the surface of a "
              "lake with the function I(d) = {a}({b})^d, where I(d) is the intensity, "
              "in watts per square meter, and d is the depth below the surface, in "
              "tens of meters. According to the model, which statement is true?",
         say="For every increase of {n} {unit} in depth, the intensity of the sunlight "
             "decreases by {x}.",
         step=10, one="meter", many="meters", a=(16, 23, 50), rates=(30, 61)),
    dict(stem="The value V, in dollars, of a certain used car is modeled by "
              "V(m) = {a}({b})^m, where m is the distance the car has been driven, in "
              "tens of thousands of miles. Which of the following best describes how "
              "the car's value changes, according to the model?",
         say="For every increase of {n} {unit} in the distance driven, the value of "
             "the car decreases by {x}.",
         step=10000, one="mile", many="miles", a=(24, 81, 500), rates=(6, 16)),
    dict(stem="T(e) = {a}({b})^e Ecologists used the function T to model the number of "
              "tree species growing on a mountain at an elevation e above the "
              "mountain's base, where e is in hundreds of meters. Which of the "
              "following does the model predict?",
         say="For every increase of {n} {unit} in elevation, the number of tree "
             "species decreases by {x}.",
         step=100, one="meter", many="meters", a=(60, 151), rates=(5, 21)),
    dict(stem="C(t) = {a}({b})^t The function C estimates the concentration, in "
              "milligrams per liter, of a medicine in a patient's blood t hours after "
              "the patient takes a dose. Which statement is the best interpretation "
              "of the model?",
         say="The concentration of the medicine decreases by {x} {per} after the "
             "dose.",
         step=60, one="minute", many="minutes", a=(20, 81), rates=(15, 41)),
    dict(stem="A transit agency models the number of daily riders on a bus route by "
              "R(q) = {a}({b})^q, where q is the number of 25-cent increases in the "
              "fare. Based on the model, which of the following is true?",
         say="For every increase of {n} {unit} in the fare, the number of daily riders "
             "decreases by {x}.",
         step=25, one="cent", many="cents", a=(15, 61, 100), rates=(4, 13)),
    dict(stem="U(w) = {a}({b})^w The function U models the number of daily players of "
              "a mobile game w weeks after an update to the game was released. Which "
              "of the following does the model predict?",
         say="The number of daily players decreases by {x} {per} after the update.",
         step=7, one="day", many="days", a=(10, 41, 500), rates=(8, 26)),
    dict(stem="A farmer applied a pesticide to a field. The amount of pesticide "
              "remaining in the soil, in milligrams per kilogram of soil, is modeled "
              "by A(y) = {a}({b})^y, where y is the number of years since the "
              "pesticide was applied. Which of the following does the model predict?",
         say="The amount of pesticide remaining in the soil decreases by {x} {per} "
             "after the pesticide was applied.",
         step=12, one="month", many="months", a=(20, 91), rates=(20, 51)),
]


def interpret_rate_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, r=None,
                        wrongs=None) -> object:
    """interpret_rate in new situations: the base is a percent per scaled unit."""
    d = _ctx(RATE_CTX, rng, ctx)
    step = d["step"]
    lim = d["a"]
    a = int(a if a is not None else rng.randrange(lim[0], lim[1]) *
            (lim[2] if len(lim) > 2 else 1))
    r = q(r if r is not None else Q(rng.randrange(*d["rates"]), 100))
    base = 1 - r
    if base <= 0:
        raise ItemError("the model must still be positive")

    def say(n, x):
        unit = d["one"] if n == 1 else d["many"]
        per = f"each {d['one']}" if n == 1 else f"every {num(n)} {d['many']}"
        return d["say"].format(n=num(n), unit=unit, x=x, per=per)

    key = say(step, _pct(r))
    pool = {
        "one_metre_pct": ("attached the per-step percent to a single unit",
                          pair(say(1, _pct(r)), 1, "percent")),
        "one_metre_count": ("read the coefficient as the amount lost, and lost each "
                            "single unit", pair(say(1, num(a)), 1, "count")),
        "step_count": ("read the coefficient as the amount lost per step",
                       pair(say(step, num(a)), step, "count")),
    }
    order = ["one_metre_pct", "one_metre_count", "step_count"]
    why = (f"Each increase of 1 in the input multiplies the amount by {dec(base, 2)}, "
           f"a loss of {_pct(r)}, and 1 in the input is {num(step)} {d['many']}.")
    P = {"kind": "nlf_interpret_rate_alt1", "a": a, "r": [r.numerator, r.denominator],
         "step": step}
    return text_item("nlfunc.interpret_rate_alt1", "a rate whose unit is scaled",
                     "medium", seed, d["stem"].format(a=num(a), b=dec(base, 2)), key,
                     sig(step, "percent"), pick(pool, order, wrongs), rng, P, why)


# ============================== graph_context: a modelled curve, read off

START_CTX = [
    dict(stem="The graph shows the estimated value, in dollars, of a car x years after "
              "it was purchased. What was the estimated value of the car, in dollars, "
              "when it was purchased?",
         xlabel="Years after purchase", ylabel="Value (dollars)", time="years",
         a=[16, 20, 24, 28, 32, 36], scale=1000, base=(85, 93), span=10, xstep=2),
    dict(stem="A biologist modeled the number of bacteria in a sample x hours after an "
              "experiment began, as shown in the graph. According to the model, how "
              "many bacteria were in the sample when the experiment began?",
         xlabel="Hours after start", ylabel="Number of bacteria", time="hours",
         a=[2, 3, 4, 5, 6], scale=800, base=(106, 113), span=6, xstep=1),
    dict(stem="The graph models the number of visitors to a national park each year, "
              "x years after {y0}. Based on the model, how many visitors did the park "
              "have in {y0}?",
         xlabel="Years after {y0}", ylabel="Visitors per year", time="years",
         a=[2, 3, 4, 5, 6], scale=40000, base=(103, 108), span=10, xstep=2),
    dict(stem="The graph shows the amount of a medication, in milligrams, in a "
              "patient's bloodstream x hours after the medication was given. How many "
              "milligrams of the medication were in the patient's bloodstream when it "
              "was given?",
         xlabel="Hours after dose", ylabel="Medication (milligrams)", time="hours",
         a=[5, 6, 7, 8, 10, 12], scale=40, base=(80, 91), span=10, xstep=2),
    dict(stem="The graph shows the number of subscribers to a streaming service x "
              "months after the service launched. According to the graph, how many "
              "subscribers did the service have when it launched?",
         xlabel="Months after launch", ylabel="Number of subscribers", time="months",
         a=[3, 4, 5, 6, 8], scale=4000, base=(106, 113), span=6, xstep=1),
    dict(stem="Researchers modeled the area of a rain forest region, in square "
              "kilometers, x years after {y0}. The graph shows the model. According to "
              "the model, what was the area of the region, in square kilometers, in "
              "{y0}?",
         xlabel="Years after {y0}", ylabel="Area (square kilometers)", time="years",
         a=[2, 3, 4, 5, 6, 8], scale=4000, base=(94, 97), span=10, xstep=2),
    dict(stem="A conservation program began at a lake. The graph models the number of "
              "fish in the lake x years after the program began. How many fish does "
              "the model estimate were in the lake when the program began?",
         xlabel="Years after program began", ylabel="Number of fish", time="years",
         a=[3, 4, 5, 6, 8, 9], scale=400, base=(103, 108), span=10, xstep=2),
    dict(stem="A school district's enrollment has been falling. The graph models the "
              "number of students enrolled in the district x years after {y0}. What "
              "does the model estimate the district's enrollment was in {y0}?",
         xlabel="Years after {y0}", ylabel="Number of students", time="years",
         a=[3, 4, 5, 6, 8], scale=4000, base=(93, 97), span=10, xstep=2),
]


def graph_context_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, base=None,
                       y0=None, wrongs=None) -> object:
    """graph_context's starting value, read off growth and decay curves in new places."""
    d = _ctx(START_CTX, rng, ctx)
    a = int(a if a is not None else rng.choice(d["a"]) * d["scale"])
    base = q(base if base is not None else Q(rng.randrange(*d["base"]), 100))
    y0 = int(y0 if y0 is not None else rng.randrange(1990, 2016))
    span, xstep = d["span"], d["xstep"]
    if a % 4:
        raise ItemError("the starting value must sit on a gridline")
    # the starting value is four gridlines up, so a reader can count to it
    step = a // 4
    end = a * float(base) ** span
    top = step * int(max(a, end) / step + 0.999)
    if top <= a:
        top = a + step
    if top > 8 * step:
        raise ItemError("the curve would run off the top of the drawn window")
    key = q(a)

    def fnc(x, a=a, base=float(base)):
        return a * base ** x

    fig = context_curve(fnc, 0, span, 0, top, xlabel=d["xlabel"].format(y0=year(y0)),
                        ylabel=d["ylabel"], xstep=xstep, ystep=step, dots=[(0, a)])
    gridline = q(step)
    pool = {
        "later": (f"read the curve at x = 4, four {d['time']} along, instead of at "
                  f"x = 0", q(round(a * float(base) ** 4 / step) * step)),
        "scale": ("misread the vertical scale by a factor of ten", q(a) / 10),
        "origin": ("read the value where the axes meet", q(0)),
        "span": (f"gave the number of {d['time']} the graph covers", q(span)),
    }
    order = ["later", "scale", "origin", "span"]
    mistakes = [m for m in pick(pool, order, wrongs)
                if abs(q(m.value) - key) >= gridline and q(m.value) > 0]
    if len({q(m.value) for m in mistakes}) < 3:
        raise ItemError("fewer than three named wrong answers survive the gridlines")
    stem = d["stem"].format(y0=year(y0))
    why = (f"x = 0 is the start, and the curve meets the vertical axis at {num(a)}, so "
           f"the model's starting value is {num(a)}.")
    P = {"kind": "nlf_graph_context_alt1", "mode": "start", "a": a,
         "base": [base.numerator, base.denominator], "span": span, "step": step}
    return value_item("nlfunc.graph_context_alt1", "a starting value read off a graph",
                      "easy", seed, stem, key, mistakes, rng, P, why, figure=fig,
                      signed=False)


# Each peak context: the curve is top − k(x − peak)², reaching 0 at xmax and still
# above the axis at x = 0, as in the original. For the two projectiles k is 16
# (feet and seconds), so the drawn flight is a real one.
PEAK_CTX = [
    dict(stem="A model rocket is launched upward from the roof of a building. The graph "
              "shows the rocket's height above the ground, in feet, x seconds after it "
              "was launched. Which of the following is closest to the time, in "
              "seconds, at which the rocket reaches its greatest height?",
         xlabel="Time (seconds)", ylabel="Height (feet)", physics=True,
         xmax=[7, 8, 9, 10], xstep=1, peak=[2, 3, 4]),
    dict(stem="The graph models the height above a beach, in feet, of a ball x seconds "
              "after it is thrown upward from the edge of a cliff. According to the "
              "model, which of the following is closest to the number of seconds "
              "after the ball is thrown at which the ball is highest?",
         xlabel="Time (seconds)", ylabel="Height above beach (feet)", physics=True,
         xmax=[6, 7, 8, 9], xstep=1, peak=[2, 3]),
    dict(stem="An agricultural scientist modeled the yield of a corn crop, in bushels "
              "per acre, as a quadratic function of the amount of nitrogen fertilizer "
              "applied, in pounds per acre. The model is graphed. Which of the "
              "following is closest to the amount of fertilizer, in pounds per acre, "
              "that gives the greatest yield?",
         xlabel="Fertilizer (pounds per acre)", ylabel="Yield (bushels per acre)",
         xmax=[300, 350, 400], xstep=50, peak=[100, 125, 150, 175], top=(15, 23, 10),
         ystep=20),
    dict(stem="The graph shows the number of people at a public beach x hours after "
              "6:00 a.m. on a summer day. Which of the following is closest to the "
              "number of hours after 6:00 a.m. at which the number of people at the "
              "beach is greatest?",
         xlabel="Hours after 6:00 a.m.", ylabel="Number of people", xmax=[12, 14, 16],
         xstep=2, peak=[4, 5, 6, 7], top=(6, 19, 50), ystep=100),
    dict(stem="A company's monthly profit, in thousands of dollars, is modeled as a "
              "quadratic function of the amount it spends on advertising each month, "
              "in thousands of dollars. The graph shows the model. Which of the "
              "following is closest to the amount, in thousands of dollars, that the "
              "company should spend on advertising each month to earn the greatest "
              "profit?",
         xlabel="Advertising (thousands of dollars)",
         ylabel="Profit (thousands of dollars)", xmax=[50, 60, 70], xstep=10,
         peak=[20, 25, 30],
         top=(8, 19, 5), ystep=10),
    dict(stem="Ecologists counted the bird species living at different elevations on "
              "a mountain in Ecuador. The quadratic function graphed models the number "
              "of bird species as a function of elevation, in meters. According to the "
              "model, which of the following is closest to the elevation, in meters, "
              "at which the number of bird species is greatest?",
         xlabel="Elevation (meters)", ylabel="Number of bird species",
         xmax=[3500, 4000, 4500],
         xstep=500, peak=[1000, 1250, 1500, 1750], top=(4, 13, 50), ystep=100),
    dict(stem="Tickets for a summer festival went on sale several weeks before the "
              "festival. "
              "The graph models the number of tickets sold each day, x days after "
              "tickets went on sale. Which of the following is closest to the number "
              "of days after tickets went on sale at which daily ticket sales were "
              "greatest?",
         xlabel="Days after tickets went on sale", ylabel="Tickets sold per day",
         xmax=[25, 30, 35], xstep=5, peak=[10, 11, 12, 13, 14, 15, 16], top=(8, 21, 50),
         ystep=200),
]


def graph_context_alt2(rng: random.Random, seed: int, *, ctx=None, peak=None, top=None,
                       xmax=None, wrongs=None) -> object:
    """graph_context's peak: where a drawn quadratic model is greatest, in new places."""
    d = _ctx(PEAK_CTX, rng, ctx)
    xmax = int(xmax if xmax is not None else rng.choice(d["xmax"]))
    peak = int(peak if peak is not None else rng.choice(d["peak"]))
    xstep = d["xstep"]
    if d.get("physics"):
        # a free flight under gravity: 16 feet per second per second
        top = int(top if top is not None else 16 * (xmax - peak) ** 2)
        ystep = 50 if top <= 450 else 100
        if top - 16 * peak ** 2 > 400:
            raise ItemError("a launch from higher than 400 feet is not a roof or a "
                            "cliff a reader would believe")
    else:
        lo, hi, unit = d["top"]
        top = int(top if top is not None else rng.randrange(lo, hi) * unit)
        ystep = d["ystep"]
    if not (2 * xstep <= peak <= xmax - xstep):
        raise ItemError("the peak must sit inside the drawn window")
    k = Q(top) / Q((xmax - peak) ** 2)                      # the curve reaches 0 at xmax
    if top - k * peak ** 2 <= 0:
        raise ItemError("the curve must still be above the axis at the left edge")
    ytop = ystep * int((top + ystep / 2) / ystep + 0.999)

    def fnc(x, k=float(k), peak=peak, top=top):
        return top - k * (x - peak) ** 2

    fig = context_curve(fnc, 0, xmax, 0, ytop, xlabel=d["xlabel"], ylabel=d["ylabel"],
                        xstep=xstep, ystep=ystep)
    key = q(peak)
    pool = {
        "height": ("gave the greatest value rather than the input at which it happens",
                   q(top)),
        "far_end": ("read the far end of the horizontal axis", q(xmax)),
        "first_mark": ("read the first gridline instead of the peak", q(xstep)),
        "half_top": ("halved the greatest value", q(top) / 2),
    }
    order = ["height", "far_end", "first_mark", "half_top"]
    mistakes = [m for m in pick(pool, order, wrongs)
                if abs(q(m.value) - key) >= xstep and q(m.value).denominator == 1]
    if len({q(m.value) for m in mistakes}) < 3:
        raise ItemError("fewer than three named wrong answers survive the gridlines")
    why = (f"The curve is highest at x = {num(peak)}, so that is the input at which the "
           f"modeled amount is greatest; the greatest amount itself is about "
           f"{num(top)}.")
    P = {"kind": "nlf_graph_context_alt2", "mode": "peak", "peak": peak, "top": top,
         "xmax": xmax, "xstep": xstep}
    return value_item("nlfunc.graph_context_alt2", "where a modelled curve peaks", "easy",
                      seed, d["stem"], key, mistakes, rng, P, why, figure=fig,
                      signed=False)


# =========================== interpret_value: what f(a) = v is saying, anew

VALUE_CTX = [
    dict(name="club", rule="M(t) = {a}({b})^t", fn="M",
         stem="The function {rule} gives the estimated number of members of a hiking "
              "club t years after the club was founded. What is the best "
              "interpretation of the statement “M({t}) is approximately equal to "
              "{v}” in this context?",
         key="{t} years after the club was founded, the estimated number of members "
             "is approximately {v}.",
         wrong={
             "total": "{t} years after the club was founded, the estimated number of "
                      "members will have increased by a total of approximately {v}.",
             "times": "When the estimated number of members is approximately {v}, it "
                      "is {t} times the estimated number of members the year before.",
             "percent": "When the estimated number of members is approximately {v}, "
                        "it is {t}% greater than the estimated number of members the "
                        "year before."},
         a=(8, 41, 100), b=(103, 116), t=(3, 9)),
    dict(name="bees", rule="B(w) = {a}({b})^w", fn="B",
         stem="A beekeeper installed a new hive. The function {rule} models the number "
              "of bees in the hive w weeks after it was installed, for the first 10 "
              "weeks. Which statement is the best interpretation of B({t}) ≈ {v} in "
              "this context?",
         key="{t} weeks after the hive was installed, the estimated number of bees in "
             "the hive is approximately {v}.",
         wrong={
             "percent": "When the estimated number of bees in the hive is "
                        "approximately {v}, it is {t}% greater than the number the "
                        "week before.",
             "total": "{t} weeks after the hive was installed, the estimated number of "
                      "bees in the hive has increased by a total of approximately {v}.",
             "times": "When the estimated number of bees in the hive is approximately "
                      "{v}, it is {t} times the number the week before."},
         a=(20, 81, 100), b=(110, 131), t=(2, 8)),
    dict(name="medicine", rule="C(h) = {a}({b})^h", fn="C",
         stem="The function {rule} models the concentration, in milligrams per liter, "
              "of a medication in a patient's bloodstream h hours after the patient "
              "received a dose. What is the best interpretation of the statement "
              "“C({t}) is approximately equal to {v}” in this context?",
         key="{t} hours after the dose, the concentration of the medication is "
             "approximately {v} milligrams per liter.",
         wrong={
             "decrease": "{t} hours after the dose, the concentration of the "
                         "medication has decreased by approximately {v} milligrams "
                         "per liter.",
             "swap": "{v} hours after the dose, the concentration of the medication "
                     "is approximately {t} milligrams per liter.",
             "swap_decrease": "{v} hours after the dose, the concentration of the "
                              "medication has decreased by approximately {t} "
                              "milligrams per liter."},
         a=(40, 121, 1), b=(70, 91), t=(2, 6)),
    dict(name="laptop", rule="V(t) = {a}({b})^t", fn="V",
         stem="The value of a laptop computer t years after it was purchased is "
              "modeled by the function {rule}, where V(t) is the value in dollars. "
              "Which statement is the best interpretation of V({t}) ≈ {v} in this "
              "context?",
         key="{t} years after the laptop was purchased, its estimated value is "
             "approximately ${v}.",
         wrong={
             "decrease": "{t} years after the laptop was purchased, its estimated "
                         "value has decreased by approximately ${v}.",
             "swap": "{v} years after the laptop was purchased, its estimated value is "
                     "approximately ${t}.",
             "swap_decrease": "{v} years after the laptop was purchased, its "
                              "estimated value has decreased by approximately ${t}."},
         a=(8, 25, 100), b=(70, 91), t=(2, 5)),
    dict(name="kick", rule="h(t) = {MINUS}16t² + {b}t + {a}", fn="h",
         stem="A soccer player punts a ball. The function {rule} models the height, "
              "in feet, of the ball t seconds after it is punted. Which statement best "
              "interprets the equation h({t}) = {v}?",
         key="The height of the ball {t} {sec_t} after it is punted is {v} {ft_v}.",
         wrong={
             "swap": "The height of the ball {v} {sec_v} after it is punted is {t} "
                     "{ft_t}.",
             "speed": "The speed of the ball {t} {sec_t} after it is punted is {v} "
                      "{ft_v} per second.",
             "times": "The height of the ball {t} {sec_t} after it is punted is {v} "
                      "times its height when it was punted."},
         a=(2, 5), b=(40, 71), t=(1, 4)),
]
VALUE_REASON = {
    "total": "read the output as the total increase rather than the value itself",
    "times": "read the input as a multiplier of the previous value",
    "percent": "read the input as a percent increase over the previous value",
    "decrease": "read the output as the amount lost rather than the amount left",
    "swap": "swapped the input and the output",
    "swap_decrease": "swapped the input and the output and read the output as the "
                     "amount lost",
    "speed": "read the output as a speed rather than a height",
}


def interpret_value_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                         t=None, wrongs=None) -> object:
    """interpret_value in new situations: the statement f(t) = v, read in words."""
    d = _ctx(VALUE_CTX, rng, ctx)
    f = {"MINUS": MINUS}
    if d["name"] == "kick":
        a = q(a if a is not None else rng.randrange(*d["a"]))
        b = q(b if b is not None else rng.randrange(*d["b"]))
        tt = q(t if t is not None else Q(rng.randrange(*d["t"]), 2))
        v = -16 * tt ** 2 + b * tt + a
        if v <= a or v.denominator != 1:
            raise ItemError("the ball must be above its punt height, at a whole foot")
        vnum = v
        f.update(rule=d["rule"].format(MINUS=MINUS, a=num(a), b=num(b)), t=dec(tt),
                 v=num(v),
                 sec_t="second" if tt == 1 else "seconds",
                 sec_v="second" if v == 1 else "seconds",
                 ft_t="foot" if tt == 1 else "feet",
                 ft_v="foot" if v == 1 else "feet")
        inputs = {"a": [a.numerator, a.denominator], "b": [b.numerator, b.denominator]}
    else:
        lo, hi, unit = d["a"]
        a = int(a if a is not None else rng.randrange(lo, hi) * unit)
        b = q(b if b is not None else Q(rng.randrange(*d["b"]), 100))
        tt = q(t if t is not None else rng.randrange(*d["t"]))
        exact = q(a) * b ** int(tt)
        if not unambiguous(exact, 1):
            raise ItemError("the printed value would sit halfway between two whole "
                            "numbers")
        vnum = q((exact + Q(1, 2)).__floor__())
        if vnum == a or vnum <= 0 or vnum == tt:
            raise ItemError("the printed value must have moved")
        f.update(rule=d["rule"].format(a=num(a), b=dec(b, 2)), t=num(tt), v=num(vnum))
        inputs = {"a": [a, 1], "b": [b.numerator, b.denominator]}
    key = d["key"].format(**f)
    pool = {k_: (VALUE_REASON[k_],
                 pair(text.format(**f), k_, vnum if k_ in
                      ("total", "times", "percent", "decrease") else tt))
            for k_, text in d["wrong"].items()}
    order = list(d["wrong"])
    why = (f"{d['fn']}({f['t']}) is the output when the input is {f['t']}, so the "
           f"model's value at that input is {f['v']}.")
    P = {"kind": "nlf_interpret_value_alt1", "ctx": d["name"],
         "t": [tt.numerator, tt.denominator], **inputs}
    return text_item("nlfunc.interpret_value_alt1", "what a function value says", "easy",
                     seed, d["stem"].format(**f), key, sig("value", vnum),
                     pick(pool, order, wrongs), rng, P, why)
