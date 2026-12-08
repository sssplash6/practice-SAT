"""Two new kinds of question from the Bluebook practice tests (math wave m1, C2).

`above_line` asks how many plotted points lie above (or below) the drawn line
of best fit: the sign of each residual, counted. `scaled_fit` draws data set E
with its line of best fit and asks for a line of best fit once every y-value is
multiplied by a constant, which multiplies both the slope and the intercept.

Both scatters are built from their line, exactly as in `fit.py`, so the drawn
line really is the least-squares line of the drawn points.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import _Chart, _gutter, chart_scatter
from ..common import (assemble_num, balance, count_word, fit_scatter, num_str, pick, q,
                      regression, snap, spread, wiggle)
from .fit import _window

__all__ = ["above_line", "scaled_fit"]


# ------------------------------------------- how many points above the line

# side: which side of the line the question counts. unit: the size of one step
# of residual, so every point sits visibly off the line (at least 3/4 of a unit,
# never more than 5 units); `above_line` also measures that gap in pixels. The
# units of the three situations were raised in review so that a dot clears a
# steep line on the page as often as in the bare x-y frame.
ABOVE_CTX = [
    dict(intro="The scatterplot shows the relationship between two variables x and y. A "
               "line of best fit for the data is also shown.",
         ask="For how many of the {n} data points is the actual y-value greater than the "
             "y-value predicted by the line of best fit?",
         side="above", title="", xlabel="x", ylabel="y",
         x0=0, x1=10, xa=Q(1, 2), xb=Q(19, 2), xstep=1, xlabel_every=1, ystep=1,
         ylabel_every=1, unit=Q(1, 2), mnum=(5, 15), mden=10, ymid=(4, 6)),
    dict(intro="A teacher plotted the number of hours each of {n} students studied for a "
               "test against the student's score on the test. A line of best fit is also "
               "shown.",
         ask="For how many of the {n} students is the actual test score greater than the "
             "score predicted by the line of best fit?",
         side="above", title="Study Time and Test Score", xlabel="Time studied (hours)",
         ylabel="Test score",
         x0=0, x1=11, xa=1, xb=10, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         unit=3, mnum=(25, 45), mden=10, ymid=(68, 76), ymax=100),
    dict(intro="An orchard owner recorded the height, in feet, of each of {n} apple trees "
               "and the weight, in pounds, of the apples harvested from it. The "
               "scatterplot shows the data and a line of best fit.",
         ask="For how many of the {n} trees is the actual weight of apples harvested less "
             "than the weight predicted by the line of best fit?",
         side="below", title="Tree Height and Apple Harvest", xlabel="Height (feet)",
         ylabel="Apples harvested (pounds)",
         x0=6, x1=20, xa=7, xb=19, xstep=1, xlabel_every=2, ystep=20, ylabel_every=2,
         unit=16, mnum=(10, 20), mden=1, ymid=(180, 240)),
    dict(intro="The scatterplot shows the engine size, in liters, and the fuel economy, in "
               "miles per gallon, of {n} cars, along with a line of best fit.",
         ask="For how many of the {n} cars is the actual fuel economy greater than the "
             "fuel economy predicted by the line of best fit?",
         side="above", title="Engine Size and Fuel Economy", xlabel="Engine size (liters)",
         ylabel="Fuel economy (miles per gallon)",
         x0=1, x1=6, xa=Q(3, 2), xb=Q(11, 2), xstep=Q(1, 2), xlabel_every=2, ystep=2,
         ylabel_every=2, unit=2, mnum=(-6, -3), mden=1, ymid=(26, 32)),
]


def _signed_residuals(rng, xs, unit):
    """Residuals that leave the line as the fit, each visibly off the line."""
    n = len(xs)
    r = [rng.choice((-1, 1)) * rng.randint(1, 3) * unit for _ in range(n)]
    p, q_i = rng.sample(range(n), 2)
    r = balance(xs, r, p, q_i)
    if any(abs(v) < unit * Q(3, 4) or abs(v) > unit * 5 for v in r):
        raise ItemError("a balanced residual sits too close to the line or too far off it")
    return r


def above_line(rng: random.Random, seed: int, *, ctx=None, pts=None, m=None, b=None,
               n=None, wrongs=None) -> Item:
    """Count the plotted points on one side of the drawn line of best fit."""
    d = ABOVE_CTX[rng.randrange(len(ABOVE_CTX))] if ctx is None else ABOVE_CTX[ctx]
    unit = q(d["unit"])
    drawn = pts is None
    if pts is None:
        m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
        if m == 0:
            raise ItemError("a flat line of best fit is not one of these items")
        n = n or rng.randint(8, 12)
        xa, xb = q(d["xa"]), q(d["xb"])
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
        b = q(b) if b is not None else q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
        pts = fit_scatter(m, b, xs, _signed_residuals(rng, xs, unit))
    pts = [(q(x), q(y)) for x, y in pts]
    n = len(pts)
    m, b = regression(pts)
    rs = [y - (m * x + b) for x, y in pts]
    if any(abs(v) < q(d["ystep"]) / 5 for v in rs):
        raise ItemError("a point sits too close to the line to say which side it is on")
    if min(y for _, y in pts) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    if "ymax" in d and max(y for _, y in pts) > d["ymax"]:
        raise ItemError("a reading above what the situation allows, such as a score over 100")
    above = sum(1 for v in rs if v > 0)
    key = above if d["side"] == "above" else n - above
    other = n - key
    if not 2 <= key <= n - 2 or key == other:
        raise ItemError("the count must leave points on both sides and not split them evenly")

    pool = {
        "other_side": ("counted the points on the other side of the line", E(other)),
        "one_more": ("counted a point close to the line as being on the asked side",
                     E(key + 1)),
        "one_less": ("missed one of the points on the asked side of the line",
                     E(key - 1)),
        "other_side_one_less": ("counted the points on the other side of the line and "
                                "missed one of them", E(other - 1) if other > 1 else None),
        "other_side_one_more": ("counted the points on the other side of the line and "
                                "one more", E(other + 1)),
        "all": ("counted every plotted point", E(n)),
        "two_less": ("missed two of the points on the asked side of the line",
                     E(key - 2) if key > 2 else None),
        "two_more": ("counted two points close to the line as being on the asked side",
                     E(key + 2)),
        "half": ("assumed a line of best fit has as many points above it as below it",
                 E(Q(n, 2)) if n % 2 == 0 else None),
        "other_side_two_less": ("counted the points on the other side of the line and "
                                "missed two of them", E(other - 2) if other > 2 else None),
    }
    order = ["other_side", "one_more", "one_less", "other_side_one_less",
             "other_side_one_more", "all", "two_less", "two_more", "half",
             "other_side_two_less"]
    if wrongs is None and ctx is None:
        # a free draw: the fixed order above put the key second or third, by
        # which side holds more points, so the draw chooses which named slips
        # sit below the key and which above. Three counts fit below the key only
        # when the asked side is the larger one, so D is weighted up.
        wrongs = spread(rng, pool, key, order, weights=(1, 1, 1, 2.5))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(E(key), mistakes, rng)

    ys = [y for _, y in pts]
    y0, y1 = _window(ys, q(d["ystep"]), every=d["ylabel_every"])
    if drawn:
        # The count is only answerable if every dot visibly clears the line on
        # the page. A residual of a fraction of a gridline can still leave a dot
        # touching a steep line, so measure the gap where it is seen: in pixels,
        # perpendicular to the drawn line, on the chart's own data-to-pixel map.
        f = _Chart(d["x0"], d["x1"], y0, y1, 390, 272,
                   _gutter(y0, y1, d["ystep"], d["ylabel_every"], None))
        ax, ay = f.X(d["x0"]), f.Y(m * q(d["x0"]) + b)
        bx, by = f.X(d["x1"]), f.Y(m * q(d["x1"]) + b)
        length = ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5
        for x, y in pts:
            px, py = f.X(x), f.Y(y)
            if abs((px - ax) * (by - ay) - (py - ay) * (bx - ax)) / length < 8:
                raise ItemError("a dot touches the drawn line, so its side cannot be seen")
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.above_line", xs=[str(x) for x, _ in pts], ys=[str(v) for v in ys],
             side=d["side"])
    stem = f"{d['intro'].format(n=count_word(n))} {d['ask'].format(n=n)}"
    side = "above" if d["side"] == "above" else "below"
    return Item("tvdata.above_line", "line of best fit", "medium", seed, stem, "mcq",
                E(key), letter,
                f"Of the {n} plotted points, {key} lie {side} the line of best fit and "
                f"{other} lie on the other side.",
                choices, reasons, latex, figure=fig, params=P)


# ------------------------------------------- every y-value multiplied by k

SCALED_CTX = [
    dict(intro="The scatterplot shows the relationship between two variables, x and y, "
               "for data set E. A line of best fit is shown. Data set F is created by "
               "multiplying the y-coordinate of each data point from data set E by {k}.",
         ask="Which of the following could be an equation of a line of best fit for data "
             "set F?",
         title="", xlabel="x", ylabel="y", k=None, orig="data set E",
         x0=0, x1=22, xa=1, xb=20, xstep=2, xlabel_every=2, ystep=5, ylabel_every=2,
         res=2, mlist=(Q(1, 2), 1, Q(3, 2), 2), brange=(8, 20)),
    dict(intro="The scatterplot shows the age x, in months, and the weight, in kilograms, "
               "of {n} young goats on a farm, along with a line of best fit. The farmer "
               "converts each weight to pounds by multiplying it by {k} and keeps each age "
               "the same.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "converted data, where y is the weight in pounds?",
         title="Age and Weight of Goats", xlabel="Age (months)",
         ylabel="Weight (kilograms)", k=Q(11, 5), orig="the weights in kilograms",
         x0=0, x1=13, xa=1, xb=12, xstep=1, xlabel_every=2, ystep=5, ylabel_every=2,
         res=2, mlist=(2, Q(5, 2), 3), brange=(3, 8)),
    dict(intro="A runner recorded the length, in miles, of her long run in each of the "
               "first {n} weeks of a training plan. The scatterplot shows the length "
               "against x, the number of weeks since the plan began, along with a line of "
               "best fit. She then converts each length to kilometers by multiplying it "
               "by {k}.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "lengths in kilometers, where y is the length in kilometers?",
         title="Long-Run Length", xlabel="Weeks since the plan began",
         ylabel="Length of long run (miles)", k=Q(8, 5), orig="the lengths in miles",
         x0=0, x1=13, xa=1, xb=12, xstep=1, xlabel_every=2, ystep=2, ylabel_every=2,
         res=Q(1, 2), mlist=(Q(1, 2), 1, Q(3, 2)), brange=(3, 6)),
    dict(intro="For {n} households, a water utility recorded the number of people x "
               "living in the household and the household's daily water use, in gallons. "
               "The scatterplot shows the data and a line of best fit. The utility "
               "converts each amount of water to liters by multiplying it by {k}.",
         ask="Which of the following could be an equation of a line of best fit for the "
             "daily water use in liters, where y is the daily water use in liters?",
         title="Household Size and Water Use", xlabel="Number of people",
         ylabel="Daily water use (gallons)", k=Q(19, 5), orig="the water use in gallons",
         x0=0, x1=8, xa=1, xb=7, xstep=1, xlabel_every=1, ystep=50, ylabel_every=1,
         res=12, mlist=(40, 50, 60), brange=(20, 40)),
]


def _one(v) -> str:
    """A coefficient to one decimal place, as the source prints it: 46.8, 12, 5.9."""
    s = num_str(snap(v, Q(1, 10)), 1)
    return s[:-2] if s.endswith(".0") else s


def _line(b, m) -> str:
    """Intercept first, as the source prints it: y = 46.8 + 5.9x."""
    slope = _one(m)
    return f"y = {_one(b)} + {'' if slope == '1' else slope}x"


def scaled_fit(rng: random.Random, seed: int, *, ctx=None, b=None, m=None, k=None,
               xs=None, resid=None, n=None, wrongs=None) -> Item:
    """Multiply every y-value by k: the line of best fit scales the same way."""
    d = SCALED_CTX[rng.randrange(len(SCALED_CTX))] if ctx is None else SCALED_CTX[ctx]
    m = q(m) if m is not None else q(rng.choice(d["mlist"]))
    b = q(b) if b is not None else Q(rng.randint(*d["brange"]))
    if k is None:
        k = q(d["k"]) if d["k"] is not None else Q(rng.randint(15, 49), 10)
    k = q(k)
    if m <= 0 or b <= 0 or k <= 1:
        raise ItemError("these stems scale a rising line up by a factor above 1")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(8, 12)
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

    key = _line(k * b, k * m)
    pool = {
        "intercept_only": ("multiplied the y-intercept by the factor but not the slope",
                           _line(k * b, m)),
        "slope_only": ("multiplied the slope by the factor but not the y-intercept",
                       _line(b, k * m)),
        "unscaled": (f"gave the line of best fit for {d['orig']}, before multiplying",
                     _line(b, m)),
        "divided": ("divided by the factor instead of multiplying",
                    _line(b / k, m / k)),
        "added": ("added the factor to the y-intercept instead of multiplying",
                  _line(b + k, m)),
    }
    order = ["intercept_only", "slope_only", "unscaled", "divided", "added"]
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if len(set(choices)) != 4:
        raise ItemError("two of the four equations print the same")

    y0, y1 = _window(ys + [b], q(d["ystep"]), every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.scaled_fit", k=str(k), xs=[str(v) for v in xs],
             ys=[str(v) for v in ys], texts=list(choices))
    stem = f"{d['intro'].format(n=count_word(n), k=num_str(k))} {d['ask']}"
    return Item("tvdata.scaled_fit", "line of best fit", "hard", seed, stem, "mcq", E(0),
                letter,
                f"The line for {d['orig']} is about y = {_one(b)} + {_one(m)}x, and "
                f"multiplying every y-value by {num_str(k)} multiplies both the "
                f"y-intercept and the slope by {num_str(k)}.",
                choices, reasons, list(choices), figure=fig, params=P)
