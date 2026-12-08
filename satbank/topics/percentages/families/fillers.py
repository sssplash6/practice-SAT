"""Corrected siblings that never print an unnamed filler (meeting 2026-12-07, task 5).

Each parent handed `assemble` the first few names of its pool, and when those
collapsed onto the key or onto each other (100 seedlings, where "subtract the
percent as a count" is the complement; a $100 helmet, where 5% tax and $5 are
the same; two shares that round to the same whole percent) the fourth option
was patched with `near-miss arithmetic slip`, which a student reads as "a
nearby value, not tied to a specific mistake". Each sibling serves in place of
its parent (`satbank/serving.py`, REPLACED); the parent still generates by
(template, seed) for saved questions.

A sibling calls its parent for the draw, so the numbers, stem, table, rationale,
tier and format are the parent's byte for byte (the format, and where a parent
has several frames the frame, are drawn from the seed alone by `coin`, so a
draw thrown back cannot change the parent's share of grid-ins or frames;
`of_alt1` throws back so few that it keeps the parent's own draw instead). Only
the three wrong answers of a multiple-choice draw are chosen again: from the
parent's whole named pool plus a few more named mistakes, three at a time by
`pick3.three` (no giveaway, the key's place drawn first), and printed by the
parent's own `values.mcq`. A draw that cannot name three is thrown back.

    change_alt1              percent change between two values; adds "read the
                             original value as the percent", "gave the change
                             as a decimal" and "divided the original by the
                             new value"
    of_alt1                  p% of n in seven frames; each frame offers every
                             parent mistake that fits it, plus "found only the
                             increase" and "subtracted the increase" (a share
                             above 100%), "converted hours using 100 minutes",
                             and "used 20%" (a tip)
    increase_decrease_alt1   n moved by p%; every frame offers the parent's
                             whole pool
    table_share_alt1         a percent out of a table; adds "the rest of the
                             row" and "the smaller of the two percentages"
    remainder_total_alt3     `remainder_total_alt1`: three groups as percents,
                             the fourth as a count; adds the other groups and
                             the counts read out of 100, as `remainder_total_alt2`
                             does for the committee situations
"""

from __future__ import annotations

import random
import re
from dataclasses import replace

from ....item import Item, ItemError
from ..values import Q, dec, mcq, places_needed, q, snap
from .alts import GROUPS as ALT_GROUPS
from .alts import _p, remainder_total_alt1
from .basic import change, increase_decrease, percent_of
from .data import table_share
from .pick3 import _snap, coin, gives_away, three

__all__ = ["change_alt1", "of_alt1", "increase_decrease_alt1", "table_share_alt1",
           "remainder_total_alt3"]

FILLER = "near-miss arithmetic slip"

# How often each place of the key (0 to 3 wrong answers below it) is drawn when a
# fair trio exists for it, measured over seeds 0 to 999 so each letter is the key
# 15% to 35% of the time; and the share of draws thrown back when only one place
# is fair.
WEIGHTS = {
    "pct.change_alt1": (1.2, 1, 0.8, 1.6),
    "pct.of_alt1": (2, 1, 0.9, 1),
    "pct.increase_decrease_alt1": (1, 1, 1, 1),
    "pct.table_share_alt1": (0.5, 0.8, 1.5, 4),
    "pct.remainder_total_alt3": (1, 1, 1, 1),
}
LONE = {
    "pct.change_alt1": 0.0,
    "pct.of_alt1": 0.0,
    "pct.increase_decrease_alt1": 0.0,
    "pct.table_share_alt1": 0.5,
    "pct.remainder_total_alt3": 0.0,
}

# the parents' share of grid-ins among the items they serve (seeds 0 to 999)
SPR = {"pct.change_alt1": 0.27, "pct.increase_decrease_alt1": 0.273,
       "pct.remainder_total_alt3": 0.445}


def _fmt(name: str, seed: int) -> str:
    return "spr" if coin(name, seed) < SPR[name] else "mcq"


def _frame(name: str, seed: int, shares) -> str:
    """A parent frame for this seed, from a stream of its own (see `coin`)."""
    x = random.Random(f"{name}#frame#{seed}").random()
    for frame, share in shares:
        if x < share:
            return frame
        x -= share
    return shares[-1][0]


def _whole(v) -> bool:
    return v.denominator == 1


def lone_double(key, values) -> bool:
    """The key is the only option that is twice another, or the only one that is
    half another (review, 2026-12-07: "doubled the part" is always twice the key
    in `of_alt1`, and the key was its lone half on 29% of the draws)."""
    nums = [Q(key)] + [Q(v) for v in values]
    pairs = [(i, j) for i in range(4) for j in range(4) if i != j and nums[j] != 0
             and nums[i] == 2 * nums[j]]
    return {i for i, _ in pairs} == {0} or {j for _, j in pairs} == {0}


def _three_no_double(rng: random.Random, key, pool, *, step=Q(1, 100), keep=None,
                     weights=None, lone=0.0):
    """`pick3.three`, with a trio also refused when the key is its lone doubled
    or halved option (`lone_double`)."""
    import itertools
    key = Q(key)
    items = pool.values() if isinstance(pool, dict) else pool
    seen, cands = {key}, []
    for why, value in items:
        if value is None:
            continue
        v = _snap(Q(value), Q(step))
        if v <= 0 or v in seen or (keep is not None and not keep(v)):
            continue
        seen.add(v)
        cands.append((why, v))
    by_place: dict[int, list] = {}
    for trio in itertools.combinations(cands, 3):
        vals = [v for _, v in trio]
        if gives_away(key, vals) or lone_double(key, vals):
            continue
        by_place.setdefault(sum(v < key for v in vals), []).append(trio)
    if not by_place:
        raise ValueError("no three named mistakes make a fair set of options")
    places = sorted(by_place)
    if len(places) == 1 and rng.random() < lone:
        raise ValueError("every fair set of options puts the key in one place")
    w = weights or (1, 1, 1, 1)
    place = rng.choices(places, weights=[w[p] for p in places])[0]
    return list(rng.choice(by_place[place]))


def _reoption(item: Item, name: str, kind: str, pool, rng, *, style="plain", places=None,
              cents=None, keep=None, step=Q(1, 100), pick=three) -> Item:
    """The parent's item under the sibling's name, with three named options."""
    params = dict(item.params, kind=kind)
    if item.fmt != "mcq":
        return replace(item, template=name, params=params)
    key = q(item.key.coef)
    try:
        picked = pick(rng, key, pool, step=step, keep=keep, weights=WEIGHTS[name],
                      lone=LONE[name])
    except ValueError as exc:
        raise ItemError(str(exc)) from None
    new = mcq(name, item.skill, item.difficulty, item.seed, item.stem, key, picked, rng,
              item.rationale, style=style, places=places, cents=cents, params=params,
              table=item.table, figure=item.figure)
    keyed = "ABCD".index(new.answer)
    if any(i != keyed and (not r or r == FILLER) for i, r in enumerate(new.reasons)):
        raise ItemError("a distractor no misconception explains")
    return new


# ------------------------------------------------------------------ CHANGE

# the parent's frames, by the share of its items each makes (seeds 0 to 999)
CHANGE_FRAMES = (("percent_increase", 0.300), ("bill", 0.348), ("p_greater", 0.246),
                 ("p_less", 0.106))


def change_alt1(rng: random.Random, seed: int) -> Item:
    """`pct.change` with three named wrong percents, some on each side of the key."""
    name = "pct.change_alt1"
    frame = _frame(name, seed, CHANGE_FRAMES)
    item = change(rng, seed, frame=frame, fmt=_fmt(name, seed))
    p = item.params
    old, new = q(p["old"]), q(p["new"])
    if frame != "bill" and new.denominator != 1:
        # the parent prints a count of 316.8 as 317 and keys the percent of 316.8
        # (20%, where 396 to 317 is 19.9%); a count has to be a whole number
        raise ItemError("the new value is printed rounded")
    if frame == "bill" and not Q(3, 4) <= new / old <= Q(13, 10):
        # a monthly bill does not go from $204 to $2,040, or double (blind solve)
        raise ItemError("a bill does not change by that much")
    item = replace(item, stem=item.stem.replace(" a album", " an album"))
    d = abs(new - old)
    pool = {
        "difference": ("subtracted the two values and read the difference as the percent", d),
        "the_new_value": ("read the value after the change as the percent", new),
        "ratio": ("divided the new value by the old one and read the quotient itself as "
                  "the percent", new / old),
        "ratio_times_100": ("reported the new value as a percent of the old one instead "
                            "of the change", 100 * new / old),
        "over_the_new_value": ("divided the change by the new value instead of by the "
                               "original", 100 * d / new),
        "the_old_value": ("read the original value as the percent", old),
        "as_decimal": ("found the change as a fraction of the original but did not "
                       "multiply by 100 to make it a percent", d / old),
        "old_over_new": ("divided the original value by the new one", 100 * old / new),
    }
    places = None if p["round"] is None else int(p["round"])
    style = "plain" if frame in ("p_greater", "p_less") else "percent"
    step = Q(1, 10) ** places if places is not None else Q(1, 100)
    # a decrease of 100% or more leaves nothing, so a wrong percent decrease that
    # large is crossed out without any arithmetic
    keep = None if new > old else (lambda v: v < 100)
    return _reoption(item, name, "pct_change_alt1", pool, rng, style=style, places=places,
                     step=step, keep=keep)


# ------------------------------------------------------------------ PERCENT OF

OF_NAMES = {
    "bare": ["complement", "whole_less_percent", "part_less_percent", "whole_plus_part",
             "doubled", "ten_times", "tenth_of_part", "percent_itself"],
    "inventory": ["whole_less_percent", "percent_itself", "complement", "part_less_percent",
                  "whole_plus_part", "doubled", "ten_times", "tenth_of_part"],
    "of_last_year": ["whole_plus_percent", "whole_plus_excess", "doubled", "the_excess_only",
                     "whole_less_excess", "percent_itself"],
    "tip_bill": ["standard_eighteen", "tenth_of_whole", "standard_tip", "complement",
                 "double_the_rate", "quarter_the_rate", "twenty"],
    "rate_closest": ["tenth_of_whole", "standard_eighteen", "double_the_rate",
                     "quarter_the_rate", "standard_tip", "twenty"],
    "workday": ["answer_in_hours", "percent_itself", "percent_of_one_hour",
                "minutes_remaining", "hundred_minutes"],
    "by_mass": ["ten_times", "tenth_of_part", "percent_itself", "hundred_times"],
}


def of_alt1(rng: random.Random, seed: int) -> Item:
    """`pct.of` with three named wrong answers, some on each side of the key."""
    name = "pct.of_alt1"
    # the frame and the format come from the parent's own draw, so a seed's first
    # attempt is the parent's item; few draws are thrown back (no fair three), so
    # the shares of frames and formats stay the parent's
    item = percent_of(rng, seed)
    # "520 students enrolled in a community chorus" (blind solve): the same
    # numbers in a program students do enrol in
    item = replace(item, stem=item.stem.replace(" community chorus",
                                                " culinary arts program"))
    p = item.params
    frame = p["frame"]
    pct, n, round_to = q(p["p"]), q(p["n"]), p["round_to"]
    part = n * pct / 100
    every = {
        "complement": ("found the part that is not counted instead of the part asked for",
                       n - part),
        "whole_less_percent": ("subtracted the percent as though it were a count of the "
                               f"{'items' if frame != 'bare' else 'whole'}", n - pct),
        "part_less_percent": ("subtracted the percent from the part after finding it",
                              part - pct),
        "whole_plus_part": ("added the part to the whole instead of reporting the part",
                            n + part),
        "whole_plus_percent": ("added the percent to the whole as though it were a count",
                               n + pct),
        "whole_plus_excess": ("added only the amount by which the percent passes 100 as "
                              "a count", n + (pct - 100)),
        "the_excess_only": ("found only the increase over last year, not this year's "
                            "number", n * (pct - 100) / 100),
        "whole_less_excess": ("subtracted the increase over last year instead of adding "
                              "it", n - n * (pct - 100) / 100),
        "doubled": ("doubled the part", 2 * part),
        "ten_times": ("moved the decimal point one place, using "
                      f"{dec(pct * 10, places_needed(pct * 10, 5))}% of the whole", 10 * part),
        "tenth_of_part": ("moved the decimal point one place the other way, using "
                          f"{dec(pct / 10, places_needed(pct / 10, 5))}% of the whole",
                          part / 10),
        "hundred_times": ("used the percent as a decimal without dividing by 100",
                          100 * part),
        "percent_itself": ("gave the percent itself as the answer", pct),
        "tenth_of_whole": ("took a tenth of the bill, the tip that is quickest to work "
                           "out, rather than the stated rate", n / 10),
        "standard_tip": ("used the customary 15% rather than the rate the item states",
                         n * Q(15, 100)),
        "standard_eighteen": ("used the 18% many restaurants suggest rather than the rate "
                              "the item states", n * Q(18, 100)),
        "twenty": ("used 20%, a common tip that is easy to work out, rather than the rate "
                   "the item states", n * Q(20, 100)),
        "double_the_rate": (f"doubled the rate, tipping {dec(pct * 2, 0)}% of the bill",
                            n * pct / 50),
        "quarter_the_rate": ("moved the decimal point in the rate, tipping "
                             f"{dec(pct, 1)}% as {dec(pct / 10, places_needed(pct / 10, 3))}%",
                             n * pct / 1000),
        "answer_in_hours": ("gave the time in hours and did not convert it to minutes", part),
        "percent_of_one_hour": ("took the percent of a single hour instead of the whole "
                                "workday", pct * Q(60, 100)),
        "minutes_remaining": ("gave the minutes left over rather than the minutes spent",
                              n * 60 - part * 60),
        "hundred_minutes": ("converted the hours to minutes as though an hour had 100 "
                            "minutes", part * 100),
    }
    pool = {k: every[k] for k in OF_NAMES[frame]}
    if round_to:
        step = q(round_to)
        pool = {k: (why, snap(v, step)) for k, (why, v) in pool.items()}
    else:
        step = Q(1, 100)
    style = "money" if frame in ("tip_bill", "rate_closest") else "plain"
    cents = True if frame == "rate_closest" else None
    keep = _whole if frame in ("inventory", "of_last_year", "workday") else None
    return _reoption(item, name, "pct_of_alt1", pool, rng, style=style, cents=cents,
                     keep=keep, step=step, pick=_three_no_double)


# ------------------------------------------------------------------ INCREASE / DECREASE

SHIFT_FRAMES = (("bare", 0.317), ("sales_tax", 0.223), ("discount", 0.259),
                ("projection", 0.201))


def increase_decrease_alt1(rng: random.Random, seed: int) -> Item:
    """`pct.increase_decrease` with three named wrong answers on both sides of the key."""
    name = "pct.increase_decrease_alt1"
    frame = _frame(name, seed, SHIFT_FRAMES)
    item = increase_decrease(rng, seed, frame=frame, fmt=_fmt(name, seed))
    item = _believable_shift(item, frame, rng)
    p = item.params
    n, pct, up, round_to = q(p["n"]), q(p["p"]), p["up"], p["round_to"]
    sign = 1 if up else -1
    ratio = 1 + sign * pct / 100
    big = n >= 10000 and n % 1000 == 0
    pool = {
        "undo_the_change": ("worked backwards, treating the given number as the result "
                            "of the change rather than the start of it", n / ratio),
        "undo_the_other_way": ("worked backwards and reversed the direction as well",
                               n / (1 - sign * pct / 100)),
        "whole_plus_result": ("added the changed number to the original instead of "
                              "reporting it", n + n * ratio),
        "percent_as_count": (f"{'added' if up else 'subtracted'} the percent as though it "
                             "were a count", n + sign * pct),
        "percent_as_dimes": ("moved the decimal point one place when converting the "
                             "percent", n + sign * pct / 10),
        "percent_as_cents": ("moved the decimal point two places the wrong way when "
                             "converting the percent", n + sign * pct / 100),
        "change_only": ("gave the size of the change instead of the amount after it",
                        n * pct / 100),
        "wrong_direction": (f"{'subtracted' if up else 'added'} the change instead of "
                            f"{'adding' if up else 'subtracting'} it",
                            n * (1 - sign * pct / 100)),
        "percent_decimal_slip": (f"used {dec(pct / 10, places_needed(pct / 10, 3))}% "
                                 f"instead of {dec(pct, places_needed(pct))}%",
                                 n * (1 + sign * pct / 1000)),
        "percent_as_count_thousands": (
            f"{'added the percent to' if up else 'subtracted the percent from'} the count "
            f"of thousands, as though {dec(n, 0)} were just {dec(n / 1000, 0)}",
            n + sign * pct * 1000 if big else None),
        "percent_as_count_hundreds": (
            f"{'added the percent to' if up else 'subtracted the percent from'} the count "
            f"of hundreds, as though {dec(n, 0)} were just {dec(n / 100, 0)}",
            n + sign * pct * 100 if big else None),
    }
    if frame == "projection":
        # a population of 113,000 is not 113,005: the slips that land a few people
        # away print as the key once the page rounds to the hundred
        for k in ("percent_as_count", "percent_as_dimes", "percent_as_cents"):
            pool.pop(k)
    if round_to:
        step = q(round_to)
        pool = {k: (why, None if v is None else snap(v, step))
                for k, (why, v) in pool.items()}
    else:
        step = Q(1, 100)
    style = "money" if frame in ("sales_tax", "discount") else "plain"
    return _reoption(item, name, "pct_shift_alt1", pool, rng, style=style, step=step)


# The parent's prices and situations, kept believable (blind solve, 2026-12-07):
# a $250 shirt and a $10 jacket, a bookstore selling raincoats and kettles,
# 534,000 season ticket holders in a town, households up 92% in 8 years.
PRICES = {"shirt": (10, 60), "jacket": (40, 250), "toaster": (15, 90),
          "desk lamp": (15, 90), "backpack": (20, 120), "bicycle helmet": (20, 150),
          "raincoat": (30, 160), "pair of boots": (40, 220), "lamp": (15, 150),
          "kettle": (15, 80)}
SELLERS = {"jacket": ["a clothing store", "a sporting goods store"],
           "raincoat": ["a clothing store", "a sporting goods store"],
           "backpack": ["a sporting goods store", "a bookstore", "a clothing store"],
           "pair of boots": ["a clothing store", "a sporting goods store"],
           "lamp": ["a hardware store", "a furniture store"],
           "kettle": ["a hardware store", "a kitchen supply store"]}
_SALE = re.compile(r"items in (.+?) have been reduced by .*? price of a (.+?) with an "
                   r"original price")
_TAXED = re.compile(r"cost of a certain (.+?) is \$")


def _believable_shift(item: Item, frame: str, rng: random.Random) -> Item:
    """Throw back a price the thing would not have, sell the thing in a shop that
    sells it, count residents rather than season ticket holders in a town of
    hundreds of thousands, and keep a projected change to 30% or less."""
    n, pct, stem = q(item.params["n"]), q(item.params["p"]), item.stem
    if frame == "sales_tax":
        m = _TAXED.search(stem)
        if m is None:
            raise ItemError("the taxed item is not where the stem says")
        lo, hi = PRICES[m.group(1)]
        if not lo <= n <= hi:
            raise ItemError("not a price this item has")
    elif frame == "discount":
        m = _SALE.search(stem)
        if m is None:
            raise ItemError("the sale item is not where the stem says")
        shop, thing = m.groups()
        lo, hi = PRICES[thing]
        if not lo <= n <= hi:
            raise ItemError("not a price this item has")
        if shop not in SELLERS[thing]:
            stem = stem.replace(f"items in {shop} have",
                                f"items in {rng.choice(SELLERS[thing])} have", 1)
    elif frame == "projection":
        if pct > 30:
            raise ItemError("a planning report does not project a change that large")
        stem = stem.replace("season ticket holders", "residents")
    return replace(item, stem=stem)


# ------------------------------------------------------------------ TABLE SHARE

TABLE_ASKS = (("row_share", 0.369), ("group_diff", 0.608), ("ratio", 0.023))


def _snap1(v):
    v = q(v)
    k = v.numerator // v.denominator
    return Q(k + (1 if 2 * (v - k) >= 1 else 0))


def _row_labels(table, cell, row_total, col_total):
    """The row and column names of the cell the item asks about, read back off the
    printed table (the parent's params keep the numbers only)."""
    head, body, foot = table[0], table[1:-1], table[-1]
    for row in body:
        if row[-1].replace(",", "") != str(row_total):
            continue
        for j, c in enumerate(row[1:-1], start=1):
            if c.replace(",", "") == str(cell) and foot[j].replace(",", "") == str(col_total):
                return row[0], head[j]
    raise ItemError("the asked-about cell is not where the table says")


def _grid_back(table):
    """The column names and the counts of a two-way table, read off the page."""
    cols = table[0][1:-1]
    counts = [[int(c.replace(",", "")) for c in row[1:-1]] for row in table[1:-1]]
    return cols, counts


def table_share_alt1(rng: random.Random, seed: int) -> Item:
    """`pct.table_share` with three named wrong percents, some on each side of the key."""
    name = "pct.table_share_alt1"
    ask = _frame(name, seed, TABLE_ASKS)
    item = table_share(rng, seed, ask=ask)
    item = replace(item, stem=item.stem.replace("travelling", "traveling"))
    p = item.params
    if ask == "ratio":
        a, b, total = q(p["a"]), q(p["b"]), q(p["total"])
        m = re.search(r" in (\w+) (\S+) is p% of the number of .* in \1 (\S+)\.", item.stem)
        if m is None:
            raise ItemError("the two rows compared are not where the stem says")
        word, lb, la = m.groups()
        pool = {
            "inverted": ("divided the two counts the other way round", 100 * b / a),
            "difference": ("subtracted the two counts and read the difference as the "
                           "percent", abs(a - b) if abs(a - b) <= 400 else None),
            "against_the_table": (f"compared {word} {lb} with the whole table instead of "
                                  f"with {word} {la}", 100 * a / total),
            "excess": ("found the percent by which one count exceeds the other, not the "
                       "percent it is of it", 100 * abs(a - b) / b),
        }
        places = None if p["round"] is None else int(p["round"])
        return _reoption(item, name, "pct_table_alt1", pool, rng, places=places)
    if ask == "row_share":
        cell, rt, ct, grand = (q(p[k]) for k in ("cell", "row_total", "col_total", "grand"))
        row, col = _row_labels(item.table, p["cell"], p["row_total"], p["col_total"])
        pool = {
            "grand_total": ("divided by the total for the whole table instead of by the "
                            f"total for {row}", _snap1(100 * cell / grand)),
            # a share of a row above 100% is crossed out on sight (review, 2026-12-07)
            "cell_as_percent": ("read the count in the cell as the percent",
                                cell if cell < 100 else None),
            "column_total": (f"divided by the total for the {col} column instead of by the "
                             f"total for {row}", _snap1(100 * cell / ct)),
            "row_of_table": (f"gave {row}'s share of the whole table rather than the share "
                             "asked about", _snap1(100 * rt / grand)),
            "rest_of_row": (f"found the percent of {row}'s total in the other columns, not "
                            f"in the {col} column", _snap1(100 * (rt - cell) / rt)),
        }
        cols, counts = _grid_back(item.table)
        i = [r[0] for r in item.table[1:-1]].index(row)
        for k, other in enumerate(cols):
            if other != col:
                pool[f"col{k}"] = (f"read the {other} column instead of the {col} column",
                                   _snap1(100 * q(counts[i][k]) / rt))
        return _reoption(item, name, "pct_table_alt1", pool, rng, style="percent",
                         places=0, step=Q(1))
    a_cell, a_tot, b_cell, b_tot, ct, grand = (
        q(p[k]) for k in ("a_cell", "a_total", "b_cell", "b_total", "col_total", "grand"))
    pa, pb = 100 * a_cell / a_tot, 100 * b_cell / b_tot
    pool = {
        "both_over_grand": ("divided both counts by the total for the whole table instead "
                            "of by each group's own total",
                            _snap1(abs(100 * a_cell / grand - 100 * b_cell / grand))),
        "diff_over_column": ("divided the difference in the counts by the column total",
                             _snap1(100 * abs(a_cell - b_cell) / ct)),
        "larger_share": ("gave the larger of the two percentages rather than the "
                         "difference", _snap1(max(pa, pb))),
        "smaller_share": ("gave the smaller of the two percentages rather than the "
                          "difference", _snap1(min(pa, pb))),
        "shares_added": ("added the two percentages instead of subtracting them",
                         _snap1(pa + pb)),
    }
    # the parent's free draws compare rows 0 and 1 with rows 2 and 3 in column 0
    cols, counts = _grid_back(item.table)
    if (counts[0][0] + counts[1][0], counts[2][0] + counts[3][0]) == (a_cell, b_cell):
        for k in range(1, len(cols)):
            ka, kb = counts[0][k] + counts[1][k], counts[2][k] + counts[3][k]
            pool[f"col{k}"] = (f"read the {cols[k]} column instead of the {cols[0]} column",
                               _snap1(abs(100 * q(ka) / a_tot - 100 * q(kb) / b_tot)))
    new = _reoption(item, name, "pct_table_alt1", pool, rng, style="percent", places=0,
                    step=Q(1))
    # 32.30% - 21.64% is 10.66%, keyed 11%, but a student who rounds the two
    # percents first gets 32% - 22% = 10% (blind solve, 2026-12-07): when that is
    # one of the other options the item has two defensible answers
    early = abs(_snap1(pa) - _snap1(pb))
    if early != q(new.key.coef) and new.fmt == "mcq":
        keyed = "ABCD".index(new.answer)
        if any(i != keyed and c.replace("%", "").strip() == str(early)
               for i, c in enumerate(new.choices)):
            raise ItemError("rounding the two percents first lands on another option")
    return new


# ------------------------------------------------------------------ REMAINDER TOTAL

REMAINDER_ASKS = (("difference", 0.226), ("total", 0.381), ("one_group", 0.393))


def _scenario(stem: str, pcts, left):
    for sc in ALT_GROUPS:
        lead = sc["stem"].format(p0=_p(pcts[0]), p1=_p(pcts[1]), p2=_p(pcts[2]),
                                 left=dec(left, 0))
        if stem.startswith(re.sub(r"\s+", " ", lead).strip()):
            return sc
    raise ItemError("the situation this stem was drawn from is not in the list")


def remainder_total_alt3(rng: random.Random, seed: int) -> Item:
    """`pct.remainder_total_alt1` with three named wrong counts on both sides of the key."""
    name = "pct.remainder_total_alt3"
    ask = _frame(name, seed, REMAINDER_ASKS)
    item = remainder_total_alt1(rng, seed, ask=ask, fmt=_fmt(name, seed))
    p = item.params
    pcts = [q(v) for v in p["pcts"]]
    left = q(p["left"])
    sc = _scenario(item.stem, pcts, left)
    rest = 100 - sum(pcts)
    total = left * 100 / rest
    counts = [total * v / 100 for v in pcts]
    whole, rem = sc["whole"], sc["rem"].format(left=dec(left, 0))
    p0, p1, p2 = _p(pcts[0]), _p(pcts[1]), _p(pcts[2])
    # the sum of the three percentages answers only the total question, and only
    # with the leftover group forgotten as well (review, 2026-12-07)
    pool = {}
    if ask == "total":
        pool["percents_as_counts"] = (f"read the percentages as {sc['counts']} and left "
                                      f"out {rem}", sum(pcts))
    if ask == "difference":
        pool.update({
            "percents_subtracted": (f"subtracted the two percentages and read the "
                                    f"difference as {sc['count']}", abs(pcts[1] - pcts[2])),
            "groups_added": ("added the two groups instead of comparing them",
                             counts[1] + counts[2]),
            "the_whole": (f"gave the total for {whole} rather than the group asked about",
                          total),
            "left_as_whole": (f"treated {rem} as {whole}",
                              left * abs(pcts[1] - pcts[2]) / 100),
            "second_only": (f"found the {p1}% group and did not subtract the {p2}% group",
                            counts[1]),
            "third_only": (f"found the {p2}% group rather than the difference", counts[2]),
        })
    elif ask == "one_group":
        pool.update({
            "percent_as_count": (f"read the {p1}% as {sc['count']}", pcts[1]),
            "applied_to_left": (f"applied {p1}% to {rem} rather than to {whole}",
                                left * pcts[1] / 100),
            "the_whole": (f"gave the total for {whole} rather than the group asked about",
                          total),
            "third_group": (f"used the {p2}% group rather than the {p1}% group",
                            counts[2]),
            "first_group": (f"used the {p0}% group rather than the {p1}% group",
                            counts[0]),
            "everyone_else": (f"found everyone except the {p1}% group", total - counts[1]),
        })
    else:
        pool.update({
            "divided_by_given": (f"divided {rem} by the percentages that were given rather "
                                 "than by the percentage they are", left * 100 / sum(pcts)),
            "rest_as_count": (f"read the {_p(rest)}% left over as {sc['count']}", rest),
            "left_out": (f"added up only the groups given as percentages, leaving out "
                         f"{rem}", total - left),
            "out_of_100": (f"read the percentages as counts out of 100 and added {rem}",
                           100 + left),
            "percents_plus_left": (f"read the percentages as {sc['counts']} and added "
                                   f"{rem}", sum(pcts) + left),
            "second_group": (f"found the {p1}% group rather than {whole}", counts[1]),
        })
    return _reoption(item, name, "pct_remainder_alt3", pool, rng, keep=_whole, step=Q(1))
