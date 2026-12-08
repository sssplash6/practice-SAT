"""Corrected siblings that never print an unnamed filler (meeting 2026-12-07, task 5).

Each parent here handed `assemble` a pool too short for some draws, so the
fourth option was patched with `near-miss arithmetic slip`, which the student
reads as "a nearby value, not tied to a specific mistake". Each sibling serves
in place of its parent (`satbank/serving.py`, REPLACED); the parent still
generates by (template, seed) for saved questions.

A sibling calls its parent for the draw itself, so the numbers, stem, figure,
rationale, tier and format are the parent's byte for byte. Only the multiple
choice options are chosen again: from the parent's named mistakes plus a few
more that are real mistakes on the same figure, three at a time with some
below the key and some above it (`kit.both_sides`), and assembled with
`named_only=True`, so a draw that cannot name three wrong answers is thrown
back instead of patched.

    shadow_alt5              lat.shadow: the second tree's height; the pool
                             gains "gave the second shadow as the height",
                             "stopped at the known tree's height-to-shadow
                             ratio" and "added the difference between height
                             and shadow"
    isosceles_alt1           lat.isosceles: the apex angle; the pool gains
                             the complement of the base angle in the exterior
                             frame ("subtracted a right angle from the
                             exterior angle")
    perp_transversal_alt1    lat.perp_transversal: 90 minus the transversal's
                             angle; the pool gains the exterior angle where the
                             transversals meet (a + a) and "subtracted both
                             angles marked a" from the right angle or from the
                             given angle, which land below the key
"""

from __future__ import annotations

import functools
import random
import re
from dataclasses import replace
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, hands_the_key_over
from ..kit import both_sides, deg, plain, q, singles_out, whole
from .parallels import perp_transversal
from .similar import shadow
from .triangles import isosceles

__all__ = ["shadow_alt5", "isosceles_alt1", "perp_transversal_alt1"]


def _flat(stem: str) -> str:
    return re.sub(r"\s+", " ", str(stem).lower()).strip()


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """The stems this topic's official reproductions print, flattened the way
    server/drill.py pinned() flattens them."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(_flat(src.build(random.Random(0)).stem))
        except Exception:                                           # noqa: BLE001
            continue
    return frozenset(out)


def lone_double(key, values) -> bool:
    """The key is the only option that is twice another, or the only one that is
    half another: a guesser who looks for a doubled pair finds it without any
    geometry (review, 2026-12-07: in `isosceles_alt1` the complement of the base
    angle is half the apex angle, and in `perp_transversal_alt1` the angle where
    the transversals meet is twice b, so the key was that lone partner on more
    than a third of the draws)."""
    nums = [q(key)] + [q(v) for v in values]
    pairs = [(i, j) for i in range(4) for j in range(4) if i != j and nums[j] != 0
             and nums[i] == 2 * nums[j]]
    return {i for i, _ in pairs} == {0} or {j for _, j in pairs} == {0}


def _two_sided(key, mistakes, rng, weights, shown) -> list[Mis]:
    """`kit.both_sides`, with a trio refused when the key is the lone doubled or
    halved option (`lone_double`). The draw of the place and the trio is the
    same as there."""
    import itertools
    k = q(key)
    below, above, seen = [], [], {k}
    for m in mistakes:
        if m is None or m.value is None:
            continue
        v = q(m.value)
        if v in seen:
            continue
        seen.add(v)
        (below if v < k else above).append(m)
    places = [n for n in range(4) if n <= len(below) and 3 - n <= len(above)
              and weights[n] > 0]
    if not places:
        raise ItemError("fewer than three different named wrong answers")
    first = rng.choices(places, [weights[n] for n in places])[0]
    rng.shuffle(below)
    rng.shuffle(above)
    for n in [first] + [p for p in places if p != first]:
        for lo in itertools.combinations(below, n):
            for hi in itertools.combinations(above, 3 - n):
                trio = list(lo) + list(hi)
                vals = [m.value for m in trio]
                if singles_out(k, vals) is not None or lone_double(k, vals):
                    continue
                if hands_the_key_over([shown(key)] + [shown(v) for v in vals], "A"):
                    continue
                return trio
    raise ItemError("every trio of named mistakes singles the key out")


def _reissue(item: Item, name: str, mistakes, rng, weights, shown,
             pick=both_sides) -> Item:
    """The parent's item under the sibling's name, with three named options. A
    draw that prints an official stem word for word is thrown back: practice
    never serves one (server/drill.py pinned()), and the parent's stems carry
    no numbers in some frames (the figure does)."""
    if _flat(item.stem) in _official_stems():
        raise ItemError("the draw reproduces an official stem")
    params = dict(item.params, kind="lat_" + name.split(".", 1)[1])
    if item.fmt != "mcq":
        return replace(item, template=name, params=params)
    trio = pick(item.key, mistakes, rng, weights, shown=shown)
    choices, latex, reasons, letter = assemble(item.key, trio, rng, fmt_value=shown,
                                               named_only=True)
    return replace(item, template=name, choices=choices, reasons=reasons,
                   latex_choices=latex, answer=letter, params=params)


# ------------------------------------------------------------------ shadows

# key at A, B, C, D: how often the draw asks for 0..3 wrong answers below the key
SHADOW_WEIGHTS = (3, 1.5, 1, 1)


def shadow_alt5(rng: random.Random, seed: int, *, fmt="mcq", unit=False, **kw) -> Item:
    """`lat.shadow` with three named wrong heights, some on each side of the key."""
    item = shadow(rng, seed, fmt=fmt, unit=unit, **kw)
    p = item.params
    h1, s1, s2 = p["h1"], p["s1"], p["s2"]
    if p["closest"]:
        # the parent's free draws are always the exact trees story; a "closest"
        # monument item is a source rebuild, which the sibling does not serve
        raise ItemError("the sibling serves the parent's exact free draws only")

    def show(v):
        # no wrong height as tall as the known tree (the question is about the
        # shorter one), and a whole number or a short decimal
        v = Q(v)
        return E(v) if 0 < v < h1 and 100 % v.denominator == 0 else None

    mistakes = [
        Mis("multiplied the two shadows and divided by the known height",
            show(Q(s1 * s2, h1))),
        Mis("gave the ratio of the two shadows rather than the height", show(Q(s1, s2))),
        Mis("divided the known height by the second shadow", show(Q(h1, s2))),
        Mis("subtracted one shadow from the other", show(Q(s1 - s2))),
        Mis("subtracted the second shadow from the known height", show(Q(h1 - s2))),
        Mis("gave the second shadow's length as the height, as if every object were "
            "as tall as its shadow", show(s2)),
        Mis("found the known tree's height-to-shadow ratio and stopped",
            show(Q(h1, s1))),
        Mis("added the difference between the known height and its shadow to the "
            "second shadow, instead of using the ratio", show(s2 + h1 - s1)),
    ]
    return _reissue(item, "lat.shadow_alt5", mistakes, rng, SHADOW_WEIGHTS,
                    deg if unit else plain, pick=_two_sided)


# ------------------------------------------------------------------ isosceles

ISOSCELES_WEIGHTS = (1, 1, 1, 1)


def isosceles_alt1(rng: random.Random, seed: int, *, fmt="mcq", unit=False, **kw) -> Item:
    """`lat.isosceles` with three named wrong apex angles, some on each side of the key."""
    item = isosceles(rng, seed, fmt=fmt, unit=unit, **kw)
    p = item.params
    base, ext, mode = p["base"], p["ext"], p["mode"]
    if mode == "exterior":
        item = _exterior_names(item, base, ext)
        mistakes = [
            Mis("gave the exterior angle rather than the angle asked for", whole(ext)),
            Mis("stopped at the base angle of the triangle", whole(base)),
            Mis("halved the exterior angle", whole(Q(ext, 2))),
            Mis("doubled the base angle instead of subtracting twice the base angle "
                "from 180 degrees", whole(2 * base)),
            Mis("subtracted a right angle from the exterior angle", whole(ext - 90)),
        ]
    else:
        A, B, C = item.stem.split("∠")[1][:3]
        mistakes = [
            Mis("took the supplement of the base angle", whole(180 - base)),
            Mis(f"gave the measure of angle {A}{B}{C} rather than the apex angle",
                whole(base)),
            Mis("doubled the base angle instead of subtracting twice the base angle "
                "from 180 degrees", whole(2 * base)),
            Mis("halved the supplement of the base angle", whole(Q(180 - base, 2))),
            Mis("took the complement of the base angle", whole(90 - base)),
        ]
    return _reissue(item, "lat.isosceles_alt1", mistakes, rng, ISOSCELES_WEIGHTS,
                    deg if unit else plain, pick=_two_sided)


_EXTERIOR = re.compile(r"In the given figure, (\w)(\w) extends to point (\w)\. If the "
                       r"measure of ∠(\w)\1\2 is equal to the measure of ∠\4\2\1, "
                       r"what is the value of x \?$")


def _exterior_names(item: Item, base: int, ext: int) -> Item:
    """The parent's exterior frame says AC extends to D and the angles at A and C
    are equal, but its figure puts A at the top with x marked there and extends
    BC to D: read as printed, x is a base angle. This keeps the figure and
    renames the stem's sides and angles to match it (review, 2026-12-07)."""
    m = _EXTERIOR.match(item.stem)
    if m is None:
        raise ItemError("the exterior stem is not the parent's")
    A, C, D, B = m.groups()
    stem = (f"In the given figure, {B}{C} extends to point {D}. If the measure of "
            f"∠{A}{B}{C} is equal to the measure of ∠{A}{C}{B}, what is the value "
            f"of x ?")
    rationale = (f"∠{A}{C}{B} = 180 − {ext} = {base}°, and ∠{A}{B}{C} matches it, "
                 f"so x = 180 − 2({base}) = {180 - 2 * base}.")
    return replace(item, stem=stem, rationale=rationale)


# ------------------------------------------------------- perpendicular transversal

PERP_WEIGHTS = (0.3, 1, 2, 10)


def perp_transversal_alt1(rng: random.Random, seed: int, *, fmt="mcq", unit=False,
                          **kw) -> Item:
    """`lat.perp_transversal` with named wrong answers on both sides of b."""
    item = perp_transversal(rng, seed, fmt=fmt, unit=unit, **kw)
    given = item.params["given"]
    a = 180 - given
    b = 90 - a
    mistakes = [
        Mis("gave the angle the transversal makes with the parallel lines instead",
            whole(a)),
        Mis("halved the given measure", whole(Q(given, 2))),
        Mis("gave the angle between the two transversals where they meet",
            whole(180 - 2 * a)),
        Mis("took the supplement of the angle asked for", whole(180 - b)),
        Mis("gave the outside angle where the two transversals meet, which is the two "
            "angles marked a added together", whole(2 * a)),
        Mis("subtracted both angles marked a from the right angle", whole(90 - 2 * a)),
        Mis("subtracted both angles marked a from the given angle", whole(given - 2 * a)),
    ]
    item = _reissue(item, "lat.perp_transversal_alt1", mistakes, rng, PERP_WEIGHTS,
                    deg if unit else plain, pick=_two_sided)
    return _say_perpendicular(item)


_PARALLEL = re.compile(r"lines? (\S+) (?:and|is parallel to line) (\S+?)(?: are parallel)?\. ")


def _say_perpendicular(item: Item) -> Item:
    """The answer b = 90 - a rests on the third line being perpendicular to the
    parallels. The parent's figure marks it with a small square only, and its
    stem never says it (blind solve, 2026-12-07), so the stem now does, with the
    figure's own label for that line (the parent's third free letter)."""
    m = _PARALLEL.search(item.stem)
    if m is None or " What is the value" not in item.stem:
        raise ItemError("the parallel lines are not where the stem says")
    one, two = m.groups()
    el = [c for c in ("j", "k", "ℓ", "p", "r") if c not in (one, two)][2]
    stem = item.stem.replace(" What is the value",
                             f" Line {el} is perpendicular to lines {one} and {two}. "
                             f"What is the value", 1)
    return replace(item, stem=stem)
