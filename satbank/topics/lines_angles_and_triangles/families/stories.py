"""Situations for the two similarity templates that tell a story.

`shadow` and `similar_side` each printed one sentence frame, so a student who
practised either saw the same two trees or the same triangle ABC every time.
The siblings here keep the parent's mathematics and its named wrong answers
exactly (the pools are copied, not shared, so the parents cannot move) and
change only the situation and the sentence that carries it.

Each situation draws its own numbers from a range that fits it: a referee is
five or six feet tall, a wind turbine tower is sixty to a hundred meters, and
a quilt patch is a few inches across.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, unit_word
from ..kit import both_sides, plain
from .triangles import finish

__all__ = ["shadow_alt1", "shadow_alt2", "similar_side_alt1", "similar_side_alt2",
           "shadow_alt3", "shadow_alt4"]


# ============================================================ shadows

# height over shadow for both objects (the sun's slope), never 1, because an
# object as tall as its shadow makes the answer the other shadow
SLOPES = [Q(1, 2), Q(2, 3), Q(3, 4), Q(4, 3), Q(3, 2), Q(5, 3), Q(2), Q(5, 2), Q(3)]

# name: (tall height range, short height range, unit, stem). The numbers are
# always printed in the parent's order: known height, its shadow, the second
# shadow, which is what the option reader relies on.
SHADOW_FEET = {
    "ranger": ((30, 80), (4, 8), "foot", "feet",
               "A park ranger knows that the pine tree beside the visitor center is "
               "{h1} feet tall. One afternoon the tree casts a shadow {s1} feet long, "
               "and a trail sign next to it casts a shadow {s2} {u2} long. How tall, "
               "in feet, is the trail sign?"),
    "class": ((20, 60), (5, 6), "foot", "feet",
              "During a science class, students measured shadows on a level field. "
              "The school's flagpole, which is {h1} feet tall, had a shadow {s1} feet "
              "long, and at the same moment one student's shadow was {s2} {u2} long. "
              "What is the student's height, in feet?"),
    "sidewalk": ((15, 40), (4, 5), "foot", "feet",
                 "A city engineer is checking shadows along a level sidewalk. A "
                 "streetlight that is {h1} feet tall has a shadow {s1} feet long, "
                 "while a parking meter on the same sidewalk has a shadow {s2} {u2} "
                 "long. What is the height, in feet, of the parking meter?"),
    "silo": ((40, 100), (4, 6), "foot", "feet",
             "On a flat field, a grain silo {h1} feet tall casts a shadow that is "
             "{s1} feet long. At the same time, a fence post near the silo casts a "
             "shadow that is {s2} {u2} long. How many feet tall is the fence post?"),
    "stadium": ((60, 120), (5, 6), "foot", "feet",
                "The light tower at a high school stadium is {h1} feet tall. Late one "
                "afternoon, its shadow on the level field is {s1} feet long. At that "
                "moment, the shadow of a referee standing on the field is {s2} {u2} "
                "long. How tall, in feet, is the referee?"),
}
SHADOW_METERS = {
    "turbine": ((60, 100), (2, 4), "meter", "meters",
                "A wind turbine tower that stands {h1} meters tall on level ground "
                "casts a shadow {s1} meters long. A maintenance shed beside the tower "
                "casts a shadow {s2} {u2} long at the same time. What is the height, "
                "in meters, of the shed?"),
    "redwood": ((50, 90), (2, 6), "meter", "meters",
                "A biologist knows that a redwood tree in a research plot is {h1} "
                "meters tall. When the redwood's shadow is {s1} meters long, the "
                "shadow of a young redwood planted nearby is {s2} {u2} long. How "
                "tall, in meters, is the young redwood?"),
    "obelisk": ((15, 40), (2, 5), "meter", "meters",
                "A tour guide explains that the stone obelisk in the town square is "
                "{h1} meters tall. In the late morning, the obelisk's shadow is {s1} "
                "meters long, and the shadow of a bronze statue in the same square is "
                "{s2} {u2} long. How tall, in meters, is the statue?"),
    "columns": ((8, 20), (2, 7), "meter", "meters",
                "An outdoor sculpture has two upright steel columns on level ground. "
                "The taller column is {h1} meters tall and casts a shadow {s1} meters "
                "long. At the same moment, the shorter column casts a shadow {s2} "
                "{u2} long. What is the height, in meters, of the shorter column?"),
}


def _shadow_numbers(rng, tall, short, slopes=SLOPES):
    """A slope, then a short and a tall height it divides, so every length is whole."""
    r = rng.choice(slopes)
    lows = [h for h in range(short[0], short[1] + 1) if h % r.numerator == 0]
    highs = [h for h in range(tall[0], tall[1] + 1) if h % r.numerator == 0]
    if not lows or not highs:
        raise ItemError("no whole-number heights fit this slope")
    h2, h1 = rng.choice(lows), rng.choice(highs)
    return h1, int(h1 / r), int(h2 / r)


def _shadow_pool(h1, s1, s2):
    """The parent's pool, copied: the same six mistakes in the same words."""
    def show(v):
        v = Q(v)
        return E(v) if v > 0 and v.denominator == 1 else None
    pool = {
        "swap": Mis("multiplied the two shadows and divided by the known height",
                    show(Q(s1 * s2, h1))),
        "shadow_ratio": Mis("gave the ratio of the two shadows rather than the "
                            "height", show(Q(s1, s2))),
        "height_over_shadow": Mis("divided the known height by the second shadow",
                                  show(Q(h1, s2))),
        "invert_ratio": Mis("set up the proportion upside down, multiplying the "
                            "known height by the wrong shadow", show(Q(h1 * s1, s2))),
        "diff_shadows": Mis("subtracted one shadow from the other", show(Q(s1 - s2))),
        "height_minus_shadow": Mis("subtracted the second shadow from the known "
                                   "height", show(Q(h1 - s2)) if h1 > s2 else None),
    }
    order = ["swap", "shadow_ratio", "height_over_shadow", "diff_shadows",
             "height_minus_shadow", "invert_ratio"]
    return pool, order


def _distinct_named(mistakes, key, need=3):
    values = {m.value for m in mistakes if m.value is not None and m.value != key}
    if len(values) < need:
        raise ItemError("fewer than three different named wrong answers for this draw")


# key at A, B, C, D for the corrected siblings (meeting 2026-12-07, task 5),
# and their slopes: the parent's, with the sun higher more often (an object
# taller than its shadow), which is when the reading mistakes land below the key
SHADOW_PLACES = (0.15, 0.8, 2.5, 20)
SIBLING_SLOPES = [Q(1, 2), Q(3, 4), Q(4, 3), Q(3, 2), Q(5, 3), Q(2), Q(2), Q(5, 2),
                  Q(5, 2), Q(3)]


def _shadow_sibling_pool(h1, s1, s2, decimals=True):
    """The parent's six mistakes, in its words, plus three that land below a
    short object's height: reading its shadow as its height, stopping at the
    known object's height-to-shadow ratio, and the additive mistake of keeping
    the difference between height and shadow instead of the ratio.

    A wrong answer may print as a short decimal (7.5, 2.25) where the parent
    dropped it; `both_sides` still refuses a four whose key is the only whole
    number, and a stem that asks "how many feet" gets whole numbers only. No
    wrong height is as tall as the known object: the question is about the
    shorter of the two, so a 784-foot fence post beside a 56-foot silo is
    crossed out without any mathematics."""
    def show(v):
        v = Q(v)
        ok = 100 % v.denominator == 0 if decimals else v.denominator == 1
        return E(v) if 0 < v < h1 and ok else None
    return [
        Mis("multiplied the two shadows and divided by the known height",
            show(Q(s1 * s2, h1))),
        Mis("gave the ratio of the two shadows rather than the height", show(Q(s1, s2))),
        Mis("divided the known height by the second shadow", show(Q(h1, s2))),
        Mis("subtracted one shadow from the other", show(Q(s1 - s2))),
        Mis("subtracted the second shadow from the known height",
            show(Q(h1 - s2)) if h1 > s2 else None),
        Mis("set up the proportion upside down, multiplying the known height by the "
            "wrong shadow", show(Q(h1 * s1, s2))),
        Mis("gave the second shadow's length as the height, as if every object were "
            "as tall as its shadow", show(s2)),
        Mis("found the known object's height-to-shadow ratio and stopped",
            show(Q(h1, s1))),
        Mis("added the difference between the known height and its shadow to the "
            "second shadow, instead of using the ratio", show(s2 + h1 - s1)),
    ]


def _shadow_story(name, table, rng, seed, story, h1, s1, s2, fmt, wrongs,
                  sibling=False) -> Item:
    story = story or rng.choice(sorted(table))
    tall, short, one, many, frame = table[story]
    if h1 is None or s1 is None or s2 is None:
        h1, s1, s2 = _shadow_numbers(rng, tall, short,
                                     SIBLING_SLOPES if sibling else SLOPES)
    if min(h1, s1, s2) <= 0 or s2 >= s1 or h1 == s1:
        raise ItemError("the second object must be the shorter of the two")
    exact = Q(h1 * s2, s1)
    if exact.denominator != 1:
        raise ItemError("this height is not a whole number")
    key = E(exact)
    pool, order = _shadow_pool(h1, s1, s2)     # the parent's order: the inverted
    # proportion stays last, since it makes a fence post taller than the silo
    if sibling and wrongs is None:
        # the parent's first three were nearly always above the key (choice A
        # in four draws of five); this takes them from both sides
        mistakes = both_sides(key, _shadow_sibling_pool(h1, s1, s2,
                                                        "How many" not in frame),
                              rng, SHADOW_PLACES, shown=plain)
    else:
        mistakes = [pool[w] for w in (wrongs or order) if pool[w].value is not None]
    _distinct_named(mistakes, key)
    stem = frame.format(h1=h1, s1=s1, s2=s2, u2=unit_word(s2, one, many))
    rationale = (f"The object and its shadow make a right triangle, and the sun's rays "
                 f"meet both objects at the same angle, so the two triangles are "
                 f"similar and height over shadow is the same for both: {h1}/{s1} = "
                 f"h/{s2} gives h = {plain(exact)}.")
    params = {"kind": f"lat_{name.split('.')[1]}", "h1": h1, "s1": s1, "s2": s2,
              "closest": False, "step": 5}
    return finish(name, "similar triangles in a shadow problem", "easy", seed, stem,
                  key, mistakes, rng, rationale, params=params, fmt=fmt)


def shadow_alt1(rng: random.Random, seed: int, *, story=None, h1=None, s1=None,
                s2=None, fmt="mcq", wrongs=None) -> Item:
    """Shadows measured in feet: a park, a school field, a sidewalk, a farm, a stadium."""
    return _shadow_story("lat.shadow_alt1", SHADOW_FEET, rng, seed, story, h1, s1, s2,
                         fmt, wrongs)


def shadow_alt2(rng: random.Random, seed: int, *, story=None, h1=None, s1=None,
                s2=None, fmt="mcq", wrongs=None) -> Item:
    """Shadows measured in meters: a wind farm, a forest plot, a town square, a sculpture."""
    return _shadow_story("lat.shadow_alt2", SHADOW_METERS, rng, seed, story, h1, s1, s2,
                         fmt, wrongs)


def shadow_alt3(rng: random.Random, seed: int, *, story=None, h1=None, s1=None,
                s2=None, fmt="mcq", wrongs=None) -> Item:
    """`shadow_alt1` (feet) with its wrong answers on both sides of the key
    (meeting 2026-12-07, task 5; serves in its place)."""
    return _shadow_story("lat.shadow_alt3", SHADOW_FEET, rng, seed, story, h1, s1, s2,
                         fmt, wrongs, sibling=True)


def shadow_alt4(rng: random.Random, seed: int, *, story=None, h1=None, s1=None,
                s2=None, fmt="mcq", wrongs=None) -> Item:
    """`shadow_alt2` (meters) with its wrong answers on both sides of the key
    (meeting 2026-12-07, task 5; serves in its place)."""
    return _shadow_story("lat.shadow_alt4", SHADOW_METERS, rng, seed, story, h1, s1,
                         s2, fmt, wrongs, sibling=True)


# ============================================== a side under a scale factor

# name: (side range, scale factor range, unit, stem). Each stem prints exactly
# two numbers, the scale factor directly before "times" and the given side.
SIDE_DESIGN = {
    "logo": ((3, 15), (2, 6), "centimeter", "centimeters",
             "A graphic designer enlarges a triangular logo so that the new logo is "
             "similar to the original. Each side of the new logo is {k} times as long "
             "as the corresponding side of the original. One side of the original "
             "logo is {side} {u} long. What is the length, in centimeters, of the "
             "corresponding side of the new logo?"),
    "mural": ((6, 24), (3, 8), "inch", "inches",
              "An art student sketches a triangle and then paints a similar triangle "
              "on a mural. Every side of the painted triangle is {k} times the length "
              "of the matching side of the sketch. If the longest side of the sketch "
              "is {side} {u}, how long, in inches, is the longest side of the painted "
              "triangle?"),
    "photo": ((4, 12), (2, 5), "centimeter", "centimeters",
              "A photo of a triangular yield sign is printed in a small size and a "
              "large size, and the two images of the sign are similar triangles. Each "
              "side of the sign in the large print is {k} times as long as the same "
              "side in the small print. A side of the sign in the small print measures "
              "{side} {u}. What is the length, in centimeters, of that side in the "
              "large print?"),
    "kite": ((6, 24), (2, 3), "inch", "inches",
             "A kite maker sells two kites whose triangular faces are similar. Each "
             "side of the large kite's face is {k} times the length of the "
             "corresponding side of the small kite's face. One side of the small "
             "kite's face is {side} {u} long. How many inches long is the "
             "corresponding side of the large kite's face?"),
}
SIDE_OUTDOOR = {
    "garden": ((4, 24), (2, 5), "foot", "feet",
               "A landscape architect designs a triangular flower bed and a larger "
               "triangular lawn that is similar to it. Each side of the lawn is {k} "
               "times as long as the corresponding side of the flower bed. If one side "
               "of the flower bed is {side} {u} long, what is the length, in feet, of "
               "the corresponding side of the lawn?"),
    "drill": ((3, 15), (2, 4), "yard", "yards",
              "For a passing drill, a soccer coach sets cones at the corners of a small "
              "triangle and then sets up a larger, similar triangle for a second drill. "
              "Each side of the larger triangle is {k} times the length of the "
              "corresponding side of the smaller one. The shortest side of the smaller "
              "triangle is {side} {u}. What is the length, in yards, of the shortest "
              "side of the larger triangle?"),
    "quilt": ((3, 10), (2, 4), "inch", "inches",
              "In a quilt pattern, every large triangular patch is similar to every "
              "small triangular patch, and the sides of a large patch are {k} times as "
              "long as the corresponding sides of a small patch. A side of a small "
              "patch is {side} {u} long. How long, in inches, is the corresponding "
              "side of a large patch?"),
    "roof": ((18, 48), (2, 3), "inch", "inches",
             "A carpenter builds a triangular roof frame for a doghouse and a similar "
             "triangular roof frame for a garden shed. Each side of the shed's frame "
             "is {k} times the length of the corresponding side of the doghouse's "
             "frame. One side of the doghouse's frame is {side} {u} long. What is the "
             "length, in inches, of the corresponding side of the shed's frame?"),
}


# The largest wrong length a free draw offers and the largest scale factor that
# offers the volume mistake (the parent's limits, copied).
SIDE_CAP = 1000
CUBE_K = 3
# First place is given twice the weight of each other place when a draw can
# reach it: most story draws use a scale factor of 2 or 3, so fewer need help.
FIRST_WEIGHT = 2


def _length(v, cap=SIDE_CAP):
    """A whole positive length no larger than `cap`. The parent's `whole` caps at
    360, which is an angle's limit; a length gets the parent's length cap."""
    v = Q(v)
    return E(v) if 0 < v <= cap and v.denominator == 1 else None


def _side_pool(side, k):
    """The parent's free-draw pool, copied: the same seven mistakes in the same
    words. The first four land below the key and the last three above it."""
    pool = {
        "sub": Mis("subtracted the scale factor from the side", _length(side - k)),
        "same": Mis("left the side unchanged, as if similar meant congruent",
                    _length(side)),
        "add": Mis("added the scale factor instead of multiplying by it",
                   _length(side + k)),
        "divide": Mis("divided by the scale factor instead of multiplying",
                      _length(Q(side, k))),
        "longer": Mis("multiplied by the scale factor and then added the original "
                      "side, as if the new side were that many times longer than "
                      "the old one", _length(side * (k + 1))),
        "square": Mis("multiplied by the square of the scale factor, which is what "
                      "happens to an area", _length(side * k * k)),
        "cube": Mis("multiplied by the cube of the scale factor, which is what "
                    "happens to a volume",
                    _length(side * k ** 3) if k <= CUBE_K else None),
    }
    order = ["sub", "same", "add", "divide", "longer", "square", "cube"]
    return pool, order


def _spread(pool, order, key, rng):
    """The parent's `side_spread`, copied with this file's FIRST_WEIGHT: the
    rng chooses how many of the three come from above the key, so the key's
    place among the ascending options varies, and the k cubed mistake is used
    only as the third overshoot."""
    below, above, seen = [], [], {key}
    for name in order:
        m = pool[name]
        if m.value is None or m.value in seen:
            continue
        seen.add(m.value)
        (below if m.value < key else above).append(m)
    lo, hi = max(0, 3 - len(below)), min(3, len(above))
    if lo > hi:
        raise ItemError("fewer than three different named wrong answers")
    counts = list(range(lo, hi + 1))
    n_above = rng.choices(counts, [FIRST_WEIGHT if n == 3 else 1 for n in counts])[0]
    rng.shuffle(below)
    rng.shuffle(above)
    above.sort(key=lambda m: m is pool["cube"])     # the volume mistake only when needed
    return below[:3 - n_above] + above[:n_above]


def _side_story(name, table, rng, seed, story, side, k, fmt, wrongs) -> Item:
    story = story or rng.choice(sorted(table))
    sides, factors, one, many, frame = table[story]
    side = side or rng.randrange(sides[0], sides[1] + 1)
    k = k or rng.randrange(factors[0], factors[1] + 1)
    if side <= 0 or k < 2:
        raise ItemError("a scale factor of at least 2 on a positive side")
    key = E(side * k)
    pool, order = _side_pool(side, k)
    if wrongs is None:              # a free draw takes three from both sides of the key
        mistakes = _spread(pool, order, key, rng)
    else:
        mistakes = [pool[w] for w in wrongs if pool[w].value is not None]
    _distinct_named(mistakes, key)
    stem = frame.format(k=k, side=side, u=unit_word(side, one, many))
    rationale = (f"Corresponding sides of similar figures are in the ratio of the scale "
                 f"factor, so the side is {k}({side}) = {side * k} {many}.")
    params = {"kind": f"lat_{name.split('.')[1]}", "side": side, "k": k}
    return finish(name, "side lengths under a similarity", "medium", seed, stem, key,
                  mistakes, rng, rationale, params=params, fmt=fmt)


def similar_side_alt1(rng: random.Random, seed: int, *, story=None, side=None, k=None,
                      fmt="mcq", wrongs=None) -> Item:
    """Enlargements in design and art: a logo, a mural, a photo print, a kite."""
    return _side_story("lat.similar_side_alt1", SIDE_DESIGN, rng, seed, story, side, k,
                       fmt, wrongs)


def similar_side_alt2(rng: random.Random, seed: int, *, story=None, side=None, k=None,
                      fmt="mcq", wrongs=None) -> Item:
    """Similar triangles built outdoors: a garden, a soccer drill, a quilt, a roof frame."""
    return _side_story("lat.similar_side_alt2", SIDE_OUTDOOR, rng, seed, story, side, k,
                       fmt, wrongs)
