"""Task 5 corrected siblings (meeting 2026-12-07, "review the traps before launch").

Each template here is `<parent>_alt<k>` for one parent whose wrong answers gave
the key away: the key sat on one letter in most draws, was the midpoint of two
other options, or was the one option the others were simple transforms of.
The mathematics, the stems, the difficulty and the formats are the parent's.
What changes is how the three wrong answers are chosen: from a named pool with
misconceptions on both sides of the key, so the key's letter moves with the
mathematics (`_spread`), and never in a set where the key is the hub, the
midpoint or the middle of an evenly spaced set (`_gives_away`).

A parent with several modes keeps every mode: a mode whose options were never
the problem is drawn by the parent's own code and only renamed, so the sibling
makes every (difficulty, format) the parent makes. `satbank.serving.REPLACED`
serves each sibling in place of its parent; the parent still generates by
template and seed for saved questions. Nothing here changes a parent's items.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ..common import MINUS, dec, ex, num, pair, pick, q, sig, text_item, value_item, year
from ..figures import context_curve
from . import bb_more as BBM
from . import evaluate as E
from . import exp_forms as X
from . import graphs as G
from . import interpret as N
from . import m1_alts as M1A

__all__ = ["abs_solve_alt1", "exp_evaluate_alt1", "exp_steps_alt1", "graph_context_alt3",
           "graph_context_alt4", "graph_context_alt5", "solve_value_alt2",
           "exp_constants_alt2", "x_intercept_easy1_alt1", "interpret_initial_alt2"]


# ------------------------------------------------------------------ helpers

_SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10),
           Q(1, 100), Q(-1), Q(-2), Q(-1, 2))


def _related(a: Q, b: Q) -> bool:
    """b is a, times 2, 3, 4, 10, 100 or their inverses, negated, inverted or squared."""
    if a == 0 or b == 0:
        return False
    return (b / a in _SIMPLE or a * b in (1, -1) or b == a * a or a == b * b)


def _gives_away(key, values) -> bool:
    """True when the key is findable from the four numbers without the mathematics.

    The key is the one option the others are simple transforms of (a hub), the
    middle rung of a ladder (key/r and key·r both printed), the midpoint of two
    other options, the middle of an evenly spaced set, or three spreads or more
    from the other three.
    """
    key = q(key)
    vals = [q(v) for v in values]
    k = vals.index(key)
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a) for a in range(4)]
    if edges[k] >= 2 and edges.count(edges[k]) == 1 and edges[k] == max(edges):
        return True
    if key and any(key * r in vals and key / r in vals for r in (2, 3, 4, 10)):
        return True
    s = sorted(vals)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and d[0] == d[1] == d[2] and key in (s[1], s[2]):
        return True
    if any(vals[k] * 2 == vals[b] + vals[c] for b in range(4) for c in range(b + 1, 4)
           if k not in (b, c)):
        return True
    rest = [v for i, v in enumerate(vals) if i != k]
    spread = max(rest) - min(rest)
    return spread > 0 and min(abs(key - v) for v in rest) >= 3 * spread


def _spread(key, pool: list, rng: random.Random, weights=(1, 1, 1, 1),
            signed: bool = True, guard: bool = True) -> list:
    """Three named wrong answers, nb of them below the key and 3 − nb above.

    nb is drawn with `weights` over 0..3, so the key's letter is spread across
    A to D by misconceptions on both sides of it. A draw the pool cannot fill,
    or whose four options give the key away, is rejected (the registry redraws).
    """
    key = q(key)
    seen, below, above = {key}, [], []
    for m in pool:
        if m is None or m.value is None:
            continue
        v = q(m.value)
        if v in seen or (not signed and v <= 0):
            continue
        seen.add(v)
        (below if v < key else above).append(m)
    nb = rng.choices(range(4), weights=weights)[0]
    if nb > len(below) or 3 - nb > len(above):
        raise ItemError("this draw cannot put the key in the letter it drew")
    picked = rng.sample(below, nb) + rng.sample(above, 3 - nb)
    if guard and _gives_away(key, [key] + [m.value for m in picked]):
        raise ItemError("the four options would give the key away")
    return picked


def _renamed(item: Item, template: str) -> Item:
    """A parent's item, re-labelled as the sibling's (its own kind, its own name)."""
    item.template = template
    params = dict(item.params)
    params["kind"] = params["kind"] + "_" + template.rsplit("_", 1)[1]
    item.params = params
    return item


# ======================================================= abs_solve: |x − kx|

def abs_solve_alt1(rng: random.Random, seed: int, *, k=None, m=None,
                   target=None) -> object:
    """f(x) = |x − kx|; which a makes f(m) − f(a) equal a printed number?"""
    # k = 2 makes f(a) equal a itself, which leaves nothing to name above the key
    k = int(k if k is not None else rng.randint(3, 9))
    m = int(m if m is not None else rng.randint(2, 9))
    fm = abs(m - k * m)
    if target is None:
        a_ = rng.randint(m + 1, m + 12)
        target = fm - (k - 1) * a_
    target = int(target)
    fa = fm - target
    if fa <= 0 or fa % (k - 1):
        raise ItemError("the value of a must be a whole number")
    key = q(fa // (k - 1))
    t = num(target)
    pool = [
        Mis("gave the input already used", q(m)),
        Mis(f"evaluated only the {MINUS}{k}x term at x = {m} and gave that value",
            q(-k * m)),
        Mis(f"took f(a) to be {fm} + ({t}) instead of {fm} {MINUS} ({t})",
            q(fm + target) / (k - 1)),
        Mis(f"dropped f({m}) and solved f(a) = {num(-target)}", q(-target) / (k - 1)),
        Mis(f"divided f(a) = {fa} by {k} instead of by {k - 1}",
            Q(fa, k) if fa % k == 0 else None),
        Mis("gave the value of f(a) rather than a", q(fa)),
        Mis(f"multiplied f(a) = {fa} by {k - 1} instead of dividing by {k - 1}",
            q(fa * (k - 1))),
        Mis(f"multiplied f({m}) = {fm} by {k - 1} instead of dividing f(a) by {k - 1}",
            q((k - 1) * fm)),
    ]
    # a = −key also satisfies the equation, so it is never offered
    pool = [mm for mm in pool if mm.value is None or q(mm.value) != -key]
    stem = (f"The function f is defined by f(x) = |x {MINUS} {k}x|. What value of a "
            f"satisfies f({m}) {MINUS} f(a) = {t}?")
    P = {"kind": "nlf_abs_solve_alt1", "k": k, "m": m, "target": target}
    return value_item("nlfunc.abs_solve_alt1", "solving with an absolute value", "medium",
                      seed, stem, key, _spread(key, pool, rng), rng, P,
                      f"f({m}) = {fm}, so f(a) = {fa} and |{1 - k}a| = {fa} gives "
                      f"a = ±{num(key)}.")


# ===================================================== exp_evaluate: a(b^x)

def exp_evaluate_alt1(rng: random.Random, seed: int, *, a=None, base=None, x0=None,
                      name=None, frame=None, fmt="mcq") -> object:
    """f(x) = a(b^x); what is f(x0)?  The parent's rules and stems."""
    name = name or rng.choice(E.NAMES)
    frame = rng.randrange(len(E.FRAMES)) if frame is None else frame
    a = q(a if a is not None else rng.choice([2, 3, 4, 5, 6, 10, 270, 500]))
    base = q(base if base is not None else rng.choice([2, 3, 4, 5, Q(1, 10), Q(1, 2)]))
    x0 = q(x0 if x0 is not None else rng.choice([0, 2, 3]))
    if a <= 0 or base <= 0 or base == 1:
        raise ItemError("an exponential needs a positive base other than 1")
    if x0 == 1:
        raise ItemError("an exponent of 1 collapses the wrong answers onto the key")
    n = int(x0)
    rule = E.fn(name, "x", f"{num(a)}({num(base)}^x)")
    key = a * base ** n
    pool = [
        Mis("gave the power alone, leaving the coefficient out", base ** n),
        Mis("multiplied the base by the exponent instead of raising the base to that "
            "power", a * base * x0),
        Mis("raised the coefficient to the power as well as the base", (a * base) ** n),
        Mis("multiplied by the base once regardless of the exponent", a * base),
        Mis(f"raised the base to the power {n - 1} instead of {n}", a * base ** (n - 1)),
        Mis(f"raised the base to the power {n + 1} instead of {n}", a * base ** (n + 1)),
        Mis("added the power to the coefficient instead of multiplying", a + base ** n),
        Mis("raised the coefficient to the power instead of the base", a ** n * base),
    ]
    why = (f"{num(base)} raised to the power {num(x0)} is {num(base ** n)}, so "
           f"{name}({num(x0)}) = {num(a)} · {num(base ** n)} = {num(key)}.")
    P = {"kind": "nlf_exp_evaluate_alt1", "a": [a.numerator, a.denominator],
         "base": [base.numerator, base.denominator], "x0": [x0.numerator, x0.denominator]}
    return value_item("nlfunc.exp_evaluate_alt1", "evaluating an exponential function",
                      "easy", seed, E._stem(frame, name, rule, num(x0)), key,
                      _spread(key, pool, rng), rng, P, why, fmt=fmt)


# =============================================== exp_steps: Moore's law years

def exp_steps_alt1(rng: random.Random, seed: int, *, ask=None, mode=None) -> object:
    """The parent's geometric sequences; the doubling-years question re-balanced."""
    ask = ask or rng.choice(["value", "steps"])
    if ask == "value":
        return _renamed(X.exp_steps(rng, seed, ask=ask, mode=mode), "nlfunc.exp_steps_alt1")
    mode = mode or rng.choice(["moore", "culture"])
    if mode == "culture":
        return _culture_days(rng, seed)
    if mode != "moore":
        return _renamed(X.exp_steps(rng, seed, ask=ask, mode=mode), "nlfunc.exp_steps_alt1")

    power = rng.randint(2, 5)
    k = rng.choice([2, 3])
    y0 = rng.randrange(1970, 2005)
    a = rng.randrange(20, 90) * 10000
    target = a * 2 ** power
    key = q(y0 + k * power)
    pool = [
        Mis("counted a single doubling", q(y0 + k)),
        Mis("counted one doubling too few", q(y0 + k * (power - 1))),
        Mis(f"doubled once a year instead of once every {k} years", q(y0 + power)),
        Mis(f"added {2 ** power} years, the ratio of the two counts, instead of "
            f"{power} periods of {k} years", q(y0 + 2 ** power)),
        Mis("counted one doubling too many", q(y0 + k * (power + 1))),
        Mis("multiplied the period by the ratio rather than by the number of doublings",
            q(y0 + k * 2 ** power)),
    ]
    stem = X.MOORE.format(k=num(k), y0=year(y0), a=num(a), target=num(target))
    why = (f"{num(target)} is {num(2 ** power)} times {num(a)}, which is "
           f"{num(power)} doublings, so it takes {num(k * power)} years: "
           f"{year(y0 + k * power)}.")
    P = {"kind": "nlf_exp_steps_alt1", "ask": "steps", "mode": "moore", "y0": y0, "k": k,
         "a": a, "power": power}
    return value_item("nlfunc.exp_steps_alt1", "how long a doubling takes", "medium",
                      seed, stem, key, _spread(key, pool, rng), rng, P, why,
                      fmt_value=lambda v: year(v), signed=False)


def _printed_not_above(v) -> bool:
    """The count's mantissa printed to one decimal (as X._sci does) is at most the count's own."""
    m = q(v)
    while m >= 10:
        m /= 10
    while m < 1:
        m *= 10
    return Q(dec(m, 1)) <= m


def _culture_days(rng: random.Random, seed: int) -> object:
    """The parent's bacteria table (hard): on which day does the count reach a printed total?

    The parent offers no_offset, from_third and half (two_short when two of them
    coincide), all below the key, so the greatest option was the key in every
    draw. As in exp_steps_alt2's table frame, one draw in three offers the one
    doubling too many in place of no_offset (the key second greatest) and one in
    three offers both mistakes above the key (the key second least). Never
    no_offset with plus_two, nor two_short with past_last, which would make the
    key their midpoint.
    """
    # The parent draws a count from 2 to 5 before it branches and keeps it only
    # when it is 5, so this frame keeps the parent's share of draws and every
    # other frame's seed makes the same item. The parent then reused that 5, so
    # its key was always day 6; the doublings are drawn here from the parent's
    # stated 7 to 14 (the source item has 11), keeping only the counts whose
    # printed total (one decimal) is not above the true count, so the key day
    # really reaches it and the day after it is not also defensible.
    if rng.randint(2, 5) < X.rows_shown() + 2:
        raise ItemError("the parent's frame share: this draw goes to another frame")
    start = rng.choice([25, 50, 15, 20])
    exp0 = rng.choice([4, 5, 6])
    power = rng.choice([p for p in range(7, 15) if _printed_not_above(q(start) * 2 ** p)])
    m = power + 1
    table = [["Day", "Number of bacteria per milliliter at end of day"]]
    for i in range(X.rows_shown()):
        table.append([str(i + 1), X._sci(q(start) * 2 ** i / 10, exp0)])
    target = X._sci(q(start) * 2 ** power / 10, exp0)
    pool = {
        "no_offset": ("counted the doublings but forgot that the table starts on day 1",
                      pair(f"Day {power}", power)),
        "half": ("halved the number of doublings", pair(f"Day {power // 2 + 1}", power // 2 + 1)),
        "from_third": ("counted the doublings from the third row of the table and "
                       "forgot to add those first days on", pair(f"Day {power - 2}", power - 2)),
        "two_short": ("counted two doublings too few", pair(f"Day {power - 1}", power - 1)),
        "plus_two": ("counted one doubling too many", pair(f"Day {power + 2}", power + 2)),
        "past_last": ("counted the doublings needed from the first row but added them to the "
                      "last day shown, day 3", pair(f"Day {power + 3}", power + 3)),
    }
    parent = ["no_offset", "from_third", "half", "two_short"]
    over = ["plus_two", "from_third", "two_short", "half"]
    both = ["plus_two", "past_last", "from_third", "half"]
    u = rng.random()
    for names in ([over, parent] if u < 1 / 3 else [both, over, parent] if u < 2 / 3 else [parent]):
        seen, order = set(), []
        for nm in names:
            d = pool[nm][1][1][0]
            if d >= 1 and d != m and d not in seen:
                seen.add(d)
                order.append(nm)
        order = order[:3]
        if len(order) == 3 and not _gives_away(m, [m] + [pool[nm][1][1][0] for nm in order]):
            break
    else:
        raise ItemError("the four days would give the key away")
    why = (f"The count doubles every day, so it is multiplied by {num(2 ** power)} "
           f"after {num(power)} more days: day {num(m)}.")
    P = {"kind": "nlf_exp_steps_alt1", "ask": "steps", "mode": "culture", "start": start,
         "exp0": exp0, "power": power}
    return text_item("nlfunc.exp_steps_alt1", "the day a doubling count is reached", "hard",
                     seed, X.CULTURE.format(target=target), f"Day {m}", sig(m),
                     pick(pool, order), rng, P, why, table=table)


# ======================================= graph_context: a curve in a context

def _start_pool(a: int, base, span: int, step: int, time: str) -> list:
    """Misreadings of a drawn exponential's starting value, a, four gridlines up."""
    def read(x):
        return q(round(a * float(base) ** x / step) * step)
    return [
        Mis("read the value where the axes meet", q(0)),
        Mis("read the vertical scale ten times too small", Q(a, 10)),
        Mis("read the gridline just below where the curve meets the vertical axis",
            q(a - step)),
        Mis("read the gridline just above where the curve meets the vertical axis",
            q(a + step)),
        Mis(f"read the curve at x = 4, four {time} along, instead of at x = 0", read(4)),
        Mis(f"read the curve at x = {span}, the right end, instead of at x = 0",
            read(span)),
        Mis("read the vertical scale ten times too large", q(10 * a)),
    ]


def _peak_pool(peak: int, top: int, xmax: int, xstep: int) -> list:
    """Misreadings of where a drawn parabola peaks, on a horizontal axis gridlined
    every xstep; the curve is at its starting height again at x = 2·peak."""
    on_grid = peak % xstep == 0
    return [
        Mis("read the left end of the horizontal axis instead of the peak", q(0)),
        Mis("read the first gridline instead of the peak", q(xstep)),
        Mis(f"read the gridline just left of the highest point, {num(peak - xstep)}",
            q(peak - xstep) if on_grid and peak - xstep > xstep else None),
        Mis(f"read the gridline just right of the highest point, {num(peak + xstep)}",
            q(peak + xstep) if on_grid and peak + xstep < xmax else None),
        Mis("gave the input at which the curve is back down to its starting height",
            q(2 * peak)),
        Mis("read the far end of the horizontal axis", q(xmax)),
        Mis("gave the greatest value rather than the input at which it happens", q(top)),
    ]


def _apart(key, pool: list, gap) -> list:
    """Only wrong answers a reader of the chart can tell from the key."""
    return [m for m in pool if m.value is not None and abs(q(m.value) - q(key)) >= gap]


PEAK_WEIGHTS = (1, 1, 1, 2)          # a key with three readings below it is the rare draw
# graph_context's own peak always lands on the 1,250 meter mark (a later peak would put
# the curve below the axis at the left edge), with only two readings below it, so it is
# never D; its starting-value mode, which reaches every letter, makes up the difference
SWISS_WEIGHTS = (1, 1, 1, 0)
# graph_context_alt1's decaying situations put most readings below the starting value
START_WEIGHTS = (1, 1, 1, 0.6)


def graph_context_alt3(rng: random.Random, seed: int, *, mode=None) -> object:
    """graph_context's starting value or peak, with readings on both sides of the key."""
    mode = mode or rng.choice(["start", "peak"])

    if mode == "start":
        d = G.START_CTX[rng.randrange(len(G.START_CTX))]
        a = rng.choice([12, 16, 20, 24, 28, 32, 36, 40]) * 1000
        base = Q(rng.randint(103, 107), 100)
        y0 = rng.randrange(1980, 2015)
        if d is G.START_CTX[0] and y0 == 2010:
            # College Board's own stem (practice skips an official question)
            raise ItemError("this stem is the official item's, word for word")
        span = 10
        step = a // 4
        grown = a * float(base) ** span
        top = step * int(grown / step + 0.999)
        if top > 8 * step:
            raise ItemError("the curve would run off the top of the drawn window")
        key = q(a)

        def fnc(x, a=a, base=float(base)):
            return a * base ** x

        fig = context_curve(fnc, 0, span, 0, top, xlabel=f"Years after {year(y0)}",
                            ylabel=f"Number of {d['thing']}", xstep=2, ystep=step,
                            dots=[(0, a)])
        pool = _apart(key, _start_pool(a, base, span, step, "years"), step)
        stem = G.START.format(thing=d["thing"], place=d["place"], y0=year(y0))
        why = (f"The curve starts at {num(a)} when x = 0, which is {year(y0)}, so the "
               f"model estimates {num(a)} {d['thing']} in {year(y0)}.")
        P = {"kind": "nlf_graph_context_alt3", "mode": mode, "a": a,
             "base": [base.numerator, base.denominator], "span": span, "step": step}
        return value_item("nlfunc.graph_context_alt3", "a starting value read off a graph",
                          "easy", seed, stem, key, _spread(key, pool, rng),
                          rng, P, why, figure=fig)

    # the Swiss frame is College Board's own stem, word for word, and has no number in
    # it to vary, so practice would skip every one of its draws
    d = G.PEAK_CTX[1]
    peak = rng.randrange(5, 12) * 250
    top = rng.randrange(8, 16) * 1000
    xmax, xstep = 3000, 500
    if not (xstep <= peak <= xmax - xstep):
        raise ItemError("the peak must sit inside the drawn window")
    a = Q(top) / Q((xmax - peak) ** 2)
    if top - float(a) * peak ** 2 <= 0:
        raise ItemError("the curve must still be above the axis at the left edge")

    def fnc(x, a=float(a), peak=peak, top=top):
        return top - a * (x - peak) ** 2

    fig = context_curve(fnc, 0, xmax, 0, top + 500, xlabel=d["xlabel"],
                        ylabel=d["ylabel"], xstep=xstep, ystep=2000)
    key = q(peak)
    pool = _apart(key, _peak_pool(peak, top, xmax, xstep), xstep)
    stem = G.PEAK.format(what=d["what"], axis=d["axis"], unit=d["unit"], where=d["where"])
    why = (f"The curve is highest at {num(peak)} {d['unit']}, so {d['what']} is "
           f"greatest at an {d['axis']} of about {num(peak)} {d['unit']}.")
    P = {"kind": "nlf_graph_context_alt3", "mode": mode, "peak": peak, "top": top,
         "xmax": xmax, "xstep": xstep}
    return value_item("nlfunc.graph_context_alt3", "where a modelled curve peaks", "easy",
                      seed, stem, key, _spread(key, pool, rng, SWISS_WEIGHTS), rng, P, why,
                      figure=fig)


def graph_context_alt4(rng: random.Random, seed: int, *, ctx=None) -> object:
    """graph_context_alt2's peaks in its own situations, read on both sides of the key."""
    d = M1A._ctx(M1A.PEAK_CTX, rng, ctx)
    xmax = rng.choice(d["xmax"])
    peak = rng.choice(d["peak"])
    xstep = d["xstep"]
    if d.get("physics"):
        top = 16 * (xmax - peak) ** 2
        ystep = 50 if top <= 450 else 100
        if top - 16 * peak ** 2 > 400:
            raise ItemError("a launch from higher than 400 feet is not a roof or a "
                            "cliff a reader would believe")
    else:
        lo, hi, unit = d["top"]
        top = rng.randrange(lo, hi) * unit
        ystep = d["ystep"]
    if not (2 * xstep <= peak <= xmax - xstep):
        raise ItemError("the peak must sit inside the drawn window")
    k = Q(top) / Q((xmax - peak) ** 2)
    if top - k * peak ** 2 <= 0:
        raise ItemError("the curve must still be above the axis at the left edge")
    ytop = ystep * int((top + ystep / 2) / ystep + 0.999)

    def fnc(x, k=float(k), peak=peak, top=top):
        return top - k * (x - peak) ** 2

    fig = context_curve(fnc, 0, xmax, 0, ytop, xlabel=d["xlabel"], ylabel=d["ylabel"],
                        xstep=xstep, ystep=ystep)
    key = q(peak)
    pool = [m for m in _apart(key, _peak_pool(peak, top, xmax, xstep), xstep)
            if q(m.value).denominator == 1]
    why = (f"The curve is highest at x = {num(peak)}, so that is the input at which the "
           f"modeled amount is greatest; the greatest amount itself is about "
           f"{num(top)}.")
    P = {"kind": "nlf_graph_context_alt4", "mode": "peak", "peak": peak, "top": top,
         "xmax": xmax, "xstep": xstep}
    return value_item("nlfunc.graph_context_alt4", "where a modelled curve peaks", "easy",
                      seed, d["stem"], key, _spread(key, pool, rng, PEAK_WEIGHTS), rng, P,
                      why, figure=fig)


def graph_context_alt5(rng: random.Random, seed: int, *, ctx=None) -> object:
    """graph_context_alt1's starting values in its own situations, read on both sides."""
    d = M1A._ctx(M1A.START_CTX, rng, ctx)
    a = rng.choice(d["a"]) * d["scale"]
    base = Q(rng.randrange(*d["base"]), 100)
    y0 = rng.randrange(1990, 2016)
    span, xstep = d["span"], d["xstep"]
    if a % 4:
        raise ItemError("the starting value must sit on a gridline")
    step = a // 4
    end = a * float(base) ** span
    top = step * int(max(a, end) / step + 0.999)
    if top <= a:
        top = a + step
    if top > 8 * step:
        raise ItemError("the curve would run off the top of the drawn window")
    key = q(a)

    def fnc(x, a=a, base=float(base)):
        return a * base ** x

    fig = context_curve(fnc, 0, span, 0, top, xlabel=d["xlabel"].format(y0=year(y0)),
                        ylabel=d["ylabel"], xstep=xstep, ystep=step, dots=[(0, a)])
    pool = _apart(key, _start_pool(a, base, span, step, d["time"]), step)
    stem = d["stem"].format(y0=year(y0))
    why = (f"x = 0 is the start, and the curve meets the vertical axis at {num(a)}, so "
           f"the model's starting value is {num(a)}.")
    P = {"kind": "nlf_graph_context_alt5", "mode": "start", "a": a,
         "base": [base.numerator, base.denominator], "span": span, "step": step}
    return value_item("nlfunc.graph_context_alt5", "a starting value read off a graph",
                      "easy", seed, stem, key, _spread(key, pool, rng, START_WEIGHTS), rng,
                      P, why, figure=fig)


# ================================================ solve_value: going backwards

SOLVE_WEIGHTS = (1, 1, 3, 20)        # the input is usually smaller than every printed number


def solve_value_alt2(rng: random.Random, seed: int, *, mode=None, fmt="mcq") -> object:
    """The output is given and the input is wanted: k·nᵐ = t, or ½mv² = E."""
    mode = mode or rng.choice(["power", "kinetic"])

    if mode == "power":
        name = rng.choice(E.NAMES)
        var = rng.choice(["n", "x", "t"])
        k = q(rng.randint(2, 12))
        m = rng.choice([2, 3, 3])
        root = q(rng.randint(2, 6))
        target = k * root ** m
        rule = E.fn(name, var, f"{num(k)}{E.power(var, m)}")
        key = root
        first = _exact_root(target, m)
        pool = [
            Mis("divided by the coefficient and by the exponent instead of taking a root",
                target / (k * m)),
            Mis("gave the coefficient rather than the input", k),
            Mis("divided by the coefficient but did not take the root", target / k),
            Mis(f"divided {num(target)} by the exponent instead of dividing by the "
                f"coefficient and taking the root", target / m),
            Mis(f"gave the exponent, {m}, rather than the input", q(m)),
            Mis(f"took the root and then also divided by the exponent, {m}",
                root / m if (root / m).denominator == 1 else None),
            Mis(f"treated the coefficient as part of the power, ({num(k)}{var})"
                f"{E.sup(m)} = {num(target)}", None if first is None else first / k),
        ]
        stem = E.SOLVE_POWER.format(n=name, rule=rule, v=var, t=num(target))
        why = (f"{num(k)}{E.power(var, m)} = {num(target)} gives {E.power(var, m)} = "
               f"{num(target / k)}, so {var} = {num(root)}.")
        P = {"kind": "nlf_solve_value_alt2", "mode": mode, "k": [k.numerator, k.denominator],
             "m": m, "target": [target.numerator, target.denominator]}
        skill = "solving a power equation"
    else:
        mass = q(rng.choice([2, 4, 6, 8, 10]))
        root = q(rng.randint(2, 12))
        energy = mass * root ** 2 / 2
        if energy.denominator != 1:
            raise ItemError("the printed energy must be a whole number of joules")
        key = root
        root2 = _exact_root(2 * energy, 2)
        half = _exact_root(energy / (2 * mass), 2)
        pool = [
            Mis("did not take the square root of the squared speed", 2 * energy / mass),
            Mis("doubled the energy and stopped there", 2 * energy),
            Mis("took the square root of twice the energy without dividing by the mass",
                root2),
            Mis("halved the energy instead of doubling it and did not take the square root",
                energy / (2 * mass) if (energy / (2 * mass)).denominator == 1 else None),
            Mis("divided by 2 instead of multiplying by 2 before taking the square root",
                half),
            Mis("gave the mass rather than the speed", mass),
            Mis("took the square root of the energy and then divided by the mass",
                None if _exact_root(energy, 2) is None else _exact_root(energy, 2) / mass),
        ]
        stem = E.SOLVE_KE.format(m=num(mass), e=num(energy))
        why = (f"{num(energy)} = (1/2)({num(mass)})v² gives v² = {num(2 * energy / mass)}, "
               f"so v = {num(root)}.")
        P = {"kind": "nlf_solve_value_alt2", "mode": mode,
             "mass": [mass.numerator, mass.denominator],
             "energy": [energy.numerator, energy.denominator]}
        skill = "solving a squared relationship"

    signed = mode == "power"
    return value_item("nlfunc.solve_value_alt2", skill, "medium", seed, stem, key,
                      _spread(key, pool, rng, SOLVE_WEIGHTS, signed=signed), rng, P, why,
                      fmt=fmt, signed=signed)


def _exact_root(v, n: int):
    """The exact positive n-th root of a whole number, or None."""
    v = q(v)
    if v <= 0 or v.denominator != 1:
        return None
    r = round(float(v) ** (1 / n))
    for c in (r - 1, r, r + 1):
        if c > 0 and c ** n == v:
            return q(c)
    return None


# ============================================= exp_constants: n months per rise

def exp_constants_alt2(rng: random.Random, seed: int, *, mode=None) -> object:
    """The parent's constants; the months question with wrong answers both sides."""
    mode = mode or rng.choice(["sum", "next_value", "months"])
    if mode != "months":
        return _renamed(BBM.exp_constants(rng, seed, mode=mode), "nlfunc.exp_constants_alt2")

    A = rng.randrange(100, 900, 10)
    r = Q(rng.randint(2, 9), 100)
    p = rng.choice([2, 3, 4, 6])
    qq = rng.choice([2, 3, 4, 6])
    key = Q(12 * qq, p)
    if p == qq or key.denominator != 1 or len({key, 12, Q(12 * p, qq), 12 * p}) < 4:
        raise ItemError("the period must be a whole, distinct number of months")
    if p % qq == 0:
        raise ItemError("a whole-number fraction like 6/2 would never be printed as one")
    frac = f"{p}/{qq}"
    pool = [
        Mis("took the rise to happen once a year", q(12)),
        Mis(f"multiplied 12 by {frac} instead of dividing", Q(12 * p, qq)),
        Mis(f"multiplied 12 by the numerator, {p}", q(12 * p)),
        Mis(f"multiplied 12 by the denominator, {qq}, and ignored the numerator",
            q(12 * qq)),
        Mis(f"divided 12 by the numerator, {p}, and ignored the denominator", Q(12, p)),
        Mis("gave the period in years rather than in months",
            Q(qq, p) if Q(qq, p).denominator == 1 else None),
    ]
    stem = (f"P(t) = {A}({BBM.dec(1 + r, 2)})^(({p}/{qq})t) The function P models the "
            f"population, in thousands, of a certain city t years after 2003. According "
            f"to the model, the population is predicted to increase by "
            f"{num(100 * r)}% every n months. What is the value of n?")
    P = {"kind": "nlf_exp_constants_alt2", "mode": "months", "p": p, "q": qq}
    return value_item("nlfunc.exp_constants_alt2", "how often a model rises by its percent",
                      "hard", seed, stem, key, _spread(key, pool, rng), rng, P,
                      f"The exponent rises by 1 when t rises by {num(Q(qq, p))} years, "
                      f"which is {num(key)} months.", signed=False)


# ================================================ x_intercept_easy1: zeros

def x_intercept_easy1_alt1(rng: random.Random, seed: int, *, lead=None, roots=None,
                           fmt=None) -> object:
    """y = a(x − r)(x − s)(x − t): an x-coordinate of an x-intercept.

    The wrong answers are the numbers printed in the other two factors and the
    leading coefficient. The key's own sign flip is left out: printed beside the
    key it makes a pair of opposites with the key always in it.
    """
    lead = int(lead if lead is not None else rng.randint(2, 6))
    roots = [q(r) for r in (roots or rng.sample([v for v in range(-15, 16) if v], 3))]
    if len(set(roots)) < 3:
        raise ItemError("the three zeros must differ")
    fmt = fmt or rng.choice(["mcq", "spr"])
    factors = [f"(x {MINUS} {num(r)})" if r > 0 else f"(x + {num(-r)})" for r in roots]
    body = "".join(factors)
    stem = (f"What is an x-coordinate of an x-intercept of the graph of "
            f"y = {lead}{body} in the xy-plane?")
    key = roots[0]
    P = {"kind": "nlf_x_intercept_easy1_alt1",
         "roots": [[r.numerator, r.denominator] for r in roots], "lead": lead}
    if fmt == "spr":
        P["fmt"] = "spr"
        keyx = ex(key)
        entered = ", ".join(ex(r).gridin() for r in roots)
        zeros = set(roots)
        wrong = [Mis(f"used the number printed in the factor {f}, not the zero it gives",
                     ex(-r)) for f, r in zip(factors, roots) if -r not in zeros]
        if lead not in zeros:
            wrong.append(Mis("gave the leading coefficient", ex(lead)))
        return Item("nlfunc.x_intercept_easy1_alt1", "a zero of a factored cubic", "easy",
                    seed, stem, "spr", keyx, entered,
                    "The graph meets the x-axis where a factor is 0: x = "
                    + ", ".join(num(r) for r in roots[:2]) + " or " + num(roots[2])
                    + ", and any of the three is a right answer.", params=P,
                    spr_mistakes=gridin_mistakes(keyx, wrong))
    zeros = set(roots)
    pool = [Mis(f"used the number printed in the factor {f}, not the zero it gives", -r)
            for f, r in zip(factors[1:], roots[1:])]
    pool.append(Mis("gave the leading coefficient", q(lead)))
    pool = [m for m in pool if q(m.value) not in zeros]
    if len({q(m.value) for m in pool}) < 3:
        raise ItemError("fewer than three named wrong answers")
    values = [key] + [m.value for m in pool]
    if len(set(values)) < 4 or _gives_away(key, values):
        raise ItemError("the four options would give the key away")
    return value_item("nlfunc.x_intercept_easy1_alt1", "a zero of a factored cubic", "easy",
                      seed, stem, key, pool, rng, P,
                      f"The factor with {num(key)} is zero at x = {num(key)}.")


# ================================== interpret_initial: two statements both true

def interpret_initial_alt2(rng: random.Random, seed: int) -> object:
    """The parent's interpretations of a coefficient, with each model going the way
    its frame says.

    The parent draws a base between 0.55 and 1.94 whatever the frame. In the
    advertisements frame a growing model is least at its start, so "the minimum
    ... was {a}" becomes a second true statement beside the key; the beetle frame
    describes a program to reduce the population and offers percent decreases;
    the traffic and employees frames offer increases. The sibling keeps only
    draws whose model goes the way its frame says.
    """
    item = N.interpret_initial(rng, seed)
    if item.params["ctx"] == "employees":
        # the parent prints 400 to 9,800 employees at one restaurant; a restaurant has tens (trap review,
        # meeting 2026-12-07), so this frame is redrawn with a believable staff of 12 to 59 growing 2% to 15% a year
        at = next(i for i, d in enumerate(N.INITIAL_CTX) if d["name"] == "employees")
        item = N.interpret_initial(rng, seed, ctx=at, a=rng.randrange(12, 60),
                                  b=Q(rng.randrange(102, 116), 100))
        if item.params["a"] == 100 * (Q(*item.params["base"]) - 1):
            # 15(1.15)^t: "the percent increase ... each year" would be a second true option (review of wave 2)
            raise ItemError("the coefficient would also be the yearly percent")
        # the parent's explanation names a start year this frame's stem never prints
        item.rationale = (f"At t = 0 the power is 1, so {item.params['a']} is the model's value at the start, "
                          f"when the restaurant opened.")
    base = Q(*item.params["base"])
    falls = {"adverts": True, "beetles": True, "traffic": False, "employees": False}
    want = falls.get(item.params["ctx"])
    if want is not None and (base < 1) != want:
        raise ItemError("the model must go the way its frame describes")
    return _renamed(item, "nlfunc.interpret_initial_alt2")
