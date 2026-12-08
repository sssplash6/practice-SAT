"""Wave m2 siblings: the same mathematics as an original, in new situations.

Each template here is `<original>_alt1` for one original whose stem had one or
two sentence frames. The mathematics, the difficulty and the named wrong
answers are the original's (an original with several modes contributes the
mode that carries a situation). What changes is the situation and the shape of
the sentence. Nothing here is imported by an original template, and no list or
helper an original uses is touched, so the original's items at every seed are
unchanged.

Where the options are numbers printed in ascending order, the three wrong
answers are chosen from a named pool that has misconceptions on both sides of
the key (`_balanced`), so the key's letter moves with the mathematics rather
than with a separate shuffle.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ..common import (MINUS, dec, num, pair, pick, q, sig, text_item, value_item,
                      year)
from ..figures import context_curve

__all__ = ["build_square_alt1", "exp_model_alt1_alt1", "graph_read_alt1",
           "graph_values_alt1", "y_intercept_easy2_alt1", "exp_constants_alt1",
           "interpret_initial_alt1", "solve_value_alt1"]


def _ctx(pool: list, rng: random.Random, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


def _pct(r) -> str:
    r = q(r) * 100
    return (num(r) if r.denominator == 1 else dec(r)) + "%"


def _balanced(key, pool: list, rng: random.Random, signed: bool = True) -> list:
    """Three named wrong answers, some below the key and some above.

    `pool` is a list of Mis. Values that equal the key or each other, or that
    a measure cannot take, are dropped. How many sit below the key is drawn
    evenly from 0 to 3, and a draw the pool cannot fill is rejected (the
    registry redraws), so the key is not always the smallest or the largest
    option.
    """
    key = q(key)
    seen, below, above = {key}, [], []
    for m in pool:
        if m.value is None:
            continue
        v = q(m.value)
        if v in seen or (not signed and v <= 0):
            continue
        seen.add(v)
        (below if v < key else above).append(m)
    nb = rng.randint(0, 3)
    if nb > len(below) or 3 - nb > len(above):
        # the registry redraws, so every letter is reached about equally often
        raise ItemError("this draw cannot put the key in the letter it drew")
    return rng.sample(below, nb) + rng.sample(above, 3 - nb)


# ============================================ build_square: a grown perimeter
#
# One square has side x; a second square's perimeter is d greater, so each of
# its sides is d/4 longer and its area is (x + d/4)². The wrong answers are the
# original's: the whole difference added to the side, the side multiplied by
# the difference, both, and a quarter added outside the square.

SQUARE_CTX = [
    dict(stem="{who} has a square vegetable bed with sides that are x feet long. She "
              "plans to build a second square bed with a perimeter {d} feet greater "
              "than the perimeter of the first bed. Which function A gives the area, "
              "in square feet, of the second bed?", f="A", k=(1, 16)),
    dict(stem="A square photograph has a side length of x inches. It is placed in a "
              "square frame whose outer edge has a perimeter {d} inches greater than "
              "the perimeter of the photograph. Which function gives the area g(x), "
              "in square inches, enclosed by the outer edge of the frame?", f="g",
         k=(1, 9)),
    dict(stem="The side length of a square patio is x meters. A builder will replace "
              "it with a square patio whose perimeter is {d} meters greater than the "
              "perimeter of the current patio. If f(x) is the area of the new patio, "
              "in square meters, which of the following defines f?", f="f", k=(1, 7)),
    dict(stem="In a city plan, a square park has sides of length x meters. A second "
              "square park in the plan has a perimeter that exceeds the perimeter of "
              "the first park by {d} meters. Which function P gives the area of the "
              "second park, in square meters?", f="P", k=(5, 60)),
    dict(stem="For a quilt, {who} cut a square piece of fabric with a side length of "
              "x centimeters. She then cut a larger square piece whose perimeter is "
              "{d} centimeters more than the perimeter of the first piece. If h(x) is "
              "the area, in square centimeters, of the larger piece, which equation "
              "defines h?", f="h", k=(2, 25)),
    dict(stem="A tile company makes small and large square tiles. A small tile has a "
              "side length of x centimeters, and the perimeter of a large tile is {d} "
              "centimeters greater than the perimeter of a small tile. Which function "
              "T gives the area of a large tile, in square centimeters?", f="T",
         k=(2, 20)),
    dict(stem="A farmer's square goat pen has sides that are x yards long. To give the "
              "goats more room, the farmer builds a new square pen that uses {d} more "
              "yards of fencing than the first pen. Which function gives the area "
              "A(x), in square yards, of the new pen?", f="A", k=(2, 15)),
    dict(stem="An artist's square canvas has a side length of x inches. For an "
              "exhibit, the artist paints on a second square canvas whose perimeter "
              "is {d} inches longer than the perimeter of the first canvas. The "
              "function k gives the area of the second canvas, in square inches. "
              "Which equation defines k?", f="k", k=(2, 18)),
]
GARDENERS = ["Ines", "Marisol", "Keiko", "Abena", "Lucia", "Hana", "Rosa", "Dana"]


def build_square_alt1(rng: random.Random, seed: int, *, ctx=None, d=None, who=None,
                      wrongs=None) -> object:
    """build_square in new situations: a square grown by a perimeter difference."""
    c = _ctx(SQUARE_CTX, rng, ctx)
    d = int(d if d is not None else 4 * rng.randint(*c["k"]))
    if d % 4 or d <= 0:
        raise ItemError("the side grows by a quarter of the perimeter")
    who = who or rng.choice(GARDENERS)
    s, f = d // 4, c["f"]
    key = f"{f}(x) = (x + {s})²"
    pool = {
        "perimeter_side": ("added the whole perimeter difference to the side",
                           pair(f"{f}(x) = (x + {d})²", 1, d)),
        "times_quarter": ("multiplied the side by the perimeter difference",
                          pair(f"{f}(x) = ({d}x + {s})²", d, s)),
        "times_both": ("multiplied by the perimeter difference and added it",
                       pair(f"{f}(x) = ({d}x + {d})²", d, d)),
        "plain": ("left the side unchanged and added a quarter outside the square",
                  pair(f"{f}(x) = x² + {s}", 0, s)),
    }
    order = ["perimeter_side", "times_quarter", "times_both", "plain"]
    rng.shuffle(order)
    stem = c["stem"].format(d=num(d), who=who)
    P = {"kind": "nlf_build_square_alt1", "d": d}
    return text_item("nlfunc.build_square_alt1", "an area from a grown perimeter",
                     "medium", seed, stem, key, sig(1, s), pick(pool, order, wrongs),
                     rng, P, f"A perimeter {d} greater means each of the 4 sides is "
                     f"{d}/4 = {s} longer, so {f}(x) = (x + {s})².")


# =============================== exp_model_alt1: a rise of more than 100%
#
# The starting count is always the first number printed, and the percent is
# the only percent, so the model is start(1 + r)^t.

GROWTH_CTX = [
    dict(stem="A new mobile game had {a} players on the day it was released. For the "
              "next 6 days, the number of players at the end of each day was {pct} "
              "more than the number at the end of the day before. Which equation "
              "models the number of players, P, d days after the release day, where "
              "d ≤ 6?", lhs="P = ", var="d"),
    dict(stem="{a} people had signed up for a free online course when registration "
              "opened. A model predicts that at the end of each week of registration, "
              "the number of sign-ups had grown by {pct} of the number at the end of "
              "the previous week. If N is the predicted number of sign-ups w weeks "
              "after registration opened, which equation represents the model for "
              "w ≤ 4?", lhs="N = ", var="w"),
    dict(stem="In a laboratory, a colony of fruit flies started with {a} flies. Each "
              "week for 5 weeks, the number of flies increased by {pct}. Which equation "
              "gives the number of flies, F, in the colony w weeks after it started, "
              "for w ≤ 5?", lhs="F = ", var="w"),
    dict(stem="A photo posted by a city's tourism office had {a} shares when it was "
              "first posted. According to a model, the number of shares grew by {pct} "
              "each hour for the next 8 hours. Which equation best represents the "
              "number of shares, S, h hours after the photo was posted, where h ≤ 8?",
         lhs="S = ", var="h"),
    dict(stem="Students tracking how a story spread through their school found that "
              "{a} students had heard it by Monday morning. They estimate that each "
              "day after that, through Friday, the number of students who had heard "
              "it was {pct} greater than the day before. Which equation models the "
              "number of students, R, who had heard the story d days after Monday "
              "morning, where d ≤ 4?", lhs="R = ", var="d", n=4, most=2000),
    dict(stem="An invasive vine covered {a} square meters of a park when it was "
              "discovered. Ecologists estimate that during each of the next 4 months, "
              "the area covered by the vine increased by {pct} of the area covered at "
              "the start of that month. Which equation gives the estimated area A, in "
              "square meters, covered m months after the vine was discovered, where "
              "m ≤ 4?", lhs="A = ", var="m"),
    dict(stem="Suppose that a podcast had {a} subscribers at the end of its first "
              "week, and that at the end of each later week the number of subscribers "
              "was {pct} greater than at the end of the week before. Which equation "
              "represents the number of subscribers, s, t weeks after the end of the "
              "first week, for t ≤ 5?", lhs="s = ", var="t"),
    dict(stem="When a charity's fundraising page went live, {a} donors had already "
              "given. Based on a model, the number of donors increased by {pct} each "
              "day for the next 5 days. Which of the following equations represents "
              "the model, where D is the number of donors t days after the page went "
              "live and t ≤ 5?", lhs="D = ", var="t"),
]


def exp_model_alt1_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, r=None,
                        wrongs=None) -> object:
    """exp_model_alt1 in new situations: a rise of over 100% per period."""
    d = _ctx(GROWTH_CTX, rng, ctx)
    a = int(a if a is not None else rng.randrange(12, 90))
    r = q(r if r is not None else Q(rng.randrange(110, 300, 10), 100))
    if (r * 10).denominator != 1:
        raise ItemError("the rate must print to one decimal place")
    if r == 2 or r == 1:
        raise ItemError("a rate that is a whole multiple confuses two options")
    if "most" in d and a * (1 + r) ** d["n"] > d["most"]:
        raise ItemError("the count must stay within what the situation can hold")

    def eq(base):
        return f"{d['lhs']}{num(a)}({dec(base)})^{d['var']}"
    key = eq(1 + r)
    pool = {
        "raw_rate": ("used the percent itself as the growth factor", pair(eq(r), r)),
        "whole": (f"wrote {_pct(r)} as {dec(r)} and then dropped its decimal point",
                  pair(eq(r * 10), r * 10)),
        "small": ("moved the decimal point one place too far before adding 1",
                  pair(eq(1 + r / 10), 1 + r / 10)),
    }
    pct = _pct(r)
    stem = d["stem"].format(a=num(a), pct=pct)
    P = {"kind": "nlf_exp_model_alt1_alt1", "a": a, "r": [r.numerator, r.denominator]}
    return text_item("nlfunc.exp_model_alt1_alt1",
                     "an exponential model from a percent rise", "medium", seed, stem,
                     key, sig(1 + r), pick(pool, list(pool), wrongs), rng, P,
                     f"A rise of {pct} multiplies by 1 + {dec(r)} = {dec(1 + r)}.")


# ==================================== graph_read: where a drawn height rises
#
# A height that rises to a vertex at x = h and then falls. The key is the
# interval from 0 to h; the wrong answers are the original's three.

RISE_CTX = [
    dict(stem="A toy rocket was launched from a stand. The graph shown models the "
              "rocket's height above the ground y, in meters, x seconds after it was "
              "launched. Over which of the following intervals of time was the "
              "rocket's height increasing for the entire interval?",
         ylabel="Height above ground (meters)", hs=(1, 2)),
    dict(stem="During a fireworks show, a shell was fired upward from a barge on a "
              "lake. The graph models the shell's height above the water y, in "
              "meters, x seconds after it was fired. For which interval of time did "
              "the shell's height increase during the entire interval?",
         ylabel="Height above water (meters)", hs=(2, 2)),
    dict(stem="The graph gives a model of the height y, in meters, of a ball above "
              "the ground x seconds after a student threw it upward from a balcony. "
              "During which of the following intervals was the height of the ball "
              "increasing throughout the interval?",
         ylabel="Height above ground (meters)", hs=(1, 2)),
    dict(stem="At a fall fair, a catapult on a platform launched a pumpkin into the "
              "air. The graph shown models the pumpkin's height y, in meters, above "
              "the ground x seconds after the launch. In which interval of time did "
              "the pumpkin's height increase for the whole interval?",
         ylabel="Height above ground (meters)", hs=(1, 2)),
    dict(stem="A golfer hit a ball from a tee on a cliff above a beach. The ball's "
              "height above the beach y, in meters, x seconds after it was hit is "
              "modeled by the graph shown. Which of the following is an interval of "
              "time during which the ball's height was increasing for the entire "
              "interval?",
         ylabel="Height above beach (meters)", hs=(1, 2)),
    dict(stem="A science club launched a water rocket from the roof of its school. "
              "Based on the graph, which models the rocket's height y, in meters, "
              "above the ground x seconds after launch, for which interval of time "
              "was the rocket rising during the entire interval?",
         ylabel="Height above ground (meters)", hs=(1, 2)),
    dict(stem="The height y, in meters, of a stone above the floor of a canyon x "
              "seconds after it was thrown upward from a ledge is modeled by the "
              "graph shown. For which of the following intervals was the stone moving "
              "upward for the entire interval?",
         ylabel="Height above canyon floor (meters)", hs=(1, 2)),
    dict(stem="Engineers tested a signal flare by firing it straight up from a tower. "
              "According to the graph, which shows the flare's height y, in meters, "
              "above the ground x seconds after it was fired, during which interval "
              "was the flare's height increasing for the entire interval?",
         ylabel="Height above ground (meters)", hs=(2, 2)),
]


def graph_read_alt1(rng: random.Random, seed: int, *, ctx=None, h=None, k=None,
                    wrongs=None) -> object:
    """graph_read's rising-interval question, in new situations."""
    c = _ctx(RISE_CTX, rng, ctx)
    h = int(h if h is not None else rng.randint(*c["hs"]))
    k = int(k if k is not None else rng.randrange(16, 41, 2))
    a = 5
    y0 = k - a * h * h
    z = h + math.sqrt(k / a)
    if y0 <= 0 or h + 2 >= z:
        raise ItemError("the curve must start above the ground and fall late")
    ytop = 10 * math.ceil((k + 4) / 10)
    xmax = max(6, math.ceil(z) + 1)

    def fnc(x, h=h, k=k):
        return k - 5 * (x - h) ** 2

    fig = context_curve(fnc, 0, xmax, 0, ytop, xstep=1,
                        ystep=5 if ytop <= 50 else 10, xlabel="Time (seconds)",
                        ylabel=c["ylabel"], dots=[(h, k)])

    def span(lo, hi):
        return f"From x = {lo} to x = {hi}"
    key = span(0, h)
    pool = {
        "past": ("ran the interval past the top of the curve",
                 pair(span(0, h + 2), 0, h + 2)),
        "after": ("chose an interval after the top, where the height falls",
                  pair(span(h, h + 1), h, h + 1)),
        "late": ("chose a later interval, where the height falls",
                 pair(span(h + 1, h + 2), h + 1, h + 2)),
    }
    P = {"kind": "nlf_graph_read_alt1", "h": h, "k": k}
    return text_item("nlfunc.graph_read_alt1", "reading a drawn curve", "easy", seed,
                     c["stem"], key, sig(0, h), pick(pool, list(pool), wrongs), rng,
                     P, f"The curve rises until its highest point at x = {h}, so it "
                        f"rises from x = 0 to x = {h}.", figure=fig)


# ============================== graph_values: a starting count read off a graph
#
# A count that rises to a peak and falls, drawn on whole-number gridlines; the
# question is the count at x = 0. The original's three wrong answers (the
# value where the axes meet, a later value, the greatest value) are joined by
# three more a reader of the axes makes, so the key is not always second.

START_CTX = [
    dict(stem="A marina manager modeled the number of boats docked at the marina x "
              "hours after 6:00 a.m. with the graph shown, where 0 ≤ x ≤ {span}. "
              "According to the model, how many boats were docked at the marina at "
              "6:00 a.m.?", xlabel="Hours after 6:00 a.m.", ylabel="Boats docked",
         unit="hour"),
    dict(stem="The number of hikers on a mountain trail x hours after 7:00 a.m. is "
              "modeled by the graph shown for 0 ≤ x ≤ {span}. Based on the model, "
              "what was the number of hikers on the trail at 7:00 a.m.?",
         xlabel="Hours after 7:00 a.m.", ylabel="Hikers on the trail", unit="hour"),
    dict(stem="During a snowstorm, a town kept track of how many snowplows were "
              "clearing its roads. The graph models the number of snowplows in use x "
              "hours after the storm began, where 0 ≤ x ≤ {span}. How many snowplows "
              "does the model show in use when the storm began?",
         xlabel="Hours after the storm began", ylabel="Snowplows in use", unit="hour"),
    dict(stem="For 0 ≤ x ≤ {span}, the graph shown models the number of tents at a "
              "campground x days after June 1. What is the number of tents at the "
              "campground on June 1, according to the model?",
         xlabel="Days after June 1", ylabel="Tents", unit="day"),
    dict(stem="A wildlife biologist used the graph shown to model the number of heron "
              "nests at a lake x weeks after March 1, where 0 ≤ x ≤ {span}. Based on "
              "the model, how many heron nests were at the lake on March 1?",
         xlabel="Weeks after March 1", ylabel="Heron nests", unit="week"),
    dict(stem="On a Saturday, a food bank recorded the number of volunteers working x "
              "hours after noon. The graph shown models this number for "
              "0 ≤ x ≤ {span}. According to the model, how many volunteers were "
              "working at noon?", xlabel="Hours after noon", ylabel="Volunteers",
         unit="hour"),
    dict(stem="The graph models the number of food trucks parked at a county fair x "
              "hours after 10:00 a.m. on opening day, where 0 ≤ x ≤ {span}. What "
              "number of food trucks does the model predict were parked at the fair "
              "at 10:00 a.m.?", xlabel="Hours after 10:00 a.m.", ylabel="Food trucks",
         unit="hour"),
    dict(stem="A grocery store manager modeled the number of checkout lanes open x "
              "hours after 8:00 a.m. using the graph shown, where 0 ≤ x ≤ {span}. "
              "According to the model, how many checkout lanes were open at "
              "8:00 a.m.?", xlabel="Hours after 8:00 a.m.", ylabel="Lanes open",
         unit="hour"),
]


def graph_values_alt1(rng: random.Random, seed: int, *, ctx=None, top=None, h=None,
                      d=None, span=None, wrongs=None) -> object:
    """graph_values' starting value, read off a drawn count in new situations."""
    c = _ctx(START_CTX, rng, ctx)
    h = int(h if h is not None else rng.choice([2, 3, 4]))
    d = int(d if d is not None else rng.choice([1, 2, 4]))
    top = int(top if top is not None else rng.randint(5, 14))
    curve = lambda x: Q(top) - Q((x - h) ** 2, d)               # noqa: E731
    y0 = curve(0)
    if y0.denominator != 1 or y0 < 1:
        raise ItemError("the drawn count must start on a whole gridline above zero")
    spans = [s_ for s_ in (6, 7, 8) if s_ >= h + 2 and curve(s_) >= 1]
    if not spans:
        raise ItemError("the drawn count must stay above zero")
    span = int(span if span is not None else rng.choice(spans))
    at = next((x for x in (2, 1) if x < h and curve(x).denominator == 1
               and curve(x) != top), None)
    later = None if at is None else curve(at)
    yend = curve(span)
    pool = [
        Mis("read the value where the axes meet", q(0)),
        Mis(f"read the value at x = {at} instead of at x = 0, the start", later),
        Mis("gave the greatest value instead of the starting value", q(top)),
        Mis("read the value at the right end of the graph instead of at the start",
            yend if yend.denominator == 1 else None),
        Mis(f"gave the number of {c['unit']}s until the greatest value, read off the "
            f"horizontal axis", q(h)),
        Mis("gave how much the count rises from the start to its greatest value",
            q(top) - y0),
    ]
    mistakes = _balanced(y0, pool, rng)

    def fnc(x, top=top, h=h, d=d):
        return top - (x - h) ** 2 / d

    fig = context_curve(fnc, 0, span, 0, top + 3, xstep=1, ystep=1,
                        xlabel=c["xlabel"], ylabel=c["ylabel"], dots=[(0, float(y0))])
    stem = c["stem"].format(span=span)
    P = {"kind": "nlf_graph_values_alt1", "top": top, "h": h, "d": d}
    return value_item("nlfunc.graph_values_alt1", "a starting value read off a graph",
                      "easy", seed, stem, y0, mistakes, rng, P,
                      f"At x = 0 the curve is at {num(y0)}.", figure=fig, signed=True)


# ======================== y_intercept_easy2: a starting value from a model
#
# y = A(a)^x with a an unknown positive constant: at x = 0 the power is 1 for
# every a, so the starting value is A. A grid-in, like the original.

START_VALUE_CTX = [
    "A city planner uses the equation y = {A}(a)^x, where a is a positive constant, "
    "to predict the number of electric cars, y, registered in the city x years after "
    "2020. According to the equation, how many electric cars were registered in the "
    "city in 2020?",
    "The number of fish, y, in a lake x years after a restocking program began is "
    "predicted by the equation y = {A}(a)^x, where a is a positive constant. What is "
    "the predicted number of fish in the lake when the restocking program began?",
    "In a laboratory, the mass y, in micrograms, of a radioactive sample x days after "
    "the sample was prepared is predicted by y = {A}(a)^x, where a is a positive "
    "constant. What was the predicted mass, in micrograms, of the sample when it was "
    "prepared?",
    "y = {A}(a)^x A museum uses the given equation, where a is a positive constant, "
    "to predict the number of visitors, y, to a new exhibit in the xth month after "
    "the exhibit opened. Based on the equation, how many visitors were predicted for "
    "the month in which the exhibit opened (x = 0)?",
    "A beekeeper predicts that the number of bees in a hive x weeks after the start "
    "of spring will be y = {A}(a)^x, where a is a positive constant. According to "
    "this prediction, how many bees will be in the hive at the start of spring?",
    "The predicted number of downloads, y, of a podcast episode x days after it was "
    "released is given by y = {A}(a)^x, where a is a positive constant. How many "
    "downloads does the equation predict for the day the episode was released "
    "(x = 0)?",
    "Suppose the number of people, y, signed up for a city's text alert service x "
    "months after the service started can be predicted by y = {A}(a)^x, where a is "
    "a positive constant. What is the predicted number of people signed up when the "
    "service started?",
    "For a new apartment building, the predicted monthly cost of heating, y, in "
    "dollars, x years after the building opened is given by y = {A}(a)^x, where a is "
    "a positive constant. What is the predicted monthly cost of heating, in dollars, "
    "when the building opened?",
]


def y_intercept_easy2_alt1(rng: random.Random, seed: int, *, ctx=None, a=None,
                           wrongs=None) -> object:
    """y_intercept_easy2's starting value from a model, in new situations."""
    d = _ctx(START_VALUE_CTX, rng, ctx)
    a = int(a if a is not None else rng.randrange(12, 99) * 100)
    stem = d.format(A=num(a))
    P = {"kind": "nlf_y_intercept_easy2_alt1", "a": a}
    return value_item("nlfunc.y_intercept_easy2_alt1", "a starting value from a model",
                      "easy", seed, stem, q(a),
                      [Mis("gave the value of a^0 alone", q(1))], rng, P,
                      f"At x = 0, a^0 = 1 for any positive a, so y = {num(a)}.",
                      fmt="spr")


# ======================= exp_constants: how often a model rises by its percent
#
# M(t) = A(b)^((p/q)t), t in a long unit: the exponent rises by 1 when t rises
# by q/p of the long unit, which is U·q/p of the short unit (U short units to
# a long one). The original's three wrong answers, with U for its 12, are
# joined by four more: the denominator used without dividing, the time left
# in the long unit, the percent itself, and the denominator read as the
# number of short units.

PERIOD_CTX = [
    dict(stem="{rule} The function V estimates the value, in dollars, of a rare comic "
              "book t years after it was bought. According to the estimate, the value "
              "of the comic book increases by {pct} every n months. What is the value "
              "of n?", f="V", long="year", short="month", U=12, up=True, A=(10, 90, 10)),
    dict(stem="A lab technician models the number of bacteria in a culture t days "
              "after the culture was started with the function N(t) = {body}. Based "
              "on the model, the number of bacteria increases by {pct} every n hours. "
              "What is n?", f="N", long="day", short="hour", U=24, up=True,
         A=(10, 90, 10)),
    dict(stem="The amount of a medication, in milligrams, in a patient's bloodstream "
              "t hours after an injection is modeled by {rule}. The model shows that "
              "the amount of medication decreases by {pct} every n minutes. What is "
              "the value of n?", f="M", long="hour", short="minute", U=60, up=False,
         A=(10, 90, 10)),
    dict(stem="{rule} The given function F estimates the number of followers of a "
              "cooking channel t weeks after the channel was created. By this "
              "estimate, the number of followers grows by {pct} every n days. What is "
              "the value of n?", f="F", long="week", short="day", U=7, up=True,
         A=(10, 90, 10)),
    dict(stem="A car's value, in dollars, t years after it was purchased is modeled "
              "by {rule}. According to the model, the car's value decreases by {pct} "
              "every n months. What is the value of n?", f="C", long="year",
         short="month", U=12, up=False, A=(150, 450, 100)),
    dict(stem="Since an infestation was found, the number of ash trees infected by a "
              "beetle in a county t years later has been estimated by {rule}. "
              "According to this estimate, the number of infected trees increases by "
              "{pct} every n months. What is n?", f="T", long="year", short="month",
         U=12, up=True, A=(10, 90, 10)),
    dict(stem="{rule} The function A gives the number of active users, in thousands, "
              "of a video game t days after an update was released. The function "
              "predicts that the number of active users decreases by {pct} every n "
              "hours. What is the value of n?", f="A", long="day", short="hour",
         U=24, up=False, A=(10, 90, 10)),
    dict(stem="The balance, in dollars, of an investment account t years after it was "
              "opened is modeled by B(t) = {body}. If the balance increases by {pct} "
              "every n months, what is the value of n?", f="B", long="year",
         short="month", U=12, up=True, A=(20, 90, 100)),
]


def exp_constants_alt1(rng: random.Random, seed: int, *, ctx=None, A=None, r=None,
                       p=None, qq=None, wrongs=None) -> object:
    """exp_constants' percent-every-n question, in new situations and time units."""
    c = _ctx(PERIOD_CTX, rng, ctx)
    U = c["U"]
    lo, hi, step = c["A"]
    A = int(A if A is not None else rng.randrange(lo, hi) * step)
    r = q(r if r is not None else Q(rng.randint(2, 9), 100))
    if p is None or qq is None:
        # a step shorter than the long unit and a step longer, equally often
        pairs = [(a_, b_) for a_ in (2, 3, 4, 6) for b_ in (2, 3, 4, 6)
                 if a_ != b_ and a_ % b_ and (U * b_) % a_ == 0]
        shorter = [pq for pq in pairs if pq[1] < pq[0]]
        longer = [pq for pq in pairs if pq[1] > pq[0]]
        group = shorter if shorter and rng.random() < 0.65 else longer
        p, qq = rng.choice(group)
    p, qq = int(p), int(qq)
    key = Q(U * qq, p)
    if p == qq or key.denominator != 1:
        raise ItemError("the period must be a whole number of the short unit")
    if p % qq == 0:
        raise ItemError("a whole-number fraction like 6/2 would never be printed as one")
    base = 1 + r if c["up"] else 1 - r
    body = f"{num(A)}({dec(base, 2)})^(({p}/{qq})t)"
    rule = f"{c['f']}(t) = {body}"
    pool = [
        Mis(f"took the change to happen once a {c['long']}", q(U)),
        Mis(f"multiplied {U} by the fraction instead of dividing", Q(U * p, qq)),
        Mis(f"multiplied {U} by the numerator of the fraction", q(U * p)),
        Mis(f"multiplied {U} by the denominator of the fraction and did not divide",
            q(U * qq)),
        Mis(f"gave the time for one step in {c['long']}s rather than in "
            f"{c['short']}s", Q(qq, p)),
        Mis("gave the percent itself", 100 * r),
        Mis(f"read the denominator of the fraction as the number of {c['short']}s",
            q(qq)),
    ]
    mistakes = _balanced(key, pool, rng, signed=False)
    stem = c["stem"].format(rule=rule, body=body, pct=_pct(r))
    P = {"kind": "nlf_exp_constants_alt1", "p": p, "q": qq, "U": U}
    return value_item("nlfunc.exp_constants_alt1",
                      "how often a model changes by its percent", "hard", seed, stem,
                      key, mistakes, rng, P,
                      f"The exponent rises by 1 when t rises by {num(Q(qq, p))} "
                      f"{c['long']}{'' if Q(qq, p) == 1 else 's'}, which is {U} · "
                      f"{num(Q(qq, p))} = {num(key)} {c['short']}s.", signed=False)


# =========================== interpret_initial: what the coefficient stands for
#
# The number in front of the base is the model's value when the input is 0.
# Each situation names that moment in its own words, and its three wrong
# answers come from the original's named pool (an amount added each period, a
# percent change, the value at the end of the period, a count of periods), with
# "decrease" for the falling models.

COEF_CTX = [
    dict(stem="A wildlife survey of a wetland began in {y0}. The function "
              "P(t) = {a}({b})^t estimates the number of frogs in the wetland t years "
              "after the survey began, where t ≤ {cap}. What is the best "
              "interpretation of {a} in this context?",
         key="The estimated number of frogs in the wetland in {y0}",
         wrong={"change": "The estimated {chg} in the number of frogs in the wetland "
                          "each year",
                "percent": "The estimated percent {chg} in the number of frogs in "
                           "the wetland each year",
                "later": "The estimated number of frogs in the wetland {cap} years "
                         "after {y0}"},
         up=None, a=(8, 60, 50), bu=(102, 125), bd=(75, 98)),
    dict(stem="V(x) = {a}({b})^x The given function estimates the value, in dollars, "
              "of a used car x years after it was bought, where x ≤ {cap}. Which "
              "choice is the best interpretation of {a} in this context?",
         key="The estimated value, in dollars, of the car when it was bought",
         wrong={"change": "The estimated amount, in dollars, that the value of the "
                          "car decreases each year",
                "percent": "The estimated percent decrease in the value of the car "
                           "each year",
                "later": "The estimated value, in dollars, of the car {cap} years "
                         "after it was bought"},
         up=False, a=(30, 99, 100), bd=(80, 96)),
    dict(stem="In a study of a pond, the area covered by algae, in square meters, w "
              "weeks after the study began is modeled by A(w) = {a}({b})^w. What does "
              "the number {a} represent in this context?",
         key="The estimated area, in square meters, covered by algae when the study "
             "began",
         wrong={"change": "The estimated increase, in square meters, in the area "
                          "covered by algae each week",
                "percent": "The estimated percent increase in the area covered by "
                           "algae each week",
                "periods": "The number of weeks the study lasted"},
         up=True, a=(2, 40, 10)),
    dict(stem="The equation S = {a}({b})^n estimates the number of subscribers to a "
              "streaming service n months after the service launched in a new "
              "country. Which of the following is the best interpretation of the "
              "number {a}?",
         key="The estimated number of subscribers when the service launched in the "
             "country",
         wrong={"change": "The estimated increase in the number of subscribers each "
                          "month",
                "percent": "The estimated percent increase in the number of "
                           "subscribers each month",
                "periods": "The number of months since the service launched in the "
                           "country"},
         up=True, a=(10, 99, 100), bu=(102, 140)),
    dict(stem="A nurse gives a patient a dose of a medicine. The function "
              "M(h) = {a}({b})^h estimates the amount of the medicine, in milligrams, "
              "in the patient's body h hours after the dose was given, where "
              "h ≤ {cap}. What is the best interpretation of {a} in this context?",
         key="The estimated amount of the medicine, in milligrams, in the patient's "
             "body when the dose was given",
         wrong={"change": "The estimated amount of the medicine, in milligrams, that "
                          "leaves the patient's body each hour",
                "percent": "The estimated percent decrease in the amount of the "
                           "medicine in the patient's body each hour",
                "later": "The estimated amount of the medicine, in milligrams, in the "
                         "patient's body {cap} hours after the dose was given"},
         up=False, a=(10, 90, 10), bd=(70, 98)),
    dict(stem="Since {y0}, the number of members of a hiking club has been modeled by "
              "N(t) = {a}({b})^t, where t is the number of years since {y0} and "
              "t ≤ {cap}. Which of the following best describes the meaning of {a} in "
              "this model?",
         key="The estimated number of members of the club in {y0}",
         wrong={"change": "The estimated {chg} in the number of members of the club "
                          "each year",
                "percent": "The estimated percent {chg} in the number of members of "
                           "the club each year",
                "periods": "The number of years the club has existed"},
         up=None, a=(2, 40, 10), bu=(102, 125), bd=(85, 99)),
    dict(stem="f(x) = {a}({b})^x A transit agency uses the given function to estimate "
              "the number of riders per day on a new bus route x months after the "
              "route opened in {y0}, where x ≤ {cap}. What is the best interpretation "
              "of {a} in this context?",
         key="The estimated number of riders per day on the route when it opened",
         wrong={"change": "The estimated increase in the number of riders per day on "
                          "the route each month",
                "percent": "The estimated percent increase in the number of riders "
                           "per day on the route each month",
                "later": "The estimated number of riders per day on the route {cap} "
                         "months after it opened"},
         up=True, a=(4, 60, 50), bu=(102, 130)),
]
COEF_REASON = {
    "change": "read the coefficient as the amount the quantity changes each period",
    "percent": "read the coefficient as the percent change each period",
    "later": "read the coefficient as the value at the end of the period",
    "periods": "read the coefficient as a count of time periods",
}


def interpret_initial_alt1(rng: random.Random, seed: int, *, ctx=None, a=None,
                           b=None, y0=None, cap=None, wrongs=None) -> object:
    """interpret_initial in new situations: the coefficient is the value at 0."""
    d = _ctx(COEF_CTX, rng, ctx)
    lo, hi, step = d["a"]
    a = int(a if a is not None else rng.randrange(lo, hi) * step)
    up = rng.choice([True, False]) if d["up"] is None else d["up"]
    if b is None:
        lo_b, hi_b = d.get("bu", (102, 160)) if up else d.get("bd", (55, 98))
        b = Q(rng.randrange(lo_b, hi_b), 100)
    b = q(b)
    if b == 1:
        raise ItemError("a model that never changes has nothing to interpret")
    y0 = int(y0 if y0 is not None else rng.randrange(1995, 2021))
    cap = int(cap if cap is not None else rng.choice([5, 6, 8, 10]))
    f = dict(a=num(a), b=dec(b), y0=year(y0), cap=num(cap),
             chg="increase" if b > 1 else "decrease")
    key = d["key"].format(**f)
    pool = {k_: (COEF_REASON[k_], pair(text.format(**f), k_))
            for k_, text in d["wrong"].items()}
    P = {"kind": "nlf_interpret_initial_alt1", "a": a,
         "base": [b.numerator, b.denominator]}
    return text_item("nlfunc.interpret_initial_alt1", "what the coefficient stands for",
                     "medium", seed, d["stem"].format(**f), key, sig("start"),
                     pick(pool, list(pool), wrongs), rng, P,
                     f"When the input is 0 the power is 1, so {num(a)} is the model's "
                     f"value at the start.")


# =============================== solve_value: the input that gives an output
#
# k·x^m = T in a formula from a situation; x is the positive m-th root of T/k.
# A grid-in: every named wrong answer here lands above the key, so four
# ascending options would always print the key first.

FORMULA_CTX = [
    dict(stem="If air resistance is ignored, the distance d, in feet, that an object "
              "falls t seconds after it is dropped is given by d = 16t². How many "
              "seconds after it is dropped will the object have fallen {T} feet?",
         k=Q(16), m=2, x=(2, 9)),
    dict(stem="The power P, in watts, produced by a small wind turbine when the wind "
              "speed is v meters per second is modeled by P = {k}v³. According to the "
              "model, at what wind speed, in meters per second, does the turbine "
              "produce {T} watts?", k=(2, 5), m=3, x=(2, 13)),
    dict(stem="The length of a rectangular garden is {k} times its width w, in feet, "
              "so the area of the garden, in square feet, is A(w) = {k}w². If the "
              "area of the garden is {T} square feet, what is its width, in feet?",
         k=(2, 6), m=2, x=(4, 31)),
    dict(stem="A box has a square base with side length x inches and a height of {k}x "
              "inches, so its volume, in cubic inches, is V(x) = {k}x³. If the volume "
              "of the box is {T} cubic inches, what is the value of x?",
         k=(2, 5), m=3, x=(2, 11)),
    dict(stem="A traffic engineer models the braking distance d, in feet, of a car "
              "traveling at s miles per hour on a dry road with d = (1/20)s². Based "
              "on the model, at what speed, in miles per hour, is the braking "
              "distance {T} feet?", k=Q(1, 20), m=2, x=(2, 9), xstep=10),
    dict(stem="A cube-shaped water tank has edges that are s meters long, so it holds "
              "V = s³ cubic meters of water when full. A full tank holds {T} cubic "
              "meters of water. What is the length, in meters, of an edge of the "
              "tank?", k=Q(1), m=3, x=(2, 10)),
    dict(stem="The power P, in watts, used by a heating coil with a resistance of {k} "
              "ohms is P = {k}I², where I is the current, in amperes, through the "
              "coil. What current, in amperes, flows through the coil when it uses {T} "
              "watts?", k=(2, 9), m=2, x=(2, 16)),
    dict(stem="An artist makes square ceramic tiles that all have the same thickness. "
              "The mass, in grams, of a tile with sides x centimeters long is "
              "G(x) = {k}x². If a tile has a mass of {T} grams, what is the side "
              "length, in centimeters, of the tile?",
         k=(2, 4), m=2, x=(5, 21)),
]


def solve_value_alt1(rng: random.Random, seed: int, *, ctx=None, k=None, root=None,
                     wrongs=None) -> object:
    """solve_value's k·x^m = T, read from a formula in a situation."""
    c = _ctx(FORMULA_CTX, rng, ctx)
    m = c["m"]
    if isinstance(c["k"], tuple):
        k = q(k if k is not None else rng.randint(*c["k"]))
    else:
        k = q(c["k"])
    root = q(root if root is not None else rng.randrange(*c["x"]) * c.get("xstep", 1))
    target = k * root ** m
    if target.denominator != 1:
        raise ItemError("the printed output must be a whole number")
    pool = {
        "over_both": ("divided by the coefficient and by the exponent instead of "
                      "taking a root", target / (k * m)),
        "coefficient": ("gave the coefficient rather than the input", k),
        "no_root": ("divided by the coefficient but did not take the root",
                    target / k),
        "over_exponent": ("divided by the exponent instead of taking the root",
                          target / m),
    }
    pool = {n_: (w, v) for n_, (w, v) in pool.items()
            if q(v) != root and not (n_ == "coefficient" and k == 1)}
    order = ["over_both", "coefficient", "no_root", "over_exponent"]
    stem = c["stem"].format(k=num(k), T=num(target))
    root_word = "square root" if m == 2 else "cube root"
    why = (f"{num(target)} divided by {num(k)} is {num(target / k)}, and its "
           f"{root_word} is {num(root)}.")
    P = {"kind": "nlf_solve_value_alt1", "k": [k.numerator, k.denominator], "m": m,
         "target": [target.numerator, target.denominator]}
    return value_item("nlfunc.solve_value_alt1", "solving a power equation", "medium",
                      seed, stem, root, pick(pool, [o for o in order if o in pool],
                                             wrongs), rng, P, why, fmt="spr",
                      signed=False)
