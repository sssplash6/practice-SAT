"""Two more questions about a drawn system (Bluebook practice tests).

`graph_value` (easy): two drawn lines; one coordinate of the point they share,
typed in or chosen. `graph_third_line` (hard): a third equation is written in
the sentence; how many solutions does the system of all three have? Two lines
that cross share one point, so the answer is zero or exactly one, and it turns
on whether the new line passes through that point.

The pictures come from the same slopes and intercepts as the answers.
`option_check.py` reads the drawn lines back out of the SVG.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import gcd

from ....exact import E
from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis
from ..kit import MINUS, choices, griddable, gridin_pool, num, pick, q, sent, solved, std
from .graph import _ends, _which, _y_axis

__all__ = ["graph_value", "graph_third_line"]


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _window(x0, y0):
    return (int(min(0, x0)) - 3, int(max(0, x0)) + 4,
            int(min(0, y0)) - 3, int(max(0, y0)) + 4)


# ------------------------------------------------------- one coordinate typed in

VALUE_FRAMES = {
    "shown": "The graph of a system of linear equations is shown. The solution to "
             "the system is (x, y). What is the value of {ask}?",
    "graphed": "A system of two linear equations is graphed in the xy-plane. If "
               "(x, y) is the solution to the system, what is the value of {ask}?",
}


def graph_value(rng: random.Random, seed: int, *, m1=None, b1=None, m2=None, b2=None,
                ask=None, frame=None, window=None, step=1, fmt=None,
                wrongs=None, _alt=None) -> Item:
    """Two drawn lines; what is x (or y) where they meet?"""
    if None in (m1, b1, m2, b2):
        x0 = Q(rng.randint(-4, 7))
        y0 = Q(rng.randint(-4, 6))
        # slopes whose lines leave the window at half-unit points, so the drawing
        # (and the reader in option_check.py) stays exact
        m1 = rng.choice([Q(-2), Q(-1), Q(1), Q(2), Q(1, 2), Q(-1, 2)])
        m2 = rng.choice([s for s in (Q(-2), Q(-1), Q(0), Q(1), Q(2), Q(1, 2),
                                     Q(-1, 2)) if s != m1])
        b1, b2 = y0 - m1 * x0, y0 - m2 * x0
    m1, b1, m2, b2 = q(m1), q(b1), q(m2), q(b2)
    if m1 == m2:
        raise ItemError("two parallel lines never meet")
    x0 = (b2 - b1) / (m1 - m2)
    y0 = m1 * x0 + b1
    if x0.denominator != 1 or y0.denominator != 1:
        raise ItemError("the crossing point is not on the grid")
    if x0 == y0 or x0 == 0 or y0 == 0:
        raise ItemError("a crossing on an axis or the diagonal makes x and y alike")
    window = window or _window(x0, y0)
    xmin, xmax, ymin, ymax = window
    if not (xmin < x0 < xmax and ymin < y0 < ymax):
        raise ItemError("the crossing point is not inside the drawn window")
    fig = coordinate_grid(xmin, xmax, ymin, ymax,
                          segments=[_ends(m1, b1, *window), _ends(m2, b2, *window)],
                          step=step)
    ask = ask or rng.choice(["x", "y"])
    key, other = (x0, y0) if ask == "x" else (y0, x0)
    frame = frame or rng.choice(list(VALUE_FRAMES))
    stem = sent(VALUE_FRAMES[frame].format(ask=ask))
    pool = {
        "other": Mis(f"read the other coordinate of the crossing point instead of {ask}",
                     other),
        "y_int1": Mis(_y_axis(_which(m1, m2), b1, ymin, ymax),
                      b1 if b1 != key else None),
        "y_int2": Mis(_y_axis(_which(m2, m1), b2, ymin, ymax),
                      b2 if b2 != key else None),
        "off_up": Mis("read the crossing one gridline "
                      + ("to the right of" if ask == "x" else "above")
                      + " where it is", key + 1),
        "off_down": Mis("read the crossing one gridline "
                        + ("to the left of" if ask == "x" else "below")
                        + " where it is", key - 1),
        "negate": Mis(f"read the crossing's {ask}-coordinate on the wrong side of the "
                      "origin", -key),
    }
    P = {"kind": "sys_graph_value", "m1": _p(m1), "b1": _p(b1), "m2": _p(m2),
         "b2": _p(b2), "ask": ask}
    rationale = sent(f"The drawn lines are {solved(1, 'y', m1, 'x', b1)} and "
                     f"{solved(1, 'y', m2, 'x', b2)}, and they cross at "
                     f"({num(x0)}, {num(y0)}), so {ask} = {num(key)}.")
    keyx = E(key)
    # task 5 (2026-12-07): a corrected sibling in corrected.py takes the draw from here
    # with its own named mistakes; with _alt left as None nothing below changes.
    if _alt is not None:
        return _alt(locals())
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this answer could not be entered in the grid")
        return Item("sys.graph_value", "a coordinate read off a graph", "easy", seed,
                    stem, "spr", keyx, keyx.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_pool(keyx, pool))
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)
    ch, tex, why, letter = choices(keyx, pick(pool, wrongs), rng)
    return Item("sys.graph_value", "a coordinate read off a graph", "easy", seed, stem,
                "mcq", keyx, letter, rationale, ch, why, tex, figure=fig, params=P)


# ----------------------------------------------- a third equation in the sentence

# slopes whose lines leave a window at quarter-unit points, so the drawing (and the
# reader in option_check.py) stays exact
SLOPES = [Q(0), Q(1), Q(-1), Q(2), Q(-2), Q(1, 2), Q(-1, 2), Q(1, 4), Q(-1, 4)]

OPTIONS = ["Zero", "Exactly one", "Exactly two", "Infinitely many"]

THIRD_FRAMES = {
    "new_graph": "If a new graph of three linear equations is created using the system "
                 "of equations shown and the equation {eq}, how many solutions (x, y) "
                 "will the resulting system of three equations have?",
    "added": "The graph of a system of two linear equations is shown. If the equation "
             "{eq} is added to the system, how many solutions (x, y) will the system "
             "of three equations have?",
}


def _standard(m, b) -> tuple:
    """y = m·x + b as whole numbers A·x + B·y = C with A > 0 (or A = 0, B > 0)."""
    m, b = q(m), q(b)
    lcm = m.denominator * b.denominator // gcd(m.denominator, b.denominator)
    A, B, C = -m * lcm, Q(lcm), b * lcm
    g = gcd(gcd(int(A), int(B)), int(C)) or 1
    A, B, C = A / g, B / g, C / g
    if A < 0 or (A == 0 and B < 0):
        A, B, C = -A, -B, -C
    return A, B, C


def _labels(svg: str, window, pts) -> str:
    """Write '(8, 2)' beside each marked point. Pixel arithmetic as coordinate_grid's."""
    xmin, xmax, ymin, ymax = window
    span = max(xmax - xmin, ymax - ymin, 1)
    px = max(13, min(26, 400 // span))
    pad = 26
    h = (ymax - ymin) * px + 2 * pad
    out = []
    for x, y in pts:
        cx = pad + (float(x) - xmin) * px
        cy = h - pad - (float(y) - ymin) * px
        out.append(f'<text class="lb" x="{round(cx + 7, 2)}" y="{round(cy - 7, 2)}">'
                   f'({num(x)}, {num(y)})</text>')
    return svg.replace("</svg>", "".join(out) + "</svg>")


def graph_third_line(rng: random.Random, seed: int, *, m1=None, b1=None, m2=None,
                     b2=None, third=None, shape=None, window=None, step=2, marks=None,
                     frame=None, wrongs=None) -> Item:
    """Two drawn lines and a third equation in words: zero solutions or exactly one."""
    if None in (m1, b1, m2, b2):
        x0 = Q(rng.randint(-6, 6))
        y0 = Q(rng.randint(-6, 6))
        m1 = rng.choice(SLOPES)
        m2 = rng.choice([s for s in SLOPES if s != m1])
        b1, b2 = y0 - m1 * x0, y0 - m2 * x0
    m1, b1, m2, b2 = q(m1), q(b1), q(m2), q(b2)
    if m1 == m2:
        raise ItemError("two parallel drawn lines leave nothing to share")
    x0 = (b2 - b1) / (m1 - m2)
    y0 = m1 * x0 + b1
    if x0.denominator != 1 or y0.denominator != 1:
        raise ItemError("the crossing point is not on the grid")
    window = window or (-10, 10, -10, 10)
    xmin, xmax, ymin, ymax = window
    if not (xmin + 1 < x0 < xmax - 1 and ymin + 1 < y0 < ymax - 1):
        raise ItemError("the crossing point is too near the edge of the grid")

    if third is None:
        shape = shape or rng.choice(["parallel", "parallel", "through", "through",
                                     "miss"])
        if shape == "parallel":
            m3, near = (m1, b1) if rng.random() < 0.5 else (m2, b2)
            b3 = near + rng.choice([-8, -6, -5, -4, -3, 3, 4, 5, 6, 8])
        elif shape == "through":
            m3 = Q(rng.choice([s for s in (-3, -2, -1, 1, 2, 3) if s not in (m1, m2)]))
            b3 = y0 - m3 * x0
        else:
            m3 = Q(rng.choice([s for s in (-3, -2, -1, 1, 2, 3) if s not in (m1, m2)]))
            b3 = y0 - m3 * x0 + rng.choice([-5, -3, -2, 2, 3, 5])
        third = _standard(m3, b3)
    A, B, C = (q(t) for t in third)
    if A == 0 and B == 0:
        raise ItemError("the third equation has no letters")
    def _on(m, b):                    # is the third line the drawn line itself?
        return B != 0 and -A / B == m and C / B == b
    if _on(m1, b1) or _on(m2, b2):
        raise ItemError("the third equation repeats a drawn line")
    through = A * x0 + B * y0 == C
    key = OPTIONS[1] if through else OPTIONS[0]
    parallel_to = B != 0 and -A / B in (m1, m2)

    marks = marks if marks is not None else [(x0, y0)] + _second_mark(m1, b1, m2, b2,
                                                                       x0, window)
    fig = coordinate_grid(xmin, xmax, ymin, ymax,
                          segments=[_ends(m1, b1, *window), _ends(m2, b2, *window)],
                          points=[(float(a), float(b)) for a, b in marks], step=step)
    fig = _labels(fig, window, marks)
    eq3 = std(A, B, C)
    frame = frame or rng.choice(list(THIRD_FRAMES))
    stem = sent(THIRD_FRAMES[frame].format(eq=eq3))
    reasons = {
        "Zero": "assumed a third line can never pass through the point the two drawn "
                "lines share",
        "Exactly one": ("found the point the two drawn lines share and did not check "
                        "that it lies on the new line"),
        "Exactly two": "counted the points where the new line crosses the drawn lines, "
                       "rather than the points on all three",
        "Infinitely many": ("took a line parallel to a drawn line to be that same line"
                            if parallel_to else
                            "thought a third line through the shared point makes every "
                            "point on it a solution"),
    }
    why = ["" if o == key else reasons[o] for o in OPTIONS]
    P = {"kind": "sys_graph_third", "m1": _p(m1), "b1": _p(b1), "m2": _p(m2),
         "b2": _p(b2), "A": _p(A), "B": _p(B), "C": _p(C)}
    check = _sub(A, x0, B, y0)
    rationale = sent(f"The two drawn lines share only the point ({num(x0)}, {num(y0)}), "
                     f"so a solution of all three equations has to be that point. "
                     f"Putting it into {eq3} gives {check} = {num(A * x0 + B * y0)}, "
                     + ("which is true, so the system has exactly one solution."
                        if through else
                        f"which is not {num(C)}, so the system has no solution."))
    return Item("sys.graph_third_line", "a third line and a drawn system", "hard", seed,
                stem, "mcq", E(1), "ABCD"[OPTIONS.index(key)], rationale,
                list(OPTIONS), why, list(OPTIONS), figure=fig, params=P)


def _times(c, v) -> str:
    """c(v) as a page prints it: 2(8), (8), −(8), with the value bracketed."""
    c = q(c)
    if c == 1:
        return num(v) if q(v) >= 0 else f"({num(v)})"
    head = MINUS if c == -1 else num(c)
    return f"{head}({num(v)})"


def _sub(A, x0, B, y0) -> str:
    parts = [p for p in ((A, x0), (B, y0)) if q(p[0]) != 0]
    out = _times(*parts[0])
    for c, v in parts[1:]:
        t = _times(c, v)
        out += f" {MINUS} {t[1:]}" if t.startswith(MINUS) else f" + {t}"
    return out


def _second_mark(m1, b1, m2, b2, x0, window) -> list:
    """One more lattice point on a slanted drawn line, so its slope can be read."""
    xmin, xmax, ymin, ymax = window
    for m, b in ((m2, b2), (m1, b1)):
        if m == 0:
            continue
        for dx in (-12, 12, -8, 8, -4, 4):
            x = x0 + dx
            y = m * x + b
            if y.denominator == 1 and xmin < x < xmax and ymin < y < ymax:
                return [(x, y)]
    return []
