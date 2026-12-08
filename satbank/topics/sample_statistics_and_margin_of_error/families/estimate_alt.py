"""New situations for the five scaling templates in `estimate.py` (wave m1).

Each `_alt1` is its parent's mathematics, tier and named wrong answers in
other settings and other sentence shapes. The generators are copies of the
parents' bodies over their own scenario tables, so nothing here can move
what an existing template makes; the parents' helpers `_pick`, `_spread` and
`_band` are called unchanged.

* `sstat.scale_count_alt1`      k of n, scaled to a population of N (easy)
* `sstat.scale_group_alt1`      one group's percent, scaled to g groups (hard)
* `sstat.scale_range_alt1`      the mean of five units, scaled, as a range (easy)
* `sstat.scale_two_way_alt1`    a two-way table scaled to N, grid-in (medium)
* `sstat.scale_frequency_alt1`  a frequency table, differenced and scaled (hard)

Two reading conventions the option checker relies on, kept in every stem:
the scale-count stems print exactly three numbers, the scale-group stems
print the group size, the percent and the number of groups last, and the
table stems print the sample size first.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, assemble, gridin_mistakes
from ..values import Num, dec, grid, q, snap, tidy, unambiguous
from .estimate import Kit, _band, _pick, _spread

__all__ = ["scale_count_alt", "scale_group_alt", "scale_range_alt",
           "scale_two_way_alt", "scale_frequency_alt", "SCALE_ALT", "GROUP_ALT",
           "RANGE_ALT", "TWO_WAY_ALT", "FREQ_ALT"]

SKILL = "sample statistics and margin of error"


def _share(rng: random.Random, n: int, kpct: tuple, lo: int, hi: int) -> int:
    """A count in a sample of n that is kpct=(lo%, hi%) of it, a share that is
    realistic for the situation, kept inside [lo, hi]."""
    a = max(lo, -(-n * kpct[0] // 100))
    b = min(hi, n * kpct[1] // 100)
    if a > b:
        raise ItemError("this sample has no count in the realistic range")
    return rng.randint(a, b)


# ------------------------------------------------------- k of n, scaled up

# n is drawn from n=(lo, hi) in steps of nstep, and N = n x m with m drawn
# from m=(lo, hi), so the scaled count is always a whole number; k is a
# kpct=(lo, hi) percent share of n, realistic for the situation
SCALE_ALT = {
    "bicycle": Kit(
        key="bicycle",
        stem="A high school has {N} students. In a random sample of {n} of the "
             "students, {k} said they ride a bicycle to school at least once a "
             "week. Based on the sample, which of the following is the best "
             "estimate of the number of students at the high school who ride a "
             "bicycle to school at least once a week?",
        ranges=dict(n=(40, 80), nstep=10, m=(15, 40), kpct=(5, 40)),
        extra=dict(polled="in the sample")),
    "tomato": Kit(
        key="tomato",
        stem="A farmer planted {N} tomato plants. To check for a leaf disease, "
             "the farmer inspected {n} of the plants, chosen at random, and found "
             "the disease on {k} of them. About how many of the farmer's tomato "
             "plants would be expected to have the disease?",
        ranges=dict(n=(20, 60), nstep=5, m=(20, 60), kpct=(5, 40)),
        extra=dict(polled="inspected")),
    "donations": Kit(
        key="donations",
        stem="During one month, a blood bank collected {N} donations. A lab "
             "tested a random sample of {n} of the donations, and {k} of the "
             "tested donations were type O. Based on these results, which of the "
             "following is the best estimate of the number of type O donations "
             "the blood bank collected that month?",
        ranges=dict(n=(40, 100), nstep=10, m=(10, 30), kpct=(30, 55)),
        extra=dict(polled="tested")),
    "jersey": Kit(
        key="jersey",
        stem="Of the {N} fans at a basketball game, {n} were chosen at random "
             "and asked whether they own a team jersey, and {k} of them said "
             "yes. Which of the following is the best estimate of the number of "
             "fans at the game who own a team jersey?",
        ranges=dict(n=(40, 100), nstep=10, m=(50, 180), kpct=(15, 60)),
        extra=dict(polled="asked")),
    "bolts": Kit(
        key="bolts",
        stem="An engineer selects {n} bolts at random from a shipment of {N} "
             "bolts and finds that {k} of the selected bolts are too short to "
             "use. Based on this sample, about how many bolts in the shipment "
             "are too short to use?",
        ranges=dict(n=(20, 60), nstep=5, m=(40, 150), kpct=(3, 25)),
        extra=dict(polled="selected")),
    "compost": Kit(
        key="compost",
        stem="A neighborhood association surveyed {n} randomly chosen "
             "households out of the {N} households in the neighborhood. If {k} "
             "of the surveyed households said they compost food scraps, about "
             "how many households in the neighborhood would be expected to "
             "compost food scraps?",
        ranges=dict(n=(20, 60), nstep=5, m=(10, 40), kpct=(15, 60)),
        extra=dict(polled="surveyed")),
    "festival": Kit(
        key="festival",
        stem="A theater sold {N} tickets for a summer festival. When {n} ticket "
             "buyers chosen at random were asked how they had heard about the "
             "festival, {k} of them said from a radio advertisement. Based on "
             "these responses, which of the following best estimates the number "
             "of ticket buyers who heard about the festival from a radio "
             "advertisement?",
        ranges=dict(n=(40, 100), nstep=10, m=(20, 80), kpct=(10, 50)),
        extra=dict(polled="asked")),
    # the next two are worded as Bluebook practice tests 5 (m1.10) and 11
    # (m1.10) print them, and `bluebook.py` encodes those items with them
    "employees": Kit(
        key="employees",
        stem="Scott selected {n} employees at random from all {N} employees at "
             "a company. He found that {k} of the employees in this sample are "
             "enrolled in exactly three professional development courses this "
             "year. Based on Scott's findings, which of the following is the "
             "best estimate of the number of employees at the company who are "
             "enrolled in exactly three professional development courses this "
             "year?",
        ranges=dict(n=(20, 40), nstep=5, m=(10, 30), kpct=(30, 85)),
        extra=dict(polled="selected")),
    "cable": Kit(
        key="cable",
        stem="A cable provider wanted to know how many of its {N} customers "
             "would be interested in a new service plan. The provider selected "
             "{n} customers at random and asked each customer whether the "
             "customer would be interested in the new plan. Of those surveyed, "
             "{k} said they would be interested. Which of the following is the "
             "best estimate of the total number of customers who would be "
             "interested in the new service plan?",
        ranges=dict(n=(100, 400), nstep=50, m=(50, 150), kpct=(2, 15)),
        extra=dict(polled="surveyed")),
}


_FILLER = "near-miss arithmetic slip"
_WHOLE = ("gave the whole population instead of estimating the part of it "
          "that has the trait")


def scale_count_alt(rng: random.Random, seed: int, *, ctx=None, N=None, n=None,
                    k=None, wrongs=None, tier="easy") -> Item:
    """`k` of `n` in the sample; estimate the count in a population of `N`."""
    kit = SCALE_ALT[ctx] if ctx is not None else SCALE_ALT[rng.choice(sorted(SCALE_ALT))]
    r = kit.ranges
    n = int(n) if n is not None else rng.randrange(r["n"][0], r["n"][1] + 1, r["nstep"])
    N = int(N) if N is not None else n * rng.randint(*r["m"])
    k = int(k) if k is not None else _share(rng, n, r["kpct"], 1, n - 1)
    if not 0 < k < n or n >= N:
        raise ItemError("the sample is a proper part of the population")
    base = Q(N)
    rate = Q(k, n)
    key = base * rate
    exact = key
    if key.denominator != 1:
        raise ItemError("the estimate has to be a whole number of units")

    pool = {
        "sample_count": ("gave the number in the sample rather than an estimate "
                         "for the whole population", Q(k)),
        "unpolled": ("applied the sample's rate only to the members who were not "
                     f"{kit.extra['polled']}", (base - n) * rate),
        "rate_as_count": ("read the sample's percent as a number of units",
                          100 * rate),
        "times_n": ("multiplied the count in the sample by the size of the "
                    "sample instead of scaling it to the population", Q(k * n)),
        "tenth_rate": (f"read the sample as {k} out of 10 rather than {k} out "
                       f"of {n}", base * Q(k, 10)),
        "n_as_percent": ("read the size of the sample as a percent of the "
                         "population", base * Q(n, 100)),
        "complement": ("estimated the units that did not have the trait",
                       base * Q(n - k, n)),
        # named by Bluebook items only; a free draw never offers them
        "sample_complement": ("gave the number in the sample without the trait "
                              "rather than an estimate for the population",
                              Q(n - k)),
        "not_selected": (f"gave the number of members who were not "
                         f"{kit.extra['polled']} for the sample", Q(N - n)),
        "pop_minus_count": ("subtracted the count in the sample from the "
                            "population instead of scaling it", Q(N - k)),
        "dropped_zero": ("dropped a zero from the size of the sample, which "
                         "makes the estimate ten times too large", key * 10),
        "added_zero": ("added a zero to the size of the sample, which makes "
                       "the estimate a tenth of what it should be", key / 10),
    }
    pool = {a: (w, v if (v is not None and q(v).denominator == 1 and q(v) > 0
                         and q(v) < Q(N) and abs(q(v) - key) * 10 >= key)
                else None) for a, (w, v) in pool.items()}
    order = ["sample_count", "unpolled", "rate_as_count", "times_n",
             "tenth_rate", "n_as_percent", "complement"]
    mistakes = _pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng)
    # task 5 (meeting 2026-12-07): when the pool runs short, `assemble`'s
    # near-miss can land on the population printed in the stem; that option
    # is the whole population, and its name says so
    reasons = [_WHOLE if r == _FILLER and q(c.replace(",", "")) == N else r
               for c, r in zip(choices, reasons)]

    vals = [q(c.replace(",", "")) for c in choices]
    best = min(vals, key=lambda v: abs(v - exact))
    if sum(1 for v in vals if abs(v - exact) == abs(best - exact)) != 1 or best != key:
        raise ItemError("the keyed option is not the one closest to the estimate")
    # the estimate here is always a whole number, so nothing rounds. A page
    # College Board printed may hold two wrong answers close together
    # (Bluebook t5.m1.10 prints 380 and 384), so a draw that names its wrong
    # answers only needs the key clear of each; a free draw keeps the
    # parent's rule that all four options stand apart
    if wrongs is None:
        _spread(vals)
    else:
        for v in vals:
            if v != key:
                _spread([key, v])

    stem = tidy(kit.stem.format(N=f"{N:,}", n=f"{n:,}", k=f"{k:,}"))
    why = f"{k} of {n} is {rate}, so the estimate for {N:,} is {dec(key, 0)}."
    P = dict(kind="sstat.scale_count_alt1", ctx=kit.key, N=N, n=n, k=k,
             base=str(base), choices=list(choices))
    return Item("sstat.scale_count_alt1", SKILL, tier, seed, stem, "mcq", Num(key),
                letter, why, choices, reasons, latex, params=P)


# ------------------------------------------- one group, scaled to many groups

# every stem prints the group size (once or twice), the percent followed by
# the word "percent", and the number of groups as its last number
GROUP_ALT = {
    "apples": Kit(
        key="apples",
        stem="A farmer inspected all {n} apples in one crate from this year's "
             "harvest and found that {pct} percent of them had bruises. Each "
             "crate from the harvest holds {n} apples. If the apples in the "
             "inspected crate are representative of the harvest and the harvest "
             "filled {g} crates, which of the following best estimates the "
             "number of apples in the harvest that have no bruises?",
        ranges=dict(n=(30, 48), g=(200, 1500), gstep=50, kpct=(5, 35)),
        extra=dict(who="apples", rel="that", whole="the apples in the harvest",
                   trait="have bruises", asked="have no bruises")),
    "clinic": Kit(
        key="clinic",
        stem="A clinic saw {n} patients on one day, and {pct} percent of those "
             "patients arrived late for their appointments. The clinic sees an "
             "average of {n} patients a day. If that day is representative of "
             "the clinic's days and the clinic is open {g} days a year, which of "
             "the following best estimates the number of patients in a year who "
             "arrive on time for their appointments?",
        ranges=dict(n=(30, 64), g=(240, 310), gstep=10, kpct=(5, 30)),
        extra=dict(who="patients", whole="the patients seen in a year",
                   trait="arrive late", asked="arrive on time")),
    "flight": Kit(
        key="flight",
        stem="An airline asked every passenger on one of its flights whether "
             "they had checked a bag. Of the {n} passengers, {pct} percent said "
             "yes. The airline's flights carry an average of {n} passengers. If "
             "the passengers on that flight are representative of the airline's "
             "passengers and the airline operates {g} flights each week, which "
             "of the following best estimates the number of the airline's "
             "passengers each week who do not check a bag?",
        ranges=dict(n=(120, 190), g=(300, 2000), gstep=50, kpct=(20, 80)),
        extra=dict(who="passengers", whole="the airline's weekly passengers",
                   trait="check a bag", asked="do not check a bag")),
    "dorm": Kit(
        key="dorm",
        stem="A university housing office surveyed the {n} students living on "
             "one floor of a residence hall, and {pct} percent of them reported "
             "that they own a car. Each floor of the university's residence "
             "halls houses {n} students on average. If the surveyed floor is "
             "representative and the residence halls have {g} floors in all, "
             "which of the following best estimates the number of students "
             "living in the residence halls who do not own a car?",
        ranges=dict(n=(24, 40), g=(40, 200), gstep=10, kpct=(10, 60)),
        extra=dict(who="students", whole="the students in the residence halls",
                   trait="own a car", asked="do not own a car")),
    "theater": Kit(
        key="theater",
        stem="At one performance of a play, a theater asked all {n} audience "
             "members how they bought their tickets, and {pct} percent said they "
             "bought them online. The theater's average audience is {n} people. "
             "If that audience is representative of the theater's audiences and "
             "the theater gives {g} performances in a season, which of the "
             "following best estimates the number of audience members in a "
             "season who do not buy their tickets online?",
        ranges=dict(n=(120, 300), g=(40, 200), gstep=10, kpct=(30, 85)),
        extra=dict(who="audience members", whole="the season's audience members",
                   trait="buy their tickets online",
                   asked="do not buy their tickets online")),
    "soccer": Kit(
        key="soccer",
        stem="Of the {n} players on one team in a youth soccer league, {pct} "
             "percent said that they also play basketball. The league's teams "
             "have {n} players on average. If the surveyed team is "
             "representative of the league and the league has {g} teams, which "
             "of the following best estimates the number of players in the "
             "league who do not play basketball?",
        ranges=dict(n=(14, 22), g=(100, 600), gstep=10, kpct=(15, 60)),
        extra=dict(who="players", whole="the league's players",
                   trait="play basketball", asked="do not play basketball")),
    "boards": Kit(
        key="boards",
        stem="A quality inspector examined all {n} circuit boards in one shipping "
             "box and found that {pct} percent of them had a scratch on the "
             "casing. Each box holds {n} boards. If the inspected box is "
             "representative of the factory's output and the factory shipped "
             "{g} boxes last month, which of the following best estimates the "
             "number of boards shipped last month that have no scratch?",
        ranges=dict(n=(40, 60), g=(100, 900), gstep=20, kpct=(10, 30)),
        extra=dict(who="boards", rel="that", whole="the boards shipped last month",
                   trait="have a scratch", asked="have no scratch")),
}


def scale_group_alt(rng: random.Random, seed: int, *, ctx=None, n=None, k=None,
                    g=None, wrongs=None, tier="hard") -> Item:
    """One group of `n` reports `k` with the trait; `g` such groups in all.

    The percent is printed to a tenth, as in the parent, and the draw is
    refused when it lands on a half-tenth or a whole number.
    """
    kit = GROUP_ALT[ctx] if ctx is not None else GROUP_ALT[rng.choice(sorted(GROUP_ALT))]
    r = kit.ranges
    n = int(n) if n is not None else rng.randrange(r["n"][0] + r["n"][0] % 2,
                                                   r["n"][1] + 1, 2)
    k = int(k) if k is not None else _share(rng, n, r["kpct"], 2, n - 2)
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
    pool = {
        "reported_group": (f"estimated the {kit.extra['who']} "
                           f"{kit.extra.get('rel', 'who')} "
                           f"{kit.extra['trait']}, the group the question "
                           f"leaves out", Q(k * g)),
        "all_units": (f"gave all of {kit.extra['whole']} without using "
                      f"the survey at all", Q(total)),
        "half": ("assumed the group splits evenly and took half of the total",
                 Q(total, 2)),
    }
    pool = {a: (w, v if v is not None and q(v).denominator == 1 and q(v) > 0
                else None) for a, (w, v) in pool.items()}
    order = ["reported_group", "half", "all_units"]
    mistakes = _pick(pool, order, wrongs)
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng)
    _spread([q(c.replace(",", "")) for c in choices])
    stem = tidy(kit.stem.format(n=n, pct=dec(pct, 1), g=f"{g:,}"))
    why = (f"{dec(pct, 1)} percent of {n} is {k} {kit.extra['who']}, so {n - k} "
           f"of the {n} {kit.extra['asked']}, and {n - k} x {g:,} = "
           f"{dec(key, 0)}.")
    P = dict(kind="sstat.scale_group_alt1", ctx=kit.key, n=n, k=k, g=g,
             pct=str(pct), choices=list(choices))
    return Item("sstat.scale_group_alt1", SKILL, tier, seed, stem, "mcq", Num(key),
                letter, why, choices, reasons, latex, params=P)


# ------------------------------------------- the mean of a few units, scaled

# T is the stem's first number; the five counts are printed as "a, b, c, d,
# and e"; width is the width of every printed range
RANGE_ALT = {
    "stadium": Kit(
        key="stadium",
        stem="A stadium has {T} sections of seats. To estimate the number of "
             "empty seats at a game, an usher randomly selects {j} of the "
             "sections and counts the empty seats in each. The numbers of empty "
             "seats in the sample sections are {vals}. Based on the mean of the "
             "sample, which of the following ranges contains the best estimate "
             "for the number of empty seats in the stadium?",
        ranges=dict(T=(80, 200), j=(5, 5), v=(20, 70)),
        extra=dict(width=500)),
    "frogs": Kit(
        key="frogs",
        stem="To estimate the number of frogs in a wetland, a biologist divides "
             "the wetland into {T} plots of equal area, chooses {j} of the plots "
             "at random, and counts the frogs in each. The numbers of frogs in "
             "the sample plots are {vals}. Based on the mean of the sample, "
             "which of the following ranges contains the best estimate for the "
             "number of frogs in the wetland?",
        ranges=dict(T=(150, 400), j=(5, 5), v=(12, 48)),
        extra=dict(width=500)),
    "buses": Kit(
        key="buses",
        stem="A school district runs {T} buses each morning. A transportation "
             "manager chooses {j} of the buses at random and counts the students "
             "on each one. The numbers of students on the sample buses are "
             "{vals}. Based on the mean of the sample, which of the following "
             "ranges contains the best estimate for the number of students who "
             "ride the district's buses each morning?",
        ranges=dict(T=(80, 240), j=(5, 5), v=(20, 60)),
        extra=dict(width=500)),
    "beach": Kit(
        key="beach",
        stem="A beach is divided into {T} sections of equal length. To estimate "
             "the number of plastic bottles on the beach, volunteers choose {j} "
             "sections at random and count the bottles in each section. The "
             "numbers of bottles in the sample sections are {vals}. Based on "
             "the mean of the sample, which of the following ranges contains "
             "the best estimate for the number of plastic bottles on the entire "
             "beach?",
        ranges=dict(T=(100, 300), j=(5, 5), v=(10, 50)),
        extra=dict(width=500)),
    "vineyard": Kit(
        key="vineyard",
        stem="A vineyard has {T} rows of grapevines. To estimate the size of the "
             "harvest, a grower randomly selects {j} rows and counts the bunches "
             "of grapes in each row. The numbers of bunches in the sample rows "
             "are {vals}. Based on the mean of the sample, which of the "
             "following ranges contains the best estimate for the number of "
             "bunches of grapes in the vineyard?",
        ranges=dict(T=(120, 300), j=(5, 5), v=(150, 400)),
        extra=dict(width=5000)),
    "soup": Kit(
        key="soup",
        stem="A warehouse stores {T} pallets of canned soup. To estimate the "
             "number of cans in the warehouse, a worker randomly selects {j} "
             "pallets and counts the cans on each. The numbers of cans on the "
             "sample pallets are {vals}. Based on the mean of the sample, which "
             "of the following ranges contains the best estimate for the number "
             "of cans of soup in the warehouse?",
        ranges=dict(T=(100, 300), j=(5, 5), v=(180, 360)),
        extra=dict(width=5000)),
    "hotels": Kit(
        key="hotels",
        stem="On one night, a hotel chain wants to estimate how many guests are "
             "staying at its {T} hotels. A manager selects {j} of the hotels at "
             "random and records the number of guests at each. The numbers of "
             "guests at the sample hotels are {vals}. Based on the mean of the "
             "sample, which of the following ranges contains the best estimate "
             "for the number of guests staying at the chain's hotels that night?",
        ranges=dict(T=(100, 300), j=(5, 5), v=(80, 240)),
        extra=dict(width=5000)),
}


def scale_range_alt(rng: random.Random, seed: int, *, ctx=None, T=None, vals=None,
                    wrongs=None, tier="easy") -> Item:
    """The sample mean scaled to the whole, answered by a range."""
    kit = RANGE_ALT[ctx] if ctx is not None else RANGE_ALT[rng.choice(sorted(RANGE_ALT))]
    r, width = kit.ranges, kit.extra["width"]
    T = int(T) if T is not None else rng.randint(*r["T"])
    j = r["j"][0]
    if vals is None:
        vals = sorted(rng.randint(*r["v"]) for _ in range(j))
        rng.shuffle(vals)
    vals = [int(v) for v in vals]
    if len(vals) != j or len(set(vals)) != j:
        raise ItemError(f"the sample is {j} different units")
    s = sorted(vals)
    mean = Q(sum(vals), j)
    stats = {
        "mean": (None, mean * T),
        "median": ("used the middle value of the sample instead of its mean",
                   Q(s[j // 2]) * T),
        "low": ("used the smallest count in the sample instead of its mean",
                Q(s[0]) * T),
        "high": ("used the largest count in the sample instead of its mean",
                 Q(s[-1]) * T),
        "total": ("scaled the total of the sample rather than its mean",
                  Q(sum(vals)) * T // j * j),
    }
    order = ["low", "median", "high", "total"]
    names = list(wrongs if wrongs is not None else order)
    bands = {"mean": _band(stats["mean"][1], width)}
    for nm in names:
        if nm not in stats or nm == "mean":
            raise ItemError(f"no sample summary named {nm!r}")
        bands[nm] = _band(stats[nm][1], width)
    picked = ["mean"] + names[:3]
    if len(picked) != 4 or len({bands[p] for p in picked}) != 4:
        raise ItemError("two of the printed ranges are the same range")
    inside = [p for p in picked
              if bands[p][0] <= stats["mean"][1] <= bands[p][1]]
    if inside != ["mean"]:
        raise ItemError("the sample mean falls in more than one printed range")

    rows = sorted(picked, key=lambda p: bands[p][0])
    # four ranges that overlap read as a misprint, even when the estimate
    # sits in only one of them; they may touch, as official item 1.3's do
    if any(bands[x][1] > bands[y][0] for x, y in zip(rows, rows[1:])):
        raise ItemError("two of the printed ranges overlap")
    choices = [f"{dec(bands[p][0], 0)} to {dec(bands[p][1], 0)}" for p in rows]
    reasons = ["" if p == "mean" else stats[p][0] for p in rows]
    letter = "ABCD"[rows.index("mean")]
    if len(set(choices)) != 4:
        raise ItemError("two options print the same range")
    listed = ", ".join(str(v) for v in vals[:-1]) + f", and {vals[-1]}"
    stem = tidy(kit.stem.format(T=f"{T:,}", j=j, vals=listed))
    why = (f"The mean of the sample is {dec(mean, 2)}, so the estimate is "
           f"{dec(mean, 2)} x {T:,} = {dec(stats['mean'][1], 0)}.")
    P = dict(kind="sstat.scale_range_alt1", ctx=kit.key, T=T, vals=list(vals),
             width=width, choices=list(choices))
    return Item("sstat.scale_range_alt1", SKILL, tier, seed, stem, "mcq",
                Num(stats["mean"][1]), letter, why, choices, reasons,
                list(choices), params=P)


# ----------------------------------------------- a two-way table, gridded in

# the sample size is the stem's first number; exactly one column heading
# appears in the stem, and it is the column asked about
TWO_WAY_ALT = {
    "robotics": Kit(
        key="robotics",
        stem="A random sample of {n} students at a high school were asked "
             "whether they would join a new robotics club. The results, sorted "
             "by grade level, are shown in the table below. The high school has "
             "{N} students. Based on the table, what is the best estimate of the "
             "number of students at the high school who would join the robotics "
             "club?",
        ranges=dict(N=(1200, 3000), Nstep=50, cell=(10, 160)),
        extra=dict(corner="", cols=("Would join the robotics club",
                                    "Would not join the robotics club"),
                   rows=("Grades 9 and 10", "Grades 11 and 12"), focus=0)),
    "flu": Kit(
        key="flu",
        stem="A clinic surveyed {n} of its patients, chosen at random, about "
             "whether they had received a flu shot this season. The table below "
             "shows the responses by age group. If the clinic has {N} patients, "
             "what is the best estimate of the number of the clinic's patients "
             "who received a flu shot this season?",
        ranges=dict(N=(4000, 15000), Nstep=250, cell=(20, 200)),
        extra=dict(corner="", cols=("Received a flu shot",
                                    "Did not receive a flu shot"),
                   rows=("Under age 50", "Age 50 and over"), focus=0)),
    "corn": Kit(
        key="corn",
        stem="In a random sample of {n} farms in a county, each farmer was asked "
             "which crop, corn or soybeans, they will plant more of next year. "
             "The table below shows the responses by farm size. There are {N} "
             "farms in the county. Based on the table, what is the best estimate "
             "of the number of farms in the county that plan to plant more "
             "soybeans?",
        ranges=dict(N=(1500, 4000), Nstep=50, cell=(10, 120)),
        extra=dict(corner="", cols=("Plan to plant more corn",
                                    "Plan to plant more soybeans"),
                   rows=("Small farms", "Large farms"), focus=1)),
    "stadium": Kit(
        key="stadium",
        stem="At a baseball game, {n} fans chosen at random were asked whether "
             "they bought food at the stadium. The table below shows the "
             "responses by seating area. If {N} fans attended the game, what is "
             "the best estimate of the number of fans at the game who bought "
             "food at the stadium?",
        ranges=dict(N=(15000, 45000), Nstep=500, cell=(20, 200)),
        extra=dict(corner="", cols=("Bought food at the stadium",
                                    "Did not buy food at the stadium"),
                   rows=("Lower deck", "Upper deck"), focus=0)),
    "hotel": Kit(
        key="hotel",
        stem="A hotel chain sent a survey to {n} guests chosen at random from "
             "the guests who stayed at its hotels last month, and every guest "
             "answered. Each guest was asked whether they would stay with the "
             "chain again, and the answers are sorted by the reason for the trip "
             "in the table below. The chain had {N} guests last month. Based on "
             "the table, what is the best estimate of the number of last month's "
             "guests who would stay again?",
        ranges=dict(N=(20000, 80000), Nstep=1000, cell=(20, 220)),
        extra=dict(corner="", cols=("Would stay again", "Would not stay again"),
                   rows=("Business trip", "Leisure trip"), focus=0)),
    "dogpark": Kit(
        key="dogpark",
        stem="A city's parks department asked a random sample of {n} residents "
             "whether they support or oppose building a new dog park. The table "
             "below shows the responses by neighborhood. The city has {N} "
             "residents. Based on the table, what is the best estimate of the "
             "number of the city's residents who oppose the dog park?",
        ranges=dict(N=(20000, 90000), Nstep=1000, cell=(20, 150)),
        extra=dict(corner="", cols=("Support the dog park", "Oppose the dog park"),
                   rows=("North side", "South side", "East side"), focus=1)),
    "museum": Kit(
        key="museum",
        stem="To plan its ticket sales, an art museum asked {n} randomly "
             "selected visitors how they bought their tickets. The table below "
             "sorts their answers by membership. If the museum had {N} visitors "
             "last year, what is the best estimate of the number of last year's "
             "visitors who bought a ticket online?",
        ranges=dict(N=(50000, 200000), Nstep=5000, cell=(20, 220)),
        extra=dict(corner="", cols=("Bought a ticket online",
                                    "Bought a ticket at the door"),
                   rows=("Members", "Nonmembers"), focus=0)),
}


def scale_two_way_alt(rng: random.Random, seed: int, *, ctx=None, N=None,
                      counts=None, tier="medium") -> Item:
    """A two-way table of a sample, scaled to the population. Grid-in."""
    kit = TWO_WAY_ALT[ctx] if ctx is not None else \
        TWO_WAY_ALT[rng.choice(sorted(TWO_WAY_ALT))]
    e, r = kit.extra, kit.ranges
    if counts is None:
        counts = [[rng.randint(*r["cell"]) for _ in e["cols"]] for _ in e["rows"]]
    counts = [[int(c) for c in row] for row in counts]
    n = sum(sum(row) for row in counts)
    col = sum(row[e["focus"]] for row in counts)
    if not 0 < col < n:
        raise ItemError("the column has to be a proper part of the sample")
    N = int(N) if N is not None else rng.randrange(r["N"][0], r["N"][1] + 1, r["Nstep"])
    if N <= 2 * n:
        raise ItemError("the population is well beyond the sample")
    key = unambiguous(Q(N * col, n), 1)
    table = [[e["corner"]] + list(e["cols"])]
    for name, row in zip(e["rows"], counts):
        table.append([name] + [f"{c:,}" for c in row])
    stem = tidy(kit.stem.format(n=f"{n:,}", N=f"{N:,}"))
    why = (f"{col:,} of the {n:,} in the sample answered "
           f"{e['cols'][e['focus']].lower()}, and {col:,}/{n:,} of {N:,} is "
           f"{dec(key, 0)}.")
    P = dict(kind="sstat.scale_two_way_alt1", ctx=kit.key, N=N, counts=counts,
             focus=e["focus"])
    return Item("sstat.scale_two_way_alt1", SKILL, tier, seed, stem, "spr",
                Num(key), grid(key), why, table=table, params=P,
                spr_mistakes=gridin_mistakes(Num(key), [
                    Mis("reported the count in the sample instead of scaling to the population",
                        Num(col)),
                    Mis("scaled the other response column instead of the asked-for column",
                        Num(snap(Q(N * (n - col), n), 1))),
                    Mis("scaled only the population outside the sample",
                        Num(snap(Q((N - n) * col, n), 1))),
                ]))


# ------------------------------------- a frequency table, differenced, gridded

# the sample size is the stem's first number, the population is the number
# before "million" or "thousand", and "and the number of" splits the two
# groups being differenced; each row's name appears once, in its own half
FREQ_ALT = {
    "soccer": Kit(
        key="soccer",
        stem="A sports network asked {n} randomly selected adults in a country "
             "how often they watch professional soccer. The table above "
             "summarizes their answers. The country had an adult population of "
             "{P} million at the time of the survey. Based on the sample, what "
             "is the best estimate, in millions, of the difference between the "
             "number of adults in the country who watch professional soccer "
             "weekly or monthly and the number of adults who watch it rarely or "
             "never? (Round your answer to the nearest whole number.)",
        ranges=dict(P=(40, 200), Pstep=5, f=(30, 240)),
        extra=dict(title="How Often Adults Watch Professional Soccer",
                   head=("Response", "Frequency"),
                   rows=("Weekly", "Monthly", "Rarely", "Never"),
                   plus=(0, 1), minus=(2, 3))),
    "harvest": Kit(
        key="harvest",
        stem="An agricultural agency surveyed {n} farmers chosen at random from "
             "a region and asked how they expect this year's harvest to compare "
             "with last year's. The responses are shown in the table above. The "
             "region has {P} thousand farmers. Using the survey, what is the "
             "best estimate, in thousands, of the difference between the number "
             "of farmers in the region who expect a much better or somewhat "
             "better harvest and the number of farmers who expect a somewhat "
             "worse or much worse harvest? (Round your answer to the nearest "
             "whole number.)",
        ranges=dict(P=(40, 120), Pstep=5, f=(25, 200)),
        extra=dict(title="Expected Harvest Compared with Last Year",
                   head=("Response", "Frequency"),
                   rows=("Much better", "Somewhat better", "Somewhat worse",
                         "Much worse"),
                   plus=(0, 1), minus=(2, 3))),
    "tourism": Kit(
        key="tourism",
        stem="A tourism board asked {n} randomly selected visitors to a country "
             "how likely they are to visit the country again. The table above "
             "shows the results. If {P} million people visited the country that "
             "year, what is the best estimate, in millions, of the difference "
             "between the number of that year's visitors who are very likely or "
             "somewhat likely to visit again and the number of those who are "
             "somewhat unlikely or very unlikely to visit again? (Round your "
             "answer to the nearest whole number.)",
        ranges=dict(P=(40, 90), Pstep=5, f=(30, 220)),
        extra=dict(title="Likelihood of Visiting Again",
                   head=("Response", "Frequency"),
                   rows=("Very likely", "Somewhat likely", "Somewhat unlikely",
                         "Very unlikely"),
                   plus=(0, 1), minus=(2, 3))),
    "transit": Kit(
        key="transit",
        stem="To plan changes to its bus service, a city surveyed {n} of its "
             "residents, selected at random, about how satisfied they are with "
             "public transit. The results are summarized in the table above. "
             "The city has {P} thousand residents. Based on the survey, what is "
             "the best estimate, in thousands, of the difference between the "
             "number of the city's residents who are very satisfied or somewhat "
             "satisfied and the number of those who are somewhat dissatisfied or "
             "very dissatisfied? (Round your answer to the nearest whole number.)",
        ranges=dict(P=(100, 900), Pstep=25, f=(25, 220)),
        extra=dict(title="Satisfaction with Public Transit",
                   head=("Response", "Frequency"),
                   rows=("Very satisfied", "Somewhat satisfied",
                         "Somewhat dissatisfied", "Very dissatisfied"),
                   plus=(0, 1), minus=(2, 3))),
    "reading": Kit(
        key="reading",
        stem="In a survey, a school district asked {n} randomly chosen students "
             "how often they read for fun. The table above gives the frequency "
             "of each response. The district has {P} thousand students. Based "
             "on the responses, what is the best estimate, in thousands, of the "
             "difference between the number of students in the district who "
             "read for fun daily or weekly and the number of those who read for "
             "fun rarely or never? (Round your answer to the nearest whole "
             "number.)",
        ranges=dict(P=(40, 160), Pstep=5, f=(25, 200)),
        extra=dict(title="How Often Students Read for Fun",
                   head=("Response", "Frequency"),
                   rows=("Daily", "Weekly", "Rarely", "Never"),
                   plus=(0, 1), minus=(2, 3))),
    "breakfast": Kit(
        key="breakfast",
        stem="Researchers asked {n} randomly selected adults in a country how "
             "often they eat breakfast, and the table above lists the responses. "
             "When the study was done, the country's adult population was {P} "
             "million. Based on the study, what is the best estimate, in "
             "millions, of the difference between the number of adults in the "
             "country who eat breakfast every day or most days and the number of "
             "those who eat breakfast some days or never? (Round your answer to "
             "the nearest whole number.)",
        ranges=dict(P=(40, 200), Pstep=5, f=(30, 240)),
        extra=dict(title="How Often Adults Eat Breakfast",
                   head=("Response", "Frequency"),
                   rows=("Every day", "Most days", "Some days", "Never"),
                   plus=(0, 1), minus=(2, 3))),
    "recycling": Kit(
        key="recycling",
        stem="A county asked {n} randomly chosen residents how often they "
             "recycle glass, and the table above shows the responses. The "
             "county has {P} thousand residents. Based on the sample, what is "
             "the best estimate, in thousands, of the difference between the "
             "number of residents who recycle glass always or usually and the "
             "number of those who recycle glass seldom or never? (Round your "
             "answer to the nearest whole number.)",
        ranges=dict(P=(40, 400), Pstep=10, f=(25, 220)),
        extra=dict(title="How Often Residents Recycle Glass",
                   head=("Response", "Frequency"),
                   rows=("Always", "Usually", "Seldom", "Never"),
                   plus=(0, 1), minus=(2, 3))),
}


def scale_frequency_alt(rng: random.Random, seed: int, *, ctx=None, P=None,
                        freq=None, tier="hard") -> Item:
    """A frequency table, two groups differenced and scaled. Grid-in."""
    kit = FREQ_ALT[ctx] if ctx is not None else FREQ_ALT[rng.choice(sorted(FREQ_ALT))]
    e, r = kit.extra, kit.ranges
    if freq is None:
        freq = [rng.randint(*r["f"]) for _ in e["rows"]]
    freq = [int(f) for f in freq]
    if len(freq) != len(e["rows"]) or any(f <= 0 for f in freq):
        raise ItemError("every response in the table has a positive frequency")
    n = sum(freq)
    plus = sum(freq[i] for i in e["plus"])
    minus = sum(freq[i] for i in e["minus"])
    if plus <= minus or 8 * (plus - minus) < n:
        raise ItemError("the two groups are too close for the difference the "
                        "stem asks for to survive being scaled and rounded")
    P = int(P) if P is not None else rng.randrange(r["P"][0], r["P"][1] + 1, r["Pstep"])
    key = unambiguous(Q((plus - minus) * P, n), 1)
    if key < 5:
        raise ItemError("the estimate is too small to be worth rounding to a "
                        "whole number")
    table = [list(e["head"])] + [[name, f"{f:,}"] for name, f in zip(e["rows"], freq)]
    stem = tidy(kit.stem.format(n=f"{n:,}", P=f"{P:,}"))
    why = (f"{plus:,} of the {n:,} responses are on one side and {minus:,} on the "
           f"other, a difference of {plus - minus:,}, and "
           f"{plus - minus:,}/{n:,} of {P:,} rounds to {dec(key, 0)}.")
    P_ = dict(kind="sstat.scale_frequency_alt1", ctx=kit.key, P=P, freq=list(freq),
              plus=list(e["plus"]), minus=list(e["minus"]))
    return Item("sstat.scale_frequency_alt1", SKILL, tier, seed, stem, "spr",
                Num(key), grid(key), why, table=table, params=P_,
                spr_mistakes=gridin_mistakes(Num(key), [
                    Mis("scaled only the first group of responses, without subtracting the second",
                        Num(snap(Q(P * plus, n), 1))),
                    Mis("scaled only the second group of responses, without finding the difference",
                        Num(snap(Q(P * minus, n), 1))),
                    Mis("reported the difference in the sample without scaling it",
                        Num(plus - minus)),
                    Mis("added the two response groups instead of subtracting them", Num(P)),
                ]))
