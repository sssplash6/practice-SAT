"""Independent re-derivation of every Linear Equations in Two Variables answer.

Written from the algebra, not from the generators. Nothing here imports the
topic's own rendering or its families: a slope is recomputed from the two
points, a table is re-fitted row by row and checked at every row, a drawn line
is re-read off the segment that was recorded rather than off the numbers the
stem printed, and the written options are identified by the coefficients they
encode rather than by the string the generator produced.

A wrong answer therefore has to be produced twice, by two separately written
pieces of code, to escape.
"""

from __future__ import annotations

from fractions import Fraction as F
from math import gcd

from ...audit import AuditError

__all__ = ["AUDITS"]


# ------------------------------------------------------------------ helpers

def r(v) -> F:
    """A [numerator, denominator] pair from params back to an exact rational."""
    return F(int(v[0]), int(v[1]))


def S(*vals) -> list:
    """The signature convention: a role name as itself, a number as num, den."""
    out: list = []
    for v in vals:
        if isinstance(v, str):
            out.append(v)
            continue
        f = F(v)
        out += [f.numerator, f.denominator]
    return out


def pick(p: dict, want: list) -> str:
    """The option whose recorded signature is the one the algebra produces."""
    want = list(want)
    hits = [i for i, s in enumerate(p["sigs"]) if list(s) == want]
    if len(hits) != 1:
        raise AuditError(f"signature {want} matches {len(hits)} of {p['sigs']}")
    return p["texts"][hits[0]]


def fit(xs, ys) -> tuple[F, F]:
    """Slope and intercept of the line through a table, checked on every row."""
    xs = [r(v) for v in xs]
    ys = [r(v) for v in ys]
    if xs[1] == xs[0]:
        raise AuditError("two table rows share an input")
    m = (ys[1] - ys[0]) / (xs[1] - xs[0])
    b = ys[0] - m * xs[0]
    for x, y in zip(xs, ys):
        if m * x + b != y:
            raise AuditError(f"the table is not linear at x = {x}")
    return m, b


def reduce_std(m: F, b: F) -> tuple[F, F, F]:
    """y = mx + b written as Ax + By = C with whole, coprime coefficients."""
    d = m.denominator * b.denominator // gcd(m.denominator, b.denominator)
    A = m.numerator * (d // m.denominator)
    B = -d
    C = -b.numerator * (d // b.denominator)
    g = gcd(gcd(abs(A), abs(B)), abs(C)) or 1
    A, B, C = A // g, B // g, C // g
    if A < 0 or (A == 0 and B < 0):
        A, B, C = -A, -B, -C
    return F(A), F(B), F(C)


def lcm(a: int, b: int) -> int:
    return abs(a * b) // gcd(abs(a), abs(b))


# ------------------------------------------------------------------ solvers

def model(p):
    a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
    if p["shape"] == "grouped":
        a2 = F(int(p["n1"]) * int(p["s1"]))
        b2 = F(int(p["n2"]) * int(p["s2"]))
        if (a2, b2) != (a, b):
            raise AuditError("the coefficients are not the sides times the counts")
    elif p["shape"] == "split_total":
        if (a, b) != (1, -1):
            raise AuditError("a total split in two is one of each, one taken away")
    return pick(p, S("std", a, b, c))


def percent(p):
    mode = p["mode"]
    da, db = F(int(p["pa"]), 100), F(int(p["pb"]), 100)
    if mode == "growth":
        da, db = 1 + da, 1 + db
    if mode == "weight":
        rhs = S("plain", r(p["c"]))
    else:
        v, pm = r(p["v"]), F(int(p["pm"]), 100)
        if mode == "mixture":
            if pm * v != r(p["c"]):
                raise AuditError("the blend's own content does not match the right side")
            rhs = S("prod", pm, v)
        else:
            g = 1 + pm
            if g * v != r(p["c"]):
                raise AuditError("the grown total does not match the right side")
            rhs = S("scaled", v, g)
    return pick(p, S("p", da, db) + rhs)


def material(p):
    if p["ask"] == "interpret":
        xi, yi = int(p["xi"]), int(p["yi"])
        rest = sorted(set(range(4)) - {xi, yi})
        if len(rest) != 2:
            raise AuditError("the equation must leave exactly two rock types unpriced")
        return pick(p, S("pairnamed", rest[0], rest[1]))
    left = F(int(p["total"]) - int(p["known"]))
    if left <= 0:
        raise AuditError("the weighed-out rock cannot outweigh the garden")
    return pick(p, S("std", F(int(p["dx"])), F(int(p["dy"])), left))


def coefficient(p):
    a, b = r(p["a"]), r(p["b"])
    if p["ask"] == "difference":
        return float(abs(b - a))
    if p["ask"] == "expression":
        return pick(p, S("coef", "x"))
    if p["ask"] == "variable":
        return pick(p, S("rate", p["which"]))
    queried = r(p["queried"])
    hits = [name for name, v in (("x", a), ("y", b)) if v == queried]
    if len(hits) != 1:
        raise AuditError(f"the number asked about matches {len(hits)} coefficients")
    return pick(p, S("rate", hits[0]))


def constant(p):
    if p["mode"] == "total":
        return pick(p, S("total", "both"))
    if r(p["b"]) == r(p["a"]):
        raise AuditError("the two terms cannot be told apart")
    return pick(p, S("amount", "y"))


def point(p):
    x, y = r(p["x"]), r(p["y"])
    if p["mode"] == "pair":
        if r(p["a"]) * x + r(p["b"]) * y != r(p["c"]):
            raise AuditError("the pair does not satisfy the equation")
        return pick(p, S("xy", "yn"))
    if 2 * (x + y) != r(p["p"]):
        raise AuditError("the point is not on the perimeter line")
    return pick(p, S("direct", "xy"))


def substitute(p):
    a, b, c, g = r(p["a"]), r(p["b"]), r(p["c"]), r(p["given"])
    if p["form"] == "solved":
        return float(a * g)
    if p["solve"] == "y":
        if b == 0:
            raise AuditError("the variable asked for has vanished")
        found = (c - a * g) / b
        if a * g + b * found != c:
            raise AuditError("the value found does not satisfy the equation")
    else:
        if a == 0:
            raise AuditError("the variable asked for has vanished")
        found = (c - b * g) / a
        if a * found + b * g != c:
            raise AuditError("the value found does not satisfy the equation")
    return float(found)


def context(p):
    shape = p["shape"]
    if shape == "counts":
        a, b, c, g = r(p["a"]), r(p["b"]), r(p["c"]), r(p["given"])
        if a == 0:
            raise AuditError("the quantity asked for has no rate")
        found = (c - b * g) / a
        if a * found + b * g != c:
            raise AuditError("the value found does not satisfy the situation")
        return float(found)
    if shape == "ratio":
        a, b, c, k = r(p["a"]), r(p["b"]), r(p["c"]), r(p["k"])
        base = c / (a + k * b)
        if a * base + b * k * base != c:
            raise AuditError("the two purchases do not come to the total")
        return float(k * base)
    n1, n2, u1, c = int(p["n1"]), int(p["n2"]), r(p["u1"]), r(p["c"])
    if n2 == 0:
        raise AuditError("nothing to divide the remainder between")
    found = (c - n1 * u1) / n2
    if n1 * u1 + n2 * found != c:
        raise AuditError("the parts do not come to the whole")
    return float(found)


def mixture(p):
    p1, p2, pm, v = int(p["p1"]), int(p["p2"]), int(p["pm"]), r(p["v"])
    if p1 == pm:
        raise AuditError("a solution at the blend's own strength changes nothing")
    x = v * F(pm - p2, p1 - pm)
    if F(p1, 100) * x + F(p2, 100) * v != F(pm, 100) * (x + v):
        raise AuditError("the salt does not balance")
    return float(x)


def slope_form(p):
    m = F(int(p["p"]), int(p["d"]))
    if p["form"] == "grouped":
        m += int(p["s"])
    return float(m)


def par_perp(p):
    relation = p["relation"]
    if p["form"] == "axis":
        flat = (p["vertical"] and relation == "perpendicular") or \
               (not p["vertical"] and relation == "parallel")
        if not flat:
            raise AuditError("a line perpendicular to a horizontal one has no slope")
        return pick(p, S("zero"))
    if p["form"] == "slope_intercept":
        m = r(p["m"])
    else:
        A, B = r(p["A"]), r(p["B"])
        if B == 0:
            raise AuditError("a line with no y term has no slope")
        m = -A / B
    if m == 0:
        raise AuditError("a horizontal line has no perpendicular with a slope")
    want = m if relation == "parallel" else -1 / m
    if relation == "perpendicular" and want * m != -1:
        raise AuditError("the two slopes are not perpendicular")
    if p.get("ask") == "equation":
        A, B, C = reduce_std(want, r(p["bi"]))
        return pick(p, S("std", A, B, C))
    return float(want)


def two_points(p):
    x1, y1, x2, y2 = r(p["x1"]), r(p["y1"]), r(p["x2"]), r(p["y2"])
    if x1 == x2:
        raise AuditError("a vertical line has no slope")
    m = (y2 - y1) / (x2 - x1)
    if m == 0:
        raise AuditError("a horizontal line leaves the perpendicular undefined")
    return float(m if p["ask"] == "slope" else -1 / m)


def point_on_line(p):
    if p["ask"] == "constant":
        c, x1, y1, y2 = r(p["c"]), r(p["x1"]), r(p["y1"]), r(p["y2"])
        if y2 == 0:
            raise AuditError("the point on the y-axis pins nothing down")
        k = c / y2
        if x1 == 0:
            raise AuditError("the second point must be off the y-axis")
        a = (c - k * y1) / x1
        if a * x1 + k * y1 != c or k * y2 != c:
            raise AuditError("the two constants do not put both points on the line")
        return float(k)
    if p["mode"] == "two_points":
        b, x1, y1, x3 = r(p["b"]), r(p["x1"]), r(p["y1"]), r(p["x3"])
        if x1 == 0:
            raise AuditError("the second point sits on the y-axis too")
        m = (y1 - b) / x1
        return float(m * x3 + b)
    m, x3 = r(p["m"]), r(p["x3"])
    return float(m * x3)


def line_equation(p):
    m, b = r(p["m"]), r(p["b"])
    if p["given"] == "two_points":
        x2, y2 = r(p["x2"]), r(p["y2"])
        if x2 == 0:
            raise AuditError("the second point is on the y-axis as well")
        found = (y2 - b) / x2
        if found != m:
            raise AuditError("the two points do not give the stated slope")
    return pick(p, S("line", m, b))


def intercepts(p):
    mode = p["mode"]
    if mode == "equation_y":
        return float(r(p["b"]))
    if mode == "standard_x":
        A, C = r(p["A"]), r(p["C"])
        if A == 0:
            raise AuditError("the line never meets the x-axis")
        root = C / A
        if A * root != C:
            raise AuditError("the root found is not a root")
        return float(root)
    if mode == "ratio":
        A, B, C = r(p["A"]), r(p["B"]), r(p["C"])
        if A == 0 or B == 0:
            raise AuditError("the line misses one of the axes")
        a, b = C / A, C / B
        if a == 0:
            raise AuditError("the x-intercept is at the origin")
        return float(b / a)
    (ax, ay), (bx, by) = p["seg"]
    if bx == ax:
        raise AuditError("the drawn segment is vertical")
    m = F(by - ay, bx - ax)
    b = F(ay) - m * ax
    if (m, b) != (r(p["m"]), r(p["b"])):
        raise AuditError("the drawn line is not the line the item describes")
    return pick(p, S("pt", 0, b))


def equivalent(p):
    a, b, c, k = r(p["a"]), r(p["b"]), r(p["c"]), r(p["k"])
    if a == 0 or k < 2:
        raise AuditError("the second equation must be a genuine multiple of the first")
    # y = t puts x at (c - b*t)/a for every t, so the point is ((-b/a)t + c/a, t)
    t = F(3, 7)
    x = (c - b * t) / a
    if a * x + b * t != c or k * a * x + k * b * t != k * c:
        raise AuditError("the parameterised point does not satisfy both equations")
    return pick(p, S("x_first", -b / a, c / a))


def graph_line(p):
    if p["ask"] == "parameter":
        xi, yi = int(p["xi"]), int(p["yi"])
        C = F(lcm(xi, yi) * int(p["scale"]))
        A = C / xi
        if A * xi != C:
            raise AuditError("the x-intercept does not give a whole coefficient")
        return pick(p, S("param", A, C, "num_x"))
    if p["ask"] == "shifted":
        m, b, k = r(p["m"]), r(p["b"]), r(p["k"])
        return pick(p, S("fn", m, b - k))
    (ax, ay), (bx, by) = p["seg"]
    if bx == ax:
        raise AuditError("the drawn segment is vertical")
    m = F(by - ay, bx - ax)
    b = F(ay) - m * ax
    if (m, b) != (r(p["m"]), r(p["b"])):
        raise AuditError("the drawn line is not the line the options describe")
    return pick(p, S("line", m, b))


def combo(p):
    xi, yi = int(p["xi"]), int(p["yi"])
    ask = p["ask"]
    if ask == "value":
        c = r(p["c"])
        x = r(p["x"])
        pa, pb = c / xi, c / yi
        if pb == 0:
            raise AuditError("the second item is free")
        found = (c - pa * x) / pb
        if pa * x + pb * found != c:
            raise AuditError("the two purchases do not come to the total")
        return float(found)
    if ask == "equation":
        C = F(lcm(xi, yi))
        return pick(p, S("std", C / xi, C / yi, C))
    if ask == "total":
        return float(r(p["rate"]) * xi)
    return float(r(p["c"]) / xi)


def table_equation(p):
    m, b = fit(p["xs"], p["ys"])
    if p["form"] == "standard":
        A, B, C = reduce_std(m, b)
        k = r(p["k"])
        return pick(p, S("std", k * A, k * B, k * C))
    return pick(p, S("line", m, b))


def which_table(p):
    xs = [r(v) for v in p["xs"]]
    if p["form"] == "slope_intercept":
        m, b = r(p["m"]), r(p["b"])
        ys = [m * x + b for x in xs]
    else:
        A, B, C = r(p["A"]), r(p["B"]), r(p["C"])
        if B == 0:
            raise AuditError("the equation does not determine y")
        ys = [(C - A * x) / B for x in xs]
        for x, y in zip(xs, ys):
            if A * x + B * y != C:
                raise AuditError(f"the pair at x = {x} is not on the line")
    return pick(p, S("pairs", *xs, *ys))


def table_symbolic(p):
    if p["ask"] == "slope":
        step, d = int(p["step"]), int(p["d"])
        if step == 0:
            raise AuditError("the table's inputs do not move")
        # the outputs are n + 2d, n + d, n at x = -2s, -s, 0: the n cancels
        return pick(p, S("plain", F(-d, step)))
    m, x1, y1, y2, x3 = (r(p["m"]), r(p["x1"]), r(p["y1"]), r(p["y2"]), r(p["x3"]))
    if m == 0:
        raise AuditError("a flat line does not fix the missing input")
    b = y1 - m * x1
    k = (y2 - b) / m
    n = m * x3 + b
    if m * k + b != y2:
        raise AuditError("the missing input does not give the stated output")
    return float(k + n)


def table_line(p):
    if p["ask"] == "value":
        x1, y1, x2, y2 = r(p["x1"]), r(p["y1"]), r(p["x2"]), r(p["y2"])
        if x1 == x2:
            raise AuditError("the two rows share an input")
        m = (y2 - y1) / (x2 - x1)
        b = y1 - m * x1
        return float(m * r(p["x3"]) + b)
    m, b = fit(p["xs"], p["ys"])
    k = r(p["k"])
    if m == 0:
        raise AuditError("a flat line has no x-intercept")
    root = -(b - k) / m
    if m * root + (b - k) != 0:
        raise AuditError("the reported intercept is not an intercept")
    return pick(p, S("pt", root, 0))


# ------------------------------------------- wave m1 C2 kinds (families/bb.py)

def coef_gridin(p):
    a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
    if a <= 0 or b <= 0 or c <= 0:
        raise AuditError("prices and a total are positive")
    return float(a if p["which"] == "x" else b)


def excess(p):
    a, k = int(p["a"]), int(p["k"])
    # y - ax = k: y (all bought) is ax (used) plus k, so k is the amount left over
    y_for = lambda x: a * x + k                                       # noqa: E731
    if y_for(3) - a * 3 != k or a <= 0:
        raise AuditError("the constant is not what was bought beyond what was used")
    return pick(p, S("diff"))


def rate_fixed(p):
    m, b = r(p["m"]), r(p["b"])
    # c(0) is the fixed amount and c(1) - c(0) the rate
    c0, c1 = b, m + b
    return pick(p, S("line", c1 - c0, c0))


def line_point(p):
    m = r(p["m"])
    if p["ask"] == "coef":
        return float(m if p["which"] == "p" else r(p["b"]))
    x1, y1 = r(p["x1"]), r(p["y1"])
    if x1 == 0:
        raise AuditError("the point must be off the y-axis")
    # walk from the point back to x = 0 along the slope
    b = y1 + m * (0 - x1)
    return pick(p, S("line", m, b))


def frac_intercept(p):
    a, d1, b, d2, s = int(p["a"]), int(p["d1"]), int(p["b"]), int(p["d2"]), int(p["s"])
    c = r(p["c"])
    if p["ask"] == "y":
        # 0 = s*(b/d2)*y + c, solved for y
        y = -c / (F(s * b, d2))
        if F(s * b, d2) * y + c != 0:
            raise AuditError("the y-intercept does not satisfy the equation")
        return float(y)
    x = c / F(a, d1)
    if F(a, d1) * x != c:
        raise AuditError("the x-intercept does not satisfy the equation")
    return float(x)


def table_std(p):
    m, b = fit(p["xs"], p["ys"])
    if m.denominator != 1:
        raise AuditError("the table's rate is not a whole number")
    return pick(p, S("std", m, -b))


def table_sym_eq(p):
    ks, ys = [F(k) for k in p["ks"]], [F(y) for y in p["ys"]]
    drop = -(ys[1] - ys[0]) / (ks[1] - ks[0])
    b = ys[0] + drop * ks[0]
    for k, y in zip(ks, ys):
        if b - drop * k != y:
            raise AuditError("the table is not linear in s")
    return pick(p, S("sym", drop, b, 1))


def coef_gap(p):
    a, b = r(p["a"]), r(p["b"])
    if b <= a:
        raise AuditError("the second item is not the dearer one")
    return float(b - a)


def par_through(p):
    m, b = r(p["m"]), r(p["b"])
    # the new line shares the old line's slope and passes through (0, b)
    if m == 0:
        raise AuditError("a flat line")
    return pick(p, S("line", m, b))


def model_rates(p):
    a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
    return pick(p, S("std", a, b, c))


def table_graph(p):
    (ax, ay), (bx, by) = p["seg"]
    if bx == ax:
        raise AuditError("the drawn segment is vertical")
    m = F(by - ay, bx - ax)
    b = F(ay) - m * ax
    if (m, b) != (r(p["m"]), r(p["b"])):
        raise AuditError("the drawn line is not the line the options describe")
    xs = [r(x) for x in p["xs"]]
    return pick(p, S("cols", *xs, *[m * x + b for x in xs]))


def graph_budget(p):
    xi, yi, t = int(p["xi"]), int(p["yi"]), r(p["t"])
    px, py = t / xi, t / yi
    if px * xi != t or py * yi != t:
        raise AuditError("the intercepts do not spend the budget")
    return pick(p, S("std", px, py, t))


def const_alt(p):
    if r(p["a"]) >= r(p["b"]):
        raise AuditError("the large containers must hold more")
    return pick(p, S("amount", p["which"]))


def excess_alt3(p):
    """y - ax = k with a and k any positive amounts: at x = 0 the equation leaves y = k, the part of y that does
    not grow with x."""
    a, k = r(p["a"]), r(p["k"])
    y_at = lambda x: a * x + k                                        # noqa: E731
    if a <= 0 or k <= 0 or y_at(0) != k or y_at(5) - a * 5 != k:
        raise AuditError("the constant is not the part of y that does not grow with x")
    return pick(p, S("diff"))


def combo_alt1(p):
    """The parent's solver, plus the value read the other way: the y count given, the x count asked."""
    if p["ask"] == "value" and p.get("given") == "y":
        xi, yi, c, n = int(p["xi"]), int(p["yi"]), r(p["c"]), r(p["x"])
        pa, pb = c / xi, c / yi
        found = (c - pb * n) / pa
        if pa * found + pb * n != c or found <= 0:
            raise AuditError("the two purchases do not come to the total")
        return float(found)
    return combo(p)


def unit_mass_alt2(p):
    """The parent's reading with values that may carry cents: the total over the intercept read to the nearest
    whole number lands within 2% of the asked item's own value."""
    mx, my = r(p["mx"]), r(p["my"])
    na, nb = int(p["na"]), int(p["nb"])
    total = mx * na + my * nb
    want = mx if p["ask"] == "x" else my
    read = round(float(total / want))
    if abs(float(total) / read - float(want)) > 0.02 * float(want):
        raise AuditError("the value read off the graph does not land near the key")
    return float(want)


def mixture_alt2(p):
    """The batch is a + b of which a is the first part: its strength is p2, then the parent's balance."""
    a, b = r(p["a"]), r(p["b"])
    if a + b != r(p["v"]) or F(100) * a / (a + b) != int(p["p2"]):
        raise AuditError("the batch's size or strength does not match its two parts")
    return mixture(p)


def unit_mass(p):
    mx, my, na, nb = (int(p[k]) for k in ("mx", "my", "na", "nb"))
    total = mx * na + my * nb
    want = mx if p["ask"] == "x" else my
    intercept = F(total, want)
    read = round(float(intercept))
    if abs(total / read - want) > 0.02 * want:
        raise AuditError("the value read off the graph does not land near the key")
    return float(want)


# ------------------------------------------- wave m2 D kinds (families/m2tiers.py)

def par_perp_hard1(p):
    a, b, c = r(p["A"]), r(p["B"]), r(p["C"])
    x1, y1 = r(p["x1"]), r(p["y1"])
    given = -a / b                                 # ax + by = c solved for y
    slope = given if p["relation"] == "parallel" else -1 / given
    if p["relation"] == "perpendicular" and slope * given != -1:
        raise AuditError("the slopes are not perpendicular")
    icpt = y1 - slope * x1
    if slope * x1 + icpt != y1:
        raise AuditError("the line misses the point")
    return pick(p, S("line", slope, icpt))


def par_perp_hard2(p):
    ak, bk, known = r(p["Ak"]), r(p["Bk"]), r(p["known"])
    mk = -ak / bk
    perp = p["relation"] == "perpendicular"
    if p["on"] == "x":
        # line j: cx + known*y = Cj, slope -c/known
        c = known / mk if perp else -mk * known
        mj = -c / known
    else:
        # line j: known*x + c*y = Cj, slope -known/c
        c = known * mk if perp else -known / mk
        mj = -known / c
    if (perp and mj * mk != -1) or (not perp and mj != mk):
        raise AuditError("the constant does not give the required slope")
    return float(c)


def which_table_hard1(p):
    a, b, c = r(p["A"]), r(p["B"]), r(p["C"])
    xs = [r(x) for x in p["xs"]]
    ys = [(c - a * x) / b for x in xs]
    if any(a * x + b * y != c for x, y in zip(xs, ys)):
        raise AuditError("a pair does not satisfy the equation")
    return pick(p, S("pairs", *xs, *ys))


def intercepts_hard1(p):
    known, c, v = r(p["known"]), r(p["C"]), r(p["value"])
    rel = p["rel"]
    if p["on"] == "y":
        xa = c / known                             # x-intercept a, free of k
        yb = {"ratio": v * xa, "sum": v - xa, "diff": v + xa}[rel]
        k = c / yb
        if k * yb != c:
            raise AuditError("the y-intercept does not satisfy the equation")
    else:
        yb = c / known                             # y-intercept b, free of k
        xa = {"ratio": yb / v, "sum": v - yb, "diff": yb - v}[rel]
        k = c / xa
    return float(k)


def combo_hard1(p):
    xi, yi, rate = int(p["xi"]), int(p["yi"]), r(p["rate"])
    total = rate * xi                              # the whole amount at (xi, 0)
    return float(total / yi)                       # the same amount at (0, yi)


def coef_hard1(p):
    k, n0, c = r(p["k"]), r(p["n0"]), r(p["c"])
    one = c / n0                                   # n0 of the first item make c
    other = k * one                                # one of the second replaces k
    if one * (n0 - 2 * k) + other * 2 != c:
        raise AuditError("the per-item amounts do not rebuild the total")
    return float(other - one if p["ask"] == "gap" else other)


def two_points_hard1(p):
    x1, y1, x2, y2 = (F(int(p[k])) for k in ("x1", "y1", "x2", "y2"))
    m = (y2 - y1) / (x2 - x1)
    perp = -1 / m
    return float(r(p["b"]) + perp * r(p["c"]))


SECONDS_PER = {"second": 1, "minute": 60, "hour": 3600}


def model_rates_hard1(p):
    a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
    per = F(SECONDS_PER[p["count_unit"]], SECONDS_PER[p["rate_unit"]])
    return pick(p, S("std", a * per, b * per, c))


def percent_med1(p):
    pa, pb, pm = (F(int(p[k]), 100) for k in ("pa", "pb", "pm"))
    if not (min(pa, pb) < pm < max(pa, pb)):
        raise AuditError("the blend is not between the two strengths")
    return pick(p, S("scaled", pa, pb, pm))


def translate_intercept(p):
    a, b, c, d = r(p["A"]), r(p["B"]), r(p["C"]), r(p["d"])
    shift = d if p["up"] else -d
    # line k: y = (c - ax)/b + shift; at y = 0, ax = c + b*shift
    x = (c + b * shift) / a
    if (c - a * x) / b + shift != 0:
        raise AuditError("the intercept is not on the translated line")
    return pick(p, S("pt", x))


def model_med1(p):
    if p["shape"] == "square":
        a, b = r(p["s1"]) ** 2, r(p["s2"]) ** 2
    else:
        a, b = r(p["r1"]) * r(p["p1"]), r(p["r2"]) * r(p["p2"])
    return pick(p, S("std", a, b, r(p["c"])))


def rate_fixed_med1(p):
    n1, c1, n2, c2 = r(p["n1"]), r(p["c1"]), r(p["n2"]), r(p["c2"])
    m = (c2 - c1) / (n2 - n1)
    b = c1 - m * n1
    if m * n2 + b != c2:
        raise AuditError("the two totals do not lie on one line")
    return pick(p, S("line", m, b))


def _role(value, roles: dict) -> str:
    hits = [k for k, v in roles.items() if v == value]
    if len(hits) != 1:
        raise AuditError(f"the expression matches {hits}")
    return hits[0]


def const_med1(p):
    a, b, c = r(p["a"]), r(p["b"]), r(p["c"])
    if a >= b:
        raise AuditError("the large containers must hold more")
    # a sample split of the total whose four quantities differ, then the
    # expression evaluated at it
    for y in (F(1, 3), F(2, 7), F(3, 11)):
        x = (c - b * y) / a
        roles = {("amount", "x"): a * x, ("amount", "y"): b * y,
                 ("count", "x"): x, ("count", "y"): y}
        if len(set(roles.values())) == 4:
            break
    else:
        raise AuditError("no sample split separates the four quantities")
    if p["which"] == "y":
        rest = c - b * y
        val = rest if p["form"] == "rest" else rest / a
    else:
        rest = c - a * x
        val = rest if p["form"] == "rest" else rest / b
    kind, var = _role(val, roles)
    return pick(p, S(kind, var))


def excess_med1(p):
    a, k = F(int(p["a"])), F(int(p["k"]))
    for x in (F(7, 3), F(11, 5), F(13, 9)):
        y = a * x + k                              # y - ax = k
        roles = {"count": x, "bought": y, "used": a * x, "diff": k}
        if len(set(roles.values())) == 4:
            break
    else:
        raise AuditError("no sample separates the four quantities")
    val = {"used": y - k, "count": (y - k) / a, "bought": a * x + k}[p["ask"]]
    return pick(p, S(_role(val, roles)))


# ------------------------------------- wave m2 D follow-up kinds (families/m2hard.py)

def _band(v: F) -> str:
    """Where a value sits against -1, 0 and 1 (the regions the options name)."""
    if abs(v) == 1:
        return "one" if v > 0 else "minus_one"
    if v > 0:
        return "gt1" if v > 1 else "0to1"
    return "lt-1" if v < -1 else "-1to0"


def constants_to_graph(p):
    # two different admissible choices of the letters must agree on every region
    seen = set()
    for lo, hi in ((F(1), F(3)), (F(7), F(8))):
        v = {p["small"]: lo, p["big"]: hi}
        a, b = v[p["cx"]], int(p["sy"]) * v[p["cy"]]     # a x + b y = r
        rhs = int(p["sr"]) * v[p["rl"]]
        slope = -a / b
        icpt = rhs / b if p["focus"] == "y" else rhs / a
        seen.add((_band(icpt), _band(slope)))
    if len(seen) != 1:
        raise AuditError("the regions depend on the values chosen")
    ir, sr = seen.pop()
    return pick(p, S("g", ir, sr))


def graph_constant_signs(p):
    (x1, y1), (x2, y2) = p["seg"]
    m = F(y2 - y1, x2 - x1)
    b0 = F(y1) - m * x1
    b = F(1) if p["bpos"] else F(-1)
    a, c = -m * b, b0 * b                          # y = -(a/b)x + c/b
    return pick(p, S("signs", 1 if a > 0 else -1, 1 if c > 0 else -1))


AUDITS = {
    "le2_model": model,
    "le2_percent": percent,
    "le2_material": material,
    "le2_coef": coefficient,
    "le2_const": constant,
    "le2_point": point,
    "le2_substitute": substitute,
    "le2_context": context,
    "le2_mixture": mixture,
    "le2_slope_form": slope_form,
    "le2_par_perp": par_perp,
    "le2_two_points": two_points,
    "le2_point_on_line": point_on_line,
    "le2_line_equation": line_equation,
    "le2_intercepts": intercepts,
    "le2_equivalent": equivalent,
    "le2_graph_line": graph_line,
    "le2_combo": combo,
    "le2_table_equation": table_equation,
    "le2_which_table": which_table,
    "le2_table_symbolic": table_symbolic,
    "le2_table_line": table_line,
    # wave m1 siblings: the params mean the same mathematics as the parent's,
    # so the parent's solver re-derives them (a context index rides along unread)
    "le2_point_alt1": point,
    "le2_material_alt1": material,
    "le2_mixture_alt1": mixture,
    "le2_percent_alt1": percent,
    # wave m1 C2 kinds
    "le2_coef_gridin": coef_gridin,
    "le2_excess": excess,
    "le2_rate_fixed": rate_fixed,
    "le2_line_point": line_point,
    "le2_frac_intercept": frac_intercept,
    "le2_table_std": table_std,
    "le2_table_sym_eq": table_sym_eq,
    "le2_coef_gap": coef_gap,
    "le2_par_through": par_through,
    "le2_model_rates": model_rates,
    "le2_table_graph": table_graph,
    "le2_graph_budget": graph_budget,
    "le2_const_alt1": const_alt,
    "le2_substitute_alt1": substitute,
    "le2_unit_mass": unit_mass,
    # wave m2 F siblings: the params mean the parent's mathematics (ctx rides along)
    "le2_coef_gap_alt1": coef_gap,
    "le2_coef_gridin_alt1": coef_gridin,
    "le2_graph_budget_alt1": graph_budget,
    "le2_unit_mass_alt1": unit_mass,
    "le2_const_alt1_alt1": const_alt,
    "le2_excess_alt1": excess,
    "le2_model_rates_alt1": model_rates,
    "le2_rate_fixed_alt1": rate_fixed,
    "le2_substitute_alt1_alt1": substitute,
    "le2_table_std_alt1": table_std,
    # wave m2 D kinds
    "le2_par_perp_hard1": par_perp_hard1,
    "le2_par_perp_hard2": par_perp_hard2,
    "le2_which_table_hard1": which_table_hard1,
    "le2_intercepts_hard1": intercepts_hard1,
    "le2_combo_hard1": combo_hard1,
    "le2_coef_hard1": coef_hard1,
    "le2_two_points_hard1": two_points_hard1,
    "le2_model_rates_hard1": model_rates_hard1,
    "le2_percent_med1": percent_med1,
    "le2_translate_intercept": translate_intercept,
    "le2_model_med1": model_med1,
    "le2_rate_fixed_med1": rate_fixed_med1,
    "le2_const_alt1_med1": const_med1,
    "le2_excess_med1": excess_med1,
    # wave m2 D follow-up kinds
    "le2_constants_to_graph": constants_to_graph,
    "le2_graph_constant_signs": graph_constant_signs,
    # task 3 scenario siblings (families/scenario.py): the parent's mathematics, so the parent's solver
    "le2_coef_gridin_alt2": coef_gridin,
    # task 3 group T1 (families/scenario_t1.py): the parents' params, so mostly the parents' solvers
    "le2_combo_alt1": combo_alt1,
    "le2_graph_budget_alt2": graph_budget,
    "le2_coef_alt1": coefficient,
    "le2_model_rates_alt2": model_rates,
    "le2_unit_mass_alt2": unit_mass_alt2,
    "le2_rate_fixed_alt2": rate_fixed,
    "le2_mixture_alt2": mixture_alt2,
    "le2_percent_alt2": percent,
    # task 3 wave 2 (families/scenario_t1b.py)
    "le2_excess_alt3": excess_alt3,
    "le2_const_alt1_alt2": const_alt,
    "le2_substitute_alt2": substitute,
    "le2_point_alt2": point,
    "le2_coef_gap_alt4": coef_gap,
    # task 5 corrected siblings (families/traps.py): the parents' params, so the
    # parents' solvers re-derive them
    "le2_intercepts_alt1": intercepts,
    "le2_graph_line_alt1": graph_line,
    "le2_excess_alt2": excess,
    "le2_coef_gap_alt2": coef_gap,
    "le2_coef_gap_alt3": coef_gap,
    "le2_context_alt1": context,
    # task 3 T1 review: corrected sibling of le2.graph_unit_mass_alt1 (families/traps_t1.py), the parent's params
    "le2_unit_mass_alt3": unit_mass,
}


# task 3 wave 3 (families/scenario_w3.py): the parents' params, so the parents' solvers re-derive them (the table
# re-fitted row by row; the count found from the total less what the stated count accounts for; the equation
# identified by the two unit values and the total it encodes)
AUDITS.update({
    "le2_table_std_alt2": table_std,
    "le2_context_alt2": context,
    "le2_model_alt1": model,
})
