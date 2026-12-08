"""Wording siblings of the Bluebook new kinds (math wave m2, work item F).

Each function is an `_alt1` sibling of a template in newkinds.py: the same
mathematics, the parent's named wrong answers (plus the ones the new wording
invites), the same difficulty, told through other situations and sentence
frames. The parents are never touched; their helpers are only called.

Every sibling draws its frame first, so its numbers come from a different part
of the random stream than its parent's.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ..kit import gridin_wrongs, pick
from .newkinds import _linear
from .spread import num_text, offer, spr_or_mcq

__all__ = ["flux_squares_alt1", "glued_prisms_alt1", "prism_surface_alt1",
           "similar_solid_sum_alt1"]


# --------------------------------------------------- context.flux_squares_alt1

# side: whole-unit range of the smaller square's side; rate: per-square-meter
# range; big: the largest realistic side of the larger square, in meters.
# text(k, rate, total, which) with every number already printed.
FLUX_ALT_FRAMES = [
    dict(side=(3, 8), rate=(10, 60), big=24, thing="roof",
         text=lambda k, R, T, w: (
             f"During a storm, rain fell evenly on two flat square roofs, with {R} liters of "
             f"water landing on each square meter of roof. Each side of the larger roof is {k} "
             f"times as long as each side of the smaller roof. If {T} liters of rain landed on "
             f"the two roofs combined, how many liters of rain landed on the {w} roof?")),
    dict(side=(1, 3), rate=(100, 600), big=9, thing="sign",
         text=lambda k, R, T, w: (
             f"When wind blows straight at a flat sign, the force of the wind on the sign is "
             f"the product of the wind pressure and the area of the sign. Two square signs "
             f"face a wind with a pressure of {R} newtons per square meter. The side length of "
             f"the larger sign is {k} times the side length of the smaller sign, and the total "
             f"force of the wind on both signs is {T} newtons. What is the force, in newtons, "
             f"of the wind on the {w} sign?")),
    dict(side=(3, 10), rate=(8, 16), big=30, thing="field", places=0,
         text=lambda k, R, T, w: (
             f"A farm grows lettuce in two square fields, with {R} lettuce plants in each "
             f"square meter of field. The side length of the larger field is {k} times the "
             f"side length of the smaller field, and the two fields have {T} lettuce plants "
             f"in all. How many lettuce plants are in the {w} field?")),
    dict(side=(2, 4), rate=(80, 200), big=12, thing="room",
         text=lambda k, R, T, w: (
             f"Heated flooring gives off {R} watts of heat for each square meter of floor it "
             f"covers. It is installed in two square rooms, and each wall of the larger room is "
             f"{k} times as long as each wall of the smaller room. Together, the heated floors "
             f"in the two rooms give off {T} watts. How many watts does the heated floor in the "
             f"{w} room give off?")),
    dict(side=(1, 3), rate=(100, 300), big=9, thing="mural",
         text=lambda k, R, T, w: (
             f"An artist paints two square murals, using {R} milliliters of paint for every "
             f"square meter of wall. The side length of the larger mural is {k} times that of "
             f"the smaller mural, and the artist uses {T} milliliters of paint on the two "
             f"murals altogether. How many milliliters of paint does the artist use on the {w} "
             f"mural?")),
    dict(side=(2, 5), rate=(20, 80), big=15, thing="deck",
         text=lambda k, R, T, w: (
             f"Snow lies evenly on two flat square decks, with {R} kilograms of snow on each "
             f"square meter. Each side of the larger deck is {k} times as long as each side of "
             f"the smaller deck. If the two decks hold {T} kilograms of snow altogether, how "
             f"many kilograms of snow are on the {w} deck?")),
]


def flux_squares_alt1(rng: random.Random, seed: int, *, frame=None, k=None, rate=None,
                      s=None, ask=None, fmt=None, wrongs=None) -> Item:
    """context.flux_squares in new situations: a rate times area over two squares
    whose sides are in the ratio k : 1, so the areas, and the shares of the total,
    are in the ratio k² : 1. The sibling asks for either square's share."""
    frame = rng.randrange(len(FLUX_ALT_FRAMES)) if frame is None else frame
    F = FLUX_ALT_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.4)
    ask = ask or rng.choice(["larger", "smaller"])
    k = k or rng.randint(2, 4)
    rate = rate or rng.randint(*F["rate"])
    s = s or rng.randint(*F["side"])
    if k * s > F["big"]:
        raise ItemError("the larger square would be unrealistically big")
    small_area = s * s
    T = Fraction(rate * small_area * (1 + k * k))
    small, large = Fraction(rate * small_area), Fraction(rate * small_area * k * k)
    key = E(large if ask == "larger" else small)
    stem = F["text"](k, f"{rate:,}", f"{int(T):,}", ask)
    thing = F["thing"]
    if ask == "larger":
        pool = {
            "smaller": Mis(f"found the amount for the smaller {thing} instead", E(small)),
            "linear": Mis("split the total in the ratio of the side lengths, not of the areas",
                          E(T * Fraction(k, k + 1))),
            "half": Mis(f"split the total evenly between the two {thing}s", E(T / 2)),
            "area": Mis(f"gave the area of the larger {thing}, not the amount on it",
                        E(small_area * k * k)),
            "total": Mis(f"gave the total for both {thing}s", E(T)),
        }
    else:
        pool = {
            "larger": Mis(f"found the amount for the larger {thing} instead", E(large)),
            "linear": Mis("split the total in the ratio of the side lengths, not of the areas",
                          E(T / (k + 1))),
            "half": Mis(f"split the total evenly between the two {thing}s", E(T / 2)),
            "area": Mis(f"gave the area of the smaller {thing}, not the amount on it",
                        E(small_area)),
            "total": Mis(f"gave the total for both {thing}s", E(T)),
            "k_sq": Mis(f"divided the total by {k * k} instead of by {k * k + 1}, the number "
                        f"of equal parts in the {k * k} : 1 split", E(T / (k * k))),
        }
    P = {"kind": "flux_squares_alt1", "k": k, "rate": rate, "total": int(T), "ask": ask}
    part = k * k if ask == "larger" else 1
    rationale = (f"The total area is {int(T):,} ÷ {rate:,} = {small_area * (1 + k * k):,} "
                 f"square meters, split {k * k} : 1 because the areas are in the ratio "
                 f"{k}² : 1. The {ask} {thing} has area {small_area * part:,}, so it gets "
                 f"{rate:,} × {small_area * part:,} = {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.context.flux_squares", "area in context", "hard", seed, stem, "spr",
                    key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    mis = pick(pool, wrongs) if wrongs else offer(key, pool, rng, places=F.get("places", 2),
                                                  text=num_text)
    choices, latex, reasons, letter = assemble(key, mis, rng, fmt_value=num_text,
                                               named_only=True)
    return Item("GEO.context.flux_squares", "area in context", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------------- context.glued_prisms_alt1

GLUED_ALT_FRAMES = [
    lambda H, R: (f"Two identical concrete blocks are each a right rectangular prism with a "
                  f"square base and a height of {H} centimeters (cm), and each block has a "
                  f"surface area of K cm². A mason joins the blocks end to end along their "
                  f"square bases, forming one longer prism whose surface area is ({R})K cm². "
                  f"What is the length, in cm, of each side of a square base?"),
    lambda H, R: (f"A shipping company tapes two identical boxes together, square face to "
                  f"square face, to make one long package. Each box is a right rectangular "
                  f"prism with a square base, a height of {H} centimeters (cm), and a surface "
                  f"area of K cm². The surface area of the package is ({R})K cm². What is the "
                  f"side length, in cm, of the square base of each box?"),
    lambda H, R: (f"An ice sculptor fuses two identical blocks of ice along a square face. "
                  f"Before they are joined, each block is a right rectangular prism with a "
                  f"square base, a height of {H} centimeters (cm), and a surface area of K cm². "
                  f"After they are joined, the combined block has a surface area of ({R})K "
                  f"cm². What is the side length, in cm, of each square base?"),
    lambda H, R: (f"Two identical steel bars, each {H} centimeters (cm) long, have square "
                  f"cross sections, and each bar has a surface area of K cm². The bars are "
                  f"welded end to end to form one bar with a surface area of ({R})K cm². What "
                  f"is the side length, in cm, of the square cross section?"),
    lambda H, R: (f"For a stage set, a designer glues two identical foam blocks together, "
                  f"square base to square base. Each block is a right rectangular prism with "
                  f"a height of {H} centimeters (cm) and a surface area of K cm², and its base "
                  f"is a square. The new prism has a surface area of ({R})K cm². What is the "
                  f"side length, in cm, of each block's square base?"),
    lambda H, R: (f"A garden column is made by joining two identical stone pieces end to end "
                  f"along their square faces. Each piece is a right rectangular prism with a "
                  f"height of {H} centimeters (cm), a square base, and a surface area of K cm². "
                  f"The column has a surface area of ({R})K cm². What is the side length, in "
                  f"cm, of the column's square base?"),
]


# frames whose pieces are blocks or boxes rather than bars or column sections:
# their height is at most 8 times the side of the base
GLUED_ALT_BLOCKS = (0, 1, 2, 4)


def glued_prisms_alt1(rng: random.Random, seed: int, *, frame=None, s=None, H=None) -> Item:
    """context.glued_prisms in new situations, as a grid-in.

    With K = 2s² + 4sH, joining hides two square faces, so the new surface area
    is 2K - 2s², and (2K - 2s²)/K reduces to (s + 4H)/(s + 2H). The parent
    prints this item with options; the sibling asks the student to produce s,
    the form a College Board grid-in takes, so no option list can be worked
    backward.
    """
    frame = rng.randrange(len(GLUED_ALT_FRAMES)) if frame is None else frame
    s = s or rng.randint(2, 16)
    H = H or rng.randrange(10, 101, 5)
    if s >= H:
        raise ItemError("keep the prisms longer than they are wide")
    if frame in GLUED_ALT_BLOCKS and H > 8 * s:
        raise ItemError("a block, box or slab is not as thin as a rod")
    ratio = Fraction(s + 4 * H, s + 2 * H)
    if ratio.denominator > 99:
        raise ItemError("the printed ratio would be unwieldy")
    key = E(s)
    stem = GLUED_ALT_FRAMES[frame](H, f"{ratio.numerator}/{ratio.denominator}")
    pool = {
        "half": Mis("took the area of each square base as 2s² instead of s²",
                    E(Fraction(s, 2))),
        "double": Mis("took the area of each square base as ½s², as for a triangle, "
                      "instead of s²", E(2 * s)),
        "square": Mis("gave the area of a square base, not its side length", E(s * s)),
        "one_face": Mis("took the joined prism's surface area as 2K minus one square face, "
                        "not two", E(Fraction(4 * H * s, 2 * H - s))),
        "no_bases": Mis("left the two square bases out of K, using only the four side faces",
                        E(Fraction(2 * H * s, s + 2 * H))),
    }
    P = {"kind": "glued_prisms_alt1", "H": H, "ratio": [ratio.numerator, ratio.denominator],
         "s": s}
    rationale = (f"Joining hides two square faces, so 2K - 2s² = ({ratio})K, which gives "
                 f"2s² = ({2 - ratio})K. With K = 2s² + {4 * H}s, this solves to s = {s}.")
    return Item("GEO.context.glued_prisms", "surface area", "hard", seed, stem, "spr", key,
                key.gridin(), rationale, params=P, spr_mistakes=gridin_wrongs(key, pool))


# ----------------------------------------------- expression.prism_surface_alt1

# (stem(a, L, h) with L printed as p/q); each frame prints only these three
# numbers, so a reader can recover them from the page.
SURFACE_ALT_FRAMES = [
    lambda a, L, h: (f"A closed storage chest is shaped like a right rectangular prism. Its "
                     f"base has an area of {a}t square feet, one edge of the base is {L} feet "
                     f"long, and the chest is {h} feet tall. Which expression represents the "
                     f"total surface area, in square feet, of the chest?"),
    lambda a, L, h: (f"The base of a right rectangular prism has a length of {L} meters and an "
                     f"area of {a}t square meters. The height of the prism is {h} meters. Which "
                     f"expression gives the surface area, in square meters, of the prism?"),
    lambda a, L, h: (f"A sculptor covers every face of a block shaped like a right rectangular "
                     f"prism with gold leaf. The block is {h} inches tall, and its base has an "
                     f"area of {a}t square inches and a length of {L} inches. Which expression "
                     f"represents the area, in square inches, covered by the gold leaf?"),
    lambda a, L, h: (f"A cereal box is a closed right rectangular prism that is {h} centimeters "
                     f"tall. The bottom of the box has an area of {a}t square centimeters and a "
                     f"length of {L} centimeters. Which expression represents the amount of "
                     f"cardboard, in square centimeters, needed to make the box, assuming no "
                     f"overlap?"),
    lambda a, L, h: (f"A shipping crate shaped like a right rectangular prism is wrapped "
                     f"completely in plastic film with no overlap. The crate has a height of "
                     f"{h} feet, and its base has a length of {L} feet and an area of {a}t "
                     f"square feet. Which expression gives the area, in square feet, of the "
                     f"film?"),
    lambda a, L, h: (f"For an art project, students paint all six faces of a wooden block that "
                     f"is a right rectangular prism. The block's base is {L} inches long and has "
                     f"an area of {a}t square inches, and the block is {h} inches high. Which "
                     f"expression represents the total area, in square inches, that the "
                     f"students paint?"),
]


def prism_surface_alt1(rng: random.Random, seed: int, *, frame=None, a=None, L=None, h=None,
                       wrongs=None) -> Item:
    """expression.prism_surface in new situations: a prism whose base area is a
    multiple of t and whose base length is a fraction; the width is a·t/L and
    the surface area an expression in t."""
    frame = rng.randrange(len(SURFACE_ALT_FRAMES)) if frame is None else frame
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
        "one_base": ("counted the base only once, as if the prism had no top",
                     a + 2 * w * h, 2 * L * h),
    }
    pool = {}
    for name, (why, c, d) in wrong.items():
        if (c, d) == (key_c, key_d):
            continue
        try:
            pool[name] = Mis(why, _linear(c, d))
        except ItemError:
            continue
    order = list(pool) if wrongs is None else list(wrongs)
    if wrongs is None:
        rng.shuffle(order)
    Ls = f"{L.numerator}/{L.denominator}"
    stem = SURFACE_ALT_FRAMES[frame](a, Ls, h)
    P = {"kind": "prism_surface_alt1", "a": a, "L": [L.numerator, L.denominator], "h": h}
    rationale = (f"The width is {a}t ÷ {Ls} = {w}t. The two bases give {2 * a}t, the faces "
                 f"{Ls} by {h} give {2 * L * h}, and the faces {w}t by {h} give {2 * w * h}t, "
                 f"so the surface area is {key}.")
    choices, reasons, letter = assemble_text(key, pick(pool, order), rng)
    return Item("GEO.expression.prism_surface", "prism surface area", "hard", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, params=P)


# ---------------------------------------------------- similar.solid_sum_alt1

# vx: range of the smaller solid's volume; k: range of the length ratio;
# area/vol: the units as the stem prints them; names: (smaller, larger).
SOLID_ALT_FRAMES = [
    dict(vx=(20, 120), k=(2, 3), area="square inches", vol="cubic inches",
         names=("vase X", "vase Y"),
         lead=lambda sx, sy: (f"In a pottery class, a student makes two similar vases, a small "
                              f"vase X and a large vase Y. The outside surface area of vase X "
                              f"is {sx} square inches, and the outside surface area of vase Y "
                              f"is {sy} square inches.")),
    dict(vx=(2, 12), k=(8, 12), area="square feet", vol="cubic feet",
         names=("the model", "the tower"),
         lead=lambda sx, sy: (f"An engineer builds a model of a water tower, and the model and "
                              f"the tower are similar solids. The surface area of the model is "
                              f"{sx} square feet, and the surface area of the tower is {sy} "
                              f"square feet.")),
    dict(vx=(20, 90), k=(2, 3), area="square centimeters", vol="cubic centimeters",
         names=("figure X", "figure Y"),
         lead=lambda sx, sy: (f"A candy maker sells a small chocolate figure X and a large "
                              f"chocolate figure Y that are similar solids. Figure X has a "
                              f"surface area of {sx} square centimeters, and figure Y has a "
                              f"surface area of {sy} square centimeters.")),
    dict(vx=(30, 150), k=(2, 3), area="square centimeters", vol="cm³",
         vol_given="cubic centimeters (cm³)", names=("jar X", "jar Y"),
         lead=lambda sx, sy: (f"Glass jars X and Y are similar solids. The surface area of "
                              f"jar X is {sx} square centimeters (cm²), and the surface "
                              f"area of jar Y is {sy} cm².")),
    dict(vx=(10, 60), k=(2, 5), area="square inches", vol="cubic inches",
         names=("statue X", "statue Y"),
         lead=lambda sx, sy: (f"A museum gift shop sells two similar copies of a statue. The "
                              f"smaller copy, statue X, has a surface area of {sx} square "
                              f"inches, and the larger copy, statue Y, has a surface area of "
                              f"{sy} square inches.")),
    dict(vx=(2, 40), k=(2, 6), area="square units", vol="cubic units",
         names=("solid X", "solid Y"),
         lead=lambda sx, sy: (f"Solid X and solid Y are similar. The surface areas of solid X "
                              f"and solid Y are {sx} square units and {sy} square units, "
                              f"respectively.")),
]


def _volume_sentence(name: str, v: str, vol: str) -> str:
    return f"The volume of {name} is {v} {vol}."


def similar_solid_sum_alt1(rng: random.Random, seed: int, *, frame=None, k=None, vx=None,
                           sx=None, ask=None, fmt=None, wrongs=None) -> Item:
    """similar.solid_sum in new situations. The surface areas give k², so lengths
    are in ratio k and volumes in ratio k³. The sibling gives one solid's volume
    and asks for the other's, or for the sum, as the parent does."""
    frame = rng.randrange(len(SOLID_ALT_FRAMES)) if frame is None else frame
    F = SOLID_ALT_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.4)
    ask = ask or rng.choice(["sum", "sum", "small", "large"])
    k = k or rng.randint(*F["k"])
    vx = vx or rng.randint(*F["vx"])
    # a solid of volume V has at least a sphere's surface area; 5% above a cube's
    # (the parent's rule) keeps every frame's solid one that can exist
    floor = math.ceil(6 * vx ** (2 / 3) * 1.05)
    sx = sx or rng.randint(floor, floor + 60)
    sy, vy = sx * k * k, vx * k ** 3
    small, large = F["names"]
    lead = F["lead"](f"{sx:,}", f"{sy:,}")
    cap = lambda t: t[0].upper() + t[1:]
    if ask == "small":
        given = cap(_volume_sentence(large, f"{vy:,}", F.get("vol_given", F["vol"])))
        q = f"What is the volume, in {F['vol']}, of {small}?"
        key = E(vx)
    elif ask == "large":
        given = cap(_volume_sentence(small, f"{vx:,}", F.get("vol_given", F["vol"])))
        q = f"What is the volume, in {F['vol']}, of {large}?"
        key = E(vy)
    else:
        given = cap(_volume_sentence(large, f"{vy:,}", F.get("vol_given", F["vol"])))
        q = f"What is the sum of the volumes, in {F['vol']}, of {small} and {large}?"
        key = E(vx + vy)
    stem = f"{lead} {given} {q}"
    X, Y = Fraction(vx), Fraction(vy)
    if ask == "sum":
        pool = {
            "area_ratio": Mis("divided the volume by the surface-area ratio instead of its "
                              "3/2 power", E(Y + Y / k ** 2)),
            "linear": Mis("divided the volume by the length ratio", E(Y + Y / k)),
            "wrong_way": Mis(f"multiplied the larger volume by {k}³ instead of dividing",
                             E(Y + Y * k ** 3)),
            "x_only": Mis(f"gave the volume of {small} instead of the sum", E(X)),
            "y_only": Mis(f"gave the volume of {large} only", E(Y)),
            "cube_area": Mis("cubed the surface-area ratio instead of taking its 3/2 power",
                             E(Y + Y / k ** 6)),
            "square_area": Mis("squared the surface-area ratio instead of taking its 3/2 "
                               "power", E(Y + Y / k ** 4)),
            "difference": Mis("subtracted the two volumes instead of adding them", E(Y - X)),
        }
    elif ask == "small":
        pool = {
            "area_ratio": Mis("divided the volume by the surface-area ratio instead of its "
                              "3/2 power", E(Y / k ** 2)),
            "linear": Mis("divided the volume by the length ratio", E(Y / k)),
            "sum": Mis("gave the sum of the two volumes", E(X + Y)),
            "wrong_way": Mis(f"multiplied the larger volume by {k}³ instead of dividing",
                             E(Y * k ** 3)),
            "cube_area": Mis("cubed the surface-area ratio instead of taking its 3/2 power",
                             E(Y / k ** 6)),
            "square_area": Mis("squared the surface-area ratio instead of taking its 3/2 "
                               "power", E(Y / k ** 4)),
        }
    else:
        pool = {
            "area_ratio": Mis("multiplied the volume by the surface-area ratio instead of its "
                              "3/2 power", E(X * k ** 2)),
            "linear": Mis("multiplied the volume by the length ratio", E(X * k)),
            "sum": Mis("gave the sum of the two volumes", E(X + Y)),
            "wrong_way": Mis(f"divided the smaller volume by {k}³ instead of multiplying",
                             E(X / k ** 3)),
            "x_only": Mis(f"gave the volume of {small}, which was given", E(X)),
            "cube_area": Mis("cubed the surface-area ratio instead of taking its 3/2 power",
                             E(X * k ** 6)),
            "square_area": Mis("squared the surface-area ratio instead of taking its 3/2 "
                               "power", E(X * k ** 4)),
        }
    P = {"kind": "similar_solid_sum_alt1", "sx": sx, "sy": sy, "ask": ask,
         "given": vy if ask in ("sum", "small") else vx}
    known = (f"{small} has volume {vy:,}/{k ** 3} = {vx:,}" if ask != "large" else
             f"{large} has volume {vx:,} × {k ** 3} = {vy:,}")
    rationale = (f"The surface areas are in ratio {sy:,}/{sx:,} = {k * k}, so lengths are in "
                 f"ratio {k} and volumes in ratio {k ** 3}: {known}"
                 + (f", and the sum is {vx + vy:,}." if ask == "sum" else "."))
    if fmt == "spr":
        return Item("GEO.similar.solid_sum", "similar solids", "hard", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    mis = pick(pool, wrongs) if wrongs else offer(key, pool, rng, text=num_text)
    choices, latex, reasons, letter = assemble(key, mis, rng, fmt_value=num_text,
                                               named_only=True)
    return Item("GEO.similar.solid_sum", "similar solids", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)
