"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, because nothing in the engine reads the wrong
options as mathematics -- they are strings that `assemble_text` shuffled. An
item with two right answers therefore passes every gate the engine has.

This script closes that hole for the templates whose options are text. It parses
the option strings themselves -- and, for the graph items, the drawn SVG -- back
into linear algebra, decides each option's status from that algebra alone, and
asserts that exactly one option has the property the stem asks for and that it is
the keyed one. It imports no template, no renderer and no solver: `generate` is
used only to obtain the finished item, exactly as a student would receive it.

    PYTHONPATH=. python3 satbank/topics/systems_of_linear_equations/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 2000 --template sys.solve_pair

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


# --------------------------------------------------- printed text -> numbers

def _num(text: str) -> Q:
    """A printed number: 8, −11, 2,300, 9/7, 3.5."""
    t = text.replace(MINUS, "-").replace(",", "").strip()
    if "/" in t:
        a, b = t.split("/", 1)
        return Q(int(a), int(b))
    return Q(t)


# one term of a printed side: an optional sign, then a number (bare, a bracketed
# fraction, a loose fraction or a decimal), then an optional variable letter
TERM = re.compile(r"([+-]?)(?:\((\d+)/(\d+)\)|(\d+)/(\d+)|(\d+\.\d+)|(\d+))?([a-z])?")


def side(text: str) -> tuple[dict, Q]:
    """One side of an equation as ({variable: coefficient}, constant)."""
    t = text.replace(MINUS, "-").replace(",", "").replace(" ", "")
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
    """A printed equation as the row (coefficients, constant), everything moved
    to the left of the equals sign. `3y = 5x` and `−5x + 3y = 0` read alike."""
    if eq.count("=") != 1:
        raise Unreadable(eq)
    lhs, rhs = eq.split("=")
    lc, lk = side(lhs)
    rc, rk = side(rhs)
    for v, c in rc.items():
        lc[v] = lc.get(v, Q(0)) - c
    return {v: c for v, c in lc.items() if c != 0}, rk - lk


def system(option: str) -> list:
    """A system printed as one option: `eq1, eq2`."""
    parts = [p for p in option.split(", ") if "=" in p]
    if len(parts) != 2:
        raise Unreadable(option)
    return [row(p) for p in parts]


def unknowns(rows: list) -> list:
    names = sorted(set().union(*(set(r[0]) for r in rows)))
    if len(names) != 2:
        raise Unreadable(f"a system in {len(names)} unknowns: {names}")
    return names


def matrix(rows: list) -> tuple:
    u, v = unknowns(rows)
    (c1, k1), (c2, k2) = rows
    return (c1.get(u, Q(0)), c1.get(v, Q(0)), k1,
            c2.get(u, Q(0)), c2.get(v, Q(0)), k2)


def solution_set(rows: list) -> str:
    """'one', 'none' or 'many' -- straight off the two determinants."""
    a1, b1, k1, a2, b2, k2 = matrix(rows)
    if a1 * b2 - a2 * b1 != 0:
        return "one"
    if a1 * k2 - a2 * k1 == 0 and b1 * k2 - b2 * k1 == 0:
        return "many"
    return "none"


def crossing(rows: list) -> tuple:
    a1, b1, k1, a2, b2, k2 = matrix(rows)
    det = a1 * b2 - a2 * b1
    if det == 0:
        raise Unreadable("those two lines do not cross at one point")
    return (k1 * b2 - k2 * b1) / det, (a1 * k2 - a2 * k1) / det


def satisfies(r: tuple, values: dict) -> bool:
    coef, const = r
    return sum(c * values.get(v, Q(0)) for v, c in coef.items()) == const


def point(text: str) -> tuple:
    """`(2, 3)` or `(−4, −8)`."""
    m = re.fullmatch(r"\(([^,]+),([^,]+)\)", text.strip())
    if m is None:
        raise Unreadable(text)
    return _num(m.group(1)), _num(m.group(2))


AFFINE = re.compile(r"([+-]?)(\d*)([a-z]?)(?:/(\d+))?")


def affine(text: str, var: str) -> tuple:
    """`−8r/7 + 9/7` as (coefficient of r, constant)."""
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
    """`(r, −8r/7 + 9/7)` as the two affine functions of r."""
    m = re.fullmatch(r"\((.+),(.+)\)", text.strip())
    if m is None:
        raise Unreadable(text)
    return affine(m.group(1), var), affine(m.group(2), var)


# ------------------------------------------------ a drawn grid -> two lines

def _svg_num(text: str) -> Q:
    return Q(text) if "/" in text else Q(text)


def lines_from_svg(svg: str) -> list:
    """The two drawn lines as (slope, intercept), read back out of the picture.

    The grid gives the scale: the axes locate the origin in pixels and the
    spacing of the gridlines gives the pixels per unit. Nothing about the item's
    parameters is consulted -- this is what a reader with a ruler would get.
    """
    ax = re.findall(r'<line class="ax" x1="([^"]+)" y1="([^"]+)" '
                    r'x2="([^"]+)" y2="([^"]+)"', svg)
    if len(ax) != 2:
        raise Unreadable("a grid with something other than two axes")
    horizontal = [a for a in ax if a[1] == a[3]]
    vertical = [a for a in ax if a[0] == a[2]]
    if len(horizontal) != 1 or len(vertical) != 1:
        raise Unreadable("the axes are not one horizontal and one vertical")
    y0 = _svg_num(horizontal[0][1])
    x0 = _svg_num(vertical[0][0])

    gr = re.findall(r'<line class="gr" x1="([^"]+)" y1="[^"]+" '
                    r'x2="([^"]+)" y2="[^"]+"', svg)
    xs = sorted({_svg_num(a) for a, b in gr if a == b})
    gaps = {b - a for a, b in zip(xs, xs[1:])}
    if len(gaps) != 1:
        raise Unreadable("the gridlines are not evenly spaced")
    px = gaps.pop()

    out = []
    for x1, ya, x2, yb in re.findall(
            r'<line class="sg" x1="([^"]+)" y1="([^"]+)" '
            r'x2="([^"]+)" y2="([^"]+)"', svg):
        ax1, ay1 = (_svg_num(x1) - x0) / px, (y0 - _svg_num(ya)) / px
        ax2, ay2 = (_svg_num(x2) - x0) / px, (y0 - _svg_num(yb)) / px
        if ax1 == ax2:
            raise Unreadable("a vertical drawn line has no slope")
        m = (ay2 - ay1) / (ax2 - ax1)
        # figures.py rounds pixel coordinates to two decimals, so a slope of 3
        # reads back as 3.0004; a ruler on a unit grid reads the nearest simple
        # fraction, and so does this
        out.append((m.limit_denominator(12), (ay1 - m * ax1).limit_denominator(12)))
    if len(out) != 2:
        raise Unreadable(f"{len(out)} lines drawn, not two")
    return out


# ------------------------------------------------------------- the checks

def _keyed(item) -> int:
    return "ABCD".index(item.answer)


def check_pick(item) -> str:
    """Exactly one of the four systems has the solution set the stem names."""
    want = "many" if "infinitely" in item.stem else "none"
    got = [solution_set(system(c)) for c in item.choices]
    if got.count(want) != 1:
        raise AssertionError(f"{got.count(want)} options have {want!r}: {got}")
    if got[_keyed(item)] != want:
        raise AssertionError(f"the key is {got[_keyed(item)]!r}, not {want!r}")
    return want


def check_pair(item) -> str:
    """Exactly one of the four points satisfies both printed equations."""
    rows = [row(line) for line in item.stem.split("\n")[:2]]
    u, v = unknowns(rows)
    hits = []
    for c in item.choices:
        x, y = point(c)
        hits.append(all(satisfies(r, {u: x, v: y}) for r in rows))
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options satisfy both equations")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed point does not satisfy both equations")
    return "one point"


def check_graph(item) -> str:
    """The options must agree with the picture, not merely with each other."""
    (m1, b1), (m2, b2) = lines_from_svg(item.figure)
    if m1 == m2:
        raise AssertionError("the two drawn lines are parallel")
    x = (b2 - b1) / (m1 - m2)
    y = m1 * x + b1
    if item.choices[0].count("=") == 2:              # options are systems
        hits = []
        for c in item.choices:
            rows = system(c)
            hits.append(solution_set(rows) == "one" and crossing(rows) == (x, y))
        what = "system"
    else:                                            # options are points
        hits = [point(c) == (x, y) for c in item.choices]
        what = "point"
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options name the drawn crossing "
                             f"point ({x}, {y})")
    if not hits[_keyed(item)]:
        raise AssertionError(f"the drawn lines cross at ({x}, {y}), which is not "
                             f"the keyed option")
    return f"drawn crossing as a {what}"


def check_other(item) -> str:
    """Exactly one of the four equations leaves the printed system empty."""
    m = re.search(r"linear system is (.+?)\. The system", item.stem)
    if m is None:
        raise Unreadable(item.stem)
    given = row(m.group(1))
    hits = [solution_set([given, row(c)]) == "none" for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options empty the system")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed equation does not empty the system")
    return "empty system"


def check_all_points(item) -> str:
    """Exactly one parameterized point lies on both lines for every r."""
    rows = [row(line) for line in item.stem.split("\n")[:2]]
    u, v = unknowns(rows)
    var = re.search(r"For each real number (\w)", item.stem).group(1)
    hits = []
    for c in item.choices:
        (mx, cx), (my, cy) = parametric(c, var)
        hits.append(all(
            all(satisfies(r, {u: mx * t + cx, v: my * t + cy}) for r in rows)
            for t in (Q(0), Q(1), Q(-3), Q(7, 2))))
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options lie on both lines")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed point does not lie on both lines")
    return "every point of the line"


CHECKS = {
    "sys.pick_no_solution": check_pick,
    "sys.solve_pair": check_pair,
    "sys.graph_solution": check_graph,
    "sys.other_equation": check_other,
    "sys.all_solutions": check_all_points,
}


# ------------------------------------- Bluebook kinds (wave m1, item C2)

BRACKET = re.compile(r"(\d*)\(([^()]*[a-z][^()]*)\)")


def expand(text: str) -> str:
    """Multiply out `2(6x + 3)` and `2(y)` so `side` can read the result."""
    t = text.replace(MINUS, "-").replace(" ", "")
    while True:
        m = BRACKET.search(t)
        if m is None:
            return t
        k = Q(int(m.group(1))) if m.group(1) else Q(1)
        coef, const = side(m.group(2))
        terms = [f"{'+' if c * k >= 0 else '-'}{abs(c * k)}{v}" for v, c in coef.items()]
        if const:
            terms.append(f"{'+' if const * k >= 0 else '-'}{abs(const * k)}")
        body = "".join(terms) or "+0"
        t = t[:m.start()] + body + t[m.end():]


def brow(eq: str) -> tuple[dict, Q]:
    """`row`, after multiplying out any bracket."""
    if eq.count("=") != 1:
        raise Unreadable(eq)
    lhs, rhs = eq.split("=")
    return row(f"{expand(lhs)}={expand(rhs)}")


def _asked(stem: str) -> tuple:
    """'What is the value of 39x?' as (39, 'x')."""
    m = re.search(r"value of (\d*)([a-z]) ?\?", stem)
    if m is None:
        raise Unreadable(stem)
    return (Q(int(m.group(1))) if m.group(1) else Q(1)), m.group(2)


def _numeric(item, value: Q) -> None:
    """The keyed answer is `value`, and for a choice item only one option is."""
    if item.fmt == "spr":
        if _num(item.answer) != value:
            raise AssertionError(f"the grid-in key {item.answer} is not {value}")
        return
    hits = [_num(c) == value for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options equal {value}")
    if not hits[_keyed(item)]:
        raise AssertionError(f"the keyed option is not {value}")


def check_arranged(item) -> str:
    """Two printed equations in any layout and any two letters."""
    lines = item.stem.split("\n")
    rows = [row(line) for line in lines[:2]]
    pair = re.search(r"\(([a-z]), ([a-z])\)", lines[2])
    if pair is None:
        raise Unreadable(lines[2])
    u, v = pair.groups()
    names = unknowns(rows)
    if sorted((u, v)) != names:
        raise AssertionError(f"the sentence names ({u}, {v}), the equations {names}")
    x, y = crossing(rows)
    vals = dict(zip(names, (x, y)))
    if "(" in item.choices[0] if item.choices else False:
        hits = []
        for c in item.choices:
            a, b = point(c)
            hits.append(all(satisfies(r, {u: a, v: b}) for r in rows))
        if hits.count(True) != 1:
            raise AssertionError(f"{hits.count(True)} options satisfy both equations")
        if not hits[_keyed(item)]:
            raise AssertionError("the keyed pair does not satisfy both equations")
        return "the pair, in the sentence's order"
    k, letter = _asked(lines[2])
    _numeric(item, k * vals[letter])
    return "the value asked for"


def check_graph_value(item) -> str:
    (m1, b1), (m2, b2) = lines_from_svg(item.figure)
    if m1 == m2:
        raise AssertionError("the two drawn lines are parallel")
    x = (b2 - b1) / (m1 - m2)
    y = m1 * x + b1
    _k, letter = _asked(item.stem)
    _numeric(item, x if letter == "x" else y)
    return "a coordinate of the drawn crossing"


def check_third_line(item) -> str:
    (m1, b1), (m2, b2) = lines_from_svg(item.figure)
    if m1 == m2:
        raise AssertionError("the two drawn lines are parallel")
    x = (b2 - b1) / (m1 - m2)
    y = m1 * x + b1
    m = re.search(r"the equation (.+?)(?:,| is added)", item.stem)
    if m is None:
        raise Unreadable(item.stem)
    third = row(m.group(1))
    count = "Exactly one" if satisfies(third, {"x": x, "y": y}) else "Zero"
    if item.choices.count(count) != 1:
        raise AssertionError(f"{item.choices.count(count)} options read {count!r}")
    if item.choices[_keyed(item)] != count:
        raise AssertionError(f"the system has {count!r}, not the keyed option")
    return count.lower()


SET_OF = [("infinitely many", "many"), ("no solution", "none"),
          ("at least one", "some"), ("exactly one", "one")]


def _wanted(stem: str) -> str:
    for words, name in SET_OF:
        if words in stem:
            return name
    raise Unreadable(stem)


def check_partner(item) -> str:
    """Which second equation gives the stated solution set, from the printed text."""
    lines = item.stem.split("\n")
    given = brow(lines[0])
    want = _wanted(lines[1])
    if lines[-1].startswith("II. "):
        sets = [solution_set([given, brow(lines[i][len(t):])])
                for i, t in ((-2, "I. "), (-1, "II. "))]
        good = [s == want or (want == "some" and s in ("one", "many")) for s in sets]
        ans = {(True, False): "I only", (False, True): "II only",
               (True, True): "I and II", (False, False): "Neither I nor II"}[tuple(good)]
        if item.choices.count(ans) != 1 or item.choices[_keyed(item)] != ans:
            raise AssertionError(f"the statements make {ans!r} correct")
        return f"statements I and II, {want}"
    hits = [solution_set([given, brow(c)]) == want for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options give {want!r}")
    if not hits[_keyed(item)]:
        raise AssertionError(f"the keyed equation does not give {want!r}")
    return f"second equation, {want}"


CHECKS.update({
    "sys.solve_arranged": check_arranged,
    "sys.solve_eliminate": check_arranged,
    "sys.graph_value": check_graph_value,
    "sys.graph_third_line": check_third_line,
    "sys.partner_equation": check_partner,
    "sys.all_solutions_y": check_all_points,
})



# ------------------------------------------ wave m2 D kinds (families/depth.py)
#
# Two of the new kinds offer four systems written from a story. Their stems keep
# to a small grammar, and this reads them by it rather than by the template's
# parameters: the unknowns are the letters the options use, taken in the order
# the stem first names them; the multiplier is a word ("twice", "three times")
# or a numeral before "times"; every other number is a numeral, read in order,
# and its role comes from the words beside it ("7 years younger", "19 more
# than", "60 cents", "$14.50"). The stated facts become two rows, and an option
# is right when its two equations are those two rows up to a nonzero multiple,
# so 0.6x + 0.85y = 14.5 would count as right beside 60x + 85y = 1,450.

WORD_TIMES = {"twice": 2, "three times": 3, "four times": 4, "five times": 5,
              "six times": 6}
TOKEN = re.compile(r"\$?\d[\d,]*(?:\.\d+)?(?: times\b)?|\b(?:twice|three times|"
                   r"four times|five times|six times)\b", re.I)
LESS = re.compile(r"\s*(?:[a-z]+\s+){0,2}?(?:less|fewer|younger|shorter)\b")
MORE = re.compile(r"\s*(?:[a-z]+\s+){0,2}?more\b")


def _tokens(stem: str) -> list:
    """(value, is_multiplier, is_dollars, text after it) for each number, in order."""
    out = []
    for m in TOKEN.finditer(stem):
        t = m.group(0).lower()
        if t in WORD_TIMES:
            out.append((Q(WORD_TIMES[t]), True, False, stem[m.end():]))
        elif t.endswith(" times"):
            out.append((_num(t[:-6]), True, False, stem[m.end():]))
        else:
            out.append((_num(t.lstrip("$")), False, t.startswith("$"),
                        stem[m.end():]))
    return out


def _option_rows(option: str) -> list:
    parts = option.split(", ")
    if len(parts) != 2:
        raise Unreadable(option)
    return [brow(p) for p in parts]


def _named(item) -> tuple:
    """The two letters the options use, in the order the stem first names them."""
    letters = set()
    for c in item.choices:
        for coef, _k in _option_rows(c):
            letters |= set(coef)
    if len(letters) != 2:
        raise Unreadable(f"options in {sorted(letters)}")
    where = {}
    for v in letters:
        m = re.search(rf"(?<![\w'’]){v}(?![\w'’])", item.stem)
        if m is None:
            raise Unreadable(f"the stem never names {v!r}")
        where[v] = m.start()
    return tuple(sorted(letters, key=where.get))


def _same_line(r1, r2, u, v) -> bool:
    a = (r1[0].get(u, Q(0)), r1[0].get(v, Q(0)), r1[1])
    b = (r2[0].get(u, Q(0)), r2[0].get(v, Q(0)), r2[1])
    return all(a[i] * b[j] == a[j] * b[i] for i in range(3) for j in range(3)) \
        and any(a) and any(b)


def _says(rows, truth, u, v) -> bool:
    """The option's two equations are the two stated facts, in either order."""
    return any(_same_line(rows[0], t0, u, v) and _same_line(rows[1], t1, u, v)
               for t0, t1 in (truth, truth[::-1]))


def _one_right(item, truth, u, v) -> None:
    hits = [_says(_option_rows(c), truth, u, v) for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options state both facts")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed system does not state both facts")


def check_relation_med(item) -> str:
    """Two relations in words: a multiple with an offset, a total or a gap."""
    X, Y = _named(item)
    toks = _tokens(item.stem)
    mult = [t for t in toks if t[1]]
    nums = [t for t in toks if not t[1]]
    if len(mult) != 1:
        raise Unreadable(f"{len(mult)} multipliers in the stem")
    k = mult[0][0]
    gaps = [t for t in nums if LESS.match(t[3])]
    if gaps:                                   # X + add = kY and Y = X − gap
        if len(nums) != 2 or len(gaps) != 1:
            raise Unreadable("a sum-and-gap stem needs one gap and one addend")
        gap = gaps[0][0]
        add = next(t[0] for t in nums if t is not gaps[0])
        truth = (({X: Q(1), Y: -k}, -add), ({X: Q(1), Y: Q(-1)}, gap))
        shape = "sum and gap"
    elif len(nums) == 2:                       # X = kY + d and X + Y = T
        more = [t for t in nums if MORE.match(t[3])]
        if len(more) != 1:
            raise Unreadable("a multiple-and-total stem needs one 'more'")
        d = more[0][0]
        T = next(t[0] for t in nums if t is not more[0])
        truth = (({X: Q(1), Y: -k}, d), ({X: Q(1), Y: Q(1)}, T))
        shape = "multiple and total"
    elif len(nums) == 1:                       # X = kY and X − Y = g
        truth = (({X: Q(1), Y: -k}, Q(0)), ({X: Q(1), Y: Q(-1)}, nums[0][0]))
        shape = "multiple and difference"
    else:
        raise Unreadable(f"{len(nums)} numbers in the stem")
    _one_right(item, truth, X, Y)
    return shape


def check_total_med(item) -> str:
    """A count and a total that subtracts for one kind, or changes units."""
    X, Y = _named(item)
    toks = _tokens(item.stem)
    if "cents" in item.stem:
        rates = [t[0] for t in toks if re.match(r"\s*cents\b", t[3])]
        dollars = [t[0] for t in toks if t[2]]
        plain = [t[0] for t in toks if not t[2] and not re.match(r"\s*cents\b", t[3])]
        if len(rates) != 2 or len(dollars) != 1 or len(plain) != 1:
            raise Unreadable("a cents stem needs two prices, a count and a total")
        p1, p2 = rates
        n, total = plain[0], 100 * dollars[0]
        shape = "cents beside dollars"
    else:
        if not re.search(r"\b(?:loses|minus)\b", item.stem):
            raise Unreadable("a score stem says what is taken away")
        mult = [t[0] for t in toks if t[1]]
        plain = [t[0] for t in toks if not t[1]]
        if mult and len(plain) == 2:
            p1, p2 = mult[0], Q(-1)
            n, total = plain
        elif not mult and len(plain) == 4:
            p1, p2, n, total = plain[0], -plain[1], plain[2], plain[3]
        else:
            raise Unreadable("a score stem needs two rates, a count and a score")
        shape = "a score that subtracts"
    truth = (({X: Q(1), Y: Q(1)}, n), ({X: p1, Y: p2}, total))
    _one_right(item, truth, X, Y)
    return shape


CHECKS.update({
    "sys.graph_solution_med1": check_graph,
    "sys.model_relation_med1": check_relation_med,
    "sys.model_total_value_med1": check_total_med,
})


# ---------------------- meeting 2026-12-07 task 5: corrected siblings (corrected.py)

COUNT_WORD = {"none": "Zero", "one": "Exactly one", "many": "Infinitely many"}


def check_count(item) -> str:
    """The two equations named in the sentence share zero, one or every point;
    exactly one of the four printed words says which, and it is the keyed one."""
    m = re.search(r"the equations (.+?) and (.+?) intersect", item.stem)
    if m is None:
        raise Unreadable(item.stem)
    want = COUNT_WORD[solution_set([row(m.group(1)), row(m.group(2))])]
    if item.choices.count(want) != 1:
        raise AssertionError(f"{item.choices.count(want)} options read {want!r}")
    if item.choices[_keyed(item)] != want:
        raise AssertionError(f"the graphs share {want!r} points, not the keyed option")
    return want.lower()


CHECKS.update({
    "sys.all_solutions_alt1": check_all_points,
    "sys.solve_pair_alt1": check_pair,
    "sys.graph_value_alt1": check_graph_value,
    "sys.count_intersections_alt1": check_count,
})


# ------------------- meeting 2026-12-07 task 3 group T8: scenario siblings (scenario_t8.py)
#
# A scenario stem opens with a case's sentence about the seller and the two items, then states its numbers in
# this file's sentence shapes. The readers below find those shapes and the numbers in them; they never read the
# case's own words, except to tell which of the two counts a question names (the phrase is printed twice).

REL_DIFF = re.compile(r"(?:^|\. )([A-Z][^.]*?) was (\d[\d,]*) times ([^.]*?), and (.+?) was (\d[\d,]*) more than "
                      r"([^.]*?)\. What was (.+?)\?$")
REL_SUM = re.compile(r"have a sum of (\d[\d,]*)\. If x is .+? and y is .+?, the value of x is (\d[\d,]*) more "
                     r"than (\d[\d,]*) times the value of y\. What is the value of x\?$")


def _same(a: str) -> str:
    """A count's words, with "a team" and "the team" read as the same count (a second mention is definite)."""
    return re.sub(r"\b(?:a|an) ", "the ", a.lower())


def check_relation_pair_alt2(item) -> str:
    """Larger = k x smaller and their difference g (four options), or x = k y + d and x + y = g (grid-in)."""
    m = REL_SUM.search(item.stem)
    if m:
        g, d, k = (_num(v) for v in m.groups())
        y = (g - d) / (k + 1)
        want, shape = k * y + d, "a multiple plus an offset, and a sum"
    else:
        m = REL_DIFF.search(item.stem)
        if m is None:
            raise Unreadable(item.stem)
        big, k, small, big2, g, small2, asked = m.groups()
        if _same(big) != _same(big2) or _same(small) != _same(small2):
            raise Unreadable("the two sentences do not name the same two counts")
        k, g = _num(k), _num(g)
        lo = g / (k - 1)
        if _same(asked) == _same(big2):
            want = k * lo
        elif _same(asked) == _same(small):
            want = lo
        else:
            raise Unreadable(f"the question names neither count: {asked!r}")
        shape = "a multiple and a difference"
    if item.fmt == "spr":
        if _num(str(item.answer)) != want:
            raise AssertionError(f"keyed {item.answer}, but the page gives {want}")
        return shape
    hits = [_num(c) == want for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options are {want}")
    if not hits[_keyed(item)]:
        raise AssertionError(f"the right option is {want}, not the keyed one")
    return shape


TOTAL_ASK = re.compile(r"The sum of .+? and .+? is (\d[\d,]*)\. If ([a-z]) is .+? and ([a-z]) is .+?, which system "
                       r"of equations represents this situation\?$")
PRODUCT_RHS = re.compile(r"=\s*(\d[\d,.]*)\((\d[\d,.]*)\)$")


def _total_rows(option: str) -> list:
    rows = []
    for eq in option.split(", "):
        m = PRODUCT_RHS.search(eq)
        if m:                                  # a printed product on the right: 142(1,641.5)
            eq = eq[:m.start()] + "= " + str(_num(m.group(1)) * _num(m.group(2)))
        rows.append(brow(eq))
    if len(rows) != 2:
        raise Unreadable(option)
    return rows


def check_total_value_alt1(item) -> str:
    """Two prices, a money total and a count (in that order on the page): x + y = n and p x + q y = t."""
    m = TOTAL_ASK.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    n, X, Y = _num(m.group(1)), m.group(2), m.group(3)
    dollars = [t[0] for t in _tokens(item.stem) if t[2]]
    plain = [t for t in _tokens(item.stem) if not t[2]]
    if len(dollars) != 3 or len(plain) != 1 or plain[0][0] != n:
        raise Unreadable(f"expected three dollar amounts and one count, read {dollars} and {plain}")
    p1, p2, total = dollars
    truth = (({X: Q(1), Y: Q(1)}, n), ({X: p1, Y: p2}, total))
    hits = [_says(_total_rows(c), truth, X, Y) for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options state both facts")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed system does not state both facts")
    return "a count and a money total"


REL_EASY = re.compile(r"Together, (.+?) and (.+?) added up to (\d[\d,]*)\. (.+?) was (twice|\d+ times) (.+?)\. "
                      r"What was (.+?)\?$")


def check_relation_easy_alt2(item) -> str:
    """A total of two counts, one k times the other: the asked count, read from the page."""
    m = REL_EASY.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    one, two, g, big, k, small, asked = m.groups()
    if {_same(one), _same(two)} != {_same(big), _same(small)} or _same(big) == _same(small):
        raise Unreadable("the sentences do not name the same two counts")
    k = Q(2) if k == "twice" else _num(k.split()[0])
    lo = _num(g) / (k + 1)
    want = k * lo if _same(asked) == _same(big) else lo if _same(asked) == _same(small) else None
    if want is None:
        raise Unreadable(f"the question names neither count: {asked!r}")
    hits = [_num(c) == want for c in item.choices]
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options are {want}")
    if not hits[_keyed(item)]:
        raise AssertionError(f"the right option is {want}, not the keyed one")
    return "a multiple and a total"


CHECKS.update({
    "sys.relation_pair_alt2": check_relation_pair_alt2,
    "sys.model_total_value_alt1": check_total_value_alt1,
    "sys.relation_pair_easy1_alt2": check_relation_easy_alt2,
})


REL_MODEL = re.compile(r"(?:^|\. )([A-Z][^.]*?) was (\d+) times ([^.]*?), and the two numbers added up to "
                       r"(\d[\d,]*)\. If ([a-z]) is (.+?) and ([a-z]) is (.+?), which system of equations "
                       r"represents this situation\?$")


def check_model_relation_alt1(item) -> str:
    """One count k times the other and their total: the system x = k y, x + y = t, by the letters the stem
    gives each count."""
    m = REL_MODEL.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    big, k, small, t, l1, d1, l2, d2 = m.groups()
    if _same(d1) == _same(big) and _same(d2) == _same(small):
        X, Y = l1, l2
    elif _same(d2) == _same(big) and _same(d1) == _same(small):
        X, Y = l2, l1
    else:
        raise Unreadable("the letters do not name the two counts")
    k, t = _num(k), _num(t)
    truth = (({X: Q(1), Y: -k}, Q(0)), ({X: Q(1), Y: Q(1)}, t))
    _one_right(item, truth, X, Y)
    return "a multiple and a total, as a system"


CHECKS["sys.model_relation_alt1"] = check_model_relation_alt1


def _moved(it):
    import copy
    bad = copy.deepcopy(it)
    bad.answer = "ABCD"[(_keyed(it) + 1) % 4]
    return bad


# ------------------------------- task 3 wave 3 (W3g): scenario siblings, read off the page

PS_PRICES = re.compile(r"The (?P<m>[a-z ]+?) (?:of|for) each (?P<a>.+?) is (?P<pa>\$?\d[\d,]*(?:\.\d+)?)[a-z ]*, and "
                       r"the (?P=m) (?:of|for) each (?P<b>.+?) is (?P<pb>\$?\d[\d,]*(?:\.\d+)?)[a-z ]*\. ")
PS_SUM = re.compile(r"(?:^|\. )(?P<s>[A-Z][^.]*? add up to (?P<n>\d[\d,]*))\. (?P<ask>What is .+\?)$")


def check_purchase_solve_alt1(item) -> str:
    """Two per-item values, a total and a count in all: x + y = n and p x + q y = t, solved from the page."""
    m, s = PS_PRICES.search(item.stem), PS_SUM.search(item.stem)
    if m is None or s is None:
        raise Unreadable(item.stem)
    pa, pb = _num(m.group("pa").lstrip("$")), _num(m.group("pb").lstrip("$"))
    between = item.stem[m.end():s.start("s")]
    totals = [_num(t.lstrip("$")) for t in TOKEN.findall(between)]
    if len(totals) != 1:
        raise Unreadable(f"expected one total between the prices and the count, read {totals}")
    t, n = totals[0], _num(s.group("n"))
    if pa == pb:
        raise AssertionError("two equal values leave nothing to solve")
    x = (t - pb * n) / (pa - pb)
    y = n - x
    if x.denominator != 1 or y.denominator != 1 or x <= 0 or y <= 0:
        raise AssertionError(f"the page solves to {x} and {y}, not two counts")
    sent_ = s.group("s")[:-len(f" add up to {s.group('n')}")]
    ask = s.group("ask")
    spend = re.match(r"What is the total [a-z ]+, in dollars, (?:of|for) the (.+)\?$", ask)
    if spend:
        if not sent_.lower().startswith(f"the number of {spend.group(1)}"):
            raise Unreadable(f"the dollars asked for are not the first kind's: {spend.group(1)!r}")
        _numeric(item, pa * x)
        return "the dollars for one kind"
    what = re.match(r"What is (.+)\?$", ask).group(1)
    if sent_.startswith(what[:1].upper() + what[1:] + " and "):
        _numeric(item, x)
    elif sent_.endswith(" and " + what):
        _numeric(item, y)
    else:
        raise Unreadable(f"the question names neither count: {what!r}")
    return "one count of two"


MP_BUY = re.compile(r"(?P<n1>[A-Z][a-z]+) bought (?P<p1>\d+) (?P<A>.+?) and (?P<q1>\d+) (?P<B>.+?) for a total of "
                    r"\$(?P<t1>[\d,]+(?:\.\d+)?), and (?P<n2>[A-Z][a-z]+) bought (?P<p2>\d+) (?P=A) and (?P<q2>\d+) "
                    r"(?P=B) for a total of \$(?P<t2>[\d,]+(?:\.\d+)?)\. ")
MP_ASK = re.compile(r"if (?P<vx>[a-z]) is the price, in dollars, of each (?P<a>.+?) and (?P<vy>[a-z]) is the price, "
                    r"in dollars, of each (?P<b>.+?)\?$")


def check_model_purchase_alt1(item) -> str:
    """Two purchases of the same two items: p1 x + q1 y = t1 and p2 x + q2 y = t2, the letters as the stem names
    them."""
    m, a = MP_BUY.search(item.stem), MP_ASK.search(item.stem)
    if m is None or a is None:
        raise Unreadable(item.stem)
    if m.group("n1") == m.group("n2"):
        raise AssertionError("one customer named twice")
    # the plural each count names must be the item each letter prices
    for many, one in ((m.group("A"), a.group("a")), (m.group("B"), a.group("b"))):
        if many.split(" ")[0][:3] != one.split(" ")[0][:3]:
            raise Unreadable(f"{many!r} is not the plural of {one!r}")
    u, v = a.group("vx"), a.group("vy")
    g = {k: _num(m.group(k)) for k in ("p1", "q1", "t1", "p2", "q2", "t2")}
    truth = (({u: g["p1"], v: g["q1"]}, g["t1"]), ({u: g["p2"], v: g["q2"]}, g["t2"]))
    # this template joins its two equations with "and", so a total's thousands comma never reads as the join
    hits = []
    for c in item.choices:
        parts = c.split(" and ")
        if len(parts) != 2:
            raise Unreadable(c)
        hits.append(_says([brow(x) for x in parts], truth, u, v))
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} options state both facts")
    if not hits[_keyed(item)]:
        raise AssertionError("the keyed system does not state both facts")
    return "two purchases"


CHECKS.update({
    "sys.purchase_solve_alt1": check_purchase_solve_alt1,
    "sys.model_purchase_alt1": check_model_purchase_alt1,
})


def _w3g_cases() -> list:
    """Faults for the W3g siblings: each keyed to one of its own named mistakes."""
    import copy
    out = []
    for s in range(200):                 # a count question keyed with the other count
        it = generate("sys.purchase_solve_alt1", s)
        hit = [i for i, r in enumerate(it.reasons or []) if r.endswith(" instead") and r.startswith("found the")]
        if it.fmt == "mcq" and hit:
            bad = copy.deepcopy(it)
            bad.answer = "ABCD"[hit[0]]
            out.append(("sys.purchase_solve_alt1: keyed with the other count", bad, check_purchase_solve_alt1))
            break
    for s in range(200):                 # a grid-in keyed with the count where the dollars are asked
        it = generate("sys.purchase_solve_alt1", s)
        if it.fmt == "spr" and "in dollars" in it.stem:
            bad = copy.deepcopy(it)
            bad.answer = it.spr_mistakes[0].value.plain()
            out.append(("sys.purchase_solve_alt1: dollars asked, the count keyed", bad, check_purchase_solve_alt1))
            break
    it = generate("sys.model_purchase_alt1", 0)          # keyed with the swapped totals
    bad = copy.deepcopy(it)
    bad.answer = "ABCD"[[i for i, r in enumerate(it.reasons) if r.startswith("gave each purchase")][0]]
    out.append(("sys.model_purchase_alt1: keyed with the swapped totals", bad, check_model_purchase_alt1))
    return out


def selftest() -> int:
    """Show the T8 readers failing once each: a check nobody has seen fail is worth nothing."""
    import copy
    cases = []
    for s in range(200):                 # a difference draw keyed with the other count
        it = generate("sys.relation_pair_alt2", s)
        if it.fmt == "mcq" and any("other group" in r for r in it.reasons):
            bad = copy.deepcopy(it)
            bad.answer = "ABCD"[[i for i, r in enumerate(it.reasons) if "other group" in r][0]]
            cases.append(("sys.relation_pair_alt2: keyed with the other count", bad, check_relation_pair_alt2))
            break
    for s in range(200):                 # a grid-in keyed with y
        it = generate("sys.relation_pair_alt2", s)
        if it.fmt == "spr":
            bad = copy.deepcopy(it)
            bad.answer = it.spr_mistakes[0].value.plain() if it.spr_mistakes else "0"
            cases.append(("sys.relation_pair_alt2: grid-in keyed with the other count", bad,
                          check_relation_pair_alt2))
            break
    it = generate("sys.model_total_value_alt1", 0)    # the key printed a second time, scaled by 2
    bad = copy.deepcopy(it)
    key = it.choices[_keyed(it)]
    other = (_keyed(it) + 1) % 4
    bad.choices = list(it.choices)
    c, v = key.split(", ")
    bad.choices[other] = f"2{c.split(' = ')[0].replace(' + ', ' + 2')} = {2 * _num(c.split(' = ')[1])}, {v}"
    cases.append(("sys.model_total_value_alt1: the key printed again, doubled", bad, check_total_value_alt1))
    it = generate("sys.relation_pair_easy1_alt2", 0)    # the key moved a letter
    cases.append(("sys.relation_pair_easy1_alt2: the key moved a letter",
                  _moved(it), check_relation_easy_alt2))
    it = generate("sys.model_relation_alt1", 0)          # the key moved a letter
    cases.append(("sys.model_relation_alt1: the key moved a letter", _moved(it), check_model_relation_alt1))
    cases += _w3g_cases()
    worst = 0
    for what, item, checker in cases:
        try:
            checker(item)
            print(f" FAIL  {what}: not caught")
            worst = 1
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {what}: {exc}")
    return worst


# ------------------------------------------------------------------ driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=600,
                    help="seeds to try per template (default 600)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--selftest", action="store_true",
                    help="inject faults into the task 3 scenario siblings and show each caught")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    names = args.template or list(CHECKS)

    worst = 0
    for name in names:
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
        print(f"{mark} {name:<26} {made:>5,} items, {bad} defects   ({what})")
        worst |= 1 if bad else 0
    return worst


if __name__ == "__main__":
    sys.exit(main())
