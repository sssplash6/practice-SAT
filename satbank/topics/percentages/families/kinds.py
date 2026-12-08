"""Wave m1 new kinds: question shapes the Bluebook practice tests ask and no
original template asks, plus one easy template for the tier.

    result_of_increase      "The result of increasing the quantity x by 400% is 60."
                            An increase past 100%, undone (t5.m1.25, t10.m1.25)
    growth_factor           an increase, or two in a row, as the number the start is
                            multiplied by (t9.m2.16, t6.m1.22)
    cost_from_sale          regular price -> sale price -> the store's cost, the
                            second step run backwards (t8.m2.21)
    increase_decrease_easy1 one price or count moved by one percent, in a situation

Nothing here is called by an original template.
"""

from __future__ import annotations

import math
import random

from ....item import Item, ItemError, Mis, assemble
from ..values import Num, Q, dec, mcq, pick, places_needed, q, snap, spr, tidy

__all__ = ["result_of_increase", "growth_factor", "cost_from_sale",
           "increase_decrease_easy1"]


def _p(v) -> str:
    return dec(v, places_needed(v))


def _a(number: str) -> str:
    """The article before a printed number, as it is said aloud: an 8, an 18, a 7."""
    lead = number.replace(",", "").split(".")[0]
    vowel = lead.startswith("8") or (lead[:2] in ("11", "18") and len(lead) % 3 == 2)
    return "an" if vowel else "a"


class _Num4(Num):
    """A `Num` that prints up to four decimals when no precision is fixed.

    The shared `Num` caps a free-length option at two decimals, which turns
    1.1856 into 1.19 before the options are laid out. The SAT prints a growth
    factor to four places (0.5600, 1.0056, 1.1800, 1.1856), so this template
    lays out its own options at that precision rather than change the helper
    every other template uses.
    """

    def plain(self) -> str:
        p = places_needed(self.coef, 4) if self.places is None else self.places
        return dec(self.coef, p)


def _mcq4(template, skill, difficulty, seed, stem, key, mistakes, rng, rationale,
          params) -> Item:
    """Four options printed to four decimal places, the key among them."""
    ms = [Mis(why, _Num4(snap(v, Q(1, 10000)))) for why, v in mistakes
          if v is not None and q(v) > 0]
    choices, _, reasons, letter = assemble(_Num4(key), ms, rng)
    vals = [Q(c.replace(",", "")) for c in choices]
    shown = [_Num4(v, "plain", 4).plain() for v in vals]
    if len(set(shown)) != 4:
        raise ItemError("two options print as the same number")
    return Item(template, skill, difficulty, seed, tidy(stem), "mcq",
                _Num4(key, "plain", 4), letter, tidy(rationale), shown, reasons,
                list(shown), params=params)


# ------------------------------------------------------- RESULT OF INCREASE

BIG = [100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 1100, 1200, 1500, 1800, 1900]


def result_of_increase(rng: random.Random, seed: int, *, result=None, pct=None, fmt=None,
                       wrongs=None) -> Item:
    """x increased by p% (often more than 100%) gives a stated result; find x."""
    pct = q(pct if pct is not None else rng.choice(BIG))
    factor = 1 + pct / 100
    drawn = result is None
    if drawn:                                # build from x, so x comes out whole
        result = q(rng.randrange(4, 80)) * factor
    result = q(result)
    key = result / factor
    if key.denominator != 1 or result.denominator != 1 or key <= 0:
        raise ItemError("both the quantity and the result have to be whole numbers")
    if drawn and (result * 100 / pct).denominator != 1:
        # the commonest slip, dividing by p/100 rather than 1 + p/100, has to come
        # out whole too, or the option layout drops it for the integer slips and
        # the key is left as the only small number (as t5.m1.25 and t10.m1.25 print it)
        raise ItemError("the divided-by-the-percent slip has to be a whole number")

    stem = (f"The result of increasing the quantity x by {dec(pct, 0)}% is "
            f"{dec(result, 0)}. What is the value of x ?")
    m = pct / 100
    pool = {
        "percent_as_multiple": (f"read an increase of {dec(pct, 0)}% as {_p(m)} times x "
                                f"rather than {_p(factor)} times x, and divided by {_p(m)}",
                                result / m),
        "multiplied_by_percent": (f"multiplied the result by {_p(m)} instead of dividing it",
                                  result * m),
        "multiplied_by_factor": (f"multiplied the result by {_p(factor)} instead of "
                                 "dividing by it", result * factor),
        "percent_less_result": ("subtracted the result from the percent as though both "
                                "were counts", pct - result if pct > result else None),
        "result_less_percent": ("subtracted the percent from the result as though it were "
                                "a count", result - pct if result > pct else None),
    }
    order = ["percent_as_multiple", "multiplied_by_percent", "multiplied_by_factor",
             "percent_less_result", "result_less_percent"]
    mistakes = pick(pool, order, wrongs)
    P = {"kind": "pct_result_of_increase", "result": float(result), "p": float(pct)}
    rationale = (f"Increasing x by {dec(pct, 0)}% gives x + {_p(m)}x = {_p(factor)}x, so "
                 f"{_p(factor)}x = {dec(result, 0)} and x = {dec(key, 0)}.")
    skill = "undoing an increase of more than 100%"
    fmt = fmt or ("spr" if rng.random() < 0.3 else "mcq")
    if fmt == "spr":
        return spr("pct.result_of_increase", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.result_of_increase", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, params=P)


# ------------------------------------------------------------ GROWTH FACTOR

TOWNS = ["Greenville", "Millbrook", "Cedar Falls", "Port Haven", "Riverton"]
EARNERS = ["Zinah", "Marco", "Priya", "Tomas", "Keiko"]

# one increase: (stem, the percents a situation can carry)
ONE = [
    ("The population of {town} increased by {p}% from {y0} to {y1}. If the {y1} "
     "population is k times the {y0} population, what is the value of k ?",
     [2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 18]),
    ("The price of a monthly bus pass rose {p}% from last year to this year. If this "
     "year's price is k times last year's price, what is the value of k ?",
     [2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25]),
    ("A farm's corn harvest was {p}% larger this year than last year. The harvest this "
     "year is k times the harvest last year. What is the value of k ?",
     [4, 5, 6, 8, 12, 15, 18, 25, 35, 40, 60, 75]),
    ("After {a} {p}% raise, Dana's hourly wage is k times what it was before the raise. "
     "What is the value of k ?", [2, 3, 4, 5, 6, 8, 10, 12, 15]),
]

# two increases in a row
TWO = [
    "In {y1}, {name} earned {p1}% more than in {y0}, and in {y2} {name} earned {p2}% "
    "more than in {y1}. If {name} earned y times as much in {y2} as in {y0}, what is the "
    "value of y ?",
    "A bakery raised the price of a loaf of bread by {p1}% in March and by another {p2}% "
    "in September. The price after the September increase is m times the price before "
    "the March increase. What is the value of m ?",
    "The number of members of a hiking club grew by {p1}% during the club's first year "
    "and by {p2}% during its second year. The number of members at the end of the second "
    "year is r times the number at the start of the first year. What is the value of r ?",
]
TWO_PCTS = [2, 3, 4, 5, 6, 8, 10, 12, 14, 15, 20, 25]


def growth_factor(rng: random.Random, seed: int, *, frame=None, pcts=None, ctx=None,
                  town=None, name=None, y0=None, fmt=None, wrongs=None) -> Item:
    """The number the starting amount is multiplied by after one percent increase,
    or after two in a row."""
    frame = frame or rng.choice(["one", "one", "two"])
    y0 = y0 or rng.randrange(2005, 2021)
    if frame == "one":
        text, allowed = ONE[ctx] if ctx is not None else rng.choice(ONE)
        (p,) = tuple(q(v) for v in pcts) if pcts else (q(rng.choice(allowed)),)
        f = 1 + p / 100
        key = f
        stem = text.format(town=town or rng.choice(TOWNS), p=_p(p), y0=y0, y1=y0 + 1,
                           a=_a(_p(p)))
        pool = {
            "change_only": ("gave only the increase as a decimal, leaving off the 1 for "
                            "the starting amount", p / 100),
            "decimal_slip": ("moved the decimal point one place when converting the "
                             "percent, and left off the 1 as well", p / 10),
            "factor_decimal_slip": (f"moved the decimal point one place, using "
                                    f"{_p(1 + p / 10)} for an increase of {_p(10 * p)}% "
                                    f"rather than {_p(f)} for {_p(p)}%", 1 + p / 10),
            "wrong_direction": ("subtracted the increase instead of adding it", 1 - p / 100),
            "percent_itself": ("used the percent itself as the multiplier", p),
        }
        order = ["change_only", "decimal_slip", "factor_decimal_slip", "wrong_direction",
                 "percent_itself"]
        places, difficulty = None, "medium"
        used = (p,)
        rationale = f"An increase of {_p(p)}% multiplies by 1 + {_p(p / 100)} = {_p(f)}."
    else:
        text = TWO[ctx] if ctx is not None else rng.choice(TWO)
        p1, p2 = (tuple(q(v) for v in pcts) if pcts
                  else (q(rng.choice(TWO_PCTS)), q(rng.choice(TWO_PCTS))))
        f1, f2 = 1 + p1 / 100, 1 + p2 / 100
        key = f1 * f2
        stem = text.format(name=name or rng.choice(EARNERS), p1=_p(p1), p2=_p(p2), y0=y0,
                           y1=y0 + 1, y2=y0 + 2)
        pool = {
            "percents_multiplied": ("multiplied the two percents and wrote the product as "
                                    "a decimal", p1 * p2 / 100),
            "changes_multiplied_plus_one": ("multiplied the two increases as decimals and "
                                            "added 1, instead of multiplying the two "
                                            "factors", 1 + p1 * p2 / 10000),
            "changes_added": ("added the two percents instead of multiplying the two "
                              "factors", 1 + (p1 + p2) / 100),
            "first_only": ("applied the first increase only", f1),
        }
        order = ["changes_added", "changes_multiplied_plus_one", "percents_multiplied",
                 "first_only"]
        places, difficulty = 4, "hard"
        used = (p1, p2)
        rationale = (f"The two increases multiply by {_p(f1)} and by {_p(f2)}, and "
                     f"{_p(f1)} x {_p(f2)} = {dec(key, 4)}.")
    mistakes = pick(pool, order, wrongs)
    P = {"kind": "pct_growth_factor", "pcts": [float(v) for v in used]}
    skill = "a percent increase as a multiplier"
    if places == 4:
        # a four-decimal factor does not fit the five places of a grid-in
        if fmt == "spr":
            raise ItemError("two increases make a factor too long to grid")
        return _mcq4("pct.growth_factor", skill, difficulty, seed, stem, key, mistakes,
                     rng, rationale, P)
    fmt = fmt or ("spr" if rng.random() < 0.2 else "mcq")
    if fmt == "spr":
        return spr("pct.growth_factor", skill, difficulty, seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.growth_factor", skill, difficulty, seed, stem, key, mistakes, rng,
               rationale, params=P)


# ----------------------------------------------------------- COST FROM SALE

# (item, lowest and highest regular price in dollars)
ITEMS = [("shirt", 10, 80), ("desk lamp", 15, 120), ("backpack", 15, 120),
         ("pair of sneakers", 40, 200), ("water bottle", 8, 40),
         ("set of headphones", 20, 250)]
SPR_NOTE = ("(Disregard the $ sign when entering your answer. For example, if your "
            "answer is $4.97, enter 4.97.)")


def cost_from_sale(rng: random.Random, seed: int, *, regular=None, off=None, markup=None,
                   thing=None, fmt=None, wrongs=None) -> Item:
    """The regular price is marked down to a sale price, and the sale price is a
    stated percent above the store's cost: the cost is found by undoing the second
    percent, not by applying it."""
    off = q(off if off is not None else rng.choice([20, 25, 30, 40, 50, 60, 70, 75, 80]))
    markup = q(markup if markup is not None else rng.choice([20, 25, 30, 40, 50, 60]))
    name, top_lo, top_hi = (next(t for t in ITEMS if t[0] == thing) if thing
                            else rng.choice(ITEMS))
    if regular is None:
        # a sale price, in cents, that makes the regular price and the cost whole cents
        need = math.lcm((100 + int(markup)) // math.gcd(100, 100 + int(markup)),
                        (100 - int(off)) // math.gcd(100, 100 - int(off)))
        lo = -(-(top_lo * (100 - int(off))) // need)
        hi = (top_hi * (100 - int(off))) // need
        if hi < lo:
            raise ItemError("no sale price in range lands on whole cents")
        sale = Q(need * rng.randint(lo, hi), 100)
        regular = sale * 100 / (100 - off)
    regular = q(regular)
    sale = regular * (1 - off / 100)
    key = sale / (1 + markup / 100)
    if places_needed(sale, 6) > 2 or places_needed(key, 6) > 2:
        raise ItemError("every price has to be a whole number of cents")
    thing = name

    fmt = fmt or ("spr" if rng.random() < 0.6 else "mcq")
    stem = (f"The regular price of a {thing} at a store is ${dec(regular, 2)}. The sale "
            f"price of the {thing} is {_p(off)}% less than the regular price, and the sale "
            f"price is {_p(markup)}% greater than the store's cost for the {thing}. What "
            f"was the store's cost, in dollars, for the {thing}?"
            + (f" {SPR_NOTE}" if fmt == "spr" else ""))
    pool = {
        "markup_applied": (f"increased the sale price by {_p(markup)}% instead of undoing "
                           "the increase", sale * (1 + markup / 100)),
        "markup_taken_off": (f"took {_p(markup)}% off the sale price instead of dividing "
                             f"by {_p(1 + markup / 100)}", sale * (1 - markup / 100)),
        "the_sale_price": ("gave the sale price instead of the store's cost", sale),
        "discount_as_price": (f"used {_p(off)}% of the regular price as the sale price "
                              f"instead of {_p(100 - off)}% of it",
                              regular * off / 100 / (1 + markup / 100)),
        "percents_combined": (f"took {_p(off + markup)}% off the regular price in one "
                              "step", regular * (1 - (off + markup) / 100)
                              if off + markup < 100 else None),
    }
    order = ["the_sale_price", "markup_taken_off", "discount_as_price", "markup_applied",
             "percents_combined"]
    mistakes = [(why, snap(v, Q(1, 100))) for why, v in pick(pool, order, wrongs)]
    P = {"kind": "pct_cost_from_sale", "regular": float(regular), "off": float(off),
         "markup": float(markup)}
    rationale = (f"The sale price is {_p(100 - off)}% of ${dec(regular, 2)}, or "
                 f"${dec(sale, 2)}. That is {_p(1 + markup / 100)} times the cost, so the "
                 f"cost is ${dec(sale, 2)}/{_p(1 + markup / 100)} = ${dec(key, 2)}.")
    skill = "a cost found from a marked-down price"
    if fmt == "spr":
        return spr("pct.cost_from_sale", skill, "hard", seed, stem, key, rationale,
                   mistakes=mistakes, params=P)
    return mcq("pct.cost_from_sale", skill, "hard", seed, stem, key, mistakes, rng,
               rationale, style="money", cents=True, params=P)


# ------------------------------------------------- INCREASE DECREASE EASY 1

# (stem, whole range, percents, up, money, what the number counts)
MOVES = [
    ("A gym charges ${n} per month for a membership. Next month, the fee will increase "
     "by {pct}%. What will the new monthly fee be?", (20, 90, 5), [5, 10, 20, 25], True,
     True, "dollars"),
    ("A bookstore has reduced the price of a cookbook by {pct}%. The original price of "
     "the cookbook was ${n}. What is the sale price of the cookbook?", (12, 60, 2),
     [10, 20, 25, 30, 40, 50], False, True, "dollars"),
    ("Ten years ago, a town had {n} residents. Since then, the number of residents has "
     "grown by {pct}%. How many residents does the town have now?", (1000, 20000, 100),
     [5, 10, 15, 20, 25, 30, 40], True, False, "residents"),
    ("At the start of a camping trip, Lucia's backpack weighed {n} pounds. By the last "
     "day, after the food was eaten, the backpack weighed {pct}% less. How many pounds "
     "did the backpack weigh on the last day?", (20, 60, 2), [10, 20, 25, 30, 40, 50],
     False, False, "pounds"),
    ("Last season, a youth soccer league had {n} players. This season, the number of "
     "players is {pct}% greater. How many players does the league have this season?",
     (100, 900, 20), [5, 10, 15, 20, 25, 30, 40, 50], True, False, "players"),
    ("Diego's dinner bill came to ${n} before the tip. He added a tip of {pct}% of the "
     "bill. What was the total amount Diego paid, including the tip?", (20, 120, 4),
     [15, 18, 20, 25], True, True, "dollars"),
    ("A factory used {n} gallons of water last week. This week, the factory cut its water "
     "use by {pct}%. How many gallons of water did the factory use this week?",
     (2000, 30000, 500), [5, 10, 15, 20, 25, 30, 40], False, False, "gallons"),
    ("A museum's summer exhibit drew {n} visitors in June. In July, attendance was {pct}% "
     "higher than in June. How many visitors did the exhibit draw in July?",
     (1000, 15000, 200), [5, 10, 15, 20, 25, 40, 50], True, False, "visitors"),
]


def increase_decrease_easy1(rng: random.Random, seed: int, *, n=None, pct=None, ctx=None,
                            fmt=None, wrongs=None) -> Item:
    """One amount moved by one percent of itself, in a situation."""
    text, (lo, hi, step), pcts, up, money, noun = (MOVES[ctx] if ctx is not None
                                                   else rng.choice(MOVES))
    pct = q(pct if pct is not None else rng.choice(pcts))
    n = q(n if n is not None else rng.randrange(lo, hi, step))
    ratio = 1 + pct / 100 if up else 1 - pct / 100
    key = n * ratio
    if (not money and key.denominator != 1) or places_needed(key, 6) > 2:
        raise ItemError("a count has to come out whole and a price to the cent")

    stem = text.format(n=dec(n, 0), pct=_p(pct))
    sign = 1 if up else -1
    pool = {
        "percent_as_count": (f"{'added' if up else 'subtracted'} the percent as though it "
                             f"were a number of {noun}", n + sign * pct),
        "change_only": ("gave the size of the change instead of the amount after it",
                        n * pct / 100),
        "wrong_direction": (f"{'subtracted' if up else 'added'} the change instead of "
                            f"{'adding' if up else 'subtracting'} it",
                            n * (1 - sign * pct / 100)),
        "percent_as_dimes": (f"{'added' if up else 'subtracted'} {_p(pct / 10)} "
                             f"{noun}, writing {_p(pct)}% as {_p(pct / 10)} rather than "
                             f"finding {_p(pct)}% of {dec(n, 0)}", n + sign * pct / 10),
        "undo_the_change": ("worked backwards, treating the given amount as the result of "
                            "the change rather than the start of it", n / ratio),
    }
    order = ["percent_as_count", "change_only", "wrong_direction", "percent_as_dimes",
             "undo_the_change"]
    mistakes = pick(pool, order, wrongs)
    P = {"kind": "pct_shift_easy1", "n": float(n), "p": float(pct), "up": up,
         "round_to": None}
    rationale = (f"{dec(n, 0)} x {dec(ratio, places_needed(ratio, 4))} = "
                 f"{dec(key, places_needed(key, 4))}.")
    skill = "a percent change applied"
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr":
        return spr("pct.increase_decrease_easy1", skill, "easy", seed, stem, key,
                   rationale, mistakes=mistakes, params=P)
    return mcq("pct.increase_decrease_easy1", skill, "easy", seed, stem, key, mistakes,
               rng, rationale, style="money" if money else "plain", params=P)
