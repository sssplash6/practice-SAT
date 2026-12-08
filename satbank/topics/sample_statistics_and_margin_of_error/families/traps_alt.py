"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

A registered template here replaces its parent(s) in serving
(`satbank.serving.REPLACED`); the parent keeps generating by (template, seed)
for saved questions. The mathematics, stems, tiers and formats are the
parents', over the parents' own scenario tables. What changes is how the three
wrong answers are chosen:

* `sstat.scale_group_alt2` replaces both `sstat.scale_group_alt1` (key C in
  78% of draws) and `sstat.scale_group` (key A or C, never B or D), over both
  scene tables, half its draws from each. Their three-mistake pool always put
  the whole total on top.
* `sstat.poll_margin_alt1` replaces `sstat.poll_margin` (key B in every draw:
  the difference inside the poll was always below the key and the other two
  always above it).

The cure is the same in both: a wider pool of named mistakes that falls on
both sides of the key, and a draw that decides how many of its three wrong
answers sit below the key before it picks them. The options are still printed
in ascending order and every one carries the mistake that produces it
(`assemble(..., named_only=True)`), so no filler can reach a page. Every wrong
answer is a whole, positive count no larger than the population it is a count
of, all four options stand a tenth apart, and the key never stands alone at
its own scale.

* `sstat.scale_count_alt2` replaces `sstat.scale_count` and
  `sstat.scale_count_alt3` replaces `sstat.scale_count_alt1`. Those parents'
  pools run short in about 7% of draws and `assemble` patches them with a
  near-miss (twice the key, sometimes larger than the population) that no
  mistake explains, and their key is never A. They were held back by the
  30% medium floor of `tools/math_wave.py status`; that gate now leaves
  serving siblings out, and the task-5 reviewer registered them (TEMPLATES,
  `_scale_count` in `audit.py`, `read_scale_count` in
  `option_check.READERS`, `python -m satbank.serving add-replaced`).
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, assemble
from ..values import Num, dec, q, tidy, unambiguous
from .bluebook_kinds import POLLS
from .estimate import GROUP, SCALE, _spread
from .estimate_alt import GROUP_ALT, SCALE_ALT, _share

__all__ = ["scale_group_alt2", "poll_margin_alt1", "scale_count_alt2",
           "scale_count_alt3"]

SKILL = "sample statistics and margin of error"


def _apart(a: Q, b: Q) -> bool:
    """Two options a student can tell apart: a tenth of the larger value."""
    return abs(a - b) * 10 >= max(abs(a), abs(b))


def _hold_letter(rng: random.Random, build):
    """Draw the key's place first, then the numbers until they can fill it.

    How many of the three wrong answers sit below the key is the key's
    letter, since options print in ascending order. Some numbers cannot put
    three named mistakes on one side (an estimate near the whole population
    leaves no room above it), so `build(want)` draws its numbers afresh from
    the same stream until a draw can; without this the letters such draws
    cannot make would be the rare ones.
    """
    want = rng.randrange(4)
    err = ItemError("no draw")
    for _ in range(40):
        try:
            return build(want)
        except ItemError as e:
            err = e
    raise err


def _pick_count(rng: random.Random, key: Q, pool: dict, want: int) -> list[Mis]:
    """`want` named wrong answers below the key and 3 - `want` above it.

    `pool` maps a name to (why, value), value None where the mistake does not
    apply to this draw. The first combination, in a shuffled order, whose
    values stand apart from the key and from each other is taken; a draw that
    cannot fill its letter is refused and redrawn.
    """
    entries = [(nm, why, q(v)) for nm, (why, v) in pool.items() if v is not None]
    below = [e for e in entries if e[2] < key]
    above = [e for e in entries if e[2] > key]
    rng.shuffle(below)
    rng.shuffle(above)
    for lo in itertools.combinations(below, want):
        for hi in itertools.combinations(above, 3 - want):
            vals = [key] + [e[2] for e in lo + hi]
            if len(set(vals)) == 4 and all(_apart(a, b) for a, b in
                                           itertools.combinations(vals, 2)) \
                    and not _stands_off(key, vals[1:]):
                return [Mis(why, Num(v)) for _, why, v in lo + hi]
    raise ItemError(f"no {want} named mistakes below the key and {3 - want} "
                    f"above it stand apart on this draw")


def _stands_off(key: Q, wrong: list) -> bool:
    """The key alone at its own scale: three counts from inside the sample
    and one count for the population is answered by size, not mathematics.
    Refused when the key's distance to the nearest wrong answer is three
    times the spread of the three wrong answers or more."""
    spread = max(wrong) - min(wrong)
    return min(abs(key - v) for v in wrong) >= 3 * spread


def _whole(v, cap) -> Q | None:
    """A wrong count is offered only as a whole, positive number of units no
    larger than the whole it counts."""
    if v is None:
        return None
    v = q(v)
    return v if v.denominator == 1 and 0 < v <= cap else None


# ------------------------------------------------------- k of n, scaled up

def _count_pool(N: int, n: int, k: int, key: Q, polled: str) -> dict:
    rate = Q(k, n)
    raw = {
        "sample_count": ("gave the number in the sample and did not scale it "
                         "up to the population", Q(k)),
        "sample_complement": ("gave the number in the sample without the trait "
                              "and did not scale it up to the population",
                              Q(n - k)),
        "unpolled": ("applied the sample's rate only to the members who were "
                     f"not {polled}", (N - n) * rate),
        "rate_as_count": ("read the sample's percent as a number of units",
                          100 * rate),
        "times_n": ("multiplied the count in the sample by the size of the "
                    "sample instead of scaling it to the population", Q(k * n)),
        "tenth_rate": (f"read the sample as {k} out of 10 rather than {k} out "
                       f"of {n}", N * Q(k, 10)),
        "n_as_percent": ("read the size of the sample as a percent of the "
                         "population", N * Q(n, 100)),
        "complement": ("estimated the units that did not have the trait",
                       N * Q(n - k, n)),
        "not_selected": (f"gave the number of members who were not {polled}",
                         Q(N - n)),
        "pop_minus_count": ("subtracted the count in the sample from the "
                            "population instead of scaling it", Q(N - k)),
        # only a sample size that ends in a zero has a zero to drop
        "dropped_zero": ("dropped a zero from the size of the sample, which "
                         "makes the estimate ten times too large",
                         key * 10 if n % 10 == 0 else None),
        "added_zero": ("added a zero to the size of the sample, which makes "
                       "the estimate a tenth of what it should be", key / 10),
    }
    # an estimate of a part is never the whole population or more
    return {a: (w, _whole(v, N - 1)) for a, (w, v) in raw.items()}


def _count_item(rng, seed, name, kit, N, n, k, tier, want) -> Item:
    if not 0 < k < n or n >= N:
        raise ItemError("the sample is a proper part of the population")
    rate = Q(k, n)
    key = N * rate
    if key.denominator != 1:
        raise ItemError("the estimate has to be a whole number of units")
    pool = _count_pool(N, n, k, key, kit.extra["polled"])
    mistakes = _pick_count(rng, key, pool, want)
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng,
                                               named_only=True)
    vals = [q(c.replace(",", "")) for c in choices]
    # "about how many" and "best estimate": the key must be the option
    # nearest the estimate, alone, and every option must stand apart
    best = min(vals, key=lambda v: abs(v - key))
    if sum(1 for v in vals if abs(v - key) == abs(best - key)) != 1 or best != key:
        raise ItemError("the keyed option is not the one closest to the estimate")
    _spread(vals)
    stem = tidy(kit.stem.format(N=f"{N:,}", n=f"{n:,}", k=f"{k:,}"))
    why = f"{k} of {n} is {rate}, so the estimate for {N:,} is {dec(key, 0)}."
    P = dict(kind=name, ctx=kit.key, N=N, n=n, k=k, base=str(N),
             choices=list(choices))
    return Item(name, SKILL, tier, seed, stem, "mcq", Num(key), letter, why,
                choices, reasons, latex, params=P)


def scale_count_alt2(rng: random.Random, seed: int, *, ctx=None, N=None, n=None,
                     k=None, tier="easy") -> Item:
    """`sstat.scale_count` (the official 1.1 and 1.2 scenes) with a balanced,
    fully named pool. Draws N, n and k as the parent does."""
    def build(want):
        kit = SCALE[ctx] if ctx is not None else SCALE[rng.choice(sorted(SCALE))]
        r = kit.ranges
        N_ = int(N) if N is not None else rng.randrange(r["N"][0], r["N"][1] + 1,
                                                        r["Nstep"])
        n_ = int(n) if n is not None else rng.randrange(r["n"][0], r["n"][1] + 1,
                                                        r["nstep"])
        k_ = int(k) if k is not None else rng.randint(1, n_ - 1)
        return _count_item(rng, seed, "sstat.scale_count_alt2", kit, N_, n_, k_,
                           tier, want)
    return _hold_letter(rng, build)


def scale_count_alt3(rng: random.Random, seed: int, *, ctx=None, N=None, n=None,
                     k=None, tier="easy") -> Item:
    """`sstat.scale_count_alt1` (its nine scenes) with a balanced, fully named
    pool. Draws n, N = n x m and a realistic k as the parent does."""
    def build(want):
        kit = SCALE_ALT[ctx] if ctx is not None else \
            SCALE_ALT[rng.choice(sorted(SCALE_ALT))]
        r = kit.ranges
        n_ = int(n) if n is not None else rng.randrange(r["n"][0], r["n"][1] + 1,
                                                        r["nstep"])
        N_ = int(N) if N is not None else n_ * rng.randint(*r["m"])
        k_ = int(k) if k is not None else _share(rng, n_, r["kpct"], 1, n_ - 1)
        return _count_item(rng, seed, "sstat.scale_count_alt3", kit, N_, n_, k_,
                           tier, want)
    return _hold_letter(rng, build)


# ------------------------------------------- one group, scaled to many groups

# what one group is called, and the group as the stem places it, per scene;
# `high` is the share of the trait, in percent, a scene can realistically
# report above one half (None where it cannot: a crate of apples is not
# mostly bruised)
GROUP_WORDS = {
    # sstat.scale_group
    "siblings": dict(groups="classes", one="in Mr. Camp's class", high=(55, 80)),
    "commuters": dict(groups="busloads", one="on the surveyed bus", high=(55, 85)),
    # sstat.scale_group_alt1
    "apples": dict(groups="crates", one="in the inspected crate", high=None),
    "clinic": dict(groups="days", one="on that one day", high=None),
    "flight": dict(groups="flights", one="on that one flight", high=(55, 80)),
    "dorm": dict(groups="floors", one="on the surveyed floor", high=(55, 60)),
    "theater": dict(groups="performances", one="at that one performance",
                    high=(55, 85)),
    "soccer": dict(groups="teams", one="on the surveyed team", high=(55, 60)),
    "boards": dict(groups="boxes", one="in the inspected box", high=None),
}


def _group_item(rng, seed, name, kits, *, ctx, n, k, g, tier, low_pct) -> Item:
    """One group of `n` reports `k` with the trait; `g` such groups in all;
    the question asks for the units without the trait, (n - k) x g.

    The key sits below half the total exactly when the trait is the larger
    part of the group, and above it otherwise, so the letter decides which:
    A and B need a group mostly with the trait, D a group mostly without it,
    and C takes either.
    """
    want = rng.randrange(4)
    if ctx is None:
        names = sorted(kits)
        if want < 2:
            names = [c for c in names if GROUP_WORDS[c]["high"]]
        ctx = rng.choice(names)
    kit, words = kits[ctx], GROUP_WORDS[ctx]
    r = kit.ranges
    n = int(n) if n is not None else rng.randrange(r["n"][0] + r["n"][0] % 2,
                                                   r["n"][1] + 1, 2)
    if k is None:
        # C with the trait in most units needs two mistakes below the key,
        # which only a group of 100 or more gives (the percent read as a count)
        high = want < 2 or (want == 2 and bool(words["high"]) and n >= 100
                            and rng.random() < 0.5)
        if high:
            if not words["high"]:
                raise ItemError("this scene cannot report the trait in most units")
            k = _share(rng, n, words["high"], 2, n - 2)
        else:
            k = _share(rng, n, low_pct(r), 2, n - 2)
    k = int(k)
    g = int(g) if g is not None else rng.randrange(r["g"][0], r["g"][1] + 1, r["gstep"])
    if not 0 < k < n:
        raise ItemError("the reported group is a proper part of the group")
    if n % 2 or 2 * k == n:
        raise ItemError("an evenly split group leaves nothing to tell apart")
    pct = unambiguous(Q(100 * k, n), Q(1, 10))
    if pct.denominator == 1:
        raise ItemError("this group gives a whole-number percent")
    total = n * g
    key = Q((n - k) * g)
    who, rel = kit.extra["who"], kit.extra.get("rel", "who")
    raw = {
        "reported_group": (f"estimated the {who} {rel} {kit.extra['trait']}, "
                           f"the group the question leaves out", Q(k * g)),
        "half": ("assumed the group splits evenly and took half of the total",
                 Q(total, 2)),
        "all_units": (f"gave all of {kit.extra['whole']} without using the "
                      f"survey at all", Q(total)),
        "one_group": (f"found how many {who} {words['one']} "
                      f"{kit.extra['asked']} and did not scale up to all "
                      f"{g:,} {words['groups']}", Q(n - k)),
        "pct_as_count": (f"used the percent who {kit.extra['asked']} as a "
                         f"count, as though each of the {words['groups']} held "
                         f"100 {who}", (100 - pct) * g),
    }
    pool = {a: (w, _whole(v, total)) for a, (w, v) in raw.items()}
    mistakes = _pick_count(rng, key, pool, want)
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng,
                                               named_only=True)
    _spread([q(c.replace(",", "")) for c in choices])
    stem = tidy(kit.stem.format(n=n, pct=dec(pct, 1), g=f"{g:,}"))
    why = (f"{dec(pct, 1)} percent of {n} is {k} {who}, so {n - k} of the {n} "
           f"{kit.extra['asked']}, and {n - k} x {g:,} = {dec(key, 0)}.")
    P = dict(kind=name, ctx=kit.key, n=n, k=k, g=g, pct=str(pct),
             choices=list(choices))
    return Item(name, SKILL, tier, seed, stem, "mcq", Num(key), letter, why,
                choices, reasons, latex, params=P)


def scale_group_alt2(rng: random.Random, seed: int, *, ctx=None, n=None, k=None,
                     g=None, tier="hard") -> Item:
    """`sstat.scale_group` (the official 3.4 scene and its pair) and
    `sstat.scale_group_alt1` (its seven scenes) in one template, half its
    draws from each table, with the key's letter balanced by named mistakes
    on both sides of it."""
    if ctx is not None:
        kits = GROUP if ctx in GROUP else GROUP_ALT
    else:
        kits = GROUP if rng.random() < 0.5 else GROUP_ALT
    return _group_item(rng, seed, "sstat.scale_group_alt2", kits, ctx=ctx,
                       n=n, k=k, g=g, tier=tier, low_pct=lambda r: (
                           (r["kpct"][0], min(r["kpct"][1], 45))
                           if "kpct" in r else (10, 45)))


# ------------------------------------------------ a poll's lead, scaled up

def _poll_pool(a: int, b: int, n: int, N: int, key: Q) -> dict:
    raw = {
        "sample_difference": ("found the difference in the poll and did not "
                              "scale it up to the election", Q(a - b)),
        "half_margin": ("found how far the leader's expected votes are above "
                        "half of the votes cast, which is half the margin of "
                        "victory", key / 2),
        "unpolled": ("scaled the lead to only the voters who were not polled, "
                     "leaving out the lead among the people polled",
                     Q((a - b) * (N - n), n)),
        "other_votes": ("found the other side's expected number of votes "
                        "instead of the margin of victory", Q(b * N, n)),
        "leader_votes": ("found the leader's expected number of votes instead "
                         "of the margin of victory", Q(a * N, n)),
        "partial_scale": ("scaled the leader's votes up to the election but "
                          "subtracted the other side's votes from the poll "
                          "without scaling them", Q(a * N, n) - b),
        "pop_minus_sample": ("subtracted the number of people polled from the "
                             "number who vote", Q(N - n)),
        "pop_minus_lead": ("subtracted the poll's difference from the number "
                           "who vote", Q(N - (a - b))),
    }
    return {nm: (w, _whole(v, N)) for nm, (w, v) in raw.items()}


def poll_margin_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                     N=None, tier="hard") -> Item:
    """`sstat.poll_margin` with wrong answers on both sides of the key:
    (a - b) / (a + b) x N, with N a whole multiple of the poll."""
    def build(want):
        key_ = ctx if ctx is not None else rng.choice(sorted(POLLS))
        c = POLLS[key_]
        if a is None or b is None:
            n = rng.randint(*c["n"])
            a_ = n * rng.randint(*c["lead"]) // 100
            b_ = n - a_
        else:
            a_, b_ = int(a), int(b)
        n_ = a_ + b_
        N_ = int(N) if N is not None else n_ * rng.randint(*c["m"])
        if not 0 < b_ < a_ or N_ <= n_:
            raise ItemError("the leader has more of the poll, and the election "
                            "is larger than the poll")
        key = Q((a_ - b_) * N_, n_)
        if key.denominator != 1:
            raise ItemError("the expected margin has to be a whole number of votes")
        mistakes = _pick_count(rng, key, _poll_pool(a_, b_, n_, N_, key), want)
        return key_, c, a_, b_, n_, N_, key, mistakes

    key_, c, a, b, n, N, key, mistakes = _hold_letter(rng, build)
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng,
                                               named_only=True)
    vals = [Q(x.replace(",", "")) for x in choices]
    if len(set(vals)) != 4:
        raise ItemError("two options print the same number")
    table = [[c["title"], ""], [c["rows"][0], f"{a:,}"], [c["rows"][1], f"{b:,}"]]
    stem = tidy(c["stem"].format(n=f"{n:,}", N=f"{N:,}"))
    why = (f"The poll splits {a:,} to {b:,}, a lead of {a - b:,} out of {n:,}. "
           f"Scaled to {N:,} voters, the lead is {a - b:,}/{n:,} x {N:,} = "
           f"{dec(key, 0)} votes.")
    P = dict(kind="sstat.poll_margin_alt1", ctx=key_, a=a, b=b, N=N,
             choices=list(choices))
    return Item("sstat.poll_margin_alt1", SKILL, tier, seed, stem, "mcq", Num(key),
                letter, why, choices, reasons, latex, table=table, params=P)
