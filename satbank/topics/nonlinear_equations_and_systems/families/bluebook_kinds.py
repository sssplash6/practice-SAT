"""New kinds of question met in the Bluebook practice tests 4 to 11.

Each template here reproduces a Bluebook item that no earlier template of this
topic could print: an absolute value with a constant beside it, a vertical line
meeting a curve, a formula with a radical or a grouped denominator to rearrange,
the constant in a quadratic-formula solution, a count of real roots of a
product, and so on. They follow the house pattern of the other families: every
number comes from `rng` or a keyword, the answer is exact, the wrong answers
are named, and `audit.py` re-derives each answer by a different route while
`option_check.py` reads every printed option back.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis
from ..figure import plane
from ..kit import (MINUS, ROOT, choices, dec, displayed, eq, gridin, griddable,
                   gridin_pool, join, mono, num, paren, pick, point, poly, q, sent,
                   sup, text_choices)
from .graph import _crossings, _curve, _line_ends
from .literal import FRAMES as LITERAL_FRAMES
from .solve import ANY_SOLUTION, _exact_root, _p, _strike, _value_item

__all__ = ["square_fraction", "absolute_offset", "line_x_system",
           "which_count_vertex", "which_count_standard", "difference_product",
           "radical_value", "formula_constant", "rectangle_quadratic",
           "absolute_inside", "count_product_roots", "isolate_radical",
           "isolate_group", "isolate_letter_bracket", "isolate_reciprocals",
           "isolate_offset", "extreme_integer_constant", "horizontal_tangent",
           "abs_radical", "solutions_roman", "radical_symbolic",
           "graph_off_grid", "factored_three", "ratio_substitution"]

VARS = ["x", "x", "x", "p", "t", "n", "w", "z", "k", "d", "m"]


def _named(item):
    """Redraw a draw whose pool ran short and was patched with a near-miss."""
    if item.fmt == "mcq":
        keyed = "ABCD".index(item.answer)
        for i, why in enumerate(item.reasons):
            if i != keyed and (not why or "near-miss" in why):
                raise ItemError("a distractor no misconception explains")
    return item


def _shuffled(pool: dict, rng, wrongs) -> dict:
    """A free draw offers its pool in a fresh order, so the three shown vary."""
    if wrongs is not None:
        return pool
    names = list(pool)
    rng.shuffle(names)
    return {n: pool[n] for n in names}


def _look(opt: str) -> tuple:
    """What an option looks like at a glance: letters, radical, fraction bar,
    decimal point, leading minus (the signature `satbank check` compares)."""
    return (any(ch.isalpha() for ch in opt), ROOT in opt, "/" in opt, "." in opt,
            opt.strip().startswith(("-", MINUS)))


def _text_item(template, skill, difficulty, seed, stem, key, pool, wrongs, rng,
               rationale, params, variables=(), check=False):
    ch, why, letter = text_choices(key, pick(_shuffled(pool, rng, wrongs), wrongs),
                                   rng, variables=variables, check=check)
    if wrongs is None:
        # a free draw must not leave the key the only option of its look while
        # the others share one; a source item prints what the test printed
        looks = [_look(c) for c in ch]
        k = "ABCD".index(letter)
        rest = [x for i, x in enumerate(looks) if i != k]
        if looks.count(looks[k]) == 1 and max(rest.count(x) for x in rest) > 1:
            raise ItemError("the key would be the only option of its look")
    return Item(template, skill, difficulty, seed, sent(stem), "mcq", E(1), letter,
                sent(rationale), ch, why, list(ch),
                params=dict(params, options=list(ch)))


def _listed(names) -> str:
    names = list(names)
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + f", and {names[-1]}"


# ======================================================= easy: x²/d = k (t4.m1.3)

ONE_ASKS = {
    "a_solution": "What is a solution to the given equation?",
    "which_value": "Which value is a solution to the given equation?",
    "positive": "What is the positive solution to the given equation?",
    "one_possible": "What is one possible solution to the given equation?",
    "negative": "What is the negative solution to the given equation?",
}


def square_fraction(rng: random.Random, seed: int, *, d=None, k=None, ask=None,
                    fmt=None, var=None, wrongs=None, difficulty="easy") -> Item:
    """x²/d = k: multiply by d, then take a square root."""
    if d is None:
        if rng.random() < 0.7:
            s, t = rng.randint(2, 10), rng.randint(2, 12)
            d, k = s * s, t * t
        else:
            d = rng.choice([2, 3, 5, 6, 7])
            k = d * rng.randint(2, 9) ** 2
    d, k = q(d), q(k)
    root = _exact_root(d * k)
    if root is None or root == 0 or d == 1:
        raise ItemError("x² would not come to a perfect square")
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["a_solution", "a_solution", "positive"])
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    stem = displayed(f"{var}{sup(2)}/{num(d)} = {num(k)}", ONE_ASKS[ask])
    rk = _exact_root(k)
    pool = {
        "root_k": Mis("took the square root of the right-hand side without "
                      "multiplying by the denominator first", rk),
        "half_square": Mis("halved the product instead of taking its square root",
                           d * k / 2),
        "no_root": Mis("multiplied by the denominator but never took the square "
                       "root", d * k),
        "divided": Mis("divided by the denominator instead of multiplying by it, "
                       "and never took the square root", k / d),
        "root_times": Mis("took the square root of the right-hand side and then "
                          "multiplied by the denominator", rk * d if rk else None),
    }
    P = {"kind": "nleq_square_fraction", "d": _p(d), "k": _p(k), "ask": ask}
    rationale = (f"Multiplying both sides by {num(d)} gives {var}{sup(2)} = "
                 f"{num(d * k)}, so {var} = {num(root)} or {var} = {num(-root)}.")
    return _named(_value_item("nleq.square_fraction", "undoing a square", difficulty,
                              seed, stem, root, _shuffled(pool, rng, wrongs), wrongs,
                              rng, rationale, P, fmt, forbid=[root, -root]))


# ================================================== easy: |v| + c = k (t7.m1.3)

def absolute_offset(rng: random.Random, seed: int, *, c=None, k=None, ask=None,
                    fmt=None, var=None, wrongs=None, difficulty="easy") -> Item:
    """|v| + c = k: subtract c, then either sign of what is left."""
    c = Q(rng.randint(2, 80)) if c is None else q(c)
    k = (c + rng.randint(1, 20)) if k is None else q(k)
    m = k - c
    if m <= 0 or c <= 0:
        raise ItemError("the absolute value has to come to a positive number")
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["which_value", "which_value", "positive",
                             "one_possible"])
    fmt = fmt or ("spr" if ask == "one_possible" else "mcq")
    stem = displayed(f"|{var}| + {num(c)} = {num(k)}", ONE_ASKS[ask])
    pool = {
        "quotient": Mis("divided the two numbers instead of subtracting them", k / c),
        "sum": Mis("added the two numbers instead of subtracting them", k + c),
        "double_k": Mis("doubled the number on the right instead of subtracting "
                        "the constant", 2 * k),
        "k_itself": Mis("reported the number on the right of the equation", k),
        "c_itself": Mis("reported the number added to the absolute value", c),
    }
    P = {"kind": "nleq_absolute_offset", "c": _p(c), "k": _p(k), "ask": ask}
    rationale = (f"Subtracting {num(c)} from both sides gives |{var}| = {num(m)}, "
                 f"so {var} = {num(m)} or {var} = {num(-m)}.")
    return _named(_value_item("nleq.absolute_offset", "an absolute-value equation",
                              difficulty, seed, stem, m, _shuffled(pool, rng, wrongs),
                              wrongs, rng, rationale, P, fmt, forbid=[m, -m]))


# =========================== easy: x + p = q with a curve (t9.m2.9, t11.m1.12)

PAIR_ASKS = {
    "which_pair": "Which ordered pair (x, y) is a solution to the given system of "
                  "equations?",
    "intersect": "At what point (x, y) do the graphs of the equations in the given "
                 "system intersect?",
}


def line_x_system(rng: random.Random, seed: int, *, shape=None, p=None, qv=None,
                  a=None, c=None, ask=None, wrongs=None, difficulty="easy") -> Item:
    """x + p = q fixes x at once; the curve then gives y."""
    shape = shape or rng.choice(["square", "quad"])
    p = Q(rng.randint(2, 12)) if p is None else q(p)
    qv = (p + rng.randint(1, 9)) if qv is None else q(qv)
    x0 = qv - p
    if x0 == 0 or p == 0:
        raise ItemError("keep the line off the y-axis")
    line = eq(join(["x", mono(p, "")]), num(qv))
    if shape == "square":
        curve = eq(paren(join(["x", mono(p, "")])) + sup(2), "y")
        y0 = qv * qv
        pool = {
            "no_square": Mis("put the line's value into the bracket but never "
                             "squared it", point(x0, qv)),
            "times_p": Mis("multiplied the line's value by the number in the bracket "
                           "instead of squaring it", point(x0, p * qv)),
            "x_twice": Mis("used the value of x for y as well", point(x0, x0)),
            "q_as_x": Mis("took the number on the right of the line as x",
                          point(qv, (qv + p) ** 2)),
            "x_squared": Mis("squared x instead of the whole bracket",
                             point(x0, x0 * x0)),
        }
    elif shape == "quad":
        a = Q(rng.randint(2, 6)) if a is None else q(a)
        c = Q(rng.randint(1, 12)) if c is None else q(c)
        curve = eq("y", join([mono(a, "x", 2), mono(c, "")]))
        y0 = a * x0 * x0 + c
        pool = {
            "no_constant": Mis("left the curve's constant term out",
                               point(x0, a * x0 * x0)),
            "q_as_x": Mis("took the number on the right of the line as x",
                          point(qv, a * qv * qv + c)),
            "numbers_only": Mis("paired the line's number with the curve's constant",
                                point(qv, c)),
            "no_coef": Mis("squared x but never multiplied by the coefficient",
                           point(x0, x0 * x0 + c)),
            "times_two": Mis("doubled x instead of squaring it",
                             point(x0, a * 2 * x0 + c)),
        }
    else:
        raise ItemError(f"unknown shape {shape!r}")
    ask = ask or rng.choice(list(PAIR_ASKS))
    stem = displayed(line, curve, PAIR_ASKS[ask])
    key = point(x0, y0)
    P = {"kind": "nleq_line_x", "shape": shape, "p": _p(p), "q": _p(qv),
         "a": _p(a if a is not None else 1), "c": _p(c if c is not None else 0)}
    rationale = (f"The first equation gives x = {num(x0)}, and the second then "
                 f"gives y = {num(y0)}.")
    return _text_item("nleq.line_x_system", "a line meeting a curve", difficulty,
                      seed, stem, key, pool, wrongs, rng, rationale, P)


# ====================== easy and hard: which equation has n solutions (t11, t5)

COUNT_ASKS = {
    0: "Which quadratic equation has no real solutions?",
    1: "Which quadratic equation has exactly one distinct real solution?",
    2: "Which quadratic equation has exactly two distinct real solutions?",
}

COUNT_WHY = {
    (0, 1): "took a square equal to a negative number to have one solution",
    (0, 2): "took a square equal to a negative number to have two solutions",
    (1, 0): "took a square equal to zero to have no solution",
    (1, 2): "took a square equal to zero to have two solutions",
    (2, 0): "took a square equal to a positive number to have no solution",
    (2, 1): "counted the two square roots of a positive number as one solution",
}


def which_count_vertex(rng: random.Random, seed: int, *, h=None, values=None,
                       count=None, wrongs=None, difficulty="easy") -> Item:
    """(x + h)² = k for four values of k; which one has the asked-for count?"""
    h = Q(rng.choice([i for i in range(-20, 21) if i])) if h is None else q(h)
    count = rng.choice([0, 1, 2]) if count is None else count
    if values is None:
        m = rng.randint(2, 15) * rng.choice([1, 3, 5])
        if count == 0:
            values = [-m, 0, m, 3 * m]
        elif count == 1:
            values = [0, -m, m, 3 * m]
        else:
            values = [m, 0, -m, -3 * m]
    values = [q(v) for v in values]
    left = paren(join(["x", mono(h, "")])) + sup(2)

    def n_of(v):
        return 0 if v < 0 else (1 if v == 0 else 2)

    hits = [v for v in values if n_of(v) == count]
    if len(hits) != 1 or len(set(values)) != 4:
        raise ItemError("exactly one of the four has to have the asked-for count")
    key = eq(left, num(hits[0]))
    pool = {}
    for i, v in enumerate(values):
        if v == hits[0]:
            continue
        pool[f"k{i}"] = Mis(COUNT_WHY[(n_of(v), count)], eq(left, num(v)))
    P = {"kind": "nleq_which_count_vertex", "count": count}
    rationale = (f"A square equals a negative number for no real x, equals zero "
                 f"for one x, and equals a positive number for two, so {key} is the "
                 f"one with {['no', 'exactly one', 'exactly two'][count]} "
                 f"solution{'s' if count != 1 else ''}.")
    stem = f"Each answer choice sets {left} equal to a constant. {COUNT_ASKS[count]}"
    return _text_item("nleq.which_count_vertex", "counting real solutions",
                      difficulty, seed, stem, key, pool, wrongs, rng, rationale, P)


def which_count_standard(rng: random.Random, seed: int, *, b=None, A=None,
                         count=None, wrongs=None, difficulty="hard") -> Item:
    """x² ± bx ± c = 0 and Ax² − bx ± c = 0 with b² = 4c: the discriminant decides.

    With b² = 4c the pair x² − bx + c is a perfect square (one solution), the
    two with a negative constant always cross twice, and the larger leading
    coefficient with a positive constant has no real solution at all.
    """
    b = Q(2 * rng.randint(2, 12)) if b is None else q(b)
    A = Q(rng.randint(2, 9)) if A is None else q(A)
    count = rng.choice([0, 1]) if count is None else count
    c = b * b / 4
    rows = [(Q(1), b, -c), (Q(1), -b, c), (A, -b, -c), (A, -b, c)]

    def n_of(a, bb, cc):
        dd = bb * bb - 4 * a * cc
        return 0 if dd < 0 else (1 if dd == 0 else 2)

    texts = [eq(poly((cc, bb, a)), "0") for a, bb, cc in rows]
    counts = [n_of(*r) for r in rows]
    if counts.count(count) != 1:
        raise ItemError("exactly one of the four has to have the asked-for count")
    i = counts.index(count)
    sign = {0: "negative", 1: "zero", 2: "positive"}
    many = {0: "no real solutions", 1: "exactly one real solution",
            2: "two real solutions"}
    pool = {f"r{j}": Mis(f"misread the sign of the discriminant: it is "
                         f"{sign[counts[j]]}, so this equation has {many[counts[j]]}",
                         texts[j]) for j in range(4) if j != i}
    P = {"kind": "nleq_which_count_standard", "count": count}
    rationale = (f"The discriminant of {texts[i]} is "
                 f"{num(rows[i][1] ** 2 - 4 * rows[i][0] * rows[i][2])}, so it has "
                 f"{['no real solutions', 'exactly one real solution'][count]}.")
    stem = (f"Each answer choice is an equation of the form ax² ± {num(b)}x ± "
            f"{num(c)} = 0, where a is 1 or {num(A)}. {COUNT_ASKS[count]}")
    return _text_item("nleq.which_count_standard", "counting real solutions",
                      difficulty, seed, stem, texts[i], pool, wrongs, rng,
                      rationale, P)


# ================================= easy: (v − r)(v + r) + c = c (t5.m2.7)

def difference_product(rng: random.Random, seed: int, *, r=None, c=None, ask=None,
                       fmt=None, var=None, wrongs=None, difficulty="easy") -> Item:
    """(v − r)(v + r) + c = c: the constants cancel and a product is zero."""
    r = Q(rng.randint(2, 40)) if r is None else q(r)
    c = Q(rng.choice([i for i in range(-20, 21) if i])) if c is None else q(c)
    var = var or rng.choice(VARS)
    ask = ask or rng.choice(["a_solution", "positive", "negative"])
    fmt = fmt or ("spr" if ask == "a_solution" else rng.choice(["mcq", "spr"]))
    left = join([paren(join([var, mono(-r, "")])) + paren(join([var, mono(r, "")])),
                 mono(c, "")])
    stem = displayed(eq(left, num(c)), ONE_ASKS[ask])
    key = {"a_solution": r, "positive": r, "negative": -r}[ask]
    pool = {
        "other": Mis("reported the other solution", -key),
        "square": Mis("multiplied out the brackets and reported the constant term",
                      r * r),
        "neg_square": Mis("multiplied out the brackets and reported the constant "
                          "term with its sign", -r * r),
        "constant": Mis("reported the number on the right of the equation", c),
        "shifted": Mis("moved the constant across without cancelling it and took a "
                       "square root of the rest", _shifted_root(r, c, key)),
    }
    if ask == "a_solution":
        pool["other"] = Mis("reported the other solution", None)
    P = {"kind": "nleq_difference_product", "r": _p(r), "c": _p(c), "ask": ask}
    rationale = (f"Taking {num(c)} from both sides leaves a product equal to zero, so "
                 f"{var} = {num(r)} or {var} = {num(-r)}.")
    return _named(_value_item("nleq.difference_product", "a factored equation",
                              difficulty, seed, stem, key,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt, forbid=[r, -r] if ask == "a_solution" else ()))


def _shifted_root(r, c, key):
    """√(r² − 2c), the root a student gets by moving c across with the wrong sign."""
    v = _exact_root(r * r - 2 * c)
    if v is None or v == 0:
        return None
    return v if key > 0 else -v


# ===================================== medium: c√(av) = k, value of m·v (t5.m2.18)

def radical_value(rng: random.Random, seed: int, *, c=None, a=None, k=None, m=None,
                  fmt=None, wrongs=None, difficulty="medium") -> Item:
    """If c√(ax) = k, what is m·x? Divide, square, then scale."""
    c = Q(rng.randint(2, 6)) if c is None else q(c)
    a = Q(rng.randint(2, 5)) if a is None else q(a)
    if k is None:
        k = c * rng.randint(2, 9)
    k = q(k)
    if m is None:
        m = a * rng.randint(2, 5)
    m = q(m)
    s = k / c
    if s <= 0 or s.denominator != 1 or m == 1:
        raise ItemError("the radical has to come to a whole number")
    x = s * s / a
    key = m * x
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    stem = (f"If {num(c)}{ROOT}{paren(mono(a, 'x'))} = {num(k)}, what is the value "
            f"of {mono(m, 'x')} ?")
    pool = {
        "no_divide": Mis("never divided by the coefficient of x under the radical",
                         m * s * s),
        "double_not_square": Mis("doubled the square root instead of squaring it",
                                 m * 2 * s / a),
        "no_square": Mis("never squared the value of the radical", m * s / a),
        "x_only": Mis("found x and stopped there", x),
        "half": Mis("multiplied x by half of the coefficient asked for", m * x / 2),
        "times_c": Mis(f"multiplied by {num(c)} instead of dividing by it, and "
                       "never squared", m * c * k / a if c != 1 else None),
    }
    P = {"kind": "nleq_radical_value", "c": _p(c), "a": _p(a), "k": _p(k),
         "m": _p(m)}
    rationale = (f"Dividing by {num(c)} gives {ROOT}{paren(mono(a, 'x'))} = {num(s)}; "
                 f"squaring gives {mono(a, 'x')} = {num(s * s)}, so x = {num(x)} and "
                 f"{mono(m, 'x')} = {num(key)}.")
    return _named(_value_item("nleq.radical_value", "a radical equation", difficulty,
                              seed, stem, key, _shuffled(pool, rng, wrongs), wrongs,
                              rng, rationale, P, fmt))


# ==================== hard: the k in (h ± √k)/d (t7.m2.20, t11.m1.21)

def formula_constant(rng: random.Random, seed: int, *, a=None, b=None, c=None,
                     branch=None, lead_x=None, wrongs=None,
                     difficulty="hard") -> Item:
    """One solution of ax² + bx + c = 0 is (−b ± √k)/(2a); what is k?"""
    if a is None:
        a = Q(rng.choice([1, 1, 2, 3, 4]))
        b = Q(rng.choice([i for i in range(-12, 13) if i]))
        c = Q(rng.choice([i for i in range(-12, 13) if i]))
    a, b, c = q(a), q(b), q(c)
    disc = b * b - 4 * a * c
    if disc <= 0 or _exact_root(disc) is not None:
        raise ItemError("the solutions have to carry a radical")
    branch = branch or rng.choice(["+", MINUS])
    lead_x = rng.random() < 0.5 if lead_x is None else lead_x
    form = f"({num(-b)} {branch} {ROOT}k)/{num(2 * a)}"
    shown = f"x = {form}" if lead_x else form
    stem = displayed(eq(poly((c, b, a)), "0"),
                     sent(f"One solution to the given equation can be written as "
                          f"{shown}, where k is a constant. What is the value of k?"))
    pool = [
        Mis("added 4ac where the discriminant subtracts it", b * b + 4 * a * c),
        Mis("left 4ac out of the discriminant", b * b),
        Mis("used 2ac instead of 4ac", b * b - 2 * a * c),
        Mis("took the square root of the discriminant as well",
            _exact_root(disc)),
    ]
    keyx = E(disc)
    P = {"kind": "nleq_formula_constant", "a": _p(a), "b": _p(b), "c": _p(c),
         "branch": "+" if branch == "+" else "-", "head": _p(-b), "den": _p(2 * a)}
    rationale = (f"The quadratic formula gives x = ({num(-b)} ± {ROOT}"
                 f"{paren(join([num(b * b), mono(-4 * a * c, '')]))})/{num(2 * a)}, "
                 f"so k = {num(disc)}.")
    return Item("nleq.formula_constant", "the quadratic formula", difficulty, seed,
                sent(stem), "spr", keyx, gridin(disc), sent(rationale), params=P,
                spr_mistakes=gridin_pool(keyx, pool))


# ============================== medium: a rectangle's area (t6.m2.14)

# (first mention, later mentions, unit, widths that suit the object)
RECTANGLES = [
    ("rectangle", "rectangle", "inches", range(2, 21)),
    ("rectangular rug", "rug", "feet", range(2, 9)),
    ("rectangular garden", "garden", "meters", range(3, 21)),
    ("rectangular poster", "poster", "inches", range(8, 31)),
    ("rectangular parking lot", "parking lot", "yards", range(15, 61)),
    ("rectangular window", "window", "inches", range(12, 41)),
]


def rectangle_quadratic(rng: random.Random, seed: int, *, width=None, m=None,
                        c=None, more=None, obj=None, ask=None, fmt=None,
                        wrongs=None, difficulty="medium") -> Item:
    """Area w(mw ± c) = A: a quadratic whose positive root is the width."""
    name, short, unit, widths = RECTANGLES[rng.randrange(len(RECTANGLES))
                                           if obj is None else obj]
    w = Q(rng.choice(list(widths))) if width is None else q(width)
    m = Q(rng.randint(2, 9)) if m is None else q(m)
    c = Q(rng.randint(1, 12)) if c is None else q(c)
    more = rng.random() < 0.5 if more is None else more
    length = m * w + (c if more else -c)
    if length <= w or length <= 0:
        raise ItemError("the length has to be the longer side")
    if name != "rectangle" and length > 3 * w:
        raise ItemError("a real poster, rug or lot is not that long and thin")
    area = w * length
    ask = ask or rng.choice(["width", "width", "length"])
    fmt = fmt or "spr"
    how = "more" if more else "less"
    stem = (f"A {name} has an area of {num(area)} square {unit}. The length of "
            f"the {short} is {num(c)} {_unit_for(c, unit)} {how} than {num(m)} "
            f"times the width of the {short}. What is the {ask} of the {short}, "
            f"in {unit}?")
    key = w if ask == "width" else length
    other = -area / (m * w)                  # the roots of mw² ± cw − A multiply to −A/m
    pool = {
        "other_root": Mis("kept the negative solution of the quadratic", other
                          if ask == "width" else None),
        "swap": Mis(f"gave the {'length' if ask == 'width' else 'width'} instead",
                    length if ask == "width" else w),
        "area_over_m": Mis("divided the area by the multiplier instead of solving "
                           "the quadratic", area / m),
        "sign_c": Mis(f"used {num(c)} {'less' if more else 'more'} instead of "
                      f"{num(c)} {how}", _other_width(area, m, c, not more, ask)),
        "root_area": Mis("took the square root of the area as though the rectangle "
                         "were a square", _exact_root(area)),
    }
    P = {"kind": "nleq_rectangle", "area": _p(area), "m": _p(m),
         "c": _p(c if more else -c), "ask": ask}
    rationale = (f"With width w, the length is {mono(m, 'w')} "
                 f"{'+' if more else MINUS} {num(c)}, so w({mono(m, 'w')} "
                 f"{'+' if more else MINUS} {num(c)}) = {num(area)}; its positive "
                 f"solution is w = {num(w)}, and the length is {num(length)}.")
    return _named(_value_item("nleq.rectangle_quadratic", "a quadratic in context",
                              difficulty, seed, stem, key,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt))


SINGULAR = {"inches": "inch", "feet": "foot", "meters": "meter", "yards": "yard"}


def _unit_for(n, unit: str) -> str:
    return SINGULAR.get(unit, unit) if n == 1 else unit


def _other_width(area, m, c, more, ask):
    """The positive solution with the wrong sign on c, when it is a whole number."""
    s = c if more else -c
    disc = s * s + 4 * m * area
    r = _exact_root(disc)
    if r is None:
        return None
    w = (-s + r) / (2 * m)
    if w <= 0 or w.denominator != 1:
        return None
    return w if ask == "width" else m * w + s


# ====================================== medium: |ax + b| = k (t10.m2.22)

ABS_ASKS = {
    "sum": "What is the sum of the solutions to the given equation?",
    "positive": "What is the positive solution to the given equation?",
    "negative": "What is the negative solution to the given equation?",
    "one_possible": "What is one possible solution to the given equation?",
}


def absolute_inside(rng: random.Random, seed: int, *, a=None, b=None, k=None,
                    ask=None, fmt=None, wrongs=None, difficulty="medium") -> Item:
    """|ax + b| = k: two linear equations, ax + b = k and ax + b = −k."""
    a = Q(rng.choice([i for i in range(-9, 10) if abs(i) > 1])) if a is None else q(a)
    b = Q(rng.choice([i for i in range(-30, 31) if i])) if b is None else q(b)
    k = Q(rng.randint(2, 80)) if k is None else q(k)
    if k <= 0:
        raise ItemError("an absolute value cannot equal a negative number")
    x1, x2 = (k - b) / a, (-k - b) / a
    lo, hi = min(x1, x2), max(x1, x2)
    ask = ask or rng.choice(["sum", "sum", "positive", "negative"])
    if ask in ("positive", "negative") and not lo < 0 < hi:
        raise ItemError("this draw does not have one solution of each sign")
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    inner = join([mono(a, "x"), mono(b, "")])
    stem = displayed(f"|{inner}| = {num(k)}", ABS_ASKS[ask])
    key = {"sum": lo + hi, "positive": hi, "negative": lo, "one_possible": hi}[ask]
    if ask == "sum":
        pool = {
            "one_hi": Mis("reported one solution instead of the sum", hi),
            "one_lo": Mis("reported one solution instead of the sum", lo),
            "flip_b": Mis("changed the sign of the constant instead of the sign of "
                          "the right-hand side", 2 * k / a),
            "zero_sum": Mis("assumed the two solutions are opposites, so they cancel",
                            Q(0)),
            "no_divide": Mis("never divided by the coefficient of x", -2 * b),
        }
    else:
        other = lo if key == hi else hi
        pool = {
            "other": Mis("reported the other solution", other),
            "flip_b": Mis("changed the sign of the constant instead of the sign of "
                          "the right-hand side", (k + b) / a if ask != "sum" else None),
            "no_divide": Mis("never divided by the coefficient of x",
                             key * a),
            "sign_a": Mis("divided by the coefficient of x without its sign", -key),
        }
    P = {"kind": "nleq_absolute_inside", "a": _p(a), "b": _p(b), "k": _p(k),
         "ask": ask}
    rationale = (f"{inner} = {num(k)} gives x = {num(x1)}, and {inner} = {num(-k)} "
                 f"gives x = {num(x2)}" + (f"; their sum is {num(lo + hi)}."
                                            if ask == "sum" else "."))
    return _named(_value_item("nleq.absolute_inside", "an absolute-value equation",
                              difficulty, seed, stem, key,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt))


# =========================== hard: real roots of a product (t11.m2.24)

WORDS = {0: "Zero", 1: "Exactly one", 2: "Exactly two", 3: "Exactly three",
         4: "Exactly four", 5: "Exactly five", 6: "Exactly six",
         7: "Exactly seven", 8: "Exactly eight", 9: "Exactly nine",
         10: "Exactly ten"}

# (printed body, real roots, degree) for each factor shape
def _factor(kind, v):
    v = q(v)
    if kind == "cube_plus":
        return join([f"x{sup(3)}", num(v ** 3)]), [-v], 3
    if kind == "cube_minus":
        return join([f"x{sup(3)}", MINUS + num(v ** 3)]), [v], 3
    if kind == "quartic_minus":
        return join([f"x{sup(4)}", MINUS + num(v ** 4)]), [v, -v], 4
    if kind == "square_minus":
        return join([f"x{sup(2)}", MINUS + num(v ** 2)]), [v, -v], 2
    if kind == "square_plus":
        return join([f"x{sup(2)}", num(v ** 2)]), [], 2
    if kind == "quartic_plus":
        return join([f"x{sup(4)}", num(v ** 4)]), [], 4
    raise ItemError(f"unknown factor {kind!r}")


def count_product_roots(rng: random.Random, seed: int, *, lead=None, first=None,
                        second=None, wrongs=None, difficulty="hard") -> Item:
    """lead·(first)(second) = 0: count the distinct real roots of each factor."""
    lead = Q(rng.randint(2, 60)) if lead is None else q(lead)
    if first is None:
        first = (rng.choice(["cube_plus", "cube_minus"]), rng.randint(2, 5))
        second = (rng.choice(["quartic_minus", "square_minus", "quartic_plus",
                              "square_plus"]), rng.randint(2, 5))
    t1, r1, d1 = _factor(*first)
    t2, r2, d2 = _factor(*second)
    roots = sorted(set(r1) | set(r2))
    n = len(roots)
    if lead == 0:
        raise ItemError("the constant factor cannot be zero")
    stem = displayed(f"{num(lead)}{paren(t1)}{paren(t2)} = 0",
                     "How many distinct real solutions does the given equation have?")
    key = WORDS[n]
    pool = {
        "degree": Mis("counted the degree of the product as the number of real "
                      "solutions", WORDS.get(d1 + d2)),
        "all_second": Mis("counted every root of the second factor as real",
                          WORDS.get(len(set(r1)) + d2) if d2 != len(r2) else None),
        "all_first": Mis("counted every root of the first factor as real",
                         WORDS.get(d1 + len(set(r2))) if d1 != len(r1) else None),
        "second_only": Mis("solved only the second factor",
                           WORDS.get(len(r2)) if r1 else None),
        "first_only": Mis("solved only the first factor",
                          WORDS.get(len(r1)) if r2 else None),
        "lead_too": Mis("counted the constant factor as a solution as well",
                        WORDS.get(n + 1)),
    }
    pool = {k: (m if m.value != key else Mis(m.reason, None)) for k, m in pool.items()}
    P = {"kind": "nleq_count_product", "lead": _p(lead), "first": [first[0],
         _p(first[1])], "second": [second[0], _p(second[1])]}
    rationale = (f"The constant is never zero; {t1} = 0 has the real solution"
                 f"{'s' if len(r1) != 1 else ''} "
                 f"{', '.join(num(v) for v in r1) or 'none'}, and {t2} = 0 has "
                 f"{', '.join(num(v) for v in r2) or 'none'}, so there are {n} in all.")
    return _text_item("nleq.count_product_roots", "counting real solutions",
                      difficulty, seed, stem, key, pool, wrongs, rng, rationale, P)


# ============================ medium: a formula with a radical (t4.m1.19)

LETTER_SETS = [("w", "x", "y"), ("a", "b", "c"), ("m", "n", "p"), ("r", "s", "t"),
               ("h", "j", "k"), ("u", "v", "z")]


def isolate_radical(rng: random.Random, seed: int, *, p=None, qd=None, c=None,
                    d=None, letters=None, wrongs=None, difficulty="medium") -> Item:
    """px/(qy) = c√(w + d), solved for w: divide by c, square, subtract d."""
    letters = letters or LETTER_SETS[rng.randrange(len(LETTER_SETS))]
    t, u, v = letters
    if p is None:
        c = rng.randint(2, 5)
        s = rng.choice([1, 1, 2, 3])
        qd = rng.randint(2, 9)
        p = c * s * qd
        d = rng.randint(2, 40)
    p, qd, c, d = q(p), q(qd), q(c), q(d)
    s = p / (qd * c)
    if s.denominator != 1:
        raise ItemError("the coefficients do not cancel to a whole number")
    left = f"{mono(p, u)}/{paren(mono(qd, v))}"
    equation = eq(left, f"{num(c)}{ROOT}{paren(join([t, mono(d, '')]))}")
    stem = displayed(equation, sent(
        f"The given equation relates the distinct positive real numbers "
        f"{_listed([t, u, v])}. Which equation correctly expresses {t} in terms of "
        f"{u} and {v} ?"))
    ratio = f"{mono(s, u)}/{v}"
    raw = f"{mono(c * p, u)}/{paren(mono(c * qd, v))}"
    tail = mono(-d, "")

    def opt(body):
        return eq(t, join([body, tail]))

    key = opt(f"{paren(ratio)}{sup(2)}")
    pool = {
        "root_not_square": Mis("took a square root instead of squaring",
                               opt(f"{ROOT}{paren(ratio)}")),
        "times_c_root": Mis(f"multiplied the top and the bottom of the fraction by "
                            f"{num(c)} instead of dividing both sides by {num(c)}, "
                            "and took a square root instead of squaring",
                            opt(f"{ROOT}{paren(raw)}")),
        "times_c": Mis(f"multiplied the top and the bottom of the fraction by "
                       f"{num(c)} instead of dividing both sides by {num(c)}, then "
                       "squared", opt(f"{paren(raw)}{sup(2)}")),
        "no_divide": Mis(f"dropped the {num(c)} in front of the radical, then "
                         "squared both sides",
                         opt(f"{paren(mono(p, u) + '/' + paren(mono(qd, v)))}"
                             f"{sup(2)}")),
        "sign_d": Mis("added the constant instead of subtracting it",
                      eq(t, join([f"{paren(ratio)}{sup(2)}", mono(d, "")]))),
    }
    P = {"kind": "nleq_isolate_radical", "p": _p(p), "q": _p(qd), "c": _p(c),
         "d": _p(d), "letters": list(letters)}
    rationale = (f"Dividing both sides by {num(c)} gives {ratio} = {ROOT}"
                 f"{paren(join([t, mono(d, '')]))}; squaring and subtracting "
                 f"{num(d)} gives {key}.")
    item = _text_item("nleq.isolate_radical", "rearranging a formula", difficulty,
                      seed, stem, key, pool, wrongs, rng, rationale, P,
                      variables=(t, u, v), check=True)
    # (cp)/(c·q) is p/q again, so "times_c" and "no_divide" print one value in
    # two forms; a free draw never offers both
    if wrongs is None and {pool["times_c"].reason, pool["no_divide"].reason} <= set(
            item.reasons):
        raise ItemError("two options would be the same expression")
    return item


# ======================== easy: a grouped denominator as a whole (t8.m1.17)

def isolate_group(rng: random.Random, seed: int, *, letters=None, a=None, b=None,
                  frame=None, wrongs=None, difficulty="easy") -> Item:
    """p = k/(aj + b): the whole denominator, not j, is asked for."""
    letters = letters or LETTER_SETS[rng.randrange(len(LETTER_SETS))]
    left, top, inner = letters[1], letters[2], letters[0]
    a = Q(rng.randint(2, 9)) if a is None else q(a)
    b = Q(rng.choice([i for i in range(-15, 16) if i])) if b is None else q(b)
    group = join([mono(a, inner), mono(b, "")])
    equation = eq(left, f"{top}/{paren(group)}")
    frame = frame or rng.choice(["relates_distinct", "relates_positive"])
    ask = LITERAL_FRAMES[frame].format(vars=_listed([left, top, inner]), t=group,
                                       rest=f"{left} and {top}")
    stem = displayed(equation, ask)
    key = eq(group, f"{top}/{left}")
    pool = {
        "product": Mis("multiplied instead of dividing", eq(group, top + left)),
        "difference": Mis("subtracted instead of dividing",
                          eq(group, join([top, MINUS + left]))),
        "upside_down": Mis("turned the fraction upside down",
                           eq(group, f"{left}/{top}")),
        "sum": Mis("added instead of dividing", eq(group, join([top, left]))),
    }
    P = {"kind": "nleq_isolate_group", "letters": list(letters), "a": _p(a),
         "b": _p(b)}
    rationale = (f"Multiplying both sides by {group} and dividing by {left} gives "
                 f"{key}.")
    return _text_item("nleq.isolate_group", "rearranging a formula", difficulty,
                      seed, stem, key, pool, wrongs, rng, rationale, P)


# ===================== medium: a letter times a bracket (t6.m1.17)

def isolate_letter_bracket(rng: random.Random, seed: int, *, letters=None, c=None,
                           shape=None, frame=None, wrongs=None,
                           difficulty="medium") -> Item:
    """L = M(c − T), L = M(T − c) or L = M(T + c), solved for T."""
    letters = letters or rng.choice([("P", "N", "C"), ("A", "B", "D"),
                                     ("R", "S", "T"), ("V", "K", "H"),
                                     ("m", "n", "p"), ("q", "r", "s")])
    L, M, T = letters
    c = Q(rng.randint(2, 60)) if c is None else q(c)
    shape = shape or rng.choice(["c_minus", "c_minus", "minus_c", "plus_c"])
    inner = {"c_minus": join([num(c), MINUS + T]), "minus_c": join([T, MINUS + num(c)]),
             "plus_c": join([T, num(c)])}[shape]
    equation = eq(L, f"{M}{paren(inner)}")
    frame = frame or rng.choice(["relates_positive", "gives", "relates_plain"])
    stem = displayed(equation, LITERAL_FRAMES[frame].format(
        vars=_listed([L, M, T]), t=T, rest=f"{L} and {M}"))
    ratio = f"{L}/{M}"
    if shape == "c_minus":
        key = eq(T, join([num(c), MINUS + ratio]))
        pool = {
            "over_all_plus": Mis("divided the whole sum by the letter in front, as "
                                 "though the equation were L = MT − c",
                                 eq(T, f"({num(c)} + {L})/{M}")),
            "over_all": Mis("divided the whole difference by the letter in front "
                            "instead of only the left-hand side",
                            eq(T, f"({num(c)} {MINUS} {L})/{M}")),
            "sign": Mis("moved the quotient across without changing its sign",
                        eq(T, join([num(c), ratio]))),
            "product": Mis("multiplied by the letter in front instead of dividing",
                           eq(T, join([num(c), MINUS + L + M]))),
        }
    else:
        sign = MINUS if shape == "plus_c" else "+"
        key = eq(T, f"{ratio} {sign} {num(c)}")
        flip = "+" if sign == MINUS else MINUS
        pool = {
            "sign": Mis("moved the constant across without changing its sign",
                        eq(T, f"{ratio} {flip} {num(c)}")),
            "over_all": Mis("divided the constant by the letter in front as well",
                            eq(T, f"({L} {sign} {num(c)})/{M}")),
            "over_all_sign": Mis("divided the constant by the letter in front and "
                                 "kept its sign",
                                 eq(T, f"({L} {flip} {num(c)})/{M}")),
            "product": Mis("multiplied by the letter in front instead of dividing",
                           eq(T, f"{L}{M} {sign} {num(c)}")),
        }
    P = {"kind": "nleq_isolate_letter_bracket", "letters": list(letters),
         "c": _p(c), "shape": shape}
    rationale = (f"Dividing both sides of {equation} by {M} gives {ratio} = {inner}, "
                 f"and isolating {T} gives {key}.")
    return _text_item("nleq.isolate_letter_bracket", "rearranging a formula",
                      difficulty, seed, stem, key, pool, wrongs, rng, rationale, P,
                      variables=(L, M, T), check=True)


# ============================ medium: two reciprocals combined (t7.m1.19)

def isolate_reciprocals(rng: random.Random, seed: int, *, A=None, B=None,
                        letters=None, wrongs=None, difficulty="medium") -> Item:
    """A/n − B/t = −B/w: combine B/t − B/w, then take a reciprocal."""
    letters = letters or rng.choice([("n", "t", "w"), ("a", "b", "c"),
                                     ("p", "r", "s"), ("x", "y", "z")])
    n, t, w = letters
    B = Q(rng.randint(2, 9)) if B is None else q(B)
    A = (B * rng.randint(2, 9)) if A is None else q(A)
    s = A / B
    if s.denominator != 1:
        raise ItemError("keep the coefficient a whole number")
    equation = eq(f"{num(A)}/{n} {MINUS} {num(B)}/{t}", f"{MINUS}{num(B)}/{w}")
    stem = displayed(equation, sent(
        f"The given equation relates the variables {_listed([n, t, w])}, where "
        f"{n} > 0, {t} > 0, and {w} > {t}. Which expression is equivalent to {n} ?"))
    head = num(s) if s != 1 else ""
    key = f"{head}{t}{w}/({w} {MINUS} {t})"
    pool = {
        "reciprocal": Mis(f"found 1/{n} and stopped before taking the reciprocal",
                          f"({w} {MINUS} {t})/({head}{t}{w})"),
        "product": Mis(f"multiplied {num(A)} by the other two denominators, {t} "
                       f"and {w}, and dropped the {num(B)}s instead of combining the "
                       "fractions", f"{num(A)}{t}{w}"),
        "difference": Mis("subtracted the denominators instead of combining the "
                          "fractions", f"{num(s)}({t} {MINUS} {w})"),
        "sign": Mis("subtracted the two fractions in the wrong order",
                    f"{head}{t}{w}/({t} {MINUS} {w})"),
    }
    P = {"kind": "nleq_isolate_reciprocals", "A": _p(A), "B": _p(B),
         "letters": list(letters)}
    rationale = (f"Adding {num(B)}/{t} to both sides gives {num(A)}/{n} = "
                 f"{num(B)}({w} {MINUS} {t})/({t}{w}); taking reciprocals gives "
                 f"{n} = {key}.")
    return _text_item("nleq.isolate_reciprocals", "rearranging a formula",
                      difficulty, seed, stem, key, pool, wrongs, rng, rationale, P)


# ============================ easy: y − c = px, solved for y (t9.m1.10)

def isolate_offset(rng: random.Random, seed: int, *, letters=None, c=None,
                   sign=None, frame=None, wrongs=None, difficulty="easy") -> Item:
    """y − c = px (or y + c = px): move one constant across."""
    letters = letters or rng.choice([("y", "p", "x"), ("m", "k", "n"),
                                     ("r", "s", "t"), ("h", "a", "b"),
                                     ("v", "c", "d"), ("q", "u", "w")])
    t, a, b = letters
    c = Q(rng.randint(2, 99)) if c is None else q(c)
    sign = sign or rng.choice([-1, -1, 1])
    equation = eq(join([t, mono(sign * c, "")]), a + b)
    frame = frame or rng.choice(["relates_positive", "relates_plain"])
    stem = displayed(equation, LITERAL_FRAMES[frame].format(
        vars=_listed([a, b, t]), t=t, rest=f"{a} and {b}"))
    move = -sign * c
    key = eq(t, join([a + b, mono(move, "")]))
    undo = "adding" if sign < 0 else "subtracting"
    pool = {
        "constant_on_x": Mis(f"swapped {num(c)} and {a}, writing {num(c)}{b} + {a}"
                             if sign < 0 else
                             f"swapped {num(c)} and {a}, and added {a} instead of "
                             "subtracting it", eq(t, join([mono(c, b), a]))),
        "product": Mis(f"multiplied by {num(c)} instead of {undo} it",
                       eq(t, f"{num(c)}{a}{b}")),
        "quotient": Mis(f"divided by {num(c)} instead of {undo} it",
                        eq(t, f"{a}{b}/{num(c)}")),
        "sign": Mis("moved the constant across without changing its sign",
                    eq(t, join([a + b, mono(-move, "")]))),
    }
    P = {"kind": "nleq_isolate_offset", "letters": list(letters), "c": _p(c),
         "sign": int(sign)}
    rationale = (f"{'Adding' if sign < 0 else 'Subtracting'} {num(c)} on both sides "
                 f"gives {key}.")
    return _text_item("nleq.isolate_offset", "rearranging a formula", difficulty,
                      seed, stem, key, pool, wrongs, rng, rationale, P,
                      variables=(t, a, b), check=True)


# ================= hard: the extreme integer constant (t4.m2.21, t9.m2.27, t7.m2.27)

def extreme_integer_constant(rng: random.Random, seed: int, *, shape=None, a=None,
                             b=None, c=None, height=None,
                             difficulty="hard") -> Item:
    """The greatest or least integer constant that leaves no real solution.

    `middle`: ax² + bx + c = 0 with b a positive integer (a·c > 0), greatest b.
    `lead`: x(kx − b) = −c, k an integer, least k.
    `system`: y = height and y = x² + bx + k, k a positive integer, least k.
    """
    shape = shape or rng.choice(["middle", "lead", "system"])
    if shape == "middle":
        a = Q(rng.choice([-1, -1, 1, 2, -2])) if a is None else q(a)
        c = Q(rng.randint(5, 900)) * (1 if a > 0 else -1) if c is None else q(c)
        if a * c <= 0:
            raise ItemError("b² < 4ac needs a and c of the same sign")
        bound = 4 * a * c                      # b² has to stay below this
        r = math.isqrt(int(bound))
        key = Q(r - 1 if r * r == bound else r)
        if key < 1:
            raise ItemError("no positive integer b works")
        equation = eq(join([mono(a, "x", 2), "bx", mono(c, "")]), "0")
        stem = displayed(equation, sent(
            "In the given equation, b is a positive integer. The equation has no "
            "real solution. What is the greatest possible value of b ?"))
        pool = [Mis("took the boundary, where the equation has exactly one "
                    "solution", _exact_root(bound)),
                Mis("left the factor of four out of the discriminant",
                    _below(a * c)),
                Mis("gave the least positive integer instead of the greatest",
                    Q(1) if key != 1 else None)]
        P = {"kind": "nleq_extreme_constant", "shape": shape, "a": _p(a),
             "c": _p(c)}
        why = f"b² < {num(bound)}"
    elif shape == "lead":
        b = Q(rng.randint(2, 30) * 2) if b is None else q(b)
        c = Q(rng.randint(2, 30)) if c is None else q(c)
        bound = b * b / (4 * c)                # k has to stay above this
        key = Q(math.floor(bound) + 1)
        equation = eq(f"x(kx {MINUS} {num(b)})", f"{MINUS}{num(c)}")
        stem = displayed(equation, sent(
            "In the given equation, k is an integer constant. If the equation has no "
            "real solution, what is the least possible value of k ?"))
        pool = [Mis("took the boundary, where the equation has exactly one "
                    "solution", bound if bound.denominator == 1 else None),
                Mis("left the factor of four out of the discriminant",
                    Q(math.floor(b * b / c) + 1)),
                Mis("used the wrong sign for the constant, which bounds k the other "
                    "way", Q(math.ceil(-bound) - 1))]
        P = {"kind": "nleq_extreme_constant", "shape": shape, "b": _p(b),
             "c": _p(c)}
        why = f"{num(b * b)} − {num(4 * c)}k < 0"
    elif shape == "system":
        b = Q(rng.choice([i for i in range(-12, 13) if i and i % 2 == 0]))\
            if b is None else q(b)
        height = (Q(rng.randint(-9, 9)) + Q(rng.choice([0, 1]), 2))\
            if height is None else q(height)
        bound = b * b / 4 + height             # k has to stay above this
        key = Q(math.floor(bound) + 1)
        if key < 1:
            raise ItemError("the least positive integer would not be the boundary's")
        equation = eq("y", join([f"x{sup(2)}", mono(b, "x"), "k"]))
        stem = displayed(eq("y", dec(height)), equation, sent(
            "In the given system of equations, k is a positive integer constant. The "
            "system has no real solutions. What is the least possible value of k ?"))
        pool = [Mis("left the line's height out when moving everything to one side",
                    Q(math.floor(b * b / 4) + 1)),
                Mis("moved the line's height across with the wrong sign",
                    Q(math.floor(b * b / 4 - height) + 1)),
                Mis("took the boundary itself", bound if bound.denominator == 1
                    else None)]
        P = {"kind": "nleq_extreme_constant", "shape": shape, "b": _p(b),
             "height": _p(height)}
        why = f"k > {dec(bound)}"
    else:
        raise ItemError(f"unknown shape {shape!r}")
    if not griddable(key):
        raise ItemError("the answer could not be entered in the grid")
    keyx = E(key)
    rationale = (f"No real solution means a negative discriminant, which here is "
                 f"{why}, so the answer is {num(key)}.")
    return Item("nleq.extreme_integer_constant", "a condition on the discriminant",
                difficulty, seed, sent(stem), "spr", keyx, gridin(key),
                sent(rationale), params=P, spr_mistakes=gridin_pool(keyx, pool))


def _below(v):
    """The greatest integer whose square stays below v, when v is a square."""
    r = _exact_root(v)
    return None if r is None or r.denominator != 1 else r - 1


# ================================= hard: y = c touches a parabola (t8.m1.25)

def horizontal_tangent(rng: random.Random, seed: int, *, a=None, b=None, d=None,
                       fmt=None, wrongs=None, difficulty="hard") -> Item:
    """y = ax² + bx + d meets y = c once only at the vertex: c = d − b²/(4a)."""
    a = Q(rng.choice([-1, -1, 1, 1, 2, -2])) if a is None else q(a)
    b = Q(rng.choice([i for i in range(-15, 16) if i])) if b is None else q(b)
    d = Q(rng.randint(-120, 120)) if d is None else q(d)
    if a == 0:
        raise ItemError("not a parabola")
    key = d - b * b / (4 * a)
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    stem = (f"In the xy-plane, the graph of the equation y = {poly((d, b, a))} "
            f"intersects the line y = c at exactly one point. What is the value of c?")
    pool = {
        "sign": Mis("added b²/(4a) to the constant term instead of subtracting it",
                    d + b * b / (4 * a)),
        "constant": Mis("used the constant term, where the graph crosses the y-axis",
                        d),
        "vertex_x": Mis("found the x-coordinate of the vertex with the wrong sign "
                        "instead of the y-coordinate", b / (2 * a)),
        "no_four": Mis("left the factor of four out", d - b * b / a),
        "x_vertex": Mis("reported the x-coordinate of the vertex instead of its "
                        "y-coordinate", -b / (2 * a)),
    }
    P = {"kind": "nleq_horizontal_tangent", "a": _p(a), "b": _p(b), "d": _p(d)}
    rationale = (f"A horizontal line meets a parabola once only at its vertex, whose "
                 f"x-coordinate is {num(-b / (2 * a))} and whose y-coordinate is "
                 f"{num(key)}.")
    return _named(_value_item("nleq.horizontal_tangent", "a line touching a parabola",
                              difficulty, seed, stem, key,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt))


# =============================== hard: √((x − h)²) = √(ax + b) (t9.m1.21)

def abs_radical(rng: random.Random, seed: int, *, h=None, a=None, b=None, ask=None,
                wrongs=None, difficulty="hard") -> Item:
    """√((x − h)²) = √(ax + b): square both sides; both roots survive."""
    if h is None:
        r1, r2 = sorted(rng.sample([i for i in range(-9, 16) if i], 2))
        h = Q(rng.randint(-6, 6))
        a = r1 + r2 - 2 * h
        b = h * h - r1 * r2
    h, a, b = q(h), q(a), q(b)
    if a <= 0:
        raise ItemError("keep the second radical's x-term positive, as the test does")
    # (x − h)² = ax + b  ->  x² − (2h + a)x + h² − b = 0
    dd = (2 * h + a) ** 2 - 4 * (h * h - b)
    root = _exact_root(dd)
    if root is None or root == 0:
        raise ItemError("the solutions have to be two printable numbers")
    lo, hi = ((2 * h + a) - root) / 2, ((2 * h + a) + root) / 2
    for v in (lo, hi):
        # a solution where the radicand is zero sits on the edge of the domain;
        # keep both strictly inside it
        if a * v + b <= 0 or v.denominator != 1:
            raise ItemError("both solutions have to be whole and valid")
    ask = ask or rng.choice(["smallest", "largest"])
    inner = (f"x{sup(2)}" if h == 0 else paren(join(["x", mono(-h, "")])) + sup(2))
    stem = displayed(eq(f"{ROOT}{paren(inner)}",
                        f"{ROOT}{paren(join([mono(a, 'x'), mono(b, '')]))}"),
                     f"What is the {ask} solution to the given equation?")
    key = lo if ask == "smallest" else hi
    pool = [Mis(f"reported the {'largest' if ask == 'smallest' else 'smallest'} "
                f"solution", hi if ask == "smallest" else lo),
            Mis("added the two solutions instead of choosing one", lo + hi),
            Mis("reported the number inside the squared bracket", h),
            Mis("multiplied the two solutions instead of choosing one", lo * hi)]
    keyx = E(key)
    P = {"kind": "nleq_abs_radical", "h": _p(h), "a": _p(a), "b": _p(b), "ask": ask}
    rationale = (f"Squaring both sides gives {poly((h * h - b, -(2 * h + a), 1))} = 0, "
                 f"whose solutions {num(lo)} and {num(hi)} both satisfy the printed "
                 f"equation, so the {ask} is {num(key)}.")
    return Item("nleq.abs_radical", "a radical equation", difficulty, seed,
                sent(stem), "spr", keyx, gridin(key), sent(rationale), params=P,
                spr_mistakes=gridin_pool(keyx, pool))


# ============================== hard: which of I, II, III (t8.m1.24)

ROMAN = ["I", "II", "III"]
COMBOS = ["I and II only", "I and III only", "II and III only", "I, II, and III"]


def _candidate(kind, r):
    return {"a": "a", "a_plus": "a + 1", "a_minus": "a − 1", "r": num(r),
            "r_plus": num(r + 1), "neg_r": num(-r)}[kind]


def solutions_roman(rng: random.Random, seed: int, *, r=None, candidates=None,
                    wrongs=None, difficulty="hard") -> Item:
    """x − r = (x − a)(x − r): the solutions are r and a + 1, never a."""
    r = Q(rng.randint(2, 60)) if r is None else q(r)
    if candidates is None:
        good = ["a_plus", "r"]
        bad = rng.choice(["a", "a", "a_minus", "r_plus", "neg_r"])
        candidates = [bad] + good if rng.random() < 0.6 else good + [bad]
        if rng.random() < 0.3:
            candidates = ["a", "a_plus", "r"]
    correct = {i for i, kd in enumerate(candidates) if kd in ("a_plus", "r")}
    key_set = " and ".join(ROMAN[i] for i in sorted(correct))
    key = {"I and II": "I and II only", "I and III": "I and III only",
           "II and III": "II and III only", "I and II and III": "I, II, and III"
           }.get(key_set)
    if key is None:
        raise ItemError("the true set is not one of the four printed combinations")
    lines = [f"{ROMAN[i]}. {_candidate(kd, r)}" for i, kd in enumerate(candidates)]
    stem = displayed(eq(join(["x", mono(-r, "")]),
                        paren(join(["x", MINUS + "a"])) + paren(join(["x",
                                                                      mono(-r, "")]))),
                     sent(f"Which of the following are solutions to the given "
                          f"equation, where a is a constant and a > {num(r + 1)} ?"),
                     *lines)
    reasons = {}
    for combo in COMBOS:
        if combo == key:
            continue
        chosen = {i for i in range(3) if _in_combo(ROMAN[i], combo)}
        reasons[combo] = Mis(_roman_why(candidates, chosen, correct, r), combo)
    P = {"kind": "nleq_solutions_roman", "r": _p(r), "candidates": list(candidates)}
    rationale = (f"Moving x − {num(r)} across and factoring gives (x − {num(r)})"
                 f"(x − (a + 1)) = 0, so the solutions are {num(r)} and a + 1.")
    ch, why_list, letter = text_choices(key, list(reasons.values()), rng, check=False)
    # the four combinations are printed in their own fixed order, as the source does
    order = [c for c in COMBOS if c in ch]
    why_map = dict(zip(ch, why_list))
    ch = order
    why_list = [why_map[c] for c in ch]
    letter = "ABCD"[ch.index(key)]
    return Item("nleq.solutions_roman", "solutions of a factored equation",
                difficulty, seed, sent(stem), "mcq", E(1), letter, sent(rationale),
                ch, why_list, list(ch), params=dict(P, options=list(ch)))


def _roman_why(candidates, chosen, correct, r) -> str:
    """Every slip a wrong combination makes, from the values it lets in and the
    solutions it leaves out, so the name gives exactly that combination."""
    R = num(r)
    kinds_in = [candidates[i] for i in sorted(chosen - correct)]
    kinds_out = [candidates[i] for i in sorted(correct - chosen)]
    if kinds_in == ["a"] and kinds_out == ["a_plus"]:
        return (f"read the solutions a and {R} off the brackets (x − a)(x − {R}), "
                f"ignoring the x − {R} on the left")
    parts = []
    for kd in kinds_out:
        parts.append(f"divided both sides by x − {R} and lost the solution x = {R}"
                     if kd == "r" else
                     f"stopped at x = {R}, which makes both sides zero, and missed "
                     f"a + 1")
    for kd in kinds_in:
        parts.append({
            "a": "took a as a solution from the bracket (x − a)",
            "a_minus": "counted a − 1, which does not satisfy the equation",
            "r_plus": f"counted {num(r + 1)}, which does not satisfy the equation",
            "neg_r": f"counted {MINUS}{R}, the solution {R} with its sign changed",
        }[kd])
    return ", and also ".join(parts)


def _in_combo(numeral: str, combo: str) -> bool:
    words = combo.replace(",", "").split()
    return numeral in words


# ============================= hard: radicals over radicals (t8.m2.26)

def radical_symbolic(rng: random.Random, seed: int, *, k=None, sign=None,
                     wrongs=None, difficulty="hard") -> Item:
    """x²/√(x² − c²) = c²/√(x² − c²) + k leaves √(x² − c²) = k."""
    k = Q(rng.randint(2, 99)) if k is None else q(k)
    sign = sign or rng.choice([-1, -1, 1])
    root = f"{ROOT}(x{sup(2)} {MINUS} c{sup(2)})"
    stem = displayed(eq(f"x{sup(2)}/{root}", f"c{sup(2)}/{root} + {num(k)}"),
                     sent("In the given equation, c is a positive constant. Which of "
                          "the following is one of the solutions to the given "
                          "equation?"))
    s = MINUS if sign < 0 else ""
    kk = f"{num(k)}{sup(2)}"
    key = f"{s}{ROOT}(c{sup(2)} + {kk})"
    pool = {
        "c_only": Mis("cancelled the two fractions and kept only c", f"{s}c"),
        "no_root": Mis("never took the square root",
                       f"c{sup(2)} + {kk}" if sign > 0
                       else f"{MINUS}c{sup(2)} {MINUS} {kk}"),
        "difference": Mis("subtracted c² instead of adding it",
                          f"{s}{ROOT}({kk} {MINUS} c{sup(2)})"),
        "plus_k": Mis("added the constant to c instead of combining squares",
                      f"{MINUS}(c + {num(k)})" if sign < 0 else f"c + {num(k)}"),
    }
    P = {"kind": "nleq_radical_symbolic", "k": _p(k), "sign": int(sign)}
    rationale = (f"Subtracting the second fraction gives (x² − c²)/{root} = "
                 f"{num(k)}, that is {root} = {num(k)}, so x² = c² + {kk} and "
                 f"x = ±{ROOT}(c² + {kk}).")
    return _text_item("nleq.radical_symbolic", "a radical equation", difficulty,
                      seed, stem, key, pool, wrongs, rng, rationale, P)


# ===================== medium: a crossing between gridlines (t7.m1.11)

# OFF_GRID_FRAME is t7.m1.11 word for word, kept for that reproduction
# (`frame="official"`). A random draw is worded by the bank instead: the drill
# (P13) skips any practice item whose stem is an official one, so a free draw
# printed with CB's wording would never be served.
OFF_GRID_FRAME = ("The graph of a system of an absolute value function and a linear "
                  "function is shown. What is the solution (x, y) to this system of "
                  "two equations?")
OFF_GRID_BANK_FRAMES = [
    "In the xy-plane shown, a line crosses the graph of an absolute value "
    "function at one point. Which ordered pair (x, y) satisfies both equations?",
    "The graphs of a linear function and an absolute value function intersect "
    "in the xy-plane, as shown. What are the coordinates of the intersection "
    "point?",
]

def graph_off_grid(rng: random.Random, seed: int, *, a=1, h=None, k=None, m=None,
                   b=None, window=None, step=1, wrongs=None, frame=None,
                   difficulty="medium") -> Item:
    """A V and a line that cross between gridlines; the options narrow it down."""
    h = Q(rng.randint(-5, 3)) if h is None else q(h)
    k = Q(rng.randint(1, 5)) if k is None else q(k)
    a = q(a)
    m = Q(rng.choice([-3, -2, 2, 3, 1, -1])) if m is None else q(m)
    b = Q(rng.randint(-2, 9)) if b is None else q(b)
    if _crossings("absolute", a, h, k, m, b) != 1:
        raise ItemError("the line does not meet the V exactly once")
    x0 = None
    for branch in (1, -1):
        slope = branch * a - m
        const = k - branch * a * h - b
        if slope:
            x = -const / slope
            if (branch == 1 and x >= h) or (branch == -1 and x <= h):
                x0 = x
    y0 = m * x0 + b
    if x0.denominator == 1 or y0.denominator == 1:
        raise ItemError("this draw crosses on a gridline; the grid template covers it")
    if x0.denominator != 2 or y0.denominator != 2:
        raise ItemError("keep the crossing on a half-gridline, as the test does")
    lo = int(min(0, x0, h)) - 3
    hi = int(max(0, x0, h)) + 3
    ylo = int(min(0, y0, k)) - 1
    yhi = int(max(0, y0, k, b)) + 2
    xmin, xmax, ymin, ymax = window or (lo, hi, ylo, yhi)
    if not (xmin < x0 < xmax and ymin < y0 < ymax and ymin <= b <= ymax):
        raise ItemError("the crossing is not inside the drawn window")
    fig = plane(xmin, xmax, ymin, ymax, curves=[_curve("absolute", a, h, k)],
                segments=[_line_ends(m, b, xmin, xmax, ymin, ymax)],
                points=[(x0, y0)], step=step)
    key = point(x0, y0)
    pool = {
        "y_intercept": Mis("named where the line crosses the y-axis",
                           point(0, b) if x0 != 0 else None),
        "vertex": Mis("named the corner of the V rather than where the line crosses "
                      "it", point(h, k)),
        "x_sign": Mis("read the x-coordinate on the wrong side of the axis",
                      point(-x0, y0)),
        "swap": Mis("wrote the two coordinates the wrong way round", point(y0, x0)),
        "rounded": Mis("rounded the crossing to the nearest gridline",
                       point(round(x0 - Q(1, 1000)), round(y0 - Q(1, 1000)))),
    }
    P = {"kind": "nleq_graph_off_grid", "a": _p(a), "h": _p(h), "k": _p(k),
         "m": _p(m), "b": _p(b)}
    rationale = (f"The V is y = |x {MINUS if h > 0 else '+'} {num(abs(h))}| + "
                 f"{num(k)} and the line is y = {join([mono(m, 'x'), mono(b, '')])}; "
                 f"they cross at {key}, between the gridlines.")
    ch, why, letter = text_choices(key, pick(_shuffled(pool, rng, wrongs), wrongs),
                                   rng, check=False)
    if wrongs is None:
        looks = [_look(c) for c in ch]
        if looks.count(looks["ABCD".index(letter)]) == 1:
            raise ItemError("the key would be the only fractional point")
    if frame not in (None, "official"):
        raise ItemError(f"unknown frame {frame!r}")
    # the wording is drawn last, so the figure and options stay as they were
    stem = sent(OFF_GRID_FRAME if frame else rng.choice(OFF_GRID_BANK_FRAMES))
    return Item("nleq.graph_off_grid", "reading a system off a graph", difficulty,
                seed, stem, "mcq", E(1), letter, rationale, ch, why, list(ch),
                figure=fig, params=dict(P, options=list(ch)))


# ================================ easy: three brackets, one positive (t6.m2.12)

def factored_three(rng: random.Random, seed: int, *, roots=None, ask=None, fmt=None,
                   wrongs=None, difficulty="easy") -> Item:
    """(x − r)(x − s)(x − t) = 0 with exactly one solution of the asked-for sign."""
    ask = ask or rng.choice(["a_positive", "positive", "negative"])
    if roots is None:
        one = rng.randint(1, 15)
        two = rng.sample(range(1, 16), 2)
        roots = [one, -two[0], -two[1]] if ask != "negative" else \
            [-one, two[0], two[1]]
        rng.shuffle(roots)
    roots = [q(v) for v in roots]
    if len(set(roots)) != 3 or 0 in roots:
        raise ItemError("three different non-zero solutions keep the brackets apart")
    want_pos = ask != "negative"
    live = [v for v in roots if (v > 0) == want_pos]
    if len(live) != 1:
        raise ItemError("exactly one solution has to have the asked-for sign")
    key = live[0]
    others = [v for v in roots if v != key]
    fmt = fmt or rng.choice(["mcq", "mcq", "spr"])
    body = "".join(paren(join(["x", mono(-v, "")])) for v in roots)
    question = {"a_positive": "What is a positive solution to the given equation?",
                "positive": "What is the positive solution to the given equation?",
                "negative": "What is the negative solution to the given equation?"
                }[ask]
    stem = displayed(f"{body} = 0", question)
    prod_ = roots[0] * roots[1] * roots[2]
    pool = {
        "sign": Mis("took the number in the bracket with the sign it is printed with",
                    -key),
        "sign_other": Mis("took the number in another bracket with the sign it is "
                          "printed with", -others[0]),
        "sign_last": Mis("took the number in another bracket with the sign it is "
                         "printed with", -others[1]),
        "other": Mis("reported a solution of the wrong sign", others[0]),
        "sum": Mis("added the three solutions instead of choosing one", sum(roots)),
        "product": Mis("multiplied the three solutions instead of choosing one",
                       prod_),
    }
    P = {"kind": "nleq_factored_three", "roots": [_p(v) for v in roots], "ask": ask}
    rationale = (f"Each bracket set to zero gives a solution: "
                 f"{', '.join(num(v) for v in roots)}. Only {num(key)} is "
                 f"{'positive' if want_pos else 'negative'}.")
    return _named(_value_item("nleq.factored_three", "a factored equation",
                              difficulty, seed, stem, key,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt))


# ========================= medium: a ratio substituted into a quotient (t8.m2.14)

RATIO_LETTERS = [("x", "y"), ("a", "b"), ("p", "q"), ("m", "w"), ("s", "t")]


def ratio_substitution(rng: random.Random, seed: int, *, r=None, k=None, s=None,
                       letters=None, fmt=None, wrongs=None,
                       difficulty="medium") -> Item:
    """If u/v = r and ku/(nv) = s, what is n? The ratio replaces u/v whole."""
    u, v = letters or RATIO_LETTERS[rng.randrange(len(RATIO_LETTERS))]
    r = Q(rng.randint(2, 12)) if r is None else q(r)
    if k is None:
        s = Q(rng.randint(2, 12))
        k = s * rng.randint(2, 15)
    k, s = q(k), q(s)
    n = k * r / s
    if n.denominator != 1 or n == 0 or s == 0 or k == r:
        raise ItemError("n has to come out a whole number")
    fmt = fmt or rng.choice(["spr", "spr", "mcq"])
    stem = (f"If {u}/{v} = {num(r)} and {mono(k, u)}/(n{v}) = {num(s)}, what is the "
            f"value of n ?")
    pool = {
        "no_ratio": Mis(f"divided the coefficient by the right-hand side and left "
                        f"out the value of {u}/{v}", k / s),
        "no_divide": Mis("multiplied the coefficient by the ratio but never divided "
                         "by the right-hand side", k * r),
        "upside_down": Mis(f"used {v}/{u} in place of {u}/{v}", k / (r * s)),
        "all_product": Mis("multiplied all three numbers together", k * r * s),
        "ratio_over": Mis("divided the ratio by the right-hand side",
                          r / s if r != s else None),
    }
    P = {"kind": "nleq_ratio_substitution", "r": _p(r), "k": _p(k), "s": _p(s)}
    rationale = (f"{mono(k, u)}/(n{v}) is ({num(k)}/n)({u}/{v}) = "
                 f"({num(k)}/n)({num(r)}), so {num(k * r)}/n = {num(s)} and "
                 f"n = {num(n)}.")
    return _named(_value_item("nleq.ratio_substitution", "a rational equation",
                              difficulty, seed, stem, n,
                              _shuffled(pool, rng, wrongs), wrongs, rng, rationale,
                              P, fmt))
