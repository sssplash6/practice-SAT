"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, because nothing in the engine reads the wrong
options as mathematics -- they are strings that `assemble` and `assemble_text`
ordered and shuffled. An item with two right answers therefore passes every
gate the engine has.

This topic is exposed to that in a particular way: two equations can be the
same line written differently (2x + 4y = 10 and x + 2y = 5), and two equations
can model the same situation. So this script parses the printed stem, the
printed table and the drawn SVG back into linear algebra, decides every option
from its own printed text, and asserts that exactly one option has the property
the stem asks for and that it is the keyed one. It imports no template, no
renderer and no solver: `generate` is used only to obtain the finished item,
exactly as a student would receive it.

    PYTHONPATH=. python3 satbank/topics/linear_equations_in_two_variables/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 2000 --template le2.which_table

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction as Q

from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"


class Unreadable(Exception):
    """The printed text is not something this reader understands."""


def as_printed(text) -> str:
    """Printed text as the grammars below read it: the typeset minus folded.

    The page prints U+2212 -- `Exact.plain` and this topic's renderers both --
    and every pattern in this file is written with the ASCII hyphen. Folding
    once, on the way in, is the direction that keeps working. The alternative
    is thirty patterns each of which has to remember the second spelling, and
    one that forgets does not fail loudly: it quietly stops reading the sign.
    """
    return str(text).replace(MINUS, "-")


class AsRead:
    """An item whose printed surfaces carry one spelling of the minus.

    A thin view rather than a copy, so that the key's letter and everything
    else the assertions rely on stay the item's own, and only the text the
    grammars parse is folded.
    """

    def __init__(self, item):
        self._item = item
        self.stem = as_printed(item.stem)
        self.choices = [as_printed(c) for c in item.choices]
        self.table = ([[as_printed(c) for c in r] for r in item.table]
                      if item.table else item.table)

    def __getattr__(self, name):
        return getattr(self._item, name)


# --------------------------------------------------- printed text -> numbers

def num(text: str) -> Q:
    """A printed number: 8, -11, 1,277.94, 9/7, 3.5, (3/4)."""
    t = text.replace(MINUS, "-").replace(",", "").replace(" ", "").strip()
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1]
    if t.startswith("-(") and t.endswith(")"):
        t = "-" + t[2:-1]
    if "/" in t:
        a, b = t.split("/", 1)
        return Q(a) / Q(b)
    return Q(t)


# one term of a printed side: a sign, then a coefficient written as a bracketed
# fraction, a loose fraction, a decimal or a whole number, then a variable
TERM = re.compile(r"([+-]?)(?:\((\d+)/(\d+)\)|(\d+)/(\d+)|(\d+\.\d+)|(\d+))?([a-zA-Z])?")
PRODUCT = re.compile(r"^([+-]?)\(?([\d.,]+)\)?\(([\d.,]+)\)$")
SCALED_SUM = re.compile(r"^([+-]?)([\d.,]*)\(([a-zA-Z])\s*\+\s*([a-zA-Z])\)$")


def side(text: str) -> tuple[dict, Q]:
    """One side of an equation as ({variable: coefficient}, constant).

    Handles the four layouts this topic prints: a sum of terms, a product of
    two bracketed numbers -- (0.04)(24) and 35(1.49) -- a number times a
    bracketed sum of variables, and a bare product of two variables.
    """
    t = text.replace(MINUS, "-").replace(",", "").replace(" ", "")
    m = PRODUCT.match(t)
    if m:
        v = num(m.group(2)) * num(m.group(3))
        return {}, -v if m.group(1) == "-" else v
    m = SCALED_SUM.match(t)
    if m:
        k = num(m.group(2)) if m.group(2) else Q(1)
        if m.group(1) == "-":
            k = -k
        return {m.group(3): k, m.group(4): k}, Q(0)
    if re.fullmatch(r"[+-]?[\d.]*[a-zA-Z]{2,}", t):
        raise Unreadable(f"{text!r} multiplies the variables together")
    coef, const, i = {}, Q(0), 0
    while i < len(t):
        m = TERM.match(t, i)
        if m is None or m.end() == i:
            raise Unreadable(f"{text!r} at {t[i:]!r}")
        sign, pn, pd, fn, fd, dec, whole, var = m.groups()
        if pn:
            v = Q(int(pn), int(pd))
        elif fn:
            v = Q(int(fn), int(fd))
        elif dec:
            v = Q(dec)
        elif whole:
            v = Q(int(whole))
        elif var:
            v = Q(1)
        else:
            raise Unreadable(f"{text!r} at {t[i:]!r}")
        if sign == "-":
            v = -v
        if var:
            coef[var] = coef.get(var, Q(0)) + v
        else:
            const += v
        i = m.end()
    return coef, const


def row(eq: str) -> tuple[dict, Q]:
    """A printed equation as the row (coefficients, constant), with everything
    moved to the left of the equals sign. `3y = 5x` and `-5x + 3y = 0` read
    alike, and `(1/5)x + (1/7)y - 70 = 0` reads as its two coefficients."""
    if eq.count("=") != 1:
        raise Unreadable(eq)
    lhs, rhs = eq.split("=")
    lc, lk = side(lhs)
    rc, rk = side(rhs)
    for v, c in rc.items():
        lc[v] = lc.get(v, Q(0)) - c
    return {v: c for v, c in lc.items() if c != 0}, rk - lk


def same_line(a, b) -> bool:
    """Two rows describe the same line when one is a nonzero multiple of the
    other. This is the check that `2x + 4y = 10` and `x + 2y = 5` must fail."""
    (ca, ka), (cb, kb) = a, b
    names = sorted(set(ca) | set(cb))
    if not names:
        return False
    va = [ca.get(n, Q(0)) for n in names] + [ka]
    vb = [cb.get(n, Q(0)) for n in names] + [kb]
    lead = next((i for i, v in enumerate(va) if v != 0), None)
    if lead is None or vb[lead] == 0:
        return False
    r = vb[lead] / va[lead]
    return all(x * r == y for x, y in zip(va, vb))


def as_line(r) -> tuple[Q, Q]:
    """A row in x and y as (slope, y-intercept)."""
    coef, const = r
    a, b = coef.get("x", Q(0)), coef.get("y", Q(0))
    if b == 0:
        raise Unreadable("a vertical line has no slope")
    return -a / b, const / b


def satisfies(r, values: dict) -> bool:
    coef, const = r
    if set(coef) - set(values):
        return False
    return sum(c * values[v] for v, c in coef.items()) == const


def point(text: str) -> tuple[Q, Q]:
    m = re.fullmatch(r"\(([^,]+),([^,]+)\)", text.strip())
    if m is None:
        raise Unreadable(text)
    return num(m.group(1)), num(m.group(2))


def pairs(text: str) -> list:
    """`(0, 8), (2, 148), (4, 288)` as three points. The separator between the
    pairs is `), (`, which a thousands separator inside a pair cannot be."""
    out = [p.strip(" ()") for p in text.split("), (")]
    if len(out) != 3:
        raise Unreadable(text)
    got = []
    for p in out:
        parts = [x for x in p.split(", ") if x.strip()]
        if len(parts) != 2:
            raise Unreadable(text)
        got.append((num(parts[0]), num(parts[1])))
    return got


LETTERED = re.compile(r"^([+-]?)(\d*|[A-Z])([a-z])\s*([+-])\s*(\d*|[A-Z])([a-z])"
                      r"\s*=\s*(-?[\d,]+)$")


def lettered(option: str) -> tuple:
    """`18x + Ry = 36` as (x-coefficient, y-coefficient, constant), where one of
    the two coefficients is the letter rather than a number.

    A plain reader that treats `Ry` as two variables gets the wrong line, which
    is exactly the sort of thing this file exists to avoid: the letter is a
    coefficient, not a second unknown.
    """
    t = option.replace(MINUS, "-").replace(" ", "")
    m = re.fullmatch(r"([+-]?)(\d*|[A-Z])([a-z])([+-])(\d*|[A-Z])([a-z])=(-?[\d,]+)",
                     t)
    if m is None:
        raise Unreadable(option)
    s1, c1, v1, op, c2, v2, k = m.groups()

    def coef(txt, sign):
        if txt.isalpha():
            return txt
        value = Q(int(txt)) if txt else Q(1)
        return -value if sign == "-" else value

    return ((v1, coef(c1, s1)), (v2, coef(c2, "-" if op == "-" else "")), num(k))


AFFINE = re.compile(r"([+-]?)\(?(\d*)([a-zA-Z]?)\)?(?:/(\d+))?")


def affine(text: str, var: str) -> tuple[Q, Q]:
    """`-(3r)/2 + 7/2` as (coefficient of r, constant)."""
    t = text.replace(MINUS, "-").replace(" ", "")
    slope, const, i = Q(0), Q(0), 0
    while i < len(t):
        m = AFFINE.match(t, i)
        if m is None or m.end() == i:
            raise Unreadable(f"{text!r} at {t[i:]!r}")
        sign, whole, name, den = m.groups()
        if name and name != var:
            raise Unreadable(f"{text!r} mentions {name!r}, not {var!r}")
        v = Q(int(whole) if whole else 1, int(den) if den else 1)
        if sign == "-":
            v = -v
        if name:
            slope += v
        else:
            const += v
        i = m.end()
    return slope, const


def parametric(text: str, var: str) -> tuple:
    m = re.fullmatch(r"\((.+),(.+)\)", text.strip())
    if m is None:
        raise Unreadable(text)
    return affine(m.group(1), var), affine(m.group(2), var)


# ------------------------------------------------ a drawn figure -> a line

def line_from_grid(svg: str) -> tuple[Q, Q]:
    """The drawn line as (slope, intercept), read back out of a coordinate grid.

    The axes locate the origin in pixels and the spacing of the gridlines gives
    the pixels per unit. Nothing about the item's parameters is consulted: this
    is what a reader with a ruler would get, so it checks the picture against
    the options rather than the options against each other.
    """
    ax = re.findall(r'<line class="ax" x1="([^"]+)" y1="([^"]+)" '
                    r'x2="([^"]+)" y2="([^"]+)"', svg)
    horizontal = [a for a in ax if a[1] == a[3]]
    vertical = [a for a in ax if a[0] == a[2]]
    if len(horizontal) != 1 or len(vertical) != 1:
        raise Unreadable("the axes are not one horizontal and one vertical")
    y0, x0 = Q(horizontal[0][1]), Q(vertical[0][0])
    gr = re.findall(r'<line class="gr" x1="([^"]+)" y1="[^"]+" '
                    r'x2="([^"]+)" y2="[^"]+"', svg)
    xs = sorted({Q(a) for a, b in gr if a == b})
    gaps = {b - a for a, b in zip(xs, xs[1:])}
    if len(gaps) != 1:
        raise Unreadable("the gridlines are not evenly spaced")
    px = gaps.pop()
    seg = re.findall(r'<line class="sg" x1="([^"]+)" y1="([^"]+)" '
                     r'x2="([^"]+)" y2="([^"]+)"', svg)
    if len(seg) != 1:
        raise Unreadable(f"{len(seg)} lines drawn, not one")
    x1, ya, x2, yb = seg[0]
    ax1, ay1 = (Q(x1) - x0) / px, (y0 - Q(ya)) / px
    ax2, ay2 = (Q(x2) - x0) / px, (y0 - Q(yb)) / px
    if ax1 == ax2:
        raise Unreadable("a vertical drawn line has no slope")
    m = (ay2 - ay1) / (ax2 - ax1)
    return m, ay1 - m * ax1


def intercepts_from_chart(svg: str) -> tuple[Q, Q]:
    """The two intercepts the chart draws, as whole numbers.

    A chart carries no gridlines through the origin, so the scale comes from
    the printed tick labels: two of them on each axis fix the affine map from
    pixels back to the quantities the axes are named for.
    """
    xt = [(Q(x), Q(lab)) for x, lab in re.findall(
        r'<text class="lb" x="([^"]+)" y="[^"]+" text-anchor="middle">([^<]+)</text>',
        svg)]
    yt = [(Q(y), Q(lab)) for y, lab in re.findall(
        r'<text class="lb" x="[^"]+" y="([^"]+)" text-anchor="end">([^<]+)</text>', svg)]
    if len(xt) < 2 or len(yt) < 2:
        raise Unreadable("too few tick labels to fix the scale")

    def mapper(ticks, shift=Q(0)):
        (p1, v1), (p2, v2) = ticks[0], ticks[-1]
        if p1 == p2:
            raise Unreadable("two tick labels at one pixel")
        k = (v2 - v1) / (p2 - p1)
        return lambda p: v1 + (p - p1 - shift) * k

    fx = mapper(xt)
    fy = mapper([(p - 4, v) for p, v in yt])          # the label sits 4px low
    pts = re.findall(r'<polyline class="ln" points="([^"]+)"', svg)
    if len(pts) != 1:
        raise Unreadable(f"{len(pts)} polylines, not one")
    coords = [tuple(Q(c) for c in p.split(",")) for p in pts[0].split()]
    (px1, py1), (px2, py2) = coords[0], coords[-1]
    x1, y1, x2, y2 = fx(px1), fy(py1), fx(px2), fy(py2)
    if x1 == x2:
        raise Unreadable("a vertical plotted line has no slope")
    m = (y2 - y1) / (x2 - x1)
    b = y1 - m * x1
    if m == 0:
        raise Unreadable("the plotted line is flat")
    # the pixels are rounded to two places, so the recovered ends are within a
    # hair of the whole numbers the axes count in; anything further off is a
    # picture that does not match its own scale
    xi, yi = -b / m, b
    wx, wy = round(float(xi)), round(float(yi))
    if abs(float(xi) - wx) > 0.02 * max(1, abs(wx)) or \
       abs(float(yi) - wy) > 0.02 * max(1, abs(wy)):
        raise Unreadable(f"the drawn ends ({float(xi):.3f}, {float(yi):.3f}) are not "
                         f"whole numbers")
    return Q(wx), Q(wy)


# ------------------------------------------------------- reading the stem

def stem_number(stem: str, pattern: str) -> Q:
    m = re.search(pattern, stem)
    if m is None:
        raise Unreadable(f"{pattern!r} not in the stem")
    return num(m.group(1))


N = r"(-?\d[\d,]*(?:\.\d+)?)"
POLYGON_SIDES = {"triangles": 3, "squares": 4, "pentagons": 5, "hexagons": 6,
                 "octagons": 8}


def situation_model_standard(stem: str):
    """The row the situation itself demands, read out of the printed stem."""
    if "prepare a sandwich" in stem:
        a = stem_number(stem, rf"employee {N} minutes to prepare a sandwich")
        b = stem_number(stem, rf"and {N} minutes to prepare a salad")
        c = stem_number(stem, rf"total of {N} minutes")
        return {"x": a, "y": b}, c
    if "10-ride pass" in stem:
        a = stem_number(stem, rf"A 10-ride pass costs \${N}")
        b = stem_number(stem, rf"a single-ride pass costs \${N}")
        c = stem_number(stem, rf"Tony spends \${N} per month")
        return {"g": a, "t": b}, c
    if "buys forks" in stem:
        a = stem_number(stem, rf"forks for \${N} each")
        b = stem_number(stem, rf"plates for \${N} each")
        c = stem_number(stem, rf"is \${N}\.")
        return {"x": a, "y": b}, c
    if "assignment worth" in stem:
        c = stem_number(stem, rf"assignment worth {N} points")
        a = stem_number(stem, rf"questions worth {N} points?  ?and")
        b = stem_number(stem, rf"and questions worth {N} points")
        return {"x": a, "y": b}, c
    if "side length r" in stem:
        n1, p1 = re.search(rf"A total of {N} (\w+) each have side length r", stem).groups()
        n2, p2 = re.search(rf"A total of {N} (\w+) each have side length t", stem).groups()
        c = stem_number(stem, rf"perimeters of all these .+? is {N}\.")
        return ({"r": num(n1) * POLYGON_SIDES[p1], "t": num(n2) * POLYGON_SIDES[p2]}, c)
    if "total expense budget" in stem:
        c = stem_number(stem, rf"and {N} million dollars for all other expenses")
        return {"x": Q(1), "y": Q(-1)}, c
    raise Unreadable("an unfamiliar situation")


def situation_model_percent(stem: str):
    if "Fertilizer A contains" in stem:
        pa = stem_number(stem, rf"Fertilizer A contains {N}% filler")
        pb = stem_number(stem, rf"Fertilizer B contains {N}% filler")
        c = stem_number(stem, rf"total of\s+{N} pounds of filler")
        return {"x": pa / 100, "y": pb / 100}, c
    if "low-salt mixture" in stem:
        pa = stem_number(stem, rf"low-salt mixture, which is {N}%")
        pb = stem_number(stem, rf"high-salt mixture, which is {N}%")
        v = stem_number(stem, rf"to create {N} kilograms")
        pm = stem_number(stem, rf"mixture that is {N}% salt by\s+weight")
        return {"x": pa / 100, "y": pb / 100}, pm / 100 * v
    if "swim club" in stem:
        pa = stem_number(stem, rf"advanced swimmers in the club increased by "
                               rf"approximately {N}%")
        pb = stem_number(stem, rf"intermediate\s+swimmers in the club increased by "
                               rf"approximately {N}%")
        pm = stem_number(stem, rf"total number of swimmers in the club increased by "
                               rf"approximately {N}%")
        v = stem_number(stem, rf"a total of {N} swimmers")
        return {"a": 1 + pa / 100, "b": 1 + pb / 100}, v * (1 + pm / 100)
    raise Unreadable("an unfamiliar percentage situation")


# ------------------------------------------------------------- the checks

def keyed(item) -> int:
    return "ABCD".index(item.answer)


def one_hit(item, hits, what: str, detail=""):
    """Both halves: exactly one option is right, and it is the keyed one."""
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} of the four options are correct"
                             f"{detail}")
    if not hits[keyed(item)]:
        raise AssertionError(f"the keyed option is not the correct one{detail}")
    return what


def _rows(item):
    out = []
    for c in item.choices:
        try:
            out.append(row(c))
        except Unreadable:
            out.append(None)                       # an option no line can match
    return out


def check_model(item) -> str:
    """The printed equation has to be the situation's own, up to a multiple."""
    want = (situation_model_percent(item.stem) if "%" in item.stem
            else situation_model_standard(item.stem))
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "models the printed situation")


def check_material(item) -> str:
    """Either of the two remaining rock types may be x, so both readings count."""
    if "Only " not in item.stem:
        return check_material_interpret(item)
    body = re.search(r"Only (.+?) will be used in the garden", item.stem).group(1)
    names = [n.strip() for n in re.split(r",\s*and\s+|,\s*|\s+and\s+", body)
             if n.strip()]
    total = stem_number(item.stem, rf"total weight of {N} pounds")
    known = re.search(rf"If {N} pounds of (\w+) is used", item.stem)
    weighed, w = known.group(2), num(known.group(1))
    density = {}
    for name, d, _cost in [r for r in item.table[1:]]:
        density[name.lower()] = num(d)
    rest = [density[n] for n in names if n != weighed]
    if len(rest) != 2:
        raise Unreadable("the garden does not hold exactly two unweighed rock types")
    left = total - w
    wants = [({"x": rest[0], "y": rest[1]}, left), ({"x": rest[1], "y": rest[0]}, left)]
    hits = [r is not None and any(same_line(w_, r) for w_ in wants) for r in _rows(item)]
    return one_hit(item, hits, "weighs the two remaining rock types")


def check_material_interpret(item) -> str:
    """The fixed amount covers the rock types the printed equation does not price.

    Which two those are is read off the equation: each of its two terms prints a
    cost per pound and a weight per volume, and the table says whose they are.
    """
    eq = re.search(r"The equation (.+?) gives the total cost", item.stem).group(1)
    priced = set()
    for cost, dens in re.findall(rf"{N}\({N}[a-z]\)", eq):
        for name, d, c in item.table[1:]:
            if num(d) == num(dens) and num(c.lstrip("$")) == num(cost):
                priced.add(name.lower())
    if len(priced) != 2:
        raise Unreadable(f"the equation prices {len(priced)} rock types, not two")
    rest = [n.lower() for n, _, _ in item.table[1:] if n.lower() not in priced]
    want = set(rest)
    hits = []
    for c in item.choices:
        named = {n.lower() for n, _, _ in item.table[1:] if n.lower() in c.lower()}
        hits.append(named == want)
    return one_hit(item, hits, "the rock types the equation does not price")


# What a sentence option is *about*, tested in this order: an option that says
# "average number of trees per hectare" is a rate even though it also says
# "number of". The vocabulary is small because the options are.
KINDS = [
    ("diff", re.compile(r"\bdifference\b")),
    ("rate", re.compile(r"\bprice, in dollars, of one\b|\bper hectare\b|"
                        r"\beach side of\b|\bfor each minute\b|"
                        r"\bprice, in dollars, of each\b")),
    ("total", re.compile(r"\btotal\b|\bsum of\b")),
    ("count", re.compile(r"\bnumber of\b")),
    ("one", re.compile(r"\blength, in centimeters, of one\b")),
]

# each interpretation context, and the two things its two variables count, as
# they are named in the options
NOUNS = [
    ("charges for x drinks and y salads", "drink", "salad"),
    ("number of sides of figure A", "figure a", "figure b"),
    ("hectare industrial park", "industrial park", "neighborhood"),
    ("small containers and y large containers", "small container",
     "large container"),
    ("Maria spends running", "running", "biking"),
    ("binders that cost x dollars", "binders", "notebooks"),
    ("In triangle QRS", "qr", "sq"),
]


def kind(text: str) -> str:
    low = text.lower()
    for name, pat in KINDS:
        if pat.search(low):
            return name
    raise Unreadable(text)


def nouns(stem: str) -> tuple[str, str]:
    for marker, xn, yn in NOUNS:
        if marker in stem:
            return xn, yn
    raise Unreadable("an unfamiliar interpretation context")


def queried(stem: str) -> str:
    """The number, term or letter the question asks about."""
    for pat in (r"best interpretation (?:of|for) (?:the number )?(\S+?) in this context",
                r"what does the number (\S+?) represent"):
        m = re.search(pat, stem)
        if m:
            return m.group(1)
    raise Unreadable("the question does not say what it is asking about")


def mentions(text: str, noun: str) -> bool:
    low = text.lower()
    return noun in low or (noun.endswith("s") and noun[:-1] in low) or \
        (not noun.endswith("s") and noun + "s" in low)


def printed_equation(stem: str) -> str:
    """The equation the stem shows, whether displayed on its own line or run
    into a sentence as `The equation ... represents this situation`."""
    for pat in (r"The equation (.+?) represents this situation",
                r"The equation (.+?) models",
                r"equation (.+?) gives the total cost"):
        m = re.search(pat, stem)
        if m:
            return m.group(1).strip()
    head = stem.split("\n")[0]
    if "=" in head and len(head.split()) <= 8:
        return head.strip()
    raise Unreadable("no equation printed in the stem")


def two_variable_sides(eq: str) -> tuple[dict, Q]:
    """The equation's two-variable side, with a lone named total dropped.

    `F = 2.50x + 7.00y` prices drinks and salads exactly as `2.50x + 7.00y = F`
    would; what matters is which coefficient sits against which variable.
    """
    lhs, rhs = eq.split("=")
    if re.fullmatch(r"\s*[A-Za-z]\s*", lhs):
        return side(rhs)
    if re.fullmatch(r"\s*[A-Za-z]\s*", rhs):
        return side(lhs)
    return row(eq)


def check_meaning(item) -> str:
    """Exactly one sentence names the quantity the printed equation attaches to
    the number asked about -- and the other three name something else."""
    coef, const = two_variable_sides(printed_equation(item.stem))
    token = queried(item.stem)
    xn, yn = nouns(item.stem)
    kinds = [kind(c) for c in item.choices]

    if token in ("x", "y"):                       # the variable itself is a rate
        want_kind, want_noun = "rate", (xn if token == "x" else yn)
    elif re.fullmatch(rf"{N}[a-z]", token):       # a whole term: an amount
        var = token[-1]
        want_kind, want_noun = "total", (xn if var == "x" else yn)
    else:
        value = num(token)
        owners = [v for v, c in coef.items() if c == value]
        if len(owners) == 1:                      # a coefficient: a rate
            want_kind = "rate"
            want_noun = xn if owners[0] in ("x", "a", "g") else yn
        elif value == const:                      # the constant: a total of both
            hits = [k == "total" and (mentions(c, xn) and mentions(c, yn)
                                      or "three sides" in c.lower())
                    for k, c in zip(kinds, item.choices)]
            return one_hit(item, hits, "the total of both quantities")
        else:
            raise Unreadable(f"{token!r} is neither a coefficient nor the constant")
    hits = [k == want_kind and mentions(c, want_noun)
            for k, c in zip(kinds, item.choices)]
    return one_hit(item, hits, f"the {want_kind} for the right quantity")


def check_coefficient(item) -> str:
    """`which represents the price of each smaller container` is the coefficient."""
    if "which of the following represents the price" not in item.stem.lower():
        return check_meaning(item)
    eq = re.search(r"The equation (.+?) represents this situation", item.stem).group(1)
    coef, _ = row(eq)
    want = coef["x"]
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the coefficient of x, alone")


def check_point_meaning(item) -> str:
    """The sentence has to name the printed pair, in the printed order."""
    m = re.search(rf"\({N}, {N}\) in this context", item.stem)
    x, y = num(m.group(1)), num(m.group(2))
    hits = []
    for c in item.choices:
        if "less than the perimeter" in c:
            hits.append(False)
            continue
        got = re.findall(rf"{N}", c)
        if "length is" in c:                       # `The length is 8 m, and ...`
            hits.append(len(got) >= 2 and (num(got[0]), num(got[1])) == (x, y))
        else:                                      # `If 24 triangles ..., then ...`
            first, second = c.split(", then ")
            same = (num(re.search(rf"{N}", first).group(1)) == x and
                    num(re.search(rf"{N}", second).group(1)) == y)
            hits.append(same and "straws" not in second)
    return one_hit(item, hits, "names the printed pair in order")


def _given_line(stem: str) -> tuple[Q, Q]:
    m = re.search(r"defined by (?:the equation )?(.+?)\. Line", stem)
    if m is None:
        raise Unreadable(stem)
    return as_line(row(m.group(1)))


def check_par_perp(item) -> str:
    """The option must be the slope, or the equation, the relation demands."""
    if "with equation x =" in item.stem or "with equation y =" in item.stem:
        vertical = "equation x =" in item.stem
        perpendicular = "perpendicular" in item.stem
        flat = vertical == perpendicular
        hits = []
        for c in item.choices:
            if "undefined" in c:
                hits.append(not flat)
                continue
            try:
                hits.append(flat and num(c) == 0)
            except Exception:
                hits.append(False)
        return one_hit(item, hits, "the slope of a line across an axis")
    m, _ = _given_line(item.stem)
    want = m if "parallel" in item.stem else -1 / m
    if "Which of the following is an equation" in item.stem:
        b = stem_number(item.stem, rf"y-intercept of line \w+ is \(0, {N}\)")
        hits = []
        for r in _rows(item):
            if r is None:
                hits.append(False)
                continue
            try:
                s_, i_ = as_line(r)
            except Unreadable:
                hits.append(False)
                continue
            hits.append(s_ == want and i_ == b)
        return one_hit(item, hits, "the line with that slope through that point")
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the slope the relation demands")


def check_slope_two_points(item) -> str:
    """The slope through the two printed intercepts."""
    m = re.search(rf"x-intercept of \({N}, 0\) and a y-intercept of \(0, ([^)]+)\)",
                  item.stem)
    if m is None:
        raise Unreadable(item.stem)
    x1, y2 = num(m.group(1)), num(m.group(2))
    want = (y2 - 0) / (0 - x1)
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the slope through the two intercepts")


def check_intercepts(item) -> str:
    """b/a off the printed equation, or the y-intercept off the drawn line."""
    if item.figure:
        m, b = line_from_grid(item.figure)
        hits = []
        for c in item.choices:
            try:
                px, py = point(c)
            except Unreadable:
                hits.append(False)
                continue
            hits.append(px == 0 and py == b)
        return one_hit(item, hits, "the y-intercept of the drawn line")
    eq = re.search(r"The graph of (.+?) in the xy-plane has an x-intercept",
                   item.stem).group(1)
    coef, const = row(eq)
    a, b = const / coef["x"], const / coef["y"]
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == b / a)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the ratio of the two intercepts")


def check_line_equation(item) -> str:
    """The line the printed slope and point, or the two printed points, fix."""
    V = r"([^,()]+)"
    m = re.search(rf"slope of (\S+) and passes through the point \({V},{V}\)",
                  item.stem)
    if m:
        want = (num(m.group(1)), num(m.group(3)))
        if num(m.group(2)) != 0:
            raise Unreadable("the printed point is not on the y-axis")
    else:
        m = re.search(rf"passes through the points \({V},{V}\) and \({V},{V}\)",
                      item.stem)
        if m is None:
            raise Unreadable(item.stem)
        x1, y1, x2, y2 = (num(g) for g in m.groups())
        if x1 == x2:
            raise Unreadable("two points on a vertical line")
        slope = (y2 - y1) / (x2 - x1)
        want = (slope, y1 - slope * x1)
    hits = []
    for r in _rows(item):
        try:
            hits.append(r is not None and as_line(r) == want)
        except Unreadable:
            hits.append(False)
    return one_hit(item, hits, "the line the stem fixes")


def check_graph_line(item) -> str:
    """Every option is measured against the drawn line, not against the others."""
    m, b = line_from_grid(item.figure)
    shift = re.search(rf"graph of y = \w\(x\) \+ {N} is shown", item.stem)
    if shift:
        k = num(shift.group(1))
        hits = []
        for c in item.choices:
            try:
                f = as_line(row(c.split("=", 1)[1] + "= y"))
            except Unreadable:
                hits.append(False)
                continue
            hits.append(f[0] == m and f[1] + k == b)
        return one_hit(item, hits, "the function the drawn line was shifted from")
    if "R is a positive constant" in item.stem:
        if m == 0 or b == 0:
            raise Unreadable("the drawn line misses one of the axes")
        xi, yi = -b / m, b
        hits = []
        for c in item.choices:
            try:
                (v1, c1), (v2, c2), const = lettered(c)
            except Unreadable:
                hits.append(False)
                continue
            by = dict([(v1, c1), (v2, c2)])
            if set(by) != {"x", "y"} or sorted(map(str, by.values())).count("R") != 1:
                hits.append(False)
                continue
            # whichever coefficient is a number fixes one intercept outright;
            # the letter has to come out positive to give the other
            if by["x"] == "R":
                fixed_ok = by["y"] != 0 and const / by["y"] == yi
                letter = const / xi
            else:
                fixed_ok = by["x"] != 0 and const / by["x"] == xi
                letter = const / yi
            hits.append(fixed_ok and letter > 0)
        return one_hit(item, hits, "the drawn line for some positive R")
    hits = []
    for r in _rows(item):
        try:
            hits.append(r is not None and as_line(r) == (m, b))
        except Unreadable:
            hits.append(False)
    return one_hit(item, hits, "the drawn line")


def check_combinations(item) -> str:
    """Every option is measured against the two intercepts the chart draws."""
    xi, yi = intercepts_from_chart(item.figure)   # what the money buys of each alone
    if xi == 0 or yi == 0:
        raise Unreadable("the drawn line passes through the origin")
    if "Which equation could represent" in item.stem:
        hits = []
        for r in _rows(item):
            try:
                s_, i_ = as_line(r)
            except Unreadable:
                hits.append(False)
                continue
            hits.append(i_ == yi and s_ != 0 and -i_ / s_ == xi)
        return one_hit(item, hits, "the line the chart draws")
    if "What is the value of s ?" in item.stem:
        rate = stem_number(item.stem, rf"earns \${N} per hour working at job A")
        want = rate * xi
    else:
        total = stem_number(item.stem, rf"purchased for \${N} at a certain store")
        bought = stem_number(item.stem, rf"and {N} pounds of tangerines")
        pa, pb = total / xi, total / yi
        want = (total - pa * bought) / pb
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "what the chart's two intercepts give")


def check_table_equation(item) -> str:
    """The option must hold at every row the table prints."""
    head, *rows_ = item.table
    xs = [num(a) for a, _ in rows_]
    ys = [num(b) for _, b in rows_]
    hits = []
    for r in _rows(item):
        if r is None:
            hits.append(False)
            continue
        coef, const = r
        names = sorted(coef)
        if len(names) != 2:
            hits.append(False)
            continue
        xv, yv = ("x", "y") if set(names) == {"x", "y"} else (names[1], names[0])
        hits.append(all(satisfies(r, {xv: x, yv: y}) for x, y in zip(xs, ys)))
    return one_hit(item, hits, "holds at every printed row")


def check_which_table(item) -> str:
    """Every pair the option prints must satisfy the equation in the stem."""
    eq = row(item.stem.split("\n")[0])
    names = sorted(eq[0])
    xv, yv = ("x", "y") if set(names) == {"x", "y"} else (names[0], names[1])
    hits = [all(satisfies(eq, {xv: x, yv: y}) for x, y in pairs(c))
            for c in item.choices]
    return one_hit(item, hits, "three pairs on the printed line")


def check_table_symbolic(item) -> str:
    """The slope of the printed table, whatever the constant in it happens to be."""
    head, *rows_ = item.table
    hits = [True] * 4
    for n in (Q(0), Q(5), Q(-7), Q(3, 2)):
        xs, ys = [], []
        for a, b in rows_:
            xs.append(num(a))
            ys.append(affine(b, "n")[0] * n + affine(b, "n")[1])
        want = (ys[1] - ys[0]) / (xs[1] - xs[0])
        for i, c in enumerate(item.choices):
            try:
                if "n" in c:
                    m = re.fullmatch(r"\((.+)\)/\((.+)\)|\((.+)\)/(.+)", c.strip())
                    if m is None:
                        hits[i] = False
                        continue
                    g = [x for x in m.groups() if x is not None]
                    top, bot = affine(g[0], "n"), affine(g[1], "n")
                    denom = bot[0] * n + bot[1]
                    value = None if denom == 0 else (top[0] * n + top[1]) / denom
                else:
                    value = num(c)
            except Exception:
                value = None
            if value != want:
                hits[i] = False
    return one_hit(item, hits, "the slope of the printed table")


def check_table_line(item) -> str:
    """The value the printed table's line takes somewhere else, or -- after the
    printed translation -- where it reaches zero."""
    head, *rows_ = item.table
    xs = [num(a) for a, _ in rows_]
    ys = [num(b) for _, b in rows_]
    m = (ys[1] - ys[0]) / (xs[1] - xs[0])
    b = ys[0] - m * xs[0]
    if "passes through the point" in item.stem:
        at = num(re.search(r"passes through the point \(([^,]+),", item.stem).group(1))
        want = m * at + b
        hits = []
        for c in item.choices:
            try:
                hits.append(num(c) == want)
            except Exception:
                hits.append(False)
        return one_hit(item, hits, "the value the table's line takes there")
    k = stem_number(item.stem, rf"translating\s+line h down {N} units")
    want = (-(b - k) / m, Q(0))
    hits = []
    for c in item.choices:
        try:
            hits.append(point(c) == want)
        except Unreadable:
            hits.append(False)
    return one_hit(item, hits, "the translated line's x-intercept")


def check_equivalent(item) -> str:
    """The parameterized point has to lie on both printed equations, for every r."""
    lines = item.stem.split("\n")
    rows_ = [row(lines[0]), row(lines[1])]
    var = re.search(r"For each real number (\w)", item.stem).group(1)
    hits = []
    for c in item.choices:
        try:
            (mx, cx), (my, cy) = parametric(c, var)
        except Unreadable:
            hits.append(False)
            continue
        hits.append(all(satisfies(r, {"x": mx * t + cx, "y": my * t + cy})
                        for r in rows_ for t in (Q(0), Q(1), Q(-3), Q(7, 2))))
    return one_hit(item, hits, "lies on both lines for every r")


# ------------------------------------------------ wave m1 siblings (alts.py)

def situation_percent_alt(stem: str):
    """The row each `le2.model_percent_alt1` situation demands, from the stem."""
    def n(pattern):
        return stem_number(stem, pattern)
    if "simple interest" in stem:
        return ({"x": n(rf"savings account that pays {N}%") / 100,
                 "y": n(rf"second account that pays {N}%") / 100},
                n(rf"total of \${N} in interest"))
    if "commission of" in stem:
        return ({"x": n(rf"commission of {N}% on his sales of furniture") / 100,
                 "y": n(rf"and {N}% on his sales of appliances") / 100},
                n(rf"he earned \${N} in commissions"))
    if "granola" in stem:
        return ({"x": n(rf"rolled oats, which are {N}% protein") / 100,
                 "y": n(rf"almonds, which are {N}% protein") / 100},
                n(rf"contains {N} grams of protein"))
    if "scrap metal" in stem:
        return ({"x": n(rf"Grade A scrap metal is {N}% copper") / 100,
                 "y": n(rf"grade B scrap metal is {N}% copper") / 100},
                n(rf"together contain {N} kilograms of copper"))
    if "punch" in stem:
        v, pm = n(rf"To make {N} liters"), n(rf"punch that is {N}% fruit juice")
        return ({"x": n(rf"x liters of a drink that is {N}%") / 100,
                 "y": n(rf"y liters of a drink that is {N}%") / 100}, v * pm / 100)
    if "solder" in stem:
        v, pm = n(rf"to make {N} kilograms of solder"), n(rf"solder that is {N}% tin")
        return ({"x": n(rf"x kilograms of an alloy that is {N}% tin") / 100,
                 "y": n(rf"y kilograms of an alloy that is {N}% tin") / 100},
                v * pm / 100)
    if "library" in stem:
        v = n(rf"collection had {N} books")
        pm = n(rf"whole collection had grown by about {N}%")
        return ({"f": 1 + n(rf"number of fiction books had grown by about {N}%") / 100,
                 "n": 1 + n(rf"number of nonfiction books had grown by about {N}%") / 100},
                v * (1 + pm / 100))
    if "cattle and sheep" in stem:
        v = n(rf"total of {N} animals")
        pm = n(rf"animals rose by approximately {N}%")
        return ({"c": 1 + n(rf"number of cattle on the farm rose by approximately {N}%") / 100,
                 "s": 1 + n(rf"number of sheep rose by approximately {N}%") / 100},
                v * (1 + pm / 100))
    raise Unreadable("an unfamiliar percentage situation")


def check_model_percent_alt(item) -> str:
    want = situation_percent_alt(item.stem)
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "models the printed situation")


def _named_rows(item) -> dict:
    """Table rows by the name a sentence uses for them (lower case)."""
    return {r[0].lower(): r for r in item.table[1:]}


def _mentions_name(text: str, name: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text.lower()) is not None


def check_material_alt(item) -> str:
    """The interpret ask names the two unpriced rows; the equation ask weighs the
    two rows left once the weighed one is taken off, in either order."""
    rows_by = _named_rows(item)
    if "Only " not in item.stem:
        eq = re.search(r"The equation (.+?) gives the total cost", item.stem).group(1)
        priced = set()
        for cost, per in re.findall(rf"{N}\({N}[a-z]\)", eq):
            for name, (_, w, c) in rows_by.items():
                if num(w) == num(per) and num(c.lstrip("$")) == num(cost):
                    priced.add(name)
        if len(priced) != 2:
            raise Unreadable(f"the equation prices {len(priced)} rows, not two")
        want = set(rows_by) - priced
        hits = [{n for n in rows_by if _mentions_name(c, n)} == want
                for c in item.choices]
        return one_hit(item, hits, "the rows the equation does not price")
    body = re.search(r"Only (.+?) will ", item.stem).group(1)
    names = [s.strip().lower() for s in re.split(r",\s*and\s+|,\s*|\s+and\s+", body)
             if s.strip()]
    total = stem_number(item.stem, rf"total weight of {N} pounds")
    known = re.search(rf"If {N} pounds of (.+?) (?:is|goes) ", item.stem)
    w, weighed = num(known.group(1)), known.group(2).lower()
    rest = [num(rows_by[n][1]) for n in names if n != weighed]
    if len(rest) != 2:
        raise Unreadable("the stem does not leave exactly two unweighed rows")
    left = total - w
    wants = [({"x": rest[0], "y": rest[1]}, left), ({"x": rest[1], "y": rest[0]}, left)]
    hits = [r is not None and any(same_line(w_, r) for w_ in wants) for r in _rows(item)]
    return one_hit(item, hits, "weighs the two remaining rows")


# each pair context: a stem marker, then the words an option uses for x and y
POINT_ALT_NOUNS = [
    ("cups of flour to bake", "loaves", "batches of muffins"),
    ("adult tickets cost", "adult tickets", "student tickets"),
    ("Each crate of apples", "crates of apples", "crates of pears"),
    ("2-point and 3-point shots", "2-point shots", "3-point shots"),
    ("calories per minute swimming", "swam", "walked"),
    ("ride buses and vans", "buses", "vans"),
]


def check_point_meaning_alt(item) -> str:
    """The sentence must name the printed pair, in order, as the two counts."""
    x, y = (num(v) for v in re.findall(rf"\({N}, {N}\)", item.stem)[-1])
    hits = []
    if "graph" in item.stem:
        for c in item.choices:
            m = re.search(rf"{N} \w+ long and {N} \w+ wide", c)
            hits.append("less than" not in c and m is not None and
                        (num(m.group(1)), num(m.group(2))) == (x, y))
        return one_hit(item, hits, "names the printed point as length then width")
    marker = [(xn, yn) for mk, xn, yn in POINT_ALT_NOUNS if mk in item.stem]
    if len(marker) != 1:
        raise Unreadable("an unfamiliar ordered-pair context")
    xn, yn = marker[0]
    for c in item.choices:
        first, second = c.rstrip(".").split(", then ")
        hits.append(xn in first and yn in second and
                    num(re.search(N, first).group(1)) == x and
                    num(re.search(N, second).group(1)) == y)
    return one_hit(item, hits, "names the printed pair in order")


# ------------------------------------------- wave m1 C2 kinds (families/bb.py)

def lin_side(text: str) -> tuple[dict, Q]:
    """One side of a printed equation in any letters: '−x/3 + 13', '(1/3)w + (1/5)r',
    'd + w/3', '25x + 11', '18s'. Returns ({letter: coefficient}, constant)."""
    s = text.replace(" ", "")
    if not s:
        raise Unreadable("an empty side")
    coefs, const = {}, Q(0)
    for tok in re.findall(r"[+-]?[^+-]+", s):
        sign = -1 if tok[0] == "-" else 1
        body = tok.lstrip("+-")
        for pat, val in (
                (r"\((\d+)/(\d+)\)([a-z])", lambda g: (g[2], Q(int(g[0]), int(g[1])))),
                (r"(\d*)([a-z])/(\d+)", lambda g: (g[1], Q(int(g[0] or 1), int(g[2])))),
                (r"(\d+(?:\.\d+)?)?([a-z])", lambda g: (g[1], Q(g[0] or "1")))):
            m = re.fullmatch(pat, body)
            if m:
                var, c = val(m.groups())
                coefs[var] = coefs.get(var, Q(0)) + sign * c
                break
        else:
            if re.fullmatch(r"\d+/\d+|\d[\d,]*(?:\.\d+)?", body):
                const += sign * num(body)
            else:
                raise Unreadable(f"a term this reader does not know: {tok!r}")
    return coefs, const


def lin_row(eq: str) -> tuple[dict, Q]:
    """A printed equation as (coefficients, constant), everything moved left."""
    if eq.count("=") != 1:
        raise Unreadable(eq)
    lhs, rhs = eq.split("=")
    lc, lk = lin_side(lhs)
    rc, rk = lin_side(rhs)
    for v, c in rc.items():
        lc[v] = lc.get(v, Q(0)) - c
    return {v: c for v, c in lc.items() if c != 0}, rk - lk


def _rows_any(item):
    out = []
    for c in item.choices:
        try:
            out.append(lin_row(c))
        except Unreadable:
            out.append(None)
    return out


def _slope_int(r, dep="y", var="x"):
    """(slope, intercept) of a row solved for dep, or None."""
    if r is None:
        return None
    coef, const = r
    if set(coef) - {dep, var} or coef.get(dep, 0) == 0:
        return None
    return -coef.get(var, Q(0)) / coef[dep], const / coef[dep]


def check_excess(item) -> str:
    """y − ax = k: the option must say k more was bought than was used."""
    m = re.search(r"y - (\d*)x = (\d+)", item.stem)
    k = m.group(2)
    hits = ["more" in c and re.search(rf"\b{k}\b", c) is not None for c in item.choices]
    return one_hit(item, hits, "the amount bought beyond the amount used")


def check_rate_fixed(item) -> str:
    st = item.stem
    if "veterinarian" in st:
        m, b, var = (stem_number(st, rf"eat {N} calories per pound"),
                     stem_number(st, rf"additional {N} calories"), "x")
    elif "taxi" in st:
        m, b, var = (stem_number(st, rf"plus \${N} for each mile"),
                     stem_number(st, rf"costs \${N} to start"), "d")
    elif "gym" in st:
        m, b, var = (stem_number(st, rf"plus \${N} for each month"),
                     stem_number(st, rf"fee of \${N} to join"), "n")
    else:
        raise Unreadable("an unfamiliar rate-and-fee situation")
    hits = [_slope_int(r, "c", var) == (m, b) for r in _rows_any(item)]
    return one_hit(item, hits, "the rate times the count plus the fixed amount")


def check_line_point(item) -> str:
    st = item.stem
    m1 = re.search(rf"slope of (-?\d+(?:/\d+)?) and passes through the point "
                   rf"\({N}, {N}\)", st)
    if m1:
        slope, x1, y1 = num(m1.group(1)), num(m1.group(2)), num(m1.group(3))
    else:
        mv = re.search(rf"the value of y (increases|decreases) by {N}", st)
        slope = num(mv.group(2)) * (1 if mv.group(1) == "increases" else -1)
        pt = re.search(rf"When the value of x is {N}, the value of y is {N}", st)
        x1, y1 = num(pt.group(1)), num(pt.group(2))
    hits = []
    for r in _rows_any(item):
        si = _slope_int(r)
        hits.append(si is not None and si[0] == slope and si[0] * x1 + si[1] == y1)
    return one_hit(item, hits, "the slope given, through the point given")


def check_table_std(item) -> str:
    """The option has to hold at every printed row, in the stem's own letters."""
    first, second = re.findall(r", ([a-z]),", item.stem)[:2]
    rows = [(num(a), num(b)) for a, b in item.table[1:]]
    hits = []
    for r in _rows_any(item):
        hits.append(r is not None and set(r[0]) <= {first, second} and
                    all(satisfies(r, {first: a, second: b}) for a, b in rows))
    return one_hit(item, hits, "holds at every printed row")


def _s_value(cell: str, s: Q) -> Q:
    m = re.fullmatch(r"(-?)(\d*)s", cell)
    if m:
        return (-1 if m.group(1) else 1) * Q(m.group(2) or "1") * s
    return num(cell)


def check_table_sym_eq(item) -> str:
    """The option has to hold at every row for more than one value of s."""
    hits = []
    for c in item.choices:
        m = re.fullmatch(r"(\d*|s)x ([+-]) (\d*|s)y = (\d+)(s?)", c)
        if m is None:
            hits.append(False)
            continue
        ok = True
        for s in (Q(2), Q(7), Q(-3)):
            a = s if m.group(1) == "s" else Q(m.group(1) or "1")
            b = (s if m.group(3) == "s" else Q(m.group(3) or "1")) * \
                (1 if m.group(2) == "+" else -1)
            rhs = num(m.group(4)) * (s if m.group(5) else 1)
            ok &= all(a * _s_value(x, s) + b * num(y) == rhs
                      for x, y in item.table[1:])
        hits.append(ok)
    return one_hit(item, hits, "holds at every row for every s")


def check_par_through(item) -> str:
    m = re.search(r"(?:graph of|defined by) y = (.+?)(?: in the xy-plane|\. )", item.stem)
    coef, const = lin_side(m.group(1))
    slope = coef.get("x", Q(0))
    b = stem_number(item.stem, rf"the point \(0, {N}\)")
    hits = [_slope_int(r) == (slope, b) for r in _rows_any(item)]
    return one_hit(item, hits, "the same slope through the printed point")


def check_model_rates(item) -> str:
    st = item.stem
    if "chess" in st:
        want = {"d": stem_number(st, rf"earns {N} points? for each game"),
                "w": stem_number(st, rf"and {N} points for each game the participant "
                                     rf"wins")}
        c = stem_number(st, rf"has earned {N} points")
    elif "Jay walks" in st:
        want = {"w": stem_number(st, rf"walks at a speed of {N}"),
                "r": stem_number(st, rf"runs at a speed of {N}")}
        c = stem_number(st, rf"combined total of {N} miles")
    elif "oven" in st:
        want = {"m": stem_number(st, rf"small oven bakes {N}"),
                "n": stem_number(st, rf"large oven bakes {N}")}
        c = stem_number(st, rf"together they baked {N} loaves")
    else:
        raise Unreadable("an unfamiliar rates situation")
    hits = [r is not None and same_line((want, c), r) for r in _rows_any(item)]
    return one_hit(item, hits, "each rate on its own count, adding to the total")


def check_table_graph(item) -> str:
    """Every pair in the option must lie on the drawn line."""
    slope, icpt = line_from_grid(item.figure)
    hits = []
    for c in item.choices:
        m = re.fullmatch(r"x: (.+); y: (.+)", c)
        xs = [num(v) for v in m.group(1).split(", ")]
        ys = [num(v) for v in m.group(2).split(", ")]
        hits.append(all(slope * x + icpt == y for x, y in zip(xs, ys)))
    return one_hit(item, hits, "three pairs on the drawn line")


def check_graph_budget(item) -> str:
    xi, yi = intercepts_from_chart(item.figure)
    want = ({"x": yi, "y": xi}, xi * yi)
    hits = [r is not None and same_line(want, r) for r in _rows_any(item)]
    return one_hit(item, hits, "the line the chart draws")


def check_const_alt(item) -> str:
    """A whole term is an amount held, and in the containers of its own letter."""
    m = re.search(r"interpretation of (\d+)([xy]) in", item.stem)
    var = m.group(2)
    coef, _ = lin_row(re.search(r"The equation (.+?) represents", item.stem).group(1))
    if coef.get(var) != num(m.group(1)):
        raise Unreadable("the term asked about is not the equation's own")
    size = "large" if var == "y" else "small"
    hits = ["total number of" in c.lower() and f"{size} " in c for c in item.choices]
    return one_hit(item, hits, "what the containers of that size hold")


def _chart_ends(svg: str) -> tuple[float, float]:
    """The plotted line's two intercepts, unrounded (`intercepts_from_chart`
    insists on whole numbers, which a total-mass line does not have)."""
    xt = [(Q(x), Q(lab.replace(",", ""))) for x, lab in re.findall(
        r'<text class="lb(?: xl)?" x="([^"]+)" y="[^"]+" text-anchor="middle">([^<]+)'
        r'</text>', svg)]
    yt = [(Q(y), Q(lab.replace(",", ""))) for y, lab in re.findall(
        r'<text class="lb(?: yl)?" x="[^"]+" y="([^"]+)" text-anchor="end">([^<]+)</text>',
        svg)]
    if len(xt) < 2 or len(yt) < 2:
        raise Unreadable("too few tick labels to fix the scale")

    def mapper(ticks):
        (p1, v1), (p2, v2) = ticks[0], ticks[-1]
        return lambda p: v1 + (p - p1) * (v2 - v1) / (p2 - p1)
    fx, fy = mapper(xt), mapper([(p - 4, v) for p, v in yt])
    pts = re.findall(r'<polyline class="(?:ln|sr)" points="([^"]+)"', svg)
    if len(pts) != 1:
        raise Unreadable(f"{len(pts)} polylines, not one")
    coords = [tuple(Q(c) for c in p.split(",")) for p in pts[0].split()]
    (px1, py1), (px2, py2) = coords[0], coords[-1]
    x1, y1, x2, y2 = fx(px1), fy(py1), fx(px2), fy(py2)
    m = (y2 - y1) / (x2 - x1)
    b = y1 - m * x1
    return float(-b / m), float(b)


def check_unit_mass(item) -> str:
    """The total over the intercept read to the nearest whole number: the one
    option closest to that, by a clear margin, must be the key."""
    total = stem_number(item.stem, rf"(?:total mass of .+? is|total weight of) {N}")
    xi, yi = _chart_ends(item.figure)
    on_x = "of each M-type star" in item.stem or "of each small box" in item.stem
    est = float(total) / round(xi if on_x else yi)
    vals = [float(num(c)) for c in item.choices]
    gaps = [abs(v - est) for v in vals]
    best = min(gaps)
    hits = [g == best and sorted(gaps)[1] > 3 * best + 1e-9 for g in gaps]
    return one_hit(item, hits, "closest to the total over the intercept read")


# ------------------------------------------- wave m2 kinds (m2alts.py, m2tiers.py)

def _letters_in_order(item, letters) -> list:
    """The option letters in the order the stem first names them as variables."""
    def first(v):
        m = re.search(rf"(?<!['\w]){v}(?![\w'])", item.stem)
        if m is None:
            raise Unreadable(f"the stem never names {v}")
        return m.start()
    return sorted(letters, key=first)


def _option_letters(item) -> set:
    out = set()
    for r in _rows_any(item):
        if r is not None:
            out |= set(r[0])
    return out


def check_unit_mass_alt(item) -> str:
    """The only number in the stem is the total; the question names the kind, and the
    stem's 'of <kind>, x' says which axis that kind is counted on."""
    nums = re.findall(N, item.stem)
    if len(nums) != 1:
        raise Unreadable(f"{len(nums)} numbers in the stem, not one total")
    total = float(num(nums[0]))
    def counted(letter):
        """The kind counted by a letter: the words after the last 'of' before it."""
        head = item.stem[:item.stem.index(f", {letter},")]
        return re.split(r" of | and ", head)[-1]
    xs, ys = counted("x"), counted("y")
    asked = re.search(r"of each ([a-z\- ]+)\?", item.stem).group(1)
    import os

    def score(kind):
        """How well a counted kind names the asked one, whole or by its last word."""
        return max(len(os.path.commonprefix([kind, asked])),
                   len(os.path.commonprefix([kind.split()[-1], asked.split()[-1]]))
                   if kind.split()[-1][:3] != (xs if kind == ys else ys).split()[-1][:3]
                   else 0)
    if score(xs) == score(ys):
        raise Unreadable("the asked kind matches neither axis clearly")
    on_x = score(xs) > score(ys)
    xi, yi = _chart_ends(item.figure)
    est = total / round(xi if on_x else yi)
    vals = [float(num(c)) for c in item.choices]
    gaps = [abs(v - est) for v in vals]
    best = min(gaps)
    hits = [g == best and sorted(gaps)[1] > 3 * best + 1e-9 for g in gaps]
    return one_hit(item, hits, "closest to the total over the intercept read")


def check_const_alt_alt(item) -> str:
    """The asked term is the last 'Nx' or 'Ny' in the stem; it is what the containers
    of that size hold in all."""
    terms = re.findall(r"(?<![\w.])(\d+)([xy])\b", item.stem)
    coef_txt, var = terms[-1]
    eq = re.search(r"(\d*x \+ \d*y = [\d,]+)", item.stem).group(1)
    coef, _ = lin_row(eq)
    if coef.get(var) != num(coef_txt):
        raise Unreadable("the term asked about is not the equation's own")
    size = "large" if var == "y" else "small"
    hits = ["total number of" in c.lower() and f" {size} " in f" {c} " for c in
            item.choices]
    return one_hit(item, hits, "what the containers of that size hold")


def check_model_rates_alt(item) -> str:
    """Rates in the order printed, attached to the letters in the order named."""
    nums = [num(v) for v in re.findall(N, item.stem)]
    a, b, c = nums[0], nums[1], nums[-1]
    u, v = _letters_in_order(item, _option_letters(item))
    want = ({u: a, v: b}, c)
    hits = [r is not None and same_line(want, r) for r in _rows_any(item)]
    return one_hit(item, hits, "each rate on its own count, adding to the total")


RATE_FIXED_ALT_READ = [
    ("plumber", rf"plus \${N} per hour", rf"fee of \${N}"),
    ("tree", rf"grown {N} f(?:ee|oo)t", rf"was {N} feet tall"),
    ("phone plan", rf"plus \${N} for each gigabyte", rf"charges \${N} plus"),
    ("hose", rf"rate of {N} gallons per minute", rf"holds {N} gallons"),
    ("bike", rf"costs \${N} per hour", rf"fee of \${N}"),
    ("savings", rf"deposits \${N}", rf"has \${N} in"),
    ("grocery", rf"plus \${N} for each bag", rf"fee of \${N}"),
]


def check_rate_fixed_alt(item) -> str:
    st = item.stem
    for marker, mpat, bpat in RATE_FIXED_ALT_READ:
        if marker in st:
            m, b = stem_number(st, mpat), stem_number(st, bpat)
            break
    else:
        raise Unreadable("an unfamiliar rate-and-fee situation")
    dep = re.match(r"([a-z]) =", item.choices[0]).group(1)
    var = (_option_letters(item) - {dep}).pop()
    hits = [_slope_int(r, dep, var) == (m, b) for r in _rows_any(item)]
    return one_hit(item, hits, "the rate times the count plus the fixed amount")


def check_table_std_alt(item) -> str:
    """Letters come from the table's own headings; the option holds at every row."""
    first, second = (re.search(r", ([a-z])\b", h).group(1) for h in item.table[0])
    rows = [(num(a), num(b)) for a, b in item.table[1:]]
    hits = [r is not None and set(r[0]) <= {first, second} and
            all(satisfies(r, {first: a, second: b}) for a, b in rows)
            for r in _rows_any(item)]
    return one_hit(item, hits, "holds at every printed row")


def check_pp_hard1(item) -> str:
    st = item.stem
    for pat in (r"defined by (.+?)\. Line", r"has the equation (.+?)\. Line",
                r"The graph of (.+?) in the xy-plane"):
        m = re.search(pat, st)
        if m:
            given = as_line(row(m.group(1)))[0]
            break
    else:
        raise Unreadable("no given line")
    want = -1 / given if "perpendicular" in st else given
    px, py = point(re.search(r"the point (\([^)]+\))", st).group(1))
    hits = []
    for r in _rows_any(item):
        si = _slope_int(r)
        hits.append(si is not None and si[0] == want and si[0] * px + si[1] == py)
    return one_hit(item, hits, "the turned slope, through the printed point")


SECONDS_IN = {"second": 1, "minute": 60, "hour": 3600}


def check_rates_hard(item) -> str:
    """Each rate times the count, after the count is put in the rate's own unit."""
    st = item.stem
    nums = [num(v) for v in re.findall(N, st)]
    a, b, c = nums[0], nums[1], nums[-1]
    rate_unit = re.search(r"per (second|minute|hour)", st).group(1)
    count_unit = re.search(r"for [a-z] (second|minute|hour)s", st).group(1)
    f = Q(SECONDS_IN[count_unit], SECONDS_IN[rate_unit])
    u, v = _letters_in_order(item, _option_letters(item))
    want = ({u: a * f, v: b * f}, c)
    rows = []
    for opt in item.choices:                 # a converted rate can print 1,020x
        try:
            rows.append(lin_row(opt.replace(",", "")))
        except Unreadable:
            rows.append(None)
    hits = [r is not None and same_line(want, r) for r in rows]
    return one_hit(item, hits, "the rates converted to the counts' unit")


def check_percent_med1(item) -> str:
    """pa x + pb y = pm (x + y), read off the stem's own percentages."""
    st = item.stem
    mx = re.search(r"\bx \w+ of [^%]*?(\d+)%", st)
    my = re.search(r"\by \w+ of [^%]*?(\d+)%", st)
    pa, pb = Q(int(mx.group(1)), 100), Q(int(my.group(1)), 100)
    taken = {mx.start(1), my.start(1)}
    rest = [m for m in re.finditer(r"(\d+)%", st) if m.start(1) not in taken]
    if len(rest) != 1:
        raise Unreadable("the blend's percentage is not singled out")
    pm = Q(int(rest[0].group(1)), 100)
    want = ({"x": pa - pm, "y": pb - pm}, Q(0))
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "the solute balances over the whole x + y")


def check_translate(item) -> str:
    st = item.stem
    for pat in (r"defined by (.+?)\. Line k", r"shifting the graph of (.+?) (?:up|down)",
                r"The graph of (.+?) in the xy-plane is translated"):
        m = re.search(pat, st)
        if m:
            coef, const = row(m.group(1))
            break
    else:
        raise Unreadable("no line to translate")
    mv = re.search(r"(up|down) (\d+) units", st)
    shift = num(mv.group(2)) * (1 if mv.group(1) == "up" else -1)
    # A x + B y = C moved up by s is A x + B (y - s) = C; at y = 0, A x = C + B s
    x = (const + coef["y"] * shift) / coef["x"]
    hits = [point(c) == (x, 0) for c in item.choices]
    return one_hit(item, hits, "the x-intercept of the moved line")


def check_model_med(item) -> str:
    st = item.stem
    nums = [num(v) for v in re.findall(N, st)]
    if "square tiles" in st:
        s1, s2, c = nums
        want = ({"x": s1 * s1, "y": s2 * s2}, c)
    else:
        r1, p1, r2, p2, c = nums
        want = ({"x": r1 * p1, "y": r2 * p2}, c)
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "each container's contents, worked out")


def check_rate_fixed_med(item) -> str:
    st = item.stem
    nums = [num(v) for v in re.findall(N, st)]
    if "sunflower" in st:
        c1, n1, c2, n2 = nums
    else:
        n1, c1, n2, c2 = nums
    m = (c2 - c1) / (n2 - n1)
    b = c1 - m * n1
    dep = re.match(r"([a-z]) =", item.choices[0]).group(1)
    var = (_option_letters(item) - {dep}).pop()
    hits = [_slope_int(r, dep, var) == (m, b) for r in _rows_any(item)]
    return one_hit(item, hits, "the line through the two printed totals")


def check_const_med(item) -> str:
    st = item.stem
    eq = re.search(r"(\d+x \+ \d+y = [\d,]+)", st).group(1)
    coef, total = lin_row(eq)
    sizes = re.search(r"x (\w+) \w+ and y (\w+) \w+", st).groups()
    m = re.search(r"\(([\d,]+) - (\d+)([xy])\)/(\d+)", st)
    form = "count" if m else "rest"
    if m is None:
        m = re.search(r"(?<![\w(])([\d,]+) - (\d+)([xy])", st)
    if num(m.group(1)) != total or coef.get(m.group(3)) != num(m.group(2)):
        raise Unreadable("the expression is not built from the equation")
    left = "x" if m.group(3) == "y" else "y"
    if form == "count" and coef[left] != num(m.group(4)):
        raise Unreadable("the divisor is not the other coefficient")
    size = sizes[0] if left == "x" else sizes[1]
    lead = "the total number of" if form == "rest" else "the number of"
    hits = [c.lower().startswith(lead) and f" {size} " in c for c in item.choices]
    return one_hit(item, hits, "what the expression measures")


def check_excess_med(item) -> str:
    st = item.stem
    eqm = re.search(r"y - (\d+)x = (\d+)", st)
    a, k = eqm.group(1), eqm.group(2)
    after = st[:eqm.start()] + st[eqm.end():]
    if re.search(rf"\(y - {k}\)/{a}", after):
        ask = "count"
    elif re.search(rf"{a}x \+ {k}", after):
        ask = "bought"
    elif re.search(rf"y - {k}\b", after):
        ask = "used"
    else:
        raise Unreadable("no expression found")

    def role(c):
        if not c.startswith("The total"):
            return "diff" if "did not" in c else "count"
        return "used" if (" used " in c or " set out " in c) else "bought"
    hits = [role(c) == ask for c in item.choices]
    return one_hit(item, hits, "what the rearranged expression measures")


# ------------------------------------- wave m2 D follow-up kinds (families/m2hard.py)

def _band_of(v: Q) -> str:
    if abs(v) == 1:
        return "one" if v > 0 else "minus_one"
    if v > 0:
        return "gt1" if v > 1 else "0to1"
    return "lt-1" if v < -1 else "-1to0"


SLOPE_PHRASE = {"less than -1": "lt-1", "between -1 and 0": "-1to0",
                "between 0 and 1": "0to1", "greater than 1": "gt1"}


def _icpt_phrase(text: str) -> tuple:
    """('y' or 'x', region) from 'It crosses the y-axis above the point (0, 1)'."""
    m = re.match(r"It crosses the ([xy])-axis (.+?), and", text)
    if m is None:
        raise Unreadable(text)
    axis, rest = m.groups()
    one = "(0, 1)" if axis == "y" else "(1, 0)"
    mone = "(0, -1)" if axis == "y" else "(-1, 0)"
    table = {f"at {one}": "one", f"at {mone}": "minus_one",
             f"above the point {one}": "gt1", f"to the right of the point {one}": "gt1",
             f"between (0, 0) and {one}": "0to1", f"between {mone} and (0, 0)": "-1to0",
             f"below the point {mone}": "lt-1", f"to the left of the point {mone}": "lt-1"}
    if rest not in table:
        raise Unreadable(text)
    return axis, table[rest]


def check_constants_to_graph(item) -> str:
    """Put admissible numbers in for the letters, several times, and read every option
    against the line that results."""
    eq = item.stem.split("\n")[0]
    small, big = re.search(r"0 < ([a-z]) < ([a-z])", item.stem).groups()
    lhs, rhs = eq.split(" = ")
    terms = re.findall(r"([+-]?)\s*([a-z])([xy])", lhs.replace(" ", ""))
    sign_r = -1 if rhs.startswith("-") else 1
    rl = rhs.lstrip("-")
    hits = None
    for lo, hi in ((Q(1), Q(2)), (Q(2), Q(9)), (Q(5), Q(6))):
        v = {small: lo, big: hi}
        coef = {var: (-1 if sg == "-" else 1) * v[let] for sg, let, var in terms}
        r = sign_r * v[rl]
        slope = -coef["x"] / coef["y"]
        now = []
        for c in item.choices:
            axis, ireg = _icpt_phrase(c)
            sm = re.search(r"its slope is (.+)\.$", c)
            if sm is None or sm.group(1) not in SLOPE_PHRASE:
                raise Unreadable(c)
            icpt = r / coef["y"] if axis == "y" else r / coef["x"]
            now.append(_band_of(icpt) == ireg and _band_of(slope) == SLOPE_PHRASE[sm.group(1)])
        if hits is not None and now != hits:
            raise AssertionError("an option's truth depends on the values chosen")
        hits = now
    return one_hit(item, hits, "true for every admissible choice of the constants")


def check_graph_constant_signs(item) -> str:
    """Read the drawn line, then the only signs of a and c that fit it and the given
    sign of b."""
    m, b0 = line_from_grid(item.figure)
    A, B, C = re.search(r"([a-z])x \+ ([a-z])y = ([a-z])", item.stem).groups()
    rel = re.search(rf"{B} ([<>]) 0", item.stem).group(1)
    b = Q(1) if rel == ">" else Q(-1)
    a, c = -m * b, b0 * b
    hits = []
    for opt in item.choices:
        mm = re.fullmatch(rf"{A} ([<>]) 0 and {C} ([<>]) 0", opt)
        if mm is None:
            raise Unreadable(opt)
        hits.append((mm.group(1) == ">") == (a > 0) and (mm.group(2) == ">") == (c > 0))
    return one_hit(item, hits, "the signs the drawn line forces")


CHECKS = {
    "le2.model_standard": check_model,
    "le2.model_percent": check_model,
    "le2.material_table": check_material,
    "le2.interpret_coefficient": check_coefficient,
    "le2.interpret_constant": check_meaning,
    "le2.interpret_point": check_point_meaning,
    "le2.parallel_perpendicular": check_par_perp,
    "le2.slope_two_points": check_slope_two_points,
    "le2.intercepts": check_intercepts,
    "le2.line_equation": check_line_equation,
    "le2.line_from_graph": check_graph_line,
    "le2.graph_combinations": check_combinations,
    "le2.table_equation": check_table_equation,
    "le2.which_table": check_which_table,
    "le2.table_symbolic": check_table_symbolic,
    "le2.table_line": check_table_line,
    "le2.equivalent_system": check_equivalent,
    "le2.interpret_point_alt1": check_point_meaning_alt,
    "le2.material_table_alt1": check_material_alt,
    "le2.model_percent_alt1": check_model_percent_alt,
    # le2.mixture_solve_alt1 is a grid-in, like its parent: audit covers the key
    "le2.interpret_excess": check_excess,
    "le2.rate_plus_fixed": check_rate_fixed,
    "le2.line_slope_point": check_line_point,
    "le2.table_context_standard": check_table_std,
    "le2.table_symbolic_equation": check_table_sym_eq,
    "le2.parallel_through": check_par_through,
    "le2.model_rates": check_model_rates,
    "le2.table_from_graph": check_table_graph,
    "le2.graph_budget_equation": check_graph_budget,
    "le2.interpret_constant_alt1": check_const_alt,
    "le2.graph_unit_mass": check_unit_mass,
    # wave m2 siblings and tier kinds
    "le2.graph_budget_equation_alt1": check_graph_budget,
    "le2.graph_unit_mass_alt1": check_unit_mass_alt,
    "le2.interpret_constant_alt1_alt1": check_const_alt_alt,
    "le2.interpret_excess_alt1": check_excess,
    "le2.model_rates_alt1": check_model_rates_alt,
    "le2.rate_plus_fixed_alt1": check_rate_fixed_alt,
    "le2.table_context_standard_alt1": check_table_std_alt,
    "le2.parallel_perpendicular_hard1": check_pp_hard1,
    "le2.which_table_hard1": check_which_table,
    "le2.model_rates_hard1": check_rates_hard,
    "le2.model_percent_med1": check_percent_med1,
    "le2.translate_intercept": check_translate,
    "le2.model_standard_med1": check_model_med,
    "le2.rate_plus_fixed_med1": check_rate_fixed_med,
    "le2.interpret_constant_alt1_med1": check_const_med,
    "le2.interpret_excess_med1": check_excess_med,
    "le2.constants_to_graph": check_constants_to_graph,
    "le2.graph_constant_signs": check_graph_constant_signs,
    # task 5 corrected siblings (families/traps.py); coef_gap_mcq_alt2/_alt3 and
    # context_substitute_alt1 answer with bare numbers, like their parents
    "le2.intercepts_alt1": check_intercepts,
    "le2.line_from_graph_alt1": check_graph_line,
    "le2.interpret_excess_alt2": check_excess,
    # the m2 grid-ins (coefficient_gridin_alt1, substitute_alt1_alt1, the hard2 /
    # intercepts / combinations / coefficient / two-points hard kinds) and
    # coef_gap_mcq_alt1 answer with bare numbers: audit re-derives the key.
    # So do the m1 grid-ins (coefficient_gridin, intercept_fraction_form,
    # substitute_alt1) and le2.coef_gap_mcq: four distinct numbers cannot hold
    # two right answers, and audit re-derives the key
}

# ---- task 3 scenario siblings (grid-ins): read the stem, not the options
#
# A grid-in has no options to hold two right answers, but a scenario sibling's stem is assembled from a case's
# text, so the risk moves into the stem: the asked item must name exactly one of the two variables, and the
# keyed number must be that variable's coefficient as printed. Read both back from the printed words.

_STOP = {"the", "of", "a", "an", "number", "sold", "each", "in", "and", "at", "to", "for", "by", "on"}


def _words(text):
    return {w[:-1] if w.endswith("s") and len(w) > 3 else w
            for w in re.findall(r"[a-z]+", text.lower())} - _STOP


def check_coef_gridin_alt2(item):
    m = re.search(r"The equation (.+?) = ([\d,.]+) represents this situation, where x is (.+?) and y is (.+?)\. "
                  r"According to the equation, what is the \w+, in \w+, of each (.+?)\?$", item.stem)
    if not m:
        raise Unreadable("stem does not have the pattern's shape")
    lhs, xdef, ydef, asked = m.group(1), m.group(3), m.group(4), m.group(5)
    t = re.fullmatch(r"([\d.]*)x \+ ([\d.]*)y", lhs.strip())
    if not t:
        raise Unreadable(f"left side {lhs!r}")
    cx, cy = Q(t.group(1) or 1), Q(t.group(2) or 1)
    # which variable the asked item names: the shared matcher of the T1 readers below (words of the phrase found
    # in each definition, then its head word), so 'slice of pizza' against 'slices sold' / 'whole pizzas sold'
    # is read as x rather than as a tie
    side = _side_of(asked, xdef, ydef)
    printed_key = Q(str(item.answer).replace(",", ""))
    got = cx if side == "x" else cy
    assert printed_key == got, f"keyed {printed_key}, but {asked!r} is {side}, coefficient {got}"
    assert cx != cy, "the two prices are equal"
    return "asked item names one variable; key is its printed coefficient"


# ---- task 3 group T1 scenario siblings (families/scenario_t1.py)
#
# A scenario stem is assembled from a case's sentences, so these readers never look for a situation's own words:
# they find the numbers the page prints, the letters it defines ("where x is ... and y is ..."), and which of the
# two defined quantities a phrase names, by the words the phrase shares with each definition.

def _toks(text):
    return [w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 3 and w not in _STOP]


def _alike(a, b):
    """One word of a phrase and one of a definition name the same thing: 'slice' and 'slices', 'hem' and
    'hemmed', 'alteration' and 'altered' (a shared start of four letters, or a whole short word)."""
    if min(len(a), len(b)) >= 4:
        return a[:4] == b[:4]
    return a == b or (b.startswith(a) if len(a) < len(b) else a.startswith(b))


def _side_of(phrase, xdef, ydef):
    """'x' or 'y': which definition a phrase ('each jar of honey') names. Score by the phrase's words found in
    each definition, then by its head word (the first one); never a tie."""
    words = _toks(phrase)
    if not words:
        raise Unreadable(f"{phrase!r} has no words to match")

    low = phrase.lower()
    head = _toks(low.split(" of ")[0])[-1:] if " of " in low else words[-1:]

    def score(d):
        dw = _toks(d)
        return (sum(any(_alike(w, x) for x in dw) for w in words), any(_alike(h, x) for h in head for x in dw))
    sx, sy = score(xdef), score(ydef)
    if sx == sy:
        raise Unreadable(f"{phrase!r} names x and y equally")
    return "x" if sx > sy else "y"


def _numbers(text):
    return [num(v) for v in re.findall(N, text)]


def _xy_defs(stem, pat=r"x, (.+?), and y, (.+?), that give"):
    m = re.search(pat, stem)
    if not m:
        raise Unreadable("no 'x, <...>, and y, <...>' definitions in the stem")
    return m.group(1), m.group(2)


def _scatter_points(svg):
    """The plotted points, in the quantities the axes are named for (scale from the tick labels)."""
    xt = [(Q(x), Q(lab.replace(",", ""))) for x, lab in re.findall(
        r'<text class="lb" x="([^"]+)" y="[^"]+" text-anchor="middle">([^<]+)</text>', svg)]
    yt = [(Q(y), Q(lab.replace(",", "").replace(MINUS, "-"))) for y, lab in re.findall(
        r'<text class="lb" x="[^"]+" y="([^"]+)" text-anchor="end">([^<]+)</text>', svg)]
    if len(xt) < 2 or len(yt) < 2:
        raise Unreadable("too few tick labels to fix the scale")

    def mapper(ticks):
        (p1, v1), (p2, v2) = ticks[0], ticks[-1]
        return lambda p: v1 + (p - p1) * (v2 - v1) / (p2 - p1)
    fx, fy = mapper(xt), mapper([(p - 4, v) for p, v in yt])
    pts = re.findall(r'<circle class="pt" cx="([^"]+)" cy="([^"]+)"', svg)
    if len(pts) < 2:
        raise Unreadable("no plotted points")
    return [(fx(Q(a)), fy(Q(b))) for a, b in pts]


def check_combo_alt1(item):
    st = item.stem
    if item.fmt == "spr":
        # the points: the one furthest right is the whole total spent on the x kind alone
        pts = _scatter_points(item.figure)
        xs = [round(x) for x, y in pts if abs(y) < Q(1, 100)]
        ys = [round(y) for x, y in pts if abs(x) < Q(1, 100)]
        if len(xs) != 1 or len(ys) != 1:
            raise Unreadable("the points do not reach both axes")
        nums = _numbers(st)
        if len(nums) != 1:
            raise Unreadable(f"{len(nums)} numbers in the stem, not one total")
        xdef, ydef = _xy_defs(st, r"combination of x, (.+?), and y, (.+?), that gives")
        asked = re.search(r".*(?:of|for) each ([^?]+)\?$", st).group(1)
        want = nums[0] / (xs[0] if _side_of(asked, xdef, ydef) == "x" else ys[0])
        got = num(str(item.answer))
        assert got == want, f"keyed {got}, but the total over the asked kind's intercept is {want}"
        return "the total over the asked kind's intercept"
    xi, yi = intercepts_from_chart(item.figure)
    if "Which equation could represent" in st:
        hits = []
        for r in _rows(item):
            try:
                s_, i_ = as_line(r)
            except Unreadable:
                hits.append(False)
                continue
            hits.append(i_ == yi and s_ != 0 and -i_ / s_ == xi)
        return one_hit(item, hits, "the line the chart draws")
    if "What is the value of s?" in st:
        xdef, ydef = _xy_defs(st)
        each = re.findall(rf"The [a-z ]+? (?:of|for) each (.+?) is \$?{N}", st)
        if len(each) != 2:
            raise Unreadable("the two unit values are not both printed")
        rate = {_side_of(n_, xdef, ydef): num(v) for n_, v in each}
        if set(rate) != {"x", "y"}:
            raise Unreadable("both unit values name the same kind")
        assert rate["x"] * xi == rate["y"] * yi, "the two ends of the drawn line give different totals"
        want = rate["x"] * xi
    else:
        nums = _numbers(st)
        if len(nums) != 2:
            raise Unreadable(f"{len(nums)} numbers in the stem, not a total and a count")
        total, bought = nums
        g = re.search(r"According to the graph, if (.+?) was [\d,]+, what was (.+?)\?$", st)
        if not g:
            raise Unreadable("an unfamiliar question")
        xdef, ydef = _xy_defs(st)
        if {g.group(1), g.group(2)} != {xdef, ydef}:
            raise Unreadable("the question does not name the two defined quantities")
        on, off = (xi, yi) if g.group(1) == xdef else (yi, xi)
        want = (total - total / on * bought) / (total / off)
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "what the chart's two intercepts give")


def check_coef_alt1(item):
    st = item.stem
    m = re.search(r"The equation (.+?) represents this situation, where x is (.+?) and y is (.+?)\. ", st)
    if not m:
        raise Unreadable("no equation with its two definitions")
    coef, _ = row(m.group(1))
    xdef, ydef = m.group(2), m.group(3)
    if item.fmt == "spr":
        q_ = re.search(r"how much greater is the [a-z ]+?, in [a-z ]+?, (?:of|for) each (.+?) than the [a-z ]+? (?:of|for) "
                       r"each (.+?)\?$", st)
        if not q_:
            raise Unreadable("an unfamiliar grid-in question")
        big, small = _side_of(q_.group(1), xdef, ydef), _side_of(q_.group(2), xdef, ydef)
        assert big != small, "both items in the question are the same variable"
        want = coef[big] - coef[small]
        got = num(str(item.answer))
        assert got == want, f"keyed {got}, but the two printed coefficients differ by {want}"
        assert want > 0, "the item asked to be greater is not"
        return "the difference of the two printed coefficients"
    if "which of the following represents the" in st:
        asked = re.search(r".*(?:of|for) each ([^?]+)\?$", st).group(1)
        want = coef[_side_of(asked, xdef, ydef)]
        hits = []
        for c in item.choices:
            try:
                hits.append(num(c) == want)
            except Exception:
                hits.append(False)
        return one_hit(item, hits, "the asked item's coefficient, alone")
    n_ = re.search(rf"interpretation of the number {N} in this context", st)
    if not n_:
        raise Unreadable("an unfamiliar question")
    val = num(n_.group(1))
    owners = [v for v, c in coef.items() if c == val]
    if len(owners) != 1:
        raise Unreadable(f"{val} is the coefficient of {len(owners)} variables")
    hits = []
    for c in item.choices:
        low = c.lower().rstrip(".")
        if low in (xdef.lower(), ydef.lower()):
            hits.append(False)                       # a count, not the value of one item
            continue
        e = re.search(r"(?:of|for) each (.+)$", c)
        hits.append(bool(e) and _side_of(e.group(1), xdef, ydef) == owners[0])
    return one_hit(item, hits, "the value of one of the items the number multiplies")


def check_model_rates_alt2(item):
    st = item.stem
    m = re.search(r"where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is (.+?)\?$", st)
    if not m:
        raise Unreadable("no letter definitions")
    u, udef, v, vdef = m.groups()
    each = re.findall(rf"The [a-z ]+? (?:of|for) each (.+?) is \$?{N}", st)
    if len(each) != 2:
        raise Unreadable("the two unit values are not both printed")
    val = {}
    for n_, x_ in each:
        val[u if _side_of(n_, udef, vdef) == "x" else v] = num(x_)
    if len(val) != 2:
        raise Unreadable("both unit values name the same quantity")
    nums = _numbers(st)
    if len(nums) != 3:
        raise Unreadable(f"{len(nums)} numbers in the stem, not two values and a total")
    want = (val, nums[-1])
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "each value on its own count, adding to the total")


def check_unit_mass_alt2(item):
    st = item.stem
    nums = _numbers(st)
    if len(nums) != 1:
        raise Unreadable(f"{len(nums)} numbers in the stem, not one total")
    total = float(nums[0])
    xdef, ydef = _xy_defs(st)
    asked = re.search(r"closest to the [a-z ]+?, in [a-z ]+?, (?:of|for) each ([^?]+)\?$", st).group(1)
    on_x = _side_of(asked, xdef, ydef) == "x"
    xi, yi = _chart_ends(item.figure)
    est = total / round(xi if on_x else yi)
    vals = [float(num(c)) for c in item.choices]
    gaps = [abs(v - est) for v in vals]
    best = min(gaps)
    hits = [g == best and sorted(gaps)[1] > 3 * best + 1e-9 for g in gaps]
    return one_hit(item, hits, "closest to the total over the intercept read")


def _counted(xdef):
    """The noun x counts or measures in: 'the number of hours the car is parked' -> 'hours', 'the weight, in
    kilograms, of the shipment' -> 'kilograms'."""
    m = re.search(r"\bnumber of ([a-z\-]+)", xdef) or re.search(r"\bin ([a-z\-]+)", xdef)
    if not m:
        raise Unreadable(f"no counted noun in {xdef!r}")
    return m.group(1)


_PER = re.compile(r"\b(?:per|each|every)((?:\s+[a-z\-]+){1,3})", re.I)


def _quantities(setup):
    """Each printed quantity in the setup, as (value, unit word, sentence). A number joined to a word by a hyphen
    ('a 2,000-piece puzzle') describes a thing and is not a quantity; the unit word is '$' for money, otherwise
    the word after the number ('40 inches')."""
    out = []
    for i, cl in enumerate(re.split(r"(?<=\.)\s+|\s+(?:plus|and)\s+", setup)):
        for m in re.finditer(r"(\$?)" + N + r"(-?)((?:\s+[a-z\-]+){0,3})", cl):
            if m.group(3):
                continue
            unit = {"$"} if m.group(1) else set(m.group(4).split())
            if unit:                                  # a bare number ('at age 3') is not an amount
                out.append((num(m.group(2)), unit, cl))
    return out


def _rate_and_fixed(setup, noun):
    """The rate is the quantity whose sentence says 'per', 'each' or 'every' one of x's units ('per hour', 'for
    each night', 'each hardcover book ... weighs'); failing that, the one quantity whose sentence says per, each
    or every at all. The fixed amount is the other quantity printed in the rate's own unit."""
    qs = _quantities(setup)

    def marked(cl, strict):
        for words in _PER.findall(cl):
            ws = words.lower().split()
            if not strict or any(_alike(w, noun) for w in ws):
                return True
        return False
    rate = None
    for strict in (True, False):
        hits = [q_ for q_ in qs if marked(q_[2], strict)]
        if len(hits) == 1:
            rate = hits[0]
            break
        if len(hits) > 1:
            raise Unreadable(f"{len(hits)} quantities read as an amount per unit")
    if rate is None:
        raise Unreadable("no quantity reads as an amount per unit")
    same = [q_ for q_ in qs if q_ is not rate and any(_alike(u, w) for u in q_[1] for w in rate[1])]
    if len(same) != 1:
        raise Unreadable(f"{len(same)} quantities in the rate's unit, not one fixed amount")
    return rate[0], same[0][0]


def check_rate_fixed_alt2(item):
    st = item.stem
    m = re.search(r"^(.*) Which equation represents this situation, where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is "
                  r"(.+?)\?$", st)
    if not m:
        raise Unreadable("no letter definitions")
    setup, X, xdef, Y, ydef = m.groups()
    rate, fixed = _rate_and_fixed(setup, _counted(xdef))
    hits = [_slope_int(r, Y, X) == (rate, fixed) for r in _rows(item)]
    return one_hit(item, hits, "the rate times the count plus the fixed amount")


def check_mixture_alt2(item):
    st = item.stem
    m = re.search(rf"^(.*?) The (.+?) is {N}% (.+?) by (volume|weight)\. How many ([a-z ]+?) of (.+?) that is {N}% "
                  rf"(.+?) by (?:volume|weight) must be added to the (.+?) to make (.+?) that is {N}% ", st)
    if not m:
        raise Unreadable("an unfamiliar mixture question")
    setup = m.group(1)
    p2, p1, pm = num(m.group(3)), num(m.group(8)), num(m.group(12))
    parts = _numbers(setup)
    if len(parts) != 2:
        raise Unreadable(f"{len(parts)} amounts in the setup, not two")
    # the stated strength must be one of the two amounts' share of the batch the setup describes
    v = sum(parts)
    assert any(100 * part / v == p2 for part in parts), f"the stated strength {p2}% is neither amount's share of {v}"
    want = v * (pm - p2) / (p1 - pm)
    got = num(str(item.answer))
    assert got == want, f"keyed {got}, but the strengths balance at {want}"
    return "the strengths balance at the keyed amount"


def check_percent_alt2(item):
    st = item.stem
    nums = _numbers(st)
    if len(nums) != 4 or not re.search(r"mixes x .+? with y .+? to make", st):
        raise Unreadable("an unfamiliar blending situation")
    pa, pb, v, pm = nums
    want = ({"x": pa / 100, "y": pb / 100}, pm / 100 * v)
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "models the printed situation")


def check_budget_alt2(item):
    """The parent's reading of the drawn line, with totals and coefficients that may carry a thousands comma."""
    xi, yi = intercepts_from_chart(item.figure)
    want = ({"x": yi, "y": xi}, xi * yi)
    hits = [r is not None and same_line(want, r) for r in _rows(item)]
    return one_hit(item, hits, "the line the chart draws")


CHECKS.update({
    "le2.graph_combinations_alt1": check_combo_alt1,
    "le2.graph_budget_equation_alt2": check_budget_alt2,
    "le2.interpret_coefficient_alt1": check_coef_alt1,
    "le2.model_rates_alt2": check_model_rates_alt2,
    "le2.graph_unit_mass_alt2": check_unit_mass_alt2,
    "le2.rate_plus_fixed_alt2": check_rate_fixed_alt2,
    "le2.model_percent_alt2": check_percent_alt2,
})


# ---- task 3 wave 2 scenario siblings (families/scenario_t1b.py)

def _letter_defs(st, tail=r"\."):
    m = re.search(r"where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is (.+?)" + tail, st)
    if not m:
        raise Unreadable("no letter definitions")
    return m.groups()


def check_excess_alt3(item):
    st = item.stem
    m = re.search(rf"The equation (.+?) represents this situation, where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is "
                  rf"(.+?)\. What is the best interpretation of {N} in this context\?$", st)
    if not m:
        raise Unreadable("an unfamiliar question")
    eq, X, xdef, Y, ydef, asked = m.groups()
    coef, const = row(eq)
    if set(coef) != {X, Y} or coef[Y] == 0:
        raise Unreadable("the equation is not in the two defined letters")
    k = const / coef[Y]                       # the value of Y when X = 0
    assert k == num(asked), f"the number asked about, {asked}, is not the value of {Y} when {X} = 0 ({k})"
    ylead = ydef.lower().rstrip(",")
    hits = [c.lower().startswith(ylead) and c.endswith(f"when {X} is zero") for c in item.choices]
    return one_hit(item, hits, f"the value of {Y} when {X} is zero")


def check_const_alt2(item):
    st = item.stem
    m = re.search(r"The equation (.+?) represents this situation, where x is (.+?) and y is (.+?)\. Which is the "
                  r"best interpretation of ([\d.,]+)([xy]) in this context\?$", st)
    if not m:
        raise Unreadable("an unfamiliar question")
    eq, xdef, ydef, c_, var = m.groups()
    coef, _ = row(eq)
    assert coef[var] == num(c_), f"{c_}{var} is not a term of the printed equation"
    hits = []
    for c in item.choices:
        if c.lower() in (xdef.lower(), ydef.lower()):
            hits.append(False)                         # a count, not an amount
            continue
        a = re.search(r"of all the (.+)$", c)
        hits.append(bool(a) and _side_of(a.group(1), xdef, ydef) == var)
    return one_hit(item, hits, "the amount the asked term's items come to together")


def check_substitute_alt2(item):
    st = item.stem
    m = re.search(r"The equation (.+?) represents this situation, where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is "
                  rf"(.+?)\. If (.+?) was {N}, what was (.+?)\?$", st)
    if not m:
        raise Unreadable("an unfamiliar question")
    eq, u, udef, v, vdef, gdef, g, hdef = m.groups()
    coef, const = row(eq)
    if {gdef, hdef} != {udef, vdef}:
        raise Unreadable("the question does not name the two defined quantities")
    gl, hl = (u, v) if gdef == udef else (v, u)
    want = (const - coef[gl] * num(g)) / coef[hl]
    assert want > 0 and want.denominator == 1, f"the asked count comes to {want}"
    if item.fmt == "spr":
        got = num(str(item.answer))
        assert got == want, f"keyed {got}, but the equation gives {want}"
        return "the equation solved for the asked count"
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the equation solved for the asked count")


def check_point_alt2(item):
    st = item.stem
    if "best interpretation of the point" in st:
        px, py = (num(v) for v in re.search(rf"the point \({N}, {N}\)", st).groups())
        per = num(re.search(rf"perimeter of {N} ", st).group(1))
        assert 2 * (px + py) == per, "the point is not on the perimeter line"
        assert re.search(r"length x, in [a-z ]+, and width y", st), "the stem does not put the length on x"
        hits = []
        for c in item.choices:
            o = re.fullmatch(rf"The length is {N} [a-z]+, and the width is {N} [a-z]+\.", c)
            hits.append(bool(o) and (num(o.group(1)), num(o.group(2))) == (px, py))
        return one_hit(item, hits, "the length and the width read off directly")
    xdef, ydef = re.search(r"where x is (.+?) and y is (.+?)\. What is", st).groups()
    px, py = (num(v) for v in re.search(rf"\(x, y\) = \({N}, {N}\)", st).groups())
    eq = re.search(r"The equation (.+?) represents this situation", st).group(1)
    coef, const = row(eq)
    assert coef["x"] * px + coef["y"] * py == const, "the pair does not satisfy the equation"
    hits = []
    for c in item.choices:
        o = re.fullmatch(rf"If (.+?) was {N}, then (.+?) was {N}\.", c)
        hits.append(bool(o) and o.group(1) == xdef and num(o.group(2)) == px and o.group(3) == ydef
                    and num(o.group(4)) == py)
    return one_hit(item, hits, "x first, then the y that goes with it")


def check_gap_alt4(item):
    st = item.stem
    m = re.search(r"The equation (.+?) represents this situation, where ([a-zA-Z]) is (.+?) and ([a-zA-Z]) is "
                  r"(.+?)\. How many more [a-z ]+ is the [a-z ]+? (?:of|for) each (.+?) than the [a-z ]+? (?:of|for) each (.+?)\?$",
                  st)
    if not m:
        raise Unreadable("an unfamiliar question")
    eq, u, udef, v, vdef, big, small = m.groups()
    coef, _ = row(eq)
    sb = u if _side_of(big, udef, vdef) == "x" else v
    ss = u if _side_of(small, udef, vdef) == "x" else v
    assert sb != ss, "both items in the question are the same variable"
    want = coef[sb] - coef[ss]
    assert want > 0, "the item asked to be worth more is not"
    hits = []
    for c in item.choices:
        try:
            hits.append(num(c) == want)
        except Exception:
            hits.append(False)
    return one_hit(item, hits, "the difference of the two printed coefficients")


CHECKS.update({
    "le2.graph_unit_mass_alt3": check_unit_mass_alt,       # le2.graph_unit_mass_alt1's stems, its reader
    "le2.interpret_excess_alt3": check_excess_alt3,
    "le2.interpret_constant_alt1_alt2": check_const_alt2,
    "le2.substitute_alt2": check_substitute_alt2,
    "le2.interpret_point_alt2": check_point_alt2,
    "le2.coef_gap_mcq_alt4": check_gap_alt4,
})


SPR_CHECKS = {
    "le2.coefficient_gridin_alt2": check_coef_gridin_alt2,
    # task 3 group T1: the grid-in frames of two mixed templates, and a grid-in template (the readers above also
    # take the MCQ draws of their template, so the whole template is read here)
    "le2.graph_combinations_alt1": check_combo_alt1,
    "le2.interpret_coefficient_alt1": check_coef_alt1,
    "le2.mixture_solve_alt2": check_mixture_alt2,
    "le2.substitute_alt2": check_substitute_alt2,
}


# the asks inside those templates that answer with a bare number: `audit` already
# re-derives the key, and four distinct numbers cannot hold two right answers
SKIP = ("[grid-in]",)


# ---- task 3 wave 3 scenario siblings (families/scenario_w3.py)
#
# As for T1: the numbers the page prints, the letters it defines, and which defined quantity a phrase names (by the
# words they share); never the case's own words.

def check_table_std_w3(item) -> str:
    """le2.table_context_standard_alt2: the letters come from the table's own headings (either case); the option
    must hold at every printed row."""
    letters = []
    for h in item.table[0]:
        m = re.search(r", ([A-Za-z])\b", h)
        if m is None:
            raise Unreadable(f"no letter in the heading {h!r}")
        letters.append(m.group(1))
    first, second = letters
    for L in (first, second):
        if not re.search(rf", {L}[,.]", item.stem):
            raise Unreadable(f"the stem never defines {L}")
    rows = [(num(a), num(b)) for a, b in item.table[1:]]
    hits = []
    for c in item.choices:
        try:
            r = row(c)
        except Unreadable:
            hits.append(False)
            continue
        hits.append(set(r[0]) <= {first, second} and all(satisfies(r, {first: a, second: b}) for a, b in rows))
    return one_hit(item, hits, "holds at every printed row")


W3_EACH = [re.compile(rf"The [a-z' -]+? (?:of|for) each (.+?) is \$?{N}(?: [a-z ]+)?\."),
           re.compile(rf"Each (.+?) is worth {N} points?\."),
           re.compile(rf"Each (.+?) contains {N} calories?\.")]


def _w3_values(st):
    """[(item phrase, value), ...] for the two 'each' sentences."""
    out = []
    for pat in W3_EACH:
        out += [(m.group(1), num(m.group(2))) for m in pat.finditer(st)]
    if len(out) != 2:
        raise Unreadable(f"{len(out)} unit values printed, not two")
    return out


def _w3_rest(st, used):
    """The one number left on the page once the unit values (and the stated count) are taken out: the total."""
    nums = _numbers(st)
    for v in used:
        if v not in nums:
            raise Unreadable(f"{v} is not printed")
        nums.remove(v)
    if len(nums) != 1:
        raise Unreadable(f"expected one total, read {nums}")
    return nums[0]


def check_context_w3(item) -> str:
    """le2.context_substitute_alt2 (both formats): the count asked for, worked out from the printed unit values,
    total and stated count; the asked and the stated definitions say which value belongs to which."""
    st = item.stem
    q_ = re.search(rf"If (.+?) (?:was|is) {N}, what (?:was|is) (.+?)\?$", st)
    if not q_:
        raise Unreadable("no 'If ... was n, what was ...?' question")
    kdef, g, adef = q_.group(1), num(q_.group(2)), q_.group(3)
    vals = _w3_values(st)
    own = {}
    for phrase, v in vals:
        own[_side_of(phrase, adef, kdef)] = v
    if len(own) != 2:
        raise Unreadable("both unit values name the same quantity")
    total = _w3_rest(st, [v for _, v in vals] + [g])
    want = (total - own["y"] * g) / own["x"]
    assert want.denominator == 1 and want > 0, f"the page gives {want} for a count"
    if item.fmt == "spr":
        assert num(str(item.answer)) == want, f"keyed {item.answer}, but the page gives {want}"
        return "the count the page gives"
    return one_hit(item, [num(c) == want for c in item.choices], "the count the page gives")


def check_model_w3(item) -> str:
    """le2.model_standard_alt1: each unit value on its own count, adding to the printed total."""
    st = item.stem
    m = (re.search(r"where ([a-zA-Z]) represents (.+?) and ([a-zA-Z]) represents (.+?)\?$", st)
         or re.search(r"If ([a-zA-Z]) represents (.+?) and ([a-zA-Z]) represents (.+?), which of the following", st))
    if not m:
        raise Unreadable("no letter definitions")
    u, udef, v, vdef = m.groups()
    vals = _w3_values(st)
    coef = {}
    for phrase, x in vals:
        coef[u if _side_of(phrase, udef, vdef) == "x" else v] = x
    if len(coef) != 2:
        raise Unreadable("both unit values name the same quantity")
    total = _w3_rest(st, [x for _, x in vals])
    hits = [r is not None and same_line((coef, total), r) for r in _rows(item)]
    return one_hit(item, hits, "each value on its own count, adding to the total")


CHECKS.update({
    "le2.table_context_standard_alt2": check_table_std_w3,
    "le2.model_standard_alt1": check_model_w3,
})
SPR_CHECKS.update({
    # both formats: the reader takes the MCQ draws too
    "le2.context_substitute_alt2": check_context_w3,
})


def _w3_faults() -> list:
    """(task 3 wave 3) one fault per scenario sibling of families/scenario_w3.py."""
    out = []
    item = generate("le2.table_context_standard_alt2", 0)
    out.append(("the key under the wrong letter in the scenario table equation",
                _broken(item, answer="ABCD"[("ABCD".index(item.answer) + 1) % 4]), check_table_std_w3))
    item = generate("le2.context_substitute_alt2", next(n for n in range(200) if generate(
        "le2.context_substitute_alt2", n).fmt == "mcq"))
    g = Q(item.params["given"][0], item.params["given"][1])
    out.append(("a scenario count stem that states one more of the other kind", _broken(
        item, stem=re.sub(rf"(was|is) {g}, what (was|is)", rf"\g<1> {g + 1}, what \g<2>", item.stem)),
        check_context_w3))
    item = generate("le2.model_standard_alt1", 0)
    ki = "ABCD".index(item.answer)
    coef, const = row(item.choices[ki].replace(MINUS, "-"))
    a_, b_ = sorted(coef)
    doubled = f"{2 * coef[a_]}{a_} + {2 * coef[b_]}{b_} = {2 * const}"
    out.append(("the scenario per-unit equation written twice", _broken(
        item, choices=[doubled if i == (ki + 1) % 4 else c for i, c in enumerate(item.choices)]), check_model_w3))
    return out


# ------------------------------------------------- proving it can fail

def _broken(item, **changes):
    """A copy of a finished item with something wrong done to it."""
    import copy
    bad = copy.deepcopy(item)
    for k, v in changes.items():
        setattr(bad, k, v)
    return bad


def selftest() -> int:
    """A check nobody has seen fail is worth nothing.

    Three faults, one of each kind the assertions are for: a second correct
    answer, the same line printed twice, and the right answer under the wrong
    letter.
    """
    cases = []

    # 1. a second correct answer: the equation is symmetric in x and y, so the
    #    option that swaps the columns satisfies it too
    item = generate("le2.which_table", 0)
    cases.append(("a second correct answer", _broken(
        item, stem="2x + 2y = -68\n" + item.stem.split("\n", 1)[1],
        choices=["(2, -36), (4, -38), (6, -40)", "(-36, 2), (-38, 4), (-40, 6)",
                 "(2, -74), (6, -40), (10, -6)", "(2, -148), (6, -444), (10, -740)"],
        answer="A"), check_which_table))

    # 2. the same line written twice: a distractor that is the key doubled
    item = generate("le2.model_standard", 0)
    keyed = item.choices[keyed_index := "ABCD".index(item.answer)]
    coef, const = row(keyed)
    doubled = " + ".join(f"{2 * c}{v}" for v, c in sorted(coef.items())) + \
              f" = {2 * const}"
    swapped = list(item.choices)
    swapped[(keyed_index + 1) % 4] = doubled
    cases.append(("the same line written twice",
                  _broken(item, choices=swapped), check_model))

    # 3. the right answer under the wrong letter
    item = generate("le2.line_equation", 0)
    other = "ABCD"[("ABCD".index(item.answer) + 2) % 4]
    cases.append(("the key under the wrong letter",
                  _broken(item, answer=other), check_line_equation))

    # 4. (wave m1) a second correct answer in a sibling: the swapped-order
    #    sentence rewritten to name the printed pair in order
    item = generate("le2.interpret_point_alt1", 3)
    keyed_text = item.choices["ABCD".index(item.answer)]
    twice = [keyed_text if i == ("ABCD".index(item.answer) + 1) % 4 else c
             for i, c in enumerate(item.choices)]
    cases.append(("a second correct sentence in a sibling",
                  _broken(item, choices=twice), check_point_meaning_alt))

    # 5. (wave m1) the key under the wrong letter in the materials sibling
    item = generate("le2.material_table_alt1", 1)
    other = "ABCD"[("ABCD".index(item.answer) + 1) % 4]
    cases.append(("the key under the wrong letter in a sibling",
                  _broken(item, answer=other), check_material_alt))

    # 6. (wave m1 C2) the same line written twice in the budget-graph kind: the
    #    key doubled replaces a distractor
    item = generate("le2.graph_budget_equation", 0)
    ki = "ABCD".index(item.answer)
    coef, const = row(item.choices[ki])
    doubled = f"{2 * coef['x']}x + {2 * coef['y']}y = {2 * const}"
    twice = [doubled if i == (ki + 1) % 4 else c for i, c in enumerate(item.choices)]
    cases.append(("the same budget line written twice",
                  _broken(item, choices=twice), check_graph_budget))

    # 7. (wave m1 C2) the key under the wrong letter in the s-table kind
    item = generate("le2.table_symbolic_equation", 0)
    other = "ABCD"[("ABCD".index(item.answer) + 3) % 4]
    cases.append(("the key under the wrong letter in the s-table kind",
                  _broken(item, answer=other), check_table_sym_eq))

    # 8. (wave m2) the key under the wrong letter in the perpendicular-through-a-point
    #    hard kind
    item = generate("le2.parallel_perpendicular_hard1", 0)
    other = "ABCD"[("ABCD".index(item.answer) + 1) % 4]
    cases.append(("the key under the wrong letter in the hard perpendicular kind",
                  _broken(item, answer=other), check_pp_hard1))

    # 9. (wave m2) a second correct mixture equation: the key with every decimal
    #    written as a whole percentage is the same line
    item = generate("le2.model_percent_med1", 0)
    ki = "ABCD".index(item.answer)
    km = re.search(r"([\d.]+)\(x \+ y\)", item.choices[ki]).group(1)
    whole = (f"{int(Q(item.choices[ki].split('x')[0]) * 100)}x + "
             f"{int(Q(item.choices[ki].split('+ ')[1].split('y')[0]) * 100)}y = "
             f"{int(Q(km) * 100)}(x + y)")
    twice = [whole if i == (ki + 2) % 4 else c for i, c in enumerate(item.choices)]
    cases.append(("the same mixture equation written twice",
                  _broken(item, choices=twice), check_percent_med1))

    # 10. (wave m2) the translated line's x-intercept printed twice
    item = generate("le2.translate_intercept", 0)
    ki = "ABCD".index(item.answer)
    twice = [item.choices[ki] if i == (ki + 3) % 4 else c
             for i, c in enumerate(item.choices)]
    cases.append(("the translated intercept printed twice",
                  _broken(item, choices=twice), check_translate))

    # 11. (wave m2) a second true statement about a graph from its constants: the
    #     keyed statement printed twice
    item = generate("le2.constants_to_graph", 0)
    ki = "ABCD".index(item.answer)
    twice = [item.choices[ki] if i == (ki + 1) % 4 else c
             for i, c in enumerate(item.choices)]
    cases.append(("a second true statement about the graph",
                  _broken(item, choices=twice), check_constants_to_graph))

    # 12. (wave m2) the key under the wrong letter in the drawn-signs kind
    item = generate("le2.graph_constant_signs", 0)
    other = "ABCD"[("ABCD".index(item.answer) + 2) % 4]
    cases.append(("the key under the wrong letter in the drawn-signs kind",
                  _broken(item, answer=other), check_graph_constant_signs))

    # 13. (task 3) a scenario grid-in keyed with the other item's price
    item = generate("le2.coefficient_gridin_alt2", 0)
    other = Q(item.params["a"][0], item.params["a"][1]) if item.params["which"] == "y" else \
        Q(item.params["b"][0], item.params["b"][1])
    cases.append(("a scenario grid-in keyed with the other price",
                  _broken(item, answer=str(float(other)).rstrip("0").rstrip(".")), check_coef_gridin_alt2))

    # 14. (task 5) the key under the wrong letter in the corrected drawn-intercept
    #     sibling, read off the figure
    seed = next(n for n in range(50)
                if generate("le2.intercepts_alt1", n).params["mode"] == "graph_point")
    item = generate("le2.intercepts_alt1", seed)
    other = "ABCD"[("ABCD".index(item.answer) + 1) % 4]
    cases.append(("the key under the wrong letter in the drawn-intercept sibling",
                  _broken(item, answer=other), check_intercepts))

    # 15. (task 5) a second leftover sentence in the even-length excess sibling
    item = generate("le2.interpret_excess_alt2", 0)
    ki = "ABCD".index(item.answer)
    twice = [item.choices[ki] if i == (ki + 1) % 4 else c
             for i, c in enumerate(item.choices)]
    cases.append(("a second leftover sentence in the excess sibling",
                  _broken(item, choices=twice), check_excess))

    # 16 to 23. (task 3 group T1) one fault per scenario sibling of families/scenario_t1.py
    def _first(name, test):
        return generate(name, next(n for n in range(200) if test(generate(name, n))))

    def _wrong_letter(item, k=1):
        return _broken(item, answer="ABCD"[("ABCD".index(item.answer) + k) % 4])

    item = _first("le2.graph_combinations_alt1", lambda it: it.fmt == "spr")
    other = Q(item.params["c"][0], item.params["c"][1]) / item.params["yi"]
    cases.append(("a scenario points grid-in keyed with the other kind's value",
                  _broken(item, answer=str(float(other)).rstrip("0").rstrip(".")), check_combo_alt1))
    item = generate("le2.graph_budget_equation_alt2", 0)
    ki = "ABCD".index(item.answer)
    coef, const = row(item.choices[ki])
    doubled = f"{2 * coef['x']}x + {2 * coef['y']}y = {2 * const}"
    cases.append(("the scenario budget line written twice", _broken(
        item, choices=[doubled if i == (ki + 1) % 4 else c for i, c in enumerate(item.choices)]),
        check_budget_alt2))
    item = _first("le2.interpret_coefficient_alt1", lambda it: "interpretation of the number" in it.stem)
    cases.append(("the key under the wrong letter in the scenario coefficient meaning",
                  _wrong_letter(item), check_coef_alt1))
    item = generate("le2.model_rates_alt2", 0)
    cases.append(("the key under the wrong letter in the scenario rates equation",
                  _wrong_letter(item, 2), check_model_rates_alt2))
    item = generate("le2.graph_unit_mass_alt2", 0)
    cases.append(("the key under the wrong letter in the scenario unit-value graph",
                  _wrong_letter(item, 3), check_unit_mass_alt2))
    item = generate("le2.rate_plus_fixed_alt2", 0)
    cases.append(("the key under the wrong letter in the scenario rate-plus-fixed equation",
                  _wrong_letter(item), check_rate_fixed_alt2))
    item = generate("le2.mixture_solve_alt2", 0)
    p2 = item.params["p2"]
    cases.append(("a scenario batch whose stated strength is not its amounts' share", _broken(
        item, stem=item.stem.replace(f" is {p2}% ", f" is {p2 + 1}% ", 1)), check_mixture_alt2))
    item = generate("le2.model_percent_alt2", 0)
    cases.append(("the key under the wrong letter in the scenario blend equation",
                  _wrong_letter(item, 2), check_percent_alt2))

    # 24 to 28. (task 3 wave 2) one fault per scenario sibling of families/scenario_t1b.py
    item = generate("le2.interpret_excess_alt3", 0)
    cases.append(("the key under the wrong letter in the scenario constant reading",
                  _wrong_letter(item, 1), check_excess_alt3))
    item = generate("le2.interpret_constant_alt1_alt2", 0)
    ki = "ABCD".index(item.answer)
    cases.append(("a second right term reading in the scenario sibling", _broken(
        item, choices=[item.choices[ki] if i == (ki + 2) % 4 else c for i, c in enumerate(item.choices)]),
        check_const_alt2))
    item = _first("le2.substitute_alt2", lambda it: it.fmt == "spr")
    cases.append(("a scenario substitution grid-in keyed with the stated count", _broken(
        item, answer=str(Q(item.params["given"][0], item.params["given"][1]))), check_substitute_alt2))
    item = _first("le2.interpret_point_alt2", lambda it: it.params["mode"] == "graph")
    cases.append(("the key under the wrong letter in the scenario point on a perimeter line",
                  _wrong_letter(item, 3), check_point_alt2))
    item = generate("le2.coef_gap_mcq_alt4", 0)
    cases.append(("the key under the wrong letter in the scenario gap",
                  _wrong_letter(item, 2), check_gap_alt4))

    # 29. (task 3 T1 review) the key under the wrong letter in the corrected unit-weight sibling
    item = generate("le2.graph_unit_mass_alt3", 0)
    cases.append(("the key under the wrong letter in the corrected unit-weight sibling",
                  _wrong_letter(item, 1), check_unit_mass_alt))

    cases += _w3_faults()

    worst = 0
    for what, bad, checker in cases:
        try:
            checker(AsRead(bad))
        except AssertionError as exc:
            print(f"  ok   caught {what}: {exc}")
            continue
        except Unreadable as exc:
            print(f" FAIL  {what} was not read at all: {exc}")
            worst = 1
            continue
        print(f" FAIL  {what} was not caught")
        worst = 1
    return worst


# ------------------------------------------------------------------ driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=400,
                    help="seeds to try per template (default 400)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--selftest", action="store_true",
                    help="inject three faulty option sets and check each is caught")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    names = [n for n in (args.template or list(CHECKS)) if n in CHECKS]

    worst, total = 0, 0
    for name in names:
        checker = CHECKS[name]
        made, bad, skipped, what = 0, 0, 0, ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if item.fmt != "mcq":
                continue
            made += 1
            try:
                what = checker(AsRead(item)) or what
            except Unreadable as exc:
                skipped += 1
                if skipped == 1:
                    print(f"\n{name} seed {seed}: unreadable -- {exc}")
                    print(item.pretty())
            except AssertionError as exc:
                bad += 1
                if bad == 1:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        total += made
        mark = "  ok  " if not (bad or skipped) else " FAIL "
        tail = f", {skipped} unreadable" if skipped else ""
        print(f"{mark} {name:<28} {made:>5,} items, {bad} defects{tail}   ({what})")
        worst |= 1 if (bad or skipped) else 0
    for name, checker in SPR_CHECKS.items():
        if args.template and name not in args.template:
            continue
        made = bad = 0
        what = ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            made += 1
            try:
                what = checker(AsRead(item)) or what
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1:
                    print(f"\n{name} seed {seed}: {exc}")
        total += made
        print(f"{'  ok  ' if not bad else ' FAIL '} {name:<28} {made:>5,} items, {bad} defects   ({what})")
        worst |= 1 if bad else 0
    print(f"\n{total:,} items read back")
    return worst


if __name__ == "__main__":
    sys.exit(main())
