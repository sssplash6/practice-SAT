"""The easy tier: one step, friendly numbers, a direct question.

Twenty-two of the eighty-five official items are easy, and they are short: a
square root undone (x² = 64), a radical squared once (√(x + 4) = 11), a line
put into y = x², a formula from science or business rearranged for one letter
(P = W/t, T = PQ). Several of those shapes are reproduced by templates whose
free draws are medium, because the same template also makes the harder
versions. The templates here draw only the easy versions, and two of them put
the one-step equation into a real situation the way the official formula items
do.

Three templates wrap an existing one (the radical, the line and curve, and the
formula). Nothing about the wrapped template's own draws changes: the wrapper
chooses the numbers, calls it with them and renames what it returns. The other
three -- a factored equation, a square in a situation, an absolute value in a
situation -- are written out here with pools of their own.

`audit.py` re-derives each of them from its parameters; `option_check.py`
reads every printed option back against the printed equation.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ..kit import MINUS, cap, displayed, join, mono, num, paren, q, sent
from ....item import Item, ItemError, Mis
from .literal import isolate_factor
from .solve import (ANY_SOLUTION, ASKS, _p, _strike, _value_item,
                    radical_equation)
from .system import curve_line_system, spec_terms as T

__all__ = ["radical_equation_easy1", "curve_line_system_easy1",
           "isolate_factor_easy1", "factored_equation_easy1",
           "square_equation_easy1", "absolute_equation_easy1"]


def _named(item):
    """Refuse a draw whose pool ran short and was patched with a near-miss.

    `assemble` fills a short pool with key ± 1, which no misconception
    explains. The easy pools are small, so the rare draw where two of their
    values coincide is redrawn rather than shipped with an unnamed option.
    """
    if item.fmt == "mcq":
        keyed = "ABCD".index(item.answer)
        for i, why in enumerate(item.reasons):
            if i != keyed and (not why or "near-miss" in why):
                raise ItemError("a distractor no misconception explains")
    return item


def _renamed(item, template: str, kind: str):
    """The wrapped template's item, filed under this template's own name."""
    item.template = template
    item.params = dict(item.params, kind=kind)
    return _named(item)


# ------------------------------------------------- √(x + b) = c, squared once

def radical_equation_easy1(rng: random.Random, seed: int, *, b=None, c=None,
                           ask=None, fmt=None, wrongs=None) -> Item:
    """√(x + b) = c: square both sides, then undo one addition (official 1.12).

    The coefficient of x is always 1 and the right-hand side is a small whole
    number, so the item is one square and one subtraction. The extraneous-root
    shape stays in the medium template.
    """
    # b > 0 only: the parent's "added the number inside the radical instead of
    # subtracting it" reads backwards when the radical prints x − b
    b = rng.randint(1, 30) if b is None else b
    c = rng.randint(2, 12) if c is None else c
    if c * c - b <= 0:
        raise ItemError("keep the easy tier's answer a positive whole number")
    ask = ask or rng.choice(["what_value", "what_value", "which"])
    fmt = fmt or ("mcq" if ask == "which" else rng.choice(["spr", "spr", "mcq"]))
    item = radical_equation(rng, seed, shape="simple", a=1, b=b, c=c, ask=ask,
                            fmt=fmt, wrongs=wrongs, difficulty="easy")
    return _renamed(item, "nleq.radical_equation_easy1", "nleq_radical_easy1")


# ------------------------------------------------ a line put into a parabola

def curve_line_system_easy1(rng: random.Random, seed: int, *, shape=None, r=None,
                            s=None, a=None, b=None, ask=None, frame=None,
                            branch=None, wrongs=None) -> Item:
    """y = x² with a line, or y = ax² + b with y = ax + b (official 1.5, 1.21).

    Substituting the line gives a quadratic whose whole-number roots are
    chosen first, so the student can test the four options or solve one
    factorable quadratic; nothing else is asked.
    """
    shape = shape or rng.choice(["square", "square", "shared"])
    if shape == "square":
        if r is None:
            r, s = rng.sample([i for i in range(-6, 7)], 2)
        r, s = Q(r), Q(s)
        if r == s:
            raise ItemError("the line has to cross the parabola twice")
        # x² = mx + b has the roots r and s when m = r + s and b = −rs
        m, k = r + s, -r * s
        curve = T([(1, "y")], [(1, "x2")])
        # x + y = 12 is how the source prints a line whose slope is negative
        if m < 0 and k and rng.random() < 0.6:
            line = T([(-m, "x"), (1, "y")], [(k, "")])
            slope_shown = -m
        else:
            line = T([(1, "y")], [(m, "x"), (k, "")])
            slope_shown = m
        lead = Q(1)
    elif shape == "shared":
        a = Q(rng.randint(2, 9) if a is None else a)
        b = Q(rng.choice([i for i in range(-9, 10) if i]) if b is None else b)
        # ax² + b = ax + b leaves x(x − 1) = 0
        curve = T([(1, "y")], [(a, "x2"), (b, "")])
        line = T([(1, "y")], [(a, "x"), (b, "")])
        slope_shown, lead = a, a
    else:
        raise ItemError(f"unknown shape {shape!r}")
    ask = ask or rng.choice(["possible_x", "which_pair", "which_pair",
                             "one_possible_x"])
    frame = frame or {"possible_x": rng.choice(["possible_x", "could_be_x"]),
                      "which_pair": rng.choice(["which_pair", "which_pair_plain"]),
                      "one_possible_x": rng.choice(["one_possible_x",
                                                    "one_solution_x"])}[ask]
    item = curve_line_system(rng, seed, curve=curve, line=line, ask=ask,
                             frame=frame, branch=branch or rng.choice(["lo", "hi"]),
                             wrongs=wrongs, difficulty="easy",
                             coef_as_printed=False)
    # The parent's old pool reads a coefficient off its own A·x² + B·x + C·y +
    # D = 0 form, whose sign is not always the printed one (y = 3x + 9 has
    # B = −3). The parent now prints the page's own number, but this template
    # keeps the old pool (coef_as_printed=False) so that its output does not
    # move, and so it still redraws a draw that would offer such a value under
    # "read the coefficient" rather than ship a reason that does not match.
    printed = {"read the coefficient of x in the line as the answer": slope_shown,
               "read the coefficient of x² in the curve as the answer": lead}
    for text, why in zip(item.choices, item.reasons):
        if why in printed and text != num(printed[why]):
            raise ItemError("a coefficient distractor would not match the page")
    return _renamed(item, "nleq.curve_line_system_easy1", "nleq_curve_line_easy1")


# ------------------------------------------- a formula from a real situation
#
# Each formula is left = k·(top)/(bottom), the shape `isolate_factor` solves.
# `subject` names the quantity on the left with its letter in place; `says`
# describes every letter, unit included, for the "where" clause.

FORMULAS = [
    dict(left="d", top=["r", "t"], bottom=[],
         scene="A cyclist rides at a constant speed along a straight trail.",
         subject="the distance d, in miles, that the cyclist rides",
         says={"d": "d is the distance the cyclist rides, in miles",
               "r": "r is the cyclist's speed, in miles per hour",
               "t": "t is the time spent riding, in hours"}),
    dict(left="F", top=["m", "a"], bottom=[],
         scene="In a physics lab, a student pushes a cart across a smooth floor.",
         subject="the net force F, in newtons, on the cart",
         says={"F": "F is the net force on the cart, in newtons",
               "m": "m is the mass of the cart, in kilograms",
               "a": "a is the cart's acceleration, in meters per second squared"}),
    dict(left="V", top=["I", "R"], bottom=[],
         scene="An electrician tests a resistor in a simple circuit.",
         subject="the voltage V, in volts, across the resistor",
         says={"V": "V is the voltage across the resistor, in volts",
               "I": "I is the current through the resistor, in amperes",
               "R": "R is the resistance, in ohms"}),
    dict(left="W", top=["F", "d"], bottom=[],
         scene="A crane at a construction site lifts a steel beam straight up.",
         subject="the work W, in joules, that the crane does",
         says={"W": "W is the work the crane does, in joules",
               "F": "F is the force the crane applies, in newtons",
               "d": "d is the distance the beam is lifted, in meters"}),
    dict(left="p", top=["m", "v"], bottom=[],
         scene="A hockey puck slides across the ice.",
         subject="the momentum p, in kilogram-meters per second, of the puck",
         says={"p": "p is the momentum of the puck, in kilogram-meters per second",
               "m": "m is the mass of the puck, in kilograms",
               "v": "v is the puck's velocity, in meters per second"}),
    dict(left="D", top=["m"], bottom=["V"],
         scene="A geologist measures a sample of rock.",
         subject="the density D, in grams per cubic centimeter, of the sample",
         says={"D": "D is the density of the sample, in grams per cubic "
                    "centimeter",
               "m": "m is the mass of the sample, in grams",
               "V": "V is the volume of the sample, in cubic centimeters"}),
    dict(left="P", top=["F"], bottom=["A"],
         scene="An engineer checks the load on the base of a support column.",
         subject="the pressure P, in pascals, on the base of the column",
         says={"P": "P is the pressure on the base, in pascals",
               "F": "F is the force pressing on the base, in newtons",
               "A": "A is the area of the base, in square meters"}),
    dict(left="E", top=["d"], bottom=["g"],
         scene="A family keeps track of the gasoline their car uses on a road trip.",
         subject="the car's fuel economy E, in miles per gallon",
         says={"E": "E is the car's fuel economy, in miles per gallon",
               "d": "d is the distance driven, in miles",
               "g": "g is the amount of gasoline used, in gallons"}),
    dict(left="C", top=["n", "p"], bottom=[],
         scene="A school club buys tickets for a trip to a science museum.",
         subject="the total cost C, in dollars, of the tickets",
         says={"C": "C is the total cost of the tickets, in dollars",
               "n": "n is the number of tickets bought",
               "p": "p is the price of one ticket, in dollars"}),
    dict(left="E", top=["h", "w"], bottom=[],
         scene="A student works a part-time job at the public library.",
         subject="the student's earnings E, in dollars, for one week",
         says={"E": "E is the student's earnings for the week, in dollars",
               "h": "h is the number of hours worked that week",
               "w": "w is the hourly wage, in dollars per hour"}),
    dict(left="D", top=["P"], bottom=["A"],
         scene="A city planner compares how crowded several counties are.",
         subject="the population density D, in people per square mile, of a "
                 "county",
         says={"D": "D is the county's population density, in people per square "
                    "mile",
               "P": "P is the county's population",
               "A": "A is the county's land area, in square miles"}),
    dict(left="I", top=["P", "r", "t"], bottom=[],
         scene="A savings account earns simple interest.",
         subject="the interest I, in dollars, that the account earns",
         says={"I": "I is the interest earned, in dollars",
               "P": "P is the amount deposited, in dollars",
               "r": "r is the annual interest rate, written as a decimal",
               "t": "t is the number of years the money stays in the account"}),
    dict(left="V", top=["l", "w", "h"], bottom=[],
         scene="A shipping company packs orders in boxes shaped like rectangular "
               "prisms.",
         subject="the volume V, in cubic inches, of a box",
         says={"V": "V is the volume of the box, in cubic inches",
               "l": "l is its length, in inches",
               "w": "w is its width, in inches",
               "h": "h is its height, in inches"}),
    dict(left="A", top=["b", "h"], bottom=[], k=Q(1, 2),
         scene="A quilter cuts triangular pieces of fabric for a new design.",
         subject="the area A, in square inches, of one triangular piece",
         says={"A": "A is the area of one piece, in square inches",
               "b": "b is the length of its base, in inches",
               "h": "h is its height, in inches"}),
    dict(left="Q", top=["I", "t"], bottom=[],
         scene="A phone battery is charged with a steady current.",
         subject="the electric charge Q, in coulombs, delivered to the battery",
         says={"Q": "Q is the charge delivered, in coulombs",
               "I": "I is the current, in amperes",
               "t": "t is the charging time, in seconds"}),
    dict(left="E", top=["P", "t"], bottom=[],
         scene="A household tracks the electricity used by a space heater.",
         subject="the energy E, in kilowatt-hours, that the heater uses",
         says={"E": "E is the energy used, in kilowatt-hours",
               "P": "P is the heater's power, in kilowatts",
               "t": "t is the time the heater runs, in hours"}),
    dict(left="W", top=["m", "g"], bottom=[],
         scene="A space agency compares the weight of a rover on different planets.",
         subject="the weight W, in newtons, of the rover",
         says={"W": "W is the rover's weight, in newtons",
               "m": "m is the rover's mass, in kilograms",
               "g": "g is the acceleration due to gravity, in meters per second "
                    "squared"}),
    dict(left="c", top=["n"], bottom=["V"],
         scene="A chemistry student dissolves salt in water to make a solution.",
         subject="the concentration c, in moles per liter, of the solution",
         says={"c": "c is the concentration of the solution, in moles per liter",
               "n": "n is the amount of salt dissolved, in moles",
               "V": "V is the volume of the solution, in liters"}),
    dict(left="D", top=["w", "k"], bottom=[],
         scene="A nurse prepares a dose of medicine based on a patient's weight.",
         subject="the dose D, in milligrams, of the medicine",
         says={"D": "D is the dose, in milligrams",
               "w": "w is the patient's weight, in kilograms",
               "k": "k is the prescribed amount of medicine per kilogram of body "
                    "weight, in milligrams per kilogram"}),
    dict(left="H", top=["A", "r"], bottom=[],
         scene="A farmer estimates the wheat harvest from one field.",
         subject="the expected harvest H, in bushels, from the field",
         says={"H": "H is the expected harvest, in bushels",
               "A": "A is the area planted, in acres",
               "r": "r is the expected yield, in bushels per acre"}),
    dict(left="N", top=["b", "t"], bottom=[],
         scene="A drummer keeps a steady tempo for an entire song.",
         subject="the number of beats N that the drummer plays",
         says={"N": "N is the number of beats played",
               "b": "b is the tempo, in beats per minute",
               "t": "t is the length of the song, in minutes"}),
    dict(left="a", top=["S"], bottom=["n"],
         scene="A basketball coach tracks a player's scoring over a season.",
         subject="the player's scoring average a, in points per game",
         says={"a": "a is the player's scoring average, in points per game",
               "S": "S is the total number of points the player scored",
               "n": "n is the number of games the player played"}),
    dict(left="Q", top=["V"], bottom=["t"],
         scene="Engineers measure the flow of water through a pipe.",
         subject="the flow rate Q, in liters per second, of water through the pipe",
         says={"Q": "Q is the flow rate, in liters per second",
               "V": "V is the volume of water that passes through, in liters",
               "t": "t is the time, in seconds"}),
]

# {S} the subject, capitalised; {s} the subject; {where} the other letters;
# {all} every letter; {t} the target; {rest} the letters it is written in.
STORY_FRAMES = [
    "{scene} {S} is represented by the equation above, where {where}. Which of "
    "the following correctly expresses {t} in terms of {rest}?",
    "{scene} {S} can be calculated using the formula {{eq}}, where {where}. Which "
    "of the following equations gives {t} in terms of {rest}?",
    "{scene} In the equation {{eq}}, {all}. Which equation correctly expresses "
    "{t} in terms of {rest}?",
    "{scene} If {all}, then {{eq}}. Which of the following expresses {t} in "
    "terms of {rest}?",
    "{scene} The equation above gives {s}, where {where}. Which equation gives "
    "{t} in terms of {rest}?",
]


def _and(parts) -> str:
    parts = list(parts)
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        # "m is the mass, in kilograms, and a is ..." needs the comma that
        # closes the unit phrase
        joint = ", and " if "," in parts[0] else " and "
        return f"{parts[0]}{joint}{parts[1]}"
    return ", ".join(parts[:-1]) + f", and {parts[-1]}"


def isolate_factor_easy1(rng: random.Random, seed: int, *, formula=None,
                         target=None, frame=None, wrongs=None) -> Item:
    """A science, money or sports formula solved for one letter (official 1.6, 1.9).

    The mathematics, the pool and the printing are `isolate_factor`'s; this
    template only chooses the formula and writes the situation around it.
    """
    f = FORMULAS[rng.randrange(len(FORMULAS)) if formula is None else formula]
    letters = f["top"] + f["bottom"]
    target = target or rng.choice(letters)
    if target not in letters:
        raise ItemError(f"{target!r} is not a factor of this formula")
    frame = rng.randrange(len(STORY_FRAMES)) if frame is None else frame
    # the letters the answer is written in, in the order the formula prints them
    rest = [f["left"]] + [s for s in letters if s != target]
    others = [f["says"][s] for s in letters]
    story = STORY_FRAMES[frame].format(
        S=cap(f["subject"]), s=f["subject"], scene=f["scene"],
        where=_and(others), all=_and([f["says"][f["left"]]] + others),
        t=target, rest=_and(rest))
    item = isolate_factor(rng, seed, target=target, left=[(1, f["left"])],
                          k=f.get("k", 1), top=f["top"], bottom=f["bottom"],
                          story=story, wrongs=wrongs, difficulty="easy")
    return _renamed(item, "nleq.isolate_factor_easy1", "nleq_isolate_factor_easy1")


# --------------------------------------------------- (x − r)(x − s) = 0 read off

def factored_equation_easy1(rng: random.Random, seed: int, *, roots=None,
                            lead=None, ask=None, fmt=None, wrongs=None) -> Item:
    """(ax − ar)(x − s) = 0 -- each bracket set to zero gives a solution.

    The question asks for one solution (the positive one, the negative one, or
    any one of four offered), so the whole item is reading two brackets.
    `lead` is the coefficient of x in the first bracket, 1 most of the time.
    """
    ask = ask or rng.choice(["positive", "positive", "negative", "which",
                             "which_value"])
    if roots is None:
        if ask in ("positive", "negative"):
            r, s = rng.randint(1, 12), -rng.randint(1, 12)
            if rng.random() < 0.5:
                r, s = s, r
        else:
            r, s = rng.sample([i for i in range(-12, 13) if i], 2)
        roots = [r, s]
    r, s = Q(roots[0]), Q(roots[1])
    if r == s or r == 0 or s == 0:
        raise ItemError("two different non-zero solutions keep the brackets apart")
    a = Q(rng.choice([1, 1, 1, 2, 3, 4, 5]) if lead is None else lead)
    first = paren(join([mono(a, "x"), mono(-a * r, "")]))
    second = paren(join(["x", mono(-s, "")]))
    stem = displayed(f"{first}{second} = 0", ASKS[ask])
    lo, hi = min(r, s), max(r, s)
    key = {"positive": hi, "negative": lo, "which": hi, "which_value": lo}[ask]
    if ask == "positive" and not lo < 0 < hi:
        raise ItemError("this draw does not have exactly one positive solution")
    if ask == "negative" and not lo < 0 < hi:
        raise ItemError("this draw does not have exactly one negative solution")
    other = s if key == r else r
    fmt = fmt or ("mcq" if ask.startswith("which") else rng.choice(["mcq", "spr"]))

    pool = {
        "other": Mis("reported the other solution", other),
        "sign": Mis("changed the sign of the solution", -key),
        "sign_other": Mis("took the number in the other bracket with the sign it "
                          "is printed with" if other == s or a == 1 else
                          "changed the sign of the other solution", -other),
        "no_divide": Mis("never divided by the coefficient of x in the first "
                         "bracket", a * r if a != 1 and key == r else None),
        "no_divide_sign": Mis("took the number in the first bracket as printed and "
                              "never divided by the coefficient of x",
                              -a * r if a != 1 and key == r else None),
        "sum": Mis("added the two solutions instead of choosing one", r + s),
        "product": Mis("multiplied the two solutions instead of choosing one",
                       r * s),
    }
    pool = _strike(pool, [r, s], ask, key)
    names = list(pool)
    if wrongs is None:
        rng.shuffle(names)
        pool = {n: pool[n] for n in names}
    P = {"kind": "nleq_factored_easy1", "factors": [[_p(a), _p(-a * r)],
                                                    [_p(1), _p(-s)]], "ask": ask}
    rationale = sent(f"A product is zero only when one of its factors is zero, so "
                     f"{mono(a, 'x')} {MINUS if r > 0 else '+'} {num(abs(a * r))} = 0 "
                     f"or x {MINUS if s > 0 else '+'} {num(abs(s))} = 0, giving "
                     f"x = {num(r)} or x = {num(s)}.")
    return _named(_value_item("nleq.factored_equation_easy1", "a factored equation",
                              "easy", seed, stem, key, pool, wrongs, rng, rationale,
                              P, fmt, forbid=[r, s] if ask in ANY_SOLUTION else ()))


# ------------------------------------------------- a square in a real situation
#
# Each situation prints its own equation, so the student sees the one step:
# a square root, or a division and then a square root.

SQUARES = [
    ("patio", "feet", range(8, 21)),
    ("garden plot", "meters", range(5, 16)),
    ("floor tile", "inches", range(5, 25)),
    ("quilt", "inches", range(40, 91, 10)),
    ("photograph", "inches", range(5, 13)),
    ("practice field", "yards", range(40, 101, 10)),
    ("dance floor", "feet", range(12, 41)),
    ("chessboard", "inches", range(14, 23)),
    ("window", "inches", range(18, 49, 6)),
]

SQUARE_FRAMES = [
    "A square {obj} has an area of {A} square {unit}. The equation s² = {A} gives "
    "the length s, in {unit}, of each side of the {obj}. What is the value of s?",
    "s² = {A}\nThe given equation can be used to find the side length s, in "
    "{unit}, of a square {obj} with an area of {A} square {unit}. What is the "
    "side length, in {unit}, of the {obj}?",
    "The area of a square {obj} is {A} square {unit}. If s is the length of one "
    "side of the {obj}, in {unit}, then s² = {A}. What is the value of s?",
]

DROPS = [
    ("stone", "a bridge", range(2, 6)),
    ("ball", "the roof of a building", range(2, 6)),
    ("water balloon", "a balcony", range(1, 3)),
    ("rock", "the edge of a cliff", range(3, 7)),
    ("pine cone", "a tall tree", range(1, 4)),
]

DROP_FRAMES = [
    "A {obj} is dropped from {place} {d} feet above the ground. The equation "
    "16t² = {d} gives the time t, in seconds, it takes the {obj} to reach the "
    "ground. What is the value of t?",
    "16t² = {d}\nThe given equation can be used to find the time t, in seconds, "
    "it takes a {obj} dropped from {place} {d} feet high to hit the ground. How "
    "many seconds does it take the {obj} to hit the ground?",
]


def square_equation_easy1(rng: random.Random, seed: int, *, story=None, size=None,
                          obj=None, frame=None, fmt=None, wrongs=None) -> Item:
    """s² = A for a square's side, or 16t² = d for a dropped object's fall time.

    The answer is the positive square root, the only one the situation allows,
    and the wrong answers are what a student does instead of taking it.
    """
    story = story or rng.choice(["square", "square", "drop"])
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    if story == "square":
        name, unit, sides = SQUARES[rng.randrange(len(SQUARES)) if obj is None
                                    else obj]
        side = Q(rng.choice(list(sides)) if size is None else size)
        area = side * side
        frame = rng.randrange(len(SQUARE_FRAMES)) if frame is None else frame
        stem = SQUARE_FRAMES[frame].format(obj=name, unit=unit, A=num(area))
        a, k, key = Q(1), area, side
        pool = {
            "constant": Mis("gave the area instead of the side length", area),
            "half_constant": Mis("halved the area instead of taking its square "
                                 "root", area / 2),
            "perimeter": Mis("divided the area by 4, as if it were the perimeter",
                             area / 4),
            "four_sides": Mis("gave the perimeter of the square instead of one "
                              "side", 4 * side),
        }
        rationale = (f"The side length is the positive number whose square is "
                     f"{num(area)}, so s = {num(side)}.")
    elif story == "drop":
        name, place, times = DROPS[rng.randrange(len(DROPS)) if obj is None else obj]
        t = Q(rng.choice(list(times)) if size is None else size)
        d = 16 * t * t
        frame = rng.randrange(len(DROP_FRAMES)) if frame is None else frame
        stem = DROP_FRAMES[frame].format(obj=name, place=place, d=num(d))
        a, k, key = Q(16), d, t
        pool = {
            "no_root": Mis("divided by 16 but never took the square root", t * t),
            "root_first": Mis("took the square root of the height without "
                              "dividing by 16", 4 * t),
            "half_constant": Mis("divided by 16 and then halved instead of taking "
                                 "the square root", t * t / 2),
            "constant": Mis("gave the height instead of the time", d),
        }
        rationale = (f"Dividing both sides by 16 gives t² = {num(t * t)}, and a time "
                     f"is positive, so t = {num(t)}.")
    else:
        raise ItemError(f"unknown situation {story!r}")
    names = list(pool)
    if wrongs is None:
        rng.shuffle(names)
        pool = {n: pool[n] for n in names}
    P = {"kind": "nleq_square_easy1", "shape": story, "a": _p(a), "h": _p(0),
         "k": _p(k), "spare": _p(0), "ask": "positive"}
    return _named(_value_item("nleq.square_equation_easy1", "undoing a square",
                              "easy", seed, stem, key, pool, wrongs, rng, rationale,
                              P, fmt))


# ------------------------------------------ an absolute value in a real situation
#
# Each situation lists the centres h and sizes k it can take, the words for its
# two ends, and a frame that prints |x − h| = k and asks for one end by name.

ABSOLUTES = [
    dict(centres=[500, 750, 1000], sizes=[5, 10, 15, 20], lo="least", hi="greatest",
         text="A machine fills bags of rice. The equation |x − {h}| = {k} gives "
              "the {lo} and {hi} acceptable masses x, in grams, of a bag. What is "
              "the {ask} acceptable mass, in grams, of a bag?"),
    dict(centres=[66, 68, 70, 72], sizes=[2, 3, 4], lo="lowest", hi="highest",
         text="A thermostat keeps a room close to the temperature it is set to. "
              "The equation |x − {h}| = {k} gives the {lo} and {hi} temperatures x, "
              "in degrees Fahrenheit, that the room reaches. What is the {ask} "
              "temperature, in degrees Fahrenheit, that the room reaches?"),
    dict(centres=list(range(8, 31)), sizes=[2, 3, 4, 5, 6, 7], lo="smaller",
         hi="greater",
         text="A hiker is {k} miles from a ranger station at mile marker {h} on a "
              "straight trail. The equation |x − {h}| = {k} gives the two mile "
              "markers x where the hiker could be. What is the {ask} of the two "
              "mile markers?"),
    dict(centres=[220, 262, 330, 440], sizes=[1, 2, 3, 4], lo="lower", hi="higher",
         text="A tuning app shows that the frequency of a guitar string differs "
              "from {h} hertz by {k} hertz. The equation |x − {h}| = {k} gives the "
              "two possible frequencies x, in hertz, of the string. What is the "
              "{ask} of the two possible frequencies, in hertz?"),
    dict(centres=[40, 45, 50, 60], sizes=[3, 4, 5, 6, 8], lo="shortest",
         hi="longest",
         text="The time a ferry takes to cross a bay can differ from {h} minutes "
              "by as much as {k} minutes. The equation |x − {h}| = {k} gives the "
              "{lo} and {hi} crossing times x, in minutes. What is the {ask} "
              "crossing time, in minutes?"),
    dict(centres=[55, 60, 65, 70], sizes=[3, 5, 8], lo="lowest", hi="highest",
         text="A greenhouse controller keeps the relative humidity, in percent, "
              "near a set level. The equation |x − {h}| = {k} gives the {lo} and "
              "{hi} humidity levels x, in percent, that the controller allows. "
              "What is the {ask} humidity level, in percent, that it allows?"),
    dict(centres=[44, 48, 52, 56, 61], sizes=[2, 3, 4], lo="lowest", hi="highest",
         text="A poll estimates the percent of voters in a town who support a new "
              "library, with a margin of error. The equation |x − {h}| = {k} gives "
              "the {lo} and {hi} values x, in percent, within the margin of error. "
              "What is the {ask} value, in percent, within the margin of error?"),
    dict(centres=[200, 250, 325, 500], sizes=[5, 10, 15], lo="least",
         hi="greatest",
         text="A tablet of medicine passes quality control when its mass is close "
              "to the mass on the label. The equation |x − {h}| = {k} gives the "
              "{lo} and {hi} masses x, in milligrams, of a tablet that passes. "
              "What is the {ask} mass, in milligrams, of a tablet that passes?"),
]


def absolute_equation_easy1(rng: random.Random, seed: int, *, story=None, h=None,
                            k=None, ask=None, fmt=None, wrongs=None) -> Item:
    """|x − h| = k in a situation, asking for one named end of the range.

    The two solutions are h − k and h + k; the stem says which one it wants in
    the situation's own words (greatest, lowest, longest), so the other one is
    a fair wrong answer here.
    """
    s = ABSOLUTES[rng.randrange(len(ABSOLUTES)) if story is None else story]
    h = Q(rng.choice(s["centres"]) if h is None else h)
    k = Q(rng.choice(s["sizes"]) if k is None else k)
    if k <= 0 or h - k <= 0:
        raise ItemError("both ends of the range have to be positive")
    ask = ask or rng.choice(["greatest", "least"])
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    word = s["hi"] if ask == "greatest" else s["lo"]
    stem = s["text"].format(h=num(h), k=num(k), lo=s["lo"], hi=s["hi"], ask=word)
    lo, hi = h - k, h + k
    key, other = (hi, lo) if ask == "greatest" else (lo, hi)
    pool = {
        "other": Mis(f"gave the {s['lo'] if ask == 'greatest' else s['hi']} value "
                     f"instead of the {word}", other),
        "k_itself": Mis("reported the number on the right of the equation", k),
        "shift_only": Mis("reported the number inside the bars", h),
        "range": Mis("found the distance between the two values instead of one of "
                     "them", 2 * k),
    }
    names = list(pool)
    if wrongs is None:
        rng.shuffle(names)
        pool = {n: pool[n] for n in names}
    P = {"kind": "nleq_absolute_easy1", "a": _p(1), "b": _p(0), "h": _p(h),
         "k": _p(k), "ask": ask}
    rationale = (f"The quantity inside the bars is {num(k)} or {MINUS}{num(k)}, so "
                 f"x = {num(hi)} or x = {num(lo)}, and the {word} is {num(key)}.")
    return _named(_value_item("nleq.absolute_equation_easy1",
                              "an absolute-value equation", "easy", seed, stem, key,
                              pool, wrongs, rng, rationale, P, fmt))
