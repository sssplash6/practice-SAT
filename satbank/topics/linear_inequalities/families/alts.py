"""New wording for seven older templates (math wave m1, work item A).

Each `<name>_alt1` here asks the same mathematics as its parent and keeps the
parent's misconception pool, under new situations and new sentence frames. The
parents are untouched: nothing here edits a pool, a frame or a helper an older
template calls, and every list a draw picks from is this file's own, so no
older template's rng stream can move. The kit helpers are imported and called
as they are.

Each scene carries its own number ranges, so a taxi ride, a soccer field and a
memory card are each sized like the real thing. Each pool is named ({key:
Mis}), so a caller can name the three it wants with `wrongs=`.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from .bands import _denom, _matched, _span
from .kit import (MINUS, Q, band, dec, mixed, num, plural, rel, sent, term,
                  text_choices, value_choices)

__all__ = ["budget_max_alt", "pair_max_alt", "perimeter_limit_alt",
           "triangle_third_side_alt", "range_solve_alt",
           "allowable_dimension_alt", "band_scale_alt"]

ALT_WHO = ["Priya", "Luis", "Jordan", "Amara", "Mateo", "Hana", "Tobias",
           "Leila", "Darnell", "Sofia"]


def _pick(pool: dict, wrongs, rng: random.Random) -> list:
    """The pool's mistakes in the order they are tried: the caller's, or shuffled."""
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return [pool[w] for w in wrongs]
    keys = list(pool)
    rng.shuffle(keys)
    return [pool[k] for k in keys]


# ------------------------------------------------- ineq.budget_max_grid_alt1

BUDGET_SCENES = {
    "taxi": dict(
        fee=(3, 7), price=(2, 4), count=(4, 20), feeword="starting charge",
        units="miles", per="mile",
        stem="A taxi charges ${fee} to start a ride plus ${price} for each "
             "mile driven. {who} has at most ${budget} to spend on one ride. "
             "What is the greatest whole number of miles {who} can ride?"),
    "climbing": dict(
        fee=(20, 50, 5), price=(8, 16), count=(5, 20), feeword="joining fee",
        units="visits", per="visit",
        stem="Membership at a climbing gym costs ${fee} to join and ${price} "
             "for each visit. If {who} spends no more than ${budget} in all, "
             "what is the greatest number of visits {who} can make?"),
    "posters": dict(
        fee=(10, 26), price=(3, 10), count=(10, 40), feeword="setup fee",
        units="posters", per="poster",
        stem="The yearbook club has ${budget} to spend on posters. A print "
             "shop charges a setup fee of ${fee} for the order plus ${price} "
             "for each poster. What is the greatest number of posters the "
             "club can order?"),
    "compost": dict(
        fee=(5, 16), price=(4, 10), count=(4, 15), feeword="delivery charge",
        units="bags", per="bag",
        stem="A community garden sells compost for ${price} per bag and adds "
             "a delivery charge of ${fee} to each order. {who} will spend no "
             "more than ${budget} on one order, including delivery. What is "
             "the maximum number of bags of compost {who} can buy?"),
    "art_show": dict(
        fee=(20, 45, 5), price=(10, 26), count=(3, 12), feeword="entry fee",
        units="paintings", per="painting",
        stem="To take part in a juried art show, an artist pays an entry fee "
             "of ${fee} plus a hanging fee of ${price} for each painting "
             "shown. {who} has budgeted at most ${budget} for the show. What "
             "is the greatest number of paintings {who} can enter?"),
    "test_kits": dict(
        fee=(10, 31), price=(6, 16), count=(20, 60), feeword="shipping charge",
        units="test kits", per="test kit",
        stem="A clinic is ordering test kits that cost ${price} each. The "
             "supplier adds a shipping charge of ${fee} to every order. If "
             "the clinic's budget for the order is ${budget}, what is the "
             "greatest number of test kits it can order?"),
    "tractor": dict(
        fee=(40, 85, 5), price=(35, 75, 5), count=(3, 12),
        feeword="delivery fee", units="hours", per="hour",
        stem="Renting a tractor from an equipment yard costs ${price} per hour "
             "plus a delivery fee of ${fee}. A farmer can spend at most ${budget} "
             "on the rental. What is the greatest whole number of hours the "
             "farmer can rent the tractor?"),
    "phone": dict(
        fee=(15, 31), price=(5, 16), count=(2, 10), feeword="monthly charge",
        units="gigabytes", per="gigabyte",
        stem="A cell phone plan costs ${fee} per month plus ${price} for each "
             "gigabyte of data used. {who} wants the monthly bill to be no "
             "more than ${budget}. What is the greatest whole number of "
             "gigabytes of data {who} can use in a month?"),
    "printer": dict(
        fee=(5, 16), price=(2, 7), count=(3, 15), feeword="setup fee",
        units="hours", per="hour",
        stem="A university lab charges ${fee} to set up a 3D printing job and "
             "${price} for each hour the printer runs. {who}'s budget for one "
             "job is ${budget}. For how many whole hours, at most, can the job "
             "run?"),
}


def _between(rng: random.Random, spec) -> int:
    """A list is a choice; (lo, hi) is inclusive; (lo, stop, step) is a range."""
    if isinstance(spec, list):
        return rng.choice(spec)
    if len(spec) == 3:
        return rng.randrange(*spec)
    return rng.randint(spec[0], spec[1])


def budget_max_alt(rng: random.Random, seed: int, *, scene=None, fee=None,
                   price=None, budget=None, who=None, wrongs=None) -> Item:
    """fee + price·n ≤ budget, the greatest whole n (parent: budget_max)."""
    scene = scene or rng.choice(list(BUDGET_SCENES))
    d = BUDGET_SCENES[scene]
    price = int(price if price is not None else _between(rng, d["price"]))
    fee = int(fee if fee is not None else _between(rng, d["fee"]))
    if budget is None:
        count = _between(rng, d["count"])
        budget = fee + price * count + rng.randrange(price)
    budget = int(budget)
    count = (budget - fee) // price
    if price <= 0 or count < 1:
        raise ItemError("the budget has to cover the fee and at least one unit")
    key = E(count)
    who = who or rng.choice(ALT_WHO)
    pool = {
        "no_fee": Mis(f"ignored the {d['feeword']}", E(budget // price)),
        "round_up": Mis(f"rounded the number of affordable {d['units']} up",
                        E(count + 1)),
        "no_divide": Mis(f"subtracted the {d['feeword']} but did not divide by "
                         f"the price per {d['per']}", E(budget - fee)),
    }
    stem = sent(d["stem"].format(fee=num(fee), price=num(price),
                                 budget=num(budget), who=who))
    rationale = (f"After the {d['feeword']}, ${num(budget - fee)} remains. "
                 f"Dividing by ${num(price)} per {d['per']} and rounding down "
                 f"gives {count}.")
    return Item(
        "ineq.budget_max_grid_alt1", "integer solutions to inequalities",
        "easy", seed, stem, "spr", key, key.gridin(), rationale,
        params={"kind": "ineq_supply_budget_alt1", "price": price, "fee": fee,
                "budget": budget, "scene": scene},
        spr_mistakes=gridin_mistakes(key, _pick(pool, wrongs, rng)),
    )


# ------------------------------------------------------ ineq.pair_max_alt1

PAIR_SCENES = {
    "elevator": dict(
        w1=(30, 60, 5), w2=(65, 125, 5), least=(8, 20), cap=(600, 2000, 50),
        units="pounds", things="crates", bigs="heavier crates",
        lim="weight limit", bigamt="weight of a heavier crate", amts="weights",
        stem="A freight elevator carries crates that weigh either {w1} pounds "
             "or {w2} pounds. Each load must include at least {least} crates, "
             "and the total weight of a load can be no more than {cap} pounds. "
             "What is the greatest number of {w2}-pound crates that can be in "
             "one load?"),
    "calculators": dict(
        w1=(10, 22), w2=(80, 125, 5), least=(20, 35), cap=(900, 3000, 50),
        units="dollars", things="calculators", bigs="graphing calculators",
        lim="budget", bigamt="price of a graphing calculator", amts="prices",
        stem="A school must buy at least {least} calculators for a classroom. "
             "Basic calculators cost ${w1} each, and graphing calculators cost "
             "${w2} each. If the school can spend at most ${cap}, what is the "
             "maximum number of graphing calculators it can buy?"),
    "quiz": dict(
        w1=(1, 3), w2=(4, 9), least=(15, 30), cap=(40, 95, 5),
        units="minutes", things="questions", bigs="free-response questions",
        lim="time limit", bigamt="time for a free-response question",
        amts="times",
        stem="Ms. Okafor is writing a test with at least {least} questions. "
             "Each multiple-choice question is expected to take {w1} {w1unit}, "
             "and each free-response question is expected to take {w2} "
             "minutes. The test must take no more than {cap} minutes. What is "
             "the greatest number of free-response questions the test can "
             "include?"),
    "fruit": dict(
        w1=(30, 46, 5), w2=(90, 115, 5), least=(8, 16), cap=(500, 1500, 10),
        units="calories", things="pieces of fruit", bigs="bananas",
        lim="calorie limit", bigamt="calories in a banana", amts="calorie counts",
        stem="A nutritionist is preparing a fruit plate with at least {least} "
             "pieces of fruit, using only clementines, at {w1} calories each, "
             "and bananas, at {w2} calories each. The plate can have at most "
             "{cap} calories. What is the greatest number of bananas the plate "
             "can include?"),
    "orchard": dict(
        w1=(15, 26), w2=(40, 85, 5), least=(20, 50), cap=(1000, 4000, 50),
        units="square meters", things="trees", bigs="walnut trees",
        lim="area of the plot", bigamt="area a walnut tree needs",
        amts="areas",
        stem="A farmer plans to plant at least {least} trees on a plot of "
             "{cap} square meters. Each peach tree needs {w1} square meters of "
             "space, and each walnut tree needs {w2} square meters. What is the "
             "greatest number of walnut trees the farmer can plant?"),
    "gallery": dict(
        w1=(2, 4), w2=(5, 9), least=(8, 15), cap=(40, 100),
        units="feet", things="paintings", bigs="large paintings",
        lim="length of the wall", bigamt="space a large painting needs",
        amts="amounts of wall space",
        stem="A gallery will hang at least {least} paintings along a wall that "
             "is {cap} feet long. Each small painting needs {w1} feet of wall "
             "space, and each large painting needs {w2} feet. What is the "
             "greatest number of large paintings that can be hung on the wall?"),
    "camera": dict(
        w1=(4, 11), w2=(60, 210, 10), least=(30, 80), cap=(1000, 6000, 100),
        units="megabytes", things="files", bigs="video clips",
        lim="free space", bigamt="size of a video clip", amts="file sizes",
        stem="A researcher needs to save at least {least} files from a "
             "wildlife camera onto a memory card with {cap} megabytes (MB) of "
             "free space. Each file is either a photo that uses {w1} MB or a "
             "video clip that uses {w2} MB. What is the greatest number of "
             "video clips that can be among the files saved?"),
    "sprints": dict(
        w1=[100, 150, 200], w2=[300, 400, 600], least=(8, 16), cap=(1500, 5000, 100),
        units="meters", things="sprints", bigs="longer sprints",
        lim="distance limit", bigamt="length of a longer sprint",
        amts="lengths",
        stem="A track coach is planning a workout of at least {least} sprints. "
             "Each sprint is either {w1} meters or {w2} meters long, and the "
             "total distance of the sprints can be at most {cap} meters. What "
             "is the greatest number of {w2}-meter sprints the workout can "
             "include?"),
    # Bluebook t8.m1.21: prices with cents, typed in as a grid-in
    "candles": dict(
        w1=(350, 600, 10), w2=(900, 1400, 10), least=(100, 300, 10),
        cap=(1500, 4000, 100), cents=True, fmt="spr",
        units="dollars", things="candles", bigs="large candles",
        lim="budget", bigamt="price of a large candle", amts="prices",
        stem="A small business owner budgets ${cap} to purchase candles. The "
             "owner must purchase a minimum of {least} candles to maintain the "
             "discounted pricing. If the owner pays ${w1} per candle to "
             "purchase small candles and ${w2} per candle to purchase large "
             "candles, what is the maximum number of large candles the owner "
             "can purchase to stay within the budget and maintain the "
             "discounted pricing?"),
}


def pair_max_alt(rng: random.Random, seed: int, *, scene=None, w1=None, w2=None,
                 least=None, cap=None, fmt=None, wrongs=None) -> Item:
    """At least `least` items of two sizes under a cap: most of the larger
    (parent: pair_max)."""
    scene = scene or rng.choice(list(PAIR_SCENES))
    d = PAIR_SCENES[scene]
    unit = 100 if d.get("cents") else 1
    w1 = Q(w1) if w1 is not None else Q(_between(rng, d["w1"]), unit)
    w2 = Q(w2) if w2 is not None else Q(_between(rng, d["w2"]), unit)
    least = int(least if least is not None else _between(rng, d["least"]))
    cap = Q(cap if cap is not None else _between(rng, d["cap"]))
    if w2 <= w1:
        raise ItemError("the second kind has to be the larger one")
    if cap <= w1 * least:
        raise ItemError("the smallest possible total already breaks the cap")
    key = min(math.floor((cap - w1 * least) / (w2 - w1)), least)
    if key < 2 or key >= least:
        raise ItemError("the cap has to bite before the count does")
    ex = E(key)
    bigs, lim = d["bigs"], d["lim"]
    # an exact quotient leaves nothing to round: one more is then simply past
    # the limit, and one fewer is what "at most" read as "less than" gives
    exact = ((cap - w1 * least) / (w2 - w1)).denominator == 1
    pool = {
        "round_up": Mis(f"included one more of the {bigs} than the {lim} "
                        f"allows" if exact else
                        f"rounded the number of {bigs} up instead of down",
                        E(key + 1)),
        "one_short": Mis(f"kept the total strictly under the {lim} instead "
                         f"of allowing it to equal the {lim}" if exact
                         else f"stopped one short of the number of {bigs} the "
                         f"{lim} allows", E(key - 1)),
        "whole_cap": Mis(f"divided the whole {lim} by the {d['bigamt']} and "
                         f"ignored the least number of {d['things']}",
                         E(math.floor(cap / w2))),
        "left_over": Mis(f"divided what was left of the {lim} by the "
                         f"{d['bigamt']} rather than by the difference between "
                         f"the two {d['amts']}",
                         E(math.floor((cap - w1 * least) / w2))),
    }
    price = (lambda v: f"{float(v):,.2f}") if d.get("cents") else num
    stem = sent(d["stem"].format(w1=price(w1), w2=price(w2), least=num(least),
                                 cap=num(cap), w1unit=plural(w1, "minute")))
    units = d["units"]
    amount = ((lambda v: f"${float(v):,.2f}") if d.get("cents") else
              (lambda v: f"{num(v)} {units}"))
    rationale = (f"With all {num(least)} {d['things']} of the smaller kind, the "
                 f"total is {amount(w1 * least)}, and each one switched to the "
                 f"larger kind adds {amount(w2 - w1)}. The {lim} leaves "
                 f"{amount(cap - w1 * least)} for switching, so at most "
                 f"{num(key)} can be {bigs}.")
    P = {"kind": "ineq_pair_max_alt1", "w1": [w1.numerator, w1.denominator],
         "w2": [w2.numerator, w2.denominator], "least": least,
         "cap": [cap.numerator, cap.denominator], "scene": scene}
    fmt = fmt or d.get("fmt", "mcq")
    if fmt == "spr":
        return Item("ineq.pair_max_alt1", "the most of one kind under two "
                    "constraints", "medium", seed, stem, "spr", ex, ex.gridin(),
                    rationale, params=P,
                    spr_mistakes=gridin_mistakes(ex, _pick(pool, wrongs, rng)))
    ch, tex, wh, letter = value_choices(ex, _pick(pool, wrongs, rng), rng)
    return Item("ineq.pair_max_alt1", "the most of one kind under two "
                "constraints", "medium", seed, stem, "mcq", ex, letter,
                rationale, ch, wh, tex, params=P)


# ---------------------------------------------- ineq.perimeter_limit_grid_alt1

PERIMETER_SCENES = {
    "garden": dict(
        d=(2, 8), w=(4, 15), unit="feet",
        stem="A gardener has at most {limit} feet of fencing to enclose a "
             "rectangular vegetable bed. The length of the bed will be {d} "
             "feet more than its width. If the width is a whole number of "
             "feet, what is the greatest possible width of the bed, in feet?"),
    "canvas": dict(
        d=(4, 12), w=(10, 30), unit="inches",
        stem="An artist will frame a rectangular canvas using no more than "
             "{limit} inches of molding around its edges. The canvas is {d} "
             "inches longer than it is wide. What is the greatest width, in "
             "whole inches, the canvas can have?"),
    "soccer": dict(
        d=(10, 31), w=(25, 50), unit="yards",
        stem="A youth soccer league is laying out a rectangular practice field "
             "that is {d} yards longer than it is wide. The league has enough "
             "chalk to mark at most {limit} yards of boundary line around the "
             "field. What is the greatest whole number of yards wide the field "
             "can be?"),
    "pen": dict(
        d=(3, 15), w=(10, 40), unit="meters",
        stem="A rancher is building a rectangular pen. Its length must be {d} "
             "meters greater than its width, and the rancher has no more than "
             "{limit} meters of fencing for the pen. If the width is a whole "
             "number of meters, what is the greatest possible width, in "
             "meters?"),
    "wire": dict(
        d=(2, 8), w=(5, 20), unit="centimeters",
        stem="In a physics lab, a student bends a piece of wire into a "
             "rectangle whose length is {d} centimeters more than its width. "
             "The perimeter of the rectangle can be no more than the length "
             "of the wire, which is {limit} centimeters. What is the greatest "
             "integer width, in centimeters, the rectangle can have?"),
    "banner": dict(
        d=(2, 6), w=(2, 8), unit="feet",
        stem="Students are trimming all four edges of a rectangular banner "
             "with ribbon. The banner is {d} feet longer than it is wide, and "
             "the students have {limit} feet of ribbon. What is the greatest "
             "whole-number width, in feet, of a banner they can trim all the "
             "way around?"),
    "patio": dict(
        d=(2, 10), w=(8, 20), unit="feet",
        stem="A contractor is building a rectangular patio with edging stones "
             "around its perimeter. The patio's length must exceed its width "
             "by {d} feet, and the perimeter can be at most {limit} feet. What "
             "is the greatest whole number of feet the patio's width can be?"),
    "swim": dict(
        d=(5, 20), w=(10, 30), unit="meters",
        stem="A safety rope will run around the edge of a rectangular swimming "
             "area at a lake. The swimming area is {d} meters longer than it "
             "is wide, and the rope is {limit} meters long. What is the "
             "greatest whole-number width, in meters, the swimming area can "
             "have?"),
}


def perimeter_limit_alt(rng: random.Random, seed: int, *, scene=None,
                        difference=None, limit=None, wrongs=None) -> Item:
    """2w + 2(w + d) ≤ limit, the greatest whole w (parent: perimeter_limit)."""
    scene = scene or rng.choice(list(PERIMETER_SCENES))
    s = PERIMETER_SCENES[scene]
    difference = int(difference if difference is not None
                     else _between(rng, s["d"]))
    if limit is None:
        limit = 4 * _between(rng, s["w"]) + 2 * difference + rng.randint(0, 3)
    limit = int(limit)
    max_width = (limit - 2 * difference) // 4
    if max_width < 1:
        raise ItemError("no whole width fits under that perimeter")
    key = E(max_width)
    pool = {
        "one_pair": Mis("forgot to count both pairs of sides",
                        E((limit - difference) // 2)),
        "no_extra": Mis("ignored the extra length of each longer side",
                        E(limit // 4)),
        "round_up": Mis("rounded the greatest whole-number width up",
                        E(max_width + 1)),
    }
    stem = sent(s["stem"].format(limit=num(limit), d=num(difference)))
    unit = s["unit"]
    rationale = (f"With width w, the perimeter is 2w + 2(w + {difference}) = "
                 f"4w + {2 * difference}. Solving 4w + {2 * difference} ≤ "
                 f"{num(limit)} gives w ≤ {dec(Q(limit - 2 * difference, 4))}, "
                 f"so the greatest whole-number width is {max_width} {unit}.")
    return Item(
        "ineq.perimeter_limit_grid_alt1", "geometric inequalities", "medium",
        seed, stem, "spr", key, key.gridin(), rationale,
        params={"kind": "ineq_supply_perimeter_alt1", "difference": difference,
                "limit": limit, "scene": scene},
        spr_mistakes=gridin_mistakes(key, _pick(pool, wrongs, rng)),
    )


# -------------------------------------------- ineq.triangle_third_side_alt1

TRIANGLE_SCENES = {
    "towns": dict(
        side=(4, 40), var="d",
        stem="Three towns, Alden, Brook, and Carver, do not lie on one "
             "straight line. The straight-line distance from Alden to Brook "
             "is {a} miles, and the straight-line distance from Brook to "
             "Carver is {b} miles. Which inequality represents the possible "
             "straight-line distances d, in miles, from Alden to Carver?"),
    "garden": dict(
        side=(3, 12), var="x",
        stem="A volunteer is building a triangular raised garden bed from "
             "three boards. Two of the boards are {a} feet and {b} feet long. "
             "Which inequality gives the possible lengths x, in feet, of the "
             "third board?"),
    "sculpture": dict(
        side=(6, 48), var="r",
        stem="A sculptor welds three steel rods end to end to make a "
             "triangle. Two of the rods are {a} inches and {b} inches long. "
             "Which of the following describes all possible lengths r, in "
             "inches, of the third rod?"),
    "truss": dict(
        side=(6, 30), var="L",
        stem="A triangular roof truss is made of three beams joined at their "
             "ends. In any triangle, each side must be shorter than the sum "
             "of the other two sides. If two of the beams are {a} feet and "
             "{b} feet long, which inequality represents the possible "
             "lengths L, in feet, of the third beam?"),
    "players": dict(
        side=(5, 40), var="y",
        stem="During a passing drill, three soccer players stand so that they "
             "are not all in a line. Player A is {a} yards from player B, and "
             "player B is {b} yards from player C. Which inequality represents "
             "all possible distances y, in yards, between player A and player "
             "C?"),
    "hiker": dict(
        side=(2, 15), var="k",
        stem="A hiker walks {a} kilometers in a straight line from a campsite "
             "to a lake, then turns and walks {b} kilometers in a straight "
             "line to a fire tower. The campsite, the lake, and the tower are "
             "not on one straight line. Which inequality represents the "
             "possible straight-line distances k, in kilometers, from the "
             "campsite to the fire tower?"),
    "survey": dict(
        side=(20, 90), var="s",
        stem="A surveyor marks three landmarks that form the corners of a "
             "triangle. Two sides of the triangle measure {a} meters and {b} "
             "meters. Which inequality represents all possible lengths s, in "
             "meters, of the third side?"),
    "straws": dict(
        side=(3, 25), var="c",
        stem="For a geometry project, a student cuts straws to build a "
             "triangle. Two of the straws are {a} centimeters and {b} "
             "centimeters long. Which inequality represents the possible "
             "lengths c, in centimeters, of a third straw that would complete "
             "the triangle?"),
}


def triangle_third_side_alt(rng: random.Random, seed: int, *, scene=None, a=None,
                            b=None, wrongs=None) -> Item:
    """|a − b| < third < a + b (parent: triangle_third_side)."""
    scene = scene or rng.choice(list(TRIANGLE_SCENES))
    s = TRIANGLE_SCENES[scene]
    var = s["var"]
    a = int(a if a is not None else _between(rng, s["side"]))
    b = int(b if b is not None else _between(rng, s["side"]))
    if a == b:
        raise ItemError("equal sides give a lower bound of zero")
    lo, hi = abs(a - b), a + b
    key = band(num(lo), "<", var, "<", num(hi))
    pool = {
        "sum_only": Mis("used only the sum of the two sides and left out the "
                        "lower bound", rel(var, "<", num(hi))),
        "reversed": Mis("reversed the one bound that was found",
                        rel(var, ">", num(hi))),
        "outside": Mis("took the values outside the two bounds instead of "
                       "between them",
                       f"{rel(var, '<', num(lo))} or {rel(var, '>', num(hi))}"),
        "diff_only": Mis("used the difference of the two sides as the only "
                         "bound", rel(var, ">", num(lo))),
    }
    stem = sent(s["stem"].format(a=num(a), b=num(b)))
    P = {"kind": "ineq_triangle_alt1", "a": float(a), "b": float(b),
         "var": var, "scene": scene}
    rationale = (f"The third side has to be shorter than {num(a)} + {num(b)} "
                 f"and longer than the difference {num(lo)}, since the two "
                 f"shorter sides together must still beat the longest, so "
                 f"{key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.triangle_third_side_alt1", "a bound from the triangle "
                "inequality", "hard", seed, stem, "mcq", E(0), letter,
                rationale, ch, wh, list(ch), params=P)


# ------------------------------------------------------ ineq.range_solve_alt1

RANGE_SCENES = {
    "author": dict(
        pct=(8, 10, 12, 15), var="b", baseword="advance",
        rateword="royalty rate",
        stem="An author is paid an advance of x dollars for a new book plus "
             "royalties of {pct}% of the book's total sales, {var} dollars. "
             "The publisher expects the author's total payment for the book to "
             "be at least {k1} times and at most {k2} times the advance. Which "
             "inequality represents all values of {var} for which this "
             "expectation is met?"),
    "band": dict(
        pct=(10, 15, 20, 25), var="t", baseword="guaranteed fee",
        rateword="share of ticket sales",
        stem="A band is paid a guaranteed fee of x dollars for a concert, plus "
             "{pct}% of the concert's ticket sales, {var} dollars. The band's "
             "manager wants the band's total pay for the concert to be at "
             "least {k1} times and at most {k2} times the guaranteed fee. "
             "Which inequality gives all possible values of {var} that meet "
             "this goal?"),
    "coop": dict(
        pct=(10, 12, 15, 20), var="v", baseword="fixed payment",
        rateword="cooperative's percentage",
        stem="Each season, a farmer receives a fixed payment of x dollars from "
             "a cooperative, plus {pct}% of the value {var}, in dollars, of the "
             "crops the cooperative sells for the farmer. For the farmer's "
             "total income this season to be at least {k1} times and at most "
             "{k2} times the fixed payment, which inequality must {var} "
             "satisfy?"),
    "food_bank": dict(
        pct=(20, 25, 40, 50), var="a", baseword="grant",
        rateword="share of the auction money",
        stem="A food bank receives a grant of x dollars and also keeps {pct}% "
             "of the money raised at its yearly auction, {var} dollars. The "
             "food bank's plan calls for the total from these two sources to "
             "be at least {k1} times and at most {k2} times the grant. Which "
             "inequality represents all possible amounts {var} that fit this "
             "plan?"),
    "agent": dict(
        pct=(4, 5, 8, 10), var="e", baseword="fixed fee",
        rateword="agent's percentage",
        stem="A sports agent charges a client a fixed yearly fee of x dollars "
             "plus {pct}% of the client's endorsement earnings, {var} dollars. "
             "The agent projects that the total the client pays this year "
             "will be at least {k1} times and at most {k2} times the fixed "
             "fee. Which inequality represents all values of {var} that agree "
             "with this projection?"),
    "lab": dict(
        pct=(5, 8, 10, 12), var="c", baseword="fixed grant",
        rateword="percentage of contract value",
        stem="A research lab's yearly budget is a fixed grant of x dollars "
             "plus {pct}% of the value {var}, in dollars, of the testing "
             "contracts the lab completes. The lab director wants the budget "
             "to be at least {k1} times and at most {k2} times the fixed "
             "grant. Which inequality represents all values of {var} that "
             "meet this target?"),
    "app": dict(
        pct=(10, 15, 20, 25), var="r", baseword="retainer",
        rateword="share of the revenue",
        stem="A software developer is paid a monthly retainer of x dollars "
             "plus {pct}% of the revenue, {var} dollars, from an app the "
             "developer built. The developer is aiming for a monthly total of "
             "at least {k1} times and at most {k2} times the retainer. Which "
             "inequality represents all possible values of {var} that reach "
             "this aim?"),
    "server": dict(
        pct=(15, 18, 20), var="f", baseword="base pay",
        rateword="tip rate",
        stem="A restaurant server's weekly earnings are a base pay of x "
             "dollars plus tips equal to {pct}% of the food sales, {var} "
             "dollars, at the server's tables. The manager estimates that the "
             "server's weekly earnings will be at least {k1} times and at most "
             "{k2} times the base pay. Which inequality represents the values "
             "of {var} that fit this estimate?"),
}


def range_solve_alt(rng: random.Random, seed: int, *, scene=None, pct=None,
                    k1=None, k2=None, wrongs=None) -> Item:
    """x + rate·s held between k1·x and k2·x; the band on s (parent: range_solve)."""
    scene = scene or rng.choice(list(RANGE_SCENES))
    s = RANGE_SCENES[scene]
    base, var = "x", s["var"]
    pct = int(pct if pct is not None else rng.choice(s["pct"]))
    rate = Q(pct, 100)
    k1 = Q(k1 if k1 is not None else rng.randint(2, 5))
    k2 = Q(k2 if k2 is not None else rng.randint(3, 7))
    if k2 <= k1 or k1 < 2:
        raise ItemError("the target has to be a band above the fixed amount")
    lo, hi = k1 - 1, k2 - 1
    r = dec(rate)

    def over(n) -> str:
        return f"({num(n)}/{r}){base}"

    bw, rw = s["baseword"], s["rateword"]
    key = band(over(lo), "<=", var, "<=", over(hi))
    pool = {
        "no_divide": Mis(f"forgot to divide by the {rw}",
                         band(term(lo, base), "<=", var, "<=",
                              term(hi, base))),
        "multiples": Mis(f"used the two multiples of the {bw} as the bounds "
                         f"on {var}",
                         band(term(k1, base), "<=", var, "<=",
                              term(k2, base))),
        "no_subtract": Mis(f"did not subtract the {bw} before dividing by the "
                           f"{rw}", band(over(k1), "<=", var, "<=", over(k2))),
        "one_end": Mis(f"subtracted the {bw} from only the upper bound",
                       band(over(k1), "<=", var, "<=", over(hi))),
    }
    stem = sent(s["stem"].format(pct=num(pct), k1=num(k1), k2=num(k2), var=var))
    P = {"kind": "ineq_range_solve_alt1", "rate": [rate.numerator,
                                                   rate.denominator],
         "k1": float(k1), "k2": float(k2), "base": base, "var": var,
         "scene": scene}
    rationale = (f"The total is {base} + {r}{var}, and holding that between "
                 f"{term(k1, base)} and {term(k2, base)} leaves "
                 f"{term(lo, base)} ≤ {r}{var} ≤ {term(hi, base)}; dividing by "
                 f"{r}, which is positive, keeps the directions, so {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.range_solve_alt1", "solving a compound inequality",
                "hard", seed, stem, "mcq", E(0), letter, rationale, ch, wh,
                list(ch), params=P)


# ---------------------------------------------- ineq.allowable_dimension_alt1

DIMENSION_SCENES = {
    "quilt": dict(
        cap=(240, 400, 5), extra=(8, 24, 2), factors=(Q(5, 4), Q(3, 2), Q(2)),
        unit="inches", var="w", extra_word="extra binding for the join",
        shape="quilt",
        stem="A quilter sews binding around the entire edge of a rectangular "
             "quilt whose length is {f} times its width. Joining the two ends "
             "of the binding uses an extra {h} inches. If the quilter has at "
             "most {cap} inches of binding, which inequality shows the "
             "allowable width {var}, in inches, of the quilt?"),
    "corral": dict(
        cap=(300, 900, 10), extra=(20, 90, 5), factors=(Q(3, 2), Q(2), Q(3)),
        unit="feet", var="w", extra_word="fencing for the loading chute",
        shape="corral",
        stem="A rancher has {cap} feet of fencing. She needs {h} feet of it "
             "for a loading chute, and she will use fencing from what is left "
             "to enclose all four sides of a rectangular corral whose length "
             "is {f} times its width. Which inequality shows the allowable "
             "width {var}, in feet, of the corral?"),
    "sign": dict(
        cap=(200, 600, 10), extra=(20, 80, 5), factors=(Q(2), Q(5, 2), Q(3),
                                                         Q(4)),
        unit="centimeters", var="w", extra_word="strip for the power connection",
        shape="sign",
        stem="An engineer is lining the edge of a rectangular sign with an LED "
             "light strip. The sign's length is {f} times its width, and an "
             "extra {h} centimeters of strip are needed to connect the lights "
             "to the power supply. If the strip can be at most {cap} "
             "centimeters long, which inequality shows the allowable width "
             "{var}, in centimeters, of the sign?"),
    "park": dict(
        cap=(1500, 4000, 100), extra=(100, 550, 50), factors=(Q(3, 2), Q(2),
                                                             Q(5, 2), Q(3)),
        unit="meters", var="w", extra_word="stretch to the finish line",
        shape="park",
        stem="A charity run goes once around the edge of a rectangular park "
             "and then continues {h} meters to the finish line. The park's "
             "length is {f} times its width, and the whole run can be no "
             "longer than {cap} meters. Which inequality shows the allowable "
             "width {var}, in meters, of the park?"),
    "frame": dict(
        cap=(80, 200, 2), extra=(4, 16, 2), factors=(Q(5, 4), Q(3, 2), Q(2)),
        unit="inches", var="w", extra_word="molding lost at the corners",
        shape="frame",
        stem="A frame maker is building a rectangular picture frame whose "
             "length is {f} times its width. Molding goes around the whole "
             "frame, and {h} inches of molding are lost when the corners are "
             "cut. If the frame maker has {cap} inches of molding, which "
             "inequality shows the allowable width {var}, in inches, of the "
             "frame?"),
    "plot": dict(
        cap=(40, 150, 2), extra=(2, 10, 1), factors=(Q(3, 2), Q(2), Q(3)),
        unit="meters", var="w", extra_word="string for tying off the ends",
        shape="plot",
        stem="A biologist marks off a rectangular study plot with string. The "
             "plot's length is {f} times its width, and {h} meters of string "
             "are needed in addition to the perimeter to tie the string to "
             "the corner stakes. With {cap} meters of string, which inequality "
             "shows the allowable width {var}, in meters, of the plot?"),
    "playground": dict(
        cap=(200, 600, 10), extra=(10, 50, 2), factors=(Q(3, 2), Q(2), Q(5, 2)),
        unit="feet", var="w", extra_word="edging for the sandbox",
        shape="playground",
        stem="Volunteers are putting edging around a rectangular playground "
             "whose length is {f} times its width. They also need {h} feet of "
             "the same edging for a sandbox. If they have no more than {cap} "
             "feet of edging, which inequality represents the allowable width "
             "{var}, in feet, of the playground?"),
    "tablecloth": dict(
        cap=(180, 400, 5), extra=(10, 40, 2), factors=(Q(3, 2), Q(2), Q(5, 2)),
        unit="inches", var="w", extra_word="trim for the bow",
        shape="tablecloth",
        stem="A tailor sews lace trim along all four edges of a rectangular "
             "tablecloth and uses another {h} inches of the trim to make a "
             "bow. The tablecloth's length is {f} times its width. If the "
             "tailor has {cap} inches of trim, which inequality shows the "
             "allowable width {var}, in inches, of the tablecloth?"),
}


def allowable_dimension_alt(rng: random.Random, seed: int, *, scene=None,
                            cap=None, height=None, factor=None,
                            wrongs=None) -> Item:
    """2(w + f·w) + extra ≤ cap; the band on w (parent: allowable_dimension)."""
    scene = scene or rng.choice(list(DIMENSION_SCENES))
    s = DIMENSION_SCENES[scene]
    var = s["var"]
    cap = int(cap if cap is not None else _between(rng, s["cap"]))
    height = int(height if height is not None else _between(rng, s["extra"]))
    factor = Q(factor if factor is not None else rng.choice(s["factors"]))
    if height >= cap or factor <= 1:
        raise ItemError("no positive width is left under that cap")
    left = Q(cap - height)
    key_v = left / (2 * (1 + factor))
    key = band("0", "<", var, "<=", mixed(key_v))
    alts = {
        "once_each": (left / (1 + factor),
                      "added the width and the length once each instead of "
                      "finding the whole perimeter"),
        "square": (left / 4, f"used four widths, as though the {s['shape']} "
                             f"were a square"),
        "width_once": (left / (1 + 2 * factor),
                       "doubled the length but counted the width only once"),
        "no_extra": (Q(cap) / (2 * (1 + factor)),
                     f"left the {s['extra_word']} out of the total altogether"),
    }
    pool = {k: Mis(why, band("0", "<", var, "<=", mixed(v)))
            for k, (v, why) in alts.items()}
    stem = sent(s["stem"].format(cap=num(cap), h=num(height), f=dec(factor),
                                 var=var))
    P = {"kind": "ineq_dimension_alt1", "cap": float(cap),
         "height": float(height),
         "factor": [factor.numerator, factor.denominator], "var": var,
         "scene": scene}
    per = dec(2 * (1 + factor))
    rationale = (f"The perimeter is 2({var} + {dec(factor)}{var}) = "
                 f"{per}{var}, so {per}{var} + {num(height)} ≤ {num(cap)}, "
                 f"leaving {var} ≤ {mixed(key_v)}; a width is positive, so "
                 f"{key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.allowable_dimension_alt1", "a dimension under a cap",
                "hard", seed, stem, "mcq", E(0), letter, rationale, ch, wh,
                list(ch), params=P)


# ------------------------------------------------------ ineq.band_scale_alt1

def _article(v) -> str:
    """'an 84-foot fence', 'a 90-minute class': the article for a number read
    aloud. Eight, eleven, eighteen and the eighty-somethings start with a
    vowel sound."""
    text = str(int(v))
    if text.startswith("8") or (text.startswith(("11", "18")) and
                                len(text) % 3 == 2):
        return "an"
    return "a"

#
# Three shapes, each with the parent's tier for that shape: a decimal band
# times a rate printed rate first (granite: easy), a whole-number band times a
# count printed band first (whale: medium), and a total divided by a band
# (parking: medium).

SCALE_ALT = {
    "seawater": dict(
        tier="easy", shape="product", order="rate_first", decimal=True,
        op="<", var="m", lo=(12, 30), gap=(2, 10), rate=(30, 41),
        per="per-liter",
        why="Each liter holds {rate} grams of salt",
        stem="A scientist collects a sample of seawater with a volume greater "
             "than {lo} liters but less than {hi} liters. Each liter of the "
             "seawater contains {rate} grams of salt. Which inequality "
             "represents this situation, where {var} is the total mass, in "
             "grams, of salt in the sample?"),
    "florist": dict(
        tier="easy", shape="product", order="rate_first", decimal=True,
        op="<", var="c", lo=(25, 60), gap=(5, 25), rate=(30, 65, 5),
        per="hourly",
        why="Each hour of work is charged at ${rate}",
        stem="A florist estimates that a large wedding order will take more "
             "than {lo} hours but less than {hi} hours to complete. The florist "
             "charges ${rate} for each hour of work. Which inequality "
             "represents the estimated labor charge {var}, in dollars, for the "
             "order?"),
    "train": dict(
        tier="easy", shape="product", order="rate_first", decimal=True,
        op="<", var="d", lo=(20, 60), gap=(3, 15), rate=(40, 75, 5),
        per="hourly",
        why="The train covers {rate} miles in each hour",
        stem="A freight train travels at an average speed of {rate} miles per "
             "hour. A dispatcher estimates that its next trip will take more "
             "than {lo} hours but less than {hi} hours. Which inequality "
             "represents the possible distance {var}, in miles, of the trip?"),
    "water": dict(
        tier="medium", shape="product", order="band_first", decimal=False,
        op="<=", var="w", lo=(5, 8), gap=(1, 4), rate=(7, 30), per="daily",
        why="Each of the {rate} days adds between {lo} and {hi} cups",
        stem="A nurse advises a patient to drink {lo} to {hi} cups of water "
             "each day. Based on this advice, which inequality represents the "
             "total number of cups of water, {var}, the patient should drink "
             "in {rate} days?"),
    "hens": dict(
        tier="medium", shape="product", order="band_first", decimal=False,
        op="<=", var="e", lo=(3, 5), gap=(1, 2), rate=(4, 20), per="weekly",
        why="Each of the {rate} weeks adds between {lo} and {hi} eggs",
        stem="On a farm, each hen lays {lo} to {hi} eggs per week. Which "
             "inequality represents the number of eggs, {var}, that one hen "
             "could lay in {rate} weeks?"),
    "cyclist": dict(
        tier="medium", shape="product", order="band_first", decimal=False,
        op="<=", var="d", lo=(15, 30), gap=(3, 15), rate=(10, 30), per="daily",
        why="Each of the {rate} days adds between {lo} and {hi} miles",
        stem="During training, a cyclist rides {lo} to {hi} miles each day. "
             "Which inequality represents the total distance {var}, in miles, "
             "the cyclist could ride in {rate} days of training?"),
    "fence": dict(
        tier="medium", shape="divide", decimal=True, op="<=", var="n",
        total="length of the fence", piece="section", pieces="sections",
        unit="feet", lo=(6, 12), gap=(1, 4), total_range=(100, 600),
        stem="{A} {rate}-foot fence will be built from sections of equal length. "
             "Each section must be at least {lo} feet and no more than {hi} "
             "feet long. Which of the following describes all possible "
             "numbers of sections, {var}, in the fence?"),
    "class": dict(
        tier="medium", shape="divide", decimal=True, op="<=", var="n",
        total="length of the class period", piece="activity",
        pieces="activities", unit="minutes", lo=(5, 15), gap=(1, 10),
        total_range=(40, 120), total_step=5,
        stem="A teacher is dividing {a} {rate}-minute class period into "
             "activities of equal length. Each activity must last at least "
             "{lo} minutes and at most {hi} minutes. Which inequality "
             "represents all possible numbers of activities, {var}, in the "
             "class period?"),
    "ribbon": dict(
        tier="medium", shape="divide", decimal=True, op="<=", var="p",
        total="length of the ribbon", piece="piece", pieces="pieces",
        unit="centimeters", lo=(8, 30), gap=(2, 10), total_range=(100, 800),
        stem="For an art project, {a} {rate}-centimeter ribbon is cut into "
             "pieces of equal length, using the whole ribbon. Each piece must "
             "be at least {lo} centimeters and at most {hi} centimeters long. "
             "Which inequality represents all possible numbers of pieces, "
             "{var}, that can be cut?"),
}


def band_scale_alt(rng: random.Random, seed: int, *, scene=None, lo=None,
                   hi=None, rate=None, wrongs=None) -> Item:
    """A band times a rate, or a total divided by a band (parent: band_scale)."""
    scene = scene or rng.choice(list(SCALE_ALT))
    d = SCALE_ALT[scene]
    var, op, decimal = d["var"], d["op"], d["decimal"]
    if d["shape"] == "divide":
        if lo is None or hi is None:
            # whole-number lengths, and a total that is a common multiple of
            # the two, so both counts come out whole
            lo = Q(_between(rng, d["lo"]))
            hi = lo + _between(rng, d["gap"])
            both = math.lcm(int(lo), int(hi))
            low, high = d["total_range"]
            ks = [k for k in range(1, high // both + 1)
                  if low <= both * k <= high
                  and both * k % d.get("total_step", 1) == 0]
            if not ks:
                raise ItemError("no total in range fits both lengths")
            rate = Q(both * rng.choice(ks))
        lo, hi, rate = Q(lo), Q(hi), Q(rate)
        if hi <= lo or lo <= 0 or hi > 2 * lo:
            raise ItemError("the band has to have a sensible positive width")
        small, big = rate / hi, rate / lo
        if small.denominator != 1 or big.denominator != 1 or small < 2:
            raise ItemError("the two ends have to come out as whole counts")
        if {small, big} & {lo, hi}:
            raise ItemError("a count that equals a length reads as the length")
        key = _span(small, big, var, op)
        tot, piece, pieces = d["total"], d["piece"], d["pieces"]
        pool = {
            "total_top": Mis(f"used the {tot} itself as the greatest possible "
                             f"number of {pieces}", _span(small, rate, var, op)),
            "widths": Mis(f"gave the range of lengths of one {piece} rather "
                          f"than the number of {pieces}",
                          _span(lo, hi, var, op, decimal=True)),
            "swapped_total": Mis(f"used the greatest number of {pieces} as the "
                                 f"least, and the {tot} as the greatest",
                                 _span(big, rate, var, op)),
            "one_end": Mis(f"divided the {tot} by the longest {piece} only and "
                           f"read that single count as a floor",
                           rel(var, ">=", num(small))),
        }
        lo_txt, hi_txt = _matched(lo, hi)
        unit = d["unit"]
        rationale = (f"The shortest {piece}, {dec(lo)} {unit}, lets "
                     f"{num(big)} {pieces} fill the {num(rate)} {unit}, and "
                     f"the longest, {dec(hi)} {unit}, lets only {num(small)}, "
                     f"so {key}.")
    else:
        step = 10 if decimal else 1
        lo = Q(lo) if lo is not None else Q(_between(rng, d["lo"]), step)
        hi = Q(hi) if hi is not None else lo + Q(_between(rng, d["gap"]), step)
        rate = Q(rate if rate is not None else _between(rng, d["rate"]))
        if hi <= lo or rate <= 0:
            raise ItemError("the band has to have a positive width")
        show = dec if decimal else num

        def prod(v) -> str:
            return (f"{show(rate)}({show(v)})" if d["order"] == "rate_first"
                    else f"({show(v)})({show(rate)})")

        def plus(v) -> str:
            return (f"{show(rate)} + {show(v)}" if d["order"] == "rate_first"
                    else f"{show(v)} + {show(rate)}")

        key = band(prod(lo), op, var, op, prod(hi))
        pool = {
            "add": Mis("added the two quantities instead of multiplying them",
                       band(plus(lo), op, var, op, plus(hi))),
            "subtract": Mis("subtracted the two quantities instead of "
                            "multiplying them",
                            band(f"{show(rate)} {MINUS} {show(hi)}", op, var,
                                 op, f"{show(rate)} {MINUS} {show(lo)}")),
            "divide": Mis("divided by the quantity that should have been "
                          "multiplied, which also turns the two ends round",
                          band(f"{show(rate)}/{_denom(show(hi))}", op, var, op,
                               f"{show(rate)}/{_denom(show(lo))}")),
            "band_on_total": Mis(f"multiplied {var} by {show(rate)} instead of "
                                 f"multiplying the two ends of the range by "
                                 f"{show(rate)}",
                                 band(show(lo), op, f"{show(rate)}{var}", op,
                                      show(hi))),
            "total_added": Mis(f"added {show(rate)} to {var} instead of "
                               f"multiplying the two ends of the range by "
                               f"{show(rate)}",
                               band(show(lo), op, f"{show(rate)} + {var}", op,
                                    show(hi))),
        }
        lo_txt, hi_txt = show(lo), show(hi)
        lead = d["why"].format(rate=show(rate), lo=show(lo), hi=show(hi))
        rationale = (f"{lead}, so the smallest total is {prod(lo)} and the "
                     f"largest is {prod(hi)}; multiplying by a positive number "
                     f"keeps the two ends in order, so {key}.")
    if wrongs is None:
        default = (["swapped_total", "widths", "total_top", "one_end"]
                   if d["shape"] == "divide" else
                   ["add", "subtract", "divide", "band_on_total"])
        rng.shuffle(default)
        wrong = [pool[k] for k in default]
    else:
        wrong = _pick(pool, wrongs, rng)
    art = _article(rate)
    stem = sent(d["stem"].format(lo=lo_txt, hi=hi_txt, rate=num(rate), var=var,
                                 a=art, A=art.capitalize()))
    P = {"kind": "ineq_band_scale_alt1", "shape": d["shape"], "op": op,
         "var": var, "lo": [lo.numerator, lo.denominator],
         "hi": [hi.numerator, hi.denominator],
         "rate": [rate.numerator, rate.denominator],
         "order": d.get("order", ""), "decimal": bool(decimal), "scene": scene}
    ch, why, letter = text_choices(key, wrong, rng)
    return Item("ineq.band_scale_alt1", "carrying a range through a rate",
                d["tier"], seed, stem, "mcq", E(0), letter, rationale, ch, why,
                list(ch), params=P)
