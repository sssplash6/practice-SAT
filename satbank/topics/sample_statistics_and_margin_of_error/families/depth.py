"""Wave m2, work item D: more medium and hard kinds for this topic.

Five templates, each its own `kind`, each with its own scenario tables (no
pool, list or dict here is shared with an older template, so nothing an older
template draws can move).

Medium (two steps, or one translation):

* `sstat.interpret_mean_med1` -- `interpret_mean` with one step added: the
  page prints the sample's values rather than its mean, so the student finds
  the mean first and then reads the margin of error around it. Options are
  the statements of official item 2.2 (all individuals, most individuals
  exactly, no individual below) plus two that the extra step invites: the
  interval centred on the median, and half the margin on each side.
* `sstat.margin_lower_grid_med1` -- `margin_lower_grid` with one step added:
  the lower end of the interval of plausible **counts**, estimate minus
  margin and then scaled to the population (official items 2.4 and 2.7).
* `sstat.count_interval` -- a new kind: the page prints k of n, not the
  percent, so the student finds the sample percent first and then the
  interval of plausible values (official item 1.1's first step, then the
  interval statements of 1.4, 2.3 and 2.8).

Hard (more steps, or one key insight):

* `sstat.plausible_count_hard1` -- `plausible_count`'s range form, asked
  about the **other** group: the estimate is for the eggs that are cracked
  and r counts the eggs that are not, so the interval is turned around before
  it is scaled (official item 2.4, with the complement step of 3.4).
* `sstat.count_interval_hard1` -- `count_interval` carried through to a
  count: k of n gives the percent, the margin gives the interval, the stated
  population turns it into counts, and one printed count lies inside
  (official item 2.7, from raw counts as in 1.1).

As everywhere in this topic, nothing here writes down which option is right.
Each statement is built as a `Claim` and `study.supported` decides it; each
count is tested against the study's interval. A draw where that does not
leave exactly one option standing is refused.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, assemble_text, gridin_mistakes
from ..study import Band, Claim, Only, Outside, Study, supported
from ..values import Num, dec, places_needed, q, tidy

__all__ = ["interpret_mean_med1", "margin_lower_grid_med1", "count_interval",
           "plausible_count_hard1", "count_interval_hard1",
           "MEAN_DATA", "LOWER_COUNT", "COUNT_INTERVAL", "COUNT_INTERVAL_POP",
           "COMPLEMENT_RANGE"]

SKILL = "sample statistics and margin of error"


def _d(v) -> str:
    """A number at the fewest decimals that print it exactly, with commas."""
    v = q(v)
    return dec(v, places_needed(v))


def _pc(v) -> str:
    return _d(v) + "%"


# A margin of error printed next to a sample size has to be one that sample
# could carry. Official items 1.4, 2.3 and 2.7 print the 95% margin of their
# own n (5.5% for 38% of 300, 3.41% for 32% of 720, 3% for 35% of 1,000).
# The confidence level is never stated, so any margin from a 90% one to a
# 99% one is allowed: 1.645 to 2.576 standard errors for a percent, and for
# a mean of 5 or 6 values from 1.645 standard errors to the 95% t margin
# (2.776 standard errors at 5 values, 2.571 at 6).
_Z90, _Z99 = Q(1645, 1000), Q(2576, 1000)
_T95 = {5: Q(2776, 1000), 6: Q(2571, 1000)}


def _pct_margins(p: Q, n: int) -> list[int]:
    """Whole-percent margins a random sample of n with sample percent p fits."""
    var = q(p) * (100 - q(p)) / n                # squared standard error, %²
    return [m for m in range(1, 50) if _Z90 ** 2 * var <= m * m <= _Z99 ** 2 * var]


def _mean_margins(vals: list[Q], step: Q) -> list[Q]:
    """Margins on the values' grid that a sample of these values fits."""
    n = len(vals)
    mu = sum(vals) / n
    var = sum((v - mu) ** 2 for v in vals) / (n - 1) / n    # squared standard error
    top = _T95[n]
    out, g = [], step
    while g * g <= top ** 2 * var:
        if _Z90 ** 2 * var <= g * g:
            out.append(g)
        g += step
    return out


# =============================================== interpret_mean_med1

# stem takes {n}, {vals} (the printed list) and {m} (the margin with its
# unit). mean is drawn on a grid of `step` from (lo, hi), each value within
# `spread` of it; the margin on the same grid, from what these values allow
# (`_mean_margins`).
# all_ / most_ / none_ word the three statements about individuals.
MEAN_DATA = {
    "trail": dict(
        stem="A park ranger asked {n} visitors, selected at random, how far "
             "they hiked on a trail one day. Their distances, in miles, were "
             "{vals}. The mean of these distances is used to estimate the mean "
             "distance hiked by all visitors on the trail that day, with an "
             "associated margin of error of {m}. Which of the following is the "
             "most appropriate conclusion?",
        mean_np="the mean distance hiked by all visitors on the trail that day",
        all_="It is likely that all visitors on the trail that day hiked "
             "between {lo} and {hi}.",
        most_="It is likely that most visitors on the trail that day hiked "
              "exactly {v}.",
        none_="It is not possible that any visitor on the trail that day hiked "
              "less than {v}.",
        unit=("mile", "miles"), step=Q(1, 10), mean=(Q(25, 10), Q(65, 10)),
        spread=Q(15, 10), n=(5, 6)),
    "tomatoes": dict(
        stem="A farmer weighed {n} tomatoes selected at random from one day's "
             "harvest. The weights, in grams, were {vals}. Using the mean of "
             "these weights, the farmer estimated the mean weight of all "
             "tomatoes in that day's harvest, with an associated margin of "
             "error of {m}. Which of the following is the most appropriate "
             "conclusion about the harvest?",
        mean_np="the mean weight of all tomatoes in that day's harvest",
        all_="It is likely that all tomatoes in that day's harvest weigh "
             "between {lo} and {hi}.",
        most_="It is likely that most tomatoes in that day's harvest weigh "
              "exactly {v}.",
        none_="It is not possible that any tomato in that day's harvest weighs "
              "less than {v}.",
        unit=("gram", "grams"), step=Q(1), mean=(Q(110), Q(180)),
        spread=Q(24), n=(5, 6)),
    "sleep": dict(
        stem="For a health study, {n} students at a high school were selected "
             "at random and asked how many hours they slept last night. The "
             "responses, in hours, were {vals}. The mean of the responses gives "
             "an estimate of the mean number of hours slept last night by all "
             "students at the school, with an associated margin of error of "
             "{m}. Based on these data, which of the following is the best "
             "conclusion?",
        mean_np="the mean number of hours slept last night by all students at "
                "the school",
        all_="It is likely that all students at the school slept between {lo} "
             "and {hi} last night.",
        most_="It is likely that most students at the school slept exactly {v} "
              "last night.",
        none_="It is not possible that any student at the school slept less "
              "than {v} last night.",
        unit=("hour", "hours"), step=Q(1, 10), mean=(Q(60, 10), Q(84, 10)),
        spread=Q(12, 10), n=(5, 6)),
    "commute": dict(
        stem="A city planner chose {n} workers in a city at random and recorded "
             "how long each one's trip to work took. The times, in minutes, "
             "were {vals}. The planner used the mean of these times to estimate "
             "the mean commute time of all workers in the city, with an "
             "associated margin of error of {m}. Which of the following is the "
             "most appropriate conclusion?",
        mean_np="the mean commute time of all workers in the city",
        all_="It is likely that all workers in the city have commute times "
             "between {lo} and {hi}.",
        most_="It is likely that most workers in the city have a commute time "
              "of exactly {v}.",
        none_="It is not possible that any worker in the city has a commute "
              "time of less than {v}.",
        unit=("minute", "minutes"), step=Q(1), mean=(Q(18), Q(42)),
        spread=Q(12), n=(5, 6)),
    "bolts": dict(
        stem="An engineer measured the lengths of {n} bolts selected at random "
             "from a production batch. The lengths, in millimeters, were "
             "{vals}. The mean of these lengths is used to estimate the mean "
             "length of all bolts in the batch, with an associated margin of "
             "error of {m}. Which of the following is the most plausible "
             "conclusion about the batch?",
        mean_np="the mean length of all bolts in the batch",
        all_="It is likely that all bolts in the batch are between {lo} and "
             "{hi} long.",
        most_="It is likely that most bolts in the batch are exactly {v} long.",
        none_="It is not possible that any bolt in the batch is shorter than "
              "{v}.",
        unit=("millimeter", "millimeters"), step=Q(1, 10),
        mean=(Q(400, 10), Q(800, 10)), spread=Q(9, 10),
        n=(5, 6)),
    "laps": dict(
        stem="A swim coach recorded the number of laps swum during one practice "
             "by each of {n} club members chosen at random: {vals}. Based on "
             "the mean of these numbers, the coach estimated the mean number "
             "of laps swum during that practice by all club members, with an "
             "associated margin of error of {m}. Which of the following is the "
             "most appropriate conclusion?",
        mean_np="the mean number of laps swum during that practice by all club "
                "members",
        all_="It is likely that all club members swam between {lo} and {hi} "
             "during that practice.",
        most_="It is likely that most club members swam exactly {v} during "
              "that practice.",
        none_="It is not possible that any club member swam fewer than {v} "
              "during that practice.",
        unit=("lap", "laps"), step=Q(1), mean=(Q(20), Q(44)), spread=Q(10), n=(5, 6)),
    "library": dict(
        stem="A library selected {n} of its cardholders at random and counted "
             "the books each one borrowed last year. The numbers of books were "
             "{vals}. These data were used to estimate the mean number of "
             "books borrowed last year by all of the library's cardholders, "
             "with an associated margin of error of {m}. Which of the "
             "following is the most appropriate conclusion?",
        mean_np="the mean number of books borrowed last year by all of the "
                "library's cardholders",
        all_="It is likely that all of the library's cardholders borrowed "
             "between {lo} and {hi} last year.",
        most_="It is likely that most of the library's cardholders borrowed "
              "exactly {v} last year.",
        none_="It is not possible that any of the library's cardholders "
              "borrowed fewer than {v} last year.",
        unit=("book", "books"), step=Q(1), mean=(Q(12), Q(30)), spread=Q(9), n=(5, 6)),
}


def _grid(rng, lo: Q, hi: Q, step: Q) -> Q:
    return lo + rng.randint(0, int((hi - lo) / step)) * step


def _median(vals: list[Q]) -> Q:
    s = sorted(vals)
    h = len(s) // 2
    return s[h] if len(s) % 2 else (s[h - 1] + s[h]) / 2


def _plist(vals: list[Q]) -> str:
    txt = [_d(v) for v in vals]
    return ", ".join(txt[:-1]) + ", and " + txt[-1]


def interpret_mean_med1(rng: random.Random, seed: int, *, ctx=None, vals=None,
                        moe=None, options=None, tier="medium") -> Item:
    """The sample's values are printed; find their mean, then read the margin.

    The study is the same as `interpret_mean`'s: a random sample with a
    margin, which supports only that the population mean plausibly lies in
    [mean - M, mean + M]. The extra step brings two more wrong answers a
    teacher sees: the interval built around the median, and the margin read
    as the width of the whole interval.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(MEAN_DATA))
    c = MEAN_DATA[key_]
    step = c["step"]
    one, many = c["unit"]

    def u(v) -> str:
        return f"{_d(v)} {one if q(v) == 1 else many}"

    if vals is None:
        n = rng.randint(*c["n"])
        mu = _grid(rng, *c["mean"], step)
        vals = [_grid(rng, mu - c["spread"], mu + c["spread"], step)
                for _ in range(n - 1)]
        vals.append(n * mu - sum(vals))
        if abs(vals[-1] - mu) > c["spread"]:
            raise ItemError("the last value lands outside the scenario's spread")
    vals = [q(v) for v in vals]
    n = len(vals)
    if min(vals) <= 0 or len(set(vals)) < n - 1:
        raise ItemError("the values are positive and mostly different")
    mu = sum(vals) / n
    if (mu / step).denominator != 1:
        raise ItemError("the sample mean has to print on the values' own grid")
    if moe is None:
        fits = _mean_margins(vals, step)
        if not fits:
            raise ItemError("no margin on the grid fits this sample's spread")
        moe = rng.choice(fits)
    moe = q(moe)
    lo, hi = mu - moe, mu + moe
    if lo <= 0:
        raise ItemError("the interval has to sit above zero")
    med = _median(vals)
    if med == mu or abs(med - mu) >= 2 * moe:
        # the median-centred interval must miss the study's own, but not by
        # so much that nobody would mistake one for the other
        raise ItemError("the median has to differ from the mean, but not wildly")

    st = Study("mean", mu, moe, n=n, random=True)
    mean_np = c["mean_np"]
    Cap = mean_np[0].upper() + mean_np[1:]
    built = {
        "interval": (f"It is plausible that {mean_np} is between {_d(lo)} and "
                     f"{u(hi)}.",
                     Claim("parameter", "frame", "plausible", Band(lo, hi)), ""),
        "median_center": (
            f"It is plausible that {mean_np} is between {_d(med - moe)} and "
            f"{u(med + moe)}.",
            Claim("parameter", "frame", "plausible", Band(med - moe, med + moe)),
            "centered the interval on the median of the sample instead of on "
            "its mean"),
        "half_margin": (
            f"It is plausible that {mean_np} is between {_d(mu - moe / 2)} and "
            f"{u(mu + moe / 2)}.",
            Claim("parameter", "frame", "plausible", Band(mu - moe / 2, mu + moe / 2)),
            "read the margin of error as the width of the whole interval and "
            "split it between the two sides"),
        "point_exact": (f"{Cap} is exactly {u(mu)}.",
                        Claim("parameter", "frame", "certain", Only(mu)),
                        "read the sample mean as the exact population mean, "
                        "which no single sample can settle"),
        "all_individuals": (c["all_"].format(lo=_d(lo), hi=u(hi)),
                            Claim("individuals", "frame", "plausible", Band(lo, hi)),
                            "applied the interval to every individual rather "
                            "than to the mean of all of them"),
        "most_exactly": (c["most_"].format(v=u(mu)),
                         Claim("individuals", "frame", "certain", Only(mu)),
                         "read the estimated mean as the value most individuals "
                         "actually have, which is not what a mean says"),
        "none_below": (c["none_"].format(v=u(lo)),
                       Claim("individuals", "frame", "certain", Band(lo, None)),
                       "read the margin as ruling out individual values below "
                       "it, though it describes the mean and not any one "
                       "individual"),
        "plausible_above": (f"It is plausible that {mean_np} is greater than "
                            f"{u(hi)}.",
                            Claim("parameter", "frame", "plausible", Band(hi, None)),
                            "offered values above the interval as plausible, "
                            "though the margin of error is where the plausible "
                            "values stop"),
    }
    if options is None:
        # the median-centred interval is always printed: it is as wide as the
        # key, so only the mean the student works out tells the two apart
        others = sorted(nm for nm in built if nm not in ("interval", "median_center"))
        rng.shuffle(others)
        options = ["interval", "median_center"] + others[:2]
    specs = list(options)
    if len(specs) != 4 or len(set(specs)) != 4 or any(s not in built for s in specs):
        raise ItemError("an item prints four different named statements")
    good = [s for s in specs if supported(st, built[s][1])]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the four printed statements are "
                        f"supported by this study")
    key = good[0]
    wrong = [Mis(built[s][2], built[s][0]) for s in specs if s != key]
    choices, reasons, letter = assemble_text(built[key][0], wrong, rng)
    if len(set(choices)) != 4:
        raise ItemError("two options print the same sentence")
    stem = tidy(c["stem"].format(n=n, vals=_plist(vals), m=u(moe)))
    why = (f"The sample mean is {' + '.join(_d(v) for v in vals)} divided by "
           f"{n}, which is {u(mu)}. The margin of error gives plausible values "
           f"for {mean_np} from {_d(mu)} − {_d(moe)} = {_d(lo)} to {_d(mu)} + "
           f"{_d(moe)} = {u(hi)}. It says nothing certain, and nothing about "
           f"any one individual.")
    P = dict(kind="sstat.interpret_mean_med1", ctx=key_,
             vals=[str(v) for v in vals], margin=str(moe), mean_np=mean_np,
             texts=list(choices), specs=specs)
    return Item("sstat.interpret_mean_med1", SKILL, tier, seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), params=P)


# =============================================== margin_lower_grid_med1

# stem takes {N}, {e} and {m}. N from (lo, hi, step); e and m are whole
# percents from (lo, hi). The answer is N(e - m)/100, a whole number because
# N is a multiple of 100.
LOWER_COUNT = {
    "garden": dict(
        stem="A town has {N} households. Based on a survey of randomly "
             "selected households in the town, it is estimated that {e}% of "
             "the town's households have a vegetable garden, with an "
             "associated margin of error of {m}%. Based on the estimate and "
             "margin of error, plausible values for the number of households "
             "in the town that have a vegetable garden range from L to U. What "
             "is the value of L?",
        N=(2000, 15000, 100), e=(12, 60), m=(2, 6)),
    "bikes": dict(
        stem="In a school district with {N} students, a survey of students "
             "selected at random estimated that {e}% of the district's students "
             "ride a bike to school, with an associated margin of error of "
             "{m}%. Based on the survey, what is the lower end of the interval "
             "of plausible values for the number of the district's students "
             "who ride a bike to school?",
        N=(3000, 20000, 100), e=(8, 30), m=(2, 5)),
    "screens": dict(
        stem="A shipment contains {N} phone screens. After inspecting a random "
             "sample of the screens, a technician estimates that {e}% of the "
             "screens in the shipment are scratched, with an associated margin "
             "of error of {m}%. If the plausible values for the number of "
             "scratched screens in the shipment run from a to b, what is the "
             "value of a?",
        N=(4000, 30000, 100), e=(4, 15), m=(1, 3)),
    "ballot": dict(
        stem="A random sample of the {N} registered voters in a county was "
             "polled about a ballot measure. The poll estimated that {e}% of "
             "the county's registered voters support the measure, with an "
             "associated margin of error of {m}%. Based on the poll's estimate "
             "and margin of error, what is the least number of the county's "
             "registered voters who could plausibly support the measure?",
        N=(20000, 90000, 1000), e=(35, 65), m=(2, 5)),
    "cattle": dict(
        stem="A veterinarian examined a random sample of the cattle on a ranch "
             "that has {N} cattle in all. Based on the sample, it is estimated "
             "that {e}% of the ranch's cattle have been vaccinated, with an "
             "associated margin of error of {m}%. What is the smallest value in "
             "the interval of plausible values for the number of the ranch's "
             "cattle that have been vaccinated?",
        N=(400, 3000, 100), e=(55, 90), m=(2, 6)),
    "luggage": dict(
        stem="Last year an airport served {N} passengers. Using a random "
             "sample of these passengers, an analyst estimated that {e}% of "
             "them checked a bag, with an associated margin of error of {m}%. "
             "Plausible values for the number of last year's passengers who "
             "checked a bag are between L and U. What is the value of L?",
        N=(200000, 900000, 10000), e=(30, 70), m=(1, 4)),
    "ebooks": dict(
        stem="Of the {N} cardholders at a public library, a random sample was "
             "asked whether they had borrowed an e-book in the past month. "
             "Based on the responses, an estimated {e}% of all of the "
             "library's cardholders had done so, with an associated margin of "
             "error of {m}%. Based on this estimate and margin of error, what "
             "is the lowest plausible number of the library's cardholders who "
             "had borrowed an e-book in the past month?",
        N=(5000, 40000, 500), e=(15, 45), m=(2, 5)),
}


def margin_lower_grid_med1(rng: random.Random, seed: int, *, ctx=None, N=None,
                           e=None, m=None) -> Item:
    """The low end of the interval of plausible counts: N(e - m)/100."""
    key_ = ctx if ctx is not None else rng.choice(sorted(LOWER_COUNT))
    c = LOWER_COUNT[key_]
    N = int(N) if N is not None else rng.randrange(c["N"][0], c["N"][1] + 1, c["N"][2])
    e = int(e) if e is not None else rng.randint(*c["e"])
    m = int(m) if m is not None else rng.randint(*c["m"])
    if not 0 < m < e or e + m >= 100 or e - 2 * m <= 0:
        raise ItemError("the interval has to sit well inside 0% and 100%")
    lo = Q(N * (e - m), 100)
    if lo.denominator != 1:
        raise ItemError("the low end has to be a whole count")
    key = E(int(lo))
    point = Q(N * e, 100)
    stem = tidy(c["stem"].format(N=f"{N:,}", e=e, m=m))
    why = (f"Plausible values for the percent run from {e}% − {m}% = {e - m}% to "
           f"{e}% + {m}% = {e + m}%. The low end as a count is {e - m}% of "
           f"{N:,}, which is {int(lo):,}.")
    return Item(
        "sstat.margin_lower_grid_med1", "margin of error", "medium", seed, stem,
        "spr", key, key.gridin(), why,
        params={"kind": "sstat_supply_lower_med1", "ctx": key_, "N": N,
                "estimate": e, "margin": m},
        spr_mistakes=gridin_mistakes(key, [
            Mis("added the margin to find the upper end", E(int(Q(N * (e + m), 100)))),
            Mis("gave the estimate itself as a count", E(int(point))
                if point.denominator == 1 else None),
            Mis("subtracted twice the margin", E(int(Q(N * (e - 2 * m), 100)))
                if Q(N * (e - 2 * m), 100).denominator == 1 else None),
            Mis("subtracted the margin of error as a count rather than as "
                "percentage points", E(int(point) - m)
                if point.denominator == 1 else None),
            Mis("gave the low end as a percent instead of a count", E(e - m)),
        ]),
    )


# =============================================== count_interval (+ _hard1)

# stem takes {n}, {k} and {m}. n from (lo, hi, step); the sample percent p
# is a whole percent from (lo, hi) with k = n p / 100 whole; m a whole
# percent that a sample of n fits (`_pct_margins`).
COUNT_INTERVAL = {
    "dogs": dict(
        stem="A researcher selected {n} households at random from all the "
             "households in a town and found that {k} of the selected "
             "households own a dog. The researcher used these results to "
             "estimate the percent of all households in the town that own a "
             "dog, with an associated margin of error of {m}%. Which of the "
             "following is the most appropriate conclusion?",
        pct_np="the percent of all households in the town that own a dog",
        count_np="the number of households in the town that own a dog",
        n=(200, 800, 50), p=(15, 40)),
    "orchard": dict(
        stem="To check an orchard for a leaf disease, a grower inspected {n} "
             "trees chosen at random from the orchard. Of the trees inspected, "
             "{k} showed signs of the disease. Based on this sample, the percent "
             "of all trees in the orchard that show signs of the disease was "
             "estimated with an associated margin of error of {m}%. Which of "
             "the following is the most appropriate conclusion about all trees "
             "in the orchard?",
        pct_np="the percent of all trees in the orchard that show signs of the "
               "disease",
        count_np="the number of trees in the orchard that show signs of the "
                 "disease",
        n=(100, 400, 20), p=(10, 35)),
    "clinic": dict(
        stem="Of {n} patients selected at random from a clinic's records, {k} "
             "had received a flu vaccine this season. These results were used "
             "to estimate the percent of all of the clinic's patients who have "
             "received a flu vaccine this season, with an associated margin of "
             "error of {m}%. Based on the estimate and margin of error, which "
             "of the following is the most appropriate conclusion?",
        pct_np="the percent of all of the clinic's patients who have received "
               "a flu vaccine this season",
        count_np="the number of the clinic's patients who have received a flu "
                 "vaccine this season",
        n=(200, 600, 25), p=(56, 80)),
    "flights": dict(
        stem="An airline selected {n} of last month's flights at random and "
             "found that {k} of them arrived on time. Using this sample, the "
             "airline estimated the percent of all of its flights last month "
             "that arrived on time, with an associated margin of error of {m}%. "
             "Which of the following is the most appropriate conclusion about "
             "the airline's flights last month?",
        pct_np="the percent of all of the airline's flights last month that "
               "arrived on time",
        count_np="the number of the airline's flights last month that arrived "
                 "on time",
        n=(200, 1000, 50), p=(70, 92)),
    "boards": dict(
        stem="Inspectors tested a random sample of {n} circuit boards from one "
             "day's production, and {k} of the boards in the sample failed the "
             "test. Based on the sample, the percent of all boards produced "
             "that day that would fail the test is estimated with an associated "
             "margin of error of {m}%. Which of the following is the most "
             "appropriate conclusion?",
        pct_np="the percent of all boards produced that day that would fail "
               "the test",
        count_np="the number of boards produced that day that would fail the "
                 "test",
        n=(200, 1000, 50), p=(6, 20)),
    "museum": dict(
        stem="A museum surveyed {n} visitors chosen at random as they left an "
             "exhibit, and {k} of the visitors surveyed said they would "
             "recommend the exhibit to a friend. From the survey, the museum "
             "estimated the percent of all of the exhibit's visitors who would "
             "recommend it to a friend, with an associated margin of error of "
             "{m}%. Which of the following is the most appropriate conclusion "
             "about all of the exhibit's visitors?",
        pct_np="the percent of all of the exhibit's visitors who would "
               "recommend it to a friend",
        count_np="the number of the exhibit's visitors who would recommend it "
                 "to a friend",
        n=(100, 500, 20), p=(60, 88)),
    "breakfast": dict(
        stem="In a survey of {n} students selected at random from a large "
             "university, {k} said they eat breakfast every day. The survey's "
             "results give an estimate of the percent of all students at the "
             "university who eat breakfast every day, with an associated "
             "margin of error of {m}%. Which of the following is the most "
             "appropriate conclusion?",
        pct_np="the percent of all students at the university who eat "
               "breakfast every day",
        count_np="the number of students at the university who eat breakfast "
                 "every day",
        n=(300, 1200, 50), p=(20, 44)),
    "anglers": dict(
        stem="A state wildlife agency contacted {n} people chosen at random "
             "from everyone who holds a state fishing license. Of the people "
             "contacted, {k} said they went fishing at least once last month. "
             "From these responses, the agency estimated the percent of all "
             "fishing license holders in the state who went fishing at least "
             "once last month, with an associated margin of error of {m}%. "
             "Which of the following is the most appropriate conclusion?",
        pct_np="the percent of all fishing license holders in the state who "
               "went fishing at least once last month",
        count_np="the number of fishing license holders in the state who went "
                 "fishing at least once last month",
        n=(200, 800, 40), p=(55, 75)),
}


def _draw_counts(rng, c, n, k, m):
    if n is None or k is None:
        n = rng.randrange(c["n"][0], c["n"][1] + 1, c["n"][2])
        p = rng.randint(*c["p"])
        k = Q(n * p, 100)
        if k.denominator != 1:
            raise ItemError("the sample count has to be a whole number")
    n, k = int(n), int(k)
    if not 0 < k < n:
        raise ItemError("the count is a proper part of the sample")
    p = Q(100 * k, n)
    if p.denominator != 1:
        raise ItemError("the sample percent has to be a whole percent")
    if m is None:
        fits = _pct_margins(p, n)
        if not fits:
            raise ItemError("no whole-percent margin fits this sample size")
        m = rng.choice(fits)
    m = int(m)
    if not 0 < m < p or p + m >= 100:
        raise ItemError("the interval has to sit inside 0% and 100%")
    if abs(2 * p - 100) <= 2 * m + 2:
        raise ItemError("the interval for the other group would overlap this one")
    return n, k, p, Q(m)


def count_interval(rng: random.Random, seed: int, *, ctx=None, n=None, k=None,
                   m=None, options=None, tier="medium") -> Item:
    """k of n in a random sample, and a margin of error: which conclusion?

    Two steps: k/n as a percent, then that percent plus or minus the margin.
    Every statement is judged by `study.supported` against the study the page
    describes (a random sample, an estimate of k/n, a margin, no population
    size), so the count-shaped statement is never readable.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(COUNT_INTERVAL))
    c = COUNT_INTERVAL[key_]
    n, k, p, m = _draw_counts(rng, c, n, k, m)
    lo, hi = p - m, p + m
    st = Study("percent", p, m, n=n, random=True)
    S = c["pct_np"]
    Cap = S[0].upper() + S[1:]
    co, cl, ch = 100 - p, 100 - p - m, 100 - p + m
    built = {
        "interval": (f"Plausible values of {S} are between {_pc(lo)} and "
                     f"{_pc(hi)}.",
                     Claim("parameter", "frame", "plausible", Band(lo, hi)), ""),
        "half_margin": (f"Plausible values of {S} are between {_pc(p - m / 2)} "
                        f"and {_pc(p + m / 2)}.",
                        Claim("parameter", "frame", "plausible",
                              Band(p - m / 2, p + m / 2)),
                        "read the margin of error as the width of the whole "
                        "interval and split it between the two sides"),
        "complement": (f"Plausible values of {S} are between {_pc(cl)} and "
                       f"{_pc(ch)}.",
                       Claim("parameter", "frame", "plausible", Band(cl, ch)),
                       f"built the interval around {_pc(co)}, the percent of "
                       f"the sample without the trait"),
        "point_exact": (f"{Cap} is exactly {_pc(p)}.",
                        Claim("parameter", "frame", "certain", Only(p)),
                        "read the sample percent as the exact population "
                        "percent, which no single sample can settle"),
        "count_band": (f"Plausible values of {c['count_np']} are between "
                       f"{k - int(m):,} and {k + int(m):,}.",
                       Claim("count", "frame", "plausible",
                             Band(Q(k) - m, Q(k) + m)),
                       "applied the margin of error to the count in the sample "
                       "instead of to the percent"),
        "plausible_above": (f"It is plausible that {S} is greater than "
                            f"{_pc(hi)}.",
                            Claim("parameter", "frame", "plausible", Band(hi, None)),
                            "offered values above the interval as plausible, "
                            "though the margin of error is where the plausible "
                            "values stop"),
        "plausible_below": (f"It is plausible that {S} is less than {_pc(lo)}.",
                            Claim("parameter", "frame", "plausible", Band(None, lo)),
                            "offered values below the interval as plausible, "
                            "though the margin of error is where the plausible "
                            "values stop"),
        "outside": (f"{Cap} is less than {_pc(lo)} or greater than {_pc(hi)}.",
                    Claim("parameter", "frame", "plausible", Outside(lo, hi)),
                    "turned the interval inside out and ruled out exactly the "
                    "values the margin of error makes plausible"),
    }
    if options is None:
        # the complement's interval is always printed: it is as wide as the
        # key and built the same way, from the other group's share. It is
        # not a near miss (the two sit on opposite sides of 50%), so it
        # catches the student who works with the wrong group, not one who
        # skips the division
        others = sorted(nm for nm in built if nm not in ("interval", "complement"))
        rng.shuffle(others)
        options = ["interval", "complement"] + others[:2]
    specs = list(options)
    if len(specs) != 4 or len(set(specs)) != 4 or any(s not in built for s in specs):
        raise ItemError("an item prints four different named statements")
    good = [s for s in specs if supported(st, built[s][1])]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the four printed statements are "
                        f"supported by this study")
    key = good[0]
    wrong = [Mis(built[s][2], built[s][0]) for s in specs if s != key]
    choices, reasons, letter = assemble_text(built[key][0], wrong, rng)
    if len(set(choices)) != 4:
        raise ItemError("two options print the same sentence")
    stem = tidy(c["stem"].format(n=f"{n:,}", k=f"{k:,}", m=_d(m)))
    why = (f"The sample percent is {k:,} out of {n:,}, which is {_pc(p)}. With a "
           f"margin of error of {_pc(m)}, plausible values of {S} run from "
           f"{_pc(lo)} to {_pc(hi)}.")
    P = dict(kind="sstat.count_interval", ctx=key_, n=n, k=k, margin=str(m),
             pct_np=S, count_np=c["count_np"], texts=list(choices), specs=specs)
    return Item("sstat.count_interval", SKILL, tier, seed, stem, "mcq", E(0),
                letter, why, choices, reasons, list(choices), params=P)


# stem takes {N}, {n}, {k} and {m}; m as in COUNT_INTERVAL. Every scenario
# here has the trait in fewer than half the population, so the count without
# it sits above the key.
COUNT_INTERVAL_POP = {
    "dogs": dict(
        stem="A town has {N} households. A researcher selected {n} of the "
             "households at random and found that {k} of them own a dog. Using "
             "this sample, the researcher estimated the percent of the town's "
             "households that own a dog, with an associated margin of error of "
             "{m}%. Based on the estimate and margin of error, which of the "
             "following is a plausible value for the total number of households "
             "in the town that own a dog?",
        N=(6000, 24000, 200), n=(200, 800, 100), p=(15, 40),
        other="the households that do not own a dog"),
    "orchard": dict(
        stem="An orchard has {N} trees. A grower inspected {n} of the trees, "
             "chosen at random, and found {k} that show signs of a leaf disease. "
             "From this sample, the grower estimated the percent of the "
             "orchard's trees that show signs of the disease, with an "
             "associated margin of error of {m}%. Which of the following is a "
             "plausible value for the number of trees in the orchard that show "
             "signs of the disease?",
        N=(2000, 9000, 200), n=(100, 400, 100), p=(10, 35),
        other="the trees without signs of the disease"),
    "late": dict(
        stem="Last month an airline operated {N} flights. In a random sample of "
             "{n} of these flights, {k} arrived late. Based on the sample, the "
             "airline estimated the percent of last month's flights that "
             "arrived late, with an associated margin of error of {m}%. Based "
             "on this estimate and margin of error, which of the following is a "
             "plausible value for the number of the airline's flights last "
             "month that arrived late?",
        N=(8000, 30000, 200), n=(200, 1000, 100), p=(10, 30),
        other="the flights that arrived on time"),
    "boards": dict(
        stem="A factory produced {N} circuit boards on one day. Inspectors "
             "tested {n} of those boards, selected at random, and {k} of them "
             "failed the test. The inspectors used the sample to estimate the "
             "percent of the day's boards that would fail, with an associated "
             "margin of error of {m}%. Which of the following is a plausible "
             "value for the number of boards produced that day that would fail "
             "the test?",
        N=(10000, 40000, 200), n=(200, 1000, 100), p=(6, 20),
        other="the boards that would pass"),
    "breakfast": dict(
        stem="A university has {N} students. In a survey of {n} of its students "
             "selected at random, {k} said they eat breakfast every day. Based "
             "on the survey, the percent of all of the university's students "
             "who eat breakfast every day is estimated with an associated "
             "margin of error of {m}%. Which of the following is a plausible "
             "value for the number of students at the university who eat "
             "breakfast every day?",
        N=(10000, 40000, 200), n=(300, 1200, 100), p=(20, 44),
        other="the students who do not eat breakfast every day"),
    "first_visit": dict(
        stem="During one month, {N} people visited a museum exhibit. The museum "
             "surveyed {n} of these visitors, chosen at random, and {k} of them "
             "said it was their first visit to the museum. From the survey, the "
             "museum estimated the percent of the month's visitors to the "
             "exhibit who were visiting the museum for the first time, with an "
             "associated margin of error of {m}%. Based on these results, which "
             "of the following is a plausible value for the number of the "
             "month's visitors to the exhibit who were visiting the museum for "
             "the first time?",
        N=(4000, 20000, 200), n=(200, 600, 100), p=(18, 42),
        other="the visitors who had been to the museum before"),
}


def count_interval_hard1(rng: random.Random, seed: int, *, ctx=None, N=None,
                         n=None, k=None, m=None, off=None, below=None,
                         wrongs=None, tier="hard") -> Item:
    """k of n, a margin of error and a stated population: which count is plausible?

    Three steps before the options can be read: k/n as a percent, the
    interval of plausible percents, and that interval as counts of the stated
    population. `off` places the keyed count inside the interval (in
    percentage points from the estimate, never the estimate itself); the
    engine still tests every printed count against the study's interval.

    The wrong answers are named misconceptions on both sides of the key;
    `below` is how many of the three printed ones sit below it.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(COUNT_INTERVAL_POP))
    c = COUNT_INTERVAL_POP[key_]
    N = int(N) if N is not None else rng.randrange(c["N"][0], c["N"][1] + 1, c["N"][2])
    if n is None or k is None:
        n = rng.randrange(c["n"][0], c["n"][1] + 1, c["n"][2])
        k = Q(n * rng.randint(*c["p"]), 100)
        if k.denominator != 1:
            raise ItemError("the sample count has to be a whole number")
    n, k = int(n), int(k)
    if not 0 < k < n < N:
        raise ItemError("the sample is a proper part of the population")
    p = Q(100 * k, n)
    if m is None:
        fits = _pct_margins(p, n) if p.denominator == 1 else []
        if not fits:
            raise ItemError("no whole-percent margin fits this sample size")
        m = rng.choice(fits)
    m = Q(int(m))
    if p.denominator != 1 or not 0 < m < p or p + m >= 50:
        raise ItemError("a whole sample percent, with its interval below 50%")
    if off is None:
        steps = int(2 * m) - 1                          # half points, ends excluded
        choices_ = [Q(i, 2) for i in range(-steps, steps + 1) if i != 0]
        off = rng.choice(choices_)
    off = q(off)
    if off == 0 or abs(off) >= m:
        raise ItemError("the keyed count sits strictly inside the interval, off "
                        "the estimate")

    def cnt(pct):
        return Q(N) * q(pct) / 100

    lo, hi = cnt(p - m), cnt(p + m)
    key_v = cnt(p + off)
    if key_v.denominator != 1 or lo.denominator != 1:
        raise ItemError("the counts have to be whole")
    st = Study("percent", p, m, n=n, random=True, size=N)
    d_lo, d_hi = rng.randint(1, 2), rng.randint(1, 3)
    pool_below = {
        "sample_count": ("gave the number in the sample instead of scaling up "
                         "to the population", Q(k)),
        "margin_count": ("gave the margin of error as a count instead of a "
                         "plausible value", cnt(m)),
        "sample_upper": ("found the top of the interval for the sample instead "
                         "of for the population", Q(n) * (p + m) / 100),
        "outside_low": ("took a count below the interval, where the margin of "
                        "error stops", cnt(p - m - d_lo)),
    }
    pool_above = {
        "outside_high": ("took a count above the interval, where the margin of "
                         "error stops", cnt(p + m + d_hi)),
        "complement": (f"estimated {c['other']} instead", cnt(100 - p)),
        "pop_minus_sample": ("subtracted the number in the sample from the "
                             "population instead of using the percent",
                             Q(N - k)),
    }
    for pool in (pool_below, pool_above):
        for nm in list(pool):
            v = pool[nm][1]
            if v.denominator != 1 or v <= 0 or lo <= v <= hi:
                del pool[nm]
    if wrongs is not None:
        allp = {**pool_below, **pool_above}
        if any(w not in allp for w in wrongs):
            raise ItemError("a named wrong answer is not available in this draw")
        names = list(wrongs)
    else:
        b = rng.randint(0, 3) if below is None else int(below)
        if len(pool_below) < b or len(pool_above) < 3 - b:
            raise ItemError("not enough named wrong answers on one side of the key")
        # every page prints a count just outside the interval, so the
        # interval has to be worked out rather than the sizes compared: the
        # one below whenever any wrong answer sits below, else the one above
        lo_names = sorted(nm for nm in pool_below if nm != "outside_low")
        hi_names = sorted(nm for nm in pool_above if nm != "outside_high")
        rng.shuffle(lo_names)
        rng.shuffle(hi_names)
        if b and "outside_low" in pool_below:
            lo_names = ["outside_low"] + lo_names
        else:
            lo_names = lo_names + (["outside_low"] if "outside_low" in pool_below else [])
        if "outside_high" in pool_above:
            hi_names = (["outside_high"] + hi_names if b == 0 or b < 3 and rng.randrange(2)
                        else hi_names + ["outside_high"])
        names = lo_names[:b] + hi_names[:3 - b]
        if not {"outside_low", "outside_high"} & set(names):
            raise ItemError("the page needs a count just outside the interval")
        allp = {**pool_below, **pool_above}
    mistakes = [Mis(allp[nm][0], Num(allp[nm][1])) for nm in names]
    if len({allp[nm][1] for nm in names} | {key_v}) != 4:
        raise ItemError("two options print the same count")
    choices, latex, reasons, letter = assemble(Num(key_v), mistakes, rng,
                                               named_only=True)
    inside = [ch for ch in choices
              if supported(st, Claim("count", "frame", "plausible",
                                     Only(q(ch.replace(",", ""))), kind="member"))]
    if len(inside) != 1 or inside[0] != choices["ABCD".index(letter)]:
        raise ItemError("exactly one printed count, the key, has to be plausible")
    stem = tidy(c["stem"].format(N=f"{N:,}", n=f"{n:,}", k=f"{k:,}", m=_d(m)))
    why = (f"The sample percent is {k:,} out of {n:,}, or {_pc(p)}, so plausible "
           f"values run from {_pc(p - m)} to {_pc(p + m)}. As counts of {N:,}, "
           f"that is {dec(lo, 0)} to {dec(hi, 0)}, and {dec(key_v, 0)} is in "
           f"that interval.")
    P = dict(kind="sstat.count_interval_hard1", ctx=key_, N=N, n=n, k=k,
             margin=str(m), choices=list(choices), key=str(key_v))
    return Item("sstat.count_interval_hard1", SKILL, tier, seed, stem, "mcq",
                Num(key_v), letter, why, choices, reasons, latex, params=P)


# =============================================== plausible_count_hard1

# stem takes {N}, {est}, {moe} and {sym}. The estimate is for `trait`; the
# variable counts `other`, the rest of the population. est and moe are whole
# percents from (lo, hi), N from (lo, hi, step).
COMPLEMENT_RANGE = {
    "eggs": dict(
        stem="A bakery receives a shipment of {N} eggs. To estimate the percent "
             "of the eggs in the shipment that are cracked, a sample of the "
             "eggs is selected at random and inspected. Based on the sample, "
             "the percent of cracked eggs in the shipment is estimated to be "
             "{est}, with an associated margin of error of {moe}. If {sym} is "
             "the actual number of eggs in the shipment that are not cracked, "
             "which of the following is most plausible?",
        sym="g", trait="cracked eggs", other="eggs that are not cracked",
        N=(3000, 12000, 500), est=(4, 18), moe=(1, 4)),
    "seeds": dict(
        stem="A garden center sells a sack of {N} flower seeds. To estimate the "
             "percent of the seeds in the sack that will fail to sprout, a "
             "random sample of the seeds is planted. Based on the sample, it is "
             "estimated that {est} of the seeds in the sack will fail to "
             "sprout, with an associated margin of error of {moe}. If {sym} is "
             "the number of seeds in the sack that will sprout, which of the "
             "following is most plausible?",
        sym="s", trait="seeds that will fail to sprout",
        other="seeds that will sprout",
        N=(2000, 10000, 500), est=(10, 30), moe=(2, 5)),
    "bulbs": dict(
        stem="A warehouse holds {N} light bulbs. An inspector tests a random "
             "sample of the bulbs to estimate the percent of the bulbs in the "
             "warehouse that are defective. The percent of defective bulbs in "
             "the warehouse is estimated to be {est}, with an associated margin "
             "of error of {moe}. If {sym} is the number of bulbs in the "
             "warehouse that are not defective, which of the following is most "
             "plausible?",
        sym="b", trait="defective bulbs", other="bulbs that are not defective",
        N=(5000, 30000, 1000), est=(3, 15), moe=(1, 3)),
    "bus": dict(
        stem="A school district has {N} students. Based on a survey of students "
             "selected at random from the district, it is estimated that {est} "
             "of the district's students ride a bus to school, with an "
             "associated margin of error of {moe}. If {sym} is the number of "
             "students in the district who do not ride a bus to school, which "
             "of the following is most plausible?",
        sym="d", trait="students who ride a bus",
        other="students who do not ride a bus",
        N=(4000, 24000, 1000), est=(20, 40), moe=(2, 5)),
    "oaks": dict(
        stem="A state forest contains {N} oak trees. Rangers examined a random "
             "sample of the oaks and estimated that {est} of the oak trees in "
             "the forest are infested with beetles, with an associated margin "
             "of error of {moe}. If {sym} is the number of oak trees in the "
             "forest that are not infested, which of the following is most "
             "plausible?",
        sym="t", trait="infested oaks", other="oaks that are not infested",
        N=(10000, 40000, 2000), est=(8, 30), moe=(2, 5)),
    "mail": dict(
        stem="A county has {N} registered voters. Based on a poll of randomly "
             "selected registered voters in the county, an estimated {est} of "
             "the county's registered voters plan to vote by mail, with an "
             "associated margin of error of {moe}. If {sym} is the number of "
             "the county's registered voters who do not plan to vote by mail, "
             "which of the following is most plausible?",
        sym="v", trait="voters who plan to vote by mail",
        other="voters who do not plan to vote by mail",
        N=(20000, 90000, 5000), est=(15, 40), moe=(2, 4)),
}


def plausible_count_hard1(rng: random.Random, seed: int, *, ctx=None, N=None,
                          est=None, moe=None, wrongs=None, tier="hard") -> Item:
    """The interval of plausible counts for the group the estimate is not about.

    The estimate E +- M is for one group; the variable counts the rest, whose
    plausible percents run from 100 - E - M to 100 - E + M. One key insight
    (turn the interval around) and then the scaling of `plausible_count`.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(COMPLEMENT_RANGE))
    c = COMPLEMENT_RANGE[key_]
    N = int(N) if N is not None else rng.randrange(c["N"][0], c["N"][1] + 1, c["N"][2])
    est = q(est) if est is not None else Q(rng.randint(*c["est"]))
    moe = q(moe) if moe is not None else Q(rng.randint(*c["moe"]))
    if moe <= 0 or est - moe <= 0 or est + moe >= 45:
        raise ItemError("the interval sits above 0% and well below half")
    sym = c["sym"]

    def cnt(pct):
        return Q(N) * q(pct) / 100

    comp = 100 - est
    lo, hi = cnt(comp - moe), cnt(comp + moe)
    tlo, thi = cnt(est - moe), cnt(est + moe)
    ce, cm = cnt(comp), cnt(moe)
    for v in (lo, hi, tlo, thi, ce, cm):
        if v.denominator != 1:
            raise ItemError("every endpoint has to be a whole count")
    # the variable counts the other group, so the study (whose percent is the
    # estimate's complement) is written for that group
    st = Study("percent", comp, moe, n=0, random=True, size=N)
    D = lambda v: dec(v, 0)                                    # noqa: E731
    pool = {
        "interval": (f"{D(lo)} < {sym} < {D(hi)}", Band(lo, hi), ""),
        "trait_interval": (f"{D(tlo)} < {sym} < {D(thi)}", Band(tlo, thi),
                           f"found the plausible counts of the {c['trait']}, "
                           f"not of the {c['other']}"),
        "margin_as_count": (f"{D(ce - moe)} < {sym} < {D(ce + moe)}",
                            Band(ce - moe, ce + moe),
                            "added and subtracted the margin of error as a "
                            "count rather than as percentage points"),
        "one_side": (f"{D(ce)} < {sym} < {D(hi)}", Band(ce, hi),
                     "applied the margin of error on one side of the estimate "
                     "only"),
        "above_upper": (f"{sym} > {D(hi)}", Band(hi, None),
                        "read the top of the interval as a floor the count is "
                        "above"),
        "below_lower": (f"{sym} < {D(lo)}", Band(None, lo),
                        "read the bottom of the interval as a ceiling the count "
                        "is below"),
        "margin_to_estimate": (f"{D(cm)} < {sym} < {D(ce)}", Band(cm, ce),
                               "ran the interval from the margin as a count up "
                               "to the estimate as a count, instead of the "
                               "margin either side of the estimate"),
    }
    printed = {nm: (t, Claim("count", "frame", "plausible", b), why)
               for nm, (t, b, why) in pool.items()}
    good = [nm for nm, p in printed.items() if supported(st, p[1])]
    if len(good) != 1:
        raise ItemError(f"{len(good)} of the ranges this scene can print are "
                        f"plausible; the page needs exactly one")
    key = good[0]
    bad = [nm for nm in sorted(printed) if nm not in (key, "trait_interval")]
    if wrongs is not None:
        if any(w == key or w not in printed for w in wrongs):
            raise ItemError("a named wrong range is the key or does not exist")
        bad = list(wrongs)
    else:
        # the estimate's own group is always printed: it is as wide as the
        # key, so only turning the interval around tells the two apart
        rng.shuffle(bad)
        bad = ["trait_interval"] + bad[:2]
    choices, reasons, letter = assemble_text(
        printed[key][0], [Mis(printed[nm][2], printed[nm][0]) for nm in bad], rng)
    if len(set(choices)) != 4:
        raise ItemError("two options print the same range")
    stem = tidy(c["stem"].format(N=f"{N:,}", est=_pc(est), moe=_pc(moe), sym=sym))
    why = (f"The estimate is for the {c['trait']}, so the {c['other']} make up "
           f"100% − {_pc(est)} = {_pc(comp)}, with the same margin: {_pc(comp - moe)} "
           f"to {_pc(comp + moe)}. Of {N:,}, that is {D(lo)} to {D(hi)}.")
    P = dict(kind="sstat.plausible_count_hard1", ctx=key_, N=N,
             estimate=str(est), margin=str(moe), sym=sym, texts=list(choices),
             specs=[key] + bad)
    return Item("sstat.plausible_count_hard1", SKILL, tier, seed, stem, "mcq",
                E(0), letter, why, choices, reasons, list(choices), params=P)
