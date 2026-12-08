"""Independent re-derivation of every Linear Inequalities answer.

Nothing here imports a template, and nothing here repeats a template's algebra.
An inequality is re-derived the only way that catches a sign that failed to
turn over: by **putting numbers in on both sides of the boundary** and seeing
which side survives. The boundary itself is found by interpolating the printed
relation rather than by gathering its terms, so a template that divides by a
negative coefficient and forgets to reverse the relation has to be wrong twice,
in two pieces of code written from different ends, to escape.

The items whose options are written rather than numeric are re-derived the same
way: the situation is modelled again from the numbers the item carries, and the
sentence is rebuilt from that model. The shared normaliser forgives a comma, a
space and the two spellings of a minus sign, so only the mathematics and the
relation symbols have to agree.
"""

from __future__ import annotations

from fractions import Fraction as F
from math import gcd

from ...audit import AuditError

SYM = {"<": "<", "<=": "≤", ">": ">", ">=": "≥"}
BIG = 10 ** 7


def supply_budget(p: dict) -> float:
    if p["price"] <= 0 or p["budget"] < p["fee"]:
        raise AuditError("invalid budget")
    return float((p["budget"] - p["fee"]) // p["price"])


def supply_count(p: dict) -> float:
    return float(len(range(p["lower"], p["upper"])))


def supply_two_sided(p: dict) -> float:
    a, b, lo, hi = (p[k] for k in ("coefficient", "offset", "lower", "upper"))
    if a <= 0 or lo >= hi:
        raise AuditError("invalid compound inequality")
    candidate = (hi - b - 1) // a
    if a * candidate + b < lo:
        raise AuditError("no integer satisfies the compound inequality")
    return float(candidate)


def supply_perimeter(p: dict) -> float:
    return float((p["limit"] - 2 * p["difference"]) // 4)


# ------------------------------------------------------------ the relations

def true(a, op: str, b) -> bool:
    """Does the relation hold between these two numbers?"""
    if op == "<":
        return a < b
    if op == "<=":
        return a <= b
    if op == ">":
        return a > b
    if op == ">=":
        return a >= b
    raise AuditError(f"unknown relation {op!r}")


def q(v) -> F:
    """A parameter as an exact rational. Templates store floats; the numbers
    they store are small rationals, so nothing is lost."""
    if isinstance(v, (list, tuple)):
        return F(int(v[0]), int(v[1]))
    return F(v).limit_denominator(10 ** 6)


def root(f) -> F:
    """The x where a straight function crosses zero, by interpolation.

    Two samples fix a line, which is all a linear relation ever is. Nothing
    about how the relation was built is used.
    """
    y0, y1 = f(F(0)), f(F(1))
    if y1 == y0:
        raise AuditError("the relation does not depend on the variable")
    return -y0 / (y1 - y0)


def edge(pred, lo: float = -BIG, hi: float = BIG) -> float:
    """The value where a monotone predicate changes its mind."""
    if pred(lo) == pred(hi):
        raise AuditError("the condition does not change over the search range")
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if mid in (lo, hi):
            break
        if pred(mid) == pred(lo):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


# -------------------------------------------------------------- the printers

def n(v) -> str:
    """A number as an option prints one. Commas, spaces and the shape of the
    minus sign are the normaliser's business, not this file's."""
    v = q(v)
    if v.denominator == 1:
        return str(v.numerator)
    return f"{v.numerator}/{v.denominator}"


def d(v, least: int = 0) -> str:
    """The shortest exact decimal, or the fraction when there is not one."""
    v = q(v)
    den, twos, fives = v.denominator, 0, 0
    while den % 2 == 0:
        den //= 2
        twos += 1
    while den % 5 == 0:
        den //= 5
        fives += 1
    if den != 1:
        return n(v)
    places = max(twos, fives, least)
    return f"{float(v):.{places}f}"


def mix(v) -> str:
    """A mixed number, as an awkward bound is printed: 11 2/3."""
    v = q(v)
    if v.denominator == 1:
        return n(v)
    whole, rest = divmod(abs(v), 1)
    body = f"{rest.numerator}/{rest.denominator}"
    head = f"{whole} " if whole else ""
    return ("-" if v < 0 else "") + head + body


def term(c, var: str, dec: bool = False) -> str:
    c = q(c)
    if c == 1:
        return var
    if c == -1:
        return f"-{var}"
    if c.denominator != 1 and not dec:
        body = f"({n(abs(c))}){var}"
        return f"-{body}" if c < 0 else body
    return f"{d(c) if dec else n(c)}{var}"


def side(terms, const=0, dec: bool = False) -> str:
    parts = [term(c, v, dec) for c, v in terms if q(c) != 0]
    const = q(const)
    if not parts:
        return d(const) if dec else n(const)
    if const != 0:
        parts.append(d(const) if dec else n(const))
    out = parts[0]
    for p in parts[1:]:
        out += f" - {p[1:]}" if p.startswith("-") else f" + {p}"
    return out


def rel(lhs: str, op: str, rhs: str) -> str:
    return f"{lhs} {SYM[op]} {rhs}"


def span(lo, hi, var: str, op: str = "<=", dec: bool = False) -> str:
    lo, hi = (lo, hi) if q(lo) <= q(hi) else (hi, lo)
    show = d if dec else n
    return f"{show(lo)} {SYM[op]} {var} {SYM[op]} {show(hi)}"


# ------------------------------------------------- solving for the variable

def solve_linear(p: dict) -> str:
    """Read the printed relation, find its boundary, then test both sides.

    Which way the answer points is never deduced -- a number one above the
    boundary and a number one below are both put into the relation as printed,
    and the side that survives is the side the answer describes. A sign rule
    that was not applied cannot hide from that.
    """
    a, b, c, dd = q(p["a"]), q(p["b"]), q(p["c"]), q(p["d"])
    shape, op, var = p["shape"], p["op"], p["var"]
    if shape == "gathered":
        lhs, rhs = (lambda x: a * x + b), (lambda x: c)
    elif shape == "both_sides":
        lhs, rhs = (lambda x: a * x + b), (lambda x: c * x + dd)
    elif shape == "bracket":
        lhs, rhs = (lambda x: a * (x + b)), (lambda x: c * x + dd)
    else:
        raise AuditError(f"unknown printed shape {shape!r}")

    bound = root(lambda x: lhs(x) - rhs(x))
    above = true(lhs(bound + 1), op, rhs(bound + 1))
    below = true(lhs(bound - 1), op, rhs(bound - 1))
    if above == below:
        raise AuditError("both sides of the boundary behave the same way")
    at = true(lhs(bound), op, rhs(bound))
    key_op = (">" if above else "<") + ("=" if at else "")
    return rel(var, key_op, n(bound))


def greatest_value(p: dict) -> float:
    """The extreme value a one-sided bound allows, found by bisection."""
    m, k, y, sgn = q(p["m"]), q(p["k"]), q(p["y"]), q(p["sign"])
    op = p["op"]
    bound = m * y + sgn * k

    def ok(x: float) -> bool:
        return true(F(x).limit_denominator(10 ** 9), op, bound)

    got = edge(ok)
    if not ok(got - 1e-9 if op == "<=" else got + 1e-9):
        raise AuditError("the boundary found does not satisfy the condition")
    return got


def y_range(p: dict) -> str:
    """Two constraints bound x from below; carry that bound into y."""
    m, c, nn, t = q(p["m"]), q(p["c"]), q(p["n"]), q(p["t"])
    if nn <= 0 or m <= 0:
        raise AuditError("both coefficients have to be positive")
    x_edge = root(lambda x: nn * x - t)              # where n·x > t turns over
    if not true(nn * (x_edge + 1), ">", t):
        raise AuditError("the second constraint bounds x from above, not below")
    lowest = m * x_edge + c
    # a value of x just inside the allowed region puts y just above the bound
    if not m * (x_edge + F(1, 1000)) + c > lowest:
        raise AuditError("the bound on y is not approached from above")
    return rel(p["v"], ">", n(lowest))


def range_solve(p: dict) -> str:
    """Total = base + rate·s held inside a band of multiples of the base."""
    rate, k1, k2 = q(p["rate"]), q(p["k1"]), q(p["k2"])
    base, var = p["base"], p["var"]
    if rate <= 0 or k2 <= k1:
        raise AuditError("the band has to sit above the base earnings")
    # with a base salary of 1, find the sales that hit each end of the band
    lo = root(lambda s: 1 + rate * s - k1)
    hi = root(lambda s: 1 + rate * s - k2)
    a, b = lo * rate, hi * rate
    if a.denominator != 1 or b.denominator != 1:
        raise AuditError("the two ends do not come out as whole multiples")
    return (f"({n(a)}/{d(rate)}){base} ≤ {var} ≤ ({n(b)}/{d(rate)}){base}")


def triangle(p: dict) -> str:
    """The third side, found by testing lengths rather than by a formula."""
    a, b = q(p["a"]), q(p["b"])

    def fits(x: float) -> bool:
        x = F(x).limit_denominator(10 ** 9)
        return a + b > x and a + x > b and b + x > a

    inside = float(max(a, b))
    if not fits(inside):
        raise AuditError("no triangle is possible with these two sides")
    lo = edge(fits, inside, -1.0)
    hi = edge(fits, inside, float(a + b) * 4)
    return f"{n(lo)} < {p['var']} < {n(hi)}"


def dimension(p: dict) -> str:
    """The widest box the cap allows, found by widening until it stops fitting."""
    cap, height, factor = q(p["cap"]), q(p["height"]), q(p["factor"])

    def fits(x: float) -> bool:
        x = F(x).limit_denominator(10 ** 9)
        return 2 * (x + factor * x) + height <= cap

    if not fits(1e-9):
        raise AuditError("not even a sliver of width fits under the cap")
    widest = edge(fits, 1e-9, float(cap) * 4)
    return f"0 < {p['var']} ≤ {mix(F(widest).limit_denominator(10 ** 6))}"


# ----------------------------------------------------- modelling a situation

def model_two(p: dict) -> str:
    a, b, total = q(p["a"]), q(p["b"]), q(p["total"])
    dec = p["style"] == "percent"
    return rel(side([(a, p["u"]), (b, p["v"])], dec=dec), p["op"], n(total))


def model_one(p: dict) -> str:
    shape, var = p["shape"], p["var"]
    if shape == "perimeter":
        # two widths and two lengths, held under the stated perimeter
        return rel(side([(2, var)], 2 * q(p["length"])), p["op"], n(p["total"]))
    if shape == "payback":
        saved = f"({n(p['before'])} - {n(p['after'])}){var}"
        return rel(n(p["install"]), "<", saved)
    if shape == "two_group":
        gap, n1, n2 = q(p["gap"]), q(p["n1"]), q(p["n2"])
        earlier = f"{n(n1)}({var} + {n(gap)})"
        return rel(f"{earlier} + {term(n2, var)}", p["op"], n(p["total"]))
    if shape == "race":
        # waiting then riding beats walking exactly when it takes longer
        return rel(side([(1, var)], q(p["ride"])), ">", n(p["walk"]))
    if shape == "mean":
        scores = [q(s) for s in p["scores"]]
        listed = " + ".join(n(s) for s in scores)
        count = len(scores) + 1
        return rel(f"({var} + {listed})/{n(count)}", p["op"], n(p["target"]))
    if shape == "share":
        half, first, pct = q(p["half"]), q(p["first"]), q(p["pct"])
        share = d(pct / 100, least=2)
        return (f"{rel(side([(1, var)], first), '>', f'{share}({n(2 * half)})')}"
                f", where {rel(var, '<=', n(half))}")
    raise AuditError(f"unknown modelled shape {shape!r}")


def model_system(p: dict) -> str:
    shape, u, v = p["shape"], p["u"], p["v"]
    if shape == "count_cost":
        return (f"{rel(side([(1, u), (1, v)]), '>=', n(p['least']))}, "
                f"{rel(side([(q(p['a']), u), (q(p['b']), v)]), '<=', n(p['budget']))}")
    if shape == "ratio":
        k, cap = q(p["k"]), q(p["cap"])
        if p["weights"]:
            first = side([(q(p["w1"]), u), (q(p["w2"]), v)], dec=True)
        else:
            first = side([(1, u), (1, v)])
        return (f"{rel(first, '<=', n(cap))}, "
                f"{rel(u, p['ratio_op'], term(k, v))}")
    if shape == "staffing":
        rows = [rel(side([(q(p["pay1"]), u), (q(p["pay2"]), v)]), "<=",
                    n(p["budget"])),
                rel(side([(1, u), (1, v)]), ">=", n(p["staff"])),
                rel(u, ">=", n(p["min1"])), rel(v, ">=", n(p["min2"]))]
        return ", ".join(rows)
    raise AuditError(f"unknown system shape {shape!r}")


# ------------------------------------------------- answers that are a count

def whole_bound(p: dict) -> float:
    """Try every whole number and keep the extreme one that works."""
    fee, rate = q(p["fee"]), q(p["rate"])
    limit, scale = q(p["limit"]), q(p["scale"])
    op, want = p["op"], p["want"]
    works = [k for k in range(1, 5000) if true(scale * (fee + rate * k), op, limit)]
    if not works:
        raise AuditError("no whole number of units satisfies the condition")
    if want == "greatest":
        best = max(works)
        if len(works) != best - min(works) + 1:
            raise AuditError("the counts that work are not one unbroken run")
        return float(best)
    return float(min(works))


def pair_max(p: dict) -> float:
    """The most of the heavier kind, by trying every load."""
    w1, w2 = q(p["w1"]), q(p["w2"])
    least, cap = int(p["least"]), q(p["cap"])
    best = None
    for heavy in range(0, least + 1):
        light = max(0, least - heavy)
        if w1 * light + w2 * heavy <= cap:
            best = heavy
    if best is None:
        raise AuditError("no load meets the count without breaking the cap")
    return float(best)


def value_in_range(p: dict) -> str:
    """Which of the four printed values lands inside the band."""
    lo, hi, count = q(p["lo"]), q(p["hi"]), q(p["n"])
    inside = [text for text, v in p["opts"] if lo * count <= q(v) <= hi * count]
    if len(inside) != 1:
        raise AuditError(f"{len(inside)} of the four values lie in the range")
    return inside[0]


def which_interval(p: dict) -> str:
    """Which interval keeps every one of its values past the threshold."""
    thr = q(p["thr"])
    clear = [text for text, lo, hi in p["spans"] if q(lo) >= thr]
    if len(clear) != 1:
        raise AuditError(f"{len(clear)} of the intervals clear the threshold")
    return clear[0]


# ------------------------------------------------ testing a candidate point

def holds(row, x, y) -> bool:
    x, y = q(x), q(y)
    if row[0] == "y":
        return true(y, row[3], q(row[1]) * x + q(row[2]))
    if row[0] == "lin":
        return true(q(row[1]) * x + q(row[2]) * y, row[4], q(row[3]))
    return true(x if row[1] == "x" else y, row[3], q(row[2]))


def point_solution(p: dict) -> str:
    ask = p["ask"]
    if ask in ("point", "roman", "table"):
        rows = p["rows"]

        def good(x, y) -> bool:
            return all(holds(r, x, y) for r in rows)

    if ask == "point":
        hit = [text for text, x, y in p["cands"] if good(x, y)]
        if len(hit) != 1:
            raise AuditError(f"{len(hit)} of the four points are solutions")
        return hit[0]
    if ask == "table":
        hit = [text for text, pairs in p["tables"]
               if all(good(x, y) for x, y in pairs)]
        if len(hit) != 1:
            raise AuditError(f"{len(hit)} of the four tables are all solutions")
        return hit[0]
    if ask == "roman":
        names = [r for r, (x, y) in zip(("I", "II", "III"), p["pairs"])
                 if good(x, y)]
        if not names:
            raise AuditError("none of the three pairs is a solution")
        if len(names) == 3:
            return "I, II, and III"
        return f"{' and '.join(names)} only"
    x, y = p["point"]
    hit = [text for text, rows in p["systems"]
           if all(holds(r, x, y) for r in rows)]
    if len(hit) != 1:
        raise AuditError(f"the point satisfies {len(hit)} of the four systems")
    return hit[0]


# ------------------------------------------------------- bands of values

def band_extremes(p: dict) -> str:
    lo, hi = q(p["lo"]), q(p["hi"])
    if hi <= lo:
        raise AuditError("the two recorded values do not bound anything")
    return span(lo, hi, p["var"])


def band_scale(p: dict) -> str:
    lo, hi, rate = q(p["lo"]), q(p["hi"]), q(p["rate"])
    op, var = p["op"], p["var"]
    if p["shape"] == "divide":
        # a count of k spaces fits exactly when the curb length can be made up
        # of k widths, each somewhere inside the allowed band
        works = [k for k in range(1, 10000) if k * lo <= rate <= k * hi]
        if not works:
            raise AuditError("no whole number of spaces fits the curb")
        if len(works) != max(works) - min(works) + 1:
            raise AuditError("the counts that fit are not one unbroken run")
        return span(min(works), max(works), var, op)
    dec = p["decimal"]
    show = d if dec else n

    def prod(v) -> str:
        return (f"{show(rate)}({show(v)})" if p["order"] == "rate_first"
                else f"({show(v)})({show(rate)})")

    if rate <= 0:
        raise AuditError("a negative rate would turn the two ends round")
    return f"{prod(lo)} {SYM[op]} {var} {SYM[op]} {prod(hi)}"


def band_formula(p: dict) -> str:
    lo, hi = q(p["lo"]), q(p["hi"])
    mult, off = q(p["mult"]), q(p["off"])
    if mult <= 0:
        raise AuditError("a negative multiplier would turn the two ends round")
    ends = [off + mult * lo, off + mult * hi]
    middle = off + mult * (lo + hi) / 2
    if not ends[0] < middle < ends[1]:
        raise AuditError("the middle of the band does not land between the ends")
    return span(ends[0], ends[1], p["var"], p["op"])


# ----------------------------------------------- reading the model in words

def interpret(p: dict) -> str:
    if p["shape"] == "term":
        item = p["large"] if p["piece"] == "second" else p["small"]
        return f"The total amount, in dollars, {p['who']} will spend on {item}"
    first, second, cap = q(p["first"]), q(p["second"]), q(p["cap"])
    word = {"<=": "less than or equal to", ">=": "greater than or equal to",
            "<": "less than", ">": "greater than"}[p["op"]]
    if not true(2 * (first + second), p["op"], cap):
        raise AuditError("the pair given does not satisfy the inequality")
    return (f"If the {p['thing']} has {p['n1']} {n(first)} and {p['n2']} "
            f"{n(second)}, its {p['measure']} is {word} {n(cap)}.")


# ------------------------------------------- the easy one-step items (m1)

def easy_shortfall(p: dict) -> float:
    """The least whole amount that, added to what is done, reaches the need."""
    need, have = q(p["need"]), q(p["have"])
    for k in range(0, 100000):
        if have + k >= need:
            return float(k)
    raise AuditError("no whole amount reaches the requirement")


def easy_packs(p: dict) -> float:
    """The least whole number of packages that holds at least what is needed."""
    need, size = q(p["need"]), q(p["size"])
    if size <= 0:
        raise AuditError("a package has to hold something")
    for k in range(1, 100000):
        if size * k >= need:
            return float(k)
    raise AuditError("no number of packages is enough")


def easy_model_one(p: dict) -> str:
    """A per-unit amount times the count, held against the stated limit."""
    return rel(term(q(p["rate"]), p["var"]), p["op"], n(p["cap"]))


# ------------------------------------------------ the Bluebook kinds (m1 C2)

def table_solution(p: dict) -> str:
    """The one printed table whose every pair satisfies every row."""
    return point_solution({**p, "ask": "table"})


def band_extremes_dec(p: dict) -> str:
    lo, hi = q(p["lo"]), q(p["hi"])
    if hi <= lo:
        raise AuditError("the two recorded values do not bound anything")
    return span(lo, hi, p["var"], dec=True)


def easy_rate_goal(p: dict) -> float:
    """The least whole time at which the rate has reached the goal."""
    rate, goal = q(p["rate"]), q(p["goal"])
    for k in range(1, 100000):
        if rate * k >= goal:
            return float(k)
    raise AuditError("the goal is never reached")


def easy_fee_rate(p: dict) -> str:
    """A charge counted once plus a charge for each unit, against the limit."""
    return rel(f"{n(p['fee'])} + {term(q(p['rate']), p['var'])}", p["op"],
               n(p["cap"]))


def two_price(p: dict) -> str:
    """Two prices, printed with their cents, times their counts."""
    a, b = q(p["a"]), q(p["b"])
    return rel(f"{float(a):.2f}{p['u']} + {float(b):.2f}{p['v']}", p["op"],
               n(p["total"]))


def consecutive(p: dict) -> str:
    """The kth of a run of integers stepping by `step` is x + step(k - 1)."""
    step, m, var = int(p["step"]), int(p["m"]), p["var"]

    def nth(k: int) -> str:
        return var if k == 1 else f"({var} + {step * (k - 1)})"

    i, j = p["pair"]
    lhs = f"{m}({var} + {step * (int(p['target']) - 1)})"
    tail = f" - {p['d']}" if p["sign"] > 0 else f" + {p['d']}"
    return rel(lhs, p["op"], f"{nth(int(i))} + {nth(int(j))}{tail}")


def graph_shaded(p: dict) -> str:
    """The relation a shaded half-plane stands for, from the line it was cut by."""
    kind, *vals = p["line"]
    if kind == "h":
        return rel("y", p["op"], n(vals[0]))
    if kind == "v":
        return rel("x", p["op"], n(vals[0]))
    return rel("y", p["op"], side([(q(vals[0]), "x")], q(vals[1])))


# ------------------------------------------------ math wave m2 (depth.py)

def system_hard(p: dict) -> str:
    """A decimal-rate cap and a k-times-as-many condition, rebuilt from the
    numbers: the cap bounds the weighted total, the condition the first count."""
    u, v, k = p["u"], p["v"], q(p["k"])
    total = side([(q(p["w1"]), u), (q(p["w2"]), v)], dec=True)
    return f"{rel(total, '<=', n(p['cap']))}, {rel(u, p['ratio_op'], term(k, v))}"


def y_range_hard(p: dict) -> str:
    """The bound on one coordinate, found by moving into the allowed region and
    watching which way the other row's line goes."""
    if p["shape"] == "neg":
        m, c, nn, t = q(p["m"]), q(p["c"]), q(p["n"]), q(p["t"])
        y_op, x_op = ("<", ">") if p["side"] == "below" else (">", "<")
        line = lambda x: -m * x + c                         # noqa: E731
        x_edge = root(lambda x: nn * x - t)
        inward = 1 if true(nn * (x_edge + 1), x_op, t) else -1
        moving = line(x_edge + inward) - line(x_edge)
        # y below the line needs the line to fall as x moves in, and the other
        # way round; otherwise y is unbounded and there is no single answer
        if (y_op == "<") != (moving < 0):
            raise AuditError("the bound on y does not close")
        return rel("y", y_op, n(line(x_edge)))
    a, b, c, dd = q(p["a"]), q(p["b"]), q(p["c"]), q(p["d"])
    gap = lambda x: (a * x + b) - (c * x + dd)              # noqa: E731
    x_edge = root(gap)
    return rel("x", "<" if gap(x_edge - 1) < 0 else ">", n(x_edge))


def graph_hard(p: dict) -> str:
    """The half-plane y ⋈ (p/q)x + b in integer standard form with a positive
    x-coefficient; the relation is found by testing a point inside it."""
    pp, qq, b, op = int(p["p"]), int(p["q"]), q(p["b"]), p["op"]
    A, B, C = F(pp), F(-qq), -qq * b
    if A < 0:
        A, B, C = -A, -B, -C
    g = F(gcd(gcd(int(A), int(B)), int(C)))
    A, B, C = A / g, B / g, C / g
    inside_y = b + (1 if op in (">", ">=") else -1)       # at x = 0
    if not true(inside_y, op, F(pp, qq) * 0 + b):
        raise AuditError("the test point is not in the region")
    strict = op in ("<", ">")
    found = ("<" if B * inside_y < C else ">") + ("" if strict else "=")
    return rel(side([(A, "x"), (B, "y")]), found, n(C))


def interpret_hard(p: dict) -> str:
    one = "for one" if p["qty"] == "pay" else "of one"
    if p["piece"] == "unit":
        return f"The {p['qty']}, in {p['unit']}, {one} {p['sg1']}"
    tot, count = ((p["tot1"], p["n1"]) if p["piece"] == "total"
                  else (p["tot2"], p["n2"]))
    return f"The total {p['tqty']}, in {p['unit']}, {tot.format(n=n(count))}"


def membership(p: dict) -> float:
    """The least whole number of uses at which the fee plus the member's
    charge falls below the dearest price, by trying them in turn."""
    fee, a = q(p["fee"]), q(p["a"])
    top = max(q(v) for v in p["prices"])
    for k in range(1, 100000):
        if fee + a * k < top * k:
            return float(k)
    raise AuditError("the membership never costs less")


def which_interval_alt(p: dict) -> str:
    thr = q(p["thr"])
    clear = [text for text, lo, hi in p["spans"]
             if (q(lo) >= thr if p["dir"] == "more" else q(hi) <= thr)]
    if len(clear) != 1:
        raise AuditError(f"{len(clear)} of the intervals clear the threshold")
    return clear[0]


def payback_med(p: dict) -> str:
    saved = f"({n(p['before'])} - {n(p['after'])}){p['var']}"
    return rel(n(p["install"]), "<", saved)


# ------------------------------------- task 3 scenario siblings (meeting 2026-12-07)

def fee_rate_dec(p: dict) -> str:
    """A fixed amount counted once plus an amount for each unit, against the limit; the amounts may
    carry decimals (dollars and cents, half pounds), printed as their shortest decimal."""
    fee, rate, cap = q(p["fee"]), q(p["rate"]), q(p["cap"])
    return rel(f"{d(fee)} + {term(rate, p['var'], dec=True)}", p["op"], d(cap))


def model_two_scn(p: dict) -> str:
    """Two unit amounts times their counts against a total; a dollar amount with cents prints to
    the cent, a whole one bare."""
    a, b, total = q(p["a"]), q(p["b"]), q(p["total"])

    def show(v):
        if v == 1:
            return ""
        return f"{float(v):.2f}" if p["cents"] and v.denominator != 1 else d(v)
    return rel(f"{show(a)}{p['u']} + {show(b)}{p['v']}", p["op"], n(total))


def system_scn(p: dict) -> str:
    """Wave 2: the two rows the situation states, from the amounts, the limit and the count or ratio."""
    a, b, cap, u, v = q(p["a"]), q(p["b"]), q(p["cap"]), p["u"], p["v"]

    def show(x):
        return f"{float(x):.2f}" if p["cents"] and x.denominator != 1 else d(x)
    total = rel(f"{show(a)}{u} + {show(b)}{v}", "<=", n(cap))
    if p["frame"] == "count_cost":
        return f"{rel(f'{u} + {v}', '>=', n(q(p['least'])))}, {total}"
    return f"{total}, {rel(u, '>=', term(q(p['k']), v))}"


def interpret_scn(p: dict) -> str:
    """Wave 2: a term is the total for its own kind of item; a pair is read in the order the stem names it."""
    if p["shape"] == "term":
        return f"The total {p['measure']}, in dollars, of the {p['item']}"
    first, second, cap = q(p["first"]), q(p["second"]), q(p["cap"])
    if not true(2 * (first + second), p["op"], cap) or 2 * (first + second) == cap:
        raise AuditError("the pair given does not satisfy the inequality off its boundary")

    def size(x):
        return f"{d(x)} {p['one'] if x == 1 else p['many']}"
    word = {"<=": "less than or equal to", ">=": "greater than or equal to"}[p["op"]]
    return (f"If {p['what']} has a length of {size(first)} and a width of {size(second)}, its perimeter "
            f"is {word} {size(cap)}.")


AUDITS = {
    # meeting 2026-12-07 task 5: corrected siblings, same mathematics as the
    # parent, so the parent's independent solver re-derives them
    "ineq_band_scale_alt2": band_scale,
    "ineq_band_scale_alt3": band_scale,
    "ineq_pair_max_alt2": pair_max,
    "ineq_pair_max_alt3": pair_max,
    "ineq_value_in_range_alt1": value_in_range,
    "ineq_whole_bound_alt1": whole_bound,
    "ineq_easy_rate_goal_alt1": easy_rate_goal,
    # meeting 2026-12-07 task 3: scenario siblings (families/scenario.py); the parents'
    # mathematics, so the parents' solvers where the params are the parents'
    "ineq_whole_bound_alt2": whole_bound,
    "ineq_supply_budget_alt2": whole_bound,
    "ineq_fee_rate_alt1": fee_rate_dec,
    "ineq_model_two_alt2": model_two_scn,
    "ineq_band_scale_alt4": band_scale,
    # task 3 wave 2 (families/scenario2.py)
    "ineq_model_system_alt1": system_scn,
    "ineq_pair_max_alt4": pair_max,
    "ineq_interpret_alt1": interpret_scn,
    # math wave m2
    "ineq_model_system_hard1": system_hard,
    "ineq_y_range_hard1": y_range_hard,
    "ineq_graph_shaded_hard1": graph_hard,
    "ineq_interpret_hard1": interpret_hard,
    "ineq_membership_hard1": membership,
    "ineq_band_formula_alt1": band_formula,
    "ineq_which_interval_alt1": which_interval_alt,
    "ineq_model_one_med1": payback_med,
    # the Bluebook kinds (m1 C2)
    "ineq_table_solution": table_solution,
    "ineq_band_extremes_alt1": band_extremes_dec,
    "ineq_easy_rate_goal": easy_rate_goal,
    "ineq_easy_fee_rate": easy_fee_rate,
    "ineq_model_two_alt1": two_price,
    "ineq_consecutive": consecutive,
    "ineq_graph_shaded": graph_shaded,
    # the m1 siblings: same mathematics and same params as the parent
    "ineq_supply_budget_alt1": supply_budget,
    "ineq_pair_max_alt1": pair_max,
    "ineq_supply_perimeter_alt1": supply_perimeter,
    "ineq_triangle_alt1": triangle,
    "ineq_range_solve_alt1": range_solve,
    "ineq_dimension_alt1": dimension,
    "ineq_band_scale_alt1": band_scale,
    "ineq_easy_shortfall": easy_shortfall,
    "ineq_easy_packs": easy_packs,
    "ineq_easy_model_one": easy_model_one,
    "ineq_supply_budget": supply_budget,
    "ineq_supply_count": supply_count,
    "ineq_supply_two_sided": supply_two_sided,
    "ineq_supply_perimeter": supply_perimeter,
    "ineq_solve_linear": solve_linear,
    "ineq_greatest_value": greatest_value,
    "ineq_y_range": y_range,
    "ineq_range_solve": range_solve,
    "ineq_triangle": triangle,
    "ineq_dimension": dimension,
    "ineq_model_two": model_two,
    "ineq_model_one": model_one,
    "ineq_model_system": model_system,
    "ineq_whole_bound": whole_bound,
    "ineq_pair_max": pair_max,
    "ineq_value_in_range": value_in_range,
    "ineq_which_interval": which_interval,
    "ineq_point_solution": point_solution,
    "ineq_band_extremes": band_extremes,
    "ineq_band_scale": band_scale,
    "ineq_band_formula": band_formula,
    "ineq_interpret": interpret,
}


# task 3 wave 3 (families/scenario_w3.py): the parents' mathematics; band_formula and value_in_range read the
# same params as the parents', and the recorded-range band prints its ends with the places the page uses


def band_extremes_w3(p: dict) -> str:
    """Every recorded value lies from the least recorded to the greatest, both included."""
    lo, hi = q(p["lo"]), q(p["hi"])
    if hi <= lo:
        raise AuditError("the two recorded values do not bound anything")
    k = int(p["places"])
    return f"{d(lo, k)} {SYM['<=']} {p['var']} {SYM['<=']} {d(hi, k)}"


AUDITS.update({
    "ineq_band_extremes_alt2": band_extremes_w3,
    "ineq_band_formula_alt2": band_formula,
    "ineq_value_in_range_alt2": value_in_range,
})
