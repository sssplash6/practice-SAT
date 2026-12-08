"""Read the wrong options back, and check that only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct: `assemble_text` shuffles four strings and records
which one is the key, `audit` re-derives the key, `structure` counts surface
forms. An item with two right answers satisfies every one of them.

This script closes that hole for the three templates in this topic whose options
are expressions rather than measured values -- `expression.measure`,
`expression.symbolic_volume` and `scaling.solid`. It parses the printed option
strings, and the printed stem, back into arithmetic, decides each option's
status from that arithmetic alone, and asserts that exactly one option has the
property the stem asks for and that it is the keyed one.

It does the same for the five templates whose figure carries half the question:
there it recovers the plotted points, the drawn segments and the measurements
printed on the figure from the SVG itself, and asks whether the picture agrees
with the options -- the one failure mode `satbank check` has no way to see,
because the audit re-derives the answer from the parameters the picture was
meant to be drawn from.

It imports no template, no renderer and no solver: `generate` is used only to
obtain the finished item, in the state a student would receive it.

    PYTHONPATH=. python3 satbank/topics/area_and_volume/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 5000 --template expression.measure
    PYTHONPATH=. python3 .../option_check.py --self-test

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import replace

from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"
PROBE = (2.0, 3.0, 5.0, 7.0)      # where two expressions are compared
TOL = 1e-9


class Unreadable(Exception):
    """The printed text is not something this reader understands."""


# ------------------------------------------- printed expression -> a number

def _split(text: str) -> list[str]:
    """Top-level terms of a sum, each keeping its own sign."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch in "+-−" and depth == 0 and i > start:
            out.append(text[start:i])
            start = i
    out.append(text[start:])
    return [t for t in out if t.strip()]


def _factors(term: str) -> list[tuple[bool, str]]:
    """A term as a product: 3 * 39, 2 · 94 · 94, 104/3 -- each part with its
    operator, so a printed fraction divides rather than multiplies."""
    out, depth, start, over = [], 0, 0, False
    for i, ch in enumerate(term):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch in "*·×/" and depth == 0:
            out.append((over, term[start:i]))
            over, start = ch == "/", i + 1
    out.append((over, term[start:]))
    return out


ATOM = re.compile(r"(\d+\.\d+|\d*)(π?)(?:\(([^()]*(?:\([^()]*\)[^()]*)*)\)|([a-z]))?([²³]?)$")
RADICAL = re.compile(r"(\d+\.\d+|\d*)√(?:\((.+)\)|(π)|(\d+))$")


def _atom(text: str, x: float) -> float:
    """One factor: 39, π, 4πr², π(2r)³, (s + 4)³, r, 8√2, √(2π)."""
    rad = RADICAL.fullmatch(text)
    if rad:
        digits, group, pi, whole = rad.groups()
        under = (value_of(group, x) if group is not None else
                 math.pi if pi else float(whole))
        return (float(digits) if digits else 1.0) * math.sqrt(under)
    if "√" in text:
        raise Unreadable(text)
    m = ATOM.fullmatch(text)
    if m is None:
        raise Unreadable(text)
    digits, pi, group, var, power = m.groups()
    if not any((digits, pi, group, var)):
        raise Unreadable(text)
    value = float(digits) if digits else 1.0
    if pi:
        value *= math.pi
    exp = {"": 1, "²": 2, "³": 3}[power]
    if group is not None:
        value *= value_of(group, x) ** exp
    elif var is not None:
        value *= x ** exp
    elif exp != 1:
        value **= exp
    return value


def value_of(text: str, x: float = 1.0) -> float:
    """What a printed expression is worth, with every letter standing for x."""
    t = text.replace(" ", "").replace(MINUS, "-").replace(",", "")
    total = 0.0
    for term in _split(t):
        sign = 1.0
        while term[:1] in "+-":
            if term[0] == "-":
                sign = -sign
            term = term[1:]
        product = 1.0
        for over, f in _factors(term):
            product = product / _atom(f, x) if over else product * _atom(f, x)
        total += sign * product
    return total


def same(a: float, b: float) -> bool:
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


# --------------------------------------------- a drawn grid -> data points

def _floats(pairs) -> list[tuple[float, float]]:
    return [(float(a), float(b)) for a, b in pairs]


def grid(svg: str):
    """Where the origin is and how many pixels a unit takes, from the picture.

    The axes locate the origin and the spacing of the gridlines gives the scale.
    Nothing about the item's parameters is consulted: this is what a reader with
    a ruler would get, so it checks the picture against the options rather than
    the options against each other.
    """
    ax = re.findall(r'<line class="ax" x1="([-\d.]+)" y1="([-\d.]+)" '
                    r'x2="([-\d.]+)" y2="([-\d.]+)"', svg)
    horizontal = [a for a in ax if a[1] == a[3]]
    vertical = [a for a in ax if a[0] == a[2]]
    if len(horizontal) != 1 or len(vertical) != 1:
        raise Unreadable("the axes are not one horizontal and one vertical")
    y0, x0 = float(horizontal[0][1]), float(vertical[0][0])
    gr = re.findall(r'<line class="gr" x1="([-\d.]+)" y1="[-\d.]+" '
                    r'x2="([-\d.]+)" y2="[-\d.]+"', svg)
    xs = sorted({float(a) for a, b in gr if a == b})
    gaps = {round(b - a, 6) for a, b in zip(xs, xs[1:])}
    if len(gaps) != 1:
        raise Unreadable("the gridlines are not evenly spaced")
    px = gaps.pop()
    return lambda cx, cy: ((float(cx) - x0) / px, (y0 - float(cy)) / px)


def plotted(svg: str) -> list[tuple[float, float]]:
    """The plotted points, in data coordinates."""
    at = grid(svg)
    return [at(cx, cy) for cx, cy in re.findall(
        r'<circle class="pt" cx="([-\d.]+)" cy="([-\d.]+)" r="4.5"', svg)]


def drawn(svg: str) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """The drawn segments, as pairs of endpoints in data coordinates."""
    at = grid(svg)
    return [(at(a, b), at(c, d)) for a, b, c, d in re.findall(
        r'<line class="sg" x1="([-\d.]+)" y1="([-\d.]+)" '
        r'x2="([-\d.]+)" y2="([-\d.]+)"', svg)]


def circumcircle(pts):
    """The centre and radius of the circle through three plotted points."""
    (x1, y1), (x2, y2), (x3, y3) = pts
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if d == 0:
        raise Unreadable("the three drawn points are collinear")
    s1, s2, s3 = x1 * x1 + y1 * y1, x2 * x2 + y2 * y2, x3 * x3 + y3 * y3
    cx = (s1 * (y2 - y3) + s2 * (y3 - y1) + s3 * (y1 - y2)) / d
    cy = (s1 * (x3 - x2) + s2 * (x1 - x3) + s3 * (x2 - x1)) / d
    return (cx, cy), math.hypot(x1 - cx, y1 - cy)


def shoelace(pts) -> float:
    total = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


# ------------------------------------------------------ printed stem -> facts

def _int(text: str) -> int:
    return int(text.replace(",", ""))


def _keyed(item) -> int:
    return "ABCD".index(item.answer)


def _verdict(item, hits: list[bool], what: str) -> str:
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} of the four options are correct")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed option is not the correct one")
    return what


def _answers(item, want: float, what: str) -> str:
    """Exactly one option is the value the figure and the stem determine.

    A grid-in has no options to compare, so there the picture is checked
    against the answer the student is expected to enter.
    """
    if item.fmt == "spr":
        if not same(value_of(item.answer), want):
            raise AssertionError(f"the figure gives {want}, the answer is {item.answer!r}")
        return what + ", entered"
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, what)


# --------------------------------------------------------- expression.measure

def check_expression(item) -> str:
    """Exactly one printed expression is worth the measure the stem asks for."""
    stem = item.stem
    asked = "area" if re.search(r"gives the area", stem) else "perimeter"
    sq = re.search(r"length of each side of a square is ([\d,]+)", stem)
    rect = re.search(r"a length of ([\d,]+).*?a width of ([\d,]+)", stem)
    if sq:
        s = _int(sq.group(1))
        want = s * s if asked == "area" else 4 * s
        what = f"square {asked}"
    elif rect:
        l, w = _int(rect.group(1)), _int(rect.group(2))
        want = l * w if asked == "area" else 2 * (l + w)
        what = f"rectangle {asked}"
    else:
        raise Unreadable(stem)
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, what)


# ------------------------------------------------- expression.symbolic_volume

def _height(stem: str):
    """The height the sentence states, as a function of the base dimension."""
    m = re.search(r"a height that is (.+?) offer the optimal", stem)
    if m is None:
        raise Unreadable(stem)
    phrase = m.group(1)
    n = re.search(r"(\d+)", phrase)
    if n is None:
        raise Unreadable(phrase)
    c = int(n.group(1))
    if "times" in phrase:
        return lambda x: c * x
    if "shorter than twice" in phrase:
        return lambda x: 2 * x - c
    if "more than twice" in phrase:
        return lambda x: 2 * x + c
    if "longer than" in phrase:
        return lambda x: x + c
    raise Unreadable(phrase)


def check_symbolic(item) -> str:
    """Exactly one printed expression is the volume the sentence describes."""
    stem = item.stem
    height = _height(stem)
    if "right cylindrical" in stem:
        base, what = (lambda x: math.pi * x * x), "cylinder volume"
    elif "right square prism" in stem:
        base, what = (lambda x: x * x), "square prism volume"
    else:
        raise Unreadable(stem)
    var = re.search(r"where (\w) is the", stem)
    if var is None:
        raise Unreadable(stem)
    var = var.group(1)

    hits = []
    for c in item.choices:
        head, _, body = c.partition("=")
        if head.strip() != "V" or not body.strip():
            raise Unreadable(c)
        letters = set(re.findall(r"[a-z]", body))
        if letters - {var}:
            raise AssertionError(f"option {c!r} uses a letter the stem never defines")
        hits.append(all(same(value_of(body, x), base(x) * height(x)) for x in PROBE))
    return _verdict(item, hits, what)


# --------------------------------------------------------------- scaling.solid

WORD_FACTOR = {"half": 0.5, "one third": 1 / 3, "twice": 2.0, "three times": 3.0,
               "four times": 4.0}


def _factor(text: str) -> float:
    for word, value in WORD_FACTOR.items():
        if text.endswith(word):
            return value
    m = re.search(r"(\d+)/(\d+) times$", text)
    if m:
        return int(m.group(1)) / int(m.group(2))
    m = re.search(r"(\d+) times$", text)
    if m:
        return float(m.group(1))
    raise Unreadable(text)


def check_scaling(item) -> str:
    """Either which pair of factors multiplies the volume, or what it becomes."""
    stem = item.stem
    pair = re.search(r"volume that is ([\d,]+) times as large", stem)
    if pair:
        mult = _int(pair.group(1))
        hits = []
        for c in item.choices:
            m = re.fullmatch(r"R = (\d*)r and H = (\d*)h", c.strip())
            if m is None:
                raise Unreadable(c)
            a = int(m.group(1) or 1)
            b = int(m.group(2) or 1)
            hits.append(same(a * a * b, mult))
        return _verdict(item, hits, "which pair of factors")

    m = re.search(r"volume of right circular cylinder A is ([\d,]+) cubic", stem)
    n = re.search(r"cylinder with (.+?) the radius and (.+?) the height", stem)
    if m is None or n is None:
        raise Unreadable(stem)
    want = _int(m.group(1)) * _factor(n.group(1)) ** 2 * _factor(n.group(2))
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, "the scaled volume")


# ------------------------------------------- the items whose figure is the item

def check_circle(item) -> str:
    """The circle drawn through the three plotted points fixes k."""
    pts = plotted(item.figure)
    if len(pts) != 3:
        raise Unreadable(f"{len(pts)} points plotted, not three")
    _, r = circumcircle(pts)
    want = 2 * r if "circumference" in item.stem else r * r
    return _answers(item, want, "the drawn circle")


def check_triangle(item) -> str:
    """The triangle drawn on the grid fixes its own area."""
    pts = plotted(item.figure)
    if len(pts) != 3:
        raise Unreadable(f"{len(pts)} points plotted, not three")
    return _answers(item, shoelace(pts), "the drawn triangle")


def check_quad(item) -> str:
    """The quadrilateral drawn on the grid fixes its area, side and perimeter."""
    segs = drawn(item.figure)
    if len(segs) != 4:
        raise Unreadable(f"{len(segs)} sides drawn, not four")
    corners = []
    for a, b in segs:
        for p in (a, b):
            if p not in corners:
                corners.append(p)
    if len(corners) != 4:
        raise Unreadable(f"{len(corners)} distinct corners, not four")
    # walk the drawn sides so the corners come round in order
    order, seen = [segs[0][0]], {segs[0][0]}
    while len(order) < 4:
        here = order[-1]
        nxt = next((b if a == here else a) for a, b in segs
                   if here in (a, b) and (b if a == here else a) not in seen)
        order.append(nxt)
        seen.add(nxt)
    side = math.dist(order[0], order[1])
    if "the area" in item.stem:
        want, what = shoelace(order), "the drawn quadrilateral's area"
    elif "the perimeter" in item.stem:
        want, what = sum(math.dist(p, q) for p, q in
                         zip(order, order[1:] + order[:1])), "its perimeter"
    else:
        want, what = side, "one of its sides"
    return _answers(item, want, what)


def check_leg(item) -> str:
    """The drawn leg and the stated area fix the other leg."""
    segs = drawn(item.figure)
    if len(segs) != 1:
        raise Unreadable(f"{len(segs)} segments drawn, not one")
    (a, b), = segs
    m = re.search(r"area of this triangle is (.+?) square units", item.stem)
    if m is None:
        raise Unreadable(item.stem)
    return _answers(item, 2 * value_of(m.group(1)) / math.dist(a, b),
                    "the other leg of the drawn triangle")


def check_similar(item) -> str:
    """Whatever fixes the scale factor -- figure, table or sentence -- fixes
    the answer, and exactly one option is it."""
    stem = item.stem
    if item.figure:
        labels = re.findall(r'<text class="lb"[^>]*>([^<]+)</text>', item.figure)
        if len(labels) != 3:
            raise Unreadable(f"{len(labels)} measurements on the figure, not three")
        big, small, base = (value_of(t.split()[0]) for t in labels)
        if small == 0:
            raise Unreadable("the smaller rectangle is drawn with no side")
        want, what = base * big / small, "the labelled rectangles"
    elif item.table:
        m = re.search(r"The length of (?:side )?\w+ is ([\d,]+(?:\.\d+)?)", stem)
        rows = [r for r in item.table if r[0].lower().startswith("triangle")]
        if m is None or len(rows) != 2:
            raise Unreadable(stem)
        p1, p2 = (value_of(r[1]) for r in rows)
        want, what = value_of(m.group(1)) * p2 / p1, "the tabulated perimeters"
    elif " = " in stem:
        m = re.search(r"If \w\w = (\d*)\w\w and the perimeter of triangle \w+ is "
                      r"([\d,]+)", stem)
        if m is None:
            raise Unreadable(stem)
        want = float(m.group(1) or 1) * value_of(m.group(2))
        what = "the stated ratio"
    else:
        m = re.search(r"length of side \w+ is ([\d,]+), and the perimeter of triangle "
                      r"\w+ is ([\d,]+)\. The length of side \w+ is ([\d,]+)", stem)
        if m is None:
            raise Unreadable(stem)
        s1, p, s2 = (value_of(g) for g in m.groups())
        want, what = p * s2 / s1, "the two corresponding sides"
    return _answers(item, want, what)


# ------------------------------------------------ math wave m1 wording siblings
#
# The siblings put the same mathematics in other sentences, so the parents'
# regexes do not fit them. These readers lean on what every sibling stem keeps
# by construction instead: the dimensions (or the constant, or the volume) are
# the only numbers printed, and the asked-for measure or relation is named in
# plain words.

def _numbers(stem: str) -> list[int]:
    return [_int(n) for n in re.findall(r"\d[\d,]*", stem)]


def check_expression_alt(item) -> str:
    """expression.measure_alt1: one printed number is a square's side, two are a
    rectangle's sides; exactly one expression is worth the asked-for measure."""
    stem = item.stem
    if ("the area" in stem) == ("the perimeter" in stem):
        raise Unreadable(stem)
    asked = "area" if "the area" in stem else "perimeter"
    nums = _numbers(stem)
    if len(nums) == 1:
        s = nums[0]
        want, what = (s * s if asked == "area" else 4 * s), f"square {asked}"
    elif len(nums) == 2:
        l, w = nums
        want, what = (l * w if asked == "area" else 2 * (l + w)), f"rectangle {asked}"
    else:
        raise Unreadable(stem)
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, what)


def check_symbolic_alt(item) -> str:
    """expression.symbolic_volume_alt1: the one printed number is the constant in
    the height, and the relation is read from its words."""
    stem = item.stem
    nums = _numbers(stem)
    if len(nums) != 1:
        raise Unreadable(stem)
    c = nums[0]
    if "shorter than twice" in stem:
        height = lambda x: 2 * x - c
    elif "more than twice" in stem:
        height = lambda x: 2 * x + c
    elif " times " in stem:
        height = lambda x: c * x
    elif "longer than" in stem:
        height = lambda x: x + c
    else:
        raise Unreadable(stem)
    cyl, prism = "cylind" in stem, "square base" in stem
    if cyl == prism:
        raise Unreadable(stem)
    base, what = ((lambda x: math.pi * x * x), "cylinder volume") if cyl else \
        ((lambda x: x * x), "square prism volume")
    var = re.search(r"(?<!\w)([a-z]) is (?:the|its)\b", stem)
    if var is None:
        raise Unreadable(stem)
    var = var.group(1)
    hits = []
    for opt in item.choices:
        head, _, body = opt.partition("=")
        if head.strip() != "V" or not body.strip():
            raise Unreadable(opt)
        if set(re.findall(r"[a-z]", body)) - {var}:
            raise AssertionError(f"option {opt!r} uses a letter the stem never defines")
        hits.append(all(same(value_of(body, x), base(x) * height(x)) for x in PROBE))
    return _verdict(item, hits, what)


FACTOR = r"(half|one third|twice|three times|four times|\d+/\d+ times|\d+ times)"


def check_scaling_alt(item) -> str:
    """scaling.solid_alt1: either the stated volume multiple fixes which pair of
    factors is right, or the volume and the two factor words fix the new volume."""
    stem = item.stem
    pair = re.search(r"([\d,]+) times (?:the volume|as much)", stem)
    if pair:
        mult = _int(pair.group(1))
        hits = []
        for c in item.choices:
            m = re.fullmatch(r"R = (\d*)r and H = (\d*)h", c.strip())
            if m is None:
                raise Unreadable(c)
            a, b = int(m.group(1) or 1), int(m.group(2) or 1)
            hits.append(same(a * a * b, mult))
        return _verdict(item, hits, "which pair of factors")
    v = re.search(r"([\d,]+) cubic", stem)
    rf = re.search(FACTOR + r" the radius", stem)
    hf = re.search(FACTOR + r" the height", stem)
    if v is None or rf is None or hf is None:
        raise Unreadable(stem)
    want = _int(v.group(1)) * _factor(rf.group(1)) ** 2 * _factor(hf.group(1))
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, "the scaled volume")


def check_prism_surface(item) -> str:
    """expression.prism_surface: the base area (a multiple of t), the base
    length and the height, all read off the stem, fix the surface area; exactly
    one printed expression is it at every value of t."""
    stem = item.stem
    a = re.search(r"area of ([\d,]+)t square", stem)
    L = re.search(r"length of the (?:base|bottom)[^.,]*? is (\d+)/(\d+) ", stem)
    h = re.search(r"height of the rectangular prism is ([\d,]+) |box is ([\d,]+) inches tall",
                  stem)
    if a is None or L is None or h is None:
        raise Unreadable(stem)
    a = _int(a.group(1))
    length = int(L.group(1)) / int(L.group(2))
    height = _int(h.group(1) or h.group(2))
    def area(t):
        width = a * t / length
        return 2 * a * t + 2 * length * height + 2 * width * height
    hits = []
    for c in item.choices:
        if set(re.findall(r"[a-z]", c)) - {"t"}:
            raise AssertionError(f"option {c!r} uses a letter the stem never defines")
        hits.append(all(same(value_of(c, x), area(x)) for x in PROBE))
    return _verdict(item, hits, "prism surface area")


# ------------------------------------------------- math wave m2 new templates

def check_prism_surface_alt(item) -> str:
    """expression.prism_surface_alt1: every sibling stem prints exactly three
    numbers, the base area's multiple of t, the base length as a fraction and
    the height; exactly one option equals the surface area at every t."""
    stem = item.stem
    a = re.search(r"([\d,]+)t square", stem)
    L = re.search(r"(\d+)/(\d+)", stem)
    if a is None or L is None:
        raise Unreadable(stem)
    rest = stem[:a.start()] + " " + stem[a.end():]
    rest = rest.replace(L.group(0), " ")
    others = re.findall(r"\d+", rest)
    if len(others) != 1:
        raise Unreadable(stem)
    a, length, height = _int(a.group(1)), int(L.group(1)) / int(L.group(2)), int(others[0])
    def area(t):
        width = a * t / length
        return 2 * a * t + 2 * length * height + 2 * width * height
    hits = []
    for c in item.choices:
        if set(re.findall(r"[a-z]", c)) - {"t"}:
            raise AssertionError(f"option {c!r} uses a letter the stem never defines")
        hits.append(all(same(value_of(c, x), area(x)) for x in PROBE))
    return _verdict(item, hits, "prism surface area, sibling wording")


def check_prism_volume(item) -> str:
    """expression.prism_volume: the stem prints the three edges of a box and no
    other number; exactly one printed expression is worth their product."""
    nums = [int(n) for n in re.findall(r"\d+", item.stem.replace(",", ""))]
    if len(nums) != 3:
        raise Unreadable(item.stem)
    want = nums[0] * nums[1] * nums[2]
    hits = [same(value_of(c), want) for c in item.choices]
    return _verdict(item, hits, "box volume expression")


def check_perimeter_table(item) -> str:
    """similar.linear_easy2: the two perimeters are read off the printed table and
    the side off the stem; exactly one option is the side scaled by their ratio."""
    rows = [r for r in (item.table or [])[1:] if len(r) == 2]
    if len(rows) != 2:
        raise Unreadable(str(item.table))
    p1, p2 = (_int(r[1]) for r in rows)
    nums = re.findall(r"\d+", item.stem)
    if len(nums) != 1:
        raise Unreadable(item.stem)
    return _answers(item, int(nums[0]) * p2 / p1, "side from a perimeter table")


CHECKS = {
    "expression.measure": check_expression,
    "expression.symbolic_volume": check_symbolic,
    "scaling.solid": check_scaling,
    "coord.circle_3pt": check_circle,
    "coord.triangle_area": check_triangle,
    "coord.square_diagonals": check_quad,
    "coord.leg_from_area": check_leg,
    "similar.linear": check_similar,
    "expression.measure_alt1": check_expression_alt,
    "expression.symbolic_volume_alt1": check_symbolic_alt,
    "scaling.solid_alt1": check_scaling_alt,
    "expression.prism_surface": check_prism_surface,
    "expression.prism_surface_alt1": check_prism_surface_alt,
    "expression.prism_volume": check_prism_volume,
    "similar.linear_easy2": check_perimeter_table,
    # meeting 2026-12-07 task 5: corrected siblings print their parents' stems and figures
    "coord.leg_from_area_alt1": check_leg,
    "similar.linear_alt1": check_similar,
}


# ---- meeting 2026-12-07 task 3 group T8: the scenario sibling (families/scenario_t8.py)
#
# A case's sentence gives the object's radius and height in its own words ("a radius of 9 inches", "25 inches
# high", "3 centimeters in radius"); the sibling's own sentence says which dimensions of the new cylinder change
# and by what percent. The reader takes the two from the words beside them and works the volume out itself.

_NUM = r"(\d[\d,]*(?:\.\d+)?) [a-z]+"
_RADIUS = [rf"radius (?:of|is) {_NUM}", rf"{_NUM} in radius"]
_HEIGHT = [rf"height (?:of|is) {_NUM}", rf"{_NUM} (?:tall|high)", rf"{_NUM} in height"]


def _one(patterns, text: str, what: str) -> float:
    found = {m.group(1) for p in patterns for m in re.finditer(p, text)}
    if len(found) != 1:
        raise Unreadable(f"{len(found)} values read for the {what}: {text[:160]!r}")
    return float(found.pop().replace(",", ""))


def check_container_alt2(item) -> str:
    """The object's radius and height, the new cylinder's change, then its volume or the factor k."""
    setup, _, rest = item.stem.partition(" A new cylinder ")
    if not rest:
        raise Unreadable(item.stem)
    r, h = _one(_RADIUS, setup, "radius"), _one(_HEIGHT, setup, "height")
    m = re.search(r"(?:radius|height|radius and the height) of .+? (?:is|are each)? ?(\d+)% (greater|less)",
                  rest) or re.search(r"(\d+)% (greater|less)", rest)
    if m is None:
        raise Unreadable(rest)
    f = (100 + (1 if m.group(2) == "greater" else -1) * int(m.group(1))) / 100
    if rest.startswith("has the same height"):
        rb, hb = r * f, h
    elif rest.startswith("has the same radius"):
        rb, hb = r, h * f
    elif rest.startswith("has a radius and a height that are each"):
        rb, hb = r * f, h * f
    else:
        raise Unreadable(rest)
    vb = math.pi * rb * rb * hb
    if "What is the value of k?" in rest:
        return _answers(item, vb / (math.pi * r * r * h), "the volume factor")
    if "What is the volume" not in rest:
        raise Unreadable(rest)
    return _answers(item, vb, "the new cylinder's volume")


CHECKS["context.container_percent_alt2"] = check_container_alt2
# the symbolic sibling prints one number (the constant in the height) and the parent's relation words, so the
# wave m1 sibling's reader reads it as it is
CHECKS["expression.symbolic_volume_alt2"] = check_symbolic_alt


_SIZE = r"(\d[\d,]*(?:\.\d+)?) (?:feet|foot|inches|inch|meters|meter|centimeters|centimeter|millimeters|millimeter|yards|yard)\b"


def check_forward_alt1(item) -> str:
    """A real object's sizes, read from the case's sentence by the words beside them, and the asked measure."""
    setup, _, ask = item.stem.rpartition(" What is the ")
    m = re.match(r"(?:total )?(area|perimeter|circumference|volume|surface area), in ", ask)
    if m is None:
        raise Unreadable(item.stem)
    measure = m.group(1)
    sizes = [float(x.replace(",", "")) for x in re.findall(_SIZE, setup)]
    if "cylind" in setup:
        r, h = _one(_RADIUS, setup, "radius"), _one(_HEIGHT, setup, "height")
        want = {"volume": math.pi * r * r * h, "surface area": 2 * math.pi * r * r + 2 * math.pi * r * h}
    elif "rectangular prism" in setup:
        if len(sizes) != 3:
            raise Unreadable(f"a box needs three sizes, read {sizes}")
        a, b, c = sizes
        want = {"volume": a * b * c, "surface area": 2 * (a * b + a * c + b * c)}
    elif re.search(r"\b(?:circle|circular|round)\b", setup):
        if "diameter" in setup:
            raise Unreadable("a diameter, not a radius")
        r = _one(_RADIUS, setup, "radius")
        want = {"area": math.pi * r * r, "circumference": 2 * math.pi * r}
    elif "rectang" in setup:
        if len(sizes) != 2:
            raise Unreadable(f"a rectangle needs two sizes, read {sizes}")
        a, b = sizes
        want = {"area": a * b, "perimeter": 2 * (a + b)}
    else:
        raise Unreadable(setup)
    if measure not in want:
        raise Unreadable(f"{measure} of this shape")
    return _answers(item, want[measure], f"the {measure} of a real object")


CHECKS["measure.forward_alt1"] = check_forward_alt1


# meeting 2026-12-07 task 3 wave 3 group W3g: a circular object's radius from the case's sentence, then the square
# of the same area; the question says whether one side or the perimeter is asked
def check_equal_area_alt2(item) -> str:
    """r from the setup, side r√π (or perimeter 4r√π): exactly one option is worth it."""
    head, _, ask = item.stem.rpartition(" What is the ")
    framed = re.search(r"of a square (?:that has the same area as|whose area is equal to the area of) ", ask) or \
        (ask.endswith(" of the square?") and " A square has the same area as " in head)
    if not head or not framed:
        raise Unreadable(item.stem)
    head = head.split(" A square has the same area as ")[0]
    r = _one(_RADIUS, head, "radius")
    side = math.sqrt(math.pi) * r
    if ask.startswith("side length,"):
        return _answers(item, side, "the square's side")
    if ask.startswith("perimeter,"):
        return _answers(item, 4 * side, "the square's perimeter")
    raise Unreadable(ask)


CHECKS["circle.equal_area_square_alt2"] = check_equal_area_alt2


# ------------------------------------------------------------------ self-test

def self_test() -> int:
    """A check nobody has seen fail is worth nothing.

    Four faults, one of each kind the check exists to catch: a second correct
    option, a right answer on the wrong letter, the key offered twice, and a
    figure that no longer draws the item its options answer.
    """
    faults = []

    item = generate("expression.measure", 4)
    i = next(j for j in range(4) if j != _keyed(item))
    doubled = replace(item, choices=[c if j != i else item.choices[_keyed(item)] + " * 1"
                                     for j, c in enumerate(item.choices)])
    faults.append(("a second correct expression", "expression.measure", doubled))

    item = generate("expression.symbolic_volume", 3)
    moved = replace(item, answer="ABCD"[(_keyed(item) + 1) % 4])
    faults.append(("the key on the wrong letter", "expression.symbolic_volume", moved))

    item = generate("scaling.solid", 1)
    while "times as large" not in item.stem:
        item = generate("scaling.solid", item.seed + 1)
    i = next(j for j in range(4) if j != _keyed(item))
    twin = replace(item, choices=[c if j != i else item.choices[_keyed(item)]
                                  for j, c in enumerate(item.choices)])
    faults.append(("the key offered twice", "scaling.solid", twin))

    item = generate("coord.triangle_area", 0)
    other = next(generate("coord.triangle_area", seed) for seed in range(1, 40)
                 if generate("coord.triangle_area", seed).figure != item.figure)
    drifted = replace(item, figure=other.figure)
    faults.append(("a figure that drifted from its answer", "coord.triangle_area",
                   drifted))

    # the wave m1 siblings' readers, one fault each
    item = generate("expression.measure_alt1", 4)
    i = next(j for j in range(4) if j != _keyed(item))
    faults.append(("a second correct sibling expression", "expression.measure_alt1",
                   replace(item, choices=[c if j != i else item.choices[_keyed(item)] + " * 1"
                                          for j, c in enumerate(item.choices)])))
    item = generate("expression.symbolic_volume_alt1", 3)
    faults.append(("a sibling key on the wrong letter", "expression.symbolic_volume_alt1",
                   replace(item, answer="ABCD"[(_keyed(item) + 1) % 4])))
    item = generate("scaling.solid_alt1", 2)
    i = next(j for j in range(4) if j != _keyed(item))
    faults.append(("a sibling key offered twice", "scaling.solid_alt1",
                   replace(item, choices=[c if j != i else item.choices[_keyed(item)]
                                          for j, c in enumerate(item.choices)])))

    item = generate("expression.prism_surface", 1)
    faults.append(("a prism-surface key on the wrong letter", "expression.prism_surface",
                   replace(item, answer="ABCD"[(_keyed(item) + 1) % 4])))

    # the wave m2 readers, one fault each
    item = generate("expression.prism_surface_alt1", 1)
    faults.append(("a sibling prism-surface key on the wrong letter",
                   "expression.prism_surface_alt1",
                   replace(item, answer="ABCD"[(_keyed(item) + 1) % 4])))
    item = generate("expression.prism_volume", 2)
    i = next(j for j in range(4) if j != _keyed(item))
    faults.append(("a second correct volume expression", "expression.prism_volume",
                   replace(item, choices=[c if j != i else item.choices[_keyed(item)] + " * 1"
                                          for j, c in enumerate(item.choices)])))
    item = generate("similar.linear_easy2", 0)
    while item.fmt != "mcq":
        item = generate("similar.linear_easy2", item.seed + 1)
    table = [list(r) for r in item.table]
    table[2][1] = str(_int(table[2][1]) + _int(table[1][1]))
    faults.append(("a table that drifted from its answer", "similar.linear_easy2",
                   replace(item, table=table)))

    # meeting 2026-12-07 task 3 group T8: the scenario sibling's key moved to the volume of the original
    item = generate("context.container_percent_alt2", 0)
    i = next((j for j in range(4) if "itself" in item.reasons[j]), (_keyed(item) + 1) % 4)
    faults.append(("a scenario cylinder keyed with the original's volume", "context.container_percent_alt2",
                   replace(item, answer="ABCD"[i])))

    item = generate("expression.symbolic_volume_alt2", 0)
    i = next(j for j in range(4) if j != _keyed(item))
    faults.append(("a scenario symbolic volume printed twice, once as a product", "expression.symbolic_volume_alt2",
                   replace(item, choices=[c if j != i else item.choices[_keyed(item)] + " * 1"
                                          for j, c in enumerate(item.choices)])))

    item = generate("measure.forward_alt1", 5)
    while item.fmt != "mcq":
        item = generate("measure.forward_alt1", item.seed + 1)
    faults.append(("a scenario measure keyed one letter over", "measure.forward_alt1",
                   replace(item, answer="ABCD"[(_keyed(item) + 1) % 4])))

    # task 3 wave 3 (W3g): the scenario square keyed with the radius used as the side
    item = generate("circle.equal_area_square_alt2", next(
        sd for sd in range(200) if any(r.startswith("used the radius")
                                       for r in generate("circle.equal_area_square_alt2", sd).reasons)))
    i = next(j for j in range(4) if item.reasons[j].startswith("used the radius"))
    faults.append(("a scenario square keyed with the radius as its side", "circle.equal_area_square_alt2",
                   replace(item, answer="ABCD"[i])))

    bad = 0
    for what, name, broken in faults:
        try:
            CHECKS[name](broken)
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   caught {what}: {exc}")
            continue
        bad += 1
        print(f" FAIL  {what} went unnoticed")
        print(broken.pretty())
    return bad


# ------------------------------------------------------------------- driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=4000,
                    help="seeds to try per template (default 4000)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--self-test", action="store_true",
                    help="prove the check can fail, and stop")
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    worst = 0
    for name in args.template or list(CHECKS):
        checker = CHECKS[name]
        made, bad, what = 0, 0, ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            made += 1
            try:
                what = checker(item)
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        mark = "  ok  " if not bad else " FAIL "
        print(f"{mark} {name:<28} {made:>6,} items, {bad} defects   ({what})")
        worst |= 1 if bad else 0
    return worst


if __name__ == "__main__":
    sys.exit(main())
