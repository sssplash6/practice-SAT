"""New kinds of Circles question found in Bluebook practice tests 4 to 11.

No existing template could reproduce these, so each one is a new template.
Every wrong answer comes from a named pool, so a Bluebook item can pick the
three it printed with `wrongs=[...]`, and a free draw takes them in pool
order. None of these templates calls a helper an older template calls. They
import only the shared rendering functions in render.py and figures.py.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as F

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble, assemble_text, gridin_mistakes
from ..figures import circle_on_grid, circle_with_points
from ..render import MINUS, num, pi_back, point, sq_term, standard_equation

__all__ = ["exact_tan", "point_range", "inscribed_rectangle", "inscribed_square",
           "tangent_point", "shift_and_scale", "right_chord", "center_radius",
           "radii_triangle", "radian_sum", "diameters_arcs", "axis_tangent",
           "diameter_endpoints"]

UNITS = (("inches", "inch"), ("centimeters", "centimeter"), ("feet", "foot"),
         ("meters", "meter"))


def _named(pool: dict, wrongs) -> list[Mis]:
    """The pool in its own order, or the three a source item printed."""
    if wrongs:
        return [pool[w] for w in wrongs]
    return list(pool.values())


def _signed(v) -> str:
    """'+ 4' or '− 4': a signed offset inside a printed coordinate."""
    return f"+ {num(v)}" if v >= 0 else f"{MINUS} {num(-v)}"


# ======================================================== tan of a big angle

# tan at the multiples of 30 degrees whose value carries a root of 3
TAN3 = {30: E(F(1, 3), 0, 3), 60: E(1, 0, 3), 120: -E(1, 0, 3), 150: -E(F(1, 3), 0, 3),
        210: E(F(1, 3), 0, 3), 240: E(1, 0, 3), 300: -E(1, 0, 3), 330: -E(F(1, 3), 0, 3)}


def exact_tan(rng: random.Random, seed: int, *, num_=None, den=None, wrongs=None) -> Item:
    """tan of a large multiple of pi/3 or pi/6 (t5.m1.19).

    Strip the whole half turns, land on 60 or 30 degrees in some quadrant, and
    read the value off the circle. The wrong answers come from the two steps
    a student can get wrong: the sign the quadrant gives and the reciprocal
    that tan and cot share.
    """
    den = den or rng.choice([3, 6])
    n = num_ or rng.randint(2 * den + 1, 400)
    c = F(n, den)
    deg = (180 * c) % 360
    if deg.denominator != 1 or int(deg) not in TAN3:
        raise ItemError("only angles whose tangent carries a root of 3 keep four look-alikes")
    key = TAN3[int(deg)]
    if key.coef < 0:
        sign_why = "used the reference angle's tangent without the sign its quadrant gives"
        rec_sign_why = "took the reciprocal and dropped the quadrant's sign"
    else:
        quad = "I" if int(deg) < 90 else "III"
        sign_why = f"made the tangent negative, though it is positive in quadrant {quad}"
        rec_sign_why = (f"took the reciprocal and made it negative, though the tangent is "
                        f"positive in quadrant {quad}")
    pool = {
        "sign": Mis(sign_why, -key),
        "reciprocal": Mis("gave the cotangent, the reciprocal of the tangent", E(1) / key),
        "reciprocal_sign": Mis(rec_sign_why, -(E(1) / key)),
    }
    stem = rng.choice([
        f"What is the value of tan {pi_back(E(c, 1))} ?",
        f"What is the value of tan {pi_back(E(c, 1))}, where the angle is measured in "
        f"radians?",
    ])
    red = c % 2
    turns = c - red
    rationale = (f"{pi_back(E(c, 1))} is {pi_back(E(turns, 1))} more than "
                 f"{pi_back(E(red, 1))}, and {pi_back(E(turns, 1))} is a whole number of "
                 f"turns, so the tangent is tan {int(deg)}° = {key.plain()}.")
    P = {"kind": "circles_exact_tan", "num": n, "den": den}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng, signed=True,
                                               named_only=True)
    return Item("circles.exact_tan", "the unit circle", "medium", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ================================================ a coordinate a circle allows

def point_range(rng: random.Random, seed: int, *, h=None, k=None, r=None, axis=None,
                value=None, wrongs=None) -> Item:
    """(a, b) lies on the circle: which value could a be (t5.m1.22)?

    The x-coordinates of a circle's points run from h - r to h + r and no
    further, so the key is the one option inside that interval.
    """
    h = h if h is not None else rng.choice([i for i in range(-20, 21) if i])
    k = k if k is not None else rng.choice([i for i in range(-20, 21) if i])
    r = r or rng.randint(3, 15)
    axis = axis or rng.choice(["a", "a", "b"])
    c, other = (h, k) if axis == "a" else (k, h)
    lo, hi = c - r, c + r
    if value is None:
        value = rng.choice([v for v in range(lo + 1, hi) if v != c])
    if not lo <= value <= hi:
        raise ItemError("the keyed value is not reachable on the circle")
    key = E(value)
    pool = {
        "outside_low": Mis("went one unit past the circle: the coordinate can be at most "
                           "the radius below the center's", E(lo - 1)),
        "radius": Mis("gave the radius instead of a coordinate", E(r)),
        "center_other": Mis("used the center's other coordinate", E(other)),
        "outside_high": Mis("went one unit past the circle: the coordinate can be at most "
                            "the radius above the center's", E(hi + 1)),
        "sign_flip": Mis("read the center with the wrong sign, so the interval moved",
                         E(-c + r)),
        "r_squared": Mis("used the right side, the square of the radius", E(r * r)),
    }
    # a value inside [lo, hi] is a coordinate some point of the circle has,
    # so it would be a second correct answer
    pool = {n: m for n, m in pool.items() if not lo <= float(m.value) <= hi}
    if wrongs and any(w not in pool for w in wrongs):
        raise ItemError("a named wrong answer is reachable on the circle")
    eq = standard_equation(h, k, num(r * r))
    stem = (f"{eq}\nThe graph of the given equation is a circle in the xy-plane. The point "
            f"(a, b) lies on the circle. Which of the following is a possible value for "
            f"{axis} ?")
    var = "x" if axis == "a" else "y"
    rationale = (f"The circle has center {point(h, k)} and radius {r}, so the {var}-coordinate "
                 f"of a point on it is between {num(c)} {MINUS} {r} = {num(lo)} and "
                 f"{num(c)} + {r} = {num(hi)}. Only {num(value)} is in that interval.")
    P = {"kind": "circles_point_range", "h": h, "k": k, "r": r, "axis": axis,
         "value": value}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng, signed=True,
                                               fillers="shift", named_only=True)
    return Item("circles.point_range", "points on a circle", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# ===================================================== polygons in a circle

def inscribed_rectangle(rng: random.Random, seed: int, *, short=None, ask=None,
                        frame=None, fmt="spr") -> Item:
    """A rectangle whose diagonal is twice its short side (t5.m2.21).

    That fixes a 30-60-90 triangle, so the long side is short * root 3, the
    area is short^2 * root 3, and the diagonal, a diameter, is 2 * short.
    """
    s = short or rng.randint(2, 99)
    ask = ask or rng.choice(["diameter", "diameter", "radius"])
    frame = frame or rng.choice(["twice", "root3"])
    area = s * s
    key = E(2 * s) if ask == "diameter" else E(s)
    mistakes = [
        Mis("gave the radius, which equals the short side, instead of the diameter"
            if ask == "diameter" else "gave the diameter instead of the radius",
            E(s) if ask == "diameter" else E(2 * s)),
        Mis("used the number in front of √3 in the area as the answer", E(area)),
        Mis("doubled the diagonal, as if it were a radius", key * E(2)),
    ]
    given = ("The diagonal of the rectangle is twice the length of the shortest side of "
             "the rectangle." if frame == "twice" else
             "The longer side of the rectangle is √3 times the length of the shorter side.")
    stem = (f"A rectangle is inscribed in a circle, such that each vertex of the rectangle "
            f"lies on the circumference of the circle. {given} The area of the rectangle is "
            f"{num(area)}√3 square units. What is the length, in units, of the {ask} of the "
            f"circle?")
    rationale = (f"With short side s, the long side is s√3 and the area is s²√3 = "
                 f"{num(area)}√3, so s = {s}. The diagonal is 2s = {2 * s}, and it is a "
                 f"diameter of the circle, so the {ask} is {key.plain()}.")
    P = {"kind": "circles_inscribed_rectangle", "area_coef": area, "ask": ask}
    return Item("circles.inscribed_rectangle", "polygons inscribed in a circle", "hard",
                seed, stem, "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, mistakes))


def inscribed_square(rng: random.Random, seed: int, *, side=None, unit=..., wrongs=None
                     ) -> Item:
    """A square in a circle has the diameter for its diagonal (t9.m2.24).

    The radius is printed as side times root 2 over 2, unsimplified, which is
    how the test prints it: 20√2/2.
    """
    s = side or rng.randint(2, 60)
    if unit is ...:
        unit = rng.choice(UNITS + (None,))
    r_text = f"{num(s)}√2/2"
    radius = E(F(s, 2), 0, 2)
    key = E(s)
    pool = {
        "radius": Mis("gave the radius of the circle", radius),
        "diagonal": Mis("gave the diagonal, the diameter, instead of the side", E(2) * radius),
        "times_root2": Mis("multiplied the diameter by √2 instead of dividing by it",
                           E(2) * radius * E(1, 0, 2)),
        "half_side": Mis("divided the radius by √2, as if the radius were the diagonal",
                         radius / E(1, 0, 2)),
    }

    def shown(v):
        return r_text if v == radius else v.plain()

    many = f" {unit[0]}" if unit else ""
    in_units = f", in {unit[0]}," if unit else ""
    stem = (f"A square is inscribed in a circle. The radius of the circle is {r_text}{many}. "
            f"What is the side length{in_units} of the square?")
    rationale = (f"The diagonal of the square is a diameter, 2({r_text}) = {num(s)}√2, and a "
                 f"square's diagonal is its side times √2, so the side is {s}.")
    P = {"kind": "circles_inscribed_square", "radius": float(radius)}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               fmt_value=shown, named_only=True)
    return Item("circles.inscribed_square", "polygons inscribed in a circle", "medium", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================================== a point on the tangent line

def tangent_point(rng: random.Random, seed: int, *, h=None, k=None, dx=None, dy=None,
                  step=None, label=None, wrongs=None) -> Item:
    """Which point lies on the tangent at P (t5.m2.26)?

    The tangent is perpendicular to the radius, so from P it runs along
    (-dy, dx) or (dy, -dx). Every wrong point is checked to be off that line.
    """
    h = h if h is not None else rng.randint(-9, 9)
    k = k if k is not None else rng.randint(-9, 9)
    if dx is None or dy is None:
        dx, dy = rng.randint(-7, 7), rng.randint(-7, 7)
    if dx == 0 or dy == 0 or math.gcd(abs(dx), abs(dy)) != 1:
        raise ItemError("the radius needs a slanted, reduced direction")
    lab = label or rng.choice(["t", "k", "m", "p"])
    step = step or rng.choice([1, 1, -1, 2])
    px, py = h + dx, k + dy
    ux, uy = -dy, dx                    # along the tangent
    if ux < 0:
        ux, uy = -ux, -uy
    key_pt = (px + step * ux, py + step * uy)
    slope = F(uy, ux)
    pool = {
        "intercept": Mis("used the slope of the tangent line as its y-intercept",
                         (0, slope)),
        "from_center": Mis("moved along the tangent's direction from the center instead of "
                           "from the point of tangency", (h + ux, k + uy)),
        "no_reciprocal": Mis("changed the sign of the radius's slope but did not take the "
                             "reciprocal", (px + abs(dx), py + abs(dx) * F(-dy, dx))),
        "along_radius": Mis("moved along the radius instead of at a right angle to it",
                            (px + dx, py + dy)),
    }

    def on_tangent(p) -> bool:
        return (F(p[0]) - px) * uy - (F(p[1]) - py) * ux == 0

    for name, m in pool.items():
        if on_tangent(m.value) and (not wrongs or name in wrongs):
            raise ItemError(f"the {name} point happens to lie on the tangent line")
    wrong = [Mis(m.reason, point(*m.value)) for m in _named(pool, wrongs)]
    key_text = point(*key_pt)
    stem = rng.choice([
        f"A circle in the xy-plane has its center at {point(h, k)}. Line {lab} is tangent to "
        f"this circle at the point {point(px, py)}. Which of the following points also lies "
        f"on line {lab} ?",
        f"In the xy-plane, line {lab} is tangent at {point(px, py)} to the circle with center "
        f"{point(h, k)}. Which of the following points also lies on line {lab} ?",
    ])
    rationale = (f"The radius to {point(px, py)} has slope {num(F(dy, dx))}, so the tangent, "
                 f"perpendicular to it, has slope {num(slope)}. Moving {num(step * ux)} in x "
                 f"and {num(step * uy)} in y from {point(px, py)} keeps that slope and reaches "
                 f"{key_text}.")
    # the audit is handed every printed point and decides which is on the line
    P = {"kind": "circles_tangent_point", "h": h, "k": k, "px": px, "py": py,
         "points": [[str(F(x)), str(F(y))] for x, y in
                    [key_pt] + [m.value for m in _named(pool, wrongs)]]}
    choices, reasons, letter = assemble_text(key_text, wrong, rng)
    return Item("circles.tangent_point", "tangents to a circle", "hard", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)


# ===================================== moved and grown at once, with a figure

SHIFTS = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}
OPPOSITE = {"right": "left", "left": "right", "up": "down", "down": "up"}
TIMES = {2: "2 times", 3: "3 times", 4: "4 times"}


def _scaled_eq(h, k, lead: int, rhs: str) -> str:
    """2(x + 2)² + 2(y + 6)² = 9, or the plain form when lead is 1."""
    if lead == 1:
        return standard_equation(h, k, rhs)
    return f"{lead}{sq_term('x', h)} + {lead}{sq_term('y', k)} = {rhs}"


def shift_and_scale(rng: random.Random, seed: int, *, h=None, k=None, r=None,
                    direction=None, shift=None, scale=None, wrongs=None) -> Item:
    """Circle B is circle A slid along an axis with its radius multiplied (t6.m1.23).

    The right side is printed as (scale²)(r²), the way the test prints it, so
    the question is about which factor goes where, not about multiplying.
    """
    h = h if h is not None else rng.randint(-5, 5)
    k = k if k is not None else rng.randint(-5, 5)
    r = r or rng.randint(2, 4)
    direction = direction or rng.choice(list(SHIFTS))
    shift = shift or rng.randint(2, 9)
    scale = scale or rng.choice([2, 3])
    ux, uy = SHIFTS[direction]
    nh, nk = h + ux * shift, k + uy * shift
    bh, bk = h - ux * shift, k - uy * shift          # the wrong way
    r2 = r * r
    grown = f"({scale * scale})({r2})"
    key_text = standard_equation(nh, nk, grown)
    pool = {
        "scaled_lhs": Mis("multiplied the squared terms by the scale factor instead of "
                          "multiplying the right side by its square",
                          _scaled_eq(nh, nk, scale, str(r2))),
        "wrong_way": Mis(f"moved the center {OPPOSITE[direction]} instead of {direction}",
                         standard_equation(bh, bk, grown)),
        "both": Mis(f"scaled the squared terms and moved the center {OPPOSITE[direction]}",
                    _scaled_eq(bh, bk, scale, str(r2))),
        "unsquared": Mis("multiplied the right side by the scale factor instead of by its "
                         "square", standard_equation(nh, nk, f"({scale})({r2})")),
    }
    eq_a = standard_equation(h, k, str(r2))
    fig = circle_on_grid(min(h - r - 2, -2), max(h + r + 2, 2), min(k - r - 2, -2),
                         max(k + r + 2, 2), h, k, r, step=1 if r < 3 else 2)
    stem = (f"Circle A (shown) is defined by the equation {eq_a}. Circle B (not shown) is the "
            f"result of shifting circle A {direction} {shift} units and increasing the radius "
            f"so that the radius of circle B is {TIMES[scale]} the radius of circle A. Which "
            f"equation defines circle B ?")
    rationale = (f"Shifting {direction} {shift} units moves the center from {point(h, k)} to "
                 f"{point(nh, nk)}. Multiplying the radius by {scale} multiplies its square, "
                 f"{r2}, by {scale * scale}, so circle B is {key_text}.")
    P = {"kind": "circles_shift_and_scale", "h": h, "k": k, "r2": r2, "dir": direction,
         "shift": shift, "scale": scale}
    choices, reasons, letter = assemble_text(key_text, _named(pool, wrongs), rng)
    return Item("circles.shift_and_scale", "transforming a circle", "hard", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, figure=fig,
                params=P)


# ============================================== a right angle at the center

def _squarefree(n: int) -> bool:
    return all(n % (p * p) for p in range(2, int(math.isqrt(n)) + 1))


def right_chord(rng: random.Random, seed: int, *, p=None, q=None, flip=None, sx=None,
                sy=None, wrongs=None) -> Item:
    """Two radii at a right angle: the chord is the radius times root 2 (t6.m2.25).

    Point A is printed as (h + p, k + root q) from the center (h, k), so the
    radius has to come out of the distance formula first: r² = p² + q.
    """
    p = p or rng.randint(1, 9)
    q = q or rng.randint(2, 150)
    flip = rng.random() < 0.3 if flip is None else flip
    sx = sx or rng.choice([1, 1, -1])
    sy = sy or rng.choice([1, 1, -1])
    if not _squarefree(q) or q == 1:
        raise ItemError("the root in the coordinate should not simplify")
    r2 = p * p + q
    key = E(1, 0, 2 * r2)
    if key.rad == 1:
        raise ItemError("the chord came out rational")
    pool = {
        "double_root": Mis("doubled the root in the coordinate as if it were the radius and "
                           "AB were a diameter", E(2, 0, q)),
        "r2_root2": Mis("used r², not r, as the radius before multiplying by √2",
                        E(r2, 0, 2)),
        "r2_root3": Mis("used r² as the radius and the √3 of a 30-60-90 triangle",
                        E(r2, 0, 3)),
        "diameter": Mis("treated AB as a diameter", E(2, 0, r2)),
        "radius": Mis("gave the radius instead of the chord", E(1, 0, r2)),
    }
    root = f"{'+' if sy > 0 else MINUS} √{q}"
    a_pt = (f"(h {root}, k {_signed(sx * p)})" if flip
            else f"(h {_signed(sx * p)}, k {root})")
    stem = (f"In the xy-plane, a circle has center C with coordinates (h, k). Points A and B "
            f"lie on the circle. Point A has coordinates {a_pt}, and ∠ACB is a right angle. "
            f"What is the length of AB ?")
    rationale = (f"The radius CA is √({p}² + (√{q})²) = √{r2}. CA and CB are radii at a right "
                 f"angle, so AB = √{r2} · √2 = {key.plain()}.")
    P = {"kind": "circles_right_chord", "p": p, "q": q}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               named_only=True)
    return Item("circles.right_chord", "chords and central angles", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ===================================== center and radius, with a letter in it

def center_radius(rng: random.Random, seed: int, *, h=None, r=None, sym=None, which=None,
                  wrongs=None) -> Item:
    """(x - 13)² + (y - k)² = 64: which statement gives center and radius (t7.m1.15)?"""
    h = h if h is not None else rng.choice([i for i in range(-20, 21) if i])
    r = r or rng.randint(2, 15)
    which = which or rng.choice(["y", "y", "x"])
    sym = sym or rng.choice(["k", "h", "a", "b", "c"])
    if abs(h) == r or abs(h) == r * r:
        raise ItemError("the radius would also be a coordinate of the center")
    n = num(h)
    ctr = (n, sym) if which == "y" else (sym, n)
    term = f"(x {_signed(-h)})²" if which == "y" else f"(y {_signed(-h)})²"
    sym_term = f"(y {MINUS} {sym})²" if which == "y" else f"(x {MINUS} {sym})²"
    eq = f"{term} + {sym_term}" if which == "y" else f"{sym_term} + {term}"
    eq += f" = {num(r * r)}"

    def says(c, rad) -> str:
        return f"The center is at ({c[0]}, {c[1]}) and the radius is {num(rad)}."

    key_text = says(ctr, r)
    flipped = (num(-h), sym) if which == "y" else (sym, num(-h))
    pool = {
        "swap": Mis("swapped the two coordinates of the center", says(ctr[::-1], r)),
        "swap_square": Mis("swapped the coordinates and gave r² as the radius",
                           says(ctr[::-1], r * r)),
        "square": Mis("gave the right side, r², as the radius", says(ctr, r * r)),
        "sign": Mis("kept the sign printed in the equation for the center's coordinate",
                    says(flipped, r)),
    }
    stem = (f"A circle in the xy-plane has the equation {eq}. Which of the following gives "
            f"the center of the circle and its radius?")
    rationale = (f"In (x {MINUS} h)² + (y {MINUS} k)² = r², the center is (h, k) and the "
                 f"right side is r², so the center is ({ctr[0]}, {ctr[1]}) and the radius is "
                 f"√{num(r * r)} = {r}.")
    P = {"kind": "circles_center_radius", "h": h, "r": r, "sym": sym, "which": which}
    choices, reasons, letter = assemble_text(key_text, _named(pool, wrongs), rng)
    return Item("circles.center_radius", "the equation of a circle", "easy", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, params=P)


# =============================================== two radii make a triangle

def radii_triangle(rng: random.Random, seed: int, *, mode=None, r=None, perimeter=None,
                   central=None, unit=..., fmt=None, labels=None, wrongs=None) -> Item:
    """Two sides of triangle PQR are radii (t7.m1.22, t8.m2.20).

    `perimeter`: the third side is the perimeter less two radii. `angle`: the
    triangle is isosceles, so each base angle is (180 - central) / 2.
    """
    mode = mode or rng.choice(["perimeter", "angle"])
    c, a, b = labels or rng.choice([("P", "Q", "R"), ("O", "R", "S"), ("O", "A", "B"),
                                    ("C", "M", "N")])
    if mode == "perimeter":
        r = r or rng.randint(3, 30)
        side = (perimeter - 2 * r) if perimeter else rng.randint(1, 2 * r - 1)
        perimeter = perimeter or 2 * r + side
        if not 0 < side < 2 * r or side == r:
            raise ItemError("the third side must close an isosceles, not equilateral, triangle")
        if unit is ...:
            unit = rng.choice(UNITS)
        u = unit[0]
        fmt = fmt or ("mcq" if rng.random() < 0.7 else "spr")
        key = E(side)
        pool = {
            "r_root2": Mis(f"assumed angle {a}{c}{b} is a right angle, so the third side is "
                           f"the radius times √2", E(r, 0, 2)),
            "side_root2": Mis("multiplied the right answer by √2, as for a right isosceles "
                              "triangle", E(side, 0, 2)),
            "radius": Mis("gave the radius, the length of the other two sides", E(r)),
            "one_radius": Mis("subtracted only one radius from the perimeter",
                              E(perimeter - r)),
        }
        stem = (f"Points {a} and {b} lie on a circle with center {c}. The radius of this "
                f"circle is {r} {u}. Triangle {c}{a}{b} has a perimeter of {perimeter} {u}. "
                f"What is the length, in {u}, of {a}{b} ?")
        rationale = (f"{c}{a} and {c}{b} are radii, {r} {u} each, so {a}{b} = {perimeter} "
                     f"{MINUS} 2({r}) = {side}.")
        P = {"kind": "circles_radii_triangle", "mode": "perimeter", "r": r,
             "perimeter": perimeter}
        level = "easy"
    else:
        central = central or rng.choice(range(2, 179, 2))
        fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
        base = (180 - central) // 2
        if base == central or 2 * base == central:
            raise ItemError("a wrong answer would equal the base angle")
        key = E(base)
        pool = {
            "no_half": Mis("subtracted the central angle from 180 but did not halve it",
                           E(180 - central)),
            "half_central": Mis("halved the central angle", E(F(central, 2))),
            "central": Mis("gave the central angle", E(central)),
            "from_90": Mis("subtracted the central angle from 90 degrees",
                           E(90 - central) if central < 90 else None),
        }
        pool = {n: m for n, m in pool.items() if m.value is not None}
        tail = (" (Disregard the degree symbol when entering your answer.)"
                if fmt == "spr" else "")
        stem = (f"A circle has center {c}, and points {a} and {b} lie on the circle. In "
                f"triangle {c}{a}{b}, the measure of ∠{a}{c}{b} is {central}°. What is the "
                f"measure of ∠{a}{b}{c}, in degrees?{tail}")
        rationale = (f"{c}{a} and {c}{b} are radii, so the triangle is isosceles and its base "
                     f"angles are equal: (180 {MINUS} {central}) ÷ 2 = {base}.")
        P = {"kind": "circles_radii_triangle", "mode": "angle", "central": central}
        level = "medium"
    if fmt == "spr":
        return Item("circles.radii_triangle", "triangles made by radii", level, seed, stem,
                    "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, _named(pool, wrongs)))
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               named_only=True)
    return Item("circles.radii_triangle", "triangles made by radii", level, seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ======================================= an angle in radians, then degrees

def radian_sum(rng: random.Random, seed: int, *, first=None, extra=None, sense=None,
               labels=None, wrongs=None) -> Item:
    """Angle T is angle R plus (or minus) a radian amount: T in degrees (t8.m1.19)."""
    denoms = (2, 3, 4, 5, 6, 9, 10, 12, 18)
    first = F(*first) if first else F(rng.randint(1, 11), rng.choice(denoms))
    extra = F(*extra) if extra else F(rng.randint(1, 11), rng.choice(denoms))
    sense = sense or rng.choice(["greater", "greater", "less"])
    a, b = labels or rng.choice([("R", "T"), ("A", "B"), ("P", "Q"), ("X", "Y"), ("J", "K")])
    if first.denominator == 1 or extra.denominator == 1:
        raise ItemError("each measure should be a fraction of pi")
    total = first + extra if sense == "greater" else first - extra
    deg = 180 * total
    if deg.denominator != 1 or (180 * first).denominator != 1 or (180 * extra).denominator \
            != 1 or deg <= 0:
        raise ItemError("the measures must be whole positive numbers of degrees")
    key = E(deg)
    other = first - extra if sense == "greater" else first + extra
    pool = {
        "extra_only": Mis("converted only the amount by which the angles differ",
                          E(180 * extra)),
        "first_only": Mis(f"gave the measure of angle {a} instead of angle {b}",
                          E(180 * first)),
        "double": Mis("multiplied by 360/π instead of 180/π", E(2 * deg)),
        "wrong_op": Mis("subtracted instead of adding" if sense == "greater"
                        else "added instead of subtracting", E(180 * other)),
    }
    stem = (f"The measure of angle {a} is {pi_back(E(first, 1))} radians. The measure of "
            f"angle {b} is {pi_back(E(extra, 1))} radians {sense} than the measure of angle "
            f"{a}. What is the measure of angle {b}, in degrees?")
    rationale = (f"Angle {b} measures {pi_back(E(first, 1))} {'+' if sense == 'greater' else MINUS}"
                 f" {pi_back(E(extra, 1))} = {pi_back(E(total, 1))} radians, and multiplying "
                 f"by 180/π gives {key.plain()} degrees.")
    P = {"kind": "circles_radian_sum", "first": [first.numerator, first.denominator],
         "extra": [extra.numerator, extra.denominator], "sense": sense}
    pool = {n: m for n, m in pool.items() if float(m.value) > 0}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               named_only=True)
    return Item("circles.radian_sum", "radians to degrees", "medium", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ========================================= two diameters cut four arcs

def diameters_arcs(rng: random.Random, seed: int, *, whole=None, ratio=None, ask=None,
                   labels=None, wrongs=None) -> Item:
    """Diameters PR and QS: arc PS is m times arc PQ; what is arc QR (t9.m1.12)?

    PQ and PS together make a half circle, and vertical angles make arc QR
    equal arc PS and arc RS equal arc PQ.
    """
    m = ratio or rng.choice([2, 3, 4, 5])
    whole = whole or 2 * (m + 1) * rng.randint(1, 30)
    p, q, r, s = labels or rng.choice([("P", "Q", "R", "S"), ("A", "B", "C", "D"),
                                       ("J", "K", "L", "M"), ("W", "X", "Y", "Z")])
    ask = ask or rng.choice(["far", "far", "near"])
    if whole % (2 * (m + 1)):
        raise ItemError("the arcs should be whole multiples of pi")
    small = F(whole, 2 * (m + 1))
    big = m * small
    C = E(whole, 1)
    if ask == "far":          # arc QR, equal to arc PS
        named, key = f"{q}{r}", E(big, 1)
        pool = {
            "small": Mis(f"gave arc {p}{q}, which equals arc {r}{s}, not arc {q}{r}",
                         E(small, 1)),
            "half": Mis("gave half the circumference", C / E(2)),
            "whole_split": Mis(f"split the whole circle, not a half circle, in the ratio "
                               f"1 to {m}", C * E(F(m, m + 1))),
            "whole": Mis("gave the whole circumference", C),
        }
    else:                     # arc RS, equal to arc PQ
        named, key = f"{r}{s}", E(small, 1)
        pool = {
            "big": Mis(f"gave arc {p}{s}, which equals arc {q}{r}, not arc {r}{s}",
                       E(big, 1)),
            "half": Mis("gave half the circumference", C / E(2)),
            "whole_split": Mis(f"split the whole circle, not a half circle, in the ratio "
                               f"1 to {m}", C * E(F(1, m + 1))),
            "whole": Mis("gave the whole circumference", C),
        }
    times = {2: "twice", 3: "three times", 4: "four times", 5: "five times"}[m]
    theta = 180 / (m + 1)                 # arc PQ, drawn to scale
    pts = {q: 270 + theta / 2, p: 270 - theta / 2}
    pts[r], pts[s] = (pts[p] + 180) % 360, (pts[q] + 180) % 360
    fig = circle_with_points(pts, diameters=(p, q))
    stem = (f"The circle shown has center O, circumference {C.plain()}, and diameters {p}{r} "
            f"and {q}{s}. The length of arc {p}{s} is {times} the length of arc {p}{q}. What "
            f"is the length of arc {named} ?")
    rationale = (f"Arcs {p}{q} and {p}{s} make up half the circle, {(C / E(2)).plain()}, in "
                 f"the ratio 1 to {m}, so arc {p}{q} is {E(small, 1).plain()} and arc {p}{s} "
                 f"is {E(big, 1).plain()}. Vertical angles at O make arc {named} equal to arc "
                 f"{p + s if ask == 'far' else p + q}, {key.plain()}.")
    P = {"kind": "circles_diameters_arcs", "whole": whole, "ratio": m, "ask": ask}
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               named_only=True)
    return Item("circles.diameters_arcs", "arcs of a circle", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, figure=fig, params=P)


# ================================== touching an axis at exactly one point

def axis_tangent(rng: random.Random, seed: int, *, r=None, axis=None, key_center=None,
                 centers=None, frame=None) -> Item:
    """Which circle meets the y-axis at exactly one point (t10.m1.23)?

    A circle meets the y-axis once when its center is exactly r from it,
    |h| = r. The wrong circles miss it, cross it twice, or touch the other axis.
    """
    r = r or rng.randint(2, 12)
    axis = axis or rng.choice(["y", "y", "x"])
    frame = rng.choice([0, 1, 2, 3]) if frame is None else frame
    far_c = rng.choice([v for v in range(r + 1, 2 * r + 6)])
    near_c = rng.choice([v for v in range(1, r)] or [0])
    free = rng.choice([v for v in range(1, 16) if v != r])
    other = "x" if axis == "y" else "y"
    if axis == "y":
        key_c = key_center or (r * rng.choice([1, -1]), free)
        wrong_named = {
            "far": ("far", (far_c, far_c)),
            "other_axis": ("other_axis", (far_c, r)),
            "on_axis": ("on_axis", (0, free)),
            "near": ("near", (near_c, free)),
        }
    else:
        key_c = key_center or (free, r * rng.choice([1, -1]))
        wrong_named = {
            "far": ("far", (far_c, far_c)),
            "other_axis": ("other_axis", (r, far_c)),
            "on_axis": ("on_axis", (free, 0)),
            "near": ("near", (free, near_c)),
        }
    if centers:
        wrong_named = {n: (why, centers[n]) for n, (why, _) in wrong_named.items()
                       if n in centers}
    else:
        order = list(wrong_named)
        rng.shuffle(order)
        wrong_named = {n: wrong_named[n] for n in order[:3]}
    rhs = num(r * r)
    key_text = standard_equation(*key_c, rhs)

    def _why(name, c):
        """The mistake behind picking the circle centered at c, from c itself."""
        if name == "other_axis":
            return f"checked the distance to the {other}-axis instead of the {axis}-axis"
        d = abs(c[0] if axis == "y" else c[1])
        if d == 0:
            return (f"took a center on the {axis}-axis to mean one meeting point, but that "
                    f"circle crosses the axis twice")
        if d > r:
            return (f"accepted a center {num(d)} from the {axis}-axis, farther than the radius "
                    f"{r}, so that circle never meets the axis")
        return (f"accepted a center {num(d)} from the {axis}-axis, closer than the radius {r}, "
                f"so that circle crosses the axis twice")

    wrong = [Mis(_why(n, c), standard_equation(*c, rhs)) for n, (_, c) in wrong_named.items()]
    stem = [
        f"Which of the following equations represents a circle in the xy-plane that "
        f"intersects the {axis}-axis at exactly one point?",
        f"Each of the following equations represents a circle in the xy-plane with radius "
        f"{r}. Which of these circles intersects the {axis}-axis at exactly one point?",
        f"Which of the following equations represents a circle of radius {r} in the xy-plane "
        f"that is tangent to the {axis}-axis?",
        f"In the xy-plane, which of the following circles of radius {r} touches the "
        f"{axis}-axis at exactly one point?",
    ][frame]
    rationale = (f"Each circle has radius {r}. A circle meets the {axis}-axis at exactly one "
                 f"point when its center is exactly {r} from that axis, which is true of "
                 f"{key_text} only.")
    # the audit is handed every printed center and decides which one touches
    P = {"kind": "circles_axis_tangent", "r": r, "axis": axis,
         "centers": [list(key_c)] + [list(c) for _, c in wrong_named.values()]}
    choices, reasons, letter = assemble_text(key_text, wrong, rng)
    return Item("circles.axis_tangent", "circles and the axes", "medium", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)


# ===================================== the radius from a diameter's ends

# a diameter along a grid line, or a slanted one along a Pythagorean triple
LEGS = ((0, 1), (1, 0), (0, 1), (1, 0), (3, 4), (4, 3), (5, 12), (12, 5))


def diameter_endpoints(rng: random.Random, seed: int, *, ends=None, fmt=None,
                       wrongs=None) -> Item:
    """A diameter's endpoints, the center printed in the equation: r (t10.m2.20)."""
    if ends:
        (x1, y1), (x2, y2) = ends
    else:
        lx, ly = rng.choice(LEGS)
        t = rng.randint(2, 10) if lx * ly == 0 else rng.randint(1, 4)
        sx, sy = rng.choice([1, -1]), rng.choice([1, -1])
        x1, y1 = rng.randint(-12, 12), rng.randint(-12, 12)
        x2, y2 = x1 + sx * lx * t, y1 + sy * ly * t
    d2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
    d = math.isqrt(d2)
    if d * d != d2 or d % 2 or (x1 + x2) % 2 or (y1 + y2) % 2:
        raise ItemError("the radius and the center should be whole numbers")
    h, k, r = (x1 + x2) // 2, (y1 + y2) // 2, d // 2
    # along a grid line the length is a subtraction (easy); slanted, it takes
    # the distance formula
    level = "easy" if x1 == x2 or y1 == y2 else "medium"
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    key = E(r)
    legs = abs(x2 - x1) + abs(y2 - y1)
    pool = {
        "diameter": Mis("gave the length of the diameter, not the radius", E(d)),
        "r_squared": Mis("gave r², not r", E(r * r)),
        "center": Mis("gave a coordinate of the center",
                      E(k) if k > 0 else (E(h) if h > 0 else None)),
        "legs": Mis("added the changes in x and y instead of using the distance formula",
                    E(F(legs, 2)) if legs != d else None),
    }
    pool = {n: m for n, m in pool.items() if m.value is not None}
    stem = (f"A circle in the xy-plane has a diameter with endpoints {point(x1, y1)} and "
            f"{point(x2, y2)}. An equation of this circle is "
            f"{standard_equation(h, k, 'r²')}, where r is a positive constant. What is the "
            f"value of r ?")
    rationale = (f"The diameter has length √(({num(x2)} {MINUS} {num(x1)})² + ({num(y2)} "
                 f"{MINUS} {num(y1)})²) = {d}, so the radius is {r}.")
    P = {"kind": "circles_diameter_endpoints", "ends": [x1, y1, x2, y2]}
    if fmt == "spr":
        return Item("circles.diameter_endpoints", "the equation of a circle", level, seed,
                    stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, _named(pool, wrongs)))
    choices, latex, reasons, letter = assemble(key, _named(pool, wrongs), rng,
                                               named_only=True)
    return Item("circles.diameter_endpoints", "the equation of a circle", level, seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)
