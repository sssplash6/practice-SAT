"""New kinds from the Bluebook practice tests 4 to 11 (math wave m1, item C2).

Each template here reproduces a question shape that no earlier template of
this topic could make, found while encoding the practice tests. Every one
keeps the house rules: exact arithmetic, a named pool whose keys a Bluebook
item can name in printed order (`wrongs=[...]`), and figures drawn to scale by
`figures.right_triangle` (read-only) so `option_check.py` can read them back.

    rtt.right_area             area from three printed sides (t4.m1.22)
    rtt.special_ratio          a ratio in a 30-60-90 or 45-45-90 figure (t6.m1.24)
    rtt.scaled_hypotenuse      legs a√n and b√n, hypotenuse c√n (t6.m2.22)
    rtt.hypotenuse_radicand    the hypotenuse as g√d, find d (t10.m1.21)
    rtt.cofunction_expression  a cofunction rewrite of a sum of products (t7.m1.25)
    rtt.ratio_perimeter        a ratio and one side, find the perimeter (t7.m2.24)
    rtt.equilateral_radical    an equilateral triangle's height or radius (t8.m1.27, t10.m2.27)
    rtt.letters_expression     the theorem as an expression in a, b, c (t8.m2.5)
    rtt.decimal_leg            a missing leg from decimal lengths (t9.m1.15)
    rtt.complement_value       sin of one angle is cos of the other (t10.m2.15)
    rtt.side_expression        a side as 18/sin Q and the like (t11.m1.19)
    rtt.altitude_tangent       a ratio through the altitude to the hypotenuse (t11.m2.26)
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....exact import E, Exact
from ....item import Item, ItemError, Mis, assemble, assemble_text, gridin_mistakes
from ..figures import right_triangle
from ..kit import TRIPLES, pick

__all__ = ["right_area", "special_ratio", "scaled_hypotenuse", "hypotenuse_radicand",
           "cofunction_expression", "ratio_perimeter", "equilateral_radical",
           "letters_expression", "decimal_leg", "complement_value", "side_expression",
           "altitude_tangent"]

MINUS = "\N{MINUS SIGN}"
TRIOS = (("A", "B", "C"), ("P", "Q", "R"), ("R", "S", "T"), ("X", "Y", "Z"),
         ("D", "E", "F"), ("J", "K", "L"), ("L", "M", "N"), ("U", "V", "W"))
SQUAREFREE = (2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19, 21, 22, 23, 26, 29, 30, 31,
              33, 34, 35, 37, 38, 39, 41, 42, 43)
SIN = {30: E(Q(1, 2)), 45: E(Q(1, 2), 0, 2), 60: E(Q(1, 2), 0, 3)}
COS = {30: E(Q(1, 2), 0, 3), 45: E(Q(1, 2), 0, 2), 60: E(Q(1, 2))}
TAN = {30: E(Q(1, 3), 0, 3), 45: E(1), 60: E(1, 0, 3)}


def _square(n: int) -> bool:
    return n >= 0 and math.isqrt(n) ** 2 == n


def _printed(key_text: str, key_value: float, wrong: list, rng=None):
    """Four printed options in ascending order of value, for a mixed option set.

    `wrong` holds (text, value, reason). Used where an option is not an
    `Exact` (8√2 + √80) or must keep an unsimplified spelling (24√80).
    """
    seen, picked = {round(key_value, 9)}, []
    for text, val, why in wrong:
        if val is None or round(val, 9) in seen or val <= 0:
            continue
        seen.add(round(val, 9))
        picked.append((text, val, why))
        if len(picked) == 3:
            break
    if len(picked) < 3:
        raise ItemError("could not build three distinct distractors")
    opts = sorted([(key_text, key_value, "")] + picked, key=lambda t: t[1])
    if len({t for t, _, _ in opts}) != 4:
        raise ItemError("two options print the same")
    letter = "ABCD"[next(i for i, o in enumerate(opts) if o[2] == "")]
    return [o[0] for o in opts], [o[2] for o in opts], letter


# ====================================================== area from three sides

def right_area(rng: random.Random, seed: int, *, k1=None, k2=None, m=None, order=None,
               wrongs=None) -> Item:
    """Sides k1√m, k2√m and √N, printed as given; the legs are the two shorter."""
    m = m or rng.choice(SQUAREFREE[:8])
    k1 = k1 or rng.randint(1, 9)
    k2 = k2 or rng.randint(1, 12)
    a, b = sorted((k1, k2))
    N = (a * a + b * b) * m
    if _square(N):
        raise ItemError("the hypotenuse would print as a whole number")
    if (a * b * m) % 2:
        raise ItemError("the area would be a fraction")

    def leg(k):
        return f"{k}√{m}" if k != 1 else f"√{m}"
    sides = [leg(a), leg(b), f"√{N}"]
    order = order or rng.choice(["legs_first", "legs_first", "hyp_first", "hyp_middle"])
    printed = {"legs_first": sides, "hyp_first": [sides[2], sides[0], sides[1]],
               "hyp_middle": [sides[0], sides[2], sides[1]]}[order]
    key = E(Q(a * b * m, 2))
    root_m, root_n = math.sqrt(m), math.sqrt(N)
    hyp_leg = E(Q(b, 2), 0, m * N)
    pool = {
        "perimeter": (f"{leg(a + b)} + √{N}", (a + b) * root_m + root_n,
                      "added the three sides, finding the perimeter"),
        "all_three": (f"{a * b * m}√{N}", a * b * m * root_n,
                      "multiplied all three side lengths"),
        "product": (str(a * b * m), float(a * b * m),
                    "multiplied the two legs but did not take half"),
        "hyp_as_leg": (hyp_leg.plain(), float(hyp_leg),
                       "used the hypotenuse as one of the two legs"),
    }
    if wrongs is None:
        rest = ["perimeter", "all_three", "hyp_as_leg"]
        rng.shuffle(rest)
        wrongs = ["product"] + rest
    choices, reasons, letter = _printed(key.plain(), float(key),
                                        [pool[w] for w in wrongs])
    stem = (f"A right triangle has sides of length {printed[0]}, {printed[1]}, and "
            f"{printed[2]} units. What is the area of the triangle, in square units?")
    rationale = (f"The longest side, √{N}, is the hypotenuse, so the legs are {leg(a)} "
                 f"and {leg(b)}. The area is (1/2)({leg(a)})({leg(b)}) = "
                 f"{key.plain()}.")
    P = {"kind": "rtt_right_area", "k1": a, "k2": b, "m": m}
    return Item("rtt.right_area", "the Pythagorean theorem", "medium", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, choices, params=P)


# =================================== a ratio in a special triangle's figure

def special_ratio(rng: random.Random, seed: int, *, alpha=None, given=None, value=None,
                  fn=None, ask_at=None, names=None, layout=None, flip=False, note=True,
                  wrongs=None) -> Item:
    """The angle `alpha` is marked at vertex q and one side is labelled.

    The leg p (right angle to p) is opposite q, so leg p = hyp·sin(alpha) and
    leg q = hyp·cos(alpha). `flip` prints √3/3 as 1/√3, the way t6.m1.24 does.
    """
    alpha = alpha or rng.choice([30, 60, 30, 60, 45])
    given = given or rng.choice(["hyp", "p", "q"])
    value = E(value if value is not None else rng.randint(2, 60))
    fn = fn or rng.choice(["sin", "cos", "tan"])
    ask_at = ask_at or rng.choice(["p", "p", "q"])
    hyp = {"hyp": value, "p": value / SIN[alpha], "q": value / COS[alpha]}[given]
    legs = {"p": hyp * SIN[alpha], "q": hyp * COS[alpha]}
    at_q = {"sin": SIN[alpha], "cos": COS[alpha], "tan": TAN[alpha]}
    at_p = {"sin": COS[alpha], "cos": SIN[alpha], "tan": E(1) / TAN[alpha]}
    here, there = (at_p, at_q) if ask_at == "p" else (at_q, at_p)
    key = here[fn]
    rt, p, q = names or (lambda t: (t[2], t[0], t[1]))(rng.choice(TRIOS))
    asked = p if ask_at == "p" else q
    fig = right_triangle(float(legs["p"]), float(legs["q"]),
                         layout=layout or rng.choice(["left", "right"]),
                         sides={given: value.plain()}, angles={"q": f"{alpha}°"},
                         names={"rt": rt, "p": p, "q": q}, note=note)
    letters = "".join(sorted((rt, p, q)))
    stem = f"Right triangle {letters} is shown. What is the value of {fn} {asked} ?"
    opposite = legs["q"] if ask_at == "p" else legs["p"]
    other_vertex = q if ask_at == "p" else p
    pool = {
        "marked": Mis(f"gave {fn} {other_vertex}, the marked angle, instead of {fn} {asked}"
                      if ask_at == "p" else
                      f"gave {fn} {other_vertex}, the other acute angle, instead of "
                      f"{fn} {asked}", there[fn]),
        "over_side": Mis("divided the ratio by the labelled length", key / value),
        "side": Mis(f"gave the length of the side opposite angle {asked} instead of "
                    "a ratio", opposite),
        "reciprocal": Mis("took the reciprocal of the ratio", E(1) / key),
    }
    flipped = {E(Q(1, n), 0, n): f"1/√{n}" for n in (2, 3)} if flip else {}
    choices, latex, reasons, letter = assemble(
        key, pick(pool, wrongs), rng, fmt_value=lambda v: flipped.get(v, v.plain()),
        named_only=True)
    rationale = (f"The angles are {alpha}°, {90 - alpha}° and 90°, so angle {asked} "
                 f"measures {90 - alpha if ask_at == 'p' else alpha}° and {fn} {asked} "
                 f"= {key.plain()}.")
    P = {"kind": "rtt_special_ratio", "alpha": alpha, "given": given,
         "value": float(value), "fn": fn, "ask_at": ask_at}
    return Item("rtt.special_ratio", "special right triangles", "medium", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, figure=fig,
                params=P)


# ============================================ legs a√n and b√n, find c√n

def scaled_hypotenuse(rng: random.Random, seed: int, *, a=None, b=None, n=None,
                      names=None, wrongs=None) -> Item:
    if a is None or b is None:
        u, v, _ = rng.choice(TRIPLES[:6])
        k = rng.randint(1, 4)
        a, b = (u * k, v * k) if rng.random() < 0.5 else (v * k, u * k)
    n = n or rng.choice(SQUAREFREE)
    c2 = a * a + b * b
    if not _square(c2):
        raise ItemError("the legs are not a Pythagorean pair")
    c = math.isqrt(c2)
    A, B, C = names or rng.choice(TRIOS)
    key = E(c, 0, n)
    root_sum = E(1, 0, (a + b) * n)
    surface = {root_sum: f"√({a + b} · {n})"}
    pool = {
        "difference": Mis("subtracted the legs", E(abs(b - a), 0, n)),
        "sum": Mis("added the legs", E(a + b, 0, n)),
        "root_of_sum": Mis("added the coefficients of the legs and took the square "
                           "root of that sum times the radicand", root_sum),
        "no_root": Mis("stopped at the square of the hypotenuse", E(c2 * n)),
        "dropped_root": Mis(f"dropped the √{n} from the answer", E(c)),
    }
    choices, latex, reasons, letter = assemble(
        key, pick(pool, wrongs), rng, fmt_value=lambda v: surface.get(v, v.plain()),
        named_only=True)
    stem = (f"In triangle {A}{B}{C}, angle {B} is a right angle. The length of side "
            f"{A}{B} is {E(a, 0, n).plain()} and the length of side {B}{C} is "
            f"{E(b, 0, n).plain()}. What is the length of side {A}{C} ?")
    rationale = (f"{A}{C}² = ({a}√{n})² + ({b}√{n})² = {c2 * n:,}, so {A}{C} = "
                 f"{c}√{n}.")
    P = {"kind": "rtt_scaled_hypotenuse", "a": a, "b": b, "n": n}
    return Item("rtt.scaled_hypotenuse", "the Pythagorean theorem", "medium", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)


# ===================================== the hypotenuse written as g√d, find d

def hypotenuse_radicand(rng: random.Random, seed: int, *, a=None, b=None, g=None,
                        unit=None) -> Item:
    if a is None or b is None:
        g = rng.randint(2, 9)
        p, q = rng.randint(2, 12), rng.randint(2, 12)
        if p == q or math.gcd(p, q) != 1:
            raise ItemError("the two legs share a larger factor than the one printed")
        a, b = g * p, g * q
    if a % g or b % g:
        raise ItemError("the printed factor does not divide both legs")
    p, q = a // g, b // g
    d = p * p + q * q
    if _square(d):
        raise ItemError("the hypotenuse is a whole number")
    unit = unit or rng.choice(["centimeters", "inches", "meters", "feet"])
    key = E(d)
    stem = (f"A right triangle has legs with lengths of {a} {unit} and {b} {unit}. If "
            f"the length of this triangle's hypotenuse, in {unit}, can be written in "
            f"the form {g}√d, where d is an integer, what is the value of d ?")
    whole = a * a + b * b
    mistakes = [
        Mis(f"left the factor {g} inside the radical", E(whole)),
        Mis(f"divided the radicand by {g} instead of by {g}²", E(Q(whole, g))),
        Mis(f"added the legs instead of using the Pythagorean theorem, then "
            f"divided by {g}", E(p + q)),
    ]
    rationale = (f"The hypotenuse is √({a}² + {b}²) = √{whole:,} = √({g}² · {d}) = "
                 f"{g}√{d}, so d = {d}.")
    P = {"kind": "rtt_hypotenuse_radicand", "a": a, "b": b, "g": g}
    return Item("rtt.hypotenuse_radicand", "the Pythagorean theorem", "medium", seed,
                stem, "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, mistakes))


# ======================================= a cofunction rewrite of the products

def cofunction_expression(rng: random.Random, seed: int, *, a=None, wrongs=None) -> Item:
    """(sin a)(cos b) + (cos a)(sin b) with a + b = 90: each product is a square."""
    a = a or rng.randint(5, 85)
    if a == 45:
        raise ItemError("at 45 degrees two of the options are equal")
    b = 90 - a
    key = f"(cos {b}°)² + (cos {a}°)²"
    pool = {
        "doubled": Mis("treated the two products as equal and doubled one of them",
                       f"2(cos {b}°)(sin {a}°)"),
        "dropped_products": Mis("replaced each product with twice one of its factors",
                                f"2(cos {b}°) + 2(cos {a}°)"),
        "squares_mixed": Mis(f"took (cos {a}°)(sin {b}°) to equal the first product and "
                             f"rewrote that product as (sin {a}°)²",
                             f"(cos {b}°)² + (sin {a}°)²"),
        "added_angles": Mis("added the sines of the two angles",
                            f"sin {a}° + sin {b}°"),
        "one_product": Mis("kept only one of the two products",
                           f"(sin {a}°)(cos {b}°)"),
    }
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)
    stem = (f"Which of the following expressions is equivalent to (sin {a}°)(cos {b}°) "
            f"+ (cos {a}°)(sin {b}°) ?")
    choices, reasons, letter = assemble_text(key, pick(pool, wrongs), rng)
    rationale = (f"Because {a}° and {b}° are complementary, sin {a}° = cos {b}° and "
                 f"sin {b}° = cos {a}°, so the expression is (cos {b}°)(cos {b}°) + "
                 f"(cos {a}°)(cos {a}°) = {key}.")
    P = {"kind": "rtt_cofunction_expression", "a": a}
    return Item("rtt.cofunction_expression", "cofunctions", "hard", seed, stem, "mcq",
                E(0), letter, rationale, choices, reasons, choices, params=P)


# ============================================ a ratio and a side: the perimeter

def ratio_perimeter(rng: random.Random, seed: int, *, triple=None, scale=None, fn=None,
                    given=None, names=None, unit=None, wrongs=None) -> Item:
    """`triple` is (opposite, adjacent, hypotenuse) for the angle the ratio names."""
    if triple is None:
        u, v, w = rng.choice(TRIPLES[:10])
        triple = (u, v, w) if rng.random() < 0.5 else (v, u, w)
    o, a, h = triple
    k = scale or rng.randint(2, 9)
    fn = fn or rng.choice(["tan", "tan", "sin", "cos"])
    given = given or rng.choice(["opp", "adj"])
    X, Y, Z = names or rng.choice(TRIOS)
    unit = unit or rng.choice(["units", "units", "centimeters", "inches"])
    num, den = {"tan": (o, a), "sin": (o, h), "cos": (a, h)}[fn]
    if math.gcd(num, den) != 1:
        raise ItemError("the ratio is printed in lowest terms")
    seg, length = ((f"{Y}{Z}", k * o) if given == "opp" else (f"{X}{Z}", k * a))
    key = E(k * (o + a + h))
    pool = {
        "primitive": Mis("used the two numbers in the ratio and their hypotenuse as the "
                         "side lengths", E(o + a + h)),
        "legs_as_hyp": Mis("added the two legs to get the hypotenuse",
                           E(2 * k * (o + a))),
        "ratio_plus_side": Mis("added the two numbers in the ratio to the given side",
                               E(num + den + length)),
        "legs_only": Mis("added only the two legs", E(k * (o + a))),
        "area": Mis("found the area instead of the perimeter", E(Q(k * k * o * a, 2))),
    }
    stem = (f"In triangle {X}{Y}{Z}, angle {Z} is a right angle and the length of {seg} "
            f"is {length} {unit}. If {fn} {X} = {num}/{den}, what is the perimeter, in "
            f"{unit}, of triangle {X}{Y}{Z} ?")
    rationale = (f"The sides of triangle {X}{Y}{Z} are in the ratio {o} : {a} : {h}, and "
                 f"{seg} = {length} = {k} × {o if given == 'opp' else a}, so the sides "
                 f"are {k * o}, {k * a} and {k * h}, and the perimeter is "
                 f"{key.plain()}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    P = {"kind": "rtt_ratio_perimeter", "fn": fn, "num": num, "den": den,
         "given": given, "length": length}
    return Item("rtt.ratio_perimeter", "trigonometric ratios", "hard", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# ================================ an equilateral triangle's height or radius

COEF = {"height": Q(1, 2), "circumradius": Q(1, 3), "inradius": Q(1, 6)}
COEF_NAME = {"height": "used the height of the triangle",
             "circumradius": "used the radius of the circle through the three vertices",
             "inradius": "used the radius of the circle inside the triangle"}


def equilateral_radical(rng: random.Random, seed: int, *, perimeter=None, ask=None,
                        letter=None, unit=None) -> Item:
    """Height s√3/2, circumradius s√3/3, inradius s√3/6: the coefficient of √3."""
    ask = ask or rng.choice(["height", "circumradius", "inradius"])
    perimeter = int(perimeter or 3 * rng.randint(4, 300))
    if perimeter % 3:
        raise ItemError("the side would not be a whole number")
    s = perimeter // 3
    letter = letter or rng.choice(["k", "w", "c", "r", "a"])
    unit = unit or rng.choice(["centimeters", "inches", "meters", "millimeters"])
    key = E(s * COEF[ask])
    if len(key.gridin()) > 5:
        raise ItemError("the answer does not fit the grid")
    if ask == "height":
        stem = (f"The perimeter of an equilateral triangle is {perimeter:,} {unit}. The "
                f"height of this triangle is {letter}√3 {unit}, where {letter} is a "
                f"constant. What is the value of {letter} ?")
    elif ask == "circumradius":
        stem = (f"The perimeter of an equilateral triangle is {perimeter:,} {unit}. The "
                f"three vertices of the triangle lie on a circle. The radius of the "
                f"circle is {letter}√3 {unit}. What is the value of {letter} ?")
    else:
        stem = (f"An equilateral triangle has a perimeter of {perimeter:,} {unit}. A "
                f"circle inside the triangle touches each of its three sides. The radius "
                f"of the circle is {letter}√3 {unit}. What is the value of {letter} ?")
    mistakes = [Mis(COEF_NAME[other] + " instead", E(s * COEF[other]))
                for other in COEF if other != ask]
    mistakes += [Mis("used the perimeter as the side length",
                     E(perimeter * COEF[ask])),
                 Mis("took the coefficient of √3 to be the side length", E(s))]
    if ask == "height":
        rationale = (f"Each side is {perimeter:,}/3 = {s}, and the height of an "
                     f"equilateral triangle of side s is s√3/2 = {s}√3/2, so {letter} = "
                     f"{key.plain()}.")
    else:
        rationale = (f"Each side is {perimeter:,}/3 = {s}. The center of the triangle "
                     f"divides each height s√3/2 in the ratio 2 : 1, so the radius is "
                     f"{'two thirds' if ask == 'circumradius' else 'one third'} of the "
                     f"height, and {letter} = {key.plain()}.")
    P = {"kind": "rtt_equilateral_radical", "perimeter": perimeter, "ask": ask}
    return Item("rtt.equilateral_radical", "equilateral triangles", "hard", seed, stem,
                "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, mistakes))


# ==================================== the theorem as an expression in a, b, c

def letters_expression(rng: random.Random, seed: int, *, mode=None, a=None, b=None,
                       c=None, layout=None, note=True, wrongs=None) -> Item:
    """The figure labels the sides a, b and c; the stem gives two of them."""
    mode = mode or rng.choice(["hyp", "hyp", "leg"])
    if mode == "hyp":
        a = a or rng.randint(2, 20)
        b = b or rng.randint(2, 20)
        leg_a, leg_b = float(a), float(b)
        given = f"a = {a} and b = {b}"
        want = "c"
        key = f"√({a}² + {b}²)"
        pool = {
            "sum": Mis("added the two legs", f"{a} + {b}"),
            "root_product": Mis("multiplied the legs under the square root",
                                f"√(({a})({b}))"),
            "no_squares": Mis("added the legs under the root instead of their squares",
                              f"√({a} + {b})"),
            "no_root": Mis("added the squares but did not take the square root",
                           f"{a}² + {b}²"),
        }
    else:
        a = a or rng.randint(2, 19)
        c = c or rng.randint(a + 1, 24)
        if c <= a:
            raise ItemError("the hypotenuse is the longest side")
        leg_a, leg_b = float(a), math.sqrt(c * c - a * a)
        given = f"a = {a} and c = {c}"
        want = "b"
        key = f"√({c}² {MINUS} {a}²)"
        pool = {
            "difference": Mis("subtracted the two given lengths", f"{c} {MINUS} {a}"),
            "root_product": Mis("multiplied the two lengths under the square root",
                                f"√(({c})({a}))"),
            "no_squares": Mis("subtracted the lengths under the root instead of their "
                              "squares", f"√({c} {MINUS} {a})"),
            "added": Mis("added the squares instead of subtracting them",
                         f"√({c}² + {a}²)"),
        }
    if not 0.125 <= leg_a / leg_b <= 8.0:
        raise ItemError("a triangle this thin cannot be drawn legibly")
    fig = right_triangle(leg_a, leg_b, layout=layout or rng.choice(["left", "right"]),
                         sides={"p": "a", "q": "b", "hyp": "c"}, note=note)
    stem = (f"For the right triangle shown, {given}. Which expression represents the "
            f"value of {want} ?")
    choices, reasons, letter = assemble_text(key, pick(pool, wrongs), rng)
    rationale = (f"By the Pythagorean theorem, a² + b² = c², so {want} = {key}.")
    P = {"kind": "rtt_letters_expression", "mode": mode, "a": a,
         "other": b if mode == "hyp" else c}
    return Item("rtt.letters_expression", "the Pythagorean theorem", "easy", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, figure=fig,
                params=P)


# ============================================= a missing leg, decimal lengths

def _decimal(v: Q) -> str:
    """A terminating Fraction as the decimal the page prints: 43.2, 192, 201.5."""
    for places in range(0, 4):
        scaled = v * 10 ** places
        if scaled.denominator == 1:
            n = int(scaled)
            if places == 0:
                return f"{n:,}"
            whole, frac = divmod(n, 10 ** places)
            return f"{whole:,}.{frac:0{places}d}"
    raise ItemError(f"{v} does not print as a short decimal")


def decimal_leg(rng: random.Random, seed: int, *, hyp=None, leg=None, unit=None,
                wrongs=None) -> Item:
    if hyp is None or leg is None:
        u, v, w = rng.choice(TRIPLES[:8])
        f = Q(rng.randint(11, 99), 10)
        if f.denominator == 1:
            raise ItemError("the lengths would all be whole numbers")
        leg = (u if rng.random() < 0.5 else v) * f
        hyp = w * f
    hyp, leg = Q(str(hyp)), Q(str(leg))
    rest = hyp * hyp - leg * leg
    if rest <= 0:
        raise ItemError("the leg is not shorter than the hypotenuse")
    key = E(1, 0, rest)
    if not key.is_rational:
        raise ItemError("the other leg is not a terminating decimal")
    unit = unit or rng.choice(["millimeters", "centimeters", "meters", "inches"])
    added = Q(math.floor(math.sqrt(float(hyp * hyp + leg * leg)) * 10 + 0.5), 10)
    pool = {
        "given": Mis("gave the leg the stem states", E(leg)),
        "average": Mis("averaged the two given lengths", E((hyp + leg) / 2)),
        "added": Mis("added the squares instead of subtracting them", E(added)),
        "subtract": Mis("subtracted the leg from the hypotenuse", E(hyp - leg)),
        "hypotenuse": Mis("gave the hypotenuse, which the stem states", E(hyp)),
    }
    choices, latex, reasons, letter = assemble(
        key, pick(pool, wrongs), rng, fmt_value=lambda v: _decimal(v.coef),
        named_only=True)
    stem = (f"One leg of a right triangle has a length of {_decimal(leg)} {unit}. The "
            f"hypotenuse of the triangle has a length of {_decimal(hyp)} {unit}. What is "
            f"the length of the other leg of the triangle, in {unit}?")
    rationale = (f"The other leg is √({_decimal(hyp)}² {MINUS} {_decimal(leg)}²) = "
                 f"√{_decimal(rest)} = {_decimal(key.coef)}.")
    P = {"kind": "rtt_decimal_leg", "hyp": str(hyp), "leg": str(leg)}
    return Item("rtt.decimal_leg", "the Pythagorean theorem", "easy", seed, stem, "mcq",
                key, letter, rationale, choices, reasons, latex, params=P)


# =========================================== sin of one angle, cos of the other

def complement_value(rng: random.Random, seed: int, *, n=None, k=None, given_fn=None,
                     names=None, wrongs=None) -> Item:
    """Hypotenuse n, one leg √(n² − k²) and the other k; R and S complementary."""
    n = n or rng.randint(3, 12)
    k = k or rng.randint(1, n - 1)
    m = n * n - k * k
    given_fn = given_fn or rng.choice(["sin", "cos"])
    R, S, T = names or rng.choice(TRIOS)
    root = E(1, 0, m)
    # the leg that the given ratio uses is the radical one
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
    }
    stem = (f"In right triangle {R}{S}{T}, the sum of the measures of angle {R} and angle "
            f"{S} is 90 degrees. The value of {given_fn}({R}) is {given_v.plain()}. What "
            f"is the value of {ask_fn}({S}) ?")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    rationale = (f"Angles {R} and {S} are complementary, so {ask_fn}({S}) = "
                 f"{given_fn}({R}) = {key.plain()}.")
    P = {"kind": "rtt_complement_value", "given_fn": given_fn,
         "given": [str(given_v.coef), given_v.rad], "ask_fn": ask_fn}
    return Item("rtt.complement_value", "cofunctions", "easy", seed, stem, "mcq", key,
                letter, rationale, choices, reasons, latex, params=P)


# ============================================ a side as 18/sin Q and the like

FORM_KEYS = ("mul_sin", "mul_cos", "mul_tan", "div_sin", "div_cos", "div_tan")
# which form the asked side takes, from the labelled side, at the named angle
RELATION = {("opp", "hyp"): "div_sin", ("opp", "adj"): "div_tan",
            ("adj", "hyp"): "div_cos", ("adj", "opp"): "mul_tan",
            ("hyp", "opp"): "mul_sin", ("hyp", "adj"): "mul_cos"}


def _form(key: str, v: int, at: str) -> str:
    op, fn = key.split("_")
    return f"{v} {fn} {at}" if op == "mul" else f"{v}/{fn} {at}"


def side_expression(rng: random.Random, seed: int, *, given=None, ask=None, value=None,
                    angle=None, names=None, layout=None, compare=None, note=True,
                    wrongs=None) -> Item:
    """The named acute angle is at vertex p: leg p is adjacent, leg q opposite."""
    given = given or rng.choice(["opp", "adj", "hyp"])
    ask = ask or rng.choice([s for s in ("opp", "adj", "hyp") if s != given])
    if ask == given:
        raise ItemError("the stem would ask for the side it labels")
    value = int(value or rng.randint(2, 60))
    angle = angle or rng.choice(list(range(22, 39)) + list(range(52, 69)))
    if 40 <= angle <= 50:
        raise ItemError("near 45 degrees the figure cannot tell sine from cosine")
    rt, p, q = names or (lambda t: (t[1], t[0], t[2]))(rng.choice(TRIOS))
    side_key = {"adj": "p", "opp": "q", "hyp": "hyp"}
    th = math.radians(angle)
    fig = right_triangle(math.cos(th), math.sin(th),
                         layout=layout or rng.choice(["left", "right"]),
                         sides={side_key[given]: str(value)},
                         names={"rt": rt, "p": p, "q": q}, note=note)
    seg = {"adj": f"{p}{rt}", "opp": f"{rt}{q}", "hyp": f"{p}{q}"}[ask]
    key_form = RELATION[(given, ask)]
    key = _form(key_form, value, p)
    if compare is None:
        compare = rng.random() < 0.5
    if compare:
        short, long_ = ((f"{p}{rt}", f"{rt}{q}") if angle > 45
                        else (f"{rt}{q}", f"{p}{rt}"))
        lead = f"In triangle {p}{rt}{q} shown, {short} < {long_}."
    else:
        lead = f"Right triangle {p}{rt}{q} is shown."
    stem = f"{lead} Which expression represents the length of {seg} ?"
    op, fn = key_form.split("_")
    pool = {}
    for k_ in FORM_KEYS:
        if k_ == key_form:
            continue
        o2, f2 = k_.split("_")
        if f2 == fn:
            why = ("multiplied by" if o2 == "mul" else "divided by") + \
                f" {fn} {p} where it should have " + \
                ("divided" if o2 == "mul" else "multiplied")
        else:
            why = (f"used {f2} {p} where the sides call for {fn} {p}" +
                   ("" if o2 == op else ", and " +
                    ("multiplied" if o2 == "mul" else "divided") + " instead of " +
                    ("dividing" if o2 == "mul" else "multiplying")))
        pool[k_] = Mis(why, _form(k_, value, p))
    if wrongs is None:
        others = [k_ for k_ in pool if not (ask == "hyp" and k_.endswith("tan"))]
        rng.shuffle(others)
        # one wrong form that also multiplies (or divides), or the key is the
        # only option of its shape and can be picked without the mathematics
        same = next(k_ for k_ in others if k_.startswith(op))
        wrongs = [same] + [k_ for k_ in others if k_ != same]
    choices, reasons, letter = assemble_text(key, pick(pool, wrongs), rng)
    role = {"opp": f"the leg opposite angle {p}", "adj": f"the leg adjacent to angle {p}",
            "hyp": "the hypotenuse"}
    rationale = (f"The labelled side is {role[given]} and {seg} is {role[ask]}, so "
                 f"{seg} = {key}.")
    P = {"kind": "rtt_side_expression", "given": given, "ask": ask, "value": value,
         "at": p}
    return Item("rtt.side_expression", "trigonometric ratios", "medium", seed, stem,
                "mcq", E(0), letter, rationale, choices, reasons, choices, figure=fig,
                params=P)


# ===================================== a ratio through the altitude to the hypotenuse

def altitude_tangent(rng: random.Random, seed: int, *, triple=None, scale=None,
                     side=None, fn=None, at=None, names=None, wrongs=None) -> Item:
    """Right angle at X, W the foot of the altitude on YZ.

    `side` names the second given segment: "WY" puts the known right triangle
    XWY at Y, "WZ" puts XWZ at Z. `triple` is (WX, the other segment, hyp).
    """
    if triple is None:
        u, v, w = rng.choice(TRIPLES[:6])
        triple = (u, v, w) if rng.random() < 0.5 else (v, u, w)
    alt, foot, hyp = triple
    k = scale or rng.randint(2, 60)
    side = side or rng.choice(["WY", "WZ"])
    fn = fn or rng.choice(["tan", "tan", "sin", "cos"])
    X, Y, Z, W = names or rng.choice([("X", "Y", "Z", "W"), ("A", "B", "C", "D"),
                                      ("P", "Q", "R", "S"), ("J", "K", "L", "M"),
                                      ("R", "S", "T", "U"), ("D", "E", "F", "G")])
    known = Y if side == "WY" else Z
    other = Z if side == "WY" else Y
    at = at or rng.choice([other, other, known])
    # at the known vertex: opposite WX (alt), adjacent the foot segment
    at_known = {"sin": E(Q(alt, hyp)), "cos": E(Q(foot, hyp)), "tan": E(Q(alt, foot))}
    at_other = {"sin": E(Q(foot, hyp)), "cos": E(Q(alt, hyp)), "tan": E(Q(foot, alt))}
    here, there = (at_known, at_other) if at == known else (at_other, at_known)
    key = here[fn]
    seg = f"{W}{Y}" if side == "WY" else f"{W}{Z}"
    word = {"sin": "sine", "cos": "cosine", "tan": "tangent"}
    pool = {
        "other_angle": Mis(f"found the {word[fn]} of the other acute angle", there[fn]),
        "sin": Mis(f"used sine where the question asks for {word[fn]}", here["sin"]),
        "cos": Mis(f"used cosine where the question asks for {word[fn]}", here["cos"]),
        "tan": Mis(f"used tangent where the question asks for {word[fn]}", here["tan"]),
        "reciprocal": Mis("took the reciprocal of the ratio", E(1) / key),
    }
    pool.pop(fn)
    stem = (f"In triangle {X}{Y}{Z}, the measure of angle {X} is 90°. Point {W} lies on "
            f"segment {Y}{Z}, and segment {W}{X} is perpendicular to segment {Y}{Z}. The "
            f"length of segment {seg} is {k * foot:,}, and the length of segment "
            f"{W}{X} is {k * alt:,}. What is the value of {fn} {at} ?")
    rationale = (f"Triangle {X}{W}{known} has a right angle at {W}, so at {known} the "
                 f"opposite side is {W}{X} = {k * alt:,} and the adjacent side is {seg} = "
                 f"{k * foot:,}. Angles {Y} and {Z} are complementary, so {fn} {at} = "
                 f"{key.plain()}.")
    choices, latex, reasons, letter = assemble(key, pick(pool, wrongs), rng, named_only=True)
    P = {"kind": "rtt_altitude_tangent", "alt": k * alt, "foot": k * foot,
         "at_known": at == known, "fn": fn}
    return Item("rtt.altitude_tangent", "similar right triangles", "hard", seed, stem,
                "mcq", key, letter, rationale, choices, reasons, latex, params=P)
