"""New wordings for ten templates whose stems all opened the same way (wave m2, F).

Each sibling keeps its parent's mathematics, its named wrong answers and its
difficulty; only the situations and the sentences change, and every situation
here is new to the family. Nothing here is called by an original template and
nothing here edits a pool or a helper an original template uses: the helpers
imported from `bb.py` and `solve.py` are pure functions, called, never changed.

  le2.coef_gap_mcq_alt1               how much more one item is worth (medium)
  le2.coefficient_gridin_alt1         a price read off an equation, typed in (easy)
  le2.graph_budget_equation_alt1      the equation behind a budget line (medium)
  le2.graph_unit_mass_alt1            the amount of one item, off a total line (hard)
  le2.interpret_constant_alt1_alt1    what a whole term means (easy)
  le2.interpret_excess_alt1           what k means in y - ax = k (easy)
  le2.model_rates_alt1                two rates and a total (easy)
  le2.rate_plus_fixed_alt1            a rate times a count plus a fixed amount (easy)
  le2.substitute_alt1_alt1            a grid-in substitution (easy)
  le2.table_context_standard_alt1     a situation table to mu - v = -b (medium)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import gcd

from ....item import Item, ItemError, Mis, gridin_mistakes
from ....plot import _ticks, chart_series, line_graph
from ..common import (MINUS, _hands_the_key_over, choose, coef_text, dec, ex,
                      lin_text, numtext, q, sig,
                      std_text, text_item)
from .bb import _r, _span
from .solve import _named

__all__ = ["coef_gap_mcq_alt1", "coefficient_gridin_alt1", "graph_budget_equation_alt1",
           "graph_unit_mass_alt1", "interpret_constant_alt1_alt1", "interpret_excess_alt1",
           "model_rates_alt1", "rate_plus_fixed_alt1", "substitute_alt1_alt1",
           "table_context_standard_alt1"]


def _guarded(item: Item) -> Item:
    """Refuse a draw whose four printed options give the key away by their looks
    (the gate's structure check), which `text_item` can only avoid when the pool
    holds a trio that does not."""
    if _hands_the_key_over(item.choices, item.answer):
        raise ItemError("the printed options would hand the key over")
    return item


# ================================================== le2.coef_gap_mcq_alt1

GAP_ALT = [
    dict(v=("s", "g"), a=(6, 15), b=(8, 60), n=(20, 150),
         stem="For a community theater's spring show, ticket sales totaled ${c}. The "
              "equation {eq} represents this situation, where s is the number of student "
              "tickets sold and g is the number of general admission tickets sold. How "
              "many more dollars does a general admission ticket cost than a student "
              "ticket?",
         big="a general admission ticket", small="a student ticket", unit="dollars",
         bigs="general admission tickets", smalls="student tickets"),
    dict(v=("m", "n"), a=(10, 50), b=(12, 400), n=(2, 12),
         stem="In a physics lab, a student hangs m small brass weights and n large brass "
              "weights from a spring. The weights have a combined mass of {c} grams, and "
              "the equation {eq} represents this situation. How many more grams is the "
              "mass of a large weight than the mass of a small weight?",
         big="a large weight", small="a small weight", unit="grams",
         bigs="large weights", smalls="small weights"),
    dict(v=("w", "c"), a=(40, 70), b=(45, 210), n=(10, 60),
         stem="The equation {eq} models a farm's harvest of {c} bushels, where w is the "
              "number of acres planted with wheat and c is the number of acres planted "
              "with corn. According to the model, how many more bushels per acre does the "
              "corn yield than the wheat?",
         big="an acre of corn", small="an acre of wheat", unit="bushels",
         bigs="acres of corn", smalls="acres of wheat"),
    dict(v=("v", "r"), a=(20, 50), b=(25, 200), n=(2, 10),
         stem="A dietitian's lunch menu includes v servings of vegetables and r servings "
              "of rice, which together have {c} calories. If the equation {eq} "
              "represents this situation, how many more calories does a serving of rice "
              "have than a serving of vegetables?",
         big="a serving of rice", small="a serving of vegetables", unit="calories",
         bigs="servings of rice", smalls="servings of vegetables"),
    dict(v=("L", "H"), a=(6, 15), b=(35, 100), n=(4, 30),
         stem="The lights in a school hallway are LED bulbs and halogen bulbs. When all "
              "of them are on, the L LED bulbs and the H halogen bulbs use {c} watts, as "
              "given by the equation {eq}. How many more watts does a halogen bulb use "
              "than an LED bulb?",
         big="a halogen bulb", small="an LED bulb", unit="watts",
         bigs="halogen bulbs", smalls="LED bulbs"),
    dict(v=("c", "t"), a=(15, 40), b=(18, 160), n=(5, 40),
         stem="On one crossing, a ferry collected ${c} in fares for c cars and t trucks. "
              "The equation {eq} represents this situation. How many more dollars is the "
              "fare for a truck than the fare for a car?",
         big="the fare for a truck", small="the fare for a car", unit="dollars",
         bigs="trucks", smalls="cars"),
    dict(v=("p", "k"), a=(3, 9), b=(4, 36), n=(10, 60),
         stem="A school bought p packs of pencils and k packs of markers for its art "
              "room and spent a total of ${c}. The equation {eq} represents this "
              "purchase. How many more dollars does a pack of markers cost than a pack "
              "of pencils?",
         big="a pack of markers", small="a pack of pencils", unit="dollars",
         bigs="packs of markers", smalls="packs of pencils"),
]


def _gap_second(rng, A: Q, lo: int, hi: int) -> tuple[Q, str]:
    """The dearer amount, drawn so that the key lands below, among or above the
    wrong answers the parent's misconceptions (and two more) produce.

    Where B sits against A decides which named mistakes fall under the key:
    the smaller amount A lies below B - A once B is more than twice A, the
    average of the two once B is more than three times A, and their ratio once
    B is a whole multiple of A no larger than A itself. The case is drawn from
    those this context's range allows.
    """
    a = int(A)
    cases = {
        "low": [b for b in range(max(lo, a + 1), min(hi, 2 * a - 1) + 1)],
        "mid": [b for b in range(max(lo, 2 * a + 1), min(hi, 3 * a - 1) + 1)],
        "high": [b for b in range(max(lo, 3 * a + 1), hi + 1)
                 if (a + b) % 2 == 0 and b % a != 0],
        "multiple": [k * a for k in range(4, a) if lo <= k * a <= hi
                     and (a * (k + 1)) % 2 == 0],
    }
    live = [k for k, v in cases.items() if v]
    if not live:
        raise ItemError("no dearer amount fits this context's range")
    case = rng.choice(live)
    return q(rng.choice(cases[case])), case


def coef_gap_mcq_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                      wrongs=None) -> Item:
    """How much more the second item is worth than the first, read off the equation."""
    i = rng.randrange(len(GAP_ALT)) if ctx is None else ctx
    d = GAP_ALT[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    if b is not None:
        B, case = q(b), None
    else:
        B, case = _gap_second(rng, A, *d["b"])
    if A >= B:
        raise ItemError("the second item is the one worth more")
    C = q(c) if c is not None else A * _span(rng, d["n"]) + B * _span(rng, d["n"])
    u, v = d["v"]
    eq = std_text(A, B, C, u, v)
    stem = d["stem"].format(c=numtext(C), eq=eq)
    key = B - A
    pool = {"rest": Mis("took both per-item amounts off the total", ex(C - A - B)),
            "big": Mis(f"gave the amount for {d['big']}, not how much more it is",
                       ex(B)),
            "small": Mis(f"gave the amount for {d['small']}", ex(A)),
            "sum": Mis("added the two per-item amounts instead of subtracting",
                       ex(A + B)),
            "avg": Mis("averaged the two per-item amounts instead of subtracting",
                       ex((A + B) / 2)),
            "ratio": Mis("divided the two per-item amounts, which says how many times "
                         "as much, not how many more", ex(B / A))}
    if wrongs:
        order = list(wrongs)
    elif case == "low":
        order = rng.sample(["rest", "big", "small", "sum"], 3)
    elif case == "mid":
        order = ["small"] + rng.sample(["rest", "big", "sum"], 2)
    elif case == "high":
        order = ["small", "avg", rng.choice(["rest", "big", "sum"])]
    else:
        order = ["ratio", "small", "avg"]
    mistakes = [pool[k] for k in order if k in pool]
    mistakes = [m for m in mistakes if float(m.value) > 0 and m.value != ex(key)
                and q(m.value).denominator == 1]
    if len({m.value for m in mistakes}) < 3:
        raise ItemError("too few distinct wrong answers")
    unit = d["unit"][:-1] if key == 1 else d["unit"]
    why = (f"{u} counts {d['smalls']} and {v} counts {d['bigs']}, so {numtext(A)} and "
           f"{numtext(B)} are the amounts for one of each; the difference is "
           f"{numtext(key)} {unit}.")
    P = {"kind": "le2_coef_gap_alt1", "ctx": i, "a": _r(A), "b": _r(B), "c": _r(C)}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True,
                                             fillers="shift",
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.coef_gap_mcq_alt1", "reading a coefficient", "medium", seed, stem,
                "mcq", ex(key), letter, why, choices, reasons, latex, params=P)


# ================================================== le2.coefficient_gridin_alt1

GRID_COEF_ALT = [
    dict(which="x", lo=300, hi=699, gap=60, n=(10, 90), free=True,
         stem="A farmers market stand sells pints of strawberries and jars of honey. On "
              "Saturday the stand took in {c} dollars from these two items. The equation "
              "{eq} represents this situation, where x is the number of pints of "
              "strawberries sold and y is the number of jars of honey sold. According to "
              "the equation, what is the price, in dollars, of one pint of strawberries?"),
    dict(which="x", lo=499, hi=1299, gap=100, n=(5, 60), free=True,
         stem="The equation {eq} gives the total amount of money, in dollars, that a "
              "bike shop collected last week for selling x tire tubes and y water "
              "bottles. Based on the equation, how much does the shop charge, in "
              "dollars, for each tire tube?"),
    dict(which="y", lo=150, hi=2499, gap=200, n=(10, 120),
         stem="At a museum gift shop, the sales of postcards and posters came to {c} "
              "dollars last month. If x represents the number of postcards sold and y "
              "represents the number of posters sold, the equation {eq} models these "
              "sales. What is the price, in dollars, of one poster, according to the "
              "equation?"),
    dict(which="y", lo=75, hi=299, gap=40, n=(30, 250), free=True,
         stem="Yesterday a school cafeteria sold x cartons of milk and y bottles of "
              "juice for a total of {c} dollars, as modeled by the equation {eq}. What "
              "is the price, in dollars, of one bottle of juice?"),
    dict(which="y", lo=600, hi=1999, gap=300, n=(15, 90),
         stem="Last weekend a car wash charged one price for a basic wash and a higher "
              "price for a deluxe wash, and it collected {c} dollars in all. The "
              "equation {eq}, where x is the number of basic washes and y is the number "
              "of deluxe washes, represents this situation. What is the price, in "
              "dollars, of a deluxe wash?"),
    dict(which="x", lo=225, hi=899, gap=80, n=(20, 140), free=True,
         stem="A bakery sold x croissants and y loaves of sourdough bread on Sunday and "
              "took in {c} dollars. According to the equation {eq}, which models these "
              "sales, what is the price, in dollars, of one croissant?"),
]


def coefficient_gridin_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                            c=None) -> Item:
    """The price of one item, which is the number multiplying its variable."""
    i = rng.randrange(len(GRID_COEF_ALT)) if ctx is None else ctx
    d = GRID_COEF_ALT[i]
    A = q(a) if a is not None else Q(rng.randint(d["lo"], d["hi"]), 100)
    B = q(b) if b is not None else Q(rng.randint(d["lo"], d["hi"]), 100)
    if a is None and b is None and not d.get("free") and A > B:
        A, B = B, A
    if abs(A - B) < Q(d["gap"], 100):
        raise ItemError("the two prices must be far enough apart to tell apart")
    if not d.get("free") and A >= B:
        raise ItemError("the cheaper item is the first one")
    C = q(c) if c is not None else A * _span(rng, d["n"]) + B * _span(rng, d["n"])
    eq = std_text(A, B, C, "x", "y", "dec", 2, 2)
    stem = d["stem"].format(c=numtext(C, "dec", 2), eq=eq)
    key = A if d["which"] == "x" else B
    other = B if d["which"] == "x" else A
    keyx = ex(key)
    if len(keyx.gridin()) > 6:
        raise ItemError("the price does not fit a grid-in")
    why = (f"Each item sold adds its own price to the total, so the number multiplying "
           f"{d['which']} in {eq} is the price of one of them: {dec(key, 2)} dollars.")
    P = {"kind": "le2_coef_gridin_alt1", "ctx": i, "which": d["which"], "a": _r(A),
         "b": _r(B), "c": _r(C)}
    return Item("le2.coefficient_gridin_alt1", "reading a coefficient", "easy", seed, stem,
                "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("gave the price of the other item", ex(other)),
                    Mis("added the two prices together", ex(A + B)),
                    Mis("found the difference between the two prices", ex(abs(A - B))),
                ]))


# ================================================== le2.graph_budget_equation_alt1

BUDGET_ALT = [
    dict(xl="Paperback books", yl="Magazines", xi=(10, 40, 2), yi=(20, 80, 4),
         price=(3, 20),
         stem="Priya will spend the whole balance of a gift card on paperback books, x, "
              "and magazines, y. The graph shows the combinations she can buy. Which "
              "equation could represent this relationship?"),
    dict(xl="Costumes", yl="Props", xi=(10, 40, 2), yi=(20, 90, 5), price=(4, 60),
         stem="A theater club is spending all of its budget on costumes and props. The "
              "graph shows the possible numbers of costumes, x, and props, y, that the "
              "club can buy. Which equation could represent the relationship between x "
              "and y?"),
    dict(xl="Trees", yl="Shrubs", xi=(20, 60, 4), yi=(40, 120, 5), price=(10, 150),
         stem="A city crew can use the money left in its budget to plant trees and "
              "shrubs. If x is the number of trees and y is the number of shrubs, the "
              "graph shows every combination the crew can afford using all of that "
              "money. Which equation could represent this relationship?"),
    dict(xl="Pounds of cashews", yl="Pounds of almonds", xi=(20, 80, 5), yi=(30, 100, 5),
         price=(4, 16),
         stem="Each point on the line shown represents a number of pounds of cashews, "
              "x, and a number of pounds of almonds, y, that a store can buy with a "
              "fixed amount of money. Which equation could represent the relationship "
              "between x and y?"),
    dict(xl="Bus rides", yl="Train rides", xi=(30, 90, 5), yi=(10, 50, 2), price=(2, 12),
         stem="For a commuter who loads a fixed amount of money onto a transit card, "
              "the graph shows the possible numbers of bus rides, x, and train rides, y, "
              "that use up the whole amount. Which equation could represent this "
              "relationship?"),
    dict(xl="Sketchbooks", yl="Sets of paints", xi=(20, 80, 4), yi=(10, 60, 2),
         price=(3, 30),
         stem="Using only the money from a school grant, an art teacher can buy "
              "sketchbooks, x, and sets of paints, y. The graph shows all of the "
              "combinations that use the whole grant. Which equation could represent "
              "this relationship?"),
    dict(xl="Calculators", yl="Textbooks", xi=(20, 80, 4), yi=(10, 40, 2), price=(10, 120),
         stem="With a grant, a math department can buy only calculators and textbooks. "
              "The graph models the numbers of calculators, x, and textbooks, y, that "
              "spend the entire grant. Which equation could represent this "
              "relationship?"),
]


def graph_budget_equation_alt1(rng: random.Random, seed: int, *, ctx=None, xi=None,
                               yi=None, total=None, wrongs=None) -> Item:
    """A budget line from (xi, 0) to (0, yi), and the equation px + qy = T behind it."""
    i = rng.randrange(len(BUDGET_ALT)) if ctx is None else ctx
    d = BUDGET_ALT[i]
    lo, hi = d["price"]
    if xi is None and yi is None and total is None:
        # prices first, then a budget both spend exactly, with both intercepts inside
        # the context's range (as in the parent, the options differ by far more than
        # a gridline, so the intercepts need not sit on one)
        px, py = rng.sample(range(lo, hi + 1), 2)
        step = px * py // gcd(px, py)
        fits = [step * m for m in range(1, 400)
                if d["xi"][0] <= step * m // px <= d["xi"][1]
                and d["yi"][0] <= step * m // py <= d["yi"][1]]
        if not fits:
            raise ItemError("no budget fits both prices in this context")
        T = q(rng.choice(fits))
        XI, YI = int(T / px), int(T / py)
    else:
        XI = int(xi if xi is not None else _span(rng, d["xi"]))
        YI = int(yi if yi is not None else _span(rng, d["yi"]))
        step = XI * YI // gcd(XI, YI)
        T = q(total) if total is not None else q(step * rng.randint(1, 8))
    if abs(XI - YI) < 10 or XI < 2 or YI < 2:
        raise ItemError("the two intercepts must differ by a gridline, or the swapped "
                        "equation looks the same on the graph")
    tx, ty = _ticks(0, XI), _ticks(0, YI * 1.1)      # the gridlines line_graph draws
    if abs(XI - YI) < max(tx[1] - tx[0], ty[1] - ty[0]):
        raise ItemError("the swapped equation's intercepts sit within one gridline of "
                        "the key's, so the graph cannot tell them apart")
    PX, PY = T / XI, T / YI
    if PX.denominator != 1 or PY.denominator != 1:
        raise ItemError("both prices must be whole numbers")
    if total is None and not (lo <= PX <= hi and lo <= PY <= hi):
        raise ItemError("the prices must be plausible for the situation")
    fig = line_graph([(0, YI), (XI, 0)], d["xl"], d["yl"])
    key = std_text(PX, PY, T, "x", "y")
    pool = {
        # trap names corrected (meeting 2026-12-07 task 5): no price is printed, so
        # the coefficients PX and PY exist only once the student has found them
        "slopeint": Mis(f"found the coefficients {numtext(PX)} and {numtext(PY)} but "
                        f"wrote them as a slope and a y-intercept",
                        (f"y = {lin_text(PX, PY)}", sig("line", PX, PY))),
        "slopeint_swap": Mis(f"found the coefficients {numtext(PX)} and {numtext(PY)} "
                             f"but wrote them as a y-intercept and a slope",
                             (f"y = {lin_text(PY, PX)}", sig("line", PY, PX))),
        "swap": Mis("read each intercept off the wrong axis, which swaps the two "
                    "coefficients", (std_text(PY, PX, T, "x", "y"), sig("std", PY, PX, T))),
        "oneside": Mis("used the sum of the two intercepts as the right-hand side",
                       (std_text(PX, PY, XI + YI, "x", "y"), sig("std", PX, PY, XI + YI))),
    }
    order = wrongs or ["slopeint", "swap", "slopeint_swap", "oneside"]
    wrong = [pool[k] for k in order if k in pool] + \
            [v for k, v in pool.items() if k not in order]
    why = (f"All the money buys {XI} of the first item or {YI} of the second, so the "
           f"line meets the axes at ({XI}, 0) and (0, {YI}). {key} does both: with y = 0 "
           f"it gives x = {XI}, and with x = 0 it gives y = {YI}.")
    P = {"kind": "le2_graph_budget_alt1", "ctx": i, "xi": XI, "yi": YI, "t": _r(T)}
    return _guarded(text_item(
        "le2.graph_budget_equation_alt1", "an equation from a combinations "
                     "graph", "medium", seed, d["stem"], key, sig("std", PX, PY, T),
                     wrong, rng, P, why, figure=fig))


# ================================================== le2.graph_unit_mass_alt1

UNIT_MASS_ALT = [
    dict(xl="Number of paperback books", yl="Number of hardcover books", m=(6, 40),
         n=(20, 100), xn="paperback book", yn="hardcover book", unit="ounces",
         xns="paperback books", yns="hardcover books", mass="weight", ratio=Q(7, 5),
         stem="A library cart holds paperback books and hardcover books with a total "
              "weight of {T} ounces. The graph shown models the possible combinations of "
              "the number of paperback books, x, and hardcover books, y, on the cart if "
              "all the paperback books have the same weight and all the hardcover books "
              "have the same weight. Based on the graph, which of the following is "
              "closest to the weight, in ounces, of each {ask}?"),
    dict(xl="Number of goats", yl="Number of sheep", m=(50, 250), n=(20, 100),
         xn="goat", yn="sheep", unit="pounds", xns="goats", yns="sheep",
         mass="weight", ratio=Q(3, 2),
         stem="The goats and sheep on a small farm weigh {T} pounds in all. Assume every "
              "goat has the same weight and every sheep has the same weight. The graph "
              "models the possible numbers of goats, x, and sheep, y, on the farm. Based "
              "on the graph, which of the following is closest to the weight, in pounds, "
              "of each {ask}?"),
    dict(xl="Number of small pumpkins", yl="Number of large pumpkins", m=(4, 30),
         n=(20, 100), xn="small pumpkin", yn="large pumpkin", unit="pounds",
         xns="small pumpkins", yns="large pumpkins", mass="weight", ratio=Q(3, 2),
         stem="A farm stand displayed small pumpkins and large pumpkins that weighed "
              "{T} pounds altogether. Suppose that the small pumpkins all weigh the same "
              "and the large pumpkins all weigh the same. The graph gives the possible "
              "combinations of the number of small pumpkins, x, and large pumpkins, y, "
              "on display. Based on the graph, which of the following is closest to the "
              "weight, in pounds, of each {ask}?"),
    dict(xl="Number of light kettlebells", yl="Number of heavy kettlebells",
         m=(8, 60), n=(20, 100), xn="light kettlebell", yn="heavy kettlebell",
         unit="pounds", xns="light kettlebells", yns="heavy kettlebells", mass="weight",
         ratio=Q(3, 2),
         stem="The kettlebells in a gym weigh a total of {T} pounds. All the light "
              "kettlebells weigh the same, and all the heavy kettlebells weigh the same. "
              "The graph shown gives the possible numbers of light kettlebells, x, and "
              "heavy kettlebells, y, in the gym. Based on the graph, which of the "
              "following is closest to the weight, in pounds, of each {ask}?"),
    dict(xl="Number of rye loaves", yl="Number of wheat loaves", m=(300, 1200),
         n=(20, 100), xn="rye loaf", yn="wheat loaf", unit="grams", xns="rye loaves",
         yns="wheat loaves", mass="mass", ratio=Q(6, 5),
         stem="Before a delivery, a baker loads rye loaves and wheat loaves with a "
              "combined mass of {T} grams. If every rye loaf has the same mass and every "
              "wheat loaf has the same mass, the graph shows the possible numbers of rye "
              "loaves, x, and wheat loaves, y, in the delivery. Based on the graph, which "
              "of the following is closest to the mass, in grams, of each {ask}?"),
    dict(xl="Number of bags of sand", yl="Number of bags of cement", m=(30, 94),
         n=(20, 100), xn="bag of sand", yn="bag of cement", unit="pounds",
         xns="bags of sand", yns="bags of cement", mass="weight", ratio=Q(3, 2),
         stem="Bags of sand and bags of cement delivered to a building site weigh {T} "
              "pounds in all. Every bag of sand weighs the same, and every bag of cement "
              "weighs the same. The graph models the possible numbers of bags of sand, "
              "x, and bags of cement, y, in the delivery. Based on the graph, which of "
              "the following is closest to the weight, in pounds, of each {ask}?"),
    dict(xl="Number of boxcars", yl="Number of tank cars", m=(20, 90), n=(20, 100),
         xn="boxcar", yn="tank car", unit="tons", xns="boxcars", yns="tank cars",
         mass="weight", ratio=Q(7, 5),
         stem="For a freight train made up of boxcars and tank cars, the total weight of "
              "the cars is {T} tons. The graph models the possible numbers of boxcars, "
              "x, and tank cars, y, in the train, assuming each boxcar has the same "
              "weight and each tank car has the same weight. Based on the graph, which "
              "of the following is closest to the weight, in tons, of each {ask}?"),
]

# gridlines every GRID on both axes; a student reads an intercept to within a
# quarter of a gridline space (the parent's reading guard, unchanged)
GRID_ALT, SLACK_ALT = 20, 5


def graph_unit_mass_alt1(rng: random.Random, seed: int, *, ctx=None, mx=None, my=None,
                         na=None, nb=None, ask=None, wrongs=None) -> Item:
    """The total divided by an intercept read off the graph, to the nearest choice."""
    i = rng.randrange(len(UNIT_MASS_ALT)) if ctx is None else ctx
    d = UNIT_MASS_ALT[i]
    MX = int(mx if mx is not None else
             rng.randint(d["m"][0], int(d["m"][1] / d["ratio"])))
    if my is not None:
        MY = int(my)
    else:
        # clearly heavier, but not so much heavier that one intercept leaves the grid
        lo = -(-d["ratio"].numerator * MX // d["ratio"].denominator)
        hi = min(d["m"][1], 3 * MX)
        if hi < lo:
            raise ItemError("no heavier mass fits this context's range")
        MY = rng.randint(lo, hi)
    NA = int(na if na is not None else _span(rng, d["n"]))
    NB = int(nb if nb is not None else _span(rng, d["n"]))
    ask = ask or rng.choice(["x", "y"])
    T = MX * NA + MY * NB
    XI, YI = Q(T, MX), Q(T, MY)
    if MY < d["ratio"] * MX:
        raise ItemError("the second kind is the clearly heavier one")
    if not (60 <= XI <= 200 and 60 <= YI <= 200):
        raise ItemError("both intercepts must be readable on a grid labelled by 20s")
    key, other = (MX, MY) if ask == "x" else (MY, MX)
    I_ask, I_other = (XI, YI) if ask == "x" else (YI, XI)
    read, read_other = round(float(I_ask)), round(float(I_other))
    est = T / read
    w = d["mass"]
    own = d["xns"] if ask == "x" else d["yns"]
    pool = {
        "other": Mis(f"divided by the intercept on the other axis, which gives the {w} "
                     f"of each {d['yn'] if ask == 'x' else d['xn']}", ex(other)),
        "count": Mis(f"gave the intercept itself, the number of {own} when there are "
                     f"none of the other kind, rather than the {w} of each", ex(read)),
        "sum": Mis("divided the total by the sum of the two intercepts",
                   ex(round(T / (read + read_other)))),
        "count_other": Mis(f"gave the intercept on the other axis, the number of "
                           f"{d['yns'] if ask == 'x' else d['xns']} when there are none "
                           f"of the other kind", ex(read_other)),
    }
    if wrongs:
        mistakes = [pool[k] for k in wrongs[:3]]
    else:
        # all four are named mistakes; which three print decides whether the key
        # sits low or high among them, so that is drawn from what these values allow
        below = [k for k in pool if float(pool[k].value) < key]
        above = [k for k in pool if float(pool[k].value) > key]
        room = [t for t in range(4) if t <= len(below) and 3 - t <= len(above)]
        if not room:
            raise ItemError("the named mistakes coincide with the key")
        # a light item has only the sum below it, so the key would sit at A or B; A is
        # the rarer place over the contexts as a whole, so it is drawn twice as often
        t = rng.choice(room + [0] if room == [0, 1] else room)
        mistakes = [pool[k] for k in rng.sample(below, t) + rng.sample(above, 3 - t)]
    opts = [key] + [float(m.value) for m in mistakes]
    if len(set(opts)) != 4 or min(opts) <= 0:
        raise ItemError("the four options must differ")
    # the reading guard: the total over the intercept, read to the nearest whole
    # number, sits close to the key and far from every other option; and a reading
    # anywhere within a quarter of a gridline still lands nearest the key
    if abs(est - key) > 0.02 * key or \
            min(abs(est - o) for o in opts if o != key) < 0.10 * key:
        raise ItemError("the estimate read off the graph does not single out the key")
    for r_ in (I_ask - SLACK_ALT, I_ask + SLACK_ALT):
        e_ = T / r_
        if min(abs(e_ - o) for o in opts if o != key) <= abs(e_ - key):
            raise ItemError("a reading within a quarter gridline picks another option")
    top = GRID_ALT * -(-max(XI, YI) // GRID_ALT)
    fig = chart_series([(0, YI), (XI, 0)], x0=0, x1=top, y0=0, y1=top, xstep=GRID_ALT,
                       ystep=GRID_ALT, xlabel=d["xl"], ylabel=d["yl"])
    name = d["xn"] if ask == "x" else d["yn"]
    stem = d["stem"].format(T=numtext(T), ask=name)
    why = (f"The line meets the {'horizontal' if ask == 'x' else 'vertical'} axis at "
           f"about {read}, which is the number of {own} when there are none of the other "
           f"kind; {numtext(T)} divided by {read} is about {est:,.0f}, and the closest "
           f"choice is {numtext(key)}.")
    P = {"kind": "le2_unit_mass_alt1", "ctx": i, "ask": ask, "mx": MX, "my": MY,
         "na": NA, "nb": NB}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True,
                                             fillers="shift",
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.graph_unit_mass_alt1", "a unit amount from a combinations graph",
                "hard", seed, stem, "mcq", ex(key), letter, why, choices, reasons, latex,
                figure=fig, params=P)


# ================================================== le2.interpret_constant_alt1_alt1

TERMS_ALT = [
    dict(lo=4, hi=12,
         stem="A beekeeper collected {c} ounces of honey and poured all of it into x "
              "small jars and y large jars. The equation {eq} represents this situation. "
              "Which choice best describes what {t} represents in this context?",
         count="The number of {size} jars the beekeeper filled",
         amount="The total number of ounces of honey in the {size} jars",
         box="jars", one="jar"),
    dict(lo=2, hi=8,
         stem="The equation {eq} describes how a garden center divided {c} quarts of "
              "potting soil among x small pots and y large pots, filling every pot and "
              "using all of the soil. What is the best interpretation of {t} in this "
              "context?",
         count="The number of {size} pots the garden center filled",
         amount="The total number of quarts of potting soil in the {size} pots",
         box="pots", one="pot"),
    dict(lo=10, hi=50,
         stem="All {c} kilograms of rice in a shipment were packed into x small sacks "
              "and y large sacks, as the equation {eq} shows. What does {t} represent in "
              "this context?",
         count="The number of {size} sacks that were packed",
         amount="The total number of kilograms of rice in the {size} sacks",
         box="sacks", one="sack"),
    dict(lo=8, hi=24,
         stem="For a fundraiser, a club divided {c} ounces of granola into x small bags "
              "and y large bags with none left over. The equation {eq} represents this "
              "situation. Which of the following is the best interpretation of {t} in "
              "this context?",
         count="The number of {size} bags the club filled",
         amount="The total number of ounces of granola in the {size} bags",
         box="bags", one="bag"),
    dict(lo=2, hi=8,
         stem="Volunteers at a marathon used all {c} cups of sports drink they had to "
              "fill x small bottles and y large bottles. If {eq}, what is the best "
              "interpretation of {t} in this context?",
         count="The number of {size} bottles the volunteers filled",
         amount="The total number of cups of sports drink in the {size} bottles",
         box="bottles", one="bottle"),
]


def interpret_constant_alt1_alt1(rng: random.Random, seed: int, *, ctx=None, a=None,
                                 b=None, c=None, which=None) -> Item:
    """What a whole term ax or by stands for: an amount, not a count."""
    i = rng.randrange(len(TERMS_ALT)) if ctx is None else ctx
    d = TERMS_ALT[i]
    A = q(a if a is not None else rng.randint(d["lo"], d["hi"]))
    B = q(b if b is not None else rng.randint(d["lo"], d["hi"]))
    C = q(c) if c is not None else A * rng.randint(1, 12) + B * rng.randint(1, 12)
    which = which or rng.choice(["y", "y", "x"])
    if A <= 0 or 4 * B < 5 * A:
        raise ItemError("the large containers have to hold clearly more than the small "
                        "ones")
    term = f"{numtext(B if which == 'y' else A)}{which}"
    eq = std_text(A, B, C, "x", "y")
    stem = d["stem"].format(c=numtext(C), eq=eq, t=term)

    def o(kind, var):
        size = "large" if var == "y" else "small"
        return d[kind].format(size=size), sig(kind, var)
    other = "x" if which == "y" else "y"
    key, ks = o("amount", which)
    wrong = [Mis("read the term as belonging to the other container size",
                 o("amount", other)),
             Mis(f"gave the number of {d['box']}, which is {which} alone, rather than "
                 f"what they hold", o("count", which)),
             Mis(f"gave the number of the other {d['box']} rather than what they hold",
                 o("count", other))]
    size = "large" if which == "y" else "small"
    why = (f"Each {size} {d['one']} holds {numtext(B if which == 'y' else A)} and "
           f"{which} counts them, so {term} is what the {size} {d['box']} hold "
           f"together.")
    P = {"kind": "le2_const_alt1_alt1", "ctx": i, "mode": "term", "which": which,
         "a": _r(A), "b": _r(B), "c": _r(C)}
    return _guarded(text_item(
        "le2.interpret_constant_alt1_alt1", "reading a constant term", "easy",
                     seed, stem, key, ks, wrong, rng, P, why))


# ================================================== le2.interpret_excess_alt1

EXCESS_ALT = [
    dict(a=(2, 6), k=(3, 25),
         stem="For each vase she makes, a potter uses {a} pounds of clay. The equation "
              "{eq} relates the number of vases she made, x, to the total amount of clay "
              "she bought, y, in pounds. Which choice best describes what {k} means in "
              "this context?",
         count="The potter made {k} vases.",
         bought="The potter bought a total of {k} pounds of clay.",
         used="The potter used a total of {k} pounds of clay to make the vases.",
         diff="The potter bought {k} pounds more clay than she used to make the vases.",
         what="vases", stuff="clay"),
    dict(a=(6, 12), k=(4, 30),
         stem="The equation {eq} describes a florist's order, where x is the number of "
              "bouquets the florist made and y is the total number of roses the florist "
              "bought. Each bouquet has {a} roses. What does {k} represent in this "
              "context?",
         count="The florist made {k} bouquets.",
         bought="The florist bought a total of {k} roses.",
         used="The florist used a total of {k} roses in the bouquets.",
         diff="The florist bought {k} more roses than were used in the bouquets.",
         what="bouquets", stuff="roses"),
    dict(a=(2, 4), k=(5, 40),
         stem="A workshop leader handed out {a} pencils to each of the x students who "
              "attended. She had bought y pencils before the workshop, and the equation "
              "{eq} shows how x and y are related. Which statement is the best "
              "interpretation of {k} in this context?",
         count="{k} students attended the workshop.",
         bought="The workshop leader bought a total of {k} pencils.",
         used="The workshop leader handed out a total of {k} pencils.",
         diff="The workshop leader bought {k} more pencils than she handed out.",
         what="students", stuff="pencils"),
    dict(a=(3, 8), k=(2, 20),
         stem="Mr. Osei builds bookshelves from wooden boards, and each bookshelf takes "
              "{a} boards. If x is the number of bookshelves he built and y is the number "
              "of boards he bought, then {eq}. Which choice is the best interpretation of "
              "{k} in this context?",
         count="Mr. Osei built {k} bookshelves.",
         bought="Mr. Osei bought a total of {k} boards.",
         used="Mr. Osei used a total of {k} boards to build the bookshelves.",
         diff="Mr. Osei bought {k} more boards than he used to build the bookshelves.",
         what="bookshelves", stuff="boards"),
    dict(a=(2, 4), k=(6, 36),
         stem="A cafe bakes cakes that each need {a} eggs. The relationship between the "
              "number of cakes the cafe baked, x, and the number of eggs it bought, y, is "
              "given by the equation {eq}. What is the best interpretation of {k} in "
              "this context?",
         count="The cafe baked {k} cakes.",
         bought="The cafe bought a total of {k} eggs.",
         used="The cafe used a total of {k} eggs to bake the cakes.",
         diff="The cafe bought {k} more eggs than it used to bake the cakes.",
         what="cakes", stuff="eggs"),
    dict(a=(2, 3), k=(5, 30),
         stem="At a summer camp, each camper on a hike is given {a} bottles of water. "
              "For one hike, the counselors packed y bottles of water for the x campers "
              "who went, and the equation {eq} describes the situation. Which choice is "
              "the best interpretation of {k} in this context?",
         count="{k} campers went on the hike.",
         bought="The counselors packed a total of {k} bottles of water.",
         used="The campers were given a total of {k} bottles of water.",
         diff="The counselors packed {k} more bottles of water than they gave to the "
              "campers.",
         what="campers", stuff="water bottles"),
]


def interpret_excess_alt1(rng: random.Random, seed: int, *, ctx=None, a=None,
                          k=None) -> Item:
    """y - ax = k: what was bought, less what was used, is what is left over."""
    i = rng.randrange(len(EXCESS_ALT)) if ctx is None else ctx
    d = EXCESS_ALT[i]
    A = int(a if a is not None else _span(rng, d["a"]))
    K = int(k if k is not None else _span(rng, d["k"]))
    if A < 2 or K < 2 or A == K:
        raise ItemError("the rate and the leftover must be different counts above one")
    eq = f"y {MINUS} {coef_text(A, 'x')} = {numtext(K)}"
    fill = dict(a=numtext(A), k=numtext(K), eq=eq)
    stem = d["stem"].format(**fill)
    opts = {r: d[r].format(**fill) for r in ("count", "bought", "used", "diff")}
    named = {"count": f"read the constant as the number of {d['what']}, but that "
                      f"number is x",
             "bought": f"read the constant as all the {d['stuff']} bought, but that "
                       f"is y",
             "used": f"read the constant as the {d['stuff']} used, but that is the "
                     f"term {A}x"}
    wrong = [Mis(named[r], (opts[r], sig(r))) for r in ("count", "bought", "used")]
    why = (f"{A}x is the {d['stuff']} used for the x {d['what']} and y is all of it, so "
           f"y {MINUS} {A}x = {K} says {K} more was bought than was used.")
    P = {"kind": "le2_excess_alt1", "ctx": i, "a": A, "k": K}
    return _guarded(text_item(
        "le2.interpret_excess_alt1", "reading a constant term", "easy", seed,
                     stem, opts["diff"], sig("diff"), wrong, rng, P, why))


# ================================================== le2.model_rates_alt1

RATES_ALT = [
    dict(v=("p", "q"), a=(4, 12), b=(13, 30), n=(5, 40),
         stem="A factory has two machines that make bolts. The older machine makes {a} "
              "bolts per minute, and the newer machine makes {b} bolts per minute. On "
              "Monday the older machine ran for p minutes and the newer machine ran for "
              "q minutes, and together they made {c} bolts. Which equation represents "
              "this situation?",
         what="bolts", un="minutes of the older machine", vn="minutes of the newer machine"),
    dict(v=("t", "s"), a=(12, 20), b=(21, 35), n=(2, 20),
         stem="Mara earns ${a} per hour tutoring and ${b} per hour coaching swimming. "
              "Last month she tutored for t hours and coached for s hours, and she "
              "earned a total of ${c}. Which equation represents this situation?",
         what="dollars", un="hours of tutoring", vn="hours of coaching"),
    dict(v=("x", "y"), a=(2, 4), b=(5, 8), n=(2, 9),
         stem="Two tractors are plowing a field. One tractor plows {a} acres per hour, "
              "and the other plows {b} acres per hour. Which equation represents the "
              "situation in which the first tractor works for x hours and the second "
              "tractor works for y hours to plow a total of {c} acres?",
         what="acres", un="hours of the first tractor", vn="hours of the second tractor"),
    dict(v=("h", "k"), a=(2, 6), b=(7, 15), n=(1, 6),
         stem="During a storm, rain fell at a rate of {a} millimeters per hour for h "
              "hours and then at a rate of {b} millimeters per hour for k hours. A total "
              "of {c} millimeters of rain fell during the storm. Which equation "
              "represents this situation?",
         what="millimeters", un="hours of lighter rain", vn="hours of heavier rain"),
    dict(v=("t", "n"), a=(5, 10), b=(15, 30), n=(2, 12),
         stem="In a quiz bowl, a team earns {a} points for each toss-up question it "
              "answers correctly and {b} points for each bonus question it answers "
              "correctly. Which equation represents the situation in which a team earned "
              "{c} points, where t is the number of toss-up questions and n is the "
              "number of bonus questions the team answered correctly?",
         what="points", un="toss-up questions", vn="bonus questions"),
    dict(v=("h", "w"), a=(10, 18), b=(20, 40), n=(1, 5),
         stem="A ferry travels at {a} kilometers per hour inside the harbor and at {b} "
              "kilometers per hour in open water. On one trip the ferry traveled for h "
              "hours inside the harbor and w hours in open water, covering {c} "
              "kilometers in all. Which equation represents this situation?",
         what="kilometers", un="hours in the harbor", vn="hours in open water"),
    dict(v=("m", "f"), a=(5, 8), b=(9, 14), n=(10, 40),
         stem="A swimmer burns about {a} calories per minute swimming at an easy pace "
              "and about {b} calories per minute swimming at a fast pace. In one workout "
              "she swims at an easy pace for m minutes and at a fast pace for f minutes "
              "and burns {c} calories. Which equation represents this situation?",
         what="calories", un="minutes at an easy pace", vn="minutes at a fast pace"),
]


def model_rates_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                     wrongs=None) -> Item:
    """Two rates, each times its own count, adding to a total."""
    i = rng.randrange(len(RATES_ALT)) if ctx is None else ctx
    d = RATES_ALT[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    C = q(c) if c is not None else A * _span(rng, d["n"]) + B * _span(rng, d["n"])
    if A <= 0 or B <= A:
        raise ItemError("the second rate is the larger")
    u, v = d["v"]

    def opt(p_, q_, r_, tag="std"):
        return (f"{coef_text(p_, u)} + {coef_text(q_, v)} = {numtext(r_)}",
                sig(tag, p_, q_, r_))
    stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C))
    key, ks = opt(A, B, C)
    pool = {
        "swap": Mis("attached each rate to the other quantity", opt(B, A, C)),
        "divide": Mis("divided each count by its rate instead of multiplying",
                      opt(1 / A, 1 / B, C)),
        "divswap": Mis("divided by the rates and attached each to the other quantity",
                       opt(1 / B, 1 / A, C)),
        "divscaled": Mis("divided by the rates and multiplied the total by the sum of "
                         "the rates", opt(1 / A, 1 / B, C * (A + B))),
        "scaled": Mis("multiplied the total by the sum of the rates as well",
                      opt(A, B, C * (A + B))),
        "count": Mis(f"counted the two quantities instead of the {d['what']} they "
                     f"give", opt(Q(1), Q(1), C)),
    }
    order = wrongs or ["swap", "divide", "divswap", "scaled", "divscaled", "count"]
    wrong = [pool[k] for k in order if k in pool] + \
            [x for k, x in pool.items() if k not in order]
    why = (f"Each of the {u} {d['un']} gives {numtext(A)} and each of the {v} {d['vn']} "
           f"gives {numtext(B)}, so {coef_text(A, u)} + {coef_text(B, v)} is the "
           f"{numtext(C)} {d['what']}.")
    P = {"kind": "le2_model_rates_alt1", "ctx": i, "a": _r(A), "b": _r(B), "c": _r(C)}
    return _guarded(text_item(
        "le2.model_rates_alt1", "an equation for a situation", "easy", seed,
                     stem, key, ks, wrong, rng, P, why))


# ================================================== le2.rate_plus_fixed_alt1

RATE_FIXED_ALT = [
    dict(dep="c", var="h", m=(45, 120, 5), b=(40, 150, 5),
         stem="A plumber charges a service fee of ${b} for each visit plus ${m} per hour "
              "of work. Which equation gives the total charge c, in dollars, for a visit "
              "with h hours of work?"),
    dict(dep="h", var="t", m=(1, 3), b=(4, 12),
         stem="When it was planted, a tree was {b} feet tall. Since then it has grown {m} "
              "feet each year. Which equation represents the height h, in feet, of the "
              "tree t years after it was planted?"),
    dict(dep="p", var="g", m=(3, 15), b=(20, 60, 5),
         stem="Each month, a phone plan charges ${b} plus ${m} for each gigabyte of data "
              "used. Which equation represents the monthly charge p, in dollars, for g "
              "gigabytes of data?"),
    dict(dep="w", var="t", m=(4, 20), b=(25, 200, 5),
         stem="A tank already holds {b} gallons of water when a hose starts filling it at "
              "a rate of {m} gallons per minute. Which equation gives the amount of "
              "water w, in gallons, in the tank t minutes after the hose is turned on?"),
    dict(dep="r", var="h", m=(6, 20), b=(3, 10),
         stem="Renting a bike costs ${m} per hour plus a one-time helmet fee of ${b}. "
              "Which equation represents the total cost r, in dollars, of renting a "
              "bike for h hours?"),
    dict(dep="s", var="w", m=(10, 40, 5), b=(50, 400, 10),
         stem="Luis has ${b} in a savings account and deposits ${m} into it every week. "
              "He makes no withdrawals. Which equation gives the amount s, in dollars, in "
              "the account after w weeks?"),
    dict(dep="t", var="n", m=(2, 6), b=(5, 15),
         stem="A grocery store charges a delivery fee of ${b} plus ${m} for each bag "
              "delivered. Which equation represents the total charge t, in dollars, for "
              "a delivery of n bags?"),
]


def rate_plus_fixed_alt1(rng: random.Random, seed: int, *, ctx=None, m=None,
                         b=None) -> Item:
    """A rate for each unit plus a fixed amount, written as c = mx + b."""
    i = rng.randrange(len(RATE_FIXED_ALT)) if ctx is None else ctx
    d = RATE_FIXED_ALT[i]
    M = q(m if m is not None else _span(rng, d["m"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    if M <= 0 or B <= 0 or M == B:
        raise ItemError("the rate and the fixed amount must differ")
    dep, var = d["dep"], d["var"]

    def opt(u, v):
        return (f"{dep} = {lin_text(u, v, var)}", sig("line", u, v))
    stem = d["stem"].format(m=numtext(M), b=numtext(B)).replace(
        "grown 1 feet each", "grown 1 foot each")
    key, ks = opt(M, B)
    wrong = [Mis("left out the fixed amount", opt(M, 0)),
             Mis("added the fixed amount to the rate, charging it once for every unit",
                 opt(M + B, 0)),
             Mis("swapped the rate and the fixed amount", opt(B, M)),
             Mis("subtracted the fixed amount instead of adding it", opt(M, -B))]
    why = (f"{numtext(M)} for each of the {var} units is {coef_text(M, var)}, and the "
           f"{numtext(B)} is added once, whatever {var} is.")
    P = {"kind": "le2_rate_fixed_alt1", "ctx": i, "m": _r(M), "b": _r(B)}
    return _guarded(text_item(
        "le2.rate_plus_fixed_alt1", "an equation for a situation", "easy",
                     seed, stem, key, ks, wrong, rng, P, why))


# ================================================== le2.substitute_alt1_alt1

SUBST_ALT_ALT = [
    dict(a=(12, 30), b=(2, 6), g=(5, 40), o=(4, 20), display=False,
         stem="A youth soccer league spent ${c} on soccer balls and practice cones. The "
              "equation {eq} represents this purchase, where x is the number of soccer "
              "balls and y is the number of cones. If the league bought {g} cones, how "
              "many soccer balls did it buy?", ys="cones"),
    dict(a=(3, 4), b=(1, 2), g=(1, 4), o=(2, 8), display=True,
         stem="In the equation shown, x is the number of hours a hiker walked on flat "
              "trail and y is the number of hours she walked uphill on {an} {c}-mile hike. "
              "If she walked uphill for {g} hours, for how many hours did she walk on "
              "flat trail?", ys="hours uphill"),
    dict(a=(160, 200, 5), b=(60, 90, 5), g=(2, 6), o=(4, 10), display=False,
         stem="An elevator is loaded to its limit of {c} pounds with x adults and y "
              "children, as modeled by the equation {eq}. If {g} children are in the "
              "elevator, how many adults are in it?", ys="children"),
    dict(a=(18, 40), b=(8, 16), g=(10, 60), o=(20, 150), display=True,
         stem="A theater company sold x full-price tickets and y discount tickets to one "
              "performance and earned ${c}, as the equation above shows. If it sold {g} "
              "discount tickets, how many full-price tickets did it sell?",
         ys="discount tickets"),
    dict(a=(4, 6), b=(1, 3), g=(2, 20), o=(3, 30), display=False,
         stem="Water from {an} {c}-gallon tank exactly fills x large buckets and y small "
              "buckets, where {eq}. If {g} small buckets are filled, how many large "
              "buckets are filled?", ys="small buckets"),
]


def substitute_alt1_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                         given=None, other=None) -> Item:
    """A printed equation, the value of y, and x to be typed in."""
    i = rng.randrange(len(SUBST_ALT_ALT)) if ctx is None else ctx
    d = SUBST_ALT_ALT[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    G = q(given if given is not None else _span(rng, d["g"]))
    O = q(other if other is not None else _span(rng, d["o"]))
    if A == B or A <= 0 or B <= 0 or G == O:
        raise ItemError("the two coefficients and the two counts must differ")
    C = A * O + B * G
    eq = std_text(A, B, C, "x", "y")
    ct = numtext(C)
    # 'an 84-gallon tank', 'an 8-mile hike', 'an 11-mile hike', but 'a 180-gallon'
    an = "an" if ct[:1] == "8" or ct.replace(",", "") in ("11", "18") or \
        (len(ct.replace(",", "")) in (5,) and ct[:2] in ("11", "18")) else "a"
    stem = d["stem"].format(a=numtext(A), b=numtext(B), c=ct, g=numtext(G), eq=eq,
                            an=an)
    stem = stem.replace(" for 1 hours,", " for 1 hour,")
    if d["display"]:
        stem = eq + "\n" + stem
    keyx = ex(O)
    if len(keyx.gridin()) > 6:
        raise ItemError("the answer does not fit a grid-in")
    left = C - B * G
    mistakes = _named(O, [
        (f"gave the number of {d['ys']} the question already states", G),
        ("divided the total by the coefficient of x without first taking off the y "
         "term", C / A),
        ("took the y term off the total but never divided by the coefficient of x",
         left),
        ("subtracted the number of y instead of the y term", (C - G) / A),
        ("divided by the coefficient of y", left / B)], True, unique=True)
    why = (f"Putting y = {numtext(G)} into {eq} leaves {numtext(A)}x = {numtext(left)}, "
           f"so x = {numtext(O)}.")
    P = {"kind": "le2_substitute_alt1_alt1", "ctx": i, "form": "standard", "solve": "x",
         "a": _r(A), "b": _r(B), "c": _r(C), "given": _r(G)}
    return Item("le2.substitute_alt1_alt1", "substituting into a two-variable equation",
                "easy", seed, stem, "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, mistakes))


# ================================================== le2.table_context_standard_alt1

TABLE_STD_ALT = [
    dict(v=("w", "h"), head=["Time, w (weeks)", "Height, h (centimeters)"],
         m=(2, 6), b=(3, 15), x=(1, 10), one="week",
         stem="A botanist recorded the height of a seedling at several times after it "
              "sprouted. The table shows the linear relationship between the time w, in "
              "weeks, and the height h, in centimeters. Which equation represents this "
              "relationship?"),
    dict(v=("m", "g"), head=["Time, m (minutes)", "Water in pool, g (gallons)"],
         m=(10, 40, 5), b=(50, 500, 10), x=(2, 30), one="minute",
         stem="As a pool is filled, the amount of water in it increases at a constant "
              "rate. The table gives the number of gallons of water, g, in the pool m "
              "minutes after filling began. Which of the following equations relates m "
              "and g?"),
    dict(v=("h", "c"), head=["Length of move, h (hours)", "Total charge, c (dollars)"],
         m=(60, 150, 5), b=(40, 200, 10), x=(2, 9), one="hour",
         stem="A moving company charges a flat fee plus an hourly rate. For several "
              "moves, the table shows the number of hours, h, the move lasted and the "
              "total charge c, in dollars. Which equation represents the relationship "
              "between h and c?"),
    dict(v=("n", "t"), head=["Number of cups, n", "Height of stack, t (millimeters)"],
         m=(5, 12), b=(60, 110), x=(2, 20), one="cup",
         stem="Identical paper cups are stacked one inside another. According to the "
              "table, which equation could describe the linear relationship between the "
              "number of cups, n, in a stack and the height t, in millimeters, of the "
              "stack?"),
    dict(v=("q", "k"), head=["Tickets in order, q", "Total cost, k (dollars)"],
         m=(25, 90), b=(4, 15), x=(1, 8), one="ticket",
         stem="An online ticket seller adds a single order fee to the price of the "
              "tickets in each order. The table shows the total cost k, in dollars, of "
              "an order of q concert tickets. Which equation represents the relationship "
              "between q and k?"),
    dict(v=("m", "w"), head=["Time, m (minutes)", "Water temperature, w (degrees "
                                                     "Fahrenheit)"],
         m=(3, 9), b=(50, 75), x=(1, 10), one="minute",
         stem="While a pot of water is heated on a stove, its temperature rises at a "
              "constant rate. The table shows the water temperature w, in degrees "
              "Fahrenheit, m minutes after the stove was turned on. Which equation could "
              "represent the relationship between m and w?"),
    dict(v=("n", "t"), head=["Number of crates, n", "Total weight, t (kilograms)"],
         m=(20, 60), b=(2000, 4000, 100), x=(5, 40), one="crate",
         stem="An empty truck is loaded with identical crates. The table shows the total "
              "weight t, in kilograms, of the truck when it carries n crates. Which "
              "equation represents the relationship between n and t?"),
    dict(v=("t", "e"), head=["Time, t (hours)", "Elevation, e (feet)"],
         m=(300, 900, 50), b=(800, 3000, 100), x=(1, 6), one="hour",
         stem="Starting at a trailhead, a hiker climbed at a steady rate. The table "
              "shows her elevation e, in feet above sea level, t hours after she left "
              "the trailhead. Which equation represents the relationship between t and "
              "e?"),
]


def table_context_standard_alt1(rng: random.Random, seed: int, *, ctx=None, m=None,
                                b=None, xs=None) -> Item:
    """A situation table whose rule is printed as mx - y = -b in its own letters."""
    i = rng.randrange(len(TABLE_STD_ALT)) if ctx is None else ctx
    d = TABLE_STD_ALT[i]
    u, v = d["v"]
    M = q(m if m is not None else _span(rng, d["m"]))
    Bv = q(b if b is not None else _span(rng, d["b"]))
    XS = [q(x) for x in xs] if xs is not None else \
        [q(x) for x in sorted(rng.sample(range(d["x"][0], d["x"][1] + 1), 3))]
    if M <= 1 or Bv <= 0 or M == Bv or len(set(XS)) != 3:
        raise ItemError("the rule must slope, start above zero and show three rows")
    YS = [M * x + Bv for x in XS]
    table = [list(d["head"])] + [[numtext(x), numtext(y)] for x, y in zip(XS, YS)]

    def std(c_, first, second, tag):
        return (std_text(M, -1, c_, first, second), sig(tag, M, c_))
    key, ks = std(-Bv, u, v, "std")
    wrong = [Mis("changed the sign of the constant term when moving it across",
                 std(Bv, u, v, "std")),
             Mis("attached the rate to the wrong letter", std(-Bv, v, u, "swap")),
             Mis("attached the rate to the wrong letter and changed the sign of the "
                 "constant", std(Bv, v, u, "swap")),
             Mis("used the first row's output as the constant term",
                 std(-YS[0], u, v, "std"))]
    why = (f"Each extra {d['one']} adds {numtext(M)}, and "
           f"running back to {u} = 0 leaves {numtext(Bv)}, so {v} = {numtext(M)}{u} + "
           f"{numtext(Bv)}; moving {v} and the {numtext(Bv)} across gives the equation.")
    P = {"kind": "le2_table_std_alt1", "ctx": i, "xs": [_r(x) for x in XS],
         "ys": [_r(y) for y in YS]}
    return _guarded(text_item(
        "le2.table_context_standard_alt1", "an equation from a table",
                     "medium", seed, d["stem"], key, ks, wrong, rng, P, why, table=table))
