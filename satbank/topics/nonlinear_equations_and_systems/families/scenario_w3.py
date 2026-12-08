"""Scenario-driven siblings, wave 3 (meeting 2026-12-07, task 3; spec/meeting-2026-12-07/scenarios/WAVE3.md).

  nleq.absolute_equation_easy1_alt1  |x − h| = k whose two solutions are the least and greatest of a group's
                              measurements; one end is asked for by name (easy, MCQ and grid-in, as the parent).
                              data_set cases with whole-number steps. Parent: nleq.absolute_equation_easy1
                              (its pool, plus the bare parent's "added the two solutions" and two mistakes that
                              land above or below the key, so every letter can be keyed: `_balanced`, the task 5
                              rule of the corrected siblings in families/traps_alt.py).
  nleq.isolate_factor_easy1_alt1  A = lw for a real rectangle, solved for one length (easy, MCQ). shape cases
                              (rectangle). Parent: nleq.isolate_factor_easy1 (official 1.6, 1.9); the pool and
                              order rule of the corrected sibling nleq.isolate_factor_alt1 (the parent's named
                              rearrangements in a shuffled order, and no option set whose key is the odd one out
                              by its look). The parent's frames plus two of this template's own. Boxes (V = lwh)
                              are left out: their key V/(lw) is the only option the pool can print with a
                              bracket, so the look rule refuses every box.

  nleq.square_equation_easy1_alt2  s² = A for a real square, solved for its side (easy, MCQ and grid-in, as
                              the parent). shape cases (rectangle) of objects that are never more than two and
                              a half times as long as wide (a room, a tent pad, a deck), so a square one is
                              believable; the side is drawn from the case's length range. Parent:
                              nleq.square_equation_easy1, served as its corrected sibling
                              square_equation_easy1_alt1, whose square pool this keeps, with one more named
                              mistake (the negative square root, which a length cannot be): that sibling keys A
                              to C only, since its two mistakes below a side length are both simple multiples
                              of it; with the negative root as a third, D is open and is not the hub. Formats
                              are drawn 3 to 1 so that, after the balance refuses some multiple-choice draws,
                              they serve about 2 to 1 as the parent does (review W3f).

Pattern: satbank/topics/linear_equations_in_two_variables/families/scenario.py. The case comes from
`pick(rng, structure, upto=WAVE)` with an rng-free `where`; every number is drawn from the case's own ranges with
the same rng, then the parent's rejections apply; params carry `case` and every number the audit needs; the audit
never reads the case.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis
from ....scenarios import draw, fill, units
from ....scenarios import pick as pick_case
from ..kit import MINUS, cap, num, q
from .easy import STORY_FRAMES, _and, _renamed
from .literal import isolate_factor
from .solve import _p
from .traps_alt import FACTOR_WRONGS, _odd_one_out, _offer

__all__ = ["absolute_equation_easy1_alt1", "isolate_factor_easy1_alt1", "square_equation_easy1_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ |x − h| = k, the two ends of a group

def _ends_ok(case) -> bool:
    """Whole-number measurements above zero with room for a spread (rng-free: case fields only)."""
    v = case.roles["value"]
    return q(v.step).denominator == 1 and q(v.lo) > 0 and len(v.grid()) >= 8


# {setup} the case's sentence; {measure} what x is; {many} the members; {word} the end asked for
ENDS_FRAMES = [
    ("{setup} If x is {measure}, then the least and greatest values of x among these {many} are the two "
     "solutions to the equation |x − {h}| = {k}. What is the {word} value of x?", ("least", "greatest")),
    ("{setup} Let x be {measure}. The equation |x − {h}| = {k} has two solutions: the lowest value of x "
     "among these {many} and the highest value. What is the {word} value of x?", ("lowest", "highest")),
    ("{setup} The two solutions to the equation |x − {h}| = {k} are the smallest and largest values of x, "
     "where x is {measure}. Of these two values, which is the {word}?", ("smaller", "greater")),
]


def absolute_equation_easy1_alt1(rng: random.Random, seed: int, *, case_id=None, h=None, k=None, n=None,
                                 ask=None, fmt=None) -> Item:
    """|x − h| = k gives the least and greatest of a group's measurements; one end is asked for by name."""
    case = pick_case(rng, "data_set", upto=WAVE,
                     where=lambda c: _ends_ok(c) and (case_id is None or c.id == case_id))
    role = case.roles["value"]
    if h is None or k is None:
        a, b = draw(rng, case, "value"), draw(rng, case, "value")
        lo_v, hi_v = min(a, b), max(a, b)
        if hi_v - lo_v < (q(role.hi) - q(role.lo)) / 4:
            raise ItemError("too narrow a spread for a whole group")
        h, k = (lo_v + hi_v) / 2, (hi_v - lo_v) / 2
    h, k = q(h), q(k)
    if h.denominator != 1 or k.denominator != 1:
        raise ItemError("the equation prints whole numbers")
    if k <= 0 or h - k <= 0:
        raise ItemError("both ends of the range have to be positive")
    n = q(n) if n is not None else draw(rng, case, "n")
    if n in (h, k, h - k, h + k):
        # "21 pumpkins" beside |x − 21| (review W3f, blind solve)
        raise ItemError("the group's size would print as one of the equation's numbers")
    ask = ask or rng.choice(["greatest", "least"])
    # 3 to 1 drawn: the multiple-choice draws the balance refuses bring it back to the parent's 2 to 1 served
    fmt = fmt or rng.choice(["mcq", "mcq", "mcq", "spr"])
    text, (low, high) = ENDS_FRAMES[rng.randrange(len(ENDS_FRAMES))]
    word, other_word = (high, low) if ask == "greatest" else (low, high)
    stem = text.format(setup=fill(case, "setup", {"n": n}), measure=case.text["measure"],
                       many=case.text["member_many"], h=num(h), k=num(k), word=word)
    lo, hi = h - k, h + k
    key, other = (hi, lo) if ask == "greatest" else (lo, hi)
    way = "adding it to" if ask == "greatest" else "subtracting it from"
    pool = {
        "other": Mis(f"gave the {other_word} value instead of the {word}", other),
        "k_itself": Mis("reported the number on the right of the equation", k),
        "shift_only": Mis("reported the number inside the bars", h),
        "range": Mis("found the distance between the two values instead of one of them", 2 * k),
        "sum_shift": Mis("added the two solutions instead of choosing one", lo + hi),
        "double_k": Mis(f"doubled {num(k)} before {way} {num(h)}",
                        (h + 2 * k if ask == "greatest" else h - 2 * k)
                        if ask == "greatest" or h - 2 * k > 0 else None),
        "half_k": Mis(f"took {num(k)} as the distance between the two values and moved only half of it "
                      f"from {num(h)}", (h + k / 2 if ask == "greatest" else h - k / 2)
                      if k % 2 == 0 else None),
    }
    P = {"kind": "nleq_absolute_easy1_alt1", "case": case.id, "a": _p(1), "b": _p(0), "h": _p(h), "k": _p(k),
         "n": _p(n), "ask": ask}
    rationale = (f"The quantity inside the bars is {num(k)} or {MINUS}{num(k)}, so x = {num(hi)} or "
                 f"x = {num(lo)}, and the {word} is {num(key)}.")
    # A (all three wrong answers above the key) is open only to a "least" question, so that letter is drawn
    # more often, as the corrected siblings do (traps_alt.py `weights`)
    return _offer("nleq.absolute_equation_easy1_alt1", "an absolute-value equation", "easy", seed, stem, key,
                  pool, rng, rationale, P, fmt, weights=(1.5, 1, 1, 1))


# ------------------------------------------------------------------ A = lw, V = lwh, solved for a length

def _each(case) -> str:
    """The case's object as one of several when the scene names several of them (review W3f, blind solve):
    "one poster" reads as if the other posters were not rectangles, and "the rug" after "cuts area rugs" has
    no antecedent, so both become "each poster", "each rug". "the vehicle deck" of one ferry stays as it is.
    Case fields only."""
    what = case.text["what"]
    if what.startswith("one "):
        return "each " + what[4:]
    if " one " in what:
        return what.replace(" one ", " each ", 1)
    if not what.startswith("the "):
        return what
    words = what[4:].split(" of ")[0].split(" for ")[0].split()
    scene = set(case.scene.replace(",", " ").split())
    many = lambda w: w + "s" in scene or w + "es" in scene
    head = words[-1]
    if many(head) or (head == "floor" and len(words) > 1 and many(words[-2].removesuffix("'s"))):
        return "each " + what[4:]
    return what


def _box_ok(case) -> bool:
    """A rectangle measured in a unit whose square units.py names (rng-free: case fields only)."""
    return (case.extra.get("shape") == "rectangle"
            and f"square {case.roles['length'].unit}" in units.UNITS)


def _formula(case) -> dict:
    """The case's object as a formula: the letters, what each one says, the sentence that sets the scene."""
    u = units.unit(case.roles["length"].unit)
    what = _each(case)
    actor = cap(case.actor)
    return dict(left="A", top=["l", "w"],
                scene=f"{actor} {case.scene}, and {what} is a rectangle.",
                subject=f"the area A, in square {u.many}, of {what}",
                says={"A": f"A is the area of {what}, in square {u.many}",
                      "l": f"l is its length, in {u.many}",
                      "w": f"w is its width, in {u.many}"})


# the parent's five frames (families/easy.py STORY_FRAMES) and two more in the same voice
FRAMES = STORY_FRAMES + [
    "{scene} The formula {{eq}} gives {s}, where {where}. Which of the following equations gives {t} in "
    "terms of {rest}?",
    "{scene} {S} is found using the equation {{eq}}, where {where}. Solving the equation for {t} gives which "
    "of the following?",
]


def isolate_factor_easy1_alt1(rng: random.Random, seed: int, *, case_id=None, target=None,
                              frame=None) -> Item:
    """A real rectangle's area, solved for one of its lengths. The parent's frames and mathematics
    (families/easy.py isolate_factor_easy1); the corrected sibling's pool order and look rule (traps_alt.py)."""
    case = pick_case(rng, "shape", upto=WAVE,
                     where=lambda c: _box_ok(c) and (case_id is None or c.id == case_id))
    f = _formula(case)
    letters = f["top"]
    target = target or rng.choice(letters)
    if target not in letters:
        raise ItemError(f"{target!r} is not a factor of this formula")
    frame = rng.randrange(len(FRAMES)) if frame is None else frame
    rest = [f["left"]] + [s for s in letters if s != target]
    others = [f["says"][s] for s in letters]
    story = FRAMES[frame].format(
        S=cap(f["subject"]), s=f["subject"], scene=f["scene"],
        where=_and(others), all=_and([f["says"][f["left"]]] + others),
        t=target, rest=_and(rest))
    wrongs = list(FACTOR_WRONGS)
    rng.shuffle(wrongs)
    item = isolate_factor(rng, seed, target=target, left=[(1, f["left"])], k=1, top=letters, bottom=[],
                          story=story, wrongs=wrongs, difficulty="easy")
    if _odd_one_out(item.choices, "ABCD".index(item.answer)):
        raise ItemError("the key would stand out by its look")
    item = _renamed(item, "nleq.isolate_factor_easy1_alt1", "nleq_isolate_factor_easy1_alt1")
    item.params = dict(item.params, case=case.id)
    return item


# ------------------------------------------------------------------ s² = A, the side of a real square

def _square_ok(case) -> bool:
    """A rectangle never more than 2.5 times as long as it is wide, so a square one of a side in its length
    range is believable, in a unit whose square units.py names (rng-free: case fields only)."""
    if case.extra.get("shape") != "rectangle" or f"square {case.roles['length'].unit}" not in units.UNITS:
        return False
    L, w = case.roles["length"], case.roles["width"]
    # and a typical one no more than 1.7 times as long as wide (a parking space is not a square, nor a gym
    # floor laid out round a basketball court: review W3f)
    return (q(L.hi) <= q(w.lo) * Q(5, 2) and q(L.lo) + q(L.hi) <= (q(w.lo) + q(w.hi)) * Q(17, 10)
            and len(L.grid()) >= 4)


# every frame asks for the side length itself, so the situation rules out the negative root (review W3f, blind
# solve: "Which value of s satisfies s² = 289?" made both 17 and −17 right)
SQUARE_FRAMES = [
    "{scene} The area of {what} is {area}. The equation s² = {A} gives the side length s, in {many}, of "
    "{what}. What is the side length, in {many}, of {what}?",
    "s² = {A}\n{scene} The given equation can be used to find the side length s, in {many}, of {what}, whose "
    "area is {area}. What is the side length, in {many}, of {what}?",
    "{scene} The area of {what} is {area}. If s is the length of one side, in {many}, then s² = {A}. What is "
    "the length, in {many}, of one side of {what}?",
    # two more (review W3f: exact repeats in 40 draws)
    "{scene} The equation s² = {A} gives the side length s, in {many}, of {what}, where {A} is the area, in "
    "square {many}. What is the side length, in {many}, of {what}?",
    "{Scene2} {What} is a square with an area of {area}, and its side length s, in {many}, satisfies the "
    "equation s² = {A}. What is the side length, in {many}, of {what}?",
]


def square_equation_easy1_alt2(rng: random.Random, seed: int, *, case_id=None, size=None, frame=None,
                               fmt=None) -> Item:
    """s² = A for a real square's side: the positive square root, the only one a length allows.
    The corrected sibling's square pool (traps_alt.py square_equation_easy1_alt1) and the negative root."""
    case = pick_case(rng, "shape", upto=WAVE,
                     where=lambda c: _square_ok(c) and (case_id is None or c.id == case_id))
    side = q(size) if size is not None else draw(rng, case, "length")
    if side < q(case.roles["width"].lo):
        raise ItemError("a square this size is not one of these objects")
    if side.denominator != 1 or side < 2:
        raise ItemError("a whole-number side, as the parent's")
    # 3 to 1 drawn, as absolute_equation_easy1_alt1: about 2 to 1 served after the balance's refusals
    fmt = fmt or rng.choice(["mcq", "mcq", "mcq", "spr"])
    unit = case.roles["length"].unit
    area = side * side
    A = num(area)
    what = _each(case)
    frame = rng.randrange(len(SQUARE_FRAMES)) if frame is None else frame
    stem = SQUARE_FRAMES[frame].format(scene=f"{cap(case.actor)} {case.scene}, and {what} is a square.",
                                       Scene2=f"{cap(case.actor)} {case.scene}.", What=cap(what),
                                       what=what, area=units.qty(area, f"square {unit}"), A=A,
                                       many=units.unit(unit).many)
    pool = {
        "constant": Mis("gave the area instead of the side length", area),
        "half_constant": Mis("halved the area instead of taking its square root", area / 2),
        "perimeter": Mis("divided the area by 4, as if it were the perimeter", area / 4),
        "four_sides": Mis("gave the perimeter of the square instead of one side", 4 * side),
        "quarter_root": Mis(f"divided {A} by 4, as for a perimeter, and then took the square root", side / 2),
        "root_quarter": Mis(f"took the square root of {A} and then divided it by 4, as for a perimeter",
                            side / 4),
        "negative_root": Mis("gave the negative square root, but a length cannot be negative", -side),
    }
    P = {"kind": "nleq_square_easy1_alt2", "case": case.id, "shape": "square", "a": _p(1), "h": _p(0),
         "k": _p(area), "spare": _p(0), "ask": "positive"}
    rationale = f"The side length is the positive number whose square is {A}, so s = {num(side)}."
    # three wrong answers above a side length are always on offer, below it only exactly three, and an option set
    # with two below is refused more often (a hub), so the low letters are drawn a little less
    return _offer("nleq.square_equation_easy1_alt2", "undoing a square", "easy", seed, stem, side, pool, rng,
                  rationale, P, fmt, weights=(0.85, 1, 1.2, 1.2))
