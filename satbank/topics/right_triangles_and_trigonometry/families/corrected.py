"""Corrected siblings (meeting 2026-12-07, task 5: "review the traps before launch").

Each template here keeps its parent's mathematics, stems, tier and formats and
changes only the wrong answers: a wider named pool with mistakes on both sides
of the key, three of them chosen by `kit.assemble_fair` so the key is never the
midpoint of two options, the hub the others are doubles, halves or squares of,
or stuck on one letter. `satbank/serving.py` REPLACED serves each one in its
parent's place; the parents keep generating by (template, seed) for saved
questions.

    rtt.rectangle_diagonal_alt3      for rectangle_diagonal and its _alt1, _alt2
    rtt.equilateral_logo_alt3        for equilateral_logo and its _alt1, _alt2
    rtt.special_triangle_alt1        for special_triangle
    rtt.special_triangle_easy1_alt1  for special_triangle_easy1
    rtt.complement_value_alt1        for complement_value
    rtt.ratio_perimeter_alt1         for ratio_perimeter
    rtt.scaled_hypotenuse_alt1       for scaled_hypotenuse
    rtt.cofunction_angles_alt1       for cofunction_angles (no near-miss filler)

The rectangle and logo siblings each carry all three parents' situations, so
one corrected template stands in for a parent and its two wording siblings.
"""

from __future__ import annotations

import functools
import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from ..figures import right_triangle, trapezoid_logo
from ..kit import TRIPLES, assemble_fair
from .sides import LETTERS, TRIOS, _aspect_ok, _special_sides
from .stories import SOCCER, TABLET, TV, WORD, _choose, _n, _sets

__all__ = ["rectangle_diagonal_alt3", "equilateral_logo_alt3", "special_triangle_alt1",
           "special_triangle_easy1_alt1", "complement_value_alt1", "ratio_perimeter_alt1",
           "scaled_hypotenuse_alt1", "cofunction_angles_alt1"]

MINUS = "\N{MINUS SIGN}"
ROOT2 = E(1, 0, 2)
ROOT3 = E(1, 0, 3)


def _named(pool: dict) -> list[Mis]:
    return [m for m in pool.values() if m is not None and m.value is not None]


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """The stems of this topic's official items, as the source items print them."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(" ".join(src.build(random.Random(0)).stem.lower().split()))
        except Exception:                                   # noqa: BLE001
            continue
    return frozenset(out)


def _fresh(stem: str) -> str:
    """Practice never serves a copy of an official question (server/drill.py
    pinned), so a sibling does not make one: a short generic stem such as "In
    the right triangle shown, what is the value of x ?" is redrawn."""
    if " ".join(stem.lower().split()) in _official_stems():
        raise ItemError("the stem reproduces an official question")
    return stem


# ========================================== a rectangle's side from its diagonal

def _rect_frame(rng: random.Random):
    """(stem, short, long, ask) from one of the three parents' situations."""
    parent = rng.choice(["plain", "alt1", "alt2"])
    if parent == "plain":
        s, L = rng.randint(2, 30), rng.randint(3, 60)
        if L <= s:
            raise ItemError("the longer side has to be longer")
        diag = (E(s) ** 2 + E(L) ** 2).sqrt()
        stem = rng.choice([
            f"The length of a rectangle's diagonal is {diag.plain()}, and the length of the "
            f"rectangle's shorter side is {s}. What is the length of the rectangle's longer "
            f"side?",
            f"A rectangle has a diagonal of length {diag.plain()} and a shorter side of "
            f"length {s}. What is the length of the rectangle's longer side?",
        ])
        return stem, s, L, "long"
    if parent == "alt1":
        frame = rng.choice(["tv", "soccer", "gate", "painting"])
        if frame == "tv":
            s, t, c = _choose(rng, TV)
            if rng.random() < 0.5:
                return (f"A television screen is a rectangle with a diagonal of {c} inches. "
                        f"The screen is {s} inches tall. How wide is the screen, in "
                        f"inches?"), s, t, "long"
            return (f"A television screen is a rectangle with a diagonal of {c} inches. The "
                    f"screen is {t} inches wide. How tall is the screen, in inches?"), \
                s, t, "short"
        if frame == "soccer":
            s, t, c = _choose(rng, SOCCER)
            return (f"During practice, a soccer player runs {c} meters in a straight line "
                    f"from one corner of a rectangular field to the opposite corner. The "
                    f"field is {s} meters wide. What is the length of the field, in "
                    f"meters?"), s, t, "long"
        if frame == "gate":
            s, t, c = _choose(rng, _sets(25, 100, ratio=(1.2, 3.0)))
            return (f"A carpenter builds a rectangular wooden gate that is {s} inches tall "
                    f"and adds a straight brace {c} inches long from one corner of the gate "
                    f"to the opposite corner. How wide is the gate, in inches?"), s, t, "long"
        s, t, c = _choose(rng, _sets(10, 100, ratio=(1.0, 2.5)))
        if rng.random() < 0.5:
            return (f"An artist's rectangular canvas is {t} inches long, and the distance "
                    f"between opposite corners of the canvas is {c} inches. What is the "
                    f"width of the canvas, in inches?"), s, t, "short"
        return (f"An artist's rectangular canvas is {s} inches wide, and the distance "
                f"between opposite corners of the canvas is {c} inches. What is the length "
                f"of the canvas, in inches?"), s, t, "long"
    frame = rng.choice(["farm", "tablet", "pool", "blueprint"])
    if frame == "farm":
        s, t, c = _choose(rng, _sets(200, 1000, ratio=(1.0, 4.0)))
        lead = (f"An irrigation pipe runs straight across a rectangular field, from one "
                f"corner to the opposite corner, a distance of {_n(c)} meters.")
        if rng.random() < 0.5:
            return (f"{lead} The field is {_n(s)} meters wide. How long is the field, in "
                    f"meters?"), s, t, "long"
        return (f"{lead} The field is {_n(t)} meters long. How wide is the field, in "
                f"meters?"), s, t, "short"
    if frame == "tablet":
        s, t, c = _choose(rng, TABLET)
        if rng.random() < 0.5:
            return (f"How long, in centimeters, is the shorter side of a rectangular tablet "
                    f"screen that has a diagonal of {c} centimeters and a longer side of {t} "
                    f"centimeters?"), s, t, "short"
        return (f"How long, in centimeters, is the longer side of a rectangular tablet "
                f"screen that has a diagonal of {c} centimeters and a shorter side of {s} "
                f"centimeters?"), s, t, "long"
    if frame == "pool":
        s, t, c = _choose(rng, _sets(13, 52, ratio=(2.0, 4.0)))
        return (f"A lifeguard swims {c} meters straight across a rectangular pool, from one "
                f"corner to the opposite corner. The pool is {s} meters wide. How long is "
                f"the pool, in meters?"), s, t, "long"
    short = rng.randint(2, 15)
    long = rng.randint(short + 1, 30)
    if long > 4 * short:
        raise ItemError("a room this narrow is a hallway")
    diag = (E(short) ** 2 + E(long) ** 2).sqrt()
    ask = rng.choice(["long", "short"])
    other, want = ("shorter", "longer") if ask == "long" else ("longer", "shorter")
    return (f"On a blueprint, a rectangular room is drawn with a diagonal of {diag.plain()} "
            f"centimeters and a {other} side of {short if ask == 'long' else long} "
            f"centimeters. On the blueprint, what is the length of the room's {want} side, "
            f"in centimeters?"), short, long, ask


def _rect_pool(diag, other, key, other_name: str, want: str) -> dict:
    """The missing side of a rectangle: what a student gets on the way to it."""
    pool = {
        "given": Mis(f"gave the {other_name} side, which the stem states", other),
        "diagonal": Mis("gave the diagonal, which the stem states", diag),
        "no_root": Mis(f"found the square of the {want} side and did not take the square "
                       "root", key ** 2),
        "added": Mis("added the squares instead of subtracting them",
                     (diag ** 2 + other ** 2).sqrt()),
        "half": Mis("took half the diagonal as the side", diag / E(2)),
        "square": Mis("treated the rectangle as a square, dividing the diagonal by √2",
                      diag / ROOT2),
    }
    if diag.is_rational:
        pool["difference"] = Mis(f"subtracted the {other_name} side from the diagonal "
                                 "instead of subtracting their squares", diag - other)
        pool["root_difference"] = Mis("took the square root of the difference of the "
                                      "lengths instead of the difference of their squares",
                                      (diag - other).sqrt())
    return pool


def rectangle_diagonal_alt3(rng: random.Random, seed: int) -> Item:
    stem, short, long, ask = _rect_frame(rng)
    s, L = E(short), E(long)
    diag = (s ** 2 + L ** 2).sqrt()
    if diag is None or short >= long:
        raise ItemError("not a rectangle this template can state")
    key = L if ask == "long" else s
    other = s if ask == "long" else L
    other_name, want = ("shorter", "longer") if ask == "long" else ("longer", "shorter")
    pool = _rect_pool(diag, other, key, other_name, want)
    # two of the stem's own numbers among the options let a student cross both
    # out and find the key without the theorem, so one of them is offered
    pool.pop(rng.choice(["given", "diagonal"]))
    shown = diag.plain() if diag.is_rational else f"({diag.plain()})"
    rationale = (f"The diagonal and two sides make a right triangle, so the missing side "
                 f"is √({shown}² − {other.plain()}²) = {key.plain()}.")
    _fresh(stem)
    P = {"kind": "rtt_rectangle_t5", "short": short, "long": long, "ask": ask}
    # the format and the number of options below the key follow the seed, so a
    # redraw keeps both and the parents' 40% of grid-ins holds
    pick = random.Random(seed * 7919 + 2)
    fmt, below = ("spr" if pick.random() < 0.4 else "mcq"), pick.randrange(4)
    if fmt == "spr":
        return Item("rtt.rectangle_diagonal_alt3", "rectangles and the theorem", "medium",
                    seed, stem, "spr", key, key.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(key, _named(pool)))
    choices, latex, reasons, letter = assemble_fair(key, _named(pool), rng, only=below)
    return Item("rtt.rectangle_diagonal_alt3", "rectangles and the theorem", "medium", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================================ equilateral triangles in a row

def _logo_frame(rng: random.Random, count: int):
    """(stem, side, unit) from one of the three parents' situations."""
    word = WORD[count]
    edges = count + 2
    parent = rng.choice(["plain", "alt1", "alt2"])
    if parent == "plain":
        side = rng.randint(2, 30)
        per = edges * side
        region = "the combined area of the shaded regions"
        return rng.choice([
            f"A graphic designer is creating a logo for a company. The logo is shown in the "
            f"figure above. The logo is in the shape of a trapezoid and consists of {word} "
            f"congruent equilateral triangles. If the perimeter of the logo is {per} "
            f"centimeters, what is {region}, in square centimeters, of the logo?",
            f"The logo shown above is in the shape of a trapezoid and is made of {word} "
            f"congruent equilateral triangles. The perimeter of the logo is {per} "
            f"centimeters. What is {region}, in square centimeters?",
        ]), side, "centimeters"
    if parent == "alt1":
        frame = rng.choice(["quilt", "glass", "patio", "pendant"])
        if frame == "quilt":
            side = rng.randint(3, 12)
            per = _n(edges * side)
            return (f"A quilter sews {word} congruent equilateral triangles of fabric into "
                    f"the strip shown, which has the shape of a trapezoid. The shaded "
                    f"triangles are blue. The perimeter of the strip is {per} inches. What "
                    f"is the total area of the blue fabric, in square inches?"), side, \
                "inches"
        if frame == "glass":
            side = rng.randint(10, 40)
            per = _n(edges * side)
            return (f"The stained-glass panel shown is a trapezoid made of {word} congruent "
                    f"equilateral triangles of glass, and the shaded triangles are red. If "
                    f"the perimeter of the panel is {per} centimeters, what is the combined "
                    f"area, in square centimeters, of the red glass?"), side, "centimeters"
        if frame == "patio":
            side = rng.randint(2, 5)
            per = _n(edges * side)
            return (f"A landscaper builds the trapezoid-shaped patio shown from {word} "
                    f"congruent equilateral paving stones. The shaded stones are gray, and "
                    f"the border around the whole patio is {per} feet long. What is the "
                    f"total area, in square feet, of the gray stones?"), side, "feet"
        side = rng.randint(6, 20)
        per = _n(edges * side)
        return (f"For a pendant, a jeweler joins {word} congruent equilateral triangles into "
                f"the trapezoid shown and plates the shaded triangles with silver. The "
                f"distance around the edge of the pendant is {per} millimeters. What is the "
                f"area, in square millimeters, plated with silver?"), side, "millimeters"
    frame = rng.choice(["garden", "mural", "stage", "tiles"])
    if frame == "garden":
        side = rng.randint(2, 10)
        per = _n(edges * side)
        return (f"A community garden is laid out as the trapezoid shown, divided into {word} "
                f"congruent equilateral triangular beds. Flowers grow in the shaded beds. A "
                f"fence {per} meters long runs around the outside of the garden. What is the "
                f"total area of the flower beds, in square meters?"), side, "meters"
    if frame == "mural":
        side = rng.randint(2, 10)
        per = _n(edges * side)
        return (f"Students are painting a mural in the shape of a trapezoid. As shown, the "
                f"mural is made of {word} congruent equilateral triangles, and only the "
                f"shaded triangles will be painted gold. The perimeter of the mural is {per} "
                f"feet. How many square feet will be painted gold?"), side, "feet"
    if frame == "stage":
        side = rng.randint(3, 10)
        per = _n(edges * side)
        return (f"In the figure, the floor of a stage is a trapezoid made of {word} "
                f"congruent equilateral triangular platforms. The shaded platforms will be "
                f"carpeted. If the perimeter of the stage floor is {per} feet, how much "
                f"carpet, in square feet, is needed?"), side, "feet"
    side = rng.randint(5, 20)
    per = _n(edges * side)
    return (f"A kitchen backsplash border is made of {word} congruent equilateral tiles "
            f"arranged in the trapezoid shown. The shaded tiles are black. The border has a "
            f"perimeter of {per} centimeters. What is the total area, in square "
            f"centimeters, of the black tiles?"), side, "centimeters"


def equilateral_logo_alt3(rng: random.Random, seed: int) -> Item:
    count = rng.choice([3, 5, 7, 9])
    shade = rng.choice(["up", "down"])
    stem, side, unit = _logo_frame(rng, count)
    edges = count + 2
    perimeter = edges * side
    s = E(side)
    one = E(Q(1, 4), 0, 3) * s ** 2
    up, down = (count + 1) // 2, (count - 1) // 2
    n, m = (up, down) if shade == "up" else (down, up)
    key = E(n) * one
    # a wrong side is only a route a student follows to the end when the
    # division comes out whole; 85/9 would stop them
    by_count = E(Q(perimeter, count)) if perimeter % count == 0 else None
    by_all = E(Q(perimeter, 3 * count)) if perimeter % (3 * count) == 0 else None
    pool = {
        "one_triangle": Mis("found the area of one triangle only", one),
        "all_triangles": Mis(f"found the area of all {count} triangles, not only the "
                             "shaded ones", E(count) * one),
        "other_half": Mis("found the area of the triangles that point the other way",
                          E(m) * one),
        "short_height": Mis("used √3/4 times the side as the height instead of √3/2 "
                            "times the side", key / E(2)),
        "no_half": Mis("multiplied the base by the height without taking half",
                       E(2) * key),
        "per_triangle": Mis(f"divided the perimeter by {count}, the number of triangles, "
                            f"instead of by {edges}, the number of outside edges",
                            E(n) * E(Q(1, 4), 0, 3) * by_count ** 2 if by_count else None),
        "every_edge": Mis(f"divided the perimeter by {3 * count}, every edge of every "
                          f"triangle, instead of by the {edges} outside edges",
                          E(n) * E(Q(1, 4), 0, 3) * by_all ** 2 if by_all else None),
        "square": Mis("used s² for each triangle's area, as though it were a square",
                      E(n) * s ** 2),
        "side_height": Mis("used the side length as each triangle's height",
                           E(n) * s ** 2 / E(2)),
        "no_square": Mis("used the side length instead of its square in (√3/4)s²",
                         E(n) * E(Q(1, 4), 0, 3) * s),
    }
    rationale = (f"The outline has {edges} edges, each one side of a triangle, so each side "
                 f"is {_n(perimeter)}/{edges} = {side} {unit}. One equilateral triangle has "
                 f"area (√3/4)s² = {one.plain()}, and {n} of them "
                 f"{'is' if n == 1 else 'are'} shaded, so the shaded area is "
                 f"{key.plain()} square {unit}.")
    _fresh(stem)
    P = {"kind": "rtt_logo_t5", "count": count, "perimeter": perimeter, "shade": shade,
         "ask": "shaded"}
    choices, latex, reasons, letter = assemble_fair(key, _named(pool), rng,
                                                    lean=(1, 1, 1, 3))
    return Item("rtt.equilateral_logo_alt3", "equilateral triangles", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex,
                figure=trapezoid_logo(count, shade=shade), params=P)


# ============================================== 30-60-90 and 45-45-90

# how often a side-length draw puts 0, 1, 2 or 3 of its options below the key:
# the angle draws fall on D least (a 30 or 45 key has few honest values below
# it), so the side draws lean that way and the letters even out overall
SIDE_LEAN = (1, 1, 1.5, 6)


def special_triangle_alt1(rng: random.Random, seed: int) -> Item:
    """rtt.special_triangle, drawn the same way, with a fair option set."""
    alpha = rng.choice([30, 45, 60])
    given = rng.choice(["p", "q", "hyp"])
    ask = rng.choice(["p", "q", "hyp", "angle_p", "angle_q"])
    if ask == given:
        raise ItemError("the stem would be asking for the number it states")
    layout = rng.choice(["left", "right"])
    val = E(rng.randint(2, 60))
    sides = _special_sides(alpha, given, val)
    _aspect_ok(float(sides["p"]), float(sides["q"]))
    # the format follows the seed, so a redrawn multiple-choice draw never
    # turns into a grid-in and the parent's share of each format holds
    fmt = "spr" if random.Random(seed * 7919 + 5).random() < 0.35 else "mcq"
    letter = rng.choice(LETTERS)
    trio = rng.choice(TRIOS) if rng.random() < 0.4 else None
    beta = 90 - alpha

    shown = {given: sides[given].plain()}
    angle_marks = {}
    mark = "p" if alpha != 45 else rng.choice(["p", "q", "both"])
    if ask.startswith("angle"):
        angle_marks[ask.split("_")[1]] = f"{letter}°"
        other = "q" if ask.endswith("p") else "p"
        if mark in (other, "both"):
            angle_marks[other] = f"{alpha if other == 'p' else beta}°"
        second = next(k for k in ("p", "q", "hyp") if k != given)
        shown[second] = sides[second].plain()
    else:
        for k in (("p", "q") if mark == "both" else (mark,)):
            angle_marks[k] = f"{alpha if k == 'p' else beta}°"
        if trio is None:
            shown[ask] = letter
    named = {"rt": trio[0], "p": trio[1], "q": trio[2]} if trio else None
    fig = right_triangle(float(sides["p"]), float(sides["q"]), layout=layout, sides=shown,
                         angles=angle_marks, names=named, note=True)

    g = sides[given]
    if ask.startswith("angle"):
        key = E(alpha if ask.endswith("p") else beta)
        other_angle = E(90) - key
        stem = rng.choice([f"In the triangle shown, what is the value of {letter} ?",
                           f"In the right triangle shown, what is the value of {letter} ?"])
        rationale = (f"The two legs are {sides['p'].plain()} and {sides['q'].plain()}, so "
                     f"the marked angle measures {key.plain()} degrees.")
        other_marked = len(angle_marks) == 2
        g2 = sides[next(k for k in ("p", "q", "hyp") if k != given)]
        pool = {
            "complement": Mis("gave the other acute angle", other_angle),
            "right_angle": Mis("gave the right angle rather than the marked one", E(90)),
            "side": Mis(f"gave the length of the side marked {g.plain()} instead of the "
                        f"angle measure", g),
            "side2": Mis(f"gave the length of the side marked {g2.plain()} instead of the "
                         f"angle measure", g2),
            # a 45-45-90 triangle read as the other special triangle: the
            # honest wrong values on both sides of a 45 key
            "thirty": Mis("took the triangle for one with angles of 30°, 60° and 90° "
                          "and gave its smaller acute angle",
                          E(30) if key == E(45) else None),
            "sixty": Mis("took the triangle for one with angles of 30°, 60° and 90° "
                         "and gave its larger acute angle",
                         E(60) if key == E(45) else None),
            "supplement": Mis("gave the supplement of the angle, 180 degrees minus its "
                              "measure", E(180) - key),
            "isosceles": Mis("took the two acute angles to be equal, 45 degrees each",
                             E(45) if key != E(45) else None),
            "no_right": Mis("subtracted the other marked angle from 180 without "
                            "subtracting the right angle",
                            E(180) - other_angle if other_marked else None),
        }
    else:
        key = sides[ask]
        if trio:
            seg = {"p": trio[0] + trio[1], "q": trio[0] + trio[2],
                   "hyp": trio[1] + trio[2]}[ask]
            stem = rng.choice([
                f"In the right triangle shown above, what is the length of {seg} ?",
                f"In the right triangle shown, what is the length of {seg} ?",
            ])
        else:
            stem = rng.choice([f"In the triangle shown, what is the value of {letter} ?",
                               f"In the right triangle shown, what is the value of "
                               f"{letter} ?"])
        shape_ratio = "1 : 1 : √2" if alpha == 45 else "1 : √3 : 2"
        noun = {"p": f"the leg beside the {alpha}° angle",
                "q": f"the leg opposite the {alpha}° angle", "hyp": "the hypotenuse"}
        rationale = (f"The angles are {alpha}°, {beta}° and 90°, so the sides are in the "
                     f"ratio {shape_ratio}. {noun[given][0].upper()}{noun[given][1:]} is "
                     f"{g.plain()}, which makes {noun[ask]} {key.plain()}.")
        third = sides[next(k for k in ("p", "q", "hyp") if k not in (given, ask))]
        pool = {
            "angle_measure": Mis("gave the measure of the marked angle instead of the "
                                 "length of the side", E(alpha)),
            "double": Mis("doubled the given side", E(2) * g),
            "half": Mis("halved the given side", g / E(2)),
            "sum_with_angle": Mis("added the given length and the marked angle measure",
                                  g + E(alpha)),
            "third_side": Mis("gave the third side of the triangle", third),
            "wrong_way": Mis("divided by the ratio of the sides where it should have "
                             "multiplied" if float(key) > float(g) else
                             "multiplied by the ratio of the sides where it should have "
                             "divided", g ** 2 / key),
        }
    _fresh(stem)
    P = {"kind": "rtt_special_t5", "alpha": alpha, "given": given, "value": float(val),
         "ask": ask}
    if fmt == "spr":
        if not key.is_rational:
            raise ItemError("this answer cannot be entered in a grid-in")
        return Item("rtt.special_triangle_alt1", "special right triangles", "medium", seed,
                    stem, "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, _named(pool)))
    if ask.startswith("angle"):
        # an angle key of 30 or 45 has few honest wrong values below it, so a
        # seed-fixed target here would throw those keys away and leave 60;
        # the angle draws take their letter from the pool, and the side draws
        # lean toward the letters the angle draws leave short (SIDE_LEAN)
        choices, latex, reasons, letter_ = assemble_fair(key, _named(pool), rng)
    else:
        choices, latex, reasons, letter_ = assemble_fair(key, _named(pool), rng,
                                                         lean=SIDE_LEAN)
    return Item("rtt.special_triangle_alt1", "special right triangles", "medium", seed,
                stem, "mcq", key, letter_, rationale, choices, reasons, latex, figure=fig,
                params=P)


# ======================================== 45-45-90: the other leg (item 1.2)

def special_triangle_easy1_alt1(rng: random.Random, seed: int) -> Item:
    n = rng.randint(2, 60)
    if n == 45:
        raise ItemError("a leg of 45 beside 45° angles reads as a trick")
    given = rng.choice(["p", "q"])
    ask = "q" if given == "p" else "p"
    letter = rng.choice(LETTERS)
    mark = rng.choice(["p", "q", "both"])
    angles = {k: "45°" for k in (("p", "q") if mark == "both" else (mark,))}
    fig = right_triangle(float(n), float(n), layout=rng.choice(["left", "right"]),
                         sides={given: str(n), ask: letter}, angles=angles, note=True)
    stem = rng.choice([f"In the triangle shown, what is the value of {letter} ?",
                       f"In the right triangle shown, what is the value of {letter} ?"])
    key = E(n)
    pool = {
        "angle_measure": Mis("gave the measure of the marked angle instead of the length "
                             "of the side", E(45)),
        "double": Mis("doubled the given side", E(2 * n)),
        "sum_with_angle": Mis("added the given length and the marked angle measure",
                              E(n + 45)),
        "half": Mis("halved the given side", E(Q(n, 2))),
        "hypotenuse": Mis("multiplied the leg by √2, which gives the hypotenuse instead of "
                          "the other leg", E(n) * ROOT2),
        "leg_from_hyp": Mis("divided the leg by √2, as though it were the hypotenuse",
                            E(n) / ROOT2),
        "times_root3": Mis("multiplied by √3, using the 1 : √3 : 2 side ratio instead of "
                           "1 : 1 : √2", E(n) * ROOT3),
        "over_root3": Mis("divided by √3, using the 1 : √3 : 2 side ratio instead of "
                          "1 : 1 : √2", E(n) / ROOT3),
    }
    rationale = (f"The acute angles are both 45°, so the triangle is isosceles and its two "
                 f"legs are equal: {letter} = {n}.")
    _fresh(stem)
    P = {"kind": "rtt_special_easy_t5", "alpha": 45, "given": given, "value": float(n),
         "ask": ask}
    if rng.random() < 0.25:
        return Item("rtt.special_triangle_easy1_alt1", "special right triangles", "easy",
                    seed, stem, "spr", key, key.gridin(), rationale, figure=fig, params=P,
                    spr_mistakes=gridin_mistakes(key, _named(pool)))
    choices, latex, reasons, letter_ = assemble_fair(key, _named(pool), rng,
                                                     lean=(1, 1, 1, 1.5))
    return Item("rtt.special_triangle_easy1_alt1", "special right triangles", "easy", seed,
                stem, "mcq", key, letter_, rationale, choices, reasons, latex, figure=fig,
                params=P)


# =========================================== sin of one angle, cos of the other

def complement_value_alt1(rng: random.Random, seed: int) -> Item:
    """Hypotenuse n, one leg √(n² − k²) and the other k; R and S complementary."""
    n = rng.randint(3, 12)
    k = rng.randint(1, n - 1)
    m = n * n - k * k
    given_fn = rng.choice(["sin", "cos"])
    R, S, T = rng.choice(TRIOS)
    root = E(1, 0, m)
    opp, adj = (root, E(k)) if given_fn == "sin" else (E(k), root)
    hyp = E(n)
    at_r = {"sin": opp / hyp, "cos": adj / hyp, "tan": opp / adj}
    at_s = {"sin": adj / hyp, "cos": opp / hyp, "tan": adj / opp}
    ask_fn = "cos" if given_fn == "sin" else "sin"
    given_v = at_r[given_fn]
    key = at_s[ask_fn]
    pool = {
        "tan_S": Mis(f"found tan {S} instead of {ask_fn} {S}", at_s["tan"]),
        "reciprocal": Mis("took the reciprocal of the ratio", E(1) / key),
        "tan_R": Mis(f"found tan {R}", at_r["tan"]),
        "same_angle": Mis(f"found {ask_fn} {R} instead of {ask_fn} {S}", at_r[ask_fn]),
        "no_root": Mis(f"found {ask_fn}² {R} = 1 {MINUS} {given_fn}² {R} and did not take "
                       "the square root", at_r[ask_fn] ** 2),
        "reciprocal_same": Mis(f"found {ask_fn} {R} instead of {ask_fn} {S} and took its "
                               "reciprocal", E(1) / at_r[ask_fn]),
    }
    stem = (f"In right triangle {R}{S}{T}, the sum of the measures of angle {R} and angle "
            f"{S} is 90 degrees. The value of {given_fn}({R}) is {given_v.plain()}. What "
            f"is the value of {ask_fn}({S}) ?")
    choices, latex, reasons, letter = assemble_fair(key, _named(pool), rng,
                                                    lean=(1, 1, 1, 2.5))
    rationale = (f"Angles {R} and {S} are complementary, so {ask_fn}({S}) = "
                 f"{given_fn}({R}) = {key.plain()}.")
    _fresh(stem)
    P = {"kind": "rtt_complement_value_t5", "given_fn": given_fn,
         "given": [str(given_v.coef), given_v.rad], "ask_fn": ask_fn}
    return Item("rtt.complement_value_alt1", "cofunctions", "easy", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ============================================ a ratio and a side: the perimeter

def ratio_perimeter_alt1(rng: random.Random, seed: int) -> Item:
    """`triple` is (opposite, adjacent, hypotenuse) for the angle the ratio names."""
    u, v, w = rng.choice(TRIPLES[:10])
    o, a, h = (u, v, w) if rng.random() < 0.5 else (v, u, w)
    k = rng.randint(2, 9)
    fn = rng.choice(["tan", "tan", "sin", "cos"])
    given = rng.choice(["opp", "adj"])
    X, Y, Z = rng.choice(TRIOS)
    unit = rng.choice(["units", "units", "centimeters", "inches"])
    num, den = {"tan": (o, a), "sin": (o, h), "cos": (a, h)}[fn]
    if math.gcd(num, den) != 1:
        raise ItemError("the ratio is printed in lowest terms")
    seg, length = ((f"{Y}{Z}", k * o) if given == "opp" else (f"{X}{Z}", k * a))
    key = E(k * (o + a + h))
    # the number of the printed ratio the given side matches, and the other one
    part = o if given == "opp" else a
    swap = {num: den, den: num}.get(part)
    if swap is not None and (length * (o + a + h)) % swap == 0:
        wrong_match = Mis(f"matched the given side to {swap} in the ratio instead of to "
                          f"{part}", E(Q(length * (o + a + h), swap)))
    else:
        wrong_match = None
    pool = {
        "primitive": Mis("used the two numbers in the ratio and their hypotenuse as the "
                         "side lengths", E(o + a + h)),
        "legs_as_hyp": Mis("added the two legs to get the hypotenuse", E(2 * k * (o + a))),
        "ratio_plus_side": Mis("added the two numbers in the ratio to the given side",
                               E(num + den + length)),
        "legs_only": Mis("added only the two legs", E(k * (o + a))),
        "area": Mis("found the area instead of the perimeter", E(Q(k * k * o * a, 2))),
        "no_given": Mis("added the two sides it found but left out the given side",
                        E(k * (o + a + h) - length)),
        "hypotenuse": Mis("found the hypotenuse and stopped there", E(k * h)),
        "side_as_scale": Mis("multiplied the sides of the ratio's triangle by the given "
                             "side instead of by the scale factor",
                             E(length * (o + a + h))),
        "wrong_match": wrong_match,
    }
    stem = (f"In triangle {X}{Y}{Z}, angle {Z} is a right angle and the length of {seg} "
            f"is {length} {unit}. If {fn} {X} = {num}/{den}, what is the perimeter, in "
            f"{unit}, of triangle {X}{Y}{Z} ?")
    rationale = (f"The sides of triangle {X}{Y}{Z} are in the ratio {o} : {a} : {h}, and "
                 f"{seg} = {length} = {k} × {o if given == 'opp' else a}, so the sides "
                 f"are {k * o}, {k * a} and {k * h}, and the perimeter is "
                 f"{key.plain()}.")
    # a perimeter a dozen times the true one, for a triangle whose side is
    # printed, is crossed out on sight rather than computed
    # (the number of options below the key follows the seed, so a redraw keeps it)
    below = random.Random(seed * 7919 + 6).randrange(4)
    choices, latex, reasons, letter = assemble_fair(key, _named(pool), rng, mag=12,
                                                    only=below)
    _fresh(stem)
    P = {"kind": "rtt_ratio_perimeter_t5", "fn": fn, "num": num, "den": den,
         "given": given, "length": length}
    return Item("rtt.ratio_perimeter_alt1", "trigonometric ratios", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================================ legs a√n and b√n, find c√n

def scaled_hypotenuse_alt1(rng: random.Random, seed: int) -> Item:
    u, v, _ = rng.choice(TRIPLES[:6])
    k = rng.randint(1, 4)
    a, b = (u * k, v * k) if rng.random() < 0.5 else (v * k, u * k)
    n = rng.choice((2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23, 26, 29, 30, 31,
                    33, 34, 35, 37, 38, 39, 41, 42, 43))
    c2 = a * a + b * b
    c = math.isqrt(c2)
    if c * c != c2:
        raise ItemError("the legs are not a Pythagorean pair")
    A, B, C = rng.choice(TRIOS)
    key = E(c, 0, n)
    root_sum = E(1, 0, (a + b) * n)
    surface = {root_sum: f"√({a + b} · {n})"}
    pool = {
        "difference": Mis("subtracted the legs", E(abs(b - a), 0, n)),
        "sum": Mis("added the legs", E(a + b, 0, n)),
        "root_of_sum": Mis("added the coefficients of the legs and took the square root of "
                           "that sum times the radicand", root_sum),
        "no_root": Mis("stopped at the square of the hypotenuse", E(c2 * n)),
        "dropped_root": Mis(f"dropped the √{n} from the answer", E(c)),
        "half_root": Mis(f"wrote √({c2:,} · {n}) as {c} · {n}, taking the square root of "
                         f"{c2:,} only", E(c * n)),
        "kept_root": Mis(f"squared only the coefficients, kept the √{n} and did not take "
                         "the square root", E(c2, 0, n)),
    }
    choices, latex, reasons, letter = assemble_fair(
        key, _named(pool), rng, fmt_value=lambda x: surface.get(x, x.plain()),
        lean=(2, 1, 1, 1.2))
    stem = (f"In triangle {A}{B}{C}, angle {B} is a right angle. The length of side "
            f"{A}{B} is {E(a, 0, n).plain()} and the length of side {B}{C} is "
            f"{E(b, 0, n).plain()}. What is the length of side {A}{C} ?")
    rationale = (f"{A}{C}² = ({a}√{n})² + ({b}√{n})² = {c2 * n:,}, so {A}{C} = {c}√{n}.")
    _fresh(stem)
    P = {"kind": "rtt_scaled_hypotenuse_t5", "a": a, "b": b, "n": n}
    return Item("rtt.scaled_hypotenuse_alt1", "the Pythagorean theorem", "medium", seed,
                stem, "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ============================================ complementary angles as expressions

def cofunction_angles_alt1(rng: random.Random, seed: int) -> Item:
    """cos U = sin V only when the two acute angles are complementary."""
    m1, m2 = rng.randint(1, 8), rng.randint(1, 8)
    b1, b2 = rng.randint(1, 80), rng.randint(1, 80)
    x = Q(90 - b1 - b2, m1 + m2)
    if x.denominator != 1 or x <= 0:
        raise ItemError("x is not a whole positive number")
    a1, a2 = m1 * x + b1, m2 * x + b2
    if not (0 < a1 < 90 and 0 < a2 < 90):
        raise ItemError("one of the two angles is not acute")
    fn = rng.choice(["cos_sin", "sin_cos"])
    first, second = ("cos", "sin") if fn == "cos_sin" else ("sin", "cos")
    U, V = rng.choice([("Q", "R"), ("A", "B"), ("P", "S"), ("X", "Y"), ("J", "K"),
                       ("M", "N")])
    key = E(x)

    def expr(m, b):
        head = "x" if m == 1 else f"{m}x"
        return f"{head} + {b}"

    stem = rng.choice([
        f"For two acute angles, angle {U} and angle {V}, {first} {U} = {second} {V}. The "
        f"measures, in degrees, of angle {U} and angle {V} are {expr(m1, b1)} and "
        f"{expr(m2, b2)}, respectively. What is the value of x ?",
        f"Angle {U} and angle {V} are acute angles for which {first} {U} = {second} {V}. "
        f"The measure of angle {U} is {expr(m1, b1)} degrees and the measure of angle {V} "
        f"is {expr(m2, b2)} degrees. What is the value of x ?",
    ])

    def root(den, num):
        if not den:
            return None
        val = Q(num, den)
        return E(val) if val.denominator == 1 else None

    pool = {
        "set_equal": Mis("set the two measures equal instead of complementary",
                         root(m1 - m2, b2 - b1)),
        "supplementary": Mis("made the two angles supplementary instead of complementary",
                             root(m1 + m2, 180 - b1 - b2)),
        "first_right": Mis("set only the first angle equal to 90 degrees",
                           root(m1, 90 - b1)),
        "second_right": Mis("set only the second angle equal to 90 degrees",
                            root(m2, 90 - b2)),
        "angle_u": Mis(f"gave the measure of angle {U} rather than the value of x",
                       E(a1) if a1 != x else None),
        "angle_v": Mis(f"gave the measure of angle {V} rather than the value of x",
                       E(a2) if a2 != x else None),
        "add_constants": Mis("added the constants to 90 instead of subtracting them",
                             root(m1 + m2, 90 + b1 + b2)),
        "subtract_x": Mis("subtracted the x-terms instead of adding them",
                          root(m1 - m2, 90 - b1 - b2)),
        "equal_first": Mis(f"took both angles to be 45 degrees and solved "
                           f"{expr(m1, b1)} = 45", root(m1, 45 - b1)),
        "equal_second": Mis(f"took both angles to be 45 degrees and solved "
                            f"{expr(m2, b2)} = 45", root(m2, 45 - b2)),
        "signs": Mis("subtracted 90 from the sum of the constants instead of subtracting "
                     "that sum from 90", -key),
        "difference": Mis(f"set the measure of angle {U} minus the measure of angle {V} "
                          "equal to 90", root(m1 - m2, 90 - b1 + b2)),
        "difference_back": Mis(f"set the measure of angle {V} minus the measure of angle "
                               f"{U} equal to 90", root(m2 - m1, 90 + b1 - b2)),
    }
    rationale = (f"Complementary angles give ({expr(m1, b1)}) + ({expr(m2, b2)}) = 90, so "
                 f"{m1 + m2}x = {90 - b1 - b2} and x = {key.plain()}.")
    _fresh(stem)
    P = {"kind": "rtt_cofunction_angles_t5", "m1": m1, "b1": b1, "m2": m2, "b2": b2}
    # most wrong values here fall above a small x, so the number of options
    # below the key is chosen first and a draw that cannot supply it is redrawn
    # (the choice follows the seed, not the draw, so a redraw keeps it)
    below = random.Random(seed * 7919 + 4).randrange(4)
    choices, latex, reasons, letter = assemble_fair(key, _named(pool), rng, signed=True,
                                                    only=below)
    return Item("rtt.cofunction_angles_alt1", "cofunctions", "hard", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)
