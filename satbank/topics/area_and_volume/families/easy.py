"""Easy-tier templates (math wave m1, work item B).

Modelled on the official easy items of this topic (material/transcripts,
tier easy): one formula, one step, friendly whole numbers and a direct
question. Most put the shape in an everyday object, as the official easy items
sometimes do; one frame in each keeps the bare form those items also print.

The wrong answers come from the topic's own named pools: `_forward_mistakes`
in measure.py for the forward measures (called, never changed), and for the
two new directions the official distractors themselves (item 1.7 prints 70,
315 and 560 for a 630 by 70 rectangle; item 1.2 prints 16, 64 and 128 for a
square of area 64).
"""

from __future__ import annotations

import random

from ....exact import E, PI
from ....figures import prism_lwh
from ....item import Item, ItemError, Mis, assemble
from ..kit import gridin_wrongs, pick
from .measure import _forward_mistakes

__all__ = ["flat_forward_easy1", "prism_volume_easy2", "triangle_area_easy3",
           "flat_inverse_easy1", "circle_convert_easy1"]


def _forward_item(rng, seed, kind, template, skill, shape, measure, dims, stem, fmt,
                  rationale, wrongs, figure=None) -> Item:
    """The forward-measure item: key from the formula, wrongs from the topic pool."""
    key = {("rectangle", "area"): lambda d: d["l"] * d["w"],
           ("rectangle", "perimeter"): lambda d: E(2) * (d["l"] + d["w"]),
           ("square", "area"): lambda d: d["s"] ** 2,
           ("square", "perimeter"): lambda d: E(4) * d["s"],
           ("triangle", "area"): lambda d: d["b"] * d["h"] / E(2),
           ("rect_prism", "volume"): lambda d: d["l"] * d["w"] * d["h"]}[(shape, measure)](dims)
    P = {"kind": kind, "shape": shape, "measure": measure,
         "dims": {k: float(v) for k, v in dims.items()},
         "ask_coefficient": False, "approximate": False}
    pool = _forward_mistakes(shape, measure, dims)
    if fmt == "spr":
        return Item(template, skill, "easy", seed, stem, "spr", key, key.gridin(),
                    rationale(key), figure=figure, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item(template, skill, "easy", seed, stem, "mcq", key, letter, rationale(key),
                choices, reasons, latex, figure=figure, params=P)


# ------------------------------------------- measure.forward_easy1: flat shapes

# (shape, measure, (range of l or s), (range of w) or None, stem(d))
FLAT_FRAMES = [
    ("rectangle", "area", (6, 20), (4, 15),
     lambda d: f"A rectangular garden plot is {d['l']} feet long and {d['w']} feet wide. What "
               f"is the area, in square feet, of the garden plot?"),
    ("rectangle", "area", (9, 16), (8, 14),
     lambda d: f"How many square feet of carpet are needed to cover a rectangular bedroom "
               f"floor that is {d['l']} feet long and {d['w']} feet wide?"),
    ("rectangle", "perimeter", (20, 60), (10, 40),
     lambda d: f"Workers are putting a fence around a rectangular dog park that is {d['l']} "
               f"meters long and {d['w']} meters wide. How many meters of fencing will the "
               f"workers need to go all the way around the park?"),
    ("rectangle", "perimeter", (100, 400), (50, 200),
     lambda d: f"A runner jogs once around the edge of a rectangular park that is {d['l']} "
               f"meters long and {d['w']} meters wide. How far, in meters, does the runner "
               f"jog?"),
    ("rectangle", "area", (18, 36), (12, 24),
     lambda d: f"A rectangular poster for a school play is {d['l']} inches tall and {d['w']} "
               f"inches wide. What is the area, in square inches, of the poster?"),
    ("square", "area", (6, 24), None,
     lambda d: f"A square ceramic tile has a side length of {d['s']} inches. What is the "
               f"area, in square inches, of the tile?"),
    ("square", "perimeter", (20, 90), None,
     lambda d: f"A farmer is putting a fence around a square pasture with sides that are "
               f"{d['s']} meters long. How many meters of fencing does the farmer need?"),
    ("rectangle", "area", (3, 70), (2, 40),
     lambda d: f"What is the area, in square centimeters, of a rectangle with a length of "
               f"{d['l']} centimeters and a width of {d['w']} centimeters?"),
]


def flat_forward_easy1(rng: random.Random, seed: int, *, frame=None, dims=None, fmt=None,
                       wrongs=None) -> Item:
    """One rectangle or square, one formula: the area or the perimeter."""
    frame = rng.randrange(len(FLAT_FRAMES)) if frame is None else frame
    shape, measure, r1, r2, text = FLAT_FRAMES[frame]
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if dims:
        d = dict(dims)
    elif shape == "square":
        d = {"s": rng.randint(*r1)}
    else:
        l = rng.randint(*r1)
        w = rng.randint(r2[0], min(r2[1], l - 1))
        d = {"l": l, "w": w}
    stem = text(d)
    if shape == "square":
        f = "A = s²" if measure == "area" else "P = 4s"
        why = (lambda k: f"{f} with s = {d['s']} gives {k.plain()}.")
    else:
        f = "A = lw" if measure == "area" else "P = 2(l + w)"
        why = (lambda k: f"{f} with l = {d['l']} and w = {d['w']} gives {k.plain()}.")
    return _forward_item(rng, seed, "forward_easy1", f"GEO.{shape}.{measure}", f"{shape} {measure}",
                         shape, measure, {k: E(v) for k, v in d.items()}, stem, fmt, why, wrongs)


# --------------------------------------- measure.forward_easy2: box volume, lwh

PRISM_FRAMES = [
    ((10, 24), (6, 16), (4, 12),
     lambda d: f"A shipping box is shaped like a right rectangular prism that is {d['l']} "
               f"inches long, {d['w']} inches wide, and {d['h']} inches tall. What is the "
               f"volume, in cubic inches, of the box?"),
    ((6, 10), (4, 8), (1, 2),
     lambda d: f"A rectangular sandbox at a playground is {d['l']} feet long and {d['w']} feet "
               f"wide. It is filled with sand to a depth of {d['h']} "
               f"{'foot' if d['h'] == 1 else 'feet'}. How many cubic feet of sand are in the "
               f"sandbox?"),
    ((20, 36), (10, 18), (12, 20),
     lambda d: f"An aquarium is a right rectangular prism with a length of {d['l']} inches, a "
               f"width of {d['w']} inches, and a height of {d['h']} inches. What is the "
               f"volume, in cubic inches, of the aquarium?"),
    ((6, 12), (3, 4), (1, 2),
     lambda d: f"A raised garden bed is shaped like a right rectangular prism that is "
               f"{d['l']} feet long, {d['w']} feet wide, and {d['h']} "
               f"{'foot' if d['h'] == 1 else 'feet'} deep. How many cubic feet of soil are "
               f"needed to fill the bed?"),
    ((5, 20), (5, 15), (8, 10),
     lambda d: f"A storage unit is {d['l']} feet long, {d['w']} feet wide, and {d['h']} feet "
               f"high. What is the volume, in cubic feet, of the storage unit?"),
    ((3, 30), (2, 20), (2, 20),
     lambda d: f"A right rectangular prism has a length of {d['l']} meters, a width of "
               f"{d['w']} meters, and a height of {d['h']} meters. What is the volume, in "
               f"cubic meters, of the prism?"),
    ((3, 12), (2, 8), (2, 10),
     lambda d: "The figure shows the lengths, in centimeters (cm), of the edges of a right "
               "rectangular prism. The volume V of a right rectangular prism is ℓwh, where ℓ "
               "is the length of the prism, w is the width of the prism, and h is the height "
               "of the prism. What is the volume, in cubic centimeters, of the prism?"),
]
FIGURE_FRAME = len(PRISM_FRAMES) - 1


def prism_volume_easy2(rng: random.Random, seed: int, *, frame=None, dims=None, fmt=None,
                       wrongs=None) -> Item:
    """A box with its three edges given: V = lwh."""
    frame = rng.randrange(len(PRISM_FRAMES)) if frame is None else frame
    rl, rw, rh, text = PRISM_FRAMES[frame]
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if dims:
        d = dict(dims)
    else:
        l = rng.randint(*rl)
        d = {"l": l, "w": rng.randint(rw[0], min(rw[1], l)), "h": rng.randint(*rh)}
    stem = text(d)
    fig = (prism_lwh(f"{d['l']} cm", f"{d['w']} cm", f"{d['h']} cm")
           if frame == FIGURE_FRAME else None)
    why = (lambda k: f"V = lwh = {d['l']} × {d['w']} × {d['h']} = {k.plain()}.")
    return _forward_item(rng, seed, "forward_easy2", "GEO.rect_prism.volume",
                         "prism volume", "rect_prism", "volume",
                         {k: E(v) for k, v in d.items()}, stem, fmt, why, wrongs, figure=fig)


# ----------------------------------------- measure.forward_easy3: triangle area

TRIANGLE_FRAMES = [
    ((6, 16), (10, 30), "feet",
     lambda b, h: f"The sail of a sailboat is a triangle with a base of {b} feet and a height "
                  f"of {h} feet. What is the area, in square feet, of the sail?"),
    ((8, 18), (12, 30), "inches",
     lambda b, h: f"A pennant for a school team is a triangle with a base of {b} inches and a "
                  f"height of {h} inches. What is the area, in square inches, of the "
                  f"pennant?"),
    ((20, 40), (6, 16), "feet",
     lambda b, h: f"The gable at the front of a house is a triangle with a base of {b} feet "
                  f"and a height of {h} feet. How many square feet of siding are needed to "
                  f"cover the gable?"),
    ((4, 12), (3, 10), "meters",
     lambda b, h: f"A triangular garden bed has a base of {b} meters and a height of {h} "
                  f"meters. What is the area, in square meters, of the garden bed?"),
    ((20, 80), (20, 60), "meters",
     lambda b, h: f"A city is planting grass on a triangular lot. The lot has a base of {b} "
                  f"meters and a height of {h} meters. How many square meters of grass will "
                  f"cover the lot?"),
    ((4, 60), (4, 112), "centimeters",
     lambda b, h: f"A triangle has a base length of {b} centimeters and a height of {h} "
                  f"centimeters. What is the area, in square centimeters, of the triangle?"),
]


def triangle_area_easy3(rng: random.Random, seed: int, *, frame=None, b=None, h=None,
                        fmt=None, wrongs=None) -> Item:
    """A triangle with its base and height given: A = bh/2, a whole number."""
    frame = rng.randrange(len(TRIANGLE_FRAMES)) if frame is None else frame
    rb, rh, _, text = TRIANGLE_FRAMES[frame]
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    b = b or rng.randint(*rb)
    h = h or rng.randint(*rh)
    if (b * h) % 2:
        raise ItemError("keep the easy area a whole number")
    stem = text(b, h)
    why = (lambda k: f"A = ½bh = ½({b})({h}) = {k.plain()}.")
    return _forward_item(rng, seed, "forward_easy3", "GEO.triangle.area", "triangle area",
                         "triangle", "area", {"b": E(b), "h": E(h)}, stem, fmt, why, wrongs)


# ---------------------------------------- measure.inverse_easy1: area to a side

# (shape, unknown, (range of the answer), (range of the known side) or None, stem)
INVERSE_FRAMES = [
    ("rectangle", "w", (3, 9), (6, 15),
     lambda A, k: f"The area of a rectangular rug is {A} square feet. The rug is {k} feet "
                  f"long. What is the width, in feet, of the rug?"),
    ("rectangle", "l", (20, 60), (10, 30),
     lambda A, k: f"A rectangular parking lot has an area of {A} square meters and a width of "
                  f"{k} meters. What is the length, in meters, of the parking lot?"),
    ("rectangle", "w", (2, 40), (20, 70),
     lambda A, k: f"The area of a rectangle is {A} square inches. The length of the rectangle "
                  f"is {k} inches. What is the width, in inches, of this rectangle?"),
    ("rectangle", "w", (3, 5), (4, 8),
     lambda A, k: f"A classroom bulletin board is a rectangle with an area of {A} square "
                  f"feet. If the board is {k} feet long, how many feet wide is it?"),
    ("square", "s", (8, 20), None,
     lambda A, k: f"A square patio has an area of {A} square feet. What is the length, in "
                  f"feet, of each side of the patio?"),
    ("square", "s", (3, 30), None,
     lambda A, k: f"The area of a square is {A} square inches. What is the side length, in "
                  f"inches, of this square?"),
    ("square", "s", (20, 60), None,
     lambda A, k: f"A farmer has a square field with an area of {A} square meters. How long, "
                  f"in meters, is one side of the field?"),
]


def flat_inverse_easy1(rng: random.Random, seed: int, *, frame=None, answer=None,
                       known=None, fmt=None, wrongs=None) -> Item:
    """An area and (for a rectangle) one side are given; find the missing side."""
    frame = rng.randrange(len(INVERSE_FRAMES)) if frame is None else frame
    shape, unknown, ra, rk, text = INVERSE_FRAMES[frame]
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    x = E(answer or rng.randint(*ra))
    if shape == "square":
        area = x ** 2
        dims = {"s": x}
        stem = text(area.plain(), None)
        pool = {
            "no_root": Mis("did not take the square root of the area", area),
            "over_four": Mis("divided the area by 4, as though it were a perimeter",
                             area / E(4)),
            "double_measure": Mis("doubled the given area instead of undoing the formula",
                                  E(2) * area),
            "halve": Mis("halved the area instead of taking the square root", area / E(2)),
            "perimeter": Mis("found the side, then gave the perimeter, 4 times the side",
                             E(4) * x),
        }
        rationale = f"A = s², so s = √{area.plain()} = {x.plain()}."
    else:
        k = E(known or rng.randint(*rk))
        # the length is the longer side, as the frames' words imply
        if (unknown == "l") != (x > k):
            raise ItemError("the length must be the longer side")
        area = x * k
        dims = {"l": x, "w": k} if unknown == "l" else {"l": k, "w": x}
        stem = text(area.plain(), k.plain())
        pool = {
            "given": Mis("reported a value that was given, not the one asked for", k),
            "halve_measure": Mis("halved the area as though the figure were a triangle",
                                 area / E(2)),
            "subtract": Mis("subtracted the known dimension from the area instead of "
                            "dividing", area - k),
            "divide_twice": Mis("divided by twice the known dimension", area / (E(2) * k)),
            "double_measure": Mis("doubled the given area instead of undoing the formula",
                                  E(2) * area),
        }
        rationale = f"A = lw, so the missing side is {area.plain()} ÷ {k.plain()} = {x.plain()}."
    P = {"kind": "inverse_easy1", "shape": shape, "measure": "area", "unknown": unknown,
         "then_measure": None, "dims": {kk: float(v) for kk, v in dims.items()}}
    skill = f"{shape} area"
    template = f"GEO.{shape}.area.inverse.{unknown}"
    if fmt == "spr":
        return Item(template, skill, "easy", seed, stem, "spr", x, x.gridin(), rationale,
                    params=P, spr_mistakes=gridin_wrongs(x, pool))
    choices, latex, reasons, letter = assemble(x, pick(pool, wrongs), rng, named_only=True)
    return Item(template, skill, "easy", seed, stem, "mcq", x, letter, rationale, choices,
                reasons, latex, params=P)


# --------------------------------------- circle.convert_easy1: radius, diameter

# (unit plural, radius range, given, stem(value, unit))
EASY_CIRCLE_FRAMES = [
    ("feet", (2, 8), "diameter",
     lambda v, u: f"A circular rug has a diameter of {v} {u}. What is the radius, in {u}, of "
                  f"the rug?"),
    ("inches", (8, 15), "radius",
     lambda v, u: f"The radius of a bicycle wheel is {v} {u}. What is the diameter, in {u}, of "
                  f"the wheel?"),
    ("inches", (4, 9), "diameter",
     lambda v, u: f"A round pizza has a diameter of {v} {u}. What is the radius, in {u}, of the "
                  f"pizza?"),
    ("meters", (3, 20), "diameter",
     lambda v, u: f"The distance across a circular pond, measured through its center, is "
                  f"{v} {u}. What is the radius, in {u}, of the pond?"),
    ("centimeters", (8, 25), "radius",
     lambda v, u: f"The face of a wall clock is a circle with a radius of {v} {u}. How long, "
                  f"in {u}, is a diameter of the clock face?"),
    ("inches", (12, 36), "radius",
     lambda v, u: f"A round table has a radius of {v} {u}. What is the diameter, in {u}, of "
                  f"the table?"),
    ("feet", (5, 15), "diameter",
     lambda v, u: f"A round above-ground swimming pool has a diameter of {v} {u}. What is the "
                  f"radius, in {u}, of the pool?"),
    ("units", (2, 60), "radius",
     lambda v, u: f"A circle has a radius of {v} {u}. What is the diameter, in {u}, of the "
                  f"circle?"),
]


def circle_convert_easy1(rng: random.Random, seed: int, *, frame=None, r=None, fmt=None,
                         wrongs=None) -> Item:
    """Radius to diameter or diameter to radius: one doubling or one halving."""
    frame = rng.randrange(len(EASY_CIRCLE_FRAMES)) if frame is None else frame
    unit, rr_range, given, text = EASY_CIRCLE_FRAMES[frame]
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    rr = E(r or rng.randint(*rr_range))
    ask = "radius" if given == "diameter" else "diameter"
    vals = {"radius": rr, "diameter": E(2) * rr,
            "circumference": E(2) * PI * rr, "area": PI * rr ** 2}
    key, gv = vals[ask], vals[given]
    stem = text(gv.plain(), unit)
    # circle.convert's pool, keyed the same way
    pool = {k: Mis(f"gave the {k} instead", v) for k, v in vals.items() if k != ask}
    if ask == "diameter":
        pool["quarter"] = Mis("halved when the value should have been doubled", key / E(4))
    else:
        pool["quadruple"] = Mis("doubled when the value should have been halved", key * E(4))
    P = {"kind": "circle_convert_easy1", "r": float(rr), "ask": ask, "given": given}
    rationale = (f"The diameter is twice the radius, so the {ask} is {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.circle.convert", "circle measures", "easy", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P, spr_mistakes=gridin_wrongs(key, pool))
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    return Item("GEO.circle.convert", "circle measures", "easy", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)
