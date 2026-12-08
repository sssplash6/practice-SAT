"""Scenario-driven siblings (meeting 2026-12-07, task 3): the parent's mathematics and named wrong answers, with
the situation drawn from the shared scenario library (satbank/scenarios), one case per seed.

  tvdata.interpret_slope_alt2  which sentence says what the printed slope of a line of best fit means (hard,
                               MCQ); scatter cases. Parent: tvdata.interpret_slope (official 3.1).
  tvdata.fit_slope_alt2        which value is closest to the slope of the drawn line of best fit (medium, MCQ);
                               scatter cases. Parent: tvdata.fit_slope (official 2.2, 2.4, 2.12, 3.8).
  tvdata.best_model_alt2       which quadratic is the best model for a scatter of measured heights (easy, MCQ);
                               motion cases (a thrown object, h = h0 + v0 t - g t^2). Parent: tvdata.best_model
                               (official 1.1, 3.5). The scatter structure's cases are linear trends, which
                               would have to be bent into a parabola, so this one reads the motion structure.
                               The scene is the case's actor and scene with no numbers (its setup prints h0
                               and v0, which write the key without the chart); no NO_LANDING case.
  tvdata.fit_equation_alt1_alt2  which equation could be the drawn line of best fit (medium, MCQ); scatter cases
                               whose horizontal axis starts at 0. Same pool, order and tier as
                               tvdata.fit_equation_alt1; served in place of tvdata.fit_equation_alt1_alt1, the
                               one template of its family (math_wave.family) that a variant can stand in for.
  tvdata.association_alt2      which sentence describes the direction of the association (easy, MCQ); scatter
                               cases. Parent: tvdata.association (official 1.13, 1.10).
  tvdata.predict_from_line_alt3  the value the drawn line of best fit predicts at a given x (easy, MCQ and,
                               on one seed in six, a grid-in whose line crosses the asked x on a gridline, so
                               the key is read off the page); scatter cases. Parent:
                               tvdata.predict_from_line, served as its corrected sibling predict_from_line_alt2,
                               whose rule this keeps: every gridline trap is a whole gridline away.

Pattern: satbank/topics/linear_equations_in_two_variables/families/scenario.py. The case comes from
`pick(rng, structure, upto=WAVE)` with an rng-free `where`; every number is drawn from the case's own ranges with
the same rng, then the parent's rejections apply; the stem is the case's text slots plus this template's own
question sentence; params carry `case` and every number the audit needs; the audit never reads the case.

The scatter cases give each measurement a believable spread (x lo..hi, y lo..hi) and a sign. A line of best fit
is drawn whose slope is two significant figures between about half and four fifths of the case's own trend
(y range over x range), through the middle of the case's y range, and the dots are that line plus a residual
vector made orthogonal to 1 and x, so the drawn line really is their least-squares line. Axes are cut on
1, 2 or 5 times a power of ten.
"""

from __future__ import annotations

import math
import random
import re
from fractions import Fraction as Q
from itertools import combinations

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....plot import chart_scatter, fmt_tick, ticks_between
from ....scenarios import draw, fill, units
from ....scenarios import pick as pick_case
from ....scenarios.structures.motion import NO_LANDING
from ..common import (assemble_num, closest_guard, count_word, guarded, num_str, pick, q, regression,
                      separated, snap)
from ..common import _looks, _printed, _round
from .fit import _drawn_run, _read_back, _window, lin_text, slope_why
from .models import _read_quad, quad_text

__all__ = ["interpret_slope_alt2", "fit_slope_alt2", "best_model_alt2", "fit_equation_alt1_alt2",
           "association_alt2", "predict_from_line_alt3"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ shared: words from a case

_IN = re.compile(r", in ([^,]+?)(?=,|$),?")


def _unit_phrase(text: str) -> str | None:
    """'the wheat yield, in bushels per acre, of a field' -> 'bushels per acre'."""
    m = _IN.search(text)
    return m.group(1) if m else None


def _subject(text: str) -> str:
    """'the wheat yield, in bushels per acre, of a field' -> 'the wheat yield of a field'."""
    return _IN.sub("", text, count=1)


def _axis_title(role, text: str) -> str:
    phrase = _unit_phrase(text)
    if phrase is None and role.unit != "count":
        phrase = units.unit(role.unit).many
    head = role.label[:1].upper() + role.label[1:]
    if phrase and (phrase.lower() == role.label.lower() or phrase.lower() in role.label.lower().split()):
        # "Calories", never "Calories (calories)"; "Hours worked", never "Hours worked (hours)": a label that
        # already names its unit prints it once (review T6 wave 2, as one_variable_data's _axis does)
        phrase = None
    return f"{head} ({phrase})" if phrase else head


def _nice_step(span, parts) -> Q:
    """The smallest of 1, 2 or 5 times a power of ten that cuts `span` into at most `parts` pieces."""
    raw = q(span) / parts
    if raw <= 0:
        raise ItemError("nothing to cut")
    e = math.floor(math.log10(float(raw)))
    for k in range(e - 1, e + 3):
        for f in (1, 2, 5):
            s = Q(f) * Q(10) ** k
            if s >= raw:
                return s
    raise ItemError("no step")


def _x_axis(lo, hi) -> tuple:
    """A window on whole gridlines around the case's x range, from 0 when the range starts near it."""
    lo, hi = q(lo), q(hi)
    span = hi - lo
    step = _nice_step(span, 8)
    if 0 <= lo <= span * Q(2, 5):
        x0 = Q(0)
    else:
        x0 = (lo // step) * step
        if lo - x0 < step / 2:
            x0 -= step
        if lo >= 0 and x0 < 0:
            x0 = Q(0)
    x1 = -((-hi) // step) * step
    if x1 - hi < step / 2:
        x1 += step
    return x0, x1, step


# ------------------------------------------------------------------ shared: the scatter

def _scatter_ok(case) -> bool:
    """Cases whose ranges can carry a line of best fit (rng-free, so the pool stays fixed for a seed)."""
    x, y = case.roles["x"], case.roles["y"]
    return q(x.hi) > q(x.lo) and q(y.hi) > q(y.lo) and len(x.grid()) >= 6


def _orthogonal(xs, r) -> list:
    """r minus its own least-squares line: a residual vector, so y = mx + b stays the fitted line."""
    beta, alpha = regression(list(zip(xs, r)))
    return [v - (alpha + beta * x) for x, v in zip(xs, r)]


def _scatter(rng: random.Random, case, m=None, b=None, xs=None, resid=None) -> tuple:
    """(m, b, prec, xs, ys): a line of best fit in the case's own units and the dots it is fitted to."""
    x, y = case.roles["x"], case.roles["y"]
    xlo, xhi, ylo, yhi = q(x.lo), q(x.hi), q(y.lo), q(y.hi)
    trend = (yhi - ylo) / (xhi - xlo)
    top = trend * Q(4, 5)
    prec = Q(10) ** (math.floor(math.log10(float(top))) - 1)
    if m is None:
        k_lo, k_hi = math.ceil(trend * Q(9, 20) / prec), math.floor(top / prec)
        if k_lo > k_hi:
            raise ItemError("no two-figure slope in this case's range")
        m = case.sign * rng.randint(k_lo, k_hi) * prec
    m = q(m)
    if m == 0:
        raise ItemError("a flat line of best fit has nothing to measure")
    lim = case.limits.get("slope")
    if lim is not None and not q(lim[0]) <= m <= q(lim[1]):
        raise ItemError("the slope is outside what this situation shows")
    if xs is None:
        grid = x.grid()
        n = min(rng.randint(8, 12), len(grid))
        xs = sorted(rng.sample(grid, n))
    xs = [q(v) for v in xs]
    if len(set(xs)) < 6:
        raise ItemError("too few members to scatter")
    if xs[-1] - xs[0] < (xhi - xlo) * Q(3, 5):
        raise ItemError("the members bunch up in one part of the range")
    R = yhi - ylo
    if b is None:
        rise = abs(m) * (xs[-1] - xs[0])
        margin = R * Q(2, 25)
        lo_mid, hi_mid = ylo + rise / 2 + margin, yhi - rise / 2 - margin
        if lo_mid > hi_mid:
            raise ItemError("the line does not fit inside the case's range")
        ymid = lo_mid + (hi_mid - lo_mid) * Q(rng.randint(0, 20), 20)
        bstep = Q(10) ** (math.floor(math.log10(float(R))) - 2)
        b = snap(ymid - m * (xs[0] + xs[-1]) / 2, bstep)
    b = q(b)
    # a case may bound the line's value at x = 0 (a spring with no mass hung on it stretches about 0 cm; a
    # 0-mile trail takes about no time): limits["intercept"], blind solve T6
    lim_b = case.limits.get("intercept")
    if lim_b is not None and not q(lim_b[0]) <= b <= q(lim_b[1]):
        raise ItemError("the line's value at x = 0 is outside what this situation shows")
    if resid is None:
        res = R / 25
        resid = _orthogonal(xs, [res * rng.randint(-2, 2) for _ in xs])
    resid = [q(v) for v in resid]
    if all(v == 0 for v in resid):
        raise ItemError("the points landed exactly on the line")
    pts = [(xv, m * xv + b + rv) for xv, rv in zip(xs, resid)]
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    slack = R / 50
    if min(ys) < ylo - slack or max(ys) > yhi + slack:
        raise ItemError("a member falls outside what this situation sees")
    if ylo >= 0 and min(ys) <= 0:
        raise ItemError("a measurement below zero")
    return m, b, prec, xs, ys


def _figure(case, xs, ys, m, b, extra=()) -> tuple:
    """The scatterplot with its line; `extra` are y-values the window must also show (an intercept)."""
    x0, x1, xstep = _x_axis(case.roles["x"].lo, case.roles["x"].hi)
    x0, x1 = min(x0, (min(xs) // xstep) * xstep), max(x1, -((-max(xs)) // xstep) * xstep)
    shown = list(ys) + list(extra)
    ystep = _nice_step(max(shown) - min(shown), 7)
    y0, y1 = _window(shown, ystep)
    yevery = 1
    if len(ticks_between(y0, y1, ystep)) > 9:
        # plot.chart_scatter would label every other gridline from the bottom one, so the window starts
        # on a labelled multiple (0, 100, 200, never 50, 150, 250)
        yevery = 2
        y0, y1 = _window(shown, ystep, every=2)
    # the same for the horizontal axis, whose labels thin out when they would run into each other
    wide_y = max(len(fmt_tick(t)) for t in ticks_between(y0, y1, ystep * yevery))
    room = int((390 - max(46, 24 + round(6.6 * wide_y)) - 16)
               // (6.6 * max(len(fmt_tick(t)) for t in ticks_between(x0, x1, xstep)) + 10))
    xevery = 1
    while len(ticks_between(x0, x1, xstep)) // xevery > room:
        xevery *= 2
    if xevery > 1:
        big = xstep * xevery
        x0 = (x0 // big) * big
        x1 = -((-x1) // big) * big
    fig = chart_scatter(list(zip(xs, ys)), x0=x0, x1=x1, y0=y0, y1=y1, xstep=xstep, ystep=ystep,
                        xlabel_every=xevery, ylabel_every=yevery,
                        xlabel=_axis_title(case.roles["x"], case.text["x_def"]),
                        ylabel=_axis_title(case.roles["y"], case.text["y_def"]), line=(m, b))
    return fig, (x0, x1, xstep, y0, y1, ystep)


def _short_title(title: str) -> str:
    """'Water temperature (degrees Fahrenheit)' -> 'Water temperature (°F)', as SAT charts print it."""
    return title.replace("(degrees Fahrenheit)", "(°F)")


def _chart(case, xs, ys, m, b, extra=()) -> tuple:
    """_figure for this file's six templates (families/scenario2.py imports _figure, so it stays as it is), with
    two fixes from review T6: the right margin holds the last horizontal label ('160,000' and '2,000' ran off
    the page with the default 16 pixels), and degrees Fahrenheit print as °F in an axis title, so a long
    vertical title fits beside its axis."""
    x0, x1, xstep = _x_axis(case.roles["x"].lo, case.roles["x"].hi)
    x0, x1 = min(x0, (min(xs) // xstep) * xstep), max(x1, -((-max(xs)) // xstep) * xstep)
    shown = list(ys) + list(extra)
    ystep = _nice_step(max(shown) - min(shown), 7)
    y0, y1 = _window(shown, ystep)
    yevery = 1
    if len(ticks_between(y0, y1, ystep)) > 9:
        yevery = 2
        y0, y1 = _window(shown, ystep, every=2)
    wide_y = max(len(fmt_tick(t)) for t in ticks_between(y0, y1, ystep * yevery))
    left = max(46, 24 + round(6.6 * wide_y))

    def room(lo, hi):
        right = max(16, math.ceil(3.3 * len(fmt_tick(hi))) + 4)
        wide_x = max(len(fmt_tick(t)) for t in ticks_between(lo, hi, xstep))
        return right, int((390 - left - right) // (6.6 * wide_x + 10))

    right, fits = room(x0, x1)
    xevery = 1
    while len(ticks_between(x0, x1, xstep)) // xevery > fits:
        xevery *= 2
    if xevery > 1:
        big = xstep * xevery
        x0 = (x0 // big) * big
        x1 = -((-x1) // big) * big
        right, _ = room(x0, x1)
    fig = chart_scatter(list(zip(xs, ys)), x0=x0, x1=x1, y0=y0, y1=y1, xstep=xstep, ystep=ystep,
                        xlabel_every=xevery, ylabel_every=yevery,
                        xlabel=_short_title(_axis_title(case.roles["x"], case.text["x_def"])),
                        ylabel=_short_title(_axis_title(case.roles["y"], case.text["y_def"])), line=(m, b),
                        pad=(left, right, 24, 46))
    return fig, (x0, x1, xstep, y0, y1, ystep)


def _plain(case) -> bool:
    """Each measurement reads as one phrase once its unit is cut out. A subject with a comma left in it ('the
    screen size of a television, measured on the diagonal') would need a closing comma in every sentence
    these templates build around it (review T6); rng-free."""
    return "," not in _subject(case.text["x_def"]) and "," not in _subject(case.text["y_def"])


# ------------------------------------------------------------------ shared: fair options

_SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10), Q(1, 100), Q(-1), Q(-2),
           Q(-1, 2))


def _related(a: Q, b: Q) -> bool:
    if a == 0 or b == 0:
        return False
    return b / a in _SIMPLE or a * b in (1, -1) or b == a * a or a == b * b


def _fair(key: Q, vals: list) -> bool:
    """No option set that points at its key: the key is not the midpoint of two options, not the middle of
    an evenly spaced set, not the one option the others are x2, /2, x10, sign or reciprocal of, and not the
    only option of its sign or its look (task 5 trap rules)."""
    allv = [key] + list(vals)
    for u, v in combinations(vals, 2):
        if u + v == 2 * key:
            return False
    s = sorted(allv)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and d[0] == d[1] == d[2] and key in (s[1], s[2]):
        return False
    edges = [sum(_related(allv[a], allv[c]) for c in range(4) if c != a) for a in range(4)]
    if edges[0] >= 2 and edges.count(edges[0]) == 1 and edges[0] == max(edges):
        return False
    for feat in ([v < 0 for v in allv], ["." in num_str(v) for v in allv]):
        if feat.count(feat[0]) == 1:
            return False
    return True


def _spread(rng: random.Random, pool: dict, key, order, *, apart, ok) -> list:
    """common.spread (a free draw's three named mistakes, the key free to print in any place), copied here
    with one more filter: the trio must be `_fair` to its key. Signed options, no fixed places."""
    key = q(key)
    cands, seen = [], {key}
    for name in order:
        value = pool[name][1]
        if value is None:
            continue
        x = q(value)
        if x in seen or abs(x - key) < q(apart) or not ok(x):
            continue
        seen.add(x)
        cands.append((name, x))
    by_rank: dict = {}
    for trio in combinations(cands, 3):
        vals = [x for _, x in trio]
        if not any((x < 0) == (key < 0) for x in vals):
            continue
        if not any((x.denominator == 1) == (key.denominator == 1) for x in vals):
            continue
        ks, vs = _printed(key, vals, None)
        if len(set(vs + [ks])) != 4:
            continue
        looks = [_looks(s, True) for s in vs]
        mine = _looks(ks, True)
        if sum(1 for s in looks if s[:2] == mine[:2]) == 0:
            continue
        if mine not in looks and max(looks.count(s) for s in looks) > 1:
            continue
        if not _fair(key, vals):
            continue
        rank = sum(1 for x in vals if x < key)
        by_rank.setdefault(rank, []).append([n for n, _ in trio])
    if not by_rank:
        raise ItemError("the pool cannot name three fair wrong answers for this key")
    ranks = sorted(by_rank)
    rank = ranks[rng.randrange(len(ranks))]
    trios = by_rank[rank]
    return trios[rng.randrange(len(trios))]


# ------------------------------------------------------------------ what the slope stands for

def _interpret_ok(case) -> bool:
    """x must be counted in a unit that '1 {unit}' and '10 {units}' can name, as the sentences do."""
    x = case.roles["x"]
    if x.unit == "count" or x.per is not None or not _scatter_ok(case) or not _plain(case):
        return False
    phrase = _unit_phrase(case.text["x_def"])
    return phrase is None or phrase == units.unit(x.unit).many


INTERP_ASKS = [
    "Which of the following is the best interpretation of the slope of the line of best fit in this context?",
    "Based on the line of best fit, which of the following statements is true?",
    "Which statement correctly describes what the slope of the line of best fit means in this situation?",
]


def interpret_slope_alt2(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                         resid=None, wrongs=None) -> Item:
    """The equation is printed; which sentence says what its slope means, in a scenario-library situation."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _interpret_ok(c) and (case_id is None or c.id == case_id))
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    if b == 0:
        raise ItemError("this stem describes a line with an intercept")
    xr, yr = case.roles["x"], case.roles["y"]
    one, many = units.unit(xr.unit).one, units.unit(xr.unit).many
    xsubj, ysubj = _subject(case.text["x_def"]), _subject(case.text["y_def"])
    yphrase = _unit_phrase(case.text["y_def"])
    if yphrase is None and yr.unit != "count" and not case.text["y_def"].startswith("the number of"):
        yphrase = units.unit(yr.unit).many
    verb = "increase" if m > 0 else "decrease"

    def say(per, v, true=False):
        v = q(v)
        if v <= 0 or v == 1 or (v / per == abs(m)) != true:
            return None             # a slip that happens to be true (an intercept of 10m) is no wrong answer
        amount = num_str(v) + (f" {yphrase}" if yphrase else "")
        step = f"1 {one}" if per == 1 else f"10 {many}"
        return f"As {xsubj} increases by {step}, {ysubj} is predicted to {verb} by {amount}."

    rate = abs(m)
    full = abs(b)
    rounded = _round(full, 2)
    key = say(1, rate, true=True)
    if key is None:
        raise ItemError("the slope does not print as an amount here")
    # every option prints the intercept as the equation prints it (0.744, never 0.74: blind solve T6), so the
    # rounded reading is offered only where rounding leaves the printed number as it is
    pool = {
        "intercept_as_rate": (f"read the y-intercept as the change for each 1 {one}", say(1, full)),
        "per_decade_slope": (f"read the slope as the change for each 10 {many} rather than for each 1 {one}",
                             say(10, rate)),
        "per_decade_intercept": (f"read the y-intercept as the change for each 10 {many}", say(10, full)),
        "slope_times_ten": (f"multiplied the slope by 10 but kept the change for each 1 {one}",
                            say(1, 10 * rate)),
        "intercept_decade_rounded": (f"read the y-intercept as the change for each 10 {many}, rounded",
                                     say(10, rounded) if rounded == full else None),
    }
    order = ["intercept_as_rate", "per_decade_slope", "per_decade_intercept", "slope_times_ten",
             "intercept_decade_rounded"]
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if len(set(choices)) != 4:
        raise ItemError("two of the four sentences read the same")

    fig, _ = _chart(case, xs, ys, m, b)
    eq = lin_text(m, b)
    stem = (f"{fill(case, 'setup')} A line of best fit for the data is shown, and its equation is {eq}, where x is "
            f"{case.text['x_def']} and y is {case.text['y_def']}. {rng.choice(INTERP_ASKS)}")
    P = dict(kind="tvdata.interpret_slope_alt2", case=case.id, m=str(m), b=str(b),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys], texts=list(choices))
    return Item("tvdata.interpret_slope_alt2", "interpreting a model", "hard", seed, stem,
                "mcq", E(0), letter,
                f"The slope {num_str(m)} is the predicted change in y for each increase of 1 in x, that is, "
                f"for each 1 {one}.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------------ the slope, read off the chart

SLOPE_ASKS = [
    "Which of the following is closest to the slope of the line of best fit?",
    "Of the following, which is closest to the slope of the line of best fit shown?",
    "Which of the following best approximates the slope of the line of best fit?",
]


def fit_slope_alt2(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                   resid=None) -> Item:
    """Measure the slope of the drawn line of best fit, in a scenario-library situation."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _scatter_ok(c) and (case_id is None or c.id == case_id))
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    key = snap(m, prec, strict=True)
    if key == 0:
        raise ItemError("a slope that rounds to zero is not an answer")
    fig, (x0, x1, xstep, y0, y1, ystep) = _chart(case, xs, ys, m, b)
    # the slips sit a gridline of rise apart over the run of the line as drawn; where that is a whole number
    # of vertical gridlines on the option grid, the slip is named as that misreading (slope_why)
    seen = ystep / _drawn_run(m, b, x0, x1, y0, y1)
    gap = next((ystep / (k * xstep) for k in range(40, 0, -1)
                if ystep / (k * xstep) >= seen and (ystep / (k * xstep) / prec).denominator == 1), None)
    if gap is None:
        gap = next((prec * f for f in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if prec * f >= seen), None)
    if gap is None:
        raise ItemError("no option spacing a reader could see")
    why = slope_why(m, gap, ystep, xstep)
    at_axis = m * x0 + b
    pool = {
        "sign": (why["sign"], E(-key)),
        "times_ten": ("moved the decimal point one place", E(key * 10)),
        "sign_times_ten": ("moved the decimal point one place and lost the sign", E(-key * 10)),
        "reciprocal": ("divided the run by the rise instead of the rise by the run", E(snap(1 / key, gap))),
        "one_up": (why["one_up"], E(key + gap)),
        "one_down": (why["one_down"], E(key - gap)),
        "two_up": (why["two_up"], E(key + 2 * gap)),
        "two_down": (why["two_down"], E(key - 2 * gap)),
        "sign_two_up": (why["sign_two_up"], E(-(key + 2 * gap))),
        "sign_two_down": (why["sign_two_down"], E(-(key - 2 * gap))),
        "intercept": ("gave the value where the line meets the vertical axis", E(snap(at_axis, gap))),
    }
    order = ["sign", "times_ten", "sign_times_ten", "one_up", "one_down", "two_up", "two_down",
             "sign_two_up", "sign_two_down", "reciprocal", "intercept"]
    # the intercept slip only where the drawn line meets the drawn vertical axis, and only where its reading
    # is on the scale of a slope (a price of $20,000 offered as a slope of 0.2 is no trap anyone falls into)
    meets = y0 <= at_axis <= y1
    read = snap(at_axis, gap)
    near = read != 0 and Q(1, 50) < abs(read / key) < 50
    # and the reciprocal slip only where its option, on the option grid, still is about 1 / key (a slope of 67
    # puts 1/67 on 0, which no division gives)
    flip = snap(1 / key, gap)
    honest = flip != 0 and abs(flip - 1 / key) <= abs(1 / key) / 4
    offered = [w for w in order if (w != "intercept" or (meets and near)) and (w != "reciprocal" or honest)]
    wrongs = _spread(rng, pool, key, offered, apart=seen, ok=guarded(closest_guard, m, key))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, signed=True)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, ystep / (x1 - x0))
    closest_guard(m, key, others)

    stem = f"{fill(case, 'setup')} A line of best fit for the data is also shown. {rng.choice(SLOPE_ASKS)}"
    P = dict(kind="tvdata.fit_slope_alt2", case=case.id, m=str(m), b=str(b), gap=str(prec),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    return Item("tvdata.fit_slope_alt2", "line of best fit", "medium", seed, stem, "mcq", E(key), letter,
                f"The drawn line {'rises' if m > 0 else 'falls'} {num_str(abs(m) * 10)} for every 10 it "
                f"runs, a slope of about {num_str(key)}.",
                choices, reasons, latex, figure=fig, params=P)


# ------------------------------------------------------------------ which curve fits the dots

_G = {"foot": Q(16), "meter": Q(49, 10)}


def _launch_ok(case) -> bool:
    """A launch from above the ground, high enough against the flight for a flipped constant term to miss
    the dots visibly (rng-free: case fields only)."""
    h0 = case.roles["h0"]
    top = case.limits.get("top", (0, 10 ** 6))
    return (h0.unit in _G and q(h0.lo) > 0 and 8 * q(h0.hi) > q(top[0])
            and case.id not in NO_LANDING)


# Each frame names the moment the clock starts ("the moment the coin began moving upward"), which the lead
# sentence alone leaves open ("A science teacher demonstrates a foam rocket"), blind solve T6.
MODEL_FRAMES = [
    "Starting at the moment {what} began moving upward, the height was measured every {dt}. The scatterplot "
    "shows the height y, in {many}, x seconds after that moment. Which of the following equations is the best "
    "model for these data?",
    "Height readings were taken every {dt}, beginning at the moment {what} began moving upward. In the "
    "scatterplot, x is the time, in seconds, since that moment, and y is the height, in {many}. Of the "
    "following, which equation best models the data?",
]

_MASS = frozenset({"water", "lava", "mud", "sand", "foam", "spray", "steam", "ash"})


def _first_mention(what: str, lead: str) -> str:
    """The case's 'the drop of water' as the frame first names it: kept as it is where the lead sentence already
    names the thing ('a tourist flips a coin' -> 'the coin'), and introduced ('a drop of water') where it does
    not ('a public plaza has a fountain that shoots water up'), blind solve T6. Rng-free."""
    if not what.startswith("the "):
        return what
    rest = what[4:]
    head = rest.split(" of ")[0].split()[-1].lower()
    words = set(re.findall(r"[a-z][a-z-]*", lead.lower()))
    if head in words:
        return what
    if head in _MASS:
        return rest
    return ("an " if rest[:1].lower() in "aeiou" else "a ") + rest


def best_model_alt2(rng: random.Random, seed: int, *, case_id=None, h0=None, v0=None, wrongs=None) -> Item:
    """A parabola of measured heights, and the four quadratics one of which drew it."""
    case = pick_case(rng, "motion", upto=WAVE,
                     where=lambda c: _launch_ok(c) and (case_id is None or c.id == case_id))
    unit = case.roles["h0"].unit
    g = _G[unit]
    H = q(h0) if h0 is not None else draw(rng, case, "h0")
    V = q(v0) if v0 is not None else draw(rng, case, "v0")
    if H <= 0:
        raise ItemError("a model through the origin cannot show its intercept")
    top = H + V * V / (4 * g)
    lim = case.limits.get("top")
    if lim is not None and not q(lim[0]) <= top <= q(lim[1]):
        raise ItemError("the greatest height is outside what this situation reaches")
    a, b, c = -g, V, H
    land = (float(V) + math.sqrt(float(V * V + 4 * g * H))) / (2 * float(g))
    dt = next((d for d in (Q(1, 10), Q(1, 5), Q(1, 4), Q(1, 2), Q(1), Q(2))
               if math.floor(land * 0.92 / float(d)) + 1 <= 12), None)
    if dt is None:
        raise ItemError("too long a flight for one chart")
    n = math.floor(land * 0.92 / float(dt)) + 1
    if n < 7:
        raise ItemError("too few readings to show the curve")
    xs = [dt * i for i in range(n)]
    if sum(1 for x in xs if x < V / (2 * g)) < 2:
        raise ItemError("the rise to the top must show in the readings")
    f = lambda t: a * t * t + b * t + c                                   # noqa: E731
    ystep = _nice_step(top, 7)
    jitter = ystep / 8
    pts = [(x, f(x) + jitter * rng.choice((-1, 0, 0, 1))) for x in xs]
    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading at or below the ground")

    key = quad_text(a, b, c)
    pool = {
        "c_sign": ("gave the constant term the wrong sign", quad_text(a, b, -c)),
        "a_sign": ("opened the parabola the wrong way", quad_text(-a, b, c)),
        "ac_sign": ("opened the parabola the wrong way and flipped the constant term", quad_text(-a, b, -c)),
        "bc_sign": ("moved the vertex to the wrong side and flipped the constant term", quad_text(a, -b, -c)),
        "ab_sign": ("opened the parabola the wrong way and moved the vertex to the wrong side",
                    quad_text(-a, -b, c)),
    }
    order = ["c_sign", "a_sign", "ac_sign", "bc_sign", "ab_sign"]
    mistakes = pick(pool, order, wrongs)
    spread = max(ys) - min(ys)
    for miss in mistakes:
        aa, bb, cc = _read_quad(miss.value)
        if max(abs(aa * x * x + bb * x + cc - y) for x, y in pts) < spread / 4:
            raise ItemError(f"the model {miss.value!r} is too close to the data to be wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    lo, hi = min(ys), max(ys)
    y0 = (lo // ystep - 1) * ystep
    y1 = (hi // ystep + 1 + (1 if hi % ystep else 0)) * ystep
    if y0 < 0:
        y0 = Q(0)
    x1 = xs[-1] + dt
    xstep = _nice_step(x1, 8)
    x1 = -((-x1) // xstep) * xstep
    many = units.unit(unit).many
    fig = chart_scatter(pts, x0=0, x1=x1, y0=y0, y1=y1, xstep=xstep, ystep=ystep,
                        xlabel="Time (seconds)", ylabel=f"Height ({many})")
    every = "second" if dt == 1 else units.qty(dt, "second")
    # the setup slot prints h0 and v0, and with them the stem alone writes the key (y = -16x^2 + v0 x + h0): the
    # scatterplot would be decoration. So the scene is set by the case's actor and scene, with no numbers, and
    # the signs are read off the dots as the parent asks (review T6).
    lead = f"{case.actor[:1].upper()}{case.actor[1:]} {case.scene}."
    what = _first_mention(case.text["what"], lead)
    stem = f"{lead} {rng.choice(MODEL_FRAMES).format(many=many, what=what, dt=every)}"
    P = dict(kind="tvdata.best_model_alt2", case=case.id, a=str(a), b=str(b), c=str(c),
             xs=[str(x) for x in xs], ys=[str(v) for v in ys], texts=list(choices))
    return Item("tvdata.best_model_alt2", "choosing a model", "easy", seed, stem, "mcq",
                E(0), letter,
                f"The dots open downward, start at {num_str(c)} when x = 0 and turn at "
                f"x = {num_str(-b / (2 * a))}.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------------ naming the equation

def _equation_ok(case) -> bool:
    """Cases whose horizontal axis starts at 0, so the drawn line meets the drawn vertical axis and its
    y-intercept can be read off the page, as the parent's charts all allow."""
    x = case.roles["x"]
    return _scatter_ok(case) and 0 <= q(x.lo) <= (q(x.hi) - q(x.lo)) * Q(2, 5)


EQ_ASKS = [
    "Which of the following could be an equation of the line of best fit?",
    "Which of the following equations best represents the line of best fit shown?",
    "Which of the following equations is the most appropriate linear model for the data shown?",
]


def fit_equation_alt1_alt2(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                           resid=None, order=None, wrongs=None) -> Item:
    """Four equations are printed; one could be the drawn line of best fit, in a scenario-library situation.
    The parent's pool, order and too-close rule (families/alt_fit.py fit_equation_alt1)."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _equation_ok(c) and (case_id is None or c.id == case_id))
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    if b == 0:
        raise ItemError("a line of best fit through the origin hides its intercept")
    if b < 0 and q(case.roles["y"].lo) >= 0:
        raise ItemError("the line meets the vertical axis below a chart of measurements that are never negative")
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    order_kind = order or rng.choice(["slope_first", "intercept_first"])
    fig, (x0, x1, xstep, y0, y1, ystep) = _chart(case, xs, ys, m, b, extra=[b])

    show = lambda mm, bb: lin_text(mm, bb, "x", lhs="y", order=order_kind)      # noqa: E731
    key = show(m, b)
    flip = snap(1 / m, Q(1, 100))
    pool = {
        "swap": ("exchanged the slope and the y-intercept", show(b, m) if b != m else None),
        "swap_intercept_sign": ("exchanged the slope and the y-intercept and lost the sign of the y-intercept",
                                show(b, -m) if b != -m else None),
        "swap_sign": ("exchanged the slope and the y-intercept and lost the sign of the slope", show(-b, m)),
        "slope_sign": ("read the line as rising when it falls, or the reverse", show(-m, b)),
        "intercept_sign": ("gave the y-intercept the wrong sign", show(m, -b)),
        "slope_half": ("halved the rise when measuring the slope", show(m / 2, b)),
        "slope_double": ("doubled the rise when measuring the slope", show(2 * m, b)),
        "no_intercept": ("assumed the line passes through the origin", show(m, 0)),
        "b_twice": ("used the y-intercept for the slope as well", show(b, -b)),
        "m_twice": ("used the slope for the y-intercept as well", show(m, -m)),
        "slope_reciprocal": ("divided the run by the rise instead of the rise by the run",
                             show(flip, b) if flip != 0 else None),
        "axis_min": ("read the y-intercept off the bottom of an axis that does not start at zero",
                     show(m, y0) if y0 not in (0, b) else None),
        "both_signs": ("gave both the slope and the y-intercept the wrong sign", show(-m, -b)),
        "swap_both_signs": ("exchanged the slope and the y-intercept and gave both the wrong sign",
                            show(-b, -m)),
    }
    names = ["swap", "slope_sign", "swap_sign", "swap_intercept_sign", "intercept_sign", "slope_double",
             "slope_half", "no_intercept", "b_twice", "m_twice", "slope_reciprocal", "axis_min", "both_signs",
             "swap_both_signs"]
    mistakes = [mi for mi in pick(pool, names, wrongs) if mi.value != key]
    span = max(ys) - min(ys)
    for miss in mistakes:
        mm, bb = _read_back(miss.value, "x")
        if max(abs((mm - m) * xv + (bb - b)) for xv in xs) < span / 4:
            raise ItemError(f"the option {miss.value!r} is too close to the line of best fit to be wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    stem = (f"{fill(case, 'setup')} In the scatterplot, x represents {case.text['x_def']} and y represents "
            f"{case.text['y_def']}, and a line of best fit for the data is shown. {rng.choice(EQ_ASKS)}")
    P = dict(kind="tvdata.fit_equation_alt1_alt2", case=case.id, order=order_kind, places=None, lhs="y",
             var="x", m=str(m), b=str(b), texts=list(choices), xs=[str(v) for v in xs],
             ys=[str(v) for v in ys])
    return Item("tvdata.fit_equation_alt1_alt2", "line of best fit", "medium", seed, stem,
                "mcq", E(0), letter,
                f"The drawn line meets the vertical axis near {num_str(b)} and "
                f"{'rises' if m > 0 else 'falls'} {num_str(abs(m))} for each 1 it runs.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------------ the direction

def _association_ok(case) -> bool:
    """Both measurements named as 'the ...' so the sentences read 'As the X increases, the Y ...'."""
    return (_scatter_ok(case) and _plain(case) and _subject(case.text["x_def"]).startswith("the ")
            and _subject(case.text["y_def"]).startswith("the "))


ASSOC_ASKS = [
    "Which of the following statements best describes the association between {X} and {Y}?",
    "Which statement best describes the relationship between {X} and {Y} shown in the scatterplot?",
]


def association_alt2(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                     resid=None) -> Item:
    """Which sentence describes the direction of the relationship, in a scenario-library situation.
    The parent's sentences and named wrong answers (families/describe.py association)."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _association_ok(c) and (case_id is None or c.id == case_id))
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    X = _subject(case.text["x_def"])[4:]
    Y = _subject(case.text["y_def"])[4:]
    up_up = f"As the {X} increases, the {Y} tends to increase."
    up_down = f"As the {X} increases, the {Y} tends to decrease."
    down_down = f"As the {X} decreases, the {Y} tends to decrease."
    down_up = f"As the {X} decreases, the {Y} tends to increase."
    none = f"There is no association between the {X} and the {Y}."
    if m < 0:
        key, wrong = up_down, [
            Mis("read the line as rising when it falls", up_up),
            Mis("described what happens as the x-value falls but kept the same "
                "direction for the y-value", down_down),
            Mis("read the scatter as having no direction at all", none)]
    else:
        key, wrong = up_up, [
            Mis("read the line as falling when it rises", up_down),
            Mis("described what happens as the x-value falls but reversed the "
                "direction of the y-value", down_up),
            Mis("read the scatter as having no direction at all", none)]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    fig, _ = _chart(case, xs, ys, m, b)
    stem = (f"{fill(case, 'setup')} A line of best fit for the data is also shown. "
            f"{rng.choice(ASSOC_ASKS).format(X='the ' + X, Y='the ' + Y)}")
    P = dict(kind="tvdata.association_alt2", case=case.id, m=str(m), b=str(b), x=X, y=Y,
             xs=[str(v) for v in xs], ys=[str(v) for v in ys], texts=list(choices))
    return Item("tvdata.association_alt2", "describing an association", "easy", seed, stem,
                "mcq", E(0), letter,
                f"The line of best fit {'falls' if m < 0 else 'rises'} from left to right.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------------ predicting a y

def _predict_ok(case) -> bool:
    """The asked measurement is named as 'the ...', so the question reads 'the predicted ...'; the given x is
    printed in x's own unit, so that unit must be the one x_def names (an x_def 'in minutes per week' with a
    unit of minutes would print '200 minutes', review T6)."""
    x = case.roles["x"]
    phrase = _unit_phrase(case.text["x_def"])
    return (_scatter_ok(case) and _plain(case) and case.text["y_def"].startswith("the ")
            and _subject(case.text["x_def"]).startswith("the ") and x.per is None
            and (phrase is None or phrase == units.unit(x.unit).many))


def predict_from_line_alt3(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                           resid=None, xq=None, fmt=None, wrongs=None) -> Item:
    """A line of best fit is drawn; read the value it predicts at a given x, in a scenario-library situation.
    The pool and names of predict_from_line (served as predict_from_line_alt2: every gridline trap is a whole
    gridline from the key, so it is the misreading it names)."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _predict_ok(c) and (case_id is None or c.id == case_id))
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    pts = list(zip(xs, ys))
    xa, xb = xs[0], xs[-1]
    fmt = fmt or ("spr" if seed % 6 == 3 else "mcq")
    fig, (x0, x1, xstep, y0, y1, step) = _chart(case, xs, ys, m, b)
    inside = [v for v in ticks_between(xa, xb, xstep) if xa < v < xb]
    if xq is None:
        if not inside:
            raise ItemError("no gridline inside the data to ask about")
        xq = inside[rng.randrange(len(inside))]
    xq = q(xq)
    money = case.roles["y"].unit == "dollar"
    if fmt == "spr":
        # A typed answer has to be read off the page, and no equation is printed, so the line crosses the asked
        # x exactly on a horizontal gridline and the key is that gridline's value (blind solve T6: '46.3 to the
        # nearest inch' on 5-inch gridlines is not on the page). The line and its dots move together by less
        # than half a gridline, so the dots keep it as their line of best fit, and the chart must keep its grid.
        resid = [yv - (m * xv + b) for xv, yv in zip(xs, ys)]
        on = snap(m * xq + b, step)
        m, b, prec, xs, ys = _scatter(rng, case, m, b + on - (m * xq + b), xs, resid)
        pts = list(zip(xs, ys))
        fig, grid = _chart(case, xs, ys, m, b)
        if grid[:3] != (x0, x1, xstep) or grid[5] != step:
            raise ItemError("moving the line onto a gridline changed the chart's grid")
        y0, y1 = grid[3], grid[4]
        if m * xq + b != on or not y0 < on < y1:
            raise ItemError("the line does not cross the asked x on a drawn gridline")
    true = m * xq + b
    if fmt == "spr":
        # a misread at another x is typed to the nearest power of ten at or below a gridline
        round_to = Q(10) ** math.floor(math.log10(float(step)))
        if money and round_to < Q(1, 100):
            raise ItemError("a typed amount of money is never finer than a cent")
        key = true
        keyprec = step
    else:
        round_to = None
        keyprec = step / 5
        key = snap(true, keyprec, strict=True)
    if key <= 0:
        raise ItemError("the prediction must be positive on these charts")
    gap = step                      # one option step is one gridline (predict_from_line_alt2's rule)
    line = "line"

    def off_by(times, off, way):
        k = times * off / step
        if k.denominator == 1:
            size = f"{count_word(int(k))} gridline{'' if k == 1 else 's'}"
        else:
            size = num_str(times * off)
        return f"read the {line} {size} {way} where it crosses the given x-value"

    def pool_at(off, fine, near):
        return {
            "one_low": (off_by(1, off, "below"), E(key - off)),
            "one_high": (off_by(1, off, "above"), E(key + off)),
            "two_low": (off_by(2, off, "below"), E(key - 2 * off)),
            "two_high": (off_by(2, off, "above"), E(key + 2 * off)),
            "x_left": (f"read the {line} one gridline to the left of the given x-value",
                       E(snap(m * (xq - xstep) + b, fine))),
            "x_right": (f"read the {line} one gridline to the right of the given x-value",
                        E(snap(m * (xq + xstep) + b, fine))),
            "x_left2": (f"read the {line} two gridlines to the left of the given x-value",
                        E(snap(m * (xq - 2 * xstep) + b, fine))),
            "x_right2": (f"read the {line} two gridlines to the right of the given x-value",
                         E(snap(m * (xq + 2 * xstep) + b, fine))),
            "half_x": (f"halved the given x-value before reading the {line}", E(snap(m * xq / 2 + b, near))),
            "at_end": (f"read the {line} where the data ends instead of at the given x-value",
                       E(snap(m * xb + b, near))),
            "at_start": (f"read the {line} where the data starts instead of at the given x-value",
                         E(snap(m * xa + b, near))),
            "point_high": (f"read the highest plotted point instead of the {line}", E(snap(max(ys), near))),
            "point_low": (f"read the lowest plotted point instead of the {line}", E(snap(min(ys), near))),
            "near_point": (f"read the plotted point nearest the given x-value instead of the {line}",
                           E(snap(min(pts, key=lambda p: abs(p[0] - xq))[1], near))),
        }
    order = ["one_low", "one_high", "two_high", "two_low", "x_left", "x_right", "point_high", "at_end",
             "half_x", "near_point", "point_low", "at_start"]
    read_at = {"x_left": xq - xstep, "x_right": xq + xstep, "x_left2": xq - 2 * xstep,
               "x_right2": xq + 2 * xstep, "half_x": xq / 2, "at_end": xb, "at_start": xa}

    def drawn(name):
        """A misreading at another x only where the chart shows the line at that x."""
        x = read_at.get(name)
        return x is None or (x0 <= x <= x1 and y0 <= m * x + b <= y1)

    xs_text = units.qty(xq, case.roles["x"].unit)
    xsubj = _subject(case.text["x_def"])
    asked = case.text["y_def"][4:]
    P = dict(kind="tvdata.predict_from_line_alt3", case=case.id, m=str(m), b=str(b), xq=str(xq),
             gap=str(keyprec), xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    why = f"The line of best fit passes {num_str(xq)} at about {num_str(key)}."
    lead = f"{fill(case, 'setup')} A line of best fit for the data is also shown."
    if fmt == "spr":
        why = f"The line of best fit crosses the gridline for {num_str(xq)} at {num_str(key)}."
        stem = (f"{lead} According to the line of best fit, when {xsubj} is {xs_text}, what is the predicted "
                f"{asked}?")
        spr_pool = pool_at(step, round_to, round_to)
        for k, (r, v) in spr_pool.items():
            if v is not None and (not drawn(k) or not y0 <= q(v) <= y1):
                v = None
            spr_pool[k] = (r, v)
        if len(E(key).gridin()) > 5:
            raise ItemError("the answer does not fit the grid")
        named = gridin_mistakes(E(key), pick(spr_pool, order, wrongs))
        return Item("tvdata.predict_from_line_alt3", "line of best fit", "easy", seed, stem,
                    "spr", E(key), E(key).gridin(), why, figure=fig, params=P, spr_mistakes=named)

    pool = pool_at(gap, keyprec, gap)
    places = 2 if money and keyprec.denominator != 1 else None
    if wrongs is None:
        positive = q(case.roles["y"].lo) >= 0
        shown = [w for w in order if drawn(w)]
        close = guarded(closest_guard, true, key)
        wrongs = _spread(rng, pool, key, shown, apart=step,
                         ok=lambda v: close(v) and (v > 0 or not positive))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, places=places)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, step)
    closest_guard(true, key, others)
    # x before y, so a y_def that points back ("visitors to the water park that day", "at that depth") follows
    # the x_def it points to (review T6)
    stem = (f"{lead} According to the line of best fit, when {xsubj} is {xs_text}, which of the following is "
            f"closest to the predicted {asked}?")
    return Item("tvdata.predict_from_line_alt3", "line of best fit", "easy", seed, stem,
                "mcq", E(key), letter, why, choices, reasons, latex, figure=fig, params=P)
