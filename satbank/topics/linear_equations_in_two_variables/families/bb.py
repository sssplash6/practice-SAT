"""New kinds from the Bluebook practice tests 4 to 11 (wave m1, item C2).

Each template here is a kind of question the official 81 items did not hold, or
an existing kind printed in a shape no template could print (a grid-in where
the template is multiple choice, a slope written as x/3, an equation in named
variables). Every one draws from parameters, so a Bluebook item is encoded by
passing its own numbers, and every wrong answer carries the mistake that
produces it. Nothing here is called by an original template.

  le2.coefficient_gridin        a price read off an equation, typed in (easy)
  le2.interpret_excess          what k means in y - ax = k (easy)
  le2.rate_plus_fixed           a rate times a count plus a fixed amount (easy)
  le2.line_slope_point          a line from its slope and any point (medium; the
                                y = px + r constant ask is easy)
  le2.intercept_fraction_form   an intercept of ax/d = by/e + c (hard)
  le2.table_context_standard    a situation table to Ax + By = C in its own letters
                                (medium)
  le2.table_symbolic_equation   a table whose inputs are multiples of a constant s
                                (hard)
  le2.coef_gap_mcq              how much more one item is worth, four choices
                                (medium)
  le2.parallel_through          the parallel line through (0, b) (easy)
  le2.model_rates               two rates and a total, in the situation's letters
                                (easy)
  le2.table_from_graph          the table of values a drawn line gives (medium)
  le2.graph_budget_equation     the equation behind a budget line (medium)
  le2.interpret_constant_alt1   what a whole term means (easy; sibling of
                                le2.interpret_constant)
  le2.substitute_alt1           a grid-in substitution (easy; sibling of
                                le2.substitute)
  le2.graph_unit_mass           the mass of one item, read off a total-mass line
                                (hard)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import gcd

from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....plot import chart_series, line_graph
from ..common import (MINUS, choose, coef_text, dec, ex, lin_text, numtext, q, sig,
                      signed_join, std_text, text_item)
from .solve import _named

__all__ = ["coefficient_gridin", "interpret_excess", "rate_plus_fixed",
           "line_slope_point", "intercept_fraction_form", "table_context_standard",
           "table_symbolic_equation", "coef_gap_mcq", "parallel_through", "model_rates",
           "table_from_graph", "graph_budget_equation", "interpret_constant_alt1",
           "substitute_alt1", "graph_unit_mass"]


def _r(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _span(rng, span, step=1):
    lo, hi = span[0], span[1]
    return rng.randrange(lo, hi + 1, span[2] if len(span) > 2 else step)


def over_coef(m, var: str) -> str:
    """'−x/3', '2x/3', '4x': a fractional coefficient written over the variable,
    as some Bluebook items print it."""
    m = q(m)
    if m.denominator == 1:
        return coef_text(m, var)
    n = abs(m.numerator)
    return f"{MINUS if m < 0 else ''}{'' if n == 1 else n}{var}/{m.denominator}"


def over_lin(m, b, var: str = "x") -> str:
    m = q(m)
    if m == 0:
        return numtext(b)
    return signed_join(over_coef(m, var), b)


def _terms(pairs) -> str:
    """'3w + 5r', 'd + w/3', '(1/3)w + (1/5)r' from (text, coefficient) pairs,
    all coefficients positive."""
    return " + ".join(t for t, _ in pairs)


# ================================================== le2.coefficient_gridin

GRID_COEF = [
    dict(which="x", lo=100, hi=999, gap=60, n=(20, 200),
         stem="A store sells two different-sized containers of blueberries. The "
              "store's sales of these blueberries totaled {c} dollars last month. The "
              "equation {eq} represents this situation, where x is the number of "
              "smaller containers sold and y is the number of larger containers sold. "
              "According to the equation, what is the price, in dollars, of each "
              "smaller container?"),
    dict(which="y", lo=200, hi=999, gap=80, n=(40, 400),
         stem="A movie theater sells small and large bags of popcorn. Its popcorn "
              "sales totaled {c} dollars last weekend. The equation {eq} represents "
              "this situation, where x is the number of small bags sold and y is the "
              "number of large bags sold. According to the equation, what is the "
              "price, in dollars, of each large bag?"),
    dict(which="y", lo=500, hi=1999, gap=100, n=(10, 120), free=True,
         stem="A school club sold calendars and mugs at a fundraiser and collected {c} "
              "dollars. The equation {eq} represents this situation, where x is the "
              "number of calendars sold and y is the number of mugs sold. According to "
              "the equation, what is the price, in dollars, of each mug?"),
]


def coefficient_gridin(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                       c=None) -> Item:
    """The price of one item, which is the number multiplying its variable."""
    i = rng.randrange(len(GRID_COEF)) if ctx is None else ctx
    d = GRID_COEF[i]
    A = q(a) if a is not None else Q(rng.randint(d["lo"], d["hi"]), 100)
    B = q(b) if b is not None else Q(rng.randint(d["lo"], d["hi"]), 100)
    if a is None and b is None and not d.get("free") and A > B:
        A, B = B, A
    if abs(A - B) < Q(d["gap"], 100):
        raise ItemError("the two prices must be far enough apart to tell apart")
    if not d.get("free") and A >= B:
        raise ItemError("the smaller item is the cheaper one")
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
    P = {"kind": "le2_coef_gridin", "which": d["which"], "a": _r(A), "b": _r(B),
         "c": _r(C)}
    return Item("le2.coefficient_gridin", "reading a coefficient", "easy", seed, stem,
                "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("gave the price of the other item", ex(other)),
                    Mis("added the two prices together", ex(A + B)),
                    Mis("found the difference between the two prices", ex(abs(A - B))),
                ]))


# ================================================== le2.interpret_excess

EXCESS = [
    dict(a=(2, 8), k=(2, 20),
         stem="{p} used fabric measuring {a} yards in length to make each suit for a "
              "men's choir. The relationship between the number of suits that {p} "
              "made, x, and the total length of fabric that she purchased, y, in "
              "yards, is represented by the equation {eq}. What is the best "
              "interpretation of {k} in this context?",
         count="{p} made {k} suits.",
         bought="{p} purchased a total of {k} yards of fabric.",
         used="{p} used a total of {k} yards of fabric to make the suits.",
         diff="{p} purchased {k} yards more fabric than she used to make the suits.",
         who="Kaylani", what="suits", stuff="fabric"),
    dict(a=(2, 5), k=(3, 30),
         stem="A baker uses {a} cups of flour for each loaf of bread. The relationship "
              "between the number of loaves the baker made, x, and the total amount of "
              "flour he bought, y, in cups, is represented by the equation {eq}. What "
              "is the best interpretation of {k} in this context?",
         count="The baker made {k} loaves of bread.",
         bought="The baker bought a total of {k} cups of flour.",
         used="The baker used a total of {k} cups of flour to make the loaves.",
         diff="The baker bought {k} cups more flour than he used to make the loaves.",
         who="the baker", what="loaves", stuff="flour"),
    dict(a=(2, 4), k=(2, 15),
         stem="{p} uses {a} gallons of paint for each room she paints. The equation "
              "{eq} relates the number of rooms {p} painted, x, and the total amount "
              "of paint she bought, y, in gallons. Which choice is the best "
              "interpretation of {k} in this context?",
         count="{p} painted {k} rooms.",
         bought="{p} bought a total of {k} gallons of paint.",
         used="{p} used a total of {k} gallons of paint for the rooms.",
         diff="{p} bought {k} gallons more paint than she used for the rooms.",
         who="Dana", what="rooms", stuff="paint"),
]


def interpret_excess(rng: random.Random, seed: int, *, ctx=None, a=None, k=None) -> Item:
    """y - ax = k: what was bought, less what was used, is what is left over."""
    i = rng.randrange(len(EXCESS)) if ctx is None else ctx
    d = EXCESS[i]
    A = int(a if a is not None else _span(rng, d["a"]))
    K = int(k if k is not None else _span(rng, d["k"]))
    if A < 2 or K < 2 or A == K:
        raise ItemError("the rate and the leftover must be different counts above one")
    eq = f"y {MINUS} {coef_text(A, 'x')} = {numtext(K)}"
    fill = dict(p=d["who"], a=numtext(A), k=numtext(K), eq=eq)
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
    P = {"kind": "le2_excess", "a": A, "k": K}
    return text_item("le2.interpret_excess", "reading a constant term", "easy", seed,
                     stem, opts["diff"], sig("diff"), wrong, rng, P, why)


# ================================================== le2.rate_plus_fixed

RATE_FIXED = [
    dict(dep="c", var="x", m=(15, 40), b=(5, 30),
         stem="A veterinarian recommends that each day a certain rabbit should eat {m} "
              "calories per pound of the rabbit's weight, plus an additional {b} "
              "calories. Which equation represents this situation, where c is the total "
              "number of calories the veterinarian recommends the rabbit should eat "
              "each day if the rabbit's weight is x pounds?"),
    dict(dep="c", var="d", m=(2, 5), b=(3, 10),
         stem="A taxi ride costs ${b} to start plus ${m} for each mile driven. Which "
              "equation gives the total cost c, in dollars, of a ride that is d miles "
              "long?"),
    dict(dep="c", var="n", m=(15, 60), b=(25, 100, 5),
         stem="A gym charges a one-time fee of ${b} to join, plus ${m} for each month "
              "of membership. Which equation represents the total cost c, in dollars, "
              "of joining the gym and paying for n months?"),
]


def rate_plus_fixed(rng: random.Random, seed: int, *, ctx=None, m=None, b=None) -> Item:
    """A rate for each unit plus a fixed amount, written as c = mx + b."""
    i = rng.randrange(len(RATE_FIXED)) if ctx is None else ctx
    d = RATE_FIXED[i]
    M = q(m if m is not None else _span(rng, d["m"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    if M <= 0 or B <= 0 or M == B:
        raise ItemError("the rate and the fixed amount must differ")
    dep, var = d["dep"], d["var"]

    def opt(u, v):
        return (f"{dep} = {lin_text(u, v, var)}", sig("line", u, v))
    stem = d["stem"].format(m=numtext(M), b=numtext(B))
    key, ks = opt(M, B)
    wrong = [Mis("left out the fixed amount", opt(M, 0)),
             Mis("added the fixed amount to the rate, charging it once for every unit",
                 opt(M + B, 0)),
             Mis("swapped the rate and the fixed amount", opt(B, M)),
             Mis("subtracted the fixed amount instead of adding it", opt(M, -B))]
    why = (f"{numtext(M)} for each of the {var} units is {coef_text(M, var)}, and the "
           f"{numtext(B)} is added once, whatever {var} is.")
    P = {"kind": "le2_rate_fixed", "m": _r(M), "b": _r(B)}
    return text_item("le2.rate_plus_fixed", "an equation for a situation", "easy", seed,
                     stem, key, ks, wrong, rng, P, why)


# ================================================== le2.line_slope_point

NAMES = ["j", "k", "m", "n", "p", "r", "s", "t"]


def line_slope_point(rng: random.Random, seed: int, *, ask=None, m=None, x1=None,
                     y1=None, b=None, name=None, style=None, which=None,
                     wrongs=None) -> Item:
    """The line with a given slope through a given point, or its constants."""
    ask = ask or rng.choice(["point", "point", "rate", "coef"])
    name = name or rng.choice(NAMES)

    if ask == "coef":
        M = q(m) if m is not None else q(rng.choice([rng.randint(2, 12),
                                                     rng.randint(-12, -2)]))
        Bv = q(b) if b is not None else q(rng.choice([rng.randint(2, 20),
                                                      rng.randint(-20, -2)]))
        which = which or rng.choice(["p", "r"])
        if M == Bv or M == 0 or Bv == 0:
            raise ItemError("the slope and the intercept must differ")
        stem = (f"A line in the xy-plane has a slope of {numtext(M)} and passes through "
                f"the point (0, {numtext(Bv)}). The equation y = px + r defines the "
                f"line, where p and r are constants. What is the value of {which} ?")
        key = M if which == "p" else Bv
        other = Bv if which == "p" else M
        keyx = ex(key)
        why = ("In y = px + r the number multiplying x is the slope and r is where the "
               f"line meets the y-axis, so p = {numtext(M)} and r = {numtext(Bv)}.")
        P = {"kind": "le2_line_point", "ask": ask, "m": _r(M), "b": _r(Bv),
             "which": which}
        return Item("le2.line_slope_point", "the equation of a line", "easy", seed,
                    stem, "spr", keyx, keyx.gridin(), why, params=P,
                    spr_mistakes=gridin_mistakes(keyx, [
                        Mis("gave the other constant", ex(other)),
                        Mis("changed the sign of the constant", ex(-key)),
                        Mis("added the slope and the intercept", ex(M + Bv)),
                    ]))

    if ask == "rate":
        M = q(m) if m is not None else q(rng.choice([rng.randint(2, 12),
                                                     rng.randint(-9, -2)]))
    else:
        M = q(m) if m is not None else q(rng.choice(
            [rng.randint(2, 9), rng.randint(-9, -2),
             Q(rng.choice([1, 1, 2]), rng.randint(3, 7)) * rng.choice([1, -1])]))
    X1 = q(x1) if x1 is not None else q(rng.choice([rng.randint(1, 9),
                                                    rng.randint(-6, -1)]))
    Y1 = q(y1) if y1 is not None else q(rng.randint(-15, 25))
    Bv = Y1 - M * X1
    if M == 0 or X1 == 0 or Bv == 0 or Bv == M:
        raise ItemError("the point must be off the y-axis and the line must miss the "
                        "origin")
    if x1 is None and Bv.denominator != 1:
        raise ItemError("a drawn point keeps the intercept a whole number")
    if ask == "rate" and M.denominator != 1:
        raise ItemError("the rate sentence counts whole steps")
    style = style or ("over" if M.denominator != 1 and rng.random() < 0.5 else "paren")
    pr = over_lin if style == "over" else lin_text

    def opt(u, v):
        return (f"y = {pr(u, v)}", sig("line", u, v))
    if ask == "point":
        stem = (f"Line {name} in the xy-plane has a slope of {numtext(M)} and passes "
                f"through the point ({numtext(X1)}, {numtext(Y1)}). Which equation "
                f"defines line {name} ?")
    else:
        move = (f"increases by {numtext(M)}" if M > 0 else f"decreases by {numtext(-M)}")
        stem = (f"The relationship between two variables, x and y, is linear. For every "
                f"increase in the value of x by 1, the value of y {move}. When the value "
                f"of x is {numtext(X1)}, the value of y is {numtext(Y1)}. Which equation "
                f"represents this relationship?")
    key, ks = opt(M, Bv)
    pool = {
        "swap": Mis("found the y-intercept, then swapped it with the slope",
                    opt(Bv, M)),
        "coords": Mis("used the point's two coordinates as the slope and the "
                      "y-intercept", opt(X1, Y1)),
        "y1_int": Mis("used the point's y-coordinate as the y-intercept, though the "
                      "point is not on the y-axis", opt(M, Y1)),
        "x1_slope": Mis("used the x-coordinate as the slope and the slope as the "
                        "y-intercept", opt(X1, M)),
        "back_wrong": Mis("added the slope times the x-coordinate to the "
                          "y-coordinate instead of subtracting it",
                          opt(M, Y1 + M * X1)),
        "negm": Mis("changed the sign of the slope", opt(-M, Bv)),
    }
    order = wrongs or ["swap", "coords", "y1_int", "x1_slope", "back_wrong", "negm"]
    wrong = [pool[k] for k in order if k in pool] + \
            [v for k, v in pool.items() if k not in order]
    why = (f"Putting the point into y = {numtext(M)}x + b gives {numtext(Y1)} = "
           f"{numtext(M)}({numtext(X1)}) + b, so b = {numtext(Bv)}.")
    P = {"kind": "le2_line_point", "ask": ask, "m": _r(M), "x1": _r(X1), "y1": _r(Y1)}
    return text_item("le2.line_slope_point", "the equation of a line", "medium", seed,
                     stem, key, ks, wrong, rng, P, why)


# ================================================== le2.intercept_fraction_form

def _frac_term(n, d, var) -> str:
    """'3x/7', 'x/7'."""
    return f"{'' if n == 1 else n}{var}/{d}"


def intercept_fraction_form(rng: random.Random, seed: int, *, a=None, d1=None, b=None,
                            d2=None, c=None, s=None, ask=None) -> Item:
    """An intercept of ax/d1 = s(by/d2) + c, where the fractions have to be undone."""
    ask = ask or rng.choice(["y", "y", "x"])
    A = int(a if a is not None else rng.randint(1, 9))
    D1 = int(d1 if d1 is not None else rng.randint(2, 9))
    B = int(b if b is not None else rng.randint(1, 9))
    D2 = int(d2 if d2 is not None else rng.randint(2, 9))
    Cc = q(c if c is not None else rng.choice([rng.randint(2, 30), rng.randint(-30, -2)]))
    S = int(s if s is not None else rng.choice([-1, 1]))
    if gcd(A, D1) != 1 or gcd(B, D2) != 1 or A == D1 or B == D2:
        raise ItemError("each printed fraction must be in lowest terms and not 1")
    eq = (f"{_frac_term(A, D1, 'x')} = {MINUS if S < 0 else ''}{_frac_term(B, D2, 'y')} "
          f"+ {numtext(Cc)}") if Cc > 0 else \
         (f"{_frac_term(A, D1, 'x')} = {MINUS if S < 0 else ''}{_frac_term(B, D2, 'y')} "
          f"{MINUS} {numtext(-Cc)}")
    yk = -Cc * D2 / (S * B)
    xk = Cc * D1 / A
    if ask == "y":
        key = yk
        stem = (f"What is the y-coordinate of the y-intercept of the graph of {eq} in "
                f"the xy-plane?")
        routes = [Mis("multiplied by the coefficient of y instead of dividing by it",
                      ex(-Cc * B / (S * D2))),
                  Mis("lost the sign of the y term when moving it across", ex(-yk)),
                  Mis("found the x-intercept instead", ex(xk)),
                  Mis("divided by the number multiplying y but ignored the denominator "
                      "under it", ex(-Cc / (S * B)))]
        why = (f"On the y-axis x = 0, so the left side is 0 and "
               f"{MINUS if S < 0 else ''}{B}y/{D2} has to cancel the {numtext(Cc)}; "
               f"that makes y = {numtext(yk)}.")
    else:
        key = xk
        stem = (f"What is the x-coordinate of the x-intercept of the graph of {eq} in "
                f"the xy-plane?")
        routes = [Mis("multiplied by the coefficient of x instead of dividing by it",
                      ex(Cc * A / D1)),
                  Mis("changed the sign of the intercept", ex(-xk)),
                  Mis("found the y-intercept instead", ex(yk)),
                  Mis("divided by the number multiplying x but ignored the denominator "
                      "under it", ex(Cc / A))]
        why = (f"On the x-axis y = 0, so the y term vanishes and {A}x/{D1} = "
               f"{numtext(Cc)}, which makes x = {numtext(xk)}.")
    keyx = ex(key)
    if key == 0 or len(keyx.gridin()) > 6:
        raise ItemError("the intercept does not fit a grid-in")
    P = {"kind": "le2_frac_intercept", "ask": ask, "a": A, "d1": D1, "b": B, "d2": D2,
         "c": _r(Cc), "s": S}
    return Item("le2.intercept_fraction_form", "the intercepts of a line", "hard", seed,
                stem, "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, routes))


# ================================================== le2.table_context_standard

TABLE_STD = [
    dict(v=("c", "p"), head=["Number of cars", "Maximum number of passengers and crew"],
         m=(40, 80), b=(2, 15), x=(2, 12), one="car",
         stem="The table shows the linear relationship between the number of cars, c, "
              "on a commuter train and the maximum number of passengers and crew, p, "
              "that the train can carry. Which equation represents the linear "
              "relationship between c and p ?"),
    dict(v=("t", "s"), head=["Number of tables", "Number of seats"],
         m=(6, 12), b=(2, 12), x=(3, 20), one="table",
         stem="The table shows the linear relationship between the number of tables, "
              "t, set up in a banquet hall and the number of seats, s, available in "
              "the hall. Which equation represents the linear relationship between t "
              "and s ?"),
    dict(v=("w", "d"), head=["Number of weeks", "Amount in account (dollars)"],
         m=(10, 50, 5), b=(20, 300, 10), x=(1, 20), one="week",
         stem="The table shows the linear relationship between the number of weeks, "
              "w, since Ana opened a savings account and the amount of money, d, in "
              "dollars, in the account. Which equation represents the linear "
              "relationship between w and d ?"),
]


def table_context_standard(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                           xs=None) -> Item:
    """A situation table whose rule is printed as mx - y = -b in its own letters."""
    i = rng.randrange(len(TABLE_STD)) if ctx is None else ctx
    d = TABLE_STD[i]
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
    P = {"kind": "le2_table_std", "xs": [_r(x) for x in XS], "ys": [_r(y) for y in YS]}
    return text_item("le2.table_context_standard", "an equation from a table", "medium",
                     seed, d["stem"], key, ks, wrong, rng, P, why, table=table)


# ================================================== le2.table_symbolic_equation

K_PATTERNS = [(-2, -1, 1), (-1, 1, 2), (1, 2, 4), (-3, -1, 1), (0, 1, 3), (-2, 1, 2)]


def _s_cell(k: int) -> str:
    if k == 0:
        return "0"
    if abs(k) == 1:
        return f"{MINUS if k < 0 else ''}s"
    return f"{numtext(k)}s"


def table_symbolic_equation(rng: random.Random, seed: int, *, ks=None, d=None,
                            b=None) -> Item:
    """Inputs that are multiples of a constant s: the equation keeps s in it."""
    KS = list(ks) if ks is not None else list(rng.choice(K_PATTERNS))
    D = int(d if d is not None else rng.randint(2, 9))
    Bv = int(b if b is not None else rng.randint(6, 40))
    if D < 2 or Bv == D or len(set(KS)) != 3:
        raise ItemError("the drop and the constant must differ")
    YS = [Bv - D * k for k in KS]
    table = [["x", "y"]] + [[_s_cell(k), numtext(y)] for k, y in zip(KS, YS)]
    stem = ("The table shows three values of x and their corresponding values of y, "
            "where s is a constant. There is a linear relationship between x and y. "
            "Which of the following equations represents this relationship?")
    dx = coef_text(D, "x")
    dy = coef_text(D, "y")
    key = f"{dx} + sy = {numtext(Bv)}s"
    wrong = [Mis("swapped the coefficients of x and y",
                 (f"sx + {dy} = {numtext(Bv)}s", sig("swap", D, Bv, 1))),
             Mis("cleared the fraction on the left but did not multiply the constant "
                 "by s", (f"{dx} + sy = {numtext(Bv)}", sig("sym", D, Bv, 0))),
             Mis("swapped the coefficients and did not multiply the constant by s",
                 (f"sx + {dy} = {numtext(Bv)}", sig("swap", D, Bv, 0))),
             Mis("read the outputs as rising, which changes the sign of the y term",
                 (f"{dx} {MINUS} sy = {numtext(Bv)}s", sig("neg", D, Bv, 1)))]
    why = (f"Each step of s in x takes {D} off y, so the slope is {MINUS}{D}/s, and at "
           f"x = 0 the table's pattern gives y = {Bv}. Multiplying y = {MINUS}({D}/s)x + "
           f"{Bv} through by s and moving the x term across gives the equation.")
    P = {"kind": "le2_table_sym_eq", "ks": KS, "ys": YS}
    return text_item("le2.table_symbolic_equation", "a table with a constant in it",
                     "hard", seed, stem, key, sig("sym", D, Bv, 1), wrong, rng, P, why,
                     table=table)


# ================================================== le2.coef_gap_mcq

GAP = [
    dict(v=("S", "C"), a=(20, 90, 10), b=(30, 120, 10), n=(2, 12),
         stem="At a state fair, attendees can win tokens that are worth a different "
              "number of points depending on the shape. One attendee won S square "
              "tokens and C circle tokens worth a total of {c} points. The equation "
              "{eq} represents this situation. How many more points is a circle token "
              "worth than a square token?",
         big="a circle token", small="a square token", unit="points",
         bigs="circle tokens", smalls="square tokens"),
    dict(v=("p", "h"), a=(8, 16), b=(18, 35), n=(10, 80),
         stem="A bookstore sells a novel in paperback and in hardcover. Last week the "
              "store sold p paperback copies and h hardcover copies of the novel for a "
              "total of ${c}. The equation {eq} represents this situation. How many "
              "more dollars does a hardcover copy cost than a paperback copy?",
         big="a hardcover copy", small="a paperback copy", unit="dollars",
         bigs="hardcover copies", smalls="paperback copies"),
    dict(v=("x", "y"), a=(20, 40), b=(45, 80), n=(5, 40),
         stem="A delivery truck carries crates of apples and crates of melons with a "
              "total weight of {c} pounds. The equation {eq} represents this situation, "
              "where x is the number of crates of apples and y is the number of crates "
              "of melons on the truck. How many more pounds does a crate of melons "
              "weigh than a crate of apples?",
         big="a crate of melons", small="a crate of apples", unit="pounds",
         bigs="crates of melons", smalls="crates of apples"),
]


def coef_gap_mcq(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                 wrongs=None) -> Item:
    """How much more the second item is worth than the first, read off the equation."""
    i = rng.randrange(len(GAP)) if ctx is None else ctx
    d = GAP[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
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
                       ex(A + B))}
    order = wrongs or ["rest", "big", "small", "sum"]
    mistakes = [pool[k] for k in order if k in pool]
    mistakes = [m for m in mistakes if float(m.value) > 0 and m.value != ex(key)]
    if len({m.value for m in mistakes}) < 3:
        raise ItemError("too few distinct wrong answers")
    why = (f"{u} counts {d['smalls']} and {v} counts {d['bigs']}, so {numtext(A)} and "
           f"{numtext(B)} are the amounts for one of each; the difference is "
           f"{numtext(key)} {d['unit']}.")
    P = {"kind": "le2_coef_gap", "a": _r(A), "b": _r(B), "c": _r(C)}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True,
                                             fillers="shift",
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.coef_gap_mcq", "reading a coefficient", "medium", seed, stem, "mcq",
                ex(key), letter, why, choices, reasons, latex, params=P)


# ================================================== le2.parallel_through

def parallel_through(rng: random.Random, seed: int, *, frame=None, m=None, c=None,
                     b=None, given=None, other=None, wrongs=None) -> Item:
    """The line parallel to a given one that crosses the y-axis at (0, b)."""
    frame = rng.randrange(2) if frame is None else frame
    M = q(m) if m is not None else q(rng.choice([rng.randint(2, 9), rng.randint(-9, -2)]))
    Cc = q(c) if c is not None else q(rng.choice([rng.randint(1, 12), rng.randint(-12, -1)]))
    Bv = q(b) if b is not None else q(rng.choice([rng.randint(2, 12), rng.randint(-12, -2)]))
    if M == 0 or Bv == 0 or Bv == Cc or abs(Bv) == abs(M):
        raise ItemError("the new intercept must differ from the old one and the slope")
    given = given or rng.choice(NAMES)
    other = other or rng.choice([n for n in NAMES if n != given])
    line = f"y = {lin_text(M, Cc)}"
    if frame == 0:
        stem = (f"What is the equation of the line that passes through the point "
                f"(0, {numtext(Bv)}) and is parallel to the graph of {line} in the "
                f"xy-plane?")
    else:
        stem = (f"Line {given} is defined by {line}. Line {other} is parallel to line "
                f"{given} in the xy-plane and passes through the point (0, "
                f"{numtext(Bv)}). Which equation defines line {other}?")

    def opt(u, v):
        return (f"y = {lin_text(u, v)}", sig("line", u, v))
    pool = {
        "bslope": Mis("used the new y-intercept as the slope and left the constant out",
                      opt(Bv, 0)),
        "swap": Mis("swapped the slope and the new y-intercept", opt(Bv, M)),
        "noconst": Mis("kept the slope but left out the new y-intercept", opt(M, 0)),
        "negm": Mis("changed the sign of the slope, as for a perpendicular line",
                    opt(-M, Bv)),
        "negb_slope": Mis("used the opposite of the new y-intercept as the slope",
                          opt(-Bv, Bv)),
        "b_slope": Mis("used the new y-intercept as the slope as well", opt(Bv, Bv)),
        "oldint": Mis("kept the given line's own y-intercept", opt(M, Cc)),
    }
    order = wrongs or ["swap", "oldint", "negm", "noconst", "bslope", "b_slope",
                       "negb_slope"]
    wrong = [pool[k] for k in order if k in pool] + \
            [v for k, v in pool.items() if k not in order]
    key, ks = opt(M, Bv)
    why = (f"Parallel lines share a slope, so the new line also has slope {numtext(M)}, "
           f"and it crosses the y-axis at {numtext(Bv)}.")
    P = {"kind": "le2_par_through", "m": _r(M), "c": _r(Cc), "b": _r(Bv)}
    return text_item("le2.parallel_through", "a line parallel to another", "easy", seed,
                     stem, key, ks, wrong, rng, P, why)


# ================================================== le2.model_rates

RATES = [
    dict(v=("d", "w"), style="over", a=(1, 1), b=(2, 3), c=(10, 60),
         stem="In a chess tournament, each participant earns {a} {apt} for each game the "
              "participant plays that ends in a draw and {b} points for each game the "
              "participant wins. A certain participant in this tournament has earned "
              "{c} points. Which equation represents this situation, where d represents "
              "the number of games this participant has played that ended in a draw "
              "and w represents the number of games this participant has won?",
         what="points", un="draws", vn="wins"),
    dict(v=("w", "r"), style="paren", a=(2, 4), b=(5, 9), c=(6, 40),
         stem="Jay walks at a speed of {a} miles per hour and runs at a speed of {b} "
              "miles per hour. He walks for w hours and runs for r hours for a combined "
              "total of {c} miles. Which equation represents this situation?",
         what="miles", un="hours of walking", vn="hours of running"),
    dict(v=("m", "n"), style="paren", a=(4, 12), b=(13, 30), c=(40, 400),
         stem="A bakery's small oven bakes {a} loaves of bread per hour and its large "
              "oven bakes {b} loaves per hour. One day the small oven ran for m hours "
              "and the large oven ran for n hours, and together they baked {c} loaves. "
              "Which equation represents this situation?",
         what="loaves", un="hours of the small oven", vn="hours of the large oven"),
]


def model_rates(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                wrongs=None) -> Item:
    """Two rates, each times its own count, adding to a total."""
    i = rng.randrange(len(RATES)) if ctx is None else ctx
    d = RATES[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    C = q(c if c is not None else _span(rng, d["c"]))
    if A <= 0 or B <= A:
        raise ItemError("the second rate is the larger")
    u, v = d["v"]
    pc = over_coef if d["style"] == "over" else coef_text

    def opt(p_, q_, r_, tag="std"):
        return (f"{pc(p_, u)} + {pc(q_, v)} = {numtext(r_)}", sig(tag, p_, q_, r_))
    stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C),
                            apt="point" if A == 1 else "points")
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
    P = {"kind": "le2_model_rates", "a": _r(A), "b": _r(B), "c": _r(C)}
    return text_item("le2.model_rates", "an equation for a situation", "easy", seed,
                     stem, key, ks, wrong, rng, P, why)


# ================================================== le2.table_from_graph

def _cols(xs, ys) -> str:
    return (f"x: {', '.join(numtext(x) for x in xs)}; "
            f"y: {', '.join(numtext(y) for y in ys)}")


def table_from_graph(rng: random.Random, seed: int, *, m=None, b=None, xs=None,
                     wrongs=None) -> Item:
    """A drawn line, and the table of values that comes off it."""
    M = q(m) if m is not None else q(rng.choice([1, 2, 3, 4, 5, -1, -2, -3, -4, -5]))
    Bv = q(b) if b is not None else q(rng.choice([rng.randint(1, 9), rng.randint(-9, -1)]))
    XS = [q(x) for x in xs] if xs is not None else \
        [q(v) for v in rng.choice([[0, 1, 2], [0, 1, 2], [0, 2, 4], [0, 1, 3]])]
    if M == 0 or Bv == 0 or M.denominator != 1:
        raise ItemError("the line must slope through lattice points and miss the origin")
    YS = [M * x + Bv for x in XS]
    on = [x for x in range(-8, 9) if abs(M * x + Bv) <= 10]
    if not set(XS) <= set(on):
        raise ItemError("the marked points must fit on the grid")
    lo, hi = min(on), max(on)
    ylo = int(min(M * lo + Bv, M * hi + Bv))
    yhi = int(max(M * lo + Bv, M * hi + Bv))
    fig = coordinate_grid(min(lo, 0) - 1, max(hi, 0) + 1, min(ylo, 0) - 1,
                          max(yhi, 0) + 1, points=[(int(x), int(y)) for x, y in zip(XS, YS)],
                          segments=[((lo, int(M * lo + Bv)), (hi, int(M * hi + Bv)))])
    stem = ("The graph shows the linear relationship between x and y. Which table gives "
            "three values of x and their corresponding values of y for this "
            "relationship?")

    def opt(vals):
        return (_cols(XS, vals), sig("cols", *XS, *vals))
    neg = [-M * x + Bv for x in XS]
    pool = {
        "negm": Mis("read the line as falling where it rises, or rising where it falls",
                    opt(neg)),
        "origin": Mis("wrote 0 for y at the first input, as though the line passed "
                      "through the origin", opt([0] + YS[1:])),
        # trap name corrected (meeting 2026-12-07 task 5): the first row is 0, the
        # others are the wrong-sign line's, so no single walk from the origin gives it
        "origin_negm": Mis(f"wrote 0 for y at x = {numtext(XS[0])} and read the line as "
                           f"{'falling' if M > 0 else 'rising'} for the other rows",
                           opt([0] + neg[1:])),
        "nob": Mis("left out the y-intercept", opt([M * x for x in XS])),
        "swap": Mis("swapped the slope and the y-intercept",
                    opt([Bv * x + M for x in XS])),
    }
    order = wrongs or ["negm", "origin", "origin_negm", "nob", "swap"]
    wrong = [pool[k] for k in order if k in pool] + \
            [v for k, v in pool.items() if k not in order]
    move = f"rises {numtext(M)}" if M > 0 else f"falls {numtext(-M)}"
    why = (f"The line crosses the y-axis at {numtext(Bv)} and {move} for every 1 it "
           f"moves to the right, so the points on it at x = "
           f"{', '.join(numtext(x) for x in XS)} have y = "
           f"{', '.join(numtext(y) for y in YS)}.")
    P = {"kind": "le2_table_graph", "m": _r(M), "b": _r(Bv), "xs": [_r(x) for x in XS],
         "seg": [[lo, int(M * lo + Bv)], [hi, int(M * hi + Bv)]]}
    return text_item("le2.table_from_graph", "a table from a graph", "medium", seed, stem,
                     _cols(XS, YS), sig("cols", *XS, *YS), wrong, rng, P, why, figure=fig)


# ================================================== le2.graph_budget_equation

BUDGET = [
    dict(xl="Company A", yl="Company B", xi=(20, 100, 5), yi=(10, 60, 5),
         price=(5, 120),
         stem="The graph shows the relationship between the number of shares of stock "
              "from Company A, x, and the number of shares of stock from Company B, y, "
              "that Simone can purchase. Which equation could represent this "
              "relationship?"),
    dict(xl="Lawn tickets", yl="Reserved-seat tickets", xi=(20, 80, 2), yi=(10, 50, 2),
         price=(10, 90),
         stem="The graph shows the possible numbers of lawn tickets, x, and "
              "reserved-seat tickets, y, that a club can buy for a concert with the "
              "money it has raised. Which equation could represent this relationship?"),
    dict(xl="Bags of mulch", yl="Bags of soil", xi=(20, 90, 5), yi=(10, 60, 5),
         price=(2, 15),
         stem="The graph shows the possible numbers of bags of mulch, x, and bags of "
              "soil, y, that a landscaper can buy for a project. Which equation could "
              "represent this relationship?"),
]


def graph_budget_equation(rng: random.Random, seed: int, *, ctx=None, xi=None, yi=None,
                          total=None, wrongs=None) -> Item:
    """A budget line from (xi, 0) to (0, yi), and the equation px + qy = T behind it."""
    i = rng.randrange(len(BUDGET)) if ctx is None else ctx
    d = BUDGET[i]
    XI = int(xi if xi is not None else _span(rng, d["xi"]))
    YI = int(yi if yi is not None else _span(rng, d["yi"]))
    if abs(XI - YI) < 10 or XI < 2 or YI < 2:
        raise ItemError("the two intercepts must differ by a gridline, or the swapped "
                        "equation looks the same on the graph")
    step = XI * YI // gcd(XI, YI)
    T = q(total) if total is not None else q(step * rng.randint(1, 8))
    PX, PY = T / XI, T / YI
    lo, hi = d["price"]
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
    P = {"kind": "le2_graph_budget", "xi": XI, "yi": YI, "t": _r(T)}
    return text_item("le2.graph_budget_equation", "an equation from a combinations "
                     "graph", "medium", seed, d["stem"], key, sig("std", PX, PY, T),
                     wrong, rng, P, why, figure=fig)


# ================================================== le2.interpret_constant_alt1

TERMS = [
    dict(lo=2, hi=9,
         stem="{p} made {c} cups of vegetable broth. {p} then filled x small jars and y "
              "large jars with all the vegetable broth he made. The equation {eq} "
              "represents this situation. Which is the best interpretation of {t} in "
              "this context?",
         count="The number of {size} jars {p} filled",
         amount="The total number of cups of vegetable broth in the {size} jars",
         who="Keenan", box="jars", one="jar"),
    dict(lo=1, hi=5,
         stem="A painter mixed {c} gallons of paint and poured all of it into x small "
              "cans and y large cans. The equation {eq} represents this situation. "
              "Which choice is the best interpretation of {t} in this context?",
         count="The number of {size} cans the painter filled",
         amount="The total number of gallons of paint in the {size} cans",
         who="the painter", box="cans", one="can"),
    dict(lo=10, hi=40,
         stem="A farmer picked {c} pounds of apples and packed all of them into x small "
              "boxes and y large boxes. The equation {eq} represents this situation. "
              "What is the best interpretation of {t} in this context?",
         count="The number of {size} boxes the farmer packed",
         amount="The total number of pounds of apples in the {size} boxes",
         who="the farmer", box="boxes", one="box"),
]


def interpret_constant_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                            c=None, which=None) -> Item:
    """What a whole term ax or by stands for: an amount, not a count."""
    i = rng.randrange(len(TERMS)) if ctx is None else ctx
    d = TERMS[i]
    A = q(a if a is not None else rng.randint(d["lo"], d["hi"]))
    B = q(b if b is not None else rng.randint(d["lo"], d["hi"]))
    # "all the broth": the total is what some whole numbers of each size hold
    C = q(c) if c is not None else A * rng.randint(1, 12) + B * rng.randint(1, 12)
    which = which or rng.choice(["y", "y", "x"])
    if A <= 0 or 4 * B < 5 * A:
        raise ItemError("the large containers have to hold clearly more than the small "
                        "ones")
    term = f"{numtext(B if which == 'y' else A)}{which}"
    eq = std_text(A, B, C, "x", "y")
    stem = d["stem"].format(p=d["who"], c=numtext(C), eq=eq, t=term)

    def o(kind, var):
        size = "large" if var == "y" else "small"
        text = d[kind].format(size=size, p=d["who"])
        return text, sig(kind, var)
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
    P = {"kind": "le2_const_alt1", "mode": "term", "which": which, "a": _r(A),
         "b": _r(B), "c": _r(C)}
    return text_item("le2.interpret_constant_alt1", "reading a constant term", "easy",
                     seed, stem, key, ks, wrong, rng, P, why)


# ================================================== le2.substitute_alt1

SUBST_ALT = [
    dict(a=(3, 15), b=(3, 15), g=(2, 12), o=(2, 20), display=True,
         stem="The equation gives the possible combinations of the number of 2009 "
              "premium grade Log Cabin Pennies, x, and the number of 1996 select grade "
              "Lincoln Pennies, y, in a collection that is worth a total of ${c}. If "
              "there are {g} 1996 select grade Lincoln Pennies in the collection, how "
              "many 2009 premium grade Log Cabin Pennies are in the collection?",
         xs="coins", ys="coins"),
    dict(a=(5, 8), b=(2, 4), g=(4, 20), o=(4, 20), display=False,
         stem="The equation {eq} describes a full shelf of x large binders and y small "
              "binders, where each large binder is {a} centimeters wide, each small "
              "binder is {b} centimeters wide, and the shelf is {c} centimeters long. "
              "If the shelf holds {g} small binders, how many large binders does it "
              "hold?", xs="large binders", ys="small binders"),
    dict(a=(25, 60), b=(80, 200), g=(2, 15), o=(5, 40), display=True,
         stem="The given equation relates the number of chairs, x, and the number of "
              "desks, y, that a school bought for a total of ${c}. If the school bought "
              "{g} desks, how many chairs did it buy?", xs="chairs", ys="desks"),
]


def substitute_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                    given=None, other=None) -> Item:
    """A printed equation, the value of y, and x to be typed in."""
    i = rng.randrange(len(SUBST_ALT)) if ctx is None else ctx
    d = SUBST_ALT[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    G = q(given if given is not None else _span(rng, d["g"]))
    O = q(other if other is not None else _span(rng, d["o"]))
    if A == B or A <= 0 or B <= 0 or G == O:
        raise ItemError("the two coefficients and the two counts must differ")
    C = A * O + B * G
    eq = std_text(A, B, C, "x", "y")
    stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C), g=numtext(G),
                            eq=eq)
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
    P = {"kind": "le2_substitute_alt1", "form": "standard", "solve": "x", "a": _r(A),
         "b": _r(B), "c": _r(C), "given": _r(G)}
    return Item("le2.substitute_alt1", "substituting into a two-variable equation",
                "easy", seed, stem, "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, mistakes))


# ================================================== le2.graph_unit_mass

UNIT_MASS = [
    # an M-type star is lighter than a K-type star, as in the official item
    dict(xl="Number of M-type stars", yl="Number of K-type stars", m=(300, 1500),
         n=(20, 100), xn="M-type star", yn="K-type star", unit="quettagrams",
         xns="M-type stars", yns="K-type stars", mass="mass", ratio=Q(23, 20),
         stem="A certain open star cluster contains M-type stars and K-type stars. The "
              "estimated total mass of M-type and K-type stars in this open star "
              "cluster is {T} quettagrams. The graph shown models the possible "
              "combinations of the number of M-type stars, x, and K-type stars, y, that "
              "could be in this open star cluster if all the M-type stars have the same "
              "estimated mass and all the K-type stars have the same estimated mass. "
              "Based on the graph, which of the following is closest to the estimated "
              "mass, in quettagrams, of each {ask} in this cluster?"),
    dict(xl="Number of small boxes", yl="Number of large boxes", m=(10, 60),
         n=(20, 100), xn="small box", yn="large box", unit="pounds",
         xns="small boxes", yns="large boxes", mass="weight", ratio=Q(7, 5),
         stem="The boxes loaded on a delivery truck have a total weight of {T} pounds. "
              "The graph shown models the possible combinations of the number of small "
              "boxes, x, and large boxes, y, that could be on the truck if all the small "
              "boxes have the same weight and all the large boxes have the same weight. "
              "Based on the graph, which of the following is closest to the weight, in "
              "pounds, of each {ask}?"),
]

# gridlines every GRID on both axes, as the official graph is drawn; a student
# reads an intercept to within a quarter of a gridline space
GRID, SLACK = 20, 5


def graph_unit_mass(rng: random.Random, seed: int, *, ctx=None, mx=None, my=None,
                    na=None, nb=None, ask=None, wrongs=None) -> Item:
    """The total divided by an intercept read off the graph, to the nearest choice."""
    i = rng.randrange(len(UNIT_MASS)) if ctx is None else ctx
    d = UNIT_MASS[i]
    MX = int(mx if mx is not None else _span(rng, d["m"]))
    MY = int(my if my is not None else _span(rng, d["m"]))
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
        # the official item's two large choices: each is one kind's share of the total
        # for a mix the graph does not mark, so only a source item asks for them
        "part_x": Mis(f"gave the total {w} of the {d['xns']} for one possible mix, not "
                      f"the {w} of one", ex(MX * NA)),
        "part_y": Mis(f"gave the total {w} of the {d['yns']} for one possible mix, not "
                      f"the {w} of one", ex(MY * NB)),
    }
    order = wrongs or ["other", "count", "sum"]
    mistakes = [pool[k] for k in order[:3]]
    opts = [key] + [float(m.value) for m in mistakes]
    if len(set(opts)) != 4 or min(opts) <= 0:
        raise ItemError("the four options must differ")
    # the reading guard: the total over the intercept, read to the nearest whole
    # number, sits close to the key and far from every other option; and a reading
    # anywhere within a quarter of a gridline still lands nearest the key
    if abs(est - key) > 0.02 * key or \
            min(abs(est - o) for o in opts if o != key) < 0.10 * key:
        raise ItemError("the estimate read off the graph does not single out the key")
    for r_ in (I_ask - SLACK, I_ask + SLACK):
        e_ = T / r_
        if min(abs(e_ - o) for o in opts if o != key) <= abs(e_ - key):
            raise ItemError("a reading within a quarter gridline picks another option")
    top = GRID * -(-max(XI, YI) // GRID)
    fig = chart_series([(0, YI), (XI, 0)], x0=0, x1=top, y0=0, y1=top, xstep=GRID,
                       ystep=GRID, xlabel=d["xl"], ylabel=d["yl"])
    name = d["xn"] if ask == "x" else d["yn"]
    stem = d["stem"].format(T=numtext(T), ask=name)
    why = (f"The line meets the {'horizontal' if ask == 'x' else 'vertical'} axis at "
           f"about {read}, which is the number of {own} when there are none of the other "
           f"kind; {numtext(T)} divided by {read} is about {est:,.0f}, and the closest "
           f"choice is {numtext(key)}.")
    P = {"kind": "le2_unit_mass", "ask": ask, "mx": MX, "my": MY, "na": NA, "nb": NB}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True,
                                             fillers="shift",
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.graph_unit_mass", "a unit amount from a combinations graph", "hard",
                seed, stem, "mcq", ex(key), letter, why, choices, reasons, latex,
                figure=fig, params=P)
