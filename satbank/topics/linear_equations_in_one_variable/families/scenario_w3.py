"""Scenario-driven siblings, task 3 wave 3 (spec/meeting-2026-12-07/scenarios/WAVE3.md, group W3c): each keeps
its parent's mathematics, difficulty and formats, and the named wrong answers of the corrected task-5 sibling that
serves in the parent's place, and draws its situation from the scenario library (satbank/scenarios), wave s1, one
case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  lin1.context_two_items_alt2   a total for two kinds of item at two prices and the count of one kind: the count of
                                the other (easy, multiple choice and grid-in). Parent lin1.context_two_items, which
                                serves lin1.context_two_items_alt1 (families/traps.py); that sibling's thirteen
                                routes (plus one), named in the case's own words; `spread` picks the trio
                                for a key place fixed by the seed.
                                Structure two_item: cases whose two counts are things sold, bought or ordered at two
                                dollar prices; which of the two counts is given is drawn.
  lin1.percent_original_alt2    a price reduced by one percent and then by a second percent off the reduced price,
                                and what was paid: the price before both reductions, to the nearest dollar (hard,
                                multiple choice). Parent lin1.percent_original, which serves
                                lin1.percent_original_alt1; that sibling's nine routes (those within 2.5 times the
                                key) and its refusal of a price on a half step; the key's place is fixed by the
                                seed. Structure percent: discount cases (sign -1, a dollar base, kind
                                percent.discount, so no "share taken away" scene); both percents are draws from the
                                case's discount range. The parent's table of five properties is left out: it is
                                one look-up, not the mathematics, and a case names one thing.

The parent of the first prints "spent $T"; the lesson from the blind solves (no question an organisation's own
records already answer) is kept by asking it as an if: "If 30 cartons of eggs and some jars of honey are sold for a
total of $360, how many jars of honey are sold?". Every stem opens with the case's own words (its setup, or its
actor and scene), and params carry `case` and every number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis
from ....scenarios import draw, fill, pick, units
from .kit import choices, dec, money, num, sent
from .traps import finish, spread

__all__ = ["context_two_items_alt2", "percent_original_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped (a later wave is a new template)

_COUNTED = re.compile(r"^the number of (.+) (sold|bought|ordered)$")


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _fmt(seed: int, share: float) -> str:
    """Grid-in or multiple choice, fixed by the seed so that a refused draw does not move the mix."""
    return "spr" if random.Random(f"fmt-{seed}").random() < share else "mcq"


# ===================================================== lin1.context_two_items_alt2

# Key letters over seeds 0 to 999. Options print in ascending order, so the letter is the key's place among them.
# Most routes overshoot the key, and with the case's own counts the corrected sibling's weights left the key on A or
# B nine times in ten. So the place is drawn first, fixed by the seed (as lin1.context_solve_alt2 does), and a draw
# whose pool cannot put the key there is refused and drawn again (new case, new numbers).
TWO_PLACES = (1, 1, 1, 1)
TWO_SPR = 0.4           # the parent's share of grid-ins


def _two_ok(case) -> bool:
    t = case.text
    ma, mb = _COUNTED.match(t["a_def"]), _COUNTED.match(t["b_def"])
    return bool(ma and mb and ma.group(2) == mb.group(2)
                and case.roles["price_a"].unit == case.roles["price_b"].unit == "dollar"
                # a singular "each" phrase: a case whose one item already reads as a plural is left out
                and ma.group(1) != t["a_one"] and mb.group(1) != t["b_one"])


def context_two_items_alt2(rng: random.Random, seed: int, *, case_id=None, fmt=None, given=None) -> Item:
    """The count of one kind of item from the total, the two prices and the count of the other kind."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _two_ok(c) and (case_id is None or c.id == case_id))
    t = case.text
    pa, pb = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    na, nb = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    if not pa < pb:
        raise ItemError("the a item is the cheaper one")
    T = pa * na + pb * nb
    lo, hi = case.limits.get("total", (0, 10 ** 9))
    if not Q(str(lo)) <= T <= Q(str(hi)):
        raise ItemError("the total is outside what this situation takes in")
    given = given or rng.choice(["a", "b"])
    many_a, verb = _COUNTED.match(t["a_def"]).groups()
    many_b = _COUNTED.match(t["b_def"]).group(1)
    if given == "a":
        p1, n1, p2, key, m1, m2, one1, one2 = pa, na, pb, nb, many_a, many_b, t["a_one"], t["b_one"]
    else:
        p1, n1, p2, key, m1, m2, one1, one2 = pb, nb, pa, na, many_b, many_a, t["b_one"], t["a_one"]
    if key <= 1 or n1 <= 1 or Q(n1) == p1 or Q(key) in (Q(n1), pa, pb):
        # an asked count equal to the printed count or to either printed price reads as copied off the page
        # (54 bouquets at $54 each; review W3c and the blind solve)
        raise ItemError("the count must be more than 1, and the numbers distinct")
    fmt = fmt or _fmt(seed, TWO_SPR)
    each = "sells for" if verb == "sold" else "costs"
    stem = (f"{fill(case, 'setup')} Each {t['a_one']} {each} {units.money(pa)}, and each {t['b_one']} {each} "
            f"{units.money(pb)}. If {n1:,} {m1} and some {m2} are {verb} for a total of {units.money(T)}, how many "
            f"{m2} are {verb}?")
    left = T - p1 * n1
    pool = [
        Mis(f"subtracted the number of {m1} instead of the money for them", (T - n1) / p2),
        Mis(f"subtracted the price of one {one1} instead of the money for all {n1:,} of them", (T - p1) / p2),
        Mis(f"left the {m1} out of the total", T / p2),
        Mis(f"added the money for the {m1} instead of subtracting it", (T + p1 * n1) / p2),
        Mis(f"found the money for the {m2} and stopped", left),
        Mis(f"counted the {m1} and the {m2} together", key + n1),
        Mis(f"gave the number of {m1}", Q(n1)),
        Mis(f"divided the total by the price of one {one2} before taking off the money for the {m1}",
            T / p2 - p1 * n1),
        Mis(f"divided the money left by the price of one {one1} instead of one {one2}", left / p1),
        Mis("divided the money left by the two prices added together", left / (p1 + p2)),
        Mis(f"found the money for the {m1} and stopped", p1 * n1),
        Mis(f"gave the price of one {one1}", p1),
        Mis(f"divided the money for the {m1} by the price of one {one2} instead of dividing the money left",
            p1 * n1 / p2),
        Mis("divided the total by the two prices added together", T / (p1 + p2)),
    ]
    named = [m for m in pool if m.value is not None and Q(m.value) > 0 and Q(m.value).denominator == 1]
    P = {"kind": "lin1_context_two_items_alt2", "p1": float(p1), "n1": float(n1), "p2": float(p2),
         "total": float(T), "given": given, "case": case.id}
    rationale = (f"The {m1} come to {n1:,} × {units.money(p1)} = {units.money(p1 * n1)}, which leaves "
                 f"{units.money(left)} for the {m2}, at {units.money(p2)} each: {num(Q(key))}.")
    place = random.Random(f"place-{seed}").choices(range(4), weights=TWO_PLACES)[0]
    try:
        return finish("lin1.context_two_items_alt2", "linear equation in context", "easy", seed, sent(stem), fmt,
                      Q(key), named, rationale, P, rng, weights=tuple(int(i == place) for i in range(4)),
                      given=(T, p1, n1, p2))
    except ValueError:              # `spread` found clean trios, but none with the key in the drawn place
        raise ItemError("no clean trio puts the key in this seed's place") from None


# ===================================================== lin1.percent_original_alt2

PCT_WEIGHTS = (1, 1, 1, 1)
PAID_STEPS = 5          # the amount paid rounds to this many printed steps when it spans ten of them


def _disc_ok(case) -> bool:
    return (case.sign < 0 and case.roles["base"].unit == "dollar" and case.roles["pct"].kind == "percent.discount"
            and case.roles["pct"].unit == "percent")


def _step(base: Q) -> int:
    """The place the options print to: whole dollars for a price under $1,000, tens under $10,000, hundreds above
    (the parent prints six-figure property prices to the hundred)."""
    return 1 if base < 1000 else 10 if base < 10000 else 100


_LAST_THE = re.compile(r"\b(of|for) the ((?:[a-z-]+ )?([a-z-]+))$")


def _first(case) -> str:
    """The thing priced, introduced with "a" where the actor and scene never named it: "the tagged price of a
    coat" after "A thrift store discounts items by the color of their tags." (the question then says "the coat")."""
    what = case.text["base_def"]
    m = _LAST_THE.search(what)
    if not m or m.group(3) in f"{case.actor} {case.scene}".lower():
        return what
    art = "an" if m.group(2)[0] in "aeiou" else "a"
    return f"{what[:m.start()]}{m.group(1)} {art} {m.group(2)}"


def percent_original_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two reductions in a row, what was paid, and the price they came off."""
    case = pick(rng, "percent", upto=WAVE, where=lambda c: _disc_ok(c) and (case_id is None or c.id == case_id))
    base = draw(rng, case, "base")
    p1, p2 = draw(rng, case, "pct"), draw(rng, case, "pct")
    if p1 == p2:
        raise ItemError("two equal reductions make two options identical")
    d1, d2 = p1 / 100, p2 / 100
    kept = (1 - d1) * (1 - d2)
    step = _step(base)
    # What the customer pays is the round number, as in the parent (a table price), and the original price is
    # worked out from it. Paying exactly the base's share to the cent would make the key the case's own grid price
    # ($60, $450, $18,000) among three worked-out values, the only round option in 36% of draws (review W3c).
    # So the amount paid rounds to five printed steps when it spans ten of them, to one step when it spans ten
    # of those, and to the cent below that.
    grain = next((g for g in (PAID_STEPS * step, step) if base * kept >= 10 * g), Q(1, 100))
    paid = Q(round(base * kept / grain)) * grain
    if paid <= 0:
        raise ItemError("nothing is left to pay")
    lo, hi = case.roles["base"].lo, case.roles["base"].hi
    if not Q(str(lo)) - step <= paid / kept <= Q(str(hi)) + step:
        raise ItemError("the original price is outside what this situation sells")

    def to_step(v):
        return Q(round(Q(v) / step)) * step

    exact = paid / kept
    off = (exact / step) % 1
    if abs(off - Q(1, 2)) < Q(1, 10):
        # $13.498 keyed "$13" hangs on the third decimal: the exact price stays a tenth of a step from a midpoint
        raise ItemError("the original price sits too near halfway between two printed values")
    key = to_step(exact)
    a, b = num(p1), num(p2)
    wrong = [(f"undid only the {a}% reduction and left out the additional {b}%", to_step(paid / (1 - d1))),
             (f"undid only the additional {b}% reduction and left out the {a}%", to_step(paid / (1 - d2))),
             (f"divided by {dec(d1)} as if {a}% were the share paid, and left out the additional {b}% reduction",
              to_step(paid / d1)),
             ("added the two percents and took them off once",
              to_step(paid / (1 - d1 - d2)) if d1 + d2 < 1 else None),
             (f"multiplied the price paid by {dec(1 - d1)} and {dec(1 - d2)} instead of dividing by them",
              to_step(paid * kept)),
             (f"divided by {dec(d1)} as if {a}% were the share paid, then undid the {b}% correctly",
              to_step(paid / (d1 * (1 - d2)))),
             (f"divided by {dec(d2)} as if {b}% were the share paid, after undoing the {a}% correctly",
              to_step(paid / ((1 - d1) * d2))),
             (f"added {a}% and then {b}% back onto the price paid instead of dividing",
              to_step(paid * (1 + d1) * (1 + d2))),
             (f"added {num(p1 + p2)}% of the price paid back onto it", to_step(paid * (1 + d1 + d2)))]
    # a small percent read as the share paid gives ten or more times the price ($93,000 for a $7,000 sedan): a value
    # no reader would weigh, so a route lands on the page only within two and a half times the key
    # and a route one printed step from the key can sit nearly as close to the exact price ($44 against a key of $43
    # for $43.40), so "best approximates" would hang on rounding: a route prints two steps or more from the key
    mistakes = [Mis(w, E(v)) for w, v in wrong
                if v is not None and 0 < v <= Q(5, 2) * key and abs(v - key) >= 2 * step]
    what = case.text["base_def"]
    stem = (f"{_cap(case.actor)} {case.scene}. {_cap(_first(case))} is first reduced by {a}%. A customer then "
            f"receives an additional {b}% off the reduced price and pays {units.money(paid)}. Which of the following "
            f"best approximates {what}, in dollars?")
    P = {"kind": "lin1_percent_original_alt2", "paid": float(paid), "d1": float(d1), "d2": float(d2),
         "step": step, "case": case.id}
    ex = E(key)

    def fv(v):
        return money(v.coef, cents=False)
    # the place is drawn first, fixed by the seed, and a draw whose routes cannot put the key there is refused
    place = random.Random(f"place-{seed}").choices(range(4), weights=PCT_WEIGHTS)[0]
    try:
        trio = spread(key, mistakes, rng, fmt_value=fv, weights=tuple(int(i == place) for i in range(4)))
    except ValueError:
        raise ItemError("no clean trio puts the key in this seed's place") from None
    ch, tex, why, letter = choices(ex, trio, rng, fmt_value=fv)
    rationale = (f"The customer paid {units.money(paid)}, which is (1 − {dec(d1)})(1 − {dec(d2)}) = {dec(kept)} of "
                 f"the price before the reductions, so that price was {units.money(paid)} ÷ {dec(kept)}, about "
                 f"{money(key, cents=False)}.")
    return Item("lin1.percent_original_alt2", "linear equation in context", "hard", seed, sent(stem), "mcq", ex,
                letter, rationale, ch, why, tex, params=P)
