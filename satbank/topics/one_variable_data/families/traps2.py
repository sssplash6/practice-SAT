"""Corrected siblings from the trap review, second pass (meeting 2026-12-07, task 5).

A reviewer found two places where the key's CONTENT never changed, so a
student who learned the pattern answered without the mathematics:

  ovd.sd_compare_alt2/_alt3   from two histograms the key was always "the
  (histogram frame)           standard deviation for A is less than for B":
                              group A was always the packed one. `sd_hist`
                              draws which group is packed, so either
                              comparison is the key; the figure draws it.
  ovd.compare_sets_alt2       replace ovd.compare_sets and ovd.compare_sets_alt1:
  ovd.compare_sets_alt3       data set A was drawn higher than data set B, so
                              "which differ" was "Both the means and the
                              medians are different" in every free draw, "I and
                              II" led the I/II frame and "A greater" was the
                              means key. `_pair` draws the outcome first (each
                              key the frame offers equally often) and then two
                              lists that have it.
"""

from __future__ import annotations

import random
from fractions import Fraction as F

from ....item import Item, ItemError, Mis, assemble_text
from ..charts import paired_histogram
from ..common import mean, median, num_str, q, sentence_case, values_line
from .alts import LIST_ASKS, LIST_FRAMES, TABLE_FRAMES
from .compare import _bin_sd, _text_item, compare_sets

__all__ = ["sd_hist", "compare_sets_alt2", "compare_sets_alt3"]


def _rekind(item: Item, kind: str) -> Item:
    item.params = dict(item.params)
    item.params["kind"] = kind
    return item


# ==================================== ovd.sd_compare_alt2, _alt3: histograms

def sd_hist(rng: random.Random, seed: int, *, ctx: dict, intro: str | None,
            ask_phrase: str | None, kind: str) -> Item:
    """The parent's two histograms, with the packed group drawn, not fixed.

    The shapes are the parent's: one group's values sit in the three middle
    bins, the other's pile up at both ends. Which group gets which shape is
    a coin, so "less than" and "greater than" are each the key half the time.
    """
    k, mid = 7, 3
    peak = rng.randint(30, 50)
    packed = [0] * k
    for i in (mid - 1, mid, mid + 1):
        packed[i] = peak - abs(i - mid) * rng.randint(0, 8)
    edge = rng.randint(20, 40)
    ends = [edge, edge - 8, edge - 18, max(1, edge - 28), edge - 18, edge - 8, edge]
    a_packed = rng.random() < 0.5
    counts_a, counts_b = (packed, ends) if a_packed else (ends, packed)
    edges = [ctx["lo"] + i * ctx["step"] for i in range(k + 1)]
    mids = [q(edges[i] + edges[i + 1]) / 2 for i in range(k)]
    if _bin_sd(mids, ends) < _bin_sd(mids, packed) * 2:
        raise ItemError("the two spreads are too close to call from a picture")
    an, bn = ctx["a"], ctx["b"]
    narrow, wide = (an, bn) if a_packed else (bn, an)
    thing = ctx["thing"]
    rel, wrong = ("less", "greater") if a_packed else ("greater", "less")
    say = (f"The standard deviation of {thing} for {an} is {{}} than the standard "
           f"deviation of {thing} for {bn}.")
    if max(packed) > max(ends):
        backwards = (f"read the taller bars as the wider spread: the values for {narrow} "
                     f"are packed together, not spread out")
    else:
        backwards = (f"took the bars rising in the middle, for {narrow}, as the wider "
                     f"spread, when the values piled at both ends, for {wide}, sit "
                     f"farther from their mean")
    distractors = [
        Mis(backwards, say.format(wrong)),
        Mis("read the two axes as identical and concluded the spreads must match; "
            "standard deviation measures distance from the mean, not the width of "
            "the axis",
            f"The standard deviation of {thing} for {an} is equal to the standard "
            f"deviation of {thing} for {bn}."),
        Mis("assumed a histogram cannot settle which distribution is more spread "
            "out", "There is not enough information to compare the standard "
            "deviations."),
    ]
    options, reasons, letter = assemble_text(say.format(rel), distractors, rng)
    figure = paired_histogram(edges, [counts_a, counts_b], [an.title(), bn.title()],
                              xlabel=(f"{thing.capitalize()} ({ctx['unit']})"
                                      if ctx["unit"] else thing.capitalize()))
    stem = (intro or ctx["intro"]) + " " + (
        ask_phrase or f"Which statement best compares the standard deviations of "
        f"{thing} for these two groups?")
    P = {"kind": kind, "presentation": "histograms",
         "edges": [float(e) for e in edges], "counts_a": list(counts_a),
         "counts_b": list(counts_b), "groups": [an, bn],
         "claim": (f"The standard deviation of {thing} for {an} is {{rel}} the "
                   f"standard deviation of {thing} for {bn}.")}
    rationale = (f"The values for {narrow} sit in the middle bins, while {wide} piles "
                 f"its values at both ends, so {wide} is further from its mean on "
                 f"average.")
    return _text_item("ovd.spread.histograms", "comparing spread", "medium", seed, stem,
                      options, reasons, letter, rationale, P, figure=figure)


# ================================== ovd.compare_sets_alt2, _alt3 (medium)

def _rel(x, y) -> str:
    return ">" if x > y else "<" if x < y else "="


def _fits(got: str, want: str | None) -> bool:
    return (want is None or got == want or (want == "!=" and got != "=")
            or (want == "<=" and got in "<="))


def _pair(rng: random.Random, lo: int, hi: int, n: int, mean_want: str | None,
          median_want: str | None, tries: int = 400):
    """Two lists of n whole numbers in [lo, hi] whose means and medians compare
    as asked (">", "<", "=", "!=", "<=" or None for either).

    Both lists come from the same range, so neither is the larger by design. An
    equal median is made by putting A's median in B's middle place when it
    fits there; an equal mean by moving B's other values one at a time, each
    staying on its own side of the median, so the median does not move.
    """
    m = n // 2
    for _ in range(tries):
        a = [rng.randint(lo, hi) for _ in range(n)]
        b = sorted(rng.randint(lo, hi) for _ in range(n))
        if median_want == "=":
            da = sorted(a)[m]
            if not b[m - 1] <= da <= b[m + 1]:
                continue
            b[m] = da
        if mean_want == "=":
            diff = sum(a) - sum(b)
            step = 1 if diff > 0 else -1
            while diff:
                # a lower value stays in [lo, median], an upper one in [median, hi]
                room = [i for i in range(n) if i != m and
                        (lo if i < m else b[m]) <= b[i] + step <= (b[m] if i < m else hi)]
                if not room:
                    break
                b[rng.choice(room)] += step
                diff -= step
            if diff:
                continue
        rng.shuffle(b)
        if sorted(a) == sorted(b):
            continue
        A, B = [q(v) for v in a], [q(v) for v in b]
        if _fits(_rel(mean(A), mean(B)), mean_want) and \
                _fits(_rel(median(A), median(B)), median_want):
            return a, b
    raise ItemError("no two lists in this range compare as drawn")


DIFFER_KEY = {(True, False): "Only the means are different.",
              (False, True): "Only the medians are different.",
              (True, True): "Both the means and the medians are different.",
              (False, False): "Neither the means nor the medians are different."}


def _differ_why(A, B, truth: tuple[bool, bool]) -> dict:
    """What a student got wrong to pick each wrong option, judged against what
    really differs (truth: do the means differ, do the medians differ)."""
    m = len(A) // 2
    # the middle number of each list as printed, unsorted: a real slip, named
    # only when it gives the option's claim about the medians
    raw_differ = A[m] != B[m]
    unsorted = sorted(A) != list(A) or sorted(B) != list(B)
    why = {}
    for claim, text in DIFFER_KEY.items():
        if claim == truth:
            continue
        if claim == (True, True) and sum(truth) == 1:
            why[text] = "assumed that when one measure differs the other must differ too"
            continue
        if claim == (True, True) and truth == (False, False):
            why[text] = ("assumed that two different lists must have different means "
                         "and medians, without working either out")
            continue
        if claim == (False, False) and truth == (True, True):
            why[text] = ("assumed the two data sets share a centre without finding "
                         "their means and medians")
            continue
        parts = []
        if claim[0] != truth[0]:
            parts.append("took the means to be equal without adding up the values"
                         if truth[0] else
                         "took the means to be different because the values differ, "
                         "without adding them up")
        if claim[1] != truth[1]:
            if unsorted and raw_differ == claim[1]:
                parts.append("took the middle number of each list as printed, without "
                             "putting the values in order")
            else:
                parts.append("took the medians to be equal without putting the values "
                             "in order" if truth[1] else
                             "took the medians to be different because the values "
                             "differ, without putting them in order")
        why[text] = ", and ".join(parts)
    return why


def _which_differ(rng: random.Random, seed: int, a, b, *, intro, ask_phrase,
                  kind: str) -> Item:
    """The parent's "which differ" frame, where nothing differing is an answer
    too: two different lists can share both their mean and their median."""
    A, B = [q(v) for v in a], [q(v) for v in b]
    ma, mb, da, db = mean(A), mean(B), median(A), median(B)
    truth = (ma != mb, da != db)
    key = DIFFER_KEY[truth]
    why = _differ_why(A, B, truth)
    head = f"Data set A: {values_line(A)}\nData set B: {values_line(B)}"
    if intro:
        head = f"{intro}\n{head}"
    stem = f"{head}\n" + (ask_phrase or "Which of the following statements about the "
                          "means and medians of data set A and data set B is true?")
    options, reasons, letter = assemble_text(key, [Mis(w, t) for t, w in why.items()],
                                             rng)
    P = {"kind": kind, "a": [float(v) for v in A], "b": [float(v) for v in B],
         "ask": "which_differ", "order": ["mean", "median"]}
    rationale = (f"Data set A: mean {num_str(ma)}, median {num_str(da)}. Data set B: "
                 f"mean {num_str(mb)}, median {num_str(db)}.")
    return _text_item("ovd.compare.which_differ", "comparing two data sets", "medium",
                      seed, stem, options, reasons, letter, rationale, P)


ONE_TWO_TRUTHS = [(True, True), (True, False), (False, True), (False, False)]


def _wants(rng: random.Random, ask: str):
    """The outcome to build, drawn first: each key the frame offers equally."""
    if ask == "means_statement":
        return rng.choice([">", "<"]), None
    if ask == "one_two":
        t1, t2 = rng.choice(ONE_TWO_TRUTHS)
        return (">" if t1 else "<="), (">" if t2 else "<=")
    sm, sd = rng.choice(list(DIFFER_KEY))
    return ("!=" if sm else "="), ("!=" if sd else "=")


def compare_sets_alt2(rng: random.Random, seed: int) -> Item:
    """The parent ovd.compare_sets: its three asks, its lists and table."""
    ask = rng.choice(["means_statement", "one_two", "which_differ"])
    n = rng.choice([5, 7])
    base = rng.randint(20, 70)
    a, b = _pair(rng, base - 10, base + 20, n, *_wants(rng, ask))
    if ask == "which_differ":
        return _which_differ(rng, seed, a, b, intro=None, ask_phrase=None,
                             kind="ovd_compare_sets_alt2")
    return _rekind(compare_sets(rng, seed, a=a, b=b, ask=ask), "ovd_compare_sets_alt2")


def compare_sets_alt3(rng: random.Random, seed: int) -> Item:
    """The parent ovd.compare_sets_alt1: its situations, tables and wordings."""
    frames = [("list", f) for f in LIST_FRAMES] + [("table", f) for f in TABLE_FRAMES]
    how, fr = rng.choice(frames)
    n = rng.choice([5, 7])
    if how == "table":
        a, b = _pair(rng, *fr["range"], n, *_wants(rng, "one_two"))
        item = compare_sets(rng, seed, a=a, b=b, ask="one_two", presentation="table",
                            labels=fr["labels"](n), row_names=fr["rows"],
                            row_label=fr["corner"], intro=fr["intro"].format(n=n),
                            statements=(fr["s1"], fr["s2"]),
                            ask_phrase=rng.choice(LIST_ASKS["one_two"]))
        return _rekind(item, "ovd_compare_sets_alt3")
    (lo, hi), intro = fr
    ask = rng.choice(["means_statement", "one_two", "which_differ"])
    a, b = _pair(rng, lo, hi, n, *_wants(rng, ask))
    if ask == "which_differ":
        return _which_differ(rng, seed, a, b, intro=intro.format(n=n),
                             ask_phrase=rng.choice(LIST_ASKS[ask]),
                             kind="ovd_compare_sets_alt3")
    item = compare_sets(rng, seed, a=a, b=b, ask=ask, presentation="lists",
                        intro=intro.format(n=n), ask_phrase=rng.choice(LIST_ASKS[ask]))
    return _rekind(item, "ovd_compare_sets_alt3")
