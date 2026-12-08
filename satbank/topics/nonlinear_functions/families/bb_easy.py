"""Wave m1 Bluebook kinds, the easy ones.

Every template here was written to reproduce a Bluebook practice-test item no
earlier template could, and each one draws freely around that item. They read
a value, a point or a statement off a printed rule or a drawn curve: one step
and a direct question, which is how the early module-1 items read.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ..common import (MINUS, dec, ex, num, pair, pick, point, poly_text, q, sig,
                      text_item, unambiguous, value_item, year)
from ..figures import context_curve, plane_curve

__all__ = ["interpret_statement", "graph_meaning", "graph_read", "graph_values",
           "evaluate_easy3", "x_intercept_easy1", "shift_graph", "y_intercept_easy2",
           "factor_from_zeros", "solve_quadratic"]


def _ctx(pool, rng, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


def _three(key, mistakes, signed=False):
    vals = {q(m.value) for m in mistakes if m.value is not None}
    vals.discard(q(key))
    if not signed:
        vals = {v for v in vals if v > 0}
    if len(vals) < 3:
        raise ItemError("fewer than three named wrong answers")
    return mistakes


def _plain(v) -> str:
    v = q(v)
    return num(v) if v.denominator == 1 else dec(v)


def _round(v, places=0) -> Q:
    """Round half up, the way a printed value is rounded."""
    s = Q(10) ** places
    return Q(math.floor(q(v) * s + Q(1, 2)), s)


# ============================================ what a function statement says

def interpret_statement(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                        t=None, y0=None, c=None, wrongs=None) -> object:
    """A statement f(t) = v about a model, and the four sentences it might say."""
    ctx = ctx or rng.choice(["bank", "kinetic", "mass", "rectangle", "mammals"])

    if ctx == "bank":
        a = int(a if a is not None else rng.randrange(120, 600))
        b = q(b if b is not None else Q(rng.randrange(1020, 1060), 1000))
        y0 = int(y0 if y0 is not None else rng.randrange(1940, 2000))
        t = int(t if t is not None else rng.randint(3, 9))
        y1 = y0 + 15
        exact = a * b ** t
        if not unambiguous(exact, 1):
            raise ItemError("the printed value would sit halfway between dollars")
        v = _round(exact)
        yt = year(y0 + t)
        stem = (f"The function f(x) = {num(a)}({dec(b)})^x models the value, in "
                f"dollars, of a certain bank account by the end of each year from "
                f"{year(y0)} through {year(y1)}, where x is the number of years after "
                f"{year(y0)}. Which of the following is the best interpretation of "
                f"“f({t}) is approximately equal to {num(v)}” in this context?")
        key = (f"The value of the bank account is estimated to be approximately "
               f"{num(v)} dollars in {yt}.")
        pool = {
            "input_dollars": ("read the input as a number of dollars gained",
                              pair(f"The value of the bank account is estimated to be "
                                   f"approximately {t} dollars greater in {yt} than in "
                                   f"{year(y0)}.", "gain", t)),
            "times": ("read the input as a multiple of the starting value",
                      pair(f"The value, in dollars, of the bank account is estimated "
                           f"to be approximately {t} times greater in {yt} than in "
                           f"{year(y0)}.", "times", t)),
            "total_every": ("read the output as an amount added every few years",
                            pair(f"The value of the bank account is estimated to "
                                 f"increase by approximately {num(v)} dollars every {t} "
                                 f"years between {year(y0)} and {year(y1)}.",
                                 "every", v)),
        }
        P = {"y0": y0, "a": a, "b": [b.numerator, b.denominator]}

    elif ctx == "kinetic":
        m = int(c if c is not None else rng.choice([3, 5, 7, 9, 11]))
        s = int(t if t is not None else rng.randrange(6, 40, 2))
        v = Q(m, 2) * s * s
        stem = (f"The kinetic energy, in joules, of an object with mass {m} kilograms "
                f"traveling at a speed of v meters per second is given by the function "
                f"K, where K(v) = ({m}/2)v². Which of the following is the best "
                f"interpretation of K({s}) = {num(v)} in this context?")

        def say(speed, energy):
            return (f"The object traveling at {num(speed)} meters per second has a "
                    f"kinetic energy of {num(energy)} joules.")
        key = say(s, v)
        pool = {
            "ten_speed": ("misread the speed by a factor of ten",
                          pair(say(10 * s, v), "value", 10 * s, v)),
            "swap": ("swapped the input and the output", pair(say(v, s), "value", v, s)),
            "swap_scaled": ("swapped the input and the output and applied the "
                            "coefficient again", pair(say(v * Q(m, 2), s), "value",
                                                      v * Q(m, 2), s)),
        }
        t = s
        P = {"m": m}

    elif ctx == "mass":
        if a is None:
            c2 = Q(-rng.randrange(200, 320), 10000)
            c1 = Q(rng.randrange(60000, 80000), 10000)
            c0 = Q(rng.randrange(60000, 90000), 1000)
        else:
            c2, c1, c0 = (q(v) for v in a)
        t = int(t if t is not None else rng.randrange(7, 385))
        w = Q(t, 7)
        exact = c2 * w * w + c1 * w + c0
        if not unambiguous(exact, 1) or exact <= 0:
            raise ItemError("the printed mass would sit halfway between kilograms")
        v = _round(exact)
        stem = (f"m(t) = {MINUS}{dec(-c2)}(t/7)² + {dec(c1)}(t/7) + {dec(c0)} The "
                f"function m gives the predicted body mass m(t), in kilograms (kg), of a "
                f"certain animal t days after it was born in a wildlife reserve, where "
                f"t ≤ 390. Which of the following is the best interpretation of the "
                f"statement “m({t}) is approximately equal to {num(v)}” in this "
                f"context?")

        def say(kg, days):
            return (f"The predicted body mass of the animal was approximately {kg} kg "
                    f"{days} days after it was born.")
        key = say(num(v), t)
        pool = {
            "swap": ("swapped the input and the output",
                     pair(say(t, num(v)), "value", t, v)),
            "week": ("divided the input by 7 a second time",
                     pair(say(num(v), f"{t}/7"), "value", v, w)),
            "week_swap": ("swapped the input and the output and divided by 7",
                          pair(say(f"{t}/7", num(v)), "value", w, v)),
        }
        P = {"c": [[x.numerator, x.denominator] for x in (c2, c1, c0)]}

    elif ctx == "rectangle":
        k = int(c if c is not None else rng.randint(2, 9))
        t = int(t if t is not None else rng.randint(5, 30))
        v = q(k * t * t)
        stem = (f"The function f(w) = {k}w² gives the area of a rectangle, in square "
                f"feet (ft²), if its width is w ft and its length is {k} times its "
                f"width. Which of the following is the best interpretation of "
                f"f({t}) = {num(v)}?")

        def say(width, what, value):
            unit = "ft²" if what == "area" else "ft"
            return (f"If the width of the rectangle is {num(width)} ft, then the {what} "
                    f"of the rectangle is {num(value)} {unit}.")
        key = say(t, "area", v)
        pool = {
            "length": ("read the output as the length rather than the area",
                       pair(say(t, "length", v), "length", t, v)),
            "swap_length": ("swapped the input and output and read a length",
                            pair(say(v, "length", t), "length", v, t)),
            "swap": ("swapped the input and the output",
                     pair(say(v, "area", t), "area", v, t)),
        }
        P = {"k": k}

    else:                                                       # mammals
        a = int(a if a is not None else rng.randrange(8, 60) * 100)
        b = q(b if b is not None else Q(rng.randrange(101, 110), 100))
        v = q(a)
        t = 0
        hundred = 100 * b
        stem = (f"P(t) = {num(a)}({dec(b, 2)})^t The function P gives the estimated "
                f"number of marine mammals in a certain area, where t is the number of "
                f"years since a study began. What is the best interpretation of "
                f"P(0) = {num(a)} in this context?")

        def said(n, how):
            if how == "start":
                return (f"The estimated number of marine mammals in the area was "
                        f"{num(n)} when the study began.")
            return (f"The estimated number of marine mammals in the area increased by "
                    f"{num(n)} each year during the study.")
        key = said(a, "start")
        pool = {
            "factor_count": ("read the growth factor, times 100, as the starting count",
                             pair(said(hundred, "start"), "start", hundred)),
            "factor_rise": ("read the growth factor, times 100, as a yearly increase",
                            pair(said(hundred, "rise"), "rise", hundred)),
            "rise": ("read the starting value as the amount added each year",
                     pair(said(a, "rise"), "rise", a)),
        }
        P = {"a": a, "b": [b.numerator, b.denominator]}

    order = list(pool)
    why = (f"The statement gives the model's output at an input of {t}: the "
           f"situation's value at that input is {num(v)}.")
    P = {"kind": "nlf_interpret_statement", "ctx": ctx, "t": t,
         "v": [q(v).numerator, q(v).denominator], **P}
    return text_item("nlfunc.interpret_statement", "what a function statement says",
                     "easy", seed, stem, key, sig("key", t, v),
                     pick(pool, order, wrongs), rng, P, why)


# ========================================= what a drawn feature means

def graph_meaning(rng: random.Random, seed: int, *, mode=None, ctx=None, h0=None,
                  p=None, a=None, b=None, x0=None, y0=None, wrongs=None) -> object:
    """A drawn curve; what its x-intercept, y-intercept or a marked point means."""
    mode = mode or rng.choice(["x_int", "y_int", "point"])

    if mode == "x_int":
        CTX = [dict(intro="A competitive diver dives from a platform into the water.",
                    who="the diver", Who="The diver", hit="hits the water",
                    above="above the water", after="diving from the platform"),
               dict(intro="A ball is thrown upward from a balcony.", who="the ball",
                    Who="The ball", hit="hits the ground", above="above the ground",
                    after="it is thrown"),
               dict(intro="A stone is tossed upward from a bridge over a river.",
                    who="the stone", Who="The stone", hit="hits the river",
                    above="above the river", after="it is tossed")]
        d = _ctx(CTX, rng, ctx)
        h0 = q(h0 if h0 is not None else rng.choice([3, 5, 6, 8, 10, 12]))
        p = q(p if p is not None else Q(rng.randint(1, 6), 10))
        g = Q(49, 10)
        top = h0 + g * p * p
        z = p + math.sqrt(float(top / g))
        zr = Q(math.floor(z * 10 + 0.5), 10)
        if abs(z * 10 - math.floor(z * 10) - 0.5) < 0.05 or zr - p < Q(5, 10):
            raise ItemError("the drawn x-intercept must read cleanly to a tenth")
        xmax = Q(math.ceil(float(zr + Q(6, 10)) / 0.4) * 4, 10)
        ytop = 2 * math.ceil((float(top) + 1) / 2)

        def fnc(x, h0=float(h0), p=float(p)):
            return h0 + 9.8 * p * x - 4.9 * x * x

        fig = context_curve(fnc, 0, float(xmax), 0, ytop, xstep=0.4, ystep=2,
                            xlabel="Time (seconds)", ylabel="Height (meters)")
        stem = (f"{d['intro']} The graph shown gives the height {d['above']} y, in "
                f"meters, of {d['who']} x seconds after {d['after']}. What is the best "
                f"interpretation of the x-intercept of the graph?")

        def said(what, tt):
            return (f"{d['Who']} {d['hit']} at {dec(tt)} seconds." if what == "hit" else
                    f"{d['Who']} reaches a maximum height {d['above']} at {dec(tt)} "
                    f"seconds.")
        key = said("hit", zr)
        pool = {
            "max_z": ("took the x-intercept for the time of the greatest height",
                      pair(said("max", zr), "max", zr)),
            "hit_p": ("used the time of the greatest height as the landing time",
                      pair(said("hit", p), "hit", p)),
            "max_p": ("described the vertex rather than the x-intercept",
                      pair(said("max", p), "max", p)),
        }
        P = {"mode": mode, "h0": [h0.numerator, h0.denominator],
             "p": [p.numerator, p.denominator]}
        key_sig = sig("hit", zr)

    elif mode == "y_int":
        CTX = ["tablet", "phone", "laptop", "camera"]
        thing = _ctx(CTX, rng, ctx)
        a = int(a if a is not None else rng.randrange(6, 14) * 25)
        b = q(b if b is not None else Q(rng.randrange(90, 95), 100))
        span = 24
        ystep = 25 if a % 50 else 50
        top = ystep * (a // ystep + 2)
        if top / ystep > 14:
            raise ItemError("too many gridlines up the value axis")

        def fnc(x, a=a, b=float(b)):
            return a * b ** x

        fig = context_curve(fnc, 0, span, 0, top, xstep=2, ystep=ystep,
                            xlabel="Number of months after purchase",
                            ylabel="Value (dollars)", dots=[(0, a)])
        stem = (f"The graph shown gives the estimated value, in dollars, of a {thing} "
                f"as a function of the number of months since it was purchased. What "
                f"is the best interpretation of the y-intercept of the graph in this "
                f"context?")
        key = f"The estimated value of the {thing} was ${num(a)} when it was purchased."
        pct = Q(a, 100)
        pool = {
            "later": ("attached the starting value to the end of the graph",
                      pair(f"The estimated value of the {thing} {span} months after it "
                           f"was purchased was ${num(a)}.", "later", a)),
            "decrease": ("read the starting value as the amount lost",
                         pair(f"The estimated value of the {thing} had decreased by "
                              f"${num(a)} in the {span} months after it was "
                              f"purchased.", "lost", a)),
            "percent": ("read the starting value as a yearly percent",
                        pair(f"The estimated value of the {thing} decreased by "
                             f"approximately {dec(pct)}% each year after it was "
                             f"purchased.", "pct", pct)),
        }
        P = {"mode": mode, "a": a}
        key_sig = sig("start", a)

    else:                                                           # point
        CTX = [dict(stem="The graph shows the estimated boiling point y, in degrees "
                         "Celsius, of a normal paraffin with a molecular weight of x "
                         "grams per mole, where 1 ≤ x ≤ 280.",
                    xlabel="Molecular weight (grams per mole)",
                    ylabel="Boiling point (°C)", x=(60, 250), y0=-175, xmax=280,
                    k=(28, 34), ystep=50, xstep=50,
                    say="A normal paraffin with a molecular weight of {x} grams per mole "
                        "has an estimated boiling point of {y} degrees Celsius.",
                    ext="The {m} estimated boiling point for normal paraffins "
                        "corresponds to a paraffin with a molecular weight of {x} grams "
                        "per mole and an estimated boiling point of {y} degrees Celsius."),
               dict(stem="The graph shows the estimated height y, in feet, of a certain "
                         "kind of tree that is x years old, where 1 ≤ x ≤ 60.",
                    xlabel="Age (years)", ylabel="Height (feet)", x=(10, 55), y0=0,
                    xmax=60, k=(9, 13), ystep=10, xstep=10,
                    say="A tree that is {x} years old has an estimated height of {y} "
                        "feet.",
                    ext="The {m} estimated height for this kind of tree corresponds to "
                        "a tree that is {x} years old with an estimated height of {y} "
                        "feet.")]
        d = _ctx(CTX, rng, ctx)
        x0 = q(x0 if x0 is not None else Q(rng.randrange(d["x"][0] * 100,
                                                         d["x"][1] * 100), 100))
        if y0 is None:
            kk = rng.uniform(*d["k"])
            y0 = _round(d["y0"] + kk * math.sqrt(float(x0)), 2)
        y0 = q(y0)
        k = (float(y0) - d["y0"]) / math.sqrt(float(x0))
        if k <= 0 or x0 == y0:
            raise ItemError("the curve must rise through the marked point")
        top_v = d["y0"] + k * math.sqrt(d["xmax"])
        lo = d["ystep"] * math.floor(min(0, d["y0"]) / d["ystep"])
        hi = d["ystep"] * math.ceil((top_v + 1) / d["ystep"])
        if (hi - lo) / d["ystep"] > 13:
            raise ItemError("too many gridlines up the vertical axis")

        def fnc(x, k=k, c=d["y0"]):
            return c + k * math.sqrt(max(x, 0.0))

        fig = context_curve(fnc, 0, d["xmax"], lo, hi, xstep=d["xstep"],
                            ystep=d["ystep"], xlabel=d["xlabel"], ylabel=d["ylabel"],
                            dots=[(float(x0), float(y0))])
        stem = (f"{d['stem']} Which statement is the best interpretation of the point "
                f"({dec(x0)}, {dec(y0)})?")
        key = d["say"].format(x=dec(x0), y=dec(y0))
        pool = {
            "swap": ("swapped the two coordinates",
                     pair(d["say"].format(x=dec(y0), y=dec(x0)), "point", y0, x0)),
            "minimum": ("called an ordinary point of the curve its lowest point",
                        pair(d["ext"].format(m="minimum", x=dec(x0), y=dec(y0)),
                             "min", x0, y0)),
            "maximum": ("called an ordinary point of the curve its highest point",
                        pair(d["ext"].format(m="maximum", x=dec(x0), y=dec(y0)),
                             "max", x0, y0)),
        }
        P = {"mode": mode, "x0": [x0.numerator, x0.denominator],
             "y0": [y0.numerator, y0.denominator]}
        key_sig = sig("point", x0, y0)

    order = list(pool)
    why = {"x_int": "An x-intercept is where the height is zero, the moment the "
                    "object reaches the surface.",
           "y_int": "The y-intercept is the value at 0 months, when the item was "
                    "bought.",
           "point": "A point (x, y) on the graph pairs an input with its output."}[mode]
    P = {"kind": "nlf_graph_meaning", **P}
    return text_item("nlfunc.graph_meaning", "what a feature of a graph means", "easy",
                     seed, stem, key, key_sig, pick(pool, order, wrongs), rng, P, why,
                     figure=fig)


# ================================================== read a drawn curve

SHAPES = {"exp_up": "Increasing exponential", "exp_down": "Decreasing exponential",
          "lin_up": "Increasing linear", "lin_down": "Decreasing linear"}


def graph_read(rng: random.Random, seed: int, *, mode=None, h=None, k=None, a=None,
               shape=None, wrongs=None) -> object:
    """Read a drawn curve: where it rises, where its vertex is, what kind it is."""
    mode = mode or rng.choice(["increasing", "vertex", "shape"])

    if mode == "increasing":
        h = int(h if h is not None else rng.randint(1, 3))
        k = int(k if k is not None else rng.randrange(16, 41, 2))
        a = 5
        y0 = k - a * h * h
        z = h + math.sqrt(k / a)
        if y0 <= 0 or h + 2 >= z:
            raise ItemError("the curve must start above the ground and fall late")
        ytop = 10 * math.ceil((k + 4) / 10)

        def fnc(x, h=h, k=k):
            return k - 5 * (x - h) ** 2

        fig = context_curve(fnc, 0, 10, 0, ytop, xstep=1, ystep=5 if ytop <= 50 else 10,
                            xlabel="Time (seconds)",
                            ylabel="Height above ground (meters)", dots=[(h, k)])
        stem = ("An object was launched upward from a platform. The graph shown models "
                "the height above ground, y, in meters, of the object x seconds after "
                "it was launched. For which of the following intervals of time was the "
                "height of the object increasing for the entire interval?")

        def span(lo, hi):
            return f"From x = {lo} to x = {hi}"
        key = span(0, h)
        pool = {
            "past": ("ran the interval past the top of the curve",
                     pair(span(0, h + 2), 0, h + 2)),
            "after": ("chose an interval after the top, where the height falls",
                      pair(span(h, h + 1), h, h + 1)),
            "late": ("chose a later interval, where the height falls",
                     pair(span(h + 1, h + 2), h + 1, h + 2)),
        }
        key_sig = sig(0, h)
        P = {"h": h, "k": k}
        why = f"The curve rises until its vertex at x = {h}, so it rises from 0 to {h}."

    elif mode == "vertex":
        h = int(h if h is not None else rng.choice([0, 0, -2, -1, 1, 2]))
        k = int(k if k is not None else rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        a = int(a if a is not None else rng.choice([1, 2, 3]))
        if k == 0:
            raise ItemError("the vertex must sit off the x-axis")

        def fnc(x, h=h, k=k, a=a):
            return a * (x - h) ** 2 + k

        ylo, yhi = min(-1, k - 1), max(k + 10, 3)
        fig = plane_curve([fnc], h - 3, h + 3, ylo, yhi, xlabel_every=1,
                          ylabel_every=2, dots=[(h, k)])
        stem = ("The graph of the quadratic function y = f(x) is shown. What is the "
                "vertex of the graph?")
        key = point(h, k)
        pool = {
            "sign": ("changed the sign of the y-coordinate", pair(point(h, -k), h, -k)),
            "sign_up": ("changed the sign and read one gridline off",
                        pair(point(h, -k - 1), h, -k - 1)),
            "up": ("read the vertex one gridline too high", pair(point(h, k + 1), h, k + 1)),
            "swapped": ("swapped the coordinates", pair(point(k, h), k, h)),
        }
        key_sig = sig(h, k)
        P = {"h": h, "k": k}
        why = f"The lowest point of the drawn parabola is {key}."

    else:                                                           # shape
        shape = shape or rng.choice(list(SHAPES))
        a = q(a if a is not None else rng.choice([1, 2]))
        if shape in ("exp_up", "exp_down"):
            base = rng.choice([2, 3]) if shape == "exp_up" else Q(1, rng.choice([2, 3]))

            def fnc(x, a=float(a), b=float(base)):
                return a * b ** x

            lo, hi = (-6, 3) if shape == "exp_up" else (-3, 6)
            P = {"shape": shape}
        else:
            m = q(rng.choice([1, 2, Q(1, 2)])) * (1 if shape == "lin_up" else -1)

            def fnc(x, a=float(a), m=float(m)):
                return a + m * x

            lo, hi = -6, 3
            P = {"shape": shape}
        fig = plane_curve([fnc], lo, hi, -2, 6, xlabel_every=1, ylabel_every=1)
        stem = ("The graph of the function f is shown, where y = f(x). Which of the "
                "following best describes the function f?")
        key = SHAPES[shape]
        why_of = {
            ("exp", "lin"): "took a curve whose steepness changes for a straight line",
            ("lin", "exp"): "took a straight line for a curve whose steepness changes",
        }
        pool = {}
        for s, text in SHAPES.items():
            if s == shape:
                continue
            same_kind = s[:3] == shape[:3]
            same_dir = s.endswith("up") == shape.endswith("up")
            if same_kind:
                why_ = "read the direction of the curve the wrong way round"
            elif same_dir:
                why_ = why_of[(shape[:3], s[:3])]
            else:
                why_ = "read both the kind of curve and its direction wrongly"
            pool[text] = (why_, pair(text, s))
        key_sig = sig(shape)
        why = f"The drawn curve is {key.lower()}."

    order = list(pool)
    P = {"kind": "nlf_graph_read", "mode": mode, **P}
    return text_item("nlfunc.graph_read", "reading a drawn curve", "easy", seed, stem,
                     key, key_sig, pick(pool, order, wrongs), rng, P, why, figure=fig)


WORDS4 = {1: "One", 2: "Two", 3: "Three", 4: "Four"}


def graph_values(rng: random.Random, seed: int, *, mode=None, top=None, h=None, d=None,
                 c=None, base=None, roots=None, lead=None, mo=None, yr=None,
                 wrongs=None) -> object:
    """A value read off a drawn curve: its start, its y-intercept, its zero count."""
    mode = mode or rng.choice(["start", "asym_int", "zeros"])

    if mode == "start":
        top = int(top if top is not None else rng.randint(6, 12))
        h = int(h if h is not None else rng.choice([3, 4, 5]))
        d = int(d if d is not None else rng.choice([2, 4, 5]))
        span = 6 if h <= 4 else 8
        y0 = Q(top) - Q(h * h, d)
        y2 = Q(top) - Q((2 - h) ** 2, d)
        yend = Q(top) - Q((span - h) ** 2, d)
        if not (y0 > 0 and y0.denominator == 1 and y2.denominator == 1 and yend > 0):
            raise ItemError("the drawn curve must start and stay on whole gridlines")
        mo = mo or rng.choice(["November", "March", "June", "August"])
        yr = int(yr if yr is not None else rng.randrange(2005, 2020))

        def fnc(x, top=top, h=h, d=d):
            return top - (x - h) ** 2 / d

        fig = context_curve(fnc, 0, span, 0, top + 4, xstep=1, ystep=1,
                            dots=[(0, float(y0))])
        stem = (f"The graph models the number of active projects a company was working "
                f"on x months after the end of {mo} {yr}, where 0 ≤ x ≤ {span}. "
                f"According to the model, what is the predicted number of active "
                f"projects the company was working on at the end of {mo} {yr}?")
        pool = {
            "origin": ("read the value where the axes meet", q(0)),
            "later": ("read the value two months along instead of at the start", y2),
            "max": ("gave the greatest value instead of the starting value", q(top)),
        }
        mistakes = _three(y0, pick(pool, list(pool), wrongs), signed=True)
        P = {"kind": "nlf_graph_values", "mode": mode, "top": top, "h": h, "d": d}
        return value_item("nlfunc.graph_values", "a starting value read off a graph",
                          "easy", seed, stem, y0, mistakes, rng, P,
                          f"At x = 0 the curve is at {num(y0)}.", figure=fig,
                          signed=True)

    if mode == "asym_int":
        c = int(c if c is not None else rng.randint(2, 8))
        d = int(d if d is not None else rng.randint(1, 4))
        base = int(base if base is not None else rng.choice([2, 3]))
        y0 = c + d
        if y0 + d * base ** 2 > 22:
            raise ItemError("the drawn window would be too tall")

        def fnc(x, c=c, d=d, b=base):
            return c + d * b ** x

        fig = plane_curve([fnc], -10, 10, 0, max(14, y0 + 6), xlabel_every=2,
                          ylabel_every=2)
        key = point(0, y0)
        pool = {
            "neg_swap": ("wrote the y-intercept's value as a negative x-coordinate",
                         pair(point(-y0, 0), -y0, 0)),
            "neg_asym": ("wrote the height the curve approaches as a negative "
                         "x-coordinate", pair(point(-c, 0), -c, 0)),
            "asymptote": ("read the horizontal line the curve approaches instead of "
                          "the y-intercept", pair(point(0, c), 0, c)),
            "swapped": ("wrote the value read off the graph as the x-coordinate",
                        pair(point(y0, 0), y0, 0)),
        }
        P = {"kind": "nlf_graph_values", "mode": mode, "c": c, "d": d}
        return text_item("nlfunc.graph_values", "a y-intercept read off a graph", "easy",
                         seed, "What is the y-intercept of the graph shown?", key,
                         sig(0, y0), pick(pool, list(pool), wrongs), rng, P,
                         f"The curve crosses the y-axis at {key}.", figure=fig)

    # zeros: a cubic drawn with one or three crossings
    if roots is None:
        if rng.random() < 0.7:
            roots = sorted(rng.sample(range(-6, 8), 3))
        else:
            roots = [rng.randint(-5, 6)]
    roots = [q(r) for r in roots]
    lead = int(lead if lead is not None else (-1 if rng.random() < 0.6 else 1))

    def raw(x, roots=tuple(float(r) for r in roots)):
        v = 1.0
        for r in roots:
            v *= (x - r)
        if len(roots) == 1:
            v *= (x * x + 4)
        return v

    lo_r, hi_r = float(min(roots)), float(max(roots))
    inner = max(abs(raw(lo_r + (hi_r - lo_r) * i / 40)) for i in range(41)) \
        if len(roots) == 3 else abs(raw(lo_r + 2)) + 1
    scale = lead * 9.0 / inner

    def fnc(x, s=scale):
        return s * raw(x)

    if len(roots) == 3 and min(abs(fnc((float(roots[i]) + float(roots[i + 1])) / 2))
                               for i in range(2)) < 2:
        raise ItemError("each hump between zeros must be visible")
    fig = plane_curve([fnc], -8, 8, -16, 16, ystep=2, xlabel_every=2, ylabel_every=2)
    count = len(roots)
    key = WORDS4[count]
    def reason(n):
        if n == count + 1:
            return ("counted the point where the curve crosses the y-axis twice, as a "
                    "zero and as the y-intercept" if 0 in roots else
                    "counted the point where the curve crosses the y-axis as a zero too")
        if n == 4:
            return "counted more zeros than a polynomial of degree 3 can have"
        if n < count:
            return (f"counted only {WORDS4[n].lower()} of the {WORDS4[count].lower()} "
                    f"places where the curve crosses the x-axis")
        return "assumed a polynomial of degree 3 always has three zeros"
    pool = {WORDS4[n]: (reason(n), pair(WORDS4[n], n)) for n in WORDS4 if n != count}
    P = {"kind": "nlf_graph_values", "mode": "zeros",
         "roots": [[r.numerator, r.denominator] for r in roots]}
    stem = ("The graph of y = f(x) is shown, where the function f is defined by "
            "f(x) = ax³ + bx² + cx + d and a, b, c, and d are constants. For how many "
            "values of x does f(x) = 0?")
    return text_item("nlfunc.graph_values", "how often a drawn curve meets the x-axis",
                     "easy", seed, stem, key, sig(count), pick(pool, list(pool), wrongs),
                     rng, P, f"The curve crosses the x-axis {WORDS4[count].lower()} "
                     f"{'time' if count == 1 else 'times'}.",
                     figure=fig)


# =========================================== evaluate a printed rule

def evaluate_easy3(rng: random.Random, seed: int, *, form=None, name=None, fmt=None,
                   a=None, n=None, k=None, m=None, d=None, b=None, p=None, x0=None,
                   wrongs=None) -> object:
    """f at one input: a·xⁿ + k, x² + bx + c, k/(mx + d), or a(p − x)² + k at p."""
    form = form or rng.choice(["power", "quad", "linear_den", "vertex"])
    name = name or rng.choice(["f", "g", "h"])
    fmt = fmt or rng.choice(["mcq", "spr"])

    if form == "power":
        a = q(a if a is not None else rng.randint(2, 9))
        n = int(n if n is not None else rng.choice([2, 3]))
        k = q(k if k is not None else rng.randint(1, 20))
        x0 = q(x0 if x0 is not None else rng.randint(2, 4))
        rule = f"{num(a)}x{'²' if n == 2 else '³'} + {num(k)}"
        key = a * x0 ** n + k
        pool = {"times_exp": ("multiplied the input by the exponent instead of raising "
                              "it", a * n * x0 + k),
                "power_product": ("raised the product of the coefficient and the input",
                                  (a * x0) ** n + k),
                "no_constant": ("left the constant term out", a * x0 ** n),
                "no_coef": ("left the coefficient out", x0 ** n + k)}
    elif form == "quad":
        b = q(b if b is not None else rng.randint(1, 9))
        k = q(k if k is not None else rng.randint(10, 90))
        x0 = q(x0 if x0 is not None else rng.randint(2, 5))
        rule = f"x² + {'' if b == 1 else num(b)}x + {num(k)}"
        key = x0 ** 2 + b * x0 + k
        pool = {"doubled": ("doubled the input instead of squaring it",
                            2 * x0 + b * x0 + k),
                "no_constant": ("left the constant term out", x0 ** 2 + b * x0),
                "no_middle": ("left the x term out", x0 ** 2 + k),
                "constant": ("gave the constant term", k)}
    elif form == "linear_den":
        k = q(k if k is not None else rng.randint(2, 20))
        m = q(m if m is not None else rng.randint(2, 9))
        d = q(d if d is not None else rng.randint(1, 9))
        x0 = q(x0 if x0 is not None else rng.randint(1, 5))
        rule = f"{num(k)}/({num(m)}x + {num(d)})"
        bottom = m * x0 + d
        key = k / bottom
        if not (key * 100).denominator == 1 and fmt == "spr":
            raise ItemError("a grid-in answer must fit the grid")
        pool = {"inverted": ("inverted the quotient", bottom / k),
                "denominator": ("gave the denominator rather than the quotient", bottom),
                "no_coef": ("multiplied the input by 1 in the denominator",
                            k / (x0 + d)),
                "no_d": ("left the constant out of the denominator", k / (m * x0))}
    else:                                                           # vertex
        a = q(a if a is not None else rng.randint(2, 9))
        p = q(p if p is not None else Q(1, rng.choice([2, 3, 4, 5])))
        k = q(k if k is not None else Q(rng.randint(3, 19), rng.choice([2, 3, 4, 5])))
        x0 = p
        rule = f"{num(a)}({num(p)} {MINUS} x)² + {num(k)}"
        key = k
        pool = {"square_p": ("squared the input instead of the difference",
                             a * p * p + k),
                "coef_plus": ("added the coefficient to the constant", a + k),
                "times_coef": ("multiplied the constant by the coefficient", a * k),
                "zero": ("gave the value of the squared factor, 0", q(0))}
    stem = f"The function {name} is defined by {name}(x) = {rule}. What is the value " \
           f"of {name}({num(x0)})?"
    mistakes = pick(pool, list(pool), wrongs)
    if fmt == "mcq":
        mistakes = _three(key, mistakes, signed=True)
    P = {"kind": "nlf_evaluate_easy3", "form": form,
         **{kk: [q(v).numerator, q(v).denominator] for kk, v in
            dict(a=a, n=n, k=k, m=m, d=d, b=b, p=p, x0=x0).items() if v is not None}}
    return value_item("nlfunc.evaluate_easy3", "evaluating a rule at one input", "easy",
                      seed, stem, key, mistakes, rng, P,
                      f"{name}({num(x0)}) = {num(key)}.", fmt=fmt,
                      fmt_value=lambda v: num(v))


# ================================================ zeros of a factored cubic

def x_intercept_easy1(rng: random.Random, seed: int, *, lead=None, roots=None,
                      fmt=None, wrongs=None) -> object:
    """y = a(x − r)(x − s)(x − t): an x-coordinate of an x-intercept."""
    lead = int(lead if lead is not None else rng.randint(2, 6))
    roots = [q(r) for r in (roots or rng.sample([v for v in range(-15, 16) if v], 3))]
    if len(set(roots)) < 3:
        raise ItemError("the three zeros must differ")
    fmt = fmt or rng.choice(["mcq", "spr"])
    body = "".join(f"(x {MINUS} {num(r)})" if r > 0 else f"(x + {num(-r)})"
                   for r in roots)
    stem = (f"What is an x-coordinate of an x-intercept of the graph of "
            f"y = {lead}{body} in the xy-plane?")
    key = roots[0]
    P = {"kind": "nlf_x_intercept_easy1", "roots": [[r.numerator, r.denominator]
                                                     for r in roots], "lead": lead}
    if fmt == "spr":
        # "an x-coordinate": every zero is a right answer, so the key lists all
        # three, the way CB's own key for t7.m1.7 does ("14, -5, -4")
        P["fmt"] = "spr"
        keyx = ex(key)
        entered = ", ".join(ex(r).gridin() for r in roots)
        zeros = {q(r) for r in roots}
        wrong = [Mis(why_, ex(v)) for why_, v in
                 [("used the number in a factor without its sign change", -roots[0]),
                  ("used the number in a factor without its sign change", -roots[1]),
                  ("used the number in a factor without its sign change", -roots[2]),
                  ("gave the leading coefficient", q(lead))]
                 if q(v) not in zeros]
        return Item("nlfunc.x_intercept_easy1", "a zero of a factored cubic", "easy",
                    seed, stem, "spr", keyx, entered,
                    "The graph meets the x-axis where a factor is 0: x = "
                    + ", ".join(num(r) for r in roots[:2]) + " or " + num(roots[2])
                    + ", and any of the three is a right answer.", params=P,
                    spr_mistakes=gridin_mistakes(keyx, wrong))
    pool = {"flip1": ("used the number printed in a factor, not the zero it gives",
                      -roots[0]),
            "flip2": ("used the number printed in a factor, not the zero it gives",
                      -roots[1]),
            "flip3": ("used the number printed in a factor, not the zero it gives",
                      -roots[2]),
            "lead": ("gave the leading coefficient", q(lead))}
    bad = {q(r) for r in roots}
    mistakes = [m for m in pick(pool, list(pool), wrongs) if q(m.value) not in bad]
    return value_item("nlfunc.x_intercept_easy1", "a zero of a factored cubic", "easy",
                      seed, stem, key, _three(key, mistakes, signed=True), rng, P,
                      f"The factor with {num(key)} is zero at x = {num(key)}.")


# ============================================ shift a graph up or down

def shift_graph(rng: random.Random, seed: int, *, a=None, n=None, k=None, up=None,
                wrongs=None) -> object:
    """g is f shifted up or down k units; which equation defines g?"""
    a = int(a if a is not None else rng.randint(2, 9))
    n = int(n if n is not None else rng.choice([2, 3]))
    k = int(k if k is not None else rng.randint(2, 9))
    up = rng.choice([True, False]) if up is None else up
    sq = "²" if n == 2 else "³"
    body = f"{a}x{sq}"
    key = f"g(x) = {body} {'+' if up else MINUS} {k}"
    other = f"g(x) = {body} {MINUS if up else '+'} {k}"
    coef = Q(a, k)
    coef_txt = ("" if coef == 1 else num(coef)) if coef.denominator == 1 \
        else f"({num(coef)})"
    expo = Q(n, k)
    pool = {
        "div_coef": ("divided the coefficient by the shift",
                     pair(f"g(x) = {coef_txt}x{sq}", "coef", coef)),
        "div_exp": ("divided the exponent by the shift",
                    None if expo.denominator == 1
                    else pair(f"g(x) = {a}x^({num(expo)})", "exp", expo)),
        "opposite": ("shifted the graph the wrong way", pair(other, "shift",
                                                             k if not up else -k)),
        "times_coef": ("multiplied the coefficient by the shift",
                       pair(f"g(x) = {a * k}x{sq}", "coef", a * k)),
    }
    order = ["div_coef", "div_exp", "opposite", "times_coef"]
    stem = (f"The function f is defined by f(x) = {body}. In the xy-plane, the graph of "
            f"y = g(x) is the result of shifting the graph of y = f(x) "
            f"{'up' if up else 'down'} {k} units. Which equation defines function g?")
    P = {"kind": "nlf_shift_graph", "a": a, "n": n, "k": k, "up": bool(up)}
    return text_item("nlfunc.shift_graph", "a vertical shift of a graph", "easy", seed,
                     stem, key, sig("shift", k if up else -k),
                     pick(pool, order, wrongs), rng, P,
                     f"Shifting {'up' if up else 'down'} {k} units "
                     f"{'adds' if up else 'subtracts'} {k}.")


# ============================================ the value at x = 0

INITIAL_CTX = [
    ("gives the predicted number of bacteria, y, in a growth medium x hours after the "
     "number of bacteria was initially measured. According to the equation, what was "
     "the predicted number of bacteria initially measured in the growth medium?"),
    ("gives the predicted number of visitors, y, to a website x days after a "
     "marketing campaign began. According to the equation, what was the predicted "
     "number of visitors on the day the campaign began?"),
    ("gives the predicted number of trees, y, in a forest x years after a survey of "
     "the forest. According to the equation, what was the predicted number of trees "
     "at the time of the survey?"),
]


def y_intercept_easy2(rng: random.Random, seed: int, *, mode=None, a=None, base=None,
                      c=None, ctx=None, wrongs=None) -> object:
    """The value at x = 0: of a(b)^x + c as a point, or of a model's coefficient."""
    mode = mode or rng.choice(["expo_shift", "initial"])
    if mode == "initial":
        d = _ctx(INITIAL_CTX, rng, ctx)
        a = int(a if a is not None else rng.randrange(12, 99) * 100)
        stem = (f"y = {num(a)}(a)^x The given equation, where a is a positive constant, "
                f"{d}")
        P = {"kind": "nlf_y_intercept_easy2", "mode": mode, "a": a}
        return value_item("nlfunc.y_intercept_easy2", "a starting value from a model",
                          "easy", seed, stem, q(a),
                          [Mis("gave the value of a^0 alone", q(1))], rng, P,
                          f"At x = 0, a^0 = 1, so y = {num(a)}.", fmt="spr")
    a = int(a if a is not None else rng.choice([-1, 1]) * rng.randint(2, 12))
    base = int(base if base is not None else rng.randint(2, 6))
    c = int(c if c is not None else rng.randint(-30, 30))
    if c == 0 or a + c == 0 or len({a, c, base, a + c}) < 4:
        raise ItemError("the four readings must differ")
    head = f"({MINUS}{-a})" if a < 0 else num(a)
    tail = f" + {c}" if c > 0 else f" {MINUS} {-c}"
    stem = (f"The function f is defined by f(x) = {head}({base})^x{tail}. What is the "
            f"y-intercept of the graph of y = f(x) in the xy-plane?")
    key = point(0, a + c)
    pool = {
        "base": ("gave the base of the power", pair(point(0, base), 0, base)),
        "constant": ("gave the constant term alone", pair(point(0, c), 0, c)),
        "coef": ("gave the coefficient alone", pair(point(0, a), 0, a)),
        "times_base": ("multiplied the coefficient by the base before adding",
                       pair(point(0, a * base + c), 0, a * base + c)),
    }
    P = {"kind": "nlf_y_intercept_easy2", "mode": mode, "a": a, "base": base, "c": c}
    return text_item("nlfunc.y_intercept_easy2", "the y-intercept of a shifted "
                     "exponential", "easy", seed, stem, key, sig(0, a + c),
                     pick(pool, list(pool), wrongs), rng, P,
                     f"At x = 0 the power is 1, so f(0) = {num(a)}{tail} = {num(a + c)}.")


# ============================================ a factor from three zeros

def factor_from_zeros(rng: random.Random, seed: int, *, zeros=None, pick_i=None,
                      wrongs=None) -> object:
    """The graph passes through three points on the x-axis: which is a factor?"""
    zeros = [int(z) for z in (zeros or sorted(rng.sample([v for v in range(-9, 10)
                                                          if v], 3)))]
    if len(set(zeros)) < 3 or len({abs(z) for z in zeros}) < 3:
        raise ItemError("each zero and its opposite must be distinct from the others")
    i = int(pick_i if pick_i is not None else rng.randrange(3))

    def fac(z):
        return f"x {MINUS} {z}" if z > 0 else f"x + {-z}"

    key = fac(zeros[i])
    names = ["flip_first", "flip_second", "flip_third"]
    pool = {names[j]: (f"wrote the factor for the zero {num(zeros[j])} with the zero's own "
                       f"sign",
                       pair(fac(-zeros[j]), -zeros[j])) for j in range(3)}
    pts = ", ".join(point(z, 0) for z in zeros[:2]) + f", and {point(zeros[2], 0)}"
    stem = (f"For the polynomial function f, the graph of y = f(x) in the xy-plane "
            f"passes through the points {pts}. Which of the following must be a factor "
            f"of f(x)?")
    P = {"kind": "nlf_factor_from_zeros", "zeros": zeros, "i": i}
    return text_item("nlfunc.factor_from_zeros", "a factor from a zero", "easy", seed,
                     stem, key, sig(zeros[i]), pick(pool, names, wrongs), rng, P,
                     f"f({zeros[i]}) = 0, so {key} is a factor.")


# ============================================ solve a simple quadratic

def solve_quadratic(rng: random.Random, seed: int, *, mode=None, k=None, r=None,
                    s=None, name=None, wrongs=None) -> object:
    """x² + k = target for a positive x, or −16t² + b = 0 for the landing time."""
    mode = mode or rng.choice(["shift", "drop"])
    if mode == "shift":
        name = name or rng.choice(["f", "g", "h"])
        k = int(k if k is not None else rng.randint(2, 40))
        r = int(r if r is not None else rng.randint(2, 12))
        target = r * r + k
        stem = (f"The function {name} is defined by {name}(x) = x² + {k}. For which "
                f"value of x is {name}(x) = {target}?")
        root_t = math.isqrt(target)
        pool = {
            "root_output": ("took the square root of the output",
                            q(root_t) if root_t * root_t == target else None),
            "constant": ("gave the constant term", q(k)),
            "root_plus": ("added the constant to the solution", q(r + k)),
            "no_root": ("subtracted but did not take the square root", q(target - k)),
            "half": ("halved instead of taking the square root", Q(target - k, 2)),
        }
        mistakes = _three(r, pick(pool, list(pool), wrongs))
        P = {"kind": "nlf_solve_quadratic", "mode": mode, "k": k, "target": target}
        return value_item("nlfunc.solve_quadratic", "solving x² + k = c", "easy", seed,
                          stem, q(r), mistakes, rng, P,
                          f"x² = {target} {MINUS} {k} = {r * r}, so x = {r}.",
                          signed=False)
    s = q(s if s is not None else Q(rng.randrange(12, 80), 4))
    b = 16 * s * s
    if b.denominator != 1:
        raise ItemError("the starting height must be a whole number of feet")
    stem = (f"h(t) = {MINUS}16t² + b The function h estimates an object's height, in "
            f"feet, above the ground t seconds after the object is dropped, where b is "
            f"a constant. The function estimates that the object is {num(b)} feet above "
            f"the ground when it is dropped at t = 0. Approximately how many seconds "
            f"after being dropped does the function estimate the object will hit the "
            f"ground?")
    pool = {
        "half": ("took the square root of the height over 64 instead of over 16",
                 s / 2),
        "over32": ("divided the height by 32 and stopped", b / 32),
        "over16": ("divided the height by 16 and did not take the square root", b / 16),
    }
    mistakes = _three(s, pick(pool, list(pool), wrongs))
    P = {"kind": "nlf_solve_quadratic", "mode": "drop", "b": int(b)}
    return value_item("nlfunc.solve_quadratic", "when a dropped object lands", "medium",
                      seed, stem, s, mistakes, rng, P,
                      f"{MINUS}16t² + {num(b)} = 0 gives t² = {dec(b / 16)}, so "
                      f"t = {dec(s)}.", signed=False,
                      fmt_value=lambda v: dec(_round(v, 2), 2))
