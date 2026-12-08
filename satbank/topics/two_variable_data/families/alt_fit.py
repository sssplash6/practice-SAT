"""New wording for the line-of-best-fit templates (math wave m1, item A).

Siblings of `fit_slope`, `residual` and `slope_scaled` in `fit.py`: the same
mathematics, the same named wrong answers and the same difficulty in new
situations. The bodies are copies reading their own context lists, so the
parents make exactly the items they always made. Every scatter is still built
from its line by `fit_scatter`, so the drawn line is the least-squares line of
the drawn points exactly.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....plot import chart_scatter, ticks_between
from ..common import (as_before, assemble_num, closest_guard, count_word, fit_scatter,
                      guarded, num_str, pick, q, regression, separated, snap, spread,
                      wiggle)
from .fit import _drawn_run, _points, _read_back, _window, lin_text, slope_why

__all__ = ["fit_slope_alt1", "residual_alt1", "slope_scaled_alt1", "fit_equation_alt1",
           "predict_from_line_alt1"]

_snap = snap


# ---------------------------------------------------------------- the slope

SLOPE_ALT = [
    dict(intro="A student hung objects of different masses, in kilograms, from a spring "
               "and measured the length of the spring, in centimeters, with each object "
               "attached. The results for {n} objects and a line of best fit are shown.",
         ask="According to the line of best fit, which of the following is closest to the "
             "predicted increase in the length of the spring, in centimeters, for each "
             "additional kilogram of mass?",
         title="Mass and Spring Length", xlabel="Mass (kilograms)",
         ylabel="Length of spring (centimeters)",
         x0=0, x1=10, xa=1, xb=9, xstep=1, xlabel_every=1, ystep=2, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=Q(1, 2), mnum=(15, 30), mden=10, ymid=(20, 28)),
    dict(intro="A used-car dealer listed {n} cars of the same model. For each car, the "
               "scatterplot shows its age, in years, and its price, in thousands of "
               "dollars, along with a line of best fit.",
         ask="Which of the following is closest to the slope of the line of best fit?",
         title="Age and Price of Used Cars", xlabel="Age (years)",
         ylabel="Price (thousands of dollars)",
         x0=0, x1=12, xa=1, xb=11, xstep=1, xlabel_every=2, ystep=2, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=Q(1, 2), mnum=(-20, -8), mden=10, ymid=(14, 20)),
    dict(intro="A track coach recorded how many hours each of {n} runners trained per "
               "week and each runner's time, in seconds, in the 400-meter race. A line of "
               "best fit for the data is also shown.",
         ask="According to the line of best fit, which of the following is closest to the "
             "predicted change in race time, in seconds, for each additional hour of "
             "training per week?",
         title="Training Time and Race Time", xlabel="Training per week (hours)",
         ylabel="400-meter time (seconds)",
         x0=0, x1=14, xa=2, xb=12, xstep=1, xlabel_every=2, ystep=1, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=Q(1, 2), mnum=(-10, -4), mden=10, ymid=(58, 64)),
    dict(intro="For each of {n} farms in a county, the scatterplot shows the rainfall, in "
               "inches, during the growing season and the corn yield, in bushels per "
               "acre. A line of best fit is also shown.",
         ask="Which of the following is closest to the slope of the line of best fit?",
         title="Rainfall and Corn Yield", xlabel="Rainfall (inches)",
         ylabel="Corn yield (bushels per acre)",
         x0=8, x1=32, xa=10, xb=30, xstep=2, xlabel_every=2, ystep=5, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=3, mnum=(20, 50), mden=10, ymid=(140, 170)),
    dict(intro="A pediatrician recorded the age, in years, and the height, in inches, of "
               "{n} children. The data and a line of best fit are shown in the "
               "scatterplot.",
         ask="According to the line of best fit, which of the following is closest to the "
             "predicted increase in height, in inches, for each increase of 1 year in "
             "age?",
         title="Age and Height of Children", xlabel="Age (years)",
         ylabel="Height (inches)",
         x0=2, x1=14, xa=3, xb=13, xstep=1, xlabel_every=2, ystep=2, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=1, mnum=(20, 30), mden=10, ymid=(48, 54)),
    dict(intro="A city's transit agency compared the length, in miles, of each of its {n} "
               "bus routes with the average time, in minutes, a bus takes to complete the "
               "route. A line of best fit for the data is also shown.",
         ask="Which of the following is closest to the slope of the line of best fit "
             "shown?",
         title="Bus Route Length and Time", xlabel="Route length (miles)",
         ylabel="Average time (minutes)",
         x0=0, x1=18, xa=2, xb=16, xstep=2, xlabel_every=1, ystep=5, ylabel_every=2,
         gap=Q(1, 2), prec=Q(1, 10), res=2, mnum=(30, 50), mden=10, ymid=(30, 45)),
    dict(intro="An art supply store sells canvases in {n} different sizes. The scatterplot "
               "shows the area of each canvas, in square feet, and its price, in dollars, "
               "along with a line of best fit.",
         ask="According to the line of best fit, which of the following is closest to the "
             "predicted increase in price, in dollars, for each additional square foot of "
             "canvas area?",
         title="Canvas Area and Price", xlabel="Area (square feet)",
         ylabel="Price (dollars)",
         x0=0, x1=10, xa=1, xb=9, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         gap=1, prec=Q(1, 10), res=2, mnum=(40, 80), mden=10, ymid=(40, 55)),
]


def fit_slope_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, gap=None,
                   xs=None, resid=None, n=None, places=None, wrongs=None) -> Item:
    """Measure the slope of the drawn line of best fit."""
    d = SLOPE_ALT[rng.randrange(len(SLOPE_ALT))] if ctx is None else SLOPE_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    if m == 0:
        raise ItemError("a flat line of best fit has nothing to measure")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 11)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        b = q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    gap = q(gap if gap is not None else d["gap"])
    key = snap(m, q(d["prec"]), strict=True)
    if key == 0:
        raise ItemError("a slope that rounds to zero is not an answer")
    why = slope_why(m, gap, d["ystep"], d["xstep"])
    pool = {
        "sign": (why["sign"], E(-key)),
        "times_ten": ("moved the decimal point one place", E(key * 10)),
        "sign_times_ten": ("moved the decimal point one place and lost the sign",
                           E(-key * 10)),
        "reciprocal": ("divided the run by the rise instead of the rise by the run",
                       E(_snap(1 / key, gap)) if key != 0 else None),
        "one_up": (why["one_up"], E(key + gap)),
        "one_down": (why["one_down"], E(key - gap)),
        "two_up": (why["two_up"], E(key + 2 * gap)),
        "two_down": (why["two_down"], E(key - 2 * gap)),
        "sign_two_up": (why["sign_two_up"], E(-(key + 2 * gap))),
        "sign_two_down": (why["sign_two_down"], E(-(key - 2 * gap))),
        # where the drawn line meets the drawn vertical axis, which two of
        # these charts start at an x other than 0
        "intercept": ("gave the value where the line meets the vertical axis",
                      E(_snap(m * q(d["x0"]) + b, gap))),
    }
    order = ["sign", "times_ten", "sign_times_ten", "one_up", "one_down", "two_up",
             "two_down", "sign_two_up", "sign_two_down", "reciprocal", "intercept"]
    # the finest change of slope a reader could see in the drawn line
    finest = q(d["ystep"]) / (q(d["x1"]) - q(d["x0"]))
    if wrongs is None and ctx is None:
        # a free draw: the fixed order above put the key in one of two places,
        # by its sign, so the draw chooses which named slips sit on each side.
        # The intercept slip is offered only where the drawn line meets the
        # drawn vertical axis: a line that leaves the window first is clipped
        # there, and the page then shows no such value to read
        lo, hi = _window([p[1] for p in pts], q(d["ystep"]), every=d["ylabel_every"])
        meets = lo <= m * q(d["x0"]) + b <= hi
        offered = [w for w in order if w != "intercept" or meets]
        # and the slips it offers sit a gridline of rise apart over the run of
        # the line as drawn, which a clipped steep line makes shorter
        seen = q(d["ystep"]) / _drawn_run(m, b, d["x0"], d["x1"], lo, hi)
        try:
            wrongs = spread(rng, pool, key, offered, signed=True, places=places,
                            apart=seen, ok=guarded(closest_guard, m, key))
        except ItemError:
            # never in seeds 0 to 999: rather than refuse a draw and change the
            # question this seed makes, offer what the whole width allows
            wrongs = spread(rng, pool, key, order, signed=True, places=places,
                            apart=finest, ok=guarded(closest_guard, m, key))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, signed=True,
                                                   places=places)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, finest)
    closest_guard(m, key, others)
    # review (meeting 2026-12-07, task 5): the run-over-rise slip prints on the
    # option grid; where another option sits nearer the reciprocal itself, the
    # name also says the rounding that lands on the printed value
    flip, t = pool["reciprocal"][0], 1 / key
    for i, v in enumerate(vals):
        if reasons[i] == flip and any(abs(o - t) < abs(v - t) for o in vals):
            got = num_str(t) if (t * 100).denominator == 1 else f"about {num_str(t, 2)}"
            reasons[i] = f"{flip}, which gives {got}, and then rounded that to {choices[i]}"

    ys = [p[1] for p in pts]
    y0, y1 = _window(ys, q(d["ystep"]), every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.fit_slope_alt1", m=str(m), b=str(b), gap=str(q(d["prec"])),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    return Item("tvdata.fit_slope_alt1", "line of best fit", "medium", seed,
                f"{d['intro'].format(n=count_word(n))} {d['ask']}", "mcq", E(key),
                letter,
                f"The drawn line {'rises' if m > 0 else 'falls'} "
                f"{num_str(abs(m) * 10)} for every 10 it runs, a slope of about "
                f"{num_str(key)}.",
                choices, reasons, latex, figure=fig, params=P)


# -------------------------------------------------------------- the residual

# pickby "x": the stem names the point by its x-value, which must be a whole
# number on the page; "highest": the stem names the highest plotted point.
RESID_ALT = [
    dict(intro="A teacher compared the number of hours each of {n} students studied for "
               "a history exam with the student's score on the exam. A line of best fit "
               "for the data is also shown.",
         ask="For the student who studied {x} hours, which of the following is closest to "
             "the difference between the student's actual score and the score predicted "
             "by the line of best fit?",
         pickby="x", title="Study Time and Exam Score", xlabel="Time studied (hours)",
         ylabel="Exam score",
         x0=0, x1=11, xa=1, xb=10, xstep=1, xlabel_every=1, ystep=2, ylabel_every=5,
         gap=2, prec=1, n=10, mnum=(25, 40), mden=10, ymid=(62, 70)),
    dict(intro="Each dot in the scatterplot represents one of {n} wheat fields, showing "
               "the rainfall, in inches, the field received during the growing season and "
               "the field's yield, in bushels per acre. A line of best fit is also shown.",
         ask="For the field that received {x} inches of rainfall, which of the following "
             "is closest to the difference between the field's actual yield and the "
             "yield predicted by the line of best fit?",
         pickby="x", title="Rainfall and Wheat Yield", xlabel="Rainfall (inches)",
         ylabel="Yield (bushels per acre)",
         x0=8, x1=30, xa=10, xb=28, xstep=2, xlabel_every=1, ystep=2, ylabel_every=5,
         gap=2, prec=1, n=10, mnum=(10, 20), mden=10, ymid=(40, 50)),
    dict(intro="A taxi company compared the length, in miles, of {n} trips with the fare, "
               "in dollars, for each trip. A line of best fit for the data is also shown.",
         ask="For the trip that was {x} miles long, which of the following is closest to "
             "the difference between the actual fare, in dollars, and the fare predicted "
             "by the line of best fit?",
         pickby="x", title="Trip Length and Fare", xlabel="Trip length (miles)",
         ylabel="Fare (dollars)",
         x0=0, x1=22, xa=2, xb=20, xstep=2, xlabel_every=1, ystep=2, ylabel_every=5,
         gap=2, prec=1, n=10, mnum=(20, 30), mden=10, ymid=(25, 35)),
    dict(intro="A doctor recorded the age, in years, and the systolic blood pressure, in "
               "millimeters of mercury (mm Hg), of {n} patients. The scatterplot shows the "
               "data along with a line of best fit.",
         ask="For the patient who is {x} years old, which of the following is closest to "
             "the difference between the patient's actual blood pressure and the blood "
             "pressure predicted by the line of best fit?",
         pickby="x", title="Age and Blood Pressure", xlabel="Age (years)",
         ylabel="Systolic blood pressure (mm Hg)",
         x0=25, x1=80, xa=30, xb=75, xstep=5, xlabel_every=2, ystep=5, ylabel_every=2,
         gap=5, prec=1, n=10, mnum=(5, 9), mden=10, ymid=(125, 132)),
    dict(intro="For {n} towns in a region, the scatterplot shows each town's population, "
               "in thousands, and the average monthly rent, in dollars, for an apartment "
               "in the town, along with the line of best fit.",
         ask="For the town with the greatest average monthly rent, which of the following "
             "is closest to the difference between the actual average rent and the rent "
             "predicted by the line of best fit?",
         pickby="highest", title="Population and Monthly Rent",
         xlabel="Population (thousands)", ylabel="Average monthly rent (dollars)",
         x0=0, x1=110, xa=10, xb=100, xstep=10, xlabel_every=2, ystep=50, ylabel_every=2,
         gap=50, prec=10, n=10, mnum=(5, 9), mden=1, ymid=(1_150, 1_250)),
    dict(intro="A cross-country coach recorded the number of miles each of {n} runners "
               "trained per week and each runner's time, in minutes, in a 5-kilometer "
               "race. A line of best fit for the data is also shown.",
         ask="For the runner who trained {x} miles per week, which of the following is "
             "closest to the difference between the runner's actual race time and the "
             "time predicted by the line of best fit?",
         pickby="x", title="Training Distance and Race Time",
         xlabel="Training per week (miles)", ylabel="Race time (minutes)",
         x0=5, x1=60, xa=10, xb=55, xstep=5, xlabel_every=2, ystep=1, ylabel_every=2,
         gap=1, prec=1, n=10, mnum=(-12, -6), mden=100, ymid=(22, 25)),
    dict(intro="An engineer recorded the speed, in miles per hour, and the fuel economy, "
               "in miles per gallon, of a car on each of {n} test drives. A line of best "
               "fit for the data is also shown.",
         ask="For the test drive at {x} miles per hour, which of the following is closest "
             "to the difference between the car's actual fuel economy and the fuel "
             "economy predicted by the line of best fit?",
         pickby="x", title="Speed and Fuel Economy", xlabel="Speed (miles per hour)",
         ylabel="Fuel economy (miles per gallon)",
         x0=25, x1=80, xa=30, xb=75, xstep=5, xlabel_every=2, ystep=1, ylabel_every=2,
         gap=1, prec=1, n=10, mnum=(-25, -15), mden=100, ymid=(30, 34)),
]


def residual_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, xs=None,
                  resid=None, n=None, j=None, gap=None, wrongs=None) -> Item:
    """How far one plotted point sits from the line of best fit."""
    d = RESID_ALT[rng.randrange(len(RESID_ALT))] if ctx is None else RESID_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or d["n"]
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        b = q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    gap = q(gap if gap is not None else d["gap"])
    if resid is None:
        resid = wiggle(rng, n, gap)
    pts = fit_scatter(m, b, xs, resid)
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    rs = [q(v) for v in resid]
    if j is None:
        j = max(range(n), key=lambda i: ys[i]) if d["pickby"] == "highest" \
            else rng.randrange(n)
    if d["pickby"] == "x" and q(xs[j]).denominator != 1:
        raise ItemError("the stem would print an x-value as a fraction")
    if d["pickby"] == "highest" and ys.index(max(ys)) != j:
        raise ItemError("the point the question names is not the highest one plotted")
    if d["pickby"] == "highest":
        rest = sorted(ys)[:-1]
        if not rest or max(ys) - rest[-1] < q(d["ystep"]):
            raise ItemError("the highest plotted point is within a gridline of the "
                            "next highest, so no reader could tell which is meant")
    if rs[j] <= 0:
        raise ItemError("the stem asks for a difference, so the point named must lie "
                        "above the line")
    key = snap(rs[j], q(d["prec"]), strict=True)
    if key <= 0:
        raise ItemError("that point lies on the line, so there is no gap to measure")

    def positive(v):
        # a free draw may print 0 or a negative difference, but never a negative
        # count of gridlines or a reading below the axis
        return E(v) if v > 0 else None

    # the gap a student measures at the wrong dot: the neighbours of the point
    # named by its x-value, or the next highest point
    if d["pickby"] == "highest":
        second = sorted(range(n), key=lambda i: ys[i])[-2]
        near = {"next_highest": ("measured the gap at the second highest point, not the "
                                 "highest", E(_snap(abs(rs[second]), gap)))}
    else:
        near = {"left_point": ("measured the gap at the point to the left of the one "
                               "named", E(_snap(abs(rs[j - 1]), gap)) if j > 0 else None),
                "right_point": ("measured the gap at the point to the right of the one "
                                "named",
                                E(_snap(abs(rs[j + 1]), gap)) if j + 1 < n else None)}
    pool = {
        "one_low": ("counted one gridline too few",
                    E(key - gap) if key - gap >= 0 else None),
        "one_high": ("counted one gridline too many", E(key + gap)),
        "two_high": ("counted two gridlines too many", E(key + 2 * gap)),
        "two_low": ("counted two gridlines too few",
                    E(key - 2 * gap) if key - 2 * gap >= 0 else None),
        "point_y": ("gave the y-coordinate of the point itself",
                    positive(_snap(ys[j], gap))),
        "line_y": ("gave the value the line predicts, not the gap",
                   positive(_snap(m * xs[j] + b, gap))),
        "double": ("doubled the gap", E(2 * key)),
        "biggest": ("measured at the point furthest from the line, not the one named",
                    E(_snap(max(abs(v) for v in rs), gap))),
        "reversed": ("subtracted the actual value from the predicted value", E(-key)),
        **near,
    }
    fixed = ["one_low", "one_high", "two_high", "two_low", "point_y", "double",
             "line_y", "biggest"]
    order = fixed + ["reversed", *near]
    free = wrongs is None and ctx is None
    if free:
        # a free draw: the fixed order above put the key first or second, so the
        # draw chooses which named slips sit below the key and which above; the
        # key is one or two gridlines in most draws, so few slips fit below it
        # and D is weighted up. A draw the fixed order refused is refused still,
        # so every seed keeps the question it made before (as in the parent).
        as_before(key, pick(pool, fixed), rng, apart=q(d["ystep"]), value=rs[j],
                  suffix=d.get("suffix", ""))
        wrongs = spread(rng, pool, key, order, signed=True, apart=q(d["ystep"]),
                        ok=guarded(closest_guard, rs[j], key), weights=(1, 1, 1, 2))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, signed=free,
                                                   suffix=d.get("suffix", ""))
    vals = [q(c.replace("−", "-").replace(",", "").rstrip("%")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, q(d["ystep"]))
    closest_guard(rs[j], key, others)

    y0, y1 = _window(ys, q(d["ystep"]), every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.residual_alt1", m=str(m), b=str(b), j=j, gap=str(gap),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    stem = (f"{d['intro'].format(n=count_word(n))} "
            f"{d['ask'].format(x=num_str(xs[j]))}").strip()
    return Item("tvdata.residual_alt1", "line of best fit", "medium", seed, stem, "mcq",
                E(key), letter,
                f"The point is at about {num_str(ys[j], 1)} and the line predicts "
                f"about {num_str(m * xs[j] + b, 1)} there.",
                choices, reasons, latex, figure=fig, params=P)


# ------------------------------------------------- the slope over k units of x

SCALE_ALT = [
    dict(intro="A greenhouse manager recorded the number of hours of light each of {n} "
               "tomato plants received per day and the weight, in grams, of the tomatoes "
               "each plant produced in one week. The line of best fit for the data has a "
               "slope of approximately {m}.",
         ask="According to this estimate, how many more grams of tomatoes are predicted "
             "for each increase of {k} hours of light per day?",
         title="Light and Tomato Harvest", xlabel="Light per day (hours)",
         ylabel="Weight of tomatoes (grams)",
         x0=6, x1=18, xa=8, xb=16, xstep=1, xlabel_every=2, ystep=100, ylabel_every=1,
         res=30, mnum=(40, 90), mden=1, ymid=(550, 700), k=(2, 6)),
    dict(intro="For {n} weeks, a bookstore compared the number of hours it was open each "
               "week with its weekly sales, in dollars. A line of best fit is shown, and "
               "its slope is approximately {m}.",
         ask="According to this estimate, how many more dollars in weekly sales are "
             "predicted for each increase of {k} hours that the store is open?",
         title="Hours Open and Weekly Sales", xlabel="Hours open per week",
         ylabel="Weekly sales (dollars)",
         x0=35, x1=75, xa=40, xb=70, xstep=5, xlabel_every=2, ystep=500, ylabel_every=1,
         res=120, mnum=(40, 70), mden=1, ymid=(3_500, 4_200), k=(2, 10)),
    dict(intro="A fitness study tracked the number of steps, in thousands, that each of "
               "{n} people walked in one day and the number of calories each person "
               "burned by walking. The line of best fit for the data has a slope of "
               "approximately {m}.",
         ask="According to this estimate, how many more calories are predicted to be "
             "burned for each increase of {k} thousand steps?",
         title="Steps and Calories Burned", xlabel="Steps (thousands)",
         ylabel="Calories burned",
         x0=0, x1=16, xa=2, xb=14, xstep=2, xlabel_every=1, ystep=50, ylabel_every=2,
         res=15, mnum=(30, 50), mden=1, ymid=(280, 340), k=(2, 8)),
    dict(intro="A trucking company recorded the driving time, in hours, and the distance "
               "driven, in miles, for {n} deliveries. The slope of the line of best fit "
               "for the data is approximately {m}.",
         ask="Based on this estimate, how many more miles are predicted to be driven for "
             "each increase of {k} hours of driving time?",
         title="Driving Time and Distance", xlabel="Driving time (hours)",
         ylabel="Distance (miles)",
         x0=0, x1=11, xa=1, xb=10, xstep=1, xlabel_every=1, ystep=50, ylabel_every=2,
         res=15, mnum=(45, 60), mden=1, ymid=(280, 320), k=(2, 6)),
    dict(intro="On each of {n} days, a cafe owner recorded the high temperature, in "
               "degrees Fahrenheit (°F), and the number of hot drinks the cafe sold. The "
               "line of best fit for the data has a slope of approximately {m}.",
         ask="According to this estimate, how many fewer hot drinks are predicted to be "
             "sold for each increase of {k} degrees Fahrenheit in the high temperature?",
         title="Temperature and Hot Drinks Sold", xlabel="High temperature (°F)",
         ylabel="Hot drinks sold",
         x0=35, x1=85, xa=40, xb=80, xstep=5, xlabel_every=2, ystep=25, ylabel_every=2,
         res=10, mnum=(-6, -3), mden=1, ymid=(220, 260), k=(2, 10), negated=True),
    dict(intro="For {n} students, a teacher recorded the number of hours each student "
               "spent on practice problems and the student's score on a math test. The "
               "line of best fit for the data has a slope of approximately {m}.",
         ask="According to this estimate, how many more points on the test are predicted "
             "for each increase of {k} hours spent on practice problems?",
         title="Practice Time and Test Score", xlabel="Practice time (hours)",
         ylabel="Test score",
         x0=0, x1=10, xa=1, xb=9, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         res=2, mnum=(3, 6), mden=1, ymid=(62, 70), k=(2, 5), ymax=100),
    dict(intro="A community theater tracked the number of newspaper advertisements it "
               "placed before each of {n} productions and the number of tickets it sold "
               "for each production. The line of best fit has a slope of approximately "
               "{m}.",
         ask="According to this estimate, how many more tickets are predicted to be sold "
             "for each increase of {k} advertisements?",
         title="Advertisements and Tickets Sold", xlabel="Number of advertisements",
         ylabel="Tickets sold",
         x0=0, x1=14, xa=2, xb=12, xstep=2, xlabel_every=1, ystep=50, ylabel_every=2,
         res=12, mnum=(15, 30), mden=1, ymid=(320, 380), k=(2, 6)),
]


def slope_scaled_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, k=None,
                      xs=None, resid=None, n=None) -> Item:
    """The slope is stated; report the change it predicts over k units of x."""
    d = SCALE_ALT[rng.randrange(len(SCALE_ALT))] if ctx is None else SCALE_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    k = q(k) if k is not None else Q(rng.randint(*d["k"]))
    if m == 0 or k <= 1:
        raise ItemError("the stated slope and step must both be real")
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
    key = abs(m) * k
    if key.denominator != 1:
        raise ItemError("that step gives an answer that is not a whole number")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a count below zero is not one of these charts")
    if "ymax" in d and max(ys) > d["ymax"]:
        raise ItemError("a reading above what the situation allows, such as a score over 100")
    y0, y1 = _window(ys, q(d["ystep"]), every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.slope_scaled_alt1", m=str(m), k=str(k))
    stem = (f"{d['intro'].format(n=count_word(n), m=num_str(m))} "
            f"{d['ask'].format(k=num_str(k))}")
    return Item("tvdata.slope_scaled_alt1", "line of best fit", "hard", seed, stem, "spr",
                E(key), E(key).gridin(),
                f"A slope of {num_str(m)} means a change of {num_str(abs(m))} for "
                f"each 1, so {num_str(abs(m))} × {num_str(k)} = {num_str(key)} for "
                f"each {num_str(k)}.", figure=fig, params=P,
                spr_mistakes=gridin_mistakes(E(key), [
                    Mis("reported the one-unit change without scaling to the stated interval",
                        E(abs(m))),
                    Mis("divided the one-unit change by the interval instead of multiplying",
                        E(abs(m) / k)),
                    Mis("used one fewer unit of change than the interval states",
                        E(abs(m) * (k - 1))),
                ]))


# ------------------------------------------------------- naming the equation
#
# A sibling of `fit_equation`, added for the Bluebook practice tests (item C2),
# whose bare stems print the line intercept first ("y = 9.4 − 0.9x") on wider
# windows than the parent's contexts draw.

EQ_ALT = [
    dict(intro="The scatterplot shows the relationship between two variables, x and y.",
         ask="Which of the following equations is the most appropriate linear model for "
             "the data shown?",
         title="", xlabel="x", ylabel="y", lhs="y", var="x", order="intercept_first",
         places=None, x0=0, x1=10, xa=0, xb=Q(48, 5), xstep=1, xlabel_every=1,
         ystep=1, ylabel_every=1, res=Q(1, 2), mnum=(-12, -4), mden=10, ymid=(4, 6)),
    dict(intro="",
         ask="Which of the following equations is the most appropriate linear model for "
             "the data shown in the scatterplot?",
         title="", xlabel="x", ylabel="y", lhs="y", var="x", order="slope_first",
         places=None, x0=0, x1=10, xa=Q(1, 2), xb=5, xstep=1, xlabel_every=1,
         ystep=1, ylabel_every=1, res=Q(1, 4), mnum=(-25, -12), mden=10, ymid=(4, 6)),
    dict(intro="The scatterplot shows the relationship between two variables, x and y. A "
               "line of best fit is also shown.",
         ask="Which of the following equations best represents the line of best fit "
             "shown?",
         title="", xlabel="x", ylabel="y", lhs="y", var="x", order="slope_first",
         places=None, x0=0, x1=14, xa=4, xb=14, xstep=2, xlabel_every=1,
         ystep=2, ylabel_every=1, res=Q(1, 2), mnum=(6, 14), mden=10, ymid=(9, 12)),
    dict(intro="A gardener measured the height y, in centimeters, of a sunflower x days "
               "after it sprouted, on {n} different days.",
         ask="Which of the following equations is the most appropriate linear model for "
             "the data?",
         title="Height of a Sunflower", xlabel="Days after sprouting",
         ylabel="Height (centimeters)", lhs="y", var="x", order="slope_first",
         places=None, x0=0, x1=30, xa=4, xb=28, xstep=2, xlabel_every=2,
         ystep=5, ylabel_every=2, res=2, mnum=(15, 30), mden=10, ymid=(30, 40)),
    dict(intro="A shipping company recorded the weight x, in pounds, of {n} packages and "
               "the cost y, in dollars, to ship each one. A line of best fit is also "
               "shown.",
         ask="Which of the following could be an equation of the line of best fit?",
         title="Package Weight and Shipping Cost", xlabel="Weight (pounds)",
         ylabel="Shipping cost (dollars)", lhs="y", var="x", order="intercept_first",
         places=None, x0=0, x1=22, xa=2, xb=20, xstep=2, xlabel_every=1,
         ystep=2, ylabel_every=2, res=Q(1, 2), mnum=(5, 12), mden=10, ymid=(14, 20)),
]


def fit_equation_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, xs=None,
                      resid=None, n=None, alt_m=None, year0=None, wrongs=None) -> Item:
    """Four equations are printed; one could be the drawn line of best fit."""
    d = EQ_ALT[rng.randrange(len(EQ_ALT))] if ctx is None else EQ_ALT[ctx]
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
        b = q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    if b == 0:
        raise ItemError("a line of best fit through the origin hides its intercept")
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    y0, y1 = _window(ys, q(d["ystep"]), every=d["ylabel_every"])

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
        # two misreadings the Bluebook pages print that the parent's pool lacks
        "both_signs": ("gave both the slope and the y-intercept the wrong sign",
                       show(-m, -b)),
        "swap_both_signs": ("exchanged the slope and the y-intercept and gave both the "
                            "wrong sign", show(-b, -m)),
    }
    order = ["swap", "slope_sign", "swap_sign", "swap_intercept_sign",
             "intercept_sign", "slope_double",
             "slope_half", "no_intercept", "b_twice", "m_twice", "slope_reciprocal",
             "axis_min", "alt_slope", "alt_swap", "both_signs", "swap_both_signs"]
    # a misreading that happens to print the key itself (a slope of 1 is its own
    # reciprocal) is no distractor at all, so it is dropped rather than refused
    mistakes = [mi for mi in pick(pool, order, wrongs) if mi.value != key]
    span = max(ys) - min(ys)
    for miss in mistakes:
        mm, bb = _read_back(miss.value, d["var"])
        if max(abs((mm - m) * x + (bb - b)) for x in xs) < span / 4:
            raise ItemError(f"the option {miss.value!r} is too close to the line of "
                            f"best fit to be wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    fmt = dict(n=count_word(n))
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P.update(kind="tvdata.fit_equation_alt1", m=str(m), b=str(b), texts=list(choices),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    stem = f"{d['intro'].format(**fmt)} {d['ask']}".strip()
    return Item("tvdata.fit_equation_alt1", "line of best fit", "medium", seed, stem,
                "mcq", E(0), letter,
                f"The drawn line meets the vertical axis near {num_str(b)} and "
                f"{'rises' if m > 0 else 'falls'} {num_str(abs(m))} for each 1 it "
                f"runs.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------ predicting a y
#
# A sibling of `predict_from_line`, added for the Bluebook practice tests (item
# C2). Its stems ask for the predicted value outright, not the closest option,
# so the line's intercept is drawn as a whole number (bint) and the asked x sits
# on a gridline: the prediction is then exact and nothing is rounded. Its pool
# is the parent's plus one misreading the Bluebook item prints, the value where
# the line meets the vertical axis.

PREDICT_ALT = [
    dict(intro="The scatterplot shows the temperature, in degrees Fahrenheit (°F), and "
               "the distance above sea level, in feet, measured at {n} locations on Mount "
               "Jefferson. A line of best fit is also shown.",
         ask="At a distance of {x} feet above sea level, what is the temperature, in °F, "
             "predicted by the line of best fit?",
         title="", xlabel="Distance above sea level (feet)", ylabel="Temperature (°F)",
         x0=0, x1=9_000, xa=1_000, xb=8_500, xstep=1_000, xlabel_every=2,
         ystep=10, ylabel_every=1, gap=10, res=2, mnum=(-4, -2), mden=1_000,
         bint=(40, 55)),
    dict(intro="A biologist recorded the length, in centimeters, and the mass, in grams, "
               "of {n} trout caught in a lake. The scatterplot shows the data and a line "
               "of best fit.",
         ask="According to the line of best fit, what is the predicted mass, in grams, of "
             "a trout that is {x} centimeters long?",
         title="Length and Mass of Trout", xlabel="Length (centimeters)",
         ylabel="Mass (grams)",
         x0=20, x1=55, xa=24, xb=52, xstep=5, xlabel_every=1,
         ystep=100, ylabel_every=1, gap=100, res=30, mnum=(20, 30), mden=1,
         bint=(-450, -300)),
    dict(intro="For {n} apartments in a building, the scatterplot shows the floor area, in "
               "square feet, and the monthly rent, in dollars, along with a line of best "
               "fit.",
         ask="Based on the line of best fit, what is the predicted monthly rent, in "
             "dollars, for an apartment with a floor area of {x} square feet?",
         title="Floor Area and Monthly Rent", xlabel="Floor area (square feet)",
         ylabel="Monthly rent (dollars)",
         x0=400, x1=1_600, xa=500, xb=1_500, xstep=100, xlabel_every=2,
         ystep=200, ylabel_every=1, gap=200, res=60, mnum=(1, 2), mden=1,
         bint=(200, 500)),
]


def predict_from_line_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                           xq=None, xs=None, resid=None, n=None, wrongs=None) -> Item:
    """A line of best fit is drawn; read the value it predicts at a given x."""
    d = PREDICT_ALT[rng.randrange(len(PREDICT_ALT))] if ctx is None else PREDICT_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    if m == 0:
        raise ItemError("a flat line of best fit predicts nothing")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(6, 10)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    b = q(b) if b is not None else Q(rng.randint(*d["bint"]))
    pts = _points(rng, m, b, xs, resid, d["res"])
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")

    step, gap = q(d["ystep"]), q(d["gap"])
    if xq is None:
        inside = [v for v in ticks_between(xa, xb, d["xstep"]) if xa < v < xb]
        if not inside:
            raise ItemError("no gridline inside the data to ask about")
        xq = inside[rng.randrange(len(inside))]
    xq = q(xq)
    if not q(d["x0"]) <= xq <= q(d["x1"]):
        raise ItemError("the question asks about an x outside the chart")
    key = m * xq + b
    if key.denominator != 1 or key <= 0:
        raise ItemError("the stem asks for the prediction itself, so it must be a whole, "
                        "positive number")

    ys = [p[1] for p in pts]
    xstep = q(d["xstep"])
    near = Q(1)
    pool = {
        "one_low": ("read the line one gridline below where it crosses", E(key - gap)),
        "one_high": ("read the line one gridline above where it crosses", E(key + gap)),
        "two_low": ("read the line two gridlines below where it crosses",
                    E(key - 2 * gap)),
        "two_high": ("read the line two gridlines above where it crosses",
                     E(key + 2 * gap)),
        "three_low": ("read the line three gridlines below where it crosses",
                      E(key - 3 * gap)),
        "three_high": ("read the line three gridlines above where it crosses",
                       E(key + 3 * gap)),
        "x_left": ("read the line one gridline to the left of the given x-value",
                   E(_snap(m * (xq - xstep) + b, near))),
        "x_right": ("read the line one gridline to the right of the given x-value",
                    E(_snap(m * (xq + xstep) + b, near))),
        "x_left2": ("read the line two gridlines to the left of the given x-value",
                    E(_snap(m * (xq - 2 * xstep) + b, near))),
        "x_right2": ("read the line two gridlines to the right of the given "
                     "x-value", E(_snap(m * (xq + 2 * xstep) + b, near))),
        "half_x": ("halved the given x-value before reading the line",
                   E(_snap(m * xq / 2 + b, near))),
        "at_end": ("read the line where the data ends instead of at the given "
                   "x-value", E(_snap(m * xb + b, near))),
        "at_start": ("read the line where the data starts instead of at the given "
                     "x-value", E(_snap(m * xa + b, near))),
        "point_high": ("read the highest plotted point instead of the line",
                       E(_snap(max(ys), near))),
        "point_low": ("read the lowest plotted point instead of the line",
                      E(_snap(min(ys), near))),
        "near_point": ("read the plotted point nearest the given x-value instead "
                       "of the line",
                       E(_snap(min(pts, key=lambda p: abs(p[0] - xq))[1], near))),
        "intercept": ("read the line where it meets the vertical axis instead of at the "
                      "given x-value", E(b) if q(d["x0"]) == 0 and b > 0 else None),
    }
    # The parent's fixed order puts the key second in every free draw. Here the
    # number of misreadings below the key is drawn, so the key can print in any
    # of the four places; the rest of the pool stays behind as a fallback.
    below = ["one_low", "two_low", "three_low"]
    above = ["one_high", "two_high", "three_high"]
    k = rng.randrange(4)
    lead = below[:k] + above[:3 - k]
    order = lead + [w for w in below + above + [
        "x_left", "x_right", "point_high", "at_end", "half_x", "near_point", "point_low",
        "at_start", "intercept"] if w not in lead]
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    separated(key, [v for v in vals if v != key], step)

    y0, y1 = _window(list(ys) + [key, b if q(d["x0"]) == 0 else key], step,
                     every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1,
                        xstep=d["xstep"], ystep=step, xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    stem = (f"{d['intro'].format(n=count_word(n))} "
            f"{d['ask'].format(x=num_str(xq))}")
    P = dict(kind="tvdata.predict_from_line_alt1", m=str(m), b=str(b), xq=str(xq),
             gap="1", xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    return Item("tvdata.predict_from_line_alt1", "line of best fit", "easy", seed, stem,
                "mcq", E(key), letter,
                f"The line of best fit passes {num_str(xq)} at {num_str(key)}.",
                choices, reasons, latex, figure=fig, params=P)
