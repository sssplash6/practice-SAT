"""New wordings for four templates whose stems all opened the same way (wave m1).

Each sibling keeps its parent's mathematics, its named wrong answers and its
difficulty per frame; only the situation and the sentences change. Nothing
here is called by an original template, and nothing here edits a pool or a
helper an original template uses, so no old seed can move.

  le2.interpret_point_alt1   an ordered pair read in a situation (easy), and a
                             point on a perimeter line (medium)
  le2.material_table_alt1    a four-row table of items sold by the bale, bushel,
                             bag or bar (easy interpret, medium equation)
  le2.mixture_solve_alt1     two strengths blended to a third (hard grid-in)
  le2.model_percent_alt1     a percentage of each of two quantities (easy)
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis, gridin_mistakes
from ..common import dec, ex, numtext, pair, q, sig, std_text, text_item

__all__ = ["interpret_point_alt1", "material_table_alt1", "mixture_solve_alt1",
           "model_percent_alt1"]


def _rand(rng: random.Random, span) -> int:
    lo, hi = span
    return rng.randint(lo, hi)


# ================================================== interpret_point_alt1

# Each pair context names its two counts (x and y) and the total the equation
# adds up to. The options cross the parent's two confusions: the pair read in
# the wrong order, and the second coordinate read as the total.
POINT_PAIR = [
    dict(a=(2, 5), b=(2, 5), x=(6, 40), y=(6, 40),
         stem="A bakery used {c} cups of flour to bake loaves of bread and batches of "
              "muffins. Each loaf takes {a} cups of flour, and each batch of muffins "
              "takes {b} cups. In the equation {eq}, x is the number of loaves and y is "
              "the number of batches of muffins the bakery baked. What is the best "
              "interpretation of (x, y) = ({X}, {Y}) in this context?",
         xs="{n} loaves were baked", ys="{n} batches of muffins were baked",
         ts="{n} cups of flour were used", yn="batches of muffins", tn="cups of flour"),
    dict(a=(8, 15), b=(3, 7), x=(20, 150), y=(20, 200),
         stem="For a school play, adult tickets cost ${a} each and student tickets cost "
              "${b} each. The school collected ${c} from ticket sales. The equation {eq} "
              "represents this situation, where x is the number of adult tickets sold "
              "and y is the number of student tickets sold. Which statement is the best "
              "interpretation of the solution ({X}, {Y}) in this context?",
         xs="{n} adult tickets were sold", ys="{n} student tickets were sold",
         ts="{n} dollars were collected", yn="student tickets", tn="dollars"),
    dict(a=(15, 25), b=(15, 25), x=(10, 60), y=(10, 60),
         stem="Each crate of apples on a delivery truck weighs {a} kilograms, and each "
              "crate of pears weighs {b} kilograms. The crates on the truck weigh {c} "
              "kilograms in all. The equation {eq} relates the number of crates of "
              "apples, x, and the number of crates of pears, y, on the truck. What is "
              "the best interpretation of the ordered pair ({X}, {Y}) in this context?",
         xs="{n} crates of apples are on the truck",
         ys="{n} crates of pears are on the truck",
         ts="the crates weigh {n} kilograms", yn="crates of pears", tn="kilograms"),
    dict(a=(2, 2), b=(3, 3), x=(40, 180), y=(10, 80),
         stem="A basketball player scored {c} points this season, all on 2-point and "
              "3-point shots. The equation {eq} represents this situation, where x is "
              "the number of 2-point shots and y is the number of 3-point shots she "
              "made. Which choice best describes the meaning of the point ({X}, {Y}) in "
              "this context?",
         xs="she made {n} 2-point shots", ys="she made {n} 3-point shots",
         ts="she scored {n} points", yn="3-point shots", tn="points"),
    dict(a=(8, 11), b=(3, 5), x=(30, 200), y=(30, 300),
         stem="Jordan burns about {a} calories per minute swimming and about {b} "
              "calories per minute walking. Last week Jordan burned {c} calories doing "
              "these two activities. The equation {eq} models this situation, where x "
              "is the number of minutes Jordan swam and y is the number of minutes "
              "Jordan walked last week. What is the best interpretation of "
              "(x, y) = ({X}, {Y}) in this context?",
         xs="Jordan swam for {n} minutes", ys="Jordan walked for {n} minutes",
         ts="Jordan burned {n} calories", yn="minutes of walking", tn="calories"),
    dict(a=(40, 56), b=(8, 15), x=(2, 9), y=(2, 12),
         stem="Every seat will be filled when {c} students and teachers ride buses and "
              "vans to a science museum. Each bus has {a} seats and each van has {b} "
              "seats. In the equation {eq}, x is the number of buses and y is the "
              "number of vans used for the trip. What is the best interpretation of "
              "(x, y) = ({X}, {Y}) in this context?",
         xs="{n} buses are used", ys="{n} vans are used",
         ts="{n} people go on the trip", yn="vans", tn="people"),
]

# A rectangle's perimeter line, 2(x + y) = P, in three settings. A coordinate is
# never "so much less than the whole": that would need the other side to be
# zero or negative, so those two options stay wrong at every draw.
POINT_GRAPH = [
    dict(unit="feet",
         stem="A family has {P} feet of fencing to enclose a small rectangular pen for "
              "its rabbits. "
              "The graph shows the possible combinations of the pen's length x, in "
              "feet, and width y, in feet, that use all of the fencing. What does the "
              "point "
              "({X}, {Y}) on the graph represent in this context?",
         direct="The pen is {a} feet long and {b} feet wide.",
         less="The length is {a} feet less than the amount of fencing, and the width "
              "is {b} feet less than the amount of fencing.",
         whole="the amount of fencing"),
    dict(unit="inches",
         stem="A strip of wood {P} inches long will be cut to make a rectangular "
              "picture frame. The graph in the xy-plane models the possible "
              "combinations of the frame's length x, in inches, and width y, in "
              "inches. Which statement is the best interpretation of the point "
              "({X}, {Y}) in this context?",
         direct="The frame is {a} inches long and {b} inches wide.",
         less="The length is {a} inches less than the length of the strip, and the "
              "width is {b} inches less than the length of the strip.",
         whole="the length of the strip"),
    dict(unit="yards",
         stem="Edging that is {P} yards long will go all the way around a rectangular "
              "flower bed. The graph shows the possible combinations of the bed's "
              "length x, in yards, and width y, in yards. Which statement best "
              "describes the meaning of the point ({X}, {Y}) in this context?",
         direct="The flower bed is {a} yards long and {b} yards wide.",
         less="The length is {a} yards less than the length of the edging, and the "
              "width is {b} yards less than the length of the edging.",
         whole="the length of the edging"),
]


def interpret_point_alt1(rng: random.Random, seed: int, *, mode=None, ctx=None, a=None,
                         b=None, px=None, py=None) -> Item:
    """What an ordered pair says about the two quantities it pairs up."""
    mode = mode or rng.choice(["pair", "graph"])
    if mode == "pair":
        i = rng.randrange(len(POINT_PAIR)) if ctx is None else ctx
        d = POINT_PAIR[i]
        A = q(a if a is not None else _rand(rng, d["a"]))
        B = q(b if b is not None else _rand(rng, d["b"]))
        if A == B:
            raise ItemError("the two rates must differ")
        X = q(px if px is not None else _rand(rng, d["x"]))
        Y = q(py if py is not None else _rand(rng, d["y"]))
        if X == Y:
            raise ItemError("the two counts must differ, or swapping them shows nothing")
        C = A * X + B * Y
        eq = std_text(A, B, C, "x", "y")
        xs, ys = numtext(X), numtext(Y)
        stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C), eq=eq,
                                X=xs, Y=ys)

        def say(first, second):
            return f"If {first}, then {second}."
        opts = [(("xy", "yn"), say(d["xs"].format(n=xs), d["ys"].format(n=ys))),
                (("xy", "total"), say(d["xs"].format(n=xs), d["ts"].format(n=ys))),
                (("yx", "yn"), say(d["xs"].format(n=ys), d["ys"].format(n=xs))),
                (("yx", "total"), say(d["xs"].format(n=ys), d["ts"].format(n=xs)))]
        want = ("xy", "yn")
        named = {("xy", "total"): f"read the second coordinate as a number of "
                                  f"{d['tn']}, though y counts {d['yn']}",
                 ("yx", "yn"): "read the pair in the wrong order, taking the first "
                               "coordinate for y",
                 ("yx", "total"): f"read the pair in the wrong order and the second "
                                  f"coordinate as a number of {d['tn']}"}
        why = (f"The pair lists x first, so x = {xs} and y = {ys}: when x is {xs}, y is "
               f"{ys}. The pair fits the equation, since {numtext(A)}({xs}) + "
               f"{numtext(B)}({ys}) = {numtext(C)}.")
        P = {"kind": "le2_point_alt1", "mode": mode, "ctx": i,
             "a": [A.numerator, A.denominator], "b": [B.numerator, B.denominator],
             "x": [X.numerator, X.denominator], "y": [Y.numerator, Y.denominator],
             "c": [C.numerator, C.denominator]}
        key = next(t for r, t in opts if r == want)
        wrong = [Mis(named[r], (t, sig(*r))) for r, t in opts if r != want]
        return text_item("le2.interpret_point_alt1", "reading an ordered pair", "easy",
                         seed, stem, key, sig(*want), wrong, rng, P, why)

    i = rng.randrange(len(POINT_GRAPH)) if ctx is None else ctx
    d = POINT_GRAPH[i]
    X = q(px if px is not None else rng.randint(2, 14))
    Y = q(py if py is not None else rng.randint(2, 14))
    if X <= 0 or Y <= 0 or X == Y:
        raise ItemError("the rectangle needs two different whole side lengths")
    half = X + Y
    P2 = 2 * half
    hi = int(half) + 2
    fig = coordinate_grid(0, hi, 0, hi, points=[(int(X), int(Y))],
                          segments=[((0, int(half)), (int(half), 0))], step=2)
    xs, ys = numtext(X), numtext(Y)
    stem = d["stem"].format(P=numtext(P2), X=xs, Y=ys)
    opts = [(("direct", "xy"), d["direct"].format(a=xs, b=ys)),
            (("direct", "yx"), d["direct"].format(a=ys, b=xs)),
            (("less", "yx"), d["less"].format(a=ys, b=xs)),
            (("less", "xy"), d["less"].format(a=xs, b=ys))]
    want = ("direct", "xy")
    named = {("direct", "yx"): "read the coordinates in the wrong order, giving the "
                               "width first",
             ("less", "yx"): f"read the coordinates in the wrong order and as amounts "
                             f"short of {d['whole']} rather than as the lengths "
                             f"themselves",
             ("less", "xy"): f"read each coordinate as how far the side falls short of "
                             f"{d['whole']} rather than as the side itself"}
    why = (f"The axes are the length and the width themselves, so a point on the line "
           f"reads off directly: x = {xs} goes with y = {ys}, and 2({xs} + {ys}) is the "
           f"{numtext(P2)} {d['unit']} the stem gives.")
    Pp = {"kind": "le2_point_alt1", "mode": mode, "ctx": i,
          "x": [X.numerator, X.denominator], "y": [Y.numerator, Y.denominator],
          "p": [P2.numerator, P2.denominator]}
    key = next(t for r, t in opts if r == want)
    wrong = [Mis(named[r], (t, sig(*r))) for r, t in opts if r != want]
    return text_item("le2.interpret_point_alt1", "reading a point on a graph", "medium",
                     seed, stem, key, sig(*want), wrong, rng, Pp, why, figure=fig)


# ================================================== material_table_alt1

# rows: (as printed in the table, as written in a sentence, weight of one unit
# in pounds, cost per pound in cents)
MATERIALS = [
    dict(head=["Hay type", "Weight per bale (lb)", "Cost per pound"], unit="bale",
         units="bales", kinds="types of hay", kind="type of hay",
         rows=[("Alfalfa", "alfalfa", 60, 16), ("Timothy", "timothy", 50, 18),
               ("Orchard grass", "orchard grass", 45, 15),
               ("Bermuda grass", "Bermuda grass", 55, 10),
               ("Oat hay", "oat hay", 70, 9), ("Clover", "clover", 58, 12),
               ("Brome", "brome", 48, 11)],
         lead_i="A ranch feeds hay to its horses, cattle, and goats. The table shows "
                "four types of hay the ranch buys, the weight of one bale of each type, "
                "in pounds (lb), and the cost per pound, in dollars. ",
         what="the hay the ranch bought in October",
         all="The ranch bought all four types of hay in October.",
         suffix="the ranch bought in October",
         k=(80000, 400000), extra=(50000, 400000),
         lead_e="Hay for a horse stable is sold in bales. The table gives four types "
                "of hay, the weight of one bale of each type, in pounds (lb), and the "
                "cost per pound, in dollars. ",
         only="will be stored in the stable's loft",
         place="The hay in the loft will have a total weight of {T} pounds.",
         known="If {W} pounds of {z} is stored there",
         tail="of the other two types of hay in the loft",
         t=(2000, 9000, 50), w=(100, 1500, 10)),
    dict(head=["Grain", "Weight per bushel (lb)", "Cost per pound"], unit="bushel",
         units="bushels", kinds="grains", kind="grain",
         rows=[("Corn", "corn", 56, 8), ("Wheat", "wheat", 60, 10),
               ("Oats", "oats", 32, 12), ("Barley", "barley", 48, 11),
               ("Millet", "millet", 50, 15), ("Rice", "rice", 45, 14)],
         lead_i="A feed mill makes animal feed from grain it buys by the bushel. The "
                "table shows four grains the mill uses, the weight of one bushel of "
                "each grain, in pounds (lb), and the cost of each grain per pound, in "
                "dollars. ",
         what="the grain the mill used last week",
         all="The mill used all four grains last week.",
         suffix="the mill used last week",
         k=(60000, 500000), extra=(60000, 500000),
         lead_e="To make chicken feed, a farm cooperative blends grains. The table "
                "lists four grains, the weight of one bushel of each, in pounds (lb), "
                "and the cost per pound, in dollars. ",
         only="will go into the next batch of feed",
         place="The batch will have a total weight of {T} pounds.",
         known="If {W} pounds of {z} goes into the batch",
         tail="of the other two grains in the batch",
         t=(1000, 6000, 50), w=(100, 900, 10)),
    dict(head=["Dog food", "Weight per bag (lb)", "Cost per pound"], unit="bag",
         units="bags", kinds="kinds of food", kind="kind of food",
         rows=[("Puppy formula", "puppy formula", 30, 190),
               ("Adult formula", "adult formula", 40, 125),
               ("Senior formula", "senior formula", 25, 210),
               ("Large-breed formula", "large-breed formula", 35, 140),
               ("Weight-control formula", "weight-control formula", 28, 175),
               ("Grain-free formula", "grain-free formula", 24, 260)],
         lead_i="An animal shelter feeds its dogs four kinds of dry food. The table "
                "shows each kind, the weight of one bag of it, in pounds (lb), and its "
                "cost per pound, in dollars. ",
         what="the dog food the shelter bought in March",
         all="The shelter bought all four kinds of food in March.",
         suffix="the shelter bought in March",
         k=(50000, 300000), extra=(50000, 300000),
         lead_e="A pet supply store sells dry dog food in bags. The table gives four "
                "kinds of food, the weight of one bag of each kind, in pounds (lb), and "
                "the cost per pound, in dollars. ",
         only="will be loaded onto a delivery van for a shelter",
         place="The food on the van will have a total weight of {T} pounds.",
         known="If {W} pounds of {z} is loaded",
         tail="of the other two kinds of food on the van",
         t=(500, 3000, 10), w=(50, 400, 5)),
    dict(head=["Metal", "Weight per bar (lb)", "Cost per pound"], unit="bar",
         units="bars", kinds="metals", kind="metal",
         rows=[("Bronze", "bronze", 20, 540), ("Copper", "copper", 25, 410),
               ("Brass", "brass", 22, 360), ("Aluminum", "aluminum", 10, 130),
               ("Zinc", "zinc", 30, 150), ("Tin", "tin", 12, 1450),
               ("Pewter", "pewter", 18, 1200)],
         lead_i="An art studio casts sculptures from metal that it buys in bars. The "
                "table shows four metals the studio uses, the weight of one bar of "
                "each, in pounds (lb), and the cost per pound, in dollars. ",
         what="the metal the studio bought this year",
         all="The studio bought all four metals this year.",
         suffix="the studio bought this year",
         k=(100000, 900000), extra=(100000, 900000),
         lead_e="A foundry melts down metal bars to cast bells. The table gives four "
                "metals, the weight of one bar of each, in pounds (lb), and the cost "
                "per pound, in dollars. ",
         only="will be melted to cast a large bell",
         place="The metal in the bell will have a total weight of {T} pounds.",
         known="If {W} pounds of {z} is melted",
         tail="of the other two metals in the bell",
         t=(300, 2000, 10), w=(20, 300, 5)),
]


def material_table_alt1(rng: random.Random, seed: int, *, ctx=None, ask=None,
                        picks=None) -> Item:
    """Four items in a table, and an equation built out of two of them."""
    ci = rng.randrange(len(MATERIALS)) if ctx is None else ctx
    d = MATERIALS[ci]
    ask = ask or rng.choice(["interpret", "equation"])
    if picks is None:
        picks = rng.sample(range(len(d["rows"])), 4)
    rows = [d["rows"][i] for i in picks]
    table = [list(d["head"])] + [[t, numtext(w), "$" + dec(Q(c, 100), 2)]
                                 for t, _, w, c in rows]
    names = [s for _, s, _, _ in rows]
    kinds = d["kinds"]

    if ask == "interpret":
        xi = rng.randrange(4)
        yi = rng.choice([j for j in range(4) if j != xi])
        rest = [j for j in range(4) if j not in (xi, yi)]
        _, _, w1, c1 = rows[xi]
        _, _, w2, c2 = rows[yi]
        K = Q(rng.randrange(*d["k"]), 100)
        T = K + Q(rng.randrange(*d["extra"]), 100)
        eq = (f"{dec(Q(c1, 100), 2)}({numtext(w1)}w) + {dec(Q(c2, 100), 2)}"
              f"({numtext(w2)}z) + {dec(K, 2)} = {dec(T, 2)}")
        stem = (d["lead_i"] + f"The equation {eq} gives the total cost, in dollars, of "
                f"{d['what']} in terms of the number of {d['units']} of {names[xi]}, w, "
                f"and the number of {d['units']} of {names[yi]}, z. {d['all']} Which of "
                f"the following is the best interpretation of {dec(K, 2)} in this "
                f"context?")
        sfx = d["suffix"]

        def cost(*js):
            return "The cost of the " + " and ".join(names[j] for j in js) + " " + sfx
        key = cost(rest[0], rest[1])
        ks = sig("pairnamed", rest[0], rest[1])
        wrong = [Mis(f"named the two {kinds} the equation already prices, which are "
                     f"the ones the variables stand for",
                     (cost(xi, yi), sig("pairnamed", min(xi, yi), max(xi, yi)))),
                 Mis(f"named one of the {kinds} the equation already prices",
                     (cost(yi), sig("onenamed", yi))),
                 Mis(f"named only one of the two {kinds} the fixed amount covers",
                     (cost(rest[1]), sig("onenamed", rest[1]))),
                 Mis(f"named the other {d['kind']} the equation already prices",
                     (cost(xi), sig("onenamed", xi))),
                 Mis(f"named only the first of the two {kinds} the fixed amount covers",
                     (cost(rest[0]), sig("onenamed", rest[0])))]
        P = {"kind": "le2_material_alt1", "ctx": ci, "ask": ask, "picks": list(picks),
             "xi": xi, "yi": yi}
        why = (f"All four {kinds} are included, so the {dec(T, 2)} covers all four. Two "
               f"of them are already priced by the terms in w and z, which leaves "
               f"{dec(K, 2)} for the {names[rest[0]]} and the {names[rest[1]]}.")
        return text_item("le2.material_table_alt1", "reading a materials table", "easy",
                         seed, stem, key, ks, wrong, rng, P, why, table=table)

    zi, xi, yi = rng.sample(range(4), 3)
    T = rng.randrange(*d["t"])
    W = rng.randrange(*d["w"])
    if W >= T:
        raise ItemError("the weighed part cannot outweigh the whole")
    used = sorted([zi, xi, yi])
    d_known = rows[zi][2]
    dx, dy = rows[xi][2], rows[yi][2]
    left = T - W
    listed = ", ".join(names[j] for j in used[:-1]) + f", and {names[used[-1]]}"
    stem = (d["lead_e"] + f"Only {listed} {d['only']}. " +
            d["place"].format(T=numtext(T)) + " " +
            d["known"].format(W=numtext(W), z=names[zi]) +
            f", which of the following equations could show the relationship between "
            f"the numbers of {d['units']}, x and y, {d['tail']}?")
    key = std_text(dx, dy, left, "x", "y")
    ks = sig("std", dx, dy, left)
    u = d["unit"]
    cands = [(f"used the weight of one {u} of the {names[zi]} already counted in place "
              f"of one of the others", (d_known, dy, left)),
             (f"used the weight of one {u} of the {names[zi]} already counted and kept "
              f"the whole weight", (d_known, dx, T)),
             (f"kept the whole weight instead of what is left after the "
              f"{numtext(W)} pounds of {names[zi]}", (dx, dy, T)),
             (f"swapped the two weights per {u}", (dy, dx, left))]
    wrong = [Mis(r, pair(std_text(a, b, c, "x", "y"), "std", a, b, c))
             for r, (a, b, c) in cands if (q(a), q(b), q(c)) != (q(dx), q(dy), q(left))]
    P = {"kind": "le2_material_alt1", "ctx": ci, "ask": "equation", "picks": list(picks),
         "zi": zi, "xi": xi, "yi": yi, "total": T, "known": W, "dx": dx, "dy": dy,
         "dz": d_known}
    why = (f"The {numtext(W)} pounds of {names[zi]} is already accounted for, so the "
           f"other two {kinds} weigh {numtext(left)} pounds between them, at "
           f"{numtext(dx)} and {numtext(dy)} pounds per {u}.")
    return text_item("le2.material_table_alt1", "an equation from a materials table",
                     "medium", seed, stem, key, ks, wrong, rng, P, why, table=table)


# ================================================== mixture_solve_alt1

MIXTURES = [
    dict(p1=(55, 90), p2=(10, 40), v=(2, 12), unit="gallon", units="gallons",
         what="antifreeze",
         stem="A mechanic has {V} gallons of coolant that is {P2}% antifreeze. How many "
              "gallons of coolant that is {P1}% antifreeze must be added to it to make "
              "coolant that is {PM}% antifreeze?"),
    dict(p1=(30, 40), p2=(1, 4), pm=(8, 18), v=(10, 60), unit="gallon",
         units="gallons", what="butterfat",
         stem="A dairy makes half-and-half by mixing milk that is {P2}% butterfat with "
              "cream that is {P1}% butterfat. How many gallons of cream should be mixed "
              "with {V} gallons of milk so that the mixture is {PM}% butterfat?"),
    dict(p1=(75, 95), p2=(30, 60), v=(20, 200), unit="gram", units="grams",
         what="silver",
         stem="A jeweler is making an alloy that is {PM}% silver. She starts with {V} "
              "grams of an alloy that is {P2}% silver. How many grams of an alloy that "
              "is {P1}% silver must she add?"),
    dict(p1=(50, 100), p2=(5, 30), v=(20, 400), unit="liter", units="liters",
         what="fruit juice",
         stem="To make a punch that is {PM}% fruit juice, a caterer adds a drink that "
              "is {P1}% fruit juice to {V} liters of a drink that is {P2}% fruit juice. "
              "How many liters of the {P1}% drink does the caterer need to add?"),
    dict(p1=(25, 60), p2=(5, 20), v=(50, 500), vstep=10, whole=True, unit="milliliter",
         units="milliliters", what="acid",
         stem="In a chemistry lab, a student has {V} milliliters of {aP2} {P2}% acid "
              "solution. How many milliliters of {aP1} {P1}% acid solution should the "
              "student add to it to obtain {aPM} {PM}% acid solution?"),
    dict(p1=(20, 32), p2=(2, 10), v=(50, 300), unit="gallon", units="gallons",
         what="nitrogen",
         stem="A farmer has {V} gallons of liquid fertilizer that is {P2}% nitrogen. "
              "She will add liquid fertilizer that is {P1}% nitrogen until the mixture "
              "is {PM}% nitrogen. How many gallons of the {P1}% nitrogen fertilizer "
              "must she add?"),
    dict(p1=(50, 90), p2=(10, 40), v=(5, 60), unit="pound", units="pounds",
         what="Colombian beans",
         stem="A coffee shop's house blend is {P2}% Colombian beans by weight, and its "
              "premium blend is {P1}% Colombian beans by weight. How many pounds of "
              "the premium blend must be mixed with {V} pounds of the house blend to "
              "make a blend that is {PM}% Colombian beans?"),
    dict(p1=(60, 95), p2=(10, 40), v=(5, 50), unit="pound", units="pounds",
         what="bluegrass seed",
         stem="A landscaper wants a grass seed mix that is {PM}% bluegrass by weight. "
              "She has {V} pounds of a mix that is {P2}% bluegrass. How many pounds of "
              "a mix that is {P1}% bluegrass should she add to it?"),
    dict(p1=(40, 50), p2=(5, 10), v=(100, 500), vstep=10, whole=True,
         unit="milliliter", units="milliliters", what="glucose",
         stem="Some solution that is {P1}% glucose will be added to {V} milliliters "
              "of solution that is {P2}% glucose so that the result is {PM}% glucose. "
              "How many milliliters of the {P1}% solution are needed?"),
]


def _article(n: int) -> str:
    """'a 12%' but 'an 8%', 'an 11%', 'an 18%', 'an 80%': the sound, not the letter."""
    t = str(n)
    return "an" if t[:1] == "8" or t in ("11", "18") else "a"


def mixture_solve_alt1(rng: random.Random, seed: int, *, ctx=None) -> Item:
    """Two strengths blended to a third: how much of the strong one is needed."""
    i = rng.randrange(len(MIXTURES)) if ctx is None else ctx
    d = MIXTURES[i]
    P1 = _rand(rng, d["p1"])
    P2 = _rand(rng, d["p2"])
    if P1 <= P2 + 5:
        raise ItemError("the added mixture must be clearly the stronger of the two")
    lo, hi = d.get("pm", (P2 + 2, P1 - 2))
    PM = rng.randint(max(lo, P2 + 2), min(hi, P1 - 2)) if max(lo, P2 + 2) <= \
        min(hi, P1 - 2) else None
    if PM is None or not (P2 + 1 < PM < P1 - 1):
        raise ItemError("the blend must land well between the two strengths")
    V = q(rng.randrange(d["v"][0], d["v"][1] + 1, d.get("vstep", 1)))
    key = V * Q(PM - P2, P1 - PM)
    if d.get("whole") and key.denominator != 1:
        raise ItemError("an amount measured in milliliters is a whole number here")
    keyx = ex(key)
    if float(keyx) <= 0 or not keyx.is_rational or len(keyx.gridin()) > 6:
        raise ItemError("the answer does not fit a grid-in")
    if (key * 100).denominator != 1 or key > 4 * V:
        raise ItemError("the amount added must be a tidy and plausible quantity")
    stem = d["stem"].format(V=numtext(V), P1=P1, P2=P2, PM=PM, aP1=_article(P1),
                            aP2=_article(P2), aPM=_article(PM))
    over, under = P1 - PM, PM - P2
    why = (f"Each {d['unit']} added carries {P1}% {d['what']} into a blend that is only "
           f"{PM}%, a surplus of {over} percentage {'point' if over == 1 else 'points'}, "
           f"and each of the {numtext(V)} {d['units']} already there is {under} "
           f"{'point' if under == 1 else 'points'} short; the surpluses have to cancel "
           f"the shortfalls exactly.")
    P = {"kind": "le2_mixture_alt1", "ctx": i, "p1": P1, "p2": P2, "pm": PM,
         "v": [V.numerator, V.denominator]}
    return Item("le2.mixture_solve_alt1", "a mixture of two concentrations", "hard", seed,
                stem, "spr", keyx, keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("used the full difference between the two strengths as the "
                        "denominator", ex(V * Q(PM - P2, P1 - P2))),
                    Mis("reversed the target's shortfall and the added mixture's surplus",
                        ex(V * Q(P1 - PM, PM - P2))),
                    Mis("multiplied the starting amount by the shortfall but did not "
                        "divide by the surplus", ex(V * (PM - P2))),
                    Mis("reported the starting amount rather than the amount to add",
                        ex(V)),
                ]))


# ================================================== model_percent_alt1

PERCENTS = [
    # weight: pa% of x and pb% of y add to a stated amount
    dict(mode="weight", xv="x", yv="y", pa=(2, 9), pb=(2, 9), c=(40, 900, 5),
         other="account",
         stem="Leah put x dollars into a savings account that pays {pa}% simple "
              "interest per year and y dollars into a second account that pays {pb}% "
              "simple interest per year. After one year, the two accounts had earned a "
              "total of ${c} in interest. Which equation represents this situation?",
         why="{pa}% of x dollars is {da}x dollars of interest, and {pb}% of y dollars "
             "is {db}y, so the two add to the ${c} earned."),
    dict(mode="weight", xv="x", yv="y", pa=(2, 15), pb=(2, 15), c=(300, 6000, 10),
         other="kind of sale",
         stem="Marcus earns a commission of {pa}% on his sales of furniture and {pb}% "
              "on his sales of appliances. Last month he earned ${c} in commissions. "
              "Which equation models this situation, where x is the dollar amount of "
              "furniture and y is the dollar amount of appliances Marcus sold last "
              "month?",
         why="{pa}% of the x dollars of furniture is {da}x, and {pb}% of the y dollars "
             "of appliances is {db}y; together they are the ${c} in commissions."),
    dict(mode="weight", xv="x", yv="y", pa=(10, 17), pb=(18, 25), c=(100, 900, 5),
         other="ingredient",
         stem="A granola recipe uses rolled oats, which are {pa}% protein by weight, "
              "and almonds, which are {pb}% protein by weight. A large batch contains "
              "{c} grams of protein from these two ingredients. If x is the number of "
              "grams of oats and y is the number of grams of almonds in the batch, "
              "which equation represents this situation?",
         why="{pa}% of x grams of oats is {da}x grams of protein, and {pb}% of y grams "
             "of almonds is {db}y grams, so the two make up the {c} grams."),
    dict(mode="weight", xv="x", yv="y", pa=(50, 90), pb=(10, 40), c=(100, 3000, 10),
         other="grade of scrap",
         stem="Grade A scrap metal is {pa}% copper by weight, and grade B scrap metal "
              "is {pb}% copper by weight. A recycling plant processes x kilograms of "
              "grade A scrap and y kilograms of grade B scrap, which together contain "
              "{c} kilograms of copper. Which equation represents this situation?",
         why="{pa}% of the x kilograms of grade A is {da}x kilograms of copper, and "
             "{pb}% of the y kilograms of grade B is {db}y, so the two add to {c}."),
    # mixture: the two parts carry what the whole blend carries
    dict(mode="mixture", xv="x", yv="y", pa=(5, 40), pb=(50, 90), v=(10, 60),
         other="drink", stuff="juice", unit="liters",
         stem="To make {V} liters of a punch that is {pm}% fruit juice, a caterer mixes "
              "x liters of a drink that is {pa}% fruit juice with y liters of a drink "
              "that is {pb}% fruit juice. Which equation represents this situation?",
         why="The juice in the two drinks is {da}x and {db}y liters, and the {V} liters "
             "of punch is {pm}% juice, so the juice on each side must match."),
    dict(mode="mixture", xv="x", yv="y", pa=(20, 45), pb=(50, 70), v=(5, 50),
         other="alloy", stuff="tin", unit="kilograms",
         stem="A metalworker melts together x kilograms of an alloy that is {pa}% tin "
              "and y kilograms of an alloy that is {pb}% tin to make {V} kilograms of "
              "solder that is {pm}% tin. Which equation represents this situation?",
         why="The tin in the two alloys is {da}x and {db}y kilograms, and the {V} "
             "kilograms of solder is {pm}% tin, so the tin on each side must match."),
    # growth: each group grows by its own percentage, the whole by a third
    dict(mode="growth", xv="f", yv="n", pa=(4, 40), pb=(4, 40), v=(2000, 20000),
         g1="fiction books", g2="nonfiction books",
         stem="In {y0}, a library's collection had {V} books, each either fiction or "
              "nonfiction. By {y1}, the number of fiction books had grown by about "
              "{pa}% and the number of nonfiction books had grown by about {pb}%, so "
              "the whole collection had grown by about {pm}%. Which equation best "
              "represents this situation, where f is the number of fiction books and n "
              "is the number of nonfiction books in the collection in {y0}?",
         why="Growth of {pa}% multiplies the fiction books by {da}, and {pb}% "
             "multiplies the nonfiction books by {db}; the {V} books as a whole grew "
             "by {pm}%."),
    dict(mode="growth", xv="c", yv="s", pa=(4, 60), pb=(4, 60), v=(80, 900),
         g1="cattle", g2="sheep",
         stem="A farm raises only cattle and sheep. Over a ten-year period, the number "
              "of cattle on the farm rose by approximately {pa}%, the number of sheep "
              "rose by approximately {pb}%, and the farm's total of {V} animals rose by "
              "approximately {pm}%. Which equation best represents this situation, "
              "where c and s are the numbers of cattle and sheep on the farm at the "
              "start of the period?",
         why="A rise of {pa}% multiplies the cattle by {da}, and {pb}% multiplies the "
             "sheep by {db}; the {V} animals as a whole rose by {pm}%."),
]


def model_percent_alt1(rng: random.Random, seed: int, *, ctx=None) -> Item:
    """A percentage of each of two quantities, adding to a stated amount."""
    i = rng.randrange(len(PERCENTS)) if ctx is None else ctx
    d = PERCENTS[i]
    mode, xv, yv = d["mode"], d["xv"], d["yv"]
    pa, pb = _rand(rng, d["pa"]), _rand(rng, d["pb"])
    if pa == pb:
        raise ItemError("the two percentages must differ")
    da, db = Q(pa, 100), Q(pb, 100)
    if mode == "growth":
        da, db = 1 + da, 1 + db
    pm = V = None

    if mode == "weight":
        C = q(rng.randrange(*d["c"]))
        rhs = numtext(C)
        rsig = sig("plain", C)
        stem = d["stem"].format(pa=pa, pb=pb, c=numtext(C))
    else:
        V = q(_rand(rng, d["v"]))
        lo, hi = min(pa, pb), max(pa, pb)
        if hi - lo < 3:
            raise ItemError("the two strengths must be far enough apart to blend")
        pm = rng.randint(lo + 1, hi - 1)
        if mode == "mixture":
            dm = Q(pm, 100)
            rhs = f"({dec(dm)})({numtext(V)})"
            rsig = sig("prod", dm, V)
            C = dm * V
            stem = d["stem"].format(pa=pa, pb=pb, pm=pm, V=numtext(V))
        else:
            dm = 1 + Q(pm, 100)
            rhs = f"{numtext(V)}({dec(dm)})"
            rsig = sig("scaled", V, dm)
            C = dm * V
            y0 = rng.randrange(1995, 2014)
            y1 = y0 + rng.choice([5, 10])
            stem = d["stem"].format(pa=pa, pb=pb, pm=pm, V=numtext(V), y0=y0, y1=y1)

    key = std_text(da, db, C, xv, yv, "dec", None, None, rhs)
    ks = sig("p", da, db) + rsig

    def built(u, v, r, rs):
        return (std_text(u, v, C, xv, yv, "dec", None, None, r), sig("p", u, v) + rs)

    if mode == "weight":
        o = d["other"]
        wrong = [Mis(f"attached each percentage to the other {o}",
                     built(db, da, rhs, rsig)),
                 Mis("used the percentages as whole numbers instead of as decimals",
                     built(pa, pb, rhs, rsig)),
                 Mis(f"used the percentages as whole numbers and attached each to the "
                     f"other {o}", built(pb, pa, rhs, rsig))]
    elif mode == "mixture":
        o, s, u = d["other"], d["stuff"], d["unit"]
        plain, psig = numtext(V), sig("plain", V)
        wrong = [Mis(f"attached each percentage to the other {o}",
                     built(db, da, rhs, rsig)),
                 Mis(f"set the {s} equal to the whole {numtext(V)} {u} rather than to "
                     f"the {s} in it", built(da, db, plain, psig)),
                 Mis(f"attached each percentage to the other {o} and set the {s} equal "
                     f"to the whole mixture", built(db, da, plain, psig))]
    else:
        g1, g2 = d["g1"], d["g2"]
        dm = 1 + Q(pm, 100)
        rhs_a = f"{numtext(V)}({dec(db)})"
        sig_a = sig("scaled", V, db)
        wrong = [Mis(f"used the overall growth factor on the {g2} and their own factor "
                     f"on the right-hand side", built(da, dm, rhs_a, sig_a)),
                 # trap name corrected (meeting 2026-12-07 task 5): the right-hand
                 # side carries the second group's factor too, as option one's does
                 Mis(f"used the overall growth factor on the {g1}, the bare percentage "
                     f"increase on the {g2}, and the growth factor of the {g2} on "
                     f"the right-hand side",
                     built(dm, Q(pb, 100), rhs_a, sig_a)),
                 Mis("attached each growth factor to the other group",
                     built(db, da, rhs, rsig))]
    wrong = [m for m in wrong if m.value[0] != key]
    P = {"kind": "le2_percent_alt1", "ctx": i, "mode": mode, "pa": pa, "pb": pb,
         "c": [q(C).numerator, q(C).denominator]}
    if mode != "weight":
        P["pm"] = pm
        P["v"] = [q(V).numerator, q(V).denominator]
    why = d["why"].format(pa=pa, pb=pb, pm=pm, c=numtext(C) if mode == "weight" else "",
                          da=dec(da), db=dec(db), V=numtext(V) if V is not None else "")
    return text_item("le2.model_percent_alt1", "a percentage model", "easy", seed, stem,
                     key, ks, wrong, rng, P, why)
