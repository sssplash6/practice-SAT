"""New kinds for the Bluebook practice tests 4 to 11 (wave m1, item C2).

Each is a question shape that no existing template makes. Every one keeps a
named pool, so an encoded Bluebook item names the three wrong answers College
Board printed (`wrongs=[...]`), and a free draw takes the pool's first three.

  lin.solve_input          f(x) = v solved for x               easy
  lin.coefficient_easy1    f(x) = mx + b, b from one value      easy
  lin.y_intercept_easy1    the y-intercept as a point           easy
  lin.describe_growth      linear or exponential, up or down    easy
  lin.slope_of_rule        the slope or rate a rule prints      easy
  lin.fee_and_rate         a fee plus a rate, as an equation    easy
  lin.intercept_sum        a + b from (a, 0) and (0, b)         medium
  lin.quotient_table       f from a table of f(x)/(x + c)       hard
  lin.table_shifted        h = f - k, f from a table            hard
  lin.parameter_value      b from g(c + p) = c/q                hard
  lin.tiered_from_total    a block fee, the rate from a total   hard
  lin.shift_constant       a in s(x - a) + y1 from two readings hard
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, assemble, assemble_text, gridin_mistakes
from ...linear_functions.common import (MINUS, choose, coef_text, ex, lin_text, numtext, q)
from .define import _text_item, pair, sig

__all__ = ["solve_input", "coefficient_easy1", "y_intercept_easy1", "describe_growth",
           "slope_of_rule", "fee_and_rate", "intercept_sum", "quotient_table",
           "table_shifted", "parameter_value", "tiered_from_total", "shift_constant"]

NAMES = ["f", "g", "h"]
WORD = {2: "two", 3: "three", 4: "four", 5: "five"}


def _pick(pool: dict, wrongs, default) -> list[Mis]:
    """The named wrong answers in the order asked for, or the pool's default order."""
    order = list(wrongs) if wrongs else list(default)
    unknown = [k for k in order if k not in pool]
    if unknown:
        raise ValueError(f"no wrong answer named {unknown}")
    return [pool[k] for k in order if pool[k].value is not None]


def _numeric(template, skill, difficulty, seed, stem, key, mistakes, rng, P, rationale,
             fmt, spr_mistakes=None, table=None, figure=None, signed=True, printed=False):
    """A number answer: a grid-in, or four ordered options with no unnamed filler."""
    keyx = ex(key)
    named = [Mis(m.reason, ex(m.value)) for m in mistakes if m.value is not None]
    if fmt == "spr":
        spr = named if spr_mistakes is None else [
            Mis(m.reason, ex(m.value)) for m in spr_mistakes if m.value is not None]
        return Item(template, skill, difficulty, seed, stem, "spr", keyx, keyx.gridin(),
                    rationale, table=table, figure=figure, params=P,
                    spr_mistakes=gridin_mistakes(keyx, spr))
    # a printed Bluebook set is reproduced as printed, even where College Board left
    # the key alone in its surface form (t6.m1.8: 30 against -30, -1/30, 1/30); a
    # free draw keeps the guard
    pick = assemble if printed else choose
    choices, latex, reasons, letter = pick(keyx, named, rng, signed=signed,
                                           fillers="shift", named_only=True)
    return Item(template, skill, difficulty, seed, stem, "mcq", keyx, letter, rationale,
                choices, reasons, latex, table=table, figure=figure, params=P)


def _frac(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


# ===================================================== f(x) = v, solved for x

def solve_input(rng: random.Random, seed: int, *, form=None, m=None, a=None, bb=None,
                c=None, b=None, x=None, name=None, frame=None, fmt=None,
                wrongs=None) -> Item:
    """For what value of x does f(x) = v? Proportional, scaled or with a constant."""
    form = form or rng.choices(["proportional", "scaled", "affine", "profit"],
                               weights=[4, 2, 2, 1])[0]
    name = name or rng.choice(NAMES)
    if x is None:
        x = rng.randint(60, 300) if form == "profit" else rng.randint(2, 12)
    x = q(x)
    if form == "proportional":
        m = q(m if m is not None else rng.randint(2, 12))
        v = m * x
        rule = coef_text(m, "x")
        pool = {"coef": Mis("gave the coefficient instead of solving", m),
                "minus": Mis("subtracted the coefficient instead of dividing by it", v - m),
                "plus": Mis("added the coefficient instead of dividing by it", v + m),
                "times": Mis("multiplied by the coefficient instead of dividing by it",
                             v * m)}
        default = ["coef", "minus", "plus", "times"]
        slope, const = m, Q(0)
    elif form == "scaled":
        a = q(a if a is not None else rng.randint(2, 9))
        bb = q(bb if bb is not None else rng.randint(2, 5))
        c = q(c if c is not None else rng.randint(1, 9))
        v = a * (bb * x + c)
        rule = f"{numtext(a)}({lin_text(bb, c)})"
        pool = {"outer": Mis("divided by the outside factor and stopped", v / a),
                "sign": Mis("added the constant instead of subtracting it",
                            (v / a + c) / bb),
                "no_outer": Mis("ignored the outside factor", (v - c) / bb),
                "no_inner": Mis("did not divide by the coefficient of x", v / a - c)}
        default = ["outer", "sign", "no_outer", "no_inner"]
        slope, const = a * bb, a * c
    else:
        m = q(m if m is not None else rng.randint(3, 9))
        if form == "profit":
            b = q(b if b is not None else -rng.randrange(100, 401, 10))
        else:
            b = q(b if b is not None else rng.choice([rng.randint(-40, -2),
                                                      rng.randint(2, 60)]))
        v = m * x + b
        if v <= 0:
            raise ItemError("the stated value must be positive")
        rule = lin_text(m, b)
        pool = {"sign": Mis("moved the constant term without changing its sign",
                            (v + b) / m),
                "no_const": Mis("ignored the constant term", v / m),
                "undivided": Mis("did not divide by the coefficient", v - b),
                "coef": Mis("gave the coefficient instead of solving", m)}
        default = ["sign", "no_const", "undivided", "coef"]
        slope, const = m, b
    if form == "profit":
        stem = (f"A student council group is selling school posters for a fundraiser. They "
                f"use the function p(x) = {rule} to determine their profit p(x), in "
                f"dollars, for selling x school posters. In order to earn a profit of "
                f"${numtext(v)}, how many school posters must they sell?")
    else:
        frame = frame or rng.choice(["does", "is"])
        stem = (f"The function {name} is defined by {name}(x) = {rule}. For what value of x "
                f"{frame} {name}(x) = {numtext(v)}?")
    P = {"kind": "lf_solve_input", "slope": _frac(slope), "const": _frac(const),
         "value": _frac(v)}
    rationale = (f"Setting {rule} equal to {numtext(v)} and solving gives "
                 f"x = {numtext(x)}.")
    fmt = fmt or ("spr" if rng.random() < 0.35 else "mcq")
    mistakes = _pick(pool, wrongs, default)
    if fmt == "mcq" and any(mm.value is not None and mm.value <= 0 for mm in mistakes[:3]) \
            and not wrongs:
        mistakes = [mm for mm in mistakes if mm.value is not None and mm.value > 0]
    return _numeric("lin.solve_input", "solving a linear function for its input", "easy",
                    seed, stem, x, mistakes, rng, P, rationale, fmt,
                    spr_mistakes=list(pool.values()))


# ====================================================== the constant from one value

def coefficient_easy1(rng: random.Random, seed: int, *, m=None, b=None, x1=None,
                      name=None, frame=None, fmt=None, wrongs=None) -> Item:
    """f(x) = mx + b with b a constant, and one value of f: what is b?"""
    name = name or rng.choice(NAMES)
    m = q(m if m is not None else rng.choice([1, 1, rng.randint(2, 9)]))
    x1 = q(x1 if x1 is not None else rng.choice([0, rng.randint(1, 12)]))
    b = q(b if b is not None else rng.randint(-20, 60))
    y1 = m * x1 + b
    body = f"{coef_text(m, 'x')} + b"
    frame = frame or ("when" if x1 == 0 and rng.random() < 0.5 else "value")
    if frame == "when":
        stem = (f"{name}(x) = {body} For the linear function {name}, b is a constant. When "
                f"x = {numtext(x1)}, {name}(x) = {numtext(y1)}. What is the value of b?")
    else:
        stem = (f"{name}(x) = {body} For the linear function {name}, b is a constant and "
                f"{name}({numtext(x1)}) = {numtext(y1)}. What is the value of b?")
    pool = {"sign": Mis("changed the sign of the constant", -b if b else None),
            "recip": Mis("took the reciprocal of the value", 1 / b if b else None),
            "neg_recip": Mis("took the reciprocal of the value and changed its sign",
                             -1 / b if b else None),
            "over_product": Mis("divided the value by the product instead of subtracting "
                                "it", y1 / (m * x1) if x1 and y1 else None),
            "over_input": Mis("divided the value by the input", y1 / x1 if x1 else None),
            "over_coef": Mis("divided the value by the coefficient", y1 / m),
            "minus_input": Mis("subtracted the input instead of the product", y1 - x1),
            "plus_product": Mis("added the product instead of subtracting it", y1 + m * x1),
            "minus_coef": Mis("subtracted the coefficient instead of the product", y1 - m),
            "sum": Mis("added the coefficient and the input instead of multiplying them",
                       y1 - (m + x1))}
    default = (["sign", "neg_recip", "recip", "minus_coef"] if x1 == 0 else
               ["minus_input", "plus_product", "minus_coef", "sum", "over_coef"])
    P = {"kind": "lf_coefficient_easy1", "m": _frac(m), "x1": _frac(x1), "y1": _frac(y1)}
    rationale = (f"{numtext(y1)} = {numtext(m)}({numtext(x1)}) + b, so b = {numtext(b)}.")
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    return _numeric("lin.coefficient_easy1", "an unknown constant term", "easy", seed, stem,
                    b, _pick(pool, wrongs, default), rng, P, rationale, fmt,
                    printed=bool(wrongs),
                    spr_mistakes=[pool[k] for k in ("sign", "minus_input", "plus_product",
                                                    "minus_coef", "over_coef")])


# ============================================== the y-intercept, as a point

def _pt(x, y):
    x, y = q(x), q(y)
    return (f"({numtext(x)}, {numtext(y)})", [x.numerator, x.denominator, y.numerator,
                                               y.denominator])


def y_intercept_easy1(rng: random.Random, seed: int, *, given=None, m=None, b=None,
                      name=None, frame=None, span=None, wrongs=None) -> Item:
    """Where the line meets the y-axis, from a rule or a drawn line, as a point."""
    given = given or rng.choice(["graph", "graph", "equation"])
    name = name or rng.choice(NAMES)
    b = q(b if b is not None else rng.choice([rng.randint(-9, -1), rng.randint(1, 9)]))
    if m is None:
        m = Q(rng.choice([1, 2, 3, 4, -1, -2, -3, -4]), rng.choice([1, 1, 2, 3]))
    m = q(m)
    if m == 0 or b == 0:
        raise ItemError("the line must cross both axes away from the origin")
    xi = -b / m
    fig = None
    if given == "graph":
        den = m.denominator
        if span is not None:
            lo, hi = (q(v) for v in span)
        else:
            # two lattice points of the line, one on each side of both intercepts
            lo = -den * max(1, -(-(int(-min(xi, 0)) + 1) // den))
            hi = den * max(1, -(-(int(max(xi, 0)) + 1) // den))
        seg = ((lo, m * lo + b), (hi, m * hi + b))
        if any(v.denominator != 1 for p in seg for v in map(q, p)):
            raise ItemError("the drawn line must end on lattice points")
        lo, hi = int(lo), int(hi)
        ys = [int(seg[0][1]), int(seg[1][1])]
        xmin, xmax = min(lo, 0) - 1, max(hi, 0) + 1
        ymin, ymax = min(min(ys), 0) - 1, max(max(ys), 0) + 1
        if max(xmax - xmin, ymax - ymin) > 30:
            raise ItemError("the window would be too large to read")
        fig = coordinate_grid(xmin, xmax, ymin, ymax,
                              segments=[((lo, ys[0]), (hi, ys[1]))], step=1 if
                              max(xmax - xmin, ymax - ymin) <= 16 else 2)
        frame = frame or rng.choice(["of_f", "of_graph"])
        stem = (f"The graph of the linear function {name} is shown, where y = {name}(x). "
                f"What is the y-intercept of the graph of {name}?" if frame == "of_f" else
                f"The graph of the function {name} is shown, where y = {name}(x). What is "
                f"the y-intercept of the graph?")
        P_seg = [[int(lo), ys[0]], [int(hi), ys[1]]]
    else:
        stem = (f"The function {name} is defined by {name}(x) = {lin_text(m, b)}. What is "
                f"the y-intercept of the graph of y = {name}(x) in the xy-plane?")
        P_seg = None
    pool = {"origin": Mis("gave the origin", _pt(0, 0)),
            "slope": Mis("gave the slope as the y-coordinate", _pt(0, m)),
            "sign": Mis("changed the sign of the y-intercept", _pt(0, -b)),
            "x_int": Mis("gave the x-intercept instead of the y-intercept", _pt(xi, 0)),
            "b_as_x": Mis("wrote the y-intercept's value as an x-coordinate", _pt(b, 0)),
            "slope_as_x": Mis("wrote the slope as an x-coordinate", _pt(m, 0)),
            "xi_as_y": Mis("read the x-intercept's value into the y-coordinate",
                           _pt(0, xi)),
            "neg_xi_as_y": Mis("read the x-intercept's value into the y-coordinate and "
                               "changed its sign", _pt(0, -xi))}
    default = (["x_int", "sign", "b_as_x", "slope"] if given == "graph" else
               ["b_as_x", "slope", "slope_as_x", "sign"])
    P = {"kind": "lf_y_intercept_easy1", "given": given, "m": _frac(m), "b": _frac(b),
         "seg": P_seg}
    rationale = f"The line meets the y-axis where x = 0, at (0, {numtext(b)})."
    key, ksig = _pt(0, b)
    return _text_item("lin.y_intercept_easy1", "the y-intercept of a line", "easy", seed,
                      stem, key, ksig, _pick(pool, wrongs, default), rng, P, rationale,
                      figure=fig)


# ===================================== linear or exponential, increasing or not

DESCRIBE = {"inc_lin": "Increasing linear", "dec_lin": "Decreasing linear",
            "inc_exp": "Increasing exponential", "dec_exp": "Decreasing exponential"}


def describe_growth(rng: random.Random, seed: int, *, mode=None, cls=None, x0=None,
                    y0=None, k=None, r=None, p=None, name="f") -> Item:
    """A table, a drawn line or a sentence: linear or exponential, up or down."""
    mode = mode or rng.choice(["table", "table", "graph", "percent", "step"])
    table, fig = None, None
    if mode == "graph":
        cls = cls or rng.choice(["inc_lin", "dec_lin"])
        k = q(k if k is not None else Q(rng.choice([1, 2, 3]), rng.choice([1, 2])))
        k = abs(k) if cls == "inc_lin" else -abs(k)
        y0 = q(y0 if y0 is not None else rng.randint(-3, 3))
        span = 4 * k.denominator
        seg = ((-span, y0 - k * span), (span, y0 + k * span))
        lim = int(max(abs(seg[0][1]), abs(seg[1][1]), span)) + 1
        if lim > 12:
            raise ItemError("the window would be too large to read")
        fig = coordinate_grid(-lim, lim, -lim, lim, segments=[
            ((int(seg[0][0]), int(seg[0][1])), (int(seg[1][0]), int(seg[1][1])))], step=2)
        stem = (f"The graph of function {name} is shown, where y = {name}(x). Which of the "
                f"following describes function {name}?")
        P = {"mode": mode, "seg": [[int(v) for v in seg[0]], [int(v) for v in seg[1]]]}
    elif mode == "percent":
        cls = "inc_lin"
        p = int(p if p is not None else rng.randint(101, 399))
        stem = (f"For x > 0, the function {name} is defined as follows: {name}(x) equals "
                f"{p}% of x. Which of the following could describe this function?")
        P = {"mode": mode, "p": p}
    elif mode == "step":
        cls = cls or rng.choice(list(DESCRIBE))
        y0 = int(y0 if y0 is not None else rng.randint(20, 400))
        if cls.endswith("exp"):
            p = int(p if p is not None else (rng.randint(105, 300) if cls == "inc_exp"
                                             else rng.randint(20, 95)))
            change = f"{name}(x + 1) is {p}% of {name}(x)"
        else:
            k = int(k if k is not None else rng.randint(2, 30))
            change = (f"{name}(x + 1) is {k} {'more' if cls == 'inc_lin' else 'less'} "
                      f"than {name}(x)")
        stem = (f"For the function {name}, {name}(0) = {numtext(y0)}, and for each x ≥ 0, "
                f"{change}. Which of the following best describes function {name}?")
        P = {"mode": mode, "y0": y0, "p": p, "k": k, "sign": 1 if cls == "inc_lin" else -1}
    else:
        cls = cls or rng.choice(["inc_lin", "inc_lin", "dec_lin", "inc_exp", "dec_exp"])
        x0 = int(x0 if x0 is not None else rng.choice([-1, 0, 1]))
        if cls.endswith("lin"):
            k = int(k if k is not None else rng.randint(1, 9))
            k = abs(k) if cls == "inc_lin" else -abs(k)
            y0 = q(y0 if y0 is not None else rng.randint(5, 60))
            ys = [y0 + k * i for i in range(4)]
        else:
            r = q(r if r is not None else rng.choice([2, 3, Q(1, 2), Q(1, 3)]))
            if (r > 1) != (cls == "inc_exp"):
                raise ItemError("the ratio must match the direction")
            unit = r.denominator ** 3
            y0 = q(y0 if y0 is not None else unit * rng.randint(1, 4))
            ys = [y0 * r ** i for i in range(4)]
        if any(v.denominator != 1 for v in ys):
            raise ItemError("the table must print whole numbers")
        xs = [x0 + i for i in range(4)]
        table = [["x", f"{name}(x)"]] + [[numtext(a), numtext(b)] for a, b in zip(xs, ys)]
        stem = (f"The table shows selected values from function {name}. Which of the "
                f"following is the best description of function {name}?")
        P = {"mode": mode, "xs": xs, "ys": [_frac(v) for v in ys]}
    P["kind"] = "lf_describe"
    key = DESCRIBE[cls]
    wrong = [Mis(_describe_reason(cls, c), DESCRIBE[c]) for c in DESCRIBE if c != cls]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    P["texts"] = list(choices)
    rationale = {"inc_lin": "The function changes by the same amount at each step, and it "
                            "rises, so it is increasing linear.",
                 "dec_lin": "The function changes by the same amount at each step, and it "
                            "falls, so it is decreasing linear.",
                 "inc_exp": "The function is multiplied by the same factor, greater than 1, "
                            "at each step, so it is increasing exponential.",
                 "dec_exp": "The function is multiplied by the same factor, between 0 and "
                            "1, at each step, so it is decreasing exponential."}[cls]
    return Item("lin.describe_growth", "linear or exponential change", "easy", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, list(choices),
                figure=fig, table=table, params=P)


def _describe_reason(key: str, other: str) -> str:
    same_dir = key[:3] == other[:3]
    same_kind = key[4:] == other[4:]
    if same_dir:
        return ("read a constant ratio as a constant difference" if key.endswith("exp")
                else "read a constant difference as a constant ratio")
    if same_kind:
        return "read the direction of the change wrongly"
    return "read both the direction and the kind of change wrongly"


# ================================================= the slope a rule prints

SLOPE_RULE_CTX = [
    dict(stem="{n}(t) = {b} − {m}t The function {n} models the volume of liquid, in "
              "milliliters, in a container t seconds after it begins draining from a hole "
              "at the bottom. According to the model, what is the predicted volume, in "
              "milliliters, draining from the container each second?",
         names=["w", "v"], brange=(100, 600), mrange=(2, 12)),
    dict(stem="{n}(t) = {b} − {m}t The function {n} models the number of pages left to "
              "print in a print job t minutes after a printer starts the job. According to "
              "the model, how many pages does the printer print each minute?",
         names=["p", "q"], brange=(60, 400), mrange=(4, 20)),
    dict(stem="{n}(t) = {b} − {m}t The function {n} models the number of gallons of water "
              "in a tank t minutes after a valve is opened to empty it. According to the "
              "model, how many gallons of water leave the tank each minute?",
         names=["g", "v"], brange=(200, 900), mrange=(5, 25)),
]


def slope_of_rule(rng: random.Random, seed: int, *, mode=None, ctx=None, m=None, b=None,
                  name=None, fmt=None, wrongs=None) -> Item:
    """The slope of a line parallel to y = f(x), or the rate a draining model gives."""
    mode = mode or rng.choice(["parallel", "drain", "drain"])
    if mode == "parallel":
        name = name or rng.choice(NAMES)
        m = q(m if m is not None else rng.choice([rng.randint(2, 9), rng.randint(-9, -2),
                                                  Q(rng.randint(1, 5), rng.randint(2, 7))]))
        b = q(b if b is not None else rng.choice([rng.randint(-12, -1), rng.randint(1, 12)]))
        if m == b or m == -b:
            raise ItemError("the slope and the constant must be told apart")
        line = rng.choice(["j", "k", "p"])
        stem = (f"{name}(x) = {lin_text(m, b)} For the given function {name}, the graph of "
                f"y = {name}(x) in the xy-plane is parallel to line {line}. What is the "
                f"slope of line {line}?")
        key = m
        pool = {"const": Mis("gave the constant term instead of the slope", b),
                "perp": Mis("gave the slope of a perpendicular line", -1 / m),
                "sign": Mis("changed the sign of the slope", -m),
                "recip": Mis("inverted the slope", 1 / m)}
        default = ["const", "perp", "sign", "recip"]
        P = {"kind": "lf_slope_of_rule", "mode": mode, "m": _frac(m), "b": _frac(b)}
        rationale = (f"Parallel lines have the same slope, and y = {lin_text(m, b)} has "
                     f"slope {numtext(m)}.")
        fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
    else:
        d = SLOPE_RULE_CTX[rng.randrange(len(SLOPE_RULE_CTX))] if ctx is None \
            else SLOPE_RULE_CTX[ctx]
        name = name or rng.choice(d["names"])
        m = q(m if m is not None else rng.randint(*d["mrange"]))
        if b is None:
            b = m * rng.randint(max(2, d["brange"][0] // int(m)), d["brange"][1] // int(m))
        b = q(b)
        if b <= m:
            raise ItemError("the starting amount must be larger than the rate")
        stem = d["stem"].format(n=name, b=numtext(b), m=numtext(m))
        key = m
        pool = {"start": Mis("gave the starting amount instead of the rate", b),
                "after_one": Mis("gave the amount left after one unit of time", b - m),
                "empty_time": Mis("gave the time until the amount runs out",
                                  b / m if (b / m).denominator == 1 else None),
                "sign": Mis("kept the negative sign of the coefficient", -m)}
        default = ["start", "after_one", "empty_time", "sign"]
        P = {"kind": "lf_slope_of_rule", "mode": mode, "m": _frac(-m), "b": _frac(b)}
        rationale = (f"The coefficient of t is {MINUS}{numtext(m)}, so the amount falls by "
                     f"{numtext(m)} each unit of time.")
        fmt = fmt or "mcq"
    return _numeric("lin.slope_of_rule", "the slope of a linear rule", "easy", seed, stem,
                    key, _pick(pool, wrongs, default), rng, P, rationale, fmt,
                    spr_mistakes=list(pool.values()))


# ============================================ a fee plus a rate, as an equation

FEE_CTX = [
    dict(text="Sean rents a tent at a cost of ${m} per day plus a onetime insurance fee of "
              "${b}. Which equation represents the total cost c, in dollars, to rent the "
              "tent with insurance for d days?",
         lhs="c", var="d", mrange=(6, 30), brange=(5, 40)),
    dict(text="A music school charges ${m} for each lesson plus a one-time registration fee "
              "of ${b}. Which equation represents the total cost c, in dollars, for n "
              "lessons at the school?",
         lhs="c", var="n", mrange=(20, 60), brange=(15, 75)),
    dict(text="To rent a canoe, a park charges a fee of ${b} plus ${m} for each hour the "
              "canoe is used. Which equation represents the total charge T, in dollars, to "
              "rent a canoe for h hours?",
         lhs="T", var="h", mrange=(8, 25), brange=(5, 30)),
]


def fee_and_rate(rng: random.Random, seed: int, *, ctx=None, m=None, b=None,
                 wrongs=None) -> Item:
    """A rate per unit plus a one-time fee, written as an equation."""
    d = FEE_CTX[rng.randrange(len(FEE_CTX))] if ctx is None else FEE_CTX[ctx]
    m = q(m if m is not None else rng.randint(*d["mrange"]))
    b = q(b if b is not None else rng.randint(*d["brange"]))
    if m == b:
        raise ItemError("the rate and the fee must differ")
    lhs, v = d["lhs"], d["var"]
    stem = d["text"].format(m=numtext(m), b=numtext(b))
    key = f"{lhs} = {lin_text(m, b, v)}"
    pool = {"factored": Mis("multiplied the fee by the rate as well",
                            pair(f"{lhs} = {numtext(m)}({lin_text(1, b, v)})", m, m * b)),
            "swapped_factored": Mis("swapped the rate and the fee and multiplied both",
                                    pair(f"{lhs} = {numtext(b)}({lin_text(1, m, v)})",
                                         b, b * m)),
            "swapped": Mis("swapped the rate and the fee",
                           pair(f"{lhs} = {lin_text(b, m, v)}", b, m)),
            "minus": Mis("subtracted the fee instead of adding it",
                         pair(f"{lhs} = {lin_text(m, -b, v)}", m, -b))}
    P = {"kind": "lf_fee_and_rate", "m": _frac(m), "b": _frac(b)}
    rationale = f"The rate multiplies the number of units and the fee is added once: {key}."
    return _text_item("lin.fee_and_rate", "a linear model from a description", "easy", seed,
                      stem, key, sig(m, b),
                      _pick(pool, wrongs, ["factored", "swapped_factored", "swapped",
                                           "minus"]), rng, P, rationale)


# ===================================================== a + b from the intercepts

def intercept_sum(rng: random.Random, seed: int, *, m=None, a=None, name=None,
                  wrongs=None) -> Item:
    """h(x) = mx + c has intercepts (a, 0) and (0, b): what is a + b?"""
    name = name or rng.choice(["h", "f", "g"])
    m = q(m if m is not None else rng.choice([rng.randint(2, 9), rng.randint(-9, -2)]))
    a = q(a if a is not None else rng.choice([rng.randint(-12, -1), rng.randint(1, 12)]))
    c = -m * a
    stem = (f"The function {name} is defined by {name}(x) = {lin_text(m, c)}. The graph of "
            f"y = {name}(x) in the xy-plane has an x-intercept at (a, 0) and a y-intercept "
            f"at (0, b), where a and b are constants. What is the value of a + b?")
    key = a + c
    pool = {"sign_a": Mis("changed the sign of the x-intercept", -a + c),
            "slope_a": Mis("used the slope in place of the x-intercept", m + c),
            "b_only": Mis("gave the y-intercept alone", c),
            "a_only": Mis("gave the x-intercept alone", a),
            "product": Mis("multiplied the intercepts instead of adding them", a * c)}
    P = {"kind": "lf_intercept_sum", "m": _frac(m), "c": _frac(c)}
    rationale = (f"h(x) = 0 at x = {numtext(a)} and h(0) = {numtext(c)}, so a + b = "
                 f"{numtext(key)}.")
    return _numeric("lin.intercept_sum", "the intercepts of a line", "medium", seed, stem,
                    key, _pick(pool, wrongs, ["sign_a", "slope_a", "b_only", "a_only"]),
                    rng, P, rationale, "mcq")


# ============================================== f from a table of f(x)/(x + c)

def quotient_table(rng: random.Random, seed: int, *, m=None, c=None, D=None, ts=None,
                   wrongs=None) -> Item:
    """g(x) = f(x)/(x + c) is tabled; f is linear; what is f's y-intercept?"""
    m = q(m if m is not None else rng.randint(2, 6))
    c = q(c if c is not None else rng.randint(1, 6))
    D = q(D if D is not None else rng.choice([12, 18, 20, 24, 30, 36, 40, 48])
          * rng.choice([1, -1]))
    if ts is None:
        divs = [t for t in range(-int(abs(D)), int(abs(D)) + 1)
                if t and int(D) % t == 0 and abs(t) >= 2]
        ts = sorted(rng.sample(divs, 3))
    ts = [q(t) for t in ts]
    xs = [t - c for t in ts]
    gs = [m + D / t for t in ts]
    if len(set(gs)) < 3 or any(x == 0 for x in xs):
        raise ItemError("the table needs three different values away from x = 0")
    b = D + m * c
    if b == 0:
        raise ItemError("f must not pass through the origin")
    table = [["x", "g(x)"]] + [[numtext(x), numtext(g)] for x, g in zip(xs, gs)]
    stem = (f"The table shows three values of x and their corresponding values of g(x), "
            f"where g(x) = f(x)/(x + {numtext(c)}) and f is a linear function. What is the "
            f"y-intercept of the graph of y = f(x) in the xy-plane?")
    pool = {"g_at_0": Mis("gave the y-intercept of g instead of f", _pt(0, b / c)),
            "slope": Mis("gave the slope of f as the y-coordinate", _pt(0, m)),
            "x_int": Mis("gave the x-intercept of f as the y-coordinate", _pt(0, -b / m)),
            "remainder": Mis("used the remainder of the division as the y-intercept",
                             _pt(0, D)),
            "sign": Mis("changed the sign of the y-intercept", _pt(0, -b))}
    P = {"kind": "lf_quotient_table", "c": _frac(c), "xs": [_frac(v) for v in xs],
         "gs": [_frac(v) for v in gs]}
    rationale = (f"Multiplying each g(x) by x + {numtext(c)} gives values of f, which fit "
                 f"f(x) = {lin_text(m, b)}, so the y-intercept is (0, {numtext(b)}).")
    key, ksig = _pt(0, b)
    return _text_item("lin.quotient_table", "a linear function recovered from a quotient",
                      "hard", seed, stem, key, ksig,
                      _pick(pool, wrongs, ["g_at_0", "slope", "x_int", "remainder", "sign"]),
                      rng, P, rationale, table=table)


# ================================================== h = f - k, f from a table

def table_shifted(rng: random.Random, seed: int, *, m=None, x0=None, y0=None, k=None,
                  wrongs=None) -> Item:
    """The table gives f at three inputs; which equation defines h(x) = f(x) - k?"""
    m = q(m if m is not None else rng.choice([rng.randint(2, 9), rng.randint(-9, -2)]))
    x0 = q(x0 if x0 is not None else rng.randint(-9, 9))
    y0 = q(y0 if y0 is not None else rng.choice([0, 0, rng.randint(-3, 5)]))
    k = q(k if k is not None else rng.randint(2, 20))
    b = y0 - m * x0
    ys = [y0 + i for i in range(3)]
    xs = [x0 + Q(i) / m for i in range(3)]
    table = [["x", "f(x)"]] + [[numtext(x), numtext(y)] for x, y in zip(xs, ys)]
    stem = (f"For the linear function f, the table shows three values of x and their "
            f"corresponding values of f(x). If h(x) = f(x) {MINUS} {numtext(k)}, which "
            f"equation defines h?")
    key = f"h(x) = {lin_text(m, b - k)}"

    def T(c):
        return pair(f"h(x) = {lin_text(m, c)}", m, c)
    pool = {"f_itself": Mis("gave f instead of h", T(b)),
            "added": Mis("added the shift instead of subtracting it", T(b + k)),
            "first_input": Mis("used the first input in the table as the constant term",
                               T(x0)),
            "first_input_shift": Mis("used the first input in the table as the constant "
                                     "term and added the shift", T(x0 + k)),
            "step_slope": Mis("used the change in the inputs as the slope",
                              pair(f"h(x) = {lin_text(1 / m, b - k)}", 1 / m, b - k))}
    P = {"kind": "lf_table_shifted", "xs": [_frac(v) for v in xs],
         "ys": [_frac(v) for v in ys], "k": _frac(k)}
    rationale = (f"The table gives f(x) = {lin_text(m, b)}, so h(x) = {lin_text(m, b)} "
                 f"{MINUS} {numtext(k)} = {lin_text(m, b - k)}.")
    return _text_item("lin.table_shifted", "a shifted linear function from a table", "hard",
                      seed, stem, key, sig(m, b - k),
                      _pick(pool, wrongs, ["f_itself", "added", "first_input",
                                           "first_input_shift", "step_slope"]),
                      rng, P, rationale, table=table)


# ================================================== b from g(c + p) = c/q

def _cexpr(coef: Q, const: Q) -> str:
    """61c/4 + 105, 15c/4, 15c + 105, c + 7."""
    coef, const = q(coef), q(const)
    if coef == 1:
        head = "c"
    elif coef.denominator == 1:
        head = f"{numtext(coef)}c"
    elif coef.numerator == 1:
        head = f"c/{coef.denominator}"
    else:
        head = f"{numtext(coef.numerator)}c/{coef.denominator}"
    if const == 0:
        return head
    return f"{head} {'+' if const > 0 else MINUS} {numtext(abs(const))}"


def parameter_value(rng: random.Random, seed: int, *, k=None, p=None, qd=None,
                    wrongs=None) -> Item:
    """g(x) = b - kx and g(c + p) = c/q: b in terms of c."""
    k = q(k if k is not None else rng.randint(2, 20))
    p = q(p if p is not None else rng.randint(2, 12))
    qd = q(qd if qd is not None else rng.randint(2, 9))
    if (k / qd).denominator == 1:
        raise ItemError("a whole k/q leaves the key the only fraction among the options")
    stem = (f"The linear function g is defined by g(x) = b {MINUS} {numtext(k)}x, where b "
            f"is a constant. If g(c + {numtext(p)}) = c/{numtext(qd)}, where c is a "
            f"constant, which of the following expressions represents the value of b?")
    A, B = 1 / qd + k, k * p

    def T(a, bconst):
        return (_cexpr(a, bconst), [q(a).numerator, q(a).denominator, q(bconst).numerator,
                                    q(bconst).denominator])
    pool = {"value_slope": Mis("multiplied the slope by the stated value and dropped the "
                               "input", T(k / qd, 0)),
            # b - k(c/q) = c + p: the input and the stated value traded places
            "slope_value_input": Mis(f"swapped the input and the stated value, solving "
                                     f"g(c/{numtext(qd)}) = c + {numtext(p)}",
                                     T(k / qd + 1, p)),
            "no_value": Mis("dropped the stated value of g", T(k, k * p)),
            "minus_value": Mis("subtracted the stated value instead of adding it",
                               T(k - 1 / qd, k * p))}
    key, ksig = T(A, B)
    P = {"kind": "lf_parameter_value", "k": _frac(k), "p": _frac(p), "qd": _frac(qd)}
    rationale = (f"b {MINUS} {numtext(k)}(c + {numtext(p)}) = c/{numtext(qd)}, so "
                 f"b = {key}.")
    return _text_item("lin.parameter_value", "a constant in terms of another constant",
                      "hard", seed, stem, key, ksig,
                      _pick(pool, wrongs, ["value_slope", "slope_value_input", "no_value",
                                           "minus_value"]), rng, P, rationale)


# ====================================== a block fee, and the rate from a total

TOTAL_CTX = [
    dict(text="A window repair specialist charges ${F} for the first {kw} hours of repair "
              "plus an hourly fee for each additional hour. The total cost for {n} hours of "
              "repair is ${T}. Which function f gives the total cost, in dollars, for x "
              "hours of repair, where x ≥ {k}?", unit="hour"),
    dict(text="A moving company charges ${F} for the first {kw} hours of a move plus an "
              "hourly fee for each additional hour. A move that took {n} hours cost ${T}. "
              "Which function f gives the cost, in dollars, of a move that takes x hours, "
              "where x ≥ {k}?", unit="hour"),
    dict(text="A party venue charges ${F} for the first {kw} hours of an event and an "
              "hourly fee for each additional hour. An event that lasted {n} hours cost "
              "${T} in all. Which function f gives the cost, in dollars, of an event that "
              "lasts x hours, where x ≥ {k}?", unit="hour"),
]


def tiered_from_total(rng: random.Random, seed: int, *, ctx=None, F=None, k=None, n=None,
                      r=None, wrongs=None) -> Item:
    """A fee for the first k hours, an unknown rate after that, and one total."""
    d = TOTAL_CTX[rng.randrange(len(TOTAL_CTX))] if ctx is None else TOTAL_CTX[ctx]
    k = int(k if k is not None else rng.choice([2, 3]))
    F = q(F if F is not None else rng.randrange(120, 401, 10))
    r = q(r if r is not None else rng.randrange(25, 95, 5))
    n = int(n if n is not None else rng.randint(k + 2, k + 6))
    T = F + r * (n - k)
    const = F - r * k
    if const <= 0:
        raise ItemError("the fixed part of the model must stay positive")
    stem = d["text"].format(F=numtext(F), kw=WORD[k], k=k, n=n, T=numtext(T))
    avg = T / n
    if avg.denominator != 1:
        raise ItemError("the average-rate slip should print as a whole-dollar rate")

    def L(mm, bb):
        return pair(f"f(x) = {lin_text(mm, bb)}", mm, bb)
    pool = {"fee_const": Mis("used the fee for the first hours as the constant term",
                             L(r, F)),
            "average": Mis("charged every hour at the average rate", L(avg, 0)),
            "average_fee": Mis("used the average rate and added the fee for the first "
                               "hours", L(avg, F)),
            "no_const": Mis("left out the fixed part of the cost", L(r, 0))}
    P = {"kind": "lf_tiered_from_total", "F": _frac(F), "k": k, "n": n, "T": _frac(T)}
    rationale = (f"The {n} {MINUS} {k} = {n - k} extra hours cost {numtext(T)} {MINUS} "
                 f"{numtext(F)} = {numtext(T - F)}, so the rate is {numtext(r)} and "
                 f"f(x) = {numtext(F)} + {numtext(r)}(x {MINUS} {k}) = {lin_text(r, const)}.")
    return _text_item("lin.tiered_from_total", "a two-part cost model from a total", "hard",
                      seed, stem, f"f(x) = {lin_text(r, const)}", sig(r, const),
                      _pick(pool, wrongs, ["fee_const", "average", "average_fee",
                                           "no_const"]), rng, P, rationale)


# ===================================== a in s(x - a) + y1, from two readings

SHIFT_CTX = [
    dict(text="For a particular car, the linear function f gives the predicted power, in "
              "brake horsepower (bhp), for engine speeds between 1,000 revolutions per "
              "minute (rpm) and 6,000 rpm. According to this function, the car's predicted "
              "power is {y1} bhp at an engine speed of {x1} rpm and {y2} bhp at an engine "
              "speed of {x2} rpm. The equation f(x) = {s}(x − a) + {y1} defines f, where x "
              "is the engine speed, in rpm, and a is a constant. What is the value of a?",
         inv=(5, 9), x1=(1500, 4000), dy=(40, 250), y1=(150, 500), top=6000),
    dict(text="For a certain refrigerator, the linear function f gives the predicted energy "
              "use, in kilowatt-hours (kWh) per year, for room temperatures between 60 and "
              "95 degrees Fahrenheit (°F). According to this function, the predicted energy "
              "use is {y1} kWh at {x1}°F and {y2} kWh at {x2}°F. The equation "
              "f(x) = {s}(x − a) + {y1} defines f, where x is the room temperature, in °F, "
              "and a is a constant. What is the value of a?",
         mul=(6, 15), x1=(62, 80), dx=(3, 12), y1=(350, 600), top=95),
    dict(text="A linear function f gives the predicted number of visitors to a museum on a "
              "day when x tickets are sold online in advance, for 200 to 2,000 tickets. The "
              "function predicts {y1} visitors when {x1} tickets are sold online and {y2} "
              "visitors when {x2} tickets are sold online. The equation "
              "f(x) = {s}(x − a) + {y1} defines f, where a is a constant. What is the value "
              "of a?",
         inv=(2, 4), x1=(300, 1200), dy=(50, 300), y1=(800, 3000), top=2000),
]


def shift_constant(rng: random.Random, seed: int, *, ctx=None, x1=None, x2=None, y1=None,
                   s=None, fmt="spr") -> Item:
    """f(x) = s(x - a) + y1 through two stated readings: a is the first reading's input."""
    d = SHIFT_CTX[rng.randrange(len(SHIFT_CTX))] if ctx is None else SHIFT_CTX[ctx]
    if s is not None:
        s = q(s)
    elif "inv" in d:
        s = Q(1, rng.randint(*d["inv"]))
    else:
        s = q(rng.randint(*d["mul"]))
    x1 = q(x1 if x1 is not None else rng.randint(*d["x1"]))
    y1 = q(y1 if y1 is not None else rng.randint(*d["y1"]))
    if x2 is None:
        if "dy" in d:
            x2 = x1 + rng.randint(*d["dy"]) / s
        else:
            x2 = x1 + rng.randint(*d["dx"])
    x2 = q(x2)
    y2 = y1 + s * (x2 - x1)
    if x2 > d["top"] or y2.denominator != 1 or x2.denominator != 1:
        raise ItemError("the second reading must be a whole number inside the range")
    s_text = (f"(1/{s.denominator})" if s.numerator == 1 and s.denominator != 1
              else numtext(s))
    stem = d["text"].format(x1=numtext(x1), x2=numtext(x2), y1=numtext(y1),
                            y2=numtext(y2), s=s_text)
    mistakes = [Mis("used the input from the second reading", x2),
                Mis("gave the constant term instead of the input", y1),
                Mis("left out the constant term when solving", x1 - y1 / s),
                Mis("multiplied by the scale instead of dividing by it", x1 - s * y1)]
    P = {"kind": "lf_shift_constant", "s": _frac(s), "x1": _frac(x1), "y1": _frac(y1),
         "x2": _frac(x2), "y2": _frac(y2)}
    rationale = (f"At x = {numtext(x1)} the function equals {numtext(y1)}, so "
                 f"{s_text}({numtext(x1)} {MINUS} a) = 0 and a = {numtext(x1)}.")
    return _numeric("lin.shift_constant", "a constant in a point-slope rule", "hard", seed,
                    stem, x1, mistakes, rng, P, rationale, fmt)
