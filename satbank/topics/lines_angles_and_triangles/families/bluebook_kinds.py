"""New kinds of question that the Bluebook practice tests (4 to 11) ask and no
older template could make.

Each one is written from the printed item it was found in, then widened so a
free draw makes a fresh question of the same kind: other letters, other
measures, and where the printed item allowed it another arrangement of the
same fact. The named pools hold the wrong answers College Board printed, so
the encoding in `bluebook.py` can name them in printed order.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..figures import Fig, P, polar, triangle_pts
from ..kit import both_sides, pick, plain, whole
from .parallels import LINE_PAIRS, CUTTERS, _draw_angle, _lin, spot_value, transversal_figure
from .triangles import TRIOS, finish

__all__ = ["correspond", "vertical_pair", "transversal_algebra", "transversal_compare",
           "angle_possible", "parallel_cut_ratio", "parallel_right_angle",
           "parallel_sum_grid", "coordinate_similar", "congruent_sufficient",
           "scale_factor", "triangle_marked", "four_angles"]

MINUS = "−"
SPOTS = [(ln, v, h) for ln in ("upper", "lower") for v in ("above", "below")
         for h in ("left", "right")]


def _partner(rng, names):
    return rng.choice([t for t in TRIOS if not set(t) & set(names)])


# ======================================= the angle that corresponds to another

CORRESPOND_MODES = ("congruent", "right_direct", "right_other", "scaled")


def correspond(rng: random.Random, seed: int, *, mode=None, a=None, b=None, k=None,
               names=None, partner=None, ask=None, side=None, fmt="mcq", unit=True,
               wrongs=None) -> Item:
    """Congruent or similar triangles: an angle carries across to its partner.

    `congruent`: two angles of one triangle are given and an angle of the other
    is asked for. `right_direct`: similar right triangles, the asked angle
    matches the given one. `right_other`: similar right triangles shown in a
    figure, the asked angle matches the *other* acute angle. `scaled`: similar
    triangles with a side relation printed beside the angle.
    """
    mode = mode or rng.choice(CORRESPOND_MODES)
    names = tuple(names or rng.choice(TRIOS))
    partner = tuple(partner or _partner(rng, names))
    if set(names) & set(partner):
        raise ItemError("the two triangles share a letter")
    fig = None
    tier = "easy"

    if mode == "congruent":
        a = a or rng.randrange(20, 100)
        b = b or rng.randrange(15, 100)
        if a == b or a + b >= 170:
            raise ItemError("two equal or oversized angles")
        ask = rng.randrange(3) if ask is None else ask
        third = 180 - a - b
        vals = [a, b, third]
        key_v = vals[ask]
        other = b if ask == 0 else a
        pool = {
            "other_given": Mis(f"used the angle at a vertex that does not correspond "
                               f"to {partner[ask]}", whole(other)),
            "supp_key": Mis("took the supplement of the matching angle", whole(180 - key_v)),
            "supp_other": Mis("took the supplement of the other given angle",
                              whole(180 - other)),
            "third": Mis(f"found the third angle of triangle {''.join(names)}, which "
                         f"corresponds to {partner[2]}",
                         whole(third) if ask != 2 else None),
            "sum": Mis("added the two given angles", whole(a + b)),
        }
        order = ["other_given", "supp_key", "supp_other", "third", "sum"]
        A, B, C = names
        J, K, L = partner
        stem = (f"Triangles {A}{B}{C} and {J}{K}{L} are congruent, where {A}, {B}, and "
                f"{C} correspond to {J}, {K}, and {L}, respectively. The measure of "
                f"angle {A} is {a}° and the measure of angle {B} is {b}°. What is the "
                f"measure of angle {partner[ask]}?")
        rationale = (f"Corresponding angles of congruent triangles are equal, so angle "
                     f"{partner[ask]} matches angle {names[ask]}"
                     + (f", which is 180 − {a} − {b} = {third}°." if ask == 2
                        else f": {key_v}°."))
        skill = "congruent triangles"
    elif mode in ("right_direct", "right_other"):
        a = a or rng.randrange(15, 76)
        if a == 45 or not 0 < a < 90:
            raise ItemError("an acute angle that is not 45 degrees")
        if mode == "right_direct":
            ask = rng.randrange(2) if ask is None else ask
            key_v = a
            pool = {
                "complement": Mis(f"took the complement, as if angle {partner[ask]} were "
                                  "the other acute angle", whole(90 - a)),
                "supplement": Mis("took the supplement of the given angle", whole(180 - a)),
                "plus90": Mis("added the right angle to the given angle", whole(90 + a)),
                "right": Mis("gave the right angle", whole(90)),
            }
            order = ["complement", "supplement", "plus90", "right"]
            L1, M1, _ = names
            P1, Q1, _ = partner
            stem = (f"Right triangles {''.join(names)} and {''.join(partner)} are "
                    f"similar, where {L1} and {M1} correspond to {P1} and {Q1}, "
                    f"respectively. Angle {names[ask]} has a measure of {a}°. What "
                    f"is the measure of angle {partner[ask]}?")
            rationale = (f"Corresponding angles of similar triangles are equal, so angle "
                         f"{partner[ask]} matches angle {names[ask]}: {a}°.")
        else:
            key_v = 90 - a
            pool = {
                "same": Mis(f"gave the given angle, which corresponds to "
                            f"{partner[1]}, not {partner[0]}", whole(a)),
                "hundred": Mis(f"borrowed a ten to subtract {a} from 90 but left the "
                               "tens digit at 9", whole(100 - a) if a % 10 else None),
                "supplement": Mis("subtracted the given angle from 180 instead of "
                                  "using the right angle", whole(180 - a)),
                "plus90": Mis("added the right angle to the given angle", whole(90 + a)),
                "right": Mis("gave the right angle", whole(90)),
            }
            order = ["same", "hundred", "supplement", "plus90", "right"]
            p_pt, r_pt, q_pt = triangle_pts(90 - a, 90, 1.0)
            s_pt, u_pt, t_pt = triangle_pts(90 - a, 90, 0.6)
            shift = 1.55
            s_pt, u_pt, t_pt = (P(s_pt[0] + shift, s_pt[1]), P(u_pt[0] + shift, u_pt[1]),
                                P(t_pt[0] + shift, t_pt[1]))
            f = Fig()
            f.path(p_pt, r_pt, q_pt, p_pt).right(r_pt, p_pt, q_pt)
            f.path(s_pt, u_pt, t_pt, s_pt).right(u_pt, s_pt, t_pt)
            f.name(p_pt, names[0], 215).name(r_pt, names[2], 325).name(q_pt, names[1], 45)
            f.name(s_pt, partner[0], 215).name(u_pt, partner[2], 325)
            f.name(t_pt, partner[1], 45)
            fig = f.render()
            stem = (f"Right triangles {''.join(names)} and {''.join(partner)} are "
                    f"similar, where {names[0]} corresponds to {partner[0]}. If the "
                    f"measure of angle {names[1]} is {a}°, what is the measure of "
                    f"angle {partner[0]}?")
            rationale = (f"The right angles at {names[2]} and {partner[2]} correspond, "
                         f"so {partner[0]} matches {names[0]}, the other acute angle of "
                         f"triangle {''.join(names)}: 90 − {a} = {key_v}°.")
        skill = "similar right triangles"
    else:
        a = a or rng.randrange(20, 121)
        k = k or rng.randrange(2, 9)
        ask = rng.randrange(3) if ask is None else ask
        side = rng.randrange(3) if side is None else side
        key_v = a
        pool = {
            "divide": Mis("divided the angle by the scale factor, as if a similarity "
                          "shrank the angles too", whole(Q(a, k))),
            "times": Mis("multiplied the angle by the scale factor", whole(a * k)),
            "add": Mis("added the scale factor to the angle", whole(a + k)),
            "sub": Mis("subtracted the scale factor from the angle", whole(a - k)),
            "scale": Mis("gave the scale factor itself", whole(k)),
        }
        order = ["divide", "times", "scale", "add", "sub"]
        pairs = [(0, 1), (1, 2), (0, 2)]
        i, j = pairs[side]
        small = names[i] + names[j]
        big = partner[i] + partner[j]
        stem = (f"Triangle {''.join(names)} is similar to triangle {''.join(partner)} "
                f"such that {names[0]}, {names[1]}, and {names[2]} correspond to "
                f"{partner[0]}, {partner[1]}, and {partner[2]}, respectively. The "
                f"measure of ∠{names[ask]} is {a}° and {k}{small} = {big}. What is "
                f"the measure of ∠{partner[ask]}?")
        rationale = (f"Similar triangles have equal corresponding angles; the factor "
                     f"{k} changes the sides only, so ∠{partner[ask]} = {a}°.")
        skill = "angles under a similarity"
        tier = "medium"

    key = E(key_v)
    mistakes = pick(pool, order, wrongs)
    params = {"kind": "lat_correspond", "mode": mode, "a": a, "b": b, "ask": ask}
    return finish("lat.correspond", skill, tier, seed, stem, key, mistakes, rng,
                  rationale, unit=unit, figure=fig, params=params, fmt=fmt)


# ======================================================= two crossing lines

def vertical_pair(rng: random.Random, seed: int, *, g=None, relation=None,
                  fmt="mcq", unit=True, wrongs=None) -> Item:
    """Two lines cross; angle 1 is given and angle 2 is vertical to it or beside it."""
    g = g or rng.randrange(20, 161)
    relation = relation or rng.choice(["vertical", "linear"])
    if g == 90:
        raise ItemError("a right angle makes all four angles equal")
    key_v = g if relation == "vertical" else 180 - g
    pool = {
        "supplement": Mis("used the supplement, but vertical angles are equal"
                          if relation == "vertical" else
                          "treated a linear pair as vertical angles, which are equal",
                          whole(180 - key_v)),
        "double": Mis("doubled the given angle", whole(2 * g)),
        "full": Mis("subtracted the given angle from 360 degrees", whole(360 - g)),
        "half": Mis("halved the given angle", whole(Q(g, 2))),
        "complement": Mis("subtracted the given angle from 90 degrees",
                          whole(90 - g) if g < 90 else None),
    }
    order = ["supplement", "double", "full", "half", "complement"]
    o = P(0, 0)
    h = g / 2.0
    ends = [polar(o, d, 1.0) for d in (h, 180 + h, -h, 180 - h)]
    fig = Fig().seg(ends[0], ends[1]).seg(ends[2], ends[3])
    fig.angle(o, ends[3], ends[1], "1", italic=False)
    if relation == "vertical":
        fig.angle(o, ends[2], ends[0], "2", italic=False)
        tie = "Angle 1 and angle 2 are vertical angles."
        why = "Vertical angles are equal"
    else:
        fig.angle(o, ends[0], ends[3], "2", italic=False)
        tie = "Angle 1 and angle 2 form a linear pair."
        why = "A linear pair makes a straight angle"
    stem = (f"In the figure, two lines intersect at a point. {tie} The measure of "
            f"angle 1 is {g}°. What is the measure of angle 2?")
    rationale = (f"{why}, so angle 2 measures "
                 + (f"{g}°." if relation == "vertical" else f"180 − {g} = {key_v}°."))
    params = {"kind": "lat_vertical_pair", "g": g, "relation": relation}
    return finish("lat.vertical_pair", "vertical angles and linear pairs", "easy", seed,
                  stem, E(key_v), pick(pool, order, wrongs), rng, rationale, unit=unit,
                  figure=fig.render(), params=params, fmt=fmt)


# ================================= two expressions for one angle at a crossing

def transversal_algebra(rng: random.Random, seed: int, *, k=None, x=None, a1=None,
                        a2=None, pair=None, z_spot=None, labels=None, cutter=None,
                        fmt="mcq", unit=False, wrongs=None, sibling=None) -> Item:
    """x and y are vertical angles given as expressions in k; z is at the other line.

    `sibling` names the corrected sibling (meeting 2026-12-07, task 5): the same
    item with its wrong answers drawn from both sides of the key. The parent's
    were mostly below it, so the key was choice D in four draws of five.
    """
    k = k or rng.randrange(5, 31)
    x = x or rng.randrange(20, 161)
    a1 = a1 or rng.randrange(2, 10)
    a2 = a2 or rng.choice([c for c in range(2, 10) if c != a1])
    if a1 == a2 or x == 90:
        raise ItemError("equal coefficients, or a right angle")
    b1, b2 = x - a1 * k, x - a2 * k
    if 0 in (b1, b2) or max(abs(b1), abs(b2)) > 250:
        raise ItemError("a constant term that is zero or unreasonably large")
    pair = pair or rng.choice(["ar_bl", "al_br"])
    xs, ys = ((("upper", "above", "right"), ("upper", "below", "left")) if pair == "ar_bl"
              else (("upper", "above", "left"), ("upper", "below", "right")))
    theta = float(x) if (xs[1], xs[2]) in {("above", "right"), ("below", "left")} \
        else 180.0 - x
    z_spot = tuple(z_spot or rng.choice([s for s in SPOTS if s[0] == "lower"]))
    z = int(round(spot_value(z_spot, theta)))
    same = z == x
    labels = tuple(labels or rng.choice([p for p in LINE_PAIRS if "k" not in p]))
    cutter = cutter or rng.choice([c for c in CUTTERS if c not in labels and c != "k"])

    k2 = Q(180 - b1 - b2, a1 + a2)
    alt = None
    if k2.denominator == 1:
        x2 = a1 * k2 + b1
        if 0 < x2 < 180:
            alt = x2 if same else 180 - x2
    pool = {
        "k_value": Mis("found k and stopped; k is not an angle measure", whole(k)),
        "x_value": Mis("gave the value of x and y rather than z",
                       None if same else whole(x)),
        "supplement": Mis("took the supplement of x, but z and x are equal",
                          whole(180 - z) if same else None),
        "sum_setup": Mis("set the vertical angles x and y supplementary instead of "
                         "equal", whole(alt) if alt is not None and alt != z else None),
        "complement": Mis("subtracted x from 90 degrees instead of 180",
                          whole(90 - x) if not same and x < 90 else None),
    }
    order = ["k_value", "x_value", "supplement", "sum_setup", "complement"]
    if sibling and wrongs is None:
        def angle(v):
            w = whole(v)
            return w if w is not None and float(w) < 180 else None
        extra = [
            Mis("added 90 degrees to x instead of subtracting it from 180",
                None if same else angle(x + 90)),
            Mis("took k as the measure of x and then subtracted it from 180",
                None if same else angle(180 - k)),
            Mis("subtracted x from 90 degrees, as if z and x were complementary",
                angle(90 - x) if same else None),
            Mis(f"evaluated x with the sign of its constant term flipped, "
                f"{a1}({k}) {'+' if b1 < 0 else MINUS} {abs(b1)} instead of "
                f"{a1}({k}) {MINUS if b1 < 0 else '+'} {abs(b1)}",
                angle(x - 2 * b1 if same else 180 - (x - 2 * b1))),
        ]
        mistakes = both_sides(E(z), [pool[n] for n in order] + extra, rng,
                              TRANSVERSAL_ALGEBRA_PLACES)
    else:
        mistakes = pick(pool, order, wrongs)
    if len({m.value for m in mistakes} - {E(z)}) < 3 and wrongs is None:
        raise ItemError("fewer than three named wrong answers")
    theta_draw, faked = _draw_angle(theta)
    marks = [(xs, "x°", True), (ys, "y°", True), (z_spot, "z°", True)]
    fig = transversal_figure(theta_draw, marks, labels, cutter, note=faked)
    stem = (f"In the figure, lines {labels[0]} and {labels[1]} are parallel. If x = "
            f"{_lin(a1, b1, 'k')} and y = {_lin(a2, b2, 'k')}, what is the value of z?")
    rationale = (f"x and y are vertical angles, so {_lin(a1, b1, 'k')} = "
                 f"{_lin(a2, b2, 'k')}, which gives k = {k} and x = {x}. The angle z is "
                 + ("equal to x, so z = " + str(z) if same else
                    f"supplementary to x, so z = 180 − {x} = {z}") + ".")
    name = sibling or "lat.transversal_algebra"
    params = {"kind": "lat_" + name.split(".")[1], "a1": a1, "b1": b1, "a2": a2,
              "b2": b2, "x_spot": list(xs), "z_spot": list(z_spot)}
    return finish(name, "parallel lines and vertical angles in "
                  "algebra", "medium", seed, stem, E(z), mistakes, rng, rationale,
                  unit=unit, figure=fig, params=params, fmt=fmt)


# key at A, B, C, D for the corrected sibling
TRANSVERSAL_ALGEBRA_PLACES = (8, 1, 1, 2)


# ======================================= comparing a marked angle with a number

def transversal_compare(rng: random.Random, seed: int, *, given=None, given_spot=None,
                        ask_spot=None, labels=None, cutter=None, unknown="x") -> Item:
    """Which statement about x is true: less than, greater than, equal to the given?"""
    given_spot = tuple(given_spot or rng.choice(SPOTS))
    ask_spot = tuple(ask_spot or rng.choice([s for s in SPOTS if s != given_spot]))
    given = given or rng.randrange(20, 161)
    if given == 90 or given_spot == ask_spot:
        raise ItemError("a right angle, or the same spot twice")
    theta = float(given) if (given_spot[1], given_spot[2]) in \
        {("above", "right"), ("below", "left")} else 180.0 - given
    ans = int(round(spot_value(ask_spot, theta)))
    labels = tuple(labels or rng.choice(LINE_PAIRS))
    cutter = cutter or rng.choice([c for c in CUTTERS if c not in labels])
    u = unknown
    if u in labels or u == cutter:
        raise ItemError("the unknown's letter names a line")
    texts = {"less": f"The value of {u} is less than {given}.",
             "greater": f"The value of {u} is greater than {given}.",
             "equal": f"The value of {u} is equal to {given}.",
             "unknown": f"The value of {u} cannot be determined."}
    if ans == given:
        truth = "equal"
        wrong_way = "less" if given > 90 else "greater"
        reasons = {wrong_way: "treated the two marked angles as supplementary when "
                              "they are equal",
                   ("greater" if wrong_way == "less" else "less"):
                       "judged the two angles by eye instead of using the parallel "
                       "lines, which make them equal"}
    else:
        truth = "less" if ans < given else "greater"
        reasons = {"equal": "treated the two marked angles as equal when they are "
                            "supplementary",
                   ("greater" if truth == "less" else "less"):
                       f"reversed the comparison: {u} is 180 − {given} = {ans}"}
    reasons["unknown"] = ("decided the value cannot be found because the figure is not "
                          f"drawn to scale, but the parallel lines fix {u}")
    wrong = [Mis(reasons[n], texts[n]) for n in ("less", "greater", "equal")
             if n != truth]
    theta_draw, _ = _draw_angle(theta)
    marks = [(given_spot, f"{given}°", False), (ask_spot, f"{u}°", True)]
    fig = transversal_figure(theta_draw, marks, labels, cutter, note=True)
    stem = (f"In the figure, line {labels[0]} is parallel to line {labels[1]}, and line "
            f"{cutter} intersects both lines. Which of the following statements is "
            f"true?")
    rationale = (f"The two marked angles are {'equal' if ans == given else 'supplementary'}"
                 f", so {u} = {ans}, and the true statement is: {texts[truth]}")
    # the three comparisons in a random order, and "cannot be determined" last,
    # where the SAT prints it (t5.m1.8)
    trio = [(texts[truth], "")] + [(m.value, m.reason) for m in wrong]
    rng.shuffle(trio)
    trio.append((texts["unknown"], reasons["unknown"]))
    choices = [v for v, _ in trio]
    reasons_out = [r for _, r in trio]
    letter = "ABCD"[next(i for i, (_, r) in enumerate(trio) if r == "")]
    params = {"kind": "lat_transversal_compare", "given": given,
              "given_spot": list(given_spot), "ask_spot": list(ask_spot), "u": u}
    return Item("lat.transversal_compare", "parallel lines cut by a transversal", "easy",
                seed, stem, "mcq", E(ans), letter, rationale, choices, reasons_out,
                list(choices), figure=fig, params=params)


# ================================ which measure could a second angle have?

def angle_possible(rng: random.Random, seed: int, *, a=None, d=None, e=None,
                   names=None, style=None, wrongs=None) -> Item:
    """One angle of a triangle is known; only one option leaves room for a third."""
    a = a or rng.randrange(25, 151)
    limit = 180 - a
    d = d or rng.randrange(1, min(30, limit))
    e = e or rng.randrange(1, 11)
    key_v = limit - d
    if key_v <= 0:
        raise ItemError("no positive measure fits under the limit")
    names = tuple(names or rng.choice(TRIOS))
    style = style or rng.choice(["symbol", "word"])
    pool = {
        "at_limit": Mis(f"left nothing for the third angle: {limit}° and {a}° already "
                        "make 180°", whole(limit)),
        "just_over": Mis(f"chose a measure past 180° − {a}° = {limit}°, which leaves "
                         "the third angle negative", whole(limit + e)),
        "double": Mis("doubled the given angle", whole(2 * a) if 2 * a > limit else None),
        "straight": Mis(f"gave angle {names[1]} the whole 180° of the triangle, "
                        f"forgetting that angle {names[0]} already uses {a}° of it",
                        whole(180)
                        if limit + e < 180 else None),
    }
    order = ["just_over", "double", "straight", "at_limit"]
    tri = "△" if style == "symbol" else "triangle "
    ang = "∠" if style == "symbol" else "angle "
    A, B, _ = names
    stem = (f"In {tri}{''.join(names)}, the measure of {ang}{A} is {a}°. Which of the "
            f"following could be the measure, in degrees, of {ang}{B}?")
    rationale = (f"The angles at {A} and {B} together must be less than 180°, so "
                 f"{ang}{B} is less than 180 − {a} = {limit}. Only {key_v} is.")
    params = {"kind": "lat_angle_possible", "a": a, "d": d}
    return finish("lat.angle_possible", "the angle sum of a triangle", "medium", seed,
                  stem, E(key_v), pick(pool, order, wrongs), rng, rationale,
                  params=params, fmt="mcq")


# ===================================== a segment parallel to one side, by a ratio

def parallel_cut_ratio(rng: random.Random, seed: int, *, bc=None, n=None, orient=None,
                       names=None, fmt="spr", wrongs=None) -> Item:
    """DE is parallel to BC and E splits AC in a stated ratio; DE is that share of BC."""
    n = n or rng.randrange(2, 6)
    bc = bc or (n + 1) * rng.randrange(4, 61)
    orient = orient or rng.choice(["ce", "ae"])
    A, B, C, D, Ee = tuple(names or rng.choice([("A", "B", "C", "D", "E"),
                                                ("P", "Q", "R", "S", "T"),
                                                ("J", "K", "L", "M", "N")]))
    share = Q(1, n + 1) if orient == "ce" else Q(n, n + 1)
    key = E(bc * share)
    other = Q(n, n + 1) if orient == "ce" else Q(1, n + 1)
    pool = {
        "used_n": Mis(f"divided by {n}, the ratio of the two pieces, rather than "
                      f"by {n + 1}, the whole side in pieces",
                      E(Q(bc, n)) if orient == "ce" else None),
        "other_piece": Mis(f"used the share of {A}{C} that {C}{Ee} takes rather than "
                           f"{A}{Ee}", E(bc * other)),
        "times_n": Mis(f"multiplied {B}{C} by {n}", E(bc * n)),
    }
    order = ["other_piece", "used_n", "times_n"]
    rel = f"{C}{Ee} = {n}{A}{Ee}" if orient == "ce" else f"{A}{Ee} = {n}{C}{Ee}"
    stem = (f"In right triangle {A}{B}{C}, angle {C} is the right angle and {B}{C} = "
            f"{bc}. Point {D} on side {A}{B} is connected by a line segment with point "
            f"{Ee} on side {A}{C} such that line segment {D}{Ee} is parallel to side "
            f"{B}{C} and {rel}. What is the length of line segment {D}{Ee}?")
    rationale = (f"{D}{Ee} parallel to {B}{C} makes triangle {A}{D}{Ee} similar to "
                 f"triangle {A}{B}{C}, and {A}{Ee} is {share} of {A}{C}, so {D}{Ee} = "
                 f"{share}({bc}) = {plain(bc * share)}.")
    params = {"kind": "lat_parallel_cut_ratio", "bc": bc, "n": n, "orient": orient}
    return finish("lat.parallel_cut_ratio", "a line parallel to one side of a triangle",
                  "hard", seed, stem, key, pick(pool, order, wrongs), rng, rationale,
                  params=params, fmt=fmt)


# ========================= a parallel inside a right triangle, an outside angle

def parallel_right_angle(rng: random.Random, seed: int, *, given=None, g=None,
                         names=None, fmt="spr", wrongs=None) -> Item:
    """PQ is parallel to leg XY of right triangle XYZ; angle XPQ is asked for."""
    given = given or rng.choice(["Z", "X"])
    g = g or rng.randrange(15, 76)
    X, Y, Z, Pp, Qq = tuple(names or rng.choice([("X", "Y", "Z", "P", "Q"),
                                                 ("A", "B", "C", "D", "E"),
                                                 ("R", "S", "T", "U", "V"),
                                                 ("J", "K", "L", "M", "N")]))
    if given == "Z":
        key_v = 90 + g
        pool = {
            "inner": Mis(f"gave ∠{Z}{Pp}{Qq}, the angle inside the small triangle, "
                         "rather than its supplement", whole(90 - g)),
            "given": Mis("gave the given angle", whole(g)),
            "supp_given": Mis("subtracted the given angle from 180", whole(180 - g)),
        }
        fact = f"the measure of angle {X}{Z}{Y} is {g}°"
        rationale = (f"{Pp}{Qq} is parallel to {X}{Y}, so it is perpendicular to "
                     f"{Y}{Z} and ∠{Z}{Pp}{Qq} = 90 − {g} = {90 - g}°. Angle "
                     f"{X}{Pp}{Qq} is its supplement: 180 − {90 - g} = {key_v}.")
    else:
        key_v = 180 - g
        pool = {
            "inner": Mis(f"gave ∠{Z}{Pp}{Qq}, which equals the given angle, rather "
                         "than its supplement", whole(g)),
            "complement": Mis("subtracted the given angle from 90", whole(90 - g)),
            "plus90": Mis("added the right angle to the given angle", whole(90 + g)),
        }
        fact = f"the measure of angle {Y}{X}{Z} is {g}°"
        rationale = (f"{Pp}{Qq} is parallel to {X}{Y}, so ∠{X}{Pp}{Qq} and "
                     f"∠{Y}{X}{Pp} are same-side interior angles: 180 − {g} = {key_v}.")
    stem = (f"In triangle {X}{Y}{Z}, angle {Y} is a right angle, point {Pp} lies on "
            f"{X}{Z}, and point {Qq} lies on {Y}{Z} such that {Pp}{Qq} is parallel to "
            f"{X}{Y}. If {fact}, what is the measure, in degrees, of angle "
            f"{X}{Pp}{Qq}?")
    params = {"kind": "lat_parallel_right_angle", "given": given, "g": g}
    return finish("lat.parallel_right_angle", "a parallel inside a right triangle",
                  "hard", seed, stem, E(key_v), pick(pool, list(pool), wrongs),
                  rng, rationale, params=params, fmt=fmt)


# ========================= the sum of four of the eight angles, as a grid-in

def parallel_sum_grid(rng: random.Random, seed: int, *, m=None, c=None, given=None,
                      many=None, var="x", fmt="spr", wrongs=None) -> Item:
    """One angle is (mx - c); a stated mix of four angles sums to (coef x + w)."""
    m = m or rng.randrange(3, 13)
    c = c or rng.randrange(40, 601)
    given = given or rng.choice(["acute", "obtuse"])
    many = many or rng.choice([3, 4])
    other = "obtuse" if given == "acute" else "acute"
    same = 4 - many
    coef = (same - many) * m
    w = -same * c + many * (180 + c)
    pool = {
        "no_straight": Mis("wrote each of the other angles as the negative of the "
                           "given one, dropping the 180", E(-same * c + many * c)),
        "one_straight": Mis("used 180 once instead of once for each of the other angles",
                            E(-same * c + many * c + 180)),
        "sign_c": Mis(f"subtracted {c:,} instead of adding it in each supplement",
                      E(-same * c + many * (180 - c))),
    }
    mix = (f"all four of the {other} angles" if many == 4 else
           f"one of the {given} angles and three of the {other} angles")
    stem = (f"A line intersects two parallel lines, forming four acute angles and four "
            f"obtuse angles. The measure of one of the {given} angles is "
            f"({_lin(m, -c, var)})°. The sum of the measures of {mix} is "
            f"({_lin(coef, 0, var)} + w)°. What is the value of w?")
    rationale = (f"Each {other} angle is 180 − ({_lin(m, -c, var)}) = "
                 f"{_lin(-m, 180 + c, var)}, so the sum is "
                 f"{_lin(coef, w, var)} and w = {w}.")
    params = {"kind": "lat_parallel_sum_grid", "m": m, "c": c, "many": many}
    return finish("lat.parallel_sum_grid", "the eight angles at two parallel lines",
                  "hard", seed, stem, E(w), pick(pool, ["no_straight", "one_straight",
                                                        "sign_c"], wrongs),
                  rng, rationale, params=params, fmt=fmt)


# ======================== two right triangles in the plane, lengthened legs

def coordinate_similar(rng: random.Random, seed: int, *, p=None, q=None, a=None,
                       given=None, names=None, partner=None, wrongs=None) -> Item:
    """PQR is an isosceles right triangle; LMN shares P and adds k to both legs."""
    p = p if p is not None else rng.randrange(1, 10)
    q = q if q is not None else rng.randrange(1, 10)
    a = a or rng.randrange(1, 10)
    given = given or rng.choice(["Q", "R"])
    Pn, Qn, Rn = tuple(names or ("P", "Q", "R"))
    L, M, N = tuple(partner or ("L", "M", "N"))
    g_name, ask = (Qn, N) if given == "Q" else (Rn, M)
    key = f"(90 {MINUS} t)°"
    pool = {
        "minus_k": Mis("treated lengthening the legs by k as shrinking the given angle "
                       "by k", f"(90 {MINUS} (t {MINUS} k))°"),
        "plus_k": Mis("treated lengthening the legs by k as opening the given angle by k",
                      f"(90 {MINUS} (t + k))°"),
        "right_plus": Mis("added k to the right angle", "(90 + k)°"),
        "supp": Mis("took the supplement of t instead of its complement",
                    f"(180 {MINUS} t)°"),
        "t_plus_k": Mis("added k to the given angle", "(t + k)°"),
    }
    order = ["minus_k", "plus_k", "right_plus", "supp", "t_plus_k"]
    stem = (f"Triangles {Pn}{Qn}{Rn} and {L}{M}{N} are graphed in the xy-plane. "
            f"Triangle {Pn}{Qn}{Rn} has vertices {Pn}, {Qn}, and {Rn} at ({p}, {q}), "
            f"({p}, {q + a}), and ({p + a}, {q}), respectively. Triangle {L}{M}{N} has "
            f"vertices {L}, {M}, and {N} at ({p}, {q}), ({p}, {q + a} + k), and "
            f"({p + a} + k, {q}), respectively, where k is a positive constant. If the "
            f"measure of ∠{g_name} is t°, what is the measure of ∠{ask}?")
    rationale = (f"Both triangles have a right angle at ({p}, {q}) and two equal legs, "
                 f"so they are similar with {Qn} matching {M} and {Rn} matching {N}. "
                 f"∠{ask} matches the other acute angle of {Pn}{Qn}{Rn}, which is "
                 f"90 − t.")
    choices, reasons, letter = assemble_text(key, pick(pool, order, wrongs), rng)
    params = {"kind": "lat_coordinate_similar", "p": p, "q": q, "a": a, "given": given}
    return Item("lat.coordinate_similar", "similar triangles in the coordinate plane",
                "hard", seed, stem, "mcq", E(45), letter, rationale, choices, reasons,
                list(choices), params=params)


# ============================ what would settle congruence after two angles?

def congruent_sufficient(rng: random.Random, seed: int, *, a=None, b=None,
                         given=None, side=None, one_side=None, names=None,
                         partner=None, wrongs=None) -> Item:
    """Two pairs of equal angles make similar triangles; one pair of sides settles it."""
    names = tuple(names or rng.choice(TRIOS))
    partner = tuple(partner or _partner(rng, names))
    a = a or rng.randrange(15, 100)
    b = b or rng.randrange(15, 100)
    if a == b or a + b >= 170:
        raise ItemError("equal or oversized angles")
    i, j = tuple(given or sorted(rng.sample(range(3), 2)))
    third = 3 - i - j
    side = rng.randrange(3) if side is None else side

    def opp(trio, v):
        return "".join(trio[t] for t in range(3) if t != v)

    key = f"The lengths of sides {opp(names, side)} and {opp(partner, side)}"
    one = one_side or opp(names, rng.choice([s for s in range(3) if s != side]))
    pool = {
        "third_angle": Mis("thought the third angle would settle it, but it follows "
                           "from the other two, and equal angles alone make the "
                           "triangles similar, not congruent",
                           f"The measure of angle {names[third]}"),
        "one_side": Mis("took one side of one triangle as enough, but it says nothing "
                        "about the size of the other triangle",
                        f"The length of side {one}"),
        "none": Mis("took two pairs of equal angles as proof of congruence, but they "
                    "only make the triangles similar",
                    "No additional information is necessary."),
        "both_third": Mis(f"thought the third angles would settle it, but both are "
                          f"already fixed at {180 - a - b}°, so they add nothing",
                          f"The measures of angles {names[third]} "
                          f"and {partner[third]}"),
    }
    order = ["third_angle", "one_side", "none", "both_third"]
    stem = (f"In triangles {''.join(names)} and {''.join(partner)}, angles {names[i]} and "
            f"{partner[i]} each have measure {a}° and angles {names[j]} and {partner[j]} "
            f"each have measure {b}°. Which additional piece of information is "
            f"sufficient to determine whether triangle {''.join(names)} is congruent to "
            f"triangle {''.join(partner)}?")
    rationale = ("The two pairs of equal angles make the triangles similar. A pair of "
                 "corresponding sides then fixes the scale: the triangles are congruent "
                 "exactly when those two sides are equal.")
    choices, reasons, letter = assemble_text(key, pick(pool, order, wrongs), rng)
    params = {"kind": "lat_congruent_sufficient", "names": list(names),
              "partner": list(partner), "side": side}
    return Item("lat.congruent_sufficient", "congruence criteria", "medium", seed, stem,
                "mcq", E(side + 1), letter, rationale, choices, reasons, list(choices),
                params=params)


# =========================================== a scale factor that enlarges

def scale_factor(rng: random.Random, seed: int, *, p=None, q=None, names=None,
                 direction=None, shape=None, length=None, wrongs=None) -> Item:
    """Which value of k makes every side longer (or shorter)? Only one does.

    `length` prints the side of the first triangle, which changes nothing about
    the answer and is how a free draw varies; the printed item passes
    `length=False` to leave it out.
    """
    if length is None:
        length = rng.randrange(3, 31)
    q = q or rng.randrange(2, 41)
    p = p or q + rng.randrange(1, 6)
    if math.gcd(p, q) != 1 or p <= q:
        raise ItemError("the fraction must be in lowest terms and greater than 1")
    direction = direction or rng.choice(["greater", "less"])
    shape = shape or rng.choice(["equilateral triangle", "isosceles right triangle",
                                 "equilateral triangle"])
    S, T = tuple(names or rng.choice([("S", "T"), ("A", "B"), ("P", "Q"), ("M", "N")]))
    up, down = Q(p, q), Q(q, p)
    if direction == "greater":
        key_v = up
        pool = {
            "one": Mis("treated a scale factor of 1 as a change in size, but it leaves "
                       "every side the same length", Q(1)),
            "recip": Mis("chose the reciprocal, which is less than 1 and shrinks the "
                         "sides", down),
            "zero": Mis("picked a scale factor of 0, which shrinks the triangle to a "
                        "point instead of making each side longer", Q(0)),
        }
    else:
        key_v = down
        pool = {
            "one": Mis("treated a scale factor of 1 as a change in size, but it leaves "
                       "every side the same length", Q(1)),
            "recip": Mis("chose the reciprocal, which is greater than 1 and enlarges "
                         "the sides", up),
            "zero": Mis("took a scale factor of 0 as the smallest shrink, but it "
                        "collapses the triangle to a point, so no triangle is made",
                        Q(0)),
        }

    def show(v):
        return f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)
    mistakes = pick(pool, ["one", "recip", "zero"], wrongs)
    opts = sorted([(key_v, "")] + [(m.value, m.reason) for m in mistakes],
                  key=lambda t: t[0])
    choices = [show(v) for v, _ in opts]
    reasons = [r for _, r in opts]
    letter = "ABCD"[next(i for i, (_, r) in enumerate(opts) if r == "")]
    parts = "sides" if shape.startswith("equilateral") else "legs"
    first = (f"{shape[0].upper()}{shape[1:]} {S} has {parts} of length {length} "
             f"centimeters. Each side of triangle {S}" if length else
             f"Each side of {shape} {S}")
    stem = (f"{first} is multiplied by a scale factor of k to create {shape} {T}. The "
            f"length of each side of triangle {T} is {direction} than the length of "
            f"each side of triangle {S}. Which of the following could be the value "
            f"of k?")
    rationale = (f"Every side gets {'longer' if direction == 'greater' else 'shorter'} "
                 f"exactly when k is {'greater than 1' if direction == 'greater' else 'between 0 and 1'}"
                 f", and only {show(key_v)} is.")
    params = {"kind": "lat_scale_factor", "p": p, "q": q, "direction": direction}
    return Item("lat.scale_factor", "scale factors", "medium", seed, stem, "mcq",
                E(key_v), letter, rationale, choices, reasons, list(choices),
                params=params)


# ====================================== a triangle with two of its angles marked

def triangle_marked(rng: random.Random, seed: int, *, a=None, b=None, iso=None,
                    names=None, fmt="mcq", unit=False, wrongs=None) -> Item:
    """The figure marks the top angle and one base angle; x is the third angle."""
    iso = rng.choice([True, False]) if iso is None else iso
    if iso:
        a = a or 2 * rng.randrange(10, 76)
        b = b or (180 - a) // 2
    else:
        a = a or rng.randrange(30, 121)
        b = b or rng.randrange(20, 81)
    x = 180 - a - b
    if x <= 0 or (iso and x != b) or (not iso and x == b):
        raise ItemError("these two angles do not leave the third the frame needs")
    A, B, C = tuple(names or rng.choice([("P", "Q", "R"), ("A", "B", "C"),
                                         ("J", "K", "L"), ("X", "Y", "Z")]))
    pool = {
        "other_only": Mis("subtracted only the base angle from 180 degrees",
                          whole(180 - b)),
        "half_apex": Mis("halved the top angle", whole(Q(a, 2)) if iso else None),
        "one_only": Mis("subtracted only the top angle from 180 degrees", whole(180 - a)),
        "sum": Mis("added the two marked angles", whole(a + b)),
        "full": Mis("used 360 degrees for the angle sum of a triangle", whole(360 - a - b)),
    }
    order = ["other_only", "half_apex", "one_only", "sum", "full"]
    left, right, top = triangle_pts(b, x, 1.0)
    fig = Fig().path(left, right, top, left)
    fig.name(left, A, 215).name(top, B, 90).name(right, C, 325)
    fig.angle(top, left, right, f"{a}°", italic=False)
    fig.angle(left, right, top, f"{b}°", italic=False)
    fig.angle(right, top, left, "x°")
    if iso:
        fig.tick(left, top).tick(top, right)
        stem = f"In the triangle shown, {A}{B} = {B}{C}. What is the value of x?"
    else:
        stem = "In the triangle shown, what is the value of x?"
    rationale = f"The three angles sum to 180°, so x = 180 − {a} − {b} = {x}."
    params = {"kind": "lat_triangle_marked", "a": a, "b": b}
    return finish("lat.triangle_marked", "the angle sum of a triangle", "easy", seed,
                  stem, E(x), pick(pool, order, wrongs), rng, rationale, unit=unit,
                  figure=fig.render(), params=params, fmt=fmt)


# ==================================== the four angles at one crossing

def four_angles(rng: random.Random, seed: int, *, m=None, c=None, key_form=None,
                var="x", wrongs=None) -> Item:
    """Two lines cross; one angle is (mx - c). Which sum of two angles is impossible?"""
    m = m or rng.randrange(3, 13)
    c = c or rng.randrange(40, 401)
    # Every keyed form is a sum no two of the angles reach at ANY x that makes
    # the angles real (given angle strictly between 0 and 180, not 90): -2g and
    # 2g - 360 are negative, 2g + 360 is over 360. Forms such as 180 - 2g or
    # 2g + 180 are not identities either, but at g = 45 they equal 90 or 270,
    # the sum of the two acute or the two obtuse angles, so "could NOT be"
    # would be false for that x.
    key_form = key_form or rng.choice(["drop360", "neg_other", "plus360"])
    reach = {"double_given": (2 * m, -2 * c), "double_other": (-2 * m, 360 + 2 * c),
             "pair": (0, 180)}
    key_pair = {"drop360": (-2 * m, 2 * c), "neg_other": (2 * m, -2 * c - 360),
                "plus360": (2 * m, 360 - 2 * c)}[key_form]
    if key_pair in reach.values():
        raise ItemError("the keyed expression is reachable")

    def show(pair):
        return f"{pair[1]}°" if pair[0] == 0 else f"({_lin(pair[0], pair[1], var)})°"
    pool = {
        "double_given": Mis("missed that this is the sum of the given angle and the "
                            "angle vertical to it", show(reach["double_given"])),
        "double_other": Mis("missed that this is the sum of the other two angles, "
                            "which are vertical to each other",
                            show(reach["double_other"])),
        "pair": Mis("missed that one angle of each size makes a linear pair, which "
                    "always adds to 180 degrees", show(reach["pair"])),
    }
    stem = (f"Two lines intersect at exactly one point, forming two acute angles and two "
            f"obtuse angles. The measure of one of these angles is ({_lin(m, -c, var)})°. "
            f"Which of the following could NOT be the sum of the measures of any two of "
            f"these angles?")
    rationale = (f"Two angles measure {_lin(m, -c, var)} and two measure "
                 f"{_lin(-m, 180 + c, var)}, so a sum of two is {show(reach['double_given'])}, "
                 f"{show(reach['double_other'])} or {show(reach['pair'])}; "
                 f"{show(key_pair)} is none of these.")
    choices, reasons, letter = assemble_text(
        show(key_pair), pick(pool, ["double_other", "double_given", "pair"], wrongs), rng)
    params = {"kind": "lat_four_angles", "m": m, "c": c, "key_form": key_form, "var": var}
    return Item("lat.four_angles", "vertical angles and linear pairs", "hard", seed, stem,
                "mcq", E(1), letter, rationale, choices, reasons, list(choices),
                params=params)
