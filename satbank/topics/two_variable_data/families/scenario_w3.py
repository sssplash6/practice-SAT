"""Scenario-driven siblings, wave 3 (meeting 2026-12-07, task 3; spec/meeting-2026-12-07/scenarios/WAVE3.md).

  tvdata.scaled_fit_alt1      a scatter and its line of best fit; every y-value is converted to another unit by
                              multiplying it by k; which equation could be the line of best fit for the converted
                              data (hard, MCQ). Scatter cases whose y unit has a conversion the SAT states with a
                              factor above 1 (inches to centimeters by 2.54, hours to minutes by 60, ...) and
                              whose horizontal axis starts at 0, so the drawn line meets the drawn vertical axis.
                              Parent: tvdata.scaled_fit (Bluebook t6.m2.26, data sets E and F); same pool, order
                              and tier. A draw whose key alone prints without a decimal point is refused.
  tvdata.graph_statement_alt2 a speed-versus-time graph that starts and ends at rest, and the one sentence about
                              it that is NOT true (easy, MCQ). Rate cases whose rate is a speed per hour of
                              something that starts and stops (a walker, a runner, a cyclist, a swimmer, a boat,
                              a train, a bus) on trips the case says can last an hour or less (review W3f: no
                              container ship at 28 miles per hour 5 minutes after rest); the speeds are drawn
                              from the case's own range, on the chart's gridlines; the peak is never on the
                              start of "the last N minutes", and a person starts and stops within 5 minutes
                              (review W3f). Parent: tvdata.graph_statement (official 1.5); same four statements,
                              same names for the three true ones.

Skipped (one line each, see the report): tvdata.series_extreme (no structure carries one quantity recorded over a
run of years or months; a data_set case is a group of members, not points in time).

Pattern: families/scenario.py. The case comes from `pick(rng, structure, upto=WAVE)` with an rng-free `where`;
every number comes from the case's own ranges with the same rng, then the parent's rejections apply; params carry
`case` and every number the audit needs; the audit never reads the case. The scatter and the chart are
families/scenario.py's `_scatter` and `_chart` (the right margin and short axis titles from review T6).
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, hands_the_key_over
from ....plot import chart_series
from ....scenarios import units
from ....scenarios import pick as pick_case
from ..common import count_word, num_str, pick, q
from .describe import statement_why
from .fit import _window
from .scenario import _chart, _equation_ok, _plain, _scatter, _subject, _unit_phrase

__all__ = ["scaled_fit_alt1", "graph_statement_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ every y-value multiplied by k

# y unit -> (unit it is converted to, the factor printed in the stem, the largest y a case may have for the
# converted amounts to stay believable). Factors are the conversions the SAT itself prints, all above 1 (the
# parent scales a rising line up).
CONVERT = {
    "inch": ("centimeter", Q(254, 100), None),
    "mile": ("kilometer", Q(8, 5), None),
    "gallon": ("liter", Q(19, 5), None),
    "kilogram": ("pound", Q(11, 5), None),
    "yard": ("foot", Q(3), None),
    "centimeter": ("millimeter", Q(10), None),
    "hour": ("minute", Q(60), Q(12)),
    "minute": ("second", Q(60), Q(20)),
    "day": ("hour", Q(24), Q(10)),
}


def _scaled_ok(case) -> bool:
    """A rising trend, a y unit with a conversion, the unit printed as the y_def names it, and an axis from 0
    (rng-free: case fields only)."""
    y = case.roles["y"]
    if case.sign != 1 or y.unit not in CONVERT or not _equation_ok(case) or not _plain(case):
        return False
    cap = CONVERT[y.unit][2]
    if cap is not None and q(y.hi) > cap:
        return False
    return (_unit_phrase(case.text["y_def"]) == units.unit(y.unit).many
            and case.text["y_def"].startswith("the ") and case.text["x_def"].startswith("the "))


def _sig(v, figs=3) -> Q:
    """v to `figs` significant figures, halves away from zero (an exact value with fewer prints as itself)."""
    v = q(v)
    if v == 0:
        return v
    step = Q(10) ** (math.floor(math.log10(abs(float(v)))) - figs + 1)
    k = v / step
    n = (2 * abs(k).numerator + abs(k).denominator) // (2 * abs(k).denominator)
    return (n if v > 0 else -n) * step


def _line(b, m) -> str:
    """Intercept first, as the parent prints it: y = 31.2 + 2.18x; a slope of 1 prints as the bare letter."""
    slope = num_str(_sig(m))
    return f"y = {num_str(_sig(b))} + {'' if slope == '1' else slope}x"


SCALED_ASKS = [
    "Which of the following could be an equation of a line of best fit for the converted data, where y is {y}, "
    "in {to}?",
    "Which equation could represent a line of best fit for the data after the conversion, where y is {y}, in "
    "{to}?",
]


def scaled_fit_alt1(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None, resid=None,
                    wrongs=None) -> Item:
    """Multiply every y-value by a unit conversion factor k: the line of best fit scales the same way.
    The parent's pool, order and tier (families/extra.py scaled_fit)."""
    case = pick_case(rng, "scatter", upto=WAVE,
                     where=lambda c: _scaled_ok(c) and (case_id is None or c.id == case_id))
    to, k, _ = CONVERT[case.roles["y"].unit]
    m, b, prec, xs, ys = _scatter(rng, case, m, b, xs, resid)
    if m <= 0 or b <= 0 or k <= 1:
        raise ItemError("these stems scale a rising line up by a factor above 1")
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    fig, (x0, x1, xstep, y0, y1, ystep) = _chart(case, xs, ys, m, b, extra=[b])
    # the intercept has to be readable well enough to tell b from kb: at least half a gridline above zero, and
    # b and kb, once both are converted, at least half a converted gridline apart
    if 2 * b < ystep or 2 * (k - 1) * b < k * ystep:
        raise ItemError("the drawn intercept is too close to zero to tell scaled from unscaled")

    key = _line(k * b, k * m)
    pool = {
        "intercept_only": ("multiplied the y-intercept by the factor but not the slope", _line(k * b, m)),
        "slope_only": ("multiplied the slope by the factor but not the y-intercept", _line(b, k * m)),
        "unscaled": (f"gave the line of best fit for the data before it was converted to {units.unit(to).many}",
                     _line(b, m)),
        "divided": ("divided by the factor instead of multiplying", _line(b / k, m / k)),
        "added": ("added the factor to the y-intercept instead of multiplying", _line(b + k, m)),
    }
    order = ["intercept_only", "slope_only", "unscaled", "divided", "added"]
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if len(set(choices)) != 4:
        raise ItemError("two of the four equations print the same")
    if hands_the_key_over(choices, letter):
        # a factor of 60 or 24 turns decimals into whole numbers, so the key alone prints without a point
        raise ItemError("the key is the only option of its printed form")

    ysubj = _subject(case.text["y_def"])
    tomany = units.unit(to).many
    stem = (f"{case.text['setup']} In the scatterplot, x represents {case.text['x_def']} and y represents "
            f"{case.text['y_def']}, and a line of best fit for the data is shown. Each value of y is then converted "
            f"from {units.unit(case.roles['y'].unit).many} to {tomany} by multiplying it by {num_str(k)}. "
            f"{rng.choice(SCALED_ASKS).format(y=ysubj, to=tomany)}")
    P = dict(kind="tvdata.scaled_fit_alt1", case=case.id, k=str(k), m=str(m), b=str(b),
             xs=[str(v) for v in xs], ys=[str(v) for v in ys], texts=list(choices))
    return Item("tvdata.scaled_fit_alt1", "line of best fit", "hard", seed, stem, "mcq", E(0), letter,
                f"The line of best fit is about {_line(b, m)}, and multiplying every y-value by {num_str(k)} "
                f"multiplies both the y-intercept and the slope by {num_str(k)}.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------------------ a speed graph, one false sentence

# speeds of things that start from rest and stop again within a short stretch; the past-tense verb the first
# statement uses (the parent's "Theresa ran at a constant speed for ten minutes")
MOVERS = {"speed.walk": "walked", "speed.run": "ran", "speed.bicycle": "rode", "speed.swim": "swam",
          "speed.boat": "traveled", "speed.train": "traveled", "speed.car": "traveled"}


XSTEP = 5       # the speed graph's time gridlines, in minutes
HUMAN = {"speed.walk", "speed.run", "speed.swim", "speed.bicycle"}


def _nice(raw) -> Q:
    """The smallest of 1, 2 or 5 times a power of ten at or above raw."""
    e = math.floor(math.log10(float(raw)))
    for p in (e - 1, e, e + 1):
        for f in (1, 2, 5):
            s = Q(f) * Q(10) ** p
            if s >= raw:
                return s
    raise ItemError("no step")


def _speed_grid(case) -> tuple:
    """(gridline step, the case's speeds that sit on a gridline): a graph whose corners all sit on gridlines
    reads exactly, as the parent's do."""
    r = case.roles["rate"]
    grid = r.grid()
    for step in (_nice(q(r.hi) / 14), q(r.step)):
        on = [v for v in grid if (v / step).denominator == 1]
        if len(on) >= 4 and q(r.hi) / step <= 16:
            return step, on
    return step, on


def _short_trips(case) -> bool:
    """The case's own trips can last an hour or less, so a 30- or 40-minute run from rest to rest is one of
    them (an ocean crossing of 12 hours or more is not, and a ship does not reach full speed in 5 minutes)."""
    t = case.roles.get("x")
    if t is None or t.lo is None:
        return False
    return t.unit == "minute" or (t.unit == "hour" and q(t.lo) <= 1)


def _speed_ok(case) -> bool:
    r = case.roles["rate"]
    return (r.per == "hour" and r.kind in MOVERS and units.unit(r.unit).dim == "length"
            and _short_trips(case) and len(_speed_grid(case)[1]) >= 4)


def _the(actor: str) -> str:
    for a in ("a ", "an "):
        if actor.startswith(a):
            return "the " + actor[len(a):]
    return actor


INTROS = [
    "The graph shows the speed, in {unit}, of {actor} over a {total}-minute period that begins and ends at rest.",
    "{Actor} started from rest and came to a stop {total} minutes later. The graph shows {the}'s speed, in "
    "{unit}, over those {total} minutes.",
    "For {total} minutes, from a standing start to a stop, the speed of {actor} was recorded. The graph shows "
    "the speed, in {unit}.",
]

STATEMENT_ASKS = [
    "According to the graph, which of the following statements is NOT true?",
    "Based on the graph, which of the following statements about the {total} minutes shown is NOT true?",
    "Which of the following statements is NOT supported by the graph?",
]


# The share of seeds on which a drawn untrue "maximum" statement is accepted. About 69% of the draws that pass the
# other rules have it untrue, so 0.72 x 0.69 brings the maximum key near the parent's 50% (meeting 2026-12-07 task 5).
MAX_KEY_ACCEPT = 0.72


def graph_statement_alt2(rng: random.Random, seed: int, *, case_id=None, pts=None) -> Item:
    """A speed-versus-time graph, and the one sentence about it that is false, in a scenario-library situation.
    The parent's four statements and names (families/describe.py graph_statement)."""
    case = pick_case(rng, "rate", upto=WAVE,
                     where=lambda c: _speed_ok(c) and (case_id is None or c.id == case_id))
    ystep, speeds = _speed_grid(case)
    drawn = pts is None
    if pts is None:
        total = rng.choice((30, 30, 40))
        cuts = sorted(rng.sample(range(XSTEP, total, XSTEP), 4))
        vals = [0] + [speeds[rng.randrange(len(speeds))] for _ in range(4)] + [0]
        pts = list(zip([0] + cuts + [total], vals))
    pts = [(q(t), q(v)) for t, v in pts]
    ts = [p[0] for p in pts]
    vs = [p[1] for p in pts]
    total = ts[-1]
    if len(pts) < 4 or any(ts[i] >= ts[i + 1] for i in range(len(ts) - 1)):
        raise ItemError("the times must increase")

    segs = [(ts[i], ts[i + 1], vs[i], vs[i + 1]) for i in range(len(ts) - 1)]
    flat = [(a, b) for a, b, u, v in segs if u == v]
    up = sum((b - a for a, b, u, v in segs if v > u), Q(0))
    down = sum((b - a for a, b, u, v in segs if v < u), Q(0))
    if not flat or up == down:
        raise ItemError("this graph does not support the four statements")
    if len({b - a for a, b in flat}) != len(flat):
        raise ItemError("two flat stretches of the same length would read alike")
    if any(vs[i] == vs[i + 1] == vs[i + 2] for i in range(len(vs) - 2)):
        # two flat stretches in a row are one longer stretch, and "for ten minutes" would undercount it
        raise ItemError("two flat stretches run into each other")
    flat_len = max(b - a for a, b in flat)
    last = segs[-1]
    top = max(vs)
    if sum(1 for v in vs if v == top) != 1:
        raise ItemError("two points tie for the greatest speed")
    t_top = ts[vs.index(top)]
    tail = total - segs[-1][0]
    if len(segs) < 3:
        raise ItemError("this graph has too few stretches to describe")
    late = total - ts[-3]
    # the peak sits a gridline or more inside or outside "the last {late} minutes", never on the window's
    # first minute, where "reached its maximum during the last ..." would be arguable (review W3f, blind solve)
    if any(abs(t - ts[-3]) < XSTEP for t, v in zip(ts, vs) if v == top):
        raise ItemError("the greatest speed falls on the start of the last stretch")
    # a walker, runner, swimmer or cyclist gets going and stops within one gridline, not over 10 minutes
    if case.roles["rate"].kind in HUMAN and (ts[1] - ts[0] > XSTEP or ts[-1] - ts[-2] > XSTEP):
        raise ItemError("a person starts and stops within a few minutes")

    the = _the(case.actor)
    The = the[:1].upper() + the[1:]
    verb = MOVERS[case.roles["rate"].kind]
    facts = [
        (f"{The} {verb} at a constant speed for {count_word(int(flat_len))} minutes.", True),
        (f"{The}'s speed was increasing for a longer period of time than it was decreasing.", up > down),
        (f"{The}'s speed decreased at a constant rate during the last {count_word(int(tail))} minutes.",
         last[3] < last[2]),
        (f"{The}'s speed reached its maximum during the last {count_word(int(late))} minutes.",
         t_top >= ts[-3]),
    ]
    false = [i for i, (_, ok) in enumerate(facts) if not ok]
    if len(false) != 1:
        raise ItemError("exactly one of the four statements has to be false")
    k = false[0]
    if drawn and k == 3 and random.Random(f"{seed}:maxbal").random() >= MAX_KEY_ACCEPT:
        # with the edge draws gone the maximum statement was the untrue one on 69% of draws, a learnable tell
        # (meeting 2026-12-07 task 5); a seed-only coin keeps it near half
        raise ItemError("this seed keeps a statement other than the maximum as the untrue one")
    key = facts[k][0]
    why = statement_why(ts, vs, segs, flat, up, down, t_top, late)
    wrong = [Mis(why[i], t) for i, (t, _) in enumerate(facts) if i != k]
    choices, reasons, letter = assemble_text(key, wrong, rng)

    rate = case.roles["rate"]
    unit = f"{units.unit(rate.unit).many} per {units.unit(rate.per).one}"
    every = 2 if top / ystep > 8 else 1
    ylo, yhi = _window(vs + [0], ystep, every=every)
    fig = chart_series(pts, x0=0, x1=total, y0=ylo, y1=yhi, xstep=XSTEP, ystep=ystep, xlabel_every=1,
                       ylabel_every=every, xlabel="Time (minutes)", ylabel=f"Speed ({unit})")
    actor = case.actor
    intro = rng.choice(INTROS).format(unit=unit, actor=actor, Actor=actor[:1].upper() + actor[1:], the=the,
                                      total=num_str(total))
    stem = f"{intro} {rng.choice(STATEMENT_ASKS).format(total=num_str(total))}"
    P = dict(kind="tvdata.graph_statement_alt2", case=case.id, pts=[[str(t), str(v)] for t, v in pts],
             name=The, texts=list(choices))
    return Item("tvdata.graph_statement_alt2", "reading a graph", "easy", seed, stem, "mcq", E(0), letter,
                f"The speed rises for {num_str(up)} minutes and falls for {num_str(down)} minutes.",
                choices, reasons, list(choices), figure=fig, params=P)
