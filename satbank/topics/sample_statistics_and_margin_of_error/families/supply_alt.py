"""New situations for the three easy grid-ins in `supply.py` (wave m1).

Each sibling is its parent's mathematics in other settings, with the parent's
three wrong answers:

* `sstat.sample_percent_grid_alt1`: k of n in a random sample, as a percent;
* `sstat.population_estimate_grid_alt1`: a sample's percent applied to a
  population whose size the stem states;
* `sstat.margin_lower_grid_alt1`: the lower end of estimate +- margin, for a
  percent or for a mean measured in the scenario's own units.

Every stem is one step with friendly numbers, like the parents, and every
number the page prints comes from `rng`. The percent and the population are
drawn so that the answer is a whole number, so nothing rounds.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes

__all__ = ["sample_percent_alt", "population_estimate_alt", "interval_lower_alt",
           "PERCENT_CTX", "ESTIMATE_CTX", "LOWER_CTX"]


# ------------------------------------------------ k of n, as a percent

# stem takes {n} and {count}; n is drawn from (lo, hi, step) and the percent
# from pct=(lo, hi) in steps of 5, a share that is realistic for the situation
PERCENT_CTX = {
    "trout": dict(
        stem="A biologist caught {n} fish at random from a lake and found that "
             "{count} of them were trout. What percent of the fish caught were "
             "trout?",
        pct=(20, 60),
        n=(100, 400, 20)),
    "tax": dict(
        stem="Of {n} randomly selected voters in a county, {count} said they "
             "would vote for a new library tax. What percent of the selected "
             "voters said they would vote for the tax?",
        pct=(35, 65),
        n=(400, 2000, 100)),
    "bulbs": dict(
        stem="A factory inspector tested a random sample of {n} light bulbs, and "
             "{count} of the bulbs passed every test. What percent of the tested "
             "bulbs passed every test?",
        pct=(70, 95),
        n=(200, 1000, 20)),
    "hotel": dict(
        stem="In a survey of {n} randomly chosen hotel guests, {count} rated "
             "their stay as excellent. What percent of the surveyed guests rated "
             "their stay as excellent?",
        pct=(25, 70),
        n=(100, 800, 20)),
    "runners": dict(
        stem="At a regional track meet, {count} of {n} randomly selected runners "
             "said they train at least five days a week. What percent of the "
             "selected runners train at least five days a week?",
        pct=(30, 75),
        n=(60, 240, 20)),
    "seeds": dict(
        stem="Researchers planted {n} seeds chosen at random from a large batch, "
             "and {count} of the seeds sprouted within a week. What percent of "
             "the planted seeds sprouted within a week?",
        pct=(55, 95),
        n=(100, 600, 20)),
    "museum": dict(
        stem="A museum gave a short survey to {n} visitors selected at random. "
             "Of these visitors, {count} said that the sculpture garden was "
             "their favorite exhibit. What percent of the surveyed visitors "
             "named the sculpture garden as their favorite exhibit?",
        pct=(20, 55),
        n=(100, 500, 20)),
    "salad": dict(
        stem="A cafeteria manager asked a random sample of {n} students which "
             "lunch line they prefer, and {count} of the students chose the salad "
             "bar. What percent of the students asked chose the salad bar?",
        pct=(15, 45),
        n=(100, 500, 20)),
}


def _draw(rng: random.Random, spec: tuple) -> int:
    lo, hi, step = spec
    return rng.randrange(lo, hi + 1, step)


def sample_percent_alt(rng: random.Random, seed: int) -> Item:
    ctx = rng.choice(sorted(PERCENT_CTX))
    c = PERCENT_CTX[ctx]
    n = _draw(rng, c["n"])
    pct = rng.randrange(c["pct"][0], c["pct"][1] + 1, 5)
    if (n * pct) % 100:
        raise ItemError("the count in the sample has to be a whole number")
    count = n * pct // 100
    key = E(pct)
    return Item(
        "sstat.sample_percent_grid_alt1", "sample statistics", "easy", seed,
        c["stem"].format(n=f"{n:,}", count=f"{count:,}"),
        "spr", key, key.gridin(),
        f"The sample percentage is {count}/{n} × 100 = {pct}.",
        params={"kind": "sstat_supply_percent_alt1", "ctx": ctx, "n": n,
                "count": count},
        spr_mistakes=gridin_mistakes(key, [
            Mis("gave the number in the sample rather than the percentage", E(count)),
            Mis("gave the percent of the sample that the question leaves out",
                E(100 - pct)),
            Mis("used the fraction as a percentage without multiplying by 100",
                E(pct / 100)),
        ]),
    )


# ------------------------------------------- a percent of a stated population

# stem takes {population} and {pct}; population is drawn from (lo, hi, step)
# and the percent from pct=(lo, hi) in steps of 5
ESTIMATE_CTX = {
    "orchard": dict(
        stem="An orchard has {population} apple trees. Based on a random sample "
             "of the trees, {pct}% of the trees in the orchard are estimated to "
             "need pruning. Based on this estimate, about how many trees in the "
             "orchard need pruning?",
        pct=(10, 40),
        population=(400, 3000, 100)),
    "gardens": dict(
        stem="A random sample of the {population} households in a town shows "
             "that {pct}% of them have a vegetable garden. Using this result, "
             "about how many of the town's households have a vegetable garden?",
        pct=(15, 45),
        population=(1000, 9000, 100)),
    "marathon": dict(
        stem="There are {population} registered runners in a city marathon. A "
             "random sample of the runners suggests that {pct}% of all the "
             "registered runners are running the race for the first time. "
             "According to this estimate, about how many of the registered "
             "runners are running the race for the first time?",
        pct=(20, 50),
        population=(2000, 9000, 100)),
    "tiles": dict(
        stem="A warehouse holds {population} boxes of floor tiles. From a random "
             "sample, an inspector estimates that {pct}% of the boxes contain at "
             "least one cracked tile. Based on the inspector's estimate, about "
             "how many boxes in the warehouse contain at least one cracked tile?",
        pct=(5, 25),
        population=(500, 4000, 100)),
    "seniors": dict(
        stem="A survey of a random sample of a county's {population} high school "
             "seniors estimates that {pct}% of them plan to attend college in "
             "the fall. Based on the survey, about how many of the county's high "
             "school seniors plan to attend college in the fall?",
        pct=(40, 80),
        population=(1000, 6000, 100)),
    "clinic": dict(
        stem="Based on a random sample of its records, a clinic estimates that "
             "{pct}% of its {population} patients are due for a flu shot. About "
             "how many of the clinic's patients are due for a flu shot?",
        pct=(30, 70),
        population=(800, 5000, 100)),
    "tickets": dict(
        stem="A museum sold {population} tickets last month. A random sample of "
             "the ticket holders indicates that {pct}% of them were visiting the "
             "museum for the first time. Based on this sample, about how many of "
             "last month's ticket holders were first-time visitors?",
        pct=(20, 60),
        population=(2000, 9000, 100)),
    "campers": dict(
        stem="A state park recorded {population} campers last summer. A random "
             "sample of these campers suggests that {pct}% of them brought a dog. "
             "Based on the sample, about how many of last summer's campers "
             "brought a dog?",
        pct=(10, 35),
        population=(2000, 9000, 100)),
}


def population_estimate_alt(rng: random.Random, seed: int) -> Item:
    ctx = rng.choice(sorted(ESTIMATE_CTX))
    c = ESTIMATE_CTX[ctx]
    population = _draw(rng, c["population"])
    pct = rng.randrange(c["pct"][0], c["pct"][1] + 1, 5)
    if (population * pct) % 100:
        raise ItemError("the estimate has to be a whole number")
    estimate = population * pct // 100
    key = E(estimate)
    return Item(
        "sstat.population_estimate_grid_alt1", "using a sample estimate", "easy",
        seed,
        c["stem"].format(population=f"{population:,}", pct=pct),
        "spr", key, key.gridin(),
        f"Estimate {pct}% of {population:,}: {population:,} × {pct}/100 = "
        f"{estimate:,}.",
        params={"kind": "sstat_supply_estimate_alt1", "ctx": ctx,
                "population": population, "percent": pct},
        spr_mistakes=gridin_mistakes(key, [
            Mis("gave the percent as a count", E(pct)),
            Mis("estimated the part of the population the question leaves out",
                E(population - estimate)),
            Mis("treated the percent as a whole-number multiplier",
                E(population * pct)),
        ]),
    )


# ------------------------------------------------ the lower end of an interval

# stem takes {e} and {m}; e and m are drawn from (lo, hi)
LOWER_CTX = {
    "highway": dict(
        stem="A poll of randomly selected voters in a state estimates that {e}% "
             "of the state's voters favor a new highway plan, with a margin of "
             "error of {m} percentage points. What is the smallest value, in "
             "percent, in the interval of plausible values for the percent of "
             "the state's voters who favor the plan?",
        e=(30, 70), m=(2, 6)),
    "commute": dict(
        stem="Based on a random sample of commuters, the mean commute time in a "
             "city is estimated to be {e} minutes, with a margin of error of {m} "
             "minutes. What is the lower endpoint, in minutes, of the interval "
             "of plausible values for the mean commute time in the city?",
        e=(20, 60), m=(2, 8)),
    "spruce": dict(
        stem="Researchers measured a random sample of the spruce trees in a "
             "forest. They estimated that the mean height of the spruce trees in "
             "the forest is {e} feet, with a margin of error of {m} feet. What is "
             "the lower endpoint, in feet, of the interval of plausible values "
             "for the mean height?",
        e=(40, 90), m=(2, 8)),
    "corn": dict(
        stem="According to a survey of randomly selected farms in a region, {e}% "
             "of the region's farms grow corn. The survey's margin of error is "
             "{m} percentage points. What is the smallest percent in the "
             "interval of plausible values for the percent of the region's farms "
             "that grow corn?",
        e=(25, 75), m=(2, 7)),
    "renew": dict(
        stem="From a random sample of its season-ticket holders, a hockey team "
             "estimates that {e}% of them will renew their tickets next season. "
             "If the estimate has a margin of error of {m} percentage points, "
             "what is the lower endpoint, in percent, of the interval of "
             "plausible values?",
        e=(50, 85), m=(2, 9)),
    "battery": dict(
        stem="Tests on a random sample of batteries from a production run give "
             "an estimated mean battery life of {e} hours, with a margin of "
             "error of {m} hours. What is the lower endpoint, in hours, of the "
             "interval of plausible values for the mean battery life?",
        e=(20, 80), m=(2, 9)),
    "reading": dict(
        stem="A school district surveyed a random sample of its students about "
             "reading. The survey estimates that the district's students read "
             "for a mean of {e} minutes each day, with a margin of error of {m} "
             "minutes. What is the lower endpoint, in minutes, of the interval "
             "of plausible values for this mean?",
        e=(20, 50), m=(2, 6)),
    "water": dict(
        stem="A nutrition study of randomly selected adults in a city estimates "
             "that the city's adults drink a mean of {e} ounces of water each "
             "day, with a margin of error of {m} ounces. What is the lower "
             "endpoint, in ounces, of the interval of plausible values for this "
             "mean?",
        e=(30, 70), m=(2, 8)),
}


def interval_lower_alt(rng: random.Random, seed: int) -> Item:
    ctx = rng.choice(sorted(LOWER_CTX))
    c = LOWER_CTX[ctx]
    estimate = rng.randint(*c["e"])
    margin = rng.randint(*c["m"])
    if estimate - 2 * margin <= 0:
        raise ItemError("the interval has to sit well above zero")
    key = E(estimate - margin)
    return Item(
        "sstat.margin_lower_grid_alt1", "margin of error", "easy", seed,
        c["stem"].format(e=estimate, m=margin),
        "spr", key, key.gridin(),
        f"Subtract the margin from the estimate: {estimate} − {margin} = "
        f"{estimate - margin}.",
        params={"kind": "sstat_supply_lower_alt1", "ctx": ctx,
                "estimate": estimate, "margin": margin},
        spr_mistakes=gridin_mistakes(key, [
            Mis("added the margin to find the upper endpoint", E(estimate + margin)),
            Mis("used the point estimate as the lower endpoint", E(estimate)),
            Mis("subtracted twice the margin", E(estimate - 2 * margin)),
        ]),
    )
