"""The hard tier (math wave m2, work item D).

Sixteen of the topic's sixty-five official items are hard, but only eight
templates drew hard, so a student asking for hard practice met a narrow set of
questions. Each template here is the hard form of a skill whose official hard
item no template drew at hard:

  context_solve_hard1          a constant rate that has to be found from two
                               readings before the time can be (3.1)
  model_context_hard1          an equation built from a situation in two steps:
                               a cost per unit from two rates, or a profit per
                               unit after a percent fee (3.2, 3.4)
  chunk_hard1                  the unknown sits only in a repeated bracket, the
                               combined coefficient is negative or fractional,
                               and the unknown itself is asked (3.5)
  expression_in_terms_hard1    n things of two kinds, x of the first and the rest
                               of the second: the total in terms of x (3.10)
  count_solutions_hard1        how many solutions, when the two sides only look
                               different (3.12)
  identity_constant_hard1      infinitely many solutions with two constants,
                               one of which has to be found first (3.16)

One template here is medium, not hard. `lin1.distribute_decimal` (modelled on
3.14) takes the same steps as `lin1.distribute`: expand, gather and divide.
Only the decimals and the fractional answer are new, and uglier arithmetic is
not a harder question (m2 review). It was written as distribute_hard1 and
renamed before it shipped.

Each keeps its parent's mathematics and its named wrong answers, and adds the
mistakes the harder structure invites. Nothing here changes a parent or a
helper a parent calls: the kit's renderers and `forms` are only read.

Which three named wrong answers print is drawn at random from the usable
pool, so the key falls on each letter about as often; the options themselves
stay in ascending order.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import gcd

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from . import forms
from .kit import (VARS, choices, count_reasons, dec, eq_of, frame_stem, griddable, num,
                  paren, sent, side, sign_join, spr_mistakes, term)

__all__ = ["rate_two_readings", "model_two_step", "chunk_hard", "two_kinds_hard",
           "count_hard", "distribute_decimal", "identity_two_constants"]

MINUS = "\N{MINUS SIGN}"


def _usable(key, pool: list[tuple[str, object]], whole: bool = False,
            positive: bool = False) -> list[Mis]:
    """The pool's wrong answers that can print: a value, not the key, not a
    repeat, and (for a count or a time) a positive whole number."""
    out, seen = [], {Q(key)}
    for reason, v in pool:
        if v is None:
            continue
        v = Q(v)
        if v in seen or (whole and v.denominator != 1) or (positive and v <= 0):
            continue
        seen.add(v)
        out.append(Mis(reason, E(v)))
    return out


def _finish(name: str, skill: str, seed: int, stem: str, fmt: str, key,
            mistakes: list[Mis], rationale: str, P: dict, rng: random.Random,
            loose: bool = False, ends: tuple = (1, 1, 1, 1),
            tier: str = "hard") -> Item:
    """An SPR names every usable mistake; an MCQ prints three of them, drawn at
    random so the key's place among the four ascending options varies."""
    ex = E(Q(key))
    if len(mistakes) < 3:
        raise ItemError("fewer than three named wrong answers")
    if fmt == "spr":
        if not griddable(key, loose=loose):
            raise ItemError("this grid-in answer would not be enterable")
        return Item(name, skill, tier, seed, stem, "spr", ex, ex.gridin(), rationale,
                    params=P, spr_mistakes=spr_mistakes(ex, mistakes))
    ch, tex, why, letter = choices(ex, _spread(key, mistakes, rng, ends), rng)
    return Item(name, skill, tier, seed, stem, "mcq", ex, letter, rationale, ch, why,
                tex, params=P)


def _spread(key, mistakes: list[Mis], rng: random.Random,
            ends: tuple = (1, 1, 1, 1)) -> list[Mis]:
    """The pool reordered so the three that print first put the key at a random
    place among the four ascending options.

    The options are sorted, so the key's letter is the number of printed wrong
    answers below it. That number is drawn from the ones this pool can make,
    and the trio from the named mistakes on each side. A pool can put the key
    in the middle far more often than at either end (it takes three named
    mistakes on one side), so an end is weighted up whenever it can be made.
    The rest of the pool follows, so `choices` can still swap one out for the
    surface rules.
    """
    below = [m for m in mistakes if Q(m.value.coef) < Q(key)]
    above = [m for m in mistakes if Q(m.value.coef) > Q(key)]
    rng.shuffle(below)
    rng.shuffle(above)
    can = [k for k in range(4) if len(below) >= k and len(above) >= 3 - k]
    if not can:
        raise ItemError("fewer than three named wrong answers")
    k = rng.choices(can, weights=[ends[k] for k in can])[0]
    first = below[:k] + above[:3 - k]
    return first + [m for m in below[k:] + above[3 - k:]]


def _text(key: str, pool: list[Mis], rng: random.Random):
    """Three of the text pool at random, then `assemble_text`'s shuffle."""
    order = [m for m in pool if m.value is not None and m.value != key]
    rng.shuffle(order)
    return assemble_text(key, order, rng)


# ============================================ 1. a rate found from two readings

# (start range, rate range, first-reading range, extra-time range), all integers;
# each value is multiplied by the step after it is drawn
RATE_SCENES = {
    "tank": dict(dir=-1, S=(80, 400, 100), r=(15, 150, 10), t1=(2, 8, 1),
                 dt=(2, 14, 1)),
    "generator": dict(dir=-1, S=(30, 90, 10), r=(4, 30, 1), t1=(2, 6, 1),
                      dt=(2, 16, 1)),
    "warehouse": dict(dir=-1, S=(40, 150, 100), r=(60, 400, 1), t1=(2, 9, 1),
                      dt=(2, 15, 1)),
    "drone": dict(dir=-1, S=(88, 100, 1), r=(2, 6, 1), t1=(3, 8, 1), dt=(2, 10, 1)),
    "pool": dict(dir=1, S=(10, 90, 100), r=(8, 40, 5), t1=(2, 12, 5), dt=(4, 40, 5)),
    "savings": dict(dir=1, S=(10, 90, 10), r=(4, 30, 5), t1=(3, 10, 1),
                    dt=(3, 30, 1)),
    "climb": dict(dir=1, S=(10, 60, 100), r=(4, 16, 50), t1=(2, 4, 1), dt=(1, 6, 1)),
}
RATE_NAMES = ["Rafael", "Nadia", "Kwame", "Lena", "Joaquin", "Suki", "Tariq", "Elise"]


def _rate_stem(scene: str, S, t1, M, L, ask: str, rng: random.Random) -> tuple:
    """(stem, time unit, what 'empty' or 'from zero' means here)."""
    n = lambda v: num(v)                                            # noqa: E731
    more = ask == "more"
    if scene == "tank":
        q = (f"how many more hours of pumping will it take until the tank holds "
             f"{n(L)} gallons?" if more else
             f"how many hours after the pump was turned on will the tank hold "
             f"{n(L)} gallons?")
        return (f"A water storage tank held {n(S)} gallons of water when a pump began "
                f"draining it at a constant rate. After {n(t1)} hours of pumping, "
                f"{n(M)} gallons of water were left in the tank. If the pump keeps "
                f"draining the tank at this rate, {q}", "hours", "empty the tank")
    if scene == "generator":
        q = (f"for how many more hours can the generator run before {n(L)} liters "
             f"are left?" if more else
             f"how many hours after it was turned on will the generator have {n(L)} "
             f"liters of fuel left?")
        return (f"A backup generator had {n(S)} liters of fuel in its tank when it was "
                f"turned on, and it burns fuel at a constant rate. After running for "
                f"{n(t1)} hours, the generator had {n(M)} liters of fuel left. At this "
                f"rate, {q}", "hours",
                "use up all of the fuel")
    if scene == "warehouse":
        q = (f"how many more days will it take until {n(L)} boxes are left?" if more
             else f"at the end of which day will {n(L)} boxes be left?")
        return (f"A warehouse had {n(S)} boxes of printer paper in stock before a "
                f"sale began. During the sale, the warehouse shipped out the same "
                f"number of boxes each day, and at the end of day {n(t1)} it had "
                f"{n(M)} boxes left. If shipping continues at this rate, {q}", "days",
                "ship out every box")
    if scene == "drone":
        q = (f"how many more minutes can the drone fly before its charge is down to "
             f"{n(L)} percent?" if more else
             f"how many minutes after takeoff will the battery be at {n(L)} percent "
             f"of its full charge?")
        return (f"A drone's battery was at {n(S)} percent of its full charge when the "
                f"drone took off. The battery loses charge at a constant rate while "
                f"the drone flies, and after {n(t1)} minutes of flight it was at "
                f"{n(M)} percent. If the drone keeps flying, {q}", "minutes",
                "drain the battery completely")
    if scene == "pool":
        q = (f"how many more minutes will it take for the pool to hold {n(L)} "
             f"gallons?" if more else
             f"how many minutes after the hose was turned on will the pool hold "
             f"{n(L)} gallons?")
        return (f"A swimming pool already held {n(S)} gallons of water when a hose "
                f"began filling it at a constant rate. After {n(t1)} minutes, the pool "
                f"held {n(M)} gallons of water. If the hose keeps filling the pool at "
                f"this rate, {q}", "minutes", None)
    if scene == "savings":
        who = rng.choice(RATE_NAMES)
        q = (f"how many more weeks of deposits will it take for the account to hold "
             f"${n(L)}?" if more else
             f"after how many weeks of deposits will the account hold ${n(L)}?")
        return (f"{who} had ${n(S)} in a savings account and then began depositing a "
                f"fixed amount of money into the account at the end of each week. "
                f"After {n(t1)} weeks of deposits, the account held ${n(M)}. If no "
                f"money is withdrawn and the weekly deposits continue, {q}", "weeks",
                None)
    q = (f"how many more hours will it take the hiker to reach an elevation of "
         f"{n(L)} feet?" if more else
         f"how many hours after starting will the hiker reach an elevation of "
         f"{n(L)} feet?")
    return (f"A hiker started a climb at an elevation of {n(S)} feet and gained "
            f"elevation at a constant rate. After {n(t1)} hours, the hiker was at an "
            f"elevation of {n(M)} feet. If the hiker keeps climbing at this rate, {q}",
            "hours", None)


def rate_two_readings(rng: random.Random, seed: int, *, scene=None, ask=None, S=None,
                      r=None, t1=None, t2=None, fmt=None) -> Item:
    """start, a reading t1 later, a target: the rate first, then the time."""
    scene = scene or rng.choice(list(RATE_SCENES))
    cfg = RATE_SCENES[scene]
    ask = ask or rng.choice(["total", "total", "more"])
    draw = lambda k: rng.randint(cfg[k][0], cfg[k][1]) * cfg[k][2]      # noqa: E731
    S = Q(draw("S") if S is None else S)
    r = Q(draw("r") if r is None else r)
    t1 = Q(draw("t1") if t1 is None else t1)
    if t2 is None:
        # half the time the target is a whole number of first-reading periods
        # away, as it often is on the page
        t2 = t1 * rng.randint(2, 4) if rng.random() < 0.5 else t1 + draw("dt")
    t2 = Q(t2)
    if rng.random() < 0.6:
        # a start that is a whole number of hours' worth of the rate, so the
        # time to empty (or to fill from zero) is a whole number too
        S = r * max(1, round(S / r))
    sgn = cfg["dir"]
    M, L = S + sgn * r * t1, S + sgn * r * t2
    if M <= 0 or L <= 0 or t2 <= t1:
        raise ItemError("the supply would run out before the second reading")
    if scene == "drone" and L < 5:
        raise ItemError("a battery is not flown that low")
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    stem, unit, empty = _rate_stem(scene, S, t1, M, L, ask, rng)
    amt = {"tank": "{} gallons", "generator": "{} liters", "warehouse": "{} boxes",
           "drone": "{} percent", "pool": "{} gallons", "savings": "${}",
           "climb": "{} feet"}[scene].format(num(L))
    change = abs(S - M)
    start_to_target = abs(L - S)
    if ask == "total":
        key = t2
        pool = [
            (f"found the {unit} after the first reading instead of the total time "
             f"since the start", t2 - t1),
            (f"divided the whole change by the change in the first {num(t1)} {unit}, "
             f"which counts {num(t1)}-{unit[:-1]} periods rather than {unit}", t2 / t1),
            (f"added the first {num(t1)} {unit} on top of the total time", t2 + t1),
            (f"found the {unit} from the first reading to the target, then subtracted "
             f"the first {num(t1)} {unit} instead of adding them", t2 - 2 * t1),
            ("added the starting amount and the target instead of finding the change "
             "between them", (S + L) / r),
            (f"found the rate by dividing the first reading's amount by {num(t1)} "
             f"instead of dividing the change", start_to_target * t1 / M),
        ]
        if empty:
            pool += [(f"found the time to {empty} instead of the time to reach "
                      f"{amt}", S / r),
                     ("worked out the time for the amount still left instead of the "
                      "amount taken away", L / r)]
        else:
            pool.append((f"found the time to reach {amt} from zero, leaving out the "
                         f"starting amount", L / r))
    else:
        key = t2 - t1
        pool = [
            (f"found the total time since the start instead of the time after the "
             f"first reading", t2),
            (f"divided the remaining change by the change in the first {num(t1)} "
             f"{unit}, which counts {num(t1)}-{unit[:-1]} periods rather than {unit}",
             (t2 - t1) / t1),
            (f"assumed the rest of the change would take as long as the first "
             f"{num(t1)} {unit}", t1),
            ("added the first reading's amount and the target instead of finding the "
             "change between them", (M + L) / r),
            (f"found the rate by dividing the first reading's amount by {num(t1)} "
             f"instead of dividing the change", abs(L - M) * t1 / M),
        ]
        if empty:
            pool += [(f"found the time to {empty} from the first reading instead of "
                      f"the time to reach {amt}", M / r),
                     ("worked out the time for the amount still left instead of the "
                      "amount still to be taken away", L / r)]
        else:
            pool.append((f"found the time to reach {amt} from zero, leaving out the "
                         f"starting amount", L / r))
    P = {"kind": "lin1_hard_rate", "scene": scene, "ask": ask, "S": float(S),
         "t1": float(t1), "M": float(M), "L": float(L)}
    way = "fell" if sgn < 0 else "rose"
    rationale = (f"The amount {way} by {num(change)} in {num(t1)} {unit}, so it changes "
                 f"by {num(r)} each {unit[:-1]}. Going from {num(S)} to {num(L)} is a "
                 f"change of {num(start_to_target)}, which takes "
                 f"{num(start_to_target)}/{num(r)} = {num(t2)} {unit}"
                 + (f", or {num(t2)} − {num(t1)} = {num(key)} {unit} after the first "
                    f"reading." if ask == "more" else "."))
    mistakes = _usable(key, pool, whole=True, positive=True)
    return _finish("lin1.context_solve_hard1", "linear equation in context", seed,
                   sent(stem), fmt, key, mistakes, rationale, P, rng,
                   ends=(1.5, 1.2, 0.7, 10))


# ===================================== 2. an equation built in two steps

COST_SCENES = ["printer", "boat", "mower"]
NET_SCENES = ["artist", "honey", "band"]


def _cost_rate(rng, scene, var):
    if scene == "printer":
        var = var or "p"
        E_ = rng.choice([150, 200, 250, 300, 400, 500])
        C = rng.choice([c for c in range(18, 61) if gcd(c, E_) == 1])
        P = rng.randint(8, 30) * 100
        cut = rng.randint(4, 25)
        stem = (f"An office prints an average of {num(P)} pages each week. Its printer "
                f"uses one ink cartridge for every {num(E_)} pages printed, and each "
                f"cartridge costs ${num(C)}. The office manager wants to lower the "
                f"weekly cost of ink by ${num(cut)}. Which equation can the manager use "
                f"to find how many fewer pages, {var}, the office should print each "
                f"week?")
        what, one, supply, done = "pages", "page", "cartridge", "printed"
    elif scene == "boat":
        var = var or "m"
        E_ = rng.randint(2, 9)
        C = rng.choice([c for c in range(3, 8) if gcd(c, E_) == 1])
        P = rng.randint(6, 40) * 10
        cut = rng.randint(5, 40)
        stem = (f"A tour boat travels an average of {num(P)} miles each week, and it "
                f"travels an average of {num(E_)} miles on each gallon of fuel. Fuel "
                f"for the boat costs ${num(C)} per gallon. The owner of the boat wants "
                f"to spend ${num(cut)} less on fuel each week. Which equation can the "
                f"owner use to find how many fewer miles, {var}, the boat should travel "
                f"each week?")
        what, one, supply, done = "miles", "mile", "gallon", "traveled"
    else:
        var = var or "a"
        E_ = rng.randint(2, 5)
        C = rng.choice([c for c in range(3, 8) if gcd(c, E_) == 1])
        P = rng.randint(4, 30) * 5
        cut = rng.randint(4, 30)
        stem = (f"A landscaping company mows an average of {num(P)} acres of grass each "
                f"week. Its mowers use 1 gallon of gasoline for every {num(E_)} acres "
                f"mowed, and gasoline costs ${num(C)} per gallon. To cut its weekly "
                f"spending on gasoline by ${num(cut)}, the company will mow fewer "
                f"acres. Which equation can be used to find how many fewer acres, "
                f"{var}, the company should mow each week?")
        what, one, supply, done = "acres", "acre", "gallon", "mowed"
    if cut >= P:
        raise ItemError("the savings would be more than the whole week")
    C, E_, P, cut = Q(C), Q(E_), Q(P), Q(cut)
    rate = f"({num(C)}/{num(E_)})"
    inv = f"({num(E_)}/{num(C)})"
    key = f"{rate}{var} = {num(cut)}"
    root = cut * E_ / C
    pool = [
        (f"inverted the cost of one {one}, dividing the {what} per {supply} by the "
         f"price", f"{inv}{var} = {num(cut)}", cut * C / E_),
        (f"subtracted the dollars saved from the weekly {what} and set the equation "
         f"equal to that instead of the dollars saved", f"{rate}{var} = {num(P - cut)}",
         (P - cut) * E_ / C),
        (f"inverted the cost of one {one}, and set the equation equal to the weekly "
         f"{what} minus the dollars saved instead of the dollars saved",
         f"{inv}{var} = {num(P - cut)}", (P - cut) * C / E_),
        (f"set the cost of the {what} still {done} each week equal to the savings",
         f"{rate}({num(P)} - {var}) = {num(cut)}", P - cut * E_ / C),
    ]
    if C * E_ < 100:
        # 22,800p = 22 is crossed out on sight; a small product is a real slip
        pool.append((f"multiplied the price by the {what} per {supply} instead of "
                     f"dividing", f"{num(C * E_)}{var} = {num(cut)}", cut / (C * E_)))
    params = {"P": float(P), "E": float(E_), "C": float(C), "cut": float(cut)}
    why = (f"One {supply} costs ${num(C)} and covers {num(E_)} {what}, so each {one} "
           f"costs ${num(C)}/{num(E_)}. Then {var} fewer {what} save "
           f"({num(C)}/{num(E_)}){var} dollars, and the savings must be ${num(cut)}: "
           f"{key}.")
    return stem, var, key, root, pool, params, why


def _net_unit(rng, scene, var):
    fee = Q(rng.choice([5, 10, 15, 20, 25, 30]), 100)
    step = 100 // gcd(int(fee * 100), 100)     # the fee on the price is whole dollars
    lo, hi = {"artist": (40, 300), "honey": (4, 30), "band": (15, 50)}[scene]
    prices = [x for x in range(lo, hi + 1) if x % step == 0]
    if not prices:
        raise ItemError("no price in range leaves the fee in whole dollars")
    price = Q(rng.choice(prices))
    make = Q(rng.randint(2, int(price * (1 - fee)) - 1)) if price * (1 - fee) > 3 \
        else Q(1)
    each = price * (1 - fee) - make
    if each <= 0 or each.denominator != 1:
        raise ItemError("the profit on each unit must be a positive whole number")
    units = rng.randint(20, 400)
    T = each * units
    f, kept = dec(fee), dec(1 - fee)
    if scene == "artist":
        var = var or "n"
        stem = (f"An artist sells framed prints through a website. Each print sells for "
                f"${num(price)}, and the website keeps {num(fee * 100)}% of the sales "
                f"price of every print sold. The materials for each print cost the "
                f"artist ${num(make)}. The artist's profit on each print is the sales "
                f"price minus the website's share and the cost of the materials. Which "
                f"equation gives the number of prints, {var}, the artist must sell to "
                f"make a profit of ${num(T)}?")
    elif scene == "honey":
        var = var or "j"
        stem = (f"A beekeeper sells jars of honey at a farmers market for ${num(price)} "
                f"each. The market charges sellers {num(fee * 100)}% of the price of "
                f"each jar sold, and filling and labeling each jar costs the beekeeper "
                f"${num(make)}. The beekeeper's profit on a jar is its price minus the "
                f"market's charge and the cost of filling and labeling it. Which "
                f"equation can be used to find the number of jars, {var}, the "
                f"beekeeper must sell to earn a profit of ${num(T)}?")
    else:
        var = var or "s"
        stem = (f"A band sells T-shirts at its concerts for ${num(price)} each. The "
                f"concert hall takes {num(fee * 100)}% of the price of each shirt sold, "
                f"and printing each shirt costs the band ${num(make)}. The band's profit "
                f"on each shirt is the price minus the hall's share and the printing "
                f"cost. Which equation gives the number of shirts, {var}, the band must "
                f"sell to make a profit of ${num(T)}?")
    key = f"({num(price)}(1 - {f}) - {num(make)}){var} = {num(T)}"
    root = Q(units)
    pool = [
        (f"multiplied the price minus the cost by the fee's share, {f}, instead of "
         f"taking the fee off the price",
         f"({num(price)} - {num(make)})(1 - {kept}){var} = {num(T)}",
         T / ((price - make) * fee)),
        ("left the number of units off the price and applied it to the cost only",
         f"{kept}({num(price)}) - {num(make)}{var} = {num(T)}",
         ((1 - fee) * price - T) / make),
        ("added the fee to the cost and used that sum as the profit on each unit",
         f"({f}({num(price)}) + {num(make)}){var} = {num(T)}", T / (fee * price + make)),
        ("added the cost of each unit instead of subtracting it",
         f"({num(price)}(1 - {f}) + {num(make)}){var} = {num(T)}",
         T / (price * (1 - fee) + make)),
        ("kept the fee as the seller's share of the price",
         f"({f}({num(price)}) - {num(make)}){var} = {num(T)}",
         T / (fee * price - make) if fee * price != make else None),
    ]
    params = {"price": float(price), "fee": float(fee), "make": float(make),
              "T": float(T)}
    why = (f"Each unit earns the ${num(price)} price less the {num(fee * 100)}% fee, "
           f"which is {num(price)}(1 - {f}), less the ${num(make)} it costs, and "
           f"{var} units earn that many times over: {key}.")
    return stem, var, key, root, pool, params, why


def model_two_step(rng: random.Random, seed: int, *, shape=None, scene=None,
                   var=None) -> Item:
    """Which equation: the rate per unit has to be built before the equation."""
    shape = shape or rng.choice(["cost_rate", "net_unit"])
    if shape == "cost_rate":
        scene = scene or rng.choice(COST_SCENES)
        stem, var, key, root, pool, params, why = _cost_rate(rng, scene, var)
    else:
        scene = scene or rng.choice(NET_SCENES)
        stem, var, key, root, pool, params, why = _net_unit(rng, scene, var)
    # two equations with one solution are one equation however they print
    if any(w is not None and w == root for _, _, w in pool):
        raise ItemError("a wrong equation would have the same solution as the key")
    mistakes = [Mis(reason, text) for reason, text, _ in pool]
    P = {"kind": "lin1_hard_model", "shape": shape, "scene": scene, "var": var,
         **params}
    ch, reasons, letter = _text(key, mistakes, rng)
    return Item("lin1.model_context_hard1", "modelling", "hard", seed, sent(stem), "mcq",
                E(1), letter, why, ch, reasons, ch, params=P)


# ===================================== 3. a repeated bracket, solved for the unknown

CHUNK_FRAMES = ["displayed", "satisfies", "value_solution", "if_value"]


def chunk_hard(rng: random.Random, seed: int, *, shape=None, var=None, a=None, b=None,
               c=None, d=None, e=None, f=None, fmt=None, frame=None) -> Item:
    """a(v + c) - b(v + c) = d and its relatives: the bracket, then the unknown."""
    shape = shape or rng.choice(["diff", "diff", "both", "frac"])
    var = var or rng.choice(VARS)
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    frame = frame or rng.choice(CHUNK_FRAMES)
    c = Q(rng.choice([i for i in range(-12, 13) if i]) if c is None else c)
    inner = side(1, c, var)

    if shape == "diff":                         # a(v+c) - b(v+c) = d, b > a
        a = Q(rng.randint(2, 9) if a is None else a)
        b = Q(rng.randint(int(a) + 1, int(a) + 8) if b is None else b)
        k = a - b
        u = Q(rng.choice([i for i in range(-30, 31) if i])) if d is None else Q(d) / k
        d = k * u
        eq = eq_of(sign_join([paren(a, inner), paren(-b, inner)]), num(d))
        wrong_comb = d / (a + b)
        half = (d - (a + b) * c) / k        # the minus reached the bracket's v only
        half_why = ("distributed the minus sign to the unknown but not to the number "
                    "inside the second parentheses")
        work = (f"{num(a)} − {num(b)} = {num(k)}, so {paren(k, inner)} = {num(d)}")
        P = {"a": float(a), "b": float(b), "d": float(d)}
    elif shape == "both":                       # a(v+c) + e = b(v+c) + f
        a = Q(rng.randint(2, 9) if a is None else a)
        b = Q(rng.choice([i for i in range(2, 12) if i != a]) if b is None else b)
        k = a - b
        e = Q(rng.randint(-25, 25) if e is None else e)
        u = Q(rng.choice([i for i in range(-15, 16) if i])) if f is None else \
            (Q(f) - e) / k
        f = k * u + e
        if e == 0 or f == 0:
            raise ItemError("each side keeps a number outside its parentheses")
        eq = eq_of(sign_join([paren(a, inner), num(e)]),
                   sign_join([paren(b, inner), num(f)]))
        wrong_comb = (f - e) / (a + b)
        half = (f + e) / k                  # a number moved without its sign changing
        half_why = ("moved a number across the equals sign without changing its sign")
        work = (f"gathering the brackets on the left and the numbers on the right "
                f"gives {paren(k, inner)} = {num(f - e)}")
        P = {"a": float(a), "b": float(b), "e": float(e), "f": float(f)}
    else:                                       # (v+c)/p - (v+c)/q = d
        p = Q(rng.choice([2, 3, 4, 5, 6]) if a is None else a)
        q = Q(rng.choice([i for i in (3, 4, 5, 6, 8, 9, 10, 12) if i > p])
              if b is None else b)
        k = 1 / p - 1 / q
        lcm = p * q / gcd(int(p), int(q))
        u = Q(lcm * rng.choice([i for i in range(-6, 7) if i])) if d is None else \
            Q(d) / k
        d = k * u
        if d.denominator != 1:
            raise ItemError("the right side should print as a whole number")
        eq = eq_of(sign_join([f"({inner})/{num(p)}", f"-({inner})/{num(q)}"]), num(d))
        wrong_comb = d / (1 / p + 1 / q)
        half = d / (q - p)                  # multiplied by pq on the left only
        half_why = (f"multiplied the left side by {num(p * q)} to clear the fractions "
                    f"but left the right side as it was")
        work = (f"1/{num(p)} − 1/{num(q)} = {num(k)}, so ({num(k)})({inner}) = {num(d)}")
        P = {"a": float(p), "b": float(q), "d": float(d)}
        a, b = p, q
    v0 = u - c
    if v0 == 0 or u == 0:
        raise ItemError("a zero here collapses the distractors")
    stem = frame_stem(frame, eq, var)
    pool = [
        (f"stopped at {inner} instead of solving for {var}", u),
        ("added the number inside the parentheses instead of subtracting it"
         if c > 0 else
         "subtracted the number inside the parentheses instead of adding it", u + c),
        ("dropped the negative sign of the combined coefficient" if k < 0 else
         "used the wrong sign for the combined coefficient", -u - c),
        ("added the two coefficients instead of subtracting them" if shape != "frac"
         else "added the two fractions instead of subtracting them", wrong_comb - c),
        (half_why, half - c if shape != "diff" else half),
    ]
    P.update({"kind": "lin1_hard_chunk", "shape": shape, "c": float(c), "var": var})
    back = f"{num(u)} − {num(c)}" if c > 0 else f"{num(u)} + {num(-c)}"
    rationale = (f"The unknown appears only inside {inner}: {work}, so {inner} = "
                 f"{num(u)} and {var} = {back} = {num(v0)}.")
    mistakes = _usable(v0, pool)
    if fmt == "spr":
        mistakes = [m for m in mistakes if m.value.coef.denominator == 1]
    else:
        mistakes = [m for m in mistakes if m.value.coef.denominator == 1
                    or Q(v0).denominator != 1]
    return _finish("lin1.chunk_hard1", "linear equation", seed, stem, fmt, v0,
                   mistakes, rationale, P, rng, ends=(2, 1, 1, 2))


# ============================== 4. two kinds of thing: the total in terms of x

TWO_SCENES = ["quiz", "buses", "garden", "banquet", "tickets", "boxes"]


def _two_stem(scene, n, p, q, v):
    N = num
    if scene == "quiz":
        return (f"A science quiz has {N(n)} questions, and each question is worth "
                f"either {N(p)} points or {N(q)} points. If {v} of the questions are "
                f"worth {N(p)} points each, which expression represents the total "
                f"number of points the quiz is worth?", "questions", "question")
    if scene == "buses":
        return (f"A school is sending {N(n)} vehicles on a field trip. Each vehicle is "
                f"either a bus that seats {N(p)} passengers or a van that seats {N(q)} "
                f"passengers. If {v} of the vehicles are buses, which expression gives "
                f"the total number of seats on the {N(n)} vehicles?", "vehicles",
                "vehicle")
    if scene == "garden":
        return (f"A community garden has {N(n)} rows, and each row is planted with "
                f"either tomatoes or peppers. A row of tomatoes needs {N(p)} liters of "
                f"water each day, and a row of peppers needs {N(q)} liters of water "
                f"each day. If {v} is the number of rows of tomatoes, which of the "
                f"following expressions represents the total number of liters of "
                f"water the garden needs each day?", "rows", "row")
    if scene == "banquet":
        return (f"A banquet hall will set up {N(n)} tables for a dinner. Each table is "
                f"either a round table that seats {N(p)} guests or a long table that "
                f"seats {N(q)} guests. Which expression gives the total number of "
                f"guests the tables can seat if {v} of the tables are round?", "tables",
                "table")
    if scene == "tickets":
        return (f"A theater sold {N(n)} tickets for a play. Each ticket was either a "
                f"balcony ticket that cost ${N(p)} or a main-floor ticket that cost "
                f"${N(q)}. If {v} of the tickets sold were balcony tickets, which "
                f"expression represents the total amount, in dollars, the theater "
                f"received from these tickets?", "tickets", "ticket")
    return (f"A library packed {N(n)} boxes of donated books. Each box held either "
            f"{N(p)} hardcover books or {N(q)} paperback books, but not both. If {v} "
            f"of the boxes held hardcover books, which expression gives the total "
            f"number of books in the boxes?", "boxes", "box")


TWO_VARS = {"quiz": "x", "buses": "b", "garden": "t", "banquet": "r", "tickets": "x",
            "boxes": "h"}


def two_kinds_hard(rng: random.Random, seed: int, *, scene=None, n=None, p=None,
                   q=None) -> Item:
    """x of n of the first kind, n - x of the second: (p - q)x + qn."""
    scene = scene or rng.choice(TWO_SCENES)
    v = TWO_VARS[scene]
    rng_ = {"quiz": (2, 6, 10, 40), "buses": (6, 60, 4, 15), "garden": (2, 30, 6, 24),
            "banquet": (4, 14, 10, 40), "tickets": (12, 90, 50, 400),
            "boxes": (8, 40, 6, 30)}[scene]
    lo, hi, nlo, nhi = rng_
    n = Q(rng.randint(nlo, nhi) if n is None else n)
    p = Q(rng.randint(lo, hi) if p is None else p)
    q = Q(rng.choice([i for i in range(lo, hi + 1) if i != p]) if q is None else q)
    if p == q:
        raise ItemError("the two kinds must differ")
    if scene == "buses" and p < q:
        p, q = q, p                             # a bus seats more than a van
    if scene == "buses" and (q > 15 or p < 24):
        raise ItemError("a van seats at most 15 passengers and a bus at least 24")
    if scene == "tickets":
        p, q = p - p % 5 or 5, q - q % 5 or 5   # whole five-dollar prices
        if p == q:
            raise ItemError("the two prices must differ")
    stem, things, thing = _two_stem(scene, n, p, q, v)
    # a negative rate reads as the SAT prints it: 252 − r, not −r + 252
    S = lambda m, b: side(m, b, v, const_first=m < 0 < b)           # noqa: E731
    key = S(p - q, q * n)
    pool = [
        Mis(f"multiplied {v} by the number of {things} and left out the two amounts",
            S(n, 0)),
        Mis(f"added the two amounts and gave the total to the {v} {things} only",
            S(p + q, 0)),
        Mis("added the two amounts instead of subtracting one from the other",
            S(p + q, q * n)),
        Mis(f"gave the {v} {things} the second amount and the others the first",
            S(q - p, p * n)),
        Mis(f"wrote the number of other {things} as {v} − {num(n)} instead of "
            f"{num(n)} − {v}", S(p + q, -q * n)),
        Mis(f"counted the second amount once instead of once for each of the other "
            f"{things}", S(p, q)),
        Mis(f"gave all {num(n)} {things} the second amount without taking away the "
            f"{v} already counted", S(p, q * n)),
    ]
    P = {"kind": "lin1_hard_two_kinds", "scene": scene, "var": v, "n": float(n),
         "p": float(p), "q": float(q)}
    ch, reasons, letter = _text(key, pool, rng)
    why = (f"The {v} {things} give {num(p)}{v}, and the other {num(n)} − {v} give "
           f"{num(q)}({num(n)} − {v}). Together that is {num(p)}{v} + {num(q * n)} − "
           f"{num(q)}{v} = {key}.")
    return Item("lin1.expression_in_terms_hard1", "modelling", "hard", seed, sent(stem),
                "mcq", E(1), letter, why, ch, reasons, ch, params=P)


# ================================ 5. how many solutions, when the sides only look apart

COUNT_WORDS = {
    "text": {"one": "Exactly one", "many": "Infinitely many", "none": "Zero",
             "two": "Exactly two"},
}
COUNT_FRAMES = [
    "How many solutions does the equation {eq} have?",
    "{eq} How many solutions does the given equation have?",
    "{eq} How many solutions exist to the equation shown above?",
]


def _nz(rng, lo, hi, skip=()):
    return Q(rng.choice([i for i in range(lo, hi + 1) if i and i not in skip]))


def count_hard(rng: random.Random, seed: int, *, shape=None, outcome=None, var=None,
               words=None, frame=None) -> Item:
    """Two sides that expand to the same line, a parallel one, or a crossing one."""
    shape = shape or rng.choice(["two_left", "extra", "two_frac"])
    outcome = outcome or rng.choice(["one", "none", "none", "many", "many"])
    var = var or rng.choice(VARS)
    # the digit wording prints "None", which reads as a placeholder on the page
    words = words or "text"
    frame = frame if frame is not None else rng.randrange(len(COUNT_FRAMES))
    shift = rng.choice([-6, -4, -3, -2, 2, 3, 4, 6])

    if shape == "two_left":             # a(v + b) + c(v + d) = e*v + k
        a, c = _nz(rng, 2, 9), _nz(rng, -8, 8, skip=(-1, 1))
        b, d = _nz(rng, -9, 9), _nz(rng, -9, 9)
        m1, k1 = a + c, a * b + c * d
        m2 = m1 if outcome != "one" else m1 + rng.choice([-2, -1, 1, 2])
        k2 = k1 if outcome == "many" else k1 + shift
        if m1 == 0 or m2 == 0:
            raise ItemError("the unknown would vanish from one side")
        lhs = sign_join([paren(a, side(1, b, var)), paren(c, side(1, d, var))])
        rhs = side(m2, k2, var)
        co = {"a": a, "b": b, "c": c, "d": d, "e": m2, "k": k2}
    elif shape == "extra":              # a(b*v + c) - g*v = d(f*v + e) + h
        a, b, c = _nz(rng, 2, 8), _nz(rng, 2, 6), _nz(rng, -12, 12)
        g = _nz(rng, 1, 9)
        m1, k1 = a * b - g, a * c
        divs = [i for i in range(2, 7) if m1 and m1 % i == 0]
        if not divs:
            raise ItemError("the right-hand bracket must print with whole numbers")
        d = Q(rng.choice(divs) * rng.choice([-1, 1]))
        f = m1 / d if outcome != "one" else (m1 + rng.choice([-1, 1]) * d) / d
        e = _nz(rng, -10, 10)
        h = k1 - d * e if outcome == "many" else k1 - d * e + shift
        if f == 0 or h == 0 or m1 == 0:
            raise ItemError("a term would vanish from the printed equation")
        m2, k2 = d * f, d * e + h
        lhs = sign_join([paren(a, side(b, c, var)), term(-g, var)])
        rhs = sign_join([paren(d, side(f, e, var, const_first=True)), num(h)])
        co = {"a": a, "b": b, "c": c, "g": g, "d": d, "f": f, "e": e, "h": h}
    else:                               # (a*v + b)/p = (c*v + d)/q
        p, q = rng.sample([2, 3, 4, 5, 6], 2)
        p, q = Q(p), Q(q)
        m, kk = _nz(rng, -6, 9), _nz(rng, -9, 9)
        a, b = m * p, kk * p
        c = m * q if outcome != "one" else (m + rng.choice([-1, 1])) * q
        dd = kk * q if outcome == "many" else (kk + rng.choice([-2, -1, 1, 2])) * q
        if c == 0 or dd == 0 or b == 0:
            raise ItemError("a term would vanish from the printed equation")
        m1, k1, m2, k2 = a / p, b / p, c / q, dd / q
        lhs = f"({side(a, b, var)})/{num(p)}"
        rhs = f"({side(c, dd, var)})/{num(q)}"
        co = {"a": a, "b": b, "p": p, "c": c, "d": dd, "q": q}
    eq = eq_of(lhs, rhs)
    truth = "one" if m1 != m2 else ("many" if k1 == k2 else "none")
    if truth != outcome:
        raise ItemError("the draw does not have the solution set it was asked for")
    w = COUNT_WORDS[words]
    key = w[truth]
    stem = sent(COUNT_FRAMES[frame].format(eq=eq))
    names = count_reasons(truth, var, w["two"], one_sided=0 in (m1, m2))
    mistakes = [Mis(names[t], w[t]) for t in ("one", "none", "many", "two")
                if t != truth]
    ch, reasons, letter = assemble_text(key, mistakes, rng)
    said = {"one": "exactly one solution", "none": "no solution",
            "many": "infinitely many solutions"}[truth]
    rationale = (f"Expanding and gathering gives {side(m1, k1, var)} on the left and "
                 f"{side(m2, k2, var)} on the right, so the equation has {said}.")
    P = {"kind": "lin1_hard_count", "shape": shape, "words": words,
         "co": {k_: float(v_) for k_, v_ in co.items()}}
    return Item("lin1.count_solutions_hard1", "solution set", "hard", seed, stem, "mcq",
                E(1), letter, rationale, ch, reasons, ch, params=P)


# ============================ 6. a bracket with decimals, to a fraction (medium)

DEC_FRAMES = ["displayed", "satisfies", "solution_to", "value_solution", "if_value"]


def _tenths(rng, lo, hi, skip=()):
    return Q(rng.choice([i for i in range(lo, hi + 1) if i and i % 10 and
                         Q(i, 10) not in skip]), 10)


def distribute_decimal(rng: random.Random, seed: int, *, shape=None, var=None,
                       frame=None, fmt=None) -> Item:
    """0.8t - 0.46 = 8(t - 0.001) + 1.9: decimals, a bracket, a fractional answer."""
    shape = shape or rng.choice(["paren_right", "paren_right", "paren_both"])
    var = var or rng.choice(VARS)
    frame = frame or rng.choice(DEC_FRAMES)
    fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
    if shape == "paren_right":          # a*v + b = c(v + d) + e
        c = Q(rng.choice([2, 3, 4, 5, 6, 8])) if rng.random() < 0.6 else \
            _tenths(rng, 12, 35)
        p = {"a": _tenths(rng, -25, 25, skip=(c,)),
             "b": Q(rng.choice([i for i in range(-99, 100) if i % 10]), 100),
             "c": c,
             "d": Q(rng.choice([i for i in range(-9, 10) if i]),
                    rng.choice([100, 1000])),
             "e": _tenths(rng, -40, 40)}
    else:                               # a(b*v + c) + d = e(v + f) + g
        p = {"a": _tenths(rng, 2, 15), "b": Q(rng.randint(2, 6)),
             "c": Q(rng.choice([i for i in range(-99, 100) if i % 10]), 100),
             "d": _tenths(rng, -30, 30), "e": Q(rng.randint(2, 9)),
             "f": Q(rng.choice([i for i in range(-9, 10) if i]), 100),
             "g": Q(0)}
        if p["a"] * p["b"] == p["e"]:
            raise ItemError("the unknown cancels")
    forms.nice(shape, p)
    A, C = forms.collapse(shape, p)
    key = C / A
    if key == 0 or key.denominator == 1:
        raise ItemError("a whole-number answer is not this template's question")
    if len(f"{abs(key.numerator)}/{key.denominator}") > 6 or abs(key) > 20:
        raise ItemError("the answer would not grid, or is not a number the SAT prints")
    g = lambda k: p.get(k, Q(0))                                        # noqa: E731
    if shape == "paren_right":
        part = (g("d") + g("e") - g("b")) / (g("a") - g("c"))
        kept = (C + 2 * g("b")) / A
        slip = (g("c") * g("d") * 10 + g("e") - g("b")) / A
        bare = g("d")
    else:
        part = (g("f") + g("g") - g("d") - g("c")) / (g("a") * g("b") - g("e"))
        kept = (C + 2 * (g("d") + g("a") * g("c"))) / A
        slip = (g("e") * g("f") * 10 + g("g") - g("d") - g("a") * g("c")) / A
        bare = None
    pool = [
        ("multiplied only the unknown by the number outside the parentheses", part),
        ("moved the constant across the equals sign without changing its sign", kept),
        ("subtracted the constants in the wrong order when gathering them", -key),
        ("misplaced the decimal point when multiplying into the parentheses", slip),
        ("multiplied by the combined coefficient instead of dividing by it", C * A),
        ("forgot to divide by the combined coefficient of the unknown", C),
        ("reported the number inside the parentheses", bare),
    ]
    eq = forms.render(shape, p, var, decimal=True)
    stem = frame_stem(frame, eq, var)
    P = {"kind": "lin1_distribute_decimal", "shape": shape,
         "p": forms.params_of(shape, p)}
    den = dec(A) if A > 0 else f"({dec(A)})"
    rationale = (f"Distributing and gathering gives {term(A, var, decimal=True)} = "
                 f"{dec(C)}, so {var} = {dec(C)}/{den} = {num(key)}.")
    # a wrong answer prints the way the key does: a fraction of a few digits
    mistakes = [m for m in _usable(key, pool)
                if abs(m.value.coef.numerator) < 1000 and m.value.coef.denominator < 1000]
    if fmt == "mcq":
        # a fractional key among whole numbers is guessable
        mistakes = [m for m in mistakes if m.value.coef.denominator != 1]
    return _finish("lin1.distribute_decimal", "linear equation", seed, stem, fmt, key,
                   mistakes, rationale, P, rng, loose=True, ends=(2, 1, 1, 2),
                   tier="medium")


# ============================== 7. infinitely many solutions, two constants

ID_CONSTS = ["k", "a", "b", "c", "r", "s", "m", "h"]


def identity_two_constants(rng: random.Random, seed: int, *, shape=None, var=None,
                           fmt=None) -> Item:
    """One constant is fixed by the coefficients, and only then the other."""
    shape = shape or rng.choice(["over", "over", "distrib"])
    var = var or rng.choice([v for v in VARS if v not in ID_CONSTS])
    L, M = rng.sample([l for l in ID_CONSTS if l != var], 2)
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    sigma = rng.choice([-1, 1])
    if shape == "over":                 # (a*v + b)/d + sigma*L/f = M(v + c)
        d = Q(rng.choice([2, 3, 4, 5, 6]))
        Mv = Q(rng.randint(2, 9))
        a = Mv * d
        b = d * Q(rng.choice([i for i in range(-12, 13) if i]))
        f = Q(rng.choice([3, 4, 5, 7, 9, 11, 13]))
        c = Q(rng.choice([i for i in range(-12, 13) if i]))
        key = sigma * f * (Mv * c - b / d)
        if key <= 0:
            raise ItemError("the stem promises a positive constant")
        lhs = f"({side(a, b, var)})/{num(d)} {'+' if sigma > 0 else '-'} {L}/{num(f)}"
        eq = eq_of(lhs, f"{M}({side(1, c, var)})")
        detail = f"{L} and {M} are constants, and {L} > 0"
        pool = [
            ("matched the constants but left out the term the parentheses contribute",
             sigma * f * (-b / d)),
            ("used the wrong sign for the number inside the parentheses",
             sigma * f * (-Mv * c - b / d)),
            (f"forgot to multiply by the {num(f)} under {L}", sigma * (Mv * c - b / d)),
            (f"matched only the coefficients of {var}, which gives {M}", Mv),
            (f"forgot to divide the constant term by {num(d)}", sigma * f * (Mv * c - b)),
            (f"lost the sign in front of {L}/{num(f)}", -key),
            (f"multiplied by both denominators instead of only the {num(f)} under {L}",
             sigma * f * d * (Mv * c - b / d)),
            ("moved the constant term across without changing its sign",
             sigma * f * (Mv * c + b / d)),
        ]
        why = (f"The {var}-terms force {M} = {num(a)}/{num(d)} = {num(Mv)}. Then the "
               f"constants must agree: {num(b / d)} {'+' if sigma > 0 else '−'} "
               f"{L}/{num(f)} = {num(Mv)}({num(c)}) = {num(Mv * c)}, so {L} = "
               f"{num(key)}.")
        P = {"a": float(a), "b": float(b), "d": float(d), "f": float(f),
             "c": float(c), "sigma": sigma}
    else:                               # M(p*v + q) + sigma*L = a*v + b
        pp = Q(rng.randint(2, 6))
        Mv = Q(rng.choice([i for i in range(-6, 8) if i not in (0, 1, -1)]))
        a = Mv * pp
        q = Q(rng.choice([i for i in range(-12, 13) if i]))
        b = Q(rng.choice([i for i in range(-40, 41) if i]))
        key = sigma * (b - Mv * q)
        if key == 0:
            raise ItemError("a zero constant collapses the distractors")
        lhs = sign_join([f"{M}({side(pp, q, var)})", L if sigma > 0 else f"-{L}"])
        eq = eq_of(lhs, side(a, b, var))
        detail = f"{L} and {M} are constants"
        pool = [
            (f"added the constants without multiplying {num(q)} by {M}",
             sigma * (b - q)),
            (f"used the coefficient {num(a)} in place of {M}", sigma * (b - a * q)),
            (f"changed the sign of {M} times {num(q)} when moving it across",
             sigma * (b + Mv * q)),
            (f"matched only the coefficients of {var}, which gives {M}", Mv),
            (f"lost the sign in front of {L}", -key if sigma < 0 else None),
        ]
        why = (f"The {var}-terms force {num(pp)}{M} = {num(a)}, so {M} = {num(Mv)}. "
               f"Then the constants must agree: {num(Mv)}({num(q)}) "
               f"{'+' if sigma > 0 else '−'} {L} = {num(b)}, so {L} = {num(key)}.")
        P = {"a": float(a), "b": float(b), "p": float(pp), "q": float(q),
             "sigma": sigma}
    stem = sent(f"{eq} In the given equation, {detail}. If the equation has "
                f"infinitely many solutions, what is the value of {L}?")
    P.update({"kind": "lin1_hard_identity", "shape": shape})
    # the stem says the constant is positive, so a negative option is crossed
    # out without any algebra
    mistakes = _usable(key, pool, positive=shape == "over")
    if fmt == "mcq":
        mistakes = [m for m in mistakes if m.value.coef.denominator == 1]
    return _finish("lin1.identity_constant_hard1", "solution set", seed, stem, fmt, key,
                   mistakes, why, P, rng, loose=True, ends=(5, 1, 1, 1.5))
