"""A corrected sibling from the task 3 T1 review (meeting 2026-12-07), written under the task 5 kind B rules
(spec/meeting-2026-12-07/traps/MATH-WRITER.md): it replaces its parent in serving (satbank/serving.py REPLACED),
and the parent keeps generating by (template, seed) for saved questions.

  le2.graph_unit_mass_alt3   le2.graph_unit_mass_alt1: two of its four named wrong answers were the intercept
                             counts (60 to 200), which beside a key of a few pounds cannot be a weight, so in 23% of
                             draws (seeds 0 to 999) at most one wrong option was within four times the key and the
                             key could be found by size alone. Same contexts, stems, tier and format; every wrong
                             answer is now the size of one item's weight: the other item's weight, the total over the
                             two intercepts added or averaged, and the total over the asked intercept misread by one
                             gridline either way. Named mistakes on both sides of the key spread the letters.

Nothing here edits the parent or a helper it uses; its context list is read, never changed.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis
from ....plot import chart_series
from ..common import choose, ex, numtext, q
from .bb import _span
from .m2alts import GRID_ALT, SLACK_ALT, UNIT_MASS_ALT

__all__ = ["graph_unit_mass_alt3"]


def graph_unit_mass_alt3(rng: random.Random, seed: int, *, ctx=None, mx=None, my=None, na=None, nb=None,
                         ask=None, wrongs=None) -> Item:
    """The total divided by an intercept read off the graph, to the nearest choice (le2.graph_unit_mass_alt1's
    situations), with wrong answers of the key's own size."""
    i = rng.randrange(len(UNIT_MASS_ALT)) if ctx is None else ctx
    d = UNIT_MASS_ALT[i]
    MX = int(mx if mx is not None else rng.randint(d["m"][0], int(d["m"][1] / d["ratio"])))
    if my is not None:
        MY = int(my)
    else:
        lo = -(-d["ratio"].numerator * MX // d["ratio"].denominator)
        hi = min(d["m"][1], 3 * MX)
        if hi < lo:
            raise ItemError("no heavier mass fits this context's range")
        MY = rng.randint(lo, hi)
    NA = int(na if na is not None else _span(rng, d["n"]))
    NB = int(nb if nb is not None else _span(rng, d["n"]))
    ask = ask or rng.choice(["x", "y"])
    T = MX * NA + MY * NB
    XI, YI = Q(T, MX), Q(T, MY)
    if MY < d["ratio"] * MX:
        raise ItemError("the second kind is the clearly heavier one")
    if not (60 <= XI <= 200 and 60 <= YI <= 200):
        raise ItemError("both intercepts must be readable on a grid labelled by 20s")
    key, other = (MX, MY) if ask == "x" else (MY, MX)
    I_ask, I_other = (XI, YI) if ask == "x" else (YI, XI)
    read, read_other = round(float(I_ask)), round(float(I_other))
    est = T / read
    w = d["mass"]
    pool = {
        "other": Mis(f"divided by the intercept on the other axis, which gives the {w} of each "
                     f"{d['yn'] if ask == 'x' else d['xn']}", ex(other)),
        "sum": Mis("divided the total by the sum of the two intercepts", ex(round(T / (read + read_other)))),
        "avg": Mis("divided the total by the average of the two intercepts",
                   ex(round(2 * T / (read + read_other)))),
        "grid_up": Mis("read the intercept one gridline too far from the origin",
                       ex(round(T / (read + GRID_ALT)))),
        "grid_down": Mis("read the intercept one gridline too near the origin",
                         ex(round(T / (read - GRID_ALT)))),
    }
    if wrongs:
        mistakes = [pool[k] for k in wrongs[:3]]
    else:
        seen, below, above = {key}, [], []
        for k in pool:
            v = float(pool[k].value)
            if v in seen or v <= 0:
                continue
            seen.add(v)
            (below if v < key else above).append(k)
        room = [t for t in range(4) if t <= len(below) and 3 - t <= len(above)]
        if not room:
            raise ItemError("too few distinct named mistakes")
        # asking for the lighter item leaves two of these below the key, the heavier one above it: the weights
        # even out the letters across the two asks
        prefer = {0: 3, 1: 3, 2: 1} if ask == "x" else {2: 2, 3: 3}
        t = rng.choices(room, [prefer.get(r_, 1) for r_ in room])[0]
        mistakes = [pool[k] for k in rng.sample(below, t) + rng.sample(above, 3 - t)]
    opts = [key] + [float(m.value) for m in mistakes]
    if len(set(opts)) != 4 or min(opts) <= 0:
        raise ItemError("the four options must differ")
    # the parent's reading guard, unchanged
    if abs(est - key) > 0.02 * key or min(abs(est - o) for o in opts if o != key) < 0.10 * key:
        raise ItemError("the estimate read off the graph does not single out the key")
    for r_ in (I_ask - SLACK_ALT, I_ask + SLACK_ALT):
        e_ = T / r_
        if min(abs(e_ - o) for o in opts if o != key) <= abs(e_ - key):
            raise ItemError("a reading within a quarter gridline picks another option")
    top = GRID_ALT * -(-max(XI, YI) // GRID_ALT)
    fig = chart_series([(0, YI), (XI, 0)], x0=0, x1=top, y0=0, y1=top, xstep=GRID_ALT, ystep=GRID_ALT,
                       xlabel=d["xl"], ylabel=d["yl"])
    name = d["xn"] if ask == "x" else d["yn"]
    own = d["xns"] if ask == "x" else d["yns"]
    stem = d["stem"].format(T=numtext(T), ask=name)
    why = (f"The line meets the {'horizontal' if ask == 'x' else 'vertical'} axis at about {read}, which is the "
           f"number of {own} when there are none of the other kind; {numtext(T)} divided by {read} is about "
           f"{est:,.0f}, and the closest choice is {numtext(key)}.")
    P = {"kind": "le2_unit_mass_alt3", "ctx": i, "ask": ask, "mx": MX, "my": MY, "na": NA, "nb": NB}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True, fillers="shift",
                                             named_only=True, fmt_value=lambda x: numtext(q(x)))
    return Item("le2.graph_unit_mass_alt3", "a unit amount from a combinations graph", "hard", seed, stem, "mcq",
                ex(key), letter, why, choices, reasons, latex, figure=fig, params=P)
