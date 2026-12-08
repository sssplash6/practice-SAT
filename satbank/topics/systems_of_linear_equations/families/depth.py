"""Wave m2, work item D: kinds the official items show at a tier that no free
draw served at that tier.

Medium (two steps, or one translation from words or a figure):
  * `graph_solution_med1` is official item 2.11: two drawn lines that cross
    between gridlines, so the crossing cannot be read off the grid. The student
    reads each line's equation from the gridpoints it passes through, solves,
    and then names the crossing as a pair or as the system "y = ..., x = ...".
    The parent `graph_solution` only ever draws a crossing on a gridpoint.
  * `model_relation_med1` is official item 2.22 ("the sum of a number x and 7
    is twice as large as a number y; y is 3 less than x") put into situations,
    with the two other relation shapes the official items state: "d more than
    k times" beside a total (3.11), and "k times as many" beside "g more than"
    (2.19, medium). The answer is the system, not the numbers.
  * `model_total_value_med1` is the parent's count-and-total model where the
    second equation needs one translation: a score that subtracts for wrong
    answers (official 2.7, "subtracting the number of incorrect answers from
    twice the number of correct answers"), or prices in cents beside a total in
    dollars (official 1.14 prints $8.25 beside $2,145).

Easy (one step, friendly numbers, a direct question):
  * `relation_pair_easy1` is official item 1.8 (Connor has 4 times as many
    dollars as Maria, together $25) asked the way official item 1.12 asks: how
    many of one of them? Counts of people and things.
  * `relation_pair_easy1_alt1` is the same mathematics in measures (lengths,
    volumes, money, hours, area, distance), with the question placed first in
    some frames.

None of these touches an older template, its pools or its helpers; `_ends`
from graph.py is called, never changed.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, assemble_text
from ..kit import (MINUS, choices, coef, dec, money, num, opt_pair, point, q, sent,
                   side, solved, std)
from .graph import _ends

__all__ = ["graph_solution_med1", "model_relation_med1", "model_total_value_med1",
           "relation_pair_easy1", "relation_pair_easy1_alt1"]


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _times(k) -> str:
    """'twice', 'three times', ... as the medium items print a multiplier."""
    return {2: "twice", 3: "three times", 4: "four times", 5: "five times",
            6: "six times"}[int(q(k))]


def _order(pool: dict, rng: random.Random) -> list:
    names = list(pool)
    rng.shuffle(names)
    return [pool[n] for n in names if pool[n].value is not None]


# ============================================== medium: a crossing off the grid

MED_SLOPES = [Q(1), Q(-1), Q(2), Q(-2), Q(3), Q(-3), Q(1, 2), Q(-1, 2), Q(1, 3),
              Q(-1, 3), Q(2, 3), Q(-2, 3), Q(3, 2), Q(-3, 2)]
MED_WINDOW = (-6, 6, -6, 6)

# the bank's own wording; College Board's 2.11 stem is never printed
GRAPH_MED_FRAMES = {
    "system": [
        "The two lines graphed in the xy-plane represent a system of linear "
        "equations. Which of the following systems of equations has the same "
        "solution as the graphed system?",
        "A system of two linear equations is represented by the lines shown in "
        "the xy-plane. Which system below has exactly the same solution (x, y) "
        "as this system?",
        "Each line shown in the xy-plane is the graph of one equation in a system "
        "of two linear equations. Which of the following systems shares its "
        "solution with that system?",
    ],
    "pair": [
        "The lines shown in the xy-plane are the graphs of the two equations in a "
        "system of linear equations. Which ordered pair (x, y) is the solution to "
        "the system?",
        "Two lines are graphed in the xy-plane. Which of the following points "
        "lies on both lines?",
        "Each line shown in the xy-plane is the graph of a linear equation. At "
        "which point (x, y) do the graphs of the two equations intersect?",
    ],
}


def _gridpoints(m, b, window) -> list:
    xmin, xmax, ymin, ymax = window
    out = []
    for x in range(xmin, xmax + 1):
        y = m * x + b
        if y.denominator == 1 and ymin <= y <= ymax:
            out.append((Q(x), y))
    return out


def graph_solution_med1(rng: random.Random, seed: int, *, m1=None, b1=None, m2=None,
                        b2=None, ask=None, window=None, step=1, frame=None,
                        wrongs=None) -> Item:
    """Two drawn lines crossing between gridlines; name the crossing."""
    if None in (m1, b1, m2, b2):
        m1 = rng.choice(MED_SLOPES)
        m2 = rng.choice([s for s in MED_SLOPES if s != m1])
        b1 = Q(rng.randint(-5, 5))
        b2 = Q(rng.randint(-5, 5))
    m1, b1, m2, b2 = q(m1), q(b1), q(m2), q(b2)
    if m1 == m2:
        raise ItemError("two parallel lines never meet")
    x0 = (b2 - b1) / (m1 - m2)
    y0 = m1 * x0 + b1
    if x0.denominator == 1 and y0.denominator == 1:
        raise ItemError("a crossing on a gridpoint is read off the grid: the easy item")
    if x0.denominator > 4 or y0.denominator > 4:
        raise ItemError("crossing coordinates finer than quarters")
    window = window or MED_WINDOW
    xmin, xmax, ymin, ymax = window
    if not (xmin + 1 <= x0 <= xmax - 1 and ymin + 1 <= y0 <= ymax - 1):
        raise ItemError("the crossing point is too near the edge of the grid")
    for m, b in ((m1, b1), (m2, b2)):
        if len(_gridpoints(m, b, window)) < 3:
            raise ItemError("a line needs gridpoints on it to be read")
    fig = coordinate_grid(xmin, xmax, ymin, ymax,
                          segments=[_ends(m1, b1, *window), _ends(m2, b2, *window)],
                          step=step)

    ask = ask or rng.choice(["system", "pair"])
    rx, ry = Q(math.floor(x0)), Q(math.floor(y0))
    ux, uy = Q(math.ceil(x0)), Q(math.ceil(y0))
    bsel = rng.choice([b1, b2])
    # moving an intercept across without changing its sign
    xs = (b2 + b1) / (m1 - m2) if b1 != 0 else None
    slip = (xs, m1 * xs + b1) if xs is not None and xs != x0 else None
    msel, bx = rng.choice([(m1, b1), (m2, b2)])
    near = min(_gridpoints(m1, b1, window), key=lambda p: (p[0] - x0) ** 2
               + (p[1] - y0) ** 2)
    if ask == "system":
        def opt(xv, yv):
            return opt_pair(std(0, 1, yv), std(1, 0, xv))
        key = opt(x0, y0)
        pool = {
            "swapped": Mis("read the crossing point's two coordinates the wrong way "
                           "round", opt(y0, x0)),
            "rounded": Mis("rounded the crossing point down to the gridlines below "
                           "it instead of solving for it", opt(rx, ry)),
            "rounded_up": Mis("rounded the crossing point up to the gridlines above "
                              "it instead of solving for it", opt(ux, uy)),
            "swapped_rounded": Mis("read the two coordinates the wrong way round and "
                                   "rounded them to gridlines", opt(ry, rx)),
            "origin": Mis("gave the point where the two axes cross, the origin, "
                          "instead of where the two lines cross", opt(0, 0)),
            "y_axis": Mis("read where one of the lines crosses the y-axis instead of "
                          "where the two lines cross", opt(0, bsel)),
            "sign_slip": Mis("read both lines correctly but moved a y-intercept "
                             "across the equals sign without changing its sign",
                             opt(*slip) if slip else None),
        }
    else:
        if ask != "pair":
            raise ItemError(f"unknown ask {ask!r}")
        key = point(x0, y0)
        pool = {
            "swap": Mis("wrote the two coordinates in the wrong order",
                        point(y0, x0)),
            "rounded": Mis("rounded the crossing point down to the gridlines below "
                           "it instead of solving for it", point(rx, ry)),
            "rounded_up": Mis("rounded the crossing point up to the gridlines above "
                              "it instead of solving for it", point(ux, uy)),
            "y_axis": Mis("read where one of the lines crosses the y-axis instead of "
                          "where the two lines cross", point(0, bsel)),
            "x_axis": Mis("read where one of the lines crosses the x-axis instead of "
                          "where the two lines cross",
                          point(-bx / msel, 0) if msel != 0
                          and xmin < -bx / msel < xmax else None),
            "near": Mis("picked a gridpoint on one line near the crossing, which is "
                        "not on the other line", point(*near)),
            "sign_slip": Mis("read both lines correctly but moved a y-intercept "
                             "across the equals sign without changing its sign",
                             point(*slip) if slip else None),
        }
    P = {"kind": "sys_graph_med", "m1": _p(m1), "b1": _p(b1), "m2": _p(m2),
         "b2": _p(b2), "ask": ask}
    rationale = sent(f"The gridpoints on the lines give {solved(1, 'y', m1, 'x', b1)} "
                     f"and {solved(1, 'y', m2, 'x', b2)}. Setting the right-hand sides "
                     f"equal gives x = {num(x0)}, and then y = {num(y0)}, so the lines "
                     f"cross at ({num(x0)}, {num(y0)}), between gridlines.")
    if wrongs is None:
        mis = _order(pool, rng)
        # the key prints a fraction; so does at least one wrong answer, or the
        # key would be the one fraction among whole numbers
        frac = [m for m in mis if "/" in m.value and m.value != key]
        if not frac:
            raise ItemError("no wrong answer prints a fraction beside the key")
        mis = [frac[0]] + [m for m in mis if m is not frac[0]]
    else:
        mis = [pool[w] for w in wrongs if pool[w].value is not None]
    ch, why, letter = assemble_text(key, mis, rng)
    frames = GRAPH_MED_FRAMES[ask]
    stem = sent(frames[frame] if frame is not None else rng.choice(frames))
    return Item("sys.graph_solution_med1", "reading a system off a graph", "medium",
                seed, stem, "mcq", E(1), letter, rationale, ch, why, ch, figure=fig,
                params=P)


# ================================== medium: two stated relations, as a system
#
# Each scene names its letters first-larger-first (vx before vy in the text),
# prints the multiplier as a word ("twice", "three times") and keeps every
# other number a numeral, with no numerals besides the ones the relations use.
# option_check.py reads the stem by those rules.

REL_MED = [
    # x = k·y + d, x + y = T
    dict(key="candles", shape="times_plus", vx="c", vy="m", y=(15, 60), d=(4, 30),
         ks=(2, 3, 4),
         text="At a fundraiser, a school club sold {vx} candles and {vy} mugs. The "
              "number of candles sold was {d} more than {k} the number of mugs sold, "
              "and the club sold {T} candles and mugs in all. Which system of "
              "equations represents this situation?"),
    dict(key="hens", shape="times_plus", vx="h", vy="g", y=(5, 25), d=(2, 12),
         ks=(2, 3, 4),
         text="A farm keeps {vx} hens and {vy} geese. There are {d} more hens than "
              "{k} the number of geese, and the farm keeps {T} hens and geese "
              "altogether. Which system of equations describes these facts?"),
    dict(key="library", shape="times_plus", vx="f", vy="n", y=(80, 300), d=(10, 60),
         ks=(2, 3),
         text="Last month a library lent {vx} fiction books and {vy} nonfiction "
              "books, {T} books in all. The number of fiction books lent was {d} "
              "more than {k} the number of nonfiction books lent. Which of the "
              "following systems of equations can be used to find {vx} and {vy}?"),
    dict(key="road_trip", shape="times_plus", vx="s", vy="u", y=(60, 160),
         d=(10, 50), ks=(2, 3),
         text="On a two-day road trip, a family drove {vx} miles on Saturday and "
              "{vy} miles on Sunday, for a total of {T} miles. The distance driven on "
              "Saturday was {d} miles more than {k} the distance driven on Sunday. "
              "Which system of equations represents this situation?"),
    dict(key="orchard", shape="times_plus", vx="p", vy="c", y=(12, 60), d=(3, 20),
         ks=(2, 3, 4),
         text="An orchard has {vx} pear trees and {vy} cherry trees. If the number "
              "of pear trees is {d} more than {k} the number of cherry trees and the "
              "orchard has {T} pear and cherry trees in all, which system of "
              "equations models this situation?"),
    # x = k·y, x − y = g
    dict(key="bakery", shape="times_diff", vx="m", vy="s", y=(10, 60),
         ks=(2, 3, 4, 5),
         text="On Friday, a bakery baked {vx} muffins and {vy} scones. It baked {k} "
              "as many muffins as scones, and it baked {g} more muffins than scones. "
              "Which system of equations represents this situation?"),
    dict(key="arena", shape="times_diff", vx="b", vy="f", y=(100, 800),
         ks=(2, 3, 4),
         text="For a concert, an arena sold {vx} balcony tickets and {vy} floor "
              "tickets. It sold {k} as many balcony tickets as floor tickets, which "
              "was {g} more balcony tickets than floor tickets. Which system of "
              "equations can be solved to find {vx} and {vy}?"),
    dict(key="website", shape="times_diff", vx="p", vy="c", y=(200, 2000),
         ks=(2, 3, 4, 5),
         text="During one week, a museum's website had {vx} visits from phones and "
              "{vy} visits from computers. The number of visits from phones was {k} "
              "the number of visits from computers, and there were {g} more visits "
              "from phones than from computers. Which system of equations represents "
              "these data?"),
    dict(key="recycling", shape="times_diff", vx="p", vy="t", y=(20, 150),
         ks=(2, 3, 4, 5, 6),
         text="A school collected {vx} kilograms of paper and {vy} kilograms of "
              "plastic for recycling. The mass of the paper was {k} the mass of the "
              "plastic, and the school collected {g} more kilograms of paper than of "
              "plastic. Which system of equations represents this situation?"),
    # x + add = k·y, y = x − gap
    dict(key="ages", shape="sum_times", vx="p", vy="c", x=(8, 45), ks=(2, 3),
         text="Paolo is {vx} years old, and his cousin is {vy} years old. The sum of "
              "Paolo's age and {add} is {k} his cousin's age, and his cousin is {gap} "
              "years younger than Paolo. Which system of equations represents this "
              "situation?"),
    dict(key="plants", shape="sum_times", vx="t", vy="b", x=(12, 90), ks=(2, 3),
         text="In a garden, a tomato plant is {vx} centimeters tall and a bean plant "
              "is {vy} centimeters tall. The tomato plant's height plus {add} "
              "centimeters is {k} the bean plant's height, and the bean plant is "
              "{gap} centimeters shorter than the tomato plant. Which system of "
              "equations describes the two heights?"),
    dict(key="scores", shape="sum_times", vx="j", vy="t", x=(15, 90), ks=(2, 3),
         text="In a board game, Jada scored {vx} points and Theo scored {vy} points. "
              "If Jada had scored {add} more points, her score would have been {k} "
              "Theo's score. Theo scored {gap} fewer points than Jada. Which system "
              "of equations represents this situation?"),
    dict(key="savings", shape="sum_times", vx="r", vy="s", x=(20, 150), ks=(2, 3),
         text="Ravi has saved {vx} dollars and Sara has saved {vy} dollars. If Ravi "
              "saved ${add} more, he would have {k} as much as Sara. Sara has saved "
              "${gap} less than Ravi. Which system of equations represents this "
              "situation?"),
]


def model_relation_med1(rng: random.Random, seed: int, *, scene=None, k=None,
                        y0=None, d=None, x0=None, add=None, wrongs=None) -> Item:
    """Two relations stated in words; which system says both?"""
    s = REL_MED[rng.randrange(len(REL_MED))] if scene is None else \
        next(x for x in REL_MED if x["key"] == scene)
    vx, vy, shape = s["vx"], s["vy"], s["shape"]
    k = Q(int(k) if k is not None else rng.choice(s["ks"]))
    X, Y = vx, vy
    if shape == "times_plus":
        y0 = Q(int(y0) if y0 is not None else rng.randint(*s["y"]))
        d = Q(int(d) if d is not None else rng.randint(*s["d"]))
        x0 = k * y0 + d
        T = x0 + y0
        if len({k, d, T}) < 3:
            raise ItemError("a repeated number would make two options read the same")
        stem = sent(s["text"].format(vx=X, vy=Y, d=num(d), k=_times(k), T=num(T)))
        rel = solved(1, X, k, Y, d)
        tot = std(1, 1, T, X, Y)
        key = opt_pair(rel, tot)
        pool = {
            "reverse": Mis("made the smaller quantity the multiple of the larger one",
                           opt_pair(solved(1, Y, k, X, d), tot)),
            "offset_sign": Mis(f"subtracted the {num(d)} instead of adding it",
                               opt_pair(solved(1, X, k, Y, -d), tot)),
            "offset_side": Mis(f"added the {num(d)} to the wrong quantity",
                               opt_pair(f"{X} + {num(d)} = {coef(k, Y)}", tot)),
            "multiple_of_sum": Mis(f"multiplied the {num(d)} by {num(k)} as well, as "
                                   f"if it were inside the multiple",
                                   opt_pair(f"{X} = {num(k)}({Y} + {num(d)})", tot)),
            "diff_for_sum": Mis("wrote the total as a difference of the two "
                                "quantities", opt_pair(rel, std(1, -1, T, X, Y))),
            "swap_numbers": Mis("used the total as the multiplier and the multiplier "
                                "as the total",
                                opt_pair(solved(1, X, T, Y, d), std(1, 1, k, X, Y))),
        }
        P = {"kind": "sys_relation_med", "scene": s["key"], "shape": shape,
             "k": _p(k), "a": _p(d), "b": _p(T), "vx": X, "vy": Y}
        rationale = sent(f"{num(d)} more than {_times(k)} {Y} is {coef(k, Y)} + "
                         f"{num(d)}, so {rel}, and the total gives {tot}.")
    elif shape == "times_diff":
        y0 = Q(int(y0) if y0 is not None else rng.randint(*s["y"]))
        x0 = k * y0
        g = x0 - y0
        if g == k:
            raise ItemError("a repeated number would make two options read the same")
        stem = sent(s["text"].format(vx=X, vy=Y, k=_times(k), g=num(g)))
        rel = solved(1, X, k, Y, 0)
        dif = std(1, -1, g, X, Y)
        key = opt_pair(rel, dif)
        pool = {
            "reverse": Mis("made the smaller quantity the multiple of the larger one",
                           opt_pair(solved(1, Y, k, X, 0), dif)),
            "diff_reversed": Mis("subtracted the larger quantity from the smaller one",
                                 opt_pair(rel, std(1, -1, g, Y, X))),
            "sum_for_diff": Mis(f"read '{num(g)} more' as a total of the two "
                                "quantities", opt_pair(rel, std(1, 1, g, X, Y))),
            "swap_numbers": Mis("used the difference as the multiplier and the "
                                "multiplier as the difference",
                                opt_pair(solved(1, X, g, Y, 0), std(1, -1, k, X, Y))),
            "both_reversed": Mis("reversed both relations, making the smaller quantity "
                                 "the larger one",
                                 opt_pair(solved(1, Y, k, X, 0),
                                          std(1, -1, g, Y, X))),
        }
        P = {"kind": "sys_relation_med", "scene": s["key"], "shape": shape,
             "k": _p(k), "a": _p(0), "b": _p(g), "vx": X, "vy": Y}
        rationale = sent(f"The first quantity is {_times(k)} the second, so {rel}, "
                         f"and it is {num(g)} more than the second, so {dif}.")
    else:
        if shape != "sum_times":
            raise ItemError(f"unknown shape {shape!r}")
        # x + add = k(x − gap), so x = (add + k·gap)/(k − 1)
        if x0 is None:
            gap = Q(rng.randint(2, 15))
            add = Q(int(add) if add is not None else rng.randint(2, 15))
            x0 = (add + k * gap) / (k - 1)
        x0, add = Q(x0), Q(int(add))
        gap = ((k - 1) * x0 - add) / k
        y0 = x0 - gap
        lo, hi = s["x"]
        if x0.denominator != 1 or not lo <= x0 <= hi:
            raise ItemError("the first quantity is not a whole number in range")
        if gap.denominator != 1 or gap < 2 or y0 < 2 or len({k, add, gap}) < 3:
            raise ItemError("the gap should be a whole number of at least 2")
        stem = sent(s["text"].format(vx=X, vy=Y, add=num(add), k=_times(k),
                                     gap=num(gap)))
        left = f"{X} + {num(add)} = {coef(k, Y)}"
        right = solved(1, Y, 1, X, -gap)
        flipped = f"{Y} = {num(gap)} {MINUS} {X}"
        bracket = f"{num(k)}({X} + {num(add)}) = {Y}"
        key = opt_pair(left, right)
        pool = {
            "reverse_diff": Mis("subtracted the quantity from the gap instead of the "
                                "gap from the quantity", opt_pair(left, flipped)),
            "multiply_left": Mis("multiplied the sum by the multiplier instead of the "
                                 "other quantity", opt_pair(bracket, right)),
            "both": Mis("multiplied the wrong side and subtracted the wrong way round",
                        opt_pair(bracket, flipped)),
            "add_other": Mis(f"added the {num(add)} to the product instead of to the "
                             "first quantity", opt_pair(solved(1, X, k, Y, add), right)),
            "reverse_gap": Mis(f"took the {num(gap)} away from the wrong quantity",
                               opt_pair(left, solved(1, X, 1, Y, -gap))),
        }
        P = {"kind": "sys_relation_med", "scene": s["key"], "shape": shape,
             "k": _p(k), "a": _p(add), "b": _p(gap), "vx": X, "vy": Y}
        rationale = sent(f"'{_times(k)}' multiplies {Y}, not the sum, so the first "
                         f"equation is {left}; {Y} is {num(gap)} less than {X}, so "
                         f"{right}.")
    if wrongs is None:
        mis = _order(pool, rng)
    else:
        mis = [pool[w] for w in wrongs if pool[w].value is not None]
    ch, why, letter = assemble_text(key, mis, rng)
    return Item("sys.model_relation_med1", "modelling two stated relations",
                "medium", seed, stem, "mcq", E(1), letter, rationale, ch, why, ch,
                params=P)


# ========================= medium: a count and a total that needs translating
#
# Rules option_check.py reads the stem by: numbers appear in the order rate of
# vx, rate of vy, number of items, total; a "minus"/"loses" scene subtracts the
# vy rate; a multiplier word ("twice") stands for the vx rate when the vy rate
# is 1; a "cents" scene gives its total in dollars. vx is named before vy.

TOTAL_MED = [
    dict(key="trivia", shape="penalty", vx="c", vy="w",
         text="In a trivia contest, a team earns {p} points for each correct answer "
              "and loses {qp} for each incorrect answer. One team answered {n} "
              "questions and finished with {S} points. If {vx} is the number of "
              "questions the team answered correctly and {vy} is the number it "
              "answered incorrectly, which system of equations represents this "
              "situation?"),
    dict(key="archery", shape="penalty", vx="h", vy="m",
         text="At an archery festival, a player gains {p} points for each arrow that "
              "hits the target and loses {qp} for each arrow that misses it. "
              "Jonah shot {n} arrows and ended with {S} points. Let {vx} be the "
              "number of Jonah's arrows that hit the target and {vy} the number "
              "that missed. Which system of equations represents this situation?"),
    dict(key="coding", shape="penalty", vx="x", vy="y",
         text="In a coding contest, a program earns {p} points for each test it "
              "passes and loses {qp} for each test it fails. A team's program "
              "was run on {n} tests and scored {S} points. Which system of equations "
              "can be solved to find the number of tests passed, {vx}, and the "
              "number of tests failed, {vy}?"),
    dict(key="quiz", shape="times_minus", vx="r", vy="w",
         text="In a quiz game, a player's score is {k} the number of questions "
              "answered correctly minus the number answered incorrectly. Lena "
              "answered {n} questions and scored {S} points. If {vx} is the number "
              "of questions she answered correctly and {vy} is the number she "
              "answered incorrectly, which system of equations represents this "
              "situation?"),
    dict(key="typing", shape="times_minus", vx="c", vy="e",
         text="On a typing test, a student's score is {k} the number of words typed "
              "correctly minus the number of words typed with an error. Marco typed "
              "{n} words and earned a score of {S}. Which system of equations can be "
              "used to find the number of words he typed correctly, {vx}, and the "
              "number he typed with an error, {vy}?"),
    dict(key="copies", shape="cents", vx="b", vy="c",
         text="A print shop charges {p} cents for each black-and-white copy and {q} "
              "cents for each color copy. A customer made {n} copies and paid {T} in "
              "all. If {vx} is the number of black-and-white copies and {vy} is the "
              "number of color copies, which system of equations represents this "
              "situation?"),
    dict(key="stamps", shape="cents", vx="x", vy="y",
         text="A post office sells postcard stamps for {p} cents each and letter "
              "stamps for {q} cents each. Mia bought {n} of these stamps and paid "
              "{T}. Which system of equations can be used to find the number of "
              "postcard stamps, {vx}, and the number of letter stamps, {vy}, that "
              "she bought?"),
    dict(key="snacks", shape="cents", vx="f", vy="g",
         text="At a school snack bar, pieces of fruit cost {p} cents each and "
              "granola bars cost {q} cents each. On Monday the snack bar sold {n} "
              "pieces of fruit and granola bars and collected {T}. If {vx} is the "
              "number of pieces of fruit sold and {vy} is the number of granola bars "
              "sold, which system of equations represents this situation?"),
]


def model_total_value_med1(rng: random.Random, seed: int, *, scene=None, p=None,
                           qq=None, n=None, x0=None, wrongs=None) -> Item:
    """x + y = a count, and a total that subtracts or changes units."""
    s = TOTAL_MED[rng.randrange(len(TOTAL_MED))] if scene is None else \
        next(x for x in TOTAL_MED if x["key"] == scene)
    X, Y, shape = s["vx"], s["vy"], s["shape"]
    if shape == "cents":
        p = Q(int(p) if p is not None else rng.choice(range(10, 80, 5)))
        qq = Q(int(qq) if qq is not None else rng.choice(range(int(p) + 5, 100, 5)))
        n = Q(int(n) if n is not None else rng.randint(12, 60))
    elif shape == "penalty":
        p = Q(int(p) if p is not None else rng.randint(2, 6))
        qq = Q(int(qq) if qq is not None else rng.randint(1, 3))
        n = Q(int(n) if n is not None else rng.randint(10, 50))
    else:
        p = Q(int(p) if p is not None else rng.choice([2, 3, 4]))
        qq = Q(1)
        n = Q(int(n) if n is not None else rng.randint(20, 60))
    # a score story has more right than wrong; a purchase can go either way
    lo = 1 if shape == "cents" else (int(n) + 2) // 2
    x0 = Q(int(x0) if x0 is not None else rng.randint(lo, int(n) - 1))
    y0 = n - x0
    if p == qq or x0 <= 0 or y0 <= 0:
        raise ItemError("the two kinds need different rates and both must occur")
    count = std(1, 1, n, X, Y)
    if shape == "cents":
        cents = p * x0 + qq * y0
        T = cents / 100
        if cents == n:
            raise ItemError("the total and the count would read the same")
        stem = sent(s["text"].format(vx=X, vy=Y, p=num(p), q=num(qq), n=num(n),
                                     T=money(T, 2)))
        value = std(p, qq, cents, X, Y)
        key = opt_pair(count, value)
        pool = {
            "unit_mix": Mis("wrote the prices in cents but the total in dollars",
                            opt_pair(count, f"{side(p, qq, X, Y)} = {dec(T, 2)}")),
            "unit_mix_other": Mis("wrote the prices in dollars but the total in cents",
                                  opt_pair(count, f"{side(p / 100, qq / 100, X, Y, 'dec')}"
                                                  f" = {num(cents)}")),
            "swap_prices": Mis("swapped the two prices, so each unknown carries the "
                               "other one's price",
                               opt_pair(count, std(qq, p, cents, X, Y))),
            "swap_unit_mix": Mis("swapped the two prices and wrote the total in dollars "
                                 "beside prices in cents",
                                 opt_pair(count, f"{side(qq, p, X, Y)} = {dec(T, 2)}")),
            "swap_totals": Mis("used the amount paid as the number of items and the "
                               "number of items as the amount paid",
                               opt_pair(std(1, 1, cents, X, Y), std(p, qq, n, X, Y))),
        }
        rationale = sent(f"Counting the items gives {count}. {money(T, 2)} is "
                         f"{num(cents)} cents, so adding up the cost in cents gives "
                         f"{value}.")
        P = {"kind": "sys_total_med", "scene": s["key"], "shape": shape, "p": _p(p),
             "q": _p(qq), "n": _p(n), "t": _p(cents), "vx": X, "vy": Y}
    else:
        S = p * x0 - qq * y0
        if S < 10 or S == n:
            raise ItemError("the score should be a real score and differ from the count")
        qp = f"{num(qq)} point" + ("" if qq == 1 else "s")
        stem = sent(s["text"].format(vx=X, vy=Y, p=num(p), qp=qp, n=num(n),
                                     S=num(S), k=_times(p) if shape == "times_minus"
                                     else ""))
        value = std(p, -qq, S, X, Y)
        key = opt_pair(count, value)
        pool = {
            "penalty_added": Mis("added the points taken away instead of "
                                 "subtracting them", opt_pair(count, std(p, qq, S, X, Y))),
            "swap_rates": Mis(("applied the multiplier to the wrong count"
                               if shape == "times_minus" else
                               "gave each kind the other kind's points"),
                              opt_pair(count, std(qq, -p, S, X, Y))),
            "swap_totals": Mis("used the final score as the total count and the "
                               "total count as the final score",
                               opt_pair(std(1, 1, S, X, Y), std(p, -qq, n, X, Y))),
            "reverse_sub": Mis("wrote the subtraction the wrong way round",
                               opt_pair(count, std(qq, -p, S, Y, X))),
            "count_diff": Mis("subtracted the two counts instead of adding them",
                              opt_pair(std(1, -1, n, X, Y), value)),
        }
        rationale = sent(f"The two counts add to {num(n)}, so {count}. Each one "
                         f"counted by {X} adds {num(p)} points and each one counted "
                         f"by {Y} takes away {num(qq)}, so {value}.")
        P = {"kind": "sys_total_med", "scene": s["key"], "shape": shape, "p": _p(p),
             "q": _p(qq), "n": _p(n), "t": _p(S), "vx": X, "vy": Y}
    if wrongs is None:
        mis = _order(pool, rng)
        # the key prints no decimal point; if all three wrong answers did, the
        # key would be the one whole-number system among them
        if all("." in m.value for m in mis[:3]):
            raise ItemError("every wrong answer prints a decimal beside a whole key")
    else:
        mis = [pool[w] for w in wrongs if pool[w].value is not None]
    ch, why, letter = assemble_text(key, mis, rng)
    return Item("sys.model_total_value_med1", "modelling a count and a total",
                "medium", seed, stem, "mcq", E(1), letter, rationale, ch, why, ch,
                params=P)


# ===================================== easy: one is k times the other; a total
#
# "second" is the smaller amount and "first" the larger, k times it. Every scene
# carries both questions; a draw asks for the larger one three times in four,
# and places the key at B, C or D by how many of the named wrong answers above it
# it prints (a draw that asks for the smaller amount is keyed A).

RP_EASY = [
    dict(key="shells", small=(3, 20), ks=(2, 3, 4, 5),
         text="Ines and her brother collected {g} seashells in all. Ines collected "
              "{k} as many seashells as her brother did.",
         ask1="How many seashells did Ines collect?",
         ask2="How many seashells did her brother collect?"),
    dict(key="fruit", small=(5, 40), ks=(2, 3, 4),
         text="A fruit stand sold {g} apples and pears on Saturday. It sold {k} as "
              "many apples as pears.",
         ask1="How many apples did the fruit stand sell on Saturday?",
         ask2="How many pears did the fruit stand sell on Saturday?"),
    dict(key="cards", small=(5, 40), ks=(2, 3, 4, 5),
         text="Together, Dev and Noor have {g} trading cards. Dev has {k} as many "
              "cards as Noor.",
         ask1="How many trading cards does Dev have?",
         ask2="How many trading cards does Noor have?"),
    dict(key="vote", small=(3, 8), ks=(2, 3),
         text="In a class vote, each of {g} students chose either a museum trip or a "
              "zoo trip. {K} as many students chose the museum as chose the zoo.",
         ask1="How many students chose the museum trip?",
         ask2="How many students chose the zoo trip?"),
    dict(key="reading", small=(2, 10), ks=(2, 3, 4, 5),
         text="Over the summer, Ana and Luis read {g} books altogether. Luis read {k} "
              "as many books as Ana.",
         ask1="How many books did Luis read?", ask2="How many books did Ana read?"),
    dict(key="parking", small=(4, 30), ks=(2, 3, 4),
         text="There are {g} vehicles in a parking lot, and each one is either a car "
              "or a motorcycle. There are {k} as many cars as motorcycles.",
         ask1="How many cars are in the parking lot?",
         ask2="How many motorcycles are in the parking lot?"),
]

RP_EASY_ALT = [
    dict(key="rope", small=(2, 12), ks=(2, 3, 4),
         text="A rope {g} meters long is cut into two pieces, and the longer piece is "
              "{k} as long as the shorter piece.",
         ask1="What is the length, in meters, of the longer piece?",
         ask2="What is the length, in meters, of the shorter piece?"),
    dict(key="drink", small=(2, 6), ks=(2, 3),
         text="A punch bowl holds {g} cups of a drink made only of orange juice and "
              "sparkling water. The drink has {k} as much orange juice as sparkling "
              "water.",
         ask1="How many cups of orange juice are in the punch bowl?",
         ask2="How many cups of sparkling water are in the punch bowl?"),
    dict(key="clothes", small=(8, 30), ks=(2, 3, 4),
         text="Kai spent ${g} on a jacket and a shirt. The jacket cost {k} as much as "
              "the shirt.",
         ask1="How much, in dollars, did the jacket cost?",
         ask2="How much, in dollars, did the shirt cost?"),
    dict(key="practice", small=(2, 15), ks=(2, 3, 4),
         text="Last month, Rosa practiced piano and guitar for a total of {g} hours. "
              "She practiced piano for {k} as many hours as guitar.",
         ask1="For how many hours did Rosa practice piano?",
         ask2="For how many hours did Rosa practice guitar?"),
    dict(key="crops", small=(10, 90), ks=(2, 3, 4, 5),
         text="A farmer planted {g} acres with corn and soybeans. The number of acres "
              "of corn is {k} the number of acres of soybeans.",
         ask1="How many acres of corn did the farmer plant?",
         ask2="How many acres of soybeans did the farmer plant?"),
    dict(key="bike", small=(5, 25), ks=(2, 3), qfirst=True,
         text="she biked {g} kilometers over the weekend and biked {k} as far on "
              "Sunday as on Saturday",
         ask1="How many kilometers did Wen bike on Sunday if",
         ask2="How many kilometers did Wen bike on Saturday if"),
]


def _ktimes(k) -> str:
    return "twice" if int(q(k)) == 2 else f"{num(k)} times"


def _easy(name: str, kind: str, scenes: list, rng: random.Random, seed: int, scene,
          k, small, ask, wrongs) -> Item:
    s = scenes[rng.randrange(len(scenes))] if scene is None else \
        next(x for x in scenes if x["key"] == scene)
    ask = ask or rng.choice(["first", "first", "first", "second"])
    # how many named wrong answers print below the key when the larger amount is
    # asked: 3 (key D) needs g/k and g/2 whole and different, so k is not 2 and
    # the smaller amount is a multiple of k; 2 (key C) needs g/2 whole
    below = rng.choice([1, 2, 3]) if ask == "first" and wrongs is None else 0
    if k is None:
        ks = [kk for kk in s["ks"] if kk != 2] if below == 3 else list(s["ks"])
        k = rng.choice(ks)
    k = Q(int(k))
    if small is None:
        lo, hi = s["small"]
        step = int(k) if below == 3 else (2 if below == 2 and int(k) % 2 == 0 else 1)
        small = rng.choice([v for v in range(lo, hi + 1) if v % step == 0])
    small = Q(int(small))
    big = k * small
    g = big + small
    key = big if ask == "first" else small
    kt = _ktimes(k)
    # a sentence never opens on a numeral
    K = {2: "Twice", 3: "Three times", 4: "Four times", 5: "Five times"}[int(k)]
    body = s["text"].format(g=num(g), k=kt, K=K)
    question = s["ask1"] if ask == "first" else s["ask2"]
    stem = sent(f"{question} {body}?" if s.get("qfirst") else f"{body} {question}")
    def whole(v):
        v = q(v)
        return v if v.denominator == 1 and v > 0 and v != key else None
    pool = {
        "other": Mis("found the smaller amount instead" if ask == "first" else
                     f"found the larger amount, the one that is {kt} the other, "
                     "instead", small if ask == "first" else big),
        "over_k": Mis(f"divided the total by {num(k)} instead of by {num(k + 1)}, "
                      "forgetting that the total includes both amounts",
                      whole(g / k)),
        "half": Mis("split the total evenly between the two amounts", whole(g / 2)),
        "total": Mis("gave the total for both amounts", g),
        "minus_k": Mis(f"subtracted {num(k)} from the total instead of dividing",
                       whole(g - k)),
        "k_total": Mis(f"multiplied the total by {num(k)} instead of dividing it",
                       g * k),
    }
    if wrongs is None:
        seen, lower, above = {key}, [], []
        names = list(pool)
        rng.shuffle(names)
        for nm in names:
            v = pool[nm].value
            if v is None or v in seen or (ask == "second" and nm == "k_total"):
                continue
            seen.add(v)
            (lower if v < key else above).append(nm)
        if ask == "first":
            j = 3 - below                     # wrong answers above the key: D, C, B
            if len(above) < j or len(lower) < below:
                raise ItemError("not enough named wrong answers on one side")
            wrongs = lower[:below] + above[:j]
        else:
            if len(above) < 3:
                raise ItemError("not enough named wrong answers above the key")
            wrongs = above[:3]
    mis = [pool[w] for w in wrongs if pool[w].value is not None]
    P = {"kind": kind, "scene": s["key"], "k": _p(k), "g": _p(g), "ask": ask}
    rationale = sent(f"The larger amount is {num(k)} times the smaller, so together "
                     f"they make {num(k + 1)} times the smaller: {num(k + 1)} times "
                     f"the smaller is {num(g)}, the smaller amount is {num(small)}, "
                     f"and the larger is {num(big)}.")
    keyx = E(key)
    ch, tex, why, letter = choices(keyx, mis, rng)
    return Item(name, "a multiple and a total", "easy", seed, stem, "mcq", keyx,
                letter, rationale, ch, why, tex, params=P)


def relation_pair_easy1(rng: random.Random, seed: int, *, scene=None, k=None,
                        small=None, ask=None, wrongs=None) -> Item:
    """One count is k times the other, and the total is given; one of the counts."""
    return _easy("sys.relation_pair_easy1", "sys_relation_easy1", RP_EASY, rng, seed,
                 scene, k, small, ask, wrongs)


def relation_pair_easy1_alt1(rng: random.Random, seed: int, *, scene=None, k=None,
                             small=None, ask=None, wrongs=None) -> Item:
    """The same in measures: lengths, volumes, money, hours, area, distance."""
    # every template at one seed gets the same rng stream; a stream of its own,
    # still fixed by the seed, keeps this sibling from repeating
    # relation_pair_easy1's ask, key letter and (where the scene ranges
    # overlap) its numbers at the same seed
    own = random.Random(f"sys.relation_pair_easy1_alt1:{rng.random()!r}")
    return _easy("sys.relation_pair_easy1_alt1", "sys_relation_easy1_alt1",
                 RP_EASY_ALT, own, seed, scene, k, small, ask, wrongs)
