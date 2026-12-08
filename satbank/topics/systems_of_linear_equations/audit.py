"""Independent re-derivation of every Systems answer.

Nothing here imports a template. Every system is solved by **Cramer's rule** --
two determinants formed from coefficients this file reads off the printed shape
itself -- while the generators solve by **substitution**, isolating a variable in
one equation and putting it into the other. The two routes never touch: a
template that gathers `4x − 6y = 10y + 2` wrongly, or that isolates the wrong
variable, has to be wrong twice, in two separately written pieces of code, to get
out.

The templates whose options are systems or points rather than values are
re-derived the same way: the modelling is done again from the story's numbers and
the sentence is rebuilt from whatever that derivation produces.
"""

from __future__ import annotations

from fractions import Fraction as Q

from ...audit import AuditError

TOL = 1e-9


# ------------------------------------------------------------- reading params

def _q(pair) -> Q:
    """A number as the templates pack it: [numerator, denominator]."""
    return Q(int(pair[0]), int(pair[1]))


def _row(eq) -> tuple:
    """A printed equation as the row (A, B, C) of A·x + B·y = C.

    This is the one piece of reading the generators also do, and it is written
    here from the printed layout rather than copied: `p·v = m·w + b` puts the
    w-term on the left with its sign turned over, whichever of x and y is which.
    """
    if eq[0] == "std":
        return _q(eq[1]), _q(eq[2]), _q(eq[3])
    if eq[0] != "solved":
        raise AuditError(f"unknown equation shape {eq[0]!r}")
    p, v, m, b = _q(eq[1]), eq[2], _q(eq[3]), _q(eq[4])
    return (-m, p, b) if v == "y" else (p, -m, b)


# ---------------------------------------------------------------- Cramer only

def _cramer(r1, r2) -> tuple:
    """The one point two rows share, by determinants. No elimination anywhere."""
    (a1, b1, c1), (a2, b2, c2) = r1, r2
    det = a1 * b2 - a2 * b1
    if det == 0:
        raise AuditError("the two equations do not meet at a single point")
    return (c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det


def _asked(ask: str, x: Q, y: Q, k: Q) -> Q:
    if ask == "x":
        return x
    if ask == "y":
        return y
    if ask == "sum":
        return x + y
    if ask == "diff":
        return x - y
    if ask == "prod":
        return x * y
    if ask == "kx":
        return k * x
    if ask == "k_sum":
        return k * x + k * y
    raise AuditError(f"unknown quantity {ask!r}")


# --------------------------------------------------------- printing, redone

def _n(f, style: str = "frac") -> str:
    """A number as an option prints it. Commas and the shape of the minus sign
    are the normaliser's business, so neither is used here."""
    f = Q(f)
    if f.denominator == 1:
        return str(f.numerator)
    if style == "dec":
        d, twos, fives = f.denominator, 0, 0
        while d % 2 == 0:
            d //= 2
            twos += 1
        while d % 5 == 0:
            d //= 5
            fives += 1
        if d == 1:
            places = max(twos, fives)
            return ("-" if f < 0 else "") + f"{float(abs(f)):.{places}f}"
    return f"{f.numerator}/{f.denominator}"


def _term(c, v: str, style: str = "frac") -> str:
    c = Q(c)
    if c == 1:
        return v
    if c == -1:
        return "-" + v
    if c.denominator != 1 and style != "dec":
        return ("-" if c < 0 else "") + f"({abs(c.numerator)}/{c.denominator}){v}"
    return f"{_n(c, style)}{v}"


def _sum(parts: list) -> str:
    out = parts[0]
    for p in parts[1:]:
        out += f" - {p[1:]}" if p.startswith("-") else f" + {p}"
    return out


def _lin(a, b, vx: str, vy: str, style: str = "frac") -> str:
    parts = [_term(c, v, style) for c, v in ((Q(a), vx), (Q(b), vy)) if Q(c) != 0]
    return _sum(parts) if parts else "0"


def _eq(a, b, c, vx="x", vy="y", style="frac") -> str:
    return f"{_lin(a, b, vx, vy, style)} = {_n(c, style)}"


def _both(e1: str, e2: str) -> str:
    return f"{e1}, {e2}"


def _point(x, y) -> str:
    return f"({_n(x)}, {_n(y)})"


# ------------------------------------------------------------- the solvers

def standard(p: dict) -> float:
    x, y = _cramer(_row(p["e1"]), _row(p["e2"]))
    return float(_asked(p["ask"], x, y, _q(p["k"])))


def pair(p: dict) -> str:
    x, y = _cramer(_row(p["e1"]), _row(p["e2"]))
    return _point(x, y)


def chunk(p: dict) -> float:
    """x + y = S and k(x + y) + m·y = T, read as two rows and solved by Cramer."""
    total, mult = _q(p["total"]), _q(p["mult"])
    coefy, grand = _q(p["coefy"]), _q(p["grand"])
    x, y = _cramer((Q(1), Q(1), total), (mult, mult + coefy, grand))
    return float(x if p["ask"] == "x" else y)


def graph(p: dict):
    m1, b1 = _q(p["m1"]), _q(p["b1"])
    m2, b2 = _q(p["m2"]), _q(p["b2"])
    x, y = _cramer((-m1, Q(1), b1), (-m2, Q(1), b2))
    if p["ask"] == "pair":
        return _point(x, y)
    return _both(_eq(0, 1, y), _eq(1, 0, x))


def model_purchase(p: dict) -> str:
    """Two buyers, so two equations: counts as coefficients, money on the right."""
    vx, vy = p["vx"], p["vy"]
    return _both(_eq(p["p1"], p["q1"], p["t1"], vx, vy),
                 _eq(p["p2"], p["q2"], p["t2"], vx, vy))


def model_total(p: dict) -> str:
    """One equation counts the items, the other adds up what they cost."""
    vx, vy, style = p["vx"], p["vy"], p["style"]
    count = _eq(1, 1, p["n"], vx, vy)
    value = _eq(_q(p["p"]), _q(p["q"]), p["t"], vx, vy, style)
    return _both(count, value) if p["order"] == "count_first" else _both(value, count)


def model_total_alt1(p: dict) -> str:
    """model_total with the money total packed as [numerator, denominator] (it may carry cents)."""
    return model_total(dict(p, t=_q(p["t"])))


def model_relation(p: dict) -> str:
    vx, vy = p["vx"], p["vy"]
    if p["shape"] == "times_total":
        k, total = Q(p["k"]), Q(p["total"])
        first = f"{vx} = {vy}" if k == 1 else f"{vx} = {_n(k)}{vy}"
        return _both(first, _eq(1, 1, total, vx, vy))
    k, add, gap = Q(p["k"]), Q(p["add"]), Q(p["gap"])
    left = f"x + {_n(add)} = " + ("y" if k == 1 else f"{_n(k)}y")
    return _both(left, f"y = x - {_n(gap)}")


def infinite_constant(p: dict) -> float:
    """Every point in common means both Cramer determinants vanish."""
    a, b, c, k = _q(p["a"]), _q(p["b"]), _q(p["c"]), _q(p["k"])
    if a * (k * b) - (k * a) * b != 0:
        raise AuditError("the two left sides are not proportional")
    # a·L − (k·a)·c = 0 is the determinant that has to vanish for consistency
    if a == 0:
        raise AuditError("no x-term to compare")
    return float((k * a) * c / a)


def infinite_normalized(p: dict) -> float:
    if p["shape"] == "scaled_standard":
        pp, r = _q(p["p"]), _q(p["r"])
        if r == 0:
            raise AuditError("the first equation has no y-term to match")
        # rows (p, r, s) and (A, 1, C): p·1 − A·r = 0
        return float(pp / r)
    m, b = _q(p["m"]), _q(p["b"])
    # rows (−m, 1, b) and (−M, 1, B): the determinant forces M = m, and then the
    # consistency determinant forces B = b
    return float(b if p["ask"] == "b" else m)


def no_solution_slope(p: dict) -> float:
    m, b1, b2 = _q(p["m"]), _q(p["b1"]), _q(p["b2"])
    if b1 == b2:
        raise AuditError("those two lines would coincide, not miss")
    return float(m)


def no_solution_gathered(p: dict) -> float:
    """α·x + β·y = δ and φ·x + τ·y = η are parallel when α·τ − φ·β = 0."""
    alpha, beta = _q(p["alpha"]), _q(p["beta"])
    delta, phi, eta = _q(p["delta"]), _q(p["phi"]), _q(p["eta"])
    if alpha == 0:
        raise AuditError("no x-term to compare")
    tau = phi * beta / alpha
    if alpha * eta - phi * delta == 0:
        raise AuditError("the two equations are consistent, so the system is not empty")
    return float(tau if p["shape"] == "x_first" else -tau)


def pick_none(p: dict) -> str:
    """Rebuild the system with the named solution set, after checking it has it.

    Two rows are parallel when their coefficient determinant vanishes; they are
    the same line when the two constant determinants vanish as well. That test
    decides which of the two shapes the sentence is asking for.
    """
    vx, vy, outcome = p["vx"], p["vy"], p["outcome"]
    if p["style"] == "slope_intercept":
        m, b, d = _q(p["m"]), _q(p["b"]), _q(p["d"])
        if b == d:
            raise AuditError("those two equations describe one line")
        line = lambda mm, bb, pp=Q(1): (                                  # noqa: E731
            _term(pp, vy) + " = " + _sum([_term(mm, vx)] + ([_n(bb)] if bb else [])))
        if outcome == "none":
            return _both(line(m, b), line(m, d))
        return _both(line(m, b), line(2 * m, 2 * b, Q(2)))
    a, b, c = _q(p["m"]), _q(p["b"]), _q(p["c"])
    k, d = _q(p["k"]), _q(p["d"])
    if a * (k * b) - (k * a) * b != 0:
        raise AuditError("those two rows are not parallel")
    if outcome == "none":
        if a * d - (k * a) * c == 0:
            raise AuditError("the two equations are consistent, so the system is not "
                             "empty")
        return _both(_eq(a, b, c, vx, vy), _eq(k * a, k * b, d, vx, vy))
    return _both(_eq(a, b, c, vx, vy), _eq(k * a, k * b, k * c, vx, vy))


def other_equation(p: dict) -> str:
    a, b, c, d = _q(p["a"]), _q(p["b"]), _q(p["c"]), _q(p["d"])
    g = Q(p["g"])
    if a % g or b % g or c % g:
        raise AuditError("the stated factor does not divide every term")
    if d == c / g:
        raise AuditError("that is the given line itself, so the system is not empty")
    return _eq(a / g, b / g, d)


def count_points(p: dict) -> float:
    m1, b1 = _q(p["m1"]), _q(p["b1"])
    m2, b2 = _q(p["m2"]), _q(p["b2"])
    det = (-m1) * Q(1) - (-m2) * Q(1)
    if det != 0:
        return 1.0
    if b1 == b2:
        raise AuditError("one line written twice has no countable answer")
    return 0.0


def count_points_alt1(p: dict) -> str:
    """Lines p·y = m·x + b: by determinant, then by the constants if it vanishes."""
    r1 = (-_q(p["m1"]), _q(p["p1"]), _q(p["b1"]))
    r2 = (-_q(p["m2"]), _q(p["p2"]), _q(p["b2"]))
    if r1[0] * r2[1] - r2[0] * r1[1] != 0:
        return "Exactly one"
    # parallel rows: one line exactly when the constants scale with them
    return "Infinitely many" if r1[1] * r2[2] == r2[1] * r1[2] else "Zero"


def unknown_coef(p: dict) -> float:
    c1, c2, k = _q(p["c1"]), _q(p["c2"]), _q(p["k"])
    if p["shape"] == "pair_ab":
        p2, x0 = _q(p["p2"]), _q(p["x0"])
        # unknowns (a, u) with u = b·y: x0·a + u = c1 and 0·a + k·u = c2 − p2·x0
        a, _u = _cramer((x0, Q(1), c1), (Q(0), k, c2 - p2 * x0))
        return float(a)
    p1, p2, y0 = _q(p["p1"]), _q(p["p2"]), _q(p["y0"])
    # unknowns (x, w): p1·x + (k·y0)·w = c1 and p2·x + (k·y0)·w = c2
    _x, w = _cramer((p1, k * y0, c1), (p2, k * y0, c2))
    return float(w)


def all_points(p: dict) -> str:
    a, b, c, k = _q(p["a"]), _q(p["b"]), _q(p["c"]), _q(p["k"])
    var = p["var"]
    if a * (k * b) - (k * a) * b != 0 or a * (k * c) - (k * a) * c != 0:
        raise AuditError("the two equations are not one line")
    if b == 0:
        raise AuditError("with no y-term the line is vertical")
    return f"({var}, {_frac_term(-a, b, var)} + {_n(c / b)})"


def _frac_term(n, d, var: str) -> str:
    """The coefficient printed as one fraction, the way the source prints it."""
    f = Q(n) / Q(d)
    head = var if abs(f.numerator) == 1 else f"{abs(f.numerator)}{var}"
    body = head if f.denominator == 1 else f"{head}/{f.denominator}"
    return ("-" if f < 0 else "") + body


def purchase_solve(p: dict) -> float:
    if p["shape"] == "count_value":
        n, pp, qq, t = _q(p["n"]), _q(p["p"]), _q(p["q"]), _q(p["t"])
        x, y = _cramer((Q(1), Q(1), n), (pp, qq, t))
        if p["ask"] == "first":
            return float(x)
        if p["ask"] == "second":
            return float(y)
        return float(pp * x)
    p1, q1, t1 = _q(p["p1"]), _q(p["q1"]), _q(p["t1"])
    p2, q2, t2 = _q(p["p2"]), _q(p["q2"]), _q(p["t2"])
    _r, b = _cramer((p1, q1, t1), (p2, q2, t2))
    return float(b)


def relation_pair(p: dict) -> float:
    k, d, g = _q(p["k"]), _q(p["d"]), _q(p["g"])
    # unknowns (first, second): first − k·second = d, and first ± second = g
    second_sign = Q(1) if p["link"] == "sum" else Q(-1)
    first, second = _cramer((Q(1), -k, d), (Q(1), second_sign, g))
    return float(first if p["ask"] == "first" else second)


def two_rates(p: dict) -> float:
    v1, v2 = _q(p["v1"]), _q(p["v2"])
    m, k = _q(p["m"]), _q(p["k"])
    if v1 == 0 or v2 == 0:
        raise AuditError("a leg with no speed takes no time")
    # unknowns (slow, fast): slow + fast = m, and fast/v2 − k·slow/v1 = 0
    _slow, fast = _cramer((Q(1), Q(1), m), (-k / v1, Q(1) / v2, Q(0)))
    return float(fast)


def purchase_easy(p: dict) -> float:
    # unknowns (first, second): first + second = n, and p·first + q·second = t
    n, pp, qq, t = _q(p["n"]), _q(p["p"]), _q(p["q"]), _q(p["t"])
    first, second = _cramer((Q(1), Q(1), n), (pp, qq, t))
    if first <= 0 or second <= 0 or first.denominator != 1 or second.denominator != 1:
        raise AuditError("the counts are not positive whole numbers")
    return float(first if p["ask"] == "first" else second)


# ----------------------------------------- Bluebook kinds (wave m1, item C2)

def _packed_row(eq, u: str, v: str) -> tuple:
    """A packed [left terms, right terms] equation as the row (A, B, C).

    Read here from the packing itself: a term is [[num, den], letter or None];
    a letter's coefficient counts plus on the left and minus on the right, a
    bare number the other way round.
    """
    A = B = C = Q(0)
    for sgn, terms in ((1, eq[0]), (-1, eq[1])):
        for c, w in terms:
            c = _q(c) * sgn
            if w is None:
                C -= c
            elif w == u:
                A += c
            elif w == v:
                B += c
            else:
                raise AuditError(f"a third letter {w!r} in a two-letter system")
    return A, B, C


def arranged(p: dict):
    u, v = p["u"], p["v"]
    a, b = _cramer(_packed_row(p["e1"], u, v), _packed_row(p["e2"], u, v))
    ask = p["ask"]
    if ask == "pair":
        return _point(a, b)
    if ask == u:
        return float(a)
    if ask == v:
        return float(b)
    if ask == "kx":
        return float(_q(p["k"]) * a)
    raise AuditError(f"unknown quantity {ask!r}")


def graph_value(p: dict) -> float:
    x, y = _cramer((-_q(p["m1"]), Q(1), _q(p["b1"])), (-_q(p["m2"]), Q(1), _q(p["b2"])))
    return float(x if p["ask"] == "x" else y)


def graph_third(p: dict) -> str:
    x, y = _cramer((-_q(p["m1"]), Q(1), _q(p["b1"])), (-_q(p["m2"]), Q(1), _q(p["b2"])))
    A, B, C = _q(p["A"]), _q(p["B"]), _q(p["C"])
    # two crossing lines share one point; the third keeps it or loses it
    return "Exactly one" if A * x + B * y == C else "Zero"


def bracket_pair(p: dict) -> float:
    kk, c1, c2 = _q(p["kk"]), _q(p["c1"]), _q(p["c2"])
    # unknowns (U, W) = (x + h, y + j): U − kk·W = c1 and U + kk·W = c2
    U, W = _cramer((Q(1), -kk, c1), (Q(1), kk, c2))
    return float(_q(p["mult"]) * (U if p["ask"] == "x_br" else W))


def _ftimes(f, inner: str) -> str:
    return f"{_n(f)}({inner})"


def _plus(head: str, b) -> str:
    b = Q(b)
    if b == 0:
        return head
    return f"{head} - {_n(-b)}" if b < 0 else f"{head} + {_n(b)}"


def partner(p: dict) -> str:
    outcome, shape = p["outcome"], p["shape"]
    if shape == "roman":
        a, bb, c = _q(p["a"]), _q(p["bb"]), _q(p["c"])
        ok = []
        for A, B, C in p["rows"]:
            A, B, C = _q(A), _q(B), _q(C)
            crosses = a * B - A * bb != 0
            same = not crosses and a * C - A * c == 0 and bb * C - B * c == 0
            ok.append({"some": crosses or same, "none": not crosses and not same,
                       "many": same, "one": crosses}[outcome])
        return {(True, False): "I only", (False, True): "II only",
                (True, True): "I and II", (False, False): "Neither I nor II"}[tuple(ok)]
    m, b, f, d = _q(p["m"]), _q(p["b"]), _q(p["f"]), _q(p["d"])
    given = (-m, Q(1), b)
    if shape == "scaled":
        mx = _term(m, "x")
        inner = _plus(mx, b)
        cands = [((-f * m, Q(1), b), f"y = {_plus(_ftimes(f, mx), b)}"),
                 ((-f * m, Q(1), f * b), f"y = {_ftimes(f, inner)}"),
                 ((-f * m, f, b), f"{_ftimes(f, 'y')} = {_plus(_ftimes(f, mx), b)}"),
                 ((-f * m, f, f * b), f"{_ftimes(f, 'y')} = {_ftimes(f, inner)}")]
    else:
        cands = [((-m, Q(1), b), _eq(-m, 1, b)), ((-m, Q(1), d), _eq(-m, 1, d)),
                 ((-2 * m, Q(1), 2 * b), _eq(-2 * m, 1, 2 * b)),
                 ((-2 * m, Q(1), b), _eq(-2 * m, 1, b))]
    hits = []
    for (A, B, C), text in cands:
        det = given[0] * B - A * given[1]
        cons = given[0] * C - A * given[2] == 0 and given[1] * C - B * given[2] == 0
        if (outcome == "many" and det == 0 and cons) or \
                (outcome == "none" and det == 0 and not cons):
            hits.append(text)
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} candidate equations give {outcome!r}")
    return hits[0]


def all_points_y(p: dict) -> str:
    a, b, c, k = _q(p["a"]), _q(p["b"]), _q(p["c"]), _q(p["k"])
    var = p["var"]
    if a * (k * b) - (k * a) * b != 0 or a * (k * c) - (k * a) * c != 0:
        raise AuditError("the two equations are not one line")
    if a == 0:
        raise AuditError("with no x-term the line is horizontal")
    return f"({_frac_term(-b, a, var)} + {_n(c / a)}, {var})"


def split_total(p: dict) -> float:
    g, k, d = _q(p["g"]), _q(p["k"]), _q(p["d"])
    # unknowns (x, y): x + y = g and x − k·y = d
    x, y = _cramer((Q(1), Q(1), g), (Q(1), -k, d))
    return float(x if p["ask"] == "x" else y)


# ------------------------------------- wave m2 D (families/depth.py)

def _whole_pair(r1, r2) -> tuple:
    """The story's two quantities, which have to be positive whole numbers."""
    x, y = _cramer(r1, r2)
    if x <= 0 or y <= 0 or x.denominator != 1 or y.denominator != 1:
        raise AuditError("the story's quantities are not positive whole numbers")
    return x, y


def relation_med(p: dict) -> str:
    """Each stated relation, written as an equation from the story's numbers."""
    vx, vy, k = p["vx"], p["vy"], _q(p["k"])
    a, b = _q(p["a"]), _q(p["b"])
    kv = f"{_n(k)}{vy}"
    if p["shape"] == "times_plus":          # vx is a more than k times vy; total b
        _whole_pair((Q(1), -k, a), (Q(1), Q(1), b))
        return _both(f"{vx} = {kv} + {_n(a)}", _eq(1, 1, b, vx, vy))
    if p["shape"] == "times_diff":          # vx is k times vy, and b more than it
        _whole_pair((Q(1), -k, Q(0)), (Q(1), Q(-1), b))
        return _both(f"{vx} = {kv}", _eq(1, -1, b, vx, vy))
    if p["shape"] == "sum_times":           # vx + a is k times vy; vy is b less
        _whole_pair((Q(1), -k, -a), (Q(-1), Q(1), -b))
        return _both(f"{vx} + {_n(a)} = {kv}", f"{vy} = {vx} - {_n(b)}")
    raise AuditError(f"unknown shape {p['shape']!r}")


def total_med(p: dict) -> str:
    """A count equation and a value equation; a penalty enters with a minus, and
    a dollar total is counted in cents."""
    vx, vy = p["vx"], p["vy"]
    rate1, rate2, n, t = _q(p["p"]), _q(p["q"]), _q(p["n"]), _q(p["t"])
    if p["shape"] in ("penalty", "times_minus"):
        rate2 = -rate2
    elif p["shape"] != "cents":
        raise AuditError(f"unknown shape {p['shape']!r}")
    _whole_pair((Q(1), Q(1), n), (rate1, rate2, t))
    return _both(_eq(1, 1, n, vx, vy), _eq(rate1, rate2, t, vx, vy))


def relation_easy(p: dict) -> float:
    # unknowns (larger, smaller): larger − k·smaller = 0 and larger + smaller = g
    big, small = _whole_pair((Q(1), -_q(p["k"]), Q(0)), (Q(1), Q(1), _q(p["g"])))
    return float(big if p["ask"] == "first" else small)


def model_purchase_alt1(p: dict) -> str:
    """model_purchase with the two money totals packed as [numerator, denominator] (prices may carry cents),
    the two equations joined by "and"."""
    vx, vy, style = p["vx"], p["vy"], p["style"]
    return f'{_eq(p["p1"], p["q1"], _q(p["t1"]), vx, vy, style)} and {_eq(p["p2"], p["q2"], _q(p["t2"]), vx, vy, style)}'


AUDITS = {
    "sys_standard": standard,
    "sys_substitution": standard,
    "sys_pair": pair,
    "sys_chunk": chunk,
    "sys_graph": graph,
    "sys_model_purchase": model_purchase,
    "sys_model_total": model_total,
    "sys_model_relation": model_relation,
    "sys_infinite_constant": infinite_constant,
    "sys_infinite_normalized": infinite_normalized,
    "sys_no_solution_slope": no_solution_slope,
    "sys_no_solution_gathered": no_solution_gathered,
    "sys_pick_none": pick_none,
    "sys_other_equation": other_equation,
    "sys_count_points": count_points,
    "sys_unknown_coef": unknown_coef,
    "sys_all_points": all_points,
    "sys_purchase_solve": purchase_solve,
    "sys_relation_pair": relation_pair,
    "sys_two_rates": two_rates,
    "sys_two_rates_alt1": two_rates,
    "sys_two_rates_alt2": two_rates,
    "sys_purchase_easy": purchase_easy,
    "sys_arranged": arranged,
    "sys_eliminate": arranged,
    "sys_graph_value": graph_value,
    "sys_graph_third": graph_third,
    "sys_bracket_pair": bracket_pair,
    "sys_partner": partner,
    "sys_all_points_y": all_points_y,
    "sys_no_solution_scattered": no_solution_gathered,
    "sys_split_total": split_total,
    "sys_graph_med": graph,
    "sys_relation_med": relation_med,
    "sys_total_med": total_med,
    "sys_relation_easy1": relation_easy,
    "sys_relation_easy1_alt1": relation_easy,
    # meeting 2026-12-07 task 5: corrected siblings (families/corrected.py)
    "sys_standard_alt1": standard,
    "sys_substitution_alt1": standard,
    "sys_pair_alt1": pair,
    "sys_all_points_alt1": all_points,
    "sys_count_points_alt1": count_points_alt1,
    "sys_graph_value_alt1": graph_value,
    "sys_purchase_easy_alt1": purchase_easy,
    "sys_relation_pair_alt1": relation_pair,
    # meeting 2026-12-07 task 3 group T8: scenario siblings (families/scenario_t8.py)
    "sys_relation_pair_alt2": relation_pair,
    "sys_model_total_alt1": model_total_alt1,
    "sys_relation_easy1_alt2": relation_easy,
    "sys_model_relation_alt1": model_relation,
    # task 3 wave 3 (W3g): scenario siblings; purchase_solve_alt1 is the parent's count_value shape
    "sys_purchase_solve_alt1": purchase_solve,
    "sys_model_purchase_alt1": model_purchase_alt1,
}
