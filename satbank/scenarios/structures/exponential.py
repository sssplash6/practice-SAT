"""exponential: an amount that grows (sign +1) or decays (sign -1) by a fixed percent each period.

Roles:  start  Qty   the amount at t = 0
        pct    Qty   the percent change per period (unit "percent")
        t      Var   the number of periods (range: what a template may ask about)
Extra:  period       the period unit: "year", "month", "week", "day", "hour"
Text:   setup  the situation with {start} and {pct} and the period, no question
        t_def  "the number of years since 2020"
        y_def  "the number of members of the club"
Derived: end = start x (1 + sign x pct/100)^t at the corners; above 0; limits["end"] if given. A population
         that would pass a believable size within the range of t fails.
Templates: nlfunc.exp_rate, nlfunc.exp_model, nlfunc.exp_reach, nlfunc.exp_period, nlfunc.interpret_value.
"""
from fractions import Fraction as F

from .. import Case, Contract, Qty, Var


def derive(case, v):
    factor = 1 + case.sign * F(v["pct"]) / 100
    return {"end": v["start"] * factor ** int(v["t"])}


CONTRACT = Contract("exponential", "ex", ("start", "pct", "t"), ("setup", "t_def", "y_def"), derive=derive,
                    doc=__doc__)

CASES = [
    Case("ex.hiking_club.members", "s1", "exponential", "sport", "a hiking club", "grows its membership",
         roles={"start": Qty("members", "count", 40, 200, 10, kind="count.people.event"),
                "pct": Qty("growth", "percent", 5, 20, 1, kind="percent.growth.year"),
                "t": Var("time", "year", "t", 1, 8, 1, whole=True, kind="time.model.years")},
         text={"setup": "A hiking club had {start} members at the end of 2020. The number of members has "
                        "increased by {pct} each year since then.",
               "t_def": "the number of years after 2020", "y_def": "the number of members of the club"},
         extra={"period": "year"}, model=("nonlinear_functions/1.8",), limits={"end": (40, 1000)},
         note="clubs grow 5% to 20% a year when they grow"),
    Case("ex.used_car.value", "s1", "exponential", "money", "a car owner", "watches a car lose value",
         roles={"start": Qty("value", "dollar", 18000, 42000, 1000, kind="price.vehicle"),
                "pct": Qty("loss", "percent", 8, 20, 1, kind="percent.decay.year"),
                "t": Var("time", "year", "t", 1, 10, 1, whole=True, kind="time.model.years")},
         text={"setup": "A car was worth {start} when it was bought. Its value decreases by {pct} each year.",
               "t_def": "the number of years after the car was bought", "y_def": "the value, in dollars, of the car"},
         sign=-1, extra={"period": "year"}, model=("nonlinear_functions/2.2",),
         note="cars lose about 10% to 20% of their value a year"),
    Case("ex.sourdough.starter", "s1", "exponential", "food", "a baker", "feeds a sourdough starter",
         roles={"start": Qty("starter", "milliliter", 100, 300, 20, kind="volume.container.small"),
                "pct": Qty("growth", "percent", 9, 18, 1, kind="percent.growth.fast"),
                "t": Var("time", "hour", "h", 1, 6, 1, whole=True, kind="time.experiment.hours")},
         text={"setup": "A baker's sourdough starter has a volume of {start} just after a feeding. As it rises, "
                        "its volume increases by {pct} each hour.",
               "t_def": "the number of hours after the feeding",
               "y_def": "the volume, in milliliters, of the starter"},
         extra={"period": "hour"}, model=("nonlinear_functions/2.3",), limits={"end": (100, 1000)},
         note="a starter rises in volume, not mass (its mass is fixed between feedings), and roughly doubles "
              "in 4 to 8 hours: 9% to 18% an hour (blind solve of task 3 wave 2)"),
]
