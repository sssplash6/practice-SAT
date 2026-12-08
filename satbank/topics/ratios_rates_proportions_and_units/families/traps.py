"""Meeting 2026-12-07, task 5 ("review the traps before launch"): corrected
siblings that replace a parent in serving (`satbank/serving.py`, REPLACED).

Each sibling asks the parent's own question. It calls the parent for the
stem, the numbers, the rationale, the tier and the format, and then prints a
different set of wrong answers: the parent's named mistakes, kept, plus the
named mistakes that land on the *other* side of the key, so the key is no
longer the largest or the smallest option every time.

    exchange_fee_alt1          the fee itself given as the payout, the fee taken off
                               the rate, the decimal moved left; beside the parent's
                               mistakes, which all land above the payout
    rate_product_alt1          the capacity rounded before multiplying, each of the
                               nine projects read as the whole capacity, the pounds
                               for one baked good, the price per ounce kept
    cube_density_alt2          the edge cubed as three times the edge, the surface
                               area used for the volume
    cube_density_easy1_alt1    the volume cubed because it is in cubic units; a
                               product with one zero too many or too few; the
                               decimal point moved one place in the division
    area_convert_alt1          the factor cubed, as for a volume; the area squared
                               along with the factor
    part_rate_alt1             the numerator or the denominator of the fraction
                               used alone
    chain_unknown_alt1         the same two ratios with a constant above 1 as well
                               as below it, so the inverted answers fall on both
                               sides of the key
    repeated_factor_alt1       the base and the exponent swapped, the growth read
                               as simple, "doubled" read as gaining twice the balance
    convert_chain_alt1         a new chain, both units stated against a shared unit,
                               so one step multiplies and the other divides and the
                               slips fall on both sides of the key

Every sibling keeps the parent's guards and adds one of its own (`_fair`): a
draw whose four printed options give the key away by their shape alone -- the
key as the hub the others are x2, /2, x10 or reciprocals of, the midpoint of
two options, the middle of an evenly spaced set, or three spreads away from
the other three -- is picked again, and if no fair pick exists, redrawn.
"""

from __future__ import annotations

import random
import re
from math import gcd

from ....item import Item, ItemError
from ..values import Q, dec, mcq, places_needed, q, sig, snap, spr
from . import kinds as K
from . import ratios as R
from . import rates as T
from . import units as U
from . import variety as V

__all__ = ["exchange_fee_alt1", "rate_product_alt1", "cube_density_alt2",
           "cube_density_easy1_alt1", "area_convert_alt1", "part_rate_alt1",
           "chain_unknown_alt1", "repeated_factor_alt1", "convert_chain_alt1"]


# ------------------------------------------------------------------ helpers

_SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10),
           Q(1, 100))


def _related(a: Q, b: Q) -> bool:
    """b is a x2, /2, x3, x10, ..., the reciprocal or the square of a (or a of b)."""
    if a == 0 or b == 0:
        return False
    return b / a in _SIMPLE or a * b == 1 or b == a * a or a == b * b


def _fair(key: Q, wrong: list) -> bool:
    """False when the shape of the four values alone points at the key."""
    vals = [key] + list(wrong)
    edges = [sum(_related(vals[i], vals[j]) for j in range(4) if j != i)
             for i in range(4)]
    top = max(edges)
    if top >= 2 and edges.count(top) == 1 and edges[0] == top:
        return False                                             # the hub
    spread_ = max(wrong) - min(wrong)
    gap = min(abs(key - w) for w in wrong)
    if spread_ > 0 and gap >= 3 * spread_:
        return False                                             # the outlier
    for i in range(3):
        for j in range(i + 1, 3):
            if 2 * key == wrong[i] + wrong[j]:
                return False                                     # the midpoint
    s = sorted(vals)
    if s[1] - s[0] == s[2] - s[1] == s[3] - s[2] and key in (s[1], s[2]):
        return False                                             # evenly spaced
    return True


def _choose(key, mistakes, rng: random.Random, weights=(1, 1, 1, 1), places=2,
            tries: int = 12, also=None) -> list:
    """Three named wrong answers, some below the key and some above.

    `values.spread`, with two differences: a value may carry up to `places`
    decimals (a constant here prints to four), and a pick whose shape gives
    the key away (`_fair`) is made again. The weights are indexed by how many
    of the three fall below the key, which is the key's letter: 0 is A. A
    sibling may pass `also`, one more test of (key, wrong values) a pick must
    pass.
    """
    k = q(key)
    seen = {k}
    below, above = [], []
    for reason, value in mistakes:
        if value is None:
            continue
        v = q(value)
        if v <= 0 or v in seen or (v * 10 ** places).denominator != 1:
            continue
        seen.add(v)
        (below if v < k else above).append((reason, v))
    counts = [b for b in range(4) if b <= len(below) and 3 - b <= len(above)
              and weights[b] > 0]
    if not counts:
        raise ItemError("the pool cannot name three wrong answers")
    for _ in range(tries):
        b = rng.choices(counts, [weights[c] for c in counts])[0]
        pick = rng.sample(below, b) + rng.sample(above, 3 - b)
        if _fair(k, [v for _, v in pick]) and (also is None
                                                or also(k, [v for _, v in pick])):
            return pick
    raise ItemError("every pick of three gives the key away by its shape")


def _unmirrored(key: Q, wrong: list) -> bool:
    """False when two wrong values are the key times r and the key over r
    (17, 68, 272): the key is then the middle of a geometric run of three."""
    return not any(wrong[i] * wrong[j] == key * key
                   for i in range(3) for j in range(i + 1, 3))


def _rebuild(it: Item, name: str, kind: str, mistakes, rng: random.Random, *,
             weights=(1, 1, 1, 1), decimals=2, also=None, **mcq_kw) -> Item:
    """The parent's item, under the sibling's name and kind, with new options."""
    P = dict(it.params, kind=kind)
    key = q(it.key)
    if it.fmt == "spr":
        return spr(name, it.skill, it.difficulty, it.seed, it.stem, key,
                   it.rationale, mistakes=mistakes, params=P, table=it.table,
                   figure=it.figure)
    picked = _choose(key, mistakes, rng, weights, decimals, also=also)
    return mcq(name, it.skill, it.difficulty, it.seed, it.stem, key, picked, rng,
               it.rationale, params=P, table=it.table, figure=it.figure, **mcq_kw)


def _cents(v) -> Q:
    return snap(v, Q(1, 100))


def _num(v, cap: int = 4) -> str:
    return dec(v, places_needed(v, cap))


# ============================================================ EXCHANGE FEE

def exchange_fee_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.exchange_fee with mistakes on both sides of the payout."""
    it = T.exchange_fee(rng, seed, fmt=fmt)
    P = it.params
    A, r, f = q(P["amount"]), Q(*P["rate"]), q(P["fee"])
    single = re.search(r"exchange rate is 1 (.+?) = ", it.stem).group(1)
    conv = A * r
    key = conv * (1 - f / 100)
    fs, rs = dec(f, 0), _num(r)
    mistakes = [
        # below the payout
        (f"found the {fs}% fee itself rather than what is left after it",
         _cents(conv * f / 100)),
        (f"took the {fs}% off the exchange rate as {_num(f / 100)}, using "
         f"{_num(r - f / 100)} dollars per {single}",
         _cents(A * (r - f / 100)) if r > f / 100 else None),
        (f"moved the decimal point one place to the left in the rate, using "
         f"{_num(r / 10, 5)}", _cents(key / 10)),
        # above it
        ("converted correctly but never took the fee off", conv),
        (f"added the {fs}% fee instead of taking it off",
         _cents(conv * (1 + f / 100))),
        ("moved the decimal point one place to the right in the rate and never "
         "took the fee off", conv * 10),
        (f"divided by the {rs} where each {single} buys that many dollars and so "
         f"multiplies", _cents((A / r) * (1 - f / 100))),
        ("subtracted the fee as though it were a number of dollars", conv - f),
    ]
    return _rebuild(it, "rr.exchange_fee_alt1", "rr_exchange_fee_alt1", mistakes,
                    rng, style="money", cents=True)


# ============================================================ RATE PRODUCT

def rate_product_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.rate_product with mistakes on both sides of the product."""
    it = T.rate_product(rng, seed, fmt=fmt)
    P = it.params
    frame = P["frame"]
    first, second = q(P["first"]), q(P["second"])
    thousandth = Q(1, 1000)
    if frame == "density_price":
        d, p = first, second
        mistakes = [
            ("divided the density by the price", snap(d / p, thousandth)),
            ("subtracted the density from the price", p - d),
            ("added the two rates", d + p),
            ("divided the price by the density, which cancels nothing",
             snap(p / d, thousandth)),
            ("gave the price of an ounce as the price of a cubic inch, never "
             "using the density", p),
        ]
        weights = (1, 1, 1, 1)
    elif frame == "power_hours":
        F, h, O = first, second, q(P["other"])
        H = dec(h, 0)
        rough = sig(F, 1)
        mistakes = [
            (f"gave the power capacity itself, never multiplying by the {H} hours "
             f"it ran for", sig(F, 2)),
            (f"gave the capacity of all twenty projects, using neither the nine nor "
             f"the {H} hours", sig(O, 2)),
            (f"divided by the {H} hours where the hours multiply", sig(F / h, 2)),
            (f"rounded {dec(F, 0)} to {dec(rough, 0)} before multiplying by the "
             f"{H} hours", sig(rough * h, 2)),
            ("multiplied the capacity of all twenty projects by the hours instead",
             sig(O * h, 2)),
            (f"multiplied by 9 as well, as though each of the nine projects had "
             f"{dec(F, 0)} MW", sig(9 * F * h, 2)),
        ]
        # three of the six fall below the product only here, so this frame
        # carries the D keys the recipe frame cannot
        weights = (1.5, 0.55, 0.7, 3)
    else:                                                            # recipe
        m = re.search(r"to make ([\d,]+) signature (.+?) \(", it.stem)
        goods = m.group(2)
        one = re.search(r"for each (\w+)\.", it.stem).group(1)
        f, s = first, second
        mistakes = [
            (f"found the pounds per {one} and stopped, never multiplying by the "
             f"{dec(s, 0)} {goods}",
             snap(f / 16, thousandth)),
            (f"divided the {dec(s, 0)} {goods} by 16, never using the {_num(f)} "
             f"ounces each one needs", snap(s / 16, thousandth)),
            ("divided by 12 rather than by the 16 ounces in a pound",
             snap(f * s / 12, thousandth)),
            ("added the two given numbers", f + s),
            ("stopped at the ounces and never divided by the 16 ounces in a pound",
             f * s),
            ("multiplied by 16 where the ounces had to be divided by it",
             f * s * 16),
        ]
        weights = (1, 1, 1, 1)
    return _rebuild(it, "rr.rate_product_alt1", "rr_rate_product_alt1", mistakes,
                    rng, weights=weights, decimals=3)


# ============================================================ CUBE DENSITY

def cube_density_alt2(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.cube_density (a mass from a density and an edge) with mistakes on both
    sides of the mass: the cube read as three times the edge, and the surface
    area read as the volume, fall above it when the edge is short."""
    it = U.cube_density(rng, seed, fmt=fmt)
    P = it.params
    if P["ask"] != "mass":
        raise ItemError("this sibling asks for a mass")
    d, e = q(P["density"]), Q(*P["edge"])
    if e in (2, 3):
        # 2.00 m makes the face and the edge answers a half and a quarter of the
        # key, so the key is the option the others are simple fractions of
        raise ItemError("a whole-number edge makes the key the hub")
    E = dec(e, 2)
    whole = Q(1)
    mistakes = [
        ("multiplied by the edge instead of by the volume, so two of the three "
         "dimensions were never used", snap(d * e, whole)),
        ("multiplied by the area of one face rather than the volume",
         snap(d * e ** 2, whole)),
        ("divided by the edge where the density multiplies by the volume",
         snap(d / e, whole)),
        ("divided by the volume instead of multiplying by it", snap(d / e ** 3, whole)),
        (f"multiplied by 3 × {E} instead of {E}³, reading the cube as three times "
         f"the edge", snap(3 * d * e, whole)),
        (f"multiplied by the surface area, 6 × {E}², rather than the volume",
         snap(6 * d * e ** 2, whole)),
    ]
    # an edge under 1 meter puts every mistake above the mass (key A); over 1
    # meter only the two new ones can land above it, so one above is weighted up
    return _rebuild(it, "rr.cube_density_alt2", "rr_cube_density_alt2", mistakes, rng,
                    weights=(1, 3, 0.8, 0.8), decimals=0, places=P["places"], round_to=whole)


# ====================================================== CUBE DENSITY, EASY 1

def _zeros(v: Q) -> int:
    """How many zeros a whole number ends in: 1,500 -> 2."""
    z = 0
    while v.denominator == 1 and v != 0 and v % 10 == 0:
        v, z = v / 10, z + 1
    return z


# metal, snow, sand, water (a mass); rock, foam, honey (a density). Sand and
# water key B or C (their slips below sit three spreads or more under the
# product, so D is never fair), rock and honey key A, B or C, and foam and the
# metal sample reach D most often, so the frames are drawn at these rates.
_CE_FRAME_WEIGHTS = (1, 1, 0.6, 0.6, 1, 1.4, 1)


def cube_density_easy1_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.cube_density_easy1 with named mistakes on both sides of the key.

    The parent's slips (dividing, adding or subtracting the two numbers) all
    land below a mass and above a density, so the frame alone decided the
    letter. Here a mass also has the volume cubed because its unit is cubic,
    and, where the density ends in zeros, the product written with one zero too
    many or too few; a density also has the decimal point moved one place
    either way in the division, which is the slip dividing by a decimal
    invites (one of the two ways per item). Each frame then has named mistakes
    on both sides of its key."""
    frame = rng.choices(range(len(V.CE_FRAMES)), _CE_FRAME_WEIGHTS)[0]
    it = V.cube_density_easy1(rng, seed, frame=frame, fmt=fmt)
    P = it.params
    d, v, m = q(P["density"]), q(P["volume"]), q(P["mass"])
    vu = re.search(r"cubic (centimeters|meters)", it.stem).group(1)
    V3 = f"{_num(v)}³"
    D_, Vs, M_ = _num(d), _num(v), _num(m)
    # one slip of place value per item, never both: 400, 4,000 and 40,000 side
    # by side give the middle one away
    up = rng.random() < 0.5
    if P["ask"] == "mass":
        z = _zeros(d)
        mistakes = [
            ("divided the density by the volume instead of multiplying",
             V._near(d / v, m)),
            ("divided the volume by the density, the rate upside down",
             V._near(v / d, m)),
            ("added the density and the volume instead of multiplying", d + v),
            ("subtracted the volume from the density instead of multiplying",
             V._tidy(d - v)),
            (f"cubed the {Vs} because the volume is in cubic {vu}, though it "
             f"is already a volume, and multiplied by {V3}",
             d * v ** 3 if v ** 3 <= 1000 else None),
            # 150 x 7 is worked as 15 x 7 with the zero put back on afterwards
            (f"multiplied {D_} by {Vs} with one zero too many",
             m * 10 if z and up else None),
            (f"multiplied {D_} by {Vs} with one zero too few",
             m / 10 if z and not up else None),
        ]
        weights = (1, 1.3, 0.8, 8)
    else:
        mistakes = [
            ("divided the volume by the mass, the rate upside down",
             V._near(v / m, d)),
            (f"cubed the {Vs} because the volume is in cubic {vu}, though it "
             f"is already a volume, and divided by {V3}", V._near(m / v ** 3, d)),
            ("subtracted the volume from the mass instead of dividing",
             V._tidy(m - v)),
            ("added the mass and the volume instead of dividing", m + v),
            ("multiplied the mass by the volume instead of dividing",
             m * v if m * v <= 1000 else None),
            (f"moved the decimal point one place to the right in {M_} ÷ {Vs}",
             d * 10 if up else None),
            (f"moved the decimal point one place to the left in {M_} ÷ {Vs}",
             V._tidy(d / 10) if not up else None),
        ]
        weights = (1.2, 1, 1.3, 8)
    return _rebuild(it, "rr.cube_density_easy1_alt1", "rr_cube_density_easy1_alt1",
                    mistakes, rng, weights=weights, also=_unmirrored)


# ============================================================ AREA CONVERT

_SAID = re.compile(r"\(1 ([a-z ]+?) = ([\d.,]+) ([a-z ]+?)\)")


def area_convert_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.area_convert with mistakes above the key as well as below it: the
    factor cubed as though for a volume, and the area squared with it."""
    # A whole factor (yards to the mile) keeps the key at B or C: the product is
    # too far above every slip below it to sit at D fairly. The decimal factors
    # (feet to the meter) reach A and D, so they are drawn more often.
    frame = rng.choices(["town", "farm", "rug", "equiv_k"], [0.7, 0.7, 1.5, 3])[0]
    it = K.area_convert(rng, seed, frame=frame, fmt=fmt)
    P = it.params
    n, f = q(P["n"]), q(P["factor"])
    rounded = P["places"] == 1
    key = q(it.key)
    step = Q(1, 10) if rounded else K._to_precision(key)
    big1, shown_f, small = _SAID.search(it.stem).groups()
    sn = dec(n, places_needed(n, 3))

    def at(v):
        return snap(v, step)
    mistakes = [
        (f"multiplied by {shown_f} once, as though an area converted like a length",
         at(n * f)),
        (f"divided {shown_f} by the area, and only once", at(f / n)),
        (f"divided {shown_f}² by the area rather than multiplying the area by it",
         at(f ** 2 / n)),
        (f"divided by {shown_f}² where each square {big1} is {shown_f}² square "
         f"{small} and so multiplies", at(n / f ** 2)),
        (f"multiplied by 2 × {shown_f}, doubling the factor instead of squaring it",
         at(n * 2 * f)),
        # cubing 1,000 or 1,760 lands a thousand times off the key, a number no
        # student weighs against it, so the volume slip is offered for the
        # smaller factors only
        (f"multiplied by {shown_f}³, as though an area converted like a volume",
         at(n * f ** 3) if f <= 100 else None),
        (f"squared the area as well as the factor, ({sn} × {shown_f})²",
         at((n * f) ** 2)),
    ]
    kw = {"places": 1} if rounded else {}
    return _rebuild(it, "rr.area_convert_alt1", "rr_area_convert_alt1", mistakes, rng,
                    weights=(1.5, 1.4, 0.8, 4),
                    decimals=1 if rounded else places_needed(key, 3), round_to=step,
                    **kw)


# =============================================================== PART RATE

def part_rate_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.part_rate with the fraction's numerator or denominator used alone, which
    puts named mistakes below the total as well as above it."""
    # 3/5 and 5/8 are the fractions with three named mistakes below the total,
    # and 2/5 and 3/8 the ones with two, so they are drawn more often
    frac = rng.choices(K._FRACTIONS, [1, 1, 1, 1, 1, 1.5, 2.5, 1.5, 2.5])[0]
    it = K.part_rate(rng, seed, frac=frac, fmt=fmt)
    P = it.params
    p, qd, A, n = P["p"], P["q"], q(P["base"]), P["periods"]
    f = Q(p, qd)
    per = re.search(r"each (week|month)", it.stem).group(1)
    money = "$" in it.stem
    mistakes = [
        (f"found one {per}'s amount and stopped", A * f),
        (f"found the part not kept, 1 − {p}/{qd} of the total", (1 - f) * A * n),
        (f"never took the {p}/{qd}", A * n),
        (f"divided by {p}/{qd} instead of multiplying by it",
         A * n / f if (A * n / f).denominator == 1 else None),
        (f"divided by {qd} and never multiplied by {p}", A * n / qd if p > 1 else None),
        (f"multiplied by {p} and never divided by {qd}", A * n * p if p > 1 else None),
    ]
    return _rebuild(it, "rr.part_rate_alt1", "rr_part_rate_alt1", mistakes, rng,
                    weights=(1, 1, 1.5, 3), style="money" if money else "plain")


# =========================================================== CHAIN UNKNOWN

_MULTS = [Q(2), Q(4), Q(5), Q(8), Q(10), Q(16), Q(20), Q(25), Q(32), Q(40)]
# n = 1.25 and (beside a 5) 1.6 are the constants above 1 whose three inverted
# readings (1/n, and 1/n divided by c once or twice) sit close enough below n
# to be printed with it as the largest option without standing three spreads
# clear of them, so 1.25 is drawn twice as often as the others (not more: a
# value that keys a third of the items is a giveaway of its own)
_PARTS = [Q(1, 2), Q(1, 4), Q(1, 5), Q(1, 8), Q(1, 10), Q(4, 5), Q(5, 8)]
_PART_WEIGHTS = [1, 1, 1, 1, 1, 2, 1]


def chain_unknown_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.chain_unknown, with the constant n above 1 in most draws as well as below
    it. Below 1 (the parent's draws) every named mistake lands above the key; above
    1 the two inverted readings land below it, so the key moves along the options."""
    c = q(rng.choice([2, 3, 4, 5, 6, 8, 10]))
    first = q(rng.randrange(12, 400)) / 10
    mult = (rng.choice(_MULTS) if rng.random() < 0.22
            else rng.choices(_PARTS, _PART_WEIGHTS)[0])
    second = first * mult / c
    it = R.chain_unknown(rng, seed, c=c, first=first, second=second, fmt=fmt)
    key = q(it.key)
    C, F, S = dec(c, 0), _num(first), _num(second)
    ab = _num(first / c)
    mistakes = [
        (f"divided the two stated values without first taking the {C} off the "
         f"left-hand side", first / second),
        (f"multiplied by {C} where the {C} had to be divided out", first * c / second),
        (f"took the {C} off to get a/b = {ab}, then divided {S} by it, the wrong way "
         f"round", second * c / first),
        (f"divided {S} by {F}, the wrong way round and without taking the {C} off",
         second / first),
        (f"multiplied {F} by {C} instead of dividing, then divided {S} by that, the "
         f"wrong way round", second / (first * c)),
    ]
    if places_needed(key, 5) > 4:
        raise ItemError("the constant does not print inside four decimals")
    return _rebuild(it, "rr.chain_unknown_alt1", "rr_chain_unknown_alt1",
                    [(r, v if places_needed(v, 5) <= 4 else None) for r, v in mistakes],
                    rng, weights=(1, 0.8, 1, 9), decimals=4)


# ========================================================= REPEATED FACTOR

_WORD = {2: "doubled", 3: "tripled", 4: "quadrupled"}


def repeated_factor_alt1(rng: random.Random, seed: int, *, fmt=None) -> Item:
    """rr.repeated_factor with named mistakes below the deposit as well as above."""
    # Three named mistakes fall below the deposit only for 2 or 4 over 3 years
    # (one year too many, 3 to the 2nd or 4th beside 2 or 4 cubed, and the
    # factor misread), so three years is drawn more often for those factors.
    factor = rng.choice([2, 2, 2, 3, 4, 5])
    years = rng.choices([2, 3, 4, 5, 6],
                        [1, 3, 1, 1, 1] if factor in (2, 4) else [1, 1, 1, 1, 1])[0]
    it = R.repeated_factor(rng, seed, factor=factor, years=years, fmt=fmt)
    P = it.params
    T_, y, f = q(P["total"]), P["years"], P["factor"]
    key = T_ / f ** y
    mistakes = [
        # below the deposit
        (f"counted {R._years(y + 1)} rather than the {y} between the two dates",
         _cents(key / f)),
        (f"divided by {y}{R._sup(f)} instead of {f}{R._sup(y)}, swapping the base "
         f"and the exponent", _cents(T_ / y ** f) if y ** f != f ** y else None),
        (f"read '{_WORD.get(f)}' as gaining {f} times the balance each year, a "
         f"factor of {f + 1}", _cents(T_ / (f + 1) ** y) if f in _WORD else None),
        # above it
        (f"counted {R._years(y - 1)} rather than the {y} between the two dates",
         key * f if y > 1 else None),
        (f"multiplied the {R._years(y)} by {f} instead of using {f} as a repeated "
         f"factor", _cents(T_ / (f * y))),
        (f"divided by {f} once", T_ / f),
        ("treated the growth as simple, adding "
         + ("the deposit" if f == 2 else f"{f - 1} times the deposit")
         + " each year", _cents(T_ / (1 + y * (f - 1)))),
    ]
    return _rebuild(it, "rr.repeated_factor_alt1", "rr_repeated_factor_alt1",
                    mistakes, rng, weights=(1, 1, 1, 4))


# ========================================================= CONVERT CHAIN, ALT 1

_ONE = {"gallons": "gallon", "quarts": "quart", "pints": "pint", "cups": "cup",
        "fluid ounces": "fluid ounce", "yards": "yard", "feet": "foot",
        "inches": "inch", "weeks": "week", "days": "day", "hours": "hour",
        "miles": "mile", "furlongs": "furlong", "fathoms": "fathom"}
_LENGTH = {"yards", "feet", "inches", "miles", "furlongs", "fathoms"}

# (shape, shared unit, (unit, count), (unit, count)). Both units are
# stated against the shared one. "big": the shared unit is the larger, as
# 1 gallon = 4 quarts and 1 gallon = 16 cups, so the given unit divides into
# it and the asked unit multiplies out of it. "small": the shared unit is the
# smaller, as 1 quart = 32 fluid ounces and 1 cup = 8 fluid ounces, so the
# given unit multiplies into it and the asked unit divides out of it. Either
# way one step multiplies and the other divides. Every count is exact, as the
# official items print them (2.10, 2.13, 2.20).
_SHARED = [
    ("big", "gallons", ("quarts", 4), ("cups", 16)),
    ("big", "gallons", ("quarts", 4), ("pints", 8)),
    ("big", "gallons", ("pints", 8), ("cups", 16)),
    ("big", "gallons", ("pints", 8), ("fluid ounces", 128)),
    ("big", "quarts", ("cups", 4), ("fluid ounces", 32)),
    ("big", "quarts", ("pints", 2), ("cups", 4)),
    ("big", "yards", ("feet", 3), ("inches", 36)),
    ("big", "fathoms", ("yards", 2), ("feet", 6)),
    ("big", "miles", ("furlongs", 8), ("yards", 1760)),
    ("big", "weeks", ("days", 7), ("hours", 168)),
    ("small", "fluid ounces", ("quarts", 32), ("cups", 8)),
    ("small", "fluid ounces", ("pints", 16), ("cups", 8)),
    ("small", "fluid ounces", ("gallons", 128), ("cups", 8)),
    ("small", "fluid ounces", ("quarts", 32), ("pints", 16)),
    ("small", "cups", ("gallons", 16), ("pints", 2)),
    ("small", "cups", ("quarts", 4), ("pints", 2)),
    ("small", "inches", ("yards", 36), ("feet", 12)),
    ("small", "hours", ("weeks", 168), ("days", 24)),
]


def _md(entry, flip) -> tuple:
    """(m, d): the factor that multiplies and the one that divides, n A -> C.
    big: n / ca of the shared unit, times cc. small: n x ca of it, over cc."""
    shape, _, (_, ca), (_, cc) = entry
    if flip:
        ca, cc = cc, ca
    return (cc, ca) if shape == "big" else (ca, cc)


def _three_below(m: int, d: int) -> bool:
    """The key n m / d has three named slips below it: n / d, n / (m d), and
    n / m, which is below only when d < m squared. Only then can it be D."""
    return m < d < m * m


_DIRECTED = [(i, f) for i in range(len(_SHARED)) for f in (False, True)]
# the chains whose key can be D are drawn more often, since every other chain
# keys A, B or C (each of their slips below the key divides by a factor, which
# leaves the key three spreads clear of them); D is weighted up for the same
# reason, and is taken whenever a fair pick of three below exists
_CHAIN_LETTERS = (0.5, 0.6, 1, 30)
_DIRECTED_WEIGHTS = [4 if _three_below(*_md(_SHARED[i], f)) else 1 for i, f in _DIRECTED]


def convert_chain_alt1(rng: random.Random, seed: int, *, chain=None, n=None,
                       flip=None, fmt=None) -> Item:
    """rr.convert_chain with one step that multiplies and one that divides.

    The parent's chain runs one way (furlongs to yards to feet), so every honest
    mistake (a factor left out, a factor used upside down) lands below the key
    and the key is D. Here both units are stated against a shared unit, and
    the answer is n x m / d: multiplying by both lands above it, dividing by
    both or turning both steps round lands below it, and the one-step slips
    fall on either side.
    """
    if chain is None:
        chain, flip_ = rng.choices(_DIRECTED, _DIRECTED_WEIGHTS)[0]
        flip = flip_ if flip is None else flip
    shape, X, (A, ca), (C, cc) = _SHARED[chain]
    if flip:
        (A, ca), (C, cc) = (C, cc), (A, ca)
    m, d = _md(_SHARED[chain], flip)
    step = d // gcd(m, d)
    if n is None:
        if _three_below(m, d) and rng.random() < 0.7:
            # a measure that divides cleanly by both factors, so dividing by
            # both prints, and the third slip below the key is on the page
            unit = step * (m * d // gcd(m * d, 100)) // gcd(step, m * d // gcd(m * d, 100))
            n = unit * rng.randrange(1, max(3, 1500 // unit))
        else:
            n = step * rng.randrange(2, max(4, 400 // step))
    n = q(n)
    key = n * m / d
    if n <= 0 or key.denominator != 1:
        raise ItemError("the converted measure has to be a whole number")
    if n in (ca, cc):
        raise ItemError("a measure equal to a stated count makes one shared unit")
    a1, c1, x1 = _ONE[A], _ONE[C], _ONE[X]
    N, M, D_ = dec(n, 0), f"{m:,}", f"{d:,}"
    if shape == "big":
        said = [f"1 {x1} = {ca:,} {A}", f"1 {x1} = {cc:,} {C}"]
    else:
        said = [f"1 {a1} = {ca:,} {X}", f"1 {c1} = {cc:,} {X}"]
    if rng.random() < 0.5:
        said.reverse()
    said = " and ".join(said)
    # the parent's wording, which the prose gate reads as ending a sentence
    stem = (f"A distance of {N} {A} is equivalent to how many {C} ({said})?"
            if A in _LENGTH else
            f"How many {C} are equivalent to {N} {A} ({said})?")
    if shape == "big":
        names = {
            "both_mul": f"multiplied by both {M} and {D_}, where the {D_} {A} in "
                        f"{U._a(x1)} {x1} divides",
            "both_div": f"divided by both {M} and {D_}, where the {M} {C} in "
                        f"{U._a(x1)} {x1} multiplies",
            "turned": f"multiplied by {D_} and divided by {M}, each step the wrong "
                      f"way round",
            "only_d": f"found the number of {X} and stopped, never multiplying by "
                      f"the {M} {C} in each",
            "only_m": f"multiplied by {M} and never divided by the {D_} {A} in "
                      f"{U._a(x1)} {x1}",
            "wrong_d": f"multiplied by {D_} where it divides, and never used the {M}",
            "wrong_m": f"divided by {M} where it multiplies, and never used the {D_}",
        }
        first = n / d
        rationale = (f"Each {x1} is {ca:,} {A} and also {cc:,} {C}, so the {A} "
                     f"divide by {ca:,} to give {X} and the {X} multiply by "
                     f"{cc:,} to give {C}: ")
        rationale += (f"{N} ÷ {D_} = {_num(first)} {X if first != 1 else x1}, and {_num(first)} × {M} = "
                      f"{dec(key, 0)} {C}." if first.denominator == 1 else
                      f"{N} × {M} ÷ {D_} = {dec(key, 0)} {C}.")
    else:
        names = {
            "both_mul": f"multiplied by both {M} and {D_}, where the {D_} {X} in "
                        f"{U._a(c1)} {c1} divides",
            "both_div": f"divided by both {M} and {D_}, where the {M} {X} in "
                        f"{U._a(a1)} {a1} multiplies",
            "turned": f"multiplied by {D_} and divided by {M}, each step the wrong "
                      f"way round",
            "only_d": f"divided by {D_} and never multiplied by the {M} {X} in "
                      f"{U._a(a1)} {a1}",
            "only_m": f"found the number of {X} and stopped, never dividing by the "
                      f"{D_} in {U._a(c1)} {c1}",
            "wrong_d": f"multiplied by {D_} where it divides, and never used the {M}",
            "wrong_m": f"divided by {M} where it multiplies, and never used the {D_}",
        }
        rationale = (f"Each {a1} is {ca:,} {X} and each {c1} is {cc:,} {X}, so the "
                     f"{A} multiply by {ca:,} to give {X} and the {X} divide by "
                     f"{cc:,} to give {C}: {N} × {M} = {dec(n * m, 0)} {X}, and "
                     f"{dec(n * m, 0)} ÷ {D_} = {dec(key, 0)} {C}.")
    values = {"both_mul": n * m * d, "both_div": n / (m * d), "turned": n * d / m,
              "only_d": n / d, "only_m": n * m, "wrong_d": n * d, "wrong_m": n / m}
    # a slip a thousand times off the key is a number no student weighs beside it
    mistakes = [(names[k], v if Q(1, 1000) < v / key < 1000 else None)
                for k, v in values.items()]
    P = {"kind": "rr_convert_chain_alt1", "n": [n.numerator, n.denominator],
         "shape": shape, "given": ca, "asked": cc}
    skill = "a conversion in two steps"
    fmt = fmt or ("spr" if rng.random() < 0.5 else "mcq")
    if fmt == "spr":
        return spr("rr.convert_chain_alt1", skill, "medium", seed, stem, key,
                   rationale, mistakes=mistakes, params=P)
    picked = _choose(key, mistakes, rng, _CHAIN_LETTERS, also=_unmirrored)
    return mcq("rr.convert_chain_alt1", skill, "medium", seed, stem, key, picked,
               rng, rationale, params=P)
