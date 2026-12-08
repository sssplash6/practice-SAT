"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each function here REPLACES one template in serving (satbank/serving.py,
REPLACED). The parent keeps generating by (template, seed) for saved
questions; the sibling is what students are served from now on.

A sibling keeps its parent's mathematics, stems, difficulty and formats. What
changes is the set of wrong answers an item prints:

* every wrong answer names the mistake that produces exactly its value, on
  every route of the template, never a description of the option;
* the named mistakes sit on both sides of the key, so that, with the options
  in ascending order, the key's letter is spread over A to D instead of being
  stuck on one (`fair` draws how many come from below the key);
* the key is never findable without the mathematics: never the midpoint of two
  options, the hub the others are simple multiples of, the middle of an evenly
  spaced set, or an outlier far from the other three; no option is a hundred
  times the key or a hundredth of it; and a count is never offered a fraction.

Nothing written before this module imports it, so no older template's items
change. Every sibling draws from its own random stream.
"""

from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

from ....exact import E, PI, Exact
from ....figures import coordinate_grid, two_rectangles
from ....item import Item, ItemError, Mis, assemble
from ....shapes import UNITS
from ..kit import decimal_text, gridin_wrongs, pick
from .alts import COMBINED_FRAMES
from .easy import FLAT_FRAMES, INVERSE_FRAMES
from .newkinds import (FLUX_FRAMES, FLUX_RATES, GLUED_FRAMES, OPEN_FRAMES, REMOVED_FRAMES,
                       SPHERE_FRAMES)
from .scaling import TRIPLES, _wrong_powers
from .special import _assemble_radicals, _look, _radical_pi
from .spread import num_text, spr_or_mcq
from .tiers_m2 import AREA_ALT_FRAMES
from .tiers_m2 import _mcq as _m2_mcq

__all__ = ["fair", "removed_area_alt1", "open_box_alt2", "flux_squares_alt2",
           "glued_prisms_alt2", "cube_minus_sphere_alt1", "combined_area_alt2",
           "combined_area_alt3", "circle_convert_alt2", "equal_area_square_alt1",
           "leg_from_area_alt1", "flat_forward_easy1_alt1", "flat_inverse_easy1_alt1",
           "similar_linear_alt1", "similar_area_alt2"]


# ------------------------------------------------------------------ choosing

SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01)


def _related(a: float, b: float) -> bool:
    """b is a simple transform of a: x2, /2, x3, x4, x10, reciprocal, square."""
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, k) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b)) or abs(a - b * b) < 1e-9 * max(1, abs(a)))


def gives_away(key: float, others: list[float]) -> bool:
    """Whether the key can be found from the four numbers alone."""
    vals = [key] + list(others)
    edges = [sum(_related(vals[a], vals[b]) for b in range(4) if b != a) for a in range(4)]
    top = max(edges)
    if top >= 2 and edges.count(top) == 1 and edges[0] == top:
        return True                                          # the hub
    s = sorted(vals)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and all(abs(x - d[0]) <= 1e-9 * max(1, d[0]) for x in d) \
            and key in (s[1], s[2]):
        return True                                          # middle of an even spread
    spread = max(others) - min(others)
    if spread > 0 and min(abs(key - x) for x in others) >= 3 * spread:
        return True                                          # far from the other three
    if any(abs(key - (b + c) / 2) <= 1e-9 * max(1, abs(key))
           for b, c in itertools.combinations(others, 2)):
        return True                                          # the midpoint of two
    return any(abs(x / key) >= 100 or abs(x / key) <= 0.01 for x in others)


def _printable(v: Exact, places, max_den, whole) -> bool:
    if whole:
        return v.is_rational and v.coef.denominator == 1
    if places is None:
        return max_den is None or v.coef.denominator <= max_den
    if (v.coef * 10 ** places).denominator == 1:
        return True
    return max_den is not None and v.coef.denominator <= max_den


def fair(key: Exact, pool: dict[str, Mis], rng: random.Random, *, places: int | None = 2,
         max_den: int | None = None, whole: bool = False, text=num_text,
         lean=(1, 1, 1, 1), same_form: bool = True, accept=None, tries: int = 80) -> list[Mis]:
    """Three named wrong answers from `pool`, from both sides of the key, that do
    not give the key away.

    The number taken from below the key fixes the key's letter (the options are
    printed in ascending order), and is drawn from what the pool allows with the
    weights `lean` (for A, B, C and D). A set that gives the key away, or whose
    options print alike, is drawn again.
    """
    seen, printed = {key}, {text(key)}
    below: list[Mis] = []
    above: list[Mis] = []
    for m in pool.values():
        if m is None or m.value is None or not m.reason:
            continue
        v = m.value
        if not isinstance(v, Exact) or float(v) <= 0 or v in seen \
                or not _printable(v, places, max_den, whole):
            continue
        t = text(v)
        if t in printed:
            continue
        seen.add(v)
        printed.add(t)
        (below if float(v) < float(key) else above).append(m)
    lo, hi = max(0, 3 - len(above)), min(3, len(below))
    if lo > hi:
        raise ItemError("fewer than three named wrong answers")
    ns = list(range(lo, hi + 1))
    weights = [lean[n] for n in ns]
    if not any(weights):
        weights = [1] * len(ns)
    k = float(key)
    for _ in range(tries):
        n = rng.choices(ns, weights=weights)[0]
        mis = rng.sample(below, n) + rng.sample(above, 3 - n)
        if gives_away(k, [float(m.value) for m in mis]):
            continue
        if same_form and not any(m.value.form == key.form for m in mis):
            continue
        if accept is not None and not accept(mis):
            continue
        return mis
    raise ItemError("no set of three named wrong answers that keeps the key hidden")


def _mcq(template, skill, tier, seed, stem, key, mis, rng, rationale, P, *, fmt_value=None,
         figure=None, table=None) -> Item:
    choices, latex, reasons, letter = assemble(key, mis, rng, fmt_value=fmt_value,
                                               named_only=True)
    return Item(template, skill, tier, seed, stem, "mcq", key, letter, rationale, choices,
                reasons, latex, figure=figure, table=table, params=P)


# ------------------------------------------------- context.removed_area_alt1

def _digits(n: int) -> list[int]:
    return [int(c) for c in reversed(str(n))]


def _smaller_from_larger(W: int, R: int) -> int:
    """Column by column, the smaller digit taken from the larger: no regrouping."""
    w, r = _digits(W), _digits(R) + [0] * (len(str(W)) - len(str(R)))
    return sum(abs(a - b) * 10 ** i for i, (a, b) in enumerate(zip(w, r)))


def _no_decrement(W: int, R: int) -> int:
    """Regrouped (10 added to the top digit) without taking 1 from the next place."""
    w, r = _digits(W), _digits(R) + [0] * (len(str(W)) - len(str(R)))
    return sum(((a - b) % 10) * 10 ** i for i, (a, b) in enumerate(zip(w, r)))


def removed_area_alt1(rng: random.Random, seed: int, *, frame=None, whole=None, removed=None,
                      fmt=None, wrongs=None) -> Item:
    """context.removed_area with named wrong answers on both sides of W - R:
    the subtraction slips of regrouping and of place value as well as the
    parent's add / whole / removed / twice."""
    frame = rng.randrange(len(REMOVED_FRAMES)) if frame is None else frame
    (lo, hi), _, text = REMOVED_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.25)
    W = whole or rng.randint(lo, hi)
    # a small piece half the time, so that lining the digits up on the
    # wrong side is a slip this draw can show
    R = removed or (rng.randint(max(3, W // 100), max(3, W // 10)) if rng.random() < 0.5
                    else rng.randint(max(4, W // 10), W // 2))
    if not 0 < R < W:
        raise ItemError("the removed piece must be smaller than the whole")
    key = E(W - R)
    stem = text(f"{W:,}", f"{R:,}")
    shift = 10 ** (len(str(W)) - len(str(R)))
    pool = {
        "add": Mis("added the removed area instead of subtracting it", E(W + R)),
        "removed_only": Mis("gave the area of the piece that was removed", E(R)),
        "whole": Mis("gave the original area, before the piece was removed", E(W)),
        "twice": Mis("subtracted the removed area twice", E(W - 2 * R)),
        "no_regroup": Mis("subtracted the smaller digit from the larger in each place "
                          "instead of regrouping", E(_smaller_from_larger(W, R))),
        "no_decrement": Mis("regrouped but did not take 1 from the next place",
                            E(_no_decrement(W, R))),
        "misaligned": (Mis(f"lined up {R:,} under the left-hand digits of {W:,}, "
                           f"subtracting {R * shift:,} instead of {R:,}", E(W - R * shift))
                       if shift > 1 else None),
    }
    P = {"kind": "removed_area_alt1", "whole": W, "removed": R}
    rationale = f"The area left is {W:,} - {R:,} = {W - R:,}."
    if fmt == "spr":
        return Item("GEO.context.removed_area", "area in context", "easy", seed, stem, "spr",
                    key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True,
                                                lean=(1.2, 1, 1, 3))
    return _mcq("GEO.context.removed_area", "area in context", "easy", seed, stem, key, mis,
                rng, rationale, P)


# ----------------------------------------------------- context.open_box_alt2

def open_box_alt2(rng: random.Random, seed: int, *, frame=None, dims=None, fmt=None,
                  wrongs=None) -> Item:
    """context.open_box, its wrong answers drawn from both sides of the five-face
    area and never both 'six faces' and 'four faces' (the key is their midpoint)."""
    frame = rng.randrange(len(OPEN_FRAMES)) if frame is None else frame
    shape, text = OPEN_FRAMES[frame]
    fmt = spr_or_mcq(rng, fmt, 0.4)
    if dims:
        d = dict(dims)
    elif shape == "cube":
        d = {"e": rng.randint(4, 40)}
    else:
        l = rng.randint(8, 36)
        d = {"l": l, "w": rng.randint(4, l - 1), "h": rng.randint(4, 24)}
    if shape == "cube":
        l = w = h = d["e"]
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
        "one_face": Mis("found the area of the bottom only", E(l * w)),
        "four_long": Mis("used the longer side of the bottom for all four side faces",
                         E(l * w + 4 * l * h)),
        "four_short": Mis("used the shorter side of the bottom for all four side faces",
                          E(l * w + 4 * w * h)),
        "net_rect": Mis("found the area of the whole rectangle the flattened box fits in, "
                        "corners included", E((l + 2 * h) * (w + 2 * h))),
    }
    P = {"kind": "open_box_alt2", "l": l, "w": w, "h": h}
    rationale = (f"The bottom is {l} × {w} = {l*w:,} and the four sides are 2({l} × {h}) + "
                 f"2({w} × {h}) = {2*l*h + 2*w*h:,}, so the area is {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.context.open_box", "surface area in context", "medium", seed, stem,
                    "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True,
                                                lean=(1, 1.4, 1.3, 0.8))
    return _mcq("GEO.context.open_box", "surface area in context", "medium", seed, stem, key,
                mis, rng, rationale, P)


# -------------------------------------------------- context.flux_squares_alt2

def flux_squares_alt2(rng: random.Random, seed: int, *, frame=None, k=None, rate=None, s=None,
                      fmt=None, wrongs=None) -> Item:
    """context.flux_squares with wrong answers above the larger share as well
    as below it: the whole total, the share a k³ : 1 split gives, and the
    smaller share added to the total instead of taken from it."""
    frame = rng.randrange(len(FLUX_FRAMES)) if frame is None else frame
    fmt = spr_or_mcq(rng, fmt, 0.6)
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
    small = E(rate * small_area)
    pool = {
        "smaller": Mis("found the amount for the smaller square instead", small),
        "linear": Mis("split the total in the ratio of the side lengths, not of the areas",
                      T * E(Fraction(k, k + 1))),
        "half": Mis("split the total evenly between the two squares", T / E(2)),
        "area": Mis("gave the area of the larger square, not the amount through it",
                    E(small_area * k * k)),
        "total": Mis("gave the total for both squares", T),
        "cube": Mis(f"split the total in the ratio {k ** 3} : 1 of the cubes of the side "
                    f"lengths, as for volumes", T * E(Fraction(k ** 3, k ** 3 + 1))),
        "plus_small": Mis("added the smaller square's amount to the total instead of "
                          "subtracting it", T + small),
        "cube_scale": Mis(f"multiplied the smaller square's amount by {k}³ instead of {k}², "
                          f"as for volumes", small * E(k ** 3)),
    }
    P = {"kind": "flux_squares_alt2", "k": k, "rate": rate, "total": float(total)}
    rationale = (f"The total area is {decimal_text(T)} ÷ {rate} = "
                 f"{decimal_text(E(small_area * (1 + k * k)))}, split {k * k} : 1, so the larger "
                 f"square has area {decimal_text(E(small_area * k * k))} and gets "
                 f"{rate} × {decimal_text(E(small_area * k * k))} = {key.plain()}.")
    if fmt == "spr":
        return Item("GEO.context.flux_squares", "area in context", "hard", seed, stem, "spr",
                    key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, places=1)
    return _mcq("GEO.context.flux_squares", "area in context", "hard", seed, stem, key, mis,
                rng, rationale, P, fmt_value=num_text)


# -------------------------------------------------- context.glued_prisms_alt2

def glued_prisms_alt2(rng: random.Random, seed: int, *, frame=None, s=None, H=None,
                      wrongs=None) -> Item:
    """context.glued_prisms with every wrong answer the solution of a wrong
    model of the two surface areas.

    With K = 2s² + 4sH the glued prism has 2K - 2s², and (2K - 2s²)/K reduces
    to (s + 4H)/(s + 2H). A base area taken as b·s² throughout solves to s/b;
    hiding one face instead of two, or four, or leaving the bases out of K
    each solve to their own value, printed as the fraction it is when it does
    not stop as a decimal.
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
    pool = {
        "half": Mis("took the area of each square base as 2s² instead of s²",
                    E(Fraction(s, 2))),
        "quarter": Mis("took the area of each square base as (2s)² instead of s²",
                       E(Fraction(s, 4))),
        "double": Mis("took the area of each square base as ½s², as for a triangle, "
                      "instead of s²", E(2 * s)),
        "square": Mis("gave the area of a square base, not its side length", E(s * s)),
        "height": Mis("gave the height of each prism, which was given", E(H)),
        "one_face": Mis("took the glued prism's surface area as 2K minus one square face, "
                        "not two", E(Fraction(4 * H * s, 2 * H - s))),
        "no_bases": Mis("left the two square bases out of K, using only the four side faces",
                        E(Fraction(2 * H * s, s + 2 * H))),
        "four_faces": Mis("subtracted all four square bases when gluing, not just the two "
                          "that are hidden", E(Fraction(2 * H * s, s + 4 * H))),
    }
    P = {"kind": "glued_prisms_alt2", "H": H, "ratio": [ratio.numerator, ratio.denominator],
         "s": s}
    rationale = (f"Gluing hides two bases, so 2K - 2s² = ({ratio})K, which gives "
                 f"2s² = ({2 - ratio})K. With K = 2s² + {4 * H}s, this solves to s = {s}.")
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, max_den=20,
                                                text=decimal_text, lean=(1.3, 1.2, 0.6, 2.6))
    return _mcq("GEO.context.glued_prisms", "surface area", "hard", seed, stem, key, mis, rng,
                rationale, P, fmt_value=decimal_text)


# -------------------------------------------- context.cube_minus_sphere_alt1

def _near(v: float) -> Exact | None:
    """A wrong route's value to the nearest whole number, or nothing when it
    sits too close to halfway to say which whole number the student writes."""
    if v <= 0 or abs(v - math.floor(v) - 0.5) < 0.02:
        return None
    return E(math.floor(v + 0.5))


def cube_minus_sphere_alt1(rng: random.Random, seed: int, *, frame=None, e=None,
                           wrongs=None) -> Item:
    """context.cube_minus_sphere with wrong answers below the leftover space as
    well as above it: a cylinder taken out instead of the sphere, the sphere
    taken out of the cylinder around it, and one of the eight corner cubes only."""
    frame = rng.randrange(len(SPHERE_FRAMES)) if frame is None else frame
    _, text = SPHERE_FRAMES[frame]
    e = e or 2 * rng.randint(3, 56)
    if e % 2:
        raise ItemError("the edge must be even so the radius prints whole")
    r = e // 2
    cube, sphere = e ** 3, 4 * math.pi * r ** 3 / 3
    exact = cube - sphere
    if abs(exact - math.floor(exact) - 0.5) < 0.02:
        raise ItemError("the value sits too close to halfway between two whole numbers")
    key = E(math.floor(exact + 0.5))
    stem = text(f"{e:,}", f"{r:,}")
    pool = {
        "no_four_thirds": Mis("used πr³ for the sphere, leaving out the 4/3",
                              _near(cube - math.pi * r ** 3)),
        "circle_area": Mis("subtracted the area of a circle, πr², instead of the sphere's "
                           "volume", _near(cube - math.pi * r ** 2)),
        "sphere": Mis("gave the volume of the sphere instead of the space around it",
                      _near(sphere)),
        "surface": Mis("subtracted the sphere's surface area, 4πr², instead of its volume",
                       _near(cube - 4 * math.pi * r ** 2)),
        "cube": Mis("gave the volume of the whole cube", E(cube)),
        "three_quarters": Mis("used 3/4 instead of 4/3 in the volume of the sphere",
                              _near(cube - 3 * math.pi * r ** 3 / 4)),
        "cylinder": Mis(f"subtracted the volume of a cylinder, πr²h with h = {e:,}, instead "
                        f"of the sphere's volume", _near(cube - math.pi * r * r * e)),
        "cylinder_less_sphere": Mis("subtracted the sphere's volume from the cylinder around "
                                    "it, πr²h, instead of from the cube",
                                    _near(math.pi * r * r * e - sphere)),
        "one_corner": Mis(f"split the cube into 8 small cubes with edge {r:,} and found the "
                          f"empty space in only one of them", _near(exact / 8)),
    }
    P = {"kind": "cube_minus_sphere_alt1", "e": e, "r": r}
    rationale = (f"The cube's volume is {e}³ = {cube:,} and the sphere's is "
                 f"(4/3)π({r})³ ~= {sphere:,.1f}, so the space left is about "
                 f"{key.plain()}.")
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True,
                                                lean=(1, 1, 1, 1))
    return _mcq("GEO.context.cube_minus_sphere", "volume in context", "hard", seed, stem, key,
                mis, rng, rationale, P)


# ----------------------------------------- context.combined_area_alt2 and alt3

def _combined_pool(tri: Exact, s: Exact, first: str, second: str,
                   triangle: bool) -> dict[str, Mis]:
    """The named wrong totals of a given area plus a square's area, from both
    sides of the key. `first` names the figure whose area is given."""
    pool = {
        "plus_side": Mis("added the side length instead of the area of the square", tri + s),
        "half_then_side": Mis("halved the given area and added the side length instead "
                              "of its square", tri / E(2) + s),
        "half_sum": Mis("halved both given measures before adding them",
                        tri / E(2) + s / E(2)),
        "half_area": Mis("halved the given area before adding", tri / E(2) + s ** 2),
        "plus_perimeter": Mis("added the perimeter of the square instead of its area",
                              tri + E(4) * s),
        "first_only": Mis(f"gave the area of {first} only", tri),
        "square_only": Mis(f"gave the area of {second} only", s ** 2),
        "product": Mis("multiplied the two areas instead of adding them", tri * s ** 2),
        "sum_squared": Mis("added the given area and the side length, then squared the sum",
                           (tri + s) ** 2),
        "perimeter_squared": Mis("squared the perimeter of the square instead of its side",
                                 tri + (E(4) * s) ** 2),
        "double_side": Mis("doubled the side length before squaring it",
                           tri + (E(2) * s) ** 2),
    }
    if triangle:
        pool["double_first"] = Mis(f"doubled the area of {first}, as if its given area were "
                                   f"half of base times height", E(2) * tri + s ** 2)
    return pool


def combined_area_alt2(rng: random.Random, seed: int, *, tri_area=None, side=None,
                       pair=None, wrongs=None) -> Item:
    """context.combined_area with wrong totals above the key as well as below."""
    pair = pair or rng.choice(["triangle_square", "triangle_square",
                               "rectangle_square", "square_triangle"])
    tri = E(tri_area or rng.randrange(12, 240, 2))
    s = E(side or rng.randint(3, 20))
    first, second = {"triangle_square": ("Triangle R", "Square S"),
                     "rectangle_square": ("Rectangle R", "Square S"),
                     "square_triangle": ("Square R", "Square S")}[pair]
    key = tri + s ** 2
    P = {"kind": "combined_area_alt2", "tri": float(tri), "s": float(s)}
    lower = (lambda n: n[0].lower() + n[1:])
    stem = (f"{first} has an area of {tri.plain()} square centimeters (cm²). {second} has "
            f"side lengths of {s.plain()} cm. What is the total area of {lower(first)} and "
            f"{lower(second)}, in cm²?")
    pool = _combined_pool(tri, s, lower(first), lower(second), pair == "triangle_square")
    rationale = (f"The square has area {s.plain()}² = {(s**2).plain()}, so the total is "
                 f"{tri.plain()} + {(s**2).plain()} = {key.plain()}.")
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True)
    return _mcq("GEO.context.combined_area", "combined area", "easy", seed, stem, key, mis,
                rng, rationale, P, fmt_value=num_text)


# what each situation of context.combined_area_alt1 calls its square
COMBINED_SQUARES = {"triangular flower bed": "square vegetable bed",
                    "triangular panel": "square panel", "kitchen": "pantry",
                    "triangular plate": "square plate", "rectangular section": "square section",
                    "triangular patch": "square patch", "triangular sign": "square sign",
                    "triangle": "square"}


def combined_area_alt3(rng: random.Random, seed: int, *, frame=None, tri_area=None,
                       side=None, wrongs=None) -> Item:
    """context.combined_area_alt1 (its situations) with wrong totals above the
    key as well as below."""
    frame = rng.randrange(len(COMBINED_FRAMES)) if frame is None else frame
    noun, arange, srange, text = COMBINED_FRAMES[frame]
    tri = E(tri_area or rng.randrange(arange[0], arange[1], 2))
    s = E(side or rng.randint(*srange))
    key = tri + s ** 2
    P = {"kind": "combined_area_alt3", "tri": float(tri), "s": float(s)}
    stem = text(tri.plain(), s.plain())
    square = COMBINED_SQUARES[noun]
    pool = _combined_pool(tri, s, f"the {noun}", f"the {square}", "triang" in noun)
    rationale = (f"The square has area {s.plain()}² = {(s**2).plain()}, so the total is "
                 f"{tri.plain()} + {(s**2).plain()} = {key.plain()}.")
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True)
    return _mcq("GEO.context.combined_area", "combined area", "easy", seed, stem, key, mis,
                rng, rationale, P, fmt_value=num_text)


# ------------------------------------------------------- circle.convert_alt2

def _convert_pool(given: str, ask: str, r: Exact) -> dict[str, Mis]:
    """What each wrong route from `given` to `ask` produces, named by the route."""
    d, C, A = E(2) * r, E(2) * PI * r, PI * r ** 2
    def plain(name, v):
        return Mis(f"gave the {name}, which was given" if name == given else
                   f"gave the {name} instead", v)
    pool = {n: plain(n, v) for n, v in
            (("radius", r), ("diameter", d), ("circumference", C), ("area", A)) if n != ask}
    if ask == "radius":
        pool["half_again"] = Mis({"diameter": "halved the diameter, then halved again",
                                  "circumference": "took C ÷ 2π to be the diameter and "
                                                   "halved it",
                                  "area": "took √(A ÷ π) to be the diameter and halved it"}
                                 [given], r / E(2))
        if given == "diameter":
            pool["double"] = Mis("doubled the diameter instead of halving it", E(2) * d)
        if given == "circumference":
            pool["diameter"] = Mis("divided the circumference by π but not by 2, giving the "
                                   "diameter", d)
            pool["half_c"] = Mis("halved the circumference without dividing by π", PI * r)
            pool["double"] = Mis("divided the circumference by π, then doubled instead of "
                                 "halving", E(2) * d)
        if given == "area":
            pool["no_root"] = Mis("divided the area by π but did not take the square root",
                                  r ** 2)
            pool["half_area"] = Mis("halved the area instead of taking the square root",
                                    A / E(2))
    elif ask == "diameter":
        pool["half_r"] = Mis("halved the radius instead of doubling it", r / E(2))
        if given == "circumference":
            pool["radius"] = Mis("divided the circumference by 2π, which gives the radius", r)
            pool["half_c"] = Mis("halved the circumference instead of dividing it by π",
                                 PI * r)
            pool["double"] = Mis("took C ÷ π to be the radius and doubled it", E(2) * d)
        if given == "area":
            pool["no_root"] = Mis("divided the area by π but did not take the square root",
                                  r ** 2)
            pool["double_no_root"] = Mis("doubled A ÷ π without taking its square root",
                                         E(2) * r ** 2)
    else:                                                    # circumference
        pool["pi_r"] = Mis("used πr instead of 2πr", PI * r)
        pool["d_as_r"] = Mis("used the diameter as the radius in 2πr", E(2) * PI * d)
        if given == "area":
            pool["no_root"] = Mis("multiplied r² by 2π without taking the square root",
                                  E(2) * PI * r ** 2)
    return pool


def circle_convert_alt2(rng: random.Random, seed: int, *, given=None, ask=None, r=None,
                        unit=None, fmt=None, wrongs=None) -> Item:
    """circle.convert with each wrong answer named by the route that gives it and
    drawn from both sides of the key."""
    given = given or rng.choice(["circumference", "diameter", "area"])
    ask = ask or rng.choice([a for a in ("diameter", "radius", "circumference") if a != given])
    unit = unit or rng.choice(UNITS[:4])
    fmt = fmt or rng.choice(["spr", "mcq"])
    rr = E(r or rng.randint(3, 40)) / E(2 if given == "circumference" and ask == "diameter" else 1)
    vals = {"radius": rr, "diameter": E(2) * rr,
            "circumference": E(2) * PI * rr, "area": PI * rr ** 2}
    key = vals[ask]
    gv = vals[given]
    P = {"kind": "circle_convert_alt2", "r": float(rr), "ask": ask, "given": given}
    stem = (f"A circle has {'an' if given == 'area' else 'a'} {given} of {gv.plain()} "
            f"{unit.many() if given in ('radius', 'diameter', 'circumference') else 'square ' + unit.many()}. "
            f"What is the {ask}, in {unit.many()}, of the circle?")
    pool = _convert_pool(given, ask, rr)
    rationale = f"From {given} = {gv.plain()}, the radius is {rr.plain()}, so the {ask} is {key.plain()}."
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("grid-in must be numeric")
        return Item("GEO.circle.convert", "circle measures", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    lean = {"radius": (1, 1.5, 1, 1), "diameter": (1, 1, 2, 3),
            "circumference": (1, 1, 2, 4)}[ask]
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, places=None,
                                                text=lambda v: v.plain(), lean=lean,
                                                same_form=False)
    return _mcq("GEO.circle.convert", "circle measures", "medium", seed, stem, key, mis, rng,
                rationale, P)


# ------------------------------------------------ circle.equal_area_square_alt1

def equal_area_square_alt1(rng: random.Random, seed: int, *, r=None, given=None, ask=None,
                           wrongs=None) -> Item:
    """circle.equal_area_square with every wrong answer named by what produces it
    from the measure the stem gives, from both sides of the key."""
    r = E(r or rng.randint(2, 30))
    given = given or rng.choice(["radius", "radius", "diameter", "area", "circumference"])
    ask = ask or rng.choice(["side", "side", "perimeter"])
    side = (PI * r ** 2).sqrt()
    if side is None:
        raise ItemError("side is not expressible exactly")
    key = side if ask == "side" else E(4) * side
    shown = {"radius": r, "diameter": E(2) * r,
             "area": PI * r ** 2, "circumference": E(2) * PI * r}[given]
    art = "an" if given == "area" else "a"
    want = "side length" if ask == "side" else "perimeter"
    stem = rng.choice([
        f"What is the {want} of a square that has the same area as a circle with "
        f"{art} {given} of {shown.plain()}?",
        f"A square and a circle have the same area. If the {given} of the circle is "
        f"{shown.plain()}, what is the {want} of the square?",
        f"A circle has {art} {given} of {shown.plain()}. What is the {want} of a square whose "
        f"area is equal to the area of this circle?",
    ])
    m = E(1) if ask == "side" else E(4)                  # one side, or four of them
    each = "" if ask == "side" else ", then multiplied by 4"
    pool = {
        "other_measure": Mis("gave the perimeter instead of one side" if ask == "side"
                             else "gave one side instead of the perimeter",
                             E(4) * side if ask == "side" else side),
        "equal_perimeter": Mis("made the square's perimeter equal to the circle's "
                               "circumference instead of making the areas equal",
                               PI * r / E(2) * m),
        "root_r_only": Mis(f"took the square root of r² but not of π{each}", PI * r * m),
        "circumference": Mis(f"used the circumference of the circle as the side{each}",
                             E(2) * PI * r * m),
    }
    if given in ("radius", "diameter"):
        pool["radius_as_side"] = Mis(f"used the radius as the side length{each}", r * m)
        pool["sqrt_pi_r"] = Mis(f"found the area as πr, forgetting to square the radius, and "
                                f"took the square root{each}", (PI * r).sqrt() * m)
    if given == "diameter":
        pool["diameter_as_radius"] = Mis("used the diameter as the radius", E(2) * key)
    if given == "circumference":
        pool["c_over_pi"] = Mis("took C ÷ π, the diameter, as the radius", E(2) * key)
    if given == "area":
        pool["root_r_only"] = Mis(f"took the square root of {(r ** 2).plain()} but not of "
                                  f"π{each}", PI * r * m)
        if ask == "side":
            pool["quarter_area"] = Mis("divided the area by 4, as if it were a perimeter",
                                       PI * r ** 2 / E(4))
    if ask == "perimeter":
        pool["circle_area"] = Mis("gave the area of the circle", PI * r ** 2)
    rationale = (f"The circle has area π({r.plain()})² = {(PI*r**2).plain()}; a square of that "
                 f"area has side {side.plain()}"
                 + (f", so its perimeter is {key.plain()}." if ask == "perimeter" else "."))
    P = {"kind": "equal_area_square_alt1", "r": float(r), "ask": ask}

    def looks_shared(mis):
        texts = [_radical_pi(v) for v in [key] + [x.value for x in mis]]
        return len(set(texts)) == 4 and [_look(t) for t in texts].count(_look(texts[0])) > 1

    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, places=None, max_den=4,
                                                text=_radical_pi, same_form=False,
                                                accept=looks_shared)
    choices, latex, reasons, letter = _assemble_radicals(key, mis, rng)
    return Item("GEO.circle.equal_area_square", "circle and square area", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# --------------------------------------------------- coord.leg_from_area_alt1

def leg_from_area_alt1(rng: random.Random, seed: int, *, fmt="mcq", dx=None, dy=None,
                       other=None, wrongs=None) -> Item:
    """coord.leg_from_area with wrong answers on both sides of the other leg."""
    gdx, gdy, gother = dx, dy, other
    for _ in range(200):
        dx, dy = (gdx, gdy) if gdx else (rng.randint(2, 9), rng.randint(2, 9))
        leg1 = E(1, 0, dx * dx + dy * dy)
        other = E(gother) if gother else E(rng.choice([6, 8, 10, 12, 14, 16, 18, 20, 24]))
        area = leg1 * other / E(2)
        if gdx:
            break
        if leg1.rad == 1 or area.coef.denominator != 1:
            continue
        break
    else:
        raise ItemError("no tidy leg/area pair found")
    P = {"kind": "leg_from_area_alt1", "dx": dx, "dy": dy, "other": float(other),
         "area": float(area)}
    x1, y1 = rng.randint(-7, 0), rng.randint(2, 5)
    x2, y2 = x1 + dx, y1 + dy
    key = other
    fig = coordinate_grid(min(x1, -8), max(x2 + 1, 8), 0, max(y2 + 2, 10),
                          segments=[((x1, y1), (x2, y2))])
    stem = (f"The line segment shown in the xy-plane represents one of the legs of a right "
            f"triangle. The area of this triangle is {area.plain()} square units. What is the "
            f"length, in units, of the other leg of this triangle?")
    rationale = (f"The drawn leg has length √({dx}² + {dy}²) = {leg1.plain()}. "
                 f"From A = ½(leg₁)(leg₂): leg₂ = 2({area.plain()})/{leg1.plain()} "
                 f"= {key.plain()}.")
    pool = {
        "no_doubling": Mis("divided the area by the drawn leg without doubling the area",
                           key / E(2)),
        "halved": Mis("halved the area instead of doubling it before dividing by the drawn "
                      "leg", key / E(4)),
        "run_plus_rise": Mis(f"took the drawn leg as {dx} + {dy}, the run plus the rise, "
                             f"instead of using the Pythagorean theorem",
                             E(2) * area / E(dx + dy)),
        "drawn_leg": Mis("gave the length of the drawn leg", leg1),
        "run": Mis("used the horizontal run as the drawn leg", E(2) * area / E(dx)),
        "rise": Mis("used the vertical rise as the drawn leg", E(2) * area / E(dy)),
        "area": Mis("gave the area of the triangle", area),
        "double_area": Mis("doubled the area but did not divide by the drawn leg",
                           E(2) * area),
        "quadrupled": Mis("multiplied the area by 4 instead of 2 before dividing by the "
                          "drawn leg", E(2) * key),
    }
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, places=None, max_den=12,
                                                text=lambda v: v.plain(), same_form=True)
    return _mcq("GEO.coord.leg_from_area", "right triangles in the plane", "hard", seed, stem,
                key, mis, rng, rationale, P, figure=fig)


# --------------------------------------------- measure.forward_easy1_alt1

def _flat_pool(shape: str, measure: str, d: dict) -> dict[str, Mis]:
    if shape == "square":
        s = E(d["s"])
        if measure == "area":
            return {
                "perimeter": Mis("found the perimeter instead of the area", E(4) * s),
                "double_side": Mis("doubled the side instead of squaring it", E(2) * s),
                "plus_two": Mis("added 2 to the side instead of squaring it", s + E(2)),
                "double_then_square": Mis("doubled the side, then squared it",
                                          (E(2) * s) ** 2),
                "square_perimeter": Mis("squared the perimeter", (E(4) * s) ** 2),
                "cube": Mis("cubed the side length instead of squaring it", s ** 3),
            }
        return {
            "area": Mis("found the area instead of the perimeter", s ** 2),
            "two_sides": Mis("added only two sides", E(2) * s),
            "three_sides": Mis("added only three sides", E(3) * s),
            "plus_four": Mis("added 4 to the side instead of multiplying it by 4", s + E(4)),
            "eight": Mis("counted each side twice, adding 8 sides", E(8) * s),
        }
    l, w = E(d["l"]), E(d["w"])
    if measure == "area":
        return {
            "add": Mis("added the dimensions instead of multiplying", l + w),
            "perimeter": Mis("found the perimeter instead of the area", E(2) * (l + w)),
            "square_width": Mis("squared the width instead of multiplying it by the length",
                                w ** 2),
            "three_sides": Mis("added three of the four sides", E(2) * l + w),
            "square_sum": Mis("squared the sum of the dimensions", (l + w) ** 2),
            "double": Mis("doubled the product", E(2) * l * w),
            "square_length": Mis("squared the length instead of multiplying it by the width",
                                 l ** 2),
        }
    return {
        "area": Mis("found the area instead of the perimeter", l * w),
        "half": Mis("added the two given sides only", l + w),
        "three_sides": Mis("added only three sides, leaving out one width", E(2) * l + w),
        "double_width": Mis("doubled the width only", E(2) * w),
        "square_width": Mis("treated the rectangle as a square on its width", E(4) * w),
        "square_length": Mis("treated the rectangle as a square on its length", E(4) * l),
        "four_sum": Mis("multiplied the sum of the length and width by 4 instead of 2",
                        E(4) * (l + w)),
    }


def flat_forward_easy1_alt1(rng: random.Random, seed: int, *, frame=None, dims=None,
                            fmt=None, wrongs=None) -> Item:
    """measure.forward_easy1 with named wrong answers on both sides of the key."""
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
        s = E(d["s"])
        key = s ** 2 if measure == "area" else E(4) * s
        f = "A = s²" if measure == "area" else "P = 4s"
        rationale = f"{f} with s = {d['s']} gives {key.plain()}."
    else:
        l, w = E(d["l"]), E(d["w"])
        key = l * w if measure == "area" else E(2) * (l + w)
        f = "A = lw" if measure == "area" else "P = 2(l + w)"
        rationale = f"{f} with l = {d['l']} and w = {d['w']} gives {key.plain()}."
    P = {"kind": "forward_easy1_alt1", "shape": shape, "measure": measure,
         "dims": {k: float(v) for k, v in d.items()}, "ask_coefficient": False,
         "approximate": False}
    pool = _flat_pool(shape, measure, d)
    template = f"GEO.{shape}.{measure}"
    if fmt == "spr":
        return Item(template, f"{shape} {measure}", "easy", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P, spr_mistakes=gridin_wrongs(key, pool))
    lean = (2, 1, 1, 3) if shape == "rectangle" else (1, 1, 1, 1)
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, whole=True, lean=lean)
    return _mcq(template, f"{shape} {measure}", "easy", seed, stem, key, mis, rng, rationale,
                P)


# --------------------------------------------- measure.inverse_easy1_alt1

INVERSE_WEIGHTS = (1, 4, 1, 1, 0.4, 0.4, 0.4)


def flat_inverse_easy1_alt1(rng: random.Random, seed: int, *, frame=None, answer=None,
                            known=None, fmt=None, wrongs=None) -> Item:
    """measure.inverse_easy1 with named wrong answers below the missing side as
    well as above it."""
    # the square frames (4 to 6) can offer only one wrong answer below a square
    # root, so they are drawn less often than the rectangles, and the one frame
    # whose missing side is the longer one more often (task 5 key spread)
    frame = rng.choices(range(len(INVERSE_FRAMES)), weights=INVERSE_WEIGHTS)[0] \
        if frame is None else frame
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
            "quarter_root": Mis("divided the area by 4 and then took the square root",
                                x / E(2)),
            "two_sides": Mis("found the side, then gave two sides added together", E(2) * x),
        }
        rationale = f"A = s², so s = √{area.plain()} = {x.plain()}."
        lean = (1, 1, 1, 1)
    else:
        k = E(known or rng.randint(*rk))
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
            "subtract_first": Mis("subtracted the known dimension from the area before "
                                  "dividing by it", (area - k) / k),
            "half_perimeter": Mis("treated the area as a perimeter, halving it and taking "
                                  "away the known side", area / E(2) - k),
        }
        rationale = f"A = lw, so the missing side is {area.plain()} ÷ {k.plain()} = {x.plain()}."
        lean = (0.3, 0.8, 1.5, 12)
    P = {"kind": "inverse_easy1_alt1", "shape": shape, "measure": "area", "unknown": unknown,
         "then_measure": None, "dims": {kk: float(v) for kk, v in dims.items()}}
    template = f"GEO.{shape}.area.inverse.{unknown}"
    if fmt == "spr":
        return Item(template, f"{shape} area", "easy", seed, stem, "spr", x, x.gridin(),
                    rationale, params=P, spr_mistakes=gridin_wrongs(x, pool))
    mis = pick(pool, wrongs) if wrongs else fair(x, pool, rng, whole=True, lean=lean)
    return _mcq(template, f"{shape} area", "easy", seed, stem, x, mis, rng, rationale, P)


# ------------------------------------------------------ similar.linear_alt1

def similar_linear_alt1(rng: random.Random, seed: int, *, presentation=None, ask=None,
                        unit=None, fmt="mcq", k=None, base=None, side=None, p1=None, sl=None,
                        wrongs=None) -> Item:
    """similar.linear with wrong answers below the scaled length as well as
    above it: an added scale factor or difference as well as the wrong powers."""
    presentation = presentation or rng.choice(["relation", "table", "two_sides", "rect_figure"])
    ask = ask or rng.choice(["perimeter", "side"])
    unit = unit or rng.choice(UNITS)
    a, b = rng.choice(TRIPLES)
    k = Fraction(k) if k else Fraction(rng.choice([2, 3, 4, 5, 6, 9, 10]))
    K = E(k)

    def powers(v: Exact, what: str) -> dict[str, Mis]:
        return {
            "square": Mis("scaled by the square of the ratio instead of the ratio", v * K * K),
            "cube": Mis("scaled by the cube of the ratio instead of the ratio", v * K ** 3),
            "down": Mis("divided by the ratio instead of multiplying", v / K),
            "unchanged": Mis(f"gave the {what} of the smaller figure unchanged", v),
            "plus_k": Mis(f"added the ratio {k} instead of multiplying by it", v + K),
        }

    figure = table = None
    tier = "easy"
    if presentation == "relation":
        base_perim = E(base) if base else E(rng.randint(4, 40) * k.denominator)
        key = base_perim * K
        stem = (f"Triangle {a} and triangle {b} are similar triangles, where side {a[0]}{a[1]} "
                f"and side {b[0]}{b[1]} are corresponding sides. If {b[0]}{b[1]} = "
                f"{'' if k == 1 else k}{a[0]}{a[1]} and the perimeter of triangle {a} is "
                f"{base_perim.plain()}, what is the perimeter of triangle {b}?")
        P = {"kind": "similar_linear_alt1", "scaled": float(base_perim), "k": float(k)}
        pool = powers(base_perim, "perimeter")
        pool["three_sides"] = Mis("scaled the perimeter, then multiplied by 3 for the "
                                  "three sides as well", base_perim * K * E(3))
        rationale = (f"Corresponding sides are in ratio {k}, so perimeters are too: "
                     f"{base_perim.plain()} × {k} = {key.plain()}.")
    elif presentation == "table":
        side_n = side or rng.randint(2, 20)
        p1 = E(p1) if p1 else E(rng.randint(2 * side_n + 1, 4 * side_n))
        p2 = p1 * K
        s1 = E(side_n)
        key = s1 * K
        stem = (f"The table gives the perimeters of similar triangles {a} and {b}, where side "
                f"{a[0]}{a[1]} corresponds to side {b[0]}{b[1]}. The length of {a[0]}{a[1]} is "
                f"{s1.plain()}. What is the length of {b[0]}{b[1]}?")
        table = [["", "Perimeter"], [f"Triangle {a}", p1.plain()], [f"Triangle {b}", p2.plain()]]
        P = {"kind": "similar_linear_alt1", "scaled": float(s1), "k": float(k)}
        pool = powers(s1, "side")
        pool["plus_perimeter"] = Mis("added the smaller triangle's perimeter to the given "
                                     "side", s1 + p1)
        pool["plus_difference"] = Mis("added the difference of the two perimeters to the "
                                      "given side", s1 + p2 - p1)
        rationale = (f"The perimeters give ratio {p2.plain()}/{p1.plain()} = {k}, so "
                     f"{b[0]}{b[1]} = {s1.plain()} × {k} = {key.plain()}.")
    elif presentation == "rect_figure":
        tier = "medium"
        sw = side or rng.randint(3, 9)
        sl = sl or sw * rng.randint(2, 3)
        bw = E(base) if base else E(sw) * K
        kk = bw / E(sw)
        key = E(sl) * kk
        # the parent's sentence is the official item's word for word, which practice
        # never serves (server/drill.py pinned), so the sibling words it its own way
        stem = (f"In the figure shown, rectangle ABCD is similar to rectangle QRST, where A, "
                f"B, C, and D correspond to Q, R, S, and T, respectively. What is the length, "
                f"in inches (in), of side AD?")
        P = {"kind": "similar_linear_alt1", "scaled": float(sl), "k": float(kk)}
        pool = {
            "down": Mis("used the ratio upside down", E(sl) / kk),
            "diff": Mis("added the difference of the marked sides instead of scaling",
                        E(sl) + bw - E(sw)),
            "unchanged": Mis("gave the corresponding side unchanged", E(sl)),
            "square": Mis("scaled by the square of the ratio", E(sl) * kk * kk),
            "marked": Mis("gave the marked side of the larger rectangle", bw),
            "product": Mis("multiplied the two marked sides instead of using their ratio",
                           E(sw) * bw),
            "times_marked": Mis("multiplied the side by the larger rectangle's marked side "
                                "instead of by the ratio", E(sl) * bw),
        }
        rationale = (f"The marked sides give ratio {bw.plain()}/{sw} = {kk.plain()}, so "
                     f"AD = {sl} × {kk.plain()} = {key.plain()}.")
        figure = two_rectangles(f"{bw.plain()} in", f"{sw} in", f"{sl} in")
    else:
        s1_n = side or rng.randint(3, 20)
        s1 = E(s1_n)
        s2 = s1 * K
        perim = E(base) if base else E(rng.randint(2 * s1_n + 1, 4 * s1_n))
        key = perim * K
        stem = (f"Triangle {a} is similar to triangle {b}, where {a[0]} corresponds to {b[0]} "
                f"and {a[1]} corresponds to {b[1]}. The length of side {a[0]}{a[1]} is "
                f"{s1.plain()}, and the perimeter of triangle {a} is {perim.plain()}. The length "
                f"of side {b[0]}{b[1]} is {s2.plain()}. What is the perimeter of triangle {b}?")
        P = {"kind": "similar_linear_alt1", "scaled": float(perim), "k": float(k)}
        pool = powers(perim, "perimeter")
        pool["plus_difference"] = Mis("added the difference of the two given sides to the "
                                      "perimeter instead of scaling it", perim + s2 - s1)
        pool["side_as_k"] = Mis("used the given side length as the scale factor", perim * s1)
        rationale = (f"The ratio is {s2.plain()}/{s1.plain()} = {k}, so the perimeter of {b} "
                     f"is {perim.plain()} × {k} = {key.plain()}.")
    mis = pick(pool, wrongs) if wrongs else fair(key, pool, rng, places=2)
    return _mcq("GEO.similar.linear", "similar figures", tier, seed, stem, key, mis, rng,
                rationale, P, figure=figure, table=table)


# ------------------------------------------------------- similar.area_alt2

def similar_area_alt2(rng: random.Random, seed: int, *, frame=None, k=None, area=None,
                      side=None, wrongs=None) -> Item:
    """similar.area_alt1 with its 'how many times' questions never offered a
    fraction (4.5 small tiles): halving the length ratio, a slip no student
    makes, is gone from that pool. Every other route is the parent's."""
    frame = rng.randrange(len(AREA_ALT_FRAMES)) if frame is None else frame
    mode, unit, text = AREA_ALT_FRAMES[frame]
    if mode == "up":
        k = Fraction(k or rng.choice([2, 3, 4, 5]))
        A = E(area or rng.randint(6, 80))
        key = A * E(k ** 2)
        stem = text(k, A.plain())
        pool = _wrong_powers(A, k, 2)
        pool["unchanged"] = Mis("gave the original area unchanged", A)
        pool["plus_ratio"] = Mis("added the scale factor to the area instead of multiplying "
                                 "by its square", A + E(k))
        pool["plus_area"] = Mis("added the original area to the scaled area",
                                A + A * E(k ** 2))
        rationale = f"Areas scale by the square of the ratio: {A.plain()} × {k}² = {key.plain()}."
        P = {"kind": "similar_area_alt2", "mode": "area_from_ratio", "base": float(A),
             "k": float(k)}
    elif mode == "down":
        m = k or rng.choice([10, 20, 25, 50])
        k = Fraction(1, m)
        step = m * m // math.gcd(m * m, 10)
        A = E(area or step * rng.randint(4, 40))
        if unit == "square feet" and not 100 <= float(A) <= 600:
            raise ItemError("keep the living room a realistic size")
        key = A * E(k ** 2)
        stem = text(m, A.plain())
        pool = _wrong_powers(A, k, 2)
        pool["unchanged"] = Mis("gave the actual area, which was given", A)
        pool["down"] = Mis(f"scaled in the wrong direction, multiplying by {m * m:,} instead "
                           f"of dividing", A / E(k ** 2))
        pool["plus_area"] = Mis("added the actual area to the scaled area",
                                A + A * E(k ** 2))
        rationale = (f"Lengths are multiplied by 1/{m}, so areas are multiplied by "
                     f"(1/{m})² = 1/{m * m}: {A.plain()} ÷ {m * m:,} = {num_text(key)}.")
        P = {"kind": "similar_area_alt2", "mode": "area_from_ratio", "base": float(A),
             "k": float(k)}
    elif mode == "ratio":
        k = Fraction(k or rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12]))
        key = E(k ** 2)
        stem = text(k, None)
        pool = {
            "linear": Mis("gave the length ratio instead of the area ratio", E(k)),
            "double": Mis("doubled the length ratio instead of squaring it", E(2 * k)),
            "cube": Mis("cubed the ratio as if it were a volume", E(k ** 3)),
            "four_k": Mis("multiplied the length ratio by 4, the number of sides",
                          E(4 * k)),
        }
        rationale = f"Area ratio is the square of the length ratio: {k}² = {key.plain()}."
        P = {"kind": "similar_area_alt2", "mode": "ratio_from_sides", "k": float(k)}
    else:
        k = Fraction(k or rng.choice([2, 3, 4, 5]))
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
        P = {"kind": "similar_area_alt2", "mode": "side_from_areas", "big_side": float(L),
             "k": float(k)}
    return _m2_mcq("GEO.similar.area", "similar figures", "medium", seed, stem, key, pool, rng,
                   rationale, P, wrongs, places=2)
