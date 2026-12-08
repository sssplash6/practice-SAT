"""New situations for four sentence templates (wave m1).

* `sstat.interpret_table_alt1`  the estimate read off a two-way table (hard)
* `sstat.subgroup_claim_alt1`   a percent measured on one kind of unit (medium)
* `sstat.count_claim_alt1`      a scaled-up count, estimated or certain (medium)
* `sstat.margin_size_alt1`      why one of two margins is larger (hard)

Each is its parent's reasoning, tier and named wrong answers in other
scenarios. The first two run the parents' own machinery (`_pick_specs`,
`_pool`, `_assemble`, `catalogue`, `study.supported`) over the scenes in
`world_alt.py`, so which sentence is right is still decided by the study and
never written down. The last two carry their own scenario tables and copy the
parents' bodies, calling `count_specs`, `supported` and `assemble_text`
unchanged.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q
from math import ceil, floor, gcd
from types import SimpleNamespace

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..study import Study, supported
from ..values import Q as _Q
from ..values import dec, q, tidy, unambiguous
from ..world_alt import SUBGROUP_SCENES_ALT, TABLE_SCENES_ALT
from .interpret import _assemble, _draw_numbers, _pick_specs, _pool

__all__ = ["interpret_table_alt", "subgroup_claim_alt", "count_claim_alt",
           "margin_size_alt", "COUNT_ALT", "DESIGNS_ALT"]

SKILL = "sample statistics and margin of error"


# ------------------------------------------------- the estimate read off a table

def interpret_table_alt(rng: random.Random, seed: int, *, ctx=None, counts=None,
                        moe=None, options=None, tier="hard") -> Item:
    """`interpret_table` over the scenes of `TABLE_SCENES_ALT`."""
    sc = TABLE_SCENES_ALT[ctx] if ctx is not None else \
        TABLE_SCENES_ALT[rng.choice(sorted(TABLE_SCENES_ALT))]
    rows = sc.extra["rows"]
    if counts is None:
        counts = [[rng.randrange(60, 200) for _ in sc.extra["cols"]] for _ in rows]
    counts = [[int(c) for c in row] for row in counts]
    if len(counts) != len(rows) or any(len(r) != len(sc.extra["cols"]) for r in counts):
        raise ItemError("the table's shape does not match the scene")
    rtot = [sum(r) for r in counts]
    ctot = [sum(counts[i][j] for i in range(len(counts)))
            for j in range(len(counts[0]))]
    n = sum(rtot)
    hit = rtot[sc.extra["focus"]]
    if not 0 < hit < n:
        raise ItemError("the focus row has to be a proper part of the sample")
    est = unambiguous(_Q(100 * hit, n), 1)
    if moe is None:
        m0, m1 = sc.mrange
        k = rng.randint(0, int((q(m1) - q(m0)) / sc.mstep))
        moe = q(m0) + k * sc.mstep
    moe = q(moe)
    if moe <= 0 or est - moe <= 0 or est + moe >= 100:
        raise ItemError("the interval has to sit inside 0% and 100%")

    table = [[sc.extra["corner"]] + list(sc.extra["cols"]) + ["Total"]]
    for name, row, tot in zip(rows, counts, rtot):
        table.append([name] + [f"{c:,}" for c in row] + [f"{tot:,}"])
    table.append(["Total"] + [f"{c:,}" for c in ctot] + [f"{n:,}"])

    st = Study(sc.quantity, est, moe, n=n, random=True)
    stem = tidy(" ".join([sc.draw.format(n=f"{n:,}"),
                          sc.report.format(est=sc.one(est), moe=sc.one(moe)),
                          sc.ask]))
    specs = options if options is not None else _pick_specs(sc, st, rng, _pool(sc, st))
    return _assemble(sc, st, rng, specs, "sstat.interpret_table_alt1", tier, seed,
                     stem, table=table,
                     extra_params=dict(counts=counts, focus=sc.extra["focus"]))


# ---------------------------------------- a statistic measured on a subgroup

def subgroup_claim_alt(rng: random.Random, seed: int, *, ctx=None, n=None, est=None,
                       options=None, tier="medium") -> Item:
    """`subgroup_claim` over the scenes of `SUBGROUP_SCENES_ALT`."""
    sc = SUBGROUP_SCENES_ALT[ctx] if ctx is not None else \
        SUBGROUP_SCENES_ALT[rng.choice(sorted(SUBGROUP_SCENES_ALT))]
    n, est, _ = _draw_numbers(sc, rng, n, est, 1)
    if not 0 < est < 100:
        raise ItemError("a percent of the subgroup, strictly between 0 and 100")
    if (n * est) % 100:
        raise ItemError("the reported percent has to be a whole number of units")
    st = Study(sc.quantity, est, None, n=n, random=True)
    stem = tidy(" ".join([sc.draw.format(n=f"{n:,}"),
                          sc.report.format(n=f"{n:,}", est=sc.one(est)),
                          sc.ask]))
    pool = ["approx_frame", "approx_wider", "point_exact", "point",
            "greater_est", "less_est"]
    if "wider_claims" in sc.extra:
        pool += ["wider_majority", "wider_mean"]
    specs = options if options is not None else _pick_specs(sc, st, rng, pool)
    item = _assemble(sc, st, rng, specs, "sstat.subgroup_claim_alt1", tier, seed,
                     stem)
    if "wider_majority" in specs:
        # the parent's reason says this sentence also changes the measurement,
        # which none of these scenes do: each majority sentence keeps the
        # sample's trait (or its opposite) and only widens the group
        text = sc.extra["wider_claims"]["majority"]
        why = (f"made a claim about the majority of {sc.extra['wider_all']}, "
               f"when the sample reports a percent only for {sc.members}")
        item.reasons = [why if (c == text and r) else r
                        for c, r in zip(item.choices, item.reasons)]
    return item


# ------------------------------------------- an estimated count, exact or not

# `stem` takes {n}, {k} and {size} and prints no other number; `must` and
# `best` take {v}. n is drawn from n=(lo, hi, step) and the population from
# size=(lo, hi) as a multiple of whatever keeps both counts whole; k is a
# kpct=(lo, hi) percent share of n, realistic for the situation.
COUNT_ALT = {
    "packages": dict(
        stem="A delivery company delivered {size} packages last week. A manager "
             "checked {n} of those packages, selected at random, and found that "
             "{k} of them had arrived late. Which of the following is the most "
             "appropriate conclusion?",
        must="Exactly {v} of the packages delivered last week must have arrived "
             "late.",
        best="The best estimate for the number of packages delivered last week "
             "that arrived late is {v}.",
        members="packages", n=(40, 200, 20), size=(1000, 20000),
        kpct=(5, 25)),
    "lunch": dict(
        stem="Of the {size} students at a middle school, {n} were selected at "
             "random and asked whether they usually bring lunch from home, and "
             "{k} of the selected students said yes. Based on this sample, "
             "which of the following conclusions is most appropriate?",
        must="Exactly {v} students at the middle school must usually bring "
             "lunch from home.",
        best="The best estimate for the number of students at the middle school "
             "who usually bring lunch from home is {v}.",
        members="students", n=(40, 120, 10), size=(400, 1500),
        kpct=(20, 60)),
    "disease": dict(
        stem="A forester examined {n} trees chosen at random from the {size} "
             "trees on a plantation and found signs of disease on {k} of them. "
             "Which of the following is the most appropriate conclusion about "
             "the trees on the plantation?",
        must="Exactly {v} trees on the plantation must have signs of disease.",
        best="The best estimate for the number of trees on the plantation with "
             "signs of disease is {v}.",
        members="trees", n=(40, 200, 20), size=(2000, 30000),
        kpct=(5, 30)),
    "marathon": dict(
        stem="In a random sample of {n} of the {size} runners who finished a "
             "city marathon, {k} were running their first marathon. Which of "
             "the following is the most appropriate conclusion?",
        must="Exactly {v} of the runners who finished the marathon must have "
             "been running their first marathon.",
        best="The best estimate for the number of runners who finished the "
             "marathon and were running their first marathon is {v}.",
        members="runners", n=(50, 250, 25), size=(2000, 30000),
        kpct=(15, 45)),
    "exhibit": dict(
        stem="A museum had {size} visitors in May. When {n} of the May visitors, "
             "chosen at random, were asked how they had heard about a new "
             "exhibit, {k} of them said they had seen an advertisement on a "
             "bus. Which of the following is the most appropriate conclusion "
             "about the museum's May visitors?",
        must="Exactly {v} of the museum's May visitors must have seen the "
             "advertisement on a bus.",
        best="The best estimate for the number of the museum's May visitors who "
             "saw the advertisement on a bus is {v}.",
        members="visitors", n=(40, 200, 20), size=(3000, 40000),
        kpct=(10, 40)),
    "bags": dict(
        stem="Airport staff weighed {n} bags chosen at random from the {size} "
             "bags checked at the airport on Monday, and {k} of the weighed bags "
             "were over the weight limit. Which of the following is the most "
             "appropriate conclusion about the bags checked on Monday?",
        must="Exactly {v} of the bags checked on Monday must have been over the "
             "weight limit.",
        best="The best estimate for the number of bags checked on Monday that "
             "were over the weight limit is {v}.",
        members="bags", n=(50, 250, 25), size=(4000, 40000),
        kpct=(3, 15)),
    "blood": dict(
        stem="A blood bank received {size} donations this month. A lab tested "
             "{n} of the donations, selected at random, and found that {k} of "
             "the tested donations were type O. Which of the following is the "
             "most appropriate conclusion?",
        must="Exactly {v} of this month's donations must have been type O.",
        best="The best estimate for the number of this month's donations that "
             "were type O is {v}.",
        members="donations", n=(40, 160, 20), size=(1000, 12000),
        kpct=(30, 50)),
}


def _lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)


def count_claim_alt(rng: random.Random, seed: int, *, ctx=None, n=None, k=None,
                    size=None, options=None, tier="medium") -> Item:
    """`count_claim` over the scenarios of `COUNT_ALT`.

    The population is drawn as a multiple of the step that keeps both the
    scaled-up count (size x k / n) and the divided-instead slip (size / k)
    whole, so the draw is not thrown away for a fraction.
    """
    from ..count_claims import count_specs
    key_ = ctx if ctx is not None else rng.choice(sorted(COUNT_ALT))
    c = COUNT_ALT[key_]
    lo, hi, step = c["n"]
    n = int(n) if n is not None else rng.randrange(lo, hi + 1, step)
    if k is None:
        a = max(2, -(-n * c["kpct"][0] // 100))
        b = min(n - 1, n * c["kpct"][1] // 100)
        if a > b:
            raise ItemError("this sample has no count in the realistic range")
        k = rng.randint(a, b)
    k = int(k)
    if size is None:
        unit = _lcm(k, n // gcd(n, k))
        s0, s1 = c["size"]
        first, last = -(-s0 // unit), s1 // unit
        if first > last:
            raise ItemError("no population in range keeps both counts whole")
        size = unit * rng.randint(first, last)
    size = int(size)
    if not 0 < k < n or size <= n:
        raise ItemError("the sample is a proper part of the population")
    st = Study("proportion", _Q(k, n), None, n=n, random=True, size=size)
    stem = tidy(c["stem"].format(n=f"{n:,}", k=f"{k:,}", size=f"{size:,}"))
    right = _Q(size * k, n)
    if right.denominator != 1:
        raise ItemError("the scaled-up count has to be a whole number of units")
    other = _Q(size, k)
    if other.denominator != 1 or other == right:
        raise ItemError("the divided-instead-of-multiplied slip is not a whole number")

    # the two fields `count_specs` reads off a scene
    sc = SimpleNamespace(members=c["members"],
                         extra=dict(must=c["must"], best=c["best"]))
    specs, printed = count_specs(sc, st, right, other, options)
    good = [p for p in printed if supported(st, p.claim)]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the printed statements are supported")
    key = good[0]
    wrong = [Mis(p.why, p.text) for p in printed if p is not key]
    choices, reasons, letter = assemble_text(key.text, wrong, rng)
    P = dict(kind="sstat.count_claim_alt1", scene=key_, quantity="proportion",
             estimate=str(_Q(k, n)), margin=None, n=n, random=True, size=size,
             k=k, texts=list(choices), specs=list(specs))
    why = (f"The sample is {k:,} of {n:,}, so the best estimate for the "
           f"population of {size:,} is {int(right):,}. One sample estimates that "
           f"count; it cannot make it certain.")
    return Item("sstat.count_claim_alt1", SKILL, tier, seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), params=P)


# --------------------------------------------- why one margin is bigger

# `label` heads the table's first column and names a sample in the stem and
# the options. `stat` is (lo, hi, step) for the statistic, `moe` the same for
# the margin; `stat_places` and `places` are how the statistic and the margin
# print, and `suffix` is "%" or "".
DESIGNS_ALT = {
    "stadium_poll": dict(
        label="Poll", names=("A", "B"), thing="voters",
        stem="Two polling firms each surveyed a random sample of likely voters in "
             "the same city about a proposed new stadium, and both firms "
             "calculated their margins of error using the same method. The "
             "results are shown in the table above. Which of the following is "
             "the most appropriate reason that the margin of error for poll {a} "
             "is {cmp} than the margin of error for poll {b}?",
        head=("Poll", "Percent in favor", "Margin of error"),
        stat=(Q(35), Q(65), Q(1)), moe=(Q(1, 2), Q(6), Q(1, 10)), places=1,
        stat_places=0, suffix="%",
        reasons=dict(
            higher_pct="Poll {a} found a higher percent of voters in favor.",
            lower_pct="Poll {a} found a lower percent of voters in favor.",
            fewer_lost="Poll {a} had fewer voters who refused to answer.",
            confidence="Poll {a} was reported at a higher level of confidence.")),
    "commute": dict(
        label="Sample", names=("X", "Y"), thing="commuters",
        stem="A transportation researcher selected two random samples of "
             "commuters from the same city and used each sample to estimate the "
             "mean commute time, in minutes, for the city's commuters. The "
             "margin of error for each estimate was calculated using the same "
             "method. Based on "
             "the table above, which of the following is the most appropriate "
             "reason that the margin of error for sample {a} is {cmp} than the "
             "margin of error for sample {b}?",
        head=("Sample", "Mean commute time (minutes)", "Margin of error (minutes)"),
        stat=(Q(22), Q(48), Q(1, 2)), moe=(Q(1, 2), Q(5), Q(1, 10)), places=1,
        stat_places=1, suffix="",
        reasons=dict(
            higher_pct="Sample {a} had a higher mean commute time.",
            lower_pct="Sample {a} had a lower mean commute time.",
            fewer_lost="Sample {a} had fewer commuters who did not report a time.",
            confidence="Sample {a} was reported at a higher level of confidence.")),
    "sleep": dict(
        label="Group", names=("1", "2"), thing="students",
        stem="Researchers studying the sleep of students at a university chose "
             "two random groups of the university's students and estimated the "
             "mean number of hours of sleep per night for each group. The groups "
             "were chosen from the same population, and the margin of error for "
             "each group's estimate was calculated using the same method. Which of the following is "
             "the most appropriate reason that the margin of error for group {a} "
             "is {cmp} than the margin of error for group {b}?",
        head=("Group", "Mean hours of sleep", "Margin of error (hours)"),
        stat=(Q(6), Q(8), Q(1, 10)), moe=(Q(1, 10), Q(9, 10), Q(1, 10)), places=1,
        stat_places=1, suffix="",
        reasons=dict(
            higher_pct="Group {a} reported more hours of sleep on average.",
            lower_pct="Group {a} reported fewer hours of sleep on average.",
            fewer_lost="Group {a} had fewer students who did not answer.",
            confidence="Group {a} was reported at a higher level of confidence.")),
    "wheat": dict(
        label="Sample", names=("R", "S"), thing="fields",
        stem="An agricultural agency took two random samples of the wheat fields "
             "in one state to estimate the percent of the state's wheat fields "
             "affected by a plant disease, and it used the same method to "
             "calculate each margin of error. The results are given in the "
             "table above. Which of the following is the most appropriate reason "
             "that the margin of error for sample {a} is {cmp} than the margin "
             "of error for sample {b}?",
        head=("Sample", "Percent of fields affected", "Margin of error"),
        stat=(Q(8), Q(40), Q(1)), moe=(Q(1, 2), Q(5), Q(1, 10)), places=1,
        stat_places=0, suffix="%",
        reasons=dict(
            higher_pct="Sample {a} found a higher percent of affected fields.",
            lower_pct="Sample {a} found a lower percent of affected fields.",
            fewer_lost="Sample {a} had fewer fields that could not be inspected.",
            confidence="Sample {a} was reported at a higher level of confidence.")),
    "game_times": dict(
        label="Survey", names=("A", "B"), thing="responses",
        stem="A sports team ran two surveys about a proposed change to its game "
             "times. Each survey went to a random sample of the team's "
             "season-ticket holders, and the margins of error were calculated "
             "using the same method. Based on the table above, which of the "
             "following is the most appropriate reason that the margin of error "
             "for survey {a} is {cmp} than the margin of error for survey {b}?",
        head=("Survey", "Percent who favor the change", "Margin of error"),
        stat=(Q(30), Q(70), Q(1)), moe=(Q(1, 2), Q(7), Q(1, 10)), places=1,
        stat_places=0, suffix="%",
        reasons=dict(
            higher_pct="Survey {a} found a higher percent in favor of the change.",
            lower_pct="Survey {a} found a lower percent in favor of the change.",
            fewer_lost="Survey {a} had fewer incomplete responses.",
            confidence="Survey {a} was reported at a higher level of confidence.")),
    "batteries": dict(
        label="Sample", names=("C", "D"), thing="batteries",
        stem="An engineer tested two random samples of batteries from the same "
             "production line and estimated the mean battery life, in hours, "
             "from each sample. The margin of error for each estimate was "
             "calculated using the same method. Which of the following is the most appropriate reason "
             "that the margin of error for sample {a} is {cmp} than the margin "
             "of error for sample {b}?",
        head=("Sample", "Mean battery life (hours)", "Margin of error (hours)"),
        stat=(Q(20), Q(60), Q(1, 2)), moe=(Q(3, 10), Q(3), Q(1, 10)), places=1,
        stat_places=1, suffix="",
        reasons=dict(
            higher_pct="Sample {a} had a longer mean battery life.",
            lower_pct="Sample {a} had a shorter mean battery life.",
            fewer_lost="Sample {a} had fewer batteries that failed to start.",
            confidence="Sample {a} was reported at a higher level of confidence.")),
    "library_hours": dict(
        label="Survey", names=("P", "Q"), thing="residents",
        stem="To learn whether residents want the public library to stay open "
             "later, a city council paid for two surveys. Each survey asked a "
             "random sample of the city's adult residents, and the margins of "
             "error were calculated using the same method. According to the "
             "table above, which of the following is the most appropriate reason "
             "that the margin of error for survey {a} is {cmp} than the margin "
             "of error for survey {b}?",
        head=("Survey", "Percent who want later hours", "Margin of error"),
        stat=(Q(40), Q(75), Q(1)), moe=(Q(1, 2), Q(6), Q(1, 10)), places=1,
        stat_places=0, suffix="%",
        reasons=dict(
            higher_pct="Survey {a} found a higher percent who want later hours.",
            lower_pct="Survey {a} found a lower percent who want later hours.",
            fewer_lost="Survey {a} had fewer residents who did not respond.",
            confidence="Survey {a} was reported at a higher level of confidence.")),
    "heart_rate": dict(
        label="Sample", names=("J", "K"), thing="adults",
        stem="In a health study, the resting heart rates of two random samples "
             "of adults from the same town were measured, and each sample was "
             "used to estimate the mean resting heart rate, in beats per minute, "
             "of the town's adults. The margin of error for each estimate was "
             "calculated using the same method. Which of the following is the most appropriate "
             "reason that the margin of error for sample {a} is {cmp} than the "
             "margin of error for sample {b}?",
        head=("Sample", "Mean heart rate (beats per minute)",
              "Margin of error (beats per minute)"),
        stat=(Q(62), Q(80), Q(1, 2)), moe=(Q(1, 2), Q(4), Q(1, 10)), places=1,
        stat_places=1, suffix="",
        reasons=dict(
            higher_pct="Sample {a} had a higher mean heart rate.",
            lower_pct="Sample {a} had a lower mean heart rate.",
            fewer_lost="Sample {a} had fewer adults whose heart rate could not "
                       "be measured.",
            confidence="Sample {a} was reported at a higher level of confidence.")),
}

# the size reasons are worded the same way in every scenario; the reader
# and the audit both parse "<Label> <name> had a smaller|larger sample size."
SIZE_REASONS = dict(
    smaller_n="{L} {a} had a smaller sample size.",
    larger_n="{L} {a} had a larger sample size.",
    same_n="{L} {a} and {l} {b} had the same sample size.",
)
SIZE_RULE = {"smaller_n": 1, "larger_n": -1, "same_n": 0}


def _step_draw(rng: random.Random, spec: tuple) -> Q:
    lo, hi, step = spec
    return lo + rng.randint(0, int((hi - lo) / step)) * step


def margin_size_alt(rng: random.Random, seed: int, *, ctx=None, stats=None,
                    moes=None, wrongs=None, tier="hard") -> Item:
    """Two samples of the same population; why is one margin bigger?

    The parent's rule: with the method and the population fixed by the stem,
    only the sample size is left free, and the margin falls as it grows. The
    stem's comparison is read off the two printed margins.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(DESIGNS_ALT))
    e = DESIGNS_ALT[key_]
    if moes is None:
        ma, mb = _step_draw(rng, e["moe"]), _step_draw(rng, e["moe"])
    else:
        ma, mb = (q(v) for v in moes)
    if stats is None:
        # two random samples of one population land near each other: the
        # second estimate is drawn so that the two intervals overlap
        lo, hi, step = e["stat"]
        pa = _step_draw(rng, e["stat"])
        k0 = ceil((max(lo, pa - ma - mb) - lo) / step)
        k1 = floor((min(hi, pa + ma + mb) - lo) / step)
        pb = lo + rng.randint(k0, k1) * step
    else:
        pa, pb = (q(v) for v in stats)
    if ma == mb:
        raise ItemError("the item is about a difference between the two margins")
    if pa == pb:
        raise ItemError("two samples reporting the same value read as a misprint")
    for m, p in ((ma, pa), (mb, pb)):
        if m <= 0 or p - m <= 0 or (e["suffix"] == "%" and p + m >= 100):
            raise ItemError("each interval has to sit inside its possible values")

    a, b = e["names"]
    L, places, suf = e["label"], e["places"], e["suffix"]
    cmp_word = "greater" if ma > mb else "less"
    table = [list(e["head"]),
             [a, f"{dec(pa, e['stat_places'])}{suf}", f"{dec(ma, places)}{suf}"],
             [b, f"{dec(pb, e['stat_places'])}{suf}", f"{dec(mb, places)}{suf}"]]
    stem = tidy(e["stem"].format(a=a, b=b, cmp=cmp_word))

    texts = {nm: t.format(L=L, l=L.lower(), a=a, b=b)
             for nm, t in SIZE_REASONS.items()}
    texts.update({nm: t.format(a=a, b=b) for nm, t in e["reasons"].items()})
    whys = {
        "smaller_n": "inverted the relationship: a smaller sample gives a wider "
                     "margin of error, not a narrower one",
        "larger_n": "inverted the relationship: a larger sample gives a narrower "
                    "margin of error, not a wider one",
        "same_n": "read two different margins as coming from samples of the same "
                  "size, when the size is the only thing the stem leaves free",
        "higher_pct": "read the margin off the statistic, when the stem fixes the "
                      "method and leaves only the sample size free",
        "lower_pct": "read the margin off the statistic, when the stem fixes the "
                     "method and leaves only the sample size free",
        "fewer_lost": f"looked for the difference in the {e['thing']} that were "
                      f"lost rather than in the size of the sample",
        "confidence": "reached for the confidence level, which does widen an "
                      "interval but which the stem has already fixed",
    }
    sign = 1 if ma > mb else -1
    good = [nm for nm in texts if SIZE_RULE.get(nm) == sign]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the reasons hold for these two margins")
    key = good[0]
    bad = [nm for nm in texts if nm != key]
    if wrongs is not None:
        for w in wrongs:
            if w == key:
                raise ItemError(f"{w!r} is the reason these margins give; it "
                                f"cannot be printed as a wrong answer")
            if w not in texts:
                raise ItemError(f"no reason named {w!r}")
        bad = list(wrongs)
    else:
        rng.shuffle(bad)
        bad = bad[:3]
    choices, reasons, letter = assemble_text(
        texts[key], [Mis(whys[nm], texts[nm]) for nm in bad], rng)
    if len(set(choices)) != 4:
        raise ItemError("two options print the same reason")
    bigger, smaller = (a, b) if ma > mb else (b, a)
    why = (f"The two margins were found the same way from the same population, "
           f"so the only thing that can differ is the size of the sample. "
           f"{L} {bigger} has the wider margin, so {L.lower()} {bigger} is the "
           f"smaller sample and {L.lower()} {smaller} is the larger one.")
    P = dict(kind="sstat.margin_size_alt1", ctx=key_, label=L, pa=str(pa),
             pb=str(pb), ma=str(ma), mb=str(mb), names=[a, b],
             texts=list(choices))
    return Item("sstat.margin_size_alt1", SKILL, tier, seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), table=table,
                params=P)
