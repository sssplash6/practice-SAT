"""Difficulty depth for Linear Equations in Two Variables (wave m2, D).

The topic drew 24% hard against a 30% floor, and the official hard items show
the skills below at that tier where the bank's own templates only asked them at
easy or medium, or asked them in one shape. Each tier variant keeps its parent's
mathematics and its named wrong answers and adds the mistakes the harder
structure invites; the two new kinds are modelled on official hard items no
template covered. Nothing here is called by an original template, and nothing
here edits a helper an original template uses.

hard
  le2.parallel_perpendicular_hard1  the line through a point off the y-axis that is
                                    perpendicular (or parallel) to a line in standard
                                    form (3.9, 3.13, 3.21)
  le2.parallel_perpendicular_hard2  the constant that makes two lines perpendicular
                                    or parallel (3.21, 3.1)
  le2.which_table_hard1             the table of an equation with two fractional
                                    coefficients (3.14)
  le2.intercepts_hard1              a constant fixed by how the two intercepts are
                                    related (3.18, 3.8)
  le2.graph_combinations_hard1      the second rate, from a combinations graph and
                                    the first rate (3.7, 3.4)
  le2.interpret_coefficient_hard1   per-item amounts recovered from an equation solved
                                    for one variable (3.16)
  le2.slope_two_points_hard1        a value on the perpendicular to a drawn line
                                    (3.22, 3.2)
  le2.model_rates_hard1             two rates whose time unit is not the counts' unit
                                    (3.7, with 2.4's unit change)
  le2.translate_intercept           the x-intercept of a vertically translated line
                                    in standard form (new kind; 3.15, 3.19)
medium
  le2.model_standard_med1           per-unit amounts that are products (2.14, 2.7)
  le2.model_percent_med1            a mixture whose total amount is x + y (1.34 and
                                    1.12, easy, with the total left as x + y;
                                    written as model_percent_hard1, relabelled
                                    medium in review)
  le2.rate_plus_fixed_med1          a rate and a fixed amount from two totals (2.3)
  le2.interpret_constant_alt1_med1  what C - by or (C - by)/a means (2.20, 2.12)
  le2.interpret_excess_med1         what y - k or (y - k)/a means in y - ax = k (2.12)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import gcd

from ....expr import sign_join
from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, gridin_mistakes
from ....plot import _ticks, line_graph
from ..common import (MINUS, _hands_the_key_over, coef_text, dec, ex, lin_text,
                      numtext, point_text, q, sig,
                      signed_join, signed_join_term, std_text, text_item)
from .bb import NAMES, _r, _span, over_coef

__all__ = ["parallel_perpendicular_hard1", "parallel_perpendicular_hard2",
           "which_table_hard1", "intercepts_hard1", "graph_combinations_hard1",
           "interpret_coefficient_hard1", "slope_two_points_hard1", "model_rates_hard1",
           "model_percent_med1", "translate_intercept", "model_standard_med1",
           "rate_plus_fixed_med1", "interpret_constant_alt1_med1",
           "interpret_excess_med1"]


def _guarded(item: Item) -> Item:
    """Refuse a draw whose four printed options give the key away by their looks
    (the gate's structure check), which `text_item` can only avoid when the pool
    holds a trio that does not."""
    if _hands_the_key_over(item.choices, item.answer):
        raise ItemError("the printed options would hand the key over")
    return item


def _nz(rng, lo, hi) -> int:
    """A whole number from lo..hi or -hi..-lo, never zero."""
    return rng.choice([rng.randint(lo, hi), -rng.randint(lo, hi)])


def _std_line(A, B, C, layout: str) -> str:
    """'3x + 4y = 12', '4y + 3x = 12' or '3x + 4y − 12 = 0'."""
    if layout == "yx":
        return std_text(B, A, C, "y", "x")
    if layout == "zero":
        left = signed_join_term(coef_text(A, "x"), B, "y")
        return f"{signed_join(left, -q(C))} = 0"
    return std_text(A, B, C, "x", "y")


# ================================================== le2.parallel_perpendicular_hard1

PP_FRAMES = [
    "In the xy-plane, line {g} is defined by {line}. Line {o} is {rel} to line {g} and "
    "passes through the point {pt}. Which equation defines line {o}?",
    "Line {g} in the xy-plane has the equation {line}. Line {o} passes through the point "
    "{pt} and is {rel} to line {g}. Which of the following is an equation of line {o}?",
    "The graph of {line} in the xy-plane is line {g}. Which equation defines the line "
    "that is {rel} to line {g} and passes through the point {pt}?",
]


def parallel_perpendicular_hard1(rng: random.Random, seed: int, *, relation=None, A=None,
                                 B=None, C=None, x1=None, y1=None, layout=None,
                                 frame=None, given=None, other=None) -> Item:
    """Slope from standard form, turned (or kept), then carried through a point that
    is not on the y-axis: three steps, each with its own way to go wrong."""
    relation = relation or rng.choice(["perpendicular", "perpendicular", "parallel"])
    Ac = q(A if A is not None else rng.randint(1, 9))      # printed positive, as the SAT does
    Bc = q(B if B is not None else _nz(rng, 1, 9))
    Cc = q(C if C is not None else _nz(rng, 1, 30))
    if abs(Ac) == abs(Bc) or Ac == 0 or Bc == 0:
        raise ItemError("a slope of 1 or -1 makes turning it no work")
    M = -Ac / Bc
    k = M if relation == "parallel" else -1 / M
    X1 = q(x1) if x1 is not None else q(k.denominator * rng.choice([1, 2, -1, -2, 3]))
    Y1 = q(y1 if y1 is not None else rng.randint(-12, 12))
    if X1 == 0:
        raise ItemError("the point must be off the y-axis")
    Bi = Y1 - k * X1
    if Bi == 0 or Bi == Y1 or abs(Bi) > 40:
        raise ItemError("the new line must miss the origin and keep a readable intercept")
    layout = layout or rng.choice(["std", "std", "yx", "zero"])
    line = _std_line(Ac, Bc, Cc, layout)
    g = given or rng.choice(NAMES)
    o = other or rng.choice([n for n in NAMES if n != g])
    fr = rng.randrange(len(PP_FRAMES)) if frame is None else frame

    def opt(s, b):
        return (f"y = {lin_text(s, b)}", sig("line", s, b))
    turned = M if relation == "perpendicular" else -1 / M
    pool = {
        "same": Mis("used the given line's own slope instead of the perpendicular one"
                    if relation == "perpendicular" else
                    "turned the slope perpendicular, though parallel lines share a slope",
                    opt(turned, Y1 - turned * X1)),
        "y1int": Mis("used the point's y-coordinate as the y-intercept, though the point "
                     "is not on the y-axis", opt(k, Y1)),
        "back": Mis("added the slope times the x-coordinate to the y-coordinate instead "
                    "of subtracting it", opt(k, Y1 + k * X1)),
        "negm": Mis("changed the sign of the given slope without inverting it"
                    if relation == "perpendicular" else
                    "changed the sign of the given slope", opt(-M, Y1 + M * X1)),
        "invm": Mis("inverted the given slope without changing its sign",
                    opt(1 / M, Y1 - X1 / M)),
        "coef": Mis("read the coefficient of x as the given line's slope",
                    opt(-1 / Ac if relation == "perpendicular" else Ac,
                        Y1 - (-1 / Ac if relation == "perpendicular" else Ac) * X1)),
    }
    order = ["same", "y1int", "back", "negm", "invm", "coef"]
    wrong = [pool[n] for n in order]
    key, ks = opt(k, Bi)
    stem = PP_FRAMES[fr].format(g=g, o=o, line=line, rel=relation, pt=point_text(X1, Y1))
    new = f"line {o}" if fr != 2 else "the new line"
    why = (f"Solved for y, line {g} has slope {numtext(M)}, so {new} has slope "
           f"{numtext(k)}. Through {point_text(X1, Y1)} that gives {numtext(Y1)} = "
           f"({numtext(k)})({numtext(X1)}) + b, so b = {numtext(Bi)}.")
    P = {"kind": "le2_par_perp_hard1", "relation": relation, "A": _r(Ac), "B": _r(Bc),
         "C": _r(Cc), "x1": _r(X1), "y1": _r(Y1)}
    return _guarded(text_item(
        "le2.parallel_perpendicular_hard1", "a line parallel or "
                     "perpendicular to another", "hard", seed, stem, key, ks, wrong, rng,
                     P, why))


# ================================================== le2.parallel_perpendicular_hard2

PP2_FRAMES = [
    "In the xy-plane, line {j} is defined by {eqj}, where {c} is a constant, and line "
    "{k} is defined by {eqk}. If line {j} is {rel} to line {k}, what is the value of "
    "{c}?",
    "Line {k} has the equation {eqk}. Line {j}, which has the equation {eqj}, where {c} "
    "is a constant, is {rel} to line {k} in the xy-plane. What is the value of {c}?",
]


def parallel_perpendicular_hard2(rng: random.Random, seed: int, *, relation=None,
                                 on=None, Ak=None, Bk=None, Ck=None, known=None, Cj=None,
                                 frame=None) -> Item:
    """The constant in one line's equation that makes it perpendicular or parallel to
    another line given in standard form."""
    relation = relation or rng.choice(["perpendicular", "perpendicular", "parallel"])
    on = on or rng.choice(["x", "y"])
    A1 = q(Ak if Ak is not None else rng.randint(1, 9))
    B1 = q(Bk if Bk is not None else _nz(rng, 1, 9))
    C1 = q(Ck if Ck is not None else _nz(rng, 1, 30))
    K2 = q(known if known is not None else _nz(rng, 2, 12))
    C2 = q(Cj if Cj is not None else _nz(rng, 1, 30))
    if abs(A1) == abs(B1):
        raise ItemError("a slope of 1 or -1 makes the two conditions look alike")
    mk = -A1 / B1
    target = mk if relation == "parallel" else -1 / mk

    def solve(slope):
        """The constant that gives line j this slope."""
        if slope == 0:
            return None
        return -slope * K2 if on == "x" else -K2 / slope
    key = solve(target)
    if key is None or key == 0 or abs(key) > 60 or key.denominator > 9:
        raise ItemError("the constant must be a small, typed-in number")
    keyx = ex(key)
    if len(keyx.gridin()) > 6:
        raise ItemError("the constant does not fit a grid-in")
    c = "a" if on == "x" else "b"
    if on == "x":
        left = sign_join([f"{c}x", coef_text(K2, "y")])
        Aj, Bj = key, K2
    else:
        left = sign_join([coef_text(K2, "x"), f"{c}y"])
        Aj, Bj = K2, key
    if relation == "parallel" and C2 / Bj == C1 / B1:
        raise ItemError("parallel lines here must be two different lines")
    eqj = f"{left} = {numtext(C2)}"
    eqk = std_text(A1, B1, C1, "x", "y")
    j = rng.choice(NAMES)
    k = rng.choice([n for n in NAMES if n != j])
    fr = rng.randrange(len(PP2_FRAMES)) if frame is None else frame
    stem = PP2_FRAMES[fr].format(j=j, k=k, c=c, eqj=eqj, eqk=eqk, rel=relation)
    other = mk if relation == "perpendicular" else -1 / mk
    routes = [
        Mis("used the condition for parallel lines" if relation == "perpendicular" else
            "used the condition for perpendicular lines", solve(other)),
        Mis("inverted line " + k + "'s slope without changing its sign"
            if relation == "perpendicular" else
            "gave line " + j + " the opposite of line " + k + "'s slope", solve(1 / mk)
            if relation == "perpendicular" else solve(-mk)),
        Mis("changed the sign of line " + k + "'s slope without inverting it"
            if relation == "perpendicular" else
            "gave line " + j + " the reciprocal of line " + k + "'s slope",
            solve(-mk) if relation == "perpendicular" else solve(1 / mk)),
        Mis(f"set the coefficient of {on} equal to its coefficient in line {k}'s "
            f"equation", A1 if on == "x" else B1),
    ]
    routes = [Mis(m.reason, ex(m.value)) for m in routes if m.value is not None]
    if on == "x":
        jslope = f"{MINUS if K2 > 0 else ''}{c}/{numtext(abs(K2))}"
    else:
        jslope = f"{MINUS if K2 > 0 else ''}{numtext(abs(K2))}/{c}"
    why = (f"Line {k} has slope {numtext(mk)}, so line {j} needs slope "
           f"{numtext(target)}. Line {j}'s slope is {jslope}, and setting that equal to "
           f"{numtext(target)} gives {c} = {numtext(key)}.")
    P = {"kind": "le2_par_perp_hard2", "relation": relation, "on": on, "Ak": _r(A1),
         "Bk": _r(B1), "Ck": _r(C1), "known": _r(K2), "Cj": _r(C2)}
    return Item("le2.parallel_perpendicular_hard2", "a line parallel or perpendicular "
                "to another", "hard", seed, stem, "spr", keyx, keyx.gridin(), why,
                params=P, spr_mistakes=gridin_mistakes(keyx, routes))


# ================================================== le2.which_table_hard1

WT_FRAMES = [
    "\nWhich of the following lists of ordered pairs (x, y) gives three solutions to "
    "the given equation?",
    "\nEach choice lists three ordered pairs (x, y). In which choice is every pair a "
    "solution to the given equation?",
    "\nFor the given equation, which choice pairs three values of x with their "
    "corresponding values of y?",
]
WT_INPUTS = [[1, 2, 4], [0, 2, 4], [1, 3, 5], [2, 4, 6], [0, 1, 3], [1, 2, 3], [0, 3, 6]]


def _pairs_text(xs, ys) -> str:
    return ", ".join(point_text(x, y) for x, y in zip(xs, ys))


def which_table_hard1(rng: random.Random, seed: int, *, A=None, B=None, C=None, xs=None,
                      frame=None) -> Item:
    """(3/5)x + (3/4)y = 7 and four lists of pairs: two fractions to undo, and
    y-values that are fractions too."""
    Ac = q(A) if A is not None else Q(rng.randint(1, 8), rng.randint(2, 9))
    Bc = q(B) if B is not None else Q(rng.randint(1, 8), rng.randint(2, 9)) * \
        rng.choice([1, 1, -1])
    Cc = q(C if C is not None else _nz(rng, 2, 20))
    if Ac.denominator == 1 or Bc.denominator == 1 or Ac <= 0:
        raise ItemError("both coefficients are printed fractions, the first positive")
    if abs(Ac) == abs(Bc):
        raise ItemError("equal coefficients make the swapped table a second answer")
    XS = [q(v) for v in (xs if xs is not None else rng.choice(WT_INPUTS))]
    ys = [(Cc - Ac * x) / Bc for x in XS]
    if sum(1 for y in ys if y.denominator != 1) < 2:
        raise ItemError("the hard version keeps the y-values fractional")
    if any(y.denominator > 60 or abs(y) > 99 for y in ys):
        raise ItemError("the y-values must stay printable")
    L = Ac.denominator * Bc.denominator // gcd(Ac.denominator, Bc.denominator)
    cand = [
        ("invert", [(Cc - Ac * x) * Bc for x in XS],
         "multiplied by the coefficient of y instead of dividing by it"),
        ("clear", [(Cc - Ac * L * x) / (Bc * L) for x in XS],
         f"multiplied the left side by {L} to clear the fractions but left the right "
         f"side as it was"),
        ("signflip", [(Cc + Ac * x) / Bc for x in XS],
         "added the x term to the right-hand side instead of taking it off"),
        ("nodivide", [Cc - Ac * x for x in XS],
         "took the x term off the right-hand side but never divided by the coefficient "
         "of y"),
        ("dropA", [(Cc - x) / Bc for x in XS],
         "took the input itself off the right-hand side rather than the whole x term"),
        ("reversed", list(reversed(ys)),
         "paired the right y-values with the inputs in the wrong order"),
    ]
    wrong = [Mis(r, (_pairs_text(XS, v), sig("pairs", *XS, *v))) for _, v, r in cand
             if all(abs(y) < 1000 and y.denominator <= 200 for y in v)]
    eq = std_text(Ac, Bc, Cc, "x", "y")
    fr = rng.randrange(len(WT_FRAMES)) if frame is None else frame
    stem = eq + WT_FRAMES[fr]
    why = (f"Put each input into {eq} and solve for y: take the x term off the right "
           f"side, then divide by {numtext(Bc)}, which is the same as multiplying by "
           f"{numtext(1 / Bc)}.")
    P = {"kind": "le2_which_table_hard1", "A": _r(Ac), "B": _r(Bc), "C": _r(Cc),
         "xs": [_r(x) for x in XS]}
    return _guarded(text_item(
        "le2.which_table_hard1", "matching a table to an equation", "hard",
                     seed, stem, _pairs_text(XS, ys), sig("pairs", *XS, *ys), wrong, rng,
                     P, why))


# ================================================== le2.intercepts_hard1

INT_FRAMES = [
    "In the xy-plane, the graph of {eq}, where k is a constant, has an x-intercept of "
    "(a, 0) and a y-intercept of (0, b). If {rel}, what is the value of k?",
    "The line with equation {eq} in the xy-plane, where k is a constant, crosses the "
    "x-axis at (a, 0) and the y-axis at (0, b). If {rel}, what is the value of k?",
]


def intercepts_hard1(rng: random.Random, seed: int, *, on=None, known=None, C=None,
                     k=None, rel=None, frame=None) -> Item:
    """A constant in ax + ky = c fixed by a relation between the two intercepts."""
    on = on or rng.choice(["y", "y", "x"])
    K0 = q(known if known is not None else rng.randint(2, 12))
    Kv = q(k if k is not None else _nz(rng, 1, 15))
    if C is not None:
        Cc = q(C)
    else:
        # a whole-number multiple of both coefficients, so both intercepts are whole
        L = abs(int(K0)) * abs(int(Kv)) // gcd(abs(int(K0)), abs(int(Kv)))
        top = 120 // L
        if top < 1:
            raise ItemError("the intercepts would be too far out to print")
        Cc = q(L * rng.randint(1, top) * rng.choice([1, -1]))
    rel = rel or rng.choice(["ratio", "sum", "diff"])
    if Kv == K0 or Kv == 0:
        raise ItemError("the constant must differ from the known coefficient")
    A_, B_ = (K0, Kv) if on == "y" else (Kv, K0)
    a, b = Cc / A_, Cc / B_
    if a.denominator != 1 or b.denominator != 1 or a == b:
        raise ItemError("the intercepts are whole numbers and differ")
    if rel == "ratio":
        value = b / a
        if value.denominator > 9 or abs(value.numerator) > 20:
            raise ItemError("the ratio must be printed small")
        rtext = f"b/a = {numtext(value)}"
    elif rel == "sum":
        value = a + b
        rtext = f"a + b = {numtext(value)}"
    else:
        value = b - a
        rtext = f"b {MINUS} a = {numtext(value)}"
    if value == 0:
        raise ItemError("the relation must carry information")
    if on == "y":
        eq = f"{sign_join([coef_text(K0, 'x'), 'ky'])} = {numtext(Cc)}"
    else:
        eq = f"{sign_join(['kx', coef_text(K0, 'y')])} = {numtext(Cc)}"
    keyx = ex(Kv)
    known_icpt = a if on == "y" else b             # the intercept k does not touch
    asked_icpt = b if on == "y" else a
    routes = [Mis(f"found {'b' if on == 'y' else 'a'}, the intercept that depends on k, "
                  f"and stopped before finding k", ex(asked_icpt)),
              Mis(f"found {'a' if on == 'y' else 'b'}, the intercept that does not "
                  f"involve k", ex(known_icpt)),
              Mis("divided the intercept by the constant term instead of the constant "
                  "term by the intercept", ex(asked_icpt / Cc))]
    if rel == "ratio":
        upside = (K0 * value) if on == "y" else (K0 / value)
        routes.append(Mis("read the ratio upside down, as a/b", ex(upside)))
    elif rel == "diff":
        other_b = a - value if on == "y" else b + value
        if other_b != 0:
            routes.append(Mis("subtracted the intercepts in the other order",
                              ex(Cc / other_b)))
    fr = rng.randrange(len(INT_FRAMES)) if frame is None else frame
    stem = INT_FRAMES[fr].format(eq=eq, rel=rtext)
    which = "x" if on == "y" else "y"
    why = (f"Setting {'y' if on == 'y' else 'x'} = 0 gives the "
           f"{which}-intercept without k: {'a' if on == 'y' else 'b'} = "
           f"{numtext(known_icpt)}. Then {rtext} gives {'b' if on == 'y' else 'a'} = "
           f"{numtext(asked_icpt)}, and {numtext(Cc)} divided by that is k = "
           f"{numtext(Kv)}.")
    P = {"kind": "le2_intercepts_hard1", "on": on, "known": _r(K0), "C": _r(Cc),
         "rel": rel, "value": _r(value)}
    return Item("le2.intercepts_hard1", "the intercepts of a line", "hard", seed, stem,
                "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, routes))


# ================================================== le2.graph_combinations_hard1

COMBO_HARD = [
    dict(xl="Hours at the bookstore", yl="Hours at the grocery store", xi=(8, 40),
         yi=(4, 30), rate=(8, 20), unit="dollars per hour",
         stem="Dev works at a bookstore and at a grocery store. He earns ${a} per hour at "
              "the bookstore. The graph represents all possible combinations of the "
              "number of hours Dev could work at the bookstore, x, and at the grocery "
              "store, y, to earn exactly t dollars in one week. How much does Dev earn, "
              "in dollars, per hour at the grocery store?"),
    dict(xl="Student tickets", yl="Adult tickets", xi=(40, 200), yi=(20, 120),
         rate=(4, 12), unit="dollars",
         stem="A school play sells student tickets for ${a} each and also sells adult "
              "tickets. The graph shows all combinations of the number of student "
              "tickets, x, and adult tickets, y, that would bring in exactly d dollars. "
              "What is the price, in dollars, of one adult ticket?"),
    dict(xl="Minutes for pump A", yl="Minutes for pump B", xi=(20, 90), yi=(10, 60),
         rate=(5, 30), unit="gallons per minute",
         stem="Two pumps take turns emptying a flooded basement that holds v gallons of "
              "water. Pump A removes {a} gallons of water per minute. The graph shows the "
              "combinations of minutes pump A runs, x, and minutes pump B runs, y, that "
              "would remove all v gallons. How many gallons of water per minute does "
              "pump B remove?"),
    dict(xl="Minutes on older printer", yl="Minutes on newer printer", xi=(20, 90),
         yi=(10, 60), rate=(10, 40), unit="pages per minute",
         stem="An office prints a long report of p pages using an older printer and a "
              "newer printer. The older printer prints {a} pages per minute. The graph "
              "models the combinations of minutes on the older printer, x, and minutes "
              "on the newer printer, y, that print the whole report. How many pages per "
              "minute does the newer printer print?"),
]


def graph_combinations_hard1(rng: random.Random, seed: int, *, ctx=None, xi=None,
                             yi=None, rate=None) -> Item:
    """The total is never printed: it comes off one intercept and the given rate,
    and then the other intercept turns it into the second rate."""
    i = rng.randrange(len(COMBO_HARD)) if ctx is None else ctx
    d = COMBO_HARD[i]
    XI = int(xi if xi is not None else rng.choice(
        [v for v in range(d["xi"][0], d["xi"][1] + 1) if v in _ticks(0, v)]))
    YI = int(yi if yi is not None else rng.choice(
        [v for v in range(d["yi"][0], min(d["yi"][1], XI - 1) + 1)
         if v in _ticks(0, v * 1.1) and 4 * v >= XI] or [XI]))
    if rate is not None:
        RA = q(rate)
    else:
        # the first rate is a multiple of what makes RA * XI / YI whole
        unit = YI // gcd(XI, YI)
        ras = [r for r in range(d["rate"][0], d["rate"][1] + 1) if r % unit == 0]
        if not ras:
            raise ItemError("no rate in range gives a whole second rate")
        RA = q(rng.choice(ras))
    if XI <= YI:
        raise ItemError("the faster rate belongs to the shorter intercept")
    total = RA * XI
    RB = total / YI
    if RB.denominator != 1 or RB == RA or RB > 4 * RA:
        raise ItemError("the second rate must be a different whole number")
    if xi is None and (XI not in _ticks(0, XI) or YI not in _ticks(0, YI * 1.1)):
        raise ItemError("both intercepts must fall on labelled gridlines")
    keyx = ex(RB)
    if len(keyx.gridin()) > 6:
        raise ItemError("the rate does not fit a grid-in")
    fig = line_graph([(0, YI), (XI, 0)], d["xl"], d["yl"])
    stem = d["stem"].format(a=numtext(RA))
    why = (f"At ({XI}, 0) everything comes from the first source: {XI} times "
           f"{numtext(RA)} is {numtext(total)}. At (0, {YI}) the same {numtext(total)} "
           f"comes from the second source alone, so its rate is {numtext(total)} divided "
           f"by {YI}, which is {numtext(RB)}.")
    P = {"kind": "le2_combo_hard1", "ctx": i, "xi": XI, "yi": YI, "rate": _r(RA)}
    return Item("le2.graph_combinations_hard1", "a rate from a combinations graph", "hard",
                seed, stem, "spr", keyx, keyx.gridin(), why, figure=fig, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("gave the total the graph stands for instead of the second rate",
                        ex(total)),
                    Mis("scaled the given rate by the intercepts the wrong way round",
                        ex(RA * YI / XI)),
                    Mis("assumed the two rates are the same", ex(RA)),
                    Mis("multiplied the given rate by the second intercept instead of "
                        "using the first", ex(RA * YI)),
                ]))


# ================================================== le2.interpret_coefficient_hard1

COEF_HARD = [
    dict(v=("G", "R"), a=(2, 12), unit="points", n=(40, 150),
         stem="At a carnival, players win green tokens and red tokens, and every token "
              "of one color is worth the same number of points. One player won G green "
              "tokens and R red tokens worth a total of {c} points. The equation {eq} "
              "represents this situation. {ask}",
         gap="How many more points is a red token worth than a green token?",
         big="How many points is a red token worth?",
         one="a green token", other="a red token"),
    dict(v=("s", "g"), a=(5, 15), unit="dollars", n=(60, 250), kmax=Q(5, 2),
         stem="A theater sold s student tickets and g general admission tickets for one "
              "show and collected ${c}. Each kind of ticket has a single price, and the "
              "equation {eq} represents this situation. {ask}",
         gap="How many more dollars does a general admission ticket cost than a student "
             "ticket?",
         big="What is the price, in dollars, of a general admission ticket?",
         one="a student ticket", other="a general admission ticket"),
    dict(v=("x", "y"), a=(10, 40), unit="pounds", n=(40, 160), kmax=8,
         stem="A truck carries x small crates and y large crates that weigh {c} pounds "
              "in all. The small crates all weigh the same, and so do the large crates. "
              "If the equation {eq} represents this situation, {ask_lc}",
         gap="how many more pounds does a large crate weigh than a small crate?",
         big="how many pounds does a large crate weigh?",
         one="a small crate", other="a large crate"),
    dict(v=("b", "m"), a=(2, 9), unit="grams", n=(60, 300), kmax=6,
         stem="The equation {eq} represents a jeweler's order of b glass beads and m "
              "metal beads with a total mass of {c} grams, where all beads of the same "
              "kind have the same mass. {ask}",
         gap="How many more grams is the mass of a metal bead than the mass of a glass "
             "bead?",
         big="What is the mass, in grams, of a metal bead?",
         one="a glass bead", other="a metal bead"),
]


def interpret_coefficient_hard1(rng: random.Random, seed: int, *, ctx=None, a=None,
                                k=None, n0=None, ask=None) -> Item:
    """u = n0 - kv with the total printed: the per-item amounts are not on the page
    and come back only by seeing that n0 of the first item make the whole total."""
    i = rng.randrange(len(COEF_HARD)) if ctx is None else ctx
    d = COEF_HARD[i]
    ask = ask or rng.choice(["gap", "gap", "big"])
    K = q(k) if k is not None else Q(rng.randint(3, 13), rng.choice([1, 1, 2, 3]))
    if K <= 1 or K.denominator == 1 and K.numerator > 12:
        raise ItemError("the second item is worth more than the first, but not wildly")
    if k is None and K > d.get("kmax", 12):
        raise ItemError("a general ticket at many times the student price, or a crate or "
                        "bead many times another, is not a real price list")
    A = q(a if a is not None else K.denominator * rng.randint(
        max(1, d["a"][0] // K.denominator), max(1, d["a"][1] // K.denominator)))
    N0 = q(n0 if n0 is not None else _span(rng, d["n"]))
    B = A * K
    if B.denominator != 1 or A < 2:
        raise ItemError("both per-item amounts are whole numbers")
    if N0 <= 2 * K:
        raise ItemError("the total has to allow several of each item")
    C = A * N0
    u, v = d["v"]
    eq = f"{u} = {numtext(N0)} {MINUS} {coef_text(K, v)}"
    text = d[ask]
    stem = d["stem"].format(c=numtext(C), eq=eq, ask=text, ask_lc=text)
    key = B - A if ask == "gap" else B
    keyx = ex(key)
    if len(keyx.gridin()) > 6:
        raise ItemError("the answer does not fit a grid-in")
    if ask == "gap":
        routes = [Mis(f"took {numtext(K)} and 1 as the two per-item amounts, which "
                      f"measure {d['other']} in units of {d['one']}", ex(K - 1)),
                  Mis(f"gave the amount for {d['other']}, not how much more it is",
                      ex(B)),
                  Mis(f"gave the amount for {d['one']}", ex(A)),
                  Mis(f"gave the number of {d['one'].split(' ', 1)[1]}s the total "
                      f"would make up on its own", ex(N0))]
    else:
        routes = [Mis(f"read the coefficient {numtext(K)} as the amount for "
                      f"{d['other']}; it counts {d['other']} in units of {d['one']}",
                      ex(K)),
                  Mis("gave the difference between the two per-item amounts",
                      ex(B - A)),
                  Mis(f"gave the amount for {d['one']}", ex(A)),
                  Mis("multiplied the constant by the coefficient", ex(N0 * K))]
    ones = d["one"].split(" ", 1)[1] + "s"
    why = (f"With {v} = 0 the equation gives {u} = {numtext(N0)}, so {numtext(N0)} "
           f"{ones} alone make up the whole {numtext(C)} {d['unit']}, and each is "
           f"{numtext(A)} {d['unit']}. Each one of the other kind takes the place of "
           f"{numtext(K)} {ones}, so it is {numtext(K)} times {numtext(A)}, or "
           f"{numtext(B)} {d['unit']}"
           + (f", which is {numtext(B - A)} more." if ask == "gap" else "."))
    P = {"kind": "le2_coef_hard1", "ctx": i, "ask": ask, "k": _r(K), "n0": _r(N0),
         "c": _r(C)}
    return Item("le2.interpret_coefficient_hard1", "reading a coefficient", "hard", seed,
                stem, "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, routes))


# ================================================== le2.slope_two_points_hard1

STP_FRAMES = [
    "Line {k} is shown in the xy-plane. Line {j} (not shown) is perpendicular to line "
    "{k} and passes through the point (0, {b}). If the point ({c}, w) lies on line {j}, "
    "what is the value of w?",
    "In the xy-plane shown, line {k} passes through the two marked points. Line {j}, "
    "which is not shown, is perpendicular to line {k} and has a y-intercept of (0, {b}). "
    "If line {j} passes through the point ({c}, w), what is the value of w?",
]


def slope_two_points_hard1(rng: random.Random, seed: int, *, x1=None, y1=None, x2=None,
                           y2=None, b=None, c=None, frame=None) -> Item:
    """Read a slope off a drawn line, turn it, and carry it to a further point."""
    X1 = int(x1 if x1 is not None else rng.randint(-8, 4))
    Y1 = int(y1 if y1 is not None else rng.randint(-8, 8))
    X2 = int(x2 if x2 is not None else X1 + rng.randint(2, 9))
    Y2 = int(y2 if y2 is not None else Y1 + _nz(rng, 2, 9))
    if X1 == X2 or Y1 == Y2 or abs(X2 - X1) == abs(Y2 - Y1):
        raise ItemError("the drawn line must not be flat, vertical or at 45 degrees")
    M = Q(Y2 - Y1, X2 - X1)
    k = -1 / M
    Bv = q(b if b is not None else _nz(rng, 1, 10))
    Cv = q(c) if c is not None else q(k.denominator * rng.choice([2, 3, 4, -2, -3, 5]))
    W = Bv + k * Cv
    if W.denominator != 1 or abs(W) > 99 or W == 0:
        raise ItemError("w must be a whole number that fits the grid-in")
    lo, hi = min(X1, X2, 0) - 2, max(X1, X2, 0) + 2
    ylo, yhi = min(Y1, Y2, 0) - 2, max(Y1, Y2, 0) + 2
    if hi - lo > 22 or yhi - ylo > 22:
        raise ItemError("the drawn line would not fit a readable grid")
    fig = coordinate_grid(lo, hi, ylo, yhi, points=[(X1, Y1), (X2, Y2)],
                          segments=[((X1, Y1), (X2, Y2))])
    kn = rng.choice(NAMES)
    jn = rng.choice([n for n in NAMES if n != kn])
    fr = rng.randrange(len(STP_FRAMES)) if frame is None else frame
    stem = STP_FRAMES[fr].format(k=kn, j=jn, b=numtext(Bv), c=numtext(Cv))
    keyx = ex(W)
    why = (f"The marked points ({X1}, {Y1}) and ({X2}, {Y2}) give line {kn} a slope of "
           f"{numtext(M)}, so line {jn} has slope {numtext(k)}. Then w = {numtext(Bv)} + "
           f"({numtext(k)})({numtext(Cv)}) = {numtext(W)}.")
    P = {"kind": "le2_two_points_hard1", "x1": X1, "y1": Y1, "x2": X2, "y2": Y2,
         "b": _r(Bv), "c": _r(Cv)}
    return Item("le2.slope_two_points_hard1", "a slope from two points", "hard", seed,
                stem, "spr", keyx, keyx.gridin(), why, figure=fig, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis(f"used line {kn}'s own slope for line {jn}", ex(Bv + M * Cv)),
                    Mis("changed the sign of the slope without inverting it",
                        ex(Bv - M * Cv)),
                    Mis("inverted the slope without changing its sign",
                        ex(Bv + Cv / M)),
                    Mis(f"left out line {jn}'s y-intercept", ex(k * Cv)),
                ]))


# ================================================== le2.model_rates_hard1

# seconds in each unit of time, to turn a rate's unit into the counts' unit
SECONDS = {"second": 1, "minute": 60, "hour": 3600}

RATES_HARD = [
    dict(v=("w", "j"), a=(2, 4), b=(5, 8), rate="hour", count="minute", n=(10, 90, 10),
         stem="Jun walks at a speed of {a} miles per hour and jogs at a speed of {b} "
              "miles per hour. On Saturday he walked for w minutes and jogged for j "
              "minutes and covered {c} miles in all. Which equation represents this "
              "situation?", what="miles"),
    dict(v=("x", "y"), a=(8, 20), b=(25, 45), rate="minute", count="hour", n=(1, 6),
         stem="An office's small printer prints {a} pages per minute, and its large "
              "printer prints {b} pages per minute. For a big job, the small printer ran "
              "for x hours and the large printer ran for y hours, and together they "
              "printed {c} pages. Which equation represents this situation?",
         what="pages"),
    dict(v=("s", "t"), a=(3, 6), b=(8, 15), rate="minute", count="second",
         n=(30, 180, 30),
         stem="A garden hose delivers water at {a} gallons per minute when the faucet is "
              "partly open and at {b} gallons per minute when it is fully open. To fill a "
              "{c}-gallon tub, the faucet was partly open for s seconds and fully open "
              "for t seconds. Which equation represents this situation?",
         what="gallons"),
    dict(v=("r", "d"), a=(12, 20), b=(24, 36), rate="hour", count="minute",
         n=(15, 90, 15),
         stem="A cyclist rides at {a} kilometers per hour on rough trails and at {b} "
              "kilometers per hour on paved roads. One morning she rode for r minutes on "
              "rough trails and d minutes on paved roads, a total of {c} kilometers. "
              "Which equation represents this situation?", what="kilometers"),
    dict(v=("m", "n"), a=(2, 5), b=(6, 12), rate="second", count="minute", n=(2, 10),
         stem="A file transfer runs at {a} megabytes per second over one network and at "
              "{b} megabytes per second over a faster network. A set of files was sent "
              "using the first network for m minutes and the faster network for n "
              "minutes, and {c} megabytes were sent in all. Which equation represents "
              "this situation?", what="megabytes"),
]


def model_rates_hard1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                      n1=None, n2=None) -> Item:
    """Two rates and a total, where each rate is quoted per a unit of time the counts
    are not measured in: the conversion is the whole question."""
    i = rng.randrange(len(RATES_HARD)) if ctx is None else ctx
    d = RATES_HARD[i]
    A = q(a if a is not None else _span(rng, d["a"]))
    B = q(b if b is not None else _span(rng, d["b"]))
    if A <= 0 or B <= A:
        raise ItemError("the second rate is the larger")
    f = Q(SECONDS[d["count"]], SECONDS[d["rate"]])     # rate per one count unit
    for _ in range(40):
        # counts that make a whole-number total, so no context is drawn less often
        # just because its unit change rarely comes out whole
        N1 = q(n1 if n1 is not None else _span(rng, d["n"]))
        N2 = q(n2 if n2 is not None else _span(rng, d["n"]))
        C = (A * N1 + B * N2) * f
        if C.denominator == 1 and C > 0:
            break
    else:
        raise ItemError("the total must be a whole number")
    u, v = d["v"]
    pc = over_coef if f < 1 else coef_text

    def opt(p_, q_, tag="std"):
        return (f"{pc(p_, u)} + {pc(q_, v)} = {numtext(C)}", sig(tag, p_, q_, C))
    stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C))
    key, ks = opt(A * f, B * f)
    other_way = "multiplying by" if f < 1 else "dividing by"
    n = int(max(f, 1 / f))
    pool = [
        Mis(f"used each rate per {d['rate']} with the counts in {d['count']}s, without "
            f"converting", opt(A, B)),
        Mis(f"converted the rates the wrong way, {other_way} {n} instead",
            opt(A / f, B / f)),
        Mis("converted both rates but attached each to the other quantity",
            opt(B * f, A * f)),
        Mis("converted only the first rate", opt(A * f, B)),
        Mis("divided each count by its rate instead of multiplying",
            opt(1 / (A * f), 1 / (B * f))),
    ]
    art = {"hour": "an", "minute": "a", "second": "a"}
    size = (f"{art[d['count']].capitalize()} {d['count']} is {numtext(f)} of "
            f"{art[d['rate']]} {d['rate']}" if f < 1 else
            f"{art[d['count']].capitalize()} {d['count']} is {numtext(f)} "
            f"{d['rate']}s")
    why = (f"{size}, so each {d['count']} at "
           f"{numtext(A)} per {d['rate']} gives {numtext(A * f)} {d['what']}, and each at "
           f"{numtext(B)} per {d['rate']} gives {numtext(B * f)}; together they make the "
           f"{numtext(C)} {d['what']}.")
    P = {"kind": "le2_model_rates_hard1", "ctx": i, "a": _r(A), "b": _r(B),
         "rate_unit": d["rate"], "count_unit": d["count"], "c": _r(C)}
    return _guarded(text_item(
        "le2.model_rates_hard1", "an equation for a situation", "hard", seed,
                     stem, key, ks, pool, rng, P, why))


# ================================================== le2.model_percent_med1

MIX_HARD = [
    dict(unit="liters", stuff="acid",
         stem="A chemist mixes x liters of a {pa}% acid solution with y liters of a {pb}% "
              "acid solution. The result is a solution that is {pm}% acid. Which "
              "equation represents this situation?"),
    dict(unit="ounces", stuff="juice",
         stem="A juice drink is made by combining x ounces of a drink that is {pa}% "
              "juice with y ounces of a drink that is {pb}% juice. The juice drink that "
              "results is {pm}% juice. Which equation represents this situation?"),
    dict(unit="kilograms", stuff="copper",
         stem="A metalworker melts down x kilograms of an alloy that is {pa}% copper by "
              "mass and y kilograms of an alloy that is {pb}% copper by mass to make a "
              "new alloy that is {pm}% copper by mass. Which equation represents this "
              "situation?"),
    dict(unit="pounds", stuff="nitrogen", top=45,
         stem="To make a fertilizer blend that is {pm}% nitrogen by weight, a farmer "
              "combines x pounds of a fertilizer that is {pa}% nitrogen with y pounds of "
              "a fertilizer that is {pb}% nitrogen. Which equation represents this "
              "situation?"),
    dict(unit="gallons", stuff="antifreeze",
         stem="A mechanic combines x gallons of coolant that is {pa}% antifreeze with y "
              "gallons of coolant that is {pb}% antifreeze, and the mixture is {pm}% "
              "antifreeze. Which equation represents this situation?"),
]


def model_percent_med1(rng: random.Random, seed: int, *, ctx=None, pa=None, pb=None,
                        pm=None) -> Item:
    """No amount of the result is given: the mixture is x + y of whatever it is, and
    the equation has to say so."""
    i = rng.randrange(len(MIX_HARD)) if ctx is None else ctx
    d = MIX_HARD[i]
    PA = int(pa if pa is not None else rng.randrange(5, 96, 5))
    PB = int(pb if pb is not None else rng.randrange(5, 96, 5))
    if abs(PA - PB) < 10:
        raise ItemError("the two strengths must be far enough apart to blend")
    if max(PA, PB) > d.get("top", 95):
        raise ItemError("no fertilizer sold by the pound is that rich in nitrogen")
    lo, hi = min(PA, PB), max(PA, PB)
    PM = int(pm if pm is not None else rng.randrange(lo + 2, hi - 1))
    if not (lo < PM < hi) or 2 * PM == PA + PB:
        # at the exact average the swapped equation is the same line as the key
        raise ItemError("the blend lies strictly between and off the average")
    da, db, dm = Q(PA, 100), Q(PB, 100), Q(PM, 100)

    def opt(u, v, r, scaled=True):
        left = f"{coef_text(u, 'x', 'dec')} + {coef_text(v, 'y', 'dec')}"
        right = f"{dec(r)}(x + y)" if scaled else dec(r)
        return (f"{left} = {right}", sig("scaled" if scaled else "plain", u, v, r))
    key, ks = opt(da, db, dm)
    wrong = [Mis(f"set the {d['stuff']} equal to the target percentage alone, leaving "
                 f"out the total amount x + y", opt(da, db, dm, False)),
             Mis("attached each percentage to the other mixture", opt(db, da, dm)),
             Mis("wrote the two strengths as whole numbers but the result as a decimal",
                 opt(Q(PA), Q(PB), dm)),
             Mis("added the two strengths to get the strength of the result",
                 opt(da, db, da + db))]
    for u, v, r in ((db, da, dm), (Q(PA), Q(PB), dm), (da, db, da + db)):
        # a scaled option is the key's line when (u - r, v - r) is a multiple of it
        if (u - r) * (db - dm) == (v - r) * (da - dm):
            raise ItemError("a wrong equation would describe the same mixtures")
    stem = d["stem"].format(pa=PA, pb=PB, pm=PM)
    why = (f"The {d['stuff']} in the two parts is {dec(da)}x and {dec(db)}y {d['unit']}, "
           f"and the mixture has x + y {d['unit']} in all, {PM}% of which is "
           f"{d['stuff']}: {dec(dm)}(x + y).")
    P = {"kind": "le2_percent_med1", "ctx": i, "pa": PA, "pb": PB, "pm": PM}
    return _guarded(text_item(
        "le2.model_percent_med1", "a percentage model", "medium", seed, stem,
                     key, ks, wrong, rng, P, why))


# ================================================== le2.translate_intercept

TR_FRAMES = [
    "Line h is defined by {eq}. Line k is the result of translating line h {dir} {d} "
    "units in the xy-plane. What is the x-intercept of line k?",
    "In the xy-plane, line k is the result of shifting the graph of {eq} {dir} {d} "
    "units. Which point is the x-intercept of line k?",
    "The graph of {eq} in the xy-plane is translated {dir} {d} units to form line k. "
    "What is the x-intercept of line k?",
]


def translate_intercept(rng: random.Random, seed: int, *, A=None, B=None, C=None, d=None,
                        up=None, frame=None) -> Item:
    """A vertical shift moves the y-intercept, not the x-intercept: the new x-intercept
    comes from solving the shifted equation, (C + Bd)/A."""
    Ac = q(A if A is not None else rng.randint(2, 9))
    Bc = q(B if B is not None else _nz(rng, 2, 9))
    Cc = q(C if C is not None else _nz(rng, 4, 60))
    D = q(d if d is not None else rng.randint(2, 9))
    up = rng.random() < 0.5 if up is None else up
    if abs(Ac) == abs(Bc):
        raise ItemError("a slope of 1 or -1 lets the shift move both intercepts alike")
    s = 1 if up else -1
    X = (Cc + Bc * s * D) / Ac
    if X == 0 or X.denominator > 12:
        raise ItemError("the new intercept must be off the origin and printable")

    def opt(v):
        return (f"({numtext(v)}, 0)", sig("pt", v))
    key, ks = opt(X)
    wrong = [Mis("gave the x-intercept of the original line, before the translation",
                 opt(Cc / Ac)),
             Mis("translated the line the wrong way", opt((Cc - Bc * s * D) / Ac)),
             Mis(f"moved the x-intercept {numtext(D)} units along the x-axis instead "
                 f"of moving the line", opt(Cc / Ac + s * D)),
             Mis("used the y-intercept of line k as the x-coordinate",
                 opt(Cc / Bc + s * D))]
    eq = std_text(Ac, Bc, Cc, "x", "y")
    fr = rng.randrange(len(TR_FRAMES)) if frame is None else frame
    stem = TR_FRAMES[fr].format(eq=eq, dir="up" if up else "down", d=numtext(D))
    why = (f"Solved for y, the original line is y = {lin_text(-Ac / Bc, Cc / Bc)}; "
           f"translating it {'up' if up else 'down'} {numtext(D)} gives y = "
           f"{lin_text(-Ac / Bc, Cc / Bc + s * D)}, which meets the x-axis at x = "
           f"{numtext(X)}.")
    P = {"kind": "le2_translate_intercept", "A": _r(Ac), "B": _r(Bc), "C": _r(Cc),
         "d": _r(D), "up": bool(up)}
    return _guarded(text_item(
        "le2.translate_intercept", "a translated line", "hard", seed, stem,
                     key, ks, wrong, rng, P, why))


# ================================================== le2.model_standard_med1

GROUPED = [
    dict(kind="rows", r=(2, 4), p=(3, 6),
         stem="A bakery packs muffins in small boxes and large boxes. Each small box "
              "holds {r1} rows of {p1} muffins, and each large box holds {r2} rows of "
              "{p2} muffins. One morning the bakery packed {c} muffins in x small boxes "
              "and y large boxes. Which equation represents this situation?",
         rows="rows", per="muffins in each row"),
    dict(kind="square", s=(2, 12),
         stem="A designer covers a wall with square tiles. Small tiles have a side length "
              "of {s1} inches, and large tiles have a side length of {s2} inches. Using x "
              "small tiles and y large tiles, the designer covers {c} square inches with "
              "no gaps or overlaps. Which equation represents this situation?"),
    dict(kind="rows", r=(3, 7), p=(20, 40),
         stem="A library is filling short bookcases and tall bookcases. A short bookcase "
              "has {r1} shelves that each hold {p1} books, and a tall bookcase has {r2} "
              "shelves that each hold {p2} books. To shelve {c} books, the library fills "
              "x short bookcases and y tall bookcases. Which equation represents this "
              "situation?", rows="shelves", per="books on each shelf"),
    dict(kind="rows", r=(4, 9), p=(6, 12),
         stem="A greenhouse plants one seed in each cell of its seed trays. A small tray "
              "has {r1} rows of {p1} cells, and a large tray has {r2} rows of {p2} cells. "
              "If {c} seeds fill x small trays and y large trays, which equation "
              "represents this situation?", rows="rows", per="cells in each row"),
]


def model_standard_med1(rng: random.Random, seed: int, *, ctx=None, r1=None, p1=None,
                        r2=None, p2=None, s1=None, s2=None, n1=None, n2=None) -> Item:
    """ax + by = c where each coefficient is itself a product to be worked out."""
    i = rng.randrange(len(GROUPED)) if ctx is None else ctx
    d = GROUPED[i]
    N1 = q(n1 if n1 is not None else rng.randint(2, 15))
    N2 = q(n2 if n2 is not None else rng.randint(2, 15))
    if d["kind"] == "square":
        S1 = q(s1 if s1 is not None else _span(rng, d["s"]))
        S2 = q(s2 if s2 is not None else _span(rng, d["s"]))
        if S2 <= S1:
            raise ItemError("the large tiles are the larger")
        A, B = S1 * S1, S2 * S2
        C = A * N1 + B * N2
        fill = dict(s1=numtext(S1), s2=numtext(S2), c=numtext(C))
        cand = [("used the side lengths instead of the areas", S1, S2),
                ("used the perimeters of the tiles instead of their areas", 4 * S1, 4 * S2),
                ("doubled the side lengths instead of squaring them", 2 * S1, 2 * S2),
                ("attached each tile's area to the other size", B, A)]
        why = (f"A small tile covers {numtext(S1)} × {numtext(S1)} = {numtext(A)} square "
               f"inches and a large tile {numtext(S2)} × {numtext(S2)} = {numtext(B)}, so "
               f"{numtext(A)}x + {numtext(B)}y = {numtext(C)}.")
        P = {"kind": "le2_model_med1", "ctx": i, "shape": "square", "s1": _r(S1),
             "s2": _r(S2), "c": _r(C)}
    else:
        R1 = q(r1 if r1 is not None else _span(rng, d["r"]))
        R2 = q(r2 if r2 is not None else _span(rng, d["r"]))
        P1 = q(p1 if p1 is not None else _span(rng, d["p"]))
        P2 = q(p2 if p2 is not None else _span(rng, d["p"]))
        A, B = R1 * P1, R2 * P2
        if B <= A or R1 == P1 or R2 == P2:
            raise ItemError("the large container holds more, and rows differ from the "
                            "count in a row")
        C = A * N1 + B * N2
        fill = dict(r1=numtext(R1), p1=numtext(P1), r2=numtext(R2), p2=numtext(P2),
                    c=numtext(C))
        cand = [(f"added the {d['rows']} and the {d['per']} instead of multiplying",
                 R1 + P1, R2 + P2),
                (f"used only the number of {d['rows']}", R1, R2),
                (f"used only the number of {d['per']}", P1, P2),
                ("attached each container's amount to the other size", B, A)]
        why = (f"Each of the x smaller ones holds {numtext(R1)} × {numtext(P1)} = "
               f"{numtext(A)} and each of the y larger ones {numtext(R2)} × "
               f"{numtext(P2)} = {numtext(B)}, so "
               f"{numtext(A)}x + {numtext(B)}y = {numtext(C)}.")
        P = {"kind": "le2_model_med1", "ctx": i, "shape": "rows", "r1": _r(R1),
             "p1": _r(P1), "r2": _r(R2), "p2": _r(P2), "c": _r(C)}
    key = std_text(A, B, C, "x", "y")
    wrong = [Mis(r, (std_text(u, v, C, "x", "y"), sig("std", u, v, C)))
             for r, u, v in cand if u != v]
    stem = d["stem"].format(**fill)
    return _guarded(text_item(
        "le2.model_standard_med1", "an equation for a situation", "medium",
                     seed, stem, key, sig("std", A, B, C), wrong, rng, P, why))


# ================================================== le2.rate_plus_fixed_med1

RATE_FIXED_MED = [
    dict(dep="c", var="h", m=(40, 120, 5), b=(30, 150, 5), n=(1, 8),
         stem="A plumber charges a fixed fee for each visit plus an hourly rate. A visit "
              "with {n1} hours of work costs ${c1}, and a visit with {n2} hours of work "
              "costs ${c2}. Which equation gives the total charge c, in dollars, for a "
              "visit with h hours of work?"),
    dict(dep="r", var="d", m=(25, 70), b=(15, 60, 5), n=(2, 10),
         stem="Renting a car costs a one-time fee plus a charge for each day. Renting the "
              "car for {n1} days costs ${c1}, and renting it for {n2} days costs ${c2}. "
              "Which equation represents the total cost r, in dollars, of renting the car "
              "for d days?"),
    dict(dep="h", var="w", m=(3, 9), b=(5, 20), n=(2, 12),
         stem="A sunflower grew by the same amount each week after it was planted. It "
              "was {c1} centimeters tall {n1} weeks after it was planted and {c2} "
              "centimeters tall {n2} weeks after it was planted. Which equation gives its "
              "height h, in centimeters, w weeks after it was planted?"),
    dict(dep="t", var="g", m=(4, 9), b=(2, 6), n=(2, 8),
         stem="At a bowling alley, a customer pays a shoe rental fee once plus the same "
              "price for each game bowled. Bowling {n1} games costs a total of ${c1}, and "
              "bowling {n2} games costs a total of ${c2}. Which equation represents the "
              "total cost t, in dollars, of bowling g games?"),
    dict(dep="v", var="t", m=(15, 60, 5), b=(100, 600, 25), n=(2, 12),
         stem="Water flows into a partly filled tank at a constant rate. After {n1} "
              "minutes the tank holds {c1} gallons, and after {n2} minutes it holds {c2} "
              "gallons. Which equation gives the volume v, in gallons, in the tank t "
              "minutes after the water started flowing?"),
]


def rate_plus_fixed_med1(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                         n1=None, n2=None) -> Item:
    """The rate is the change in total over the change in count, and the fixed amount is
    what is left of one total: two steps the parent hands over."""
    i = rng.randrange(len(RATE_FIXED_MED)) if ctx is None else ctx
    d = RATE_FIXED_MED[i]
    M = q(m if m is not None else _span(rng, d["m"]))
    Bv = q(b if b is not None else _span(rng, d["b"]))
    N1 = q(n1 if n1 is not None else _span(rng, d["n"]))
    N2 = q(n2 if n2 is not None else _span(rng, d["n"]))
    if M <= 0 or Bv <= 0 or M == Bv or N2 <= N1:
        raise ItemError("the rate and the fixed amount differ, and the second count is "
                        "larger")
    C1, C2 = M * N1 + Bv, M * N2 + Bv
    dep, var = d["dep"], d["var"]

    def opt(u, v):
        return (f"{dep} = {lin_text(u, v, var)}", sig("line", u, v))
    key, ks = opt(M, Bv)
    wrong = [Mis("left out the fixed amount", opt(M, 0)),
             Mis("swapped the rate and the fixed amount", opt(Bv, M)),
             Mis("used the first total as the fixed amount", opt(M, C1)),
             Mis("added the fixed amount to the rate, charging it once for every unit",
                 opt(M + Bv, 0)),
             Mis("subtracted the fixed amount instead of adding it", opt(M, -Bv))]
    if (C1 / N1).denominator == 1 and C1 / N1 != M:
        wrong.insert(2, Mis("divided the first total by its count and used that as the "
                            "rate, with no fixed amount", opt(C1 / N1, 0)))
    stem = d["stem"].format(n1=numtext(N1), n2=numtext(N2), c1=numtext(C1),
                            c2=numtext(C2)).replace(" with 1 hours ", " with 1 hour ")
    why = (f"Going from {numtext(N1)} to {numtext(N2)} adds {numtext(C2 - C1)}, which is "
           f"{numtext(M)} for each of the {numtext(N2 - N1)} extra units; taking "
           f"{numtext(N1)} × {numtext(M)} off {numtext(C1)} leaves the fixed "
           f"{numtext(Bv)}.")
    P = {"kind": "le2_rate_fixed_med1", "ctx": i, "n1": _r(N1), "c1": _r(C1),
         "n2": _r(N2), "c2": _r(C2)}
    return _guarded(text_item(
        "le2.rate_plus_fixed_med1", "an equation for a situation", "medium",
                     seed, stem, key, ks, wrong, rng, P, why))


# ================================================== le2.interpret_constant_alt1_med1

TERMS_MED = [
    dict(lo=8, hi=20,
         stem="A juice bar made {c} ounces of smoothie and poured all of it into x small "
              "glasses and y large glasses. The equation {eq} represents this situation. "
              "Which choice is the best interpretation of {t} in this context?",
         count="The number of {size} glasses the juice bar filled",
         amount="The total number of ounces of smoothie in the {size} glasses",
         box="glasses"),
    dict(lo=3, hi=9,
         stem="A school kitchen cooked {c} pounds of pasta and divided all of it among x "
              "small trays and y large trays. In the equation {eq}, which represents this "
              "situation, what does the expression {t} represent?",
         count="The number of {size} trays the kitchen filled",
         amount="The total number of pounds of pasta in the {size} trays",
         box="trays"),
    dict(lo=20, hi=60,
         stem="Using all {c} gallons of oil in a storage tank, a company filled x small "
              "drums and y large drums, as described by the equation {eq}. What is the "
              "best interpretation of {t} in this context?",
         count="The number of {size} drums the company filled",
         amount="The total number of gallons of oil in the {size} drums",
         box="drums"),
    dict(lo=2, hi=6,
         stem="The equation {eq} represents how a decorator used all {c} meters of ribbon "
              "to make x short garlands and y long garlands. Which choice best describes "
              "what {t} represents?",
         count="The number of {size} garlands the decorator made",
         amount="The total number of meters of ribbon in the {size} garlands",
         box="garlands", sizes=("short", "long")),
]


def interpret_constant_alt1_med1(rng: random.Random, seed: int, *, ctx=None, a=None,
                                 b=None, c=None, which=None, form=None) -> Item:
    """c - by is what the other containers hold; (c - by)/a is how many of them."""
    i = rng.randrange(len(TERMS_MED)) if ctx is None else ctx
    d = TERMS_MED[i]
    A = q(a if a is not None else rng.randint(d["lo"], d["hi"]))
    B = q(b if b is not None else rng.randint(d["lo"], d["hi"]))
    C = q(c) if c is not None else A * rng.randint(2, 12) + B * rng.randint(2, 12)
    which = which or rng.choice(["y", "x"])          # the term taken off the total
    form = form or rng.choice(["rest", "count"])
    if A <= 0 or 4 * B < 5 * A:
        raise ItemError("the large containers have to hold clearly more than the small "
                        "ones")
    small, large = d.get("sizes", ("small", "large"))
    coef_taken = B if which == "y" else A
    coef_left = A if which == "y" else B
    rest = f"{numtext(C)} {MINUS} {numtext(coef_taken)}{which}"
    expr = rest if form == "rest" else f"({rest})/{numtext(coef_left)}"
    eq = std_text(A, B, C, "x", "y")
    stem = d["stem"].format(c=numtext(C), eq=eq, t=expr)
    left_var = "x" if which == "y" else "y"

    def o(kind, var):
        size = large if var == "y" else small
        return d[kind].format(size=size), sig(kind, var)
    want = ("amount", left_var) if form == "rest" else ("count", left_var)
    key, ks = o(*want)
    names = {("amount", which): f"read the expression as the term {numtext(coef_taken)}"
                                f"{which} itself, which is what the other "
                                f"{d['box']} hold",
             ("count", which): f"read the expression as {which}, the number of the "
                               f"{d['box']} whose term was taken off",
             ("amount", left_var): "stopped at the amount left, which is what these "
                                   f"{d['box']} hold, not how many of them there are",
             ("count", left_var): f"read what is left as a number of {d['box']}, but it "
                                  f"is still an amount until it is divided by "
                                  f"{numtext(coef_left)}"}
    wrong = [Mis(names[(k_, v_)], o(k_, v_))
             for k_, v_ in (("amount", which), ("count", which), ("amount", left_var),
                            ("count", left_var)) if (k_, v_) != want]
    why = (f"{numtext(coef_taken)}{which} is what the {d['box']} counted by {which} hold, "
           f"so {rest} is what the other {d['box']} hold"
           + ("." if form == "rest" else
              f", and dividing by the {numtext(coef_left)} each of those holds counts "
              f"them."))
    P = {"kind": "le2_const_alt1_med1", "ctx": i, "which": which, "form": form,
         "a": _r(A), "b": _r(B), "c": _r(C)}
    return _guarded(text_item(
        "le2.interpret_constant_alt1_med1", "reading an expression",
                     "medium", seed, stem, key, ks, wrong, rng, P, why))


# ================================================== le2.interpret_excess_med1

EXCESS_MED = [
    dict(a=(2, 6), k=(3, 20),
         stem="A gardener fills each planter box with {a} bags of soil. The equation {eq} "
              "relates the number of planter boxes the gardener filled, x, to the number "
              "of bags of soil the gardener bought, y. What is the best interpretation of "
              "{t} in this context?",
         count="The number of planter boxes the gardener filled",
         bought="The total number of bags of soil the gardener bought",
         used="The total number of bags of soil the gardener used in the planter boxes",
         diff="The number of bags of soil the gardener bought but did not use"),
    dict(a=(2, 5), k=(2, 12),
         stem="A sign painter uses {a} liters of paint on each sign. If x is the number "
              "of signs the painter made and y is the number of liters of paint the "
              "painter bought, the equation {eq} represents this situation. Which choice "
              "best describes what {t} represents?",
         count="The number of signs the painter made",
         bought="The total number of liters of paint the painter bought",
         used="The total number of liters of paint the painter used on the signs",
         diff="The number of liters of paint the painter bought but did not use"),
    dict(a=(6, 12), k=(5, 30),
         stem="The equation {eq} describes a coach who set out {a} cones for each "
              "practice drill, where x is the number of drills and y is the number of "
              "cones the coach brought. What does {t} represent in this context?",
         count="The number of practice drills",
         bought="The total number of cones the coach brought",
         used="The total number of cones the coach set out for the drills",
         diff="The number of cones the coach brought but did not set out"),
    dict(a=(20, 40), k=(10, 80),
         stem="Each necklace a jeweler makes has {a} beads. The jeweler bought y beads "
              "and made x necklaces, and the equation {eq} represents this situation. "
              "Which choice is the best interpretation of {t} in this context?",
         count="The number of necklaces the jeweler made",
         bought="The total number of beads the jeweler bought",
         used="The total number of beads the jeweler used in the necklaces",
         diff="The number of beads the jeweler bought but did not use"),
]


def interpret_excess_med1(rng: random.Random, seed: int, *, ctx=None, a=None, k=None,
                          ask=None) -> Item:
    """y - ax = k rearranged: y - k is what was used, (y - k)/a how many were made, and
    ax + k all that was bought."""
    i = rng.randrange(len(EXCESS_MED)) if ctx is None else ctx
    d = EXCESS_MED[i]
    A = int(a if a is not None else _span(rng, d["a"]))
    K = int(k if k is not None else _span(rng, d["k"]))
    ask = ask or rng.choice(["used", "count", "bought"])
    if A < 2 or K < 2 or A == K:
        raise ItemError("the rate and the leftover must be different counts above one")
    eq = f"y {MINUS} {coef_text(A, 'x')} = {numtext(K)}"
    expr = {"used": f"y {MINUS} {numtext(K)}",
            "count": f"(y {MINUS} {numtext(K)})/{numtext(A)}",
            "bought": f"{coef_text(A, 'x')} + {numtext(K)}"}[ask]
    stem = d["stem"].format(a=numtext(A), eq=eq, t=expr)
    named = {"count": "read the expression as the number made, which is x",
             "bought": "read the expression as everything bought, which is y",
             "used": f"read the expression as the amount used, which is the term "
                     f"{A}x",
             "diff": f"read the expression as the leftover, which is the {K} alone"}
    if ask == "used":
        named["count"] = (f"stopped short: y {MINUS} {K} is the amount used, and only "
                          f"dividing it by {A} gives the number made")
    if ask == "count":
        named["used"] = (f"took (y {MINUS} {K})/{A} for the amount used, but dividing "
                         f"by {A} turns that amount into a count")
    wrong = [Mis(named[r], (d[r], sig(r))) for r in ("count", "bought", "used", "diff")
             if r != ask]
    why = (f"y is the whole supply and {A}x is what was used, so y {MINUS} {A}x = {K} "
           f"is the leftover; then y {MINUS} {K} = {A}x is what was used, and dividing "
           f"that by {A} gives x.")
    P = {"kind": "le2_excess_med1", "ctx": i, "a": A, "k": K, "ask": ask}
    return _guarded(text_item(
        "le2.interpret_excess_med1", "reading an expression", "medium",
                     seed, stem, d[ask], sig(ask), wrong, rng, P, why))
