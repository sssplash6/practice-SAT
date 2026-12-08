"""survey: a random sample from a population, a share of the sample with some trait, and an estimate.

Roles:  population  Qty   the size of the whole group (count)
        sample      Qty   how many were surveyed (count)
        share       Qty   the percent of the sample with the trait (unit "percent")
Text:   setup       who surveyed whom, with {sample} and {population}, and how they were chosen (at random)
        member_one  "resident"          member_many  "residents"
        trait       a verb phrase: "support building a new skate park"
Derived: estimate = population x share/100; sample must be smaller than population at every corner.
Templates: esc.* (sample_quality, generalize, inference), sstat.*, prob.two_way.* (their scene words).
"""
from .. import Case, Contract, Qty


def derive(case, v):
    if v["sample"] >= v["population"]:
        raise ValueError("the sample is not smaller than the population")
    return {"estimate": v["population"] * v["share"] / 100}


CONTRACT = Contract("survey", "sv", ("population", "sample", "share"), ("setup", "member_one", "member_many", "trait"),
                    derive=derive, doc=__doc__)

CASES = [
    Case("sv.town.skate_park", "s1", "survey", "civic", "a town council", "asks residents about a skate park",
         roles={"population": Qty("residents", "count", 8000, 40000, 1000, kind="count.people.town"),
                "sample": Qty("residents surveyed", "count", 200, 600, 50, kind="count.sample"),
                "share": Qty("in favor", "percent", 30, 75, 1, kind="percent.share")},
         text={"setup": "A town council selected {sample} of the town's {population} adult residents at random "
                        "and asked each of them about a proposed skate park.",
               "member_one": "resident", "member_many": "residents",
               "trait": "support building the skate park"},
         model=("sample_statistics_and_margin_of_error/1.1", "evaluating_statistical_claims/3.5"),
         note="town surveys reach a few hundred of tens of thousands"),
    Case("sv.orchard.apple_spots", "s1", "survey", "agriculture", "an orchard manager", "inspects apples for spots",
         roles={"population": Qty("apples harvested", "count", 20000, 90000, 1000, kind="count.items.sold.period"),
                "sample": Qty("apples inspected", "count", 100, 400, 20, kind="count.sample"),
                "share": Qty("with spots", "percent", 2, 15, 1, kind="percent.share")},
         text={"setup": "An orchard manager selected {sample} apples at random from the {population} apples "
                        "harvested this week and inspected each one.",
               "member_one": "apple", "member_many": "apples", "trait": "have brown spots on the skin"},
         model=("sample_statistics_and_margin_of_error/1.2",), note="quality checks sample a few hundred fruit"),
    Case("sv.transit.commute_time", "s1", "survey", "transport", "a transit agency", "asks riders about crowding",
         roles={"population": Qty("weekday riders", "count", 30000, 150000, 5000, kind="count.people.town"),
                "sample": Qty("riders surveyed", "count", 300, 900, 50, kind="count.sample"),
                "share": Qty("found the trains crowded", "percent", 25, 80, 1, kind="percent.share")},
         text={"setup": "A transit agency surveyed {sample} riders selected at random from the {population} "
                        "people who ride its trains on a typical weekday.",
               "member_one": "rider", "member_many": "riders", "trait": "say their morning train is often too crowded"},
         model=("sample_statistics_and_margin_of_error/2.1",), note="rider surveys of a few hundred"),
]
