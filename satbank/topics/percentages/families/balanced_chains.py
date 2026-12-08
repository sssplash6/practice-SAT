"""Corrected siblings, percents in sequence (meeting 2026-12-07, task 5).

Each template here replaces its parent in serving (`satbank/serving.py`,
REPLACED). The parent still generates by (template, seed) for saved questions.
The mathematics, stems, tiers and formats are the parent's; what changed is
which named wrong answers print:

    compound_share_alt1     the parent printed 300% or 625% for a share of the
                            items, and its count frame had the key smallest on
                            every draw; shares now stay at 100% or less, counts
                            at no more than the people who started, and the pool
                            gains mistakes that land below the key
    two_step_alt1           the key was D on 70% of draws; the pool gains the
                            change read the wrong way and the chain stopped early
    repeated_rate_alt2      the key was C on every draw: two mistakes always sat
    repeated_rate_alt3      below it and two above; the pool gains the decimal
                            slips both ways (alt3 is the wave m1 sibling's fix)
    remainder_total_alt2    the parent printed 28.89 people; a count of people is
                            now a whole number, and the pool gains mistakes a
                            student makes with whole numbers

`pick3.three` chooses the three that print (see its docstring).
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ..values import Q, dec, mcq, places_needed, q, spr, unambiguous
from .alts import PERIODS
from .chains import ATTRS, COMMITTEES, GOODS, GROUPS, SERIES, _prefix
from .pick3 import coin, three

__all__ = ["compound_share_alt1", "two_step_alt1", "repeated_rate_alt2",
           "repeated_rate_alt3", "remainder_total_alt2"]

# How often each place of the key (0 to 3 wrong answers below it) is drawn when a
# fair trio exists for it, measured over seeds 0 to 999 so each letter is the key
# 15% to 35% of the time.
WEIGHTS = {
    "pct.compound_share_alt1": (1, 0.8, 1, 1.3),
    "pct.two_step_alt1": (3.4, 4.6, 5, 0.5),
    "pct.repeated_rate_alt2": (1, 1, 1, 1),
    "pct.repeated_rate_alt3": (1, 1, 1, 1),
    "pct.remainder_total_alt2": (1, 1, 1, 1),
}
LONE = {
    "pct.compound_share_alt1": 0.0,
    "pct.two_step_alt1": 0.45,
    "pct.repeated_rate_alt2": 0.0,
    "pct.repeated_rate_alt3": 0.0,
    "pct.remainder_total_alt2": 0.0,
}


def _p(v) -> str:
    return dec(v, places_needed(v))


def _three(name, rng, key, pool, **kw):
    try:
        return three(rng, key, pool, weights=WEIGHTS[name], lone=LONE[name], **kw)
    except ValueError as exc:
        raise ItemError(str(exc)) from None


def _whole(v) -> bool:
    return v.denominator == 1


# ------------------------------------------------------- COMPOUND SHARE ALT 1

def compound_share_alt1(rng: random.Random, seed: int, *, pcts=None, base=None, ask=None,
                        fmt=None, places=None, ctx=None) -> Item:
    """A percent of a percent -- of a percent -- of the same whole."""
    name = "pct.compound_share_alt1"
    ask = ask or rng.choices(["share", "count", "complement"], weights=[4, 3, 3])[0]
    if pcts is None:
        pcts = tuple(rng.choice([12, 15, 20, 24, 25, 30, 35, 36, 37, 40, 42, 45, 50,
                                 55, 60, 64, 70, 72, 75, 80])
                     for _ in range(3 if ask == "complement" else 2))
    pcts = tuple(q(p) for p in pcts)
    factor = Q(1)
    for p in pcts:
        factor *= p / 100
    share = 100 * factor
    difficulty = "medium"
    keep = None

    if ask == "count":
        who, plural, singular = ctx or rng.choice(SERIES)
        base = q(base if base is not None else rng.randrange(200, 4000, 50))
        key = base * factor
        if key.denominator != 1:
            raise ItemError("a count of people has to come out whole")
        ord_from = ["first", "first and second", "first, second, and third"]
        ord_to = ["second", "third", "fourth"]
        how_many = ["three", "four"][len(pcts) - 2]
        steps = [f"{dec(p, places_needed(p))}% of the people who attended the "
                 f"{ord_from[i]} {singular if i == 0 else plural} attended the "
                 f"{ord_to[i]} {singular}" for i, p in enumerate(pcts)]
        stem = (f"{who} offers a series of {how_many} {plural}. {dec(base, 0)} people "
                f"attended the first {singular}. "
                + ", and ".join([", ".join(steps[:-1]), steps[-1]] if len(steps) > 2
                                else steps)
                + f". How many people attended all {how_many} {plural}?")
        style = "plain"
        before = base * _prefix(pcts, len(pcts) - 1)
        last = pcts[-1]
        dropped = sum(pcts) - (len(pcts) - 1) * 100
        mistakes = {
            "stopped_early": ("stopped at the stage before last, before the final percent "
                              "was applied", before),
            "last_of_everyone": (f"applied {_p(last)}% to everyone who started rather than "
                                 "to the people still taking part", base * last / 100),
            "added": ("added the percentages and took that share of the starting group",
                      base * sum(pcts) / 100),
            "left_at_last": (f"found the people who attended the {ord_to[len(pcts) - 2]} "
                             f"{singular} but not the {ord_to[len(pcts) - 1]} one",
                             before * (100 - last) / 100),
            "dropouts_from_start": ("took each drop-off as a percent of the people who "
                                    "started and subtracted them all from the starting group",
                                    base * dropped / 100 if dropped > 0 else None),
            "ten_times_too_small": ("moved the decimal point one place, dividing by 1,000 "
                                    "rather than 100 in one step", key / 10),
            "missed_one": (f"found the people who missed at least one of the {plural}",
                           base - key),
        }
        # a count of people, no more than started
        keep = lambda v: _whole(v) and v < base                          # noqa: E731
        rationale = " -> ".join(
            [dec(base, 0)] + [dec(base * _prefix(pcts, i + 1),
                                  places_needed(base * _prefix(pcts, i + 1), 2))
                              for i in range(len(pcts))]) + "."
        difficulty = "hard" if len(pcts) > 2 else "medium"
    else:
        attrs = ctx or tuple(rng.sample(ATTRS, len(pcts)))
        holder, the_holder = rng.choice(GROUPS)
        if ask == "complement":
            places = 2 if places is None else places
            key = 100 - share
            body = " ".join(attrs)
            stem = (f"{dec(pcts[0], places_needed(pcts[0]))}% of the items in {holder} are "
                    f"{attrs[0]}. Of those, {dec(pcts[1], places_needed(pcts[1]))}% are also "
                    f"{attrs[1]}."
                    + (f" Of the {attrs[0]} {attrs[1]} items, "
                       f"{dec(pcts[2], places_needed(pcts[2]))}% are also {attrs[2]}."
                       if len(pcts) > 2 else "")
                    + f" Which of the following is closest to the percentage of the items "
                      f"in {the_holder} that are not {body} items?")
            total = sum(pcts)
            mistakes = {
                "decimal_sum_from_100": ("subtracted the sum of the percentages, written as "
                                         "decimals, from 100", 100 - total / 100),
                "decimal_sum": ("added the percentages as decimals and reported the sum",
                                total / 100),
                "described": ("gave the share that is described instead of the share that "
                              "is not", share),
                "sum_from_100": ("subtracted the sum of the percentages from 100",
                                 100 - total),
                "product_ten_times": ("moved the decimal point one place to the right in the "
                                      "product before subtracting it from 100",
                                      100 - share * 10),
                "product_tenth": ("moved the decimal point one place to the left in the "
                                  "product before subtracting it from 100", 100 - share / 10),
                "not_first": (f"found the share that are not {attrs[0]}", 100 - pcts[0]),
                "not_last": (f"subtracted only the last percentage, "
                             f"{dec(pcts[-1], places_needed(pcts[-1]))}%, from 100",
                             100 - pcts[-1]),
            }
            difficulty = "hard"
        else:
            key = share
            if places is None and places_needed(key, 6) > 2:
                places = 2
            both = " and ".join(attrs)
            question = (f"Which of the following is closest to the percentage of the items "
                        f"in {the_holder} that are {both}?" if places == 2
                        else f"What percentage of the items in {the_holder} are {both}?")
            stem = (f"In {holder}, {dec(pcts[0], places_needed(pcts[0]))}% of the items are "
                    f"{attrs[0]}. Of all the {attrs[0]} items in {the_holder}, "
                    f"{dec(pcts[1], places_needed(pcts[1]))}% are also {attrs[1]}."
                    + (f" Of the {attrs[0]} {attrs[1]} items, "
                       f"{dec(pcts[2], places_needed(pcts[2]))}% are also {attrs[2]}."
                       if len(pcts) > 2 else "")
                    + " " + question)
            mistakes = {
                "added": ("added the percentages instead of taking a percent of a percent",
                          sum(pcts)),
                "subtracted": ("subtracted the percentages instead of taking a percent of a "
                               "percent", pcts[0] - pcts[1]),
                "divided": ("divided one percentage by the other", 100 * pcts[1] / pcts[0]),
                "first_alone": ("used the first percentage alone", pcts[0]),
                "second_alone": ("used the second percentage alone", pcts[1]),
                "decimal_product": (f"multiplied {_p(pcts[0] / 100)} by {_p(pcts[1] / 100)} and "
                                    "gave the product without converting it to a percent",
                                    share / 100 if places is not None
                                    or places_needed(share / 100, 6) <= 2 else None),
                "product_tenth": ("moved the decimal point one place in the product",
                                  share / 10 if places is not None
                                  or places_needed(share / 10, 6) <= 2 else None),
                "product_ten_times": ("moved the decimal point one place the other way in the "
                                      "product", share * 10),
                "not_second": (f"found the items that are {attrs[0]} but not {attrs[1]}",
                               pcts[0] * (100 - pcts[1]) / 100),
                "not_first": (f"applied {_p(pcts[1])}% to the items that are not {attrs[0]}",
                              (100 - pcts[0]) * pcts[1] / 100),
            }
        style = "percent"
        base = None
        keep = lambda v: v <= 100                                        # noqa: E731
        if places is not None:
            key = unambiguous(key, Q(1, 10) ** places)
        exact = 100 - share if ask == "complement" else share
        rationale = (" x ".join(f"{dec(p, places_needed(p))}%" for p in pcts)
                     + f" of the whole is {dec(share, places_needed(share, 6))}%"
                     + (f", so {dec(exact, places_needed(exact, 6))}% are not, which is "
                        f"{dec(key, places_needed(key, 4))}% to the nearest hundredth."
                        if ask == "complement" else "."))

    if places is not None:
        key = unambiguous(key, Q(1, 10) ** places)
    P = {"kind": "pct_chain_alt1", "pcts": [float(p) for p in pcts],
         "base": float(base) if base is not None else None, "ask": ask,
         "round": float(places) if places is not None else None}
    step = Q(1, 10) ** places if places is not None else Q(1, 100)
    picked = _three(name, rng, key, mistakes, step=step, keep=keep)
    fmt = fmt or ("spr" if ask == "count" and coin(name, seed) < 0.5 else "mcq")
    if fmt == "spr":
        return spr(name, "a percent of a percent", difficulty, seed, stem, key, rationale,
                   mistakes=[v for v in mistakes.values() if v[1] is not None], params=P)
    return mcq(name, "a percent of a percent", difficulty, seed, stem, key, picked, rng,
               rationale, style=style, places=places, params=P)


# ------------------------------------------------------------- TWO STEP ALT 1

def two_step_alt1(rng: random.Random, seed: int, *, pct1=None, up1=None, pct2=None,
                  up2=None, start=None, ask=None, fmt=None, places=None,
                  letters=None) -> Item:
    """Three numbers in a chain: the first is a percent of the second, and so on."""
    name = "pct.two_step_alt1"
    ask = ask or rng.choice(["times", "value"])
    pct1 = q(pct1 if pct1 is not None else rng.choice(
        [10, 20, 25, 30, 40, 45, 50, 55, 60, 70, 75, 80, 90, 110, 150, 190]))
    pct2 = q(pct2 if pct2 is not None else rng.choice(
        [10, 20, 25, 30, 40, 45, 50, 55, 60, 70, 75, 80, 90, 110, 160, 180]))
    up1 = rng.random() < 0.5 if up1 is None else up1
    up2 = rng.random() < 0.5 if up2 is None else up2
    f1 = 1 + pct1 / 100 if up1 else 1 - pct1 / 100
    f2 = 1 + pct2 / 100 if up2 else 1 - pct2 / 100
    if f1 <= 0 or f2 <= 0:
        raise ItemError("a decrease of a hundred percent leaves nothing to work with")
    w1, w2 = ("greater" if up1 else "less"), ("greater" if up2 else "less")
    o1, o2 = ("less" if up1 else "greater"), ("less" if up2 else "greater")
    g1, g2 = 2 - f1, 2 - f2                  # each factor with its change turned round
    s1, s2 = _p(pct1), _p(pct2)

    if ask == "times":
        a, b, c = letters or rng.choice([("a", "b", "c"), ("x", "y", "z"),
                                         ("m", "n", "p"), ("r", "s", "t")])
        key = f2 * f1
        stem = (f"The number {a} is {s1}% {w1} than the positive number {b}. The number {c} "
                f"is {s2}% {w2} than {a}. The number {c} is how many times {b} ?")
        pool = {
            "first_as_share": (f"read \"{s1}% {w1} than\" as \"{s1}% of\"", f2 * pct1 / 100),
            "second_as_share": (f"read \"{s2}% {w2} than\" as \"{s2}% of\"", f1 * pct2 / 100),
            "both_as_shares": ("read both percents as shares rather than as changes",
                               pct1 * pct2 / 10000),
            "changes_added": ("added the two changes instead of multiplying the two "
                              "factors", 1 + (f1 - 1) + (f2 - 1)),
            "first_turned": (f"read \"{s1}% {w1} than\" as \"{s1}% {o1} than\"", g1 * f2),
            "second_turned": (f"read \"{s2}% {w2} than\" as \"{s2}% {o2} than\"", f1 * g2),
            "divided_by_first": (f"divided by {_p(f1)} instead of multiplying by it, as "
                                 f"though {b} were {s1}% {w1} than {a}", f2 / f1),
            "first_only": (f"stopped at {a}, which is {_p(f1)} times {b}", f1),
        }
        style = "plain"
        start = None
    else:
        a, b = letters or rng.choice([("a", "b"), ("w", "z"), ("m", "n"), ("p", "q")])
        start = q(start if start is not None else rng.randrange(8, 300, 2))
        key = f1 * f2 * start
        n0 = _p(start)
        stem = (f"The number {a} is {s1}% {w1} than the number {b}. The number {b} is "
                f"{s2}% {w2} than {n0}. What is the value of {a} ?")
        net = (pct1 if up1 else -pct1) + (pct2 if up2 else -pct2)
        pool = {
            "first_as_share": (f"read \"{s1}% {w1} than\" as \"{s1}% of\"",
                               start * f2 * pct1 / 100),
            "both_as_shares": ("read both percents as shares rather than as changes",
                               start * pct1 * pct2 / 10000),
            "second_as_share": (f"read \"{s2}% {w2} than\" as \"{s2}% of\"",
                                start * f1 * pct2 / 100),
            "percents_netted": (f"added the two percents and took the {_p(net)}% total as a "
                                f"share of {n0} instead of applying each change in turn",
                                start * net / 100 if net > 0 else None),
            "wrong_end": ("worked the chain from the wrong end, dividing where the item "
                          "multiplies", start * f2 / f1),
            "net_change": (f"added the two percents and applied the {_p(net)}% total as one "
                           f"change to {n0}", start * (1 + net / 100)),
            "first_turned": (f"read \"{s1}% {w1} than\" as \"{s1}% {o1} than\"",
                             start * g1 * f2),
            "second_turned": (f"read \"{s2}% {w2} than\" as \"{s2}% {o2} than\"",
                              start * f1 * g2),
            "stopped_at_b": (f"found {b} and stopped", start * f2),
        }
        style = "plain"

    if places is None and places_needed(key, 6) > 2:
        raise ItemError("this chain does not land on two decimals")
    P = {"kind": "pct_two_step_alt1", "p1": float(pct1), "up1": up1, "p2": float(pct2),
         "up2": up2, "start": float(start) if start is not None else None, "ask": ask}
    rationale = (f"{dec(f1, places_needed(f1, 4))} x {dec(f2, places_needed(f2, 4))}"
                 + (f" x {dec(start, places_needed(start))}" if start is not None else "")
                 + f" = {dec(key, places_needed(key, 6))}.")
    picked = _three(name, rng, key, pool)
    fmt = fmt or ("spr" if coin(name, seed) < 0.45 else "mcq")
    if fmt == "spr":
        return spr(name, "a chain of two percent relations", "hard", seed, stem, key,
                   rationale, mistakes=[v for v in pool.values() if v[1] is not None],
                   params=P)
    return mcq(name, "a chain of two percent relations", "hard", seed, stem, key, picked,
               rng, rationale, style=style, places=places, params=P)


# --------------------------------------------------------- REPEATED RATE ALT 2/3

def _repeat_pool(per, units, pct, k, period, asked, other, whole):
    key = per * (k + 1)
    return {
        "single_period": (f"gave the number of {asked} for a single {period}", per),
        "later_only": (f"counted only the {k} later {period}s and left out the first",
                       per * k),
        "the_complement": (f"found the number of {other} rather than the number of {asked}",
                           units * (1 - pct / 100) * (k + 1)),
        "the_whole_amount": (f"gave the number of {whole} over the period instead of the "
                             f"number of {asked}", units * (k + 1)),
        "decimal_down": (f"moved the decimal point one place, using "
                         f"{dec(pct / 10, places_needed(pct / 10, 3))}% for {_p(pct)}%",
                         key / 10),
        "decimal_up": (f"moved the decimal point one place the other way, using "
                       f"{_p(pct * 10)}% for {_p(pct)}%", key * 10),
        "complement_one_period": (f"found the number of {other} for a single {period}",
                                  units * (1 - pct / 100)),
    }


def repeated_rate_alt2(rng: random.Random, seed: int, *, units=None, pct=None, months=None,
                       thing=None, fmt=None) -> Item:
    """One month's rate held steady across a period: the percent, then the count."""
    name = "pct.repeated_rate_alt2"
    units = q(units if units is not None else rng.randrange(50000, 2000000, 50000))
    pct = q(pct if pct is not None else rng.choice([2, 4, 5, 8, 10, 12, 15, 18, 20, 25]))
    months = months or rng.choice([3, 4, 5, 6, 8, 11])
    thing = thing or rng.choice(GOODS)
    per_month = units * pct / 100
    key = per_month * (months + 1)
    if key.denominator != 1:
        raise ItemError("a count of units has to come out whole")

    stem = (f"During the first month of sales, a company sold {dec(units, 0)} units of a "
            f"certain type of {thing}. During the same month, "
            f"{dec(pct, places_needed(pct))}% of the units sold were returned. If sales "
            f"and the return rate remain the same for each of the next {months} months, "
            f"about how many units of this {thing} will be returned to the company during "
            f"this {months + 1}-month period?")
    P = {"kind": "pct_repeated_alt2", "units": float(units), "p": float(pct),
         "months": months}
    pool = _repeat_pool(per_month, units, pct, months, "month", "units returned",
                        "units that were kept", "units sold")
    rationale = (f"{dec(pct, places_needed(pct))}% of {dec(units, 0)} is "
                 f"{dec(per_month, 0)} a month, and {dec(per_month, 0)} x {months + 1} = "
                 f"{dec(key, 0)}.")
    picked = _three(name, rng, key, pool, keep=_whole)
    fmt = fmt or ("spr" if coin(name, seed) < 0.2 else "mcq")
    if fmt == "spr":
        return spr(name, "a rate repeated over a period", "medium", seed, stem, key,
                   rationale, mistakes=list(pool.values()), params=P)
    return mcq(name, "a rate repeated over a period", "medium", seed, stem, key, picked,
               rng, rationale, params=P)


def repeated_rate_alt3(rng: random.Random, seed: int, *, units=None, pct=None,
                       months=None, ctx=None, fmt=None) -> Item:
    """One period's rate held steady across several periods: the percent, then the
    count, then the count again for every period."""
    name = "pct.repeated_rate_alt3"
    sc = PERIODS[ctx] if ctx is not None else rng.choice(PERIODS)
    lo, hi, step = sc["units"]
    units = q(units if units is not None else rng.randrange(lo, hi, step))
    pct = q(pct if pct is not None else rng.choice(sc["pcts"]))
    k = months or rng.choice(sc["ks"])
    per = units * pct / 100
    key = per * (k + 1)
    if per.denominator != 1:
        raise ItemError("a count for one period has to come out whole")

    stem = sc["stem"].format(units=dec(units, 0), pct=_p(pct), k=k, k1=k + 1)
    period = sc["period"]
    P = {"kind": "pct_repeated_alt3", "units": float(units), "p": float(pct), "months": k}
    pool = _repeat_pool(per, units, pct, k, period, sc["asked"], sc["other"], sc["whole"])
    rationale = (f"{_p(pct)}% of {dec(units, 0)} is {dec(per, 0)} each {period}, and "
                 f"{dec(per, 0)} x {k + 1} = {dec(key, 0)}.")
    skill = "a rate repeated over a period"
    picked = _three(name, rng, key, pool, keep=_whole)
    fmt = fmt or ("spr" if coin(name, seed) < 0.2 else "mcq")
    if fmt == "spr":
        return spr(name, skill, "medium", seed, stem, key, rationale,
                   mistakes=list(pool.values()), params=P)
    return mcq(name, skill, "medium", seed, stem, key, picked, rng, rationale, params=P)


# ------------------------------------------------------ REMAINDER TOTAL ALT 2

def remainder_total_alt2(rng: random.Random, seed: int, *, pcts=None, left=None, ask=None,
                         fmt=None, ctx=None) -> Item:
    """Three categories are given as percents and the fourth as a count of people."""
    name = "pct.remainder_total_alt2"
    ask = ask or rng.choice(["difference", "total", "one_group"])
    body, panel, purpose, roles = ctx or rng.choice(COMMITTEES)
    if pcts is None:
        while True:
            pcts = tuple(rng.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 50])
                         for _ in range(3))
            if 40 <= sum(pcts) <= 90 and pcts[1] != pcts[2]:
                break
    pcts = tuple(q(p) for p in pcts)
    rest = 100 - sum(pcts)
    if rest <= 0:
        raise ItemError("the categories given already use up the whole committee")
    left = q(left if left is not None else rng.randrange(2, 40))
    total = left * 100 / rest
    if total.denominator != 1:
        raise ItemError("the committee has to have a whole number of members")
    counts = [total * p / 100 for p in pcts]
    if any(c.denominator != 1 for c in counts):
        raise ItemError("each group has to have a whole number of members")

    if ask == "difference":
        key = counts[1] - counts[2]
        want = (f"How many more {roles[1]} were invited to join the {panel} than "
                f"{roles[2]}?")
    elif ask == "total":
        key = total
        want = f"How many individuals in total were invited to join the {panel}?"
    else:
        key = counts[1]
        want = f"How many {roles[1]} were invited to join the {panel}?"
    if key <= 0:
        raise ItemError("the comparison has to come out positive")

    stem = (f"{body} is forming a {panel} to discuss {purpose}. Of those invited to join "
            f"the {panel}, " + ", ".join(
                f"{dec(p, places_needed(p))}% are {roles[i]}" for i, p in enumerate(pcts))
            + f", and the remaining {dec(left, 0)} individuals are {roles[3]}. {want}")
    P = {"kind": "pct_remainder_alt2", "pcts": [float(p) for p in pcts],
         "left": float(left), "ask": ask}
    n_left, p1, p2 = dec(left, 0), _p(pcts[1]), _p(pcts[2])
    common = {
        "whole_panel": (f"gave the size of the whole {panel} rather than the group asked "
                        "about", total),
        "left_as_whole": (f"treated the {n_left} remaining individuals as the whole {panel}",
                          left * abs(pcts[1] - pcts[2]) / 100 if ask == "difference"
                          else left * pcts[1] / 100),
        "percents_as_counts": (f"read the percentages printed for the {panel} as counts of "
                               "people", sum(pcts)),
    }
    if ask == "difference":
        pool = {
            "percent_gap": ("subtracted the two percentages and read the difference as a "
                            "count of people", abs(pcts[1] - pcts[2])),
            "added": ("added the two groups instead of comparing them",
                      counts[1] + counts[2]),
            "second_only": (f"found the number of {roles[1]} and did not subtract the "
                            f"{roles[2]}", counts[1]),
            "third_only": (f"found the number of {roles[2]} rather than the difference",
                           counts[2]),
            **common,
        }
    elif ask == "one_group":
        pool = {
            "percent_as_count": (f"read the {p1}% as a count of people", pcts[1]),
            "of_the_remaining": (f"applied {p1}% to the {n_left} remaining individuals "
                                 f"rather than to the whole {panel}", left * pcts[1] / 100),
            "third_group": (f"used the {p2}% for the {roles[2]} rather than the {p1}% for "
                            f"the {roles[1]}", counts[2]),
            "first_group": (f"used the {_p(pcts[0])}% for the {roles[0]} rather than the "
                            f"{p1}% for the {roles[1]}", counts[0]),
            "everyone_else": (f"found everyone on the {panel} except the {roles[1]}",
                              total - counts[1]),
            **common,
        }
    else:
        pool = {
            "over_the_given": (f"divided the {n_left} remaining individuals by the "
                               "percentages that were given rather than by the percentage "
                               "they are", left * 100 / sum(pcts)),
            "rest_as_count": (f"read the {_p(rest)}% left over as a count of people", rest),
            "named_groups_only": (f"found the people in the three groups given as percents "
                                  f"and left out the {n_left} {roles[3]}", total - left),
            "out_of_100": (f"read the percentages as counts out of 100 people and added the "
                           f"{n_left} remaining individuals", 100 + left),
            "percents_plus_left": (f"read the percentages as counts of people and added the "
                                   f"{n_left} remaining individuals", sum(pcts) + left),
            "second_group": (f"found the number of {roles[1]} rather than the whole "
                             f"{panel}", counts[1]),
            "percents_as_counts": common["percents_as_counts"],
        }
    rationale = (f"The {n_left} remaining are {_p(rest)}% of the {panel}, so {dec(total, 0)} "
                 f"were invited"
                 + (f", and {dec(counts[1], 0)} - {dec(counts[2], 0)} = {dec(key, 0)}."
                    if ask == "difference" else
                    f", of whom {p1}% is {dec(key, 0)}." if ask == "one_group" else "."))
    # a count of people: a whole number of them
    picked = _three(name, rng, key, pool, keep=_whole)
    fmt = fmt or ("spr" if coin(name, seed) < 0.45 else "mcq")
    if fmt == "spr":
        return spr(name, "a total from the leftover share", "hard", seed, stem, key,
                   rationale, mistakes=list(pool.values()), params=P)
    return mcq(name, "a total from the leftover share", "hard", seed, stem, key, picked,
               rng, rationale, params=P)
