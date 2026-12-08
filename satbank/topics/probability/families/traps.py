"""Task 5 (meeting 2026-12-07, "review the traps before launch"): corrected siblings.

Each template here replaces its parent in serving (`satbank/serving.py` REPLACED);
the parent keeps generating by template and seed, so saved questions regenerate
exactly. A sibling asks the parent's mathematics with the parent's stems, tiers and
formats. What changes is which wrong answers print:

* every wrong option is a probability a student could reach: strictly between 0
  and 1, never 100 times the key or more, and named by the mistake that gives it;
* the key is never the midpoint of two options, the middle of an evenly spaced
  set, the hub the others are simple multiples or reciprocals of, or an outlier;
* the key's letter is spread evenly. The target letter comes from the seed, and
  the named mistakes that put the key at that letter in ascending order are the
  ones printed. A draw whose pool cannot reach the target is refused and redrawn
  with the same target; nothing is padded and nothing is shuffled out of order.

  parent                          sibling                          fault
  prob.subset                     prob.subset_alt1                 options above 1 (inverted, count, x10)
  prob.data_set                   prob.data_set_alt1               0 and 1 as options; key the hub of them
  prob.freq_grouped               prob.freq_grouped_alt3           options above 1; key on C
  prob.freq_grouped_alt1, _alt2   prob.freq_grouped_alt4           options above 1; key on C
  prob.two_way.cell_from_total    prob.two_way.cell_from_total_alt1  key on A (every mistake overcounts)
  prob.two_way.joint              prob.two_way.joint_alt1          key on A (every mistake divides by less)

`prob.freq_grouped_alt4` serves for both m1 siblings, with their scenarios
together, so the topic keeps one template, not two, in the place of theirs. That,
and the one new hard template here, `prob.freq_grouped_hard1` (the same reading
asked as in official 3.7: counts in the hundreds, no total row, and the closest
of four decimals), keeps the topic's hard share at 30% now that seven templates
it no longer serves are still counted.

Nothing here edits a scenario table or a helper an older template calls; the
scenario dictionaries are read, never extended, so no old seed moves.
"""

from __future__ import annotations

import itertools
import random
from fractions import Fraction as Q

from ....item import ItemError, unit_word
from ..values import decimal, mcq, places_needed, ratio, reduced, spr, unambiguous
from ..values import count as C
from ..world import Event
from .depth import _closest_ok
from .depth import _gridok as griddable      # griddable, guarded against 1/512
from .freq import GROUPED
from .simple import GRID_NOTE, SUBSETS, SURFACES, THINGS, TRAITS, exact_decimal, render
from .twoway import (SURFACES as TW_SURFACES, free, grid_exact, guard_surface, intro_of,
                     params_of, render as tw_render, sentence, setup)
from .variety import GROUPED_ALT1, GROUPED_ALT2, _ask as g_ask, _salt


# ================================================================ placing the key

SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10), Q(1, 100))


def _related(a: Q, b: Q) -> bool:
    """b is a simple multiple, fraction, reciprocal or square of a."""
    return b / a in SIMPLE or a * b == 1 or b == a * a or a == b * b


def _gives_away(vals: list[Q], key: Q) -> bool:
    """True when the key can be found from the four numbers alone."""
    s = sorted(vals)
    gaps = [s[i + 1] - s[i] for i in range(3)]
    if gaps[0] == gaps[1] == gaps[2]:
        return True                                     # evenly spaced
    rest = [v for v in vals if v != key]
    if any(2 * key == a + b for a, b in itertools.combinations(rest, 2)):
        return True                                     # the midpoint of two others
    edges = {v: sum(_related(v, w) for w in vals if w != v) for v in vals}
    top = max(edges.values())
    if top >= 2 and edges[key] == top and list(edges.values()).count(top) == 1:
        return True                                     # the hub
    spread = max(rest) - min(rest)
    if spread and min(abs(key - v) for v in rest) >= 3 * spread:
        return True                                     # the outlier
    return False


def _target(name: str, seed: int) -> int:
    """The key's letter, A to D alike, fixed by the seed so a refused draw is
    redrawn aiming at the same letter (a per-draw choice would favour the
    letters that are easiest to fill)."""
    return random.Random(f"{name}|{seed}").randrange(4)


def _fmt(name: str, seed: int, fmt):
    """A free draw's format, a grid-in one time in four as in the parents, fixed
    by the seed: a refused multiple-choice draw must not come back as a grid-in,
    or the refusals would tilt the template towards grid-ins."""
    if fmt:
        return fmt
    return "spr" if random.Random(f"{name}|fmt|{seed}").random() < 0.25 else "mcq"


def _place(name: str, seed: int, key, mistakes, conflicts=(), mag_ok=(), prob=True):
    """Three named mistakes that put the key at the seed's letter.

    `mistakes` is [(tag, reason, value)] in order of preference. A value that
    is not strictly between 0 and 1 (`prob`; a count need only be positive),
    that is 100 times the key or more (or a hundredth of it or less) unless its
    tag is in `mag_ok`, that prints in another surface, or that repeats a value
    already offered, is not offered. `conflicts` lists pairs of tags that must
    not print together.
    """
    k = key.coef
    seen, below, above = {key}, [], []
    for tag, why, v in mistakes:
        if v is None or v in seen or v.form != key.form or v.coef <= 0 \
                or (prob and v.coef >= 1):
            continue
        r = v.coef / k
        if (r >= 100 or r <= Q(1, 100)) and tag not in mag_ok:
            continue
        seen.add(v)
        (below if v.coef < k else above).append((tag, why, v))
    pos = _target(name, seed)
    bad = [set(p) for p in conflicts]
    for lo in itertools.combinations(below, pos):
        for hi in itertools.combinations(above, 3 - pos):
            pick = lo + hi
            tags = {t for t, _, _ in pick}
            if any(p <= tags for p in bad):
                continue
            if _gives_away([k] + [v.coef for _, _, v in pick], k):
                continue
            return [(why, v) for _, why, v in pick]
    raise ItemError("the named mistakes cannot put the key at this seed's letter")


def _as_spr(mistakes):
    """A grid-in's named wrong values: the same pool, every value a probability."""
    return [(why, v) for _, why, v in mistakes if v is not None and 0 < v.coef < 1]


# ================================================================ prob.subset_alt1

# per scenario: one member, the members, the units, the others, "x or not"
MEMBERS = {
    "planets": ("rocky planet", "rocky planets", "planets", "planets that are not rocky",
                "rocky or not"),
    "shipment": ("defective {thing}", "defective {things}", "{things}",
                 "{things} that are not defective", "defective or not"),
    "polygon": ("vertex labeled {pick}", "vertex labeled {pick}", "vertices",
                "vertices with other letters", "the letter {pick} or another letter"),
    "class": ("left-handed student", "left-handed students", "students",
              "students who are not left-handed", "left-handed or not"),
    "shelf": ("paperback", "paperbacks", "books", "books that are not paperbacks",
              "a paperback or not"),
    "orchard": ("apple tree", "apple trees", "trees", "trees that are not apple trees",
                "an apple tree or not"),
}


def subset_alt1(rng: random.Random, seed: int, *, scenario=None, n=None, k=None,
                letter=None, surface=None, places=None, fmt=None, tier="easy"):
    """Of N things, k have a trait; find the probability of that trait."""
    name = "prob.subset_alt1"
    _salt(rng, 7)
    scenario = scenario or rng.choice([s for s in SUBSETS if s != "planets"])
    intro, ask, unit, big, why = SUBSETS[scenario]
    if scenario == "planets":
        n, k = 8, 4
    elif scenario == "polygon":
        n = n or rng.randint(5, 20)
        k = 1
    elif big:
        n = n or rng.choice([100, 200, 250, 500, 1_000, 2_000])
        k = k or rng.randint(1, 20)
    else:
        n = n or rng.randint(8, 60)
        k = k or rng.randint(2, n - 2)
    if not 0 < k < n:
        raise ItemError("a probability of 0 or 1 is not what this question asks")
    thing, things = THINGS[rng.randrange(len(THINGS))]
    last = chr(ord("A") + n - 1)
    fill = {"n": f"{n:,}", "k": f"{k:,}", "thing": thing, "things": things,
            "last": last, "a": "an" if thing[0] in "aeiou" else "a",
            "a_n": "an" if n in (8, 11, 18) else "a",
            "pick": letter or chr(ord("A") + rng.randrange(min(n, 26)))}
    fmt = _fmt(name, seed, fmt)
    surface = "reduced" if fmt == "spr" else (surface or rng.choice(SURFACES))
    if surface == "decimal":
        places = exact_decimal(k, n, places)

    one, many, whole, others, either = (s.format(**fill) for s in MEMBERS[scenario])
    them = one if k == 1 else many
    sel = unit.format(**fill)

    def val(a, b):
        if surface != "decimal":
            return render(a, b, surface)
        p = places_needed(Q(a, b), 4)
        return None if p is None else decimal(Q(a, b), p)

    pool = [
        ("one_over_total", f"used 1 as the numerator (the one {sel} selected) instead "
                           f"of the {k:,} {many}", val(1, n) if k > 1 else None),
        ("one_of_part", f"found the chance of picking one particular {one} out of the "
                        f"{k:,} {many}", val(1, k) if k > 1 else None),
        ("added", f"added the {k:,} {them} to the {n:,} {whole}, as if "
                  f"{'it were' if k == 1 else 'they were'} not among them",
         val(k, n + k)),
        ("complement", f"found the probability of selecting one of the {n - k:,} "
                       f"{others}", val(n - k, n)),
        ("over_rest", f"divided by the {n - k:,} {others} instead of by all {n:,} "
                      f"{whole}", val(k, n - k) if 2 * k < n else None),
        ("half", f"treated the two outcomes, {either}, as equally likely", val(1, 2)),
        ("alphabet", f"divided by the 26 letters of the alphabet instead of by the "
                     f"{n} letters used",
         val(1, 26) if scenario == "polygon" and n < 26 else None),
        ("shift1", "moved the decimal point one place",
         val(10 * k, n) if surface == "decimal" else None),
    ]
    stem = f"{intro.format(**fill)} {ask.format(**fill)}"
    key = render(k, n, surface, places)
    P = {"kind": "prob_subset_alt1", "counts": [k, n - k], "num": k, "surface": surface,
         "places": places}
    rationale = f"{why.format(**fill)} The probability is {key.plain()}."
    if fmt == "spr":
        if not griddable(Q(k, n)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "counting", tier, seed, stem + GRID_NOTE, Q(k, n), rationale,
                   params=P, mistakes=_as_spr(pool))
    # n - k, n, n + k as three denominators reads as a pattern with the key in it
    chosen = _place(name, seed, key, pool, conflicts=[("added", "over_rest")],
                    mag_ok=("shift1",))
    return mcq(name, "counting", tier, seed, stem, key, chosen, rng, rationale,
               params=P)


# ============================================================== prob.data_set_alt1

ZERO = {"positive": ("counted 0 as a positive number", 1),
        "negative": ("counted 0 as a negative number", 1),
        "even": ("did not count 0 as an even number", -1),
        "odd": ("counted 0 as an odd number", 1)}


def data_set_alt1(rng: random.Random, seed: int, *, values=None, trait=None, size=None,
                  fmt=None, tier="easy"):
    """A short list of numbers is printed; how likely is one with a given trait?"""
    name = "prob.data_set_alt1"
    _salt(rng, 7)
    size = size or rng.randint(3, 7)
    values = values or sorted(rng.sample(range(-30, 31), size))
    trait = trait or rng.choice(sorted(TRAITS))
    fmt = _fmt(name, seed, fmt)
    phrase, adj, test = TRAITS[trait]
    n = len(values)
    hits = sum(1 for v in values if test(v))
    if not 0 < hits < n:
        raise ItemError("every number, or none of them, has this property")
    listed = ", ".join(f"{v:,}".replace("-", "−") for v in values)
    word = {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}[n]
    stem = (f"{listed}\nA data set of {word} numbers is shown. If a number from this "
            f"data set is selected at random, what is the probability of selecting "
            f"{phrase}?")
    key = reduced(Q(hits, n))
    P = {"kind": "prob_data_set_alt1", "values": list(values), "trait": trait}
    rationale = (f"{hits} of the {n} numbers listed "
                 f"{'is' if hits == 1 else 'are'} {adj}, so the probability is "
                 f"{key.plain()}.")

    def val(a, b):
        return reduced(Q(a, b)) if 0 < a < b else None

    pool = [
        ("one", f"used 1 as the numerator instead of the {hits} {adj} numbers",
         val(1, n) if hits > 1 else None),
        ("complement", f"counted the {n - hits} numbers that are not {adj}",
         val(n - hits, n)),
        ("over_rest", f"divided by the {n - hits} numbers that are not {adj} instead "
                      f"of by all {n}", val(hits, n - hits)),
        ("half", f"treated {adj} and not {adj} as two equally likely outcomes",
         val(1, 2)),
    ]
    if 0 in values:
        why0, step = ZERO[trait]
        pool.append(("zero", why0, val(hits + step, n)))
    neg = [v for v in values if v < 0]
    if neg and trait in ("positive", "negative"):
        v = max(neg)                    # the negative number nearest 0
        pool.append(("minus", f"missed the minus sign on {v:,}".replace("-", "−")
                              + " and read it as a positive number",
                     val(hits + 1, n) if trait == "positive" else val(hits - 1, n)))
    if trait in ("even", "odd"):
        kept = sum(1 for v in values if v >= 0 and test(v))
        pool.append(("sign", f"skipped the negative {adj} numbers and counted only "
                             f"the others", val(kept, n) if kept != hits else None))
    if fmt == "spr":
        if not griddable(Q(hits, n)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "counting", tier, seed, stem + GRID_NOTE, Q(hits, n),
                   rationale, params=P, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "counting", tier, seed, stem, key, chosen, rng, rationale,
               params=P)


# ====================================================== prob.freq_grouped_alt3/4/5

def _grouped_pool(counts, cut, cut2, labels, unit, units, A, B):
    """The parent's named mistakes that stay below 1, and three more slips at the
    two boundaries, every one of them over counts the table prints."""
    den, num, N = sum(counts[cut:]), sum(counts[cut2:]), sum(counts)
    band = sum(counts[cut:cut2])

    def val(a, b):
        return ratio(a, b) if 0 < a < b else None

    return [
        ("joint", f"divided by all {N:,} {units} instead of by the {den:,} at or above "
                  f"{A}", val(num, N)),
        ("band", f"divided by the {band:,} {unit_word(band, unit, units)} at or above {A} "
                 f"but below {B} instead of by the {den:,} at or above {A}",
         val(num, band)),
        ("complement_in", f"counted the {units} at or above {A} but below {B} rather "
                          f"than the ones at or above {B}", val(den - num, den)),
        ("one_band", f"counted only the {labels[cut2]} interval instead of every "
                     f"interval from {B} up", val(counts[cut2], den)),
        ("lower_b", f"also counted the {labels[cut2 - 1]} interval as at or above {B}",
         val(num + counts[cut2 - 1], den) if cut2 - 1 > cut else None),
        ("late_a", f"left the {labels[cut]} interval out of the {units} at or above {A}",
         val(num, den - counts[cut]) if cut2 > cut + 1 else None),
        ("cond_all", f"found the fraction of all {N:,} {units} that are at or above {A}",
         val(den, N)),
    ]


# task 3 (2026-12-07): stands in for freq.GROUPED["presidents"] in the corrected
# sibling, whose free draws printed random counts as the real presidents' ages
CHOIR = ("Ages", "Number",
         "The table gives the number of members of a community choir whose age, in "
         "years, is within the interval listed.",
         "Of those members who are at least {a} years old, what fraction are at "
         "least {b} years old?", "member", "members")
CHOIR_TOP = 89


def freq_grouped_alt3(rng: random.Random, seed: int, *, scenario=None, start=None,
                      width=None, bands=None, counts=None, cut=None, cut2=None,
                      total_row=None, fmt=None, tier="medium"):
    """prob.freq_grouped, corrected: of those at least a, what fraction are at
    least b? A choir's ages, trees and test scores."""
    name = "prob.freq_grouped_alt3"
    _salt(rng, 7)
    key_s = scenario or rng.choice(sorted(GROUPED))
    head, chead, intro, ask, unit, units, _, title = GROUPED[key_s]
    if key_s == "presidents":
        # task 3 (2026-12-07): random counts printed as the real presidents' ages
        # are false history, so the same table is a fictional choir's ages
        head, chead, intro, ask, unit, units = CHOIR
    bands = bands or rng.randint(5, 7)
    width = width or rng.choice([5, 10])
    start = start if start is not None else rng.choice([20, 30, 40, 50, 60])
    counts = counts or [rng.randint(1, 15) for _ in range(bands)]
    if len(counts) != bands or bands < 4:
        raise ItemError("a grouped table needs at least four intervals")
    lows = [start + i * width for i in range(bands)]
    if key_s == "presidents" and lows[-1] + width - 1 > CHOIR_TOP:
        raise ItemError("the choir's ages run past what its members plausibly reach")
    labels = [f"{lo}–{lo + width - 1}" for lo in lows]
    cut = rng.randrange(1, bands - 2) if cut is None else cut
    cut2 = rng.randrange(cut + 1, bands - 1) if cut2 is None else cut2
    if not 0 <= cut < cut2 < bands:
        raise ItemError("the two cuts do not order")
    den, num, N = sum(counts[cut:]), sum(counts[cut2:]), sum(counts)
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    a, b = lows[cut], lows[cut2]
    total_row = rng.random() < 0.4 if total_row is None else total_row
    fmt = _fmt(name, seed, fmt)

    pool = _grouped_pool(counts, cut, cut2, labels, unit, units, f"{a}", f"{b}")
    stem = f"{intro} {ask.format(a=a, b=b)}"
    key = ratio(num, den)
    P = {"kind": "prob_grouped_alt3", "counts": list(counts), "cut": cut, "cut2": cut2}
    rationale = (f"{den:,} {units} are at or above {a}, and {num:,} of those are at "
                 f"or above {b}, so the fraction is {key.plain()}.")
    rows = [[head, chead]] + [[lab, f"{k:,}"] for lab, k in zip(labels, counts)]
    if total_row:
        rows.append(["Total", f"{N:,}"])
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "frequency table", tier, seed, stem + GRID_NOTE, Q(num, den),
                   rationale, params=P, table=rows, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "frequency table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=rows)


def _grouped_fix(name, kind, scenarios, salt, rng, seed, *, scenario=None, shape=None,
                 bands=None, counts=None, cut=None, cut2=None, frame=None,
                 total_row=None, fmt=None, tier="medium"):
    """prob.freq_grouped_alt1 / _alt2, corrected: the same scenarios and frames."""
    _salt(rng, salt)
    c = scenarios[scenario] if scenario else scenarios[rng.choice(sorted(scenarios))]
    start, width = shape or rng.choice(c.shapes)
    bands = bands or rng.randint(5, 7)
    counts = counts or [rng.randint(c.lo, c.hi) for _ in range(bands)]
    if len(counts) != bands or bands < 4:
        raise ItemError("a grouped table needs at least four intervals")
    lows = [start + i * width for i in range(bands)]
    if lows[-1] + width - 1 > c.top:
        raise ItemError("the intervals run past what this measurement plausibly reaches")
    labels = [f"{lo:,}–{lo + width - 1:,}" for lo in lows]
    cut = rng.randrange(1, bands - 2) if cut is None else cut
    cut2 = rng.randrange(cut + 1, bands - 1) if cut2 is None else cut2
    if not 0 <= cut < cut2 < bands:
        raise ItemError("the two cuts do not order")
    den, num, N = sum(counts[cut:]), sum(counts[cut2:]), sum(counts)
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    a, b = lows[cut], lows[cut2]
    A, B = c.lvl.format(x=f"{a:,}"), c.lvl.format(x=f"{b:,}")
    frame = frame or rng.choice(c.frames)
    total_row = rng.random() < 0.4 if total_row is None else total_row
    fmt = _fmt(name, seed, fmt)

    pool = _grouped_pool(counts, cut, cut2, labels, c.unit, c.units, A, B)
    stem = f"{c.intro.format(n=f'{N:,}')} {g_ask(c, frame, a, b)}"
    key = ratio(num, den)
    P = {"kind": kind, "counts": list(counts), "cut": cut, "cut2": cut2}
    what = "fraction" if frame == "of" else "probability"
    rationale = (f"{den:,} {c.units} are at or above {A}, and {num:,} of those are at "
                 f"or above {B}, so the {what} is {key.plain()}.")
    rows = [[c.head, c.chead]] + [[lab, f"{k:,}"] for lab, k in zip(labels, counts)]
    if total_row:
        rows.append(["Total", f"{N:,}"])
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "frequency table", tier, seed, stem + GRID_NOTE, Q(num, den),
                   rationale, params=P, table=rows, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "frequency table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=rows)


GROUPED_M1 = {**GROUPED_ALT1, **GROUPED_ALT2}


def freq_grouped_alt4(rng: random.Random, seed: int, **kw):
    """prob.freq_grouped_alt1 and _alt2, corrected: bears, runners, sunflowers,
    pumpkins, commutes, novels, flights and batteries."""
    return _grouped_fix("prob.freq_grouped_alt4", "prob_grouped_alt4", GROUPED_M1,
                        11, rng, seed, **kw)


# ============================================================ prob.freq_grouped_hard1

# the m1 scenarios whose populations plausibly run to hundreds spread fairly
# evenly over the intervals (not runners: hundreds over 80 would not be), and the
# factor that takes their per-interval counts there
HARD_SCALE = {"pumpkins": 5, "commute": 10, "flights": 4, "batteries": 10}


def freq_grouped_hard1(rng: random.Random, seed: int, *, scenario=None, shape=None,
                       bands=None, counts=None, cut=None, cut2=None, frame=None,
                       tier="hard"):
    """Of those at least a, which decimal is closest to the share at least b?

    The conditional of prob.freq_grouped asked as official 3.7 asks its
    two-way one: counts in the hundreds, no total row, and four decimals to two
    places, so the condition group has to be added up and the quotient
    estimated. The named mistakes are the siblings' pool, printed the same way.
    """
    name = "prob.freq_grouped_hard1"
    _salt(rng, 13)
    key_s = scenario or rng.choice(sorted(HARD_SCALE))
    c, m = GROUPED_M1[key_s], HARD_SCALE[key_s]
    start, width = shape or rng.choice(c.shapes)
    bands = bands or rng.randint(5, 7)
    counts = counts or [rng.randint(c.lo * m, c.hi * m) for _ in range(bands)]
    if len(counts) != bands or bands < 4:
        raise ItemError("a grouped table needs at least four intervals")
    lows = [start + i * width for i in range(bands)]
    if lows[-1] + width - 1 > c.top:
        raise ItemError("the intervals run past what this measurement plausibly reaches")
    labels = [f"{lo:,}–{lo + width - 1:,}" for lo in lows]
    cut = rng.randrange(1, bands - 2) if cut is None else cut
    cut2 = rng.randrange(cut + 1, bands - 1) if cut2 is None else cut2
    if not 0 <= cut < cut2 < bands:
        raise ItemError("the two cuts do not order")
    den, num, N = sum(counts[cut:]), sum(counts[cut2:]), sum(counts)
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    exact = Q(num, den)
    unambiguous(exact, Q(1, 100))          # never exactly halfway between two options
    a, b = lows[cut], lows[cut2]
    A, B = c.lvl.format(x=f"{a:,}"), c.lvl.format(x=f"{b:,}")
    frame = frame or rng.choice(("of", "if"))
    ha, hb = c.has_pl.format(x=f"{a:,}"), c.has_pl.format(x=f"{b:,}")
    hs = c.has_sg.format(x=f"{b:,}")
    if frame == "of":
        ask = (f"Of the {c.units} {c.rel} {ha}, which of the following is closest to "
               f"the fraction that {hb}?")
    else:
        ask = (f"If one of the {c.units} {c.rel} {ha} is selected at random, which of "
               f"the following is closest to the probability that the selected "
               f"{c.unit} {hs}?")
    stem = f"{c.intro.format(n=f'{N:,}')} {ask}"

    def dp(pair):
        return pair if pair is None else decimal(pair.coef, 2)

    pool = [(t, why, dp(v)) for t, why, v in
            _grouped_pool(counts, cut, cut2, labels, c.unit, c.units, A, B)]
    key = decimal(exact, 2)
    P = {"kind": "prob_grouped_hard1", "counts": list(counts), "cut": cut, "cut2": cut2}
    what = "fraction" if frame == "of" else "probability"
    rationale = (f"{den:,} {c.units} are at or above {A}, and {num:,} of those are at "
                 f"or above {B}, so the {what} is {num:,}/{den:,}, which is closest to "
                 f"{key.plain()}.")
    rows = [[c.head, c.chead]] + [[lab, f"{k:,}"] for lab, k in zip(labels, counts)]
    chosen = _place(name, seed, key, pool)
    item = mcq(name, "frequency table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=rows)
    _closest_ok(exact, item)
    return item


# ============================================== prob.two_way.cell_from_total_alt1

COUNT_WORDS = {3: "three", 5: "five", 7: "seven", 8: "eight"}


def cell_from_total_alt1(rng: random.Random, seed: int, *, scenario=None, cells=None,
                         hr=None, hc=None, tier="easy"):
    """The grand total is in the stem and one cell is printed as a question mark."""
    name = "prob.two_way.cell_from_total_alt1"
    _salt(rng, 7)
    c, T = setup(rng, scenario, cells)
    if "{n}" not in c.intro:
        raise ItemError("this scenario's prose never states the grand total, and "
                        "without it the missing cell cannot be recovered from the page")
    hr = rng.randrange(T.nr) if hr is None else hr
    hc = rng.randrange(T.nc) if hc is None else hc
    x, N = T.cells[hr][hc], T.total
    if x < 1:
        raise ItemError("the hidden cell must hold at least one unit")
    row, col = c.rows[hr], c.cols[hc]
    others = N - x
    shown = COUNT_WORDS.get(T.nr * T.nc - 1, T.nr * T.nc - 1)

    def val(v):
        return C(v) if v is not None and 0 < v and v != x else None

    pool = [("sum_others", f"gave the total of the {shown} cells that are printed",
             val(others))]
    if T.nr == 2:
        o = c.rows[1 - hr].label
        pool += [("minus_row", f"subtracted only the {T.row_total(1 - hr):,} in the "
                               f"{o} row from {N:,}", val(N - T.row_total(1 - hr))),
                 ("minus_cell", f"subtracted only the cell for {o} and {col.label} "
                                f"from {N:,}", val(N - T.cells[1 - hr][hc]))]
    if T.nc == 2:
        pool.append(("minus_col", f"subtracted only the {T.col_total(1 - hc):,} in the "
                                  f"{c.cols[1 - hc].label} column from {N:,}",
                     val(N - T.col_total(1 - hc))))
    pool.append(("minus_same_row", f"subtracted only the rest of the {row.label} row "
                                   f"from {N:,}", val(N - (T.row_total(hr) - x))))
    if T.nr == 2 and T.nc == 2:
        # both other margins taken away: the cell diagonally across goes twice
        d = T.cells[1 - hr][1 - hc]
        pool.append(("twice", f"subtracted both the {T.row_total(1 - hr):,} in the "
                              f"{c.rows[1 - hr].label} row and the {T.col_total(1 - hc):,} "
                              f"in the {c.cols[1 - hc].label} column from {N:,}, taking "
                              f"away the {d:,} twice",
                     val(N - T.row_total(1 - hr) - T.col_total(1 - hc))))
    # the printed cells a careless reader lands on: same column or same row first
    near = [(i, hc) for i in range(T.nr) if i != hr] + \
           [(hr, j) for j in range(T.nc) if j != hc]
    far = [(i, j) for i in range(T.nr) for j in range(T.nc)
           if i != hr and j != hc]
    for i, j in near + far:
        pool.append((f"cell{i}{j}", f"gave the printed count for {c.rows[i].label} and "
                                    f"{c.cols[j].label} instead of the missing one",
                     val(T.cells[i][j])))
    cellsn = T.nr * T.nc
    pool.append(("half", f"split the {N:,} {c.units} evenly among the {T.nc} columns",
                 val(N // T.nc) if N % T.nc == 0 else None))
    pool.append(("even", f"split the {N:,} {c.units} evenly among the {cellsn} cells of "
                         f"the table", val(N // cellsn) if N % cellsn == 0 else None))

    stem = f"{intro_of(c, T)} How many of the {col.g} {row.plural()}?"
    P = {"kind": "prob_cell_total_alt1", "scenario": c.key,
         "cells": [list(r) for r in T.cells], "hr": hr, "hc": hc}
    rationale = (f"The other cells account for {others:,} of the {N:,} {c.units}, so "
                 f"the missing cell is {N:,} − {others:,} = {x:,}.")
    table = T.printed(c, margins=False, hide=(hr, hc), mark="?")
    # one printed count at most: three of them would leave the key the only
    # number on the page that is not already in the table
    printed = [t for t, _, _ in pool if t.startswith("cell")]
    clash = [("half", "even")] + list(itertools.combinations(printed, 2))
    chosen = _place(name, seed, C(x), pool, conflicts=clash, prob=False)
    return mcq(name, "two-way table", tier, seed, stem, C(x), chosen, rng, rationale,
               params=P, table=table)


# ======================================================= prob.two_way.joint_alt1

# two-way scenarios whose table is a fact about the real world (official 3.1 prints
# the real counts); a free draw makes up its cells, so it never uses them
REAL_WORLD = ("taxes",)


def joint_alt1(rng: random.Random, seed: int, *, scenario=None, cells=None, ri=None,
               cj=None, surface=None, places=None, margins=None, fmt=None,
               tier="medium"):
    """P(this row and this column): one cell, over every unit in the table."""
    name = "prob.two_way.joint_alt1"
    _salt(rng, 7)
    c, T = setup(rng, scenario, cells)
    if scenario is None and c.key in REAL_WORLD:
        # task 3 (2026-12-07): random cells printed as the real US states are false
        raise ItemError(f"the {c.key} table describes the real world, so a free draw "
                        f"of its cells would print false data")
    margins, fmt = free(rng, margins, _fmt(name, seed, fmt))
    if c.condition_axis:
        raise ItemError(f"the {c.key} table is not a plain cross-classification of "
                        f"its units, so a joint probability off it means nothing")
    ri = rng.randrange(T.nr) if ri is None else ri
    cj = rng.randrange(T.nc) if cj is None else cj
    row, col = c.rows[ri], c.cols[cj]
    ev = Event(rows=row.idx, cols=col.idx)
    surface, places = grid_exact(fmt, surface or rng.choice(TW_SURFACES), places)
    num, N = T.count(ev), T.total
    if not 0 < num < N:
        raise ItemError("a probability of 0 or 1 is not what this question asks")
    guard_surface(num, N, surface, places, False)
    rt, ct = T.row_total(ri), T.col_total(cj)

    def val(a, b):
        return tw_render(a, b, surface, places) if 0 < a < b else None

    pool = [
        ("over_row", f"divided by the number of {row.g} instead of by all {N:,} "
                     f"{c.units}", val(num, rt)),
        ("over_col", f"divided by the number of {col.g} instead of by all {N:,} "
                     f"{c.units}", val(num, ct)),
        ("row", f"used the number of {row.g}, ignoring the second condition",
         val(rt, N)),
        ("col", f"used the number of {col.g}, ignoring the first condition", val(ct, N)),
        ("union", f"found the probability of {row.n} or {col.n} rather than both",
         val(rt + ct - num, N)),
        ("sum", f"added the two totals without subtracting the {c.units} counted twice",
         val(rt + ct, N)),
        ("not", f"found the probability of the complement, the {N - num:,} {c.units} "
                f"outside that cell", val(N - num, N)),
    ]
    # a neighbouring cell (same row or same column) before the one diagonally across
    near = [(ri, j) for j in range(T.nc) if j != cj] + \
           [(i, cj) for i in range(T.nr) if i != ri]
    far = [(i, j) for i in range(T.nr) for j in range(T.nc) if i != ri and j != cj]
    for i, j in near + far:
        pool.append((f"cell{i}{j}", f"read the cell for {c.rows[i].label} and "
                                    f"{c.cols[j].label} instead",
                     val(T.cells[i][j], N)))

    conj = c.join if ("not" in row.p.split()) != ("not" in col.p.split()) else "and"
    ask = f"what is the probability that {c.subject} {row.p} {conj} {col.p}?"
    stem = f"{intro_of(c, T)} {sentence(c.select.format(n=f'{T.total:,}'), ask)}"
    key = tw_render(num, N, surface, places)
    P = params_of("prob_joint_alt1", c, T, ev, Event(), surface, places)
    rationale = (f"{num:,} of the {N:,} {c.units} {row.plural()} and "
                 f"{col.plural()}, so the probability is {key.plain()}.")
    table = T.printed(c, margins=margins)
    if fmt == "spr":
        if not griddable(Q(num, N)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, N),
                   rationale, params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=table)
