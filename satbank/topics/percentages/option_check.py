"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct: nothing in the engine reads a wrong option as
mathematics. `assemble_text` takes four strings, shuffles them and records which
one is the key; `audit` re-derives the key; `structure` counts surface forms and
`prose` looks for placeholders. An item with two right answers passes every one
of them.

This script closes that hole for the templates whose options are not numbers --
the two that print expressions and the one that prints sentences -- and for the
numeric templates that ask which option is *closest to* a value, where two
options can be equally close and the gate cannot see it.

Every check has the same shape: decide the property for all four options from
their printed text and the printed stem, demand exactly one hit, and demand it
is the keyed one. The readers share nothing with the renderer -- they parse the
strings a student would read -- and `generate` is the only thing imported from
the engine.

    PYTHONPATH=. python3 satbank/topics/percentages/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 2000 --template pct.conclusion
    PYTHONPATH=. python3 .../option_check.py --selftest
    PYTHONPATH=. python3 .../option_check.py --sources

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction as Q

from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"


class Unreadable(Exception):
    """The printed text is not something this reader understands.

    Raised rather than swallowed: an option shape nobody taught this reader
    about is an unchecked option, which is the thing the script exists to stop.
    """


# --------------------------------------------------- printed text -> numbers

def num(text: str) -> Q:
    """A printed number: 5, 0.89, 1.05, 145,800, −3, 12.5%, $4.50."""
    t = (text.replace(MINUS, "-").replace(",", "").replace("$", "")
         .replace("%", "").strip())
    if not t:
        raise Unreadable(f"{text!r} carries no number")
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            return Q(int(a), int(b))
        return Q(t)
    except (ValueError, ZeroDivisionError):
        raise Unreadable(f"{text!r} is not a number") from None


# the five expression shapes these templates print, and nothing else
COEF_VAR = re.compile(r"^(-?[\d.]*)([a-z])$")               # 0.89h, 89h, x
VAR_SHIFT = re.compile(r"^([a-z])\s*([+-])\s*(-?[\d.]+)$")  # h + 0.89, x - 50
POWER = re.compile(r"^\(?(-?[\d.]+)\)?\^([a-z])$")          # 5^x, (0.05)^x
VAR_OVER = re.compile(r"^([a-z])/(-?[\d.]+)$")              # x/5


def expression(text: str):
    """A printed expression in one variable as (variable, f) with f exact.

    The reader knows the shapes an SAT page prints for a percent written
    algebraically and refuses everything else, so a new shape cannot pass
    unexamined.
    """
    t = text.replace(MINUS, "-").strip()
    m = COEF_VAR.match(t)
    if m:
        c = Q(1) if m.group(1) in ("", "-") else num(m.group(1))
        if m.group(1) == "-":
            c = Q(-1)
        var = m.group(2)
        return var, lambda v, c=c: c * v
    m = VAR_SHIFT.match(t)
    if m:
        var, sign, k = m.group(1), m.group(2), num(m.group(3))
        k = k if sign == "+" else -k
        return var, lambda v, k=k: v + k
    m = POWER.match(t)
    if m:
        base, var = num(m.group(1)), m.group(2)
        return var, lambda v, base=base: base ** int(v)
    m = VAR_OVER.match(t)
    if m:
        var, d = m.group(1), num(m.group(2))
        if d == 0:
            raise Unreadable(t)
        return var, lambda v, d=d: v / d
    raise Unreadable(f"{text!r} is not an expression this reader knows")


def equation(text: str):
    """`p = <expression in x>` as (left-hand name, variable, f)."""
    if text.count("=") != 1:
        raise Unreadable(text)
    lhs, rhs = (p.strip() for p in text.split("="))
    var, f = expression(rhs)
    return lhs, var, f


def agrees(f, g, at) -> bool:
    """Two functions that agree at every test value are one function here.

    `at` carries several values on purpose: p = 5x and p = 5^x agree at one
    serving, which is exactly how a one-point check lets a second right answer
    through.
    """
    for v in at:
        try:
            if f(v) != g(v):
                return False
        except (ValueError, OverflowError, ZeroDivisionError):
            return False
    return True


# ------------------------------------------------ the expression templates

PCT_OF = re.compile(r"is ([\d.]+)% of the")
PCT_CHANGE = re.compile(r"(increasing|decreasing) the quantity ([a-z]) by ([\d.]+)%")
WHERE_VAR = re.compile(r"where ([a-z]) (?:is|>)")


def check_expression(item) -> str:
    """One percent of a quantity, written as an expression rather than worked
    out. Exactly one option must be that expression at every value."""
    m = PCT_CHANGE.search(item.stem)
    if m:
        pct = num(m.group(3))
        var = m.group(2)
        r = pct / 100
        truth = (lambda v: (1 + r) * v) if m.group(1) == "increasing" \
            else (lambda v: (1 - r) * v)
        what = "the quantity after the change"
    else:
        m = PCT_OF.search(item.stem)
        w = WHERE_VAR.search(item.stem)
        if m is None or w is None:
            raise Unreadable(item.stem)
        pct, var = num(m.group(1)), w.group(1)
        truth = lambda v, r=pct / 100: r * v                          # noqa: E731
        what = "a percent of the quantity"
    at = [Q(1), Q(2), Q(10), Q(7, 2)]
    hits = []
    for c in item.choices:
        v, f = expression(c)
        hits.append(v == var and agrees(f, truth, at))
    return _verdict(item, hits, what)


DAILY = re.compile(r"which is ([\d.]+)% of the daily allowance")
SERVINGS = re.compile(r"provided by ([a-z]) servings")


def check_per_serving(item) -> str:
    """x servings of a food each worth p% of a daily allowance. Exactly one
    model must give the right percentage for every number of servings."""
    m, s = DAILY.search(item.stem), SERVINGS.search(item.stem)
    if m is None or s is None:
        raise Unreadable(item.stem)
    per, var = num(m.group(1)), s.group(1)
    truth = lambda v, p=per: p * v                                    # noqa: E731
    at = [Q(1), Q(2), Q(3), Q(10)]
    hits = []
    for c in item.choices:
        lhs, v, f = equation(c)
        hits.append(lhs == "p" and v == var and agrees(f, truth, at))
    return _verdict(item, hits, "a model in servings")


# -------------------------------------------------- the sentence template

TURNOUT = re.compile(r"An estimated (\d+)% of the (\w+) voted, and (\d+)% of the votes "
                     r"were cast (.+?)\. (.+?) earned (\d+)% of the votes cast (.+?) and "
                     r"(\d+)% of the votes cast (.+?)\.")


def vote_facts(stem: str) -> dict:
    """The numbers a reader takes off the stem, and the two channels by name."""
    m = TURNOUT.search(stem)
    if m is None:
        raise Unreadable(stem)
    who, use_a, name, use_b = m.group(2), m.group(4), m.group(5), m.group(9)
    turnout, split = Q(int(m.group(1))), Q(int(m.group(3)))
    rate_a, rate_b = Q(int(m.group(6))), Q(int(m.group(8)))
    if m.group(7) != use_a:
        raise AssertionError(f"the stem splits the vote {use_a!r} and then reports a rate "
                             f"for {m.group(7)!r}")
    if use_a == use_b:
        raise AssertionError(f"both rates are reported for {use_a!r}")
    return {"who": who, "name": name, "turnout": turnout, "split": split,
            "use_a": use_a, "rate_a": rate_a, "use_b": use_b, "rate_b": rate_b,
            # what share of the votes actually cast this candidate took
            "overall": split * rate_a / 100 + (100 - split) * rate_b / 100}


def supported(option: str, f: dict) -> bool:
    """Is this printed sentence a conclusion the printed percentages support?

    Five sentence shapes, each decided on its own terms. A sentence that fits
    none of them is `Unreadable` rather than "not supported": an unrecognised
    conclusion is an unchecked conclusion.
    """
    s = option.rstrip(".")
    if "more likely to prefer" in s:
        # a comparison between the two channels: whichever is named first has
        # to be the one with the higher rate among its own voters
        first, second = s.split("more likely to prefer", 1)
        rest = second.split("than were", 1)
        if len(rest) != 2:
            raise Unreadable(option)
        a_first = f["use_a"] in first and f["use_b"] in rest[1]
        b_first = f["use_b"] in first and f["use_a"] in rest[1]
        if not (a_first or b_first):
            raise Unreadable(option)
        return f["rate_a"] > f["rate_b"] if a_first else f["rate_b"] > f["rate_a"]
    if "would have won" in s:
        # both "would have won" sentences are counterfactual: one extends the
        # result to the people who did not vote, the other moves one channel's
        # voters to the other channel. The stem reports rates among the votes
        # actually cast through each channel and says nothing about how anybody
        # else would have voted, so neither follows from it.
        if "had voted" not in s:
            raise Unreadable(option)
        return False
    if "preferred" in s and "More than half of all" in s:
        # the most this data can say about *all* of them: the candidate's share
        # of the votes cast, of the share of people who cast one
        return f["turnout"] * f["overall"] / 100 > 50
    if "likely to be" in s:
        # an attribute of the two groups that nobody collected: age, income,
        # anything. Supported only if the stem carries a figure for it, and it
        # never does.
        claim = s.split("likely to be", 1)[1].split(" than")[0].strip()
        return claim in f["who"] and False
    # the three shapes pct.conclusion_alt2 adds (meeting 2026-12-07, task 5)
    if " did better among " in s:
        # the comparison in other words: the channel named first must have the
        # higher rate among its own voters
        first, _, second = s.partition(" than among ")
        a_first = f["use_a"] in first and f["use_b"] in second
        b_first = f["use_b"] in first and f["use_a"] in second
        if not (a_first or b_first) or not second:
            raise Unreadable(option)
        return f["rate_a"] > f["rate_b"] if a_first else f["rate_b"] > f["rate_a"]
    if s.endswith("received more than half of the votes cast"):
        # the candidate's share of the votes actually cast, worked from both rates
        return f["overall"] > 50
    if s.startswith("More of the votes were cast "):
        first, _, second = s[len("More of the votes were cast "):].partition(" than ")
        if {first, second} != {f["use_a"], f["use_b"]}:
            raise Unreadable(option)
        return f["split"] > 50 if first == f["use_a"] else f["split"] < 50
    raise Unreadable(f"{option!r} is a conclusion this reader cannot decide")


def check_conclusion(item) -> str:
    """Percentages of a vote, and which of four sentences they support."""
    f = vote_facts(item.stem)
    if f["overall"] >= 50:
        raise AssertionError(
            f"the stem's own numbers give {f['name']} {float(f['overall'])}% of the votes "
            f"cast, so the premise that {f['name']} did not win does not hold")
    if f["turnout"] > 100 or f["split"] > 100:
        raise AssertionError("a share of more than everybody")
    hits = [supported(c, f) for c in item.choices]
    return _verdict(item, hits, "the one conclusion the percentages support")


# --------------------------------------------- the "closest to" templates
#
# These options are numbers, so no two of them can be equal -- `assemble` drops
# a duplicate value. What it cannot drop is a *tie*: when the value the stem
# describes sits exactly between two of the four printed options, both are
# "closest to" it and the item has two right answers. The exact value is
# recomputed here from the stem's own printed numbers.

TIP = re.compile(r"the tip is ([\d.]+)% of the customer's bill.*bill that is \$([\d,.]+)",
                 re.S)
PROJECT = re.compile(r"approximately ([\d,]+) .*will (increase|decrease) by ([\d.]+)%",
                     re.S)
SHARE_OF = re.compile(r"([\d.]+)% of the items in .* are \w+\. Of all the \w+ items in "
                      r".*?, ([\d.]+)% are also \w+\.(?: Of the \w+ \w+ items, "
                      r"([\d.]+)% are also \w+\.)?", re.S)
NOT_SHARE = re.compile(r"^([\d.]+)% of the items in .* are \w+\. Of those, ([\d.]+)% are "
                       r"also \w+\.(?: Of the \w+ \w+ items, ([\d.]+)% are also \w+\.)?",
                       re.S)


def closest(item, exact: Q) -> str:
    """Exactly one printed option is nearest the value the stem describes."""
    vals = [num(c) for c in item.choices]
    gaps = [abs(v - exact) for v in vals]
    best = min(gaps)
    hits = [g == best for g in gaps]
    if hits.count(True) != 1:
        tied = [item.choices[i] for i, h in enumerate(hits) if h]
        raise AssertionError(f"{len(tied)} options are equally close to {float(exact)}: "
                             f"{tied}")
    return _verdict(item, hits, "the nearest of the four")


def check_rate_closest(item) -> str | None:
    """A tip at a stated rate, asked as "closest to"."""
    m = TIP.search(item.stem)
    if m is None:
        return None                       # another frame of the same template
    return closest(item, num(m.group(1)) * num(m.group(2)) / 100)


def check_projection(item) -> str | None:
    """A population moved by a percent, asked as "closest to"."""
    m = PROJECT.search(item.stem)
    if m is None:
        return None
    n, pct = num(m.group(1)), num(m.group(3))
    sign = 1 if m.group(2) == "increase" else -1
    return closest(item, n * (1 + sign * pct / 100))


def check_compound_share(item) -> str | None:
    """A percent of a percent, asked as "closest to"."""
    if "closest to" not in item.stem:
        return None
    m = SHARE_OF.search(item.stem) or NOT_SHARE.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    share = Q(100)
    for g in m.groups():
        if g is not None:
            share = share * num(g) / 100
    if "that are not" in item.stem:
        share = 100 - share
    return closest(item, share)


# ------------------------------------------------- the templates that round
#
# "To the nearest whole percent" and "closest to" both have a right answer only
# while the exact value is nearer one printed option than any other. A value
# that lands exactly halfway between two whole percents is answered by a
# rounding convention the stem never states, and if both neighbours are printed
# the item has two defensible answers. The exact value is recomputed here from
# the table the item prints, not from its parameters.


def cell(text: str) -> Q:
    return num(text)


def table_columns(table) -> tuple[list, list, list]:
    """A printed two-way table as (row labels, column headers, counts)."""
    head = table[0]
    body = [r for r in table[1:] if r[0] != "Total"]
    cols = [c for c in head[1:] if c != "Total"]
    counts = [[cell(r[k + 1]) for k in range(len(cols))] for r in body]
    return [r[0] for r in body], cols, counts


def column_named(cols: list, phrase: str) -> int:
    """The one column whose heading the stem's phrase names."""
    hits = [k for k, c in enumerate(cols) if c.lower() in phrase.lower()]
    if len(hits) != 1:
        raise Unreadable(f"{phrase!r} names {len(hits)} of {cols}")
    return hits[0]


def age_range(label: str) -> tuple[float, float]:
    """`18-35 years old`, `Greater than 65 years old`, `51 years or greater`."""
    ns = [int(n) for n in re.findall(r"\d+", label)]
    if not ns:
        raise Unreadable(label)
    if "greater" in label.lower() or "or more" in label.lower():
        return float(ns[0]), float("inf")
    return float(ns[0]), float(ns[-1])


ROW_SHARE = re.compile(r"to the nearest whole percent, what percent of (.+?) "
                       r"(?:received|responded with|reported) (.+?)\?")
GROUP_DIFF = re.compile(r"difference between the percentage of (.+?) who responded with "
                        r"(.+?) and the percentage of (.+?) who responded", re.S)


def check_table_share(item) -> str | None:
    """A percent read off a printed table, rounded to a whole percent."""
    if item.table is None:
        return None
    m = GROUP_DIFF.search(item.stem)
    if m:
        rows, cols, counts = table_columns(item.table)
        k = column_named(cols, m.group(2))
        wanted = []
        for phrase in (m.group(1), m.group(3)):
            lo, hi = age_range(phrase)
            members = [i for i, r in enumerate(rows)
                       if lo <= age_range(r)[0] and age_range(r)[1] <= hi]
            if not members:
                raise Unreadable(f"no row of {rows} lies inside {phrase!r}")
            wanted.append(members)
        pcts = [100 * sum(counts[i][k] for i in g) / sum(sum(counts[i]) for i in g)
                for g in wanted]
        return _round_and_closest(item, abs(pcts[0] - pcts[1]))
    m = ROW_SHARE.search(item.stem)
    if m:
        rows, cols, counts = table_columns(item.table)
        i = [n for n, r in enumerate(rows) if r in m.group(1)]
        if len(i) != 1:
            raise Unreadable(f"{m.group(1)!r} names {len(i)} of {rows}")
        k = column_named(cols, m.group(2))
        return _round_and_closest(item, 100 * counts[i[0]][k] / sum(counts[i[0]]))
    return None


SHIPMENT = re.compile(r"contains ([\d,]+) \w+, of which ([\d,]+) are")


def check_find_percent(item) -> str | None:
    """A part of a shipment as a percent, rounded to a whole percent."""
    m = SHIPMENT.search(item.stem)
    if m is None or "nearest whole percent" not in item.stem:
        return None
    return _round_and_closest(item, 100 * num(m.group(2)) / num(m.group(1)))


def _round_and_closest(item, exact: Q) -> str:
    """The exact value must not sit halfway between two whole percents, and
    exactly one printed option must be the nearest."""
    if (exact * 2).denominator == 1 and exact.denominator == 2:
        raise AssertionError(f"the exact value is {float(exact)}, halfway between two "
                             f"whole percents: which one is 'nearest' is a convention "
                             f"the stem does not state")
    return closest(item, exact)


# ------------------------------------------- the wave m1 siblings and easy tier
#
# These print numbers, so `assemble` already keeps two options from being
# equal. What is checked here is the other half: the key, worked out again from
# nothing but the printed stem and table, is exactly one of the four printed
# options and is the keyed one. Each reader knows only the sentence shapes its
# template prints, and raises `Unreadable` on any other.

PCT_IN = re.compile(r"(\d[\d,]*(?:\.\d+)?)%")
COUNT_IN = re.compile(r"(?<![\w.])\$?(\d[\d,]*(?:\.\d+)?)(?![\d%])")


def percents(text: str) -> list:
    return [num(m) for m in PCT_IN.findall(text)]


def counts(text: str) -> list:
    """Every printed number that is not a percent: counts, dollars, periods."""
    return [num(m) for m in COUNT_IN.findall(text)]


def question(stem: str) -> str:
    return re.split(r"(?<=[.?])\s+", stem.strip())[-1]


def one_value(item, exact: Q, what: str) -> str:
    """Exactly one printed option is the exact value, and it is the keyed one."""
    return _verdict(item, [num(c) == exact for c in item.choices], what)


def _only(values: list, what: str, stem: str):
    if len(values) != 1:
        raise Unreadable(f"expected one {what}, found {len(values)}: {stem!r}")
    return values[0]


def check_percent_table_alt(item) -> str:
    """A table of percents and a stated total: the count for the rows named."""
    if item.table is None:
        raise Unreadable("no table")
    rows = [(r[0], num(r[1])) for r in item.table[1:]]
    if sum(v for _, v in rows) != 100:
        raise AssertionError(f"the printed percentages total {sum(v for _, v in rows)}")
    total = _only(counts(item.stem), "total", item.stem)
    ask = question(item.stem)
    named = [v for label, v in rows
             if re.search(r"\b" + re.escape(label.lower()), ask.lower())]
    if not 1 <= len(named) <= 2:
        raise Unreadable(f"the question names {len(named)} rows: {ask!r}")
    share = sum(named)
    if " not " in ask or " neither " in ask:
        share = 100 - share
    return one_value(item, total * share / 100, "the count for the rows named")


# a phrase only that situation prints, and how its unknown comes from the
# percent p and the printed number n
REVERSE_READS = [
    ("marching band make up", "part"), ("tickets have been sold for a concert", "part"),
    ("grams of sand", "part"), ("of its fundraising goal", "part"),
    ("of the length of the trail", "part"), ("of the reservoir's capacity", "part"),
    ("raised the price of a helmet", "grown"), ("population of a town increased", "grown"),
    ("more cans of food than", "grown"), ("height of a tomato plant increased", "grown"),
    ("Attendance at a science museum rose", "grown"),
    ("water in a tank was drained", "left"), ("tickets for a play were sold", "left"),
    ("pumpkins in a field", "left"), ("library gave away", "left"),
]


def check_reverse_alt(item) -> str:
    """The whole from a part, from an increase, or from what remains."""
    how = [h for phrase, h in REVERSE_READS if phrase in item.stem]
    how = _only(how, "situation", item.stem)
    p = _only(percents(item.stem), "percent", item.stem)
    n = _only(counts(item.stem), "count", item.stem)
    if how == "part":
        exact = n * 100 / p
    elif how == "grown":
        exact = n / (1 + p / 100)
    else:
        start = n / (1 - p / 100)
        exact = start if "before" in question(item.stem) else start - n
    return one_value(item, exact, "the whole the stem describes")


def check_repeated_alt(item) -> str:
    """One period's percent of a count, repeated for k more periods."""
    p = _only(percents(item.stem), "percent", item.stem)
    ns = counts(item.stem)
    if len(ns) != 3 or ns[2] != ns[1] + 1:
        raise Unreadable(f"expected a count, k and k + 1, found {ns}: {item.stem!r}")
    units, k = ns[0], ns[1]
    return one_value(item, units * p / 100 * (k + 1), "the total over every period")


# a phrase only that situation prints, then the second and third groups by name
REMAINDER_READS = [
    ("community garden", "flowers", "herbs"), ("hiking club", "equipment", "trail maps"),
    ("geology class", "sedimentary", "metamorphic"),
    ("art gallery", "watercolors", "sculptures"), ("morning train", "students", "tourists"),
    ("volunteer at a hospital", "gift shop", "children's ward"),
    ("youth sports program", "basketball", "swimming"),
]


def check_remainder_alt(item) -> str:
    """Three groups as percents, the rest as a count: a group, a gap or the total."""
    reads = [r for r in REMAINDER_READS if r[0] in item.stem]
    _, second, third = _only(reads, "situation", item.stem)
    ps = percents(item.stem)
    if len(ps) != 3:
        raise Unreadable(f"expected three percents, found {ps}")
    left = _only(counts(item.stem), "count", item.stem)
    body = item.stem[:item.stem.rindex(question(item.stem))]
    if not body.index(second) < body.index(third):
        raise AssertionError("the groups are not listed in the order of their percents")
    total = left * 100 / (100 - sum(ps))
    ask = question(item.stem)
    if " more " in ask:
        if not (second in ask and third in ask and ask.index(second) < ask.index(third)):
            raise Unreadable(ask)
        exact = total * (ps[1] - ps[2]) / 100
    elif second in ask:
        exact = total * ps[1] / 100
    elif third in ask:
        raise Unreadable(ask)
    else:
        exact = total
    return one_value(item, exact, "the group the question names")


RATES_CAST = re.compile(r"(\d+)% of the votes cast (.+?) and (\d+)% of the votes cast "
                        r"(.+?)\.")


def check_conclusion_alt(item) -> str:
    """The original's four conclusions, read off a stem that opens in its own words."""
    ps = percents(item.stem)
    m = RATES_CAST.search(item.stem)
    if m is None or len(ps) != 5 or ps[0] != 50 or "more than 50%" not in item.stem:
        raise Unreadable(item.stem)
    turnout, split, rate_a, rate_b = ps[1:]
    if (num(m.group(1)), num(m.group(3))) != (rate_a, rate_b):
        raise Unreadable("the rates sentence is not the last pair of percents")
    use_a, use_b = m.group(2), m.group(4)
    if use_a in use_b or use_b in use_a:
        raise AssertionError(f"the channels {use_a!r} and {use_b!r} cannot be told apart")
    f = {"who": "", "turnout": turnout, "split": split, "use_a": use_a, "rate_a": rate_a,
         "use_b": use_b, "rate_b": rate_b,
         "overall": split * rate_a / 100 + (100 - split) * rate_b / 100}
    if f["overall"] >= 50:
        raise AssertionError(f"the stem's own numbers give {float(f['overall'])}% of the "
                             "votes cast, so the trailing choice did not trail")
    if turnout > 100 or split > 100:
        raise AssertionError("a share of more than everybody")
    return _verdict(item, [supported(c, f) for c in item.choices],
                    "the one conclusion the percentages support")


def check_find_percent_easy(item) -> str:
    """A part of a whole as a percent, where the stem prints just the two."""
    ns = counts(item.stem)
    if len(ns) != 2 or percents(item.stem) or " not " in question(item.stem):
        raise Unreadable(item.stem)
    part, whole = min(ns), max(ns)
    return one_value(item, 100 * part / whole, "the part as a percent of the whole")


def check_of_easy(item) -> str:
    """A percent of a whole, where the stem prints just the two."""
    p = _only(percents(item.stem), "percent", item.stem)
    n = _only(counts(item.stem), "whole", item.stem)
    return one_value(item, n * p / 100, "the percent of the whole")


RESULT_OF = re.compile(r"increasing the quantity ([a-z]) by ([\d,]+)% is ([\d,]+)\. "
                       r"What is the value of \1 \?$")


def check_result_of_increase(item) -> str:
    """x increased by p% is a stated result: x is the result over 1 + p/100."""
    m = RESULT_OF.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    pct, result = num(m.group(2)), num(m.group(3))
    return one_value(item, result / (1 + pct / 100), "the quantity before the increase")


def check_growth_factor(item) -> str:
    """One or two increases, asked as the number the start is multiplied by."""
    if any(w in item.stem for w in ("decreas", "less", "fell", "drop")):
        raise Unreadable(f"a stem that may hold a decrease: {item.stem!r}")
    ps = percents(item.stem)
    if not 1 <= len(ps) <= 2 or " times " not in item.stem:
        raise Unreadable(item.stem)
    factor = Q(1)
    for one in ps:
        factor *= 1 + one / 100
    return one_value(item, factor, "the product of the growth factors")


COST_FROM = re.compile(r"is \$([\d,.]+)\. The sale price of the .+? is ([\d.]+)% less than "
                       r"the regular price, and the sale price is ([\d.]+)% greater than the "
                       r"store's cost")


def check_cost_from_sale(item) -> str:
    """Regular price, a markdown to the sale price, and the sale price over cost."""
    m = COST_FROM.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    regular, off, markup = num(m.group(1)), num(m.group(2)), num(m.group(3))
    return one_value(item, regular * (1 - off / 100) / (1 + markup / 100),
                     "the store's cost")


# a phrase only that situation prints, and whether its percent moves the amount up
MOVE_READS = [("the fee will increase", True), ("reduced the price of a cookbook", False),
              ("residents has grown", True), ("backpack weighed", False),
              ("is {}% greater", True), ("cut its water use", False),
              ("added a tip", True), ("higher than in June", True)]


def check_increase_decrease_easy(item) -> str:
    """One amount moved by one percent of itself."""
    p = _only(percents(item.stem), "percent", item.stem)
    n = _only(counts(item.stem), "amount", item.stem)
    ups = [up for phrase, up in MOVE_READS if phrase.format(_p_text(p)) in item.stem]
    up = _only(ups, "situation", item.stem)
    return one_value(item, n * (1 + p / 100 if up else 1 - p / 100),
                     "the amount after the change")


def _p_text(p: Q) -> str:
    return str(p.numerator) if p.denominator == 1 else str(float(p))


CHECKS = {
    "pct.conclusion": check_conclusion,
    "pct.table_share": check_table_share,
    "pct.find_percent": check_find_percent,
    "pct.expression": check_expression,
    "pct.per_serving_model": check_per_serving,
    "pct.of": check_rate_closest,
    "pct.increase_decrease": check_projection,
    "pct.compound_share": check_compound_share,
    "pct.percent_table_alt1": check_percent_table_alt,
    "pct.reverse_alt1": check_reverse_alt,
    "pct.repeated_rate_alt1": check_repeated_alt,
    "pct.remainder_total_alt1": check_remainder_alt,
    "pct.conclusion_alt1": check_conclusion_alt,
    "pct.find_percent_easy1": check_find_percent_easy,
    "pct.of_easy1": check_of_easy,
    "pct.result_of_increase": check_result_of_increase,
    "pct.growth_factor": check_growth_factor,
    "pct.cost_from_sale": check_cost_from_sale,
    "pct.increase_decrease_easy1": check_increase_decrease_easy,
    # meeting 2026-12-07 task 5: the corrected siblings print the parent's stems
    "pct.find_percent_alt1": check_find_percent,
    "pct.find_percent_easy1_alt1": check_find_percent_easy,
    "pct.of_easy1_alt1": check_of_easy,
    "pct.result_of_increase_alt1": check_result_of_increase,
    "pct.compound_share_alt1": check_compound_share,
    "pct.percent_table_alt3": check_percent_table_alt,
    "pct.repeated_rate_alt2": check_repeated_alt,
    "pct.repeated_rate_alt3": check_repeated_alt,
    "pct.conclusion_alt2": check_conclusion_alt,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "pct.of_alt1": check_rate_closest,
    "pct.increase_decrease_alt1": check_projection,
    "pct.table_share_alt1": check_table_share,
    "pct.remainder_total_alt3": check_remainder_alt,
}

# meeting 2026-12-07 task 3 group T8: the scenario sibling prints a case's start and percent, then its own
# question. A case's sentences are free text ("private lessons", "the fall drive"), so this reader looks for a
# word of decrease only in the clause that states the percent, and takes the one percent of the one-step
# question or the two of the two-step one.
_DECREASE = re.compile(r"\b(decreas\w*|less|lower\w*|fell|drop\w*|reduc\w*|cut|off)\b", re.I)
_GF_ONE = re.compile(r"If .+ is k times .+, what is the value of k \?$")
_GF_TWO = re.compile(r"Later, that amount was raised again, by another [\d.]+%\. After both increases, the "
                     r"amount is m times .+\. What is the value of m \?$")


def check_growth_factor_alt1(item) -> str:
    """The case's increase (and a second one), asked as the number the start is multiplied by."""
    ps = percents(item.stem)
    if _GF_TWO.search(item.stem):
        if len(ps) != 2:
            raise Unreadable(f"expected two percents, read {ps}")
    elif _GF_ONE.search(item.stem):
        if len(ps) != 1:
            raise Unreadable(f"expected one percent, read {ps}")
    else:
        raise Unreadable(item.stem)
    # the clause that states the case's percent is the one that says which way it moves
    said = next(t for t in re.split(r"(?<=[.?,;])\s+", item.stem) if PCT_IN.search(t))
    hit = _DECREASE.search(said)
    if hit:
        raise Unreadable(f"{hit.group(0)!r} may make the change a decrease: {item.stem!r}")
    factor = Q(1)
    for one in ps:
        factor *= 1 + one / 100
    return one_value(item, factor, "the product of the growth factors")


CHECKS["pct.growth_factor_alt1"] = check_growth_factor_alt1


# task 3 wave 3, group W3d (families/scenario_w3.py). Both read the printed stem only. The reverse reader also
# takes the grid-in draws (SPR_READ): the keyed entry must be the start the page's own numbers give.
SPR_READ = {"pct.reverse_alt2"}
_REV_W3 = re.compile(r" is (\$?\d[\d,]*(?:\.\d+)?)(?: [a-z-]+)*, which is (\d+(?:\.\d+)?)% (of|more than|less than) "
                     r"(.+?)\. What is (.+?)\?$")


def check_reverse_alt2(item) -> str:
    """The start from the amount after: "N, which is P% of / more than / less than <start>. What is <start>?"."""
    m = _REV_W3.search(item.stem)
    if m is None or len(_REV_W3.findall(item.stem)) != 1:
        raise Unreadable(item.stem)
    n, p, how, start, asked = num(m.group(1)), num(m.group(2)), m.group(3), m.group(4), m.group(5)
    if not asked.startswith(start.rstrip(",")):
        raise AssertionError(f"the question asks for {asked!r}, not the start {start!r}")
    exact = {"of": n * 100 / p, "more than": n / (1 + p / 100), "less than": n / (1 - p / 100)}[how]
    if item.fmt == "spr":
        if num(item.answer) != exact:
            raise AssertionError(f"keyed {item.answer}, but the page gives {exact}")
        return "the start the page gives, entered"
    return one_value(item, exact, "the start the page gives")


_CON_W3 = re.compile(r"Of the (.+?) selected, (\d+)% answered the survey, and (\d+)% of those who answered did so "
                     r"(.+?)\. Of the \1 who answered \4, (\d+)% (said .+?), and of the \1 who answered (.+?), "
                     r"(\d+)% \6\. Based on this information")


def check_conclusion_alt3(item) -> str:
    """A survey answered two ways: only "group A was more likely to say it" follows from the two rates."""
    m = _CON_W3.search(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    many, s, ca, ra, cb, rb = m.group(1), num(m.group(3)), m.group(4), num(m.group(5)), m.group(7), num(m.group(8))
    rate = {ca: ra, cb: rb}
    overall = (s * ra + (100 - s) * rb) / 100
    hits = []
    for opt in item.choices:
        more = re.fullmatch(r"(.+) who answered (.+?) were more likely than (.+) who answered (.+?) to (.+)\.", opt)
        if more and more.group(2) in rate and more.group(4) in rate:
            hits.append(rate[more.group(2)] > rate[more.group(4)])
        elif opt.startswith("If all of the "):
            hits.append(False)               # nothing is known of those who did not answer, or of another way
        elif " were likely to be younger than " in opt:
            hits.append(False)               # no ages were collected
        elif opt.startswith(f"More than half of all the {many} "):
            hits.append(False)               # only those who answered were counted, and under half of them
        elif opt.startswith(f"More than half of the {many} who answered "):
            hits.append(overall > 50)
        elif opt.startswith(f"More of the {many} who answered did so "):
            way = opt[len(f"More of the {many} who answered did so "):].split(" than ")[0]
            hits.append((s if way == ca else 100 - s) > 50)
        else:
            raise Unreadable(f"no reading for {opt!r}")
    return _verdict(item, hits, "the one comparison the two rates support")


CHECKS["pct.reverse_alt2"] = check_reverse_alt2
CHECKS["pct.conclusion_alt3"] = check_conclusion_alt3


def keyed(item) -> int:
    return "ABCD".index(item.answer)


def _verdict(item, hits, what: str) -> str:
    """Both halves of the assertion: one hit, and the keyed one."""
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} of the four options are right: "
                             + ", ".join(f"{c!r}" for c, h in zip(item.choices, hits) if h))
    if not hits[keyed(item)]:
        raise AssertionError(f"the right option is "
                             f"{item.choices[hits.index(True)]!r}, but the key is "
                             f"{item.choices[keyed(item)]!r}")
    return what


# ------------------------------------------------- proving the check bites

def selftest() -> int:
    """Eight faults, injected on purpose. A check nobody has seen fail is worth
    nothing, so each has to be reported, by the right half of the assertion."""
    cases = []

    # 1. a second correct expression: the key again, printed with a trailing
    #    zero, so the strings differ and the functions do not
    item = _draw("pct.expression", lambda it: "." in it.choices[keyed(it)])
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = item.choices[keyed(item)].replace(
        "x", "0x").replace("h", "0h").replace("n", "0n").replace("w", "0w")
    cases.append(("the key again, with a trailing zero", item, CHECKS["pct.expression"]))

    # 2. the right answer attached to the wrong letter
    item = _draw("pct.per_serving_model", lambda it: True)
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("the key moved a letter", item, CHECKS["pct.per_serving_model"]))

    # 3. a second supported conclusion: the key's comparison said again in
    #    other words, which is the shape a real duplicate would take
    item = _draw("pct.conclusion", lambda it: True)
    key = item.choices[keyed(item)]
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 2) % 4] = ("It is fair to say that " + key[0].lower()
                                           + key[1:])
    cases.append(("the key said twice", item, CHECKS["pct.conclusion"]))

    # 4. a tie: an option moved to sit exactly as far from the exact value as
    #    the key does, on the other side
    def rounded(it):                       # one whose key is not the exact value
        m = PROJECT.search(it.stem)
        return m is not None and num(it.choices[keyed(it)]) != (
            num(m.group(1)) * (1 + num(m.group(3)) / 100))

    item = _draw("pct.increase_decrease", rounded)
    m = PROJECT.search(item.stem)
    exact = num(m.group(1)) * (1 + num(m.group(3)) / 100)
    key = num(item.choices[keyed(item)])
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = f"{float(2 * exact - key):,.0f}"
    cases.append(("an option tied with the key", item, CHECKS["pct.increase_decrease"]))

    # 5. a wave m1 numeric reader: the right count attached to the wrong letter
    item = _draw("pct.remainder_total_alt1", lambda it: True)
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("a sibling's key moved a letter", item, CHECKS["pct.remainder_total_alt1"]))

    # 6. a wave m1 sentence reader: the key's comparison said twice
    item = _draw("pct.conclusion_alt1", lambda it: True)
    key = item.choices[keyed(item)]
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 2) % 4] = "It is fair to say that " + key[0].lower() + key[1:]
    cases.append(("a sibling's key said twice", item, CHECKS["pct.conclusion_alt1"]))

    # 7. a wave m1 table reader: the stated total changed, so the key no longer
    #    follows from the page
    item = _draw("pct.percent_table_alt1", lambda it: True)
    total = COUNT_IN.search(item.stem)
    item.stem = (item.stem[:total.start(1)] + f"{int(num(total.group(1))) * 2:,}"
                 + item.stem[total.end(1):])
    cases.append(("the stated total doubled", item, CHECKS["pct.percent_table_alt1"]))

    # 8. a task-5 sibling's second wording of the comparison, said twice
    item = _draw("pct.conclusion_alt2", lambda it: "did better" in it.choices[keyed(it)])
    key = item.choices[keyed(item)]
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = "It is fair to say that " + key[0].lower() + key[1:]
    cases.append(("the other wording said twice", item, CHECKS["pct.conclusion_alt2"]))

    # 9. (task 3 group T8) a scenario two-step draw keyed with the first increase only
    item = _draw("pct.growth_factor_alt1", lambda it: "raised again" in it.stem
                 and any("first increase only" in r for r in it.reasons))
    item.answer = "ABCD"[[i for i, r in enumerate(item.reasons) if "first increase only" in r][0]]
    cases.append(("a scenario two-step factor keyed with the first increase only", item,
                  CHECKS["pct.growth_factor_alt1"]))

    # 10, 11. (task 3 wave 3, W3d) a scenario reverse draw keyed with the start increased again, and a survey
    #    conclusion whose key is said twice
    item = _draw("pct.reverse_alt2", lambda it: any("again" in r for r in it.reasons))
    item.answer = "ABCD"[[i for i, r in enumerate(item.reasons) if "again" in r][0]]
    cases.append(("a scenario reverse draw keyed with the percent applied again", item,
                  CHECKS["pct.reverse_alt2"]))
    item = _draw("pct.conclusion_alt3", lambda it: True)
    key = item.choices[keyed(item)]
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = "It is fair to say that " + key[0].lower() + key[1:]
    cases.append(("a survey conclusion's key said twice", item, CHECKS["pct.conclusion_alt3"]))

    bad = 0
    for what, item, checker in cases:
        try:
            checker(item)
            print(f" FAIL  {what}: not caught")
            bad = 1
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {what}: {exc}")
    return bad


def _draw(name: str, want):
    for seed in range(400):
        try:
            item = generate(name, seed)
        except ItemError:
            continue
        if item.fmt == "mcq" and want(item):
            return item
    raise RuntimeError(f"no {name} draw to injure")


def check_sources() -> int:
    """The same assertions over the official option sets, as transcribed."""
    import random

    from satbank.topic import load_topics

    bad = checked = 0
    for src in load_topics()["percentages"].sources:
        item = src.build(random.Random(0))
        if item.fmt != "mcq" or item.template not in CHECKS:
            continue
        try:
            if CHECKS[item.template](item) is not None:
                checked += 1
        except (AssertionError, Unreadable) as exc:
            bad += 1
            print(f" FAIL  {src.id} ({item.template}): {exc}")
            print(item.pretty())
    print(f"\n{checked} official option sets read back"
          + ("" if not bad else f", {bad} with two right answers"))
    return 1 if bad else 0


# ------------------------------------------------------------------ driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=600,
                    help="seeds to try per template (default 600)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--selftest", action="store_true",
                    help="inject eight faults and show each one caught")
    ap.add_argument("--sources", action="store_true",
                    help="check the official option sets instead of draws")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.sources:
        return check_sources()

    worst = 0
    for name in args.template or list(CHECKS):
        checker = CHECKS[name]
        made = skipped = bad = 0
        what = ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if item.fmt != "mcq" and name not in SPR_READ:
                continue
            try:
                got = checker(item)
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
                continue
            if got is None:
                skipped += 1
            else:
                made += 1
                what = got
        mark = "  ok  " if not bad else " FAIL "
        tail = f", {skipped:,} not asked this way" if skipped else ""
        print(f"{mark} {name:<24} {made:>5,} items, {bad} defects{tail}   ({what})")
        worst |= 1 if bad else 0
    return worst


if __name__ == "__main__":
    sys.exit(main())
