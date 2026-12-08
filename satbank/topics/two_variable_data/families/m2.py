"""Math wave m2: hard practice in depth, and new wording for `fit_equation_alt1`.

Every template here is new; nothing an older template calls was changed. The
helpers imported from `common.py` and `fit.py` are used as they are, and where
a body had to differ it was copied under a new name.

Hard on the SAT means an unfamiliar representation, a less direct question or
one more step, so each hard template below is modelled on an official hard item
and keeps its parent's mathematics:

* `fit_equation_alt1_hard1` (official 3.2 and 3.6): the chart's horizontal axis
  starts far from zero, so the y-intercept is not on the page and has to be
  worked out from the slope; the wrong equations are the line's value at the
  left edge, the bottom of the vertical axis, and slopes measured in gridlines.
* `best_model_hard1` (official 3.5): four quadratics with the same digits and
  different signs; the sign of each coefficient is read from the shape, the
  side the vertex is on, and where the curve meets the vertical axis.
* `fit_slope_hard1` (official 3.8 and 3.4): the slope of a line drawn on two
  axes with different scales, neither starting at zero, asked as a change in
  context, sometimes over more than one unit of x.
* `nonlinear_table_hard1` (official 2.9, made hard by one insight): the
  x-values are not equally spaced, so equal steps in y do not mean a line and
  unequal steps do not rule one out.
* `interpret_slope_hard1` (official 3.1 and 3.6): the axes count thousands or
  hundreds, so the slope has to be converted to the units the sentence uses.
* `shifted_fit` (Bluebook t6.m2.26): a second data set is made by moving every
  point, and the student says what that does to the line of best fit.

Every scatter is built from its line by `fit_scatter`, so the drawn line is the
least-squares line of the drawn points exactly.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import chart_scatter
from ..common import (assemble_num, cap_first, closest_guard, count_word, fit_scatter,
                      guarded, num_str, pick, q, regression, separated, snap, spread,
                      wiggle)
from .fit import _drawn_run, _points, _read_back, _window, lin_text
from .models import _read_quad, quad_text

__all__ = ["fit_equation_alt1_alt1", "fit_equation_alt1_hard1"]

_snap = snap


def _look(opt: str) -> tuple:
    """What the structure check sees of an option at a glance (`check._shape`)."""
    return ("." in opt, "/" in opt)


def _lone(choices) -> bool:
    """True when some option is the only one of its look while others share one.

    The engine's structure check refuses an item whose key is alone in its look
    among a crowd; refusing the same thing for every option keeps the key's
    place free of any pattern a student could learn.
    """
    looks = [_look(c) for c in choices]
    return (any(looks.count(s) == 1 for s in looks)
            and max(looks.count(s) for s in looks) > 1)


# ------------------------------------------- naming the equation: new wording
#
# A sibling of `fit_equation_alt1` in alt_fit.py: the same pool, the same order
# and the same difficulty, in new situations whose charts start at zero so the
# line meets the vertical axis on the page.

EQ_ALT2 = [
    dict(intro="A florist sells bouquets of roses. For {n} bouquets, the scatterplot shows "
               "the number of roses x in the bouquet and the price y, in dollars.",
         ask="Which of the following equations could represent a line of best fit for "
             "the data?",
         title="Bouquet Size and Price", xlabel="Number of roses",
         ylabel="Price (dollars)", lhs="y", var="x", order="slope_first", places=None,
         x0=0, x1=26, xa=4, xb=24, xstep=2, xlabel_every=2, ystep=5, ylabel_every=2,
         res=Q(3, 2), mnum=(15, 25), mden=10, brange=(14, 24)),
    dict(intro="During a chemistry lab, a student heated a beaker of water and recorded "
               "its temperature y, in degrees Celsius, x minutes after the burner was "
               "lit, {n} times in all.",
         ask="Which equation is the most appropriate linear model for these "
             "measurements?",
         title="Heating Water", xlabel="Time (minutes)", ylabel="Temperature (°C)",
         lhs="y", var="x", order="slope_first", places=None,
         x0=0, x1=11, xa=1, xb=10, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         res=1, mnum=(40, 70), mden=10, brange=(18, 26)),
    dict(intro="For {n} jobs, a plumber recorded the number of hours x each job took and "
               "the total bill y, in dollars.",
         ask="Of the following, which equation best models the relationship between "
             "hours and bill with a line?",
         title="Hours Worked and Total Bill", xlabel="Time (hours)",
         ylabel="Total bill (dollars)", lhs="y", var="x", order="intercept_first",
         places=None, x0=0, x1=6, xa=1, xb=5, xstep=1, xlabel_every=1, ystep=50,
         ylabel_every=2, res=15, mnum=(45, 70), mden=1, brange=(70, 100)),
    dict(intro="A dealer listed {n} used pickup trucks of the same model. The scatterplot "
               "shows the age x of each truck, in years, and its asking price y, in "
               "thousands of dollars.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "data?",
         title="Age and Price of Used Trucks", xlabel="Age (years)",
         ylabel="Price (thousands of dollars)", lhs="y", var="x", order="slope_first",
         places=None, x0=0, x1=12, xa=1, xb=11, xstep=1, xlabel_every=1, ystep=2,
         ylabel_every=2, res=Q(3, 4), mnum=(-25, -15), mden=10, ymid=(22, 26)),
    dict(intro="For {n} weeks, a farm stand recorded the number x of hours it was open "
               "and the number y of baskets of strawberries it sold.",
         ask="Which equation could describe a line that fits these data well?",
         title="Hours Open and Baskets Sold", xlabel="Hours open",
         ylabel="Baskets sold", lhs="y", var="x", order="intercept_first",
         places=None, x0=0, x1=44, xa=8, xb=40, xstep=4, xlabel_every=2, ystep=10,
         ylabel_every=2, res=3, mnum=(25, 40), mden=10, brange=(26, 40)),
    dict(intro="A delivery company recorded the distance x, in miles, and the delivery "
               "time y, in minutes, for {n} deliveries.",
         ask="Which of the following equations is the most appropriate linear model for "
             "these data?",
         title="Distance and Delivery Time", xlabel="Distance (miles)",
         ylabel="Delivery time (minutes)", lhs="y", var="x", order="slope_first",
         places=None, x0=0, x1=22, xa=2, xb=20, xstep=2, xlabel_every=1, ystep=5,
         ylabel_every=2, res=Q(3, 2), mnum=(20, 30), mden=10, brange=(12, 20)),
]


def fit_equation_alt1_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                           xs=None, resid=None, n=None, alt_m=None, wrongs=None) -> Item:
    """Four equations are printed; one could be the drawn line of best fit."""
    d = EQ_ALT2[rng.randrange(len(EQ_ALT2))] if ctx is None else EQ_ALT2[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    if m == 0:
        raise ItemError("a flat line is not one of these items")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        b = Q(rng.randint(*d["brange"])) if "brange" in d else \
            q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    if b == 0:
        raise ItemError("a line of best fit through the origin hides its intercept")
    if b.denominator != 1 and not (b * 10).denominator == 1:
        raise ItemError("an intercept printed to more than one decimal place")
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    # these charts start the vertical axis at zero, so the line meets it on the page
    y0, y1 = Q(0), _window(ys + [b], q(d["ystep"]), every=d["ylabel_every"])[1]

    P = dict(order=d["order"], places=d["places"], lhs=d["lhs"], var=d["var"])
    show = lambda mm, bb: lin_text(mm, bb, d["var"], lhs=d["lhs"], order=d["order"],
                                   places=d["places"])
    key = show(m, b)
    alt = q(alt_m) if alt_m is not None else None
    pool = {
        "swap": ("exchanged the slope and the y-intercept",
                 show(b, m) if b != m else None),
        "swap_intercept_sign": ("exchanged the slope and the y-intercept and lost the "
                                "sign of the y-intercept",
                                show(b, -m) if b != -m else None),
        "swap_sign": ("exchanged the slope and the y-intercept and lost the sign of "
                      "the slope", show(-b, m)),
        "slope_sign": ("read the line as rising when it falls, or the reverse",
                       show(-m, b)),
        "intercept_sign": ("gave the y-intercept the wrong sign", show(m, -b)),
        "slope_half": ("halved the rise when measuring the slope", show(m / 2, b)),
        "slope_double": ("doubled the rise when measuring the slope", show(2 * m, b)),
        "no_intercept": ("assumed the line passes through the origin", show(m, 0)),
        "b_twice": ("used the y-intercept for the slope as well", show(b, -b)),
        "m_twice": ("used the slope for the y-intercept as well", show(m, -m)),
        "slope_reciprocal": ("divided the run by the rise instead of the rise by the "
                             "run", show(_snap(1 / m, Q(1, 100)), b)
                             if m != 0 and _snap(1 / m, Q(1, 100)) != 0 else None),
        "axis_min": ("read the y-intercept off the bottom of an axis that does not "
                     "start at zero", show(m, y0) if y0 not in (0, b) else None),
        "alt_slope": ("measured the rise over half the run", show(alt, b)
                      if alt not in (None, m) else None),
        "alt_swap": ("measured the rise over half the run and then exchanged the slope "
                     "and the y-intercept", show(b, alt) if alt not in (None, m) else None),
        "both_signs": ("gave both the slope and the y-intercept the wrong sign",
                       show(-m, -b)),
        "swap_both_signs": ("exchanged the slope and the y-intercept and gave both the "
                            "wrong sign", show(-b, -m)),
    }
    order = ["swap", "slope_sign", "swap_sign", "swap_intercept_sign",
             "intercept_sign", "slope_double",
             "slope_half", "no_intercept", "b_twice", "m_twice", "slope_reciprocal",
             "axis_min", "alt_slope", "alt_swap", "both_signs", "swap_both_signs"]
    mistakes = [mi for mi in pick(pool, order, wrongs) if mi.value != key]
    span = max(ys) - min(ys)
    for miss in mistakes:
        mm, bb = _read_back(miss.value, d["var"])
        if max(abs((mm - m) * x + (bb - b)) for x in xs) < span / 4:
            raise ItemError(f"the option {miss.value!r} is too close to the line of "
                            f"best fit to be wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P.update(kind="tvdata.fit_equation_alt1_alt1", m=str(m), b=str(b),
             texts=list(choices), xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    stem = f"{d['intro'].format(n=count_word(n))} {d['ask']}".strip()
    return Item("tvdata.fit_equation_alt1_alt1", "line of best fit", "medium", seed, stem,
                "mcq", E(0), letter,
                f"The drawn line meets the vertical axis near {num_str(b)} and "
                f"{'rises' if m > 0 else 'falls'} {num_str(abs(m))} for each 1 it "
                f"runs.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------- naming the equation: the intercept is off the page
#
# Official 3.2 draws temperatures from 10 °C and sales from $300, so the line of
# best fit never reaches the vertical axis on the page: its y-intercept (84)
# has to be worked out from the slope, and two of the printed wrong answers are
# the bottom of the vertical axis (300) and a slope measured in gridlines
# (0.03). Official 3.6 prints four equations with the same intercept and
# different slopes, so the slope has to be measured on the axes' own scales.
# Every context here starts its horizontal axis far from zero.

EQ_HARD = [
    dict(intro="A food truck owner recorded the high temperature t, in degrees "
               "Fahrenheit (°F), and the day's sales s, in dollars, on {n} summer days. "
               "A line of best fit for the data is also shown.",
         title="Temperature and Food Truck Sales", xlabel="High temperature (°F)",
         ylabel="Sales (dollars)", lhs="s", var="t", order="slope_first",
         x0=70, x1=100, xa=72, xb=98, xstep=5, xlabel_every=1, ystep=100,
         ylabel_every=1, res=30, mlist=list(range(12, 23)), ymid=(600, 800), at=85,
         xunit="°F"),
    dict(intro="A biologist measured the length x, in millimeters, and the mass y, in "
               "grams, of {n} adult frogs of one species. The scatterplot shows the "
               "measurements and a line of best fit.",
         title="Length and Mass of Frogs", xlabel="Length (millimeters)",
         ylabel="Mass (grams)", lhs="y", var="x", order="slope_first",
         x0=40, x1=80, xa=42, xb=78, xstep=5, xlabel_every=1, ystep=5,
         ylabel_every=2, res=Q(3, 2), mlist=[Q(k, 10) for k in range(6, 13)],
         ymid=(25, 35), at=60, xunit="millimeter"),
    dict(intro="For {n} students in a statistics class, the scatterplot shows each "
               "student's score x on the midterm exam and score y on the final exam, "
               "along with a line of best fit.",
         title="Midterm and Final Exam Scores", xlabel="Midterm score",
         ylabel="Final exam score", lhs="y", var="x", order="slope_first",
         x0=50, x1=100, xa=54, xb=98, xstep=5, xlabel_every=2, ystep=5,
         ylabel_every=2, res=2, mlist=[Q(k, 10) for k in range(5, 10)],
         brange=(15, 35), ymax=100, xunit="point"),
    dict(intro="A track coach recorded the height h, in inches, and the best long jump "
               "d, in feet, of {n} athletes. A line of best fit for the data is also "
               "shown.",
         title="Height and Long Jump", xlabel="Height (inches)",
         ylabel="Long jump (feet)", lhs="d", var="h", order="slope_first",
         x0=60, x1=78, xa=62, xb=76, xstep=2, xlabel_every=1, ystep=1,
         ylabel_every=2, res=Q(1, 2), mlist=[Q(k, 10) for k in range(3, 6)],
         ymid=(17, 20), at=70, xunit="inch"),
    dict(intro="On {n} farms in a region, an agronomist recorded the rainfall r, in "
               "inches, during the growing season and the corn yield c, in bushels per "
               "acre. The scatterplot shows the data and a line of best fit.",
         title="Rainfall and Corn Yield", xlabel="Rainfall (inches)",
         ylabel="Corn yield (bushels per acre)", lhs="c", var="r", order="slope_first",
         x0=10, x1=30, xa=12, xb=28, xstep=2, xlabel_every=1, ystep=10,
         ylabel_every=2, res=4, mlist=list(range(3, 7)), ymid=(140, 160), at=20,
         xunit="inch"),
    dict(intro="For {n} weekends, a museum recorded the number of visitors v and the "
               "revenue g, in dollars, of its gift shop. The scatterplot shows the data "
               "and a line of best fit.",
         title="Museum Visitors and Gift Shop Revenue", xlabel="Number of visitors",
         ylabel="Gift shop revenue (dollars)", lhs="g", var="v", order="intercept_first",
         x0=200, x1=600, xa=220, xb=580, xstep=50, xlabel_every=2, ystep=250,
         ylabel_every=2, res=60, mlist=[4, Q(9, 2), 5, Q(11, 2), 6, Q(13, 2), 7],
         ymid=(2_200, 2_600), at=400, xunit="visitor"),
]

EQ_HARD_ASKS = [
    "Which of the following could be an equation of this line of best fit?",
    "Which equation could represent the line of best fit shown?",
    "Of the following equations, which could be the equation of the line of best fit?",
]

# The traps official 3.2 prints: the vertical axis does not start at zero, and
# the line does not reach x = 0 on the page.
EQ_HARD_TRAPS = ["left_edge", "axis_min", "intercept_sign"]


def fit_equation_alt1_hard1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                            xs=None, resid=None, n=None, wrongs=None) -> Item:
    """The line of best fit is drawn on axes that do not reach x = 0: name its equation."""
    d = EQ_HARD[rng.randrange(len(EQ_HARD))] if ctx is None else EQ_HARD[ctx]
    m = q(m) if m is not None else q(rng.choice(d["mlist"]))
    if m == 0:
        raise ItemError("a flat line is not one of these items")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        if "brange" in d:
            b = Q(rng.randint(*d["brange"]))
        else:
            b = q(rng.randint(*d["ymid"])) - m * q(d["at"])
    b = q(b)
    if b == 0 or b.denominator != 1:
        raise ItemError("these lines have a whole-number intercept that is not zero")
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    if "ymax" in d and max(ys) > d["ymax"]:
        raise ItemError("a reading above what the situation allows")
    step = q(d["ystep"])
    y0, y1 = _window(ys, step, every=d["ylabel_every"])
    x0, x1, xstep = q(d["x0"]), q(d["x1"]), q(d["xstep"])

    show = lambda mm, bb: lin_text(mm, bb, d["var"], lhs=d["lhs"], order=d["order"])
    key = show(m, b)
    recip = _snap(1 / m, Q(1, 100))
    edge = m * x0 + b
    pool = {
        "left_edge": (f"took the line's value at the left edge of the chart as the "
                      f"y-intercept, but that edge is at {d['var']} = {num_str(x0)}, "
                      f"not {d['var']} = 0",
                      show(m, edge) if edge.denominator == 1 and edge != 0 else None),
        "axis_min": ("read the y-intercept off the bottom of an axis that does not start "
                     "at zero", show(m, y0) if y0 not in (0, b) else None),
        "intercept_sign": ("gave the y-intercept the wrong sign", show(m, -b)),
        "slope_reciprocal": ("divided the run by the rise instead of the rise by the run",
                             show(recip, b) if recip != 0 else None),
        "y_grid": (f"measured the rise in gridlines, as if each horizontal gridline were 1 "
                   f"rather than {num_str(step)}",
                   show(m / step, b) if step != 1 and (m / step * 100).denominator == 1
                   else None),
        "x_grid": (f"measured the run in gridlines, as if each vertical gridline were 1 "
                   f"rather than {num_str(xstep)}",
                   show(m * xstep, b) if xstep != 1 else None),
        # working back from the left edge to x = 0 the wrong way: the line's
        # value at x0 plus the slope times x0, where it should be minus
        "back_add": (f"worked back from the left edge to {d['var']} = 0 the wrong way, "
                     f"adding {num_str(m)} × {num_str(x0)} to the value at the edge "
                     f"instead of subtracting it",
                     show(m, edge + m * x0)
                     if edge.denominator == 1 and edge + m * x0 != 0 else None),
    }
    order = EQ_HARD_TRAPS + ["slope_reciprocal", "y_grid", "x_grid", "back_add"]
    span = max(ys) - min(ys)

    def plain(name):
        value = pool[name][1]
        if value is None or value == key:
            return False
        mm, bb = _read_back(value, d["var"])
        return max(abs((mm - m) * x + (bb - b)) for x in xs) >= span / 4

    usable = [w for w in order if plain(w)]
    if wrongs is None:
        traps = [w for w in usable if w in EQ_HARD_TRAPS]
        if not traps or len(usable) < 3:
            raise ItemError("the pool cannot name three wrong equations for this line")
        for _ in range(12):
            first = rng.choice(traps)
            rest = rng.sample([w for w in usable if w != first], 2)
            names = [first] + rest
            if len({pool[w][1] for w in names}) == 3 \
                    and not _lone([key] + [pool[w][1] for w in names]):
                wrongs = names
                break
        else:
            raise ItemError("no three wrong equations leave the key looking like the rest")
    mistakes = pick(pool, order, wrongs)
    if len(mistakes) != 3:
        raise ItemError("a named wrong equation does not exist for this line")
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if _lone(choices):
        raise ItemError("one equation looks unlike the other three")

    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.fit_equation_alt1_hard1", order=d["order"], lhs=d["lhs"],
             var=d["var"], m=str(m), b=str(b), texts=list(choices),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    # the wording of the question is drawn last, so it changes nothing else
    stem = f"{d['intro'].format(n=count_word(n))} {rng.choice(EQ_HARD_ASKS)}"
    return Item("tvdata.fit_equation_alt1_hard1", "line of best fit", "hard", seed, stem,
                "mcq", E(0), letter,
                f"The drawn line passes through about ({num_str(x0)}, {num_str(edge)}) "
                f"and ({num_str(x1)}, {num_str(m * x1 + b)}), a slope of {num_str(m)}; "
                f"working back to {d['var']} = 0 gives {num_str(edge)} − "
                f"{num_str(m)}({num_str(x0)}) = {num_str(b)}, so the y-intercept is off "
                f"the page.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------- which quadratic: the signs decide it
#
# Official 3.5 prints four quadratics with the same digits, y = ±1.674x² ±
# 19.76x ± 745.73, beside a scatter whose vertical axis starts at 700. Nothing
# can be computed; each sign has to be read from the picture: the curve opens
# down (a < 0), it meets the vertical axis above zero (c > 0), and it turns to
# the right of the vertical axis, which puts b on the other side of zero from a.

QUAD_HARD = [
    dict(intro="A national park opened {n} years ago. The scatterplot shows the number of "
               "visitors to the park, in thousands, in each year since it opened.",
         title="Visitors to a National Park", xlabel="Years since opening",
         ylabel="Visitors (thousands)", x_lo=1, n=10, xstep=1, xlabel_every=2,
         ystep=10, ylabel_every=2, arange=(-1_900, -900), hrange=(45, 65),
         krange=(70, 95), res=Q(3, 2)),
    dict(intro="A weather station recorded the average high temperature, in degrees "
               "Fahrenheit, in each month of one year, where x = 1 is January. The "
               "scatterplot shows the data.",
         title="Average High Temperature", xlabel="Month",
         ylabel="Temperature (°F)", x_lo=1, n=12, xstep=1, xlabel_every=1,
         ystep=10, ylabel_every=2, arange=(-1_700, -1_200), hrange=(66, 74),
         krange=(78, 92), res=Q(3, 2)),
    dict(intro="A factory manager recorded the cost per item, in dollars, of making x "
               "hundred items in a day, for {n} different days. The scatterplot shows the "
               "data.",
         title="Daily Production and Cost per Item", xlabel="Items made (hundreds)",
         ylabel="Cost per item (dollars)", x_lo=1, n=10, xstep=1, xlabel_every=2,
         ystep=5, ylabel_every=2, arange=(500, 1_100), hrange=(50, 65),
         krange=(10, 18), res=Q(3, 4)),
    dict(intro="A ranger measured the depth, in feet, of the water in a reservoir at the "
               "end of each of {n} months in a row. The scatterplot shows the depth at the "
               "end of month x.",
         title="Depth of a Reservoir", xlabel="Month",
         ylabel="Depth (feet)", x_lo=1, n=11, xstep=1, xlabel_every=2,
         ystep=5, ylabel_every=2, arange=(300, 700), hrange=(50, 70),
         krange=(22, 34), res=Q(3, 4)),
    dict(intro="The scatterplot shows {n} points in the xy-plane.",
         title="", xlabel="x", ylabel="y", x_lo=1, n=10, xstep=1, xlabel_every=1,
         ystep=5, ylabel_every=2, arange=(-2_400, -1_100), hrange=(40, 60),
         krange=(40, 60), res=1),
]

QUAD_HARD_ASKS = [
    "Which of the following equations best models these data?",
    "Of the four quadratic equations given, which one models the data most closely?",
    "Which equation could be a quadratic model that fits these data?",
]


def _sign_reason(sa: int, sb: int, sc: int, up: bool) -> str:
    """What a student misread to print the option with these signs flipped.

    Flipping a alone moves the turning point across the vertical axis as well;
    flipping a and b together keeps it where it is. So each reason names what
    the printed signs actually do to the curve.
    """
    parts = []
    if sa < 0:
        parts.append(f"read the curve as opening {'down' if up else 'up'} when it opens "
                     f"{'up' if up else 'down'}")
    if sa != sb:
        parts.append("put the turning point on the wrong side of the vertical axis")
    if sc < 0:
        parts.append("gave the constant term the wrong sign, though the curve meets the "
                     "vertical axis above zero")
    if len(parts) == 1:
        return parts[0]
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def best_model_hard1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                     xs=None, jitter=None, wrongs=None) -> Item:
    """Four quadratics that differ only in sign: read each sign off the scatter."""
    k = rng.randrange(len(QUAD_HARD)) if ctx is None else ctx
    d = QUAD_HARD[k]
    if a is None:
        a = Q(rng.randint(*d["arange"]), 1_000)
    a = q(a)
    if a == 0:
        raise ItemError("that is not a quadratic model")
    if b is None:
        b = snap(-2 * a * Q(rng.randint(*d["hrange"]), 10), Q(1, 100))
    b = q(b)
    if c is None:
        # the turning point sits at a whole-number height k, so c = k + b²/(4a)
        c = snap(Q(rng.randint(*d["krange"])) + b * b / (4 * a), Q(1, 100))
    b, c = q(b), q(c)
    if b == 0 or c <= 0:
        raise ItemError("these models turn away from the vertical axis and meet it "
                        "above zero")
    n = d["n"]
    xs = [q(d["x_lo"]) + i for i in range(n)] if xs is None else [q(v) for v in xs]
    f = lambda t: a * t * t + b * t + c
    h = -b / (2 * a)
    if not xs[0] + 1 <= h <= xs[-1] - 1:
        raise ItemError("the turning point must sit well inside the data")
    jitter = q(jitter) if jitter is not None else q(d["res"])
    pts = [(x, f(x) + jitter * rng.choice((-1, 0, 0, 1))) for x in xs]
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    span = max(ys) - min(ys)
    if jitter > span / 12:
        raise ItemError("the dots scatter too far from the curve to pick one model")

    key = quad_text(a, b, c)
    up = a > 0
    pool = {}
    for sa in (1, -1):
        for sb in (1, -1):
            for sc in (1, -1):
                if (sa, sb, sc) == (1, 1, 1):
                    continue
                name = "".join(t for t, s in zip("abc", (sa, sb, sc)) if s < 0) + "_sign"
                pool[name] = (_sign_reason(sa, sb, sc, up),
                              quad_text(sa * a, sb * b, sc * c))
    order = ["b_sign", "a_sign", "c_sign", "ab_sign", "ac_sign", "bc_sign", "abc_sign"]
    for name in order:
        aa, bb, cc = _read_quad(pool[name][1])
        if max(abs(aa * x * x + bb * x + cc - y) for x, y in pts) < span / 4:
            raise ItemError(f"the model {pool[name][1]!r} is too close to the data to be "
                            f"wrong")
    if wrongs is None:
        # the sign of b is the step official 3.5 tests hardest, so a flip of b
        # (alone or with another sign) is always among the three
        with_b = [w for w in order if "b" in w.split("_")[0]]
        first = rng.choice(with_b)
        wrongs = [first] + rng.sample([w for w in order if w != first], 2)
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    step = q(d["ystep"])
    y0, y1 = _window(ys + [c], step, every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=0, x1=xs[-1] + 1, y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=step, xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"])
    P = dict(kind="tvdata.best_model_hard1", a=str(a), b=str(b), c=str(c),
             xs=[str(x) for x in xs], ys=[str(v) for v in ys], texts=list(choices))
    stem = f"{d['intro'].format(n=count_word(n))} {rng.choice(QUAD_HARD_ASKS)}"
    return Item("tvdata.best_model_hard1", "choosing a model", "hard", seed, stem, "mcq",
                E(0), letter,
                f"The curve opens {'up' if up else 'down'}, so the x² coefficient is "
                f"{'positive' if up else 'negative'}; it turns at "
                f"x = {num_str(snap(h, Q(1, 10)))}, "
                f"to the right of the vertical axis, so the x coefficient has the opposite "
                f"sign; and it meets the vertical axis above zero, so the constant term is "
                f"positive.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------- the slope, read on two different scales
#
# Official 3.8 asks for the slope of a line of best fit as a change in context
# ("the predicted increase in total fat ... for every increase of 1 gram in
# total protein") on axes gridlined every 10, and official 3.4 asks for the
# change over 5 units of x rather than 1. Here the two axes are scaled
# differently and neither starts at zero, so counting gridlines gives the wrong
# slope, and some stems ask for the change over more than one unit of x.

SLOPE_HARD = [
    dict(intro="A nutritionist recorded the number of grams of sugar and the number of "
               "calories in one serving of each of {n} breakfast cereals. The scatterplot "
               "shows the data and a line of best fit.",
         ask="According to the line of best fit, which of the following is closest to "
             "the predicted increase in calories for each additional {k} of "
             "sugar?",
         title="Sugar and Calories in Cereals", xlabel="Sugar (grams)",
         ylabel="Calories per serving",
         x0=0, x1=20, xa=2, xb=18, xstep=2, xlabel_every=1, ystep=20, ylabel_every=1,
         res=6, mlist=[Q(k, 2) for k in range(8, 17)], ymid=(140, 170), klist=[1, 2, 4],
         prec=Q(1, 2), down=False, unit=("gram", "grams")),
    dict(intro="An airline recorded the distance, in miles, and the price, in dollars, of "
               "a one-way ticket for {n} of its routes. A line of best fit is also "
               "shown.",
         ask="Based on the line of best fit, which of the following is closest to the "
             "predicted increase in ticket price, in dollars, for each additional {k}?",
         title="Distance and Ticket Price", xlabel="Distance (miles)",
         ylabel="Ticket price (dollars)",
         x0=200, x1=2_000, xa=300, xb=1_900, xstep=200, xlabel_every=2, ystep=50,
         ylabel_every=1, res=15, mlist=[Q(k, 100) for k in range(12, 23)],
         ymid=(260, 320), klist=[100, 500, 1_000], prec=1, down=False,
         unit=("mile", "miles")),
    dict(intro="A doctor recorded the age, in years, and the maximum heart rate, in beats "
               "per minute, of {n} adults during a fitness test. The scatterplot shows "
               "the data and a line of best fit.",
         ask="According to the line of best fit, which of the following is closest to "
             "the predicted decrease in maximum heart rate, in beats per minute, for "
             "each increase of {k} in age?",
         title="Age and Maximum Heart Rate", xlabel="Age (years)",
         ylabel="Maximum heart rate (beats per minute)",
         x0=20, x1=70, xa=22, xb=68, xstep=5, xlabel_every=2, ystep=10, ylabel_every=1,
         res=3, mlist=[Q(-k, 10) for k in range(5, 11)], ymid=(155, 170),
         klist=[10, 20], prec=1, down=True, unit=("year", "years")),
    dict(intro="A swim coach recorded, for {n} swimmers, the number of hours of practice "
               "per week and the swimmer's time, in seconds, for 100 meters. A line of "
               "best fit is also shown.",
         ask="According to the line of best fit, which of the following is closest to "
             "the predicted decrease in time, in seconds, for each additional {k} of "
             "practice per week?",
         title="Practice and Swim Time", xlabel="Practice (hours per week)",
         ylabel="Time for 100 meters (seconds)",
         x0=4, x1=20, xa=5, xb=19, xstep=2, xlabel_every=1, ystep=2, ylabel_every=1,
         res=Q(1, 2), mlist=[Q(-k, 10) for k in range(5, 13)], ymid=(62, 68),
         klist=[2, 4, 5], prec=Q(1, 2), down=True, unit=("hour", "hours")),
]


def fit_slope_hard1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, k=None,
                    xs=None, resid=None, n=None, wrongs=None) -> Item:
    """The slope of the drawn line, on unequal scales, as a change over k units of x."""
    d = SLOPE_HARD[rng.randrange(len(SLOPE_HARD))] if ctx is None else SLOPE_HARD[ctx]
    m = q(m) if m is not None else q(rng.choice(d["mlist"]))
    if m == 0 or (m < 0) != d["down"]:
        raise ItemError("the stem names the direction the line goes")
    k = q(k) if k is not None else q(rng.choice(d["klist"]))
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        b = q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    step, xstep = q(d["ystep"]), q(d["xstep"])
    y0, y1 = _window(ys, step, every=d["ylabel_every"])
    true = abs(m) * k
    prec = q(d["prec"])
    key = snap(true, prec, strict=True)
    if key <= 0:
        raise ItemError("a change that rounds to zero is not an answer")
    # one gridline of rise over the run the line is drawn across, scaled to k
    # units of x, is the finest difference in this answer a reader could see
    seen = step / _drawn_run(m, b, d["x0"], d["x1"], y0, y1) * k

    def at(v, to=prec):
        v = snap(v, to)
        return E(v) if v > 0 else None

    # the change is a size, so a falling line's slip is a fall measured too large
    # or too small across the whole length of the line as drawn
    move = "fall" if m < 0 else "rise"
    pool = {
        "one_up": (f"measured the {move} across the whole drawn line one gridline too "
                   "large", at(true + seen)),
        "one_down": (f"measured the {move} across the whole drawn line one gridline too "
                     "small", at(true - seen)),
        "two_up": (f"measured the {move} across the whole drawn line two gridlines too "
                   "large", at(true + 2 * seen)),
        "two_down": (f"measured the {move} across the whole drawn line two gridlines too "
                     "small", at(true - 2 * seen)),
        "reciprocal": ("divided the run by the rise instead of the rise by the run",
                       at(k / abs(m))),
        "per_one": (f"gave the change for an increase of 1, not of {num_str(k)}",
                    at(abs(m)) if k != 1 else None),
        "grid_both": ("counted gridlines on both axes as if each were 1 unit, but the two "
                      "axes have different scales", at(abs(m) * xstep / step)),
        "x_grid": (f"counted each vertical gridline as 1 unit rather than "
                   f"{num_str(xstep)}", at(abs(m) * xstep * k) if xstep != 1 else None),
        "y_grid": (f"counted each horizontal gridline as 1 unit rather than "
                   f"{num_str(step)}", at(abs(m) / step * k, Q(1, 100))
                   if step != 1 else None),
    }
    order = ["per_one", "grid_both", "reciprocal", "one_up", "one_down", "two_up",
             "two_down", "x_grid", "y_grid"]
    if wrongs is None:
        wrongs = spread(rng, pool, key, order, apart=seen,
                        ok=guarded(closest_guard, true, key))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, seen)
    closest_guard(true, key, others)

    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.fit_slope_hard1", k=str(k), gap=str(prec),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    word = "falls" if m < 0 else "rises"
    one, many = d["unit"]
    stem = (f"{d['intro'].format(n=count_word(n))} "
            f"{d['ask'].format(k=one if k == 1 else f'{num_str(k)} {many}')}")
    return Item("tvdata.fit_slope_hard1", "line of best fit", "hard", seed, stem, "mcq",
                E(key), letter,
                f"Read on the axes' own scales, the drawn line {word} about "
                f"{num_str(abs(m))} for each increase of 1 in x, so over {num_str(k)} it "
                f"{word} about {num_str(abs(m))} × {num_str(k)} = {num_str(true)}.",
                choices, reasons, latex, figure=fig, params=P)


# ------------------------------------------- which table is not linear: x is uneven
#
# Official 2.9 steps x through 1, 2, 3, 4, where equal steps in y mean a line.
# Here the four tables share x-values that are not equally spaced, so that
# shortcut fails both ways: a table whose y goes up by the same amount every
# column is not linear, and a linear table goes up by different amounts. Only
# the change in y over the change in x decides it, which is the one insight
# the item turns on.

TABLE_HARD_XS = [(0, 1, 3, 6), (1, 2, 4, 7), (1, 3, 4, 6), (0, 2, 3, 5), (2, 3, 5, 8),
                 (0, 1, 2, 4), (1, 2, 5, 6), (0, 3, 4, 8)]

TABLE_HARD_FRAMES = [
    "The four tables give values of y for the same four values of x. In which table "
    "is the relationship between x and y nonlinear?",
    "Each table shows four pairs of values of x and y. For which table is y NOT a "
    "linear function of x?",
    "A student made four tables of values of x and y. In which table does the "
    "relationship between x and y fail to be linear?",
]


def nonlinear_table_hard1(rng: random.Random, seed: int, *, xs=None, shape=None,
                          start=None, step=None, slopes=None, bases=None) -> Item:
    """Four tables on unevenly spaced x; the one that is not linear."""
    xs = [q(v) for v in (xs if xs is not None else rng.choice(TABLE_HARD_XS))]
    n = len(xs)
    gaps = [xs[i + 1] - xs[i] for i in range(n - 1)]
    if n < 4 or len(set(gaps)) == 1 or min(gaps) <= 0:
        raise ItemError("these tables step through x unevenly")
    shape = shape or rng.choice(("even_y", "even_y", "square"))
    start = q(start if start is not None else rng.randint(2, 12))
    if shape == "even_y":
        # the trap: y rises by the same amount at every column, which looks linear
        step = q(step if step is not None else rng.randint(2, 9))
        key_ys = [start + step * i for i in range(n)]
        why_key = (f"y goes up by {num_str(step)} at every column, but x does not go up "
                   f"by the same amount each time, so the rate of change is not constant")
    elif shape == "square":
        key_ys = [start + x * x for x in xs]
        why_key = "y = x² + " + num_str(start) + ", whose rate of change grows with x"
    else:
        raise ItemError(f"unknown shape {shape!r}")
    if slopes is None:
        slopes = rng.sample([2, 3, 4, 5, 6, 7, 8], 3)
    if bases is None:
        bases = [rng.randint(1, 15) for _ in range(3)]
    rows = [[q(b0) + q(s) * x for x in xs] for s, b0 in zip(slopes, bases)]
    texts = [_xy_pairs(xs, key_ys)] + [_xy_pairs(xs, r) for r in rows]
    if len(set(texts)) != 4:
        raise ItemError("two of the four tables are the same")
    key = texts[0]
    wrong = [Mis(f"judged this table nonlinear from its unequal steps in y, missing that "
                 f"y changes by {num_str(s)} for each increase of 1 in x", t)
             for t, s in zip(texts[1:], slopes)]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    shown = {t: r for t, r in zip(texts, [key_ys] + rows)}
    table = [[""] + [f"x = {num_str(v)}" for v in xs]]
    for i, t in enumerate(choices):
        table.append(["ABCD"[i]] + [num_str(v) for v in shown[t]])
    P = dict(kind="tvdata.nonlinear_table_hard1", xs=[str(v) for v in xs],
             texts=list(choices))
    stem = rng.choice(TABLE_HARD_FRAMES)
    return Item("tvdata.nonlinear_table_hard1", "choosing a model", "hard", seed, stem,
                "mcq", E(0), letter,
                f"In the keyed table {why_key}. In each of the other three, the change "
                f"in y divided by the change in x is the same between every pair of "
                f"columns.", choices, reasons, list(choices), table=table, params=P)


def _xy_pairs(xs, ys) -> str:
    """One two-row table, written out as `nonlinear_table` writes its options."""
    return (f"x = {', '.join(num_str(v) for v in xs)}; "
            f"y = {', '.join(num_str(v) for v in ys)}")


# ------------------------------------------- what the slope means, in other units
#
# Official 3.1 prints the equation of a line of best fit and asks which sentence
# says what its slope means; official 3.6 draws its axes in thousands of square
# feet and thousands of dollars. Together: the slope is read in the graph's
# units and has to be converted before it can be said in the units a sentence
# uses, which is the step most students skip.

UNITS_HARD = [
    dict(intro="A real estate agent recorded the floor area and the sale price of {n} "
               "houses sold in a town last year.",
         eq_x="x is the floor area, in thousands of square feet,",
         eq_y="y is the sale price, in thousands of dollars",
         say="the predicted sale price increases by {v} for each additional {u} of floor "
             "area",
         unit=("square foot", "square feet"), ux=1_000, uy=1_000, money=True,
         title="Floor Area and Sale Price", xlabel="Floor area (thousands of square feet)",
         ylabel="Sale price (thousands of dollars)",
         x0=1, x1=Q(7, 2), xa=Q(6, 5), xb=Q(16, 5), xstep=Q(1, 2), xlabel_every=1,
         ystep=50, ylabel_every=2, res=12, mlist=list(range(90, 165, 5)),
         blist=list(range(30, 105, 5))),
    dict(intro="For {n} households, a utility company recorded the amount of electricity "
               "used in one month and the bill for that month.",
         eq_x="x is the electricity used, in hundreds of kilowatt-hours,",
         eq_y="y is the monthly bill, in dollars",
         say="the predicted monthly bill increases by {v} for each additional {u} used",
         unit=("kilowatt-hour", "kilowatt-hours"), ux=100, uy=1, money=True,
         title="Electricity Used and Monthly Bill",
         xlabel="Electricity used (hundreds of kilowatt-hours)",
         ylabel="Monthly bill (dollars)",
         x0=2, x1=12, xa=3, xb=11, xstep=1, xlabel_every=2, ystep=20, ylabel_every=1,
         res=6, mlist=list(range(11, 19)), blist=list(range(8, 21))),
    dict(intro="On {n} days, a website owner recorded the number of visitors to the site "
               "and the day's advertising revenue.",
         eq_x="x is the number of visitors, in thousands,",
         eq_y="y is the advertising revenue, in hundreds of dollars",
         say="the predicted advertising revenue increases by {v} for each additional {u}",
         unit=("visitor", "visitors"), ux=1_000, uy=100, money=True,
         title="Visitors and Advertising Revenue", xlabel="Visitors (thousands)",
         ylabel="Revenue (hundreds of dollars)",
         x0=0, x1=10, xa=1, xb=9, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         res=Q(3, 2), mlist=[Q(k, 10) for k in range(20, 61, 5)],
         blist=[Q(k, 10) for k in range(10, 51, 5)]),
    dict(intro="A trucking company recorded the distance driven and the amount of fuel "
               "used on each of {n} trips.",
         eq_x="x is the distance driven, in hundreds of miles,",
         eq_y="y is the fuel used, in gallons",
         say="the predicted fuel used increases by {v} for each additional {u} driven",
         unit=("mile", "miles"), ux=100, uy=1, money=False, yunit="gallons",
         title="Distance and Fuel Used", xlabel="Distance (hundreds of miles)",
         ylabel="Fuel used (gallons)",
         x0=0, x1=10, xa=1, xb=9, xstep=1, xlabel_every=1, ystep=20, ylabel_every=1,
         res=5, mlist=list(range(14, 23)), blist=list(range(2, 9))),
    dict(intro="For {n} wheat farms in a county, an agency recorded the area planted with "
               "wheat and the size of the harvest.",
         eq_x="x is the area planted, in hundreds of acres,",
         eq_y="y is the harvest, in thousands of bushels",
         say="the predicted harvest increases by {v} for each additional {u} planted",
         unit=("acre", "acres"), ux=100, uy=1_000, money=False, yunit="bushels",
         title="Area Planted and Wheat Harvest", xlabel="Area planted (hundreds of acres)",
         ylabel="Harvest (thousands of bushels)",
         x0=0, x1=7, xa=Q(1, 2), xb=Q(13, 2), xstep=1, xlabel_every=1, ystep=5,
         ylabel_every=1, res=Q(3, 2), mlist=[Q(k, 10) for k in range(30, 61, 2)],
         blist=[Q(k, 10) for k in range(5, 31, 5)]),
]

UNITS_HARD_ASKS = [
    "Which of the following statements is the best interpretation of the slope of the "
    "line of best fit in this context?",
    "Based on the line of best fit, which of the following statements is true?",
    "Which statement correctly describes what the slope of the line of best fit means in "
    "this situation?",
]


def _amount(v, money: bool, unit: str = "") -> str | None:
    """An amount as a sentence prints it, or None if the page could not print it."""
    v = q(v)
    if v <= 0:
        return None
    if money:
        if (v * 100).denominator != 1:
            return None
        return "$" + (num_str(v) if v.denominator == 1 else num_str(v, 2))
    if (v * 100).denominator != 1:
        return None
    return f"{num_str(v)} {unit}"


def interpret_slope_hard1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                          xs=None, resid=None, n=None, wrongs=None) -> Item:
    """The equation's slope, said in the units of the situation rather than the axes."""
    d = UNITS_HARD[rng.randrange(len(UNITS_HARD))] if ctx is None else UNITS_HARD[ctx]
    m = q(m) if m is not None else q(rng.choice(d["mlist"]))
    b = q(b) if b is not None else q(rng.choice(d["blist"]))
    if m <= 0 or b == 0:
        raise ItemError("these stems describe a rising line with an intercept")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")

    ux, uy = q(d["ux"]), q(d["uy"])
    one, many = d["unit"]
    rate = m * uy / ux                     # in the situation's own units, per one unit

    def say(per, v):
        """The sentence for a change of v over `per` units of x, or None."""
        amount = _amount(v, d["money"], d.get("yunit", ""))
        if amount is None:
            return None
        u = one if per == 1 else f"{num_str(per)} {many}"
        return cap_first(d["say"].format(v=amount, u=u)) + "."

    key = say(1, rate)
    if key is None:
        raise ItemError("the slope does not print as an amount in these units")
    cands = {
        # when y is already counted in single units there is nothing to convert
        "x_unconverted": ((f"converted y to {'dollars' if d['money'] else d.get('yunit')} "
                           f"but read" if uy != 1 else "read") +
                          f" each unit of x as one {one} rather than "
                          f"{num_str(ux)} {many}", 1, m * uy),
        "y_unconverted": (f"converted x to {many} but did not convert y out of the "
                          f"graph's units", 1, m / ux),
        "graph_units": (f"read the slope in the graph's units, {num_str(ux)} {many} at a "
                        f"time, without converting y", ux, m),
        "rate_per_block": (f"converted the slope to one {one} but then stated it for "
                           f"{num_str(ux)} {many}", ux, rate),
        "intercept_as_rate": ("read the y-intercept as the rate of change", 1, b * uy / ux),
        "intercept_unconverted": ("read the y-intercept, in the graph's units, as the "
                                  "rate of change", 1, b),
    }
    pool = {}
    for name, (why, per, v) in cands.items():
        text = say(per, v)
        # a sentence that is true after all (the graph's units can make a slip
        # harmless) is no wrong answer, so it is left out of the pool
        if text is not None and q(v) / q(per) == rate:
            text = None
        pool[name] = (why, text)
    order = ["x_unconverted", "y_unconverted", "graph_units", "rate_per_block",
             "intercept_as_rate", "intercept_unconverted"]
    usable = [w for w in order if pool[w][1] is not None and pool[w][1] != key]
    if len({pool[w][1] for w in usable}) < 3:
        raise ItemError("the pool cannot name three wrong sentences here")
    if wrongs is None:
        # at least one slip in the units, and at most one with the intercept
        units = [w for w in usable if "intercept" not in w]
        rest = [w for w in usable if "intercept" in w]
        if not units:
            raise ItemError("no slip in the units prints a wrong sentence here")
        rng.shuffle(units)
        rng.shuffle(rest)
        wrongs = (units[:2] + rest[:1] + units[2:] + rest[1:])[:3]
        if len(wrongs) < 3:
            raise ItemError("the pool cannot name three wrong sentences here")
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if len(set(choices)) != 4:
        raise ItemError("two of the four sentences read the same")

    step = q(d["ystep"])
    y0, y1 = _window(ys + [b] if q(d["x0"]) == 0 else ys, step, every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=step, xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    eq = lin_text(m, b, "x")
    P = dict(kind="tvdata.interpret_slope_hard1", m=str(m), b=str(b), ux=str(ux),
             uy=str(uy), one=one, many=many, xs=[str(v) for v in xs],
             ys=[str(v) for v in ys], texts=list(choices))
    stem = (f"{d['intro'].format(n=count_word(n))} The scatterplot shows the data and a "
            f"line of best fit with equation {eq}, where {d['eq_x']} and {d['eq_y']}. "
            f"{rng.choice(UNITS_HARD_ASKS)}")
    return Item("tvdata.interpret_slope_hard1", "interpreting a model", "hard", seed, stem,
                "mcq", E(0), letter,
                f"The slope {num_str(m)} is the change in y for each increase of 1 in x, "
                f"that is, for each {num_str(ux)} {many}. Converted to the units of the "
                f"sentence: {key[0].lower() + key[1:]}",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------- every point moved: the new line of best fit
#
# Bluebook t6.m2.26 multiplies every y-value of data set E by 3.9 and asks for a
# line of best fit of the new data set F (that is `scaled_fit`). The same idea
# with the other moves a data set can make: adding a constant to every y-value
# lifts the line, multiplying every x-value by k divides the slope by k, and
# adding a constant to every x-value slides the line sideways, which changes
# the intercept by the slope times that constant. Re-measuring time from a
# different year, or in decades rather than years, is the same move in a
# situation.

SHIFT_CTX = [
    dict(intro="The scatterplot shows the relationship between two variables, x and y, "
               "for data set E, along with a line of best fit. Data set F is created by "
               "adding {c} to the y-coordinate of each data point in data set E.",
         ask="Which equation could represent a line of best fit for data set F?",
         move="add_y", title="", xlabel="x", ylabel="y", x0=0, x1=11, xa=1, xb=10,
         xstep=1, xlabel_every=1, ystep=2, ylabel_every=2, res=Q(1, 2),
         mlist=[Q(1, 2), 1, Q(3, 2), 2, Q(5, 2)], brange=(3, 12), crange=(3, 15)),
    dict(intro="The scatterplot shows data set E, which relates two variables, x and y, "
               "and a line of best fit for data set E. Data set F is created by "
               "multiplying the x-coordinate of each data point in data set E by {c}.",
         ask="Which of the following could be an equation of a line of best fit for data "
             "set F?",
         move="scale_x", title="", xlabel="x", ylabel="y", x0=0, x1=11, xa=1, xb=10,
         xstep=1, xlabel_every=1, ystep=2, ylabel_every=2, res=Q(1, 2),
         mlist=[1, 2, 3, 4, 6], brange=(3, 12), crange=(2, 4)),
    dict(intro="Data set E is shown in the scatterplot, along with a line of best fit. "
               "Data set F is created by adding {c} to the x-coordinate of each data point "
               "in data set E, leaving each y-coordinate the same.",
         ask="Which equation could represent a line of best fit for data set F?",
         move="add_x", title="", xlabel="x", ylabel="y", x0=0, x1=11, xa=1, xb=10,
         xstep=1, xlabel_every=1, ystep=2, ylabel_every=2, res=Q(1, 2),
         mlist=[Q(1, 2), 1, Q(3, 2), 2], brange=(8, 14), crange=(2, 6)),
    dict(intro="A store sells bags of coffee in different sizes. The scatterplot shows the "
               "weight x, in ounces, and the price y, in dollars, of {n} bags, along with "
               "a line of best fit. The store then raises the price of every bag by "
               "${c}.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "new prices, where y is the new price, in dollars?",
         move="add_y", title="Coffee Bag Weight and Price", xlabel="Weight (ounces)",
         ylabel="Price (dollars)", x0=0, x1=34, xa=8, xb=32, xstep=2, xlabel_every=2,
         ystep=1, ylabel_every=2, res=Q(1, 2), mlist=[Q(2, 5), Q(1, 2), Q(3, 5)],
         brange=(2, 5), crange=(1, 3)),
    dict(intro="The scatterplot shows the population y, in thousands, of a town and x, the "
               "number of years since 2000, in {n} different years, along with a line of "
               "best fit. A planner redraws the data with x measured in decades since "
               "2000 instead of in years since 2000.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "redrawn data?",
         move="decades", title="Population of a Town", xlabel="Years since 2000",
         ylabel="Population (thousands)", x0=0, x1=22, xa=1, xb=20, xstep=2,
         xlabel_every=1, ystep=2, ylabel_every=2, res=Q(1, 2), whole=True,
         mlist=[Q(k, 10) for k in range(3, 13)], brange=(18, 30), crange=(10, 10)),
    dict(intro="A school district recorded its enrollment y, in hundreds of students, and "
               "x, the number of years since 2010, in {n} different years. The scatterplot "
               "shows the data and a line of best fit. A report measures time as the "
               "number of years since {y2} instead.",
         ask="If x is the number of years since {y2}, which of the following could be "
             "an equation of a line of best fit for the data?",
         move="new_start", title="School District Enrollment", xlabel="Years since 2010",
         ylabel="Enrollment (hundreds of students)", x0=0, x1=16, xa=1, xb=15, xstep=1,
         xlabel_every=2, ystep=2, ylabel_every=2, res=Q(1, 2), whole=True,
         mlist=[Q(k, 10) for k in range(4, 16, 2)], brange=(20, 34), crange=(3, 6)),
]


def _shift_line(b, m) -> str | None:
    """Intercept first, as t6.m2.26 prints it, exactly, or None past two decimals."""
    b, m = q(b), q(m)
    if (b * 100).denominator != 1 or (m * 100).denominator != 1 or m == 0:
        return None
    return lin_text(m, b, "x", order="intercept_first")


def shifted_fit(rng: random.Random, seed: int, *, ctx=None, b=None, m=None, c=None,
                xs=None, resid=None, n=None, wrongs=None) -> Item:
    """Every point of data set E is moved the same way; name the new line of best fit."""
    d = SHIFT_CTX[rng.randrange(len(SHIFT_CTX))] if ctx is None else SHIFT_CTX[ctx]
    m = q(m) if m is not None else q(rng.choice(d["mlist"]))
    b = q(b) if b is not None else Q(rng.randint(*d["brange"]))
    c = q(c) if c is not None else Q(rng.randint(*d["crange"]))
    if m <= 0 or b <= 0 or c <= 0:
        raise ItemError("these stems move a rising line with a positive intercept")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
        if d.get("whole"):
            # one reading per year: whole years, evenly spaced
            gap = (xb - xa) // (n - 1)
            xs = [xa + gap * i for i in range(n)]
        else:
            xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if resid is None:
        resid = wiggle(rng, n, d["res"])
    pts = fit_scatter(m, b, xs, resid)
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [y for _, y in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")

    move, cs = d["move"], num_str(c)
    if move == "add_y":
        key = (b + c, m)
        cands = {
            "slope_too": (f"added {cs} to the slope as well as to the y-intercept",
                          (b + c, m + c)),
            "slope_only": (f"added {cs} to the slope instead of to the y-intercept",
                           (b, m + c)),
            "unchanged": ("gave the line of best fit before the change", (b, m)),
            "subtract": (f"subtracted {cs} from the y-intercept instead of adding it",
                         (b - c, m)),
            "intercept_times": (f"multiplied the y-intercept by {cs} instead of adding "
                                f"{cs}", (b * c, m) if c > 1 else None),
        }
    elif move == "scale_x":
        key = (b, m / c)
        cands = {
            "slope_times": (f"multiplied the slope by {cs}; stretching x by {cs} divides "
                            f"the slope by {cs}", (b, m * c)),
            "both_div": (f"divided the y-intercept by {cs} as well as the slope",
                         (b / c, m / c)),
            "unchanged": ("gave the line of best fit before the change", (b, m)),
            "intercept_div": (f"divided the y-intercept by {cs} instead of the slope",
                              (b / c, m)),
            "intercept_times": (f"multiplied the y-intercept by {cs} instead of changing "
                                f"the slope", (b * c, m)),
        }
    elif move == "decades":
        # x in decades is x in years divided by 10, so the slope is multiplied by 10
        key = (b, m * c)
        cands = {
            "slope_div": ("divided the slope by 10 instead of multiplying it by 10",
                          (b, m / c)),
            "both_times": ("multiplied the y-intercept by 10 as well as the slope",
                           (b * c, m * c)),
            "unchanged": ("gave the line of best fit before the change", (b, m)),
            "intercept_times": ("multiplied the y-intercept by 10 instead of the slope",
                                (b * c, m)),
        }
    elif move in ("add_x", "new_start"):
        # adding c to every x slides the line c to the right: b becomes b - mc.
        # Counting years from 2010 + c instead of 2010 subtracts c from every x,
        # which slides it c to the left: b becomes b + mc.
        sign = 1 if move == "add_x" else -1
        key = (b - sign * m * c, m)
        cands = {
            "wrong_way": ("moved the line the wrong way along the x-axis",
                          (b + sign * m * c, m)),
            "add_c": (f"changed the y-intercept by {cs} instead of by the slope times "
                      f"{cs}", (b - sign * c, m)),
            "other_c": (f"changed the y-intercept by {cs}, and in the wrong direction",
                        (b + sign * c, m)),
            "unchanged": ("kept the y-intercept, as if sliding the data sideways left the "
                          "line's equation the same", (b, m)),
            "slope_c": (f"changed the slope by {cs} instead of the y-intercept",
                        (b, m - sign * c) if m - sign * c > 0 else None),
        }
    else:
        raise ItemError(f"unknown move {move!r}")
    key_text = _shift_line(*key)
    if key_text is None:
        raise ItemError("the new line does not print to two decimal places")

    # A wrong line is only wrong on the page if undoing the move on it gives a
    # line the reader can tell from the drawn one: otherwise a slightly misread
    # intercept or slope, moved correctly, lands on the wrong option. The same
    # rule as the equation items: a quarter of the data's spread, and never
    # less than one gridline, somewhere over the plotted points.
    def undone(bw, mw):
        if move == "add_y":
            return bw - c, mw
        if move == "scale_x":
            return bw, mw * c
        if move == "decades":
            return bw, mw / c
        if move == "add_x":
            return bw + mw * c, mw
        return bw - mw * c, mw                      # new_start

    need = max((max(ys) - min(ys)) / 4, q(d["ystep"]))

    def readable(bm) -> bool:
        bo, mo = undone(*bm)
        return max(abs((mo - m) * x + (bo - b)) for x in xs) >= need

    # an intercept of zero would print a line of a different look, and a slip
    # that lands on the same line as an earlier one is not a second wrong answer
    pool, printed = {}, {key_text}
    for name, (why, bm) in cands.items():
        text = _shift_line(*bm) if bm is not None and bm[0] != 0 and readable(bm) \
            else None
        pool[name] = (why, None if text in printed else text)
        printed.add(text)
    order = list(cands)
    usable = [w for w in order if pool[w][1] is not None]
    if wrongs is None:
        if len({pool[w][1] for w in usable}) < 3:
            raise ItemError("the pool cannot name three wrong lines here")
        for _ in range(12):
            names = rng.sample(usable, 3)
            if len({pool[w][1] for w in names}) == 3 \
                    and not _lone([key_text] + [pool[w][1] for w in names]):
                wrongs = names
                break
        else:
            raise ItemError("no three wrong lines leave the key looking like the rest")
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key_text, mistakes, rng)
    if len(set(choices)) != 4 or _lone(choices):
        raise ItemError("two lines print the same, or one looks unlike the rest")

    y0, y1 = _window(ys + [b], q(d["ystep"]), every=d["ylabel_every"])
    x1 = q(d["x1"])
    if d.get("whole"):
        # end the axis on the first labelled gridline past the last year shown
        big = q(d["xstep"]) * d["xlabel_every"]
        x1 = min(x1, (xs[-1] // big + 1) * big)
    fig = chart_scatter(pts, x0=d["x0"], x1=x1, y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    y2 = 2_010 + int(c)
    P = dict(kind="tvdata.shifted_fit", move=move, c=str(c), xs=[str(v) for v in xs],
             ys=[str(v) for v in ys], texts=list(choices))
    stem = (f"{d['intro'].format(n=count_word(n), c=cs, y2=y2)} "
            f"{d['ask'].format(y2=y2)}")
    return Item("tvdata.shifted_fit", "line of best fit", "hard", seed, stem, "mcq", E(0),
                letter,
                f"The drawn line is about {lin_text(m, b, 'x', order='intercept_first')}, "
                f"and moving every point the same way gives {key_text}.",
                choices, reasons, list(choices), figure=fig, params=P)
