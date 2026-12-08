"""Medium and easy depth (math wave m2, work item D).

The topic drew too few medium items, so these are medium kinds the official
medium items show (two steps, or one translation from words), each in several
everyday situations, plus a few easy ones so the easy share stays above its
floor. Every template here is new: an existing template's frames, pools and
random stream are never touched, and its helpers are only called.

Modelled on (material/transcripts/area_and_volume.json, tier medium unless
noted):
  measure.forward_med1         2.13, 2.19 (and Bluebook t5.m1.15): a cylinder's
                               volume from its diameter
  measure.inverse_med1         2.1, 2.11: a cylinder's radius or height from its
                               volume
  measure.inverse_med2         1.2 and 1.7 (easy) taken one step further, the way
                               3.11 chains one measure into another
  context.container_percent_med1   2.4: one dimension of a cylinder changed by a
                               percent
  similar.area_alt1            2.20 and Bluebook t10.m1.22: similar figures' areas
  context.open_box_alt1        Bluebook t5.m2.14: a box with no lid
  context.tri_prism_volume     2.6: a triangular prism's volume, V = Bh
  circle.convert_med1          2.5, 2.13: a circle's area from its diameter or
                               circumference
  similar.linear_med1          2.18, 2.12: similar figures with a ratio that is
                               not a whole number
  measure.forward_easy4        1.14 (easy): a rectangle with one side given in
                               terms of the other
  similar.linear_easy1         1.3, 1.19 (easy): similar figures, whole-number
                               ratio
  similar.linear_easy2         1.16 (easy): perimeters in a table
  measure.inverse_easy2        1.15 (easy): a box's missing edge from its volume
  circle.equal_area_square_med1    2.2: a square with the same area as a circle
  expression.prism_volume      1.17 and 1.10 (easy): which expression gives a box's
                               volume
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ..kit import gridin_wrongs, pick
from .scaling import _wrong_powers
from .special import _assemble_radicals, _radical_pi
from .spread import num_text, offer, spr_or_mcq

__all__ = ["cylinder_volume_med1", "cylinder_inverse_med1", "square_chain_med2",
           "container_percent_med1", "similar_area_alt1", "open_box_alt1",
           "tri_prism_volume", "circle_area_med1", "similar_linear_med1",
           "relational_rect_easy4", "similar_linear_easy1", "similar_linear_easy2",
           "prism_edge_easy2", "equal_area_square_med1", "prism_volume_expr"]


def _mcq(template, skill, tier, seed, stem, key, pool, rng, rationale, P, wrongs,
         places=2, table=None, figure=None):
    """A multiple-choice item whose wrong answers come from both sides of the key."""
    mis = pick(pool, wrongs) if wrongs else offer(key, pool, rng, places=places,
                                                  text=num_text)
    choices, latex, reasons, letter = assemble(key, mis, rng, fmt_value=num_text,
                                               named_only=True)
    return Item(template, skill, tier, seed, stem, "mcq", key, letter, rationale, choices,
                reasons, latex, table=table, figure=figure, params=P)


def _spr(template, skill, tier, seed, stem, key, pool, rationale, P, table=None):
    return Item(template, skill, tier, seed, stem, "spr", key, key.gridin(), rationale,
                table=table, params=P, spr_mistakes=gridin_wrongs(key, pool))


# ------------------------------------------------------ measure.forward_med1

# (diameter range, height range, stem(d, h)); every diameter is even
CYL_FRAMES = [
    ((6, 20), (8, 30),
     lambda d, h: f"A cylindrical water tank has a diameter of {d} feet and a height of {h} "
                  f"feet. How many cubic feet of water can the tank hold when it is full?"),
    ((6, 12), (2, 4),
     lambda d, h: f"A round cake pan has an inside diameter of {d} inches and a depth of {h} "
                  f"inches. What is the volume, in cubic inches, of the pan?"),
    ((4, 12), (8, 20),
     lambda d, h: f"A candle maker pours wax into a cylindrical mold with a base diameter of "
                  f"{d} centimeters and a height of {h} centimeters. What volume of wax, in "
                  f"cubic centimeters, fills the mold?"),
    ((4, 12), (10, 30),
     lambda d, h: f"The base of a cylindrical grain silo has a diameter of {d} meters, and the "
                  f"silo is {h} meters tall. What is the volume, in cubic meters, of the silo?"),
    ((2, 6), (10, 40),
     lambda d, h: f"A section of drainage pipe is a cylinder {h} feet long with an inside "
                  f"diameter of {d} feet. What is the volume, in cubic feet, of the space "
                  f"inside this section of pipe?"),
    ((6, 8), (10, 16),
     lambda d, h: f"A drinking glass is shaped like a right circular cylinder. Its inside "
                  f"diameter is {d} centimeters, and it is {h} centimeters tall. How many "
                  f"cubic centimeters of water can the glass hold?"),
]


def cylinder_volume_med1(rng: random.Random, seed: int, *, frame=None, d=None, h=None,
                         wrongs=None) -> Item:
    """A cylinder given by its diameter: halve it, then V = πr²h. Two steps."""
    frame = rng.randrange(len(CYL_FRAMES)) if frame is None else frame
    (dlo, dhi), (hlo, hhi), text = CYL_FRAMES[frame]
    d = d or 2 * rng.randint(dlo // 2, dhi // 2)
    h = h or rng.randint(hlo, hhi)
    if d % 2:
        raise ItemError("keep the radius whole")
    r = d // 2
    R, H, D = E(r), E(h), E(d)
    key = PI * R ** 2 * H
    pool = {
        "diameter": Mis("used the diameter in place of the radius", PI * D ** 2 * H),
        "half_after": Mis("squared the diameter and then halved, instead of halving the "
                          "diameter first", PI * D ** 2 * H / E(2)),
        "swap": Mis("swapped the radius and the height", PI * H ** 2 * R),
        "no_square": Mis("forgot to square the radius", PI * R * H),
        "base": Mis("found the area of the base only", PI * R ** 2),
        "lateral": Mis("found the area of the curved side, 2πrh, instead of the volume",
                       E(2) * PI * R * H),
        "add_dims": Mis("added the radius and the height instead of multiplying",
                        PI * (R + H)),
    }
    P = {"kind": "cylinder_volume_med1", "d": d, "h": h}
    rationale = (f"The radius is {d} ÷ 2 = {r}, so V = πr²h = π({r})²({h}) = "
                 f"{key.plain()}.")
    return _mcq("GEO.cylinder.volume", "cylinder volume", "medium", seed, text(d, h), key,
                pool, rng, rationale, P, wrongs, places=0)


# ----------------------------------------------------- measure.inverse_med1

# (ask, radius range, heights, stem(K, given)); the volume prints as Kπ. The
# radius frames are wide, shallow cylinders whose depth is a perfect square, so
# the slips that land below the key (reporting the depth, rooting too early)
# are there to be made; the height frames give the diameter, a step to undo.
CYL_INV_FRAMES = [
    ("r", (10, 20), [9, 16, 25],
     lambda K, g: f"A cylindrical water storage tank is {g} feet tall and holds {K}π cubic "
                  f"feet of water when it is full. What is the radius, in feet, of the base of "
                  f"the tank?"),
    ("r", (6, 15), [4],
     lambda K, g: f"A round above-ground swimming pool is shaped like a cylinder. When it is "
                  f"filled to a depth of {g} feet, it holds {K}π cubic feet of water. What is "
                  f"the radius, in feet, of the pool?"),
    ("r", (20, 40), [16],
     lambda K, g: f"A settling tank at a water treatment plant is a right circular cylinder "
                  f"{g} feet deep. The tank holds {K}π cubic feet of water. What is the radius, "
                  f"in feet, of the tank?"),
    ("hd", (3, 7), list(range(15, 36)),
     lambda K, g: f"A cylindrical glass vase with a base diameter of {g} centimeters holds "
                  f"{K}π cubic centimeters of water when it is full. What is the height, in "
                  f"centimeters, of the vase?"),
    ("hd", (3, 5), list(range(12, 31)),
     lambda K, g: f"A stone column is a right circular cylinder with a volume of {K}π cubic "
                  f"feet. The base of the column has a diameter of {g} feet. What is the "
                  f"height, in feet, of the column?"),
    ("hd", (8, 11), list(range(24, 41)),
     lambda K, g: f"A rain barrel is a cylinder with a base diameter of {g} inches. The barrel "
                  f"holds {K}π cubic inches of water. How tall, in inches, is the barrel?"),
]


def cylinder_inverse_med1(rng: random.Random, seed: int, *, frame=None, r=None, h=None,
                          wrongs=None) -> Item:
    """V = πr²h run backward: the radius from the volume and height (divide,
    then take a square root), or the height from the volume and the radius or
    diameter. Two steps either way."""
    frame = rng.randrange(len(CYL_INV_FRAMES)) if frame is None else frame
    ask, rr, hs, text = CYL_INV_FRAMES[frame]
    r = r or rng.randint(*rr)
    h = h or rng.choice(hs)
    K = r * r * h
    Kf = Fraction(K)
    if ask == "r":
        key = E(r)
        stem = text(f"{K:,}", h)
        pool = {
            "no_root": Mis("did not take the square root", E(r * r)),
            "diameter": Mis("gave the diameter of the base instead of the radius", E(2 * r)),
            "lateral": Mis("used the formula for the curved surface, 2πrh, instead of the "
                           "volume", E(Kf / (2 * h))),
            "given": Mis("gave the height, which was given", E(h)),
            "root_first": Mis("took the square root of the volume before dividing by the "
                              "height", E(Fraction(math.isqrt(K), h))
                              if math.isqrt(K) ** 2 == K else None),
        }
        rationale = f"πr²({h}) = {K:,}π, so r² = {K:,} ÷ {h} = {r * r} and r = {r}."
        given = {"h": h}
    else:
        key = E(h)
        g = 2 * r
        stem = text(f"{K:,}", g)
        pool = {
            "no_square": Mis("did not square the radius", E(Kf / r)),
            "by_diameter": Mis("divided the volume by the diameter instead of by the square "
                               "of the radius", E(Kf / (2 * r))),
            "given": Mis("gave the diameter, which was given", E(g)),
            "diameter": Mis("used the diameter as the radius", E(Kf / (4 * r * r))),
            "half_after": Mis("squared the diameter and then halved, instead of halving the "
                              "diameter first", E(Kf / (2 * r * r))),
        }
        rationale = (f"The radius is {g} ÷ 2 = {r}, so π({r})²h = {K:,}π and h = "
                     f"{K:,} ÷ {r * r} = {h}.")
        given = {"r": r}
    P = {"kind": "cylinder_inverse_med1", "ask": "r" if ask == "r" else "h", "K": K, **given}
    return _mcq("GEO.cylinder.volume.inverse", "cylinder volume", "medium", seed, stem, key,
                pool, rng, rationale, P, wrongs, places=2)


# ----------------------------------------------------- measure.inverse_med2

# (mode, range of the side (or of the length and width), stem)
CHAIN_FRAMES = [
    ("sq_p2a", (6, 40), None,
     lambda n, k: f"A farmer uses {n} meters of fencing to enclose a square pen, with no "
                  f"fencing left over. What is the area, in square meters, of the pen?"),
    ("sq_p2a", (4, 12), None,
     lambda n, k: f"The perimeter of a square photograph is {n} inches. What is the area, in "
                  f"square inches, of the photograph?"),
    ("sq_p2a", (8, 30), None,
     lambda n, k: f"A square quilt block has a perimeter of {n} centimeters. How many square "
                  f"centimeters of fabric make up the quilt block?"),
    ("sq_a2p", (5, 30), None,
     lambda n, k: f"A square courtyard has an area of {n} square feet. How many feet of "
                  f"edging are needed to go all the way around the courtyard?"),
    ("sq_a2p", (20, 60), None,
     lambda n, k: f"A square tablecloth has an area of {n} square inches. What is the "
                  f"perimeter, in inches, of the tablecloth?"),
    ("rect_a2p", (12, 40), (5, 20),
     lambda n, k: f"A rectangular garden has an area of {n} square feet and a length of {k} "
                  f"feet. How many feet of fencing are needed to enclose the garden?"),
    ("rect_a2p", (18, 36), (10, 24),
     lambda n, k: f"A rectangular poster covers an area of {n} square inches, and it is {k} "
                  f"inches long. What is the perimeter, in inches, of the poster?"),
]


def square_chain_med2(rng: random.Random, seed: int, *, frame=None, s=None, l=None, w=None,
                      fmt=None, wrongs=None) -> Item:
    """One measure gives a side, and the side gives another measure: a square's
    perimeter to its area or back, or a rectangle's area and length to its
    perimeter. Two steps."""
    frame = rng.randrange(len(CHAIN_FRAMES)) if frame is None else frame
    mode, r1, r2, text = CHAIN_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    if mode.startswith("sq"):
        s = s or rng.randint(*r1)
        S = E(s)
        if mode == "sq_p2a":
            P_ = 4 * s
            key = S ** 2
            stem = text(f"{P_:,}", None)
            pool = {
                "side": Mis("found the side length but not the area", S),
                "double_side": Mis("doubled the side instead of squaring it", E(2 * s)),
                "perimeter": Mis("gave the perimeter, which was given", E(P_)),
                "half_square": Mis("divided the perimeter by 2 instead of 4 before squaring",
                                   E((P_ // 2) ** 2)),
                "square_perimeter": Mis("squared the perimeter", E(P_ * P_)),
                "times_four": Mis("multiplied the perimeter by 4 instead of dividing",
                                  E(4 * P_)),
            }
            rationale = f"Each side is {P_:,} ÷ 4 = {s}, so the area is {s}² = {s * s:,}."
            P = {"kind": "square_chain_med2", "mode": mode, "given": P_}
        else:
            A = s * s
            key = E(4 * s)
            stem = text(f"{A:,}", None)
            pool = {
                "side": Mis("found the side length but not the perimeter", S),
                "two_sides": Mis("added only two sides", E(2 * s)),
                "three_sides": Mis("added only three sides", E(3 * s)),
                "area_over_four": Mis("divided the area by 4", E(Fraction(A, 4))),
                "area": Mis("gave the area, which was given", E(A)),
                "four_area": Mis("multiplied the area by 4", E(4 * A)),
            }
            rationale = f"Each side is √{A:,} = {s}, so the perimeter is 4 × {s} = {4 * s}."
            P = {"kind": "square_chain_med2", "mode": mode, "given": A}
    else:
        l = l or rng.randint(*r1)
        w = w or rng.randint(r2[0], min(r2[1], l - 1))
        if w >= l:
            raise ItemError("the length is the longer side")
        A = l * w
        key = E(2 * (l + w))
        stem = text(f"{A:,}", l)
        pool = {
            "width": Mis("found the width but not the perimeter", E(w)),
            "half": Mis("added the length and the width only", E(l + w)),
            "three_sides": Mis("left out one of the shorter sides", E(2 * l + w)),
            "area": Mis("gave the area, which was given", E(A)),
            "area_as_width": Mis("used the area in place of the width", E(2 * (l + A))),
            "square_length": Mis("treated the rectangle as a square on its length",
                                 E(4 * l)),
        }
        rationale = (f"The width is {A:,} ÷ {l} = {w}, so the perimeter is 2({l} + {w}) = "
                     f"{2 * (l + w)}.")
        P = {"kind": "square_chain_med2", "mode": mode, "given": A, "l": l}
    tmpl = "GEO.square.chain" if mode.startswith("sq") else "GEO.rectangle.chain"
    if fmt == "spr":
        return _spr(tmpl, "area and perimeter", "medium", seed, stem, key, pool, rationale, P)
    return _mcq(tmpl, "area and perimeter", "medium", seed, stem, key, pool, rng, rationale,
                P, wrongs, places=2)


# ------------------------------------------- context.container_percent_med1

# Each frame: unit, the word for the height, radius and height ranges, and the
# sentence. text(r, h, p, more, dim, other) with every number printed.
PCT_MED_FRAMES = [
    dict(unit="centimeters", hword="height", r=(3, 10), h=(8, 20),
         text=lambda r, h, p, more, dim, other: (
             f"A company is redesigning its cylindrical glass jar. The current jar has a "
             f"radius of {r} centimeters and a height of {h} centimeters. The new jar will "
             f"have the same {other}, but its {dim} will be {p}% {more} than the {dim} of the "
             f"current jar. What will be the volume, in cubic centimeters, of the new jar?")),
    dict(unit="feet", hword="length", r=(2, 3), h=(4, 5), pmax=25,
         text=lambda r, h, p, more, dim, other: (
             f"A farm makes round hay bales shaped like cylinders. Last year, each bale had a "
             f"radius of {r} feet and a length of {h} feet. This year, each bale has the same "
             f"{other} as last year, but its {dim} is {p}% {more}. What is the volume, in "
             f"cubic feet, of one of this year's bales?")),
    dict(unit="feet", hword="height", r=(2, 4), h=(10, 30),
         text=lambda r, h, p, more, dim, other: (
             f"An architect's first design for a cylindrical concrete column has a radius of "
             f"{r} feet and a height of {h} feet. In the final design, the {dim} of the column "
             f"is {p}% {more} than in the first design, and the {other} does not change. What "
             f"is the volume, in cubic feet, of the column in the final design?")),
    dict(unit="inches", hword="depth", r=(3, 6), h=(2, 4), pmax=50,
         text=lambda r, h, p, more, dim, other: (
             f"Pan A and pan B are cylindrical cake pans. Pan A has a radius of {r} inches and "
             f"a depth of {h} inches. Pan B has the same {other} as pan A, and the {dim} of "
             f"pan B is {p}% {more} than the {dim} of pan A. What is the volume, in cubic "
             f"inches, of pan B?")),
    dict(unit="centimeters", hword="height", r=(8, 20), h=(10, 30), pmax=50,
         text=lambda r, h, p, more, dim, other: (
             f"A chef has a cylindrical soup pot with a radius of {r} centimeters and a height "
             f"of {h} centimeters. She buys a second cylindrical pot whose {dim} is {p}% "
             f"{more} than that of the first pot and whose {other} is the same. What is the "
             f"volume, in cubic centimeters, of the second pot?")),
    dict(unit="inches", hword="height", r=(8, 12), h=(40, 60), pmax=25,
         text=lambda r, h, p, more, dim, other: (
             f"A plumber replaces a cylindrical water heater tank that has a radius of {r} "
             f"inches and a height of {h} inches. The new tank has the same {other} as the old "
             f"tank, but its {dim} is {p}% {more}. What is the volume, in cubic inches, of the "
             f"new tank?")),
]


def container_percent_med1(rng: random.Random, seed: int, *, frame=None, r=None, h=None,
                           pct=None, up=None, dim=None, wrongs=None) -> Item:
    """context.container_percent at the medium tier, as official item 2.4 asks it:
    one cylinder, one dimension changed by a percent, the new volume asked for.
    A percent on the radius is squared into the volume; one on the height is not."""
    frame = rng.randrange(len(PCT_MED_FRAMES)) if frame is None else frame
    F = PCT_MED_FRAMES[frame]
    up = rng.random() < 0.5 if up is None else up
    # pmax keeps the changed object a size it can really be (no 12-foot hay bale)
    pct = pct or rng.choice([v for v in ([10, 20, 25, 50, 100] if up else [10, 20, 25, 50])
                             if v <= F.get("pmax", 100)])
    dim = dim or rng.choices(["radius", "height"], weights=[3, 2])[0]
    f = Fraction(100 + pct, 100) if up else Fraction(100 - pct, 100)
    step = Fraction(pct, 100).denominator
    # the dimension that changes is a multiple of the percent's denominator, so
    # the new dimension, and p% of the old one, are both whole
    if dim == "radius":
        rs = [m for m in range(F["r"][0], F["r"][1] + 1) if m % step == 0]
        if not rs and r is None:
            raise ItemError("no realistic radius for this percent")
        r = r or rng.choice(rs)
        h = h or rng.randint(*F["h"])
    else:
        hs = [m for m in range(F["h"][0], F["h"][1] + 1) if m % step == 0]
        if not hs and h is None:
            raise ItemError("no realistic height for this percent")
        h = h or rng.choice(hs)
        r = r or rng.randint(*F["r"])
    R, H, fE = E(r), E(h), E(f)
    vA = PI * R ** 2 * H
    hw = F["hword"]
    dim_word = "radius" if dim == "radius" else hw
    other = hw if dim == "radius" else "radius"
    more = "greater" if up else "less"
    back = E(Fraction(100 - pct, 100) if up else Fraction(100 + pct, 100))
    if dim == "radius":
        rB = R * fE
        key = PI * rB ** 2 * H
        pool = {
            "vol_percent": Mis("applied the percent to the volume rather than to the radius",
                               vA * fE),
            "twice_volume": Mis(f"changed the volume by {pct}% as well as the radius",
                                vA * fE ** 3),
            "twice_radius": Mis(f"applied the {pct}% change to the radius twice",
                                PI * (R * fE * fE) ** 2 * H),
            "A_dims": Mis("used the original dimensions", vA),
            "pct_only": Mis(f"used {pct}% of the radius as the new radius",
                            PI * (R * E(Fraction(pct, 100))) ** 2 * H),
            "diameter": Mis("used the new diameter in place of the new radius",
                            PI * (E(2) * rB) ** 2 * H),
            "no_square": Mis("forgot to square the new radius", PI * rB * H),
            "wrong_way": Mis(f"made the radius {pct}% {'less' if up else 'greater'} instead of "
                             f"{more}", PI * (R * back) ** 2 * H if float(back) > 0 else None),
        }
        new = f"the new radius is {r} × {f} = {(R * fE).plain()}"
    else:
        hB = H * fE
        key = PI * R ** 2 * hB
        pool = {
            "squared": Mis("squared the factor, as if the radius had changed",
                           vA * fE ** 2),
            "cubed": Mis("cubed the factor, as if every dimension had changed",
                         vA * fE ** 3),
            "A_dims": Mis("used the original dimensions", vA),
            "pct_only": Mis(f"used {pct}% of the {hw} as the new {hw}",
                            PI * R ** 2 * H * E(Fraction(pct, 100))),
            "diameter": Mis("used the diameter in place of the radius",
                            PI * (E(2) * R) ** 2 * hB),
            "no_square": Mis("forgot to square the radius", PI * R * hB),
            "wrong_way": Mis(f"made the {hw} {pct}% {'less' if up else 'greater'} instead of "
                             f"{more}", PI * R ** 2 * H * back if float(back) > 0 else None),
        }
        new = f"the new {hw} is {h} × {f} = {(H * fE).plain()}"
    stem = F["text"](r, h, pct, more, dim_word, other)
    P = {"kind": "container_percent_med1", "r": r, "h": h, "pct": pct, "up": up, "dim": dim}
    rationale = f"Since {new}, the volume is {key.plain()}."
    return _mcq("GEO.context.container_percent", "cylinder volume", "medium", seed, stem,
                key, pool, rng, rationale, P, wrongs, places=0)


# ------------------------------------------------------ similar.area_alt1

# (direction, stem builder); see similar_area_alt1 for what each receives
AREA_ALT_FRAMES = [
    ("up", "square inches",
     lambda k, A: f"A photographer enlarges a rectangular photo so that each side of the "
                  f"enlargement is {k} times as long as the corresponding side of the "
                  f"original. The original photo has an area of {A} square inches. What is the "
                  f"area, in square inches, of the enlargement?"),
    ("up", "square feet",
     lambda k, A: f"Two triangular garden beds are similar. Each side of the larger bed is {k} "
                  f"times as long as the corresponding side of the smaller bed, and the "
                  f"smaller bed has an area of {A} square feet. What is the area, in square "
                  f"feet, of the larger bed?"),
    ("down", "square meters",
     lambda m, A: f"An architect makes a scale model of a rectangular plaza. Each side of the "
                  f"model is 1/{m} the length of the corresponding side of the plaza. The plaza "
                  f"has an area of {A} square meters. What is the area, in square meters, of "
                  f"the model?"),
    ("down", "square feet",
     lambda m, A: f"On a floor plan, every length is 1/{m} of the corresponding length in the "
                  f"actual house, and the shapes on the plan are similar to the actual rooms. "
                  f"The living room floor has an actual area of {A} square feet. What is the "
                  f"area, in square feet, of the living room floor on the plan?"),
    ("ratio", None,
     lambda k, A: f"A quilt pattern uses two square patches. The side length of the large "
                  f"patch is {k} times the side length of the small patch. The area of the "
                  f"large patch is how many times the area of the small patch?"),
    ("ratio", None,
     lambda k, A: f"A tile company sells square tiles in two sizes. Each side of a large tile "
                  f"is {k} times as long as each side of a small tile. How many small tiles "
                  f"cover the same area as one large tile?"),
    ("side", "feet",
     lambda big, small, L: f"Two rectangular rugs are similar. The larger rug has an area of "
                           f"{big} square feet, and the smaller rug has an area of {small} "
                           f"square feet. The longer side of the larger rug is {L} feet. What is "
                           f"the length, in feet, of the longer side of the smaller rug?"),
    ("side", "inches",
     lambda big, small, L: f"A television screen and a tablet screen are similar rectangles. "
                           f"The television screen has an area of {big} square inches, and the "
                           f"tablet screen has an area of {small} square inches. The television "
                           f"screen is {L} inches wide. How wide, in inches, is the tablet "
                           f"screen?"),
]


def similar_area_alt1(rng: random.Random, seed: int, *, frame=None, k=None, area=None,
                      side=None, wrongs=None) -> Item:
    """similar.area in new situations: areas of similar figures scale by the
    square of the length ratio, forward, backward from an area ratio, or as a
    bare 'how many times'."""
    frame = rng.randrange(len(AREA_ALT_FRAMES)) if frame is None else frame
    mode, unit, text = AREA_ALT_FRAMES[frame]
    if mode == "up":
        k = Fraction(k or rng.choice([2, 3, 4, 5]))
        A = E(area or rng.randint(6, 80))
        key = A * E(k ** 2)
        stem = text(k, A.plain())
        pool = _wrong_powers(A, k, 2)
        pool["plus_ratio"] = Mis("added the scale factor to the area instead of multiplying "
                                 "by its square", A + E(k))
        pool["plus_area"] = Mis("added the original area to the scaled area",
                                A + A * E(k ** 2))
        rationale = f"Areas scale by the square of the ratio: {A.plain()} × {k}² = {key.plain()}."
        P = {"kind": "similar_area_alt1", "mode": "area_from_ratio", "base": float(A),
             "k": float(k)}
    elif mode == "down":
        m = k or rng.choice([10, 20, 25, 50])
        k = Fraction(1, m)
        # the model's area comes out whole or to one decimal place
        step = m * m // math.gcd(m * m, 10)
        A = E(area or step * rng.randint(4, 40))
        if unit == "square feet" and not 100 <= float(A) <= 600:
            raise ItemError("keep the living room a realistic size")
        key = A * E(k ** 2)
        stem = text(m, A.plain())
        pool = _wrong_powers(A, k, 2)
        pool["down"] = Mis(f"scaled in the wrong direction, multiplying by {m * m:,} instead "
                           f"of dividing", A / E(k ** 2))
        pool["plus_area"] = Mis("added the actual area to the scaled area",
                                A + A * E(k ** 2))
        rationale = (f"Lengths are multiplied by 1/{m}, so areas are multiplied by "
                     f"(1/{m})² = 1/{m * m}: {A.plain()} ÷ {m * m:,} = {num_text(key)}.")
        P = {"kind": "similar_area_alt1", "mode": "area_from_ratio", "base": float(A),
             "k": float(k)}
    elif mode == "ratio":
        k = Fraction(k or rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]))
        key = E(k ** 2)
        stem = text(k, None)
        pool = {
            "linear": Mis("gave the length ratio instead of the area ratio", E(k)),
            "double": Mis("doubled the length ratio instead of squaring it", E(2 * k)),
            "half": Mis("took the square root of the length ratio instead of squaring it"
                        if k == 4 else "divided the length ratio by 2 instead of squaring it",
                        E(k / 2)),
            "cube": Mis("cubed the ratio as if it were a volume", E(k ** 3)),
            "four_k": Mis("multiplied the length ratio by 4, the number of sides",
                          E(4 * k)),
        }
        rationale = f"Area ratio is the square of the length ratio: {k}² = {key.plain()}."
        P = {"kind": "similar_area_alt1", "mode": "ratio_from_sides", "k": float(k)}
    else:
        k = Fraction(k or rng.choice([2, 3, 4, 5]))
        # a rug's longer side runs 3 to 15 feet; a tablet is 6 to 12 inches wide
        # and a television at most 80
        lo, hi, top = (3, 7, 15) if unit == "feet" else (6, 12, 80)
        small = side or rng.randint(lo, hi)
        a_small = small * small * rng.choice([Fraction(1, 2), Fraction(2, 3), Fraction(3, 4),
                                              Fraction(4, 5)])
        if a_small.denominator != 1:
            raise ItemError("keep the printed areas whole")
        if side is None and small * k > top:
            raise ItemError("the larger figure would be unrealistically big")
        a_big = a_small * k * k
        L = small * k
        key = E(small)
        stem = text(f"{int(a_big):,}", f"{int(a_small):,}", f"{int(L):,}")
        pool = {
            "area_ratio_as_length": Mis("used the area ratio as the length ratio",
                                        E(Fraction(L) / (k * k))),
            "ratio_itself": Mis("gave the area ratio itself", E(k * k)),
            "unchanged": Mis("left the length unchanged", E(L)),
            "multiplied": Mis("multiplied by the length ratio instead of dividing",
                              E(L * k)),
            "length_ratio": Mis("gave the length ratio itself", E(k)),
            "half": Mis("halved the length instead of dividing by the length ratio",
                        E(Fraction(L, 2))),
        }
        rationale = (f"The area ratio is {int(a_big):,}/{int(a_small):,} = {k * k}, so the "
                     f"length ratio is {k}, and {int(L)} ÷ {k} = {small}.")
        P = {"kind": "similar_area_alt1", "mode": "side_from_areas", "big_side": float(L),
             "k": float(k)}
    return _mcq("GEO.similar.area", "similar figures", "medium", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=2)


# --------------------------------------------------------- context.open_box_alt1

OPEN_ALT_FRAMES = [
    ("box", (8, 25), (4, 12), (1, 3),
     lambda d: f"The bottom and the four walls of a swimming pool shaped like a right "
               f"rectangular prism are covered with tile. The pool is {d['l']} meters long, "
               f"{d['w']} meters wide, and {d['h']} meter{'' if d['h'] == 1 else 's'} deep. How "
               f"many square meters of tile "
               f"cover the pool?"),
    ("box", (9, 15), (7, 10), (2, 3),
     lambda d: f"A rectangular baking pan with no lid is {d['l']} inches long, {d['w']} inches "
               f"wide, and {d['h']} inches deep. A nonstick coating covers the inside bottom "
               f"and the four inside walls of the pan. What is the area, in square inches, of "
               f"the coated surface?"),
    ("box", (20, 40), (12, 24), (10, 24),
     lambda d: f"A carpenter builds an open-top crate shaped like a right rectangular prism. "
               f"The crate is {d['l']} inches long, {d['w']} inches wide, and {d['h']} inches "
               f"tall. How many square inches of plywood are needed for the bottom and the "
               f"four sides of the crate?"),
    ("box", (30, 60), (25, 45), (8, 20),
     lambda d: f"A dresser drawer is a right rectangular prism with no top. It has a length "
               f"of {d['l']} centimeters, a width of {d['w']} centimeters, and a height of "
               f"{d['h']} centimeters. What is the total area, in square centimeters, of the "
               f"bottom and the four sides of the drawer?"),
    ("cube", (8, 24), None, None,
     lambda d: f"A display case for a trophy is a cube with edges that are {d['e']} inches "
               f"long. Every face of the case is glass except the bottom, which is left open. "
               f"How many square inches of glass are used to make the case?"),
    ("cube", (10, 40), None, None,
     lambda d: f"For a science project, a student makes an open-top box in the shape of a "
               f"cube from cardboard. Each edge of the box is {d['e']} centimeters long. What "
               f"is the area, in square centimeters, of the cardboard used to make the box?"),
]


def open_box_alt1(rng: random.Random, seed: int, *, frame=None, dims=None, fmt=None,
                  wrongs=None) -> Item:
    """context.open_box in new situations: a box missing one face has five
    faces, not six."""
    frame = rng.randrange(len(OPEN_ALT_FRAMES)) if frame is None else frame
    shape, rl, rw, rh, text = OPEN_ALT_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.4)
    if dims:
        d = dict(dims)
    elif shape == "cube":
        d = {"e": rng.randint(*rl)}
    else:
        l = rng.randint(*rl)
        d = {"l": l, "w": rng.randint(rw[0], min(rw[1], l - 1)), "h": rng.randint(*rh)}
    if shape == "cube":
        l = w = h = d["e"]
    else:
        l, w, h = d["l"], d["w"], d["h"]
    key = E(l * w + 2 * l * h + 2 * w * h)
    stem = text(d)
    pool = {
        "six_faces": Mis("included the missing face, counting all six faces",
                         E(2 * (l * w + l * h + w * h))),
        "four_faces": Mis("left out a second face as well as the missing one",
                          E(2 * l * h + 2 * w * h)),
        "volume": Mis("found the volume instead of the surface area", E(l * w * h)),
        "one_each": Mis("counted each kind of face once", E(l * w + l * h + w * h)),
        "one_face": Mis("found the area of one face only", E(l * w)),
        "four_long": Mis("used the longer side for all four side faces",
                         E(l * w + 4 * l * h)),
        "four_short": Mis("used the shorter side for all four side faces",
                          E(l * w + 4 * w * h)),
        "net_rect": Mis("found the area of the whole rectangle the flattened box fits in, "
                        "corners included", E((l + 2 * h) * (w + 2 * h))),
    }
    P = {"kind": "open_box_alt1", "l": l, "w": w, "h": h}
    if shape == "cube":
        rationale = (f"Five square faces remain, each {l} × {l} = {l * l:,}, so the area is "
                     f"5 × {l * l:,} = {key.plain()}.")
    else:
        rationale = (f"The bottom is {l} × {w} = {l * w:,} and the four sides are "
                     f"2({l} × {h}) + 2({w} × {h}) = {2 * l * h + 2 * w * h:,}, so the area is "
                     f"{key.plain()}.")
    if fmt == "spr":
        return _spr("GEO.context.open_box", "surface area in context", "medium", seed, stem,
                    key, pool, rationale, P)
    return _mcq("GEO.context.open_box", "surface area in context", "medium", seed, stem, key,
                pool, rng, rationale, P, wrongs, places=0)


# ------------------------------------------------------ context.tri_prism_volume

# Pythagorean triples (half-base or leg a, height b, slanted side c).
TRIPLES = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17),
           (6, 8, 10), (8, 6, 10), (7, 24, 25), (24, 7, 25)]

# (end shape, allowed triples, scales, length range, stem(B, H, c, L))
# "iso": each end is isosceles with base B = 2a, height H = b and two sides c.
# "right": each end is a right triangle with legs B = a, H = b and hypotenuse c.
TRI_FRAMES = [
    ("iso", [(3, 4, 5), (4, 3, 5)], [1], (6, 12),
     lambda B, H, c, L: f"A camping tent is shaped like a triangular prism. Each triangular "
                        f"end of the tent has a base of {B} feet, a height of {H} feet, and two "
                        f"slanted sides that are each {c} feet long. The tent is {L} feet long. "
                        f"What is the volume, in cubic feet, of the space inside the tent?"),
    ("iso", [(12, 5, 13), (24, 10, 26), (8, 6, 10), (12, 9, 15), (15, 8, 17)], [1], (30, 50),
     lambda B, H, c, L: f"The attic of a house has the shape of a triangular prism. Each "
                        f"triangular end of the attic has a base of {B} feet and a height of "
                        f"{H} feet, and each sloping side of the roof is {c} feet long. The "
                        f"attic is {L} feet long. What is the volume, in cubic feet, of the "
                        f"attic?"),
    ("right", [(12, 5, 13), (24, 7, 25), (15, 8, 17), (4, 3, 5)], [1, 2], (18, 36),
     lambda B, H, c, L: f"A wooden ramp is shaped like a triangular prism. Each triangular side "
                        f"of the ramp is a right triangle with legs of {B} inches and {H} "
                        f"inches and a hypotenuse of {c} inches. The ramp is {L} inches wide. "
                        f"What is the volume, in cubic inches, of the ramp?"),
    ("right", [(12, 5, 13), (8, 6, 10), (4, 3, 5)], [1], (3, 6),
     lambda B, H, c, L: f"A rubber doorstop is a triangular prism. Its two triangular faces are "
                        f"right triangles with legs that are {B} centimeters and {H} "
                        f"centimeters long and a hypotenuse that is {c} centimeters long. The "
                        f"doorstop is {L} centimeters wide. What is the volume, in cubic "
                        f"centimeters, of the doorstop?"),
    ("iso", [(6, 8, 10), (8, 6, 10), (12, 5, 13)], [1], (48, 96),
     lambda B, H, c, L: f"A water trough is a triangular prism with each triangular end "
                        f"pointing down. Each end is {B} inches wide across the top and {H} "
                        f"inches deep, and its two slanted sides are each {c} inches long. The "
                        f"trough is {L} inches long. How many cubic inches of water does the "
                        f"trough hold when it is full?"),
    ("iso", [(3, 4, 5), (4, 3, 5), (5, 12, 13)], [1, 2], (10, 25),
     lambda B, H, c, L: f"A candy box is a triangular prism. Each triangular end of the box has "
                        f"a base of {B} centimeters, a height of {H} centimeters, and two equal "
                        f"sides of {c} centimeters. The box is {L} centimeters long. What is "
                        f"the volume, in cubic centimeters, of the box?"),
]


def tri_prism_volume(rng: random.Random, seed: int, *, frame=None, triple=None, m=None,
                     L=None, fmt=None, wrongs=None) -> Item:
    """A triangular prism described in words: the triangle's area (one half
    base times height, choosing the height and not the slanted side), then
    times the length. Modelled on official item 2.6 (V = Bh)."""
    frame = rng.randrange(len(TRI_FRAMES)) if frame is None else frame
    shape, triples, scales, (llo, lhi), text = TRI_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    a, b, c = triple or rng.choice(triples)
    m = m or rng.choice(scales)
    a, b, c = a * m, b * m, c * m
    L = L or rng.randint(llo, lhi)
    B = 2 * a if shape == "iso" else a
    H = b
    key = E(Fraction(B * H * L, 2))
    pool = {
        "no_half": Mis("forgot the one half in the area of the triangle", E(B * H * L)),
        "slant": Mis("used the slanted side as the height of the triangle",
                     E(Fraction(B * c * L, 2))),
        "base_only": Mis("found the area of one triangular end only", E(Fraction(B * H, 2))),
        "quarter": Mis("multiplied by one fourth instead of one half",
                       E(Fraction(B * H * L, 4))),
        "add": Mis("added the dimensions instead of multiplying", E(B + H + L)),
    }
    if shape == "right":
        pool["slant_other"] = Mis("used the hypotenuse in place of the other leg",
                                  E(Fraction(H * c * L, 2)))
    else:
        pool["slant_box"] = Mis("used the slanted side as the height and forgot the one "
                                "half", E(B * c * L))
    stem = text(B, H, c, L)
    P = {"kind": "tri_prism_volume", "B": B, "H": H, "c": c, "L": L, "shape": shape}
    rationale = (f"Each triangular end has area ½({B})({H}) = {Fraction(B * H, 2)}, so the "
                 f"volume is {Fraction(B * H, 2)} × {L} = {key.plain()}.")
    if fmt == "spr":
        return _spr("GEO.prism.triangular", "prism volume", "medium", seed, stem, key, pool,
                    rationale, P)
    return _mcq("GEO.prism.triangular", "prism volume", "medium", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=0)


# ------------------------------------------------------------ circle.convert_med1

# (given, radius range, stem(value))
CIRCLE_MED_FRAMES = [
    ("diameter", (4, 9),
     lambda v: f"A round pizza has a diameter of {v} inches. What is the area, in square "
               f"inches, of the top of the pizza?"),
    ("diameter", (2, 7),
     lambda v: f"A circular rug has a diameter of {v} feet. How many square feet of floor "
               f"does the rug cover?"),
    ("diameter", (4, 8),
     lambda v: f"The jumping surface of a round trampoline is a circle with a diameter of {v} "
               f"feet. What is the area, in square feet, of the jumping surface?"),
    ("circumference", (3, 25),
     lambda v: f"A fence that goes exactly once around a circular garden is {v} meters long. "
               f"What is the area, in square meters, of the garden?"),
    ("circumference", (8, 25),
     lambda v: f"The edge of a round wall clock is a circle with a circumference of {v} "
               f"centimeters. What is the area, in square centimeters, of the face of the "
               f"clock?"),
    ("diameter", (4, 20),
     lambda v: f"A circular pond has a diameter of {v} meters. What is the area, in square "
               f"meters, of the surface of the pond?"),
    ("diameter", (24, 45),
     lambda v: f"A circular tablecloth has a diameter of {v} inches. What is the area, in "
               f"square inches, of the tablecloth?"),
    ("circumference", (10, 40),
     lambda v: f"A track for a toy train is laid in a circle. One lap around the track is "
               f"{v} inches. What is the area, in square inches, of the region inside the "
               f"track?"),
]


def circle_area_med1(rng: random.Random, seed: int, *, frame=None, r=None,
                     wrongs=None) -> Item:
    """A circle's area from its diameter or its circumference: find the radius
    first, then A = πr². Two steps."""
    frame = rng.randrange(len(CIRCLE_MED_FRAMES)) if frame is None else frame
    given, rr, text = CIRCLE_MED_FRAMES[frame]
    r = r or rng.randint(*rr)
    R = E(r)
    key = PI * R ** 2
    if given == "diameter":
        shown = E(2 * r)
        pool = {
            "circumference": Mis("found the circumference instead of the area", E(2) * PI * R),
            "no_square": Mis("forgot to square the radius", PI * R),
            "no_pi": Mis("squared the radius and left out π", R ** 2),
            "diameter_as_radius": Mis("used the diameter as the radius", PI * E(4 * r * r)),
            "half_after": Mis("squared the diameter and then halved, instead of halving the "
                              "diameter first", PI * E(2 * r * r)),
            "square_no_pi": Mis("squared the diameter and left out π", E(4 * r * r)),
        }
        rationale = f"The radius is {2 * r} ÷ 2 = {r}, so the area is π({r})² = {key.plain()}."
    else:
        shown = E(2) * PI * R
        pool = {
            "half_circ": Mis("halved the circumference and stopped", PI * R),
            "diameter": Mis("found the diameter instead of the area", E(2 * r)),
            "radius": Mis("found the radius instead of the area", R),
            "diameter_as_radius": Mis("used the diameter as the radius", PI * E(4 * r * r)),
            "circ_times_r": Mis("multiplied the circumference by the radius",
                                PI * E(2 * r * r)),
            "circumference": Mis("gave the circumference, which was given", shown),
        }
        rationale = (f"2πr = {shown.plain()}, so r = {r} and the area is π({r})² = "
                     f"{key.plain()}.")
    stem = text(shown.plain())
    P = {"kind": "circle_area_med1", "r": r, "given": given}
    return _mcq("GEO.circle.area", "circle measures", "medium", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=0)


# ------------------------------------------------------------ similar.linear_med1

# stem(a1, x, b1): figure 1 has a marked side a1 and another side x; figure 2's
# side corresponding to a1 is b1. The question asks for figure 2's side that
# corresponds to x. "up" frames make figure 2 the larger.
LIN_MED_FRAMES = [
    ("up", lambda a1, x, b1: (
        f"A photographer enlarges a rectangular photo that is {a1} inches wide and {x} inches "
        f"tall. The enlarged photo is similar to the original and is {b1} inches wide. What is "
        f"the height, in inches, of the enlarged photo?")),
    ("up", lambda a1, x, b1: (
        f"Two triangular sails are similar. The bottom edge of the small sail is {a1} feet "
        f"long, and its longest edge is {x} feet long. The bottom edge of the large sail is "
        f"{b1} feet long. How long, in feet, is the longest edge of the large sail?")),
    ("down", lambda a1, x, b1: (
        f"A flag and a smaller copy of the flag are similar rectangles. The flag is {a1} "
        f"inches tall and {x} inches long. The copy is {b1} inches tall. What is the length, "
        f"in inches, of the copy?")),
    ("either", lambda a1, x, b1: (
        f"Triangle PQR is similar to triangle STU, where P, Q, and R correspond to S, T, and "
        f"U, respectively. If PQ = {a1}, QR = {x}, and ST = {b1}, what is the length of TU?")),
    ("up", lambda a1, x, b1: (
        f"A garden designer plans two similar triangular flower beds. One side of the first "
        f"bed is {a1} meters long, and the corresponding side of the second bed is {b1} "
        f"meters long. Another side of the first bed is {x} meters long. What is the length, "
        f"in meters, of the corresponding side of the second bed?")),
    ("down", lambda a1, x, b1: (
        f"A painting and a smaller print of it are similar rectangles. The painting is {a1} "
        f"inches wide and {x} inches tall, and the print is {b1} inches wide. What is the "
        f"height, in inches, of the print?")),
]


def similar_linear_med1(rng: random.Random, seed: int, *, frame=None, p=None, q=None,
                        m=None, n=None, fmt=None, wrongs=None) -> Item:
    """Similar figures whose length ratio p/q is not a whole number: find the
    ratio from one pair of corresponding sides, then scale another side.
    Official items 2.18 (ratio 12/5) and 2.12 (a ratio read off a table)."""
    frame = rng.randrange(len(LIN_MED_FRAMES)) if frame is None else frame
    way, text = LIN_MED_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    if p is None:
        q = rng.choice([2, 3, 4, 5])
        p = rng.choice([v for v in range(q + 1, 3 * q + 1) if Fraction(v, q).denominator == q])
        up = way == "up" or (way == "either" and rng.random() < 0.5)
        if not up:
            p, q = q, p
    k = Fraction(p, q)
    m = m or rng.randint(1, 4)
    n = n or rng.randint(1, 6)
    a1, b1 = q * m, p * m                   # the marked pair, in ratio p : q
    x = q * n                               # figure 1's other side
    if x == a1:
        raise ItemError("the two sides of figure 1 must differ")
    if frame == 1 and not a1 < x <= 3 * a1:
        raise ItemError("the longest edge of a sail is longer than its bottom edge")
    if frame == 2 and not a1 < x <= 2 * a1:
        raise ItemError("a flag is longer than it is tall, but not more than twice")
    if frame in (0, 5) and not a1 <= 2 * x <= 4 * a1:
        raise ItemError("a photo or painting is at most twice as tall as wide, or as wide "
                        "as tall")
    if frame == 5 and a1 < 8:
        raise ItemError("keep the painting larger than a postcard")
    key = E(p * n)
    X = Fraction(x)
    pool = {
        "unchanged": Mis("gave the corresponding side unchanged", E(x)),
        "down": Mis("used the ratio upside down", E(X / k)),
        "diff": Mis("added the difference of the marked sides instead of scaling",
                    E(x + b1 - a1)),
        "square": Mis("scaled by the square of the ratio", E(X * k * k)),
        "marked": Mis("gave the marked side of the second figure", E(b1)),
        "crossed": Mis("set up the proportion with the sides crossed",
                       E(Fraction(a1 * b1, x))),
    }
    stem = text(a1, x, b1)
    P = {"kind": "similar_linear_med1", "a1": a1, "b1": b1, "x": x}
    shown = f"{b1}/{a1}" if (b1, a1) == (k.numerator, k.denominator) else f"{b1}/{a1} = {k}"
    rationale = (f"The ratio of corresponding sides is {shown}, so the side is "
                 f"{x} × {k} = {key.plain()}.")
    if fmt == "spr":
        return _spr("GEO.similar.linear", "similar figures", "medium", seed, stem, key, pool,
                    rationale, P)
    return _mcq("GEO.similar.linear", "similar figures", "medium", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=1)


# ------------------------------------------------------ measure.forward_easy4

# (relation, width range, difference or multiple range, stem(w, d))
REL_FRAMES = [
    ("plus", (6, 20), (3, 15),
     lambda w, d: f"The width of a rectangular garden is {w} feet. The length of the garden is "
                  f"{d} feet longer than the width. What is the area, in square feet, of the "
                  f"garden?"),
    ("times", (8, 15), (2, 3),
     lambda w, d: f"A rectangular swimming pool is {w} meters wide, and its length is {d} "
                  f"times its width. What is the area, in square meters, of the surface of the "
                  f"pool?"),
    ("plus", (3, 8), (1, 4),
     lambda w, d: f"A rectangular rug is {w} feet wide. Its length is {d} "
                  f"{'foot' if d == 1 else 'feet'} more than its "
                  f"width. How many square feet of floor does the rug cover?"),
    ("plus", (12, 24), (4, 12),
     lambda w, d: f"A rectangular poster is {w} inches wide and {d} inches longer than it is "
                  f"wide. What is the area, in square inches, of the poster?"),
    ("times", (20, 60), (2, 4),
     lambda w, d: f"The length of a rectangular parking lot is {d} times its width. If the "
                  f"width is {w} meters, what is the area, in square meters, of the parking "
                  f"lot?"),
    ("plus", (10, 30), (5, 20),
     lambda w, d: f"A rectangular classroom floor is {w} feet wide. The floor is {d} feet "
                  f"longer than it is wide. What is the area, in square feet, of the floor?"),
]


def relational_rect_easy4(rng: random.Random, seed: int, *, frame=None, w=None, d=None,
                          fmt=None, wrongs=None) -> Item:
    """A rectangle whose length is stated in terms of its width: find the
    length, then the area. Official item 1.14 (easy)."""
    frame = rng.randrange(len(REL_FRAMES)) if frame is None else frame
    rel, wr, dr, text = REL_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    w = w or rng.randint(*wr)
    d = d or rng.randint(*dr)
    l = w + d if rel == "plus" else w * d
    key = E(l * w)
    pool = {
        "given_width": Mis("gave the width, which was given", E(w)),
        "double_width": Mis("doubled the width", E(2 * w)),
        "add": Mis("added the length and the width instead of multiplying", E(l + w)),
        "perimeter": Mis("found the perimeter instead of the area", E(2 * (l + w))),
        "given_as_length": Mis(f"used {d} as the length", E(w * d)) if rel == "plus" else None,
        "square_width": Mis("squared the width", E(w * w)),
        "square_length": Mis("squared the length instead of multiplying it by the width",
                             E(l * l)),
        "double": Mis("multiplied the length and the width by 2, mixing up the area and "
                      "perimeter formulas", E(2 * l * w)),
        "square_sum": Mis("squared the sum of the dimensions", E((l + w) ** 2)),
    }
    stem = text(w, d)
    P = {"kind": "relational_rect_easy4", "w": w, "d": d, "rel": rel}
    how = f"{w} + {d}" if rel == "plus" else f"{d} × {w}"
    rationale = f"The length is {how} = {l}, so the area is {l} × {w} = {key.plain()}."
    if fmt == "spr":
        return _spr("GEO.rectangle.area", "rectangle area", "easy", seed, stem, key, pool,
                    rationale, P)
    return _mcq("GEO.rectangle.area", "rectangle area", "easy", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=0)


# ------------------------------------------------------ similar.linear_easy1

# (presentation, stem); "relation" frames get (k, P), "pair" frames (s1, s2, P)
LIN_EASY_FRAMES = [
    ("relation", lambda k, P: (
        f"A rectangular photo is enlarged so that each side of the enlargement is {k} times "
        f"as long as the corresponding side of the original. The perimeter of the original "
        f"photo is {P} inches. What is the perimeter, in inches, of the enlargement?")),
    ("relation", lambda k, P: (
        f"A company's logo is a triangle. On a large sign, each side of the logo is {k} times "
        f"as long as the corresponding side of the logo on a business card, and the two "
        f"triangles are similar. The logo on the card has a perimeter of {P} centimeters. "
        f"What is the perimeter, in centimeters, of the logo on the sign?")),
    ("pair", lambda s1, s2, P: (
        f"Two triangular gardens are similar. One side of the small garden is {s1} meters "
        f"long, and the corresponding side of the large garden is {s2} meters long. The "
        f"perimeter of the small garden is {P} meters. What is the perimeter, in meters, of "
        f"the large garden?")),
    ("pair", lambda s1, s2, P: (
        f"A model of a sailboat is built so that its triangular sail is similar to the sail of "
        f"the real boat. The bottom edge of the model's sail is {s1} inches long, and the "
        f"bottom edge of the real sail is {s2} inches long. If the perimeter of the model's "
        f"sail is {P} inches, what is the perimeter, in inches, of the real sail?")),
    ("relation", lambda k, P: (
        f"Quadrilaterals ABCD and EFGH are similar, and each side of EFGH is {k} times as long "
        f"as the corresponding side of ABCD. The perimeter of ABCD is {P} units. What is the "
        f"perimeter, in units, of EFGH?")),
    ("pair", lambda s1, s2, P: (
        f"A small picture frame and a large picture frame are similar rectangles. The small "
        f"frame is {s1} inches wide, and the large frame is {s2} inches wide. The small frame "
        f"has a perimeter of {P} inches. What is the perimeter, in inches, of the large "
        f"frame?")),
]


def similar_linear_easy1(rng: random.Random, seed: int, *, frame=None, k=None, s1=None,
                         per=None, fmt=None, wrongs=None) -> Item:
    """Similar figures with a whole-number length ratio: perimeters scale by
    the ratio. The ratio is stated, or read off one pair of sides."""
    frame = rng.randrange(len(LIN_EASY_FRAMES)) if frame is None else frame
    pres, text = LIN_EASY_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    k = k or rng.randint(2, 6)
    s1 = s1 or rng.randint(3, 15)
    per = per or rng.randint(3 * s1, 4 * s1)          # a perimeter its side can belong to
    Pb = E(per)
    key = Pb * E(k)
    pool = _wrong_powers(Pb, Fraction(k), 1)
    pool["plus_ratio"] = Mis("added the scale factor instead of multiplying by it",
                             Pb + E(k))
    pool["plus_scaled"] = Mis("added the original perimeter to the scaled one",
                              Pb + Pb * E(k))
    if pres == "pair":
        s2 = s1 * k
        stem = text(s1, s2, per)
        pool["diff"] = Mis("added the difference of the two sides to the perimeter",
                           Pb + E(s2 - s1))
        pool["side_as_k"] = Mis("used the given side length as the scale factor",
                                Pb * E(s1))
        rationale = (f"The sides give a ratio of {s2}/{s1} = {k}, so the perimeter is "
                     f"{per} × {k} = {key.plain()}.")
    else:
        stem = text(k, per)
        rationale = (f"Every side is multiplied by {k}, so the perimeter is too: "
                     f"{per} × {k} = {key.plain()}.")
    P = {"kind": "similar_linear_easy1", "scaled": per, "k": k}
    if fmt == "spr":
        return _spr("GEO.similar.linear", "similar figures", "easy", seed, stem, key, pool,
                    rationale, P)
    return _mcq("GEO.similar.linear", "similar figures", "easy", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=1)


# ------------------------------------------------------ similar.linear_easy2

# (row labels, unit, side range, stem(side)); the table gives the two perimeters
LIN_TABLE_FRAMES = [
    (("Sail A", "Sail B"), "feet", (4, 20),
     lambda s: f"The table gives the perimeters of two similar triangular sails, A and B. One "
               f"side of sail A is {s} feet long. How long, in feet, is the corresponding side "
               f"of sail B?"),
    (("Bed A", "Bed B"), "meters", (2, 12),
     lambda s: f"Two rectangular garden beds, A and B, are similar, and their perimeters are "
               f"shown in the table. Bed A is {s} meters wide. How wide, in meters, is bed B?"),
    (("Small kite", "Large kite"), "inches", (10, 30),
     lambda s: f"A small kite and a large kite have the same shape, so their outlines are "
               f"similar. The table shows the perimeter of each kite. One edge of the small "
               f"kite is {s} inches long. How long, in inches, is the corresponding edge of the "
               f"large kite?"),
    (("Frame A", "Frame B"), "centimeters", (10, 40),
     lambda s: f"Picture frames A and B are similar rectangles with the perimeters shown in "
               f"the table. The length of frame A is {s} centimeters. What is the length, in "
               f"centimeters, of frame B?"),
    (("Lot A", "Lot B"), "meters", (20, 60),
     lambda s: f"The table gives the perimeters of two similar triangular parking lots. One "
               f"side of lot A is {s} meters long. What is the length, in meters, of the "
               f"corresponding side of lot B?"),
]


def similar_linear_easy2(rng: random.Random, seed: int, *, frame=None, k=None, s=None,
                         p1=None, fmt=None, wrongs=None) -> Item:
    """Similar figures whose perimeters are given in a table: the perimeter
    ratio is the length ratio, so a side scales by it. Official item 1.16."""
    frame = rng.randrange(len(LIN_TABLE_FRAMES)) if frame is None else frame
    (n1, n2), unit, srange, text = LIN_TABLE_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    k = k or rng.randint(2, 6)
    s = s or rng.randint(*srange)
    p1 = p1 or rng.randint(2 * s + 1, 4 * s)
    p2 = p1 * k
    S = E(s)
    key = S * E(k)
    pool = _wrong_powers(S, Fraction(k), 1)
    pool["plus_ratio"] = Mis("added the ratio of the perimeters instead of multiplying by it",
                             S + E(k))
    pool["perimeter_diff"] = Mis("added the difference of the perimeters to the given side",
                                 S + E(p2 - p1))
    pool["ratio_itself"] = Mis("gave the ratio of the perimeters", E(k))
    table = [["", f"Perimeter ({unit})"], [n1, f"{p1:,}"], [n2, f"{p2:,}"]]
    stem = text(s)
    P = {"kind": "similar_linear_easy2", "scaled": s, "k": k, "p1": p1, "p2": p2}
    rationale = (f"The perimeters give a ratio of {p2:,}/{p1:,} = {k}, so the side is "
                 f"{s} × {k} = {key.plain()}.")
    if fmt == "spr":
        return _spr("GEO.similar.linear", "similar figures", "easy", seed, stem, key, pool,
                    rationale, P, table=table)
    return _mcq("GEO.similar.linear", "similar figures", "easy", seed, stem, key, pool, rng,
                rationale, P, wrongs, places=0, table=table)


# ------------------------------------------------------ measure.inverse_easy2

# (unknown, l range, w range, h range, stem(V, l, w, h)); the unknown is not
# printed. The missing edge is the longest, as in official item 1.15, so a
# student who stops short or reports a given edge lands below the key.
EDGE_FRAMES = [
    ("h", (2, 4), (2, 4), (8, 20),
     lambda V, l, w, h: f"A concrete pillar is a right rectangular prism. Its base is {l} feet "
                        f"long and {w} feet wide, and the pillar has a volume of {V} cubic "
                        f"feet. How tall, in feet, is the pillar?"),
    ("h", (3, 4), (2, 3), (9, 14),
     lambda V, l, w, h: f"A box of spaghetti is a right rectangular prism with a volume of {V} "
                        f"cubic inches. Each end of the box is a rectangle {l} inches by {w} "
                        f"inches. How long, in inches, is the box?"),
    ("h", (5, 10), (4, 8), (12, 30),
     lambda V, l, w, h: f"A tall glass vase is shaped like a right rectangular prism. Its base "
                        f"is {l} inches long and {w} inches wide, and the vase holds {V} cubic "
                        f"inches of water when it is full. What is the height, in inches, of "
                        f"the vase?"),
    ("h", (8, 19), (6, 12), (20, 40),
     lambda V, l, w, h: f"The volume of a right rectangular prism is {V} cubic centimeters. "
                        f"The prism is {l} centimeters long and {w} centimeters wide. How tall, "
                        f"in centimeters, is the prism?"),
    ("h", (2, 3), (1, 2), (5, 6),
     lambda V, l, w, h: f"A school locker is shaped like a right rectangular prism that is {l} "
                        f"feet deep and {w} {'foot' if w == 1 else 'feet'} wide. The space "
                        f"inside the locker is {V} cubic feet. How tall, in feet, is the "
                        f"locker?"),
    ("w", (3, 6), (10, 24), (2, 5),
     lambda V, l, w, h: f"A block of wood is a right rectangular prism with a volume of {V} "
                        f"cubic inches. The block is {l} inches wide and {h} inches thick. How "
                        f"long, in inches, is the block?"),
]


def prism_edge_easy2(rng: random.Random, seed: int, *, frame=None, l=None, w=None, h=None,
                     fmt=None, wrongs=None) -> Item:
    """A box's volume and two of its edges are given; divide to find the third.
    Official item 1.15 (easy)."""
    frame = rng.randrange(len(EDGE_FRAMES)) if frame is None else frame
    unknown, lr, wr, hr, text = EDGE_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    l = l or rng.randint(*lr)
    w = w or rng.randint(*wr)
    h = h or rng.randint(*hr)
    if unknown == "h" and w > l:
        l, w = w, l
    V = l * w * h
    if unknown == "h":
        a, b, x = l, w, h
    else:
        a, b, x = l, h, w
    key = E(x)
    Vf = Fraction(V)
    pool = {
        "divide_one": Mis("divided by only one of the given edges", E(Vf / a)),
        "divide_other": Mis("divided by only the other given edge", E(Vf / b)),
        "multiply_known": Mis("multiplied the two given edges instead of dividing",
                              E(a * b)),
        "subtract": Mis("subtracted the product of the given edges from the volume",
                        E(V - a * b)),
        "add_known": Mis("added the two given edges", E(a + b)),
        "given": Mis("gave one of the edges that was given", E(min(a, b))),
        "perimeter": Mis("divided by the perimeter of the face instead of its area",
                         E(Vf / (2 * (a + b)))),
    }
    stem = text(f"{V:,}", l, w, h)
    P = {"kind": "prism_edge_easy2", "V": V, "a": a, "b": b}
    rationale = f"V = lwh, so the missing edge is {V:,} ÷ ({a} × {b}) = {x}."
    if fmt == "spr":
        return _spr("GEO.rect_prism.volume.inverse", "prism volume", "easy", seed, stem, key,
                    pool, rationale, P)
    return _mcq("GEO.rect_prism.volume.inverse", "prism volume", "easy", seed, stem, key, pool,
                rng, rationale, P, wrongs, places=1)


# ------------------------------------------------ circle.equal_area_square_med1

# (given, radius range, stem(value))
EQUAL_MED_FRAMES = [
    ("radius", (2, 20),
     lambda v: f"A circular garden has a radius of {v} meters. A square garden has the same "
               f"area as the circular garden. What is the side length, in meters, of the "
               f"square garden?"),
    ("radius", (2, 7),
     lambda v: f"A circular rug has a radius of {v} feet. A square rug covers exactly the same "
               f"area of floor. What is the length, in feet, of each side of the square rug?"),
    ("diameter", (12, 30),
     lambda v: f"A round tabletop has a diameter of {v} inches. A square tabletop has the same "
               f"area as the round one. What is the side length, in inches, of the square "
               f"tabletop?"),
    ("diameter", (3, 25),
     lambda v: f"A town is replacing a circular fountain basin that has a diameter of {v} feet "
               f"with a square basin that has the same area. What is the length, in feet, of "
               f"each side of the square basin?"),
    ("diameter", (3, 7),
     lambda v: f"A baker has a round cake pan with a diameter of {v} inches and wants a square "
               f"pan whose bottom has the same area. What should the side length, in inches, "
               f"of the square pan be?"),
    ("diameter", (2, 4),
     lambda v: f"A circular window has a diameter of {v} feet. An architect designs a square "
               f"window with the same area. What is the side length, in feet, of the square "
               f"window?"),
    ("radius", (5, 20),
     lambda v: f"A homeowner wants to replace a circular patio, which has a radius of {v} "
               f"feet, with a square patio that covers the same area. How long, in feet, "
               f"should each side of the square patio be?"),
    ("diameter", (4, 9),
     lambda v: f"A restaurant sells a round pizza with a diameter of {v} inches and a square "
               f"pizza whose top has the same area. What is the side length, in inches, of the "
               f"square pizza?"),
    ("radius", (3, 12),
     lambda v: f"A theater is building a square stage with the same area as its old circular "
               f"stage, which has a radius of {v} meters. What will be the side length, in "
               f"meters, of the square stage?"),
    ("diameter", (5, 15),
     lambda v: f"The glass of a round mirror is a circle with a diameter of {v} inches. A "
               f"square mirror has the same area of glass. What is the side length, in inches, "
               f"of the square mirror?"),
]


def equal_area_square_med1(rng: random.Random, seed: int, *, frame=None, r=None,
                           wrongs=None) -> Item:
    """circle.equal_area_square at the medium tier, as official item 2.2 asks it:
    a square with the same area as a circle, side asked for. The circle is
    given by its radius or its diameter; the side is r√π."""
    frame = rng.randrange(len(EQUAL_MED_FRAMES)) if frame is None else frame
    given, rr, text = EQUAL_MED_FRAMES[frame]
    r = r or rng.randint(*rr)
    R = E(r)
    key = (PI * R ** 2).sqrt()
    pool = {
        "radius_as_side": Mis("used the radius as the side length" if given == "radius" else
                              "found the radius and used it as the side length", R),
        "sqrt_pi_r": Mis("found the area as πr, forgetting to square the radius, and then "
                         "took the square root", (PI * R).sqrt()),
        "pi_r": Mis("used πr, forgetting to square the radius or take the root", PI * R),
        "other_measure": Mis("gave the perimeter of the square instead of one side",
                             E(4) * key),
        "circumference": Mis("used the circumference of the circle", E(2) * PI * R),
    }
    if given == "diameter":
        pool["diameter_as_radius"] = Mis("used the diameter as the radius", E(2) * key)
        pool["sqrt_pi_d"] = Mis("found the area as π times the diameter, and then took the "
                                "square root", (PI * E(2 * r)).sqrt())
        pool["diameter_as_side"] = Mis("used the diameter as the side length", E(2 * r))
        shown = 2 * r
    else:
        shown = r
    stem = text(shown)
    P = {"kind": "equal_area_square_med1", "r": float(r), "ask": "side", "given": given}
    how = f"The radius is {shown} ÷ 2 = {r}, so the" if given == "diameter" else "The"
    rationale = (f"{how} circle has area π({r})² = {(PI * R ** 2).plain()}; a square of that "
                 f"area has side √({(PI * R ** 2).plain()}) = {key.plain()}.")
    mis = pick(pool, wrongs) if wrongs else offer(key, pool, rng, places=None,
                                                  text=_radical_pi)
    choices, latex, reasons, letter = _assemble_radicals(key, mis, rng)
    return Item("GEO.circle.equal_area_square", "circle and square area", "medium", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ------------------------------------------------------ expression.prism_volume

# (length, width and height ranges, stem(l, w, h)); each stem prints only the
# three edges, so a reader can recover them from the page
VOL_EXPR_FRAMES = [
    ((10, 24), (6, 16), (4, 12),
     lambda l, w, h: f"A shipping box is a right rectangular prism that is {l} inches long, {w} "
                     f"inches wide, and {h} inches tall. Which expression gives the volume, in "
                     f"cubic inches, of the box?"),
    ((5, 10), (4, 8), (1, 2),
     lambda l, w, h: f"A rectangular sandbox is {l} feet long and {w} feet wide, and the sand "
                     f"in it is {h} {'foot' if h == 1 else 'feet'} deep. Which expression "
                     f"represents the volume, in cubic feet, of the sand?"),
    ((19, 24), (9, 12), (5, 8),
     lambda l, w, h: f"A brick is shaped like a right rectangular prism with a length of {l} "
                     f"centimeters, a width of {w} centimeters, and a height of {h} "
                     f"centimeters. Which expression gives the volume, in cubic centimeters, "
                     f"of the brick?"),
    ((3, 8), (2, 6), (2, 4),
     lambda l, w, h: f"A storage room is {l} meters long, {w} meters wide, and {h} meters high. "
                     f"Which expression gives the volume, in cubic meters, of the room?"),
    ((3, 40), (2, 30), (2, 20),
     lambda l, w, h: f"A right rectangular prism has a length of {l} units, a width of {w} "
                     f"units, and a height of {h} units. Which expression gives the volume, in "
                     f"cubic units, of the prism?"),
    ((20, 36), (10, 18), (12, 20),
     lambda l, w, h: f"An aquarium in a science lab is a right rectangular prism. It is {l} "
                     f"inches long, {w} inches wide, and {h} inches deep. Which expression "
                     f"represents the volume, in cubic inches, of the aquarium?"),
]


def prism_volume_expr(rng: random.Random, seed: int, *, frame=None, dims=None,
                      wrongs=None) -> Item:
    """'Which expression gives the volume?' for a box with its three edges
    given; the options are unevaluated, as in official item 1.17."""
    frame = rng.randrange(len(VOL_EXPR_FRAMES)) if frame is None else frame
    rl, rw, rh, text = VOL_EXPR_FRAMES[frame]
    if dims:
        l, w, h = dims
    else:
        l = rng.randint(*rl)
        w = rng.randint(rw[0], min(rw[1], l - 1))
        h = rng.randint(*rh)
    if len({l, w, h}) < 3:
        raise ItemError("three different edges keep the options apart")
    key, key_val = f"{l} * {w} * {h}", l * w * h
    wrong = {
        "add": ("added the three edges instead of multiplying", f"{l} + {w} + {h}",
                l + w + h),
        "surface": ("found the surface area instead of the volume",
                    f"2({l} * {w} + {l} * {h} + {w} * {h})", 2 * (l * w + l * h + w * h)),
        "base": ("found the area of the base only", f"{l} * {w}", l * w),
        "lateral": ("multiplied the perimeter of the base by the height",
                    f"2({l} + {w}) * {h}", 2 * (l + w) * h),
        "sum_then_height": ("added the length and the width instead of multiplying them, "
                            "then used the height", f"({l} + {w}) * {h}", (l + w) * h),
    }
    order = list(wrong) if wrongs is None else list(wrongs)
    if wrongs is None:
        rng.shuffle(order)
    # an option worth the same as the volume is a second right answer, whatever
    # it looks like; keep the first three whose values differ from the key's
    # and from each other
    seen, picked = {key_val}, {}
    for name in order:
        why, txt, val = wrong[name]
        if val in seen:
            continue
        seen.add(val)
        picked[name] = Mis(why, txt)
        if len(picked) == 3:
            break
    if len(picked) < 3:
        raise ItemError("too few expressions with distinct values")
    stem = text(l, w, h)
    P = {"kind": "prism_volume_expr", "l": l, "w": w, "h": h}
    rationale = f"V = lwh, so the volume is {l} × {w} × {h}."
    choices, reasons, letter = assemble_text(key, list(picked.values()), rng)
    return Item("GEO.expression.prism_volume", "prism volume", "easy", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)
