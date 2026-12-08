"""Circles in a situation: wording siblings and the easy tier (math wave m1).

Each `_alt` template here asks exactly what its original in supply.py or
arc.py asks, with the original's named wrong answers and difficulty, but puts
the circle somewhere a student has seen one: a garden bed, a wheel, a pizza, a
sprinkler, an orbit. The `_easy` templates are one-step items modelled on the
official easy items (set 1): a quarter or a sixth of a circumference, and a
radius read straight off an equation in standard form.

Nothing here calls a helper the originals call, so no original's draws can
move: the pools are copied, not shared, and every rng call is local.
"""

from __future__ import annotations

import random
from fractions import Fraction as F

from ....exact import E, PI
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..figures import circle_with_points
from ..render import num, pi_style, standard_equation

__all__ = ["radius_from_circumference_alt1", "radius_from_circumference_alt2",
           "diameter_from_area_alt1", "diameter_from_area_alt2", "sector_alt1",
           "arc_easy1", "equation_read_easy1", "radius_from_circumference_easy1"]


def _pick(rng: random.Random, sites):
    """One situation and one of its nouns, with the noun's own size range.

    A noun may carry a fourth number, a step: large radii come in tens, so an
    easy area item asks for the square root of 152,100 and not of 154,449.
    """
    site = rng.choice(sites)
    noun, lo, hi, *step = rng.choice(site["nouns"])
    return site, noun, rng.randrange(lo, hi + 1, step[0] if step else 1)


def _a(noun: str) -> str:
    vowel = noun[0] in "aeiou" and not noun.startswith("uni")
    return ("an " if vowel else "a ") + noun


# =========================================== radius from a circumference (easy)

def _radius_pool(r: int) -> list[Mis]:
    """The original's three wrong answers (supply.radius_from_circumference)."""
    return [
        Mis("used the diameter as the radius", E(2 * r)),
        Mis("halved the radius a second time", E(F(r, 2))),
        Mis("squared the radius as though using area", E(r * r)),
    ]


# Things described by their size: "X has a circumference of ...".
RADIUS_DESCRIBED = [
    {"unit": "feet", "nouns": (("flower bed", 3, 20), ("herb garden", 3, 15),
                               ("vegetable plot", 5, 25)),
     "say": lambda n, c, u: (f"A circular {n} in a community garden has a circumference of "
                             f"{num(c)}π {u}. What is the radius, in {u}, of the {n}?")},
    {"unit": "inches", "nouns": (("bicycle wheel", 10, 14), ("wheelchair wheel", 10, 13),
                                 ("unicycle wheel", 8, 12)),
     "say": lambda n, c, u: (f"The circumference of {_a(n)} is {num(c)}π {u}. What is the "
                             f"radius of the wheel, in {u}?")},
    {"unit": "centimeters", "nouns": (("petri dish", 3, 8), ("glass beaker", 2, 7),
                                      ("graduated cylinder", 1, 4)),
     "say": lambda n, c, u: (f"In a science lab, the rim of {_a(n)} is a circle with a "
                             f"circumference of {num(c)}π {u}. What is the radius, in {u}, of "
                             f"the rim?")},
    {"unit": "meters", "nouns": (("corn field", 100, 400), ("wheat field", 100, 400),
                                 ("soybean field", 100, 400)),
     "say": lambda n, c, u: (f"A center-pivot irrigation system waters a circular {n} that "
                             f"has a circumference of {num(c)}π {u}. What is the radius, in "
                             f"{u}, of the {n}?")},
    {"unit": "inches", "nouns": (("stained-glass window", 12, 36), ("mosaic", 10, 30),
                                 ("wall clock", 6, 15)),
     "say": lambda n, c, u: (f"An artist makes a circular {n} with a circumference of {num(c)}π "
                             f"{u}. What is the radius, in {u}, of the {n}?")},
    {"unit": "feet", "nouns": (("water tank", 5, 30), ("grain silo", 8, 25),
                               ("storage tank", 5, 30)),
     "say": lambda n, c, u: (f"The base of a cylindrical {n} is a circle, and the "
                             f"circumference of the base is {num(c)}π {u}. What is the radius, in "
                             f"{u}, of the base?")},
]

# Things measured by going once around them.
RADIUS_TRAVELLED = [
    {"unit": "feet", "nouns": (("flower bed", 3, 15), ("koi pond", 4, 15),
                               ("sandbox", 3, 8)),
     "say": lambda n, c, u: (f"A landscaper puts edging once around the outside of a "
                             f"circular {n}. The edging is {num(c)}π {u} long and does not "
                             f"overlap. What is the radius, in {u}, of the {n}?")},
    {"unit": "meters", "nouns": (("pond", 5, 60), ("reflecting pool", 5, 30),
                                 ("fountain", 3, 12)),
     "say": lambda n, c, u: (f"A path runs along the edge of a circular {n}. Walking once "
                             f"around the {n} on this path covers a distance of {num(c)}π {u}. "
                             f"What is the radius, in {u}, of the {n}?")},
    {"unit": "inches", "nouns": (("cake", 4, 8), ("hatbox", 5, 10), ("drum", 6, 12)),
     "say": lambda n, c, u: (f"A ribbon that is {num(c)}π {u} long wraps exactly once around the "
                             f"side of a round {n}. What is the radius, in {u}, of the {n}?")},
    {"unit": "inches", "nouns": (("tractor tire", 20, 40), ("wagon wheel", 8, 20),
                                 ("bicycle wheel", 12, 14)),
     "say": lambda n, c, u: (f"In one full turn, {_a(n)} rolls without slipping and moves "
                             f"forward {num(c)}π {u}. What is the radius, in {u}, of the {n}?")},
    {"unit": "feet", "nouns": (("horse corral", 20, 60), ("dog run", 10, 30),
                               ("sheep pen", 15, 40)),
     "say": lambda n, c, u: (f"A rancher builds a fence that goes exactly once around a "
                             f"circular {n}. The fence is {num(c)}π {u} long. What is the radius, "
                             f"in {u}, of the {n}?")},
    {"unit": "kilometers", "nouns": (("satellite", 6600, 8000),
                                     ("weather satellite", 6800, 8000)),
     "say": lambda n, c, u: (f"{_a(n).capitalize()} moves in a circular orbit around the "
                             f"center of Earth. In one complete orbit, it travels {num(c)}π "
                             f"{u}. What is the radius, in {u}, of the orbit?")},
]


def _radius(name: str, kind: str, sites, rng: random.Random, seed: int) -> Item:
    site, noun, r = _pick(rng, sites)
    unit = site["unit"]
    key = E(r)
    return Item(
        name, "circle circumference", "easy", seed,
        site["say"](noun, 2 * r, unit),
        "spr", key, key.gridin(),
        f"Since C = 2πr, dividing {num(2 * r)}π by 2π gives r = {num(r)}.",
        params={"kind": kind, "pi_coefficient": 2 * r},
        spr_mistakes=gridin_mistakes(key, _radius_pool(r)),
    )


def radius_from_circumference_alt1(rng: random.Random, seed: int) -> Item:
    return _radius("circles.radius_from_circumference_alt1",
                   "circles_supply_radius_alt1", RADIUS_DESCRIBED, rng, seed)


def radius_from_circumference_alt2(rng: random.Random, seed: int) -> Item:
    return _radius("circles.radius_from_circumference_alt2",
                   "circles_supply_radius_alt2", RADIUS_TRAVELLED, rng, seed)


# =============================================== diameter from an area (easy)

def _diameter_pool(r: int) -> list[Mis]:
    """The original's three wrong answers (supply.diameter_from_area)."""
    return [
        Mis("gave the radius instead of the diameter", E(r)),
        Mis("doubled r² instead of r", E(2 * r * r)),
        Mis("used the area coefficient as the diameter", E(r * r)),
    ]


AREA_DESCRIBED = [
    {"unit": "feet", "nouns": (("rug", 2, 7), ("area rug", 3, 7), ("braided rug", 2, 5)),
     "say": lambda n, a, u: (f"A circular {n} covers {num(a)}π square {u} of floor. What is the "
                             f"diameter, in {u}, of the {n}?")},
    {"unit": "inches", "nouns": (("dining table", 18, 32), ("kitchen table", 15, 24),
                                 ("conference table", 24, 36)),
     "say": lambda n, a, u: (f"The top of a round {n} has an area of {num(a)}π square {u}. "
                             f"What is the diameter of the tabletop, in {u}?")},
    {"unit": "meters", "nouns": (("koi pond", 2, 8), ("garden pond", 2, 10),
                                 ("fishpond", 3, 12)),
     "say": lambda n, a, u: (f"The surface of a circular {n} has an area of {num(a)}π square "
                             f"{u}. What is the diameter, in {u}, of the {n}?")},
    {"unit": "millimeters", "nouns": (("coin", 8, 22), ("medal", 15, 40), ("token", 10, 16)),
     "say": lambda n, a, u: (f"A commemorative {n} has a circular face with an area of "
                             f"{num(a)}π square {u}. What is the diameter, in {u}, of the "
                             f"{n}?")},
    {"unit": "feet", "nouns": (("trampoline", 4, 8), ("wading pool", 3, 8), ("hot tub", 3, 5)),
     "say": lambda n, a, u: (f"At a recreation center, the top surface of a circular {n} "
                             f"has an area of {num(a)}π square {u}. What is the diameter, in {u}, "
                             f"of the {n}?")},
    {"unit": "centimeters", "nouns": (("telescope mirror", 10, 200, 5),
                                      ("satellite dish", 30, 150, 5)),
     "say": lambda n, a, u: (f"The reflecting surface of a circular {n} has an area of "
                             f"{num(a)}π square {u}. What is the diameter, in {u}, of the "
                             f"{n}?")},
    {"unit": "meters", "nouns": (("helicopter landing pad", 4, 20),
                                 ("school playground", 2, 12)),
     "say": lambda n, a, u: (f"The circle painted on {_a(n)} encloses an area of {num(a)}π "
                             f"square {u}. What is the diameter, in {u}, of the circle?")},
    {"unit": "inches", "nouns": (("porthole", 5, 12), ("skylight", 10, 30),
                                 ("round window", 8, 24), ("rose window", 24, 60)),
     "say": lambda n, a, u: (f"The glass in a circular {n} has an area of {num(a)}π square "
                             f"{u}. What is the diameter, in {u}, of the glass?")},
    {"unit": "centimeters", "nouns": (("drumhead", 15, 40), ("cymbal", 15, 30)),
     "say": lambda n, a, u: (f"In a music store, a circular {n} has a playing surface with an "
                             f"area of {num(a)}π square {u}. What is the diameter, in {u}, of "
                             f"the {n}?")},
]

AREA_COVERED = [
    {"unit": "meters", "nouns": (("algae", 10, 150, 5), ("duckweed", 10, 100, 5)),
     "say": lambda n, a, u: (f"A research team finds that a circular patch of {n} covers "
                             f"{num(a)}π square {u} of a lake's surface. What is the "
                             f"diameter, in {u}, of the patch?")},
    {"unit": "feet", "nouns": (("tent", 8, 30), ("pavilion", 10, 40)),
     "say": lambda n, a, u: (f"A circular {n} at a county fair covers {num(a)}π square {u} "
                             f"of ground. What is the diameter, in {u}, of the {n}?")},
    {"unit": "meters", "nouns": (("riding arena", 10, 40), ("show ring", 8, 20)),
     "say": lambda n, a, u: (f"Workers spread sand evenly over the whole floor of a circular "
                             f"{n}, covering an area of {num(a)}π square {u}. What is the "
                             f"diameter, in {u}, of the {n}?")},
    {"unit": "meters", "nouns": (("field", 100, 400, 5), ("pasture", 100, 300, 5)),
     "say": lambda n, a, u: (f"A center-pivot sprinkler on a farm waters a circular region "
                             f"of a {n}. The region it waters has an area of {num(a)}π "
                             f"square {u}. What is the diameter, in {u}, of this region?")},
    {"unit": "feet", "nouns": (("mural", 3, 12), ("medallion", 2, 6)),
     "say": lambda n, a, u: (f"A painter uses exactly enough paint to cover a circular {n} "
                             f"with an area of {num(a)}π square {u}. What is the diameter, in "
                             f"{u}, of the {n}?")},
    {"unit": "feet", "nouns": (("hot tub", 3, 5), ("wading pool", 3, 8), ("fountain", 4, 10)),
     "say": lambda n, a, u: (f"A cover is cut to fit exactly over a circular {n}, using "
                             f"{num(a)}π square {u} of material with none left over. What is "
                             f"the diameter, in {u}, of the {n}?")},
    {"unit": "inches", "nouns": (("pizza", 6, 10), ("pie", 4, 6), ("tortilla", 3, 6)),
     "say": lambda n, a, u: (f"A recipe makes a round {n} whose top has an area of {num(a)}π "
                             f"square {u}. What is the diameter, in {u}, of the {n}?")},
    {"unit": "feet", "nouns": (("stage", 3, 10), ("dance floor", 4, 12)),
     "say": lambda n, a, u: (f"A spotlight shining straight down lights a circular region "
                             f"of the {n} with an area of {num(a)}π square {u}. What is the "
                             f"diameter, in {u}, of the lighted region?")},
    {"unit": "yards", "nouns": (("lawn", 5, 30), ("playing field", 20, 50)),
     "say": lambda n, a, u: (f"A groundskeeper spreads grass seed over all of a circular "
                             f"{n}, an area of {num(a)}π square {u}. What is the diameter, "
                             f"in {u}, of the {n}?")},
]


def _diameter(name: str, kind: str, sites, rng: random.Random, seed: int) -> Item:
    site, noun, r = _pick(rng, sites)
    unit = site["unit"]
    key = E(2 * r)
    return Item(
        name, "area of circles", "easy", seed,
        site["say"](noun, r * r, unit),
        "spr", key, key.gridin(),
        f"From A = πr², r² = {num(r * r)}, so r = {num(r)} and the diameter is "
        f"{num(2 * r)}.",
        params={"kind": kind, "area_pi_coefficient": r * r},
        spr_mistakes=gridin_mistakes(key, _diameter_pool(r)),
    )


def diameter_from_area_alt1(rng: random.Random, seed: int) -> Item:
    return _diameter("circles.diameter_from_area_alt1", "circles_supply_diameter_alt1",
                     AREA_DESCRIBED, rng, seed)


def diameter_from_area_alt2(rng: random.Random, seed: int) -> Item:
    return _diameter("circles.diameter_from_area_alt2", "circles_supply_diameter_alt2",
                     AREA_COVERED, rng, seed)


# ========================================================= sectors (medium)

def _sector_area_pool(r, frac, whole, area) -> list[Mis]:
    """The original's wrong answers for a sector's area (arc.sector)."""
    return [
        Mis("found the arc length, not the sector area", E(2) * PI * r * E(frac)),
        Mis("found the area of the whole circle", whole),
        Mis("forgot to square the radius", PI * r * E(frac)),
        Mis("used the diameter in place of the radius", PI * (E(2) * r) ** 2 * E(frac)),
        Mis("used 180 degrees for a whole circle", area * E(2)),
    ]


def _sector_angle_pool(key, r, frac) -> list[Mis]:
    """The original's wrong answers for a sector's central angle (arc.sector)."""
    return [
        Mis("did not square the radius when finding the whole circle's area", key * r),
        Mis("divided by the circumference instead of by the area", key * r / E(2)),
        Mis("used 180 degrees for a whole circle", key / E(2)),
        Mis("compared the circle with the sector instead of the sector with the circle",
            E(360) / E(frac) / E(1)),
        Mis("subtracted the sector's share from 360 degrees", E(360) - key),
    ]


# Every stem names the radius as "a radius of" and, when the angle is wanted,
# the area as "an area of" -- the wording option_check reads.
SECTORS = [
    {"unit": "feet", "r": (5, 30), "angles": (45, 60, 72, 90, 120, 135, 150, 180, 240, 270),
     "area": lambda r, t, u: (f"A lawn sprinkler sprays water over a region shaped like a "
                              f"sector of a circle. The sector has a radius of {r} {u} and "
                              f"a central angle of {t}°. What is the area, in square {u}, "
                              f"of the region the sprinkler waters?"),
     "angle": lambda r, a, u: (f"A lawn sprinkler waters a region shaped like a sector of a "
                               f"circle with a radius of {r} {u}. The region has an area of "
                               f"{a} square {u}. What is the measure, in degrees, of the "
                               f"central angle of the region?")},
    {"unit": "inches", "r": (5, 9), "angles": (30, 36, 40, 45, 60, 72, 90, 120),
     "area": lambda r, t, u: (f"A round pizza with a radius of {r} {u} is cut into slices. "
                              f"One slice is a sector with a central angle of {t}°. What "
                              f"is the area, in square {u}, of the top of this slice?"),
     "angle": lambda r, a, u: (f"A round pizza has a radius of {r} {u}. The top of one "
                               f"slice, a sector of the pizza, has an area of {a} square "
                               f"{u}. What is the measure, in degrees, of the central angle "
                               f"of the slice?")},
    {"unit": "centimeters", "r": (3, 8),
     "angles": (18, 36, 45, 54, 72, 90, 108, 120, 144, 180, 216),
     "area": lambda r, t, u: (f"In a circle graph with a radius of {r} {u}, the sector for "
                              f"students who walk to school has a central angle of {t}°. "
                              f"What is the area, in square {u}, of this sector?"),
     "angle": lambda r, a, u: (f"A circle graph in a school report has a radius of {r} {u}. "
                               f"The sector for students who bike to school has an area of "
                               f"{a} square {u}. What is the measure, in degrees, of the "
                               f"central angle of this sector?")},
    {"unit": "meters", "r": (10, 40), "angles": (30, 45, 60, 72, 90, 120, 135, 150, 180),
     "area": lambda r, t, u: (f"A security camera can see a region of a parking lot shaped "
                              f"like a sector of a circle. The region has a radius of {r} "
                              f"{u} and a central angle of {t}°. What is the area, in "
                              f"square {u}, of the region the camera can see?"),
     "angle": lambda r, a, u: (f"A security camera can see a region of a parking lot shaped "
                               f"like a sector of a circle with a radius of {r} {u}. The "
                               f"region has an area of {a} square {u}. What is the measure, "
                               f"in degrees, of the central angle of the region?")},
    {"unit": "inches", "r": (7, 12), "angles": (90, 108, 120, 135, 144, 150, 160, 180),
     "area": lambda r, t, u: (f"When fully opened, a paper fan forms a sector of a circle "
                              f"with a radius of {r} {u} and a central angle of {t}°. What "
                              f"is the area, in square {u}, of the open fan?"),
     "angle": lambda r, a, u: (f"When fully opened, a paper fan forms a sector of a circle "
                               f"with a radius of {r} {u} and an area of {a} square {u}. "
                               f"What is the measure, in degrees, of the central angle of "
                               f"the open fan?")},
]


def sector_alt1(rng: random.Random, seed: int) -> Item:
    """arc.sector in a situation: the slice, not the crust, and the angle back."""
    site = rng.choice(SECTORS)
    unit = site["unit"]
    theta = rng.choice(site["angles"])
    r = E(rng.randint(*site["r"]))
    ask = rng.choice(["area", "area", "angle"])
    fmt = "spr" if rng.random() < 0.3 else "mcq"
    frac = F(theta, 360)
    whole = PI * r ** 2
    area = whole * E(frac)
    if ask == "area":
        key = area
        mistakes = _sector_area_pool(r, frac, whole, area)
        stem = site["area"](r.plain(), theta, unit)
        rationale = (f"The sector is {theta}/360 of the circle, whose area is "
                     f"{whole.plain()}, so the sector has area {key.plain()}.")
    else:
        key = E(theta)
        mistakes = _sector_angle_pool(key, r, frac)
        stem = site["angle"](r.plain(), area.plain(), unit)
        rationale = (f"The whole circle has area {whole.plain()}, so the sector is "
                     f"{frac.numerator}/{frac.denominator} of it and its central angle is "
                     f"{theta} degrees.")
    P = {"kind": "circles_sector_alt1", "r": float(r), "theta": theta, "ask": ask,
         "area": float(area)}
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("an area with pi in it cannot be entered in a grid-in")
        return Item("circles.sector_alt1", "sector area", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, mistakes))
    choices, latex, reasons, letter = assemble(key, mistakes, rng, fmt_value=pi_style("back"))
    return Item("circles.sector_alt1", "sector area", "medium", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ===================================================== an easy arc (set 1, 1.1)

# A sixth, an eighth, a fifth, a quarter, a third: one multiplication.
EASY_ANGLES = (30, 45, 60, 72, 90, 120)
EASY_PAIRS = (("A", "B"), ("A", "C"), ("P", "Q"), ("R", "S"), ("M", "N"), ("J", "K"))

# (unit, circumference range, stem). Every circumference is given as a whole
# number of units and every arc asked for is the shorter one.
EASY_ARCS = [
    ("meters", (200, 800),
     lambda c, t, u: (f"Two water stations are on a circular running track that has a "
                      f"circumference of {c} {u}. The central angle between the two "
                      f"stations measures {t}°. What is the length, in {u}, of the shorter "
                      f"arc of the track between the stations?")),
    ("feet", (150, 600),
     lambda c, t, u: (f"A Ferris wheel has a circumference of {c} {u}. Two of its cars are "
                      f"separated by a central angle of {t}°. What is the distance, in {u}, "
                      f"between the two cars measured along the shorter arc of the wheel?")),
    ("inches", (36, 60),
     lambda c, t, u: (f"A round pizza has a circumference of {c} {u}. One slice of the pizza "
                      f"has a central angle of {t}°. What is the length, in {u}, of the "
                      f"crust along the edge of this slice?")),
    ("centimeters", (30, 120),
     lambda c, t, u: (f"The tip of the minute hand of a clock moves along a circle with a "
                      f"circumference of {c} {u}. What is the distance, in {u}, that the tip "
                      f"moves as the hand turns through an angle of {t}°?")),
    ("meters", (60, 240),
     lambda c, t, u: (f"A traffic circle has a circumference of {c} {u}. A car enters the "
                      f"circle and leaves it after going through a central angle of {t}°. "
                      f"What is the distance, in {u}, that the car travels around the "
                      f"circle?")),
    (None, (12, 72),
     lambda c, t, u: (f"A circle has a circumference of {c}. What is the length of an arc of "
                      f"this circle whose central angle measures {t}°?")),
]


def arc_easy1(rng: random.Random, seed: int) -> Item:
    """A whole-number circumference and a friendly central angle give the arc."""
    theta = rng.choice(EASY_ANGLES)
    frac = F(theta, 360)
    figure = rng.random() < 0.25
    fig = None
    if figure:
        unit, (lo, hi) = None, (12, 72)
    else:
        unit, (lo, hi), say = rng.choice(EASY_ARCS)
    step = frac.denominator
    c = step * rng.randint(-(-lo // step), hi // step)
    if c < lo:
        raise ItemError("no whole-number arc in this range")
    circumference = E(c)
    key = circumference * E(frac)
    if figure:
        a, b = rng.choice(EASY_PAIRS)
        start = rng.choice((20, 40, 60, 110, 135, 150, 200, 250, 300, 340))
        fig = circle_with_points({a: start, b: (start + theta) % 360}, radii=(a, b),
                                 angle=(a, b),
                                 angle_label=None if theta == 90 else f"{theta}°")
        stem = (f"The circle above with center O has a circumference of {c}. What is the "
                f"length of minor arc {a}{b}?")
    else:
        stem = say(num(c), theta, unit)
    mistakes = [
        Mis("gave the whole circumference instead of the arc", circumference),
        Mis("used half the circle instead of the given central angle",
            circumference / E(2)),
        Mis("gave the rest of the circle, the major arc", circumference - key),
        Mis("used 360/theta in place of theta/360", circumference / E(frac)),
        Mis("used 180 degrees for a whole circle", key * E(2)),
    ]
    # Every wrong answer above is longer than the arc, which would key every
    # multiple-choice draw A. Half the draws offer the fraction of the circle
    # instead of two of them, which is smaller than the arc.
    stopped = Mis("gave the fraction of the circle, not the length of the arc", E(frac))
    longer = list({m.value: m for m in mistakes}.values())
    offered = [stopped] + rng.sample(longer, 2) if rng.random() < 0.5 else mistakes
    rationale = (f"The arc takes {theta}/360 = {frac.numerator}/{frac.denominator} of the "
                 f"circle, so its length is ({frac.numerator}/{frac.denominator})"
                 f"({num(c)}) = {key.plain()}.")
    P = {"kind": "circles_arc_easy1", "mode": "arc", "theta": theta,
         "circumference": float(c)}
    fmt = "spr" if rng.random() < 0.25 else "mcq"
    if fmt == "spr":
        return Item("circles.arc_easy1", "arc length", "easy", seed, stem, "spr", key,
                    key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, mistakes + [stopped]))
    choices, latex, reasons, letter = assemble(key, offered, rng, named_only=True)
    return Item("circles.arc_easy1", "arc length", "easy", seed, stem, "mcq", key, letter,
                rationale, choices, reasons, latex, figure=fig, params=P)


# ========================================== the radius, read off (set 1, 1.2)

def equation_read_easy1(rng: random.Random, seed: int) -> Item:
    """(x - h)² + (y - k)² = r², printed: what is the radius?"""
    h = rng.choice([i for i in range(-12, 13) if i])
    k = rng.choice([i for i in range(-12, 13) if i])
    r = rng.randint(2, 15)
    if r in (abs(h), abs(k)) or r * r in (abs(h), abs(k)):
        raise ItemError("the radius would be printed in the equation already")
    eq = standard_equation(h, k, num(r * r))
    key = E(r)
    mistakes = [
        Mis("gave r², the number on the right side, without taking its square root",
            E(r * r)),
        Mis("read the radius off the x-coordinate of the center", E(abs(h))),
        Mis("read the radius off the y-coordinate of the center", E(abs(k))),
        Mis("gave the diameter instead of the radius", E(2 * r)),
        Mis("halved the right side instead of taking its square root", E(F(r * r, 2))),
    ]
    stem = rng.choice([
        f"{eq}\nThe graph of the given equation in the xy-plane is a circle. What is the "
        f"length of the radius of this circle?",
        f"In the xy-plane, the graph of {eq} is a circle. What is the radius of the circle?",
        f"{eq}\nThe equation above defines a circle in the xy-plane. What is the radius of "
        f"the circle?",
    ])
    rationale = (f"In (x − h)² + (y − k)² = r², the right side is the square of the radius, "
                 f"so r² = {num(r * r)} and r = {r}.")
    P = {"kind": "circles_equation_read_easy1", "h": h, "k": k, "r2": r * r}
    choices, latex, reasons, letter = assemble(key, mistakes, rng, named_only=True)
    return Item("circles.equation_read_easy1", "the equation of a circle", "easy", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ================================ circumference from a radius (easy, forward)

# (unit, radius range, stem). Each names "a radius of" or "a diameter of".
FORWARD = [
    (("inches", "inch"), (2, 30),
     lambda size, n, u: f"A circle has {size}. What is the circumference of the circle, in {u}?"),
    (("inches", "inch"), (10, 14),
     lambda size, n, u: (f"A bicycle wheel has {size}. What is the circumference, in {u}, of "
                         f"the wheel?")),
    (("feet", "foot"), (3, 20),
     lambda size, n, u: (f"A circular garden has {size}. How many {u} of fencing are needed "
                         f"to go once around the garden?")),
    (("centimeters", "centimeter"), (5, 25),
     lambda size, n, u: (f"The face of a wall clock is a circle with {size}. What is the "
                         f"circumference, in {u}, of the clock face?")),
    (("meters", "meter"), (10, 60),
     lambda size, n, u: (f"A circular running track has {size}. What is the distance, in "
                         f"{u}, of one lap around the track?")),
]


def radius_from_circumference_easy1(rng: random.Random, seed: int) -> Item:
    """The formula run forwards: C = 2πr, or πd (the guide's own example item)."""
    unit, (lo, hi), say = rng.choice(FORWARD)
    r = rng.randint(lo, hi)
    given = rng.choice(["radius", "radius", "diameter"])
    u = unit[0]
    # One wrong answer is shorter than the key and the rest longer; offering
    # the shorter one on half the draws keys them B and the others A, rather
    # than every draw B.
    if given == "radius":
        size = f"a radius of {r} {u}"
        short = Mis("used πr, leaving out the 2", E(r, 1))
        longer = [
            Mis("used the area formula, πr²", E(r * r, 1)),
            Mis("doubled the radius and then used 2πr, as if 2r were the radius", E(4 * r, 1)),
            Mis("squared the radius in 2πr, giving 2πr²", E(2 * r * r, 1)),
        ]
    else:
        size = f"a diameter of {2 * r} {u}"
        short = Mis("halved the diameter and then used πr, leaving out the 2", E(r, 1))
        longer = [
            Mis("used the diameter in 2πr, as if it were the radius", E(4 * r, 1)),
            Mis("squared the diameter, as in an area formula", E(4 * r * r, 1)),
            Mis("found the area, πr², instead of the circumference", E(r * r, 1)),
        ]
    longer = list({m.value: m for m in longer}.values())
    pool = [short] + rng.sample(longer, 2) if rng.random() < 0.5 else longer
    key = E(2 * r, 1)
    stem = say(size, r, u)
    rationale = (f"The circumference is 2πr = πd, and here r = {r}, so it is "
                 f"{key.plain()}.")
    P = {"kind": "circles_circumference_easy1", "given": given,
         "size": r if given == "radius" else 2 * r}
    choices, latex, reasons, letter = assemble(key, pool, rng, named_only=True)
    return Item("circles.radius_from_circumference_easy1", "circle circumference", "easy",
                seed, stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)
