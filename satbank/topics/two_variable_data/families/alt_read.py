"""New wording for the picture-reading templates (math wave m1, item A).

Each function here is a sibling of one template in `read.py`: the same
mathematics, the same named wrong answers and the same difficulty, told through
situations of its own. The parents are left exactly as they were, because a
saved question is rebuilt from (template, seed); so the bodies below are copies
that take their contexts from their own lists instead of the parents'. Shared
helpers (`_window`, `MONTHS`, the guards in `common.py`) are only called, never
changed.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....plot import chart_curve, chart_scatter, chart_series
from ..common import (ascending, assemble_num, closest_guard, count_word, extreme_why,
                      guarded, interval_span, interval_why, num_str, pick, plural, q,
                      separated, snap, spread, year_text)
from .read import MONTHS, _window

__all__ = ["interval_change_alt1", "series_extreme_alt1", "curve_read_alt1",
           "rate_of_change_alt1"]


# ------------------------------------------------ the biggest change, interval

# drift: the way the readings tend to move; mono: they never move the other way
CHANGE_ALT = [
    dict(intro="A physical therapist recorded a patient's resting heart rate, in beats per "
               "minute, at the start of each week of an exercise program.",
         ask="Between which two consecutive weeks did the patient's resting heart rate "
             "decrease the most?",
         label="From week {a} to week {b}", direction="down", drift=-1, mono=False,
         x_start=1, xlabel="Week of program", ylabel="Resting heart rate (beats per minute)",
         kindly="scatter", gap=1, lo=58, hi=90, n=(7, 11), moves=(0, 3),
         xstep=1, xlabel_every=1, ystep=2, ylabel_every=2),
    dict(intro="A farmer weighed a calf at the end of each of the first {count} months "
               "after it was born.",
         ask="Between which two consecutive months did the calf's weight increase the "
             "most?",
         label="From month {a} to month {b}", direction="up", drift=1, mono=True,
         x_start=1, xlabel="Age (months)", ylabel="Weight (pounds)",
         kindly="scatter", gap=1, lo=100, hi=800, n=(6, 9), moves=(2, 4),
         xstep=1, xlabel_every=1, ystep=25, ylabel_every=4, unit=" pounds"),
    dict(intro="According to a city's records, the number of building permits issued each "
               "year from {first} to {last} is shown in the line graph.",
         ask="Between which two consecutive years did the number of building permits "
             "issued change the most?",
         label="{a}–{b}", direction="either", drift=None, mono=False, year=True,
         xlabel="Year", ylabel="Number of building permits", kindly="series",
         gap=1, lo=60, hi=220, n=(7, 11), moves=(0, 3),
         xstep=1, xlabel_every=1, ystep=10, ylabel_every=2),
    dict(intro="A chemistry student heated a beaker of water on a hot plate and recorded "
               "the temperature of the water, in degrees Celsius (°C), every {gap} "
               "minutes.",
         ask="During which of the following {gap}-minute intervals did the temperature of "
             "the water increase the most?",
         label="Between {a} and {b} minutes", direction="up", drift=1, mono=True,
         x_start=0, xlabel="Time (minutes)", ylabel="Temperature (°C)",
         kindly="scatter", gap=2, lo=20, hi=100, n=(6, 9), moves=(1, 3),
         xstep=1, xlabel_every=1, ystep=5, ylabel_every=2, unit="°C"),
    dict(intro="On a road trip, a family recorded the total distance, in miles, they had "
               "driven at the end of each hour.",
         ask="During which of the following one-hour periods did the total distance "
             "driven increase the most?",
         label="From hour {a} to hour {b}", direction="up", drift=1, mono=True,
         start=0, x_start=0, xlabel="Time (hours)", ylabel="Total distance (miles)",
         kindly="series", gap=1, lo=0, hi=800, n=(7, 10), moves=(1, 3),
         xstep=1, xlabel_every=1, ystep=25, ylabel_every=4, unit=" miles"),
    dict(intro="Each year from {first} to {last}, volunteers counted the nesting pairs of "
               "bald eagles in a state.",
         ask="According to the line graph, between which two consecutive years did the "
             "number of nesting pairs change by the greatest amount?",
         label="{a}–{b}", direction="either", drift=None, mono=False, year=True,
         xlabel="Year", ylabel="Nesting pairs of bald eagles", kindly="series",
         gap=1, lo=20, hi=90, n=(7, 11), moves=(0, 3),
         xstep=1, xlabel_every=1, ystep=5, ylabel_every=2),
    dict(intro="An engineer monitored the water level of a reservoir, in feet, at the end "
               "of each week during a dry summer.",
         ask="Between which two consecutive weeks did the water level of the reservoir "
             "decrease the most?",
         label="From week {a} to week {b}", direction="down", drift=-1, mono=True,
         x_start=1, xlabel="Week", ylabel="Water level (feet)",
         kindly="scatter", gap=1, lo=40, hi=80, n=(7, 11), moves=(0, 3),
         xstep=1, xlabel_every=1, ystep=1, ylabel_every=2),
]


def _readings(rng, d, step):
    """A run of readings that stays inside the band the situation could produce."""
    lo, hi = d["lo"], d["hi"]
    n = rng.randint(*d["n"])
    s = int(step)
    drift = d["drift"] if d["drift"] is not None else rng.choice((1, -1))
    third = max(s, (hi - lo) // 3)
    if "start" in d:
        v = d["start"]
    elif drift > 0:
        v = rng.randrange(lo, lo + third + 1, s)
    else:
        v = rng.randrange(hi - third, hi + 1, s)
    values = [v]
    for _ in range(n - 1):
        move = rng.randrange(d["moves"][0], d["moves"][1] + 1) * s
        if d["mono"]:
            v += drift * move
        else:
            v += drift * move + rng.choice((-1, 0, 1)) * s
        if not d["mono"]:
            v = min(max(v, lo), hi)
        elif not lo <= v <= hi:
            raise ItemError("the readings run outside what the situation could produce")
        values.append(v)
    if len(set(values)) < 4:
        raise ItemError("the readings barely move")
    return values


def interval_change_alt1(rng: random.Random, seed: int, *, ctx=None, values=None,
                         x0=None, gap=None, offer=None) -> Item:
    """Four intervals are offered; one carries the biggest move on the chart."""
    d = CHANGE_ALT[rng.randrange(len(CHANGE_ALT))] if ctx is None else CHANGE_ALT[ctx]
    step = q(d["ystep"])
    gap = q(d["gap"] if gap is None else gap)
    show = year_text if d.get("year") else num_str
    if values is None:
        values = _readings(rng, d, step)
    n = len(values)
    if n < 5:
        raise ItemError("too few readings to offer four intervals")
    if x0 is None:
        x0 = 1_990 + rng.randrange(0, 20) if d.get("year") else d.get("x_start", 0)
    xs = [q(x0) + q(gap) * i for i in range(n)]
    moves = [q(values[i + 1]) - q(values[i]) for i in range(n - 1)]
    if d["mono"] and any(m * d["drift"] < 0 for m in moves):
        raise ItemError("these readings cannot move against their own direction")

    if d["direction"] == "down":
        score = [-m for m in moves]
    elif d["direction"] == "up":
        score = list(moves)
    else:
        score = [abs(m) for m in moves]
    best = max(range(n - 1), key=lambda i: score[i])
    if score.count(score[best]) > 1:
        # the stems ask "between which two" outright, not "of the following"
        raise ItemError("two intervals tie for the biggest move")
    if d["direction"] != "either" and score[best] <= 0:
        raise ItemError("nothing on the chart moves in the asked direction")
    if offer is None:
        rest = [i for i in range(n - 1) if i != best]
        rng.shuffle(rest)
        offer = sorted([best] + rest[:3])
    if best not in offer or len(offer) != 4 or len(set(offer)) != 4:
        raise ItemError("the four intervals offered must include the answer, once")
    separated(score[best], [score[i] for i in offer if i != best], step)

    def label(i):
        return d["label"].format(a=show(xs[i]), b=show(xs[i + 1]))

    key = label(best)
    worst = min((i for i in offer if i != best), key=lambda i: score[i])

    def span(i):
        return interval_span(label(i), show(xs[i]), show(xs[i + 1]), d.get("year", False))

    wrong = [Mis(interval_why(i, best, values, d["direction"], worst, span,
                              d.get("unit", ""), step), label(i))
             for i in offer if i != best]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    intro = d["intro"].format(gap=num_str(gap), first=show(xs[0]), last=show(xs[-1]),
                              count=count_word(n))
    y0, y1 = _window(values, d["ystep"], every=d["ylabel_every"])
    pts = list(zip(xs, [q(v) for v in values]))
    draw = chart_series if d["kindly"] == "series" else chart_scatter
    fig = draw(pts, x0=xs[0] - q(gap) / 2, x1=xs[-1] + q(gap) / 2, y0=y0, y1=y1,
               xstep=d["xstep"] * q(gap), ystep=d["ystep"],
               xlabel_every=d["xlabel_every"], ylabel_every=d["ylabel_every"],
               xlabel=d["xlabel"], ylabel=d["ylabel"], xgroup=not d.get("year"))
    P = dict(kind="tvdata.interval_change_alt1", values=[str(q(v)) for v in values],
             xs=[str(x) for x in xs], offer=list(offer), direction=d["direction"],
             labels=[label(i) for i in range(n - 1)])
    change = abs(moves[best])
    misleading_distance = (d["direction"] != "either" and
                           any(abs(moves[i]) >= change for i in offer if i != best))
    if misleading_distance:
        verb = "rises" if d["direction"] == "up" else "falls"
        rationale = (f"Over that interval the reading {verb} by {num_str(change)}, "
                     f"more than over any other interval offered.")
    else:
        rationale = (f"Over that interval the reading moves by {num_str(change)}, "
                     f"further than over any other interval offered.")
    return Item("tvdata.interval_change_alt1", "reading a scatterplot", "easy", seed,
                f"{intro} {d['ask'].format(gap=num_str(gap))}", "mcq", E(0), letter,
                rationale, choices, reasons, list(choices), figure=fig, params=P)


# ---------------------------------------------------- the biggest of the four

EXTREME_ALT = [
    dict(intro="A bakery kept track of the number of loaves of sourdough bread it sold "
               "in each month of {first}. The results are shown in the scatterplot.",
         ask="In which month did the bakery sell the {word} loaves of sourdough bread?",
         xlabel="Month", ylabel="Loaves sold", most="most", least="fewest",
         kindly="scatter", month=True,
         xstep=1, xlabel_every=1, ystep=20, ylabel_every=2, lo=100, hi=400),
    dict(intro="Rangers at a national park recorded the number of visitors to the park, "
               "in thousands, each year from {first} to {last}.",
         ask="According to the line graph, in which year did the park have the {word} "
             "visitors?",
         xlabel="Year", ylabel="Visitors (thousands)", most="most", least="fewest",
         kindly="series", year=True,
         xstep=1, xlabel_every=2, ystep=10, ylabel_every=2, lo=150, hi=320),
    dict(intro="Members of a science club counted the number of bird species seen at a "
               "backyard feeder during each month of {first}.",
         ask="Based on the scatterplot, in which month were the {word} bird species seen "
             "at the feeder?",
         xlabel="Month", ylabel="Number of bird species", most="most", least="fewest",
         kindly="scatter", month=True,
         xstep=1, xlabel_every=1, ystep=2, ylabel_every=5, lo=6, hi=34),
    dict(intro="A small company's annual profit, in thousands of dollars, for each year "
               "from {first} to {last} is shown in the line graph.",
         ask="In which of the following years was the company's annual profit the "
             "{word}?",
         xlabel="Year", ylabel="Annual profit (thousands of dollars)", most="greatest",
         least="least", kindly="series", year=True,
         xstep=1, xlabel_every=2, ystep=5, ylabel_every=2, lo=20, hi=90),
    dict(intro="Each season from {first} to {last}, a youth soccer league recorded the "
               "number of teams that registered to play.",
         ask="Based on the line graph, in which season did the {word} teams register?",
         xlabel="Season", ylabel="Number of teams", most="most", least="fewest",
         kindly="series", year=True,
         xstep=1, xlabel_every=2, ystep=2, ylabel_every=5, lo=20, hi=60),
    dict(intro="A city's water utility recorded the total amount of water used by "
               "residents, in millions of gallons, in each month of {first}.",
         ask="Based on the scatterplot, in which month was the water use the {word}?",
         xlabel="Month", ylabel="Water used (millions of gallons)", most="greatest",
         least="least", kindly="scatter", month=True,
         xstep=1, xlabel_every=1, ystep=10, ylabel_every=2, lo=60, hi=150),
    dict(intro="The number of tickets a community theater sold each year from {first} "
               "to {last} is shown in the line graph.",
         ask="Of the following years, in which year did the theater sell the {word} "
             "tickets?",
         xlabel="Year", ylabel="Tickets sold", most="most", least="fewest",
         kindly="series", year=True,
         xstep=1, xlabel_every=2, ystep=250, ylabel_every=2, lo=1_000, hi=4_000),
]


def series_extreme_alt1(rng: random.Random, seed: int, *, ctx=None, values=None, x0=None,
                        ask=None, offer=None) -> Item:
    """Four labels are offered; one names the highest or lowest reading."""
    d = EXTREME_ALT[rng.randrange(len(EXTREME_ALT))] if ctx is None else EXTREME_ALT[ctx]
    ask = ask if ask is not None else rng.choice(("least", "most"))
    step = q(d["ystep"])
    if values is None:
        # a month stem says "each month of" a year, so it plots all twelve
        n = 12 if d.get("month") else rng.randint(7, 11)
        values = [rng.randrange(d["lo"], d["hi"] + 1, int(step)) for _ in range(n)]
    n = len(values)
    if n < 5:
        raise ItemError("too few readings")
    if d.get("month"):
        if n > 12:
            raise ItemError("a year has twelve months")
        x0, labels = 1, {Q(i + 1): MONTHS[i][:3] for i in range(n)}
    else:
        x0 = (1_985 + rng.randrange(0, 24)) if x0 is None else x0
        labels = None
    xs = [q(x0) + i for i in range(n)]
    vals = [q(v) for v in values]
    best = (min if ask == "least" else max)(range(n), key=lambda i: vals[i])
    if vals.count(vals[best]) > 1:
        # some stems ask "in which year" outright, not "of the following"
        raise ItemError("two readings tie for the extreme")
    if offer is None:
        rest = [i for i in range(n) if i != best]
        rng.shuffle(rest)
        offer = sorted([best] + rest[:3])
    if best not in offer or len(offer) != 4 or len(set(offer)) != 4:
        raise ItemError("the four labels offered must include the answer, once")
    separated(vals[best], [vals[i] for i in offer if i != best], step)

    def name(i):
        return MONTHS[int(xs[i]) - 1] if d.get("month") else year_text(xs[i])

    key = name(best)
    wrong = [Mis(extreme_why(i, offer, vals, ask, name), name(i))
             for i in offer if i != best]
    choices, reasons, letter = ascending(*assemble_text(key, wrong, rng))
    if d.get("month"):
        # months print in calendar order, as years print in ascending order
        order = sorted(range(4), key=lambda i: MONTHS.index(choices[i]))
        keyed = order.index("ABCD".index(letter))
        choices, reasons, letter = ([choices[i] for i in order],
                                    [reasons[i] for i in order], "ABCD"[keyed])
    y0, y1 = _window(vals, step, every=d["ylabel_every"])
    pts = list(zip(xs, vals))
    draw = chart_series if d["kindly"] == "series" else chart_scatter
    # A month axis gridlines only the twelve months, so no stray "0" or "13"
    # prints at its ends, and is drawn wide enough to label every month rather
    # than every other one.
    pad, wide = (Q(1, 2), {"width": 460}) if d.get("month") else (1, {})
    fig = draw(pts, x0=xs[0] - pad, x1=xs[-1] + pad, y0=y0, y1=y1,
               xstep=d["xstep"], ystep=step, xlabel_every=d["xlabel_every"],
               ylabel_every=d["ylabel_every"], xlabel=d["xlabel"], ylabel=d["ylabel"],
               xlabels=labels, xgroup=False, **wide)
    P = dict(kind="tvdata.series_extreme_alt1", values=[str(v) for v in vals],
             offer=list(offer), ask=ask, labels=[name(i) for i in range(n)])
    word = d["least"] if ask == "least" else d["most"]
    year = 1_985 + rng.randrange(0, 34) if d.get("month") else None
    intro = d["intro"].format(first=year_text(year) if year else name(0),
                              last=name(n - 1))
    return Item("tvdata.series_extreme_alt1", "reading a scatterplot", "easy", seed,
                f"{intro} {d['ask'].format(word=word)}", "mcq", E(0), letter,
                f"Of the four offered, {key} has the "
                f"{'lowest' if ask == 'least' else 'highest'} reading, "
                f"{num_str(vals[best])}.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------------ a value off a curve

# y = ax² + cx. a and c are (numerator, denominator) scaled by 1 to 3, unless the
# situation names its own list; pick is the range the asked x is drawn from and
# back is how far below it the second reading sits.
CURVE_ALT = [
    dict(intro="A ball is released from rest at the top of a long ramp. The graph models "
               "the distance, in meters, the ball has rolled down the ramp x seconds "
               "after it is released.",
         ask_one="Approximately how many meters has the ball rolled {x} seconds after it "
                 "is released?",
         ask_two="Approximately how many more meters has the ball rolled {x} seconds after "
                 "it is released than {x2} seconds after it is released?",
         what="time", xlabel="Time (seconds)", ylabel="Distance rolled (meters)",
         title="Distance Rolled down a Ramp", dots=False,
         x_lo=0, x_hi=20, xstep=2, xlabel_every=1, ystep=25, ylabel_every=2,
         prec=10, a=(1, 2), c=(0, 1), pick=(8, 19, 2), back=6),
    dict(intro="The graph shows the kinetic energy, in joules, of a cart traveling at "
               "different speeds, in meters per second.",
         ask_one="Approximately how many joules of kinetic energy does the cart have when "
                 "it is traveling at {x} meters per second?",
         ask_two="Approximately how many more joules of kinetic energy does the cart have "
                 "at {x} meters per second than at {x2} meters per second?",
         what="speed", xlabel="Speed (meters per second)", ylabel="Kinetic energy (joules)",
         title="Kinetic Energy of a Cart", dots=False,
         x_lo=0, x_hi=20, xstep=2, xlabel_every=1, ystep=50, ylabel_every=2,
         prec=25, a=(1, 1), c=(0, 1), pick=(8, 19, 2), back=6),
    dict(intro="A cycling club tested how far a bicycle travels after its rider applies "
               "the brakes. The results are shown, along with the graph of a quadratic "
               "function that models the braking distance, in meters, at different "
               "speeds, in kilometers per hour.",
         ask_one="According to the model, approximately how many meters is the braking "
                 "distance at a speed of {x} kilometers per hour?",
         ask_two="According to the model, approximately how many meters longer is the "
                 "braking distance at {x} kilometers per hour than at {x2} kilometers per "
                 "hour?",
         what="speed", xlabel="Speed (kilometers per hour)",
         ylabel="Braking distance (meters)", title="Bicycle Braking Distance", dots=True,
         dot_step=5, x_lo=0, x_hi=50, xstep=5, xlabel_every=2, ystep=10, ylabel_every=2,
         prec=5, a=(1, 50), c=(1, 10), pick=(20, 46, 5), back=15),
    dict(intro="A farmer is building rectangular animal pens. The length of each pen is "
               "{r} times its width. The graph shows the area, in square feet, of a pen "
               "with a width of x feet.",
         ask_one="Approximately how many square feet is the area of a pen with a width of "
                 "{x} feet?",
         ask_two="Approximately how many square feet greater is the area of a pen with a "
                 "width of {x} feet than the area of a pen with a width of {x2} feet?",
         what="width", xlabel="Width (feet)", ylabel="Area (square feet)",
         title="Area of a Pen", dots=False, a_list=(2, 3, 4),
         x_lo=0, x_hi=30, xstep=5, xlabel_every=1, ystep=100, ylabel_every=2,
         prec=50, a=(1, 1), c=(0, 1), pick=(10, 26, 5), back=10),
    dict(intro="A company released a new app. The graph models the total number of "
               "downloads of the app, in thousands, x weeks after its release.",
         ask_one="According to the model, approximately how many thousand downloads did "
                 "the app have {x} weeks after its release?",
         ask_two="According to the model, approximately how many more thousand downloads "
                 "did the app have {x} weeks after its release than {x2} weeks after its "
                 "release?",
         what="number of weeks", xlabel="Time since release (weeks)",
         ylabel="Total downloads (thousands)", title="Downloads of a New App", dots=False,
         x_lo=0, x_hi=20, xstep=2, xlabel_every=1, ystep=25, ylabel_every=2,
         prec=10, a=(1, 2), c=(1, 1), pick=(8, 19, 2), back=6),
    dict(intro="Engineers measured how much the water pressure drops along a section of "
               "pipe at different flow rates. The graph models the pressure drop, in "
               "pounds per square inch (psi), when water flows at x gallons per minute.",
         ask_one="Approximately what is the pressure drop, in psi, when water flows "
                 "through the pipe at {x} gallons per minute?",
         ask_two="Approximately how many psi greater is the pressure drop at {x} gallons "
                 "per minute than at {x2} gallons per minute?",
         what="flow rate", xlabel="Flow rate (gallons per minute)",
         ylabel="Pressure drop (psi)", title="Pressure Drop in a Pipe", dots=False,
         x_lo=0, x_hi=50, xstep=5, xlabel_every=2, ystep=10, ylabel_every=2,
         prec=5, a=(1, 100), c=(0, 1), pick=(20, 46, 5), back=15),
    dict(intro="A city launched a bike-share program. The graph models the total number "
               "of rides taken, in thousands, x months after the program began.",
         ask_one="According to the model, approximately how many thousand rides had been "
                 "taken {x} months after the program began?",
         ask_two="According to the model, approximately how many more thousand rides had "
                 "been taken {x} months after the program began than {x2} months after it "
                 "began?",
         what="number of months", xlabel="Time since launch (months)",
         ylabel="Total rides (thousands)", title="Bike-Share Rides", dots=False,
         x_lo=0, x_hi=24, xstep=4, xlabel_every=1, ystep=25, ylabel_every=2,
         prec=10, a=(1, 4), c=(1, 1), pick=(8, 21, 4), back=8),
]


def curve_read_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, c=None, x=None,
                    x2=None, gap=None, wrongs=None) -> Item:
    """y = ax² + cx is drawn; read one value off it, or the gap between two."""
    d = CURVE_ALT[rng.randrange(len(CURVE_ALT))] if ctx is None else CURVE_ALT[ctx]
    if a is None:
        a = Q(rng.choice(d["a_list"])) if "a_list" in d else \
            Q(d["a"][0] * rng.randint(1, 3), d["a"][1])
    a = q(a)
    c = q(c) if c is not None else Q(d["c"][0] * rng.randint(1, 3), d["c"][1])
    if a <= 0:
        raise ItemError("the curve must rise")
    step = q(d["ystep"])
    gap = q(gap) if gap is not None else step
    lo, hi = d["x_lo"], d["x_hi"]
    x = q(x) if x is not None else Q(rng.randrange(*d["pick"]))
    f = lambda t: a * t * t + c * t
    if x2 is None and rng.random() < 0.5 and x - d["back"] > lo:
        x2 = x - d["back"]
    prec = q(d["prec"])
    exact = f(x) - f(q(x2)) if x2 is not None else f(x)
    key = snap(exact, prec, strict=True)
    if key <= 0:
        raise ItemError("the reading must be positive")

    pool = {
        "one_low": ("read the curve one gridline below where it passes", E(key - gap)),
        "two_low": ("read the curve two gridlines below where it passes", E(key - 2 * gap)),
        "one_high": ("read the curve one gridline above where it passes", E(key + gap)),
        "two_high": ("read the curve two gridlines above where it passes", E(key + 2 * gap)),
        "double": ("doubled the difference between the two readings" if x2 is not None
                   else "doubled the reading", E(2 * key)),
        "half": ("halved the difference between the two readings" if x2 is not None
                 else "halved the reading", E(key / 2)),
        "x_value": (f"gave the {d['what']} the question supplies, not the reading off the "
                    f"vertical axis", E(x) if q(x) != key else None),
        "sum": ("added the two readings instead of subtracting them",
                E(snap(f(x) + f(q(x2)), gap)) if x2 is not None else None),
        "one_only": ("read the curve at only one of the two values",
                     E(snap(f(x), gap)) if x2 is not None else None),
    }
    # A fixed order would put the key in the same place in every free draw, so
    # a free draw chooses how many of its named misreadings sit below the key,
    # and which ones (common.spread).
    order = ["one_low", "one_high", "two_high", "two_low", "double", "half", "sum",
             "one_only", "x_value"]
    if wrongs is None and ctx is None:
        wrongs = spread(rng, pool, key, order, apart=step,
                        ok=guarded(closest_guard, exact, key))
    mistakes = pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble_num(key, mistakes, rng)
    vals = [q(v.replace("−", "-").replace(",", "")) for v in choices]
    separated(key, [v for v in vals if v != key], step)
    closest_guard(exact, key, [v for v in vals if v != key])

    reach = max([key, f(q(x))] + ([f(q(x2))] if x2 is not None else []))
    y0, y1 = _window([0, reach * Q(3, 2)], step, every=d["ylabel_every"])
    y1 = min(y1, _window([0, f(q(hi))], step, every=d["ylabel_every"])[1])
    right = q(hi)
    while right > q(lo) + q(d["xstep"]) and f(right - q(d["xstep"])) > y1:
        right -= q(d["xstep"])
    if right <= max(q(x), q(x2) if x2 is not None else q(lo)):
        raise ItemError("the reading sits outside the part of the curve drawn")
    dots = []
    if d["dots"]:
        ds = d.get("dot_step", 10)
        dots = [(t, f(t)) for t in range(lo + ds, int(right), ds) if f(t) <= y1]
    fig = chart_curve(f, x0=lo, x1=right, y0=y0, y1=y1, xstep=d["xstep"], ystep=step,
                      xlabel_every=d["xlabel_every"], ylabel_every=d["ylabel_every"],
                      xlabel=d["xlabel"], ylabel=d["ylabel"], title=d["title"],
                      points=dots)
    ask = (d["ask_two"].format(x=num_str(x), x2=num_str(q(x2))) if x2 is not None
           else d["ask_one"].format(x=num_str(x)))
    P = dict(kind="tvdata.curve_read_alt1", a=str(a), c=str(c), x=str(q(x)),
             x2=None if x2 is None else str(q(x2)), gap=str(prec))
    why = (f"The curve is at about {num_str(f(x), 0)} at {num_str(x)} and about "
           f"{num_str(f(q(x2)), 0)} at {num_str(q(x2))}." if x2 is not None
           else f"The curve passes {num_str(x)} on the horizontal axis at about "
                f"{num_str(key)}.")
    intro = d["intro"].format(r=num_str(a))
    return Item("tvdata.curve_read_alt1", "reading a model", "easy", seed,
                f"{intro} {ask}", "mcq", E(key), letter, why,
                choices, reasons, latex, figure=fig, params=P)


# ---------------------------------------------- average rate between two dots

RATE_ALT = [
    dict(intro="The scatterplot shows the closing price, in dollars, of one share of a "
               "company's stock on each of 10 consecutive trading days.",
         ask="What is the average rate of change, in dollars per day, of the closing "
             "price from day {a} to day {b}?",
         unit="day", xlabel="Trading day", ylabel="Closing price (dollars)",
         xstep=1, xlabel_every=1, res=Q(1, 2), ylabel_every=2, y_lo=20, y_hi=30),
    dict(intro="A farmer measured the depth, in feet, of the water in an irrigation pond "
               "at the end of each month for 10 months.",
         ask="What is the average rate of change, in feet per month, of the depth of the "
             "water from month {a} to month {b}?",
         unit="month", xlabel="Month", ylabel="Depth of water (feet)",
         xstep=1, xlabel_every=1, res=Q(1, 2), ylabel_every=2, y_lo=4, y_hi=12),
    dict(intro="Each year for 10 years, a city surveyed its residents and recorded the "
               "average commute time, in minutes.",
         ask="What is the average rate of change, in minutes per year, of the average "
             "commute time from year {a} to year {b}?",
         unit="year", xlabel="Year of survey", ylabel="Average commute time (minutes)",
         xstep=1, xlabel_every=1, res=1, ylabel_every=2, y_lo=20, y_hi=34),
    dict(intro="A teacher recorded the class average score, in points, on each of 10 "
               "weekly quizzes.",
         ask="What is the average rate of change, in points per quiz, of the class "
             "average score from quiz {a} to quiz {b}?",
         unit="quiz", units="quizzes", xlabel="Quiz number",
         ylabel="Class average score (points)",
         xstep=1, xlabel_every=1, res=Q(1, 2), ylabel_every=2, y_lo=14, y_hi=22),
    dict(intro="A health clinic recorded the number of patients it saw on each of 10 "
               "consecutive weekdays.",
         ask="What is the average rate of change, in patients per day, of the number of "
             "patients the clinic saw from day {a} to day {b}?",
         unit="day", xlabel="Weekday", ylabel="Number of patients",
         xstep=1, xlabel_every=1, res=1, ylabel_every=5, y_lo=20, y_hi=40),
    dict(intro="After a storm, a hydrologist recorded how far, in feet, a river was above "
               "its normal level at noon on each of 10 days.",
         ask="What is the average rate of change, in feet per day, of the river's height "
             "above its normal level from day {a} to day {b}?",
         unit="day", xlabel="Day", ylabel="Height above normal level (feet)",
         xstep=1, xlabel_every=1, res=Q(1, 2), ylabel_every=2, y_lo=2, y_hi=10,
         walk=(-3, 1), start="high"),
    dict(intro="The scatterplot shows the number of points a basketball player scored in "
               "each of her first 10 games of a season.",
         ask="What is the average rate of change, in points per game, of the number of "
             "points the player scored from game {a} to game {b}?",
         unit="game", xlabel="Game", ylabel="Points scored",
         xstep=1, xlabel_every=1, res=1, ylabel_every=2, y_lo=8, y_hi=24, walk=None),
    dict(intro="During a study, the temperature, in degrees Celsius (°C), of the air in a "
               "chamber was recorded to the nearest integer at certain times. The "
               "scatterplot shows the recorded temperature y, in °C, of the air in the "
               "chamber x minutes after the start of the study.",
         ask="What was the average rate of change, in °C per minute, of the recorded "
             "temperature of the air in the chamber from x = {a} to x = {b}?",
         unit="minute", xlabel="Time (minutes)", ylabel="Temperature (°C)",
         xstep=1, xlabel_every=1, res=2, ylabel_every=1, y_lo=2, y_hi=30,
         walk=(-1, 3), start="low"),
]


def rate_of_change_alt1(rng: random.Random, seed: int, *, ctx=None, ys=None, i=None,
                        j=None) -> Item:
    """The average rate of change between two plotted points, entered as a value."""
    d = RATE_ALT[rng.randrange(len(RATE_ALT))] if ctx is None else RATE_ALT[ctx]
    n = 10 if ys is None else len(ys)
    if ys is None:
        # every reading sits on a gridline, so the two the question names can be
        # read exactly rather than estimated
        res = q(d["res"])
        lo, hi = int(d["y_lo"] / res), int(d["y_hi"] / res)
        walk = d.get("walk", ())
        if walk is None:
            # points in a game really do jump about from one game to the next
            ys = [rng.randrange(lo, hi + 1) * res for _ in range(n)]
        else:
            # a price, a depth or a temperature moves a little from one reading to
            # the next rather than jumping anywhere in its range
            if not walk:
                w = max(1, (hi - lo) // 5)
                walk = (-w, w)
            third = max(1, (hi - lo) // 3)
            start = d.get("start")
            v = (rng.randint(lo, lo + third) if start == "low" else
                 rng.randint(hi - third, hi) if start == "high" else rng.randint(lo, hi))
            units = [v]
            for _ in range(n - 1):
                v = min(max(v + rng.randint(*walk), lo), hi)
                units.append(v)
            ys = [u * res for u in units]
    ys = [q(v) for v in ys]
    xs = [Q(k + 1) for k in range(n)]
    if i is None or j is None:
        i = rng.randrange(0, n - 2)
        j = rng.randrange(i + 1, min(i + 5, n))
    if not 0 <= i < j < n:
        raise ItemError("the two points must be distinct and in order")
    rate = (ys[j] - ys[i]) / (xs[j] - xs[i])
    if rate == 0:
        raise ItemError("a rate of change of zero is not a grid-in answer")
    if rate.denominator > 4 or abs(rate) > 40:
        raise ItemError("that rate is not a value this test would ask a student to enter")
    y0, y1 = _window(ys, d["res"], every=d["ylabel_every"])
    fig = chart_scatter(list(zip(xs, ys)), x0=0, x1=xs[-1] + 1, y0=y0, y1=y1,
                        xstep=d["xstep"], ystep=d["res"],
                        xlabel_every=d["xlabel_every"], ylabel_every=d["ylabel_every"],
                        xlabel=d["xlabel"], ylabel=d["ylabel"])
    ask = d["ask"].format(a=num_str(xs[i]), b=num_str(xs[j]))
    P = dict(kind="tvdata.rate_of_change_alt1", ys=[str(v) for v in ys], i=i, j=j)
    return Item("tvdata.rate_of_change_alt1", "reading a scatterplot", "hard", seed,
                f"{d['intro']} {ask}", "spr", E(rate), E(rate).gridin(),
                f"The two points are {num_str(abs(ys[j] - ys[i]))} apart on the "
                f"vertical axis over {plural(int(xs[j] - xs[i]), d['unit'], d.get('units'))}.",
                figure=fig, params=P,
                spr_mistakes=gridin_mistakes(E(rate), [
                    Mis("reported the total vertical change without dividing by elapsed time",
                        E(ys[j] - ys[i])),
                    Mis("counted both endpoints as elapsed intervals",
                        E((ys[j] - ys[i]) / (xs[j] - xs[i] + 1))),
                    Mis("reversed rise and run when calculating the rate",
                        E((xs[j] - xs[i]) / (ys[j] - ys[i]))),
                    Mis("ignored the direction of the vertical change", E(abs(rate))),
                ]))
