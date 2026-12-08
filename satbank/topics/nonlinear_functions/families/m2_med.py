"""Wave m2 medium tier: skills the official items show at medium.

Each template here is a `_med1` variant of an original whose official items of
this skill are medium (`material/transcripts/nonlinear_functions.json`):

* evaluate_med1        2.8   a cubic evaluated at a negative input
* interpret_value_med1 2.5, t4.m1.16   what "f(t) is approximately v" says, with
                       the input a number of years after a printed year
* quad_feature_med1    2.18, 2.30  what the constant term of a height model is
* exp_rate_med1        2.2   the growth or decay factor behind a percent

They keep the original's mathematics and named misconceptions and add the
ones the medium structure invites. Nothing here is imported by an original
template and no original helper or list is changed.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ..common import (MINUS, dec, num, pair, pick, poly_text, q, sig, text_item,
                      value_item, year)

__all__ = ["evaluate_med1", "interpret_value_med1", "quad_feature_med1",
           "exp_rate_med1"]


def _ctx(pool: list, rng: random.Random, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


def _balanced(key, pool: list, rng: random.Random, signed: bool = True) -> list:
    """Three named wrong answers, some below the key and some above it."""
    key = q(key)
    seen, below, above = {key}, [], []
    for m in pool:
        if m.value is None:
            continue
        v = q(m.value)
        if v in seen or (not signed and v <= 0):
            continue
        seen.add(v)
        (below if v < key else above).append(m)
    nb = rng.randint(0, 3)
    if nb > len(below) or 3 - nb > len(above):
        # the registry redraws, so every letter is reached about equally often
        raise ItemError("this draw cannot put the key in the letter it drew")
    return rng.sample(below, nb) + rng.sample(above, 3 - nb)


# ===================================== a polynomial at a negative input (2.8)

EVAL_FRAMES = [
    "The function {n} is given by {n}(x) = {rule}. What is {n}({x0})?",
    "For the function {n} defined by {n}(x) = {rule}, what is the value of {n}({x0})?",
    "{n}(x) = {rule} What is the value of the given function {n} when x = {x0}?",
    "If {n}(x) = {rule}, what is the value of {n}({x0})?",
]


def evaluate_med1(rng: random.Random, seed: int, *, deg=None, coef=None, x0=None,
                  name=None, frame=None, wrongs=None) -> object:
    """A cubic or quartic with every sign in play, evaluated at a negative input."""
    deg = int(deg if deg is not None else rng.choice([3, 3, 4]))
    name = name or rng.choice(["f", "g", "h", "p"])
    frame = rng.randrange(len(EVAL_FRAMES)) if frame is None else frame
    if coef is None:
        lead = rng.choice([1, 1, 2, 3, -1, -2])
        if deg == 3:
            coef = [rng.randint(-9, 9), rng.randint(-9, 9), rng.randint(-6, 6), lead]
        else:
            coef = [rng.randint(-9, 9), rng.randint(-9, 9), 0, rng.randint(-5, 5), lead]
    coef = [q(c) for c in coef]
    x0 = q(x0 if x0 is not None else rng.choice([-1, -1, -2, -2, -3]))
    if deg == 4 and abs(x0) == 3:
        raise ItemError("a quartic at −3 makes numbers too large for the tier")
    if any(coef[i] == 0 for i in range(len(coef)) if not (deg == 4 and i == 2)):
        raise ItemError("every term must be visible in the printed rule")
    terms = [coef[i] * x0 ** i for i in range(len(coef))]
    key = sum(terms)
    if abs(key) > 300:
        raise ItemError("the value must stay a friendly size")
    # x0 with its sign dropped, and even powers taken as negative
    pos = sum(coef[i] * abs(x0) ** i for i in range(len(coef)))
    even_neg = sum(coef[i] * (-(abs(x0) ** i) if i % 2 == 0 and i > 0 else x0 ** i)
                   for i in range(len(coef)))
    pool = [
        Mis("changed the sign of the answer", -key),
        Mis("made every term positive before adding them", sum(abs(t) for t in terms)),
        Mis("made every term positive and then changed the sign",
            -sum(abs(t) for t in terms)),
        Mis("left the constant term out", key - coef[0]),
        Mis("substituted the input without its negative sign", pos),
        Mis("took an even power of a negative number to be negative", even_neg),
    ]
    mistakes = _balanced(key, pool, rng)
    rule = poly_text(coef)
    stem = EVAL_FRAMES[frame].format(n=name, rule=rule, x0=num(x0))
    shown = " + ".join(f"({num(t)})" for t, c in zip(reversed(terms), reversed(coef))
                       if c != 0)
    P = {"kind": "nlf_evaluate_med1", "coef": [[c.numerator, c.denominator] for c in coef],
         "x0": [x0.numerator, x0.denominator]}
    return value_item("nlfunc.evaluate_med1", "evaluating a polynomial at a negative "
                      "input", "medium", seed, stem, key, mistakes, rng, P,
                      f"Each term at x = {num(x0)}: {shown} = {num(key)}.", signed=True)


# ================================== what "f(t) is approximately v" says (2.5)
#
# Rising models count years after a printed year, so the key names the
# calendar year y0 + t, as t4.m1.16 does. (A half-life reading is left out: the
# easy parent interpret_value already serves that exact structure.) The
# original's named sentences (a total increase, a multiple or a percent of the
# year before; an amount lost, the input and output swapped) are joined by one
# more: the value attached to the starting year.

GROW_CTX = [
    dict(stem="The function P(x) = {a}({b})^x estimates the population of a town x "
              "years after {y0}, where x ≤ {cap}. Which of the following is the best "
              "interpretation of the statement “P({t}) is approximately equal to "
              "{v}” in this context?",
         say="the estimated population of the town", f="P", a=(20, 90, 500),
         b=(101, 107)),
    dict(stem="An art dealer uses the function V(x) = {a}({b})^x to estimate the "
              "value, in dollars, of a painting x years after {y0}, where x ≤ {cap}. "
              "What is the best interpretation of “V({t}) is approximately equal to "
              "{v}” in this context?",
         say="the estimated value, in dollars, of the painting", f="V",
         a=(4, 40, 1000)),
    dict(stem="A city installed its first public charging stations for electric cars "
              "in {y0}. The function C(x) = {a}({b})^x models the number of charging "
              "stations in the city x years after {y0}, for x ≤ {cap}. Which "
              "statement is the best interpretation of “C({t}) is approximately "
              "equal to {v}”?",
         say="the modeled number of charging stations in the city", f="C",
         a=(4, 30, 10)),
    dict(stem="S(x) = {a}({b})^x The function S estimates the number of students "
              "enrolled in online classes at a college x years after {y0}, where "
              "x ≤ {cap}. Which of the following is the best interpretation of the "
              "statement “S({t}) is approximately equal to {v}” in this context?",
         say="the estimated number of students enrolled in online classes", f="S",
         a=(3, 30, 100)),
]
def interpret_value_med1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                         t=None, y0=None, cap=None, wrongs=None) -> object:
    """A statement f(t) ≈ v, said in words: the input is a count of years after a printed year."""
    # rising models only: the easy parent already serves the half-life reading
    d = _ctx(GROW_CTX, rng, ctx)
    lo, hi, step = d["a"]
    a = int(a if a is not None else rng.randrange(lo, hi) * step)
    b = q(b if b is not None else Q(rng.randrange(*d.get("b", (103, 125))), 100))
    cap = int(cap if cap is not None else rng.choice([10, 12, 15]))
    t = int(t if t is not None else rng.randint(3, cap - 2))
    y0 = int(y0 if y0 is not None else rng.randrange(1990, 2012))
    exact = q(a) * b ** t
    v = (exact + Q(1, 2)).__floor__()
    if abs(exact - v) == Q(1, 2) or v == a:
        raise ItemError("the printed value must round cleanly and have moved")
    Y, say = year(y0 + t), d["say"]
    Say = say[0].upper() + say[1:]
    f = dict(a=num(a), b=dec(b), y0=year(y0), cap=num(cap), t=num(t), v=num(v))
    key = f"{Say} in {Y} is approximately {num(v)}."
    pool = {
        "total": ("read the output as the total increase rather than the value "
                  "itself",
                  pair(f"{Say} increased by a total of approximately {num(v)} from "
                       f"{year(y0)} to {Y}.", "total", v)),
        "times": ("read the input as a multiplier of the previous year's value",
                  pair(f"In {Y}, {say} is {t} times {say} in {year(y0 + t - 1)}.",
                       "times", t)),
        "percent": ("read the input as a percent increase over the previous year",
                    pair(f"In {Y}, {say} is {t}% greater than {say} in "
                         f"{year(y0 + t - 1)}.", "percent", t)),
        "start_year": ("attached the value to the starting year rather than to "
                       f"{t} years after it",
                       pair(f"{Say} in {year(y0)} is approximately {num(v)}.",
                            "start", v)),
    }
    order = ["total", "times", "percent", "start_year"]
    rng.shuffle(order)
    stem = d["stem"].format(**f)
    P = {"kind": "nlf_interpret_value_med1", "grow": True, "a": a,
         "b": [b.numerator, b.denominator], "t": t, "y0": y0}
    why = (f"{d['f']}({t}) is the model's value {t} years after {year(y0)}, that "
           f"is, in {Y}.")
    key_sig = sig("value", v)
    return text_item("nlfunc.interpret_value_med1", "what a function value says",
                     "medium", seed, stem, key, key_sig, pick(pool, order, wrongs),
                     rng, P, why)


# ============================ the constant term of a height model (2.18, 2.30)

HEIGHT_CTX = [
    dict(stem="h(t) = {rule} The function h models the height, in feet, of a ball "
              "above the ground t seconds after it was thrown upward from the roof of "
              "a building. What does the number {c} represent in this model?",
         thing="ball", feet=True, moment="at the moment it is thrown",
         b=(8, 60), c=(20, 120)),
    dict(stem="A toy rocket is launched from a stand. The equation h = {rule} models "
              "the rocket's height h, in meters, above the ground t seconds after "
              "launch. Which of the following is the best interpretation of the "
              "number {c} in this context?", thing="rocket", feet=False,
         moment="at the moment it is launched", b=(10, 30), c=(1, 4)),
    dict(stem="The height above the water, in feet, of a diver t seconds after she "
              "jumps from a diving platform is modeled by h(t) = {rule}. In this model, what "
              "does {c} represent?", thing="diver", feet=True,
         moment="at the moment she leaves the platform", b=(5, 16), c=(10, 34)),
    dict(stem="A stone is tossed upward from a bridge over a river. Its height above "
              "the river, in meters, t seconds after it is tossed is given by "
              "h(t) = {rule}. Which statement best describes what the number {c} "
              "represents?", thing="stone", feet=False,
         moment="at the moment it is tossed", b=(3, 20), c=(8, 40)),
    dict(stem="y = {rule} The given equation models the height y, in feet, of a "
              "softball above the ground t seconds after a player hits it. What is the "
              "best interpretation of the number {c} in this context?",
         thing="softball", feet=True, moment="at the moment it is hit",
         b=(40, 96), c=(2, 6)),
    dict(stem="At a science fair, a student launched a water balloon from a platform. "
              "The function f(t) = {rule} gives the height of the balloon above the "
              "ground, in meters, t seconds after launch. What does the number {c} "
              "represent in the function?", thing="balloon", feet=False,
         moment="at the moment it is launched", b=(5, 25), c=(2, 10)),
    dict(stem="During a fireworks show, a shell is fired upward from a barge. The "
              "shell's height above the water, in feet, t seconds after it is fired is "
              "modeled by s(t) = {rule}. Which of the following does the number {c} "
              "represent?", thing="shell", feet=True,
         moment="at the moment it is fired", b=(60, 160), c=(3, 12)),
    dict(stem="An engineer models the height, in meters, of a drone package dropped "
              "with a small upward push from a hovering drone with h(t) = {rule}, "
              "where t is the number of seconds after the package is released. What is "
              "the meaning of {c} in this model?", thing="package", feet=False,
         moment="at the moment it is released", b=(1, 6), c=(20, 60)),
]


def quad_feature_med1(rng: random.Random, seed: int, *, ctx=None, b=None, c=None,
                      wrongs=None) -> object:
    """What the constant term of a launched object's height model represents."""
    d = _ctx(HEIGHT_CTX, rng, ctx)
    a = Q(-16) if d["feet"] else Q(-49, 10)
    b = q(b if b is not None else rng.randrange(*d["b"]))
    c = q(c if c is not None else rng.randrange(*d["c"]))
    if b == c:
        raise ItemError("the two numbers must differ so the question names one")
    unit = "feet" if d["feet"] else "meters"
    speed = "feet per second" if d["feet"] else "meters per second"
    rule = (poly_text([c, b, a], "t") if d["feet"]
            else f"{MINUS}{dec(-a)}t² + {num(b)}t + {num(c)}")
    th = d["thing"]
    key = f"The height, in {unit}, of the {th} {d['moment']}"
    pool = {
        "max_height": ("named the greatest height rather than the starting height",
                       pair(f"The maximum height, in {unit}, that the {th} reaches",
                            "max_height")),
        "initial_speed": ("named a speed, which the constant term is not",
                          pair(f"The speed, in {speed}, of the {th} {d['moment']}", "initial_speed")),
        "max_speed": ("named the greatest speed, which the model does not give",
                      pair(f"The maximum speed, in {speed}, of the {th}",
                           "max_speed")),
        "flight_time": ("named a time, which the constant term is not",
                        pair(f"The number of seconds the {th} is in the air",
                             "flight_time")),
    }
    order = list(pool)
    rng.shuffle(order)
    stem = d["stem"].format(rule=rule, c=num(c))
    P = {"kind": "nlf_quad_feature_med1", "c": [c.numerator, c.denominator],
         "b": [b.numerator, b.denominator]}
    return text_item("nlfunc.quad_feature_med1", "what a quadratic model's number means",
                     "medium", seed, stem, key, sig("initial_height"),
                     pick(pool, order, wrongs), rng, P,
                     f"At t = 0 both terms with a t are 0, so the height is {num(c)} "
                     f"{unit} {d['moment']}.")


# ================================ the factor behind a percent change (2.2)

RATE_CTX = [
    dict(stem="B(n) = {a}a^n The function B models the price, in dollars, of a yearly "
              "bus pass in a city n years after 2020, where a is a constant. If the "
              "price of the pass increases by {pct} each year, what is the value of a?",
         up=True, a=(30, 99, 10), r=(2, 9)),
    dict(stem="A club's membership is modeled by M(t) = {a}a^t, where M(t) is the "
              "number of members t years after the club was founded and a is a "
              "constant. The number of members increases by {pct} each year. What is "
              "the value of a?", up=True, a=(4, 60, 10), r=(3, 20)),
    dict(stem="V(t) = {a}a^t The function V gives the value, in dollars, of a delivery "
              "truck t years after it was purchased, where a is a constant. If the "
              "truck's value decreases by {pct} each year, what is the value of a?",
         up=False, a=(20, 90, 1000), r=(5, 30)),
    dict(stem="The number of visitors to a state park each year is modeled by "
              "N(x) = {a}a^x, where x is the number of years since 2015 and a is a "
              "constant. If the number of visitors decreases by {pct} each year, what "
              "is the value of a?", up=False, a=(20, 99, 1000), r=(2, 9)),
    dict(stem="A city's energy office models the number of homes with solar panels "
              "x years after 2018 with H(x) = {a}a^x, where a is a constant. "
              "According to the model, the number of homes with solar panels "
              "increases by {pct} each year. What is the value of a?",
         up=True, a=(2, 30, 100), r=(5, 25)),
    dict(stem="The area of ice on a lake, in square kilometers, w weeks after the start "
              "of spring is modeled by A(w) = {a}a^w, where a is a constant. If the "
              "area of ice decreases by {pct} each week, what is the value of a?",
         up=False, a=(4, 40, 1), r=(10, 40)),
    dict(stem="P(t) = {a}a^t The function P models the price, in dollars, of a share "
              "of a company's stock t months after the company went public, where a is "
              "a constant. If the price increases by {pct} each month, what is the "
              "value of a?", up=True, a=(12, 90, 1), r=(1, 6)),
]


def exp_rate_med1(rng: random.Random, seed: int, *, ctx=None, a=None, r=None,
                  wrongs=None) -> object:
    """The constant base of a model, from the percent it rises or falls by."""
    d = _ctx(RATE_CTX, rng, ctx)
    lo, hi, step = d["a"]
    a = int(a if a is not None else rng.randrange(lo, hi) * step)
    r = q(r if r is not None else Q(rng.randint(*d["r"]), 100))
    if d["up"]:
        key = 1 + r
        pool = [
            Mis("gave the percent itself rather than the growth factor", r),
            Mis("moved the decimal point one place in the percent", 10 * r),
            Mis("subtracted the percent from 1 instead of adding it", 1 - r),
            Mis("moved the decimal point one place before adding 1", 1 + 10 * r),
            Mis("wrote the percent as a whole number", 100 * r),
            Mis("wrote the growth factor as a percent", 100 * (1 + r)),
        ]
    else:
        key = 1 - r
        pool = [
            Mis("gave the percent itself rather than the decay factor", r),
            Mis("moved the decimal point one place in the percent", 10 * r),
            Mis("moved the decimal point one place before subtracting from 1",
                1 - 10 * r if 10 * r < 1 else None),
            Mis("added the percent to 1 instead of subtracting it", 1 + r),
            Mis("wrote the percent as a whole number", 100 * r),
            Mis("wrote the decay factor as a percent", 100 * (1 - r)),
        ]
    mistakes = _balanced(key, pool, rng, signed=False)
    pct = f"{num(100 * r)}%"
    stem = d["stem"].format(a=num(a), pct=pct)
    how = (f"adds {dec(r)} to 1" if d["up"] else f"subtracts {dec(r)} from 1")
    P = {"kind": "nlf_exp_rate_med1", "up": d["up"], "r": [r.numerator, r.denominator]}
    return value_item("nlfunc.exp_rate_med1", "the factor behind a percent change",
                      "medium", seed, stem, key, mistakes, rng, P,
                      f"A change of {pct} each period {how}, so a = {dec(key)}.",
                      fmt_value=lambda v: dec(v), signed=False)
