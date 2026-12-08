"""Two new kinds of question met in the Bluebook practice tests (wave m1, C2).

`sstat.poll_margin` (Bluebook t9.m1.26): a poll of n voters splits a to b
between two choices; scaled up to the N people who vote, by how many votes
is the leader expected to win? The answer is (a - b) / n x N. The page's
wrong answers are the difference inside the poll, the leader's own expected
total, and the election minus the poll. The election size is drawn as a
multiple of the poll so the expected margin is a whole number of votes, and
the stem never says "about", so nothing rounds.

`sstat.mean_money` (Bluebook t8.m1.5): a mean price, in dollars, estimated
from a random sample with a margin of error, and four statements about the
population mean, all with the subject "It". Which statement holds is decided
by `study.supported` over claims built here, exactly as in `interpret.py`:
the interval is plausible, its inside-out, either open half beyond an
endpoint, the estimate as an exact value, and either side of the estimate are
not. Money prints to the cent and every endpoint is a whole number of cents,
so nothing needs rounding.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble, assemble_text
from ..study import Band, Claim, Only, Outside, Study, supported
from ..values import Num, dec, tidy

__all__ = ["poll_margin", "mean_money", "POLLS", "PRICES"]

SKILL = "sample statistics and margin of error"


# ------------------------------------------------ a poll's lead, scaled up

# stem takes {n} and {N}; rows are (leader, other) and the table's title;
# n from (lo, hi), N = n x m with m from (lo, hi); lead is the leader's share
# of the poll as a percent range
POLLS = {
    "mayor": dict(
        stem="The table shows the results of a poll. A total of {n} voters "
             "selected at random were asked which candidate they would vote for "
             "in the upcoming election. According to the poll, if {N} people "
             "vote in the election, by how many votes would Angel Cruz be "
             "expected to win?",
        title="Poll Results", rows=("Angel Cruz", "Terry Smith"),
        n=(500, 1200), m=(5, 12), lead=(52, 68)),
    "council": dict(
        stem="A random sample of {n} students at a high school were asked which "
             "of two candidates they plan to vote for in the student council "
             "election. The results are shown in the table. Based on the sample, "
             "if {N} students vote in the election, by how many votes would "
             "Maya Patel be expected to win?",
        title="Student Council Poll", rows=("Maya Patel", "Jordan Lee"),
        n=(80, 250), m=(4, 10), lead=(52, 70)),
    "levy": dict(
        stem="A city polled {n} randomly selected voters about a proposed park "
             "levy, and the table shows how they said they would vote. Based "
             "on the poll, if {N} people vote on the levy, by how many votes "
             "would the levy be expected to pass?",
        title="Park Levy Poll", rows=("For the levy", "Against the levy"),
        n=(400, 1000), m=(20, 80), lead=(52, 66)),
    "mascot": dict(
        stem="Before a vote on a new school mascot, the student council asked "
             "{n} randomly chosen students which of the two finalists they "
             "prefer. The results are shown in the table. If all {N} students "
             "at the school vote, by how many votes would the hawk be expected "
             "to win?",
        title="Mascot Survey", rows=("Hawk", "Bear"),
        n=(60, 200), m=(6, 20), lead=(52, 72)),
}


def poll_margin(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                N=None, wrongs=None, tier="hard") -> Item:
    """The leader's expected margin of victory: (a - b) / (a + b) x N."""
    key_ = ctx if ctx is not None else rng.choice(sorted(POLLS))
    c = POLLS[key_]
    if a is None or b is None:
        n = rng.randint(*c["n"])
        a = n * rng.randint(*c["lead"]) // 100
        b = n - a
    a, b = int(a), int(b)
    n = a + b
    N = int(N) if N is not None else n * rng.randint(*c["m"])
    if not 0 < b < a or N <= n:
        raise ItemError("the leader has more of the poll, and the election is "
                        "larger than the poll")
    key = Q((a - b) * N, n)
    if key.denominator != 1:
        raise ItemError("the expected margin has to be a whole number of votes")
    pool = {
        "sample_difference": ("found the difference in the poll without scaling "
                              "it up to the election", Q(a - b)),
        "leader_votes": ("found the leader's expected number of votes instead "
                         "of the margin of victory", Q(a * N, n)),
        "pop_minus_sample": ("subtracted the number of people polled from the "
                             "number who vote", Q(N - n)),
        "other_votes": ("found the other side's expected number of votes "
                        "instead of the margin of victory", Q(b * N, n)),
        "pop_minus_lead": ("subtracted the poll's difference from the number "
                           "who vote", Q(N - (a - b))),
    }
    order = ["sample_difference", "leader_votes", "pop_minus_sample",
             "other_votes", "pop_minus_lead"]
    names = list(wrongs if wrongs is not None else order)
    mistakes = []
    for nm in names:
        if nm not in pool:
            raise ItemError(f"no misconception named {nm!r} in this pool")
        why, v = pool[nm]
        if v.denominator == 1 and v > 0 and v != key:
            mistakes.append(Mis(why, Num(v)))
    choices, latex, reasons, letter = assemble(Num(key), mistakes, rng)
    vals = [Q(x.replace(",", "")) for x in choices]
    if len(set(vals)) != 4:
        raise ItemError("two options print the same number")
    table = [[c["title"], ""], [c["rows"][0], f"{a:,}"], [c["rows"][1], f"{b:,}"]]
    stem = tidy(c["stem"].format(n=f"{n:,}", N=f"{N:,}"))
    why = (f"The poll splits {a:,} to {b:,}, a lead of {a - b:,} out of {n:,}. "
           f"Scaled to {N:,} voters, the lead is {a - b:,}/{n:,} x {N:,} = "
           f"{dec(key, 0)} votes.")
    P = dict(kind="sstat.poll_margin", ctx=key_, a=a, b=b, N=N,
             choices=list(choices))
    return Item("sstat.poll_margin", SKILL, tier, seed, stem, "mcq", Num(key),
                letter, why, choices, reasons, latex, table=table, params=P)


# --------------------------------------- a mean price and its margin of error

# stem takes {n}, {est} and {moe} (already printed as money); est and moe are
# drawn in cents from est=(lo, hi) and moe=(lo, hi)
PRICES = {
    "tomatoes": dict(
        stem="An analyst collected data on the price of a carton of grape "
             "tomatoes at {n} locations selected at random in Utah. The mean "
             "price of a carton of grape tomatoes in Utah was estimated to be "
             "{est}, with an associated margin of error of {moe}. Which of the "
             "following is a plausible statement about the mean price of a "
             "carton of grape tomatoes for all locations that sell this product "
             "in Utah?",
        n=(20, 60), est=(250, 600), moe=(5, 25)),
    "gasoline": dict(
        stem="To estimate the mean price of a gallon of regular gasoline in a "
             "county, a reporter recorded the price at {n} gas stations chosen "
             "at random in the county. The mean price was estimated to be {est}, "
             "with an associated margin of error of {moe}. Which of the "
             "following is a plausible statement about the mean price of a "
             "gallon of regular gasoline at all gas stations in the county?",
        n=(20, 50), est=(280, 520), moe=(4, 20)),
    "movies": dict(
        stem="A random sample of {n} movie theaters in a state was used to "
             "estimate the mean price of an adult evening ticket at the state's "
             "movie theaters. The estimate was {est}, with an associated margin "
             "of error of {moe}. Which of the following is a plausible statement "
             "about the mean price of an adult evening ticket at all movie "
             "theaters in the state?",
        n=(25, 80), est=(900, 1600), moe=(20, 80)),
    "coffee": dict(
        stem="Based on the prices at {n} randomly selected coffee shops in a "
             "city, the mean price of a small cup of coffee in the city is "
             "estimated to be {est}, with an associated margin of error of "
             "{moe}. Which of the following is a plausible statement about the "
             "mean price of a small cup of coffee at all coffee shops in the "
             "city?",
        n=(20, 60), est=(180, 450), moe=(5, 30)),
    "lunch": dict(
        stem="A school district surveyed {n} of its schools, chosen at random, "
             "and estimated that the mean price of a student lunch at the "
             "district's schools is {est}, with an associated margin of error "
             "of {moe}. Which of the following is a plausible statement about "
             "the mean price of a student lunch at all of the district's "
             "schools?",
        n=(15, 40), est=(200, 400), moe=(5, 20)),
}


def _usd(cents: Q) -> str:
    return "$" + dec(cents / 100, 2)


def mean_money(rng: random.Random, seed: int, *, ctx=None, n=None, est=None,
               moe=None, options=None, tier="easy") -> Item:
    """A mean price with a margin of error, and four statements about it.

    `est` and `moe` are in cents. `options` names the four statements a
    source item printed; a free draw takes the interval and three others.
    """
    key_ = ctx if ctx is not None else rng.choice(sorted(PRICES))
    c = PRICES[key_]
    n = int(n) if n is not None else rng.randint(*c["n"])
    est = Q(est) if est is not None else Q(rng.randint(*c["est"]))
    moe = Q(moe) if moe is not None else Q(rng.randint(*c["moe"]))
    if est.denominator != 1 or moe.denominator != 1:
        raise ItemError("a price is a whole number of cents")
    if moe <= 0 or est - moe <= 0:
        raise ItemError("the interval has to sit above zero")
    st = Study("mean", est, moe, n=n, random=True)
    lo, hi = est - moe, est + moe
    L, U, M = _usd(lo), _usd(hi), _usd(est)
    built = {
        "interval": (f"It is between {L} and {U}.",
                     Claim("parameter", "frame", "plausible", Band(lo, hi)),
                     "read the margin of error as though the sample spoke for "
                     "every location, when it gives only plausible values"),
        "outside": (f"It is either less than {L} or greater than {U}.",
                    Claim("parameter", "frame", "plausible", Outside(lo, hi)),
                    "turned the interval inside out and ruled out exactly the "
                    "values the margin of error makes plausible"),
        "below_lower": (f"It is less than {L}.",
                        Claim("parameter", "frame", "plausible", Band(None, lo)),
                        "read the bottom of the interval as a ceiling the mean "
                        "is below, rather than as the lowest plausible value"),
        "above_upper": (f"It is greater than {U}.",
                        Claim("parameter", "frame", "plausible", Band(hi, None)),
                        "read the top of the interval as a floor the mean is "
                        "above, rather than as the highest plausible value"),
        "point_exact": (f"It is exactly {M}.",
                        Claim("parameter", "frame", "certain", Only(est)),
                        "read a point estimate as an exact population value, "
                        "which no single sample can settle"),
        "greater_est": (f"It is greater than {M}.",
                        Claim("parameter", "frame", "plausible", Band(est, None)),
                        "read the margin of error as though it could only push "
                        "the value up from the estimate"),
        "less_est": (f"It is less than {M}.",
                     Claim("parameter", "frame", "plausible", Band(None, est)),
                     "read the margin of error as though it could only pull the "
                     "value down from the estimate"),
    }
    if options is None:
        others = [nm for nm in sorted(built) if nm != "interval"]
        rng.shuffle(others)
        options = ["interval"] + others[:3]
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
    stem = tidy(c["stem"].format(n=n, est=M, moe=_usd(moe)))
    why = (f"The margin of error gives plausible values for the mean from "
           f"{M} − {_usd(moe)} = {L} to {M} + {_usd(moe)} = {U}. It does not "
           f"make any value certain or rule one out.")
    P = dict(kind="sstat.mean_money", ctx=key_, n=n, estimate=str(est),
             margin=str(moe), texts=list(choices), specs=specs)
    return Item("sstat.mean_money", SKILL, tier, seed, stem, "mcq", E(0), letter,
                why, choices, reasons, list(choices), params=P)
