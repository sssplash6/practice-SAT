"""Corrected siblings, percents read off a table or a vote (meeting 2026-12-07, task 5).

Each template here replaces its parent in serving (`satbank/serving.py`,
REPLACED). The parent still generates by (template, seed) for saved questions.
The mathematics, stems, tiers and formats are the parent's; what changed is
which named wrong answers print:

    percent_table_alt2   the key was D on 70% of draws, often far above three
    percent_table_alt3   small options (13, 77, 120, 770); the pool gains
                         mistakes that land above the key (the decimal point
                         moved the other way, the percent taken off the total
                         as a count, the rows read the wrong way round), and no
                         count is more than the total (alt3 fixes the wave m1
                         sibling)
    series_alt1          the key was B on 85% of draws; the pool's later
                         entries (halved, doubled, the bare difference) now
                         print as often as its first three, and a projection
                         gains the new rate applied to the wrong year
    conclusion_alt2      the key was the only sentence without "all" and the
                         longest one on a quarter of draws; the key is said one
                         of two ways and the pool gains wrong conclusions in the
                         key's own register, so no trio singles it out

`pick3.three` and `pick3.sentences` choose the three that print.
"""

from __future__ import annotations

import random

from ....item import Item, ItemError
from ....plot import line_graph
from ..values import Q, dec, mcq, places_needed, q, snap, spr, text_mcq
from .alts import POLLS, TABLES
from .data import GRAPHED, SERIES_CTX, SOLD, SURVEYS
from .pick3 import coin, sentences, three

__all__ = ["percent_table_alt2", "percent_table_alt3", "series_alt1", "conclusion_alt2"]

# How often each place of the key (0 to 3 wrong answers below it) is drawn when a
# fair trio exists for it, measured over seeds 0 to 999 so each letter is the key
# 15% to 35% of the time.
WEIGHTS = {
    "pct.percent_table_alt2": (5, 1, 1.1, 1.6),
    "pct.percent_table_alt3": (5, 0.8, 0.8, 1),
    "pct.series_alt1": (1, 1, 1, 1),
}
LONE = {
    "pct.percent_table_alt2": 0.0,
    "pct.percent_table_alt3": 0.0,
    "pct.series_alt1": 0.0,
}


def _p(v) -> str:
    return dec(v, places_needed(v))


def _three(name, rng, key, pool, **kw):
    try:
        return three(rng, key, pool, weights=WEIGHTS[name], lone=LONE[name], **kw)
    except ValueError as exc:
        raise ItemError(str(exc)) from None


# ------------------------------------------------------ PERCENT TABLE ALT 2 / 3

def _rounded(v) -> str:
    """A count prints whole, so a slip that lands between two counts is shown rounded
    (reviewer fix, 2026-12-07: the name now says so)."""
    return "" if v.denominator == 1 else ", then rounded to a whole number"


def _table_pool(total, pcts, picks, ask, cats, unit):
    """The named wrong counts for "how many of the `total` are in the rows named"."""
    share = sum(pcts[i] for i in picks)
    shown = share if ask != "neither" else 100 - share
    key = total * shown / 100
    first, two = picks[0], len(picks) > 1
    pool = {
        "the_percentage": (f"gave the percentage rather than the number of {unit} it "
                           "stands for", shown),
        "left_out": (f"found the {unit} the question leaves out rather than the {unit} it "
                     "asks about", total - key),
        "percent_as_count": ("subtracted the percent from the total as though it were a "
                             "count", total - shown),
        "decimal_slip": ("moved the decimal point one place when converting the percent"
                         + _rounded(key / 10), snap(key / 10, 1)),
        "decimal_slip_up": ("moved the decimal point one place the other way when "
                            "converting the percent", key * 10),
    }
    if two:
        second = picks[1]
        if ask == "neither":
            pool["first_row_alone"] = (f"left out only the {cats[first]} row",
                                       total * (100 - pcts[first]) / 100)
            pool["second_row_alone"] = (f"left out only the {cats[second]} row",
                                        total * (100 - pcts[second]) / 100)
        else:
            pool["first_row_alone"] = (f"used the {cats[first]} row alone",
                                       total * pcts[first] / 100)
            pool["second_row_alone"] = (f"used the {cats[second]} row alone",
                                        total * pcts[second] / 100)
        product = total * pcts[first] * pcts[second] / 10000
        pool["percents_multiplied"] = ("multiplied the two percentages instead of adding "
                                       "them" + _rounded(product), snap(product, 1))
    return key, shown, pool


def _in_total(total):
    # a count of the people (or acres, or tons) surveyed: whole, and no more than all of them
    return lambda v: v.denominator == 1 and v < total


def percent_table_alt2(rng: random.Random, seed: int, *, survey=None, pcts=None, total=None,
                       picks=None, fmt=None, ask=None) -> Item:
    """The table holds percents; the item wants a count out of a stated total."""
    name = "pct.percent_table_alt2"
    sc = survey if isinstance(survey, dict) else SURVEYS[survey or 0] if survey is not None \
        else rng.choice(SURVEYS)
    cats = sc["cats"]
    if pcts is None:
        while True:
            pcts = [rng.randrange(1, 45) for _ in cats[:-1]]
            if 40 < sum(pcts) < 97:
                break
        pcts.append(100 - sum(pcts))
    pcts = [q(p) for p in pcts]
    if sum(pcts) != 100:
        raise ItemError("the percentages in the table have to total 100")
    total = q(total if total is not None else rng.randrange(400, 5000, 100))
    ask = ask or rng.choice(["two", "two", "one", "neither"])
    picks = picks or (rng.sample(range(len(cats)), 2) if ask != "one"
                      else [rng.randrange(len(cats))])
    key, shown, pool = _table_pool(total, pcts, picks, ask, cats, "people")
    if key.denominator != 1 or key <= 0:
        raise ItemError("a count of people has to come out whole")

    named = " or ".join(sc["join"][cats[i]] for i in picks)
    if len(picks) > 1:
        named = "either " + named
    body = (sc["neg"] if ask == "neither" else sc["ask"]).format(cats=named)
    stem = sc["lead"].format(total=dec(total, 0)) + " Based on the table, " + body + "?"
    table = [list(sc["head"])] + [[cats[i], dec(pcts[i], places_needed(pcts[i])) + "%"]
                                 for i in range(len(cats))]
    P = {"kind": "pct_percent_table_alt2", "pcts": [float(p) for p in pcts],
         "total": float(total), "picks": list(picks), "ask": ask}
    rationale = f"{_p(shown)}% of {dec(total, 0)} is {dec(key, 0)}."
    picked = _three(name, rng, key, pool, keep=_in_total(total))
    fmt = fmt or ("spr" if coin(name, seed) < 0.2 else "mcq")
    if fmt == "spr":
        return spr(name, "a count from a table of percents", "easy", seed, stem, key,
                   rationale, mistakes=list(pool.values()), params=P, table=table)
    return mcq(name, "a count from a table of percents", "easy", seed, stem, key, picked,
               rng, rationale, params=P, table=table)


def percent_table_alt3(rng: random.Random, seed: int, *, scenario=None, pcts=None,
                       total=None, picks=None, fmt=None, ask=None) -> Item:
    """The table holds percents; the item wants a count out of a stated total."""
    name = "pct.percent_table_alt3"
    sc = TABLES[scenario] if scenario is not None else rng.choice(TABLES)
    cats = sc["cats"]
    if pcts is None:
        while True:
            pcts = [rng.randrange(2, 40) for _ in cats[:-1]]
            if 75 <= sum(pcts) <= 97:
                break
        pcts.append(100 - sum(pcts))
    pcts = [q(p) for p in pcts]
    if sum(pcts) != 100:
        raise ItemError("the percentages in the table have to total 100")
    lo, hi = sc["totals"]
    total = q(total if total is not None else rng.randrange(lo, hi, 100))
    ask = ask or rng.choice(["two", "two", "one", "neither"])
    picks = picks or (rng.sample(range(len(cats) - 1), 2) if ask != "one"
                      else [rng.randrange(len(cats) - 1)])
    unit = sc["unit"]
    key, shown, pool = _table_pool(total, pcts, picks, ask, cats, unit)
    if key.denominator != 1 or key <= 0:
        raise ItemError("a count has to come out whole")

    words = [sc["join"][cats[i]] for i in picks]
    if ask == "neither" and sc.get("nor"):     # "were neither paper nor glass"
        named = ("neither " + " nor ".join(words)) if len(words) > 1 else "not " + words[0]
    else:                                      # "did not choose either art or music"
        named = ("either " + " or ".join(words)) if len(words) > 1 else words[0]
    question = (sc["neg"] if ask == "neither" else sc["ask"]).format(cats=named)
    stem = sc["lead"].format(total=dec(total, 0)) + " " + question
    table = [list(sc["head"])] + [[cats[i], _p(pcts[i]) + "%"] for i in range(len(cats))]
    P = {"kind": "pct_percent_table_alt3", "pcts": [float(p) for p in pcts],
         "total": float(total), "picks": list(picks), "ask": ask}
    rationale = f"{_p(shown)}% of {dec(total, 0)} is {dec(key, 0)}."
    skill = "a count from a table of percents"
    picked = _three(name, rng, key, pool, keep=_in_total(total))
    fmt = fmt or ("spr" if coin(name, seed) < 0.2 else "mcq")
    if fmt == "spr":
        return spr(name, skill, "easy", seed, stem, key, rationale,
                   mistakes=list(pool.values()), params=P, table=table)
    return mcq(name, skill, "easy", seed, stem, key, picked, rng, rationale, params=P,
               table=table)


# ---------------------------------------------------------------- SERIES ALT 1

def series_alt1(rng: random.Random, seed: int, *, values=None, start_year=None,
                step=None, i=None, j=None, ask=None, fmt=None, places=None, ctx=None,
                multiple=None, show=None) -> Item:
    """A value per year, and the percent between two of the years."""
    name = "pct.series_alt1"
    ask = ask or rng.choices(["change", "project"], weights=[3, 2])[0]

    if ask == "project":
        who, thing, short = ctx or rng.choice(SOLD)
        y0 = start_year or rng.choice([2009, 2011, 2012, 2014, 2016])
        multiple = multiple or rng.choice([2, 2, 3])
        v0 = q(values[0] if values else rng.randrange(10, 60) * 200)
        rate = q(rng.choice([Q(1, 20), Q(1, 10), Q(3, 20), Q(1, 5), Q(1, 4)]))
        v1 = q(values[1] if values else v0 * (1 + rate))
        d = v1 - v0
        r = d / v0
        key = v1 * (1 + r / multiple)
        if v1.denominator != 1 or key.denominator != 1:
            raise ItemError("a number of things sold has to come out whole")
        word = {2: "double", 3: "triple"}[multiple]
        part = "half" if multiple == 2 else "a third"
        table = [["Year", f"{thing.capitalize()} sold"], [str(y0), dec(v0, 0)],
                 [str(y0 + 1), dec(v1, 0)]]
        stem = (f"The manager of {who} received the report above on the number of {thing} "
                f"sold by {short}. The manager estimated that the percent increase from "
                f"{y0} to {y0 + 1} would be {word} the percent increase from {y0 + 1} to "
                f"{y0 + 2}. How many {thing} did the manager expect would be sold in "
                f"{y0 + 2}?")
        pool = {
            "share_of_the_rise": (f"added {part} of the previous rise in {thing} instead of "
                                  f"{part} of the percent increase", v1 + d / multiple),
            "multiplied_the_rate": (f"{word}d the percent increase instead of dividing it "
                                    f"by {multiple}", v1 * (1 + r * multiple)),
            "multiples_of_the_rise": (f"added {multiple} times the previous rise in "
                                      f"{thing}", v1 + multiple * d),
            "same_rate_again": ("used the same percent increase again", v1 * (1 + r)),
            "from_the_first_year": (f"applied the new percent increase to the {y0} figure "
                                    f"instead of the {y0 + 1} figure", v0 * (1 + r / multiple)),
            "took_it_off": (f"took {part} of the percent increase off the {y0 + 1} figure "
                            "instead of adding it", v1 * (1 - r / multiple)),
        }
        rationale = (f"The increase from {y0} to {y0 + 1} is "
                     f"{dec(100 * r, places_needed(100 * r, 4))}%, so the next increase is "
                     f"{dec(100 * r / multiple, places_needed(100 * r / multiple, 4))}%: "
                     f"{dec(v1, 0)} x "
                     f"{dec(1 + r / multiple, places_needed(1 + r / multiple, 6))} = "
                     f"{dec(key, places_needed(key, 4))}.")
        P = {"kind": "pct_series_alt1", "ask": "project", "v0": float(v0), "v1": float(v1),
             "multiple": multiple, "round": float(places) if places is not None else None}
        # a number of things sold: whole
        return _finish(name, rng, seed, stem, key, pool, rationale, P, table, fmt, places,
                       "plain", "hard", keep=lambda v: v.denominator == 1)

    if isinstance(ctx, dict):                    # a caller names its own context
        sc, graph = ctx, "ylabel" in ctx
    else:
        graph = (show or rng.choices(["table", "graph"], weights=[3, 1])[0]) == "graph"
        sc = rng.choice(GRAPHED if graph else SERIES_CTX)
    step = step or (1 if graph else rng.choice([1, 5, 10]))
    unit = Q(1) if sc["places"] == 0 else Q(1, 100)
    mono = sc.get("mono", False)
    if values is None:
        n = rng.choice([9, 11, 13]) if graph else rng.choice([4, 5, 6, 6])
        i = (rng.randrange(n - 4) if graph else rng.randrange(n - 1)) if i is None else i
        j = (i + rng.choice([3, 4]) if graph else i + 1) if j is None else j
        choices = ([Q(21, 20), Q(11, 10), Q(5, 4), Q(3, 2), Q(8, 5), 2] if mono
                   else [Q(1, 2), Q(4, 5), Q(9, 10), Q(19, 20), Q(21, 20), Q(11, 10),
                         Q(5, 4), Q(3, 2), Q(8, 5), 2, Q(5, 2), 3])
        ratio = q(rng.choice(choices))
        den = ratio.denominator

        def drift():
            return q(rng.randrange(105, 145) if mono else rng.randrange(45, 230)) / 100

        if graph:
            base = rng.randrange(2, 13) * 5
            u = [rng.randrange(1, 2 * base + 1) for _ in range(n)]
            u[i] = -(-u[i] // den) * den
            u[j] = int(u[i] * ratio)
        else:
            u = [rng.randrange(1, 21) * 20]
            for _ in range(n - 1):
                u.append(max(1, int(snap(u[-1] * drift(), 1))))
            u[i] = -(-u[i] // den) * den                  # up to a multiple of den
            u[j] = int(u[i] * ratio)
            for k in range(j + 1, n):
                u[k] = max(1, int(snap(u[k - 1] * drift(), 1)))
            for k in range(i - 1, -1, -1):
                u[k] = max(1, int(snap(u[k + 1] / drift(), 1)))
        values = [x * unit for x in u]
        start_year = start_year or rng.randint(1960, 2020 - (n - 1) * step)
    else:
        i = 0 if i is None else i
        j = 1 if j is None else j
    y0 = start_year or rng.choice([1960, 1970, 1980, 1990, 2000, 2004])
    values = [q(v) for v in values]
    if any(places_needed(v, 6) > sc["places"] or v <= 0 for v in values):
        raise ItemError("a value in this series does not print at the stated precision")
    if max(values) > (20 if sc["places"] == 2 else 20000):
        raise ItemError("this series runs away to values the context cannot carry")
    a, b = values[i], values[j]
    if a <= 0 or b <= 0 or a == b:
        raise ItemError("the two years have to differ")
    if graph and j - i < 3:
        raise ItemError("two labels this close together would print on top of each other")
    key = 100 * abs(b - a) / a
    up = b > a
    if places is None and places_needed(key, 6) > 2:
        raise ItemError("this percent does not print in two decimals")
    if places is not None:
        key = snap(key, Q(1, 10) ** places)
    years = [y0 + k * step for k in range(len(values))]
    if graph:
        table, figure = None, line_graph(
            [(years[k], float(values[k])) for k in range(len(values))],
            xlabel="Year", ylabel=sc["ylabel"],
            labels={i: f"({years[i]}, {dec(a, sc['places'], group=False)})",
                    j: f"({years[j]}, {dec(b, sc['places'], group=False)})"})
        stem = (f"The line graph shows {sc['what']} from {years[0]} to {years[-1]}. If p% "
                f"is the percent {'increase' if up else 'decrease'} in the {sc['noun']} "
                f"from {years[i]} to {years[j]}, what is the value of p ?")
    else:
        figure = None
        table = [list(sc["head"])] + [[str(years[k]), dec(values[k], sc["places"])]
                                      for k in range(len(values))]
        stem = (f"A table of {sc['what']} for {len(values)} different {sc['period']} is "
                f"shown below. What was the percent "
                f"{'increase' if up else 'decrease'} of the {sc['noun']} from {years[i]} "
                f"to {years[j]}?")
    pool = {
        "earlier_of_later": (f"found what the {years[i]} value is as a percent of the "
                             f"{years[j]} value", 100 * a / b),
        "later_of_earlier": (f"found what the {years[j]} value is as a percent of the "
                             f"{years[i]} value", 100 * b / a),
        "over_the_later": ("divided the change by the later value instead of by the "
                           "earlier one", 100 * abs(b - a) / b),
        "halved": ("halved the percent change", key / 2),
        "doubled": ("doubled the percent change", key * 2),
        "difference": ("subtracted the two values and read the difference as the percent",
                       abs(b - a) if 0 < abs(b - a) <= 250 else None),
    }
    rationale = (f"The change is {dec(abs(b - a), sc['places'])}, and "
                 f"{dec(abs(b - a), sc['places'])}/{dec(a, sc['places'])} = "
                 f"{dec(key, places_needed(key, 4))}%.")
    P = {"kind": "pct_series_alt1", "ask": "change", "a": float(a), "b": float(b),
         "round": float(places) if places is not None else None}
    # a decrease is never more than 100%
    keep = None if up else (lambda v: v < 100)
    return _finish(name, rng, seed, stem, key, pool, rationale, P, table, fmt, places,
                   "percent" if not graph else "plain", "hard" if graph else "medium",
                   figure=figure, keep=keep)


def _finish(name, rng, seed, stem, key, pool, rationale, P, table, fmt, places, style,
            difficulty, figure=None, keep=None) -> Item:
    step = Q(1, 10) ** places if places is not None else Q(1, 100)
    picked = _three(name, rng, key, pool, step=step, keep=keep)
    fmt = fmt or ("spr" if coin(name, seed) < 0.3 else "mcq")
    if fmt == "spr":
        return spr(name, "a percent across a series", difficulty, seed, stem, key,
                   rationale, mistakes=[v for v in pool.values() if v[1] is not None],
                   params=P, table=table, figure=figure)
    return mcq(name, "a percent across a series", difficulty, seed, stem, key, picked, rng,
               rationale, style=style, places=places, params=P, table=table, figure=figure)


# ----------------------------------------------------------- CONCLUSION ALT 2

def conclusion_alt2(rng: random.Random, seed: int, *, turnout=None, split=None,
                    rate_a=None, rate_b=None, ctx=None) -> Item:
    """Percentages of a vote, and the one statement they actually support."""
    c = POLLS[ctx] if ctx is not None else rng.choice(POLLS)
    who, name = c["who"], c["name"]
    turnout = q(turnout if turnout is not None else rng.choice([5, 8, 10, 12, 15, 20, 25]))
    split = q(split if split is not None else rng.choice([20, 25, 30, 35, 40, 45]))
    rate_a = q(rate_a if rate_a is not None else rng.choice([55, 60, 65, 70, 75, 80]))
    rate_b = q(rate_b if rate_b is not None else rng.choice([20, 25, 30, 35, 40, 45]))
    overall = split * rate_a / 100 + (100 - split) * rate_b / 100
    if rate_a <= 50 or rate_b >= 50 or overall >= 50:
        raise ItemError("the numbers have to leave the trailing choice behind overall")

    subject = name[0].upper() + name[1:]
    Who = who.capitalize()
    stem = (f"{c['open']} {c['turnout'].format(t=dec(turnout, 0), s=dec(split, 0))} "
            f"{subject} received {dec(rate_a, 0)}% of the votes cast {c['use_a']} and "
            f"{dec(rate_b, 0)}% of the votes cast {c['use_b']}. Based on this information, "
            f"which of the following is an accurate conclusion?")
    # the supported comparison, said one of two ways
    keys = [f"{Who} {c['phr_a']} were more likely to prefer {name} than were {who} "
            f"{c['phr_b']}.",
            f"{subject} did better among {who} {c['phr_a']} than among {who} "
            f"{c['phr_b']}."]
    form = rng.randrange(2)
    key = keys[form]
    # no "the comparison turned round": it would sit beside the key as its
    # opposite, and a pair of opposites tells a guesser one of the two is right
    pool = {
        "all_had_voted": (f"extended a result about the {who} who voted to the {who} who "
                          "did not vote",
                          f"If all {who} had voted, {name} would have won."),
        "one_channel_for_all": (f"assumed the {dec(rate_a, 0)}% rate among one channel's "
                                "voters would hold for everybody who voted",
                                f"If all {who} who voted had voted {c['use_a']} instead of "
                                f"{c['use_b']}, {name} would have won."),
        "trait": ("invented a difference between the two groups that the survey "
                  "collected no data on",
                  f"{Who} {c['phr_a']} were likely to be {c['trait']} than {who} "
                  f"{c['phr_b']}."),
        "half_of_everybody": (f"read the two rates as shares of all the {who} rather than "
                              "of the votes cast through each channel",
                              f"More than half of all {who} preferred {name}."),
        "won_the_vote": (f"took the {dec(rate_a, 0)}% among votes cast {c['use_a']} as "
                         f"{name}'s share of all the votes cast",
                         f"{subject} received more than half of the votes cast."),
        "most_votes_one_way": (f"read the {dec(split, 0)}% of votes cast {c['use_a']} as "
                               "the larger share of the votes",
                               f"More of the votes were cast {c['use_a']} than "
                               f"{c['use_b']}."),
    }
    try:
        wrong = sentences(rng, key, pool)
    except ValueError as exc:
        raise ItemError(str(exc)) from None
    P = {"kind": "pct_conclusion_alt2", "who": who, "name": name, "phr_a": c["phr_a"],
         "phr_b": c["phr_b"], "rate_a": float(rate_a), "rate_b": float(rate_b),
         "split": float(split), "form": form}
    rationale = (f"{dec(rate_a, 0)}% of one group and {dec(rate_b, 0)}% of the other "
                 f"preferred {name}, so the preference is stronger among {who} "
                 f"{c['phr_a']}; overall {name} took {dec(overall, places_needed(overall, 2))}% "
                 f"of the votes cast, which is not a majority.")
    return text_mcq("pct.conclusion_alt2", "reading a conclusion from percentages",
                    "medium", seed, stem, key, wrong, rng, rationale, params=P)
