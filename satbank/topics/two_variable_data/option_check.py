"""Read the four printed options back, and the picture, and check only one is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, and it never looks at the figure at all: the audit
re-derives the answer from `item.params`, which is the same set of numbers the
template drew the chart from. So two whole classes of defect pass every gate the
engine has --

* an item with two true statements, or two equations that both fit, and
* an item whose picture has drifted away from the answer it is supposed to carry.

This script closes both. It imports no template, no renderer and no solver:
`generate` gives it the finished item exactly as a student receives it, and
everything after that comes from the printed stem, the printed options and the
SVG's own pixels.

    PYTHONPATH=. python3 satbank/topics/two_variable_data/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 800 --template tvdata.fit_slope
    PYTHONPATH=. python3 .../option_check.py --prove      # show the checks can fail

Three things it does that a checker built on the parameters could not:

* **The scale comes from the printed gridline labels.** `chart()` pairs every
  labelled gridline with its pixel position and fits the pixels-to-data map from
  those pairs alone, then verifies the remaining labels against it. A renderer
  that mislabelled an axis would be caught here and nowhere else.
* **The line of best fit is refitted from the plotted dots.** A "line of best
  fit" item is answerable only if the drawn scatter really has the drawn line as
  its least-squares line, so the dots are recovered from the SVG and refitted.
* **The gridline rule is enforced against the drawn gridlines.** Two options
  closer together than the chart's own gridline spacing cannot be separated by
  any reader, whatever the parameters said.

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction as F

from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"
# Every pixel in the SVG is written to two decimal places, so a value recovered
# from the picture is out by a few parts in ten thousand. A gap the template
# made exactly one gridline wide therefore measures a whisker under one, and
# the comparisons below leave it that whisker.
SLACK = 0.99


class Unreadable(Exception):
    """The printed item is not something this reader understands."""


# ------------------------------------------------------- printed text -> number

def num(text) -> float:
    t = str(text).replace(MINUS, "-").replace(",", "").strip()
    t = t.replace("°F", "").replace("°C", "").replace("%", "").replace("$", "")
    t = t.strip()
    if not t:
        raise Unreadable(f"{text!r} is not a number")
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            return float(a) / float(b)
        return float(t)
    except ValueError as exc:
        raise Unreadable(f"{text!r} is not a number") from exc


def numbers(text: str) -> list:
    return [num(t) for t in re.findall(r"-?−?[\d,]+(?:\.\d+)?", str(text))]


def keyed(item) -> int:
    return "ABCD".index(item.answer)


def option_numbers(item) -> list:
    return [num(c) for c in item.choices]


# ------------------------------------------------------------ SVG -> geometry

GRID = re.compile(r'<line class="gr" x1="([-\d.]+)" y1="([-\d.]+)" '
                  r'x2="([-\d.]+)" y2="([-\d.]+)"/>')
XLAB = re.compile(r'<text class="lb xl" x="([-\d.]+)" y="[-\d.]+" '
                  r'text-anchor="middle">([^<]*)</text>')
YLAB = re.compile(r'<text class="lb yl" x="[-\d.]+" y="([-\d.]+)" '
                  r'text-anchor="end">([^<]*)</text>')
DOT = re.compile(r'<circle class="pt" cx="([-\d.]+)" cy="([-\d.]+)" r="[-\d.]+"/>')
BEST = re.compile(r'<line class="bf" x1="([-\d.]+)" y1="([-\d.]+)" '
                  r'x2="([-\d.]+)" y2="([-\d.]+)"/>')
POLY = re.compile(r'<polyline class="(cv|sr)" points="([^"]*)"/>')
VAXIS = re.compile(r'<line class="ax" x1="([-\d.]+)" y1="[-\d.]+" x2="\1" y2="[-\d.]+"/>')

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def _affine(pairs, what: str):
    """The pixels-to-data map through the labelled gridlines, as a function."""
    pairs = sorted(pairs)
    if len(pairs) < 2:
        raise Unreadable(f"only {len(pairs)} labelled gridlines on the {what} axis")
    (p0, v0), (p1, v1) = pairs[0], pairs[-1]
    if p1 == p0:
        raise Unreadable(f"two {what} labels at the same place")
    k = (v1 - v0) / (p1 - p0)

    def f(p):
        return v0 + k * (p - p0)

    # every pixel in the SVG is rounded to two decimal places, so a recovered
    # value is out by a thousandth of the axis at worst; anything larger is a
    # mislabelled axis rather than a rounding artefact
    tol = abs(v1 - v0) / 1_000
    for p, v in pairs:
        if abs(f(p) - v) > tol:
            raise Unreadable(f"the {what} axis is not evenly labelled: {p} reads "
                             f"{f(p)} but is printed {v}")
    return f, abs(k)


def chart(svg: str) -> dict:
    """Everything a reader with a ruler could take off the picture.

    Nothing here consults the item's parameters. The gridlines give the scale,
    the printed labels give the values, and the map between them is fitted and
    then checked against every label it was not fitted through.
    """
    if not svg:
        raise Unreadable("the item carries no figure")
    grid = [tuple(float(v) for v in g) for g in GRID.findall(svg)]
    verticals = sorted({g[0] for g in grid if g[0] == g[2]})
    horizontals = sorted({g[1] for g in grid if g[1] == g[3]})
    xlabels = [(float(px), t) for px, t in XLAB.findall(svg)]
    ylabels = [(float(py) - 4, num(t)) for py, t in YLAB.findall(svg)]

    numeric = []
    for px, t in xlabels:
        t = t.strip()
        short = [i for i, m in enumerate(MONTHS) if m == t or m[:3] == t]
        if short:
            numeric.append((px, float(short[0] + 1)))
        else:
            numeric.append((px, num(t)))
    X, xk = _affine(numeric, "horizontal")
    Y, yk = _affine(ylabels, "vertical")

    def gaps(vals):
        # pixels are written to two decimal places, so evenly spaced gridlines
        # can still differ by a hundredth of a pixel
        d = [b - a for a, b in zip(vals, vals[1:])]
        if max(d) - min(d) > 0.02:
            raise Unreadable(f"the gridlines are not evenly spaced: "
                             f"{min(d):.4g} to {max(d):.4g}")
        return sum(d) / len(d)

    out = {"X": X, "Y": Y,
           "xstep": gaps(verticals) * xk if len(verticals) > 1 else None,
           "ystep": gaps(horizontals) * yk if len(horizontals) > 1 else None,
           "points": sorted((X(float(a)), Y(float(b))) for a, b in DOT.findall(svg)),
           "line": None, "curve": None, "series": None}
    drawn = BEST.findall(svg)
    if len(drawn) > 1:
        raise Unreadable(f"{len(drawn)} lines of best fit drawn")
    if drawn:
        x1, y1, x2, y2 = (float(v) for v in drawn[0])
        ax1, ay1, ax2, ay2 = X(x1), Y(y1), X(x2), Y(y2)
        if ax1 == ax2:
            raise Unreadable("the drawn line of best fit is vertical")
        m = (ay2 - ay1) / (ax2 - ax1)
        out["line"] = (m, ay1 - m * ax1)
        out["line_span"] = abs(ax2 - ax1)
    for cls, body in POLY.findall(svg):
        pts = []
        for pair in body.split():
            a, b = pair.split(",")
            pts.append((X(float(a)), Y(float(b))))
        out["curve" if cls == "cv" else "series"] = pts
    return out


def regression(points):
    """Least squares by the normal equations, on the recovered dots."""
    n = len(points)
    if n < 3:
        raise Unreadable("too few plotted points to fit a line")
    sx = sum(p[0] for p in points)
    sy = sum(p[1] for p in points)
    sxy = sum(p[0] * p[1] for p in points)
    sxx = sum(p[0] * p[0] for p in points)
    den = n * sxx - sx * sx
    if den == 0:
        raise Unreadable("every plotted point has the same x-value")
    m = (n * sxy - sx * sy) / den
    return m, (sy - m * sx) / n


def agrees(fit, drawn, xs, span):
    """The refitted line and the drawn line must be the same line, to the pixel."""
    lo, hi = min(xs), max(xs)
    off = max(abs((fit[0] - drawn[0]) * x + (fit[1] - drawn[1])) for x in (lo, hi))
    if off > span / 200:
        raise AssertionError(
            f"the drawn line y = {drawn[0]:.4g}x + {drawn[1]:.4g} is not the line of "
            f"best fit of the drawn points, which is y = {fit[0]:.4g}x + {fit[1]:.4g}")


def unique_nearest(item, value, what: str, step=None):
    """Exactly one printed option is nearest `value`, and it is the keyed one.

    A grid-in has no options, so what it prints has to *be* the value, to
    whatever the stem said to round it to -- never more than half a gridline
    away from what the picture shows.
    """
    if item.fmt == "spr":
        got = num(item.answer)
        room = (step or 0) / 2 + 1e-6
        if abs(got - value) > room:
            raise AssertionError(f"{what} is {value:.6g}, the item answers {got}")
        return what
    vals = option_numbers(item)
    d = [abs(v - value) for v in vals]
    best = min(d)
    if sum(1 for v in d if v <= best + 1e-9) != 1:
        raise AssertionError(f"{what} is {value:.6g}, which is equally close to two of "
                             f"{item.choices}")
    if d[keyed(item)] > best + 1e-9:
        raise AssertionError(f"{what} is {value:.6g}, nearest {item.choices[d.index(best)]!r}, "
                             f"but the key is {item.choices[keyed(item)]!r}")
    if step:
        k = vals[keyed(item)]
        for i, v in enumerate(vals):
            if i != keyed(item) and abs(v - k) < step * SLACK:
                raise AssertionError(
                    f"the options {item.choices[keyed(item)]!r} and {item.choices[i]!r} "
                    f"are {abs(v - k):.6g} apart on a chart gridlined every {step:.6g}")
    return what


def at(points, x):
    """The plotted y at x, when exactly one point sits there.

    How near counts as "there" comes from the picture: half the closest gap
    between two plotted points, so a reading is only claimed when the reader
    could not have taken the neighbouring dot instead.
    """
    xs = sorted({p[0] for p in points})
    if len(xs) < 2:
        raise Unreadable("a chart with a single column of points")
    near = min(b - a for a, b in zip(xs, xs[1:])) / 2
    hits = [p for p in points if abs(p[0] - x) <= near]
    if len(hits) != 1:
        raise AssertionError(f"{len(hits)} plotted points within {near:.4g} of "
                             f"x = {x:.6g}")
    return hits[0][1]


def on_curve(curve, x):
    for (xa, ya), (xb, yb) in zip(curve, curve[1:]):
        if xa - 1e-9 <= x <= xb + 1e-9:
            if xb == xa:
                return ya
            return ya + (yb - ya) * (x - xa) / (xb - xa)
    raise Unreadable(f"the drawn curve does not reach x = {x:.6g}")


# ------------------------------------------------------- pulling x out of a stem

def one(stem: str, patterns) -> float:
    for p in patterns:
        m = re.search(p, stem)
        if m:
            return num(m.group(1))
    raise Unreadable(f"no x-value in {stem[:120]!r}")


PREDICT_X = [r"elevation of ([\d,.]+) feet", r"about ([\d,.]+) AU",
             r"[Aa]t x = ([\d,.]+),", r"temperature of ([\d,.]+)°C",
             r"concentration of ([\d,.]+)%"]
POINT_X = [r"the ([\d,.]+)-pound", r"during the (\d+)(?:st|nd|rd|th) growing season",
           r"with ([\d,]+) visitors", r"lasted ([\d,]+) minutes"]
RESID_X = [r"the data point with x = ([\d,.]+)"]
CURVE_X = r"([\d,.]+) (?:miles per hour|centimetres)"


# --------------------------------------------------------------- the checks

def check_point_read(item) -> str:
    c = chart(item.figure)
    x = one(item.stem, POINT_X)
    y = at(c["points"], x)
    # the reader finds the dot by its x-value, so no other dot may be within
    # half a gridline of it along the horizontal axis
    near = sorted(c["points"], key=lambda p: abs(p[0] - x))
    if len(near) > 1 and abs(near[1][0] - x) < c["xstep"] * SLACK / 2:
        raise AssertionError(f"another plotted point sits within half a gridline of "
                             f"x = {x:.6g}")
    return unique_nearest(item, y, "the plotted reading", c["ystep"])


def check_predict(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    span = max(ys) - min(ys)
    fit = regression(pts)
    if c["line"] is not None:
        agrees(fit, c["line"], xs, span)
        fit = c["line"]
    x = one(item.stem, PREDICT_X)
    return unique_nearest(item, fit[0] * x + fit[1], "the line's value", c["ystep"])


def check_fit_slope(item) -> str:
    c = chart(item.figure)
    if c["line"] is None:
        raise AssertionError("a slope question with no line drawn")
    pts = c["points"]
    ys = [p[1] for p in pts]
    agrees(regression(pts), c["line"], [p[0] for p in pts], max(ys) - min(ys))
    # the finest change of slope a reader could see is the one that moves the
    # drawn line by a single gridline over the length it is actually drawn
    step = c["ystep"] / c["line_span"]
    # the intercept slip is what the drawn line reads at the drawn vertical
    # axis: the line has to reach that axis, and the option has to be that
    # reading to within half a gridline
    for opt, why in zip(item.choices, item.reasons):
        if "meets the vertical axis" not in why:
            continue
        axis = VAXIS.search(item.figure)
        if axis is None:
            raise Unreadable("no vertical axis drawn")
        start = float(BEST.search(item.figure).group(1))
        if abs(start - float(axis.group(1))) > 0.5:
            raise AssertionError(f"the option {opt!r} reads where the line meets the vertical "
                                 f"axis, but the drawn line stops short of that axis")
        at = c["line"][0] * c["X"](float(axis.group(1))) + c["line"][1]
        if abs(num(opt) - at) > c["ystep"] / 2:
            raise AssertionError(f"the line meets the vertical axis at {at:.6g}, but the "
                                 f"option naming that reading is {opt!r}")
    return unique_nearest(item, c["line"][0], "the drawn slope", step)


LHS = re.compile(r"^\s*(\w+)\s*=\s*(.+)$")
TERM = re.compile(r"([+−-]?)\s*([\d.,]*)\s*([a-z]?)")


def read_line(text: str) -> tuple:
    """A printed equation as (slope, intercept), read from the string itself."""
    m = LHS.match(text)
    if m is None:
        raise Unreadable(f"cannot read {text!r} as an equation")
    body = m.group(2).replace(" ", "").replace(",", "")
    slope = const = 0.0
    i, names = 0, set()
    while i < len(body):
        t = TERM.match(body, i)
        if t is None or t.end() == i:
            raise Unreadable(f"cannot read {text!r} at {body[i:]!r}")
        sign, digits, name = t.groups()
        v = float(digits) if digits else 1.0
        if sign in ("-", MINUS):
            v = -v
        if name:
            names.add(name)
            slope += v
        else:
            const += v
        i = t.end()
    if len(names) > 1:
        raise Unreadable(f"{text!r} mentions more than one variable")
    return slope, const


def check_fit_equation(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    span = max(ys) - min(ys)
    fit = regression(pts)
    if c["line"] is not None:
        agrees(fit, c["line"], xs, span)
    good = []
    for text in item.choices:
        m, b = read_line(text)
        off = max(abs((m - fit[0]) * x + (b - fit[1])) for x in (min(xs), max(xs)))
        good.append(off <= span / 5)
    if good.count(True) != 1:
        raise AssertionError(f"{good.count(True)} of the four equations fit the drawn "
                             f"points, whose line of best fit is "
                             f"y = {fit[0]:.4g}x + {fit[1]:.4g}")
    if not good[keyed(item)]:
        raise AssertionError("the keyed equation is not the one that fits")
    return "one equation fits the dots"


def check_residual(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("a residual question with no line drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    m, b = c["line"]
    if "greatest percent" in item.stem:
        top = max(p[1] for p in pts)
        chosen = [p for p in pts if abs(p[1] - top) < c["ystep"] / 4]
        if len(chosen) != 1:
            raise AssertionError("two plotted points tie for the greatest reading")
        p = chosen[0]
    else:
        x = one(item.stem, RESID_X)
        p = (x, at(pts, x))
    return unique_nearest(item, abs(p[1] - (m * p[0] + b)), "the gap to the line",
                          c["ystep"])


def check_curve_read(item) -> str:
    c = chart(item.figure)
    if not c["curve"]:
        raise AssertionError("a curve question with no curve drawn")
    xs = [num(t) for t in re.findall(CURVE_X, item.stem)]
    if not xs:
        raise Unreadable(f"no speed in {item.stem[:120]!r}")
    if "greater" in item.stem:
        if len(xs) != 2:
            raise Unreadable("a difference needs two readings")
        value = on_curve(c["curve"], xs[0]) - on_curve(c["curve"], xs[1])
    else:
        value = on_curve(c["curve"], xs[0])
    return unique_nearest(item, value, "the curve's value", c["ystep"])


def _label_xs(text: str) -> list:
    if text.strip() in MONTHS:
        return [float(MONTHS.index(text.strip()) + 1)]
    return numbers(text)


def check_interval(item) -> str:
    c = chart(item.figure)
    pts = c["points"] if c["points"] else c["series"]
    if not pts:
        raise AssertionError("no readings drawn")
    if "greatest average rate" in item.stem or "decrease" in item.stem:
        score = lambda d: -d
    elif "increase" in item.stem:
        score = lambda d: d
    else:
        score = abs
    got = []
    for text in item.choices:
        xs = _label_xs(text)
        if len(xs) != 2:
            raise Unreadable(f"cannot read an interval out of {text!r}")
        got.append(score(at(pts, xs[1]) - at(pts, xs[0])))
    best = max(got)
    if sum(1 for v in got if best - v < c["ystep"] * SLACK) != 1:
        raise AssertionError(f"two offered intervals are within one gridline of the "
                             f"biggest move: {got}")
    if got[keyed(item)] < best - 1e-9:
        raise AssertionError(f"the keyed interval moves {got[keyed(item)]:.6g}, not the "
                             f"biggest {best:.6g}")
    return "one interval moves furthest"


def check_extreme(item) -> str:
    c = chart(item.figure)
    pts = c["points"] if c["points"] else c["series"]
    want_min = "fewest" in item.stem or "least" in item.stem
    got = []
    for text in item.choices:
        xs = _label_xs(text)
        if len(xs) != 1:
            raise Unreadable(f"cannot read a label out of {text!r}")
        got.append(at(pts, xs[0]))
    best = min(got) if want_min else max(got)
    close = [v for v in got if abs(v - best) < c["ystep"] * SLACK]
    if len(close) != 1:
        raise AssertionError(f"two offered readings are within one gridline of the "
                             f"{'least' if want_min else 'greatest'}: {got}")
    if abs(got[keyed(item)] - best) > 1e-9:
        raise AssertionError(f"the keyed reading is {got[keyed(item)]:.6g}, not {best:.6g}")
    return "one reading is the extreme"


def check_rate(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    base = re.search(r"days after January (\d+)", item.stem)
    days = re.findall(r"in flight on January (\d+)", item.stem)
    if base and len(days) == 2:
        xs = [float(d) - float(base.group(1)) for d in days]
    else:
        m = re.search(r"from day (\d+) to day (\d+)", item.stem)
        if m is None:
            raise Unreadable(f"no pair of days in {item.stem[:120]!r}")
        xs = [float(m.group(1)), float(m.group(2))]
    y0 = at(pts, xs[0])
    y1 = at(pts, xs[1])
    want = (y1 - y0) / (xs[1] - xs[0])
    got = num(item.answer)
    if abs(got - want) > max(1e-6, c["ystep"] * 0.02):
        raise AssertionError(f"the chart gives a rate of {want:.6g}, the item answers {got}")
    return "the rate matches the dots"


def check_slope_scaled(item) -> str:
    m = re.search(r"slope of approximately (−?-?[\d.,]+)", item.stem)
    k = re.search(r"for each ([\d.,]+)°[FC] increase", item.stem)
    if not m or not k:
        raise Unreadable(f"no slope and step in {item.stem[:140]!r}")
    want = abs(num(m.group(1))) * num(k.group(1))
    got = num(item.answer)
    if abs(got - want) > 1e-9:
        raise AssertionError(f"a slope of {m.group(1)} over {k.group(1)} is {want:.6g}, "
                             f"the item answers {got}")
    c = chart(item.figure)
    drawn = c["line"]
    if drawn is None:
        raise AssertionError("no line of best fit drawn")
    agrees(regression(c["points"]), drawn, [p[0] for p in c["points"]],
           max(p[1] for p in c["points"]) - min(p[1] for p in c["points"]))
    if abs(abs(drawn[0]) - abs(num(m.group(1)))) > abs(num(m.group(1))) * 0.02:
        raise AssertionError(f"the stem says the slope is {m.group(1)} but the drawn "
                             f"line has slope {drawn[0]:.6g}")
    return "the stated slope is the drawn one"


UP = re.compile(r"As the (.+) increases, the (.+) tends to increase\.")
DOWN = re.compile(r"As the (.+) increases, the (.+) tends to decrease\.")
XDOWN_UP = re.compile(r"As the (.+) decreases, the (.+) tends to increase\.")
XDOWN_DOWN = re.compile(r"As the (.+) decreases, the (.+) tends to decrease\.")


def check_association(item) -> str:
    c = chart(item.figure)
    m, _ = regression(c["points"])
    if c["line"] is not None:
        agrees((m, regression(c["points"])[1]), c["line"], [p[0] for p in c["points"]],
               max(p[1] for p in c["points"]) - min(p[1] for p in c["points"]))
    true = []
    for text in item.choices:
        if text.startswith("There is no association"):
            ok = False
        elif UP.match(text) or XDOWN_DOWN.match(text):
            ok = m > 0
        elif DOWN.match(text) or XDOWN_UP.match(text):
            ok = m < 0
        else:
            raise Unreadable(f"cannot read the statement {text!r}")
        true.append(ok)
    if true.count(True) != 1:
        raise AssertionError(f"{true.count(True)} of the four sentences are true of a "
                             f"line of slope {m:.4g}")
    if not true[keyed(item)]:
        raise AssertionError("the keyed sentence is not the true one")
    return "one sentence describes the direction"


EACH = re.compile(r"^Each year between \d+ and \d+, the average increase in .+ was "
                  r"([\d.]+) \w+\.$")
DECADE = re.compile(r"^Every 10 years between \d+ and \d+, the average increase in .+ "
                    r"was ([\d.]+) \w+\.$")


def check_interpret(item) -> str:
    m = re.search(r"its equation is y = ([\d.]+)x − ([\d.]+)", item.stem)
    if m is None:
        raise Unreadable(f"no equation in {item.stem[:160]!r}")
    slope = float(m.group(1))
    true = []
    for text in item.choices:
        e, d = EACH.match(text), DECADE.match(text)
        if e:
            true.append(abs(float(e.group(1)) - slope) < 1e-9)
        elif d:
            true.append(abs(float(d.group(1)) - 10 * slope) < 1e-9)
        else:
            raise Unreadable(f"cannot read the statement {text!r}")
    if true.count(True) != 1:
        raise AssertionError(f"{true.count(True)} of the four sentences are true of a "
                             f"slope of {slope}")
    if not true[keyed(item)]:
        raise AssertionError("the keyed sentence is not the true one")
    # the drawn line has to be the line the stem writes down
    c = chart(item.figure)
    if c["line"] is None or abs(c["line"][0] - slope) > slope * 0.02:
        raise AssertionError(f"the stem writes a slope of {slope} but the drawn line "
                             f"has slope {c['line'] and c['line'][0]}")
    return "one sentence reads the slope right"


SHAPES = {"A linear model with a positive slope": ("linear", "up"),
          "A linear model with a negative slope": ("linear", "down"),
          "An exponential growth model": ("exponential", "up"),
          "An exponential decay model": ("exponential", "down")}

FALLING = ("remaining", "burns down", "loses", "depreciates", "fewer")


def check_model_type(item) -> str:
    stem = item.stem
    kind = "linear" if "constant rate" in stem or "constant speed" in stem \
        else "exponential"
    if "%" in stem or "doubles" in stem or "compounded" in stem:
        kind = "exponential"
    down = any(w in stem for w in FALLING)
    want = (kind, "down" if down else "up")
    got = [SHAPES.get(c) for c in item.choices]
    if None in got:
        raise Unreadable(f"an option this reader does not know: {item.choices}")
    if len(set(got)) != 4:
        raise AssertionError("the four options do not name four different shapes")
    if got[keyed(item)] != want:
        raise AssertionError(f"the scenario is {want}, the key says {got[keyed(item)]}")
    # each wrong shape's printed reason names the slip from the scene's shape to
    # it: the kind of change, its direction, or both, and nothing else
    same, other = ("amount", "percentage") if want[0] == "linear" else \
        ("percentage", "amount")
    trend = "increases" if want[1] == "up" else "decreases"
    for i, (shape, why) in enumerate(zip(got, item.reasons)):
        if i == keyed(item):
            continue
        says_kind = f"same {same} each unit of time for a change by the same {other}" in why
        says_way = f"missed that the quantity {trend}" in why or f"missed that it {trend}" in why
        if (says_kind, says_way) != (shape[0] != want[0], shape[1] != want[1]):
            raise AssertionError(f"the reason {why!r} does not name the slip from {want} "
                                 f"to {shape}")
    return "one shape matches the scenario, and each reason names its slip"


WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen "
    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
WORDS.update({"twenty-one": 21, "twenty-two": 22, "twenty-three": 23,
              "twenty-four": 24, "twenty-five": 25})


def _minutes(text: str, after: str) -> float:
    tail = text.split(after, 1)[1].strip().split(" ")[0]
    return float(WORDS[tail]) if tail in WORDS else num(tail)


def check_graph_statement(item) -> str:
    c = chart(item.figure)
    pts = c["series"]
    if not pts:
        raise AssertionError("no line graph drawn")
    ts = [p[0] for p in pts]
    vs = [p[1] for p in pts]
    eps = c["ystep"] / 4
    dt = c["xstep"] / 1_000
    total = ts[-1]
    up = sum(ts[i + 1] - ts[i] for i in range(len(pts) - 1) if vs[i + 1] > vs[i] + eps)
    down = sum(ts[i + 1] - ts[i] for i in range(len(pts) - 1) if vs[i + 1] < vs[i] - eps)
    top = max(vs)
    t_top = ts[vs.index(top)]
    false = []
    for text in item.choices:
        if "constant speed for" in text:
            want = _minutes(text, "constant speed for")
            ok = any(abs(ts[i + 1] - ts[i] - want) < dt and abs(vs[i + 1] - vs[i]) < eps
                     for i in range(len(pts) - 1))
        elif "longer period of time" in text:
            ok = up > down + 1e-9
        elif "decreased at a constant rate during the last" in text:
            want = _minutes(text, "during the last")
            ok = abs(total - ts[-2] - want) < dt and vs[-1] < vs[-2] - eps
        elif "reached its maximum during the last" in text:
            want = _minutes(text, "during the last")
            ok = total - t_top <= want + dt
        else:
            raise Unreadable(f"cannot read the statement {text!r}")
        if not ok:
            false.append(text)
    if len(false) != 1:
        raise AssertionError(f"{len(false)} of the four statements are untrue")
    if false[0] != item.choices[keyed(item)]:
        raise AssertionError("the keyed statement is not the untrue one")
    return "one statement is untrue"


QUAD = re.compile(r"([+−-]?)([\d.]*)(x²|x|)")


def read_quad(text: str) -> tuple:
    m = LHS.match(text)
    if m is None:
        raise Unreadable(f"cannot read {text!r} as an equation")
    body = m.group(2).replace(" ", "").replace(",", "")
    a = b = k = 0.0
    i, seen = 0, False
    while i < len(body):
        t = QUAD.match(body, i)
        if t is None or t.end() == i:
            raise Unreadable(f"cannot read {text!r} at {body[i:]!r}")
        sign, digits, tail = t.groups()
        v = float(digits) if digits else 1.0
        if sign in ("-", MINUS):
            v = -v
        if tail == "x²":
            a += v
        elif tail == "x":
            b += v
        else:
            k += v
        seen = True
        i = t.end()
    if not seen:
        raise Unreadable(f"cannot read {text!r} as a quadratic")
    return a, b, k


def check_best_model(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    ys = [p[1] for p in pts]
    span = max(ys) - min(ys)
    good = []
    for text in item.choices:
        a, b, k = read_quad(text)
        good.append(max(abs(a * x * x + b * x + k - y) for x, y in pts) <= span / 6)
    if good.count(True) != 1:
        raise AssertionError(f"{good.count(True)} of the four models fit the drawn dots")
    if not good[keyed(item)]:
        raise AssertionError("the keyed model is not the one that fits")
    return "one model fits the dots"


GROWTH = re.compile(r"the values of (\d+)ˣ and (.+) for (\w) > 0")


def check_growth(item) -> str:
    m = GROWTH.search(item.stem)
    if m is None:
        raise Unreadable(f"cannot read {item.stem[:140]!r}")
    base = float(m.group(1))
    slope, const = read_line("y = " + m.group(2))
    var = m.group(3)
    signs = []
    for i in range(1, 2_001):
        x = i / 40
        d = base ** x - (slope * x + const)
        if d != 0:
            signs.append(d > 0)
    if not any(signs):
        shape = "less"
    elif all(signs):
        shape = "greater"
    else:
        flips = sum(1 for a, b in zip(signs, signs[1:]) if a != b)
        if flips != 1 or signs[0]:
            raise AssertionError("the two graphs cross in a way no option describes")
        shape = "cross"
    got = []
    for text in item.choices:
        if text.startswith(f"For all {var} > 0"):
            got.append("less" if "<" in text else "greater")
        elif text.startswith("There is a constant c"):
            first = text.split(", but if")[0].split("then")[1]
            got.append("cross" if "<" in first else "cross_back")
        else:
            raise Unreadable(f"cannot read the statement {text!r}")
    if len(set(got)) != 4:
        raise AssertionError("the four options do not make four different claims")
    if got.count(shape) != 1 or got[keyed(item)] != shape:
        raise AssertionError(f"the truth is {shape!r} but the key claims "
                             f"{got[keyed(item)]!r}")
    return "one claim about the crossing"


def check_invest(item) -> str:
    if not item.table:
        raise AssertionError("no table of investments")
    rows = {r[0]: r[1:] for r in item.table[1:]}
    if len(rows) != 2:
        raise Unreadable("a table with something other than two accounts")
    (a_name, a_row), (b_name, b_row) = list(rows.items())
    rate = num(a_row[1].split("%")[0]) / 100
    principal = num(a_row[0])
    fee = num(b_row[1].split(" ")[0])
    first = principal * rate
    if first == fee:
        raise AssertionError("the two accounts earn the same in the first year")
    always_more = f"{a_name} always earns more money per year than {b_name}."
    later_more = (f"{a_name} earns less money per year than {b_name} at first but "
                  f"eventually earns more money per year.")
    want = always_more if first > fee else later_more
    if item.choices.count(want) != 1:
        raise AssertionError(f"the true sentence {want!r} is not among the four once")
    if item.choices[keyed(item)] != want:
        raise AssertionError(f"the key is {item.choices[keyed(item)]!r}, the truth is "
                             f"{want!r}")
    # each wrong sentence's printed reason has to lead to that sentence with the
    # numbers in the table: comparing the amounts invested gives "always more"
    # only when A has more invested, comparing the first year only when A earns
    # more that year, and so on
    always_less = f"{a_name} always earns less money per year than {b_name}."
    earlier_more = (f"{a_name} earns more money per year than {b_name} at first but "
                    f"eventually earns less money per year.")
    other = num(b_row[0])
    leads = [("amounts invested", always_more if principal > other else
              always_less if principal < other else None),
             ("only the first year", always_more if first > fee else always_less),
             ("interest is larger than the fixed amount from the first year on",
              always_more),
             ("fixed amount is always larger", always_less),
             ("fixed amount is larger in the first year", later_more),
             ("eventually catches up", earlier_more if first > fee else None),
             ("reversed the order of the crossing", earlier_more if first < fee else None)]
    for i, (text, why) in enumerate(zip(item.choices, item.reasons)):
        if i == keyed(item):
            continue
        to = [goal for phrase, goal in leads if phrase in why]
        if len(to) != 1:
            raise Unreadable(f"a reason this reader does not know: {why!r}")
        if to[0] != text:
            raise AssertionError(f"the reason {why!r} does not lead to {text!r} with "
                                 f"these numbers")
    return "one sentence about the two accounts, and each reason leads to its own"


PAIRS = re.compile(r"x = (.+); y = (.+)")


def check_nonlinear(item) -> str:
    curved = []
    for text in item.choices:
        m = PAIRS.match(text)
        if m is None:
            raise Unreadable(f"cannot read {text!r} as a table")
        xs = numbers(m.group(1))
        ys = numbers(m.group(2))
        if len(xs) != len(ys) or len(xs) < 3:
            raise Unreadable(f"a table with mismatched rows: {text!r}")
        slopes = {round((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]), 9)
                  for i in range(len(xs) - 1)}
        if len(slopes) != 1:
            curved.append(text)
    if len(curved) != 1:
        raise AssertionError(f"{len(curved)} of the four tables are nonlinear")
    if curved[0] != item.choices[keyed(item)]:
        raise AssertionError("the keyed table is not the nonlinear one")
    return "one table is not linear"


# ------------------------------------ math wave m1, C2: Bluebook siblings and kinds

PREDICT_ALT_X = [r"distance of ([\d,.]+) feet", r"that is ([\d,.]+) centimeters long",
                 r"floor area of ([\d,.]+) square feet"]


def check_predict_alt(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    ys = [p[1] for p in pts]
    if c["line"] is None:
        raise AssertionError("a prediction question with no line drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts], max(ys) - min(ys))
    x = one(item.stem, PREDICT_ALT_X)
    m, b = c["line"]
    return unique_nearest(item, m * x + b, "the line's value", c["ystep"])


ALT_SHAPES = {"Increasing linear": ("linear", "up"), "Decreasing linear": ("linear", "down"),
              "Increasing exponential": ("exponential", "up"),
              "Decreasing exponential": ("exponential", "down")}


def check_model_type_alt(item) -> str:
    stem = item.stem
    exponential = "%" in stem or "doubles" in stem or "by half" in stem
    linear = any(w in stem for w in ("constant rate", "each hour", "each minute"))
    if exponential == linear:
        raise Unreadable(f"cannot tell the kind of change in {stem[:140]!r}")
    down = any(w in stem for w in ("descends", "decreases", "losing"))
    want = ("exponential" if exponential else "linear", "down" if down else "up")
    got = [ALT_SHAPES.get(c) for c in item.choices]
    if None in got or len(set(got)) != 4:
        raise AssertionError(f"the four options are not the four shapes: {item.choices}")
    if got[keyed(item)] != want:
        raise AssertionError(f"the scenario is {want}, the key says {got[keyed(item)]}")
    return "one shape matches the scenario"


def check_above_line(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("a count against the line with no line drawn")
    # What a reader sees is the gap on the page: a dot (radius 3.4 px) whose
    # centre is within 6 px of a steep drawn line touches it, whatever its
    # residual in data units. Measured perpendicular to the line, in pixels.
    x1, y1, x2, y2 = (float(v) for v in BEST.search(item.figure).groups())
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    for cx, cy in DOT.findall(item.figure):
        gap = abs((float(cx) - x1) * (y2 - y1) - (float(cy) - y1) * (x2 - x1)) / length
        if gap < 6:
            raise AssertionError(f"a dot's centre is {gap:.1f} px from the drawn line, so "
                                 f"it touches the line and its side cannot be seen")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    m, b = c["line"]
    rs = [y - (m * x + b) for x, y in pts]
    if any(abs(r) < c["ystep"] / 10 for r in rs):
        raise AssertionError("a plotted point is too close to the line to call its side")
    above = sum(1 for r in rs if r > 0)
    want = above if "greater than" in item.stem else len(rs) - above
    if "greater than" not in item.stem and "less than" not in item.stem:
        raise Unreadable(f"no side named in {item.stem[:140]!r}")
    return unique_nearest(item, want, "the count of points on that side")


def check_scaled_fit(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("no line of best fit drawn for data set E")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    k = re.search(r"multiplying [^.]*?by (\d+(?:\.\d+)?)", item.stem)
    if k is None:
        raise Unreadable(f"no factor in {item.stem[:160]!r}")
    k = float(k.group(1))
    m, b = c["line"]
    good = []
    for text in item.choices:
        slope, const = read_line(text)
        good.append(abs(slope - k * m) <= 0.06 + 0.002 * k * m
                    and abs(const - k * b) <= 0.06 + 0.002 * k * b)
    if good.count(True) != 1:
        raise AssertionError(f"{good.count(True)} of the four equations are the scaled "
                             f"line y = {k * b:.4g} + {k * m:.4g}x")
    if not good[keyed(item)]:
        raise AssertionError("the keyed equation is not the scaled line")
    return "one equation is the scaled line"


# ------------------------------------------- math wave m1 siblings (alt templates)
#
# The siblings print the same option forms as their parents, so most share the
# parent's check. These four read a stem the parent's patterns do not know; each
# is the parent's check with the stem patterns of the sibling's situations.

CURVE_ALT_X = (r"([\d,.]+) (?:seconds|meters per second|kilometers per hour|feet|weeks|"
               r"gallons per minute|months)")


def check_curve_read_alt(item) -> str:
    c = chart(item.figure)
    if not c["curve"]:
        raise AssertionError("a curve question with no curve drawn")
    xs = [num(t) for t in re.findall(CURVE_ALT_X, item.stem)]
    if len(xs) == 2:
        value = on_curve(c["curve"], xs[0]) - on_curve(c["curve"], xs[1])
    elif len(xs) == 1:
        value = on_curve(c["curve"], xs[0])
    else:
        raise Unreadable(f"no reading asked for in {item.stem[:120]!r}")
    return unique_nearest(item, value, "the curve's value", c["ystep"])


RESID_ALT_X = [r"who studied ([\d,.]+) hours", r"that received ([\d,.]+) inches",
               r"trip that was ([\d,.]+) miles", r"who is ([\d,.]+) years old",
               r"who trained ([\d,.]+) miles", r"drive at ([\d,.]+) miles per hour"]


def check_residual_alt(item) -> str:
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("a residual question with no line drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    m, b = c["line"]
    if "with the greatest" in item.stem:
        top = max(p[1] for p in pts)
        chosen = [p for p in pts if abs(p[1] - top) < c["ystep"] / 4]
        if len(chosen) != 1:
            raise AssertionError("two plotted points tie for the greatest reading")
        p = chosen[0]
    else:
        x = one(item.stem, RESID_ALT_X)
        p = (x, at(pts, x))
    return unique_nearest(item, abs(p[1] - (m * p[0] + b)), "the gap to the line",
                          c["ystep"])


def check_rate_alt(item) -> str:
    c = chart(item.figure)
    m = re.search(r"from (day|month|year|quiz|game|x =) (\d+) to \1 (\d+)", item.stem)
    if m is None:
        raise Unreadable(f"no pair of readings in {item.stem[:120]!r}")
    xs = [float(m.group(2)), float(m.group(3))]
    want = (at(c["points"], xs[1]) - at(c["points"], xs[0])) / (xs[1] - xs[0])
    got = num(item.answer)
    if abs(got - want) > max(1e-6, c["ystep"] * 0.02):
        raise AssertionError(f"the chart gives a rate of {want:.6g}, the item answers {got}")
    return "the rate matches the dots"


def check_slope_scaled_alt(item) -> str:
    m = re.search(r"approximately (−?-?[\d.,]+)", item.stem)
    k = re.search(r"for each increase of ([\d.,]+)", item.stem)
    if not m or not k:
        raise Unreadable(f"no slope and step in {item.stem[:140]!r}")
    want = abs(num(m.group(1))) * num(k.group(1))
    got = num(item.answer)
    if abs(got - want) > 1e-9:
        raise AssertionError(f"a slope of {m.group(1)} over {k.group(1)} is {want:.6g}, "
                             f"the item answers {got}")
    c = chart(item.figure)
    drawn = c["line"]
    if drawn is None:
        raise AssertionError("no line of best fit drawn")
    agrees(regression(c["points"]), drawn, [p[0] for p in c["points"]],
           max(p[1] for p in c["points"]) - min(p[1] for p in c["points"]))
    if abs(drawn[0] - num(m.group(1))) > abs(num(m.group(1))) * 0.02:
        raise AssertionError(f"the stem says the slope is {m.group(1)} but the drawn "
                             f"line has slope {drawn[0]:.6g}")
    return "the stated slope is the drawn one"


def check_interpret_alt(item) -> str:
    m = re.search(r"y = ([\d.]+)x − ([\d.]+)", item.stem)
    if m is None:
        raise Unreadable(f"no equation in {item.stem[:160]!r}")
    slope = float(m.group(1))
    true = []
    for text in item.choices:
        e, d = EACH.match(text), DECADE.match(text)
        if e:
            true.append(abs(float(e.group(1)) - slope) < 1e-9)
        elif d:
            true.append(abs(float(d.group(1)) - 10 * slope) < 1e-9)
        else:
            raise Unreadable(f"cannot read the statement {text!r}")
    if true.count(True) != 1:
        raise AssertionError(f"{true.count(True)} of the four sentences are true of a "
                             f"slope of {slope}")
    if not true[keyed(item)]:
        raise AssertionError("the keyed sentence is not the true one")
    c = chart(item.figure)
    if c["line"] is None or abs(c["line"][0] - slope) > slope * 0.02:
        raise AssertionError(f"the stem writes a slope of {slope} but the drawn line "
                             f"has slope {c['line'] and c['line'][0]}")
    return "one sentence reads the slope right"


def check_model_prediction_alt(item) -> str:
    """Read the printed model and the asked value, and substitute."""
    m = re.search(r"= (\d+)([a-z]) \+ (\d+)", item.stem)
    if m is None:
        raise Unreadable(f"no linear model in {item.stem[:160]!r}")
    asked = item.stem.rstrip("?").rsplit(". ", 1)[-1]
    xs = [num(t) for t in re.findall(r"\d[\d,]*(?:\.\d+)?", asked)]
    if len(xs) != 1:
        raise Unreadable(f"the question {asked!r} does not name one value")
    want = float(m.group(1)) * xs[0] + float(m.group(3))
    got = num(item.answer)
    if abs(got - want) > 1e-9:
        raise AssertionError(f"the model gives {want:.6g}, the item answers {got}")
    return "the model's value"


# ------------------------------------------------ math wave m2: hard practice in depth
#
# Three new kinds read a stem the older checks do not know. Each is decided
# from the printed stem, the printed options and the SVG, as above.

STEP_K = re.compile(r"for each (?:additional|increase of) (?:([\d,.]+) )?")


def check_fit_slope_hard(item) -> str:
    """The drawn slope, read on the axes' own scales, over the k units the stem names."""
    c = chart(item.figure)
    if c["line"] is None:
        raise AssertionError("a slope question with no line drawn")
    pts = c["points"]
    ys = [p[1] for p in pts]
    agrees(regression(pts), c["line"], [p[0] for p in pts], max(ys) - min(ys))
    hit = STEP_K.search(item.stem)
    if hit is None:
        raise Unreadable(f"no step of x in {item.stem[:160]!r}")
    k = num(hit.group(1)) if hit.group(1) else 1.0
    if ("decrease" in item.stem) != (c["line"][0] < 0):
        raise AssertionError("the stem names the wrong direction for the drawn line")
    return unique_nearest(item, abs(c["line"][0]) * k, "the drawn change over the step",
                          c["ystep"] / c["line_span"] * k)


SAY = re.compile(r"increases by \$?([\d,.]+)\b.* for each additional (?:([\d,]+) )?")
SCALE = {"hundreds": 100.0, "thousands": 1_000.0}


def check_interpret_units(item) -> str:
    """Convert the printed slope to one unit of x; exactly one sentence says that."""
    c = chart(item.figure)
    if c["line"] is None:
        raise AssertionError("no line of best fit drawn")
    eq = re.search(r"equation (y = [^,]+), where", item.stem)
    if eq is None:
        raise Unreadable(f"no equation in {item.stem[:200]!r}")
    m, b = read_line(eq.group(1))
    lm, lb = c["line"]
    if abs(lm - m) > 0.002 * abs(m) + 1e-6:
        raise AssertionError(f"the printed slope {m} is not the drawn line's {lm:.4g}")
    ux = re.search(r"x is the [^,]+, in (hundreds|thousands)\b", item.stem)
    uy = re.search(r"y is the [^,.]+, in (hundreds|thousands)\b", item.stem)
    if ux is None:
        raise Unreadable("the stem does not say what x counts")
    rate = m * (SCALE[uy.group(1)] if uy else 1.0) / SCALE[ux.group(1)]
    true = []
    for text in item.choices:
        hit = SAY.search(text)
        if hit is None:
            raise Unreadable(f"cannot read the sentence {text!r}")
        per = num(hit.group(2)) if hit.group(2) else 1.0
        true.append(abs(num(hit.group(1)) / per - rate) <= 1e-9 * max(1.0, rate))
    if true.count(True) != 1:
        raise AssertionError(f"{true.count(True)} of the four sentences state the slope "
                             f"of {m} correctly in the sentence's units")
    if not true[keyed(item)]:
        raise AssertionError("the keyed sentence is not the true one")
    return "one sentence converts the slope"


MOVES = [
    (re.compile(r"adding ([\d.]+) to the y-coordinate"), "add_y"),
    (re.compile(r"raises the price of every bag by \$([\d.]+)"), "add_y"),
    (re.compile(r"multiplying the x-coordinate of each data point in data set E by "
                r"([\d.]+)"), "scale_x"),
    (re.compile(r"adding ([\d.]+) to the x-coordinate"), "add_x"),
]


def check_shifted_fit(item) -> str:
    """Move the drawn line the way the stem moves the points; one option is it."""
    c = chart(item.figure)
    if c["line"] is None:
        raise AssertionError("no line of best fit drawn for the first data set")
    pts = c["points"]
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    m, b = c["line"]
    want = back = None
    for pattern, move in MOVES:
        hit = pattern.search(item.stem)
        if hit:
            v = num(hit.group(1))
            want = {"add_y": (m, b + v), "scale_x": (m / v, b),
                    "add_x": (m, b - m * v)}[move]
            back = {"add_y": lambda s, k, v=v: (s, k - v),
                    "scale_x": lambda s, k, v=v: (s * v, k),
                    "add_x": lambda s, k, v=v: (s, k + s * v)}[move]
            break
    if want is None and re.search(r"measured in decades since (\d+) instead of in years "
                                  r"since \1", item.stem):
        want = (m * 10, b)
        back = lambda s, k: (s / 10, k)
    if want is None:
        hit = re.search(r"x, the number of years since (\d{4}).* years since (\d{4}) "
                        r"instead", item.stem)
        if hit:
            v = num(hit.group(2)) - num(hit.group(1))
            want = (m, b + m * v)
            back = lambda s, k, v=v: (s, k - s * v)
    if want is None:
        raise Unreadable(f"no move of the data in {item.stem[:200]!r}")
    good = []
    for text in item.choices:
        slope, const = read_line(text)
        good.append(abs(slope - want[0]) <= 0.02 + 0.002 * abs(want[0])
                    and abs(const - want[1]) <= 0.06 + 0.002 * abs(want[1]))
    if good.count(True) != 1:
        raise AssertionError(f"{good.count(True)} of the four equations are the moved line "
                             f"y = {want[1]:.4g} + {want[0]:.4g}x")
    if not good[keyed(item)]:
        raise AssertionError("the keyed equation is not the moved line")
    # The other half: a wrong line has to be wrong on the page. Undo the move on
    # it; the line that gives must sit at least a gridline off the drawn one
    # somewhere over the dots, or a reader who misread the drawn line by less
    # than a gridline would land on it by doing everything right.
    xs = [p[0] for p in pts]
    for i, text in enumerate(item.choices):
        if i == keyed(item):
            continue
        s0, k0 = back(*read_line(text))
        off = max(abs((s0 - m) * x + (k0 - b)) for x in (min(xs), max(xs)))
        if off < c["ystep"] * SLACK:
            raise AssertionError(f"undoing the move on {text!r} gives a line {off:.3g} from "
                                 f"the drawn one, on a chart gridlined every "
                                 f"{c['ystep']:.4g}")
    return "one equation is the moved line"



# ------------------------------------------- meeting 2026-12-07, task 3: scenario siblings

SCEN_SAYS = re.compile(r"^As .+ increases by (1|10) ([^,]+), .+ is predicted to (increase|decrease) by "
                       r"([\d,.]+)\b[^.]*\.$")


def _places(text: str) -> int:
    return len(text.split(".")[1]) if "." in text else 0


def rounds_off(amount: str, printed: list) -> None:
    """An option amount that is a number of the printed equation cut to fewer places (0.74 beside 0.744) puts a
    precision on the page the equation does not have (blind solve T6)."""
    a = amount.replace(",", "")
    for s in printed:
        s = s.replace(",", "")
        k = _places(a)
        if a != s and k < _places(s) and F(s) != F(a) and (F(s) * 10 ** k + F(1, 2)) // 1 == F(a) * 10 ** k:
            raise AssertionError(f"an option prints {a}, the equation's {s} rounded")


def check_interpret_scenario(item) -> str:
    """The equation printed in the stem decides all four sentences, and the drawn line is that equation."""
    eq = re.search(r"its equation is (y = .+?), where x is (.+?) and y is ", item.stem)
    if eq is None:
        raise Unreadable(f"no equation in {item.stem[:200]!r}")
    m, b = read_line(eq.group(1))
    phrase = re.search(r", in ([^,]+),", eq.group(2) + ",")
    printed = re.findall(r"\d[\d,]*(?:\.\d+)?", eq.group(1))
    true = []
    for text in item.choices:
        hit = SCEN_SAYS.match(text)
        if hit is None:
            raise Unreadable(f"cannot read the sentence {text!r}")
        rounds_off(hit.group(4), printed)
        per, unit, way, amount = int(hit.group(1)), hit.group(2), hit.group(3), num(hit.group(4))
        if per == 10 and phrase and unit != phrase.group(1):
            raise AssertionError(f"the sentence steps x by 10 {unit} but x is counted in {phrase.group(1)}")
        signed = amount if way == "increase" else -amount
        true.append(abs(signed / per - m) <= 1e-9 * max(1.0, abs(m)))
    if true.count(True) != 1:
        raise AssertionError(f"{true.count(True)} of the four sentences are true of the printed slope {m}")
    if not true[keyed(item)]:
        raise AssertionError("the keyed sentence is not the true one")
    c = chart(item.figure)
    if c["line"] is None or abs(c["line"][0] - m) > abs(m) * 0.02:
        raise AssertionError(f"the stem writes a slope of {m} but the drawn line has slope "
                             f"{c['line'] and c['line'][0]}")
    xs = [p[0] for p in c["points"]]
    mid = (min(xs) + max(xs)) / 2
    if abs(c["line"][0] * mid + c["line"][1] - (m * mid + b)) > c["ystep"] / 2:
        raise AssertionError("the drawn line is not the printed equation's line")
    pts = c["points"]
    ys = [p[1] for p in pts]
    agrees(regression(pts), c["line"], xs, max(ys) - min(ys))
    return "one sentence reads the printed slope right"



def check_predict_scenario(item) -> str:
    """The drawn line's value at the x the question names (the last 'is <number>' in the stem)."""
    c = chart(item.figure)
    pts = c["points"]
    ys = [p[1] for p in pts]
    if c["line"] is None:
        raise AssertionError("a prediction question with no line drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts], max(ys) - min(ys))
    hits = re.findall(r" is \$?([\d,.]*\d)", item.stem)
    if not hits:
        raise Unreadable(f"no x-value in {item.stem[-160:]!r}")
    x = num(hits[-1])
    m, b = c["line"]
    if item.fmt == "spr":
        # no equation is printed, so a typed answer must be on the page: the asked x is a vertical gridline, the
        # line crosses it on a horizontal gridline, and the key is that gridline's value (blind solve T6)
        if "rounded to the nearest" in item.stem:
            raise AssertionError("a grid-in read off a chart asks for a rounding the gridlines do not show")
        xstep, ystep = c["xstep"], c["ystep"]
        if abs(x / xstep - round(x / xstep)) > 0.01:
            raise AssertionError(f"the asked x = {x:g} is not on a vertical gridline (every {xstep:g})")
        got = num(item.answer)
        if abs(got / ystep - round(got / ystep)) > 0.01:
            raise AssertionError(f"the key {got:g} is not a gridline value (every {ystep:g})")
        if abs(m * x + b - got) > ystep * 0.02:
            raise AssertionError(f"the line crosses x = {x:g} at {m * x + b:.6g}, not on the gridline {got:g}")
        return "the line crosses the asked x on the keyed gridline"
    return unique_nearest(item, m * x + b, "the line's value", c["ystep"])



def check_residual_scenario(item) -> str:
    """The signed difference (the dot's y minus the line's y) at the named dot, named by its x or as the
    highest or lowest one: a dot below the line gives a negative key (review T6 wave 2)."""
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("a residual question with no line drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    m, b = c["line"]
    extreme = [(word, pick) for word, pick in (("the greatest y-value", max), ("the least y-value", min))
               if word in item.stem]
    if extreme:
        end = extreme[0][1](p[1] for p in pts)
        chosen = [p for p in pts if abs(p[1] - end) < c["ystep"] * SLACK]
        if len(chosen) != 1:
            raise AssertionError("two plotted points sit within a gridline of the named reading")
        p = chosen[0]
    else:
        x = one(item.stem, RESID_X)
        p = (x, at(pts, x))
    gap = p[1] - (m * p[0] + b)
    if abs(gap) < c["ystep"] / 2:
        raise AssertionError("the named point lies on the line")
    return unique_nearest(item, gap, "the dot's y minus the line's y", c["ystep"])


CHECKS = {
    "tvdata.point_read": check_point_read,
    "tvdata.predict_from_line": check_predict,
    "tvdata.predict_from_line_alt2": check_predict,
    "tvdata.fit_slope": check_fit_slope,
    "tvdata.fit_equation": check_fit_equation,
    "tvdata.residual": check_residual,
    "tvdata.curve_read": check_curve_read,
    "tvdata.interval_change": check_interval,
    "tvdata.series_extreme": check_extreme,
    "tvdata.rate_of_change": check_rate,
    "tvdata.slope_scaled": check_slope_scaled,
    "tvdata.association": check_association,
    "tvdata.interpret_slope": check_interpret,
    "tvdata.model_type": check_model_type,
    "tvdata.graph_statement": check_graph_statement,
    "tvdata.best_model": check_best_model,
    "tvdata.growth_compare": check_growth,
    "tvdata.invest_compare": check_invest,
    "tvdata.nonlinear_table": check_nonlinear,
    # math wave m1 siblings
    "tvdata.model_prediction_grid_alt1": check_model_prediction_alt,
    "tvdata.interval_change_alt1": check_interval,
    "tvdata.series_extreme_alt1": check_extreme,
    "tvdata.curve_read_alt1": check_curve_read_alt,
    "tvdata.rate_of_change_alt1": check_rate_alt,
    "tvdata.fit_slope_alt1": check_fit_slope,
    "tvdata.residual_alt1": check_residual_alt,
    "tvdata.slope_scaled_alt1": check_slope_scaled_alt,
    "tvdata.association_alt1": check_association,
    "tvdata.interpret_slope_alt1": check_interpret_alt,
    "tvdata.graph_statement_alt1": check_graph_statement,
    "tvdata.best_model_alt1": check_best_model,
    "tvdata.invest_compare_alt1": check_invest,
    "tvdata.fit_equation_alt1": check_fit_equation,
    "tvdata.predict_from_line_alt1": check_predict_alt,
    "tvdata.model_type_alt1": check_model_type_alt,
    "tvdata.above_line": check_above_line,
    "tvdata.scaled_fit": check_scaled_fit,
    # math wave m2
    "tvdata.fit_equation_alt1_alt1": check_fit_equation,
    "tvdata.fit_equation_alt1_hard1": check_fit_equation,
    "tvdata.best_model_hard1": check_best_model,
    "tvdata.fit_slope_hard1": check_fit_slope_hard,
    "tvdata.nonlinear_table_hard1": check_nonlinear,
    "tvdata.interpret_slope_hard1": check_interpret_units,
    "tvdata.shifted_fit": check_shifted_fit,
    # meeting 2026-12-07, task 3: scenario siblings (families/scenario.py)
    "tvdata.interpret_slope_alt2": check_interpret_scenario,
    "tvdata.fit_slope_alt2": check_fit_slope,
    "tvdata.best_model_alt2": check_best_model,
    "tvdata.fit_equation_alt1_alt2": check_fit_equation,
    "tvdata.association_alt2": check_association,
    "tvdata.predict_from_line_alt3": check_predict_scenario,
    # wave 2 (families/scenario2.py)
    "tvdata.residual_alt2": check_residual_scenario,
    "tvdata.above_line_alt1": check_above_line,
    "tvdata.fit_equation_alt2": check_fit_equation,
}

SPR = {"tvdata.rate_of_change", "tvdata.slope_scaled", "tvdata.rate_of_change_alt1",
       "tvdata.slope_scaled_alt1", "tvdata.model_prediction_grid_alt1"}


# --------------------------------------------------- proving the check can fail

def prove() -> int:
    """A check nobody has seen fail is worth nothing: break four items on purpose."""
    import copy
    bad = 0

    def expect(name, mutate, why):
        """Break one generated item on purpose and insist the check sees it."""
        nonlocal bad
        item = None
        for seed in range(1, 60):
            try:
                made = generate(name, seed)
            except ItemError:
                continue
            if made.fmt == "mcq":          # every injection swaps or rewrites an option
                item = copy.deepcopy(made)
                break
        if item is None:
            bad += 1
            print(f" FAIL  {why}: no multiple-choice draw to break")
            return
        mutate(item)
        try:
            CHECKS[name](item)
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {why}\n         caught: {str(exc)[:110]}")
            return
        bad += 1
        print(f" FAIL  {why} was NOT caught")

    def point_at_key(item):
        i = "ABCD".index(item.answer)
        item.choices[i], item.choices[(i + 1) % 4] = (item.choices[(i + 1) % 4],
                                                      item.choices[i])

    expect("tvdata.predict_from_line", point_at_key,
           "a prediction keyed to the wrong option")
    def tilt_the_line(it):
        it.figure = _tilt(it.figure)

    expect("tvdata.fit_slope", tilt_the_line,
           "a line of best fit drawn at the wrong slope")

    def second_truth(it):
        """Add the sentence that says the same thing the other way round."""
        text = it.choices[keyed(it)]
        m = DOWN.match(text) or UP.match(text)
        if m is None:
            raise Unreadable(text)
        tail = "decrease" if UP.match(text) else "increase"
        twin = f"As the {m.group(1)} decreases, the {m.group(2)} tends to {tail}."
        slot = next(i for i in range(4)
                    if i != keyed(it) and it.choices[i] != twin)
        it.choices[slot] = twin

    expect("tvdata.association", second_truth,
           "an association item with two true sentences")
    expect("tvdata.nonlinear_table",
           lambda it: it.choices.__setitem__(
               (keyed(it) + 1) % 4, "x = 1, 2, 3, 4; y = 3, 9, 27, 81"),
           "a table item with two nonlinear tables")
    # the m1 siblings: their own stem readers have to see a defect too
    expect("tvdata.residual_alt1", point_at_key,
           "a sibling residual keyed to the wrong option")
    expect("tvdata.curve_read_alt1", point_at_key,
           "a sibling curve reading keyed to the wrong option")
    expect("tvdata.association_alt1", second_truth,
           "a sibling association item with two true sentences")
    expect("tvdata.interpret_slope_alt1",
           lambda it: it.choices.__setitem__((keyed(it) + 1) % 4, it.choices[keyed(it)]),
           "a sibling slope item with the true sentence printed twice")
    expect("tvdata.above_line", point_at_key, "a count of points keyed to the wrong option")

    def dot_on_line(it):
        """Move the first dot onto the drawn line, 2 px off it."""
        x1, y1, x2, y2 = (float(v) for v in BEST.search(it.figure).groups())
        dot = DOT.search(it.figure)
        cx = float(dot.group(1))
        cy = y1 + (y2 - y1) * (cx - x1) / (x2 - x1) - 2
        it.figure = it.figure.replace(dot.group(0),
                                      f'<circle class="pt" cx="{cx}" cy="{cy:.2f}" r="3.4"/>')

    expect("tvdata.above_line", dot_on_line, "a dot drawn touching the line")
    expect("tvdata.scaled_fit",
           lambda it: it.choices.__setitem__(keyed(it), "y = 1 + 1x"),
           "a scaled-line item whose keyed equation is not the scaled line")

    def swap_reasons(it):
        """Give two wrong options each other's reason."""
        i, j = [k for k in range(4) if k != keyed(it)][:2]
        it.reasons[i], it.reasons[j] = it.reasons[j], it.reasons[i]

    expect("tvdata.model_type", swap_reasons,
           "a model-type item whose reasons name the wrong slips")
    expect("tvdata.invest_compare", swap_reasons,
           "an investment item whose reasons lead to the wrong sentences")
    # math wave m2: the new checks have to see a defect too
    expect("tvdata.fit_slope_hard1", point_at_key,
           "a change over k units keyed to the wrong option")
    expect("tvdata.fit_slope_hard1", tilt_the_line,
           "a slope on two scales drawn at the wrong slope")
    expect("tvdata.fit_equation_alt1_hard1", tilt_the_line,
           "an off-the-page intercept item whose line is not the dots' best fit")

    def second_true_sentence(it):
        """Restate the true sentence over 10 times as many units, which is also true."""
        text = it.choices[keyed(it)]
        hit = SAY.search(text)
        per = num(hit.group(2)) if hit.group(2) else 1.0
        amount = num(hit.group(1)) * 10
        twin = text.replace(hit.group(1), f"{amount:g}", 1)
        twin = re.sub(r"for each additional (?:[\d,]+ )?", "for each additional "
                      f"{per * 10:g} ", twin)
        it.choices[(keyed(it) + 1) % 4] = twin

    expect("tvdata.interpret_slope_hard1", second_true_sentence,
           "a units item with two true sentences")
    expect("tvdata.shifted_fit",
           lambda it: it.choices.__setitem__(keyed(it), "y = 1 + 100x"),
           "a moved-line item whose keyed equation is not the moved line")
    def near_the_key(it):
        """A wrong line a third of a gridline from the moved line: unreadable."""
        slope, const = read_line(it.choices[keyed(it)])
        step = chart(it.figure)["ystep"]
        it.choices[(keyed(it) + 1) % 4] = f"y = {const + step / 3:g} + {slope:g}x"

    expect("tvdata.shifted_fit", near_the_key,
           "a moved-line item with a wrong line under a gridline from the key")
    expect("tvdata.best_model_hard1", point_at_key,
           "a sign-pattern quadratic keyed to the wrong model")
    expect("tvdata.nonlinear_table_hard1",
           lambda it: it.choices.__setitem__(
               (keyed(it) + 1) % 4, "x = 1, 2, 4, 7; y = 3, 5, 7, 9"),
           "an uneven-x table item with two nonlinear tables")
    # meeting 2026-12-07, task 3: the scenario siblings' checks have to see a defect too

    def scenario_twin(it):
        """Restate the true sentence over 10 units of x and 10 times the amount, which is also true."""
        text = it.choices[keyed(it)]
        hit = SCEN_SAYS.match(text)
        many = re.search(r", in ([^,]+),", re.search(r"where x is (.+?) and y is ", it.stem).group(1) + ",")
        amount = num(hit.group(4)) * 10
        twin = text.replace(f"by 1 {hit.group(2)},", f"by 10 {many.group(1) if many else hit.group(2)},", 1)
        twin = twin.replace(f"by {hit.group(4)}", f"by {amount:g}", 1)
        it.choices[(keyed(it) + 1) % 4] = twin

    expect("tvdata.interpret_slope_alt2", scenario_twin,
           "a scenario slope item with two true sentences")
    expect("tvdata.fit_slope_alt2", tilt_the_line,
           "a scenario slope item whose drawn line is not the dots' best fit")
    expect("tvdata.best_model_alt2", point_at_key,
           "a scenario height model keyed to the wrong equation")
    expect("tvdata.fit_equation_alt1_alt2", point_at_key,
           "a scenario equation item keyed to the wrong equation")
    expect("tvdata.association_alt2", second_truth,
           "a scenario association item with two true sentences")
    expect("tvdata.predict_from_line_alt3", point_at_key,
           "a scenario prediction keyed to the wrong option")

    def round_intercept(it):
        """Print a number of the equation cut by one place in a wrong option (0.74 beside 0.744)."""
        eq = re.search(r"its equation is (y = .+?), where", it.stem).group(1)
        b_text = (re.findall(r"\d[\d,]*\.\d+", eq) or ["0"])[-1]
        k = _places(b_text)
        whole = (F(b_text.replace(",", "")) * 10 ** (k - 1) + F(1, 2)) // 1
        cut = str(whole) if k == 1 else f"{whole // 10 ** (k - 1)}.{whole % 10 ** (k - 1):0{k - 1}d}"
        i = (keyed(it) + 1) % 4
        hit = SCEN_SAYS.match(it.choices[i])
        it.choices[i] = it.choices[i].replace(f"by {hit.group(4)}", f"by {cut}", 1)

    expect("tvdata.interpret_slope_alt2", round_intercept,
           "a scenario slope item whose option rounds the printed intercept")

    def spr_off_grid():
        """A grid-in prediction whose key is moved a fifth of a gridline off the gridline the line crosses."""
        nonlocal bad
        name, why = "tvdata.predict_from_line_alt3", "a scenario grid-in prediction keyed off the gridlines"
        item = next((it for it in (generate(name, s) for s in range(3, 120, 6)) if it.fmt == "spr"), None)
        if item is None:
            bad += 1
            print(f" FAIL  {why}: no grid-in draw to break")
            return
        item = copy.deepcopy(item)
        item.answer = f"{num(item.answer) + chart(item.figure)['ystep'] / 5:g}"
        try:
            CHECKS[name](item)
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {why}\n         caught: {str(exc)[:110]}")
            return
        bad += 1
        print(f" FAIL  {why} was NOT caught")

    spr_off_grid()
    # wave 2
    expect("tvdata.residual_alt2", point_at_key, "a scenario residual keyed to the wrong option")
    expect("tvdata.above_line_alt1", dot_on_line, "a scenario count with a dot drawn touching the line")
    expect("tvdata.fit_equation_alt2", point_at_key,
           "a scenario equation item (any window) keyed to the wrong equation")
    # wave 3
    expect("tvdata.scaled_fit_alt1", point_at_key,
           "a converted-line item keyed to the wrong equation")
    expect("tvdata.graph_statement_alt2", point_at_key,
           "a scenario speed graph keyed to a true statement")
    # the maximum statement rewritten so its window starts on the peak: still true by the parent's reading,
    # arguable to a student (review W3f)
    say = {v: w for w, v in WORDS.items()}
    say.update({30: "thirty", 35: "thirty-five"})
    for seed in range(1, 200):
        it = copy.deepcopy(generate("tvdata.graph_statement_alt2", seed))
        j = next(i for i, t in enumerate(it.choices) if "reached its maximum during the last" in t)
        if j == keyed(it):
            continue
        pts = chart(it.figure)["series"]
        top = max(p[1] for p in pts)
        t_top = next(t for t, v in pts if v == top)
        word = it.choices[j].split("during the last ", 1)[1].split(" ")[0]
        it.choices[j] = it.choices[j].replace(f"the last {word} ", f"the last {say[round(pts[-1][0] - t_top)]} ")
        try:
            CHECKS["tvdata.graph_statement_alt2"](it)
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   a scenario speed graph whose peak is on the edge of the last stretch\n"
                  f"         caught: {str(exc)[:110]}")
        else:
            bad += 1
            print(" FAIL  a scenario speed graph whose peak is on the edge of the last stretch was NOT caught")
        break
    # task 5 (families/fixes_t5.py): a parent draw with the peak on the edge, served under the sibling's name
    for parent, sib in T5_GRAPH.items():
        bad += _prove_peak_edge(parent, sib)
    return 1 if bad else 0


def _tilt(svg: str) -> str:
    """Move one end of the drawn line of best fit by twelve pixels."""
    m = BEST.search(svg)
    if m is None:
        raise Unreadable("no line to tilt")
    x1, y1, x2, y2 = (float(v) for v in m.groups())
    return svg.replace(m.group(0),
                       f'<line class="bf" x1="{x1}" y1="{y1}" x2="{x2}" '
                       f'y2="{y2 - 12}"/>')


# ------------------------------------------- wave 3 (families/scenario_w3.py)

def check_scaled_scenario(item) -> str:
    """tvdata.scaled_fit_alt1: the factor is read from the stem ("multiplying it by 2.54"), the line off the
    picture; options print three significant figures, so the slope must agree to 3% and the intercept to a
    quarter of a gridline, scaled."""
    c = chart(item.figure)
    pts = c["points"]
    if c["line"] is None:
        raise AssertionError("no line of best fit drawn")
    agrees(regression(pts), c["line"], [p[0] for p in pts],
           max(p[1] for p in pts) - min(p[1] for p in pts))
    k = re.search(r"by multiplying it by (\d+(?:\.\d+)?)\.", item.stem)
    if k is None:
        raise Unreadable(f"no factor in {item.stem[:200]!r}")
    k = float(k.group(1))
    m, b = c["line"]
    good = []
    for text in item.choices:
        slope, const = read_line(text)
        good.append(abs(slope - k * m) <= 0.03 * abs(k * m)
                    and abs(const - k * b) <= k * c["ystep"] / 4 + 0.006 * abs(k * b))
    if good.count(True) != 1:
        raise AssertionError(f"{good.count(True)} of the four equations are the converted line "
                             f"y = {k * b:.4g} + {k * m:.4g}x")
    if not good[keyed(item)]:
        raise AssertionError("the keyed equation is not the converted line")
    return "one equation is the converted line"


def check_graph_statement_alt2(item) -> str:
    """tvdata.graph_statement_alt2: the parent's reading, and the peak a whole gridline away from the start of
    "the last N minutes" (review W3f, blind solve: a peak on the window's first minute makes the statement
    arguable). The parents' check is left as it is."""
    out = check_graph_statement(item)
    c = chart(item.figure)
    pts = c["series"]
    total, top = pts[-1][0], max(p[1] for p in pts)
    eps, dt = c["ystep"] / 4, c["xstep"] / 1_000
    for text in item.choices:
        if "reached its maximum during the last" in text:
            start = total - _minutes(text, "during the last")
            near = [t for t, v in pts if v > top - eps and abs(t - start) < c["xstep"] - dt]
            if near:
                raise AssertionError(f"the greatest speed, at {near[0]:g} minutes, is on the edge of the last "
                                     f"{total - start:g} minutes")
    return out


CHECKS["tvdata.scaled_fit_alt1"] = check_scaled_scenario
CHECKS["tvdata.graph_statement_alt2"] = check_graph_statement_alt2


# ------------------------------------------- task 5 (families/fixes_t5.py)

# corrected sibling -> the parent it replaces in serving; each is the parent's item with the peak a whole gridline
# away from the start of "the last N minutes", so the scenario sibling's check applies as it is
T5_GRAPH = {
    "tvdata.graph_statement": "tvdata.graph_statement_alt3",
    "tvdata.graph_statement_alt1": "tvdata.graph_statement_alt4",
}
for _sib in T5_GRAPH.values():
    CHECKS[_sib] = check_graph_statement_alt2


def _prove_peak_edge(parent: str, sib: str) -> int:
    """The fault the blind solve found: a parent draw whose peak is on the first minute of "the last N minutes",
    relabelled as the sibling. The sibling's check must refuse it. Returns 1 if it was not caught."""
    import copy
    why = f"a {sib.split('.', 1)[1]} speed graph whose peak is on the edge of the last stretch"
    for seed in range(200):
        try:
            it = generate(parent, seed)
        except ItemError:
            continue
        c = chart(it.figure)
        pts = c["series"]
        top = max(v for _, v in pts)
        if not any(v > top - c["ystep"] / 4 and abs(t - pts[-3][0]) < c["xstep"] / 1_000 for t, v in pts):
            continue
        it = copy.deepcopy(it)
        it.template = sib
        try:
            CHECKS[sib](it)
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {why}\n         caught: {str(exc)[:110]}")
            return 0
        print(f" FAIL  {why} was NOT caught")
        return 1
    print(f" FAIL  {why}: no parent draw with the peak on the edge to break")
    return 1


# ------------------------------------------------------------------- driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=400,
                    help="seeds to try per template (default 400)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--prove", action="store_true",
                    help="inject known-bad items and show they are caught")
    args = ap.parse_args()
    if args.prove:
        return prove()

    worst = 0
    for name in (args.template or list(CHECKS)):
        checker = CHECKS[name]
        made = bad = 0
        what = ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if item.fmt == "mcq" and len(item.choices) != 4:
                continue
            made += 1
            try:
                what = checker(item)
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty()[:1400])
        mark = "  ok  " if not bad else " FAIL "
        print(f"{mark} {name:<28} {made:>5,} items, {bad} defects   ({what})")
        worst |= 1 if bad else 0
    return worst


if __name__ == "__main__":
    sys.exit(main())
