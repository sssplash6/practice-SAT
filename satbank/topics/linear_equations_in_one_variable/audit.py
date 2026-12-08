"""Independent re-derivation of every Linear Equations answer.

Nothing here imports a template. Equations are re-read from the shape that was
printed and solved by bisection, so the generator's coefficient algebra is
never reused: a template that gathers `4(x - 3) + 6` wrongly has to be wrong
twice, in two differently written pieces of code, to escape.

The templates whose options are expressions rather than values are re-derived
the same way -- the modelling is done again from the numbers in the item, and
the sentence is rebuilt from the answer that derivation produces.
"""

from __future__ import annotations

from ...audit import AuditError

TOL = 1e-9


def supply_nested(p: dict) -> float:
    a, b, c, d, e = (p[k] for k in ("a", "b", "c", "d", "e"))
    return (p["rhs"] - a * c + d * e) / (a * b - d)


def supply_fraction(p: dict) -> float:
    from fractions import Fraction

    rhs = Fraction(p["rhs_num"], p["rhs_den"])
    numerator = rhs - Fraction(p["a"], p["m"]) - Fraction(p["b"], p["n"])
    coefficient = Fraction(1, p["m"]) + Fraction(1, p["n"])
    return float(numerator / coefficient)


# --------------------------------------------------------------- arithmetic

def _root(f, lo: float = -1.0e7, hi: float = 1.0e7) -> float:
    """The x where f changes sign. Linear equations have exactly one."""
    flo, fhi = f(lo), f(hi)
    if flo == 0:
        return lo
    if (flo > 0) == (fhi > 0):
        raise AuditError("the equation does not cross zero in the searched range")
    for _ in range(300):
        mid = (lo + hi) / 2.0
        if mid == lo or mid == hi:
            break
        if (f(mid) > 0) == (fhi > 0):
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2.0


def _grp(v: float) -> str:
    """A whole number the way the options print it: 8, -11, 1,100."""
    n = int(round(v))
    if abs(n - v) > 1e-6:
        raise AuditError(f"{v!r} should have been a whole number")
    return f"{n:,}" if abs(n) >= 1000 else str(n)


def _dec(v: float) -> str:
    s = f"{v:.10f}".rstrip("0").rstrip(".")
    return s or "0"


def _coef(c: float, var: str) -> str:
    if abs(c - 1) < TOL:
        return var
    if abs(c + 1) < TOL:
        return f"-{var}"
    return f"{_grp(c)}{var}"


def _sideof(m: float, b: float, var: str, const_first: bool = False) -> str:
    """One side of an equation, printed the way the source prints one."""
    if abs(m) < TOL:
        return _grp(b)
    if abs(b) < TOL:
        return _coef(m, var)
    head, tail = (_grp(b), _coef(m, var)) if const_first else (_coef(m, var), _grp(b))
    if tail.startswith("-"):
        return f"{head} - {tail[1:]}"
    return f"{head} + {tail}"


# ----------------------------------------------- reading a printed equation

def _sides(shape: str, p: dict):
    """(lhs, rhs) as functions of the unknown, read off the printed shape."""
    g = lambda k, d=0.0: float(p.get(k, d))                             # noqa: E731
    a, b, c, d = g("a"), g("b"), g("c"), g("d")
    e, f = g("e"), g("f")
    if shape == "standard":
        return (lambda x: a * x + b), (lambda x: c * x + d)
    if shape == "over":
        den = g("den", 1.0)
        return (lambda x: (a * x) / den), (lambda x: d)
    if shape == "split":
        f1, f2 = g("f1"), g("f2")
        return (lambda x: f1 * x - f2 * x), (lambda x: d)
    if shape == "sum_left":
        return (lambda x: a * x + b * (x + c)), (lambda x: d)
    if shape == "paren_right":
        return (lambda x: a * x + b), (lambda x: c * (x + d) + e)
    if shape == "two_paren":
        return (lambda x: a * (x + b) + c * (x + d)), (lambda x: e * x)
    if shape == "paren_sum":
        return (lambda x: a * (b * x + c) + d * x), (lambda x: e + f * x)
    if shape == "paren_both":
        return (lambda x: a * (b * x + c) + d), (lambda x: e * (x + f) + g("g"))
    raise AuditError(f"unknown equation shape {shape!r}")


def _solution(shape: str, p: dict) -> float:
    lhs, rhs = _sides(shape, p)
    return _root(lambda x: lhs(x) - rhs(x))


# ------------------------------------------------------------- the solvers

def solve(p: dict) -> float:
    return _solution(p["shape"], p["p"])


def then_value(p: dict) -> float:
    return p["m"] * _solution(p["shape"], p["p"]) + p["k"]


def chunk(p: dict) -> float:
    shape, a, b, c = p["shape"], p["a"], p["b"], p["c"]
    d, e = p["d"], p["e"]
    if shape == "two_left":
        f = lambda x: a * (x + c) + b * (x + c) - d                     # noqa: E731
        coef = a + b
    elif shape == "two_sides":
        f = lambda x: a * (x + c) - (b * (x + c) + d)                   # noqa: E731
        coef = a - b
    else:
        f = lambda x: e - (d + a * (x + c))                             # noqa: E731
        coef = a
    v = _root(f)
    return {"chunk": v + c, "var": v, "term": coef * (v + c)}[p["ask"]]


def reciprocal(p: dict) -> float:
    x = _root(lambda t: t / p["a"] - p["b"])
    if abs(x) < TOL:
        raise AuditError("the quotient asked for is not defined")
    return p["c"] / x


def _money(v: float, cents: bool = True) -> str:
    return f"${v:,.2f}" if cents else f"${int(round(v)):,}"


def context(p: dict):
    m, k, total = p["m"], p["k"], p["total"]
    found = _root(lambda u: m * u + k - total)
    # a wage prints as currency, and the option has to read that way too
    return _money(found) if p.get("money") else found


def percent_original(p: dict) -> str:
    kept = (1.0 - p["d1"]) * (1.0 - p["d2"])
    if kept <= 0:
        raise AuditError("the discounts leave nothing of the price")
    original = _root(lambda v: v * kept - p["paid"], 0.0, 1.0e9)
    return _money(round(original / 100.0) * 100, cents=False)


# ------------------------------------------------ answers that are sentences

WORDS = {"text": {"one": "Exactly one", "many": "Infinitely many", "none": "Zero"},
         "digit": {"one": "Exactly 1", "many": "Infinitely many", "none": "None"}}


def count_solutions(p: dict) -> str:
    if p["style"] == "plain":
        m1, k1, m2, k2 = p["a"], p["b"], p["c"], p["d"]
    else:
        m1, k1 = p["a"] * p["b"], p["a"] * p["c"]
        m2, k2 = p["d"] * p["f"], p["d"] * p["e"]
    if abs(m1 - m2) > TOL:
        which = "one"
    elif abs(k1 - k2) > TOL:
        which = "none"
    else:
        which = "many"
    return WORDS[p["words"]][which]


def identity_constant(p: dict) -> float:
    shape, a, b, c, d, f = p["shape"], p["a"], p["b"], p["c"], p["d"], p["f"]
    if shape == "same_coef":
        # a*v + L = a*v + c: the only L that makes the two sides agree at one
        # value of v, and therefore at every value
        cand = _root(lambda L: (a * 2.0 + L) - (a * 2.0 + c))
        if abs((a * 7.0 + cand) - (a * 7.0 + c)) > TOL:
            raise AuditError("that constant does not make the sides agree")
        return cand
    if shape == "factor":
        # a*v + b = L*(v + c): the v-terms force L = a, the constants need b = a*c
        if abs(b - a * c) > TOL:
            raise AuditError("no constant can make this an identity")
        return a
    # (a*v + b)/d - L/f = G*(v - c): the v-terms force G = a/d, and then the
    # constants give b/d - L/f = -G*c
    gcoef = a / d
    return f * (b / d + gcoef * c)


def no_solution_constant(p: dict) -> float:
    if p["shape"] == "coef_zero":
        if abs(p["d"]) < TOL:
            raise AuditError("with a zero on the right the equation is an identity")
        return p["c"]
    a, b, d, q, pp = p["a"], p["b"], p["d"], p["q"], p["p"]
    if abs(a * b - d) < TOL:
        raise AuditError("this equation is an identity, not an empty one")
    return pp / (q * a)


def identity_pair(p: dict) -> str:
    c, d, e = p["c"], p["d"], p["e"]
    a = e                                     # -a*v must match -e*v
    b = a * c - d                             # then a*c - b must match d
    return f"a = {_grp(a)} and b = {_grp(b)}"


def conditions(p: dict) -> str:
    m, c = p["m"], p["c"]
    # m*v + c = a*(v + b) is empty exactly when a = m and a*b != c
    truth = {"a_is_m": True, "a_not_m": False, "b_is_c": abs(c - c / m) < TOL,
             "b_not_ratio": True, "b_is_ratio": False, "a_is_c": abs(m - c) < TOL,
             "ab_not_c": True}
    flags = [truth[k] for k in p["picks"]]
    names = [n for n, t in zip(("I", "II", "III"), flags) if t]
    if not names:
        return "None"
    if len(names) == 3:
        return "I, II, and III"
    return f"{' and '.join(names)} only"


def zero_chunk(p: dict) -> str:
    if abs(p["p"] - p["q"]) < TOL:
        raise AuditError("equal denominators make the equation an identity")
    u = 0.0                                   # (v + c)/p = (v + c)/q only at zero
    hit = [(lo, hi) for lo, hi in p["spans"] if lo < u < hi]
    if len(hit) != 1:
        raise AuditError(f"{len(hit)} of the ranges contain the value")

    def one(v: float) -> str:
        return _grp(v) if abs(v - round(v)) < 1e-9 else _dec(v)

    return f"{one(hit[0][0])} and {one(hit[0][1])}"


def equivalent(p: dict) -> str:
    g, var = p["g"], p["var"]
    return f"{_sideof(p['a'] / g, p['b'] / g, var)} = {_grp(p['d'] / g)}"


def count_mix(p: dict) -> str:
    # mult*n of the first length, n of the second, `fixed` of the third
    var, mult, fixed, total = p["var"], p["mult"], p["fixed"], p["total"]
    return f"{_grp(mult + 1)}{var} + {_grp(fixed)} = {_grp(total)}"


def model_context(p: dict) -> str:
    shape, var = p["shape"], p["var"]
    if shape == "phrase":
        return (f"{_grp(p['mult'])}{var} + {_grp(p['add'])} = {_grp(p['total'])}")
    if shape == "base_after":
        return (f"{_grp(p['base'])} + {_grp(p['rate'])}({var} - {_grp(p['hrs'])}) "
                f"= {_grp(p['total'])}")
    if shape == "fuel":
        # gallons saved is miles/mpg, each costing `cost` dollars
        return f"({_grp(p['cost'])}/{_grp(p['mpg'])}){var} = {_grp(p['cut'])}"
    price, make, comm = p["price"], p["make"], p["comm"]
    return (f"({_grp(price)}(1 - {_dec(comm)}) - {_grp(make)}){var} = {_grp(p['total'])}")


def expression(p: dict) -> str:
    shape, var = p["shape"], p["var"]
    if shape == "unit_rate":
        return f"{_grp(p['price'])}{var}"
    if shape == "more_than_times":
        return f"{_grp(p['mult'])}{var} + {_grp(p['add'])}"
    if shape == "perimeter":
        # perimeter of w by (w + d) is 2w + 2(w + d)
        return f"{_grp(4)}{var} + {_grp(2 * p['d'])}"
    # p per station for x stations and q per station for the other n - x
    n, pp, q = p["n"], p["p"], p["q"]
    return f"{_grp(pp - q)}{var} + {_grp(q * n)}"


def interpret(p: dict) -> str:
    thing, var = p["thing"], p["var"]
    if p["scene"] == "growth":
        # the coefficient multiplies a number of years, so its units are feet
        # per year -- a rate, not a height and not a count of years
        if p["rate"] <= 0 or p["years"] <= 0:
            raise AuditError("a growth rate has to be positive")
        return f"The average number of feet that the {thing} grew per year"
    return f"The monthly sales revenue, in dollars, from selling {var} {thing}"


# ------------------------------------------- math wave m1: the new templates

# The key sentence for each rate scene, written again here from what the
# number means (an amount added per period), not copied from the template.
RATE_KEYS = {
    "savings": "The amount of money, in dollars, {name} deposited into the account "
               "each week",
    "tank": "The number of gallons of water the hose added to the tank each minute",
    "hike": "The number of feet the hiker climbed each hour",
    "reading": "The number of pages {name} read each day of the break",
    "snow": "The number of inches of snow that fell each hour",
    "road": "The number of meters of road the crew paved each day",
}


def interpret_rate(p: dict) -> str:
    # start + rate*steps = final: the coefficient multiplies a count of equal
    # periods, so it is the amount added in each one
    if p["rate"] <= 0 or p["steps"] <= 0:
        raise AuditError("the amount has to grow by a positive rate")
    final = p["start"] + p["rate"] * p["steps"]
    steps = _root(lambda n: p["start"] + p["rate"] * n - final)
    if abs(steps - round(steps)) > 1e-6:
        raise AuditError("the periods must come out whole")
    return RATE_KEYS[p["scene"]].format(name=p["name"])


REVENUE_KEYS = {
    "food_truck": "The daily revenue, in dollars, from selling {v} meals",
    "play": "The revenue, in dollars, from selling {v} tickets",
    "car_wash": "The revenue, in dollars, from washing {v} cars",
    "farm_stand": "The weekly revenue, in dollars, from selling {v} baskets",
    "pottery": "The revenue, in dollars, from selling {v} mugs",
    "bikes": "The monthly revenue, in dollars, from {v} bike rentals",
}


def interpret_revenue(p: dict) -> str:
    # profit = price*v - costs: price*v is what all v units bring in
    units = _root(lambda u: p["price"] * u - p["costs"] - p["profit"])
    if units <= 0 or abs(units - round(units)) > 1e-6:
        raise AuditError("the number of units sold must be a positive whole number")
    return REVENUE_KEYS[p["scene"]].format(v=p["var"])


def context_part(p: dict) -> float:
    return _root(lambda u: p["part"] + u - p["total"])


def context_rate(p: dict) -> float:
    return _root(lambda u: p["rate"] * u - p["total"])


def then_easy(p: dict) -> float:
    a, b, d, m, k = p["a"], p["b"], p["d"], p["m"], p["k"]
    if p["shape"] == "scale":                   # a*v = d, ask (m*a)*v
        v = _root(lambda x: a * x - d)
        return m * a * v
    if p["shape"] == "shift":                   # a*v + b = d, ask a*v + k
        v = _root(lambda x: a * x + b - d)
        return a * v + k
    if p["shape"] == "scale_shift":             # a*v + b = d, ask m*a*v + k
        v = _root(lambda x: a * x + b - d)
        return m * a * v + k
    if p["shape"] == "divide":                  # a*v + b = d, ask v + b/a
        v = _root(lambda x: a * x + b - d)
        return v + k
    v = _root(lambda x: b + x - d)              # b + v = d, ask k + m*v
    return k + m * v


def count_easy(p: dict) -> str:
    # m1*v + k1 = m2*v + k2, tested at three values of v
    diffs = [(p["m1"] - p["m2"]) * v + (p["k1"] - p["k2"]) for v in (-3.0, 0.0, 5.0)]
    if all(abs(x) < TOL for x in diffs):
        which = "many"
    elif abs(diffs[0] - diffs[2]) < TOL:
        which = "none"
    else:
        which = "one"
    return WORDS[p["words"]][which]


def identity_easy(p: dict) -> float:
    a, c = p["a"], p["c"]
    if p["shape"] == "const":                   # a*v + L = a*v + c
        L = _root(lambda L_: (a * 3.0 + L_) - (a * 3.0 + c))
        if abs((a * -8.0 + L) - (a * -8.0 + c)) > TOL:
            raise AuditError("that constant does not make the sides agree")
        return L
    L = _root(lambda L_: (L_ * 3.0 + c) - (a * 3.0 + c))   # L*v + c = a*v + c
    if abs((L * -8.0 + c) - (a * -8.0 + c)) > 1e-6:
        raise AuditError("that coefficient does not make the sides agree")
    return L


def model_easy(p: dict) -> str:
    var, a, t = p["var"], p["a"], p["t"]
    if p["shape"] == "more_than":
        return f"{var} + {_grp(a)} = {_grp(t)}"
    if p["shape"] == "less_than":
        return f"{var} - {_grp(a)} = {_grp(t)}"
    return f"{_grp(a)}{var} = {_grp(t)}"          # times, tickets, boxes


def distribute_easy(p: dict) -> float:
    return _root(lambda x: p["a"] * (x + p["b"]) - p["c"])


# ------------------------------- math wave m1 C2: the Bluebook new kinds

def times_more(p: dict) -> float:
    # the larger is m times the smaller, and d more than it
    return _root(lambda x: p["m"] * x - x - p["d"])


def no_solution_coef(p: dict) -> float:
    if abs(p["d"]) < TOL:
        raise AuditError("with 0 on the right the equation would be an identity")
    # a*v + k*L*v = d has no solution when the v-terms cancel
    return _root(lambda L: p["a"] + p["k"] * L)


def grouped(p: dict) -> float:
    return _root(lambda x: (x + p["a"]) + p["b"] - p["c"])


def context_decrease(p: dict) -> float:
    s, r, left = p["start"], p["rate"], p["left"]
    if p["every"]:                              # 1 unit lost every r periods
        return _root(lambda u: s - u / r - left)
    return _root(lambda u: s - r * u - left)


def same_solution(p: dict) -> str:
    var = p["var"]
    if p["shape"] == "move":                    # a*v + b = d: take b off both sides
        return f"{_coef(p['a'], var)} = {_grp(p['d'] - p['b'])}"
    return f"{_sideof(p['p'], p['q'], var)} = {_grp(p['d'] / p['a'])}"


def _cents(v: float) -> str:
    return _grp(v) if abs(v - round(v)) < 1e-9 else f"{v:,.2f}"


def model_fixed_rate(p: dict) -> str:
    # the rate is paid once per unit and the fixed amount once
    return f"{_cents(p['r'])}{p['var']} + {_cents(p['f'])} = {_cents(p['total'])}"


def combined_total(p: dict) -> float:
    return _root(lambda x: x + (p["m"] * x + p["a"]) - p["total"])


def chunk_expr(p: dict) -> float:
    def inner(v):
        return p["p"] - p["q"] * v if p["lead"] else p["q"] * v + p["p"]
    v = _root(lambda x: p["a"] * inner(x) + p["b"] - (p["c"] * inner(x) + p["d"]))
    return inner(v)


def context_two_items(p: dict) -> float:
    return _root(lambda u: p["p1"] * p["n1"] + p["p2"] * u - p["total"])


# ------------------------------------------------ math wave m2: the hard tier

def hard_rate(p: dict) -> float:
    # two readings fix the rate; then the time from the start to the target
    S, t1, M, L = p["S"], p["t1"], p["M"], p["L"]
    per = (M - S) / t1
    t = _root(lambda u: S + per * u - L, 0.0, 1.0e6)
    return t - t1 if p["ask"] == "more" else t


def hard_model(p: dict) -> str:
    var = p["var"]
    if p["shape"] == "cost_rate":
        # one unit of supply covers E of the things and costs C, so each thing
        # costs C/E, and v fewer of them save the stated amount
        return f"({_grp(p['C'])}/{_grp(p['E'])}){var} = {_grp(p['cut'])}"
    each = p["price"] * (1.0 - p["fee"]) - p["make"]
    if each <= 0:
        raise AuditError("each unit would lose money")
    if abs(p["T"] / each - round(p["T"] / each)) > 1e-9:
        raise AuditError("the profit is not a whole number of units")
    return (f"({_grp(p['price'])}(1 - {_dec(p['fee'])}) - {_grp(p['make'])}){var} "
            f"= {_grp(p['T'])}")


def hard_chunk(p: dict) -> float:
    shape, a, b, c = p["shape"], p["a"], p["b"], p["c"]
    if shape == "diff":
        f = lambda x: a * (x + c) - b * (x + c) - p["d"]                # noqa: E731
    elif shape == "both":
        f = lambda x: a * (x + c) + p["e"] - (b * (x + c) + p["f"])     # noqa: E731
    else:
        f = lambda x: (x + c) / a - (x + c) / b - p["d"]                # noqa: E731
    return _root(f)


def hard_two_kinds(p: dict) -> str:
    # v of the first kind at p each and the other n - v at q each
    v, n, pp, q = p["var"], p["n"], p["p"], p["q"]
    rate, fixed = pp - q, q * n
    return _sideof(rate, fixed, v, const_first=rate < 0 < fixed)


def hard_count(p: dict) -> str:
    co, shape = p["co"], p["shape"]
    g = lambda k: co[k]                                                 # noqa: E731
    if shape == "two_left":
        lhs = lambda x: g("a") * (x + g("b")) + g("c") * (x + g("d"))   # noqa: E731
        rhs = lambda x: g("e") * x + g("k")                             # noqa: E731
    elif shape == "extra":
        lhs = lambda x: g("a") * (g("b") * x + g("c")) - g("g") * x      # noqa: E731
        rhs = lambda x: g("d") * (g("e") + g("f") * x) + g("h")          # noqa: E731
    else:
        lhs = lambda x: (g("a") * x + g("b")) / g("p")                  # noqa: E731
        rhs = lambda x: (g("c") * x + g("d")) / g("q")                  # noqa: E731
    at0, at1 = lhs(0.0) - rhs(0.0), lhs(1.0) - rhs(1.0)
    slope = at1 - at0
    which = "one" if abs(slope) > TOL else ("many" if abs(at0) < TOL else "none")
    return WORDS[p["words"]][which]


def hard_identity(p: dict) -> float:
    sg = p["sigma"]
    if p["shape"] == "over":
        a, b, d, f, c = p["a"], p["b"], p["d"], p["f"], p["c"]
        M = a / d                               # the v-terms must agree
        return _root(lambda L: b / d + sg * L / f - M * c)
    a, b, pp, q = p["a"], p["b"], p["p"], p["q"]
    M = a / pp
    return _root(lambda L: M * q + sg * L - b)


def model_context_scenario(p: dict) -> str:
    """Task 3 (lin1.model_context_alt1): the setup's start b and rate m, a stated total, and the input as the
    unknown. A growing amount is b plus m for each unit; one used up is b less m for each unit. Written with the
    rate's term first when it adds and after the start when it takes away; money that is not whole shows cents."""
    def n(v: float) -> str:
        whole = abs(v - round(v)) < 1e-9
        if p.get("money") and not whole:
            return f"{v:,.2f}"
        if whole:
            return f"{int(round(v)):,}"
        return f"{v:,.6f}".rstrip("0").rstrip(".")
    m, b, total, var = p["m"], p["b"], p["total"], p["var"]
    if m <= 0:
        raise AuditError("the rate is printed as a positive amount")
    found = _root(lambda u: b + p["sign"] * m * u - total)
    if found <= 0:
        raise AuditError("the stated total is not reached at a positive input")
    term = var if abs(m - 1) < 1e-9 else f"{n(m)}{var}"
    if p["sign"] > 0:
        return f"{term} + {n(b)} = {n(total)}"
    return f"{n(b)} - {term} = {n(total)}"


def interpret_scenario(p: dict) -> str:
    """Task 3 (lin1.interpret_coefficient_alt3): m*u + b = total finds u, so the amount is y(u) = b + m*u. Each
    printed sentence claims the coefficient m is one quantity of that model, worked out here from y: the change in
    y for one more unit, the units for y to double from y(0), y at u = 1, the units for y to grow by the total.
    Exactly one claim may come out equal to m; that sentence is the answer."""
    m, b, total = p["coef"], p["b"], p["total"]
    if m <= 0:
        raise AuditError("the amount must grow")
    u = _root(lambda v: m * v + b - total)
    if u <= 0:
        raise AuditError("the stated total is not reached at a positive input")

    def y(v):
        return b + m * v
    value = {"rate": y(1) - y(0),
             "double": _root(lambda v: y(v) - 2 * y(0)),
             "at_one": y(1),
             "reach": _root(lambda v: y(v) - y(0) - total)}
    true = [t for r, t in zip(p["roles"], p["texts"]) if abs(value[r] - m) < 1e-7]
    if len(true) != 1:
        raise AuditError(f"{len(true)} sentences are true of the number {m}")
    return true[0]


AUDITS = {
    # meeting 2026-12-07 task 5: corrected siblings re-derive as their parents do
    "lin1_chunk_alt1": chunk,
    "lin1_reciprocal_alt1": reciprocal,
    "lin1_identity_constant_alt1": identity_constant,
    "lin1_then_easy_alt1": then_easy,
    "lin1_context_two_items_alt1": context_two_items,
    "lin1_combined_total_alt1": combined_total,
    "lin1_times_more_alt1": times_more,
    "lin1_context_rate_alt1": context_rate,
    "lin1_identity_easy_alt1": identity_easy,
    "lin1_no_solution_constant_alt1": no_solution_constant,
    "lin1_percent_original_alt1": percent_original,
    "lin1_context_alt1": context,
    # task 3 group T4 scenario siblings (families/scenario.py)
    "lin1_context_alt2": context,
    "lin1_model_context_alt1": model_context_scenario,
    "lin1_interpret_alt3": interpret_scenario,
    "lin1_model_fixed_rate_alt1": model_context_scenario,      # sign +1: the rate's term plus the start
    "lin1_context_decrease_alt1": context_decrease,             # the parent's solver, "per" frame
    "lin1_hard_rate": hard_rate,
    "lin1_hard_model": hard_model,
    "lin1_hard_chunk": hard_chunk,
    "lin1_hard_two_kinds": hard_two_kinds,
    "lin1_hard_count": hard_count,
    "lin1_distribute_decimal": solve,
    "lin1_hard_identity": hard_identity,
    "lin1_times_more": times_more,
    "lin1_no_solution_coef": no_solution_coef,
    "lin1_grouped": grouped,
    "lin1_context_decrease": context_decrease,
    "lin1_same_solution": same_solution,
    "lin1_model_fixed_rate": model_fixed_rate,
    "lin1_combined_total": combined_total,
    "lin1_chunk_expr": chunk_expr,
    "lin1_context_two_items": context_two_items,
    "lin1_interpret_rate": interpret_rate,
    "lin1_interpret_revenue": interpret_revenue,
    "lin1_context_part": context_part,
    "lin1_context_rate": context_rate,
    "lin1_then_easy": then_easy,
    "lin1_count_easy": count_easy,
    "lin1_identity_easy": identity_easy,
    "lin1_model_easy": model_easy,
    "lin1_distribute_easy": distribute_easy,
    "lin1_supply_nested": supply_nested,
    "lin1_supply_fraction": supply_fraction,
    "lin1_solve": solve,
    "lin1_distribute": solve,
    "lin1_then_value": then_value,
    "lin1_chunk": chunk,
    "lin1_reciprocal": reciprocal,
    "lin1_context": context,
    "lin1_percent_original": percent_original,
    "lin1_count": count_solutions,
    "lin1_count_alt1": count_solutions,
    "lin1_identity_constant": identity_constant,
    "lin1_no_solution_constant": no_solution_constant,
    "lin1_identity_pair": identity_pair,
    "lin1_conditions": conditions,
    "lin1_zero_chunk": zero_chunk,
    "lin1_equivalent": equivalent,
    "lin1_count_mix": count_mix,
    "lin1_model_context": model_context,
    "lin1_expression": expression,
    "lin1_interpret": interpret,
}


# ------------------------------------------- task 3 wave 2 (families/scenario_w2.py)

from fractions import Fraction as _W2Q   # noqa: E402  (this section's own import, kept beside the code it serves)

def _w2_coef(v) -> str:
    """A printed coefficient: 12, 0.25, 4.5, 1,950 (decimals end where the value does)."""
    v = _W2Q(v)
    whole, frac = divmod(abs(v.numerator), v.denominator)
    text = f"{whole:,}"
    if frac:
        digits = ""
        while frac and len(digits) < 6:
            frac *= 10
            digits += str(frac // v.denominator)
            frac %= v.denominator
        if frac:
            raise AuditError(f"{v} does not end as a short decimal")
        text += "." + digits
    return ("-" if v < 0 else "") + text


def expression_alt1(p: dict) -> str:
    """lin1.expression_in_terms_alt1: a rate times the variable, or p per item for x items and q per item for the
    other n - x, which is (p - q)x + qn."""
    var = p["var"]
    if p["shape"] == "unit_rate":
        return f"{_w2_coef(_W2Q(*p['price']))}{var}"
    n, pp, q = p["n"], _W2Q(*p["p"]), _W2Q(*p["q"])
    if not pp > q:
        raise AuditError("the x items must be the dearer kind")
    return f"{_w2_coef(pp - q)}{var} + {_w2_coef(q * n)}"


AUDITS["lin1_expression_alt1"] = expression_alt1

# task 5: siblings that never print an unnamed filler (families/fillers.py)
AUDITS["lin1_distribute_alt1"] = solve
AUDITS["lin1_then_value_alt1"] = then_value


# task 3 wave 3 (families/scenario_w3.py): the count from the total re-derives as the parent's does; the original
# price is root-found from what was paid and rounded to the place the options print (the parent's hundred, or the
# dollar or ten a smaller price prints to)
def percent_original_w3(p: dict) -> str:
    kept = (1.0 - p["d1"]) * (1.0 - p["d2"])
    if kept <= 0:
        raise AuditError("the reductions leave nothing of the price")
    step = int(p["step"])
    original = _root(lambda v: v * kept - p["paid"], 0.0, 1.0e9)
    return _money(round(original / step) * step, cents=False)


AUDITS["lin1_context_two_items_alt2"] = context_two_items
AUDITS["lin1_percent_original_alt2"] = percent_original_w3

