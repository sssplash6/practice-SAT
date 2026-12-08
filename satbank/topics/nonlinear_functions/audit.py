"""Independent re-derivation of every Nonlinear Functions answer.

Written from the mathematics, not from the generators. Nothing here imports
the topic's families or its renderers: exponentials are rebuilt from the
percent the stem states, vertices are found by completing the square or by
averaging the zeros, the constant term of a cubic is the product of its roots,
and a written option is identified by the signature its mathematics produces
rather than by the string a template happened to print.

A wrong answer therefore has to be produced twice, by two separately written
pieces of code, to escape.
"""

from __future__ import annotations

import math
from fractions import Fraction as F

from ...audit import AuditError

__all__ = ["AUDITS"]


# ------------------------------------------------------------------ helpers

def r(v) -> F:
    """A [numerator, denominator] pair from params back to an exact rational."""
    return F(int(v[0]), int(v[1]))


def S(*vals) -> list:
    """The signature encoding the templates use: a rational becomes [n, d]."""
    out: list = []
    for v in vals:
        if isinstance(v, str):
            out.append(v)
        else:
            f = F(v)
            out += [f.numerator, f.denominator]
    return out


def pick(p: dict, want: list) -> str:
    """The printed option whose recorded signature is the one the algebra gives."""
    want = list(want)
    hits = [i for i, s in enumerate(p["sigs"]) if list(s) == want]
    if len(hits) != 1:
        raise AuditError(f"signature {want} matches {len(hits)} of {p['sigs']}")
    return p["texts"][hits[0]]


def isqrt_exact(v: F) -> F:
    """The exact square root of a rational square, or an error."""
    if v < 0:
        raise AuditError("square root of a negative number")
    n, d = math.isqrt(v.numerator), math.isqrt(v.denominator)
    if n * n != v.numerator or d * d != v.denominator:
        raise AuditError(f"{v} is not a perfect square")
    return F(n, d)


def nth_root(v: F, n: int) -> F:
    """The exact nth root of a positive rational, or an error."""
    if v <= 0:
        raise AuditError("root of a non-positive number")
    a = round(float(v.numerator) ** (1.0 / n))
    b = round(float(v.denominator) ** (1.0 / n))
    if a ** n != v.numerator or b ** n != v.denominator:
        raise AuditError(f"{v} is not an exact {n}th power")
    return F(a, b)


def roots_of(b: F, c: F) -> list:
    """The two roots of x² + bx + c, exactly, smallest first."""
    disc = b * b - 4 * c
    root = isqrt_exact(disc)
    return sorted([(-b - root) / 2, (-b + root) / 2])


# ------------------------------------------------------------- evaluating

def evaluate(p):
    form, x0 = p["form"], r(p["x0"])
    if form == "poly_k":
        return float(x0 ** int(p["n"]) + r(p["k"]))
    if form == "cubic":
        c = [r(v) for v in p["coef"]]
        return float(sum(c[i] * x0 ** i for i in range(len(c))))
    if form == "radical":
        return float(r(p["k"]) + isqrt_exact(x0))
    if form == "rational":
        if x0 == 0:
            raise AuditError("the rule is undefined at zero")
        return float(r(p["k"]) / x0)
    if form == "ratio_quad":
        bottom = x0 + r(p["d"])
        if bottom == 0:
            raise AuditError("the quotient is undefined at that input")
        return float((x0 ** 2 + r(p["b"]) * x0 + r(p["c"])) / bottom)
    if form == "product":
        return float((x0 + r(p["p"]) * x0) * (r(p["q"]) - x0))
    raise AuditError(f"unknown evaluate form {form!r}")


def exp_evaluate(p):
    base, x0 = r(p["base"]), r(p["x0"])
    if x0.denominator != 1:
        raise AuditError("a whole-number exponent is expected here")
    return float(r(p["a"]) * base ** int(x0))


def solve_value(p):
    if p["mode"] == "power":
        k, m, target = r(p["k"]), int(p["m"]), r(p["target"])
        if k == 0:
            raise AuditError("the coefficient cannot be zero")
        return float(nth_root(target / k, m))
    mass, energy = r(p["mass"]), r(p["energy"])
    if mass <= 0:
        raise AuditError("a mass must be positive")
    return float(isqrt_exact(2 * energy / mass))


def param_value(p):
    K, v, m = r(p["K"]), r(p["v"]), r(p["m"])
    if v == 0:
        raise AuditError("the stated value cannot be zero")
    c = K / (2 * v)
    if c == 0:
        raise AuditError("the hidden constant cannot be zero")
    return float(((m - c) ** 2 + K) / (2 * c))


def abs_value(p):
    if p["mode"] == "compose":
        a, b, pp, d, e = r(p["a"]), r(p["b"]), r(p["p"]), r(p["d"]), r(p["e"])
        c = pp + abs(-b * a - a ** 2)
        if c == d:
            raise AuditError("the second function is undefined there")
        return float(abs(-c / (c - d)) - c + e)
    t, m, k = r(p["t"]), int(p["m"]), int(p["k"])
    return float((m + t) * (k + t))


# ------------------------------------------------------------- intercepts

def y_intercept(p):
    mode = p["mode"]
    if mode == "poly":
        return float(r(p["k"]))
    if mode == "expo":
        return pick(p, S(0, r(p["a"])))
    return pick(p, S(0))


def x_intercept(p):
    mode = p["mode"]
    if mode == "factored":
        z = [r(v) for v in p["roots"]]
        again = roots_of(-(z[0] + z[1]), z[0] * z[1])
        return float(again[0])
    if mode == "standard":
        lo, _ = roots_of(r(p["b"]), r(p["c"]))
        return pick(p, S(lo, 0))
    if mode == "not":
        m, r3 = r(p["m"]), r(p["r3"])
        if r3 == 0:
            raise AuditError("the third factor has no constant term")
        return pick(p, S(-m / r3, 0))
    return float(2 * r(p["h"]))


# ----------------------------------------------------------------- graphs

def _drawn_intercept(p) -> F:
    shape = p["shape"]
    if shape == "exp_asymptote":
        return F(int(p["c"]) - int(p["d"]))
    if shape in ("exp_decay", "exp_growth"):
        return F(int(p["a"]))
    if shape == "flat_poly":
        return F(int(p["c"]))
    if shape == "rational":
        return F(int(p["a"]), int(p["d"]))
    raise AuditError(f"unknown drawn shape {shape!r}")


def graph_intercept(p):
    y0 = _drawn_intercept(p)
    if "texts" in p:
        return pick(p, S(0, y0))
    return float(y0)


def graph_context(p):
    return float(p["a"] if p["mode"] == "start" else p["peak"])


def graph_zeros(p):
    crosses = (int(p["a"]) > 0) != (int(p["c"]) > 0)
    return pick(p, S(1 if crosses else 0))


def graph_equation(p):
    return pick(p, S(int(p["r"]), int(p["p"]), "second"))


# ----------------------------------------------------------- exponentials

def exp_model(p):
    rr = r(p["r"])
    factor = 1 + rr if p["shape"] in ("growth", "double") else 1 - rr
    return pick(p, S(int(p["a"]), factor, p["var"]))


def exp_period(p):
    k = int(p["k"])
    if p["mode"] == "gather":
        return pick(p, S(int(p["a"]), 1 + r(p["r"]), f"/{k}"))
    return pick(p, S(int(p["a"]), r(p["factor"]), f"/{k}"))


def exp_table(p):
    if p["mode"] == "money":
        return pick(p, S(int(p["a"]), 1 + r(p["r"]), "t"))
    return pick(p, S(int(p["a"]), int(p["base"]), "-x"))


def exp_offset(p):
    return pick(p, S(int(p["diff"]), r(p["f"]), f"/{int(p['k'])}", "amb"))


def exp_anchor(p):
    factor = r(p["factor"])
    if factor == 0:
        raise AuditError("a growth factor cannot be zero")
    return pick(p, S(F(int(p["v"])) / factor, factor))


def exp_reach(p):
    return pick(p, S(int(p["b"]), int(p["a"]), r(p["factor"])))


def exp_rate(p):
    mode = p["mode"]
    if mode == "base_from_percent":
        return float(1 + r(p["r"]))
    if mode == "percent_from_period":
        return float(100 * (1 - r(p["base"])))
    return pick(p, S(1 if p["rising"] else -1))


def exp_two_points(p):
    mode = p["mode"]
    if mode == "shifted":
        b = r(p["v"]) + 1 + r(p["shift"])
        if b == 0:
            raise AuditError("the second constant cannot be zero")
        return float(r(p["prod"]) / b)
    if mode == "intercepts":
        return float(r(p["v"]) - 1)
    b = r(p["p"]) - 1
    tail = r(p["v"]) - b
    if tail <= 0:
        raise AuditError("the second point is below the horizontal asymptote")
    a = nth_root(1 / tail, int(p["e"]))
    return float(a * b)


def exp_display(p):
    base = r(p["base"])

    def shows(form, sh, c):
        """Does the value at x = 0 equal the number printed in front?"""
        if form == "plain":
            return True
        if form == "shift_up":
            return base ** sh == 1
        c = r(c) if c is not None else base ** sh
        return (c * base ** (-sh) == 1) if form == "coef_down" \
            else (c * base ** sh == 1)

    one = shows(p["form1"], int(p["s1"]), p["c1"])
    two = shows(p["form2"], int(p["s2"]), p["c2"])
    return pick(p, S(1 if one else 0, 1 if two else 0))


def exp_rewrite(p):
    if p["mode"] == "yintercept":
        N = int(p["m"]) ** int(p["j"])
        return pick(p, S(N ** int(p["kk"]), "base"))
    return pick(p, S(int(p["m"]) ** int(p["i"]), F(1, int(p["c"]))))


def exp_steps(p):
    if p["ask"] == "value":
        if p["mode"] == "bounce":
            return float(r(p["a"]) / F(int(p["den"])) ** int(p["n"]))
        return float(r(p["a"]) * (1 - r(p["r"])) ** int(p["n"]))
    if p["mode"] == "moore":
        return float(int(p["y0"]) + int(p["k"]) * int(p["power"]))
    return pick(p, S(int(p["power"]) + 1))


# -------------------------------------------------------------- parabolas

def vertex(p):
    form, ask = p["form"], p["ask"]
    if form == "fan":
        return float(r(p["h"]))
    if form == "tickets":
        a, b = r(p["a"]), r(p["b"])
        if a == 0:
            raise AuditError("a parabola needs a nonzero leading coefficient")
        return float(-b / (2 * a))
    if form == "vertex":
        return float(r(p["k"]) if ask == "value" else r(p["h"]))
    if form == "standard":
        a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
        if a == 0:
            raise AuditError("a parabola needs a nonzero leading coefficient")
        h = -b / (2 * a)
        return float(h if ask == "location" else a * h * h + b * h + c)
    r1, r2 = r(p["r1"]), r(p["r2"])
    if ask == "interval":
        mid = (r1 + r2) / 2
        cuts = [r(c) for c in p["cuts"]]
        holds = [i for i in range(len(cuts) - 1) if cuts[i] < mid < cuts[i + 1]]
        if len(holds) != 1:
            raise AuditError("the vertex does not lie in exactly one printed interval")
        return pick(p, S(cuts[holds[0]], cuts[holds[0] + 1]))
    mid = (r1 + r2) / 2
    return float(mid if ask == "location" else (mid - r1) * (mid - r2))


def symmetry(p):
    if p["mode"] == "other_intercept":
        return pick(p, S(2 * r(p["h"]) - r(p["given"]), 0))
    return float((r(p["r1"]) + r(p["r2"])) / 2)


def shift_max(p):
    return pick(p, S(r(p["k"]), r(p["a"])))


def must_be_true(p):
    b, pp, qv, t = r(p["b"]), r(p["p"]), r(p["q"]), r(p["t"])
    h = (pp + qv) / 2
    if h == 0:
        raise AuditError("the axis of symmetry must not sit on the y-axis")
    a = -b / (2 * h)
    if a <= 0:
        raise AuditError("the parabola must open upward")
    first = {"c_neg": False, "a_pos": True, "h_neg": h < 0}[p["first"]]
    return pick(p, S(1 if first else 0, 1 if a >= t else 0))


def quad_fit(p):
    mode = p["mode"]
    if mode == "vertex_value":
        a, h, t, y0 = r(p["a"]), r(p["h"]), r(p["t"]), r(p["y0"])
        k = y0 - a * h ** 2
        return float(k + a * (t - h) ** 2)
    if mode == "vertex_equation":
        a, h = r(p["a"]), r(p["h"])
        return pick(p, S(-a, h, -a * h ** 2))
    if mode == "three_points":
        t1, d1, t2, d2, t3 = (r(p["t1"]), r(p["d1"]), r(p["t2"]), r(p["d2"]),
                              r(p["t3"]))
        det = t1 ** 2 * t2 - t2 ** 2 * t1
        if det == 0:
            raise AuditError("the two readings do not pin a parabola down")
        a = (d1 * t2 - d2 * t1) / det
        b = (d1 - a * t1 ** 2) / t1
        return float(a * t3 ** 2 + b * t3)
    x0, step, a, peak = r(p["x0"]), r(p["step"]), r(p["a"]), r(p["peak"])
    if step == 0:
        raise AuditError("the table must show three different inputs")
    return float(a * x0 ** 2 + peak)


# ------------------------------------------------------------ in words

def interpret_value(p):
    ctx = p["ctx"]
    t = r(p["t"])
    if ctx == "height":
        v = -16 * t ** 2 + r(p["b"]) * t + r(p["a"])
    elif ctx == "isotope":
        v = r(p["a"]) / F(2) ** int(p["steps"])
    else:
        exact = r(p["a"]) * r(p["b"]) ** int(t)
        v = F((exact + F(1, 2)).__floor__())
    return pick(p, S("value", v))


def interpret_initial(p):
    return pick(p, S("start"))


def interpret_rate(p):
    return pick(p, S(int(p["step"]), "percent"))


def quad_feature(p):
    mode = p["mode"]
    if mode == "number":
        return pick(p, S("initial_height"))
    if mode == "kick":
        return float(r(p["c"]))
    if mode == "month":
        return pick(p, S(p["month"], r(p["c"])))
    if mode == "graph":
        return pick(p, S("start", int(p["start"])))
    if mode == "vertex":
        return pick(p, S("min", int(p["k"])))
    if mode == "time":
        return pick(p, S("ground_time"))
    return pick(p, S("zero_price"))


# ------------------------------------------------------------ situations

def quad_word(p):
    mode = p["mode"]
    if mode == "rect_double":
        w = r(p["w"])
        area = 2 * w ** 2
        return float(isqrt_exact(area / 2))
    if mode == "rect_offset":
        w, d = r(p["w"]), r(p["d"])
        area = w * (w - d)
        return float(max(roots_of(-d, -area)))
    if mode == "product":
        w, c, mult = r(p["w"]), r(p["c"]), int(p["mult"])
        product = (mult * w + c) * w
        both = roots_of(c / mult, -product / mult)
        pos = [x for x in both if x > 0]
        if len(pos) != 1:
            raise AuditError("the situation does not have one positive solution")
        other = mult * pos[0] + c
        return float(min(pos[0], other))
    if mode == "triangle":
        w, d = r(p["w"]), r(p["d"])
        area = w * (w + d) / 2
        return float(max(roots_of(d, -2 * area)))
    if mode == "garden":
        w, d = r(p["w"]), r(p["d"])
        area = w * (w + d)
        return float(max(roots_of(d, -area)) + d)
    c, d = r(p["c"]), r(p["d"])
    if c == d:
        raise AuditError("the two offsets must differ")
    return float(c * d / (c - d))


def build_expression(p):
    mode = p["mode"]
    if mode == "length":
        return pick(p, S("w+d"))
    if mode == "product":
        return pick(p, S("dx"))
    if mode == "volume":
        return pick(p, S(int(p["h"]), int(p["d"]), "minus"))
    return pick(p, S(F(4, int(p["den"]))))


def exp_power_table(p):
    step, first, target = int(p["step"]), int(p["first"]), int(p["target"])
    if step == 0:
        raise AuditError("the exponents must change from row to row")
    if (target - first) % step:
        raise AuditError("the target exponent is not one the table's rule reaches")
    return float((target - first) // step + 1)


def factor_table(p):
    return pick(p, S(int(p["z1"]), int(p["z2"])))


def zeros_constant(p):
    a, b, c = (int(v) for v in p["roots"])
    return float(-(a * b * c))


AUDITS = {
    "nlf_evaluate": evaluate,
    "nlf_exp_evaluate": exp_evaluate,
    "nlf_solve_value": solve_value,
    "nlf_param_value": param_value,
    "nlf_abs_value": abs_value,
    "nlf_y_intercept": y_intercept,
    "nlf_x_intercept": x_intercept,
    "nlf_graph_intercept": graph_intercept,
    "nlf_graph_context": graph_context,
    "nlf_graph_zeros": graph_zeros,
    "nlf_graph_equation": graph_equation,
    "nlf_exp_model": exp_model,
    "nlf_exp_period": exp_period,
    "nlf_exp_table": exp_table,
    "nlf_exp_offset": exp_offset,
    "nlf_exp_anchor": exp_anchor,
    "nlf_exp_reach": exp_reach,
    "nlf_exp_rate": exp_rate,
    "nlf_exp_two_points": exp_two_points,
    "nlf_exp_display": exp_display,
    "nlf_exp_rewrite": exp_rewrite,
    "nlf_exp_steps": exp_steps,
    "nlf_vertex": vertex,
    "nlf_symmetry": symmetry,
    "nlf_shift_max": shift_max,
    "nlf_must_be_true": must_be_true,
    "nlf_quad_fit": quad_fit,
    "nlf_interpret_value": interpret_value,
    "nlf_interpret_initial": interpret_initial,
    "nlf_interpret_rate": interpret_rate,
    "nlf_quad_feature": quad_feature,
    "nlf_quad_word": quad_word,
    "nlf_build_expression": build_expression,
    "nlf_factor_table": factor_table,
    "nlf_exp_power_table": exp_power_table,
    "nlf_zeros_constant": zeros_constant,
}


# ================================================================ wave m1
#
# The `_alt` siblings print new situations around the same mathematics, so
# they reuse the original's solver: their params mean what the original's
# mean. The `_easy` templates that share a skill and a parameter meaning with
# an original reuse its solver too; the rest are re-derived here, again from
# the mathematics alone.

def evaluate_easy1(p):
    form = p["form"]
    if form == "fall":
        t = F(int(p["t"]))
        return float(16 * t * t)
    if form == "cube":
        return float(F(int(p["s"])) ** 3)
    if form == "drop_time":
        return float(isqrt_exact(F(int(p["h"]))) / 4)
    if form == "revenue":
        price = F(int(p["p"]))
        return float(price * (int(p["n0"]) - int(p["m"]) * price))
    if form == "shot":
        t = F(int(p["t"]))
        return float(-16 * t * t + int(p["b"]) * t + int(p["c"]))
    if form == "cost":
        x = F(int(p["x"]))
        return float(F(1, 2) * x * x + int(p["k"]))
    raise AuditError(f"unknown evaluate_easy1 form {form!r}")


def evaluate_easy2(p):
    x0 = F(int(p["x0"]))
    return pick(p, S(x0, int(p["lead"]) * x0 ** int(p["n"]) + int(p["k"])))


def quad_feature_easy1(p):
    # the y-intercept is the model's value at x = 0, which only the constant
    # term survives to
    x = F(0)
    y0 = r(p["lead"]) * x * x + int(p["b"]) * x + int(p["c"])
    return pick(p, S("start", y0))


def y_intercept_easy1(p):
    return pick(p, S(0, F(int(p["lead"])) * F(0) ** int(p["n"]) + int(p["k"])))


def exp_steps_easy1(p):
    value = r(p["a"])
    for _ in range(int(p["n"])):
        value *= r(p["f"])
    return float(value)


def interpret_value_alt1(p):
    t = r(p["t"])
    if p["ctx"] == "kick":
        v = -16 * t * t + r(p["b"]) * t + r(p["a"])
    else:
        exact = r(p["a"]) * r(p["b"]) ** int(t)
        v = F((exact + F(1, 2)).__floor__())
    return pick(p, S("value", v))


AUDITS.update({
    "nlf_exp_anchor_alt1": exp_anchor,
    "nlf_exp_reach_alt1": exp_reach,
    "nlf_interpret_rate_alt1": interpret_rate,
    "nlf_graph_context_alt1": graph_context,
    "nlf_graph_context_alt2": graph_context,
    "nlf_interpret_value_alt1": interpret_value_alt1,
    "nlf_exp_model_easy1": exp_model,
    "nlf_exp_evaluate_easy1": exp_evaluate,
    "nlf_evaluate_easy1": evaluate_easy1,
    "nlf_evaluate_easy2": evaluate_easy2,
    "nlf_quad_feature_easy1": quad_feature_easy1,
    "nlf_quad_feature_easy2": quad_feature,
    "nlf_y_intercept_easy1": y_intercept_easy1,
    "nlf_exp_steps_easy1": exp_steps_easy1,
})


# ------------------------------------------------- wave m1: Bluebook kinds

def _half_up(v: F, places: int = 0) -> F:
    s = F(10) ** places
    return F(math.floor(v * s + F(1, 2)), s)


def interpret_statement(p):
    ctx, t = p["ctx"], int(p["t"])
    if ctx == "bank":
        v = _half_up(F(int(p["a"])) * r(p["b"]) ** t)
    elif ctx == "kinetic":
        v = F(int(p["m"]), 2) * t * t
    elif ctx == "mass":
        c2, c1, c0 = (r(c) for c in p["c"])
        w = F(t, 7)
        v = _half_up(c2 * w * w + c1 * w + c0)
    elif ctx == "rectangle":
        v = F(int(p["k"]) * t * t)
    else:
        v = F(int(p["a"]))
    return pick(p, S("key", t, v))


def graph_meaning(p):
    mode = p["mode"]
    if mode == "x_int":
        h0, pk = r(p["h0"]), r(p["p"])
        g = 4.9
        v0 = 2 * g * float(pk)
        z = (v0 + math.sqrt(v0 * v0 + 4 * g * float(h0))) / (2 * g)
        return pick(p, S("hit", F(math.floor(z * 10 + 0.5), 10)))
    if mode == "y_int":
        return pick(p, S("start", int(p["a"])))
    return pick(p, S("point", r(p["x0"]), r(p["y0"])))


def graph_read(p):
    mode = p["mode"]
    if mode == "increasing":
        return pick(p, S(0, int(p["h"])))
    if mode == "vertex":
        return pick(p, S(int(p["h"]), int(p["k"])))
    return pick(p, S(p["shape"]))


def graph_values(p):
    mode = p["mode"]
    if mode == "start":
        h = int(p["h"])
        return float(int(p["top"]) - F(h * h, int(p["d"])))
    if mode == "asym_int":
        return pick(p, S(0, int(p["c"]) + int(p["d"])))
    return pick(p, S(len({r(z) for z in p["roots"]})))


def evaluate_easy3(p):
    form = p["form"]
    x = r(p["x0"])
    if form == "power":
        return float(r(p["a"]) * x ** int(r(p["n"])) + r(p["k"]))
    if form == "quad":
        return float(x * x + r(p["b"]) * x + r(p["k"]))
    if form == "linear_den":
        return float(r(p["k"]) / (r(p["m"]) * x + r(p["d"])))
    return float(r(p["a"]) * (r(p["p"]) - x) ** 2 + r(p["k"]))


def x_intercept_easy1(p):
    if p.get("fmt") == "spr":
        # every zero is a right grid-in answer, and the key lists them all
        zs = [r(z) for z in p["roots"]]
        return ", ".join(str(int(z)) if z == int(z) else str(z) for z in zs)
    return float(r(p["roots"][0]))


def shift_graph(p):
    k = int(p["k"])
    return pick(p, S("shift", k if p["up"] else -k))


def y_intercept_easy2(p):
    if p["mode"] == "initial":
        return float(int(p["a"]))
    return pick(p, S(0, int(p["a"]) * int(p["base"]) ** 0 + int(p["c"])))


def factor_from_zeros(p):
    return pick(p, S(int(p["zeros"][int(p["i"])])))


def solve_quadratic(p):
    if p["mode"] == "shift":
        return float(isqrt_exact(F(int(p["target"]) - int(p["k"]))))
    return float(isqrt_exact(F(int(p["b"]), 16)))


def build_square(p):
    return pick(p, S(1, F(int(p["d"]), 4)))


def abs_solve(p):
    k, m, target = int(p["k"]), int(p["m"]), int(p["target"])
    return float(F(abs(m - k * m) - target, abs(1 - k)))


def form_shows(p):
    if p["mode"] != "quad":
        return pick(p, S(-int(p["n"])))
    a, r1, r2 = int(p["a"]), int(p["r1"]), int(p["r2"])
    b, c = -a * (r1 + r2), a * r1 * r2
    return pick(p, S("vertex", c - F(b * b, 4 * a)))


def exp_doubling(p):
    mode = p["mode"]
    if mode == "time":
        return float(int(p["k"]))
    if mode == "equation":
        return pick(p, S(2, int(p["k"])))
    if mode == "back":
        return float(F(int(p["final"]), 2 ** int(p["periods"])))
    return pick(p, S(int(p["n0"]), F(1, 2)))


def exp_fit(p):
    if p["mode"] == "balance":
        a, later, n = r(p["a"]), r(p["later"]), int(p["n"])
        factor = F(round((float(later / a)) ** (1 / n) * 100), 100)
        return pick(p, S(a, factor))
    a = r(p["a"]) if isinstance(p["a"], list) else F(int(p["a"]))
    return pick(p, S(a, 1 + r(p["r"])))


def exp_model_alt1(p):
    return pick(p, S(1 + r(p["r"])))


def factored_param(p):
    return float(int(p["p"]) * int(p["z"]))


def quad_constants(p):
    mode = p["mode"]
    if mode == "vertex_sum":
        h, k, j = int(p["h"]), int(p["k"]), int(p["j"])
        a = F(j, (1 - h) ** 2)
        if a <= 0 or k >= 0:
            raise AuditError("the parabola must open upward from below the axis")
        return float(a * (1 - h) ** 2 + k)
    if mode == "zeros_sum":
        return float(2 * (1 - (int(p["r1"]) + int(p["r2"]))))
    if mode == "graph_bc":
        A, h, c = int(p["A"]), int(p["h"]), int(p["c"])
        return float(-2 * A * h * c)
    if mode == "seal":
        D, pk, t = r(p["depth"]), int(p["p"]), int(p["t"])
        return float(_half_up(D - D * F(t - pk, pk) ** 2))
    return pick(p, S(int(p["r1"]), int(p["r2"]), int(p["m"])))


def exp_constants(p):
    mode = p["mode"]
    if mode == "sum":
        b = int(p["y0"]) - 1
        a = nth_root(F(int(p["v1"]) - b), int(p["e"]))
        return float(a + b)
    if mode == "next_value":
        C, n, V = int(p["C"]), int(p["n"]), int(p["V"])
        a = nth_root(F(V, C), n)
        return float(C * a ** (n + 1))
    return float(F(12 * int(p["q"]), int(p["p"])))


def exp_roman(p):
    good = {"min_at": "quad_up", "display_max": "decay", "y_display": "shifted"}
    want = good[p["mode"]]
    return pick(p, S(*(int(k == want) for k in p["kinds"])))


def radical_must(p):
    return pick(p, S("lt" if p["neg"] else "apos"))


def shift_rule(p):
    mode = p["mode"]
    if mode == "input_sub":
        return float(3 * int(p["c"]) - sum(int(z) for z in p["zeros"]))
    if mode == "shift_right":
        return float(sum(int(z) + int(p["shift"]) for z in p["zeros"]))
    if mode == "vertex_shift":
        return float(int(p["h"]) - int(p["shift"]))
    if mode == "up_value":
        v = 1
        for z in p["zeros"]:
            v *= -int(z)
        return float(v + int(p["k"]))
    return pick(p, S(int(p["C"]) - int(p["k"])))


AUDITS.update({
    "nlf_interpret_statement": interpret_statement,
    "nlf_graph_meaning": graph_meaning,
    "nlf_graph_read": graph_read,
    "nlf_graph_values": graph_values,
    "nlf_evaluate_easy3": evaluate_easy3,
    "nlf_x_intercept_easy1": x_intercept_easy1,
    "nlf_shift_graph": shift_graph,
    "nlf_y_intercept_easy2": y_intercept_easy2,
    "nlf_factor_from_zeros": factor_from_zeros,
    "nlf_solve_quadratic": solve_quadratic,
    "nlf_build_square": build_square,
    "nlf_abs_solve": abs_solve,
    "nlf_form_shows": form_shows,
    "nlf_exp_doubling": exp_doubling,
    "nlf_exp_fit": exp_fit,
    "nlf_exp_model_alt1": exp_model_alt1,
    "nlf_factored_param": factored_param,
    "nlf_quad_constants": quad_constants,
    "nlf_exp_constants": exp_constants,
    "nlf_exp_roman": exp_roman,
    "nlf_radical_must": radical_must,
    "nlf_shift_rule": shift_rule,
})


# ------------------------------------------------- wave m2: alts and medium

def build_square_alt1(p):
    # perimeter grows by d, so each of the four sides grows by d/4
    return pick(p, S(1, F(int(p["d"]), 4)))


def exp_model_alt1_alt1(p):
    return pick(p, S(F(1) + r(p["r"])))


def graph_read_alt1(p):
    # k − 5(x − h)² rises on x < h, so [0, h] is the interval that rises throughout
    h, k = int(p["h"]), int(p["k"])
    if k - 5 * h * h <= 0:
        raise AuditError("the drawn height must start above the ground")
    return pick(p, S(0, h))


def graph_values_alt1(p):
    top, h, d = int(p["top"]), int(p["h"]), int(p["d"])
    v = F(top) - F((0 - h) ** 2, d)
    if v.denominator != 1:
        raise AuditError("the start must sit on a gridline")
    return float(v)


def y_intercept_easy2_alt1(p):
    # A·a^0 = A for any positive a
    return float(int(p["a"]))


def exp_constants_alt1(p):
    # (p/q)t rises by 1 when t rises by q/p long units, U short units each
    pp, qq, U = int(p["p"]), int(p["q"]), int(p["U"])
    return float(F(qq, pp) * U)


def interpret_initial_alt1(p):
    return pick(p, S("start"))


def solve_value_alt1(p):
    k, m, target = r(p["k"]), int(p["m"]), r(p["target"])
    if k <= 0:
        raise AuditError("the coefficient must be positive")
    return float(nth_root(target / k, m))


def evaluate_med1(p):
    c, x = [r(v) for v in p["coef"]], r(p["x0"])
    if x >= 0:
        raise AuditError("the medium variant evaluates at a negative input")
    total = F(0)
    for i, ci in enumerate(c):
        total += ci * x ** i
    return float(total)


def interpret_value_med1(p):
    if p["grow"]:
        exact = F(int(p["a"])) * r(p["b"]) ** int(p["t"])
        v = F(math.floor(exact + F(1, 2)))
    else:
        v = F(int(p["a"]), 2 ** int(p["steps"]))
    return pick(p, S("value", v))


def quad_feature_med1(p):
    return pick(p, S("initial_height"))


def exp_rate_med1(p):
    rate = r(p["r"])
    return float(1 + rate if p["up"] else 1 - rate)


AUDITS.update({
    "nlf_build_square_alt1": build_square_alt1,
    "nlf_exp_model_alt1_alt1": exp_model_alt1_alt1,
    "nlf_graph_read_alt1": graph_read_alt1,
    "nlf_graph_values_alt1": graph_values_alt1,
    "nlf_y_intercept_easy2_alt1": y_intercept_easy2_alt1,
    "nlf_exp_constants_alt1": exp_constants_alt1,
    "nlf_interpret_initial_alt1": interpret_initial_alt1,
    "nlf_solve_value_alt1": solve_value_alt1,
    "nlf_evaluate_med1": evaluate_med1,
    "nlf_interpret_value_med1": interpret_value_med1,
    "nlf_quad_feature_med1": quad_feature_med1,
    "nlf_exp_rate_med1": exp_rate_med1,
})


# meeting 2026-12-07 task 5: corrected siblings keep their parents' mathematics and
# params, so each is re-derived by its parent's solver
AUDITS.update({
    "nlf_abs_solve_alt1": abs_solve,
    "nlf_exp_evaluate_alt1": exp_evaluate,
    "nlf_exp_steps_alt1": exp_steps,
    "nlf_graph_context_alt3": graph_context,
    "nlf_graph_context_alt4": graph_context,
    "nlf_graph_context_alt5": graph_context,
    "nlf_solve_value_alt2": solve_value,
    "nlf_exp_constants_alt2": exp_constants,
    "nlf_x_intercept_easy1_alt1": x_intercept_easy1,
    "nlf_interpret_initial_alt2": interpret_initial,
    # second batch (families/fixes_t5.py)
    "nlf_y_intercept_easy2_alt3": y_intercept_easy2,
})


# meeting 2026-12-07 task 3: scenario siblings (families/scenario.py). Each is re-derived
# from its own params by the parent's mathematics; none reads the scenario case.

def exp_rate_alt1(p):
    mode = p["mode"]
    if mode == "base_from_percent":
        return float(1 + int(p["sign"]) * r(p["r"]))
    if mode == "percent_from_period":
        # a year is k months, where the exponent m/k is 1: the year multiplies by the base
        return float(100 * (1 - r(p["base"])))
    return pick(p, S(1 if p["rising"] else -1))


def exp_model_alt2(p):
    factor = 1 + int(p["sign"]) * r(p["r"])
    return pick(p, S(r(p["a"]), factor, p["var"]))


def exp_reach_alt2(p):
    return pick(p, S(r(p["b"]), r(p["a"]), r(p["factor"])))


def exp_period_alt1(p):
    return pick(p, S(r(p["a"]), r(p["factor"]), f"/{int(p['k'])}"))


def interpret_value_alt2(p):
    exact = r(p["a"]) * r(p["factor"]) ** int(p["t"])
    return pick(p, S("value", F((exact + F(1, 2)).__floor__())))


def quad_feature_alt1(p):
    mode = p["mode"]
    h0, v0, g = r(p["h0"]), r(p["v0"]), r(p["g"])
    if mode == "number":
        return pick(p, S("initial_height"))
    if mode == "kick":
        return float(h0)
    if mode == "start":
        return pick(p, S("start", h0))
    if mode == "vertex":
        # h0 + v0 t - g t^2 is greatest at t = v0/(2g)
        t = v0 / (2 * g)
        return pick(p, S("max", h0 + v0 * t - g * t * t))
    return pick(p, S("ground_time"))


def graph_context_alt6(p):
    h0, v0, g = r(p["h0"]), r(p["v0"]), r(p["g"])
    if p["mode"] == "start":
        return float(h0)
    step = r(p["xstep"])
    return float(round(v0 / (2 * g) / step) * step)


AUDITS.update({
    "nlf_exp_rate_alt1": exp_rate_alt1,
    "nlf_exp_model_alt2": exp_model_alt2,
    "nlf_exp_reach_alt2": exp_reach_alt2,
    "nlf_exp_period_alt1": exp_period_alt1,
    "nlf_interpret_value_alt2": interpret_value_alt2,
    "nlf_quad_feature_alt1": quad_feature_alt1,
    "nlf_graph_context_alt6": graph_context_alt6,
})


# task 3 wave 2 scenario siblings: one solver module per writer, merged here
from .audit_w2 import AUDITS as _W2            # noqa: E402
from .audit_w2_exp import AUDITS as _W2X       # noqa: E402
from .audit_w2_motion import AUDITS as _W2M    # noqa: E402

AUDITS.update(_W2)
AUDITS.update(_W2X)
AUDITS.update(_W2M)

# task 3 wave 3 scenario siblings, row W3b (families/scenario_w3.py)
from .audit_w3 import AUDITS as _W3B           # noqa: E402

AUDITS.update(_W3B)
