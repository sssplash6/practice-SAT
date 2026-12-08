"""Scenario-driven siblings, group T8 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics and difficulty label and takes its situation from the shared scenario library
(satbank/scenarios), one case per seed, as le2.coefficient_gridin_alt2 does.

  context.container_percent_alt2   shape (cylinder)   a new cylinder whose radius, height or both differ from a
                                                      real object's by a percent: its volume, or the factor k
                                                      (hard MCQ). Parent: special.py container_percent.
  expression.symbolic_volume_alt2  shape (cylinder)   a real cylindrical object redesigned with its height stated
                                                      in terms of its radius: V as an expression in r (hard MCQ).
                                                      Parent: special.py symbolic_volume (wave 2 of task 3); its
                                                      cylinder frame, which is the only one a cylinder case can
                                                      tell ("Suppose one tin is a right circular cylinder
                                                      whose height is ..."). The stated relation is the one
                                                      the case's own radius and height satisfy, so the object
                                                      is a real size.
  measure.forward_alt1             shape (any)        the area or perimeter of a real rectangle, the area or
                                                      circumference of a real circle, the volume or surface area of
                                                      a real box or cylinder (easy, medium and hard; MCQ and
                                                      grid-in, by the parent's own tiers). Parent: measure.py
                                                      forward (wave 2 of task 3), whose named pool this keeps; its
                                                      key sat on C on 55% of draws and never on A, so
                                                      traps_t5.fair takes three from both sides of the key.

The parent's key sat on B or C on 96% of draws (its wrong answers fall on fixed sides of the key) and two of its
names were true for one dimension only, so, as the task 5 corrected siblings do, the pool is wider (every entry a
named mistake that gives exactly its value, for the dimension this draw changes) and `traps_t5.fair` takes three
from both sides of the key, so each letter is the key 15% to 35% of the time.

The case's setup gives the object and its radius and height, drawn from the case's own ranges; the sentences
about the new cylinder and the question are this file's own. params carry `case` and every number the audit
needs; the audit never reads the case.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble_text
from ....scenarios import draw, fill, pick, units
from ....shapes import SHAPES, UNITS as SHAPE_UNITS, Unit as ShapeUnit, measure_phrase
from .measure import _forward_mistakes, _formula_text, _difficulty
from .special import _symbolic_names
from .traps_t5 import _mcq, fair

__all__ = ["container_percent_alt2", "symbolic_volume_alt2", "forward_alt1"]

WAVE = "s1"     # the scenario wave this template reads; never changes once shipped

# the key's place (how many named mistakes sit below it), measured over seeds 0 to 999 so each letter is the key
# 15% to 35% of the time
LEAN = (2.2, 1, 0.9, 1.3)


def _cyl(case) -> bool:
    return case.extra.get("shape") == "cylinder"


def _q(v) -> Fraction:
    return Fraction(str(v)) if isinstance(v, float) else Fraction(v)


def _tenths(v: Fraction) -> bool:
    return (v * 10).denominator == 1


def container_percent_alt2(rng: random.Random, seed: int, *, case_id=None, rA=None, h=None, pct=None, dim=None,
                           up=None, ask=None) -> Item:
    """A cylinder from the case, and a new one whose radius, height or both are p% greater or less."""
    case = pick(rng, "shape", upto=WAVE, where=lambda c: _cyl(c) and (case_id is None or c.id == case_id))
    pct = int(pct) if pct is not None else rng.choice([10, 20, 25, 30, 40, 50, 60, 75, 100])
    up = (rng.random() < 0.75) if up is None else up
    dim = dim or rng.choices(["radius", "height", "both"], weights=[5, 3, 2])[0]
    ask = ask or rng.choices(["volume", "times"], weights=[4, 1])[0]
    ratio = Fraction(100 + pct, 100) if up else Fraction(100 - pct, 100)
    if ratio <= 0:
        raise ItemError("a cylinder cannot shrink by 100% or more")
    r = _q(rA) if rA is not None else draw(rng, case, "radius")
    hh = _q(h) if h is not None else draw(rng, case, "height")
    er, eh = int(dim in ("radius", "both")), int(dim in ("height", "both"))
    rB, hB = r * ratio ** er, hh * ratio ** eh
    if not (_tenths(rB) and _tenths(hB)):
        raise ItemError("the new cylinder's dimensions would need more than one decimal place")
    rAx, hx, rBx, hBx = E(r), E(hh), E(rB), E(hB)
    vA, vB = PI * rAx ** 2 * hx, PI * rBx ** 2 * hBx
    if vA.coef.denominator != 1 or vB.coef.denominator != 1:
        raise ItemError("the parent's volumes are whole multiples of pi")
    factor = ratio ** (2 * er + eh)
    key = vB if ask == "volume" else E(factor)

    unit = case.roles["radius"].unit
    what = case.text["what"]
    more = "greater" if up else "less"
    change = {"radius": f"has the same height as {what}, but its radius is {pct}% {more} than the radius of {what}",
              "height": f"has the same radius as {what}, but its height is {pct}% {more} than the height of {what}",
              "both": f"has a radius and a height that are each {pct}% {more} than the radius and the height of "
                      f"{what}"}[dim]
    question = (f"What is the volume, in cubic {units.unit(unit).many}, of the new cylinder?" if ask == "volume"
                else f"The volume of the new cylinder is k times the volume of {what}. What is the value of k?")
    stem = f"{fill(case, 'setup', {'radius': r, 'height': hh})} A new cylinder {change}. {question}"

    word = {"radius": "radius", "height": "height", "both": "radius and height"}[dim]
    sign = 1 if up else -1
    p = Fraction(pct)
    if ask == "volume":
        rU, hU = r + sign * p * er, hh + sign * p * eh
        pool = {
            "A_dims": Mis(f"found the volume of {what} itself", vA),
            "vol_percent": Mis(f"applied the percent to the volume rather than to the {word}", vA * E(ratio))
            if er else None,
            "radius_only": Mis("applied the change to the radius only, leaving the height as it was",
                               vA * E(ratio ** 2)) if dim == "both" else None,
            "twice": Mis(f"applied the {pct}% change to the {word} twice", vB * E(factor)),
            "twice_volume": Mis(f"changed the {word} by {pct}% and then changed the volume by {pct}% as well",
                                vB * E(ratio)),
            "units": Mis(f"{'added' if up else 'subtracted'} {pct} {units.unit(unit).many} "
                         f"{'to' if up else 'from'} the {word} instead of changing {'them' if dim == 'both' else 'it'} "
                         f"by {pct}%", PI * E(rU) ** 2 * E(hU))
            # a slip a student would keep: the length added is no more than the length itself
            if 0 < rU <= 2 * r and 0 < hU <= 2 * hh else None,
            "two_r": Mis("multiplied the new radius by 2 instead of squaring it",
                         PI * E(2 * rB) * hBx) if rB != 2 else None,
            "diameter": Mis("used the new radius as the diameter, so halved it before squaring", vB / 4),
            "radius_as_diameter": Mis("used the diameter, twice the new radius, in place of the radius",
                                      vB * 4),
            "square_height": Mis("squared the new height instead of the new radius", PI * rBx * hBx ** 2),
        }
    else:
        two = 2 * er + eh
        pool = {
            "linear": Mis({"radius": "used the ratio of the radii without squaring it",
                           "both": "used the ratio of the dimensions once, as if only one had changed"}.get(dim, ""),
                          E(ratio)) if two != 1 else None,
            "square": Mis({"height": "squared the ratio as if the radius had changed",
                           "both": "squared the ratio for the radius but left the height unchanged"}.get(dim, ""),
                          E(ratio ** 2)) if two != 2 else None,
            "cube": Mis({"radius": "cubed the ratio as if the height had changed too",
                         "height": "cubed the ratio as if every dimension had changed"}.get(dim, ""),
                        E(ratio ** 3)) if two != 3 else None,
            "unchanged": Mis("left the volume unchanged", E(1)),
            "percent_times": Mis(f"{'added' if up else 'subtracted'} {pct}% once for each power of the "
                                 f"dimension instead of multiplying the ratios",
                                 E(1 + sign * two * p / 100)) if two > 1 and 1 + sign * two * p / 100 > 0 else None,
            "doubled": Mis({"radius": "multiplied the ratio of the radii by 2 instead of squaring it",
                            "both": "multiplied the ratio by 3 instead of cubing it"}.get(dim, ""),
                           E(two * ratio)) if two > 1 else None,
            "change_only": Mis("gave only the change in the volume as a multiple, leaving out the original volume",
                               E(abs(factor - 1))),
        }
    rationale = (f"Volume scales by {factor} here, so V = {vB.plain()}"
                 + (f" and k = {key.plain()}." if ask == "times" else "."))
    P = {"kind": "container_percent_alt2", "rA": float(r), "pct": pct, "h": float(hh), "dim": dim, "up": up,
         "ask": ask, "case": case.id}
    picked = fair(key, {k: m for k, m in pool.items() if m is not None}, rng,
                  places=0 if ask == "volume" else None, lean=LEAN)
    # the Item carries the parent's GEO name, as context.container_percent_alt1 and the task 5 siblings do
    return _mcq("GEO.context.container_percent", "cylinder volume", "hard", seed, stem, key, picked, rng,
                rationale, P)


# ========================================== expression.symbolic_volume_alt2

_RELATIONS = ["longer", "times", "shorter", "twice_plus"]


def symbolic_volume_alt2(rng: random.Random, seed: int, *, case_id=None, r=None, h=None, relation=None) -> Item:
    """A cylinder case's object, its height stated in terms of its radius: which expression is its volume?"""
    case = pick(rng, "shape", upto=WAVE, where=lambda c: _cyl(c) and (case_id is None or c.id == case_id))
    relation = relation or rng.choice(_RELATIONS)
    r = _q(r) if r is not None else draw(rng, case, "radius")
    h = _q(h) if h is not None else draw(rng, case, "height")
    # the constant c that makes the stated relation true of this real radius and height
    c = {"longer": h - r, "times": h / r if r else 0, "shorter": 2 * r - h, "twice_plus": h - 2 * r}[relation]
    if c.denominator != 1 or not 2 <= c <= 40:
        raise ItemError("this object's radius and height do not fit the relation with a whole constant")
    c = int(c)
    many = units.unit(case.roles["radius"].unit).many
    phrase = {"longer": f"{c} {many} longer than the radius",
              "times": f"{c} times the radius",
              "shorter": f"{c} {many} shorter than twice the radius",
              "twice_plus": f"{c} {many} more than twice the radius"}[relation]
    named = _symbolic_names("cylinder", relation, c)
    key, key_fn = {
        "longer": (f"V = πr³ + {c}πr²", lambda x: math.pi * x * x * (x + c)),
        "times": (f"V = {c}πr³", lambda x: math.pi * x * x * (c * x)),
        "shorter": (f"V = 2πr³ - {c}πr²", lambda x: math.pi * x * x * (2 * x - c)),
        "twice_plus": (f"V = 2πr³ + {c}πr²", lambda x: math.pi * x * x * (2 * x + c)),
    }[relation]
    wrong_pool = {
        "times": (f"V = {c}πr³", named["times"], lambda x: c * math.pi * x ** 3),
        "no_square": (f"V = πr² + {c}πr", named["no_square"], lambda x: math.pi * x * x + c * math.pi * x),
        "doubled": ("V = π(2r)³", named["doubled"], lambda x: math.pi * (2 * x) ** 3),
        "minus": (f"V = πr³ - {c}πr²", named["minus"], lambda x: math.pi * x ** 3 - c * math.pi * x * x),
        "const": (f"V = πr² + {c}", named["const"], lambda x: math.pi * x * x + c),
    }
    what = case.text["what"]
    stem = (f"{case.actor[:1].upper()}{case.actor[1:]} {case.scene}. Suppose {what} is a right "
            f"circular cylinder whose height is {phrase}. Which of the following expresses the volume V, in "
            f"cubic {many}, of {what}, where r is the radius, in {many}?")
    # an option that is a different expression but the same function is a second right answer (the parent's
    # probe): π(2r)³ is 8πr³, the key when the height is 8 times the radius
    probe = (2.0, 3.0, 5.0, 7.0)
    pool = {k: Mis(why, txt) for k, (txt, why, fn) in wrong_pool.items()
            if any(abs(fn(x) - key_fn(x)) > 1e-12 * abs(key_fn(x)) for x in probe)}
    order = list(pool)
    rng.shuffle(order)
    if relation in ("shorter", "twice_plus"):
        # beside "k more (or less) than twice the radius" the key was the only option holding both a 2 and k,
        # so form alone marked it (blind solve, meeting 2026-12-07): two of the three wrong answers now come
        # from mistakes that keep both, the third from the parent's pool
        sg, op = ("+", "-") if relation == "shorter" else ("-", "+")
        inner = f"2r {'-' if relation == 'shorter' else '+'} {c}"
        alike = {
            "sign": (f"V = 2πr³ {sg} {c}πr²", f"{'added' if relation == 'shorter' else 'subtracted'} {c} "
                     f"instead of {'subtracting' if relation == 'shorter' else 'adding'} it",
                     lambda x: 2 * math.pi * x ** 3 + (1 if sg == '+' else -1) * c * math.pi * x * x),
            "no_distribute": (f"V = 2πr³ {op} {c}", f"multiplied only the 2r by πr² and then "
                              f"{'subtracted' if op == '-' else 'added'} {c}",
                              lambda x: 2 * math.pi * x ** 3 + (1 if op == '+' else -1) * c),
            "double_sum": (f"V = 2πr³ {op} {2 * c}πr²", f"read the height as twice (r {op} {c}) instead of "
                           f"{inner}", lambda x: 2 * math.pi * x * x * (x + (1 if op == '+' else -1) * c)),
            "pi_r": (f"V = 2πr² {op} {c}πr", f"multiplied the height {inner} by πr instead of by πr²",
                     lambda x: math.pi * x * (2 * x + (1 if op == '+' else -1) * c)),
        }
        alike = {k: Mis(why, txt) for k, (txt, why, fn) in alike.items()
                 if any(abs(fn(x) - key_fn(x)) > 1e-12 * abs(key_fn(x)) for x in probe)}
        two = rng.sample(sorted(alike), 2)
        pool = {**{k: alike[k] for k in two}, **pool}
        order = two + order
    rationale = (f"The height is {phrase}, so substituting it into V = πr²h and expanding gives {key}.")
    P = {"kind": "symbolic_volume_alt2", "c": c, "relation": relation, "solid": "cylinder", "case": case.id,
         "r": float(r), "h": float(h)}
    choices, reasons, letter = assemble_text(key, [pool[k] for k in order], rng)
    return Item("GEO.expression.symbolic_volume", "cylinder volume", "hard", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)


# ===================================================== measure.forward_alt1

_SHAPE_OF = {"rectangle": ("rectangle", ("area", "perimeter")),
             "rectangular prism": ("rect_prism", ("volume", "surface_area")),
             "circle": ("circle", ("area", "circumference")),
             "cylinder": ("cylinder", ("volume", "surface_area"))}
_ROLE_DIM = {"length": "l", "width": "w", "height": "h", "radius": "r"}
LEAN_FORWARD = (3.2, 1, 0.6, 1.1)


def _shape_unit(name: str) -> ShapeUnit:
    """The shapes module's unit for a case's unit (its abbreviation is not printed: style "words")."""
    for u in SHAPE_UNITS:
        if u.noun == name:
            return u
    one = units.unit(name)
    return ShapeUnit(one.one, "mm" if name == "millimeter" else "", one.many)


def _forward_more(shape_key: str, measure: str, d: dict) -> dict:
    """Named mistakes that land above the key, where the parent's pool has few or none (a key the largest
    option on most draws is found without the mathematics). Each gives exactly its value."""
    more = {}
    if shape_key == "rectangle" and measure == "perimeter":
        more["four_sum"] = Mis("multiplied the sum of the length and the width by 4 instead of by 2",
                               E(4) * (d["l"] + d["w"]))
    elif shape_key == "rect_prism":
        edges = sorted((d["l"], d["w"], d["h"]), key=float)
        if measure == "volume":
            more["cube_longest"] = Mis("cubed the longest edge, as if the box were a cube", edges[2] ** 3)
        else:
            more["six_largest"] = Mis("used the largest face for all six faces", E(6) * edges[2] * edges[1])
    elif shape_key == "circle" and measure == "area":
        more["c_times_r"] = Mis("multiplied the circumference by the radius instead of by half the radius",
                                E(2) * PI * d["r"] ** 2)
    elif shape_key == "cylinder" and measure == "surface_area":
        r2 = E(2) * d["r"]
        more["diameter_sa"] = Mis("used the diameter in place of the radius", E(2) * PI * r2 ** 2
                                  + E(2) * PI * r2 * d["h"])
    return more


def forward_alt1(rng: random.Random, seed: int, *, case_id=None, measure=None, fmt=None) -> Item:
    """A measure of a real object from the shape cases, its sizes drawn from the case's ranges."""
    case = pick(rng, "shape", upto=WAVE, where=lambda c: c.extra.get("shape") in _SHAPE_OF
                and (case_id is None or c.id == case_id))
    key_shape, measures = _SHAPE_OF[case.extra["shape"]]
    shape = SHAPES[key_shape]
    measure = measure or rng.choice(measures)
    # the format is fixed by the seed alone (its own stream), so a grid-in seed redraws until it lands on a
    # measure a grid can take (a rectangle or a box): the parent's grid-in shapes stay within reach
    fmt = fmt or ("spr" if random.Random(f"measure.forward_alt1#{seed}").random() < 0.25 else "mcq")
    vals = {role: draw(rng, case, role) for role in case.roles}
    dims = {_ROLE_DIM[role]: E(v) for role, v in vals.items()}
    key = shape.measures[measure](dims)
    if key.coef.denominator != 1:
        raise ItemError("the parent's measures are whole numbers (or whole multiples of pi)")
    unit = _shape_unit(case.roles[next(iter(case.roles))].unit)
    if measure == "surface_area":
        # an aquarium, a planter or a trench may be open at the top, so the stem says which faces count
        # (blind solve, meeting 2026-12-07); the measure is the parent's, every face
        faces = "all six faces of" if key_shape == "rect_prism" else "both circular ends and the curved side of"
        noun = measure_phrase(measure, unit).replace("the surface area", "the total surface area", 1)
        stem = f"{fill(case, 'setup', vals)} What is {noun} of {faces} {case.text['what']}?"
    else:
        stem = f"{fill(case, 'setup', vals)} What is {measure_phrase(measure, unit)} of {case.text['what']}?"
    detail = ", ".join(f"{k} = {v.plain()}" for k, v in dims.items())
    rationale = f"{_formula_text(shape.key, measure)} with {detail} gives {key.plain()}."
    P = {"kind": "measure_forward_alt1", "shape": shape.key, "measure": measure,
         "dims": {k: float(v) for k, v in dims.items()}, "ask_coefficient": False, "approximate": False,
         "case": case.id}
    template = f"GEO.{shape.key}.{measure}.forward"        # the parent's Item name for this shape and measure
    skill = f"{shape.short} {measure.replace('_', ' ')}"
    tier = _difficulty(shape, measure)
    pool = {k: m for k, m in _forward_mistakes(shape.key, measure, dims).items() if m is not None}
    pool.update({k: m for k, m in _forward_more(shape.key, measure, dims).items() if k not in pool})
    if fmt == "spr":
        if not key.is_rational or len(key.gridin()) > 6:
            raise ItemError("grid-in answers must be enterable as digits")
        from ..kit import gridin_wrongs
        return Item(template, skill, tier, seed, stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_wrongs(key, pool))
    picked = fair(key, pool, rng, places=None, max_den=1, lean=LEAN_FORWARD)
    return _mcq(template, skill, tier, seed, stem, key, picked, rng, rationale, P)
