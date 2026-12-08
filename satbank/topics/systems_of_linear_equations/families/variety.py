"""Wave m1 siblings: new situations for two rates, and an easy count-and-total.

`two_rates_alt1` and `two_rates_alt2` are the mathematics of `sys.two_rates`
(two parts done at two rates, a total amount, and the time at the faster rate a
whole multiple of the time at the slower one; how much was done at the faster
rate?) set in new situations. alt1 keeps it a journey (train, truck, bicycle
race, tour boat); alt2 makes the rate a rate of work or flow (printer, tractors,
pipes, a download, a packing line). The named wrong answers are the parent's
nine (five below the key, one between the key and the total, three at or above
the total), computed the same way, with the wording fitted to the situation.

`purchase_solve_easy1` is the official easy item 1.12 (Sadie's novels and
magazines): a count total beside a value total with small, friendly numbers, so
the pair can be found in one step or by a quick check, and the question asks
for one of the two counts directly.

Nothing here touches the parent templates or their pools.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis
from ..kit import (choices, coef, griddable, gridin_pool, money, num, pick, q,
                   sent)

__all__ = ["two_rates_alt1", "two_rates_alt2", "purchase_solve_easy1", "split_total"]


def _times(k) -> str:
    return {2: "twice", 3: "three times", 4: "four times",
            5: "five times"}[int(q(k))]


def _article(v) -> str:
    """'a' or 'an' before a whole number read aloud: an 8, an 11, an 810, a 1,100."""
    digits = str(int(q(v)))
    head = digits[:2] if len(digits) % 3 == 2 else ""
    return "an" if digits[0] == "8" or head in ("11", "18") else "a"


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


# ---------------------------------------------------- two rates, new places
#
# Each scene names its own realistic speeds (slow list, fast list), the time unit
# the ratio is stated in, and the words its wrong answers use. "{k}" prints
# "twice", "three times", ...; the total is built from a whole number of slow
# time units so both parts come out whole.

JOURNEYS = [
    dict(key="train", v1=[30, 40, 45, 50], v2=[70, 80, 90, 100], t=[1, 2, 3],
         unit="kilometers", slow_part="the mountain section",
         fast_part="the plains section", time="hours",
         text="A freight train made {a} {m}-kilometer trip. It traveled through the "
              "mountains at {v1} kilometers per hour and across the plains at {v2} "
              "kilometers per hour. The train spent {k} as many hours crossing the "
              "plains as it spent in the mountains. How many kilometers did the "
              "train travel across the plains?"),
    dict(key="truck", v1=[20, 24, 25, 30], v2=[50, 55, 60, 65], t=[1],
         unit="miles", slow_part="the city driving",
         fast_part="the highway driving", time="hours",
         text="On Monday, a delivery truck drove a total of {m} miles, partly on city "
              "streets and partly on the highway. Its average speed was {v1} miles "
              "per hour on city streets and {v2} miles per hour on the highway, and "
              "it was on the highway for {k} as many hours as it was on city "
              "streets. How many miles did the truck drive on the highway on "
              "Monday?"),
    dict(key="race", v1=[12, 14, 15, 16, 18], v2=[28, 30, 32, 35], t=[1],
         unit="kilometers", slow_part="the climbs", fast_part="the flat sections",
         time="hours",
         text="In {a} {m}-kilometer bicycle race, Lucia averaged {v1} kilometers per "
              "hour on the climbs and {v2} kilometers per hour on the flat sections. "
              "She rode for {k} as many hours on the flat sections as on the "
              "climbs. How many kilometers of the race did Lucia ride on the flat "
              "sections?"),
    dict(key="boat", v1=[4, 5, 6, 8], v2=[12, 15, 16, 18, 20], t=[1],
         unit="miles", slow_part="the river", fast_part="the open lake",
         time="hours",
         text="A tour boat spent {k} as many hours on the open lake as on the "
              "river during a trip of {m} miles. On the river, where a speed limit "
              "applies, the boat traveled at {v1} miles per hour; on the lake it "
              "traveled at {v2} miles per hour. For how many miles of the trip was "
              "the boat on the lake?"),
]

WORK = [
    dict(key="printer", v1=[6, 8, 10, 12], v2=[20, 24, 25, 30, 40], t=[5, 10, 15],
         unit="pages", slow_part="high-quality mode", fast_part="draft mode",
         time="minutes",
         text="An office printer prints {v1} pages per minute in high-quality mode "
              "and {v2} pages per minute in draft mode. For one job, the printer ran "
              "in draft mode for {k} as many minutes as in high-quality mode and "
              "printed {m} pages in all. How many pages did the printer print in "
              "draft mode?"),
    dict(key="tractor", v1=[2, 3, 4], v2=[5, 6, 8, 10], t=[4, 5, 6, 8],
         unit="acres", slow_part="the older tractor", fast_part="the newer tractor",
         time="hours",
         text="A farmer plowed {m} acres in one week using two tractors. The older "
              "tractor plows {v1} acres per hour, and the newer tractor plows {v2} "
              "acres per hour. The farmer used the newer tractor for {k} as many "
              "hours as the older tractor. How many acres did the newer tractor "
              "plow?"),
    dict(key="pipes", v1=[3, 4, 5, 6], v2=[10, 12, 15, 20], t=[10, 15, 20, 30],
         unit="gallons", slow_part="the small pipe", fast_part="the large pipe",
         time="minutes",
         text="A storage tank was filled with {m} gallons of water, first through a "
              "small pipe and then through a large pipe. The small pipe delivers "
              "{v1} gallons per minute, the large pipe delivers {v2} gallons per "
              "minute, and the large pipe was open for {k} as many minutes as the "
              "small pipe. How many gallons of water entered the tank through the "
              "large pipe?"),
    dict(key="download", v1=[2, 4, 5, 6], v2=[15, 20, 25, 30], t=[5, 10, 20],
         unit="megabytes", slow_part="the cellular network", fast_part="Wi-Fi",
         time="seconds",
         text="While a phone downloaded {a} {m}-megabyte update, it was connected "
              "first to a cellular network, which delivered {v1} megabytes per "
              "second, and then to Wi-Fi, which delivered {v2} megabytes per "
              "second. The phone spent {k} as many seconds on Wi-Fi as on the "
              "cellular network. How many megabytes of the update were downloaded "
              "over Wi-Fi?"),
    dict(key="packing", v1=[10, 12, 15, 20], v2=[30, 36, 40, 45, 50], t=[1, 2],
         unit="boxes", slow_part="packing by hand",
         fast_part="the conveyor belt", time="hours",
         text="Volunteers at a food bank packed {m} boxes of food on Saturday. "
              "Packing by hand, they filled {v1} boxes per hour; with a conveyor "
              "belt, they filled {v2} boxes per hour. They used the conveyor belt "
              "for {k} as many hours as they packed by hand. How many boxes did the "
              "volunteers pack using the conveyor belt?"),
]


def _rates(name: str, kind: str, scenes: list, rng: random.Random, seed: int,
           scene, v1, v2, m, k, wrongs) -> Item:
    s = scenes[rng.randrange(len(scenes))] if scene is None else \
        next(x for x in scenes if x["key"] == scene)
    v1 = Q(int(v1) if v1 is not None else rng.choice(s["v1"]))
    v2 = Q(int(v2) if v2 is not None else rng.choice(s["v2"]))
    k = Q(int(k) if k is not None else rng.randint(2, 4))
    t = Q(rng.choice(s["t"]))
    m = Q(int(m) if m is not None else v1 * t + k * v2 * t)
    if v2 <= v1:
        raise ItemError("the second part has to be the faster one")
    ratio = k * v2 / v1                 # faster amount per unit of slower amount
    slow = m / (1 + ratio)
    fast = m - slow
    if slow.denominator != 1 or fast.denominator != 1 or slow <= 0:
        raise ItemError("the two parts would not be whole numbers")
    u, sp, tu = s["unit"], s["slow_part"], s["time"]
    stem = sent(s["text"].format(v1=num(v1), v2=num(v2), m=num(m), k=_times(k),
                                 a=_article(m)))
    pool = {
        "k_times_slow": Mis(f"multiplied the {u} for {sp} by the number of times "
                            f"without converting {tu} into {u}", k * slow),
        "half": Mis(f"split the total of {num(m)} {u} evenly between the two parts",
                    m / 2),
        "total_minus": Mis(f"took the {u} for {sp}, times the number of times, away "
                           "from the total", m - k * slow),
        "other": Mis(f"reported the {u} for {sp} instead", slow),
        "speed_share": Mis("split the total in the ratio of the two rates, ignoring "
                           f"the {tu}", m * v2 / (v1 + v2)),
        # the five above are all below the key; these three sit above it, so
        # the key can take any of the four places
        "total": Mis(f"reported the total of {num(m)} {u} for both parts", m),
        "added_slow": Mis(f"found the {u} for {sp}, then added them to the total "
                          "instead of taking them away", m + slow),
        "added_k_slow": Mis(f"added the {u} for {sp}, times the number of times, to "
                            "the total instead of taking them away", m + k * slow),
        # above the key but below the total: the slower part's time taken away
        # as if it were an amount (always whole here, since m is built from t)
        "hours_off": Mis(f"found the number of {tu} for {sp}, then took that number "
                         f"away from the total without converting {tu} into {u}",
                         m - slow / v1 if (slow / v1).denominator == 1 else None),
    }
    if wrongs is None:
        # j of the three printed wrong answers sit above the key: D, C, B or A.
        # A key of A or B must not be the only option under the total, so those
        # draws lead with hours_off
        above = ["total", "added_slow", "added_k_slow"]
        below = ["k_times_slow", "half", "total_minus", "other", "speed_share"]
        rng.shuffle(above)
        rng.shuffle(below)
        j = rng.randrange(4)
        if j >= 2 and pool["hours_off"].value is not None:
            above = ["hours_off"] + above
        wrongs = above[:j] + below + above[j:]
    P = {"kind": kind, "scene": s["key"], "v1": _p(v1), "v2": _p(v2), "m": _p(m),
         "k": _p(k)}
    rationale = sent(f"One of the {tu} at the faster rate covers {num(v2 / v1)} "
                     f"times as many {u} as one at the slower rate, so "
                     f"{_times(k)} the {tu} means {num(ratio)} times the {u}; "
                     f"{num(1 + ratio)} times the "
                     f"slower part is {num(m)}, so the slower part is {num(slow)} "
                     f"{u} and the faster part is {num(fast)} {u}.")
    keyx = E(fast)
    ch, tex, why, letter = choices(keyx, pick(pool, wrongs), rng)
    return Item(name, "two parts at two rates", "hard", seed, stem, "mcq", keyx,
                letter, rationale, ch, why, tex, params=P)


def two_rates_alt1(rng: random.Random, seed: int, *, scene=None, v1=None, v2=None,
                   m=None, k=None, wrongs=None) -> Item:
    """A journey in two parts at two speeds; how far was the faster part?"""
    return _rates("sys.two_rates_alt1", "sys_two_rates_alt1", JOURNEYS, rng, seed,
                  scene, v1, v2, m, k, wrongs)


def two_rates_alt2(rng: random.Random, seed: int, *, scene=None, v1=None, v2=None,
                   m=None, k=None, wrongs=None) -> Item:
    """A job done at two rates of work or flow; how much at the faster rate?"""
    return _rates("sys.two_rates_alt2", "sys_two_rates_alt2", WORK, rng, seed,
                  scene, v1, v2, m, k, wrongs)


# ------------------------------------------- easy: a small count and a total
#
# p is the value of the first kind, qq of the second; "ask" says which count the
# question wants. Values are small whole numbers so the totals stay friendly.

EASY_SCENES = [
    dict(key="bakery", ask="first", currency=True, p=[2, 3, 4], q=[1],
         kinds="kinds of baked good", each="kind of baked good", per="price",
         pers="prices",
         text="A bakery sells muffins for {p} each and cookies for {q} each. Ava "
              "bought some muffins and some cookies, {n} items in all, and paid {t}. "
              "How many muffins did Ava buy?"),
    dict(key="garden", ask="second", currency=True, p=[2, 3], q=[5, 6, 8],
         kinds="sizes of plant", each="size of plant", per="price", pers="prices",
         text="A garden center sells small plants for {p} each and large plants for "
              "{q} each. A school bought {n} plants and spent {t}. How many large "
              "plants did the school buy?"),
    dict(key="baskets", ask="second", currency=False, p=[2], q=[3],
         kinds="kinds of basket", each="kind of basket", per="point value",
         pers="point values",
         text="In a basketball game, Nia scored only 2-point baskets and 3-point "
              "baskets. She made {n} baskets and scored {t} points. How many "
              "3-point baskets did Nia make?"),
    dict(key="farm", ask="second", currency=False, p=[2], q=[4],
         kinds="kinds of animal", each="kind of animal", per="leg count",
         pers="leg counts",
         text="A farm has only chickens and goats. Each chicken has 2 legs, and each "
              "goat has 4 legs. The farm has {n} of these animals, and they have a "
              "total of {t} legs. How many goats are on the farm?"),
    dict(key="play", ask="first", currency=True, p=[6, 8, 10], q=[3, 4, 5],
         kinds="kinds of ticket", each="kind of ticket", per="price", pers="prices",
         text="Tickets to a school play cost {p} for adults and {q} for students. "
              "A youth club bought {n} tickets for a total of {t}. How many adult "
              "tickets did the club buy?"),
    dict(key="canoes", ask="first", currency=False, p=[3], q=[2],
         kinds="sizes of canoe", each="size of canoe", per="seat count",
         pers="seat counts",
         text="A summer camp rented {n} canoes for a trip. Some canoes seat 3 people "
              "and the rest seat 2 people. All {t} campers on the trip filled every "
              "seat. How many 3-person canoes did the camp rent?"),
]


def purchase_solve_easy1(rng: random.Random, seed: int, *, scene=None, n=None,
                         p=None, qq=None, t=None, fmt=None, wrongs=None,
                         _alt=None) -> Item:
    """A small count total beside a value total; how many of one kind?"""
    d = EASY_SCENES[rng.randrange(len(EASY_SCENES))] if scene is None else \
        next(s for s in EASY_SCENES if s["key"] == scene)
    n = Q(int(n) if n is not None else rng.randint(5, 15))
    p = q(p) if p is not None else Q(rng.choice(d["p"]))
    qq = q(qq) if qq is not None else Q(rng.choice(d["q"]))
    if p == qq:
        raise ItemError("two equal values leave nothing to solve")
    first = Q(rng.randint(1, int(n) - 1)) if t is None else None
    t = q(t) if t is not None else p * first + qq * (n - first)
    x0 = (t - qq * n) / (p - qq)
    y0 = n - x0
    if x0.denominator != 1 or x0 <= 0 or y0 <= 0:
        raise ItemError("the story would need a fraction of an item")
    if x0 == y0:
        raise ItemError("equal counts make the other count the key")
    key = x0 if d["ask"] == "first" else y0
    show = (lambda v: money(v, 0)) if d["currency"] else num
    stem = sent(d["text"].format(p=show(p), q=show(qq), n=num(n), t=show(t)))
    kinds, each, per = d["kinds"], d["each"], d["per"]
    first_v, second_v = (p, qq)
    whole = lambda v: v if v.denominator == 1 and v > 0 else None     # noqa: E731
    pool = {
        "half_count": Mis(f"split the total evenly between the two {kinds}",
                          whole(n / 2)),
        "other": Mis(f"counted the other {each} instead",
                     y0 if d["ask"] == "first" else x0),
        "off_by_one_up": Mis(f"assumed every one was the same {each}, then slipped "
                             "by one when dividing the shortfall", key + 1),
        "off_by_one_down": Mis(f"assumed every one was the same {each} and slipped "
                               "by one the other way", whole(key - 1)),
        "total_over_value": Mis(f"divided the total by the {per} of the kind asked "
                                "about instead of solving the system",
                                whole(t / (first_v if d["ask"] == "first"
                                           else second_v))),
        "no_value": Mis(f"subtracted the count from the total without using the "
                        f"{d['pers']}", whole(t - n)),
    }
    P = {"kind": "sys_purchase_easy", "scene": d["key"], "ask": d["ask"],
         "n": _p(n), "p": _p(p), "q": _p(qq), "t": _p(t)}
    rationale = sent(f"With x of the first kind and y of the second, x + y = {num(n)} "
                     f"and {coef(p, 'x')} + {coef(qq, 'y')} = {num(t)}. Putting "
                     f"y = {num(n)} "
                     f"− x into the second equation gives "
                     f"{coef(p - qq, 'x')} = {num(t - qq * n)}, so x = {num(x0)} and "
                     f"y = {num(y0)}.")
    # task 5 (2026-12-07): a corrected sibling in corrected.py takes the draw from here
    # with its own named mistakes; with _alt left as None nothing below changes.
    if _alt is not None:
        return _alt(locals())
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)             # lets the key land in any position
    keyx = E(key)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this answer could not be entered in the grid")
        return Item("sys.purchase_solve_easy1", "a system from a small purchase",
                    "easy", seed, stem, "spr", keyx, keyx.gridin(), rationale,
                    params=P, spr_mistakes=gridin_pool(keyx, pool))
    ch, tex, why, letter = choices(keyx, pick(pool, wrongs), rng)
    return Item("sys.purchase_solve_easy1", "a system from a small purchase", "easy",
                seed, stem, "mcq", keyx, letter, rationale, ch, why, tex, params=P)


# ------------------------------ a total split in two, one part a multiple of the other
#
# x + y = g and x = k·y + d (Bluebook practice test 9, module 1, question 16: a
# wire of 106 inches, x is 6 more than 4 times y). Each scene defines x and y in
# its own words; "{d_words}" prints "6 more than" or "6 less than".

SPLITS = [
    dict(key="wire", g=(40, 200), d=(1, 12), unit="inches",
         text="A wire with a length of {g} inches is cut into two parts. One part has "
              "a length of x inches, and the other part has a length of y inches. The "
              "value of x is {d_words} {k} times the value of y. What is the value of "
              "{ask}?"),
    dict(key="trail", g=(12, 60), d=(1, 6), unit="miles",
         text="A hiking trail {g} miles long is divided into a forest section of x "
              "miles and a lakeside section of y miles. The length of the forest "
              "section, in miles, is {d_words} {k} times the length of the lakeside "
              "section. What is the value of {ask}?"),
    dict(key="budget", g=(300, 2000), d=(10, 90), unit="dollars", money=True,
         text="A school club spent a total of {g} on food and decorations for a "
              "dance. The club spent x dollars on food and y dollars on decorations. "
              "The value of x is {d_words} {k} times the value of y. What is the "
              "value of {ask}?"),
    dict(key="votes", g=(400, 3000), d=(10, 150), unit="votes",
         text="In a school election, {g} students voted for one of two candidates. "
              "The winner received x votes and the other candidate received y votes. "
              "The value of x is {d_words} {k} times the value of y. What is the value "
              "of {ask}?"),
    dict(key="garden", g=(60, 400), d=(2, 30), unit="square feet",
         text="A community garden of {g} square feet is split into a vegetable plot of "
              "x square feet and a flower plot of y square feet. The area of the "
              "vegetable plot, in square feet, is {d_words} {k} times the area of the "
              "flower plot. What is the value of {ask}?"),
]


def split_total(rng: random.Random, seed: int, *, scene=None, g=None, k=None, d=None,
                ask=None, fmt=None, wrongs=None) -> Item:
    """x + y = g and x = k·y + d; one of the two parts."""
    s = SPLITS[rng.randrange(len(SPLITS))] if scene is None else \
        next(x for x in SPLITS if x["key"] == scene)
    k = Q(int(k) if k is not None else rng.choice([2, 3, 4, 5]))
    d = Q(int(d) if d is not None else rng.randint(*s["d"]) * rng.choice([1, 1, -1]))
    if g is None:
        y0 = Q(rng.randint(max(2, s["g"][0] // (int(k) + 1)),
                           s["g"][1] // (int(k) + 1)))
        g = (k + 1) * y0 + d
    g = Q(int(g))
    y0 = (g - d) / (k + 1)
    x0 = g - y0
    if y0.denominator != 1 or y0 <= 0 or x0 <= y0:
        raise ItemError("the two parts should be whole and the first the larger")
    ask = ask or rng.choice(["x", "x", "y"])
    key = x0 if ask == "x" else y0
    words = (f"{num(d)} more than" if d > 0 else f"{num(-d)} less than") if d else ""
    show = (lambda v: money(v, 0)) if s.get("money") else num
    stem = sent(s["text"].format(g=show(g), k=num(k), d_words=words, ask=ask))
    pool = {
        "other": Mis(f"found {'y' if ask == 'x' else 'x'} and reported it instead",
                     y0 if ask == "x" else x0),
        "over_k": Mis(f"divided by {num(k)} instead of by {num(k + 1)}, forgetting "
                      "that the total holds both parts", _whole((g - d) / k)),
        "wrong_sign_k": Mis(f"used the wrong sign for the {num(abs(d))} and divided by "
                            f"{num(k)} instead of {num(k + 1)}", _whole((g + d) / k)),
        "half_plus": Mis(f"used the wrong sign for the {num(abs(d))} and then split the "
                         "total evenly", _whole((g + d) / 2)),
        "wrong_sign": Mis(f"used the wrong sign for the {num(abs(d))} before dividing "
                          f"by {num(k + 1)}",
                          _whole(g - (g + d) / (k + 1)) if ask == "x"
                          else _whole((g + d) / (k + 1))),
        "half": Mis("split the total evenly between the two parts", _whole(g / 2)),
    }
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)
        named = {m.value for m in pool.values() if m.value is not None and m.value != key}
        if fmt != "spr" and len(named) < 3:
            raise ItemError("fewer than three named wrong answers would leave the "
                            "options to arithmetic near-misses")
    P = {"kind": "sys_split_total", "scene": s["key"], "g": _p(g), "k": _p(k),
         "d": _p(d), "ask": ask}
    rationale = sent(f"Putting {num(k)}y{' + ' + num(d) if d > 0 else ' − ' + num(-d)} "
                     f"in place of x in x + y = {num(g)} gives {num(k + 1)}y = "
                     f"{num(g - d)}, so y = {num(y0)} and x = {num(x0)}.")
    keyx = E(key)
    if fmt == "spr":
        if not griddable(key):
            raise ItemError("this answer could not be entered in the grid")
        return Item("sys.split_total", "a total split in two", "medium", seed, stem,
                    "spr", keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_pool(keyx, pool))
    ch, tex, why, letter = choices(keyx, pick(pool, wrongs), rng)
    return Item("sys.split_total", "a total split in two", "medium", seed, stem, "mcq",
                keyx, letter, rationale, ch, why, tex, params=P)


def _whole(v):
    return v if v is not None and q(v).denominator == 1 and v > 0 else None
