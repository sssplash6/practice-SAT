"""Wording siblings (math wave m1): the same mathematics in new situations.

Every template here is an `_alt` of an original and keeps that original's
mathematics, its named wrong answers and its difficulty label. What changes is
the situation and the sentence: a ladder against a wall, a boat leaving a dock,
a television screen, a quilt strip. Each frame picks its numbers from the
scaled Pythagorean triples that are realistic for that situation, so a ladder
is 13 to 41 feet long and a television screen 30 to 85 inches across.

Nothing in an original template is touched or called with new arguments except
`figures.trapezoid_logo`, which is read-only drawing code shared as is.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..figures import trapezoid_logo
from ..kit import TRIPLES, pick

__all__ = ["hypotenuse_alt1", "hypotenuse_alt2", "leg_alt1", "leg_alt2",
           "sine_alt1", "sine_alt2", "rectangle_alt1", "rectangle_alt2",
           "logo_alt1", "logo_alt2"]


def _sets(lo: int, hi: int, *, ratio=(1.0, 8.0), base=TRIPLES):
    """Every scaled triple (short leg, long leg, hypotenuse) with lo <= c <= hi."""
    out = []
    for u, v, w in base:
        s, t = min(u, v), max(u, v)
        if not ratio[0] <= t / s <= ratio[1]:
            continue
        k = 1
        while w * k <= hi:
            if w * k >= lo:
                out.append((s * k, t * k, w * k))
            k += 1
    return out


def _n(v: int) -> str:
    return f"{v:,}"


def _a(v: int) -> str:
    """The article a number takes when it is read aloud: an 8-meter, an 11-meter."""
    t = str(v)
    spoken_vowel = t.startswith("8") or (len(t) in (2, 5) and t[:2] in ("11", "18"))
    return "an" if spoken_vowel else "a"


def _unit(rng: random.Random, options) -> tuple[str, list]:
    """A unit and the realistic triangles for it: (plural, lo, hi[, ratio])."""
    plural, lo, hi, *ratio = rng.choice(options)
    return plural, _sets(lo, hi, ratio=ratio[0] if ratio else (1.0, 8.0))


def _choose(rng: random.Random, sets: list) -> tuple[int, int, int]:
    if not sets:
        raise ItemError("no realistic triangle for this situation")
    return rng.choice(sets)


TV = [(3 * k, 4 * k, 5 * k) for k in range(6, 18)]          # 30 to 85 inch screens
MONITOR = [(3 * k, 4 * k, 5 * k) for k in range(3, 9)]      # 15 to 40 inch monitors
TABLET = [(3 * k, 4 * k, 5 * k) for k in range(3, 7)]       # 15 to 30 cm tablets
LADDER = _sets(12, 41, ratio=(1.8, 5.0))                     # feet, safely steep
ZIP = _sets(25, 85, ratio=(2.4, 8.0))                        # meters, a long low run
KITE = [("feet", 25, 150, (1.0, 3.5)), ("meters", 10, 50, (1.0, 3.5))]
DRONE = [("meters", 20, 200, (1.0, 4.0)), ("feet", 50, 600, (1.0, 4.0))]
RAMP = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (7, 24, 25), (8, 15, 17)]  # feet
SOCCER = [(3 * k, 4 * k, 5 * k) for k in range(15, 26)]     # 45 to 75 m wide


# ===================================================== the hypotenuse, grid-in
#
# Parent: rtt.hypotenuse_grid. The two legs are stated; the hypotenuse is asked.

def _hyp_item(name: str, seed: int, stem: str, a: int, b: int, unit: str) -> Item:
    a, b = min(a, b), max(a, b)
    c2 = a * a + b * b
    key = E(c2).sqrt()
    if key is None or not key.is_integer:
        raise ItemError("the distance is not a whole number")
    return Item(
        name, "Pythagorean theorem", "easy", seed, stem, "spr", key, key.gridin(),
        f"The two lengths are the legs of a right triangle, so the answer is "
        f"√({a}² + {b}²) = √{c2:,} = {key.plain()} {unit}.",
        params={"kind": "rtt_hyp_story", "legs": [a, b]},
        spr_mistakes=gridin_mistakes(key, [
            Mis("added the two legs instead of their squares", E(a + b)),
            Mis("subtracted the legs", E(b - a)),
            Mis("used the longer leg as the hypotenuse", E(b)),
        ]),
    )


def hypotenuse_alt1(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["ladder", "cyclist", "park", "kite"])
    if frame == "ladder":
        s, t, _ = _choose(rng, LADDER)
        stem = (f"The bottom of a ladder rests on level ground {s} feet from the base "
                f"of a vertical wall, and the top of the ladder touches the wall {t} "
                f"feet above the ground. What is the length of the ladder, in feet?")
        return _hyp_item("rtt.hypotenuse_grid_alt1", seed, stem, s, t, "feet")
    if frame == "cyclist":
        u, sets = _unit(rng, [("kilometers", 5, 60), ("miles", 5, 40)])
        s, t, _ = _choose(rng, sets)
        east, north = (s, t) if rng.random() < 0.5 else (t, s)
        stem = (f"A cyclist rides {east} {u} due east and then {north} {u} due north. "
                f"What is the straight-line distance, in {u}, between the cyclist's "
                f"starting point and ending point?")
        return _hyp_item("rtt.hypotenuse_grid_alt1", seed, stem, s, t, u)
    if frame == "park":
        u, sets = _unit(rng, [("meters", 50, 600, (1.0, 4.0)),
                              ("feet", 150, 1800, (1.0, 4.0))])
        s, t, _ = _choose(rng, sets)
        stem = (f"A rectangular park is {_n(s)} {u} wide and {_n(t)} {u} long. A "
                f"straight path crosses the park from one corner to the opposite "
                f"corner. How long is the path, in {u}?")
        return _hyp_item("rtt.hypotenuse_grid_alt1", seed, stem, s, t, u)
    u, sets = _unit(rng, KITE)
    s, t, _ = _choose(rng, sets)
    high, away = (s, t) if rng.random() < 0.5 else (t, s)
    stem = (f"Lena flies a kite on a string tied to a stake in level ground. The kite "
            f"is {high} {u} above the ground, directly over a point {away} {u} from "
            f"the stake. If the string is pulled straight, how long is it, in {u}?")
    return _hyp_item("rtt.hypotenuse_grid_alt1", seed, stem, s, t, u)


def hypotenuse_alt2(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["screen", "wire", "boat", "zip", "rescue"])
    if frame == "screen":
        s, t, _ = _choose(rng, TV)
        stem = (f"The size of a television is the length of the diagonal of its "
                f"rectangular screen. A screen is {s} inches tall and {t} inches wide. "
                f"What is the size of this television, in inches?")
        return _hyp_item("rtt.hypotenuse_grid_alt2", seed, stem, s, t, "inches")
    if frame == "wire":
        u, sets = _unit(rng, [("feet", 10, 80, (1.0, 4.0)), ("meters", 4, 25, (1.0, 4.0))])
        s, t, _ = _choose(rng, sets)
        stem = (f"To keep a flagpole steady, a straight wire runs from a point {t} {u} "
                f"up the pole to a stake in level ground {s} {u} from the base of the "
                f"pole. How long is the wire, in {u}?")
        return _hyp_item("rtt.hypotenuse_grid_alt2", seed, stem, s, t, u)
    if frame == "rescue":
        s, t, _ = _choose(rng, _sets(50, 500, ratio=(1.0, 5.0)))
        up, away = (s, t) if rng.random() < 0.5 else (t, s)
        stem = (f"A news helicopter hovers {up} meters above the "
                f"surface of a lake. A boat on the lake is {away} meters from the point "
                f"on the water directly below the helicopter. What is the straight-line "
                f"distance, in meters, between the helicopter and the boat?")
        return _hyp_item("rtt.hypotenuse_grid_alt2", seed, stem, s, t, "meters")
    if frame == "boat":
        u, sets = _unit(rng, [("miles", 5, 60), ("kilometers", 5, 90)])
        s, t, _ = _choose(rng, sets)
        first, second = rng.choice([("south", "west"), ("north", "east"),
                                    ("west", "north"), ("east", "south")])
        x, y = (s, t) if rng.random() < 0.5 else (t, s)
        stem = (f"After leaving a dock, a boat sails {x} {u} due {first}, then turns "
                f"and sails {y} {u} due {second}. At that moment, how far is the boat "
                f"from the dock, in {u}?")
        return _hyp_item("rtt.hypotenuse_grid_alt2", seed, stem, s, t, u)
    s, t, _ = _choose(rng, ZIP)
    stem = (f"At a summer camp, a zip line is a straight cable from the top of {_a(s)} "
            f"{s}-meter tower to an anchor in level ground {t} meters from the base of "
            f"the tower. What is the length of the cable, in meters?")
    return _hyp_item("rtt.hypotenuse_grid_alt2", seed, stem, s, t, "meters")


# ===================================================== the missing leg, grid-in
#
# Parent: rtt.missing_leg_grid. The hypotenuse and one leg are stated.

def _leg_item(name: str, seed: int, stem: str, c: int, a: int, unit: str) -> Item:
    d = c * c - a * a
    key = E(d).sqrt() if d > 0 else None
    if key is None or not key.is_integer:
        raise ItemError("the missing distance is not a whole number")
    return Item(
        name, "Pythagorean theorem", "easy", seed, stem, "spr", key, key.gridin(),
        f"The hypotenuse of the right triangle is {c} and one leg is {a}, so the "
        f"other leg is √({c}² − {a}²) = √{d:,} = {key.plain()} {unit}.",
        params={"kind": "rtt_leg_story", "hyp": c, "leg": a},
        spr_mistakes=gridin_mistakes(key, [
            Mis("subtracted the lengths without squaring", E(c - a)),
            Mis("used the hypotenuse as the missing leg", E(c)),
            Mis("added the known leg and hypotenuse", E(c + a)),
        ]),
    )


def leg_alt1(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["ladder", "hiker", "kite", "garden"])
    name = "rtt.missing_leg_grid_alt1"
    if frame == "ladder":
        s, t, c = _choose(rng, LADDER)
        stem = (f"{_a(c).capitalize()} {c}-foot ladder leans against a vertical wall. "
                f"The bottom of the ladder is on level ground, {s} feet from the base of "
                f"the wall. How high up the wall, in feet, does the top of the ladder "
                f"reach?")
        return _leg_item(name, seed, stem, c, s, "feet")
    if frame == "hiker":
        u, sets = _unit(rng, [("kilometers", 5, 40), ("miles", 5, 25)])
        s, t, c = _choose(rng, sets)
        north = s if rng.random() < 0.5 else t
        stem = (f"A hiker walks {north} {u} due north and then walks due east. The "
                f"hiker ends the walk {c} {u} from the starting point, measured in a "
                f"straight line. How many {u} did the hiker walk due east?")
        return _leg_item(name, seed, stem, c, north, u)
    if frame == "kite":
        u, sets = _unit(rng, KITE)
        s, t, c = _choose(rng, sets)
        away = s if rng.random() < 0.5 else t
        stem = (f"The string of a kite is {c} {u} long, is tied to a stake in level "
                f"ground, and is pulled straight. The kite is directly over a point "
                f"{away} {u} from the stake. How high is the kite above the ground, in "
                f"{u}?")
        return _leg_item(name, seed, stem, c, away, u)
    u, sets = _unit(rng, [("meters", 10, 100, (1.0, 4.0)), ("feet", 13, 200, (1.0, 4.0))])
    s, t, c = _choose(rng, sets)
    stem = (f"In a rectangular garden, a straight stone path runs {c} {u} from one "
            f"corner to the opposite corner. The garden is {s} {u} wide. What is the "
            f"length of the garden, in {u}?")
    return _leg_item(name, seed, stem, c, s, u)


def leg_alt2(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["monitor", "antenna", "drone", "river"])
    name = "rtt.missing_leg_grid_alt2"
    if frame == "monitor":
        s, t, c = _choose(rng, MONITOR)
        if rng.random() < 0.5:
            stem = (f"The screen of a computer monitor is a rectangle {t} inches wide "
                    f"with a diagonal of {c} inches. How tall is the screen, in inches?")
            return _leg_item(name, seed, stem, c, t, "inches")
        stem = (f"The screen of a computer monitor is a rectangle {s} inches tall with "
                f"a diagonal of {c} inches. How wide is the screen, in inches?")
        return _leg_item(name, seed, stem, c, s, "inches")
    if frame == "antenna":
        u, sets = _unit(rng, [("feet", 10, 100, (1.2, 5.0)), ("meters", 5, 35, (1.2, 5.0))])
        s, t, c = _choose(rng, sets)
        stem = (f"For a radio antenna, a straight wire {c} {u} long is attached to the "
                f"top of the antenna and anchored to level ground {s} {u} from its "
                f"base. The antenna is vertical. How tall is the antenna, in {u}?")
        return _leg_item(name, seed, stem, c, s, u)
    if frame == "drone":
        u, sets = _unit(rng, DRONE)
        s, t, c = _choose(rng, sets)
        away = s if rng.random() < 0.5 else t
        stem = (f"From its launch pad, a drone flies {c} {u} in a straight line to a "
                f"point directly above a marker on level ground. The marker is {away} "
                f"{u} from the launch pad. How high above the ground is the drone, in "
                f"{u}?")
        return _leg_item(name, seed, stem, c, away, u)
    u, sets = _unit(rng, [("meters", 30, 150, (1.5, 8.0)), ("feet", 90, 450, (1.5, 8.0))])
    s, t, c = _choose(rng, sets)
    stem = (f"A swimmer crosses a river with parallel banks, swimming {c} {u} in a "
            f"straight line. She reaches the far bank {s} {u} downstream from the "
            f"point directly across from where she started. How wide is the river, in "
            f"{u}?")
    return _leg_item(name, seed, stem, c, s, u)


# ============================================================== sine, grid-in
#
# Parent: rtt.sine_ratio_grid. All three sides are stated; sin of one acute
# angle is asked, and the situation says which side is opposite it.

def _sine_item(name: str, seed: int, stem: str, opp: int, adj: int, hyp: int) -> Item:
    if opp * opp + adj * adj != hyp * hyp:
        raise ItemError("the three lengths are not a right triangle")
    key = E(Q(opp, hyp))
    return Item(
        name, "trigonometric ratios", "easy", seed, stem, "spr", key, key.gridin(),
        f"The side opposite the angle is {opp} and the hypotenuse is {hyp}, so the "
        f"sine is {opp}/{hyp}" + ("." if key.plain() == f"{opp}/{hyp}"
                                  else f" = {key.plain()}."),
        params={"kind": "rtt_sine_story", "opposite": opp, "adjacent": adj, "hyp": hyp},
        spr_mistakes=gridin_mistakes(key, [
            Mis("used adjacent over hypotenuse (cosine)", E(Q(adj, hyp))),
            Mis("used opposite over adjacent (tangent)", E(Q(opp, adj))),
            Mis("reversed the sine ratio", E(Q(hyp, opp))),
        ]),
    )


def sine_alt1(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["ground", "wall", "rafter", "drone"])
    name = "rtt.sine_ratio_grid_alt1"
    if frame in ("ground", "wall"):
        s, t, c = _choose(rng, LADDER)
        if frame == "ground":
            stem = (f"A ladder {c} feet long leans against a vertical wall. Its top is "
                    f"{t} feet above the level ground, and its bottom is {s} feet from "
                    f"the base of the wall. The ladder makes an angle of x° with the "
                    f"ground. What is the value of sin x° ?")
            return _sine_item(name, seed, stem, t, s, c)
        stem = (f"The top of {_a(c)} {c}-foot ladder rests against a vertical wall "
                f"{t} feet above level ground, and the bottom of the ladder is {s} feet "
                f"from the wall. What is the sine of the angle between the ladder and the wall?")
        return _sine_item(name, seed, stem, s, t, c)
    if frame == "rafter":
        s, t, c = _choose(rng, _sets(5, 40, ratio=(1.0, 4.0)))
        stem = (f"On a house, a straight roof rafter {c} feet long rises {s} feet "
                f"vertically over a horizontal distance of {t} feet. If angle A is the "
                f"angle between the rafter and the horizontal, what is the value of "
                f"sin A ?")
        return _sine_item(name, seed, stem, s, t, c)
    u, sets = _unit(rng, DRONE)
    s, t, c = _choose(rng, sets)
    up, east = (s, t) if rng.random() < 0.5 else (t, s)
    stem = (f"A drone flies {c} {u} in a straight line from its launch point on level "
            f"ground to a point {up} {u} above the ground and {east} {u} east of "
            f"the launch point. The path makes an angle θ with the ground. What is "
            f"the value of sin θ ?")
    return _sine_item(name, seed, stem, up, east, c)


def sine_alt2(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["kite", "ramp", "tree", "sail"])
    name = "rtt.sine_ratio_grid_alt2"
    if frame == "kite":
        u, sets = _unit(rng, KITE)
        s, t, c = _choose(rng, sets)
        up, away = (s, t) if rng.random() < 0.5 else (t, s)
        stem = (f"A kite's string, {c} {u} long, is tied to a stake in level ground and "
                f"pulled straight. The kite is {up} {u} above the ground, directly "
                f"over a point {away} {u} from the stake. What is the sine of the "
                f"angle the string makes with the ground?")
        return _sine_item(name, seed, stem, up, away, c)
    if frame == "ramp":
        s, t, c = _choose(rng, RAMP)
        stem = (f"Seen from the side, a skateboard ramp is a right triangle. The ramp is "
                f"{s} feet tall, its base on the ground is {t} feet long, and its "
                f"sloped surface is {c} feet long. What is the sine of the angle "
                f"between the sloped surface and the ground?")
        return _sine_item(name, seed, stem, s, t, c)
    if frame == "tree":
        u, sets = _unit(rng, [("meters", 10, 100, (1.0, 4.0)), ("feet", 30, 300, (1.0, 4.0))])
        s, t, c = _choose(rng, sets)
        stem = (f"A surveyor stands {t} {u} from the base of a tree on level ground. "
                f"The top of the tree is {s} {u} higher than the surveyor's eyes, "
                f"and the straight-line distance from the surveyor's eyes to the top of "
                f"the tree is {c} {u}. What is the sine of the angle of elevation "
                f"from the surveyor's eyes to the top of the tree?")
        return _sine_item(name, seed, stem, s, t, c)
    u, sets = _unit(rng, [("feet", 10, 50, (1.0, 3.0)), ("meters", 3, 15, (1.0, 3.0))])
    s, t, c = _choose(rng, sets)
    mast, boom = (s, t) if rng.random() < 0.5 else (t, s)
    stem = (f"A triangular sail has a right angle where its edge along the mast meets "
            f"its edge along the boom. The edge along the mast is {mast} {u} long, the "
            f"edge along the boom is {boom} {u} long, and the third edge is {c} {u} "
            f"long. What is the sine of the angle between the boom edge and the third "
            f"edge?")
    return _sine_item(name, seed, stem, mast, boom, c)


# ========================================== a rectangle's side from its diagonal
#
# Parent: rtt.rectangle_diagonal. The diagonal and one side are stated; the
# other side is asked. Same pool, same medium label, the same 40% grid-ins.

def _rect_item(name: str, seed: int, rng: random.Random, stem: str, short: int,
               long: int, ask: str) -> Item:
    s, L = E(short), E(long)
    diag = (s ** 2 + L ** 2).sqrt()
    if diag is None or short >= long:
        raise ItemError("not a rectangle this template can state")
    key = L if ask == "long" else s
    other = s if ask == "long" else L
    other_name = "shorter" if ask == "long" else "longer"
    pool = {
        "divide": Mis("divided the diagonal by the given side instead of using the "
                      "Pythagorean theorem", diag / other),
        "added": Mis("added the squares instead of subtracting them",
                     (diag ** 2 + other ** 2).sqrt()),
        "no_root": Mis("stopped at the square of the side", diag ** 2 - other ** 2),
        "half": Mis("halved the diagonal", diag / E(2)),
        "given": Mis(f"gave the {other_name} side, which the stem states", other),
        "double": Mis("doubled the side, as though the diagonal crossed two of them",
                      E(2) * key),
    }
    shown = diag.plain() if diag.is_rational else f"({diag.plain()})"
    rationale = (f"The diagonal and two sides make a right triangle, so the missing side "
                 f"is √({shown}² − {other.plain()}²) = {key.plain()}.")
    P = {"kind": "rtt_rect_story", "short": short, "long": long, "ask": ask}
    fmt = "spr" if rng.random() < 0.4 else "mcq"
    if fmt == "spr":
        pool["double"] = None
        return Item(name, "rectangles and the theorem", "medium", seed, stem, "spr", key,
                    key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, pick(pool)))
    if float(diag ** 2 - other ** 2) > 10000:
        # a printed six-digit "forgot the root" option beside a field a few hundred
        # meters across reads as a giveaway rather than a mistake, so big draws drop it
        pool["no_root"] = None
    choices, latex, reasons, letter = assemble(key, pick(pool), rng)
    return Item(name, "rectangles and the theorem", "medium", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


def rectangle_alt1(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["tv", "soccer", "gate", "painting"])
    name = "rtt.rectangle_diagonal_alt1"
    if frame == "tv":
        s, t, c = _choose(rng, TV)
        if rng.random() < 0.5:
            stem = (f"A television screen is a rectangle with a diagonal of {c} inches. "
                    f"The screen is {s} inches tall. How wide is the screen, in inches?")
            return _rect_item(name, seed, rng, stem, s, t, "long")
        stem = (f"A television screen is a rectangle with a diagonal of {c} inches. The "
                f"screen is {t} inches wide. How tall is the screen, in inches?")
        return _rect_item(name, seed, rng, stem, s, t, "short")
    if frame == "soccer":
        s, t, c = _choose(rng, SOCCER)
        stem = (f"During practice, a soccer player runs {c} meters in a straight line "
                f"from one corner of a rectangular field to the opposite corner. The "
                f"field is {s} meters wide. What is the length of the field, in meters?")
        return _rect_item(name, seed, rng, stem, s, t, "long")
    if frame == "gate":
        s, t, c = _choose(rng, _sets(25, 100, ratio=(1.2, 3.0)))
        stem = (f"A carpenter builds a rectangular wooden gate that is {s} inches tall "
                f"and adds a straight brace {c} inches long from one corner of the gate "
                f"to the opposite corner. How wide is the gate, in inches?")
        return _rect_item(name, seed, rng, stem, s, t, "long")
    s, t, c = _choose(rng, _sets(10, 100, ratio=(1.0, 2.5)))
    if rng.random() < 0.5:
        stem = (f"An artist's rectangular canvas is {t} inches long, and the distance "
                f"between opposite corners of the canvas is {c} inches. What is the "
                f"width of the canvas, in inches?")
        return _rect_item(name, seed, rng, stem, s, t, "short")
    stem = (f"An artist's rectangular canvas is {s} inches wide, and the distance "
            f"between opposite corners of the canvas is {c} inches. What is the length "
            f"of the canvas, in inches?")
    return _rect_item(name, seed, rng, stem, s, t, "long")


def rectangle_alt2(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["farm", "tablet", "pool", "blueprint"])
    name = "rtt.rectangle_diagonal_alt2"
    if frame == "farm":
        s, t, c = _choose(rng, _sets(200, 1000, ratio=(1.0, 4.0)))
        lead = (f"An irrigation pipe runs straight across a rectangular field, from one "
                f"corner to the opposite corner, a distance of {_n(c)} meters.")
        if rng.random() < 0.5:
            stem = (f"{lead} The field is {_n(s)} meters wide. How long is the field, in "
                    f"meters?")
            return _rect_item(name, seed, rng, stem, s, t, "long")
        stem = f"{lead} The field is {_n(t)} meters long. How wide is the field, in meters?"
        return _rect_item(name, seed, rng, stem, s, t, "short")
    if frame == "tablet":
        s, t, c = _choose(rng, TABLET)
        if rng.random() < 0.5:
            stem = (f"How long, in centimeters, is the shorter side of a rectangular "
                    f"tablet screen that has a diagonal of {c} centimeters and a longer "
                    f"side of {t} centimeters?")
            return _rect_item(name, seed, rng, stem, s, t, "short")
        stem = (f"How long, in centimeters, is the longer side of a rectangular tablet "
                f"screen that has a diagonal of {c} centimeters and a shorter side of "
                f"{s} centimeters?")
        return _rect_item(name, seed, rng, stem, s, t, "long")
    if frame == "pool":
        s, t, c = _choose(rng, _sets(13, 52, ratio=(2.0, 4.0)))
        stem = (f"A lifeguard swims {c} meters straight across a rectangular pool, from "
                f"one corner to the opposite corner. The pool is {s} meters wide. How "
                f"long is the pool, in meters?")
        return _rect_item(name, seed, rng, stem, s, t, "long")
    # a scale drawing: the diagonal need not be a whole number
    short = rng.randint(2, 15)
    long = rng.randint(short + 1, 30)
    if long > 4 * short:
        raise ItemError("a room this narrow is a hallway")
    diag = (E(short) ** 2 + E(long) ** 2).sqrt()
    ask = rng.choice(["long", "short"])
    other, want = ("shorter", "longer") if ask == "long" else ("longer", "shorter")
    stem = (f"On a blueprint, a rectangular room is drawn with a diagonal of "
            f"{diag.plain()} centimeters and a {other} side of "
            f"{short if ask == 'long' else long} centimeters. On the blueprint, what is "
            f"the length of the room's {want} side, in centimeters?")
    return _rect_item(name, seed, rng, stem, short, long, ask)


# ============================================ equilateral triangles in a row
#
# Parent: rtt.equilateral_logo. An odd row of n congruent equilateral
# triangles makes a trapezoid with n + 2 outside edges; the shaded triangles
# are the ones pointing one way, and their combined area is asked.

WORD = {3: "three", 5: "five", 7: "seven", 9: "nine"}


def _logo_item(name: str, seed: int, rng: random.Random, count: int, side: int,
               build) -> Item:
    shade = rng.choice(["up", "down"])
    edges = count + 2
    perimeter = edges * side
    s = E(side)
    one = E(Q(1, 4), 0, 3) * s ** 2
    up, down = (count + 1) // 2, (count - 1) // 2
    n = up if shade == "up" else down
    key = E(n) * one
    stem, unit = build(WORD[count], _n(perimeter))
    pool = {
        "one_triangle": Mis("found the area of one triangle only", one),
        "half_triangle": Mis("found the area of one triangle only, using √3/4 times the "
                             "side as its height instead of √3/2 times the side",
                             one / E(2)),
        "square": Mis("used s² for the area, as though each triangle were a square",
                      s ** 2),
        "all_triangles": Mis("shaded every triangle instead of the ones that point "
                             "one way", E(count) * one),
        "other_half": Mis("shaded the triangles that point the other way",
                          E(down if shade == "up" else up) * one),
        "perimeter_side": Mis("used the perimeter as the side of a single triangle",
                              E(Q(1, 4), 0, 3) * E(perimeter) ** 2),
        "no_root": Mis("used the side length as each triangle's height",
                       E(n) * s ** 2 / E(2)),
    }
    rationale = (f"The outline has {edges} edges, each one side of a triangle, so each "
                 f"side is {_n(perimeter)}/{edges} = {side} {unit}. One equilateral "
                 f"triangle has area (√3/4)s² = {one.plain()}, and {n} of them "
                 f"{'is' if n == 1 else 'are'} shaded, so the shaded area is {key.plain()} square {unit}.")
    P = {"kind": "rtt_logo_story", "count": count, "perimeter": perimeter,
         "shade": shade, "ask": "shaded"}
    choices, latex, reasons, letter = assemble(key, pick(pool), rng)
    return Item(name, "equilateral triangles", "hard", seed, stem, "mcq", key, letter,
                rationale, choices, reasons, latex,
                figure=trapezoid_logo(count, shade=shade), params=P)


def logo_alt1(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["quilt", "glass", "patio", "pendant"])
    count = rng.choice([3, 5, 7, 9])
    name = "rtt.equilateral_logo_alt1"
    if frame == "quilt":
        def build(word, per):
            return (f"A quilter sews {word} congruent equilateral triangles of fabric "
                    f"into the strip shown, which has the shape of a trapezoid. The "
                    f"shaded triangles are blue. The perimeter of the strip is {per} "
                    f"inches. What is the total area of the blue fabric, in square "
                    f"inches?"), "inches"
        return _logo_item(name, seed, rng, count, rng.randint(3, 12), build)
    if frame == "glass":
        def build(word, per):
            return (f"The stained-glass panel shown is a trapezoid made of {word} "
                    f"congruent equilateral triangles of glass, and the shaded "
                    f"triangles are red. If the perimeter of the panel is {per} "
                    f"centimeters, what is the combined area, in square centimeters, "
                    f"of the red glass?"), "centimeters"
        return _logo_item(name, seed, rng, count, rng.randint(10, 40), build)
    if frame == "patio":
        def build(word, per):
            return (f"A landscaper builds the trapezoid-shaped patio shown from {word} "
                    f"congruent equilateral paving stones. The shaded stones are gray, "
                    f"and the border around the whole patio is {per} feet long. What "
                    f"is the total area, in square feet, of the gray stones?"), "feet"
        return _logo_item(name, seed, rng, count, rng.randint(2, 5), build)

    def build(word, per):
        return (f"For a pendant, a jeweler joins {word} congruent equilateral triangles "
                f"into the trapezoid shown and plates the shaded triangles with "
                f"silver. The distance around the edge of the pendant is {per} "
                f"millimeters. What is the area, in square millimeters, plated with "
                f"silver?"), "millimeters"
    return _logo_item(name, seed, rng, count, rng.randint(6, 20), build)


def logo_alt2(rng: random.Random, seed: int) -> Item:
    frame = rng.choice(["garden", "mural", "stage", "tiles"])
    count = rng.choice([3, 5, 7, 9])
    name = "rtt.equilateral_logo_alt2"
    if frame == "garden":
        def build(word, per):
            return (f"A community garden is laid out as the trapezoid shown, divided "
                    f"into {word} congruent equilateral triangular beds. Flowers grow "
                    f"in the shaded beds. A fence {per} meters long runs around the "
                    f"outside of the garden. What is the total area of the flower "
                    f"beds, in square meters?"), "meters"
        return _logo_item(name, seed, rng, count, rng.randint(2, 10), build)
    if frame == "mural":
        def build(word, per):
            return (f"Students are painting a mural in the shape of a trapezoid. As "
                    f"shown, the mural is made of {word} congruent equilateral "
                    f"triangles, and only the shaded triangles will be painted gold. "
                    f"The perimeter of the mural is {per} feet. How many square feet "
                    f"will be painted gold?"), "feet"
        return _logo_item(name, seed, rng, count, rng.randint(2, 10), build)
    if frame == "stage":
        def build(word, per):
            stem = (f"In the figure, the floor of a stage is a trapezoid made of {word} "
                    f"congruent equilateral triangular platforms. The shaded "
                    f"platforms will be carpeted. If the perimeter of the stage floor "
                    f"is {per} feet, how much carpet, in square feet, is needed?")
            return stem, "feet"
        return _logo_item(name, seed, rng, count, rng.randint(3, 10), build)

    def build(word, per):
        return (f"A kitchen backsplash border is made of {word} congruent equilateral "
                f"tiles arranged in the trapezoid shown. The shaded tiles are black. "
                f"The border has a perimeter of {per} centimeters. What is the total "
                f"area, in square centimeters, of the black tiles?"), "centimeters"
    return _logo_item(name, seed, rng, count, rng.randint(5, 20), build)
