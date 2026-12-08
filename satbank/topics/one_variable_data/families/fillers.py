"""Corrected siblings that never print an unnamed filler (meeting 2026-12-07, task 5).

Each parent took the first three usable mistakes of its named pool, and when
fewer than three were usable (a range too far from the key, a mean that is not
positive) `assemble` patched the gap with `near-miss arithmetic slip`, which a
student reads as "a nearby value, not tied to a specific mistake". Each sibling
serves in place of its parent (`satbank/serving.py`, REPLACED); the parent
still generates by (template, seed) for saved questions.

A sibling calls its parent for the draw, so the data, stem, table, figure,
rationale, tier and format are the parent's byte for byte. Only the three
wrong answers of a multiple-choice draw are chosen again: from the parent's
whole named pool (not just its first three), with the key's place among the
four drawn first so that each letter is the key 15% to 35% of the time
(`_both_sides`), and a draw that cannot name three is thrown back.

    list_stat_alt1           mean, median, mode or range of a list or dot plot
    table_stat_alt1          the same read out of a table, and the two-row sum
                             of a survey table
    freq_two_groups_alt2     how much greater one median is than the other,
                             from two frequency columns; the pool gains the
                             difference of the modes, of the least values and
                             of the medians of the frequency columns, the sum
                             of the medians, and, for an even count, a median
                             taken as one of the two middle values
    freq_two_groups_alt3     the same for `freq_two_groups_alt1`'s situations

The statement frame of the two-groups templates (which mean is greater) has
text options and never reached a filler; it is passed through unchanged.
"""

from __future__ import annotations

import itertools
import random
import re
from fractions import Fraction as F

from ....exact import E
from ....item import Item, ItemError, Mis, hands_the_key_over
from ..common import assemble_num, clean, mean, median, mode, num_str, q
from .alts import TWO_ASKS, TWO_FRAMES
from .basic import _shape_mistakes, centre_candidates, list_stat, table_stat
from .freq import freq_two_groups

__all__ = ["list_stat_alt1", "table_stat_alt1", "freq_two_groups_alt2",
           "freq_two_groups_alt3"]

FILLER = "near-miss arithmetic slip"


# ------------------------------------------------------------------ choosing three

_TIES = (F(2), F(3), F(4), F(10), F(1, 2), F(1, 3), F(1, 4), F(1, 10), F(-1))


def _tied(a: F, b: F) -> bool:
    if a == 0 or b == 0:
        return False
    return b / a in _TIES or a * b == 1


def _singles_out(key: F, vals) -> bool:
    """The key is the hub, the midpoint or the difference of two options, the
    middle of an evenly spaced four, or far from the other three: findable
    without the statistics."""
    nums = [key] + list(vals)
    edges = [sum(_tied(nums[a], nums[b]) for b in range(4) if b != a) for a in range(4)]
    if edges[0] >= 2 and edges[0] == max(edges):
        return True
    if any(2 * key == b + c for b, c in itertools.combinations(vals, 2)):
        return True
    # the key is the difference of two options (a range beside the greatest and
    # the least value, a median gap beside both medians): subtracting gives it
    if any(abs(b - c) == key for b, c in itertools.combinations(vals, 2)):
        return True
    s = sorted(nums)
    d = [s[i + 1] - s[i] for i in range(3)]
    if d[0] > 0 and d[0] == d[1] == d[2] and key in (s[1], s[2]):
        return True
    spread = max(vals) - min(vals)
    return spread > 0 and min(abs(key - v) for v in vals) >= 3 * spread


def _both_sides(key, mistakes, rng, weights, shown, lone=0.0) -> list[Mis]:
    """Three named mistakes with the key's place (how many sit below it) drawn
    first among the places the pool can fill fairly. `lone` is the share of
    draws thrown back when only one place is fair (a small key with nothing
    named below it), so that place is not the key's letter too often."""
    k = q(key)
    below, above, seen = [], [], {k}
    for m in mistakes:
        if m is None or m.value is None:
            continue
        v = q(m.value)
        if v <= 0 or v in seen or shown(v) == shown(k):
            continue
        seen.add(v)
        (below if v < k else above).append(m)
    rng.shuffle(below)
    rng.shuffle(above)
    fair: dict[int, list] = {}
    for n in range(4):
        if weights[n] <= 0 or n > len(below) or 3 - n > len(above):
            continue
        for lo in itertools.combinations(below, n):
            for hi in itertools.combinations(above, 3 - n):
                trio = list(lo) + list(hi)
                vals = [q(m.value) for m in trio]
                if len({shown(v) for v in vals}) < 3 or _singles_out(k, vals):
                    continue
                if hands_the_key_over([shown(k)] + [shown(v) for v in vals], "A"):
                    continue
                fair.setdefault(n, trio)
                break
            if n in fair:
                break
    if not fair:
        raise ItemError("no three named mistakes make a fair set of options")
    places = sorted(fair)
    if len(places) == 1 and rng.random() < lone:
        raise ItemError("every fair set of options puts the key in one place")
    n = rng.choices(places, [weights[p] for p in places])[0]
    return fair[n]


def _prints(m: Mis) -> bool:
    """A wrong value this test would print: a whole number, a short decimal or a
    small unit fraction, never 358/11 (the rule `clean` applies to a key)."""
    try:
        clean(m.value)
    except ItemError:
        return False
    return True


def _reissue(item: Item, kind: str, mistakes, rng, weights, prefix="", suffix="",
             places=None, lone=0.0) -> Item:
    """The parent's item with its kind renamed and three named options."""
    item.params = dict(item.params, kind=kind)
    if item.fmt != "mcq":
        return item

    def shown(v):
        return prefix + num_str(q(v), places) + suffix
    trio = _both_sides(item.key, [m for m in mistakes if _prints(m)], rng, weights,
                       shown, lone)
    choices, latex, reasons, letter = assemble_num(item.key, trio, rng, prefix=prefix,
                                                   suffix=suffix, places=places)
    keyed = "ABCD".index(letter)
    if any(i != keyed and (not r or r == FILLER) for i, r in enumerate(reasons)):
        raise ItemError("a distractor no misconception explains")
    item.choices, item.latex_choices, item.reasons, item.answer = (choices, latex,
                                                                   reasons, letter)
    return item


# ------------------------------------------------------------------ a list

LIST_WEIGHTS = (1, 1, 1, 1)


def list_stat_alt1(rng: random.Random, seed: int) -> Item:
    """`ovd.list_stat`, its wrong answers chosen from its whole named pool."""
    item = list_stat(rng, seed)
    for was, now in _LIST_WORDING:              # "books read recorded for" (blind solve)
        item.stem = item.stem.replace(was, now)
    p = item.params
    vals = [q(F(v).limit_denominator(1000)) for v in p["values"]]
    mistakes = _shape_mistakes(centre_candidates(vals, p["stat"]), item.key, p["stat"])
    return _reissue(item, "ovd_list_stat_alt1", mistakes, rng, LIST_WEIGHTS,
                    places=p["places"])


_LIST_WORDING = (("books read recorded for each of", "books read by each of"),
                 ("seeds that sprouted recorded for each of",
                  "seeds that sprouted in each of"))


# ------------------------------------------------------------------ a table

TABLE_WEIGHTS = (1, 1, 1, 1)


def _num(cell: str) -> F:
    return F(cell.replace(",", "").replace("$", ""))


# The parent draws every table from 5 to about 240, whatever it counts, so the low
# temperatures of a city run to 202 °F, a town gets 215 inches of rain in a
# month, and athletes do fewer push-ups after training than before (review,
# 2026-12-07). Those three situations are drawn again in a believable range:
# (least first value, its top, widest spread, the other row's offset range).
_REDRAW = {
    "Low temperature": (20, 60, 18, (6, 22)),
    "After training": (15, 50, 25, (-14, -3)),
    "Rainfall (inches)": (1, 4, 8, None),
}


def _believable(item: Item, rng: random.Random) -> Item:
    """The parent's item, its values drawn again where the situation needs it."""
    t, stat = item.table, item.params["stat"]
    layout = item.template.rsplit(".", 1)[1]
    quantity = None
    if layout == "two_row":
        heading, other_label, labels = t[2][0], t[1][0], t[0][1:]
    elif layout == "rows":
        heading, other_label, labels = t[0][1], None, [row[0] for row in t[1:]]
        quantity = t[0][0]
    else:
        heading, other_label, labels = None, None, list(t[0])
    if heading not in _REDRAW and not (layout == "columns" and "rainfall" in item.stem):
        return item
    lo0, lo1, width, shift = _REDRAW[heading or "Rainfall (inches)"]
    lo = rng.randint(lo0, lo1)
    top = lo + rng.randint(max(3, width // 3), width)
    values = [rng.randint(lo, top) for _ in labels]
    other = None
    if shift is not None:
        other = [v + rng.randint(*shift) for v in values]
    intro, ask = item.stem.split("\n", 1)
    return table_stat(rng, item.seed, values=values, stat=stat, layout=layout,
                      labels=labels, heading=heading, quantity=quantity, intro=intro,
                      other=other,
                      other_label=other_label, ask_phrase=ask, fmt=item.fmt)


def table_stat_alt1(rng: random.Random, seed: int) -> Item:
    """`ovd.table_stat`, its wrong answers chosen from its whole named pool."""
    item = table_stat(rng, seed)
    if item.params["stat"] != "pair_sum":
        item = _believable(item, rng)
    p = item.params
    vals = [F(v).limit_denominator(1000) for v in p["values"]]
    stat = p["stat"]
    if stat == "pair_sum":
        i, j = p["pair"]
        labels = [row[0] for row in item.table[1:-1]]
        total = sum(vals, F(0))
        big, small = (i, j) if vals[i] >= vals[j] else (j, i)
        mistakes = [
            Mis(f"read only the row for {labels[big]}", E(vals[big])),
            Mis("subtracted the two frequencies instead of adding them",
                E(abs(vals[i] - vals[j]))),
            Mis("counted everyone who answered something else",
                E(total - vals[i] - vals[j])),
            Mis(f"read only the row for {labels[small]}", E(vals[small])),
            Mis("added every row of the table, not just the two asked about", E(total)),
        ]
    else:
        if p["reference"] is not None or p["rounding"] is not None:
            raise ItemError("the sibling serves the parent's free draws")
        cands = centre_candidates(vals, stat)
        t = item.table
        if len(t) == 3 and t[0][0] == "":                  # the two-row layout
            other = [_num(c) for c in t[1][1:]]
            both = vals + other
            fn = {"mean": mean, "median": median, "mode": mode,
                  "range": lambda v: max(v) - min(v)}[stat]
            noun = {"mean": "mean", "median": "median", "mode": "mode",
                    "range": "range"}[stat]
            cands[f"other_{stat}"] = Mis(f"found the {noun} of the {t[1][0].lower()} "
                                         f"row instead", E(fn(other)))
            cands["both_median"] = Mis("used the median of both rows of the table "
                                       "together", E(median(both)))
            cands["both_mean"] = Mis("averaged every number in the table instead of only "
                                     "the row asked about", E(mean(both)))
        mistakes = _shape_mistakes(cands, item.key, stat)
    return _reissue(item, "ovd_table_stat_alt1", mistakes, rng, TABLE_WEIGHTS,
                    prefix=p["prefix"], suffix=p["suffix"], places=p["places"])


# ------------------------------------------------------------------ two frequency columns

FREQ_WEIGHTS = {"ovd_freq_two_alt2": (1, 1.5, 4, 4), "ovd_freq_two_alt3": (1, 1.5, 4, 4)}
FREQ_LONE = {"ovd_freq_two_alt2": 0.9, "ovd_freq_two_alt3": 0.9}


def _expand(vals, freqs):
    return [v for v, f in zip(vals, freqs) for _ in range(f)]


def _unique_mode(xs):
    counts = {v: xs.count(v) for v in set(xs)}
    top = max(counts.values())
    modes = [v for v, c in counts.items() if c == top]
    return modes[0] if len(modes) == 1 else None


def _median_gap_pool(vals, fa, fb) -> list[Mis]:
    A, B = sorted(_expand(vals, fa)), sorted(_expand(vals, fb))
    ma, mb = median(A), median(B)
    pool = [
        Mis("subtracted the means instead of the medians", mean(B) - mean(A)),
        Mis("took the median of data set B and stopped", mb),
        Mis("took the median of data set A and stopped", ma),
        Mis("subtracted the two greatest values instead of the two medians",
            max(B) - max(A)),
        Mis("subtracted the two least values instead of the two medians",
            min(B) - min(A)),
        Mis("added the two medians instead of subtracting them", ma + mb),
    ]
    oa, ob = _unique_mode(A), _unique_mode(B)
    if oa is not None and ob is not None:
        pool.append(Mis("subtracted the most common values instead of the medians",
                        ob - oa))
    pool.append(Mis("found the median of each frequency column instead of the median "
                    "of the data", median([F(f) for f in fb]) - median([F(f) for f in fa])))
    for name, xs, other, sign in (("B", B, ma, 1), ("A", A, mb, -1)):
        n = len(xs)
        if n % 2 == 0 and xs[n // 2 - 1] != xs[n // 2]:
            lo, hi = xs[n // 2 - 1], xs[n // 2]
            for which, v in (("lower", lo), ("upper", hi)):
                gap = (v - other) if sign == 1 else (other - v)
                pool.append(Mis(f"took the {which} of the two middle values of data set "
                                f"{name} as its median instead of their average", gap))
    out = []
    for m in pool:
        try:                    # a repeating fraction is not an option this test prints
            out.append(Mis(m.reason, E(clean(m.value))))
        except ItemError:
            continue
    return out


def _two_groups(item: Item, kind: str, rng) -> Item:
    p = item.params
    if p["ask"] != "median_difference" or item.fmt != "mcq":
        item.params = dict(p, kind=kind)
        return item
    vals = [F(v).limit_denominator(1000) for v in p["values"]]
    pool = _median_gap_pool(vals, p["fa"], p["fb"])
    return _reissue(item, kind, pool, rng, FREQ_WEIGHTS[kind], lone=FREQ_LONE[kind])


def _coin(name: str, seed: int) -> float:
    """The frame of a seed, drawn from its own stream: a sibling throws back more
    median draws than its parent (no fair three), and if the frame came from the
    draw's own stream every throw-back would be another chance at the statement
    frame, so the sibling would serve fewer median questions than its parent."""
    return random.Random(f"{name}#{seed}").random()


# the parents' share of median questions among the items they serve (seeds 0 to 999)
MEDIAN_SHARE = {"ovd_freq_two_alt2": 0.267, "ovd_freq_two_alt3": 0.25}


def freq_two_groups_alt2(rng: random.Random, seed: int) -> Item:
    """`ovd.freq_two_groups` with only named wrong answers, on both sides of the key."""
    kind = "ovd_freq_two_alt2"
    ask = ("median_difference" if _coin(kind, seed) < MEDIAN_SHARE[kind]
           else "compare_means")
    item = freq_two_groups(rng, seed, ask=ask)
    if min(sum(item.params["fa"]), sum(item.params["fb"])) < 5:
        # "the points of 1 students": a data set this small is not a distribution
        raise ItemError("too few values in a data set")
    # the parent's generic context reads "the values of 33 values" (review,
    # 2026-12-07), and "the ages of 17 members" never says members of what
    # (blind solve)
    item.stem = _VALUES_OF.sub(r"consists of \1 \2values", item.stem)
    item.stem = _MEMBERS.sub(r"the ages of \1 members of one hiking club and data set B "
                             r"consists of the ages of \2 members of another hiking club",
                             item.stem)
    return _two_groups(item, kind, rng)


_VALUES_OF = re.compile(r"consists of the values of (\d+) (other )?values")
_MEMBERS = re.compile(r"the ages of (\d+) members and data set B consists of the ages of "
                      r"(\d+) other members")


def freq_two_groups_alt3(rng: random.Random, seed: int) -> Item:
    """`ovd.freq_two_groups_alt1` with only named wrong answers, on both sides of the
    key. Its body is the parent's, with the frame drawn by `_coin`."""
    kind = "ovd_freq_two_alt3"
    ask = ("median_difference" if _coin(kind, seed) < MEDIAN_SHARE[kind]
           else "compare_means")
    label, pool, intro = rng.choice(TWO_FRAMES)
    k = rng.randint(4, min(6, len(pool)))
    at = rng.randint(0, len(pool) - k)
    values = pool[at:at + k]
    fa = [rng.randint(0, 9) for _ in range(k)]
    fb = fa[::-1] if rng.random() < 0.5 else [rng.randint(0, 9) for _ in range(k)]
    na, nb = sum(fa), sum(fb)
    if na < 5 or nb < 5:
        raise ItemError("too few values in a data set")
    item = freq_two_groups(rng, seed, values=values, fa=fa, fb=fb, ask=ask,
                           label=label, context=(label, "values", "values", 0, 0, (1,)),
                           intro=intro.format(na=na, nb=nb),
                           ask_phrase=rng.choice(TWO_ASKS[ask]))
    return _two_groups(item, kind, rng)
