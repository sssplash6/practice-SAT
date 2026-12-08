"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, because nothing in the engine reads a wrong
option as mathematics: `assemble_text` shuffles four strings and `text_item`
deduplicates them by the signature it was handed, `audit` re-derives the key
and compares, `structure` counts surface forms and `prose` looks for
placeholders. An item with two right answers satisfies every one of them.

This topic is the worst-exposed in the set, three ways. Most of its options
are EQUATIONS, and two exponentials can be the same model written differently
-- `600(0.85)^t` and `600(17/20)^t`, `1,800(1.02)^(q/4)` and
`1,800(1.02^(1/4))^q` -- so an option set has to be decided by solving each
option rather than by comparing its text with the key's. Several templates
print SENTENCES, where a distractor can be a true statement about the model
and still not answer the question. And eight templates hang the question on a
DRAWN CURVE, which is only checked if something reads the picture -- both what
it says and how finely it can be read, since two options nearer together than
the gridlines can separate are two answers whichever one is keyed.

So this script parses the printed stem, the printed table, the printed options
and the SVG's own pixel geometry, decides every option from that alone, and
asserts that exactly one option has the property the stem asks for and that it
is the keyed one. It imports no template, no renderer and no solver from this
topic: `generate` obtains the finished item and `expr.parse` reads printed
mathematics back, and that is all.

    PYTHONPATH=. python3 satbank/topics/nonlinear_functions/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 800 --template nlfunc.exp_model
    PYTHONPATH=. python3 .../option_check.py --selftest

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import copy
import math
import re
import sys
from fractions import Fraction as Q

from satbank.expr import ParseError, agree, parse
from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"


class Unreadable(Exception):
    """The printed text is not something this reader understands.

    Raised, never swallowed: an option this file cannot read is an option it
    cannot clear, and the run reports it rather than passing quietly.
    """


# --------------------------------------------------- printed text -> numbers

# the fraction alternative comes first: `-7/6` must not be read as `-7`
N = r"(?:−|-)?\d[\d,]*(?:\.\d+)?(?:/\d+)?"


def num(text) -> Q:
    """A printed number: 8, −11, 2,300, 9/7, 3.5, (3/4), $46.60, 10%."""
    t = (str(text).replace(MINUS, "-").replace(",", "").replace(" ", "")
         .strip().lstrip("$").rstrip("%").rstrip("."))
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1]
    if not t:
        raise Unreadable(repr(text))
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            return Q(a) / Q(b)
        return Q(t)
    except (ValueError, ZeroDivisionError, ArithmeticError):
        raise Unreadable(repr(text))


def stem_num(text: str, pattern: str, group: int = 1) -> Q:
    m = re.search(pattern, text)
    if m is None:
        raise Unreadable(f"{pattern!r} is not in the printed text")
    return num(m.group(group))


def numbers_in(text: str) -> list:
    """Every number literal a printed expression shows."""
    return [num(t) for t in re.findall(N, text)]


# ------------------------------------------------ printed text -> a function
#
# `expr.parse` is the engine's reader for printed mathematics and shares
# nothing with this topic's renderers, which is the point: a renderer that
# drops a minus sign has to be invisible to the renderer and visible here.

_SUPER = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5", "⁶": "6",
          "⁷": "7", "⁸": "8", "⁹": "9"}


def fn_of(text: str, var: str = "x"):
    """A printed expression as a callable of one variable.

    Superscripts are handed to `expr.parse` as it prints them; a trailing
    `^(...)` power and juxtaposed multiplication it already understands. A
    printed equation is split at its single equals sign and the right side is
    taken, which is what an option like `f(x) = 5(2^(−x))` means.
    """
    body = str(text).strip().rstrip(".")
    if body.count("=") == 1:
        body = body.split("=", 1)[1].strip()
    elif "=" in body:
        raise Unreadable(f"{text!r} has more than one equals sign")
    try:
        f = parse(body)
    except (ParseError, ValueError) as exc:
        raise Unreadable(f"{text!r}: {exc}")

    def run(v):
        return f(**{var: v})

    return run


def value_at(text: str, v, var: str = "x") -> float:
    try:
        return fn_of(text, var)(v)
    except (ParseError, ValueError, ZeroDivisionError, OverflowError) as exc:
        raise Unreadable(f"{text!r} at {var} = {v}: {exc}")


def defined_at(text: str, v, var: str = "x"):
    """The value, or None where the printed expression has no value there."""
    try:
        out = fn_of(text, var)(v)
    except Exception:                                           # noqa: BLE001
        return None
    return out if isinstance(out, (int, float)) and math.isfinite(out) else None


def near(a, b, rel: float = 1e-7) -> bool:
    a, b = float(a), float(b)
    return abs(a - b) <= rel * max(1.0, abs(a), abs(b))


def point_of(text: str) -> tuple:
    """A printed ordered pair back into two exact rationals."""
    t = str(text).strip()
    if not (t.startswith("(") and t.endswith(")")):
        raise Unreadable(f"{text!r} is not an ordered pair")
    parts = t[1:-1].split(",")
    if len(parts) != 2:
        raise Unreadable(f"{text!r} does not have two coordinates")
    return num(parts[0]), num(parts[1])


# --------------------------------------------------- printed SVG -> a curve

_GRID = re.compile(r'<line class="gr" x1="([-\d.]+)" y1="([-\d.]+)" '
                   r'x2="([-\d.]+)" y2="([-\d.]+)"/>')
_AXIS = re.compile(r'<line class="ax" x1="([-\d.]+)" y1="([-\d.]+)" '
                   r'x2="([-\d.]+)" y2="([-\d.]+)"/>')
_LABEL = re.compile(r'<text class="lb" x="([-\d.]+)" y="([-\d.]+)" '
                    r'text-anchor="(middle|end)">([^<]+)</text>')
_POLY = re.compile(r'<polyline class="ln" points="([^"]+)"/>')


class Figure:
    """A drawn curve, recovered from the picture's own pixel geometry.

    Nothing here consults a parameter of the item. The two axes fix where the
    zero of each scale sits; the printed tick labels fix how many units a
    pixel is worth; the gridlines fix how finely the picture can be read; and
    the polyline is the curve itself.
    """

    def __init__(self, svg: str):
        if not svg:
            raise Unreadable("the item carries no figure")
        self.svg = svg
        labels = _LABEL.findall(svg)
        grid = [tuple(float(v) for v in g) for g in _GRID.findall(svg)]
        xlines = sorted({g[0] for g in grid if g[0] == g[2]})
        ylines = sorted({g[1] for g in grid if g[1] == g[3]})
        xs = [(_snap(float(x), xlines), num(v))
              for x, y, anc, v in labels if anc == "middle"]
        ys = [(_snap(float(y), ylines), num(v))
              for x, y, anc, v in labels if anc == "end"]
        self.xmap = _affine(xs)
        self.ymap = _affine(ys)
        self.xgrid = _spacing(xlines)
        self.ygrid = _spacing(ylines)
        ax = [tuple(float(v) for v in a) for a in _AXIS.findall(svg)]
        self.axis_x = next((a[0] for a in ax if a[0] == a[2]), None)
        self.axis_y = next((a[1] for a in ax if a[1] == a[3]), None)
        self.runs = []
        for body in _POLY.findall(svg):
            pts = [tuple(float(v) for v in p.split(",")) for p in body.split()]
            self.runs.append(pts)
        if not self.runs:
            raise Unreadable("the figure draws no curve")

    # ---- pixel -> data

    def X(self, px: float) -> float:
        if self.xmap is None:
            raise Unreadable("the horizontal axis carries no readable scale")
        return self.xmap[0] + (px - self.xmap[1]) * self.xmap[2]

    def Y(self, py: float) -> float:
        if self.ymap is None:
            raise Unreadable("the vertical axis carries no readable scale")
        return self.ymap[0] + (py - self.ymap[1]) * self.ymap[2]

    def points(self) -> list:
        return [(self.X(px), self.Y(py)) for run in self.runs for px, py in run]

    def grid_y(self) -> float:
        """How many units apart the horizontal gridlines are drawn."""
        if self.ygrid is None or self.ymap is None:
            raise Unreadable("the picture has no readable horizontal gridlines")
        return abs(self.ygrid * self.ymap[2])

    def grid_x(self) -> float:
        if self.xgrid is None or self.xmap is None:
            raise Unreadable("the picture has no readable vertical gridlines")
        return abs(self.xgrid * self.xmap[2])

    def at_axis(self) -> float:
        """The drawn value where the curve crosses the vertical axis."""
        if self.axis_x is None:
            raise Unreadable("the picture draws no vertical axis")
        best = None
        for run in self.runs:
            for px, py in run:
                d = abs(px - self.axis_x)
                if best is None or d < best[0]:
                    best = (d, py)
        if best is None or best[0] > 4:
            raise Unreadable("the drawn curve does not reach the vertical axis")
        return self.Y(best[1])

    def at(self, x: float) -> float:
        """The drawn value at a data x, taken off the polyline."""
        pts = self.points()
        best = min(pts, key=lambda p: abs(p[0] - x))
        if abs(best[0] - x) > self.grid_x() / 2:
            raise Unreadable(f"the drawn curve does not reach x = {x}")
        return best[1]

    def peak(self) -> tuple:
        return max(self.points(), key=lambda p: p[1])


def _snap(pixel: float, lines) -> float:
    """A printed label sits beside its gridline; this is which one."""
    if not lines:
        return pixel
    return min(lines, key=lambda v: abs(v - pixel))


def _affine(pairs):
    """(value0, pixel0, units per pixel) from two or more printed tick labels."""
    if len(pairs) < 2:
        return None
    pairs = sorted(pairs)
    (p1, v1), (p2, v2) = pairs[0], pairs[-1]
    if p1 == p2:
        return None
    return (float(v1), p1, float(v2 - v1) / (p2 - p1))


def _spacing(values):
    vals = sorted(set(round(v, 2) for v in values))
    if len(vals) < 2:
        return None
    return min(b - a for a, b in zip(vals, vals[1:]))


# ------------------------------------------------------------ the assertion

def keyed(item) -> int:
    return "ABCD".index(item.answer)


def one_hit(item, hits: list, what: str, detail: str = "") -> str:
    """Exactly one option has the property, and it is the keyed one."""
    if len(hits) != 4:
        raise Unreadable(f"decided {len(hits)} of the four options")
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} of the four options are correct "
                             f"({what}){detail}")
    if not hits[keyed(item)]:
        raise AssertionError(f"the keyed option is not the correct one ({what})"
                             f"{detail}")
    return what


def all_distinct(item) -> None:
    vals = []
    for c in item.choices:
        try:
            vals.append(num(c))
        except Unreadable:
            return
    if len(set(vals)) != 4:
        raise AssertionError(f"two options print the same number: {item.choices}")


# ========================================================== the checks

def check_evaluate(item) -> str:
    """Exactly one option is the printed rule evaluated at the printed input."""
    m = re.search(r"([A-Za-z])\(x\) = (.+?)(?=\.\s+What|,\s+what|\s+For the function)",
                  item.stem)
    if m is None:
        raise Unreadable("no printed rule of the form f(x) = ...")
    name, body = m.group(1), m.group(2).strip()
    at = re.search(rf"value of {name}\(({N})\)", item.stem) \
        or re.search(rf"what is {name}\(({N})\)", item.stem) \
        or re.search(rf"when x = ({N})", item.stem)
    if at is None:
        raise Unreadable("the stem names no input")
    x0 = at.group(1)
    want = value_at(body, float(num(x0)))
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the printed rule at the printed input",
                   f"; {name}({x0}) = {want:g}")


def check_solve_value(item) -> str:
    """Exactly one option satisfies the printed equation."""
    m = re.search(rf"([A-Za-z])\(([a-z])\) = (.+?)\. What is the value of "
                  rf"[a-z] when [A-Za-z]\([a-z]\) is equal to ({N})", item.stem)
    if m:
        body, var, target = m.group(3).strip(), m.group(2), num(m.group(4))
        all_distinct(item)
        hits = [near(value_at(body, float(num(c)), var), target) for c in item.choices]
        return one_hit(item, hits, "the input the printed rule sends to the target",
                       f"; the target is {target}")
    mass = stem_num(item.stem, rf"mass of ({N}) kilograms")
    energy = stem_num(item.stem, rf"kinetic energy of ({N}) joules")
    all_distinct(item)
    hits = [near(Q(1, 2) * mass * num(c) ** 2, energy) for c in item.choices]
    return one_hit(item, hits, "the speed the printed mass and energy give",
                   f"; (1/2)({mass})v² = {energy}")


def check_param_value(item) -> str:
    """The hidden constant comes from the stated value; then exactly one option."""
    K = stem_num(item.stem, rf"\)² \+ ({N})\)/\(2c\)")
    v = stem_num(item.stem, rf"[A-Za-z]\(c\) = ({N})")
    m = stem_num(item.stem, rf"value of [A-Za-z]\(({N})\)\?")
    if v == 0:
        raise Unreadable("the stated value is zero")
    c = K / (2 * v)
    want = ((m - c) ** 2 + K) / (2 * c)
    all_distinct(item)
    hits = [near(num(x), want, 1e-9) for x in item.choices]
    return one_hit(item, hits, "the rule's value once the constant is found",
                   f"; c = {c}, p({m}) = {float(want):.4f}")


def check_y_intercept(item) -> str:
    """Exactly one option is where the printed rule meets the y-axis."""
    if "must be equal to c" in item.stem:
        hits = [bool(re.fullmatch(r"[A-Za-z]\(0\)", c.strip())) for c in item.choices]
        return one_hit(item, hits, "the function value at x = 0")
    m = re.search(r"([A-Za-z])\(x\) = (.+?) If the given function", item.stem)
    if m is None:
        raise Unreadable("no printed rule before the question")
    want = value_at(m.group(2).strip(), 0.0)
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(x == 0 and near(y, want))
    return one_hit(item, hits, "the point (0, f(0)) of the printed rule",
                   f"; f(0) = {want:g}")


def check_x_intercept(item) -> str:
    """Zeros of the printed rule -- or, once, the point that is not one."""
    m = re.search(r"([A-Za-z])\(x\) = (.+?)(?: The function| If the given function|"
                  r" The quadratic function)", item.stem)
    if m is None:
        raise Unreadable("no printed rule before the question")
    body = m.group(2).strip()
    if "NOT an x-intercept" in item.stem:
        hits = []
        for c in item.choices:
            x, y = point_of(c)
            hits.append(not (y == 0 and near(value_at(body, float(x)), 0.0, 1e-9)))
        return one_hit(item, hits, "the only printed point that is not a zero")
    if "(t, 0)" in item.stem:
        all_distinct(item)
        hits = [near(value_at(body, float(num(c))), 0.0, 1e-9) and num(c) != 0
                for c in item.choices]
        return one_hit(item, hits, "the nonzero zero of the printed rule")
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(y == 0 and near(value_at(body, float(x)), 0.0, 1e-9))
    return one_hit(item, hits, "a point where the printed rule is zero")


def check_graph_intercept(item) -> str:
    """Exactly one printed point is where the DRAWN curve meets the y-axis."""
    fig = Figure(item.figure)
    drawn = fig.at_axis()
    step = fig.grid_y()
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(x == 0 and abs(float(y) - drawn) < step * 0.4)
    what = one_hit(item, hits, "the drawn curve's value on the y-axis",
                   f"; the picture reads {drawn:.3f}")
    kx, ky = point_of(item.choices[keyed(item)])
    for i, c in enumerate(item.choices):
        if i == keyed(item):
            continue
        x, y = point_of(c)
        if x == kx and abs(float(y) - float(ky)) < step * 0.9:
            raise AssertionError(f"{c!r} is less than a gridline from the key on a "
                                 f"picture gridlined every {step:g}")
    return what


def check_graph_context(item) -> str:
    """The starting value, or the peak, taken off the DRAWN chart."""
    fig = Figure(item.figure)
    if "closest to the" in item.stem:
        want, step = fig.peak()[0], fig.grid_x()
        what = "the input at which the drawn curve is highest"
    else:
        want, step = fig.at_axis(), fig.grid_y()
        what = "the drawn curve's value at the start"
    all_distinct(item)
    hits = [abs(float(num(c)) - want) < step * 0.4 for c in item.choices]
    out = one_hit(item, hits, what, f"; the picture reads {want:g}")
    key = num(item.choices[keyed(item)])
    for i, c in enumerate(item.choices):
        if i != keyed(item) and abs(float(num(c) - key)) < step * 0.9:
            raise AssertionError(f"{c!r} is less than a gridline from the key on a "
                                 f"chart gridlined every {step:g}")
    return out


WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3}


def check_graph_zeros(item) -> str:
    """How often the DRAWN curve actually crosses the x-axis."""
    fig = Figure(item.figure)
    pts = sorted(fig.points())
    crossings = sum(1 for a, b in zip(pts, pts[1:]) if (a[1] > 0) != (b[1] > 0))
    hits = [WORDS.get(c.strip().lower()) == crossings for c in item.choices]
    return one_hit(item, hits, "the number of times the drawn curve meets the x-axis",
                   f"; the picture crosses {crossings} time(s)")


def check_graph_equation(item) -> str:
    """Exactly one printed equation passes through the DRAWN curve."""
    fig = Figure(item.figure)
    pts = [p for p in fig.points()]
    if len(pts) < 20:
        raise Unreadable("too little of the curve is drawn to test against")
    sample = pts[:: max(1, len(pts) // 25)]
    tol = fig.grid_y() * 0.02
    hits = []
    for c in item.choices:
        f = fn_of(c)
        ok = True
        for x, y in sample:
            v = defined_at(c, x)
            if v is None or abs(v - y) > tol:
                ok = False
                break
        hits.append(ok)
    return one_hit(item, hits, "the equation the drawn curve follows",
                   f"; sampled {len(sample)} drawn points to {tol:g}")


# --------------------------------------------------------- exponentials

def _percent(stem: str) -> Q:
    return stem_num(stem, rf"({N})%") / 100


def _model_hits(item, start, factor, var: str, extra=None) -> list:
    """Which printed options are the model `start · factor^var`?"""
    hits = []
    for c in item.choices:
        f = fn_of(c, var)
        try:
            v0, v1, v2 = f(0.0), f(1.0), f(2.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        ok = (near(v0, float(start), 1e-9)
              and near(v1, float(start) * float(factor), 1e-9)
              and near(v2, float(start) * float(factor) ** 2, 1e-9))
        hits.append(bool(ok))
    return hits


def check_exp_model(item) -> str:
    """Exactly one printed equation is the model the words describe."""
    stem = item.stem
    var = "d" if "days after the video" in stem else (
        "t" if re.search(r"\bt years after\b|, t years after|number of years", stem)
        else "x")
    var = re.search(r"\b([a-z])\b(?= days after| years after)", stem)
    var = var.group(1) if var else "x"
    if "doubled from the number the previous day" in stem:
        start = stem_num(stem, rf"had ({N}) subscribers")
        factor = Q(2)
    else:
        r = _percent(stem)
        if "declined each year" in stem or "less than the number" in stem:
            factor = 1 - r
        else:
            factor = 1 + r
        start = stem_num(stem, rf"approximately ({N}) million CDs") if "CDs" in stem \
            else (stem_num(stem, rf"had ({N}) students") if "students" in stem
                  else (stem_num(stem, rf"was ({N}) in ") if "population of Bergen" in stem
                        else stem_num(stem, rf"when ({N}) jackrabbits")))
    hits = _model_hits(item, start, factor, var)
    return one_hit(item, hits, "the model the printed words describe",
                   f"; {start} multiplied by {factor} each {var}")


def check_exp_period(item) -> str:
    """The period belongs in the exponent, and only one option puts it there."""
    stem = item.stem
    if "views of an advertisement" in stem:
        start = stem_num(stem, rf"there were ({N}) views")
        k = stem_num(stem, rf"Every ({N}) days after")
        factor = 1 + _percent(stem)
        var = "x"
    else:
        m = re.search(rf"= ({N})\(({N})\)\^t", stem)
        if m is None:
            raise Unreadable("no printed yearly model")
        start, factor = num(m.group(1)), num(m.group(2))
        mv = re.search(r"\b([a-z]) (quarter years|months) after", stem)
        if mv is None:
            raise Unreadable("the stem does not say what the new unit counts")
        var = mv.group(1)
        k = Q(4) if mv.group(2) == "quarter years" else Q(12)
    hits = []
    for c in item.choices:
        f = fn_of(c, var)
        try:
            v0, vk, v2k = f(0.0), f(float(k)), f(2.0 * float(k))
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(v0, float(start), 1e-9)
                         and near(vk, float(start) * float(factor), 1e-9)
                         and near(v2k, float(start) * float(factor) ** 2, 1e-9)))
    return one_hit(item, hits, "the model that folds the period into the exponent",
                   f"; {start} multiplied by {factor} every {k} {var}")


def check_exp_from_table(item) -> str:
    """Exactly one printed equation reproduces every row of the printed table."""
    if not item.table:
        raise Unreadable("the item carries no table")
    rows = [(num(a), num(b)) for a, b in item.table[1:]]
    var = "t" if item.table[0][0].lower().startswith("time") else "x"
    hits = []
    for c in item.choices:
        ok = True
        for x, y in rows:
            v = defined_at(c, float(x), var)
            if v is None or not near(v, float(y), 1e-4):
                ok = False
                break
        hits.append(ok)
    return one_hit(item, hits, "the equation that fits every printed row",
                   f"; {len(rows)} rows")


def check_exp_offset(item) -> str:
    """The model must approach the room, and match the three printed readings."""
    stem = item.stem
    amb = stem_num(stem, rf"constant temperature of ({N}) degrees")
    temps = [num(t) for t in re.findall(rf"({N})°F", stem)]
    if len(temps) < 3:
        raise Unreadable("the stem prints fewer than three temperatures")
    t0, t1, t2 = temps[:3]
    mins = [int(m) for m in re.findall(r":(\d\d) p\.m\.", stem)]
    if len(mins) < 3:
        raise Unreadable("the stem prints no reading times")
    k = mins[1]
    hits = []
    for c in item.choices:
        f = fn_of(c, "m")
        try:
            v0, vk, v2k, far = f(0.0), f(float(k)), f(2.0 * k), f(400.0 * k)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(v0, float(t0), 1e-9)
                         and abs(vk - float(t1)) <= 0.5
                         and abs(v2k - float(t2)) <= 0.5
                         and abs(far - float(amb)) <= 0.5))
    return one_hit(item, hits, "the model that starts, cools and settles as printed",
                   f"; {t0} to {t1} to {t2}, settling at {amb}")


def check_exp_anchor(item) -> str:
    """The printed reading is a year in, so the coefficient is not that reading."""
    stem = item.stem
    v = stem_num(stem, rf"there were ({N}) ")
    factor = 1 + _percent(stem)
    hits = []
    for c in item.choices:
        f = fn_of(c, "t")
        try:
            v0, v1, v2 = f(0.0), f(1.0), f(2.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(v1, float(v), 1e-9)
                         and v0 != 0 and near(v1 / v0, float(factor), 1e-9)
                         and near(v2 / v1, float(factor), 1e-9)))
    return one_hit(item, hits, "the model that gives the printed count a year in",
                   f"; {v} at t = 1, growing by a factor of {factor}")


def check_exp_reach(item) -> str:
    """The equation to solve: the right side grows from the current population."""
    stem = item.stem
    a = stem_num(stem, rf"currently ({N}),")
    b = stem_num(stem, rf"to reach ({N})")
    factor = 1 + _percent(stem)
    hits = []
    for c in item.choices:
        if c.count("=") != 1:
            hits.append(False)
            continue
        lhs, rhs = c.split("=")
        try:
            left = fn_of(lhs.strip() + " = 0", "t")(0.0) if False else float(num(lhs))
        except Unreadable:
            hits.append(False)
            continue
        f = fn_of(rhs.strip(), "t")
        try:
            v0, v1 = f(0.0), f(1.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(left, float(b), 1e-9) and near(v0, float(a), 1e-9)
                         and v0 != 0 and near(v1 / v0, float(factor), 1e-9)))
    return one_hit(item, hits, "the equation whose solution is the number of years",
                   f"; {b} = {a}({factor})^t")


def check_exp_rate(item) -> str:
    """A growth factor, a yearly percent, or the range a falling rate must lie in."""
    stem = item.stem
    if "must be true" in stem:
        rising = "increases by a fixed percent" in stem
        hits = []
        for c in item.choices:
            ok = _interval_holds(c, rising)
            hits.append(ok)
        return one_hit(item, hits,
                       "the range of r that makes the printed model "
                       + ("rise" if rising else "fall"))
    if "value of a?" in stem:
        want = 1 + _percent(stem)
        all_distinct(item)
        hits = [near(num(c), want, 1e-9) for c in item.choices]
        return one_hit(item, hits, "the factor a percent rise multiplies by",
                       f"; 1 + {want - 1} = {want}")
    m = re.search(rf"= ({N})\(({N})\)\^\(x/({N})\)", stem)
    if m is None:
        raise Unreadable("no printed period model")
    base, k = num(m.group(2)), num(m.group(3))
    yearly = base ** int(k // k)          # one year is x = k, where the exponent is 1
    want = 100 * (1 - yearly)
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the percent a whole year takes off",
                   f"; a year multiplies by {base}")


def _interval_holds(text: str, rising: bool) -> bool:
    """Does the printed range of r hold exactly the r that behave as stated?"""
    t = text.replace(MINUS, "-").replace(" ", "")
    samples = [Q(-3), Q(-3, 2), Q(-1, 2), Q(1, 2), Q(3, 2), Q(3)]
    inside = []
    for r in samples:
        m = re.fullmatch(r"(-?[\d./]+)<r<(-?[\d./]+)", t)
        if m:
            inside.append(num(m.group(1)) < r < num(m.group(2)))
            continue
        m = re.fullmatch(r"r<(-?[\d./]+)", t)
        if m:
            inside.append(r < num(m.group(1)))
            continue
        m = re.fullmatch(r"r>(-?[\d./]+)", t)
        if m:
            inside.append(r > num(m.group(1)))
            continue
        raise Unreadable(f"{text!r} is not a range of r")
    want = [(1 + r > 1) if rising else (0 < 1 + r < 1) for r in samples]
    return inside == want


def check_exp_two_points(item) -> str:
    """a and b come from the two printed points; exactly one option is their product."""
    stem = item.stem
    p = stem_num(stem, rf"through the points \(0, ({N})\)")
    m = re.search(rf"\(−({N}), ({N})\)", stem) or re.search(rf"\(-({N}), ({N})\)", stem)
    if m is None:
        raise Unreadable("the stem prints no second point")
    e, v = num(m.group(1)), num(m.group(2))
    b = p - 1
    tail = v - b
    if tail <= 0:
        raise Unreadable("the second point lies below the horizontal asymptote")
    a = float(1 / tail) ** (1.0 / float(e))
    all_distinct(item)
    hits = [near(num(c), a * float(b), 1e-6) for c in item.choices]
    return one_hit(item, hits, "the product of the two constants",
                   f"; a = {a:g}, b = {b}")


ROMAN = {"I only": (True, False), "II only": (False, True),
         "I and II": (True, True), "Neither I nor II": (False, False)}


def _shows_extreme(eq: str) -> bool:
    """Does the printed equation show its own value at x = 0 as a literal?"""
    v = value_at(eq, 0.0)
    return any(near(float(n), v, 1e-9) for n in numbers_in(eq.split("=", 1)[1]))


def check_exp_display(item) -> str:
    """Which printed form shows its own extreme value as a constant?"""
    eqs = re.findall(r"(?:I|II)\. ([A-Za-z]\(x\) = [^I]+?)(?= II\.| Which)", item.stem)
    if len(eqs) != 2:
        raise Unreadable(f"found {len(eqs)} printed equations, not two")
    shows = tuple(_shows_extreme(e.strip()) for e in eqs)
    hits = [ROMAN.get(c.strip()) == shows for c in item.choices]
    return one_hit(item, hits, "which printed form shows its extreme value",
                   f"; I {'does' if shows[0] else 'does not'}, "
                   f"II {'does' if shows[1] else 'does not'}")


def check_exp_rewrite(item) -> str:
    """Equivalent forms, and the one that puts the named number on show."""
    stem = item.stem
    m = re.search(rf"y = ({N})\^\(({N})x \+ ({N})\)", stem)
    if m:
        base, k = num(m.group(1)), num(m.group(2))
        s = float(base) ** float(m.group(3))
        hits = [any(near(float(n), s, 1e-9) for n in numbers_in(c.split("=", 1)[1]))
                for c in item.choices]
        return one_hit(item, hits, "the form whose own numbers include the y-intercept",
                       f"; s = {s:g}")
    F = stem_num(stem, rf"factor of ({N})")
    base = [fn_of(c) for c in item.choices]
    v0 = [f(0.0) for f in base]
    if not all(near(v, v0[0]) for v in v0):
        raise AssertionError("the four printed forms do not agree at x = 0")
    for probe in (0.5, 1.0, 2.0):
        vals = [f(probe) for f in base]
        if not all(near(v, vals[0], 1e-7) for v in vals):
            raise AssertionError(f"the four printed forms disagree at x = {probe}; "
                                 f"they are meant to be equivalent")
    ratio = base[0](1.0) / base[0](0.0)
    c = math.log(float(F)) / math.log(ratio)
    hits = []
    for text in item.choices:
        shown = re.search(r"\(\((\d+/\d+)\)x\)", text)
        if shown is None:
            raise Unreadable(f"{text!r} shows no coefficient of x")
        hits.append(near(num(shown.group(1)), 1 / c, 1e-7))
    return one_hit(item, hits, "the form that shows 1/c as the coefficient of x",
                   f"; c = {c:g}")


def check_exp_steps(item) -> str:
    """Doubling: which printed year or day the count reaches the printed total."""
    stem = item.stem
    if "Moore's law" in stem:
        k = stem_num(stem, rf"doubles every ({N}) years")
        y0 = stem_num(stem, rf"In ({N}), a microprocessor")
        a = stem_num(stem, rf"that had ({N}) transistors")
        target = stem_num(stem, rf"to reach ({N})\?")
        n = math.log(float(target / a), 2)
        want = float(y0) + float(k) * n
        all_distinct(item)
        hits = [near(num(c), want, 1e-9) for c in item.choices]
        return one_hit(item, hits, "the year the doubling count is reached",
                       f"; {n:g} doublings of {k} years from {y0}")
    if not item.table:
        raise Unreadable("the item carries no table")
    rows = [(num(d), _sci(v)) for d, v in item.table[1:]]
    ratio = rows[1][1] / rows[0][1]
    printed = re.search(r"reach (.+)\?", stem).group(1)
    target = _sci(printed)
    n = math.log(float(target / rows[0][1]), float(ratio))
    # the total is printed to one decimal of its mantissa (5.1 × 10⁸ for 5.12 × 10⁸), so the day
    # is the whole number of doublings whose count rounds to the printed total
    mant = _SCI.search(printed)
    tol = (Q(1, 2 * 10 ** len(mant.group(1).partition(".")[2])) * target / num(mant.group(1))
           if mant else Q(0))
    whole = [k for k in range(60) if abs(rows[0][1] * ratio ** k - target) <= tol]
    want = float(rows[0][0]) + (whole[0] if len(whole) == 1 else n)
    hits = [near(num(c.replace("Day", "")), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the day the printed count is reached",
                   f"; {n:g} doublings after day {rows[0][0]}")


_SCI = re.compile(r"([\d.]+)\s*×\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)")


def _sci(text: str) -> Q:
    m = _SCI.search(str(text))
    if m is None:
        return num(text)
    exp = "".join(_SUPER.get(ch, "-" if ch == "⁻" else ch) for ch in m.group(2))
    return num(m.group(1)) * Q(10) ** int(exp)


def check_exp_power_table(item) -> str:
    raise Unreadable("this template answers with a grid-in and prints no options")


# ------------------------------------------------------------- parabolas

def _extreme(body: str, lo: float, hi: float, want_max: bool):
    """Where a printed parabola turns, found by search rather than by algebra."""
    f = fn_of(body)
    best, arg = None, None
    n = 4000
    for i in range(n + 1):
        x = lo + (hi - lo) * i / n
        try:
            v = f(x)
        except Exception:                                       # noqa: BLE001
            continue
        if best is None or (v > best if want_max else v < best):
            best, arg = v, x
    if arg is None:
        raise Unreadable(f"{body!r} has no value on the searched range")
    step = (hi - lo) / n
    for _ in range(80):
        step /= 2
        for cand in (arg - step, arg + step):
            try:
                v = f(cand)
            except Exception:                                   # noqa: BLE001
                continue
            if (v > best) if want_max else (v < best):
                best, arg = v, cand
    return arg, best


def check_vertex_value(item) -> str:
    """The turning point of the printed parabola, found numerically."""
    stem = item.stem
    m = re.search(r"([A-Za-z])\((?:x|θ)\) = (.+?)(?:\. |\?$|\? | An engineer|"
                  r" The function| The given equation| What is| The graph)", stem)
    if m is None:
        m = re.search(r"y = (.+?), where x represents", stem)
        if m is None:
            raise Unreadable("no printed parabola")
        body, var = m.group(1).strip(), "x"
    else:
        body, var = m.group(2).strip(), "θ" if "(θ)" in stem else "x"
    body = body.replace("θ", "x")
    want_max = ("greatest airflow" in stem or "maximum of the graph" in stem)
    arg, val = _extreme(body, -400.0, 400.0, want_max)
    if "intervals contains" in stem:
        hits = []
        for c in item.choices:
            lo, hi = _range_of(c)
            hits.append(lo < arg < hi)
        return one_hit(item, hits, "the interval holding the printed vertex",
                       f"; the vertex is at x = {arg:.4f}")
    asks_value = ("minimum value" in stem or "maximum value" in stem)
    want = val if asks_value else arg
    all_distinct(item)
    hits = [near(num(c), want, 1e-5) for c in item.choices]
    return one_hit(item, hits,
                   "the value at the printed vertex" if asks_value
                   else "where the printed parabola turns",
                   f"; the vertex is ({arg:.4f}, {val:.4f})")


def _range_of(text: str) -> tuple:
    t = text.replace(MINUS, "-").replace(" ", "")
    m = re.fullmatch(r"(-?[\d./]+)<x<(-?[\d./]+)", t)
    if m is None:
        raise Unreadable(f"{text!r} is not an interval")
    return float(num(m.group(1))), float(num(m.group(2)))


def check_vertex_symmetry(item) -> str:
    """The two x-intercepts sit either side of the printed vertex."""
    h = stem_num(item.stem, rf"its vertex is \(({N}), ")
    given = stem_num(item.stem, rf"x-intercepts of this graph is \(({N}), 0\)")
    want = 2 * h - given
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(y == 0 and x == want)
    return one_hit(item, hits, "the mirror of the printed intercept in the vertex",
                   f"; {given} reflects to {want}")


def check_shift_max(item) -> str:
    """The maximum of the lifted parabola, as a number the expressions come to."""
    m = re.search(rf"f\(t\) = ({N})t {MINUS} ({N})t²", item.stem)
    if m is None:
        raise Unreadable("no printed quadratic")
    b, a = num(m.group(1)), num(m.group(2))
    k = stem_num(item.stem, rf"g\(t\) = f\(t\) \+ ({N})")
    want = float(k) + float(b) ** 2 / (4 * float(a))
    vals = [value_at(c, 0.0) for c in item.choices]
    if len(set(round(v, 9) for v in vals)) != 4:
        raise AssertionError(f"two printed expressions come to the same number: {vals}")
    hits = [near(v, want, 1e-9) for v in vals]
    return one_hit(item, hits, "the greatest value of the lifted parabola",
                   f"; it is {want:g}")


def check_quad_must_be_true(item) -> str:
    """Two claims about a parabola, each decided from the printed facts."""
    stem = item.stem
    b = stem_num(stem, rf"f\(x\) = ax² \+ ({N})x \+ c")
    m = re.search(rf"f\(({N})\) = f\(({N})\)", stem)
    if m is None:
        raise Unreadable("the stem states no pair of equal values")
    p, qv = num(m.group(1)), num(m.group(2))
    h = (p + qv) / 2
    if h == 0:
        raise Unreadable("the axis of symmetry sits on the y-axis")
    a = -b / (2 * h)
    claims = re.findall(r"I+\. ([^I]+?)(?= II\.|$)", stem)
    if len(claims) != 2:
        raise Unreadable(f"found {len(claims)} claims, not two")
    truth = tuple(_claim(c.strip(), a=a, h=h) for c in claims)
    hits = [ROMAN.get(c.strip()) == truth for c in item.choices]
    return one_hit(item, hits, "which of the two claims the printed facts force",
                   f"; a = {a}, h = {h}")


def _claim(text: str, a: Q, h: Q) -> bool:
    """A claim about the parabola's constants, decided from a and h.

    `c` is never forced: k < 0 only bounds it from above, and c may be of
    either sign, so a claim about c alone cannot be true of every such
    parabola.
    """
    t = text.replace(MINUS, "-").replace(" ", "")
    if t.startswith("c"):
        return False
    if t == "a>0":
        return a > 0
    if t.startswith("h<"):
        return h < num(t[2:])
    m = re.fullmatch(r"a≥(-?[\d./]+)", t)
    if m:
        return a >= num(m.group(1))
    raise Unreadable(f"{text!r} is not a claim this reader decides")


def check_quad_fit(item) -> str:
    """A parabola pinned by an initial height and a vertex."""
    stem = item.stem
    if "Which equation represents the height" in stem:
        k = stem_num(stem, rf"maximum height of ({N}) meters")
        h = stem_num(stem, rf"above the ground at ({N}) seconds?")
        g = stem_num(stem, rf"hits the ground at ({N}) seconds?")
        hits = []
        for c in item.choices:
            v0 = defined_at(c, 0.0, "t")
            vh = defined_at(c, float(h), "t")
            vg = defined_at(c, float(g), "t")
            hits.append(bool(v0 is not None and vh is not None and vg is not None
                             and near(v0, 0.0, 1e-6) and near(vh, float(k), 1e-6)
                             and near(vg, 0.0, 1e-6)))
        return one_hit(item, hits, "the equation with the printed vertex and zero",
                       f"; 0 at t = 0 and t = {g}, {k} at t = {h}")
    y0 = stem_num(stem, rf"initial height of ({N}) feet")
    k = stem_num(stem, rf"maximum height of ({N}) feet")
    h = stem_num(stem, rf"({N}) seconds after being launched\.")
    t = stem_num(stem, rf"ground ({N}) seconds after being launched\?")
    a = (y0 - k) / (h ** 2)
    want = k + a * (t - h) ** 2
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the fitted parabola's value at the printed time",
                   f"; a = {a}, height = {want}")


# ----------------------------------------------------------- in words

def check_interpret_value(item) -> str:
    """Exactly one sentence says the output is the value at the input.

    Four sentence families appear, and each has one shape that reads the
    statement correctly. Every other shape -- an increase "by a total of", a
    multiple of last year, a percent, a loss rather than a remainder, or the
    input and output swapped -- is decided by the same regexes, so a
    distractor that happens to be a true sentence about the model is still
    not a hit.
    """
    m = re.search(rf"[a-z]\(({N})\) (?:is approximately equal to|=) ({N})", item.stem)
    if m is None:
        raise Unreadable("the stem states no function value")
    t, v = num(m.group(1)), num(m.group(2))
    shapes = [
        rf"^({N}) years after the company started selling .+ online, its predicted "
        rf"annual revenue is approximately ({N}) dollars\.$",
        rf"^({N}) years after \w+ purchased the rare coin, its predicted value is "
        rf"approximately ({N}) dollars\.$",
        rf"^The height of the object ({N}) seconds? after being thrown straight up in "
        rf"the air is ({N}) (?:feet|foot)\.$",
    ]
    reversed_shape = (rf"^Approximately ({N}) grams of the sample remains ({N}) years "
                      rf"after the sample starts to decay\.$")
    hits = []
    for c in item.choices:
        text = c.strip()
        hit = False
        for shape in shapes:
            mm = re.match(shape, text)
            if mm and num(mm.group(1)) == t and num(mm.group(2)) == v:
                hit = True
        mm = re.match(reversed_shape, text)
        if mm and num(mm.group(1)) == v and num(mm.group(2)) == t:
            hit = True
        hits.append(hit)
    return one_hit(item, hits, "the sentence that reads the value at the input",
                   f"; input {t}, output {v}")


def check_interpret_initial(item) -> str:
    """Exactly one sentence names the model's value at the start."""
    stem = item.stem
    year = re.search(r"(?:after|since|in) (\d{4})", stem)
    if year is None:
        year = None
    else:
        year = year.group(1)
    a = stem_num(stem, rf"= ({N})\(")
    hits = []
    for c in item.choices:
        low = c.strip().rstrip(".")
        if "percent" in low:
            hits.append(False)
            continue
        if low.startswith("The increase") or low.startswith("The estimated amount of "
                                                            "increase"):
            hits.append(False)
            continue
        if "number of years" in low:
            hits.append(False)
            continue
        if "minimum" in low:
            hits.append(False)
            continue
        if "t years after" in low or "years after" in low and "initial" not in low \
                and year and f"in {year}" not in low:
            hits.append(False)
            continue
        names_start = ("initial" in low or "when the restaurant opened" in low
                       or (year is not None and f"in {year}" in low))
        if names_start and re.search(N, low):
            names_start = any(n == a for n in numbers_in(low)) or \
                (year is not None and numbers_in(low) == [num(year)])
        hits.append(bool(names_start))
    return one_hit(item, hits, "the sentence naming the model's value at the start",
                   f"; the coefficient is {a}")


def check_interpret_rate(item) -> str:
    """The base is a percent per unit of d, and d is not one metre."""
    stem = item.stem
    step = 100 if "hundreds of meters" in stem else 1000
    base = stem_num(stem, rf"\)\^d The function|= ({N})\(({N})\)\^d", 2)
    pct = 100 * (1 - base)
    hits = []
    for c in item.choices:
        m = re.match(rf"For every increase in depth by ({N}) meters?, the number of "
                     rf"\w+ species decreases by ({N})(%?)\.", c.strip())
        if m is None:
            raise Unreadable(f"{c!r} is not a sentence this reader decides")
        hits.append(num(m.group(1)) == step and m.group(3) == "%"
                    and near(num(m.group(2)), pct))
    return one_hit(item, hits, "the loss per step of d, with the step in metres",
                   f"; {pct}% every {step} m")


def check_quad_feature(item) -> str:
    """What a feature of a quadratic model means, decided sentence by sentence."""
    stem = item.stem
    if "What does the number" in stem:
        hits = [c.strip().startswith("The initial height") for c in item.choices]
        return one_hit(item, hits, "the constant term is the starting height")
    if "from which the object was kicked" in stem:
        m = re.search(rf"h = ({N})t² \+ ({N})t \+ ({N})", stem.replace(MINUS, "-"))
        if m is None:
            raise Unreadable("no printed height model")
        c0 = num(m.group(3))
        all_distinct(item)
        hits = [num(x) == c0 for x in item.choices]
        return one_hit(item, hits, "the constant term of the printed model",
                       f"; it is {c0}")
    if "scheduled deliveries" in stem:
        rule = re.search(r"y = (.+?) The given equation", stem).group(1)
        start = value_at(rule, 0.0)
        month = re.search(r"end of (\w+) (\d{4})", stem)
        hits = []
        for c in item.choices:
            m = re.match(r"At the end of (\w+) (\d{4}), the estimated number of "
                         rf"scheduled deliveries was ({N})\.", c.strip())
            if m is None:
                raise Unreadable(f"{c!r} is not a dated sentence")
            hits.append(m.group(1) == month.group(1) and m.group(2) == month.group(2)
                        and near(num(m.group(3)), start))
        return one_hit(item, hits, "the model's value at the month x counts from",
                       f"; {start:g} at the end of {month.group(1)}")
    if "marble's height above the ground" in stem:
        drawn = Figure(item.figure).at_axis()
        hits = []
        for c in item.choices:
            t = c.strip()
            if "minimum" in t:
                hits.append(False)
                continue
            m = re.match(rf"The marble's height was ({N}) inch(?:es)? above the ground "
                         r"when it started moving\.", t)
            hits.append(bool(m) and near(num(m.group(1)), drawn, 1e-2))
        return one_hit(item, hits, "the drawn curve's height when x = 0",
                       f"; the picture reads {drawn:.3f}")
    if "metal ball's height" in stem:
        rule = re.search(r"f\(x\) = (.+?) gives a metal", stem).group(1)
        body = rule.replace("(1/", "(1/")
        arg, val = _extreme(body, 0.0, 40.0, False)
        hits = []
        for c in item.choices:
            m = re.match(rf"The metal ball's minimum height was ({N}) inch(?:es)? above "
                         r"the ground\.", c.strip())
            hits.append(bool(m) and near(num(m.group(1)), val, 1e-6))
        return one_hit(item, hits, "the least value the printed rule takes",
                       f"; the vertex is ({arg:.3f}, {val:.3f})")
    if "positive x-intercept" in stem:
        hits = [c.strip() == "The time at which the projectile hits the ground"
                for c in item.choices]
        return one_hit(item, hits, "an x-intercept is where the height is zero")
    hits = [c.strip().startswith("The unit price") and "revenue of $0" in c
            for c in item.choices]
    return one_hit(item, hits, "an x-intercept of a revenue model is a price")


# ---------------------------------------------------------- situations

def check_quad_word(item) -> str:
    """Rebuild the situation's equation from the stem, and solve it once."""
    stem = item.stem
    if "twice the width" in stem:
        area = stem_num(stem, rf"area of ({N}) square")
        test = lambda w: 2 * w * w == area                       # noqa: E731
        what = "the width whose doubled square is the printed area"
    elif "length of x units" in stem:
        off = stem_num(stem, rf"width of \(x {MINUS} ({N})\)")
        area = stem_num(stem, rf"area of ({N}) square units")
        test = lambda x: x * (x - off) == area                   # noqa: E731
        what = "the x whose rectangle has the printed area"
    elif "product of two positive integers" in stem:
        product = stem_num(stem, rf"integers is ({N})")
        off = stem_num(stem, rf"is ({N}) greater than")
        mult = 3 if "three times" in stem else 2
        test = lambda n: n > 0 and (mult * n + off) * n == product  # noqa: E731
        what = "the smaller integer of the printed product"
    elif "area of a triangle is" in stem and "square centimeters" in stem:
        area = stem_num(stem, rf"triangle is ({N}) square")
        off = stem_num(stem, rf"is ({N}) centimeters greater")
        test = lambda h: h > 0 and h * (h + off) == 2 * area      # noqa: E731
        what = "the height whose triangle has the printed area"
    else:
        raise Unreadable("this situation answers with a grid-in")
    all_distinct(item)
    hits = []
    for c in item.choices:
        v = num(c)
        hits.append(bool(test(v)))
    return one_hit(item, hits, what)


def check_build_expression(item) -> str:
    """The expression the situation asks for, checked at several values."""
    stem = item.stem
    if "area A, in square centimeters" in stem:
        d = stem_num(stem, rf"w\(w \+ ({N})\)")
        want = f"w + {d}"
        hits = [agree(c, want, variables=("w",)) for c in item.choices]
        return one_hit(item, hits, "the other factor of the printed area")
    if "product of a number" in stem:
        d = stem_num(stem, rf"is ({N}) more than x")
        want = f"x*(x + {d})"
        hits = [agree(c.split("=", 1)[1], want) for c in item.choices]
        return one_hit(item, hits, "the product the words describe")
    if "right rectangular prism" in stem:
        h = stem_num(stem, rf"height of ({N}) inches")
        d = stem_num(stem, rf"which is ({N}) inch")
        want = f"{h}*x*(x - {d})"
        hits = [agree(c.split("=", 1)[1], want) for c in item.choices]
        return one_hit(item, hits, "height times length times width")
    den = stem_num(item.stem, rf"6\(a/({N})\)²")
    want = f"4*a/{den}"
    hits = [agree(c, want, variables=("a",)) for c in item.choices]
    return one_hit(item, hits, "four times the cube's edge",
                   f"; the edge is a/{den}")


def check_factor_from_table(item) -> str:
    """A factor is forced only by a zero the table actually shows."""
    if not item.table:
        raise Unreadable("the item carries no table")
    rows = {num(x): num(y) for x, y in item.table[1:]}
    zeros = {x for x, y in rows.items() if y == 0}
    hits = []
    for c in item.choices:
        f = fn_of(c)
        roots = {x for x in rows if near(f(float(x)), 0.0, 1e-9)}
        others = [x for x in _linear_roots(c) if x not in rows]
        hits.append(bool(roots) and roots <= zeros and not others
                    and len(roots) == len(_linear_roots(c)))
    return one_hit(item, hits, "the factor whose every zero the table shows",
                   f"; the table's zeros are {sorted(zeros)}")


def _linear_roots(text: str) -> list:
    out = []
    for m in re.finditer(r"\(x\s*([+−-])\s*([\d.]+)\)", text):
        v = num(m.group(2))
        out.append(v if m.group(1) == "+" else -v)
    return [-r for r in out]


# ============================================================ wave m1
#
# The `_alt` and `_easy` templates. Each reader below takes its numbers from
# the printed stem and decides each option from its printed text, as the
# checks above do; none of them reads a parameter or imports a template.

def _plain_numbers(stem: str) -> tuple:
    """The percents and the other numbers a stem prints, in order."""
    pct, rest = [], []
    for m in re.finditer(rf"({N})(%?)", stem):
        (pct if m.group(2) else rest).append(num(m.group(1)))
    return pct, rest


def _option_var(item) -> str:
    """The one variable every printed equation is raised to."""
    found = {m.group(1) for c in item.choices
             for m in [re.search(r"\^\(?([a-z])", c)] if m}
    if len(found) != 1:
        raise Unreadable(f"the options do not share one exponent variable: {found}")
    return found.pop()


def _factor_words(stem: str) -> Q:
    """Doubles, triples or halves, as the printed words say."""
    low = stem.lower()
    found = [f for pat, f in ((r"doubl|twice", Q(2)), (r"tripl|\b3 times (?:the|as)\b", Q(3)),
                              (r"\bhalf\b|\bhalved\b", Q(1, 2)))
             if re.search(pat, low)]
    if len(found) != 1:
        raise Unreadable("the stem does not say doubles, triples or halves exactly once")
    return found[0]


def check_exp_anchor_alt1(item) -> str:
    """The one printed count is a period in; the coefficient is not that count."""
    pct, rest = _plain_numbers(item.stem)
    if len(pct) != 1 or len(rest) != 1:
        raise Unreadable(f"expected one percent and one count, read {pct} and {rest}")
    factor, v = 1 + pct[0] / 100, rest[0]
    var = _option_var(item)
    if not re.search(rf"\b{var} (?:hours|days|weeks|months|years|quarters) after",
                     item.stem):
        raise Unreadable(f"the stem does not say what {var} counts")
    hits = []
    for c in item.choices:
        f = fn_of(c, var)
        try:
            v0, v1, v2 = f(0.0), f(1.0), f(2.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(v1, float(v), 1e-9) and v0 != 0
                         and near(v1 / v0, float(factor), 1e-9)
                         and near(v2 / v1, float(factor), 1e-9)))
    return one_hit(item, hits, "the model that gives the printed count one period in",
                   f"; {v} at {var} = 1, growing by a factor of {factor}")


def check_exp_reach_alt1(item) -> str:
    """The amount to reach on the left; the right side grows from the amount now."""
    pct, rest = _plain_numbers(item.stem)
    if len(pct) != 1 or len(rest) != 2:
        raise Unreadable(f"expected one percent and two amounts, read {pct}, {rest}")
    factor, a, b = 1 + pct[0] / 100, min(rest), max(rest)
    hits = []
    for c in item.choices:
        if c.count("=") != 1:
            hits.append(False)
            continue
        lhs, rhs = c.split("=")
        try:
            left = float(num(lhs))
            f = fn_of(rhs.strip(), "t")
            v0, v1 = f(0.0), f(1.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(near(left, float(b), 1e-9) and near(v0, float(a), 1e-9)
                         and v0 != 0 and near(v1 / v0, float(factor), 1e-9)))
    return one_hit(item, hits, "the equation whose solution is the number of periods",
                   f"; {b} = {a}({factor})^t")


# what one unit of the model's input is, in the unit the options count in
_STEPS = [("tens of thousands of miles", 10000), ("thousands of feet", 1000),
          ("hundreds of meters", 100), ("tens of meters", 10),
          ("25-cent increases", 25), ("t hours after", 60), ("w weeks after", 7),
          ("number of years since", 12)]


def check_interpret_rate_alt1(item) -> str:
    """The base is a percent per input unit, said in the smaller unit."""
    stem = item.stem
    found = [n for phrase, n in _STEPS if phrase in stem]
    if len(found) != 1:
        raise Unreadable("the stem does not name the input's unit exactly once")
    step = found[0]
    m = re.search(rf"= ({N})\(({N})\)\^[a-z]", stem)
    if m is None:
        raise Unreadable("no printed model")
    pct = 100 * (1 - num(m.group(2)))
    hits = []
    for c in item.choices:
        amount = re.search(rf"decreases by ({N})(%?)", c)
        every = re.search(rf"(?:every|increase of) ({N}) ", c)
        if amount is None or (every is None and "each " not in c):
            raise Unreadable(f"{c!r} is not a sentence this reader decides")
        per = num(every.group(1)) if every else Q(1)
        hits.append(per == step and amount.group(2) == "%"
                    and near(num(amount.group(1)), pct))
    return one_hit(item, hits, "the loss per input unit, in the options' unit",
                   f"; {pct}% every {step}")


def check_interpret_value_alt1(item) -> str:
    """Exactly one sentence says the output is the model's value at the input."""
    m = re.search(rf"[A-Za-z]\(({N})\) (?:is approximately equal to|≈|=) ({N})",
                  item.stem)
    if m is None:
        raise Unreadable("the stem states no function value")
    t, v = num(m.group(1)), num(m.group(2))
    hits = []
    for c in item.choices:
        if any(w in c for w in ("total", "times", "%", "decreased", "increased",
                                "speed")):
            hits.append(False)
            continue
        vals = numbers_in(c)
        hits.append(len(vals) >= 2 and vals[0] == t and vals[-1] == v)
    return one_hit(item, hits, "the sentence that reads the value at the input",
                   f"; input {t}, output {v}")


def check_exp_model_easy1(item) -> str:
    """The words give a start and a factor; exactly one equation is that model."""
    start = numbers_in(item.stem)[0]
    factor = _factor_words(item.stem)
    var = _option_var(item)
    hits = _model_hits(item, start, factor, var)
    return one_hit(item, hits, "the model the printed words describe",
                   f"; {start} multiplied by {factor} each {var}")


def check_exp_evaluate_easy1(item) -> str:
    """The printed model at the stem's last number, the input it asks about."""
    m = re.search(rf"[A-Za-z]\(([a-z])\) = ({N})\(({N})\)\^([a-z])", item.stem)
    if m is None or m.group(1) != m.group(4):
        raise Unreadable("no printed model of the form F(t) = a(b)^t")
    a, b = num(m.group(2)), num(m.group(3))
    x0 = numbers_in(item.stem)[-1]
    if x0.denominator != 1:
        raise Unreadable("the input is not a whole number")
    want = a * b ** int(x0)
    all_distinct(item)
    hits = [num(c) == want for c in item.choices]
    return one_hit(item, hits, "the printed model at the printed input",
                   f"; {a}({b})^{x0} = {want}")


def check_evaluate_easy1(item) -> str:
    """The printed rule at the stem's last number."""
    m = re.search(r"([A-Za-z])\(([a-z])\) = (.+?)(?:\.\s| gives| models)", item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    var, body = m.group(2), m.group(3).strip()
    x0 = numbers_in(item.stem)[-1]
    want = value_at(body, float(x0), var)
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the printed rule at the printed input",
                   f"; {body} at {var} = {x0} is {want:g}")


def check_evaluate_easy2(item) -> str:
    """Exactly one printed point satisfies the printed rule."""
    m = re.search(r"(?:[a-z]\(x\)|y) = (.+?)(?:\s+For the function|\.\s|"
                  r"\s+in the xy-plane)", item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    body = m.group(1).strip()
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(near(value_at(body, float(x)), float(y), 1e-9))
    return one_hit(item, hits, "the point on the printed curve", f"; y = {body}")


def check_quad_feature_easy1(item) -> str:
    """The model's value at x = 0, at the moment x counts from."""
    stem = item.stem
    m = re.search(r"y = (.+?)(?= [A-Za-z]{2,}|,)", stem)
    if m is None:
        raise Unreadable("no printed model")
    c0 = value_at(m.group(1).strip(), 0.0)
    lab = re.search(r"x (?:hours|days) after (?:it opens at )?"
                    r"(\d{1,2}:00 a\.m\.|[A-Z][a-z]+ 1)(?=[,\s])", stem)
    if lab is None:
        raise Unreadable("the stem does not say when x = 0 is")
    when = lab.group(1)
    hits = []
    for c in item.choices:
        v = re.search(rf"\bwas ({N})", c)
        if v is None:
            raise Unreadable(f"{c!r} states no value")
        hits.append(c.startswith((f"At {when},", f"On {when},"))
                    and near(num(v.group(1)), c0)
                    and not re.search(r"maximum|minimum|greatest|least", c))
    return one_hit(item, hits, "the model's value at the moment x counts from",
                   f"; {c0:g} at {when}")


def check_quad_feature_easy2(item) -> str:
    """The DRAWN curve's height on the vertical axis, said as the start."""
    drawn = Figure(item.figure).at_axis()
    hits = []
    for c in item.choices:
        v = re.search(rf"\bwas ({N})", c)
        if v is None:
            raise Unreadable(f"{c!r} states no value")
        hits.append("minimum" not in c
                    and not re.search(r"\d (?:seconds|hours) after", c)
                    and near(num(v.group(1)), drawn, 1e-2))
    return one_hit(item, hits, "the drawn curve's value when x = 0",
                   f"; the picture reads {drawn:.3f}")


def check_y_intercept_easy1(item) -> str:
    """Exactly one option is (0, value of the printed rule at 0)."""
    m = re.search(r"(?:[a-z]\(x\)|y) = (.+?)(?:\s+in the xy-plane|\s+intersect|\.\s)",
                  item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    want = value_at(m.group(1).strip(), 0.0)
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(x == 0 and near(y, want))
    return one_hit(item, hits, "the point (0, f(0)) of the printed rule",
                   f"; f(0) = {want:g}")


def check_exp_steps_easy1(item) -> str:
    """The first number, multiplied by the stated factor once per step."""
    vals = numbers_in(item.stem)
    start, n = vals[0], vals[-1]
    factor = _factor_words(item.stem)
    if n.denominator != 1:
        raise Unreadable("the number of steps is not whole")
    want = start * factor ** int(n)
    all_distinct(item)
    hits = [num(c) == want for c in item.choices]
    return one_hit(item, hits, "the amount after the printed number of steps",
                   f"; {start} times {factor}^{n} = {want}")


# ------------------------------------------- wave m1: Bluebook kinds

_SUPX = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")


def _caret(text: str) -> str:
    """'128(1.6)ˣ⁻¹' -> '128(1.6)^(x-1)': a superscript exponent back into a caret."""
    m = re.search(r"ˣ([⁺⁻][⁰¹²³⁴⁵⁶⁷⁸⁹]+)?$", text)
    if m is None:
        return text
    tail = (m.group(1) or "").translate(_SUPX)
    return text[:m.start()] + (f"^(x{tail})" if tail else "^x")


def check_interpret_statement(item) -> str:
    """The one sentence that pairs the stem's input with its output."""
    stem = item.stem
    m = re.search(rf"[A-Za-z]\(({N})\) (?:is approximately equal to|=) ({N})", stem)
    if m is None:
        raise Unreadable("the stem states no function value")
    t, v = num(m.group(1)), num(m.group(2))
    if "bank account" in stem:
        y0 = int(re.search(r"years after (\d{4})", stem).group(1))
        shape = rf"^The value of the bank account is estimated to be approximately ({N}) dollars in (\d{{4}})\.$"
        want = lambda g: num(g[0]) == v and int(g[1]) == y0 + int(t)
    elif "kinetic energy" in stem:
        shape = rf"^The object traveling at ({N}) meters per second has a kinetic energy of ({N}) joules\.$"
        want = lambda g: num(g[0]) == t and num(g[1]) == v
    elif "body mass" in stem:
        shape = rf"^The predicted body mass of the animal was approximately ({N}) kg ({N}) days after it was born\.$"
        want = lambda g: num(g[0]) == v and num(g[1]) == t
    elif "area of a rectangle" in stem:
        shape = rf"^If the width of the rectangle is ({N}) ft, then the area of the rectangle is ({N}) ft²\.$"
        want = lambda g: num(g[0]) == t and num(g[1]) == v
    elif "marine mammals" in stem:
        shape = rf"^The estimated number of marine mammals in the area was ({N}) when the study began\.$"
        want = lambda g: num(g[0]) == v
    else:
        raise Unreadable("a situation this reader does not know")
    hits = []
    for c in item.choices:
        mm = re.match(shape, c.strip())
        hits.append(bool(mm) and want(mm.groups()))
    return one_hit(item, hits, "the sentence that reads the statement",
                   f"; input {t}, output {v}")


def check_graph_meaning(item) -> str:
    """What the DRAWN x-intercept, y-intercept or marked point says."""
    fig = Figure(item.figure)
    stem = item.stem
    if "x-intercept" in stem:
        pts = fig.points()
        zero = max(x for x, y in pts if y >= 0)
        hits = []
        for c in item.choices:
            m = re.search(rf"at ({N}) seconds", c)
            if m is None:
                raise Unreadable(f"{c!r} names no time")
            hits.append("hits" in c and "maximum" not in c
                        and abs(float(num(m.group(1))) - zero) < 0.08)
        return one_hit(item, hits, "the time the drawn height reaches zero",
                       f"; the picture reaches 0 at {zero:.2f}")
    if "y-intercept" in stem:
        drawn = fig.at_axis()
        hits = []
        for c in item.choices:
            m = re.search(rf"\$({N})", c)
            hits.append(bool(m) and "when it was purchased" in c and "after it" not in c
                        and "decreased" not in c and near(num(m.group(1)), drawn, 1e-2))
        return one_hit(item, hits, "the drawn value at 0 months",
                       f"; the picture reads {drawn:.2f}")
    m = re.search(rf"the point \(({N}), ({N})\)", stem)
    if m is None:
        raise Unreadable("no marked point in the stem")
    x0, y0 = num(m.group(1)), num(m.group(2))
    if abs(fig.at(float(x0)) - float(y0)) > fig.grid_y() * 0.5:
        raise AssertionError("the drawn curve does not pass through the printed point")
    hits = []
    for c in item.choices:
        vals = numbers_in(c)
        hits.append(not re.search(r"minimum|maximum", c) and len(vals) >= 2
                    and vals[0] == x0 and vals[1] == y0)
    return one_hit(item, hits, "the sentence that pairs the input with its output",
                   f"; ({x0}, {y0})")


def check_graph_read(item) -> str:
    """Where the DRAWN curve rises, where its vertex is, or what kind it is."""
    fig = Figure(item.figure)
    stem = item.stem
    if "increasing for the entire interval" in stem:
        top = fig.peak()[0]
        hits = []
        for c in item.choices:
            m = re.match(rf"From x = ({N}) to x = ({N})$", c.strip())
            if m is None:
                raise Unreadable(f"{c!r} is not an interval")
            lo, hi = float(num(m.group(1))), float(num(m.group(2)))
            hits.append(lo >= 0 and hi <= top + 0.05)
        return one_hit(item, hits, "an interval left of the drawn peak",
                       f"; the peak is at x = {top:.2f}")
    if "vertex of the graph" in stem:
        x, y = min(fig.points(), key=lambda p_: p_[1])
        hits = [point_of(c) == (Q(round(x)), Q(round(y))) for c in item.choices]
        return one_hit(item, hits, "the lowest drawn point",
                       f"; the picture bottoms out at ({x:.2f}, {y:.2f})")
    pts = sorted(fig.points())
    n = len(pts)
    a, b = pts[: n // 3], pts[-(n // 3):]

    def slope(seg):
        return (seg[-1][1] - seg[0][1]) / (seg[-1][0] - seg[0][0])
    s1, s2 = slope(a), slope(b)
    linear = abs(s1 - s2) <= 0.05 * max(abs(s1), abs(s2))
    up = pts[-1][1] > pts[0][1]
    want = f"{'Increasing' if up else 'Decreasing'} {'linear' if linear else 'exponential'}"
    hits = [c.strip() == want for c in item.choices]
    return one_hit(item, hits, "the kind and direction of the drawn curve",
                   f"; the picture is {want.lower()}")


def check_graph_values(item) -> str:
    if "How many" in item.stem or "what is the predicted number" in item.stem:
        return check_graph_context(item)
    if "y-intercept" in item.stem:
        return check_graph_intercept(item)
    return check_graph_zeros(item)


def _zeros_of(text: str) -> list:
    return [-num(m.group(2)) if m.group(1) == "+" else num(m.group(2))
            for m in re.finditer(rf"\(x ([+−-]) ({N})\)", text)]


def check_x_intercept_easy1(item) -> str:
    zs = set(_zeros_of(item.stem))
    if len(zs) != 3:
        raise Unreadable("the stem does not print three linear factors")
    all_distinct(item)
    hits = [num(c) in zs for c in item.choices]
    return one_hit(item, hits, "a zero of the printed factors", f"; zeros {sorted(zs)}")


def check_shift_graph(item) -> str:
    m = re.search(r"f\(x\) = (.+?)\. In the xy-plane", item.stem)
    k = re.search(rf"(up|down) ({N}) units", item.stem)
    if m is None or k is None:
        raise Unreadable("no printed rule or shift")
    d = float(num(k.group(2))) * (1 if k.group(1) == "up" else -1)
    hits = []
    for c in item.choices:
        ok = all(near(value_at(c, x), value_at(m.group(1), x) + d, 1e-9)
                 for x in (0.5, 1.0, 2.0, 3.0))
        hits.append(ok)
    return one_hit(item, hits, "f shifted by the printed amount", f"; shift {d:g}")


def check_y_intercept_easy2(item) -> str:
    m = re.search(r"f\(x\) = (.+?)\. What", item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    want = value_at(m.group(1), 0.0)
    hits = []
    for c in item.choices:
        x, y = point_of(c)
        hits.append(x == 0 and near(y, want))
    return one_hit(item, hits, "(0, f(0)) of the printed rule", f"; f(0) = {want:g}")


def check_factor_from_zeros(item) -> str:
    zs = {num(m.group(1)) for m in re.finditer(rf"\(({N}), 0\)", item.stem)}
    if len(zs) != 3:
        raise Unreadable("the stem does not print three points on the x-axis")
    hits = []
    for c in item.choices:
        m = re.match(rf"x ([+−-]) ({N})$", c.strip())
        if m is None:
            raise Unreadable(f"{c!r} is not a linear factor")
        z = -num(m.group(2)) if m.group(1) == "+" else num(m.group(2))
        hits.append(z in zs)
    return one_hit(item, hits, "a factor whose zero the graph passes through")


def check_solve_quadratic(item) -> str:
    stem = item.stem
    all_distinct(item)
    m = re.search(rf"[a-z]\(x\) = (x² \+ {N})\. For which value of x is [a-z]\(x\) = ({N})",
                  stem)
    if m:
        body, target = m.group(1), num(m.group(2))
        hits = [num(c) > 0 and near(value_at(body, float(num(c))), target, 1e-9)
                for c in item.choices]
        return one_hit(item, hits, "the positive solution", f"; target {target}")
    b = stem_num(stem, rf"object is ({N}) feet above")
    hits = [abs(16 * float(num(c)) ** 2 - float(b)) < 16 * 2 * 0.006 * float(num(c))
            for c in item.choices]
    return one_hit(item, hits, "the time the height reaches zero", f"; b = {b}")


def check_build_square(item) -> str:
    d = stem_num(item.stem, rf"perimeter that is ({N}) ")
    hits = [all(near(value_at(c, x), (x + float(d) / 4) ** 2) for x in (1.0, 2.0, 5.0))
            for c in item.choices]
    return one_hit(item, hits, "the area of a side grown by a quarter of the perimeter")


def check_abs_solve(item) -> str:
    m = re.search(rf"\|x − ({N})x\|\. What value of a satisfies f\(({N})\) − f\(a\) = ({N})",
                  item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    k, x1, t = (num(g) for g in m.groups())

    def f(x):
        return abs(x - k * x)
    all_distinct(item)
    hits = [f(x1) - f(num(c)) == t for c in item.choices]
    return one_hit(item, hits, "a value of a that satisfies the equation")


def check_form_shows(item) -> str:
    stem = item.stem
    m = re.search(rf"the value of ([a-z])\(({N})\) is", stem)
    if m:
        n = float(num(m.group(2)))
        texts = [_caret(c).replace(",", "") for c in item.choices]
        ref = [value_at(texts[0], x) for x in (0.0, 1.0, 2.5)]
        hits = []
        for c, t in zip(item.choices, texts):
            if not all(near(value_at(t, x), r_, 1e-9) for x, r_ in zip((0.0, 1.0, 2.5), ref)):
                raise AssertionError(f"{c!r} is not equivalent to the other options")
            coef = numbers_in(t.split("=", 1)[1])[0]
            hits.append(near(coef, value_at(t, n), 1e-9))
        return one_hit(item, hits, "the form whose coefficient is the named value")
    m = re.match(r"f\(x\) = (.+?) The function f", stem)
    if m is None:
        raise Unreadable("no printed rule")
    body = m.group(1)
    f = fn_of(body)
    vals = [f(i / 20) for i in range(-600, 601)]
    ext = max(vals) if "maximum" in stem else min(vals)
    ext = round(ext)
    hits = []
    for c in item.choices:
        if not all(near(value_at(c, x), value_at(body, x), 1e-9) for x in (0.0, 1.0, 3.0)):
            raise AssertionError(f"{c!r} is not equivalent to the printed rule")
        signed_text = re.sub(r"([−-])\s+(\d)", r"−\2", c.split("=", 1)[1])
        hits.append(any(near(v, ext, 1e-9) for v in numbers_in(signed_text)))
    return one_hit(item, hits, "the form that prints the extreme value", f"; {ext}")


def check_exp_doubling(item) -> str:
    stem = item.stem
    if "to double" in stem:
        k = stem_num(stem, rf"\^\(t/({N})\)")
        all_distinct(item)
        return one_hit(item, [num(c) == k for c in item.choices], "the doubling period")
    if "eliminated at the end of round r" in stem:
        n0 = stem_num(stem, rf"There are ({N}) players")
        hits = [near(value_at(c, 1.0, "r"), float(n0) / 2)
                and near(value_at(c, 2.0, "r"), float(n0) / 4) for c in item.choices]
        return one_hit(item, hits, "half the players lost each round")
    a = stem_num(stem, rf"initial value of \$({N})")
    k = stem_num(stem, rf"doubled every ({N}) years")
    hits = [near(value_at(c, 0.0, "t"), float(a))
            and near(value_at(c, float(k), "t"), 2 * float(a))
            and near(value_at(c, 2 * float(k), "t"), 4 * float(a)) for c in item.choices]
    return one_hit(item, hits, "the model that doubles every period")


def check_exp_fit(item) -> str:
    stem = item.stem
    var = _option_var(item)
    if item.table:
        rows = [(float(num(a)), float(num(b))) for a, b in item.table[1:]]
        hits = [all(abs(value_at(c, x, var) - y) <= 0.0051 for x, y in rows)
                for c in item.choices]
        return one_hit(item, hits, "the equation that fits every printed row")
    a0 = stem_num(stem, rf"initial balance of \$({N})")
    n = stem_num(stem, rf"after ({N}) years")
    later = stem_num(stem, rf"years is \$({N})")
    # expr.parse reads "11,200.00" as a list, not a number: drop the separators
    plain = [c.replace(",", "") for c in item.choices]
    hits = [near(value_at(c, 0.0, "t"), float(a0))
            and abs(value_at(c, float(n), "t") - float(later)) <= 0.0051
            for c in plain]
    return one_hit(item, hits, "the model through both printed balances")


def check_exp_model_alt1(item) -> str:
    start = numbers_in(item.stem)[0]
    factor = 1 + _percent(item.stem)
    hits = _model_hits(item, start, factor, _option_var(item))
    return one_hit(item, hits, "the model the printed words describe",
                   f"; {start} times {factor}")


def check_quad_constants(item) -> str:
    stem = item.stem
    if item.table:
        xs = [num(v) for v in item.table[0][1:]]
        ys = [num(v) for v in item.table[1][1:]]
        hits = [all(near(value_at(c, float(x)), float(y)) for x, y in zip(xs, ys))
                for c in item.choices]
        return one_hit(item, hits, "the equation through every printed point")
    m = re.search(rf"vertex \(({N}), ({N})\)", stem)
    all_distinct(item)
    if m:
        k = num(m.group(2))
        # opens upward (vertex below the axis, two x-intercepts): f(1) > k
        hits = [num(c) > k for c in item.choices]
        return one_hit(item, hits, "a value above the vertex", f"; k = {k}")
    zs = [num(g) for g in re.findall(rf"\(({N}), 0\)", stem)]
    S_ = sum(zs)
    hits = []
    for c in item.choices:
        a = num(c) / (1 - S_)
        hits.append(a.denominator == 1 and a >= 2)
    return one_hit(item, hits, "a + b for an integer a above 1", f"; zeros {zs}")


def check_exp_constants(item) -> str:
    p_ = re.search(rf"\^\(\(({N})/({N})\)t\)", item.stem)
    if p_ is None:
        raise Unreadable("no printed exponent")
    frac = num(p_.group(1)) / num(p_.group(2))
    all_distinct(item)
    hits = [frac * num(c) / 12 == 1 for c in item.choices]
    return one_hit(item, hits, "the months for one step of the exponent")


def _roman_parts(stem: str) -> tuple:
    m = re.search(r"I\. (.+?) II\. (.+)$", stem)
    if m is None:
        raise Unreadable("no I and II equations")
    return m.group(1).strip(), m.group(2).strip()


def _roman_hit(item, has) -> str:
    want = {(True, False): "I only", (False, True): "II only", (True, True): "I and II",
            (False, False): "Neither I nor II"}[has]
    return one_hit(item, [c.strip() == want for c in item.choices],
                   "the Roman-numeral answer the equations support", f"; {want}")


def check_exp_roman(item) -> str:
    stem = item.stem
    one, two = _roman_parts(stem)
    if "minimum value at" in stem:
        c = stem_num(stem, rf"minimum value at ({N})\?")
        xs = [i / 20 for i in range(-400, 401)]
        has = []
        for eq in (one, two):
            f = fn_of(eq)
            vals = [f(x) for x in xs]
            i = min(range(len(vals)), key=vals.__getitem__)
            has.append(0 < i < len(vals) - 1 and near(vals[i], c, 1e-6))
        return _roman_hit(item, tuple(has))
    if "maximum value" in stem:
        xs = [i / 10 for i in range(0, 600)]
        has = []
        for eq in (one, two):
            f = fn_of(eq)
            vals = [f(x) for x in xs]
            i = max(range(len(vals)), key=vals.__getitem__)
            shown = numbers_in(eq.split("=", 1)[1])
            has.append(i < len(vals) - 1 and any(near(v, vals[i], 1e-9) for v in shown))
        return _roman_hit(item, tuple(has))
    B = stem_num(stem, rf"f\(x\) = a\(({N})\^x")
    has = []
    for a_, b_ in ((2, 3), (3, 5)):
        f = lambda x: a_ * (float(B) ** x + float(B) ** b_)
        row = []
        for eq in (one, two):
            body = eq.split("=", 1)[1]
            letter = re.findall(r"\b([km])\b", body)[0]
            sub = lambda L: re.sub(rf"\b{letter}\b", f"({L})", re.sub(r"\ba\b", str(a_),
                                                                      body))
            f0, f1 = value_at(sub(0), 1.0), value_at(sub(1), 1.0)
            L = (f(1.0) - f0) / (f1 - f0)
            if not near(value_at(sub(L), 2.0), f(2.0), 1e-9):
                raise AssertionError(f"{eq!r} is not equivalent to f")
            row.append(near(f(0.0), L, 1e-9) or near(f(0.0), a_, 1e-9))
        has.append(tuple(row))
    if has[0] != has[1]:
        raise Unreadable("whether a form shows the intercept depends on a and b")
    return _roman_hit(item, has[0])


def check_radical_must(item) -> str:
    stem = item.stem
    p_ = stem_num(stem, rf"point \(({N}), 0\)")
    m = re.search(rf"f\(({N})\) ([<>]) 0", stem)
    neg = m.group(2) == "<"
    b = -p_
    samples = [-0.5, -2, -7, -30] if neg else [0.5, 2, 7, 30]

    def holds(c, a):
        t = c.strip()
        mm = re.match(rf"f\(0\) = ({N})$", t)
        if mm:
            return near(a * math.sqrt(float(b)), float(num(mm.group(1))))
        return {"a < b": a < b, "a > b": a > b, "a > 0": a > 0, "a < 0": a < 0,
                "b < 0": b < 0}[t]
    hits = [all(holds(c, a) for a in samples) for c in item.choices]
    return one_hit(item, hits, "the statement every allowed a satisfies")


def check_shift_rule(item) -> str:
    stem = item.stem
    if "x-intercepts at (a, 0)" in stem:
        zs = _zeros_of(stem.split("Function g")[0])
        s_ = stem_num(stem, rf"f\(x − ({N})\)")
        all_distinct(item)
        return one_hit(item, [num(c) == sum(z + s_ for z in zs) for c in item.choices],
                       "the sum of the shifted zeros")
    if "reach its minimum" in stem:
        body = re.match(r"f\(x\) = (.+?) The function g", stem).group(1)
        s_ = float(stem_num(stem, rf"f\(x \+ ({N})\)"))
        f = fn_of(body)
        xs = [i / 20 for i in range(-800, 801)]
        best = min(xs, key=lambda x: f(x + s_))
        all_distinct(item)
        return one_hit(item, [abs(float(num(c)) - best) < 0.02 for c in item.choices],
                       "where the shifted quadratic is least", f"; {best:.2f}")
    k = float(stem_num(stem, rf"f\(x\) \+ ({N}) is shown"))
    pts = Figure(item.figure).points()
    hits = []
    for c in item.choices:
        f = fn_of(c)
        hits.append(max(abs(f(x) + k - y) for x, y in pts) < 0.1)
    return one_hit(item, hits, "the equation whose shift is the drawn curve")


# ------------------------------------------------ wave m2: alts and medium

def check_build_square_alt1(item) -> str:
    """The only number printed is the perimeter difference; the side grows by a quarter."""
    nums = numbers_in(item.stem)
    if len(nums) != 1:
        raise Unreadable(f"expected one printed number, found {nums}")
    d = float(nums[0])
    hits = [all(near(value_at(c, x), (x + d / 4) ** 2) for x in (1.0, 2.0, 5.0))
            for c in item.choices]
    return one_hit(item, hits, "the area of a side grown by a quarter of the perimeter")


def check_graph_read_alt1(item) -> str:
    """An interval that lies wholly left of the DRAWN peak."""
    fig = Figure(item.figure)
    top = fig.peak()[0]
    hits = []
    for c in item.choices:
        m = re.match(rf"From x = ({N}) to x = ({N})$", c.strip())
        if m is None:
            raise Unreadable(f"{c!r} is not an interval")
        lo, hi = float(num(m.group(1))), float(num(m.group(2)))
        hits.append(lo >= 0 and hi <= top + 0.05)
    return one_hit(item, hits, "an interval left of the drawn peak",
                   f"; the peak is at x = {top:.2f}")


_UNITS = {("year", "month"): 12, ("day", "hour"): 24, ("hour", "minute"): 60,
          ("week", "day"): 7}


def check_exp_constants_alt1(item) -> str:
    """n short units is the time for the exponent (p/q)t to rise by 1."""
    stem = item.stem
    p_ = re.search(rf"\^\(\(({N})/({N})\)t\)", stem)
    long_ = re.search(r"\bt (year|day|hour|week)s\b", stem)
    short = re.search(r"every n (month|hour|minute|day)s\b", stem)
    if p_ is None or long_ is None or short is None:
        raise Unreadable("no printed exponent or time units")
    U = _UNITS.get((long_.group(1), short.group(1)))
    if U is None:
        raise Unreadable(f"no conversion from {long_.group(1)}s to {short.group(1)}s")
    frac = num(p_.group(1)) / num(p_.group(2))
    all_distinct(item)
    hits = [frac * num(c) / U == 1 for c in item.choices]
    return one_hit(item, hits, "the short units for one step of the exponent",
                   f"; {U} {short.group(1)}s to a {long_.group(1)}")


def check_interpret_initial_alt1(item) -> str:
    """Exactly one sentence names the value at the start, and nothing else."""
    y0 = re.search(r"(?:in|since|began in) (\d{4})", item.stem)
    y0 = y0.group(1) if y0 else None
    hits = []
    for c in item.choices:
        low = c.strip().rstrip(".").lower()
        if any(w in low for w in ("each", "percent", " after", "since", "lasted",
                                  "existed", "number of weeks", "number of months",
                                  "number of years")):
            hits.append(False)
            continue
        hits.append(" when " in low or (y0 is not None and low.endswith(f"in {y0}")))
    return one_hit(item, hits, "the sentence naming the model's value at the start")


def check_evaluate_med1(item) -> str:
    """The printed polynomial at the printed input."""
    m = re.search(r"([a-z])\(x\) = (.+?)(?:\. What|, what| What)", item.stem)
    if m is None:
        raise Unreadable("no printed rule")
    name, body = m.group(1), m.group(2).strip()
    at = re.search(rf"{name}\(({N})\)\?", item.stem) or re.search(rf"x = ({N})\?",
                                                                  item.stem)
    if at is None:
        raise Unreadable("the stem names no input")
    x0 = float(num(at.group(1)))
    want = value_at(body, x0)
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the printed rule at the printed input",
                   f"; {name}({x0:g}) = {want:g}")


def check_interpret_value_med1(item) -> str:
    """A rising model's value names the year y0 + t; a decay's names what remains."""
    stem = item.stem
    m = re.search(rf"[a-zA-Z]\(({N})\) (?:is approximately equal to|=) ({N})", stem)
    if m is None:
        raise Unreadable("the stem states no function value")
    t, v = num(m.group(1)), num(m.group(2))
    hits = []
    if "half-life" in stem or "to half its" in stem:
        for c in item.choices:
            mm = re.match(rf"^Approximately ({N}) .+ remains .+ ({N}) (?:hours|days) "
                          rf"after .+\.$", c.strip())
            hits.append(bool(mm) and num(mm.group(1)) == v and num(mm.group(2)) == t)
        return one_hit(item, hits, "the amount that remains at the input",
                       f"; {v} left at {t}")
    y0 = re.search(r"after (\d{4})", stem)
    if y0 is None:
        raise Unreadable("the stem prints no starting year")
    year_t = int(y0.group(1)) + t
    for c in item.choices:
        low = c.strip()
        bad = any(w in low for w in ("total", "times", "%"))
        mm = re.match(rf"^The .+ in (\d{{4}}) is approximately ({N})\.$", low)
        hits.append(not bad and bool(mm) and int(mm.group(1)) == year_t
                    and num(mm.group(2)) == v)
    return one_hit(item, hits, "the value in the year the input names",
                   f"; {v} in {year_t}")


def check_quad_feature_med1(item) -> str:
    """The constant term is the height at t = 0: a height, not a speed, peak or time."""
    hits = []
    for c in item.choices:
        low = c.lower()
        hits.append("height" in low and "maximum" not in low and "speed" not in low
                    and "seconds" not in low and "at the moment" in low)
    return one_hit(item, hits, "the height at the moment the object starts")


def check_exp_rate_med1(item) -> str:
    """The base is 1 plus or minus the printed percent as a decimal."""
    r = _percent(item.stem)
    if "increases by" in item.stem:
        want = 1 + r
    elif "decreases by" in item.stem:
        want = 1 - r
    else:
        raise Unreadable("the stem says neither increases nor decreases")
    all_distinct(item)
    hits = [num(c) == want for c in item.choices]
    return one_hit(item, hits, "the factor the printed percent gives", f"; a = {want}")


CHECKS = {
    "nlfunc.evaluate": check_evaluate,
    "nlfunc.exp_evaluate": check_evaluate,
    "nlfunc.solve_value": check_solve_value,
    "nlfunc.param_value": check_param_value,
    "nlfunc.y_intercept": check_y_intercept,
    "nlfunc.x_intercept": check_x_intercept,
    "nlfunc.graph_intercept": check_graph_intercept,
    "nlfunc.graph_context": check_graph_context,
    "nlfunc.graph_zeros": check_graph_zeros,
    "nlfunc.graph_equation": check_graph_equation,
    "nlfunc.exp_model": check_exp_model,
    "nlfunc.exp_period": check_exp_period,
    "nlfunc.exp_from_table": check_exp_from_table,
    "nlfunc.exp_offset": check_exp_offset,
    "nlfunc.exp_anchor": check_exp_anchor,
    "nlfunc.exp_reach": check_exp_reach,
    "nlfunc.exp_rate": check_exp_rate,
    "nlfunc.exp_two_points": check_exp_two_points,
    "nlfunc.exp_display": check_exp_display,
    "nlfunc.exp_rewrite": check_exp_rewrite,
    "nlfunc.exp_steps": check_exp_steps,
    "nlfunc.vertex_value": check_vertex_value,
    "nlfunc.vertex_symmetry": check_vertex_symmetry,
    "nlfunc.shift_max": check_shift_max,
    "nlfunc.quad_must_be_true": check_quad_must_be_true,
    "nlfunc.quad_fit": check_quad_fit,
    "nlfunc.interpret_value": check_interpret_value,
    "nlfunc.interpret_initial": check_interpret_initial,
    "nlfunc.interpret_rate": check_interpret_rate,
    "nlfunc.quad_feature": check_quad_feature,
    "nlfunc.quad_word": check_quad_word,
    "nlfunc.build_expression": check_build_expression,
    "nlfunc.factor_from_table": check_factor_from_table,
    # wave m1
    "nlfunc.exp_anchor_alt1": check_exp_anchor_alt1,
    "nlfunc.exp_reach_alt1": check_exp_reach_alt1,
    "nlfunc.interpret_rate_alt1": check_interpret_rate_alt1,
    "nlfunc.graph_context_alt1": check_graph_context,
    "nlfunc.graph_context_alt2": check_graph_context,
    "nlfunc.interpret_value_alt1": check_interpret_value_alt1,
    "nlfunc.exp_model_easy1": check_exp_model_easy1,
    "nlfunc.exp_evaluate_easy1": check_exp_evaluate_easy1,
    "nlfunc.evaluate_easy1": check_evaluate_easy1,
    "nlfunc.evaluate_easy2": check_evaluate_easy2,
    "nlfunc.quad_feature_easy1": check_quad_feature_easy1,
    "nlfunc.quad_feature_easy2": check_quad_feature_easy2,
    "nlfunc.y_intercept_easy1": check_y_intercept_easy1,
    "nlfunc.exp_steps_easy1": check_exp_steps_easy1,
    # wave m1: Bluebook kinds
    "nlfunc.interpret_statement": check_interpret_statement,
    "nlfunc.graph_meaning": check_graph_meaning,
    "nlfunc.graph_read": check_graph_read,
    "nlfunc.graph_values": check_graph_values,
    "nlfunc.evaluate_easy3": check_evaluate,
    "nlfunc.x_intercept_easy1": check_x_intercept_easy1,
    "nlfunc.shift_graph": check_shift_graph,
    "nlfunc.y_intercept_easy2": check_y_intercept_easy2,
    "nlfunc.factor_from_zeros": check_factor_from_zeros,
    "nlfunc.solve_quadratic": check_solve_quadratic,
    "nlfunc.build_square": check_build_square,
    "nlfunc.abs_solve": check_abs_solve,
    "nlfunc.form_shows": check_form_shows,
    "nlfunc.exp_doubling": check_exp_doubling,
    "nlfunc.exp_fit": check_exp_fit,
    "nlfunc.exp_model_alt1": check_exp_model_alt1,
    "nlfunc.quad_constants": check_quad_constants,
    "nlfunc.exp_constants": check_exp_constants,
    "nlfunc.exp_roman": check_exp_roman,
    "nlfunc.radical_must": check_radical_must,
    "nlfunc.shift_rule": check_shift_rule,
    # wave m2
    "nlfunc.build_square_alt1": check_build_square_alt1,
    "nlfunc.exp_model_alt1_alt1": check_exp_model_alt1,
    "nlfunc.graph_read_alt1": check_graph_read_alt1,
    "nlfunc.graph_values_alt1": check_graph_context,
    "nlfunc.exp_constants_alt1": check_exp_constants_alt1,
    "nlfunc.interpret_initial_alt1": check_interpret_initial_alt1,
    "nlfunc.evaluate_med1": check_evaluate_med1,
    "nlfunc.interpret_value_med1": check_interpret_value_med1,
    "nlfunc.quad_feature_med1": check_quad_feature_med1,
    "nlfunc.exp_rate_med1": check_exp_rate_med1,
    # meeting 2026-12-07 task 5: corrected siblings, read by their parents' checks
    "nlfunc.abs_solve_alt1": check_abs_solve,
    "nlfunc.exp_evaluate_alt1": check_evaluate,
    "nlfunc.exp_steps_alt1": check_exp_steps,
    "nlfunc.graph_context_alt3": check_graph_context,
    "nlfunc.graph_context_alt4": check_graph_context,
    "nlfunc.graph_context_alt5": check_graph_context,
    "nlfunc.solve_value_alt2": check_solve_value,
    "nlfunc.exp_constants_alt2": check_exp_constants,
    "nlfunc.x_intercept_easy1_alt1": check_x_intercept_easy1,
    "nlfunc.interpret_initial_alt2": check_interpret_initial,
}


# ---- meeting 2026-12-07 task 3: scenario siblings (families/scenario.py)
#
# The situation comes from a scenario case, so the stem's first sentences are a case's own words: the readers
# below find the printed percent, whether the sentence that carries it says the amount goes up or down, and the
# starting amount among the numbers the situation prints, and decide every option from those alone.

_UP = re.compile(r"\b(increas\w*|rais\w*|rises?|risen|rising|rose|grow\w*|grew|gains?|doubl\w*|"
                 r"go(?:es|ing|ne)? up|went up|more|greater|higher|interest|earns?|adds?|added)\b", re.I)
_DOWN = re.compile(r"\b(decreas\w*|declin\w*|fell|falls?|falling|drop\w*|los(?:e|es|ing)|lost|"
                   r"go(?:es|ing|ne)? down|went down|less|fewer|lower\w*|shrink\w*|reduc\w*|cuts?)\b", re.I)
_TIME_WORDS = ("year", "month", "week", "day", "hour", "minute")
_FITS_IN = {("year", "month"): 12, ("week", "day"): 7, ("day", "hour"): 24, ("hour", "minute"): 60}


def _sentences(stem: str) -> list:
    return re.split(r"(?<=[.?])\s+(?=[A-Z0-9“])", stem)


def _situation(stem: str, ask: str) -> str:
    """The case's sentences: everything before the template's own question sentence."""
    at = stem.find(ask)
    if at < 0:
        raise Unreadable(f"no {ask!r} in the stem")
    return stem[:at]


def _rate_sentence(text: str) -> tuple:
    """(percent as a fraction, +1 up or -1 down, the period it applies to) from the sentence with a %."""
    for s in _sentences(text):
        m = re.search(rf"({N})%", s)
        if not m:
            continue
        up, down = bool(_UP.search(s)), bool(_DOWN.search(s))
        if up == down:
            raise Unreadable(f"cannot tell whether {s!r} goes up or down")
        after = re.findall(r"\b(" + "|".join(_TIME_WORDS) + r")s?\b", s[m.end():])
        before = re.findall(r"\b(" + "|".join(_TIME_WORDS) + r")s?\b", s[:m.start()])
        period = after[0] if after else (before[-1] if before else None)
        return num(m.group(1)) / 100, (1 if up else -1), period
    raise Unreadable("the situation prints no percent")


def _amounts(text: str) -> list:
    """The amounts a situation prints: every number but the percent and a bare year."""
    out = []
    for m in re.finditer(rf"\$?({N})(%?)", text):
        if m.group(2):
            continue
        raw = m.group(1)
        if re.fullmatch(r"(19|20)\d\d", raw):
            continue
        out.append(num(raw))
    return out


def _is_model(text: str, var: str, starts, factor, every=1) -> bool:
    f = fn_of(text, var)
    try:
        v0, v1, v2 = f(0.0), f(float(every)), f(2.0 * every)
    except Exception:                                           # noqa: BLE001
        return False
    return any(near(v0, float(s), 1e-9) and near(v1, float(s) * float(factor), 1e-9)
               and near(v2, float(s) * float(factor) ** 2, 1e-9) for s in starts)


def check_exp_rate_alt1(item) -> str:
    stem = item.stem
    if "must be true" in stem:
        rising = bool(re.search(r"increases by a fixed percent", stem))
        if not rising and "decreases by a fixed percent" not in stem:
            raise Unreadable("the stem does not say which way the amount moves")
        hits = [_interval_holds(c, rising) for c in item.choices]
        return one_hit(item, hits, "the range of r that makes the model " + ("rise" if rising else "fall"))
    if "What is the value of a?" in stem:
        r, way, _ = _rate_sentence(_situation(stem, "The function f defined"))
        want = 1 + way * r
        all_distinct(item)
        hits = [near(num(c), want, 1e-9) for c in item.choices]
        return one_hit(item, hits, "the factor the printed percent multiplies by", f"; {want}")
    m = re.search(rf"= ({N})\(({N})\)\^\(m/12\)", stem)
    if m is None or "What is the value of p?" not in stem:
        raise Unreadable("no printed months model")
    base = num(m.group(2))
    if "decreases by p%" in stem:
        want = 100 * (1 - base)
    elif "increases by p%" in stem:
        want = 100 * (base - 1)
    else:
        raise Unreadable("the stem does not say which way p goes")
    all_distinct(item)
    hits = [near(num(c), want, 1e-9) for c in item.choices]
    return one_hit(item, hits, "the percent a whole year (m = 12) changes the amount by", f"; {want}")


def check_exp_model_alt2(item) -> str:
    stem = item.stem
    m = re.search(r"in terms of ([a-z]),", stem)
    if m is None:
        raise Unreadable("the stem names no input variable")
    var = m.group(1)
    text = _situation(stem, "Which equation gives y")
    r, way, _ = _rate_sentence(text)
    factor = 1 + way * r
    starts = _amounts(text)
    hits = [_is_model(c, var, starts, factor) for c in item.choices]
    return one_hit(item, hits, "the model the printed situation describes", f"; factor {factor}")


def check_exp_reach_alt2(item) -> str:
    stem = item.stem
    m = re.search(rf"Which equation can be used to find ([a-z]),.* to reach \$?({N})", stem)
    if m is None:
        raise Unreadable("no target in the stem")
    var, b = m.group(1), num(m.group(2))
    text = _situation(stem, "Which equation can be used")
    r, way, _ = _rate_sentence(text)
    if way < 0:
        raise Unreadable("a reach question needs a growing amount")
    starts = _amounts(text)
    hits = []
    for c in item.choices:
        if c.count("=") != 1:
            hits.append(False)
            continue
        lhs, rhs = c.split("=")
        try:
            left = num(lhs)
        except Unreadable:
            hits.append(False)
            continue
        hits.append(near(left, float(b), 1e-9) and _is_model(rhs, var, starts, 1 + r))
    return one_hit(item, hits, "the equation whose solution is the time to reach the target",
                   f"; {b} from {starts} at {1 + r}")


def check_exp_period_alt1(item) -> str:
    stem = item.stem
    if "Which equation defines f?" in stem:
        text = _situation(stem, "The function f gives")
        r, way, period = _rate_sentence(text)
        m = re.search(r"where x is the number of (\w+?)s? ", stem)
        if m is None or (period, m.group(1)) not in _FITS_IN:
            raise Unreadable("cannot tell how many of the counted units make one period")
        k = _FITS_IN[(period, m.group(1))]
        hits = [_is_model(c, "x", _amounts(text), 1 + way * r, k) for c in item.choices]
        return one_hit(item, hits, "the model that applies the factor once per period",
                       f"; {1 + way * r} every {k} {m.group(1)}s")
    m = re.search(rf"f\(([a-z])\) = ({N})\(({N})\)\^\1 models", stem)
    if m is None:
        raise Unreadable("no printed model to rescale")
    a, b = num(m.group(2)), num(m.group(3))
    big = re.search(rf"where {m.group(1)} is the number of (\w+?)s? ", stem)
    small = re.search(r"best models .+, where ([a-z]) is the number of (\w+?)s? ", stem)
    if big is None or small is None or (big.group(1), small.group(2)) not in _FITS_IN:
        raise Unreadable("cannot tell the two units of time")
    k = _FITS_IN[(big.group(1), small.group(2))]
    hits = [_is_model(c, small.group(1), [a], b, k) for c in item.choices]
    return one_hit(item, hits, "the model that reaches one period at the new unit's count",
                   f"; {b} every {k}")


def check_interpret_value_alt2(item) -> str:
    m = re.search(rf"“f\(({N})\) is approximately equal to ({N})”", item.stem)
    if m is None:
        raise Unreadable("the stem states no function value")
    t, v = num(m.group(1)), num(m.group(2))
    hits = []
    for c in item.choices:
        mm = re.match(rf"^({N}) \w+ .+?, .+ would be approximately ({N})\.$", c.strip())
        hits.append(bool(mm) and "by a total" not in c and num(mm.group(1)) == t
                    and num(mm.group(2)) == v)
    return one_hit(item, hits, "the sentence that reads the value at the input", f"; f({t}) = {v}")


def check_quad_feature_alt1(item) -> str:
    stem = item.stem.replace(MINUS, "-")
    if "What does the number" in stem:
        rule = re.search(r"h\(t\) = (.+?) models", stem)
        c0 = stem_num(stem, rf"What does the number ({N}) represent")
        if rule is None or not near(value_at(rule.group(1), 0.0, "t"), float(c0)):
            raise Unreadable("the asked number is not the printed constant term")
        hits = [c.strip().startswith("The initial height") for c in item.choices]
        return one_hit(item, hits, "the constant term is the starting height")
    if "from which" in stem:
        rule = re.search(r"h = (.+?) represents", stem)
        if rule is None:
            raise Unreadable("no printed height model")
        c0 = value_at(rule.group(1), 0.0, "t")
        all_distinct(item)
        hits = [near(num(x), c0) for x in item.choices]
        return one_hit(item, hits, "the constant term of the printed model", f"; it is {c0:g}")
    if "y-intercept of the graph of this equation" in stem:
        rule = re.search(r"y = (.+?) models", stem)
        if rule is None:
            raise Unreadable("no printed height model")
        h0 = value_at(rule.group(1), 0.0)
        hits = []
        for c in item.choices:
            mm = re.match(rf"^The .+ was ({N}) (?:feet|foot|meters?) high at the moment of launch\.$",
                          c.strip())
            hits.append(bool(mm) and near(num(mm.group(1)), h0))
        return one_hit(item, hits, "the model's height at x = 0", f"; {h0:g}")
    if "vertex of the graph" in stem:
        rule = re.search(r"h\(x\) = (.+?) gives", stem)
        cap = stem_num(stem, rf"0 ≤ x ≤ ({N})")
        if rule is None:
            raise Unreadable("no printed height model")
        _, top = _extreme(rule.group(1), 0.0, float(cap), True)
        hits = []
        for c in item.choices:
            mm = re.match(rf"^The greatest height of .+ was ({N}) (?:feet|foot)\.$", c.strip())
            hits.append(bool(mm) and near(num(mm.group(1)), top, 1e-6))
        return one_hit(item, hits, "the greatest value the printed rule takes", f"; {top:g}")
    if "positive x-intercept" in stem:
        hits = [c.strip().startswith("The time at which") and c.strip().endswith(" lands")
                for c in item.choices]
        return one_hit(item, hits, "an x-intercept is where the height is zero")
    raise Unreadable("not a frame this reader knows")


CHECKS.update({
    "nlfunc.exp_rate_alt1": check_exp_rate_alt1,
    "nlfunc.exp_model_alt2": check_exp_model_alt2,
    "nlfunc.exp_reach_alt2": check_exp_reach_alt2,
    "nlfunc.exp_period_alt1": check_exp_period_alt1,
    "nlfunc.interpret_value_alt2": check_interpret_value_alt2,
    "nlfunc.quad_feature_alt1": check_quad_feature_alt1,
    "nlfunc.graph_context_alt6": check_graph_context,
})

# ==== task 3 wave 2 readers, section W2 (lead writer: scenario2.py) BEGIN
# (edit only inside your own section; re-read the file right before each edit)

def _w2_interpret_rate(item) -> str:
    """Only the percent, attached to the number of small units that make one unit of the input, is true."""
    m = re.search(rf"f\(([a-z])\) = ({N})\(({N})\)\^\1 models .+, where \1 is the number of (\w+?)s? ", item.stem)
    if m is None:
        raise Unreadable("no printed model")
    b, big = num(m.group(3)), m.group(4)
    hits = []
    for c in item.choices:
        mm = re.match(rf"^An? (increase|decrease) of ({N})(%?) in .+ (?:each (\w+)|every ({N}) (\w+?)s)$",
                      c.strip())
        if mm is None:
            raise Unreadable(f"{c!r} is not a change statement")
        small = mm.group(4) or mm.group(6)
        n = 1 if mm.group(4) else num(mm.group(5))
        if (big, small) not in _FITS_IN:
            raise Unreadable(f"cannot convert {small} to {big}")
        k = _FITS_IN[(big, small)]
        if not mm.group(3):
            hits.append(False)           # a fixed amount each step is never an exponential's change
            continue
        sign = 1 if mm.group(1) == "increase" else -1
        factor = float(b) ** (float(n) / k)
        hits.append(near(factor, 1 + sign * float(num(mm.group(2))) / 100, 1e-9))
    return one_hit(item, hits, "the percent that belongs to one unit of the input", f"; base {b} per {big}")


def _w2_graph_meaning(item) -> str:
    fig = Figure(item.figure)
    if "x-intercept" in item.stem:
        zero = max(x for x, y in fig.points() if y >= 0)
        hits = []
        for c in item.choices:
            mm = re.search(rf" ({N}) seconds? after launch", c)
            if mm is None:
                raise Unreadable(f"{c!r} names no time")
            hits.append(" lands " in c and abs(float(num(mm.group(1))) - zero) < 0.08)
        return one_hit(item, hits, "the time the drawn height reaches zero", f"; the picture reaches 0 at {zero:.2f}")
    drawn = fig.at_axis()
    hits = []
    for c in item.choices:
        mm = re.match(rf"^The model estimates ({N}) for ", c.strip())
        hits.append(bool(mm) and near(num(mm.group(1)), drawn, 1e-3) and not re.search(r"\d \w+ after ", c))
    return one_hit(item, hits, "the drawn value where x = 0", f"; the picture reads {drawn:g}")


CHECKS.update({
    "nlfunc.interpret_rate_alt2": _w2_interpret_rate,
    "nlfunc.graph_meaning_alt1": _w2_graph_meaning,
})
# ==== task 3 wave 2 readers, section W2 END


# ==== task 3 wave 2 readers, section W2X (scenario2_exp.py) BEGIN
# (edit only inside your own section; re-read the file right before each edit)
#
# families/scenario2_exp.py: exp_fit_alt1, interpret_initial_alt3, exp_steps_alt2. Every option is decided from
# the printed page: a table's rows (to the rounding they are printed at), the values f(0) and f(n) a stem
# states, a printed model, or a case's own percent sentence and starting amount (wave 1's readers above).

def _w2x_places(text: str) -> int:
    t = str(text).replace(",", "")
    return len(t.split(".")[1]) if "." in t else 0


def _w2x_through(text: str, var: str, points: list, tol: float) -> bool:
    """The printed equation takes each (input, value) to within tol."""
    for x, y in points:
        got = defined_at(text, float(x), var)
        if got is None or abs(got - float(y)) > tol:
            return False
    return True


def _w2x_check_exp_fit(item) -> str:
    stem = item.stem
    if item.table:
        var = item.table[0][0]
        rows = [(num(x), num(y)) for x, y in item.table[1:]]
        tol = 0.5 * 10.0 ** -max(_w2x_places(y) for _, y in item.table[1:]) + 1e-9
        hits = [_w2x_through(c, var, rows, tol) for c in item.choices]
        return one_hit(item, hits, "the model through every printed row, to its rounding", f"; rows {rows}")
    m = re.search(rf"f\(0\) = ({N}) and f\((\d+)\) (=|is approximately) ({N})\. Which equation", stem)
    v = re.search(r"where ([a-z]) is ", stem)
    if m is None or v is None:
        raise Unreadable("the stem states no start and later value")
    a, n, later = num(m.group(1)), int(m.group(2)), num(m.group(4))
    tol = (0.5 * 10.0 ** -_w2x_places(m.group(4)) if m.group(3) != "=" else 0.0) + 1e-6
    hits = [_w2x_through(c, v.group(1), [(0, a), (n, later)], tol) for c in item.choices]
    return one_hit(item, hits, "the model through f(0) and the later value", f"; f(0) = {a}, f({n}) ≈ {later}")


def _w2x_check_interpret_initial(item) -> str:
    stem = item.stem
    m = re.search(rf"f\(([a-z])\) = ({N})\(({N})\)\^\1 (?:models|gives|estimates) (.+?), where \1 is (.+?)"
                  rf"(?: and (?:0 ≤ )?\1 ≤ ({N}))?\. ", stem)
    if m is None:
        raise Unreadable("no printed model")
    v, a, b = m.group(1), num(m.group(2)), num(m.group(3))
    td = m.group(5).rstrip(",")
    tm = re.fullmatch(r"the number of (\w+) after (.+)", td)
    if tm is None:
        raise Unreadable(f"the input is not counted from a stated moment: {td!r}")
    rest = re.escape(tm.group(2))
    at_start = rf"(?:in|at the time of|when) {rest}"         # the moment the input counts from: input 0

    def f(t):
        return a * b ** t

    hits = []
    if "y-intercept" in stem:
        for c in item.choices:
            c = c.strip()
            at = re.fullmatch(rf"The model's estimate of .+ ({at_start}|({N}) \w+ after {rest}) is ({N})\.", c)
            ext = re.fullmatch(rf"The model's (least|greatest) estimate of .+ for 0 ≤ x ≤ ({N}) is ({N})\.", c)
            if at:                      # the value at one input, named in the situation's words
                x = num(at.group(2)) if at.group(2) else 0
                hits.append(abs(f(x) - num(at.group(3))) < Q(1, 2) and x == 0)
            elif ext:                   # a true least or greatest value would also be a true statement: decide it
                cap = num(ext.group(2))
                pick_ = min if ext.group(1) == "least" else max
                hits.append(abs(pick_(f(0), f(cap)) - num(ext.group(3))) < Q(1, 2))
            else:
                raise Unreadable(f"an option of no known shape: {c!r}")
        return one_hit(item, hits, "the statement about the model's value at x = 0", f"; f(0) = {a}")
    asked = stem_num(stem, rf"interpretation of (?:the number )?({N}) in this context")
    if asked != a:
        raise Unreadable("the asked number is not the printed coefficient")
    for c in item.choices:
        c = c.strip()
        first = re.search(r"^The (increase|decrease) in .+ over the first \w+$", c)
        pct = re.search(rf"^The percent (increase|decrease) in .+ (each \w+|every ({N}) \w+)$", c)
        later = re.search(rf" ({N}) \w+ after {rest}$", c)
        if first:                       # the change over the first period
            hits.append(abs(f(1) - f(0)) == asked)
        elif pct:                       # a percent change, per period or over a span
            span = num(pct.group(3)) if pct.group(3) else 1
            hits.append(100 * abs(b ** int(span) - 1) == asked)
        elif c == td[:1].upper() + td[1:] or re.search(rf" {v} \w+ after {rest}$", c):
            hits.append(False)          # the input itself, or the value at an unnamed input
        elif later:                     # the value a stated number of periods in
            hits.append(f(num(later.group(1))) == asked)
        elif re.search(rf" {at_start}$", c):
            hits.append(f(0) == asked)  # the value at the moment the input counts from
        else:
            raise Unreadable(f"an option of no known shape: {c!r}")
    return one_hit(item, hits, "the statement the coefficient makes true (the value at 0)", f"; {a}")


def _w2x_check_exp_steps(item) -> str:
    stem = item.stem
    if item.table:
        var = item.table[0][0]
        rows = [(int(num(x)), num(y)) for x, y in item.table[1:]]
        (x1, y1), (_, y2), (_, y3) = rows
        if y2 * y2 != y1 * y3:
            raise Unreadable("the printed rows do not change by one factor")
        step = y2 / y1
        m = re.search(rf"would y be approximately ({N})\?", stem)
        if m is None:
            raise Unreadable("no printed target")
        target, tol = num(m.group(1)), Q(1, 2 * 10 ** _w2x_places(m.group(1)))
        reach = [x1 + k for k in range(60) if abs(y1 * step ** k - target) <= tol]
        if len(reach) != 1:
            raise Unreadable(f"{len(reach)} inputs give the printed target")
        hits = []
        for c in item.choices:
            mm = re.fullmatch(rf"{var} = ({N})", c.strip())
            if mm is None:
                raise Unreadable(f"an option of no known shape: {c!r}")
            hits.append(num(mm.group(1)) == reach[0])
        return one_hit(item, hits, "the input at which the table's factor reaches the target", f"; {reach[0]}")
    m = re.search(rf"What is the value of f\(({N})\)\?", stem)
    if m is None:
        raise Unreadable("no asked input")
    n = int(num(m.group(1)))
    text = _situation(stem, "Let f(")
    r, way, _ = _rate_sentence(text)
    wants = {s * (1 + way * r) ** n for s in _amounts(text)}
    if item.fmt == "spr":
        got = num(item.answer)
        assert got in wants, f"the grid-in key {got} is not the start times the factor {n} times ({wants})"
        return "the grid-in key is the printed start multiplied by the factor once per period"
    all_distinct(item)
    hits = [num(c) in wants for c in item.choices]
    return one_hit(item, hits, "the printed start multiplied by the factor once per period", f"; {wants}")


CHECKS.update({
    "nlfunc.exp_fit_alt1": _w2x_check_exp_fit,
    "nlfunc.interpret_initial_alt3": _w2x_check_interpret_initial,
    "nlfunc.exp_steps_alt2": _w2x_check_exp_steps,
})
# ==== task 3 wave 2 readers, section W2X END


# ==== task 3 wave 2 readers, section W2M (scenario2_motion.py) BEGIN
# (edit only inside your own section; re-read the file right before each edit)

_W2M_UNIT = r"(?:feet|foot)"


def _w2m_vertex_time(item) -> str:
    """nlfunc.vertex_value_alt1: the time the printed height model turns, found by search. The question must
    ask for that time; in the standard-form frame the situation's two printed numbers must be the model's
    value and slope at launch."""
    stem = item.stem
    m = re.search(r"h\(t\) = (.+?) models the height, in feet, of ", stem)
    if m is not None:
        body = m.group(1).replace("t", "x")
        if not re.search(r"at what time t, in seconds after launch, does .+ reach the greatest height\?$", stem):
            raise Unreadable("the question does not ask for the time of the greatest height")
    else:
        m = re.search(r"The equation y = (.+?) models the height y, in feet, of ", stem)
        if m is None:
            raise Unreadable("no printed height model")
        body = m.group(1)
        if not stem.endswith("at what value of x is the maximum of the graph?"):
            raise Unreadable("the question does not ask where the maximum is")
        f = fn_of(body)
        start, slope = f(0.0), (f(1e-3) - f(-1e-3)) / 2e-3
        said = _amounts(_situation(stem, "The equation y ="))
        if not any(near(s, start) for s in said) or not any(near(s, slope, 1e-6) for s in said):
            raise AssertionError(f"the situation does not print the model's launch height {start:g} and "
                                 f"speed {slope:g}: {said}")
    arg, top = _extreme(body, 0.0, 60.0, True)
    all_distinct(item)
    hits = [near(num(c), arg, 1e-6) for c in item.choices]
    return one_hit(item, hits, "where the printed height model turns", f"; at {arg:g}, height {top:g}")


def _w2m_fit_height(item) -> str:
    """nlfunc.quad_fit_alt1: the parabola through the printed start with its vertex at the printed peak,
    read at the printed later time. A grid-in's answer must be that number; an MCQ has it once, as the key."""
    stem = item.stem
    y0 = stem_num(stem, rf"an initial height of ({N}) {_W2M_UNIT} and that")
    h = stem_num(stem, rf"that, ({N}) seconds? after launch, .+ reaches a maximum height")
    k = stem_num(stem, rf"reaches a maximum height of ({N}) {_W2M_UNIT}\.")
    t = stem_num(stem, rf"what is the height, in feet, of .+ ({N}) seconds? after launch\?$")
    if h <= 0 or t <= h:
        raise Unreadable("the asked time is not after the printed peak")
    a = (y0 - k) / h ** 2
    want = k + a * (t - h) ** 2
    if item.fmt == "spr":
        if num(item.answer) != want:
            raise AssertionError(f"the grid-in answer {item.answer} is not the height at t = {t}, {want}")
        return "the fitted parabola's value at the printed time (grid-in)"
    all_distinct(item)
    hits = [num(c) == want for c in item.choices]
    return one_hit(item, hits, "the fitted parabola's value at the printed time", f"; a = {a}, height = {want}")


CHECKS.update({
    "nlfunc.vertex_value_alt1": _w2m_vertex_time,
    "nlfunc.quad_fit_alt1": _w2m_fit_height,
})
# ==== task 3 wave 2 readers, section W2M END


# ==== task 3 wave 3 readers, section W3B (scenario_w3.py) BEGIN
# (edit only inside your own section; re-read the file right before each edit)

def _w3b_exp_evaluate(item) -> str:
    """nlfunc.exp_evaluate_easy1_alt1: the printed model at the input the question names, either as 'when t = n'
    or as 'n years after X' where the model's t is 'the number of years after X'."""
    stem = item.stem
    m = re.search(rf"f\(([a-z])\) = ({N})\(({N})\)\^([a-z]) models ", stem)
    if m is None or m.group(1) != m.group(4):
        raise Unreadable("no printed model f(t) = a(b)^t")
    var, a, b = m.group(1), num(m.group(2)), num(m.group(3))
    ask = stem[stem.rfind("According to the model, what "):]
    w = re.search(rf"when {var} = ({N})\?$", ask)
    if w is not None:
        n = num(w.group(1))
    else:
        w = re.search(rf"\b({N}) (\w+?)s? (after .+)\?$", ask)
        if w is None:
            raise Unreadable("the question names no input")
        n = num(w.group(1))
        if not re.search(rf"where {var} is the number of {w.group(2)}s {re.escape(w.group(3))}\.", stem):
            raise Unreadable("the asked moment is not counted the way the model's input is")
    if n.denominator != 1:
        raise Unreadable("the input is not a whole number")
    want = a * b ** int(n)
    all_distinct(item)
    hits = [num(c) == want for c in item.choices]
    return one_hit(item, hits, "the printed model at the asked input", f"; {a}({b})^{n} = {want}")


def _w3b_exp_anchor(item) -> str:
    """nlfunc.exp_anchor_alt2: the one model that gives the printed value one period in and changes by the
    printed percent each period."""
    stem = item.stem
    m = re.search(rf"A model predicts an? ({N})% (increase|decrease) each (\w+) in .+?, with a value of "
                  rf"\$?({N})\b.*? one (\w+) ", stem)
    if m is None or m.group(3) != m.group(5):
        raise Unreadable("no printed percent per period and value one period in")
    factor = 1 + (1 if m.group(2) == "increase" else -1) * num(m.group(1)) / 100
    v = num(m.group(4))
    t = re.search(r"in terms of ([a-z]), the number of (\w+?)s ", stem)
    if t is None or t.group(2) != m.group(3):
        raise Unreadable("the model's input does not count the printed period")
    var = t.group(1)
    hits = []
    for c in item.choices:
        f = fn_of(c.split("=", 1)[1], var)
        try:
            v0, v1, v2 = f(0.0), f(1.0), f(2.0)
        except Exception:                                       # noqa: BLE001
            hits.append(False)
            continue
        hits.append(bool(v0 != 0 and near(v1, float(v), 1e-9) and near(v1 / v0, float(factor), 1e-9)
                         and near(v2 / v1, float(factor), 1e-9)))
    return one_hit(item, hits, "the model through the printed value one period in",
                   f"; {v} at {var} = 1, factor {factor}")


def _w3b_y_intercept(item) -> str:
    """nlfunc.y_intercept_easy2_alt2: a grid-in's answer is the printed coefficient (a^0 = 1 at x = 0); the
    multiple-choice frame is the parent's, read by the parent's reader."""
    if item.fmt != "spr":
        return check_y_intercept_easy2(item)
    m = re.search(rf"The equation y = ({N})\(a\)\^x, where a is a positive constant", item.stem)
    if m is None or not item.stem.endswith("what is the value of y when x = 0?"):
        raise Unreadable("no printed y = A(a)^x asked at x = 0")
    want = num(m.group(1))
    if num(item.answer) != want:
        raise AssertionError(f"the grid-in answer {item.answer} is not the value at x = 0, {want}")
    return "the printed coefficient, the value at x = 0 (grid-in)"


def _w3b_build_expression(item) -> str:
    """nlfunc.build_expression_alt1: the other factor of the printed area, or height × length × width with
    the width the printed amount less than the length x."""
    stem = item.stem
    if "Which expression represents the length" in stem:
        d = stem_num(stem, rf"the expression w\(w \+ ({N})\), where w is (?:its|the) width")
        hits = [agree(c, f"w + {d}", variables=("w",)) for c in item.choices]
        return one_hit(item, hits, "the other factor of the printed area")
    h = stem_num(stem, rf"right rectangular prism with a (?:height|depth) of ({N}) ")
    d = stem_num(stem, rf"is x \w+, which is ({N}) \w+ more than its width\.")
    if not re.search(r"Which function V gives the volume, in cubic \w+, of .+ in terms of its length\?$", stem):
        raise Unreadable("the question does not ask for the volume in terms of the length")
    hits = [agree(c.split("=", 1)[1], f"{h}*x*(x - {d})") for c in item.choices]
    return one_hit(item, hits, "height times length times width", f"; h = {h}, width x - {d}")


CHECKS.update({
    "nlfunc.exp_evaluate_easy1_alt1": _w3b_exp_evaluate,
    "nlfunc.exp_anchor_alt2": _w3b_exp_anchor,
    "nlfunc.y_intercept_easy2_alt2": _w3b_y_intercept,
    "nlfunc.build_expression_alt1": _w3b_build_expression,
})
# ==== task 3 wave 3 readers, section W3B END


# ==== task 5 second batch (families/fixes_t5.py)

def check_y_intercept_easy2_alt3(item) -> str:
    """The parent's reading, (0, f(0)) of the printed rule, and the key is not the one option whose number the
    rule does not print: some wrong option is a number the student has to compute too. A negative coefficient
    prints bare, as the SAT prints it."""
    if item.fmt != "mcq":
        raise Unreadable("the grid-in frame prints no options")
    what = check_y_intercept_easy2(item)
    if re.search(r"= \((?:−|-)\d+\)\(", item.stem):
        raise AssertionError("the negative coefficient is printed in parentheses")
    rule = re.search(r"f\(x\) = (.+?)\. What", item.stem).group(1)
    shown = {v for t in re.findall(r"\d+", rule) for v in (num(t), -num(t))}
    off = [i for i, c in enumerate(item.choices) if point_of(c)[1] not in shown]
    if off == [keyed(item)]:
        raise AssertionError("the key is the only option whose number the rule does not print")
    return what + "; a wrong option is not printed in the rule either"


CHECKS["nlfunc.y_intercept_easy2_alt3"] = check_y_intercept_easy2_alt3


# Templates that only ever answer with a grid-in: there is no option set to
# read back, and saying so is better than a silent pass.
GRID_ONLY = ["nlfunc.abs_value", "nlfunc.exp_power_table", "nlfunc.zeros_constant",
             "nlfunc.factored_param", "nlfunc.y_intercept_easy2_alt1",
             "nlfunc.solve_value_alt1"]


# --------------------------------------------------- proving it can fail

def broken(item, **changes):
    """A copy of a finished item with something wrong done to it."""
    bad = copy.deepcopy(item)
    for k, v in changes.items():
        setattr(bad, k, v)
    return bad


def first(name, want=lambda it: True):
    for seed in range(600):
        try:
            item = generate(name, seed)
        except ItemError:
            continue
        if item.fmt == "mcq" and want(item):
            return item
    raise RuntimeError(f"no usable {name} item to break")


def selftest() -> int:
    """A check nobody has seen fail is worth nothing.

    Six faults, one of each kind the assertions are for (wave m1 adds two
    more, for its own readers): the same model
    written a second way, an equivalent rewriting of an exponential's base, the
    right answer under the wrong letter, a figure spliced in from another item,
    a distractor moved inside what the picture can resolve, and a sentence
    given the other number the item prints.
    """
    cases = []

    # 1. a second correct answer: the key's own model, written as a fraction
    item = first("nlfunc.exp_model")
    i = keyed(item)
    lhs, rhs = item.choices[i].split("=", 1)
    m = re.match(rf"\s*({N})\(({N})\)\^([a-z])\s*$", rhs)
    if m is None:
        raise RuntimeError("could not rewrite the exponential model")
    a, b, var = num(m.group(1)), num(m.group(2)), m.group(3)
    twin = list(item.choices)
    twin[(i + 1) % 4] = f"{lhs}= {a}({b.numerator}/{b.denominator})^{var}"
    cases.append(("a second correct answer, the same model written as a fraction",
                  broken(item, choices=twin), check_exp_model))

    # 2. the key restated with its base and exponent scaled together
    item = first("nlfunc.exp_period", lambda it: "quarter years" in it.stem
                 or "months" in it.stem)
    i = keyed(item)
    lhs, rhs = item.choices[i].split("=", 1)
    m = re.match(rf"\s*({N})\(({N})\)\^\(([a-z])/({N})\)\s*$", rhs)
    if m is None:
        raise RuntimeError("could not rewrite the rescaled model")
    head, base, var, k = m.group(1), m.group(2), m.group(3), m.group(4)
    twin = list(item.choices)
    twin[(i + 2) % 4] = f"{lhs}= {head}(({base})^(1/{k}))^{var}"
    cases.append(("the key rewritten with the root taken into the base",
                  broken(item, choices=twin), check_exp_period))

    # 3. the right answer under the wrong letter
    item = first("nlfunc.evaluate")
    other = "ABCD"[(keyed(item) + 2) % 4]
    cases.append(("the key under the wrong letter",
                  broken(item, answer=other), check_evaluate))

    # 4. a figure spliced in from another item: the options no longer describe
    #    the curve that is drawn
    a = first("nlfunc.graph_intercept", lambda it: it.figure is not None)
    other_fig = next(it.figure for it in
                     (generate("nlfunc.graph_intercept", s) for s in range(1, 600))
                     if it.figure and it.figure != a.figure
                     and it.fmt == "mcq")
    cases.append(("a figure spliced in from another item",
                  broken(a, figure=other_fig), check_graph_intercept))

    # 5. a distractor moved to inside what the chart can resolve: three fifths
    #    of a gridline from the key, which no reader of the picture can separate
    item = first("nlfunc.graph_context", lambda it: "How many" in it.stem)
    i = keyed(item)
    grid = Figure(item.figure).grid_y()
    twin = list(item.choices)
    twin[(i + 1) % 4] = f"{int(num(item.choices[i]) + round(0.6 * grid)):,}"
    cases.append(("a distractor moved inside what the chart can resolve",
                  broken(item, choices=twin), check_graph_context))

    # 6. a sentence given the item's other printed number
    item = first("nlfunc.interpret_rate")
    i = keyed(item)
    twin = list(item.choices)
    other = (i + 1) % 4
    twin[other] = item.choices[i]
    twin[other] = twin[other].replace("brachiopod", "coral")
    cases.append(("the key repeated under another species name",
                  broken(item, choices=twin), check_interpret_rate))

    # 7. wave m1: the key's equation restated with the factor written as 1 + r
    item = first("nlfunc.exp_reach_alt1")
    i = keyed(item)
    m = re.match(rf"\s*({N}) = ({N})\(({N})\)\^t\s*$", item.choices[i])
    if m is None:
        raise RuntimeError("could not rewrite the reach equation")
    rate = num(m.group(3)) - 1
    twin = list(item.choices)
    twin[(i + 1) % 4] = f"{m.group(1)} = {m.group(2)}(1 + {float(rate):g})^t"
    cases.append(("a second correct equation, the factor written as 1 + r",
                  broken(item, choices=twin), check_exp_reach_alt1))

    # 8. wave m1: a figure spliced in from another drawn y-intercept item
    a = first("nlfunc.quad_feature_easy2")
    other_fig = next(it.figure for it in
                     (generate("nlfunc.quad_feature_easy2", s) for s in range(1, 600))
                     if it.figure and Figure(it.figure).at_axis() !=
                     Figure(a.figure).at_axis())
    cases.append(("a drawn y-intercept figure spliced in from another item",
                  broken(a, figure=other_fig), check_quad_feature_easy2))

    # 9. wave m2: a second sentence that names the right year and value
    item = first("nlfunc.interpret_value_med1", lambda it: "half" not in it.stem)
    i = keyed(item)
    twin = list(item.choices)
    twin[(i + 1) % 4] = item.choices[i].replace("The estimated", "The predicted") \
        .replace("The modeled", "The predicted")
    cases.append(("a second sentence naming the right year and value",
                  broken(item, choices=twin), check_interpret_value_med1))

    # 10. wave m2: the period key under the wrong letter
    item = first("nlfunc.exp_constants_alt1")
    cases.append(("the period key under the wrong letter",
                  broken(item, answer="ABCD"[(keyed(item) + 1) % 4]),
                  check_exp_constants_alt1))

    # 11. wave m2: a rising-interval figure spliced in from an item with a later peak
    a = first("nlfunc.graph_read_alt1", lambda it: it.params["h"] == 1)
    other_fig = next(it.figure for it in
                     (generate("nlfunc.graph_read_alt1", s) for s in range(1, 600))
                     if it.params["h"] == 2)
    cases.append(("a drawn height with a later peak spliced in",
                  broken(a, figure=other_fig), check_graph_read_alt1))

    # 12. wave m2: a polynomial value under the wrong letter
    item = first("nlfunc.evaluate_med1")
    cases.append(("a polynomial value under the wrong letter",
                  broken(item, answer="ABCD"[(keyed(item) + 3) % 4]),
                  check_evaluate_med1))

    # 13. task 3: a scenario model's key written a second way (the factor as a fraction)
    item = first("nlfunc.exp_model_alt2")
    i = keyed(item)
    m = re.match(rf"\s*y = ({N})\(({N})\)\^([a-z])\s*$", item.choices[i])
    if m is None:
        raise RuntimeError("could not rewrite the scenario model")
    b = num(m.group(2))
    twin = list(item.choices)
    twin[(i + 1) % 4] = f"y = {m.group(1)}({b.numerator}/{b.denominator})^{m.group(3)}"
    cases.append(("a scenario model's key written a second time as a fraction",
                  broken(item, choices=twin), check_exp_model_alt2))

    # 14. task 3: a launched object's chart spliced in from a draw with another starting height
    a = first("nlfunc.graph_context_alt6", lambda it: "moment of launch" in it.stem)
    other_fig = next(it.figure for it in
                     (generate("nlfunc.graph_context_alt6", s) for s in range(1, 600))
                     if "moment of launch" in it.stem
                     and abs(Figure(it.figure).at_axis() - Figure(a.figure).at_axis()) > 1)
    cases.append(("a launch chart spliced in from another draw",
                  broken(a, figure=other_fig), check_graph_context))

    # 15. task 3: the scenario rate key under the wrong letter
    item = first("nlfunc.exp_rate_alt1", lambda it: "value of a?" in it.stem)
    cases.append(("a scenario growth factor under the wrong letter",
                  broken(item, answer="ABCD"[(keyed(item) + 1) % 4]), check_exp_rate_alt1))

    # ==== task 3 wave 2 selftest faults, section W2 BEGIN
    # task 3 wave 2: the scaled-rate key restated for a single small unit in a second option
    item = first("nlfunc.interpret_rate_alt2")
    i = keyed(item)
    twin = list(item.choices)
    twin[(i + 1) % 4] = re.sub(r"every ([\d,]+) (\w+?)s$", r"each \2", item.choices[i])
    twin[(i + 2) % 4] = item.choices[i]
    cases.append(("the scaled-rate key printed twice",
                  broken(item, choices=twin), _w2_interpret_rate))
    # ==== task 3 wave 2 selftest faults, section W2 END
    # ==== task 3 wave 2 selftest faults, section W2X BEGIN
    # task 3 wave 2 (W2X): a scenario grid-in keyed with one of its own named wrong values (the decrease or
    # increase applied only once); main() reads multiple-choice items only, so this is where the grid-in reader
    # is seen to fail
    w2x_item = None
    for w2x_seed in range(600):
        try:
            w2x_it = generate("nlfunc.exp_steps_alt2", w2x_seed)
        except ItemError:
            continue
        if w2x_it.fmt == "spr" and w2x_it.spr_mistakes:
            w2x_item = w2x_it
            break
    if w2x_item is None:
        raise RuntimeError("no usable nlfunc.exp_steps_alt2 grid-in to break")
    cases.append(("a scenario grid-in keyed with a named wrong value",
                  broken(w2x_item, answer=w2x_item.spr_mistakes[0].value.gridin()), _w2x_check_exp_steps))
    # ==== task 3 wave 2 selftest faults, section W2X END
    # ==== task 3 wave 2 selftest faults, section W2M BEGIN
    # task 3 wave 2 (W2M): a launched object's grid-in answer replaced by the greatest height the stem prints
    w2m_item = next(it for it in (generate("nlfunc.quad_fit_alt1", s) for s in range(200)) if it.fmt == "spr")
    w2m_top = stem_num(w2m_item.stem, rf"maximum height of ({N}) (?:feet|foot)\.")
    cases.append(("a launched object's grid-in answer replaced by its greatest height",
                  broken(w2m_item, answer=str(w2m_top)), _w2m_fit_height))
    # ==== task 3 wave 2 selftest faults, section W2M END
    # ==== task 3 wave 3 selftest faults, section W3B BEGIN
    # task 3 wave 3 (W3B): a box's volume key written a second time, multiplied out
    w3b_item = first("nlfunc.build_expression_alt1", lambda it: "right rectangular prism" in it.stem)
    w3b_h = stem_num(w3b_item.stem, rf"prism with a (?:height|depth) of ({N}) ")
    w3b_d = stem_num(w3b_item.stem, rf"which is ({N}) \w+ more than its width")
    w3b_twin = list(w3b_item.choices)
    w3b_twin[(keyed(w3b_item) + 1) % 4] = f"V(x) = {w3b_h}x² {MINUS} {w3b_h * w3b_d}x"
    cases.append(("a box's volume key written a second time, multiplied out",
                  broken(w3b_item, choices=w3b_twin), _w3b_build_expression))
    # task 3 wave 3 (W3B): a starting-value grid-in keyed with its named wrong value, a^0 = 1
    w3b_spr = next(it for it in (generate("nlfunc.y_intercept_easy2_alt2", s) for s in range(200))
                   if it.fmt == "spr")
    cases.append(("a starting-value grid-in keyed with a^0 = 1",
                  broken(w3b_spr, answer="1"), _w3b_y_intercept))
    # ==== task 3 wave 3 selftest faults, section W3B END
    # task 5 second batch: the y-intercept sibling with its computed slip swapped back for a printed number, as the
    # parent offered, so the key is again the only option not printed in the rule
    t5b_item = first("nlfunc.y_intercept_easy2_alt3")
    t5b_ys = {point_of(c)[1] for c in t5b_item.choices}
    t5b_base = next(v for v in (num(t) for t in re.findall(r"\((\d+)\)\^x", t5b_item.stem)))
    t5b_twin = list(t5b_item.choices)
    for t5b_i, t5b_c in enumerate(t5b_twin):
        if t5b_i != keyed(t5b_item) and "multiplied the coefficient by the base" in t5b_item.reasons[t5b_i]:
            t5b_twin[t5b_i] = f"(0, {t5b_base})" if t5b_base not in t5b_ys else f"(0, {-t5b_base})"
    cases.append(("a y-intercept whose key is the only option not printed in the rule",
                  broken(t5b_item, choices=t5b_twin), check_y_intercept_easy2_alt3))

    worst = 0
    for what, bad, checker in cases:
        try:
            checker(bad)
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
                    help="inject faulty option sets and check each is caught")
    ap.add_argument("--show", type=int, default=1,
                    help="how many failing items to print per template")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    names = args.template or list(CHECKS)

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
                what = checker(item) or what
            except Unreadable as exc:
                skipped += 1
                if skipped <= args.show:
                    print(f"\n{name} seed {seed}: unreadable -- {exc}")
                    print(item.pretty())
            except AssertionError as exc:
                bad += 1
                if bad <= args.show:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        total += made
        mark = "  ok  " if not (bad or skipped) else " FAIL "
        tail = f", {skipped} unreadable" if skipped else ""
        print(f"{mark} {name:<28} {made:>5,} items, {bad} defects{tail}   ({what})")
        worst |= 1 if (bad or skipped) else 0
    for name in GRID_ONLY:
        print(f"  --   {name:<28}     0 items   (grid-in only: no options to read)")
    print(f"\n{total:,} items read back")
    return worst


if __name__ == "__main__":
    sys.exit(main())
