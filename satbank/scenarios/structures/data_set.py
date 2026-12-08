"""data_set: one measurement taken on each member of a group (the data for a mean, a median, a range, a spread).

Roles:  value  Qty   one member's measurement: lo..hi is the believable spread of single values
        n      Var   how many members (whole, range)
Text:   setup        introduces the group and the measurement with {n}: "A gardener weighed each of the {n}
                     pumpkins grown in her garden." (no question)
        member_one   "pumpkin"       member_many  "pumpkins"
        measure      "the weight, in pounds, of each pumpkin" (what one value is, with its unit)
Derived: the range of the values; lo must be above 0 unless the unit allows negatives (temperature).
Templates: ovd.* (new_data_set, hist_mean_gap, freq_stat, dot_pair, sd_compare), prob.freq_grouped.
"""
from .. import Case, Contract, Qty, Var


def derive(case, v):
    return {"spread": v["value"]}


CONTRACT = Contract("data_set", "ds", ("value", "n"), ("setup", "member_one", "member_many", "measure"),
                    derive=derive, doc=__doc__)

CASES = [
    Case("ds.garden.pumpkins", "s1", "data_set", "agriculture", "a gardener", "weighs her pumpkins",
         roles={"value": Qty("weight", "pound", 4, 30, 1, kind="mass.produce"),
                "n": Var("pumpkins", "count", "n", 7, 25, 1, whole=True, kind="count.plants")},
         text={"setup": "A gardener weighed each of the {n} pumpkins she grew this season.",
               "member_one": "pumpkin", "member_many": "pumpkins",
               "measure": "the weight, in pounds, of each pumpkin"},
         model=("one_variable_data/1.1",), note="garden pumpkins weigh 5 to 30 pounds"),
    Case("ds.call_center.calls", "s1", "data_set", "work", "a call center manager", "counts calls per shift",
         roles={"value": Qty("calls", "count", 12, 60, 1, kind="count.items.sold.day"),
                "n": Var("shifts", "count", "n", 8, 30, 1, whole=True, kind="count.items.small")},
         text={"setup": "A call center manager recorded the number of calls answered during each of {n} "
                        "evening shifts.",
               "member_one": "shift", "member_many": "shifts", "measure": "the number of calls answered in each shift"},
         model=("one_variable_data/1.3",), note="an evening shift answers a few dozen calls"),
    Case("ds.swim_team.times", "s1", "data_set", "sport", "a swim coach", "times a 50-meter freestyle",
         roles={"value": Qty("time", "second", 26, 40, 1, kind="time.event.seconds"),
                "n": Var("swimmers", "count", "n", 6, 20, 1, whole=True, kind="count.people.small")},
         text={"setup": "A swim coach recorded the time each of the {n} swimmers on a high school team took to "
                        "swim 50 meters freestyle.",
               "member_one": "swimmer", "member_many": "swimmers",
               "measure": "the time, in seconds, each swimmer took"},
         model=("one_variable_data/1.6",), note="high school 50-meter freestyle times are 24 to 40 seconds"),
]
