"""New kinds of question found in the Bluebook practice tests (math wave m1, C2).

No original template could reproduce these seven Bluebook items, so each one
gets its own template, written to the same contract as the rest of the topic:
every number from `rng` or a keyword, an exact answer, a named pool of wrong
answers, and its own `kind` for the audit. The Bluebook item each was learned
from is named in its docstring; bluebook.py drives it with that item's numbers.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ..kit import decimal_text, gridin_wrongs, pick

__all__ = ["removed_area", "open_box", "flux_squares", "glued_prisms",
           "cube_minus_sphere", "similar_solid_sum", "prism_surface"]


def _spr_or_mcq(rng, fmt, p_spr):
    return fmt or ("spr" if rng.random() < p_spr else "mcq")


# ------------------------------------------------------- context.removed_area

REMOVED_FRAMES = [
    ((20, 100), "inches",
     lambda W, R: f"Rectangle P has an area of {W} square inches. If a rectangle with an area "
                  f"of {R} square inches is removed from rectangle P, what is the area, in "
                  f"square inches, of the resulting figure?"),
    ((200, 900), "feet",
     lambda W, R: f"A rectangular lawn has an area of {W} square feet. A rectangular patio "
                  f"with an area of {R} square feet is built on part of the lawn. How many "
                  f"square feet of lawn are left?"),
    ((300, 1200), "inches",
     lambda W, R: f"A sheet of plywood has an area of {W} square inches. A carpenter cuts a "
                  f"rectangular piece with an area of {R} square inches out of the sheet. "
                  f"What is the area, in square inches, of the plywood that remains?"),
    ((80, 300), "feet",
     lambda W, R: f"A wall has an area of {W} square feet, including a window with an area "
                  f"of {R} square feet. The window will not be painted. How many square feet "
                  f"of the wall will be painted?"),
]


def removed_area(rng: random.Random, seed: int, *, frame=None, whole=None, removed=None,
                 fmt=None, wrongs=None) -> Item:
    """One area taken out of another: subtract. Learned from Bluebook t7.m1.2."""
    frame = rng.randrange(len(REMOVED_FRAMES)) if frame is None else frame
    (lo, hi), _, text = REMOVED_FRAMES[frame]
    fmt = _spr_or_mcq(rng, fmt, 0.25)
    W = whole or rng.randint(lo, hi)
    R = removed or rng.randint(max(4, W // 12), W // 2)
    if not 0 < R < W:
        raise ItemError("the removed piece must be smaller than the whole")
    key = E(W - R)
    stem = text(f"{W:,}", f"{R:,}")
    pool = {
        "add": Mis("added the removed area instead of subtracting it", E(W + R)),
        "removed_only": Mis("gave the area of the piece that was removed", E(R)),
        "whole": Mis("gave the original area, before the piece was removed", E(W)),
        "twice": Mis("subtracted the removed area twice", E(W - 2 * R)),
    }
    P = {"kind": "removed_area", "whole": W, "removed": R}
    rationale = f"The area left is {W:,} - {R:,} = {W - R:,}."
    if fmt == "spr":
        return Item("GEO.context.removed_area", "area in context", "easy", seed, stem, "spr",
                    key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.context.removed_area", "area in context", "easy", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ----------------------------------------------------------- context.open_box

OPEN_FRAMES = [
    ("cube", lambda d: f"The length of each edge of a box is {d['e']} inches. Each side of the "
                       f"box is in the shape of a square. The box does not have a lid. What is "
                       f"the exterior surface area, in square inches, of this box without a "
                       f"lid?"),
    ("cube", lambda d: f"A carpenter builds a cube-shaped storage bin with no lid. Each edge of "
                       f"the bin is {d['e']} inches long. How many square inches of wood cover "
                       f"the outside of the bin?"),
    ("box", lambda d: f"A planter box without a lid is a right rectangular prism that is "
                      f"{d['l']} inches long, {d['w']} inches wide, and {d['h']} inches tall. "
                      f"What is the total area, in square inches, of the outside of the bottom "
                      f"and the four sides of the box?"),
    ("box", lambda d: f"An open-top aquarium is a right rectangular prism with a length of "
                      f"{d['l']} inches, a width of {d['w']} inches, and a height of {d['h']} "
                      f"inches. Glass covers the bottom and the four sides. What is the total "
                      f"area, in square inches, of the glass?"),
]


def open_box(rng: random.Random, seed: int, *, frame=None, dims=None, fmt=None,
             wrongs=None) -> Item:
    """A box with no lid: five faces, not six. Learned from Bluebook t5.m2.14."""
    frame = rng.randrange(len(OPEN_FRAMES)) if frame is None else frame
    shape, text = OPEN_FRAMES[frame]
    fmt = _spr_or_mcq(rng, fmt, 0.4)
    if dims:
        d = dict(dims)
    elif shape == "cube":
        d = {"e": rng.randint(4, 40)}
    else:
        l = rng.randint(8, 36)
        d = {"l": l, "w": rng.randint(4, l - 1), "h": rng.randint(4, 24)}
    if shape == "cube":
        e = d["e"]
        l = w = h = e
    else:
        l, w, h = d["l"], d["w"], d["h"]
    key = E(l * w + 2 * l * h + 2 * w * h)
    stem = text(d)
    pool = {
        "six_faces": Mis("included the lid, counting all six faces",
                         E(2 * (l * w + l * h + w * h))),
        "four_faces": Mis("left out the bottom as well as the lid", E(2 * l * h + 2 * w * h)),
        "volume": Mis("found the volume instead of the surface area", E(l * w * h)),
        "one_each": Mis("counted each kind of face once", E(l * w + l * h + w * h)),
        "one_face": Mis("found the area of one face only", E(l * w)),
    }
    P = {"kind": "open_box", "l": l, "w": w, "h": h}
    rationale = (f"The bottom is {l} × {w} = {l*w:,} and the four sides are 2({l} × {h}) + "
                 f"2({w} × {h}) = {2*l*h + 2*w*h:,}, so the area is {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.context.open_box", "surface area in context", "medium", seed, stem,
                    "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.context.open_box", "surface area in context", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# -------------------------------------------------------- context.flux_squares

# stem(k, rate, total): each frame defines a quantity as rate times area
FLUX_FRAMES = [
    lambda k, E_, F: (
        f"For an electric field passing through a flat surface perpendicular to it, the "
        f"electric flux of the electric field through the surface is the product of the "
        f"electric field’s strength and the area of the surface. A certain flat surface "
        f"consists of two adjacent squares, where the side length, in meters, of the larger "
        f"square is {k} times the side length, in meters, of the smaller square. An electric "
        f"field with strength {E_}.00 volts per meter passes uniformly through this surface, "
        f"which is perpendicular to the electric field. If the total electric flux of the "
        f"electric field through this surface is {F} volts · meters, what is the electric "
        f"flux, in volts · meters, of the electric field through the larger square?"),
    lambda k, E_, F: (
        f"The sunlight power falling on a flat panel that faces the sun is the product of the "
        f"sunlight's intensity and the area of the panel. A solar array is made of two square "
        f"panels, where the side length, in meters, of the larger panel is {k} times the side "
        f"length, in meters, of the smaller panel. Sunlight with an intensity of {E_} watts "
        f"per square meter falls on both panels, and the total sunlight power on the array is "
        f"{F} watts. What is the sunlight power, in watts, on the larger panel?"),
    lambda k, E_, F: (
        f"A gardener spreads fertilizer evenly at a rate of {E_} grams per square meter over "
        f"two square plots that are next to each other. The side length, in meters, of the larger plot "
        f"is {k} times the side length, in meters, of the smaller plot. If the gardener uses "
        f"{F} grams of fertilizer in all, how many grams of fertilizer are spread on the "
        f"larger plot?"),
]
FLUX_RATES = [(15, 40), (200, 1000), (20, 60)]


def flux_squares(rng: random.Random, seed: int, *, frame=None, k=None, rate=None, s=None,
                 fmt=None, wrongs=None) -> Item:
    """Rate times area over two squares in a k : 1 side ratio; find the larger one's share.

    Learned from Bluebook t5.m2.27 (electric flux). The areas are in the ratio
    k² : 1, so the larger square takes k²/(k² + 1) of the total.
    """
    frame = rng.randrange(len(FLUX_FRAMES)) if frame is None else frame
    fmt = _spr_or_mcq(rng, fmt, 0.6)
    k = k or rng.randint(2, 5)
    rate = rate or rng.randint(*FLUX_RATES[frame])
    s = Fraction(s) if s else Fraction(rng.randint(1, 6))
    if frame == 1 and k * s > 6:
        raise ItemError("keep a solar panel under 6 meters on a side")
    small_area = s * s
    total = rate * small_area * (1 + k * k)
    if total.denominator != 1:
        raise ItemError("the total must print as a whole number")
    key = E(rate * small_area * k * k)
    stem = FLUX_FRAMES[frame](k, rate, f"{int(total):,}")
    T = E(total)
    pool = {
        "smaller": Mis("found the amount for the smaller square instead",
                       E(rate * small_area)),
        "linear": Mis("split the total in the ratio of the side lengths, not of the areas",
                      T * E(Fraction(k, k + 1))),
        "half": Mis("split the total evenly between the two squares", T / E(2)),
        "area": Mis("gave the area of the larger square, not the amount through it",
                    E(small_area * k * k)),
        "total": Mis("gave the total for both squares", T),
    }
    P = {"kind": "flux_squares", "k": k, "rate": rate, "total": float(total)}
    rationale = (f"The total area is {decimal_text(T)} ÷ {rate} = "
                 f"{decimal_text(E(small_area * (1 + k * k)))}, split {k * k} : 1, so the larger "
                 f"square has area {decimal_text(E(small_area * k * k))} and gets "
                 f"{rate} × {decimal_text(E(small_area * k * k))} = {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.context.flux_squares", "area in context", "hard", seed, stem, "spr",
                    key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng,
                                               fmt_value=decimal_text, named_only=True)
    return Item("GEO.context.flux_squares", "area in context", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# -------------------------------------------------------- context.glued_prisms

GLUED_FRAMES = [
    lambda H, R: (f"Two identical rectangular prisms each have a height of {H} centimeters "
                  f"(cm). The base of each prism is a square, and the surface area of each "
                  f"prism is K cm². If the prisms are glued together along a square base, the "
                  f"resulting prism has a surface area of ({R})K cm². What is the side length, "
                  f"in cm, of each square base?"),
    lambda H, R: (f"A woodworker has two identical blocks. Each block is a right rectangular "
                  f"prism with a square base and a height of {H} centimeters (cm), and each "
                  f"has a surface area of K cm². The woodworker glues the blocks together, "
                  f"square base to square base, making one taller prism with a surface area of "
                  f"({R})K cm². What is the side length, in cm, of each square base?"),
]


def glued_prisms(rng: random.Random, seed: int, *, frame=None, s=None, H=None,
                 wrongs=None) -> Item:
    """Two square prisms glued base to base; the surface-area ratio fixes the base side.

    Learned from Bluebook t4.m2.26. With K = 2s² + 4sH, gluing hides two
    bases, so the new surface area is 2K - 2s², and (2K - 2s²)/K reduces to
    (s + 4H)/(s + 2H).
    """
    frame = rng.randrange(len(GLUED_FRAMES)) if frame is None else frame
    s = s or rng.randint(2, 16)
    H = H or rng.randrange(10, 101, 5)
    if s >= H:
        raise ItemError("keep the prisms taller than they are wide")
    ratio = Fraction(s + 4 * H, s + 2 * H)
    if ratio.denominator > 99:
        raise ItemError("the printed ratio would be unwieldy")
    key = E(s)
    stem = GLUED_FRAMES[frame](H, f"{ratio.numerator}/{ratio.denominator}")
    # A base area taken as b·s² in both K and the hidden faces solves to s/b, so these
    # two names say which wrong base area gives the printed half and double (task 5).
    pool = {
        "half": Mis("took the area of each square base as 2s² instead of s²",
                    E(Fraction(s, 2))),
        "double": Mis("took the area of each square base as ½s², as for a triangle, "
                      "instead of s²", E(2 * s)),
        "square": Mis("gave the area of a square base, not its side length", E(s * s)),
    }
    P = {"kind": "glued_prisms", "H": H, "ratio": [ratio.numerator, ratio.denominator],
         "s": s}
    rationale = (f"Gluing hides two bases, so 2K - 2s² = ({ratio})K, which gives "
                 f"2s² = ({2 - ratio})K. With K = 2s² + {4 * H}s, this solves to s = {s}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng,
                                               fmt_value=decimal_text, named_only=True)
    return Item("GEO.context.glued_prisms", "surface area", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------------- context.cube_minus_sphere

SPHERE_FRAMES = [
    ("inch", lambda e, r: f"A cube has an edge length of {e} inches. A solid sphere with a "
                          f"radius of {r} inches is inside the cube, such that the sphere "
                          f"touches the center of each face of the cube. To the nearest cubic "
                          f"inch, what is the volume of the space in the cube not taken up by "
                          f"the sphere?"),
    ("centimeter", lambda e, r: f"A gift box in the shape of a cube has an edge length of {e} "
                                f"centimeters. A ball with a radius of {r} centimeters is "
                                f"inside the box and touches the center of each face of the "
                                f"box. The rest of the box is filled with packing material. To "
                                f"the nearest cubic centimeter, what is the volume of the "
                                f"packing material?"),
    ("inch", lambda e, r: f"A sculptor carves a sphere with a radius of {r} inches from a "
                          f"cube of ice with an edge length of {e} inches. The sphere touches "
                          f"the center of each face of the cube. To the nearest cubic inch, "
                          f"what volume of ice is carved away?"),
    ("centimeter", lambda e, r: f"A museum displays a globe with a radius of {r} centimeters "
                                f"in a cube-shaped glass case with an edge length of {e} "
                                f"centimeters. The globe touches the center of each face of the "
                                f"case. To the nearest cubic centimeter, how much of the space "
                                f"inside the case is outside the globe?"),
    ("inch", lambda e, r: f"A factory ships a spherical lamp with a radius of {r} inches in a "
                          f"cube-shaped box with an edge length of {e} inches, and the lamp "
                          f"touches the center of each face of the box. Foam fills the rest "
                          f"of the box. To the nearest cubic inch, what is the volume of the "
                          f"foam?"),
]


def _nearest(v: float) -> int:
    """`v` to the nearest whole number, refusing a value too close to halfway
    for the printed key to be the one a careful student reaches."""
    if abs(v - math.floor(v) - 0.5) < 0.02:
        raise ItemError("the value sits too close to halfway between two whole numbers")
    return math.floor(v + 0.5)


def cube_minus_sphere(rng: random.Random, seed: int, *, frame=None, e=None,
                      wrongs=None) -> Item:
    """A sphere inscribed in a cube; the space left over, to the nearest unit.

    Learned from Bluebook t8.m2.22. The sphere touches every face, so its
    radius is half the edge.
    """
    frame = rng.randrange(len(SPHERE_FRAMES)) if frame is None else frame
    _, text = SPHERE_FRAMES[frame]
    e = e or 2 * rng.randint(3, 56)
    if e % 2:
        raise ItemError("the edge must be even so the radius prints whole")
    r = e // 2
    cube, sphere = e ** 3, 4 * math.pi * r ** 3 / 3
    key = E(_nearest(cube - sphere))
    stem = text(f"{e:,}", f"{r:,}")
    pool = {
        "no_four_thirds": Mis("used πr³ for the sphere, leaving out the 4/3",
                              E(_nearest(cube - math.pi * r ** 3))),
        "circle_area": Mis("subtracted the area of a circle, πr², instead of the sphere's "
                           "volume", E(_nearest(cube - math.pi * r ** 2))),
        "sphere": Mis("gave the volume of the sphere instead of the space around it",
                      E(_nearest(sphere))),
        "surface": Mis("subtracted the sphere's surface area, 4πr², instead of its volume",
                       E(_nearest(cube - 4 * math.pi * r ** 2))),
        "cube": Mis("gave the volume of the whole cube", E(cube)),
    }
    pool = {k: m for k, m in pool.items() if float(m.value) > 0}
    P = {"kind": "cube_minus_sphere", "e": e, "r": r}
    rationale = (f"The cube's volume is {e}³ = {cube:,} and the sphere's is "
                 f"(4/3)π({r})³ ~= {sphere:,.1f}, so the space left is about "
                 f"{key.plain()}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.context.cube_minus_sphere", "volume in context", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ---------------------------------------------------------- similar.solid_sum

SOLID_FRAMES = [
    lambda sx, sy, vy, ask: (
        f"Right rectangular prism X is similar to right rectangular prism Y. The surface area "
        f"of right rectangular prism X is {sx} square centimeters (cm²), and the surface area "
        f"of right rectangular prism Y is {sy} cm². The volume of right rectangular prism Y is "
        f"{vy} cubic centimeters (cm³). "
        + ("What is the sum of the volumes, in cm³, of right rectangular prism X and right "
           "rectangular prism Y?" if ask == "sum" else
           "What is the volume, in cm³, of right rectangular prism X?")),
    lambda sx, sy, vy, ask: (
        f"A company makes two similar cylindrical cans, a small can X and a large can Y. The "
        f"surface area of can X is {sx} square inches, and the surface area of can Y is {sy} "
        f"square inches. Can Y holds {vy} cubic inches. "
        + ("What is the total volume, in cubic inches, of the two cans?" if ask == "sum" else
           "How many cubic inches does can X hold?")),
    lambda sx, sy, vy, ask: (
        f"An artist makes a small model X of a sculpture Y, and the two solids are similar. "
        f"The surface area of the model is {sx} square inches, and the surface area of the "
        f"sculpture is {sy} square inches. The volume of the sculpture is {vy} cubic inches. "
        + ("What is the sum of the volumes, in cubic inches, of the model and the sculpture?"
           if ask == "sum" else "What is the volume, in cubic inches, of the model?")),
]


def similar_solid_sum(rng: random.Random, seed: int, *, frame=None, k=None, vx=None,
                      sx=None, ask=None, fmt=None, wrongs=None) -> Item:
    """Similar solids: the surface areas give k², so the volumes are in ratio k³.

    Learned from Bluebook t9.m1.27, which asks for the sum of the two volumes.
    """
    frame = rng.randrange(len(SOLID_FRAMES)) if frame is None else frame
    fmt = _spr_or_mcq(rng, fmt, 0.6)
    ask = ask or rng.choice(["sum", "sum", "small"])
    k = k or rng.randint(2, 6)
    vx = vx or rng.randint(2, 40)
    # a box of volume V has surface area at least 6V^(2/3), a cube's, and a can or a
    # sculpture at least a sphere's, which is less; 5% above the cube keeps every
    # frame's solid one that can exist
    floor = math.ceil(6 * vx ** (2 / 3) * 1.05)
    sx = sx or rng.randint(floor, floor + 60)
    sy, vy = sx * k * k, vx * k ** 3
    key = E(vx + vy) if ask == "sum" else E(vx)
    stem = SOLID_FRAMES[frame](f"{sx:,}", f"{sy:,}", f"{vy:,}", ask)
    q = Fraction(vy)
    if ask == "sum":
        pool = {
            "area_ratio": Mis("divided the volume by the surface-area ratio instead of its "
                              "3/2 power", E(q + q / (k * k))),
            "linear": Mis("divided the volume by the length ratio", E(q + q / k)),
            "x_only": Mis("gave the volume of X instead of the sum", E(vx)),
            "wrong_way": Mis("multiplied the volume of Y by k³ instead of dividing",
                             E(q + q * k ** 3)),
            "y_only": Mis("gave the volume of Y only", E(vy)),
        }
    else:
        pool = {
            "area_ratio": Mis("divided the volume by the surface-area ratio instead of its "
                              "3/2 power", E(q / (k * k))),
            "linear": Mis("divided the volume by the length ratio", E(q / k)),
            "sum": Mis("gave the sum of the two volumes", E(vx + vy)),
            "wrong_way": Mis("multiplied the volume of Y by k³ instead of dividing",
                             E(q * k ** 3)),
        }
    P = {"kind": "similar_solid_sum", "sx": sx, "sy": sy, "vy": vy, "ask": ask}
    rationale = (f"The surface areas are in ratio {sy:,}/{sx:,} = {k * k}, so lengths are in "
                 f"ratio {k} and volumes in ratio {k ** 3}: X has volume {vy:,}/{k ** 3} = "
                 f"{vx}" + (f", and the sum is {vx + vy:,}." if ask == "sum" else "."))
    if fmt == "spr":
        return Item("GEO.similar.solid_sum", "similar solids", "hard", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng,
                                               fmt_value=decimal_text, named_only=True)
    return Item("GEO.similar.solid_sum", "similar solids", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------ expression.prism_surface

SURFACE_FRAMES = [
    ("centimeters", "cm",
     lambda a, L, h: f"A right rectangular prism has a base area of {a}t square centimeters "
                     f"(cm²). The length of the base of the rectangular prism is {L} cm, and "
                     f"the height of the rectangular prism is {h} cm. Which expression "
                     f"represents the surface area, in cm², of the right rectangular prism?"),
    ("inches", "in",
     lambda a, L, h: f"A gift box is a right rectangular prism. The bottom of the box has an "
                     f"area of {a}t square inches, the length of the bottom is {L} inches, and "
                     f"the box is {h} inches tall. Which expression represents the total "
                     f"surface area, in square inches, of the box?"),
]


def _linear(c, d) -> str:
    """ct + d as the page prints it: 318t + 80, 360t."""
    c, d = Fraction(c), Fraction(d)
    if c.denominator != 1 or d.denominator != 1:
        raise ItemError("coefficients must be whole numbers")
    head = f"{int(c):,}t"
    return head if d == 0 else f"{head} + {int(d):,}"


def prism_surface(rng: random.Random, seed: int, *, frame=None, a=None, L=None, h=None,
                  wrongs=None) -> Item:
    """A prism whose base area is a multiple of t and whose base length is a
    fraction; the width is a·t/L and the surface area an expression in t.

    Learned from Bluebook t11.m1.26 (base 24t, length 8/3, height 15).
    """
    frame = rng.randrange(len(SURFACE_FRAMES)) if frame is None else frame
    _, _, text = SURFACE_FRAMES[frame]
    if L is None:
        q = rng.choice([2, 3, 4, 5])
        p = rng.choice([n for n in range(q + 1, 6 * q) if math.gcd(n, q) == 1])
        L = Fraction(p, q)
    L = Fraction(L)
    a = a or L.numerator * rng.randint(1, 6)
    h = h or rng.randint(3, 20)
    w = Fraction(a) / L                              # the width's coefficient of t
    if w.denominator != 1 or (2 * L * h).denominator != 1:
        raise ItemError("keep the width and the side faces whole")
    key_c, key_d = 2 * a + 2 * w * h, 2 * L * h
    key = _linear(key_c, key_d)
    wrong = {
        "length_four": ("used the length for all four side faces", 2 * a, 4 * L * h),
        "multiplied": ("multiplied the base area by the length to find the width, instead "
                       "of dividing", 2 * a + 2 * a * L * h, 2 * L * h),
        "volume": ("found the volume instead of the surface area", a * h, 0),
        "no_bases": ("left out the two bases", 2 * w * h, 2 * L * h),
        "one_each": ("counted each pair of faces once", a + w * h, L * h),
    }
    pool = {}
    for name, (why, c, d) in wrong.items():
        # same function as the key is a second right answer, and a fraction
        # coefficient is not how the page prints these options
        if (c, d) == (key_c, key_d):
            continue
        try:
            pool[name] = Mis(why, _linear(c, d))
        except ItemError:
            continue
    Ls = f"{L.numerator}/{L.denominator}"
    stem = text(a, Ls, h)
    P = {"kind": "prism_surface", "a": a, "L": [L.numerator, L.denominator], "h": h}
    rationale = (f"The width is {a}t ÷ {Ls} = {w}t. The two bases give {2 * a}t, the faces "
                 f"{Ls} by {h} give {2 * L * h}, and the faces {w}t by {h} give {2 * w * h}t, "
                 f"so the surface area is {key}.")
    choices, reasons, letter = assemble_text(key, pick(pool, wrongs), rng)
    return Item("GEO.expression.prism_surface", "prism surface area", "hard", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, params=P)
