"""Scenario-driven siblings, wave 2 (meeting 2026-12-07, task 3, spec/meeting-2026-12-07/scenarios/WAVE2.md): the
parent's mathematics and named wrong answers, with the situation drawn from the shared scenario library, one case
per seed. The pattern and the shared helpers are families/scenario.py (wave 1), imported, never changed.

  tvdata.residual_alt2      how far one plotted point sits from the drawn line of best fit (medium, MCQ); scatter
                            cases. Parent: tvdata.residual (official 2.1, 2.6).
  tvdata.above_line_alt1    how many plotted points lie on one side of the drawn line of best fit (medium, MCQ);
                            scatter cases. Parent: tvdata.above_line (Bluebook t5.m2.11).
  tvdata.fit_equation_alt2  which equation could be the drawn line of best fit (medium, MCQ); every scatter case,
                            so the line often meets the vertical axis off the page, as in official 3.2. Parent:
                            tvdata.fit_equation (official 3.2, 3.6), its pool and order; where the vertical
                            axis is drawn away from x = 0, the options are the two slope signs crossed with the
                            true intercept and the bottom of the axis (axis_min), so the intercept must be worked
                            out (review T6, wave 2: the parent's order never reached axis_min).

Skipped: tvdata.interval_change. It needs one quantity tracked over time whose moves differ from interval to
interval; no structure gives that (scatter cases are two measurements across members, and the initial_rate and
exponential cases move smoothly, so the greatest change is always the same interval).
"""

from __future__ import annotations

import math
import random
import re
from fractions import Fraction as Q
from itertools import combinations

from ....exact import E
from ....item import Item, ItemError, assemble_text
from ....plot import chart_scatter, fmt_tick, ticks_between
from ....scenarios import pick as pick_case
from ..common import (_looks, _printed, assemble_num, balance, closest_guard, guarded, num_str, pick, q, regression,
                      separated, snap)
from .fit import _read_back, _window, lin_text
from .scenario import (WAVE, _axis_title, _chart as _scene_chart, _nice_step, _fair, _scatter, _scatter_ok,
                       _short_title, _spread, _subject, _x_axis)

__all__ = ["residual_alt2", "above_line_alt1", "fit_equation_alt2"]


# ------------------------------------------------------------------ shared

def _slope(rng, case) -> tuple:
    """(m, prec): a two-figure slope between about half and four fifths of the case's own trend, as
    scenario._scatter draws it."""
    x, y = case.roles["x"], case.roles["y"]
    trend = (q(y.hi) - q(y.lo)) / (q(x.hi) - q(x.lo))
    top = trend * Q(4, 5)
    prec = Q(10) ** (math.floor(math.log10(float(top))) - 1)
    k_lo, k_hi = math.ceil(trend * Q(9, 20) / prec), math.floor(top / prec)
    if k_lo > k_hi:
        raise ItemError("no two-figure slope in this case's range")
    m = case.sign * rng.randint(k_lo, k_hi) * prec
    lim = case.limits.get("slope")
    if lim is not None and not q(lim[0]) <= m <= q(lim[1]):
        raise ItemError("the slope is outside what this situation shows")
    return m, prec


def _even_xs(rng, case) -> list:
    """6 to 10 members whose x-values are evenly spaced on the case's own grid (so they print as the case
    prints them, and so a residual built from shifted (1, -2, 1) stays orthogonal to x)."""
    x = case.roles["x"]
    lo, hi, step = q(x.lo), q(x.hi), q(x.step)
    span = hi - lo
    n = rng.randint(6, 10)
    ks = [k for k in range(1, int(span / step) + 1) if span * Q(3, 5) <= (n - 1) * k * step <= span]
    if not ks:
        raise ItemError("the case's grid cannot hold that many evenly spaced members")
    d = ks[rng.randrange(len(ks))] * step
    room = int((span - (n - 1) * d) / step)
    start = lo + rng.randint(0, room) * step
    return [start + i * d for i in range(n)]


def _sparse_wiggle(rng, n, scale) -> list:
    """Shifted copies of (1, -2, 1) times scale, most of them left out: each sums to zero and is orthogonal to
    an evenly spaced x, so the line stays the fit, and the residuals are whole multiples of `scale`."""
    r = [Q(0)] * n
    for k in range(n - 2):
        c = rng.choice((-1, 0, 0, 0, 1))
        r[k] += c
        r[k + 1] -= 2 * c
        r[k + 2] += c
    if all(v == 0 for v in r):
        raise ItemError("the points landed exactly on the line")
    return [v * q(scale) for v in r]


def _chart(case, xs, ys, m, b, ystep) -> tuple:
    """scenario._chart with the vertical gridline spacing fixed by the caller (a residual counted in
    gridlines needs the gridlines it was built on): the right margin holds the last horizontal label and
    degrees Fahrenheit print as °F in an axis title (review T6, wave 2)."""
    x0, x1, xstep = _x_axis(case.roles["x"].lo, case.roles["x"].hi)
    x0, x1 = min(x0, (min(xs) // xstep) * xstep), max(x1, -((-max(xs)) // xstep) * xstep)
    y0, y1 = _window(ys, ystep)
    yevery = 1
    if len(ticks_between(y0, y1, ystep)) > 9:
        yevery = 2
        y0, y1 = _window(ys, ystep, every=2)
    if len(ticks_between(y0, y1, ystep)) > 19:
        raise ItemError("too many gridlines for the chart")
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


_BEST = re.compile(r'<line class="bf" x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"/>')
_DOT = re.compile(r'<circle class="pt" cx="([-\d.]+)" cy="([-\d.]+)"')


def _clear_of_line(fig: str, px: float) -> None:
    """Every dot's centre at least `px` pixels from the drawn line, measured on the page."""
    hit = _BEST.search(fig)
    if hit is None:
        raise ItemError("no line drawn")
    x1, y1, x2, y2 = (float(v) for v in hit.groups())
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    for cx, cy in _DOT.findall(fig):
        if abs((float(cx) - x1) * (y2 - y1) - (float(cy) - y1) * (x2 - x1)) / length < px:
            raise ItemError("a dot touches the drawn line")


def _dots_apart(fig: str, px: float) -> None:
    """No two dots drawn closer than `px` pixels centre to centre, so a count of dots sees every one of
    them (two members a grid step apart can print as one blot on a wide axis)."""
    dots = [(float(cx), float(cy)) for cx, cy in _DOT.findall(fig)]
    for (ax, ay), (bx, by) in combinations(dots, 2):
        if (ax - bx) ** 2 + (ay - by) ** 2 < px * px:
            raise ItemError("two dots run together")


def _spread_w(rng: random.Random, pool: dict, key, order, *, apart, ok, weights=(1, 1, 1, 1), no_diff=False,
              apart_pairs=(), twin_split=False) -> list:
    """scenario._spread with common.spread's `weights`: a tilt of the key's place, for a pool that can fill
    some places only for some keys (a gap of one or two gridlines has few slips below it). `no_diff` refuses
    a trio in which two wrong options differ by exactly the key, and `apart_pairs` names two slips never
    offered together (the point's reading and the line's reading subtract to the key: blind solve T6 wave 2).
    `twin_split` offers the key's sign twin only in a set split two and two by sign, so the twin never
    marks the key as the one option of its pair on the other side."""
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
        names = {n for n, _ in trio}
        if any(a in names and b in names for a, b in apart_pairs):
            continue
        if no_diff and any(abs(u - v) == abs(key) for u, v in combinations(vals, 2)):
            continue
        if twin_split and -key in vals and sum(1 for x in vals if (x < 0) == (key < 0)) != 1:
            continue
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
    rank = rng.choices(ranks, weights=[weights[r] for r in ranks])[0]
    trios = by_rank[rank]
    return trios[rng.randrange(len(trios))]


def _spread_cap(case, R, default) -> Q:
    """How far a dot may sit from the drawn line: the case's limits["spread"] (a share of the y range; fares
    and children's heights follow their trend closely), else `default`."""
    lim = case.limits.get("spread")
    return q(lim[1] if lim is not None else default) * R


def _intercept_ok(case, b) -> None:
    """The case's limits["intercept"], as scenario._scatter honors it (a 0-mile trail takes about no time)."""
    lim = case.limits.get("intercept")
    if lim is not None and not q(lim[0]) <= b <= q(lim[1]):
        raise ItemError("the line's value at x = 0 is outside what this situation shows")


def _defs(case) -> str:
    # two clauses, so a comma before "and" (it also closes an x_def that ends on a phrase of its own, as
    # "the screen size, in inches, of a television, measured on the diagonal" does)
    return f"In the scatterplot, x represents {case.text['x_def']}, and y represents {case.text['y_def']}."


# ------------------------------------------------------------------ the residual

RESID_ASKS = {
    "x": "Which of the following is closest to the difference between the y-coordinate of the data point with "
         "x = {x} and the y-value predicted by the line of best fit at x = {x}?",
    "highest": "For the data point with the greatest y-value, which of the following is closest to the "
               "difference between its y-coordinate and the y-value predicted by the line of best fit?",
    "lowest": "For the data point with the least y-value, which of the following is closest to the "
              "difference between its y-coordinate and the y-value predicted by the line of best fit?",
}


def residual_alt2(rng: random.Random, seed: int, *, case_id=None, wrongs=None) -> Item:
    """How far one plotted point sits from the line of best fit, in a scenario-library situation. The parent's
    pool and names (families/fit.py residual); a gridline is the chart's own, and every residual is a whole
    number of them, so each 'counted one gridline too few' is exactly that slip."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _scatter_ok(c) and (case_id is None or c.id == case_id))
    y = case.roles["y"]
    ylo, yhi = q(y.lo), q(y.hi)
    R = yhi - ylo
    m, _prec = _slope(rng, case)
    xs = _even_xs(rng, case)
    n = len(xs)
    rise = abs(m) * (xs[-1] - xs[0])
    # fine gridlines (labelled every other one) and residuals of 2 or 4 of them: the named gap then has
    # gridline slips on both sides of it, as the parent's pool needs to spread the key over A to D
    ystep = _nice_step(rise + R / 4, 13)
    margin = 4 * ystep
    lo_mid, hi_mid = ylo + rise / 2 + margin, yhi - rise / 2 - margin
    if lo_mid > hi_mid:
        raise ItemError("the line does not fit inside the case's range")
    ymid = lo_mid + (hi_mid - lo_mid) * Q(rng.randint(0, 20), 20)
    bstep = Q(10) ** (math.floor(math.log10(float(R))) - 2)
    b = snap(ymid - m * (xs[0] + xs[-1]) / 2, bstep)
    _intercept_ok(case, b)
    rs = _sparse_wiggle(rng, n, 2 * ystep)
    if max(abs(v) for v in rs) > _spread_cap(case, R, "0.3"):
        raise ItemError("a dot sits further from the line than members of this situation do")
    pts = [(xv, m * xv + b + rv) for xv, rv in zip(xs, rs)]
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p[1] for p in pts]
    if min(ys) < ylo - R / 20 or max(ys) > yhi + R / 20 or (ylo >= 0 and min(ys) <= 0):
        raise ItemError("a member falls outside what this situation sees")
    # the named dot may lie above or below the line, so the key's sign is part of the mathematics (a dot below
    # the line has a negative difference); the parent and official 2.1 and 2.6 name a dot above the line, but
    # always printing a positive key next to its negative twin gave the key away (blind solve T6 wave 2)
    pickby = rng.choice(["x", "x", "x", "x", "highest", "lowest"])
    order_ys = sorted(range(n), key=lambda i: ys[i])
    if pickby == "highest":
        j, second = order_ys[-1], order_ys[-2]
        if ys[j] - ys[second] < ystep:
            raise ItemError("the highest point is within a gridline of the next highest")
    elif pickby == "lowest":
        j, second = order_ys[0], order_ys[1]
        if ys[second] - ys[j] < ystep:
            raise ItemError("the lowest point is within a gridline of the next lowest")
    else:
        j = rng.randrange(n)
    if rs[j] == 0:
        raise ItemError("the point named lies on the line")
    key = snap(rs[j], ystep, strict=True)
    gap = ystep
    sg = 1 if key > 0 else -1
    mag = abs(key)

    def positive(v):
        return E(v) if v > 0 else None

    def signed(v):
        v = snap(v, gap)
        return E(v) if v != 0 else None

    if pickby in ("highest", "lowest"):
        word = "highest" if pickby == "highest" else "lowest"
        near = {f"next_{word}": (f"measured at the second {word} point, not the {word}", signed(rs[second]))}
    else:
        near = {"left_point": ("measured at the point to the left of the one named",
                               signed(rs[j - 1]) if j > 0 else None),
                "right_point": ("measured at the point to the right of the one named",
                                signed(rs[j + 1]) if j + 1 < n else None)}
    far = max(range(n), key=lambda i: abs(rs[i]))
    # a slip that prints 0 says the point is on the line, which the page plainly shows it is not, so the
    # gridline slips stop short of 0 (the parent stops at 0); a gridline slip keeps the side of the line
    pool = {
        "one_low": ("counted one gridline too few", E(sg * (mag - gap)) if mag - gap > 0 else None),
        "one_high": ("counted one gridline too many", E(sg * (mag + gap))),
        "two_high": ("counted two gridlines too many", E(sg * (mag + 2 * gap))),
        "two_low": ("counted two gridlines too few", E(sg * (mag - 2 * gap)) if mag - 2 * gap > 0 else None),
        "point_y": ("gave the y-coordinate of the point itself", positive(snap(ys[j], gap))),
        "line_y": ("gave the value the line predicts, not the difference", positive(snap(m * xs[j] + b, gap))),
        "double": ("doubled the difference", E(2 * key)),
        # where the furthest dot's difference is the key with its sign flipped, that value is named as the sign
        # slip ("reversed"), the reading a student most likely made
        "biggest": ("measured at the point furthest from the line, not the one named",
                    signed(rs[far]) if snap(rs[far], gap) not in (key, -key) else None),
        "reversed": ("subtracted the actual value from the predicted value", E(-key)),
        # a count, not a value: on a chart whose gridlines are not 1 apart, the number of gridlines between
        # the dot and the line is a different number from the difference
        "count": ("counted the gridlines between the point and the line instead of reading the difference in "
                  "value", E(key / ystep) if ystep != 1 else None),
        **near,
    }
    order = ["one_low", "one_high", "two_high", "two_low", "count", "point_y", "double", "line_y", "biggest",
             "reversed", *near]
    if wrongs is None:
        close = guarded(closest_guard, rs[j], key)
        # a reading of the whole point or the whole line is offered only on the scale of the gap
        # (an option 100 times the key is no slip anyone makes on a chart, and the trap audit says so)
        wrongs = _spread_w(rng, pool, key, order, apart=ystep, weights=(1.2, 1, 1, 6),
                           ok=lambda v: close(v) and v != 0 and Q(1, 50) < abs(v / key) < 50,
                           no_diff=True, apart_pairs=(("point_y", "line_y"),), twin_split=True)
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng, signed=True)
    vals = [q(c.replace("−", "-").replace(",", "")) for c in choices]
    others = [v for v in vals if v != key]
    separated(key, others, ystep)
    closest_guard(rs[j], key, others)

    fig, _ = _chart(case, xs, ys, m, b, ystep)
    ask = RESID_ASKS[pickby].format(x=num_str(xs[j]))
    stem = f"{_fill_setup(case)} A line of best fit for the data is also shown. {_defs(case)} {ask}"
    P = dict(kind="tvdata.residual_alt2", case=case.id, m=str(m), b=str(b), j=j, gap=str(gap),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    return Item("tvdata.residual_alt2", "line of best fit", "medium", seed, stem, "mcq", E(key), letter,
                f"The point at x = {num_str(xs[j])} sits {num_str(mag)} {'above' if key > 0 else 'below'} the "
                f"line of best fit, so its y-coordinate minus the predicted value is {num_str(key)}.",
                choices, reasons, latex, figure=fig, params=P)


def _fill_setup(case) -> str:
    from ....scenarios import fill
    return fill(case, "setup")


# ------------------------------------------------------------------ points on one side of the line

_BACK = re.compile(r"\bthat (\w+)")


def _above_ok(case) -> bool:
    """The counting stem names the members ("of the 10 days") but never defines x, so a y subject that points
    back ("at that depth", "on that trip") must point at the member itself ("that day" of days); rng-free."""
    subject = _subject(case.text["y_def"])
    many = case.text["member_many"]
    back = all(w + "s" == many or w == many for w in _BACK.findall(subject))
    return _scatter_ok(case) and subject.startswith("the ") and "," not in subject and back


ABOVE_ASKS = [
    "For how many of the {n} {many} is {actual} {side} the value predicted by the line of best fit?",
    "According to the scatterplot, for how many of the {n} {many} is {actual} {side} the value the line of "
    "best fit predicts?",
]


def above_line_alt1(rng: random.Random, seed: int, *, case_id=None, side=None, wrongs=None) -> Item:
    """Count the plotted points on one side of the drawn line of best fit, in a scenario-library situation.
    The parent's pool and names (families/extra.py above_line)."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _above_ok(c) and (case_id is None or c.id == case_id))
    y = case.roles["y"]
    ylo, yhi = q(y.lo), q(y.hi)
    R = yhi - ylo
    m, _prec = _slope(rng, case)
    grid = case.roles["x"].grid()
    n = min(rng.randint(8, 12), len(grid))
    xs = sorted(rng.sample(grid, n))
    if xs[-1] - xs[0] < (q(case.roles["x"].hi) - q(case.roles["x"].lo)) * Q(3, 5) or len(xs) < 7:
        raise ItemError("the members bunch up in one part of the range")
    unit = R / 20
    rise = abs(m) * (xs[-1] - xs[0])
    lo_mid, hi_mid = ylo + rise / 2 + 3 * unit, yhi - rise / 2 - 3 * unit
    if lo_mid > hi_mid:
        raise ItemError("the line does not fit inside the case's range")
    ymid = lo_mid + (hi_mid - lo_mid) * Q(rng.randint(0, 20), 20)
    bstep = Q(10) ** (math.floor(math.log10(float(R))) - 2)
    b = snap(ymid - m * (xs[0] + xs[-1]) / 2, bstep)
    _intercept_ok(case, b)
    cap = _spread_cap(case, R, Q(1, 4))
    top = min(4, math.floor(cap / unit))
    if top < 2:
        raise ItemError("this situation's dots sit too close to their line to be counted against it")
    # the parent's residuals: whole units off the line on either side, two of them solved for so the drawn
    # line stays the fit (common.balance). The two solved for are the end members, which keeps them small on
    # unevenly spaced members; a few tries here rather than a refused draw each time
    for _ in range(30):
        r = [rng.choice((-1, 1)) * rng.randint(2, top) * unit for _ in range(n)]
        r = balance(xs, r, 0, n - 1)
        above = sum(1 for v in r if v > 0)
        if all(unit * Q(3, 2) <= abs(v) <= min(unit * 5, cap) for v in r) and 2 <= above <= n - 2 and 2 * above != n:
            break
    else:
        raise ItemError("a balanced residual sits too close to the line or too far off it")
    pts = [(xv, m * xv + b + rv) for xv, rv in zip(xs, r)]
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")
    ys = [p_[1] for p_ in pts]
    if min(ys) < ylo - R / 20 or max(ys) > yhi + R / 20 or (ylo >= 0 and min(ys) <= 0):
        raise ItemError("a member falls outside what this situation sees")
    side = side or rng.choice(["above", "below"])
    above = sum(1 for v in r if v > 0)
    key = above if side == "above" else n - above
    other = n - key
    if not 2 <= key <= n - 2 or key == other:
        raise ItemError("the count must leave points on both sides and not split them evenly")
    pool = {
        "other_side": ("counted the points on the other side of the line", E(other)),
        "one_more": ("counted a point close to the line as being on the asked side", E(key + 1)),
        "one_less": ("missed one of the points on the asked side of the line", E(key - 1)),
        "other_side_one_less": ("counted the points on the other side of the line and missed one of them",
                                E(other - 1) if other > 1 else None),
        "other_side_one_more": ("counted the points on the other side of the line and one more",
                                E(other + 1)),
        "all": ("counted every plotted point", E(n)),
        "two_less": ("missed two of the points on the asked side of the line", E(key - 2) if key > 2 else None),
        "two_more": ("counted two points close to the line as being on the asked side", E(key + 2)),
        "half": ("assumed a line of best fit has as many points above it as below it",
                 E(Q(n, 2)) if n % 2 == 0 else None),
        "other_side_two_less": ("counted the points on the other side of the line and missed two of them",
                                E(other - 2) if other > 2 else None),
    }
    order = ["other_side", "one_more", "one_less", "other_side_one_less", "other_side_one_more", "all",
             "two_less", "two_more", "half", "other_side_two_less"]
    if wrongs is None:
        # every plotted point less the other side is the key, so the two are never offered together
        wrongs = _spread_w(rng, pool, key, order, apart=1, ok=lambda v: v > 0, weights=(1.4, 1, 1, 2.5),
                           apart_pairs=(("all", "other_side"),))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(E(key), mistakes, rng)

    fig, _ = _scene_chart(case, xs, ys, m, b)
    _clear_of_line(fig, 8)
    _dots_apart(fig, 9)
    asked = _subject(case.text["y_def"])[4:]
    # "the actual typical hiking time" says the same thing twice: a typical or average value is already the
    # recorded one (blind solve T6 wave 2)
    actual = "the " + asked if asked.startswith(("typical ", "average ")) else "the actual " + asked
    ask = rng.choice(ABOVE_ASKS).format(n=n, many=case.text["member_many"], actual=actual,
                                        side="greater than" if side == "above" else "less than")
    stem = f"{_fill_setup(case)} A line of best fit for the data is also shown. {ask}"
    P = dict(kind="tvdata.above_line_alt1", case=case.id, xs=[str(v) for v in xs], ys=[str(v) for v in ys],
             side=side)
    word = "above" if side == "above" else "below"
    return Item("tvdata.above_line_alt1", "line of best fit", "medium", seed, stem, "mcq", E(key), letter,
                f"Of the {n} plotted points, {key} lie {word} the line of best fit and {other} lie on the "
                f"other side.",
                choices, reasons, latex, figure=fig, params=P)


# ------------------------------------------------------------------ naming the equation

EQ_ASKS = [
    "Which of the following could be an equation of the line of best fit?",
    "Which of the following could be an equation for a line of best fit for the data?",
    "The graph of which of the following equations is a line that most closely fits the data?",
]


def fit_equation_alt2(rng: random.Random, seed: int, *, case_id=None, order=None, wrongs=None) -> Item:
    """Four equations are printed; one could be the drawn line of best fit, in a scenario-library situation.
    The parent's pool, order and too-close rule (families/fit.py fit_equation). Every scatter case: where the
    horizontal axis starts far from 0 the line meets the vertical axis off the page, as in official 3.2, and the
    intercept has to be worked out from the slope."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _scatter_ok(c) and (case_id is None or c.id == case_id))
    m, b, _prec, xs, ys = _scatter(rng, case)
    if b == 0:
        raise ItemError("a line of best fit through the origin hides its intercept")
    fig, (x0, x1, xstep, y0, y1, ystep) = _scene_chart(case, xs, ys, m, b)
    order_kind = order or rng.choice(["slope_first", "intercept_first"])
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
        "slope_sign_axis_min": (f"read the {'falling' if m < 0 else 'rising'} line as "
                                f"{'rising' if m < 0 else 'falling'} and read the y-intercept off the bottom of "
                                f"an axis that does not start at zero", show(-m, y0) if y0 not in (0, b) else None),
    }
    names = ["swap", "slope_sign", "swap_sign", "swap_intercept_sign", "intercept_sign", "slope_double",
             "slope_half", "no_intercept", "b_twice", "m_twice", "slope_reciprocal", "axis_min"]
    span = max(ys) - min(ys)

    def far(miss):
        mm, bb = _read_back(miss.value, "x")
        return max(abs((mm - m) * xv + (bb - b)) for xv in xs) >= span / 4

    mistakes = pick(pool, names, wrongs)
    if wrongs is None and x0 > 0 and y0 not in (0, b):
        # the vertical axis is drawn at x = x0, not 0, so the line meets x = 0 off the page and its intercept
        # has to be worked out from the slope, as in official 3.2: the options cross the two slope signs with
        # the true intercept and the bottom of the axis, so no option is the one the others vary from
        grid = pick(pool, names + ["slope_sign_axis_min"], ["slope_sign", "axis_min", "slope_sign_axis_min"])
        if all(far(miss) for miss in grid):
            mistakes = grid
    for miss in mistakes:
        if not far(miss):
            raise ItemError(f"the option {miss.value!r} is too close to the line of best fit to be wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    stem = (f"{_fill_setup(case)} A line of best fit for the data is also shown. {_defs(case)} "
            f"{rng.choice(EQ_ASKS)}")
    P = dict(kind="tvdata.fit_equation_alt2", case=case.id, order=order_kind, places=None, lhs="y", var="x",
             m=str(m), b=str(b), texts=list(choices), xs=[str(v) for v in xs], ys=[str(v) for v in ys])
    return Item("tvdata.fit_equation_alt2", "line of best fit", "medium", seed, stem, "mcq", E(0), letter,
                f"The line rises {num_str(m)} for each 1 it runs and would meet x = 0 at {num_str(b)}."
                if m > 0 else
                f"The line falls {num_str(-m)} for each 1 it runs and would meet x = 0 at {num_str(b)}.",
                choices, reasons, list(choices), figure=fig, params=P)
