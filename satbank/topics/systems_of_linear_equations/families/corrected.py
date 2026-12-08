"""Task 5 of the 2026-12-07 meeting ("review the traps before launch"): corrected
siblings that serve in place of their parents (`satbank.serving.REPLACED`).

Each sibling keeps its parent's mathematics, stems, tiers and formats. What
changes is the set of wrong answers: every one is a named mistake that really
produces the printed value, and the key can land on any letter because named
mistakes sit on both sides of it.

  solve_standard_alt1       the parent offered key x 2 and key / 2 under names that
                            were true only when elimination left 2x; the key could
                            only be B or C.
  solve_substitution_alt1   the parent offered the key and the other unknown with
                            their signs flipped, under names no working produces.
  solve_pair_alt1           the parent's three wrong pairs were the key with x
                            flipped, y flipped and the two swapped, so the key was
                            the one option the other three pointed at.
  all_solutions_alt1        two of the parent's points came from no solving process.
  count_intersections_alt1  the parent's key was 1 between 0 and 2 on every draw.
                            Now the two equations are parallel, crossing or one
                            line equally often, and the options are the four words
                            College Board prints. "Exactly two" is never the key:
                            two lines cannot meet twice.
  graph_value_alt1          the parent offered key - 1 and key + 1 together.
  purchase_solve_easy1_alt1 the parent's key +/- 1 had no mistake behind them.
  relation_pair_alt1        the parent's key was the smallest option on every draw;
                            the question now asks for either group.

The parents (and their seeds) are untouched: the five that share their draw with
a sibling hand it over through an `_alt` hook that is None for the parent.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ..kit import (MINUS, _surface, ask_value, choices, griddable, num, q, sent,
                   solved)
from . import context as C
from . import drawn as D
from . import solve as S
from . import structure as T
from . import variety as V
from .graph import _which, _y_axis

__all__ = ["solve_standard_alt1", "solve_substitution_alt1", "solve_pair_alt1",
           "all_solutions_alt1",
           "count_intersections_alt1", "graph_value_alt1",
           "purchase_solve_easy1_alt1", "relation_pair_alt1"]


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


# ------------------------------------------------ placing named mistakes

SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01, -1, -2, -0.5)


def _related(a: float, b: float) -> bool:
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, abs(k)) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9 or abs(a * b + 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b))
            or abs(a - b * b) < 1e-9 * max(1, abs(a)))


def gives_away(vals: list, ki: int) -> bool:
    """The key found without the mathematics: the midpoint of two options, the
    middle of four evenly spaced ones, the hub the others are x2, /2, sign or
    reciprocal of, or far from the other three (tools/trap_audit_math.py)."""
    n = [float(v) for v in vals]
    k = n[ki]
    s = sorted(n)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and all(abs(x - d[0]) <= 1e-9 * max(1, abs(d[0])) for x in d) \
            and k in (s[1], s[2]):
        return True
    if any(abs(k - (n[b] + n[c]) / 2) <= 1e-9 * max(1, abs(k))
           for b in range(4) for c in range(b + 1, 4) if ki not in (b, c)):
        return True
    edges = [sum(_related(n[a], n[b]) for b in range(4) if b != a) for a in range(4)]
    top = max(edges)
    if top >= 2 and edges.count(top) == 1 and edges.index(top) == ki:
        return True
    rest = [n[b] for b in range(4) if b != ki]
    spread = max(rest) - min(rest)
    return spread > 0 and min(abs(k - x) for x in rest) >= 3 * spread


def spread(key, mistakes: list, rng: random.Random, weights=(1, 1, 1, 1), *,
           whole: bool = False, positive: bool = False, fmt_value=None) -> list:
    """Three named mistakes for the key, chosen so the key can sit at any letter.

    Options print in ascending order, so the key's letter is the number of
    chosen mistakes below it. A letter is drawn (by `weights`) among those the
    pool can fill, then the mistakes on each side are drawn at random, and a
    choice that hands the key over (`gives_away`, the key alone in its sign or
    printed shape) is passed over. No value is invented: every option is one of
    the named mistakes. Beside a whole-number key only whole-number mistakes are
    offered, and beside a fraction none finer than twelfths: a 31,979/125 next to
    -45 is a mistake nobody would keep. Nor is one more than twenty times the key
    (and past 100) away.
    """
    key = q(key)
    whole = whole or key.denominator == 1
    seen, below, above = {key}, [], []
    for m in mistakes:
        if m.value is None:
            continue
        v = q(m.value)
        if v in seen or (whole and v.denominator != 1) or v.denominator > 12 \
                or (positive and v <= 0):
            continue
        if abs(v) > max(100, 20 * abs(key)):        # a slip that far off is not a trap
            continue
        seen.add(v)
        (below if v < key else above).append(Mis(m.reason, v))
    slots = [t for t in range(4) if len(below) >= t and len(above) >= 3 - t]
    order = []
    while slots:
        t = rng.choices(slots, [weights[s] for s in slots])[0]
        order.append(t)
        slots.remove(t)
    show = fmt_value or (lambda v: E(v).plain())
    for t in order:
        for _ in range(12):
            picked = rng.sample(below, t) + rng.sample(above, 3 - t)
            vals = sorted([key] + [m.value for m in picked])
            if not any((m.value < 0) == (key < 0) for m in picked):
                continue
            shapes = [_surface(show(v)) for v in vals]
            if shapes.count(_surface(show(key))) == 1:
                continue
            if gives_away(vals, vals.index(key)):
                continue
            return [Mis(m.reason, E(m.value)) for m in picked]
    raise ItemError("the named mistakes cannot surround the key without giving it away")


def _numeric_item(name, skill, difficulty, seed, stem, fmt, key, rationale, P,
                  mistakes, rng, weights, *, figure=None, fmt_value=None,
                  whole=False, positive=False) -> Item:
    keyx = E(key)
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this answer could not be entered in the grid")
        return Item(name, skill, difficulty, seed, stem, "spr", keyx, keyx.gridin(),
                    rationale, figure=figure, params=P,
                    spr_mistakes=gridin_mistakes(keyx, [Mis(m.reason, E(q(m.value)))
                                                        for m in mistakes
                                                        if m.value is not None]))
    picked = spread(key, mistakes, rng, weights, whole=whole, positive=positive,
                    fmt_value=fmt_value)
    ch, tex, why, letter = choices(keyx, picked, rng, fmt_value=fmt_value)
    return Item(name, skill, difficulty, seed, stem, "mcq", keyx, letter, rationale,
                ch, why, tex, figure=figure, params=P)


def _combos(ask: str, x0, y0, k, label: str) -> list:
    """The wrong expression of a correct x and y."""
    out = [Mis(f"found x and stopped instead of working out {label}", x0),
           Mis(f"found y and stopped instead of working out {label}", y0)]
    if ask == "sum":
        out.append(Mis("subtracted y from x instead of adding them", x0 - y0))
    elif ask == "diff":
        out += [Mis("subtracted x from y, the wrong way round", y0 - x0),
                Mis("added x and y instead of subtracting", x0 + y0)]
    elif ask == "prod":
        out.append(Mis("added x and y instead of multiplying them", x0 + y0))
    elif ask == "kx":
        out = [Mis(f"found x but did not multiply it by {num(k)}", x0),
               Mis(f"multiplied y by {num(k)} instead of x", k * y0)]
    return out


# ------------------------------------------- solving: both in standard form

def solve_standard_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return S.solve_standard(rng, seed, _alt=_standard, **kw)


def _standard(v: dict) -> Item:
    a1, b1, c1, a2, b2, c2 = (v[n] for n in ("a1", "b1", "c1", "a2", "b2", "c2"))
    x0, y0, ask, k, key, label = (v[n] for n in ("x0", "y0", "ask", "k", "key", "label"))

    def solve(cc1, cc2):
        xx, yy = S._by_substitution(("std", a1, b1, cc1), ("std", a2, b2, cc2))
        return ask_value(ask, xx, yy, k)

    pool = []
    if ask in ("x", "y"):
        o = "y" if ask == "x" else "x"
        pool.append(Mis("found the other unknown and reported that instead",
                        y0 if ask == "x" else x0))
        var, cf = S._eliminated(a1, b1, a2, b2)
        both = (b1 and b2) if ask == "x" else (a1 and a2)   # o is in both equations
        if var == ask and both and cf not in (1, -1):
            pool.append(Mis(f"eliminated {o} but stopped before dividing by "
                            f"{num(cf)}, the coefficient of {ask} that was left",
                            cf * key))
        if both:
            pool.append(Mis(f"eliminated {o} but subtracted the right-hand sides in "
                            "the opposite order from the left-hand sides, so "
                            f"{ask} came out with the wrong sign", -key))
    elif ask == "k_sum":
        pool += [Mis(f"divided by {num(k)} at the end, which gives x + y, not "
                     f"{label}", x0 + y0),
                 Mis("added the two equations instead of subtracting them and took "
                     "the right-hand side as the answer", c1 + c2),
                 Mis("subtracted the first equation from the second, whose left side "
                     f"is the opposite of {label}, and kept its right-hand side",
                     c2 - c1),
                 Mis(f"found x and stopped instead of working out {label}", x0),
                 Mis(f"found y and stopped instead of working out {label}", y0)]
    else:
        pool += _combos(ask, x0, y0, k, label)
    pool += [Mis("used the wrong sign for the right-hand side of the first equation",
                 solve(-c1, c2)),
             Mis("used the wrong sign for the right-hand side of the second equation",
                 solve(c1, -c2)),
             Mis("took the right-hand side of the first equation as the answer", c1),
             Mis("took the right-hand side of the second equation as the answer", c2)]
    P = dict(v["P"], kind="sys_standard_alt1")
    fmt_value = S.opt_dec if v["value_style"] == "dec" else None
    return _numeric_item("sys.solve_standard_alt1", "solving a system",
                         v["difficulty"], v["seed"], v["stem"], v["fmt"], key,
                         v["rationale"], P, pool, v["rng"], (2, 1, 1, 1.5),
                         fmt_value=fmt_value)


# ------------------------------------------ solving: one equation already solved

def solve_substitution_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return S.solve_substitution(rng, seed, _alt=_substitution, **kw)


def _row(eq) -> tuple:
    return S._reduce(eq)


def _sol(r1, r2):
    (A1, B1, C1), (A2, B2, C2) = r1, r2
    det = A1 * B2 - A2 * B1
    if det == 0:
        return None
    return (C1 * B2 - C2 * B1) / det, (A1 * C2 - A2 * C1) / det


def _slips(e1, e2, ask: str) -> list:
    """(name, wrong pair) for the slips substitution invites, each pair found by
    solving the system the slip leaves. `ask` is the unknown reported ("pair" for
    both), so a name says when the second unknown came from the wrong first one."""
    out = []

    def add(reason, pt):
        if pt is not None:
            out.append((reason, pt))

    sol = [e for e in (e1, e2) if e[0] == "solved"]
    std_ = [e for e in (e1, e2) if e[0] == "std"]
    for e in (e1, e2):
        if e[0] != "solved" or q(e[4]) == 0 or q(e[3]) == 0:     # not a stated value
            continue
        flipped = ("solved", e[1], e[2], e[3], -q(e[4]))
        other = e2 if e is e1 else e1
        add(f"copied the constant term of {S._print(e)} with the wrong sign when "
            "substituting", _sol(_row(flipped), _row(other)))
    for e in std_:
        other = e2 if e is e1 else e1
        add(f"used the wrong sign for the right-hand side of {S._print(e)}",
            _sol(_row(("std", e[1], e[2], -q(e[3]))), _row(other)))

    if len(sol) == 2 and sol[0][2] == sol[1][2] and q(sol[0][3]) and q(sol[1][3]):
        # v = m1·w + b1 and p·v = m2·w + b2: set the right sides equal
        s1, s2 = sol
        p1, m1, c1 = q(s1[1]), q(s1[3]), q(s1[4])
        p2, m2, c2 = q(s2[1]), q(s2[3]), q(s2[4])
        vv, w = s1[2], "x" if s1[2] == "y" else "y"
        lead = m1 / p1 - m2 / p2
        then = "" if ask == w else f", then found {vv} from that {w}"

        def pair(wv):
            vv_val = (m1 * wv + c1) / p1
            return (wv, vv_val) if w == "x" else (vv_val, wv)
        if lead:
            wrong_w = (c1 / p1 - c2 / p2) / lead           # constants in the other order
            add(f"set the two expressions for {vv} equal but subtracted the constants "
                f"in the opposite order from the {w}-terms" + then, pair(wrong_w))
        if p1 != p2 and m1 != m2:
            wrong_w = (c2 - c1) / (m1 - m2)                 # p never divided out
            add("set the two right-hand sides equal without first dividing by the "
                f"coefficient of {vv}" + then, pair(wrong_w))
    if std_ and sol:
        A, B, Cc = (q(t) for t in std_[0][1:4])
        p, vv, m, b0 = q(sol[0][1]), sol[0][2], q(sol[0][3]), q(sol[0][4])
        w = "x" if vv == "y" else "y"
        cv, cw = (B, A) if vv == "y" else (A, B)       # std coefficients of v and w
        lead = cw + cv * m / p
        if cv not in (0, 1) and b0 and lead:
            wv = (Cc - b0 / p) / lead                       # constant not multiplied
            vv_val = (m * wv + b0) / p
            add(f"multiplied only the {w}-term by {num(cv)} when substituting, "
                "not the constant", (wv, vv_val) if w == "x" else (vv_val, wv))
    return out


def _substitution(v: dict) -> Item:
    e1, e2, x0, y0, ask, k, key, label = (v[n] for n in
                                          ("e1", "e2", "x0", "y0", "ask", "k", "key",
                                           "label"))
    if ask in ("x", "y"):
        pool = [Mis("found the other unknown and reported that instead",
                    y0 if ask == "x" else x0)]
    else:
        pool = _combos(ask, x0, y0, k, label)
    pool += [Mis(r, ask_value(ask, pt[0], pt[1], k))
             for r, pt in _slips(e1, e2, "x" if ask == "kx" else ask)]
    sol = [e for e in (e1, e2) if e[0] == "solved"]
    std_ = [e for e in (e1, e2) if e[0] == "std"]
    if std_ and sol:
        A, B, Cc = (q(t) for t in std_[0][1:4])
        p, vv, m, b0 = q(sol[0][1]), sol[0][2], q(sol[0][3]), q(sol[0][4])
        w = "x" if vv == "y" else "y"
        cv, cw = (B, A) if vv == "y" else (A, B)
        lead = cw + cv * m / p
        if lead not in (0, 1, -1) and ask == w:
            pool.append(Mis(f"stopped before dividing by {num(lead)}, the coefficient "
                            f"of {w} that substitution left", Cc - cv * b0 / p))
    if len(sol) == 2 and q(sol[0][3]) == 0 and q(sol[0][1]) == 1:
        # value_then: one unknown is stated, the other is m·(it) + b
        given, then = sol
        c0 = q(given[4])
        p, m, b = q(then[1]), q(then[3]), q(then[4])
        if then[2] == ask and p == 1 and m not in (0, 1):
            pool += [Mis("left the constant term out when substituting", m * c0),
                     Mis(f"added {given[2]} to the constant before multiplying by "
                         f"{num(m)}", m * (c0 + b))]
    P = dict(v["P"], kind="sys_substitution_alt1")
    fmt_value = S.opt_dec if v["value_style"] == "dec" else None
    return _numeric_item("sys.solve_substitution_alt1",
                         "solving a system by substitution", v["difficulty"],
                         v["seed"], v["stem"], v["fmt"], key, v["rationale"], P, pool,
                         v["rng"], (1, 1, 1, 1), fmt_value=fmt_value)


# ------------------------------------------------ the pair as the answer

def solve_pair_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return S.solve_pair(rng, seed, _alt=_pair, **kw)


def _near(a, b) -> bool:
    """Two printed points a student can match by eye: one is the other swapped, or
    they share a coordinate, or they differ only in one coordinate's sign."""
    return (a == (b[1], b[0]) or a[0] == b[0] or a[1] == b[1]
            or a == (-b[0], b[1]) or a == (b[0], -b[1]))


def _pair(v: dict) -> Item:
    """The parent offered the key with its x flipped, its y flipped and its two
    coordinates swapped: three neighbours of the key and of nothing else, so the
    key was the option the other three point at. Here the wrong pairs come from
    solving the system a slip leaves, from a point on one line only, or from one
    such neighbour, and no choice may leave the key the hub."""
    e1, e2, x0, y0, rng = v["e1"], v["e2"], v["x0"], v["y0"], v["rng"]
    key = (q(x0), q(y0))
    cands = [(r, (q(a), q(b))) for r, (a, b) in _slips(e1, e2, "pair")]
    sol = next((e for e in (e1, e2) if e[0] == "solved" and e[2] == "y"), None)
    if sol is not None and q(sol[4]) and q(sol[3]):
        cands.append(("left the constant term out when finding y from x",
                      (key[0], q(sol[3]) * key[0] / q(sol[1]))))
    for e, f in ((e1, e2), (e2, e1)):
        A, B, _ = S._reduce(e)                      # one step along e, off f
        cands.append((f"picked a point on the line {S._print(e)} that does not lie on "
                      f"{S._print(f)}", (key[0] + B, key[1] - A)))
    near = [("wrote the two coordinates in the wrong order", (key[1], key[0])),
            ("got x right but wrote y with the wrong sign in the pair", (key[0], -key[1])),
            ("got y right but wrote x with the wrong sign in the pair", (-key[0], key[1]))]
    seen, far = {key}, []
    for r, pt in cands:
        if pt in seen or any(c.denominator != 1 or abs(c) > 99 for c in pt):
            continue
        seen.add(pt)
        far.append((r, pt))
    near = [(r, pt) for r, pt in near if pt not in seen]
    for _ in range(40):
        n_near = rng.choice([0, 1, 1]) if len(far) >= 2 else 1
        if len(far) < 3 - n_near or len(near) < n_near:
            continue
        picked = rng.sample(far, 3 - n_near) + rng.sample(near, n_near)
        pts = [key] + [pt for _r, pt in picked]
        if len({r for r, _pt in picked}) < 3:
            continue
        edges = [sum(_near(pts[i], pts[j]) for j in range(4) if j != i) for i in range(4)]
        if edges[0] >= 1 and edges[0] == max(edges) and edges.count(edges[0]) == 1:
            continue                                  # the key is the hub
        mis = [Mis(r, S.point(*pt)) for r, pt in picked]
        ch, why, letter = assemble_text(S.point(*key), mis, rng)
        P = dict(v["P"], kind="sys_pair_alt1")
        return Item("sys.solve_pair_alt1", "the solution as an ordered pair",
                    v["difficulty"], v["seed"], v["stem"], "mcq", E(1), letter,
                    v["rationale"], ch, why, ch, params=P)
    raise ItemError("not enough slips that leave the key unmarked")


# ------------------------------------------- every point of a repeated line

def all_solutions_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return T.all_solutions(rng, seed, _alt=_all_points, **kw)


def _all_points(v: dict) -> Item:
    a, b, c, var, rng = v["a"], v["b"], v["c"], v["var"], v["rng"]
    r = T._ratio

    def point(swap: bool, keep_sign: bool, div: str) -> str:
        s = 1 if keep_sign else -1
        expr = {"full": f"{r(s * a, b, var)} + {num(c / b)}",
                "none": f"{r(s * a, 1, var)} + {num(c)}",
                "x_only": f"{r(s * a, b, var)} + {num(c)}"}[div]
        return f"({expr}, {var})" if swap else f"({var}, {expr})"

    # Two independent slips and the two together, so the four options form a square:
    # each is one slip from two others and two slips from the third. Three single
    # slips would make the key the one option every other is one step from (review,
    # 2026-12-07).
    SLIP = {"swap": "wrote the two coordinates in the wrong order",
            "sign": "moved the x-term across the equals sign without changing its sign",
            "none": "never divided by the coefficient of y",
            "x_only": "divided the x-term by the coefficient of y but not the "
                      "right-hand side"}
    first, second = rng.sample(["swap", "sign", rng.choice(["none", "x_only"])], 2)

    def made(slips) -> str:
        div = next((d for d in slips if d in ("none", "x_only")), "full")
        return point("swap" in slips, "sign" in slips, div)

    picked = [Mis(SLIP[first], made({first})), Mis(SLIP[second], made({second})),
              Mis(f"{SLIP[first]} and {SLIP[second]}", made({first, second}))]
    ch, why, letter = assemble_text(v["key"], picked, rng)
    P = dict(v["P"], kind="sys_all_points_alt1")
    return Item("sys.all_solutions_alt1", "every point of a repeated line", "hard",
                v["seed"], v["stem"], "mcq", E(1), letter, v["rationale"], ch, why, ch,
                params=P)


# --------------------------------------------- how many points do they share

COUNTS = ["Zero", "Exactly one", "Exactly two", "Infinitely many"]
TWICE = "counted one crossing for each equation"


def _eq(p, m, b) -> str:
    return solved(p, "y", m, "x", b)


def count_intersections_alt1(rng: random.Random, seed: int, *, outcome=None,
                             shape=None, m=None, m2=None, b=None, s=None,
                             c=None) -> Item:
    """Two lines named in the sentence; parallel, crossing or one line, equally."""
    outcome = outcome or rng.choice(["none", "one", "many"])
    m = Q(int(m) if m is not None else rng.choice([i for i in range(-9, 10) if i]))
    b = Q(int(b) if b is not None else rng.choice([i for i in range(-25, 26) if i]))
    s = Q(int(s) if s is not None else rng.choice([2, 3, 4, 5]))
    shape = shape or rng.choice(["plain", "scaled"])
    why = {}
    if outcome == "none":
        if shape == "plain":
            c = Q(int(c) if c is not None else
                  rng.choice([i for i in range(-25, 26) if i != b]))
            p2, mm2, cc = Q(1), m, c
            why["Exactly one"] = ("read the different constant terms as a sign that "
                                  "the lines cross, without comparing the "
                                  "coefficients of x")
            why["Infinitely many"] = ("saw the same coefficient of x and took the two "
                                      "equations for one line, without checking the "
                                      "constant terms")
        else:
            c = Q(int(c) if c is not None else s * b + rng.choice([-9, -5, -3, 3, 5, 9]))
            p2, mm2, cc = s, s * m, c
            why["Exactly one"] = (f"compared the printed coefficients of x, {num(m)} "
                                  f"and {num(s * m)}, without dividing the second "
                                  f"equation by {num(s)}, and expected one crossing")
            why["Infinitely many"] = (f"saw that the second x-term is {num(s)} times "
                                      "the first and took the second equation for the "
                                      "first multiplied through, without checking the "
                                      "constant terms")
        if p2 * b == cc:
            raise ItemError("that is one line written twice")
    elif outcome == "one":
        if shape == "plain":
            mm2 = Q(int(m2) if m2 is not None else
                    rng.choice([i for i in range(-9, 10) if i and i != m]))
            p2, cc = Q(1), b
            if mm2 == m:
                raise ItemError("equal slopes do not cross")
            why["Zero"] = ("took the matching constant terms to mean the lines are "
                           "parallel; parallel lines need matching coefficients of x")
            why["Infinitely many"] = ("took the matching constant terms to mean the "
                                      "two equations are one line, without checking "
                                      "the coefficients of x")
        else:
            p2, mm2, cc = s, m, s * b
            why["Zero"] = (f"saw the same printed coefficient of x, {num(m)}, in both "
                           "and called the lines parallel, without dividing the second "
                           f"equation by {num(s)}")
            why["Infinitely many"] = (f"saw that the second constant is {num(s)} times "
                                      "the first and took the second equation for the "
                                      "first multiplied through, without checking the "
                                      "x-terms")
    else:
        p2, mm2, cc = s, s * m, s * b
        why["Zero"] = (f"saw the different constant terms, {num(b)} and {num(s * b)}, "
                       "and called the lines parallel, without dividing the second "
                       f"equation by {num(s)}")
        why["Exactly one"] = (f"saw the different coefficients of x, {num(m)} and "
                              f"{num(s * m)}, and expected one crossing, without "
                              f"dividing the second equation by {num(s)}")
    why["Exactly two"] = TWICE
    key = {"none": "Zero", "one": "Exactly one", "many": "Infinitely many"}[outcome]
    why[key] = ""
    e1, e2 = _eq(1, m, b), _eq(p2, mm2, cc)      # the names call the scaled one second
    stem = sent(f"At how many points do the graphs of the equations {e1} and {e2} "
                f"intersect in the xy-plane?")
    P = {"kind": "sys_count_points_alt1", "p1": _p(1), "m1": _p(m), "b1": _p(b),
         "p2": _p(p2), "m2": _p(mm2), "b2": _p(cc)}
    if outcome == "many":
        rationale = (f"Dividing {_eq(p2, mm2, cc)} by {num(s)} gives {_eq(1, m, b)}, "
                     "the same line, so the graphs share every point.")
    elif outcome == "none":
        rationale = (f"Both lines have slope {num(m)} and different y-intercepts, so "
                     "they are parallel and never meet.")
    else:
        rationale = (f"The lines have slopes {num(m)} and {num(mm2 / p2)}, which "
                     "differ, so they cross at exactly one point.")
    return Item("sys.count_intersections_alt1", "counting the solutions", "medium",
                seed, stem, "mcq", E(1), "ABCD"[COUNTS.index(key)], sent(rationale),
                list(COUNTS), [why[o] for o in COUNTS], list(COUNTS), params=P)


# ------------------------------------------------ one coordinate of a drawn crossing

def graph_value_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return D.graph_value(rng, seed, _alt=_graph_value, **kw)


def _graph_value(v: dict) -> Item:
    m1, b1, m2, b2, ask, key, other = (v[n] for n in
                                       ("m1", "b1", "m2", "b2", "ask", "key", "other"))
    xmin, xmax, ymin, ymax = v["window"]
    rng = v["rng"]
    l1, l2 = _which(m1, m2), _which(m2, m1)
    pool = [Mis(f"read the other coordinate of the crossing point instead of {ask}",
                other),
            Mis(_y_axis(l1, b1, ymin, ymax), b1),
            Mis(_y_axis(l2, b2, ymin, ymax), b2),
            Mis(f"read the crossing's {ask}-coordinate on the wrong side of the origin",
                -key),
            Mis("read the crossing one gridline "
                + ("to the right of" if ask == "x" else "above") + " where it is",
                key + 1),
            Mis("read the crossing one gridline "
                + ("to the left of" if ask == "x" else "below") + " where it is",
                key - 1)]
    if ask == "x":
        for line, m, b in ((l1, m1, b1), (l2, m2, b2)):
            if m and xmin <= -b / m <= xmax:
                pool.append(Mis(f"read where {line} meets the x-axis instead of where "
                                "the lines meet", -b / m))
    fmt = v["fmt"] or ("spr" if rng.random() < 0.5 else "mcq")
    P = dict(v["P"], kind="sys_graph_value_alt1")
    return _numeric_item("sys.graph_value_alt1", "a coordinate read off a graph",
                         "easy", v["seed"], v["stem"], fmt, key, v["rationale"], P,
                         pool, rng, (2, 1, 1, 1.4), figure=v["fig"])


# ----------------------------------------------- easy: a small count and a total

def purchase_solve_easy1_alt1(rng: random.Random, seed: int, **kw) -> Item:
    return V.purchase_solve_easy1(rng, seed, _alt=_purchase_easy, **kw)


def _purchase_easy(v: dict) -> Item:
    d, n, p, qq, t, x0, y0, key = (v[k_] for k_ in
                                   ("d", "n", "p", "qq", "t", "x0", "y0", "key"))
    rng = v["rng"]
    first = d["ask"] == "first"
    va, vb = (p, qq) if first else (qq, p)          # the asked kind's value, the other's
    each, kinds, per, pers = d["each"], d["kinds"], d["per"], d["pers"]
    extra = t - vb * n                              # over "every one was the other kind"
    short = va * n - t                              # under "every one was the asked kind"
    pool = [
        Mis(f"counted the other {each} instead", y0 if first else x0),
        Mis(f"split the count evenly between the two {kinds}", n / 2),
        Mis(f"assumed every one was the other {each}, then stopped at the extra "
            f"without dividing by the difference in {pers}", extra),
        Mis(f"assumed every one was the other {each}, then divided the extra by the "
            f"{per} of the kind asked about instead of by the difference in {pers}",
            extra / va),
        Mis(f"assumed every one was the other {each}, then divided the extra by the "
            f"sum of the two {pers} instead of their difference", extra / (va + vb)),
        Mis(f"assumed every one was the kind asked about, then stopped at the shortfall "
            f"without dividing by the difference in {pers}", short),
        Mis(f"divided the total by the {per} of the kind asked about instead of "
            "solving the system", t / va),
        Mis(f"subtracted the count from the total without using the {pers}", t - n),
        Mis(f"divided the total by the two {pers} added together, as if there were "
            "equally many of each", t / (va + vb)),
    ]
    fmt = v["fmt"] or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "mcq":
        # a count of one kind at or above the whole count is crossed off without the
        # mathematics: with three of them the key was the only option left, so at
        # most one such mistake is offered (as in the parent)
        over = [m for m in pool if m.value is not None and m.value >= n]
        pool = [m for m in pool if m.value is None or m.value < n]
        if over:
            pool.append(rng.choice(over))
    P = dict(v["P"], kind="sys_purchase_easy_alt1")
    return _numeric_item("sys.purchase_solve_easy1_alt1", "a system from a small purchase",
                         "easy", v["seed"], v["stem"], fmt, key, v["rationale"], P, pool,
                         rng, (0.2, 1, 1.2, 6), whole=True, positive=True)


# ----------------------------------------- one quantity as a multiple of the other

ASK_FIRST = {
    "ballot": "Based on these data, how many people voted in favor of the proposal?",
    "survey": "How many people chose the first option?",
}
ASK_SECOND = {
    "ballot": "Based on these data, how many people voted against the proposal?",
    "survey": "How many people chose the second option?",
}


def relation_pair_alt1(rng: random.Random, seed: int, *, scene=None, k=None, d=None,
                       g=None, ask=None) -> Item:
    """A is k times B; their sum or their difference is given; how many of A, or B?"""
    s = C.RELATIONS[rng.randrange(len(C.RELATIONS))] if scene is None else \
        next(x for x in C.RELATIONS if x["key"] == scene)
    if s["spr"]:
        # the total-and-offset stories are grid-ins; the parent's are already right
        item = C.relation_pair(rng, seed, scene=s["key"], k=k, d=d, g=g)
        item.template = "sys.relation_pair_alt1"
        item.params = dict(item.params, kind="sys_relation_pair_alt1")
        return item
    k = Q(int(k) if k is not None else rng.randint(3, 6))
    g = Q(int(g) if g is not None else rng.choice([1500, 2400, 15000, 240, 36]))
    ask = ask or rng.choice(["first", "second"])
    second = g / (k - 1)
    first = k * second
    if second.denominator != 1 or second <= 0:
        raise ItemError("the story would need a fraction of a person")
    key = first if ask == "first" else second
    head = s["text"].rsplit("?", 1)[0]
    head = head[:head.rfind(".") + 1] if s["key"] == "survey" else \
        head[:head.rfind("Based on")].rstrip()
    stem = sent(head.format(k=num(k), d=num(0), g=num(g)) + " "
                + (ASK_FIRST if ask == "first" else ASK_SECOND)[s["key"]])
    pool = [
        Mis("reported the stated difference itself", g),
        Mis("found the other group instead", second if ask == "first" else first),
        Mis("found both groups and added them", first + second),
        Mis("took the stated difference as the smaller group and multiplied it by "
            f"{num(k)}", k * g),
    ]
    if ask == "second":
        pool += [Mis(f"divided the stated difference by {num(k)} instead of by one less "
                     f"than {num(k)}", g / k),
                 Mis("added the two groups instead of subtracting them, dividing the "
                     f"stated difference by one more than {num(k)}", g / (k + 1))]
    else:
        pool += [Mis("added the two groups instead of subtracting them, dividing the "
                     f"stated difference by one more than {num(k)}, then multiplied by "
                     f"{num(k)}", k * g / (k + 1))]
    P = {"kind": "sys_relation_pair_alt1", "scene": s["key"], "link": s["link"],
         "ask": ask, "k": _p(k), "d": _p(0), "g": _p(g)}
    rationale = sent(f"If s is the second group, the first is {num(k)}s, so "
                     f"{num(k)}s {MINUS} s = {num(g)}. That gives {num(k - 1)}s = "
                     f"{num(g)}, so the second group is {num(second)} and the first is "
                     f"{num(first)}.")
    return _numeric_item("sys.relation_pair_alt1", "a multiple and a total", "medium",
                         seed, stem, "mcq", key, rationale, P, pool, rng,
                         (2, 1, 1, 2), whole=True, positive=True)
