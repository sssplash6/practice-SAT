"""Wording siblings of the original templates (math wave m1, work item A).

Each function here is an `_alt` sibling of an original: the same mathematics,
the same named wrong answers and the same difficulty, told through different
situations and sentence frames. The originals are never touched, because a
saved question is re-created from (template, seed); new wording ships under a
new name instead.

Every sibling draws its frame first, so its numbers come from a different part
of the random stream than the parent's and the two never print the same
numbers under different words at one seed.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ....exact import E, PI
from ....figures import cylinder_rh
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ..kit import decimal_text, gridin_wrongs, pick
from .scaling import _times
from .special import _symbolic_names

__all__ = ["combined_area_alt1", "missing_side_alt1", "expression_measure_alt1",
           "circle_convert_alt1", "remaining_volume_alt1", "container_percent_alt1",
           "symbolic_volume_alt1", "solid_scaling_alt1"]


# ------------------------------------------------------- context.combined_area

# (noun for "gave the area of the ... only", first-area range, side range, stem)
COMBINED_FRAMES = [
    ("triangular flower bed", (20, 122), (3, 12),
     lambda a, s: f"A community garden has a triangular flower bed with an area of {a} square "
                  f"feet and a square vegetable bed with sides that are {s} feet long. What is "
                  f"the combined area, in square feet, of the two beds?"),
    ("triangular panel", (12, 82), (3, 10),
     lambda a, s: f"An artist is painting a mural on two wall panels. One panel is a triangle "
                  f"with an area of {a} square feet, and the other is a square with a side "
                  f"length of {s} feet. What is the total area, in square feet, that the "
                  f"artist will paint?"),
    ("kitchen", (80, 242), (3, 8),
     lambda a, s: f"The floor plan of an apartment shows a rectangular kitchen with an area of "
                  f"{a} square feet and a square pantry that is {s} feet long on each side. "
                  f"What is the total floor area, in square feet, of the kitchen and the "
                  f"pantry?"),
    ("triangular plate", (12, 102), (3, 12),
     lambda a, s: f"An engineer makes a metal bracket from a triangular plate with an area of "
                  f"{a} square centimeters (cm²) and a square plate with sides of {s} cm. "
                  f"What is the total area, in cm², of the two plates?"),
    ("rectangular section", (100, 242), (5, 15),
     lambda a, s: f"Workers are laying sod in two sections of a park. The first section is a "
                  f"rectangle with an area of {a} square meters. The second section is a "
                  f"square, and each of its sides is {s} meters long. How many square meters "
                  f"of sod are needed to cover both sections?"),
    ("triangular patch", (12, 62), (3, 10),
     lambda a, s: f"For a quilt, Maya sews a triangular patch to a square patch. The "
                  f"triangular patch has an area of {a} square inches, and each side of the "
                  f"square patch is {s} inches long. What is the total area, in square inches, "
                  f"of the two patches?"),
    ("triangular sign", (12, 42), (3, 6),
     lambda a, s: f"A town is repainting two signs. One sign is a triangle with an area of {a} "
                  f"square feet. The other sign is a square that measures {s} feet on each "
                  f"side. What is the total area, in square feet, of the two signs?"),
    ("triangle", (20, 152), (4, 15),
     lambda a, s: f"In a physics lab, a student cuts a triangle with an area of {a} square "
                  f"centimeters and a square with a side length of {s} centimeters from a "
                  f"sheet of cardboard. What is the total area, in square centimeters, of the "
                  f"two pieces?"),
]


def combined_area_alt1(rng: random.Random, seed: int, *, frame=None, tri_area=None,
                       side=None, wrongs=None) -> Item:
    """context.combined_area in new situations: one area given, one square to compute."""
    frame = rng.randrange(len(COMBINED_FRAMES)) if frame is None else frame
    noun, arange, srange, text = COMBINED_FRAMES[frame]
    tri = E(tri_area or rng.randrange(arange[0], arange[1], 2))
    s = E(side or rng.randint(*srange))
    key = tri + s ** 2
    P = {"kind": "combined_area_alt1", "tri": float(tri), "s": float(s)}
    stem = text(tri.plain(), s.plain())
    # the parent's pool, key for key
    pool = {
        "plus_side": Mis("added the side length instead of the area of the square", tri + s),
        "half_then_side": Mis("halved the given area and added the side length instead "
                              "of its square", tri / E(2) + s),
        "half_sum": Mis("halved both given measures before adding them",
                        tri / E(2) + s / E(2)),
        "half_area": Mis("halved the given area before adding", tri / E(2) + s ** 2),
        "plus_perimeter": Mis("added the perimeter of the square", tri + E(4) * s),
        "first_only": Mis(f"gave the area of the {noun} only", tri),
    }
    rationale = (f"The square has area {s.plain()}² = {(s**2).plain()}, so the total is "
                 f"{tri.plain()} + {(s**2).plain()} = {key.plain()}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.context.combined_area", "combined area", "easy", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# -------------------------------------------------------- context.missing_side

# (isosceles?, side range, scale, stem). Isosceles frames give x = y as one length.
MISSING_FRAMES = [
    (False, (3, 20), 1,
     lambda p, x, y: f"A triangular garden bed has a perimeter of {p} feet. Two of its sides "
                     f"are {x} feet and {y} feet long. What is the length, in feet, of the "
                     f"third side?"),
    (False, (3, 15), 1,
     lambda p, x, y: f"A sailing race follows a triangular course with a total length of {p} "
                     f"kilometers (km). Two legs of the course are {x} km and {y} km long. "
                     f"How long, in km, is the third leg?"),
    (False, (3, 20), 1,
     lambda p, x, y: f"A student bends a piece of wire that is {p} inches long into a "
                     f"triangle. If two sides of the triangle are {x} inches and {y} inches "
                     f"long, what is the length, in inches, of the third side?"),
    (False, (4, 30), 10,
     lambda p, x, y: f"Fencing surrounds a triangular pasture on a farm. The fence is {p} "
                     f"meters long in all, and two sides of the pasture measure {x} meters and "
                     f"{y} meters. What is the length, in meters, of the remaining side?"),
    (True, (4, 8), 1,
     lambda p, x, y: f"The front of a tent is shaped like an isosceles triangle. The two equal "
                     f"sides are each {x} feet long, and the perimeter of the front is {p} "
                     f"feet. What is the length, in feet, of the base?"),
    (True, (8, 20), 1,
     lambda p, x, y: f"A roof truss is an isosceles triangle with a perimeter of {p} feet. "
                     f"Each of its two sloped sides is {x} feet long. How long, in feet, is "
                     f"the bottom side of the truss?"),
    (False, (5, 30), 1,
     lambda p, x, y: f"A coach sets up cones in a triangle for a running drill. The distance "
                     f"around the triangle is {p} meters, and two of its sides are {x} meters "
                     f"and {y} meters long. What is the length, in meters, of the third side?"),
    (False, (6, 30), 1,
     lambda p, x, y: f"The three steel beams of a triangular frame in a bridge have a combined "
                     f"length of {p} feet. Two of the beams are {x} feet and {y} feet long. "
                     f"What is the length, in feet, of the third beam?"),
]


def missing_side_alt1(rng: random.Random, seed: int, *, frame=None, sides=None,
                      wrongs=None) -> Item:
    """context.missing_side in new situations: perimeter and two sides, find the third."""
    frame = rng.randrange(len(MISSING_FRAMES)) if frame is None else frame
    iso, (lo, hi), scale, text = MISSING_FRAMES[frame]
    if sides:
        x, y, z = sides
    else:
        for _ in range(300):
            if iso:
                x = y = rng.randint(lo, hi)
                z = rng.randint(3, 2 * x - 1)
                if z != x:
                    break
            else:
                x, y, z = (rng.randint(lo, hi) for _ in range(3))
                if x + y > z and x + z > y and y + z > x and len({x, y, z}) == 3:
                    break
        else:
            raise ItemError("no valid triangle")
        x, y, z = x * scale, y * scale, z * scale
    p = x + y + z
    P = {"kind": "missing_side_alt1", "x": x, "y": y, "z": z, "perimeter": p}
    key = E(z)
    stem = text(f"{p:,}", f"{x:,}", f"{y:,}")
    pool = {
        "given_y": Mis("reported one of the given sides", E(y)),
        "given_x": Mis("reported the other given side", E(x)),
        "add": Mis("added the two given sides instead of subtracting", E(x + y)),
        "minus_one": Mis("subtracted only one of the given sides", E(p - x)),
    }
    rationale = f"The third side is {p:,} - {x:,} - {y:,} = {z:,}."
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.context.missing_side", "triangle perimeter", "easy", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------- expression.measure

# (shape, (range of l or s), (range of w) or None, unit plural, stem)
# The stem prints the dimensions as the only numbers in it, which is what
# option_check reads back.
EXPR_FRAMES = [
    ("rectangle", (5, 12), (3, 9), "feet",
     lambda d, m: f"A rectangular rug is {d[0]} feet long and {d[1]} feet wide. Which "
                  f"expression gives {m} of the rug?"),
    ("rectangle", (8, 30), (4, 12), "feet",
     lambda d, m: f"Students are painting a rectangular mural that measures {d[0]} feet by "
                  f"{d[1]} feet. Which expression represents {m} of the mural?"),
    ("rectangle", (7, 15), (5, 12), "meters",
     lambda d, m: f"The floor of a rectangular classroom has a length of {d[0]} meters and a "
                  f"width of {d[1]} meters. Which expression gives {m} of the floor?"),
    ("rectangle", (8, 40), (5, 25), "meters",
     lambda d, m: f"A farmer builds a rectangular pen for goats. The pen is {d[0]} meters "
                  f"long and {d[1]} meters wide. Which of the following expressions gives "
                  f"{m} of the pen?"),
    ("rectangle", (40, 66), (20, 40), "inches",
     lambda d, m: f"An engineer is testing a rectangular solar panel with a length of {d[0]} "
                  f"inches and a width of {d[1]} inches. Which expression gives {m} of the "
                  f"panel?"),
    ("square", (10, 60), None, "centimeters",
     lambda d, m: f"Each side of a square floor tile is {d[0]} centimeters long. Which "
                  f"expression gives {m} of the tile?"),
    ("square", (5, 30), None, "feet",
     lambda d, m: f"A square vegetable garden has sides that are each {d[0]} feet long. Which "
                  f"expression gives {m} of the garden?"),
    ("square", (8, 48), None, "inches",
     lambda d, m: f"For an art show, a painter stretches a canvas into a square with a side "
                  f"length of {d[0]} inches. Which expression represents {m} of the canvas?"),
]


def expression_measure_alt1(rng: random.Random, seed: int, *, frame=None, measure=None,
                            dims=None, wrongs=None) -> Item:
    """expression.measure in new situations: the options are unevaluated expressions."""
    frame = rng.randrange(len(EXPR_FRAMES)) if frame is None else frame
    shape, r1, r2, unit, text = EXPR_FRAMES[frame]
    measure = measure or rng.choice(["area", "perimeter"])
    phrase = (f"the area, in square {unit}," if measure == "area"
              else f"the perimeter, in {unit},")
    if shape == "square":
        s = (dims or {}).get("s") or rng.randint(*r1)
        stem = text((s,), phrase)
        if measure == "area":
            key, key_val = f"{s} * {s}", s * s
            wrong = {
                "double_side": (Mis("doubled the side instead of squaring it",
                                    f"2 * {s}"), 2 * s),
                "perimeter": (Mis("found the perimeter", f"4 * {s}"), 4 * s),
                "double_area": (Mis("doubled the squared side", f"2 * {s} * {s}"),
                                2 * s * s)}
        else:
            key, key_val = f"4 * {s}", 4 * s
            wrong = {
                "area": (Mis("squared the side, giving the area", f"{s} * {s}"), s * s),
                "two_sides": (Mis("used two sides only", f"2 * {s}"), 2 * s),
                "double_area": (Mis("doubled the area", f"2 * {s} * {s}"), 2 * s * s)}
        P = {"kind": "expression_measure_alt1", "shape": shape, "measure": measure,
             "s": s, "l": None, "w": None}
    else:
        l = (dims or {}).get("l") or rng.randint(*r1)
        w = (dims or {}).get("w") or rng.randint(r2[0], min(r2[1], l - 1))
        stem = text((l, w), phrase)
        if measure == "area":
            key, key_val = f"{l} * {w}", l * w
            wrong = {
                "perimeter": (Mis("found the perimeter", f"2({l} + {w})"), 2 * (l + w)),
                "double": (Mis("doubled the area", f"2({l} * {w})"), 2 * l * w),
                "add": (Mis("added the dimensions", f"{l} + {w}"), l + w)}
        else:
            key, key_val = f"2({l} + {w})", 2 * (l + w)
            wrong = {
                "area": (Mis("found the area", f"{l} * {w}"), l * w),
                "add": (Mis("added the two given sides only", f"{l} + {w}"), l + w),
                "double_area": (Mis("doubled the area", f"2({l} * {w})"), 2 * l * w)}
        P = {"kind": "expression_measure_alt1", "shape": shape, "measure": measure,
             "s": None, "l": l, "w": w}
    # as in the parent: two expressions worth the same number are two answers
    values = [key_val] + [v for _, v in wrong.values()]
    if len(set(values)) != len(values):
        raise ItemError("two of these expressions have the same value")
    wrong = {k: m for k, (m, _) in wrong.items()}
    choices, reasons, letter = assemble_text(key, pick(wrong, wrongs), rng)
    return Item("GEO.expression.measure", f"{shape} {measure}", "easy", seed, stem, "mcq",
                E(0), letter, f"The correct expression is {key}.", choices, reasons, choices,
                params=P)


# --------------------------------------------------------- circle.convert

# (unit plural, radius range, stem). G is "a diameter of 8 feet", A is
# "the radius, in feet,".
CONVERT_FRAMES = [
    ("feet", (2, 6),
     lambda G, A: f"A circular rug has {G}. What is {A} of the rug?"),
    ("centimeters", (10, 25),
     lambda G, A: f"The face of a wall clock is a circle with {G}. What is {A} of the clock "
                  f"face?"),
    ("inches", (5, 9),
     lambda G, A: f"A pizza shop makes round pizzas. The top of each pizza is a circle with "
                  f"{G}. What is {A} of a pizza?"),
    ("meters", (2, 10),
     lambda G, A: f"Engineers are designing a circular fountain whose base has {G}. What is "
                  f"{A} of the base?"),
    ("centimeters", (3, 8),
     lambda G, A: f"In a biology lab, a student grows bacteria in a circular dish with {G}. "
                  f"What is {A} of the dish?"),
    ("meters", (5, 20),
     lambda G, A: f"A city is building a roundabout. The center island of the roundabout is "
                  f"a circle with {G}. What is {A} of the center island?"),
    ("inches", (3, 10),
     lambda G, A: f"For an art project, a student cuts a paper circle with {G}. What is {A} "
                  f"of the paper circle?"),
    ("feet", (4, 8),
     lambda G, A: f"The jumping surface of a backyard trampoline is a circle with {G}. What "
                  f"is {A} of the jumping surface?"),
]


def circle_convert_alt1(rng: random.Random, seed: int, *, frame=None, given=None, ask=None,
                        r=None, fmt=None, wrongs=None) -> Item:
    """circle.convert in new situations: between radius, diameter, circumference, area."""
    frame = rng.randrange(len(CONVERT_FRAMES)) if frame is None else frame
    unit, rrange, text = CONVERT_FRAMES[frame]
    given = given or rng.choice(["circumference", "diameter", "area"])
    ask = ask or rng.choice([a for a in ("diameter", "radius", "circumference") if a != given])
    fmt = fmt or rng.choice(["spr", "mcq"])
    rr = E(r or rng.randint(*rrange)) / E(2 if given == "circumference" and ask == "diameter"
                                          else 1)
    vals = {"radius": rr, "diameter": E(2) * rr,
            "circumference": E(2) * PI * rr, "area": PI * rr ** 2}
    key = vals[ask]
    gv = vals[given]
    P = {"kind": "circle_convert_alt1", "r": float(rr), "ask": ask, "given": given}
    G = (f"{'an' if given == 'area' else 'a'} {given} of {gv.plain()} "
         f"{'square ' + unit if given == 'area' else unit}")
    stem = text(G, f"the {ask}, in {unit},")
    pool = {k: Mis(f"gave the {k} instead", v) for k, v in vals.items() if k != ask}
    pool["quarter"] = Mis("halved when the value should have been doubled", key / E(4))
    pool["quadruple"] = Mis("doubled when the value should have been halved", key * E(4))
    rationale = (f"From {given} = {gv.plain()}, the radius is {rr.plain()}"
                 + ("." if ask == "radius" else f", so the {ask} is {key.plain()}."))
    # doubling the wrong way is a slip only where the route doubles or halves:
    # the parent names it that way for a grid-in, and the sibling does so for
    # its options too, so no option carries a reason its route cannot produce
    routes = dict(pool)
    if ask != "diameter":
        routes.pop("quarter")
    if not (ask == "radius" and given in ("diameter", "circumference")):
        routes.pop("quadruple")
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("grid-in must be numeric")
        return Item("GEO.circle.convert", "circle measures", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, routes))
    choices, latex, reasons, letter = assemble(key, pick(routes, wrongs), rng,
                                               named_only=True)
    return Item("GEO.circle.convert", "circle measures", "medium", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------- context.remaining_volume

# (base-area choices, height range, share of the container the liquid fills, stem)
# stem(B, h, f) with B, h, f already printed.
REMAINING_FRAMES = [
    ([240, 300, 360, 400, 480, 600], (12, 20), (0.75, 0.95),
     lambda B, h, f: f"An aquarium shaped like a right rectangular prism has a base area of "
                     f"{B} square inches and a height of {h} inches. A decorative rock sits on "
                     f"the bottom of the aquarium. It takes {f} cubic inches of water to fill "
                     f"the aquarium to the top. What is the volume, in cubic inches, of the "
                     f"rock?"),
    ([20, 24, 25, 30, 36, 40, 50], (10, 20), (0.6, 0.9),
     lambda B, h, f: f"To measure the volume of a stone, a scientist places it in an empty "
                     f"cylindrical beaker. The base of the beaker has an area of {B} square "
                     f"centimeters, and the beaker is {h} centimeters tall. She then pours "
                     f"{f} cubic centimeters of water into the beaker, which fills it exactly "
                     f"to the top. What is the volume, in cubic centimeters, of the stone?"),
    ([80, 96, 120, 144, 160, 200], (8, 14), (0.5, 0.85),
     lambda B, h, f: f"A gardener sets the root ball of a plant in a planter box that is a "
                     f"right prism. The base of the box has an area of {B} square inches, and "
                     f"its height is {h} inches. Filling the rest of the box to the top takes "
                     f"{f} cubic inches of soil. What is the volume, in cubic inches, of the "
                     f"root ball?"),
    ([40, 50, 60, 75, 80, 90, 100], (6, 15), (0.4, 0.8),
     lambda B, h, f: f"A machinist sets a metal part inside a mold shaped like a right prism, "
                     f"then fills the mold to the top with {f} cubic centimeters of resin. "
                     f"The base of the mold has an area of {B} square centimeters, and the "
                     f"mold is {h} centimeters tall. What is the volume, in cubic "
                     f"centimeters, of the metal part?"),
    ([36, 48, 64, 72, 81, 100], (6, 15), (0.4, 0.8),
     lambda B, h, f: f"A sculptor places a clay figure in a box-shaped mold with a base area "
                     f"of {B} square inches and a height of {h} inches. She pours plaster "
                     f"around the figure until the mold is full, using {f} cubic inches of "
                     f"plaster. What is the volume, in cubic inches, of the clay figure?"),
    ([50, 60, 75, 80, 100], (15, 30), (0.3, 0.6),
     lambda B, h, f: f"A florist fills a cylindrical vase with glass marbles and then adds "
                     f"{f} cubic centimeters of water, which brings the water exactly to the "
                     f"top of the vase. The vase is {h} centimeters tall, and its base has an "
                     f"area of {B} square centimeters. What is the total volume, in cubic "
                     f"centimeters, of the marbles?"),
    ([144, 192, 240, 288, 320], (12, 30), (0.5, 0.85),
     lambda B, h, f: f"A company ships a statue in a box with a base area of {B} square "
                     f"inches and a height of {h} inches. After the statue is placed in the "
                     f"box, the empty space is filled completely with {f} cubic inches of "
                     f"foam. What is the volume, in cubic inches, of the statue?"),
    ([64, 81, 96, 117], (2, 4), (0.4, 0.7),
     lambda B, h, f: f"A cook places pieces of chicken in a baking dish with a base area of "
                     f"{B} square inches and a depth of {h} inches, then pours in {f} cubic "
                     f"inches of broth to fill the dish to the brim. What is the total volume, "
                     f"in cubic inches, of the chicken?"),
]


def remaining_volume_alt1(rng: random.Random, seed: int, *, frame=None, base=None, h=None,
                          filled=None, wrongs=None) -> Item:
    """context.remaining_volume in new situations: container volume minus the poured fill."""
    frame = rng.randrange(len(REMAINING_FRAMES)) if frame is None else frame
    bases, hrange, (fmin, fmax), text = REMAINING_FRAMES[frame]
    base = E(base or rng.choice(bases))
    h = E(h or rng.randint(*hrange))
    total = base * h
    lo = max(5, int(float(total) * fmin) // 5 * 5)
    hi = max(lo + 5, int(float(total) * fmax))
    filled = E(filled or rng.randrange(lo, hi, 5))
    key = total - filled
    if float(key) <= 0:
        raise ItemError("the fill leaves no room for a solid")
    P = {"kind": "remaining_volume_alt1", "base": float(base), "h": float(h),
         "filled": float(filled)}
    stem = text(base.plain(), h.plain(), filled.plain())
    pool = {
        "whole": Mis("gave the volume of the whole container", total),
        "add_filled": Mis("added the base area to the poured volume", base + filled),
        "base_over_h": Mis("divided the base area by the height instead of multiplying",
                           base / h),
        "minus_base": Mis("subtracted the base area instead of the poured volume",
                          total - base),
    }
    rationale = (f"The container holds {base.plain()} × {h.plain()} = {total.plain()}; the "
                 f"solid takes up {total.plain()} - {filled.plain()} = {key.plain()}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng,
                                               fmt_value=decimal_text, named_only=True)
    return Item("GEO.context.remaining_volume", "volume in context", "medium", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------- context.container_percent

def _plain_range(lo: int, hi: int) -> list[int]:
    """Values for a dimension the percent leaves alone: round numbers when the
    object is large enough to be measured in fives."""
    step = 5 if hi - lo >= 30 else 1
    return [m for m in range(lo, hi + 1) if m % step == 0]


def _lattice(step: int, top: int, lo: int, hi: int) -> list[int]:
    """Multiples of `step` the parent could draw (2*step up to top*step) that are
    also realistic for this object."""
    return [m for m in range(step * 2, step * top, step) if lo <= m <= hi]


# Each frame names the two objects and the unit, the realistic radius and height
# ranges, and its own sentence order. stem(...) receives the printed pieces.
PERCENT_FRAMES = [
    dict(one="barrel", unit="centimeters", r=(20, 45), h=(60, 120),
         text=lambda fx, a, ch, q: f"A community garden collects rainwater in two "
                                   f"cylindrical barrels, A and B, that {fx}. {a}, and {ch}. "
                                   f"{q}"),
    dict(one="tank", unit="feet", r=(10, 40), h=(10, 60),
         text=lambda fx, a, ch, q: f"A town is replacing cylindrical water tank A with a new "
                                   f"cylindrical tank B. The two tanks {fx}. {a}. If {ch}, "
                                   f"{q[0].lower()}{q[1:]}"),
    dict(one="silo", unit="feet", r=(6, 20), h=(20, 80),
         text=lambda fx, a, ch, q: f"On a farm, cylindrical grain silos A and B {fx}. "
                                   f"{ch[0].upper()}{ch[1:]}. {a}. {q}"),
    dict(one="mold", unit="centimeters", r=(2, 8), h=(6, 24),
         text=lambda fx, a, ch, q: f"A candle maker pours wax into two cylindrical molds, A "
                                   f"and B, which {fx}. {a}, and {ch}. {q}"),
    dict(one="can", unit="centimeters", r=(4, 15), h=(8, 25),
         text=lambda fx, a, ch, q: f"A paint company is designing a new cylindrical can, B, "
                                   f"to sell alongside its current cylindrical can, A. The "
                                   f"cans {fx}. {a}, and {ch}. {q}"),
    dict(one="drum", unit="inches", r=(4, 15), h=(4, 24),
         text=lambda fx, a, ch, q: f"For a music class, a teacher compares two cylindrical "
                                   f"drums, A and B, that {fx}. {a}. {ch[0].upper()}{ch[1:]}. "
                                   f"{q}"),
    dict(one="tank", unit="centimeters", r=(15, 50), h=(30, 120),
         text=lambda fx, a, ch, q: f"An aquarium store sells two cylindrical fish tanks, A "
                                   f"and B, that {fx}. {a}, and {ch}. {q}"),
]


def container_percent_alt1(rng: random.Random, seed: int, *, frame=None, rA=None, pct=None,
                           h=None, dim=None, up=None, ask=None, wrongs=None) -> Item:
    """context.container_percent in new situations.

    A percent on the radius is squared into the volume and a percent on the
    height is not; that asymmetry is the item, as in the parent.
    """
    frame = rng.randrange(len(PERCENT_FRAMES)) if frame is None else frame
    F = PERCENT_FRAMES[frame]
    pct = pct or rng.choice([10, 20, 25, 30, 40, 50, 60, 75, 100])
    up = rng.random() < 0.75 if up is None else up
    dim = dim or rng.choices(["radius", "height", "both"], weights=[5, 3, 2])[0]
    ask = ask or rng.choices(["volume", "times"], weights=[4, 1])[0]
    ratio = Fraction(100 + pct, 100) if up else Fraction(100 - pct, 100)
    if ratio <= 0:
        raise ItemError("a container cannot shrink by 100% or more")
    step = ratio.denominator
    # a dimension the percent applies to must stay whole, as in the parent;
    # one it does not touch only has to be realistic
    if rA is None:
        rs = (_lattice(step, 14, *F["r"]) if dim in ("radius", "both")
              else _plain_range(*F["r"]))
        if not rs:
            raise ItemError("no realistic radius for this percent")
        rA = rng.choice(rs)
    if h is None:
        hs = (_lattice(step, 24, *F["h"]) if dim in ("height", "both")
              else _plain_range(*F["h"]))
        if not hs:
            raise ItemError("no realistic height for this percent")
        h = rng.choice(hs)
    rA, h = E(rA), E(h)

    rB = rA * E(ratio) if dim in ("radius", "both") else rA
    hB = h * E(ratio) if dim in ("height", "both") else h
    vA, vB = PI * rA ** 2 * h, PI * rB ** 2 * hB
    factor = (vB / vA).coef
    key = vB if ask == "volume" else E(factor)

    one, unit = F["one"], F["unit"]
    A, B = f"{one} A", f"{one} B"
    more = "greater" if up else "less"
    fixed = {"radius": f"have the same height, {h.plain()} {unit}",
             "height": f"have the same radius, {rA.plain()} {unit}",
             "both": "are similar in shape"}[dim]
    a_dims = {"radius": f"{A[0].upper()}{A[1:]} has a radius of {rA.plain()} {unit}",
              "height": f"{A[0].upper()}{A[1:]} has a height of {h.plain()} {unit}",
              "both": f"{A[0].upper()}{A[1:]} has a radius of {rA.plain()} {unit} and a "
                      f"height of {h.plain()} {unit}"}[dim]
    change = {"radius": f"the radius of {B} is {pct}% {more} than the radius of {A}",
              "height": f"the height of {B} is {pct}% {more} than the height of {A}",
              "both": f"the radius and the height of {B} are each {pct}% {more} than those "
                      f"of {A}"}[dim]
    question = (f"What is the volume, in cubic {unit}, of {B}?" if ask == "volume" else
                f"The volume of {B} is k times the volume of {A}. What is the value of k?")
    stem = F["text"](fixed, a_dims, change, question)

    # the parent's pools, key for key ("both" reads as the two dimensions)
    dim_word = {"radius": "radius", "height": "height", "both": "radius and height"}[dim]
    if ask == "volume":
        r2 = rA * E(ratio ** 2) if dim in ("radius", "both") else rA
        h2 = h * E(ratio ** 2) if dim in ("height", "both") else h
        pool = {
            "vol_percent": Mis("applied the percent to the volume rather than to the "
                               "dimension", vA * E(ratio)),
            "twice_volume": Mis(f"changed the volume by {pct}% as well as the {dim_word}",
                                vA * E(ratio ** 2) * E(ratio)),
            "twice_radius": Mis(f"applied the {pct}% change to the {dim_word} twice",
                                PI * r2 ** 2 * h2),
            "A_dims": Mis(f"used {A}'s dimensions", vA),
        }
    else:
        pool = {
            "linear": Mis("used the dimension ratio without squaring the radius", E(ratio)),
            "square": Mis("squared the ratio when only the height changed", E(ratio ** 2)),
            "cube": Mis("cubed the ratio as if every dimension changed", E(ratio ** 3)),
            "unchanged": Mis("left the volume unchanged", E(1)),
        }
    rationale = (f"Volume scales by {factor} here, so V_B = {vB.plain()}"
                 + (f" and k = {key.plain()}." if ask == "times" else "."))
    P = {"kind": "container_percent_alt1", "rA": float(rA), "pct": pct, "h": float(h),
         "dim": dim, "up": up, "ask": ask}
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng)
    return Item("GEO.context.container_percent", "cylinder volume", "hard", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------- expression.symbolic_volume

# (solid, unit plural, range of c, stem(phrase)). Every cylinder stem says
# "cylindrical" and every prism stem says "square base", and c is the only
# number printed: option_check reads the stem back on exactly that.
SYMBOLIC_FRAMES = [
    ("cylinder", "inches", (2, 8),
     lambda ph: f"A candle company makes cylindrical candles with a height that is {ph}. "
                f"Which of the following gives the volume V, in cubic inches, of one candle, "
                f"where r is the radius of the candle?"),
    ("cylinder", "feet", (2, 16),
     lambda ph: f"Engineers are planning cylindrical water tanks for a new neighborhood. Each "
                f"tank will have a height that is {ph}. If r is the radius of a tank, which "
                f"equation gives the volume V, in cubic feet, of the tank?"),
    ("cylinder", "centimeters", (2, 12),
     lambda ph: f"For a science fair, a student builds cylindrical rain gauges whose height "
                f"is {ph}. Which equation gives the volume V, in cubic centimeters, of each "
                f"gauge, where r is the radius?"),
    ("cylinder", "feet", (4, 16),
     lambda ph: f"The height of each cylindrical pillar at the entrance of a museum is {ph}. "
                f"Which of the following represents the volume V, in cubic feet, of one "
                f"pillar, where r is the radius of the pillar?"),
    ("square_prism", "inches", (2, 12),
     lambda ph: f"A gardener builds planter boxes that are right prisms with square bases. "
                f"The height of each box is {ph}. Which equation gives the volume V, in cubic "
                f"inches, of a box, where s is the length of an edge of its base?"),
    ("square_prism", "centimeters", (2, 16),
     lambda ph: f"A shipping company uses boxes with square bases and a height that is {ph}. "
                f"Which of the following gives the volume V, in cubic centimeters, of one "
                f"box, where s is the edge length of the square base?"),
    ("square_prism", "inches", (2, 10),
     lambda ph: f"An architect's model of an office tower is a right prism with a square "
                f"base. The height of the model is {ph}. Which equation represents the volume "
                f"V, in cubic inches, of the model, where s is the length of an edge of the "
                f"base?"),
]


def symbolic_volume_alt1(rng: random.Random, seed: int, *, frame=None, c=None,
                         relation=None, wrongs=None) -> Item:
    """expression.symbolic_volume in new situations: a height stated in words; expand V."""
    frame = rng.randrange(len(SYMBOLIC_FRAMES)) if frame is None else frame
    solid, unit, crange, text = SYMBOLIC_FRAMES[frame]
    c = c or rng.randint(*crange)
    relation = relation or rng.choice(["longer", "times", "shorter", "twice_plus"])
    named = _symbolic_names(solid, relation, c)       # task 5: names per stated height

    if solid == "cylinder":
        forms = {
            "longer":     (f"{c} {unit} longer than the radius", f"V = πr³ + {c}πr²",
                           lambda r: math.pi * r * r * (r + c)),
            "times":      (f"{c} times the radius", f"V = {c}πr³",
                           lambda r: math.pi * r * r * (c * r)),
            "shorter":    (f"{c} {unit} shorter than twice the radius",
                           f"V = 2πr³ - {c}πr²", lambda r: math.pi * r * r * (2 * r - c)),
            "twice_plus": (f"{c} {unit} more than twice the radius",
                           f"V = 2πr³ + {c}πr²", lambda r: math.pi * r * r * (2 * r + c)),
        }
        wrong_pool = {
            "times": (f"V = {c}πr³", named["times"],
                      lambda r: c * math.pi * r ** 3),
            "no_square": (f"V = πr² + {c}πr",
                          named["no_square"],
                          lambda r: math.pi * r * r + c * math.pi * r),
            "doubled": ("V = π(2r)³",
                        named["doubled"],
                        lambda r: math.pi * (2 * r) ** 3),
            "minus": (f"V = πr³ - {c}πr²", named["minus"],
                      lambda r: math.pi * r ** 3 - c * math.pi * r * r),
            "const": (f"V = πr² + {c}", named["const"],
                      lambda r: math.pi * r * r + c),
        }
    else:
        forms = {
            "longer":     (f"{c} {unit} longer than an edge of the base",
                           f"V = s³ + {c}s²", lambda x: x * x * (x + c)),
            "times":      (f"{c} times the length of an edge of the base",
                           f"V = {c}s³", lambda x: x * x * (c * x)),
            "shorter":    (f"{c} {unit} shorter than twice an edge of the base",
                           f"V = 2s³ - {c}s²", lambda x: x * x * (2 * x - c)),
            "twice_plus": (f"{c} {unit} more than twice an edge of the base",
                           f"V = 2s³ + {c}s²", lambda x: x * x * (2 * x + c)),
        }
        wrong_pool = {
            "times": (f"V = {c}s³", named["times"],
                      lambda x: c * x ** 3),
            "no_square": (f"V = s² + {c}s", named["no_square"],
                          lambda x: x * x + c * x),
            "cubed": (f"V = (s + {c})³", named["cubed"],
                      lambda x: (x + c) ** 3),
            "minus": (f"V = s³ - {c}s²", named["minus"],
                      lambda x: x ** 3 - c * x * x),
            "surface": (f"V = 3s² + {c}s", named["surface"],
                        lambda x: 3 * x * x + c * x),
        }

    phrase, key, key_fn = forms[relation]
    stem = text(phrase)
    # as in the parent: an option that is the same function as the key is a
    # second right answer, so it is never offered
    probe = (2.0, 3.0, 5.0, 7.0)
    pool = {k: Mis(why, txt) for k, (txt, why, fn) in wrong_pool.items()
            if any(abs(fn(x) - key_fn(x)) > 1e-12 * abs(key_fn(x)) for x in probe)}
    order = list(pool) if wrongs is None else list(wrongs)
    if wrongs is None:
        rng.shuffle(order)
    rationale = f"Substituting the stated height into the volume formula and expanding gives {key}."
    P = {"kind": "symbolic_volume_alt1", "c": c, "relation": relation, "solid": solid}
    choices, reasons, letter = assemble_text(key, pick(pool, order), rng)
    return Item("GEO.expression.symbolic_volume", f"{solid} volume", "hard", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)


# ------------------------------------------------------------- scaling.solid

# volume_multiple frames: stem(v, rf, hf) with the factor words already chosen.
# The factor always sits right before "the radius" / "the height" and the
# volume right before "cubic", which is what option_check reads.
MULTIPLE_FRAMES = [
    lambda v, rf, hf: (f"A cylindrical candle has a volume of {v} cubic inches. A candle "
                       f"maker designs a new cylindrical candle with {rf} the radius and {hf} "
                       f"the height of the original candle. What is the volume, in cubic "
                       f"inches, of the new candle?"),
    lambda v, rf, hf: (f"When full, a water tank shaped like a right circular cylinder holds "
                       f"{v} cubic meters of water. A second cylindrical tank has {rf} the "
                       f"radius and {hf} the height of the first tank. How many cubic meters "
                       f"of water does the second tank hold when full?"),
    lambda v, rf, hf: (f"In a lab, a cylindrical sample tube has a volume of {v} cubic "
                       f"centimeters. A technician orders a cylindrical tube with {rf} the "
                       f"radius and {hf} the height of this tube. What is the volume, in "
                       f"cubic centimeters, of the new tube?"),
    lambda v, rf, hf: (f"An architect is designing two cylindrical columns. Column A has a "
                       f"volume of {v} cubic feet, and column B has {rf} the radius and {hf} "
                       f"the height of column A. What is the volume, in cubic feet, of column "
                       f"B?"),
]

# which_pair frames: stem(mult), drawn beside the parent's cylinder figure
PAIR_FRAMES = [
    lambda m: (f"The figure shows a cylindrical candle with a radius of r and a height of h. "
               f"A candle maker wants to make a second cylindrical candle with a volume that "
               f"is {m} times the volume of the candle shown. Which of the following could "
               f"represent the radius R, in terms of r, and the height H, in terms of h, of "
               f"the second candle?"),
    lambda m: (f"A water tank is shaped like the right circular cylinder shown, with radius r "
               f"and height h. A town plans to build a larger cylindrical tank that will hold "
               f"{m} times as much water. Which of the following could be the radius R and "
               f"the height H of the larger tank, in terms of r and h?"),
    lambda m: (f"A food company sells soup in cylindrical cans like the one shown, which has "
               f"radius r and height h. For a bulk-size can, the company wants a cylinder "
               f"whose volume is {m} times the volume of the regular can. Which of the "
               f"following could give the radius R and the height H of the bulk-size can, in "
               f"terms of r and h?"),
]


def solid_scaling_alt1(rng: random.Random, seed: int, *, frame=None, rf=None, hf=None,
                       v=None, pair=None, wrongs=None) -> Item:
    """scaling.solid in new situations: a cylinder whose radius and height scale differently.

    Frames 0-3 ask for the new volume; frames 4-6 ask which pair of factors
    gives a stated volume multiple.
    """
    n = len(MULTIPLE_FRAMES)
    frame = rng.randrange(n + len(PAIR_FRAMES)) if frame is None else frame
    if frame < n:
        rf = Fraction(rf) if rf else Fraction(rng.choice([2, 3, Fraction(1, 2), 4]))
        hf = Fraction(hf) if hf else Fraction(rng.choice([2, 3, Fraction(1, 2), Fraction(1, 3)]))
        v = E(v) if v else E(rng.randint(10, 90))
        factor = rf ** 2 * hf
        key = v * E(factor)
        stem = MULTIPLE_FRAMES[frame](v.plain(), _times(rf), _times(hf))
        P = {"kind": "solid_scaling_alt1", "mode": "volume_multiple", "v": float(v),
             "rf": float(rf), "hf": float(hf)}
        pool = {
            "linear_radius": Mis("scaled the radius linearly instead of squaring it",
                                 v * E(rf * hf)),
            "radius_only": Mis("applied the radius factor only", v * E(rf ** 2)),
            "height_only": Mis("applied the height factor only", v * E(hf)),
            "cube_radius": Mis("cubed the radius factor", v * E(rf ** 3 * hf)),
            "unchanged": Mis("left the volume unchanged", v),
        }
        rationale = (f"Volume scales by (radius factor)² × (height factor) = {rf}² × {hf} = "
                     f"{factor}, so {v.plain()} x {factor} = {key.plain()}.")
        choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng)
        return Item("GEO.scaling.cylinder", "solid scaling", "hard", seed, stem, "mcq", key,
                    letter, rationale, choices, reasons, latex, params=P)

    a, b = pair or rng.choice([(2, 3), (3, 2), (5, 2), (7, 8), (4, 5), (6, 3), (3, 7)])
    mult = a ** 2 * b
    P = {"kind": "solid_scaling_alt1", "mode": "which_pair", "a": a, "b": b, "mult": mult}
    key_text = f"R = {a}r and H = {b}h"
    stem = PAIR_FRAMES[frame - n](f"{mult:,}")
    pool = {
        "swapped": Mis(f"swapped the factors ({b}² × {a} = {b*b*a}, not {mult})",
                       f"R = {b}r and H = {a}h"),
        "square_height": Mis(f"matched R × H to {mult:,} without squaring the radius factor "
                             f"({b} × {a*a} = {mult:,}, but {b}² × {a*a} = {b*b*a*a:,})",
                             f"R = {b}r and H = {a*a}h"),
        "square_both": Mis(f"put {a}² = {a*a} on the radius, which the volume squares again "
                           f"({a*a}² × {b} = {a**4*b:,}, not {mult:,})",
                           f"R = {a*a}r and H = {b}h"),
    }
    choices, reasons, letter = assemble_text(key_text, pick(pool, wrongs), rng)
    return Item("GEO.scaling.which_pair", "solid scaling", "hard", seed, stem, "mcq",
                E(mult), letter,
                f"V = πR²H = π({a}r)²({b}h) = {mult}πr²h.",
                choices, reasons, choices, figure=cylinder_rh(), params=P)
