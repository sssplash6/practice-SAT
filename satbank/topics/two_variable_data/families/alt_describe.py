"""New wording for the sentence-valued templates (math wave m1, item A).

Siblings of `association`, `interpret_slope` and `graph_statement` in
`describe.py`. The four printed sentences keep the parents' exact forms, which
is what lets `audit.py` and `option_check.py` decide each one from its text;
what changes is the situation, the person and the sentence the stem is built
from. The bodies are copies reading their own context lists, so the parents
make exactly the items they always made.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import chart_scatter, chart_series
from ..common import bow, count_word, fit_scatter, num_str, pick, q, regression, wiggle
from .describe import _window, statement_why

__all__ = ["association_alt1", "interpret_slope_alt1", "graph_statement_alt1",
           "model_type_alt1"]


# ------------------------------------------------------------- the direction

ASSOC_ALT = [
    dict(intro="A health researcher recorded the time, in hours, that each of {n} adults "
               "spent exercising each week and each adult's resting heart rate, in beats "
               "per minute. A line of best fit for the data is also shown.",
         ask="Which of the following best describes the relationship between the {X} and "
             "the {Y} for these adults?",
         x="weekly exercise time", y="resting heart rate",
         title="Exercise and Resting Heart Rate", xlabel="Exercise per week (hours)",
         ylabel="Resting heart rate (beats per minute)",
         x0=0, x1=12, xa=1, xb=11, xstep=1, xlabel_every=2, ystep=2, ylabel_every=2,
         res=1, mnum=(-20, -10), mden=10, ymid=(66, 72)),
    dict(intro="For a school project, a student gave each of {n} bean plants a different "
               "amount of fertilizer, in grams, and measured the height of each plant, in "
               "centimeters, four weeks later. A line of best fit is also shown.",
         ask="Which of the following statements best describes the association between "
             "the {X} and the {Y} for these bean plants?",
         x="amount of fertilizer", y="height of the plant",
         title="Fertilizer and Plant Height", xlabel="Fertilizer (grams)",
         ylabel="Height (centimeters)",
         x0=0, x1=12, xa=1, xb=11, xstep=1, xlabel_every=2, ystep=2, ylabel_every=2,
         res=1, mnum=(10, 25), mden=10, ymid=(20, 30)),
    dict(intro="Each dot in the scatterplot represents one of {n} coffee shops in a city. "
               "It shows the price, in dollars, of a medium coffee at the shop and the "
               "number of medium coffees the shop sells on a typical day. A line of best "
               "fit is also shown.",
         ask="Which of the following best describes the association between the {X} and "
             "the {Y} at these coffee shops?",
         x="price of a medium coffee", y="number of coffees sold",
         title="Price and Daily Sales", xlabel="Price (dollars)",
         ylabel="Medium coffees sold per day",
         x0=2, x1=6, xa=Q(5, 2), xb=Q(11, 2), xstep=Q(1, 2), xlabel_every=2, ystep=20,
         ylabel_every=2, res=8, mnum=(-60, -30), mden=1, ymid=(150, 200)),
    dict(intro="An airline compared the distance, in miles, of {n} of its flights with the "
               "price, in dollars, of a one-way ticket for each flight. A line of best fit "
               "for the data is also shown.",
         ask="Based on the scatterplot, which statement best describes the association "
             "between the {X} and the {Y} for these flights?",
         x="flight distance", y="ticket price",
         title="Flight Distance and Ticket Price", xlabel="Distance (miles)",
         ylabel="Ticket price (dollars)",
         x0=0, x1=2_200, xa=300, xb=2_100, xstep=200, xlabel_every=2, ystep=20,
         ylabel_every=2, res=10, mnum=(8, 15), mden=100, ymid=(200, 260)),
    dict(intro="In an experiment, a student placed {n} cups of water at different "
               "distances, in centimeters, from a heat lamp and measured the temperature "
               "of the water in each cup, in degrees Celsius (°C), after one hour. A line "
               "of best fit is also shown.",
         ask="Which of the following statements best describes the relationship between "
             "the {X} and the {Y}?",
         x="distance from the lamp", y="water temperature",
         title="Distance from a Heat Lamp", xlabel="Distance from lamp (centimeters)",
         ylabel="Water temperature (°C)",
         x0=0, x1=110, xa=10, xb=100, xstep=10, xlabel_every=2, ystep=2, ylabel_every=2,
         res=1, mnum=(-15, -8), mden=100, ymid=(30, 36)),
    dict(intro="For a statistics project, {n} students reported the number of hours they "
               "slept the night before a quiz and the score each of them earned on the "
               "quiz. A line of best fit for the data is also shown.",
         ask="Which statement best describes the association between the {X} and the {Y} "
             "for these students?",
         x="number of hours of sleep", y="quiz score",
         title="Sleep and Quiz Scores", xlabel="Sleep (hours)", ylabel="Quiz score",
         x0=3, x1=11, xa=4, xb=10, xstep=1, xlabel_every=1, ystep=5, ylabel_every=2,
         res=2, mnum=(20, 50), mden=10, ymid=(72, 80)),
    dict(intro="An engineer tested {n} concrete samples that had cured for different "
               "numbers of days. For each sample, the scatterplot shows the curing time, "
               "in days, and the strength of the sample, in megapascals, along with a line "
               "of best fit.",
         ask="Which of the following best describes the association between the {X} and "
             "the {Y} of these concrete samples?",
         x="curing time", y="strength",
         title="Curing Time and Strength of Concrete", xlabel="Curing time (days)",
         ylabel="Strength (megapascals)",
         x0=0, x1=30, xa=3, xb=27, xstep=5, xlabel_every=1, ystep=2, ylabel_every=2,
         res=1, mnum=(6, 12), mden=10, ymid=(25, 32)),
]


def association_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None, xs=None,
                     resid=None, n=None) -> Item:
    """Which sentence describes the direction of the relationship."""
    d = ASSOC_ALT[rng.randrange(len(ASSOC_ALT))] if ctx is None else ASSOC_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    if m == 0:
        raise ItemError("a flat line describes no association")
    xa, xb = q(d["xa"]), q(d["xb"])
    if xs is None:
        n = n or rng.randint(7, 11)
        xs = [xa + (xb - xa) * Q(i, n - 1) for i in range(n)]
    xs = [q(v) for v in xs]
    n = len(xs)
    if b is None:
        b = q(rng.randint(*d["ymid"])) - m * (xa + xb) / 2
    b = q(b)
    pts = fit_scatter(m, b, xs, resid if resid is not None else wiggle(rng, n, d["res"]))
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")

    X, Y = d["x"], d["y"]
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

    ys = [p[1] for p in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below zero is not one of these charts")
    y0, y1 = _window(ys, d["ystep"], every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=d["x0"], x1=d["x1"], y0=y0, y1=y1, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"], xlabel=d["xlabel"],
                        ylabel=d["ylabel"], title=d["title"], line=(m, b))
    P = dict(kind="tvdata.association_alt1", m=str(m), b=str(b), x=X, y=Y,
             xs=[str(v) for v in xs], ys=[str(v) for v in ys], texts=list(choices))
    stem = f"{d['intro'].format(n=count_word(n))} {d['ask'].format(X=X, Y=Y)}"
    return Item("tvdata.association_alt1", "describing an association", "easy", seed,
                stem, "mcq", E(0), letter,
                f"The line of best fit {'falls' if m < 0 else 'rises'} from left to "
                f"right.", choices, reasons, list(choices), figure=fig, params=P)


# -------------------------------------------------- what the slope stands for

# The sentences keep the parent's form, "Each year between ... was v unit.", with
# a one-word unit. The equation always prints as "y = mx − b".
INTERP_ALT = [
    dict(intro="Every 10 years from {y0} to {y1}, a researcher recorded the average price, "
               "in dollars, of a gallon of gasoline in a certain state. The scatterplot "
               "shows the data, where x is the number of years since {y0}, along with a "
               "line of best fit whose equation is {eq}.",
         ask="What does the line of best fit predict about the increase in the price of a "
             "gallon of gasoline over the {span}-year period?",
         quantity="the price of a gallon of gasoline", unit="dollars",
         title="Price of Gasoline", xlabel="Years since {y0}",
         ylabel="Price per gallon (dollars)",
         xstep=10, xlabel_every=1, ystep=Q(1, 2), ylabel_every=1, res=Q(1, 4),
         mnum=(30, 50), mden=1_000, bnum=(-400, -150), bden=1_000, places=3),
    dict(intro="The price of mailing a letter with a first-class stamp was recorded every "
               "10 years between {y0} and {y1}. In the scatterplot of these prices, x is "
               "the number of years since {y0}, and the line of best fit shown has the "
               "equation {eq}.",
         ask="According to the line of best fit, which of the following describes the "
             "increase in the price of a first-class stamp over the {span}-year period?",
         quantity="the price of a first-class stamp", unit="dollars",
         title="Price of a First-Class Stamp", xlabel="Years since {y0}",
         ylabel="Price (dollars)",
         xstep=10, xlabel_every=1, ystep=Q(1, 10), ylabel_every=1, res=Q(1, 50),
         mnum=(6, 9), mden=1_000, bnum=(-80, -30), bden=1_000, places=3),
    dict(intro="Scientists measured the sea level at a coastal city every 10 years from "
               "{y0} to {y1}, in inches above a fixed reference mark. A line of best fit "
               "for the measurements is shown, and its equation is {eq}, where x is the "
               "number of years since {y0}.",
         ask="Which of the following best describes what the line of best fit predicts "
             "about the rise in sea level over the {span}-year period?",
         quantity="sea level", unit="inches",
         title="Sea Level at a Coastal City", xlabel="Years since {y0}",
         ylabel="Sea level (inches)",
         xstep=10, xlabel_every=1, ystep=1, ylabel_every=1, res=Q(1, 4),
         mnum=(80, 140), mden=1_000, bnum=(-900, -400), bden=1_000, places=3),
    dict(intro="A labor report gives the average hourly wage, in dollars, of factory "
               "workers in one state every 10 years between {y0} and {y1}. When x is the "
               "number of years since {y0}, the line of best fit for the data has the "
               "equation {eq}.",
         ask="What does the line of best fit predict about the increase in the average "
             "hourly wage over the {span}-year period?",
         quantity="the average hourly wage", unit="dollars",
         title="Average Hourly Wage of Factory Workers", xlabel="Years since {y0}",
         ylabel="Average hourly wage (dollars)",
         xstep=10, xlabel_every=1, ystep=2, ylabel_every=1, res=Q(1, 2),
         mnum=(250, 400), mden=1_000, bnum=(-3_000, -1_200), bden=1_000, places=3),
    dict(intro="A forester measured the height, in feet, of a redwood tree every 10 years "
               "from {y0} to {y1}. A line of best fit for the measurements is shown in "
               "the scatterplot, and its equation is {eq}, where x is the number of years "
               "since {y0}.",
         ask="What does the line of best fit predict about the growth of the tree over "
             "the {span}-year period?",
         quantity="the tree's height", unit="feet",
         title="Height of a Redwood Tree", xlabel="Years since {y0}",
         ylabel="Height (feet)",
         xstep=10, xlabel_every=1, ystep=10, ylabel_every=1, res=2,
         mnum=(1_200, 1_900), mden=1_000, bnum=(-9_000, -4_000), bden=1_000, places=3),
    dict(intro="For a history project, a student looked up the average price, in dollars, "
               "of a theater ticket every 10 years between {y0} and {y1}. The student "
               "plotted the prices against x, the number of years since {y0}, and found "
               "that a line of best fit for the data has the equation {eq}.",
         ask="What does the line of best fit predict about the increase in the average "
             "theater ticket price over the {span}-year period?",
         quantity="the average theater ticket price", unit="dollars",
         title="Average Theater Ticket Price", xlabel="Years since {y0}",
         ylabel="Average ticket price (dollars)",
         xstep=10, xlabel_every=1, ystep=10, ylabel_every=1, res=2,
         mnum=(800, 1_400), mden=1_000, bnum=(-9_000, -4_000), bden=1_000, places=3),
    dict(intro="A school district reported the average price, in dollars, of a school "
               "lunch every 10 years between {y0} and {y1}. With x as the number of years "
               "since {y0}, the line of best fit shown in the scatterplot has the equation "
               "{eq}.",
         ask="According to the line of best fit, which of the following is true about the "
             "increase in the price of a school lunch over the {span}-year period?",
         quantity="the price of a school lunch", unit="dollars",
         title="Price of a School Lunch", xlabel="Years since {y0}",
         ylabel="Price (dollars)",
         xstep=10, xlabel_every=1, ystep=Q(1, 2), ylabel_every=1, res=Q(1, 10),
         mnum=(30, 45), mden=1_000, bnum=(-300, -120), bden=1_000, places=3),
]


def interpret_slope_alt1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                         span=None, y0=None, n=None, wrongs=None) -> Item:
    """The equation is printed; which sentence says what its slope means."""
    d = INTERP_ALT[rng.randrange(len(INTERP_ALT))] if ctx is None else INTERP_ALT[ctx]
    m = q(m) if m is not None else Q(rng.randint(*d["mnum"]), d["mden"])
    b = q(b) if b is not None else Q(rng.randint(*d["bnum"]), d["bden"])
    if m <= 0 or b >= 0:
        raise ItemError("this stem describes a rising line that starts below the axis")
    span = int(span if span is not None else rng.choice((40, 50, 60, 70, 80)))
    y0 = int(y0 if y0 is not None else rng.randrange(1_930, 1_970, 10))
    y1 = y0 + span
    if y1 > 2_020:
        raise ItemError("the data cannot run past the present")
    step = int(d["xstep"])
    xs = [Q(k) for k in range(0, span + 1, step)]
    n = len(xs)
    if n < 5:
        raise ItemError("too few readings to draw")
    pts = fit_scatter(m, b, xs, bow(xs, -b * Q(3, 2)))
    if regression(pts) != (m, b):
        raise ItemError("the drawn points do not have the drawn line as their best fit")

    p = d["places"]
    per_year = num_str(m, p).rstrip("0").rstrip(".")
    per_ten = num_str(10 * m, p).rstrip("0").rstrip(".")
    intercept = num_str(-b, 2)
    intercept_full = num_str(-b, p).rstrip("0").rstrip(".")
    Qy, U = d["quantity"], d["unit"]

    def each(v):
        return f"Each year between {y0} and {y1}, the average increase in {Qy} was {v} {U}."

    def decade(v):
        return (f"Every 10 years between {y0} and {y1}, the average increase in {Qy} "
                f"was {v} {U}.")

    key = each(per_year)
    pool = {
        "intercept_as_rate": ("read the y-intercept as the yearly rate",
                              each(intercept)),
        "per_decade_slope": ("read the slope as a change per 10 years rather than per "
                             "year", decade(per_year)),
        "per_decade_intercept": ("read the y-intercept as a change per 10 years",
                                 decade(intercept_full)),
        "slope_times_ten": ("multiplied the slope by 10 but kept the yearly wording",
                            each(per_ten)),
        "intercept_decade_rounded": ("read the y-intercept as a change per 10 years, "
                                     "rounded", decade(intercept)),
    }
    order = ["intercept_as_rate", "per_decade_slope", "per_decade_intercept",
             "slope_times_ten", "intercept_decade_rounded"]
    mistakes = pick(pool, order, wrongs)
    choices, reasons, letter = assemble_text(key, mistakes, rng)
    if len(set(choices)) != 4:
        raise ItemError("two of the four sentences read the same")

    ys = [pt[1] for pt in pts]
    if min(ys) <= 0:
        raise ItemError("a reading below the axis is not one of these charts")
    ylo, yhi = _window(ys, d["ystep"], every=d["ylabel_every"])
    fig = chart_scatter(pts, x0=0, x1=span + 10, y0=ylo, y1=yhi, xstep=d["xstep"],
                        ystep=d["ystep"], xlabel_every=d["xlabel_every"],
                        ylabel_every=d["ylabel_every"],
                        xlabel=d["xlabel"].format(y0=y0), ylabel=d["ylabel"],
                        title=d["title"], line=(m, b))
    eq = f"y = {num_str(m, p).rstrip('0').rstrip('.')}x − {intercept_full}"
    P = dict(kind="tvdata.interpret_slope_alt1", m=str(m), b=str(b), y0=y0, y1=y1,
             quantity=Qy, unit=U, texts=list(choices))
    stem = (f"{d['intro'].format(y0=y0, y1=y1, eq=eq)} "
            f"{d['ask'].format(span=span)}")
    return Item("tvdata.interpret_slope_alt1", "interpreting a model", "hard", seed, stem,
                "mcq", E(0), letter,
                f"The slope is the change in {Qy} for each one-year increase in x.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------------- reading a piecewise graph

# speeds are whole numbers from v, times vmul; the four statements keep the
# parent's wording, so only the person, the activity and the stem change
RUN_ALT = [
    dict(name="Priya", past="paddled", noun="trip",
         intro="Priya paddled a kayak across a lake for {total} minutes. The graph shows "
               "her speed, in miles per hour, during the trip.",
         ask="Based on the graph, which of the following statements about {name}'s {noun} "
             "is NOT true?",
         title="Priya's Kayaking Speed", ylabel="Speed (miles per hour)",
         v=(1, 6), vmul=1, ystep=1, ylabel_every=1),
    dict(name="Kenji", past="rowed", noun="workout",
         intro="On a rowing machine, Kenji rowed for {total} minutes. His speed, in "
               "kilometers per hour, during the workout is shown in the graph.",
         ask="According to the graph, which statement about {name}'s {noun} is NOT true?",
         title="Kenji's Rowing Speed", ylabel="Speed (kilometers per hour)",
         v=(2, 7), vmul=2, ystep=2, ylabel_every=1),
    dict(name="Amara", past="skated", noun="session",
         intro="The graph shows how Amara's speed, in miles per hour, changed during a "
               "{total}-minute session at an ice rink.",
         ask="Which of the following statements about {name}'s {noun} is NOT supported by "
             "the graph?",
         title="Amara's Skating Speed", ylabel="Speed (miles per hour)",
         v=(1, 6), vmul=2, ystep=2, ylabel_every=1),
    dict(name="Luis", past="drove", noun="drive",
         intro="Luis drove a delivery van from a warehouse to a store, a trip that took "
               "{total} minutes. The graph shows the van's speed, in miles per hour, "
               "during the trip.",
         ask="According to the graph, which of the following statements about {name}'s "
             "{noun} is NOT true?",
         title="Speed of Luis's Delivery Van", ylabel="Speed (miles per hour)",
         v=(2, 9), vmul=5, ystep=5, ylabel_every=2),
    dict(name="Elena", past="rode", noun="ride",
         intro="Elena rode her horse along a trail for {total} minutes, and the graph "
               "shows her speed, in miles per hour, during the ride.",
         ask="Which of the following statements about {name}'s {noun} is NOT true, "
             "according to the graph?",
         title="Elena's Trail Ride", ylabel="Speed (miles per hour)",
         v=(2, 6), vmul=2, ystep=2, ylabel_every=1),
    dict(name="Jordan", past="walked", noun="walk",
         intro="For a health class, Jordan wore a fitness tracker during a {total}-minute "
               "walk. The graph shows Jordan's walking speed, in miles per hour.",
         ask="According to the graph, which of the following statements about {name}'s "
             "{noun} is NOT true?",
         title="Jordan's Walking Speed", ylabel="Speed (miles per hour)",
         v=(2, 9), vmul=Q(1, 2), ystep=Q(1, 2), ylabel_every=2),
    dict(name="Noor", past="rode", noun="trip",
         intro="Noor rode an electric scooter to school. The trip took {total} minutes, "
               "and the graph shows the scooter's speed, in kilometers per hour, during "
               "the trip.",
         ask="Which of the following statements about {name}'s {noun} to school is NOT "
             "true, according to the graph?",
         title="Noor's Scooter Speed", ylabel="Speed (kilometers per hour)",
         v=(2, 9), vmul=2, ystep=2, ylabel_every=2),
]


def graph_statement_alt1(rng: random.Random, seed: int, *, ctx=None, pts=None) -> Item:
    """A speed-versus-time graph, and the one sentence about it that is false."""
    d = RUN_ALT[rng.randrange(len(RUN_ALT))] if ctx is None else RUN_ALT[ctx]
    if pts is None:
        total = rng.choice((30, 30, 40))
        cuts = sorted(rng.sample(range(5, total, 5), 4))
        speeds = [0] + [rng.randint(*d["v"]) * q(d["vmul"]) for _ in range(4)] + [0]
        pts = list(zip([0] + cuts + [total], speeds))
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
    name = d["name"]

    facts = [
        (f"{name} {d['past']} at a constant speed for "
         f"{count_word(int(flat_len))} minutes.", True),
        (f"{name}'s speed was increasing for a longer period of time than it was "
         f"decreasing.", up > down),
        (f"{name}'s speed decreased at a constant rate during the last "
         f"{count_word(int(tail))} minutes.", last[3] < last[2]),
        (f"{name}'s speed reached its maximum during the last "
         f"{count_word(int(late))} minutes.", t_top >= ts[-3]),
    ]
    false = [i for i, (_, ok) in enumerate(facts) if not ok]
    if len(false) != 1:
        raise ItemError("exactly one of the four statements has to be false")
    k = false[0]
    key = facts[k][0]
    why = statement_why(ts, vs, segs, flat, up, down, t_top, late)
    wrong = [Mis(why[i], t) for i, (t, _) in enumerate(facts) if i != k]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    ylo, yhi = _window(vs + [0], d["ystep"], every=d["ylabel_every"])
    fig = chart_series(pts, x0=0, x1=total, y0=ylo, y1=yhi, xstep=5,
                       ystep=d["ystep"], xlabel_every=1,
                       ylabel_every=d["ylabel_every"], xlabel="Time (minutes)",
                       ylabel=d["ylabel"], title=d["title"])
    P = dict(kind="tvdata.graph_statement_alt1", pts=[[str(t), str(v)] for t, v in pts],
             name=name, texts=list(choices))
    stem = (f"{d['intro'].format(total=count_word(int(total)))} "
            f"{d['ask'].format(name=name, noun=d['noun'])}")
    return Item("tvdata.graph_statement_alt1", "reading a graph", "easy", seed, stem,
                "mcq", E(0), letter,
                f"The speed rises for {num_str(up)} minutes and falls for "
                f"{num_str(down)} minutes.",
                choices, reasons, list(choices), figure=fig, params=P)


# ---------------------------------------------------- which shape of model
#
# A sibling of `model_type`, added for the Bluebook practice tests (item C2),
# whose options name the function in two words ("Decreasing linear") and print
# in alphabetical order. The four shapes and their named wrong answers are the
# parent's.

MODEL_ALT = [
    dict(text="An airplane descends from an altitude of {a} feet to {b} feet at a "
              "constant rate of {r} feet per minute. What type of function best models "
              "the relationship between the descending airplane's altitude and time?",
         shape="linear_down", a=(8_000, 12_000, 500), b=(3_000, 6_000, 500),
         r=(300, 600, 50)),
    dict(text="A swimming pool that holds {a} gallons is being filled with water at a "
              "constant rate of {r} gallons per minute. What type of function best models "
              "the relationship between the amount of water in the pool and time?",
         shape="linear_up", a=(15_000, 30_000, 1_000), b=(0, 0, 1), r=(20, 60, 5)),
    dict(text="The population of a small town decreases by {r}% each year. What type of "
              "function best models the relationship between the town's population and "
              "time?", shape="exp_decay", a=(0, 0, 1), b=(0, 0, 1), r=(2, 9, 1)),
    dict(text="The number of views of an online video doubles every {r} days. What type "
              "of function best models the relationship between the number of views and "
              "time?", shape="exp_growth", a=(0, 0, 1), b=(0, 0, 1), r=(2, 7, 1)),
    dict(text="A hiker climbs a mountain trail, gaining {r} feet of elevation each hour. "
              "What type of function best models the relationship between the hiker's "
              "elevation and the time spent hiking?",
         shape="linear_up", a=(0, 0, 1), b=(0, 0, 1), r=(400, 1_200, 100)),
    dict(text="A block of ice in a warm room melts, losing {r} grams of mass each minute. "
              "What type of function best models the relationship between the mass of the "
              "block and time?", shape="linear_down", a=(0, 0, 1), b=(0, 0, 1),
         r=(5, 40, 5)),
    dict(text="The amount of a medicine in a patient's bloodstream decreases by half "
              "every {r} hours. What type of function best models the relationship "
              "between the amount of medicine in the bloodstream and time?",
         shape="exp_decay", a=(0, 0, 1), b=(0, 0, 1), r=(3, 8, 1)),
    dict(text="An investment of ${a} earns {r}% interest compounded each year, and no "
              "money is added or withdrawn. What type of function best models the "
              "relationship between the value of the investment and time?",
         shape="exp_growth", a=(500, 5_000, 500), b=(0, 0, 1), r=(2, 8, 1)),
]

SHAPE_WORDS = {"linear_up": "Increasing linear", "linear_down": "Decreasing linear",
               "exp_growth": "Increasing exponential", "exp_decay": "Decreasing exponential"}


def _shape_why(key: str, wrong: str) -> str:
    """Name the slip from the keyed shape to this wrong one.

    The reason depends on both the keyed shape and the wrong one, as in the
    parent's `shape_why`.
    """
    linear = key.startswith("linear")
    rising = key.endswith(("up", "growth"))
    same_kind = linear == wrong.startswith("linear")
    same_way = rising == wrong.endswith(("up", "growth"))
    kind = ("read a change by a fixed amount each time period as a change by a fixed "
            "percentage" if linear else
            "read a change by a fixed percentage each time period as a change by a "
            "fixed amount")
    way = "read a decreasing quantity as increasing" if not rising else \
        "read an increasing quantity as decreasing"
    if same_way:
        return kind
    if same_kind:
        return way
    return f"{kind}, and {way.replace('read ', 'took ', 1)}"


def model_type_alt1(rng: random.Random, seed: int, *, scene=None, a=None, b=None,
                    r=None) -> Item:
    """Constant amount or constant percentage, growing or falling."""
    d = MODEL_ALT[rng.randrange(len(MODEL_ALT))] if scene is None else MODEL_ALT[scene]
    a = int(a if a is not None else rng.randrange(d["a"][0], d["a"][1] + 1, d["a"][2]))
    b = int(b if b is not None else rng.randrange(d["b"][0], d["b"][1] + 1, d["b"][2]))
    r = int(r if r is not None else rng.randrange(d["r"][0], d["r"][1] + 1, d["r"][2]))
    if d["shape"] == "linear_down" and "{b}" in d["text"] and b >= a:
        raise ItemError("a descent has to end lower than it starts")
    key = SHAPE_WORDS[d["shape"]]
    wrong = [Mis(_shape_why(d["shape"], s), SHAPE_WORDS[s])
             for s in SHAPE_WORDS if s != d["shape"]]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    # the source prints the four in alphabetical order
    order = sorted(range(4), key=lambda i: choices[i])
    keyed = order.index("ABCD".index(letter))
    choices, reasons, letter = ([choices[i] for i in order], [reasons[i] for i in order],
                                "ABCD"[keyed])
    P = dict(kind="tvdata.model_type_alt1", shape=d["shape"], texts=list(choices))
    fixed = d["shape"].startswith("linear")
    return Item("tvdata.model_type_alt1", "choosing a model", "medium", seed,
                d["text"].format(a=num_str(a), b=num_str(b), r=num_str(r)), "mcq", E(0),
                letter,
                f"The quantity changes by a fixed "
                f"{'amount' if fixed else 'percentage'} in equal intervals of time, and "
                f"it {'rises' if d['shape'].endswith(('up', 'growth')) else 'falls'}.",
                choices, reasons, list(choices), params=P)
