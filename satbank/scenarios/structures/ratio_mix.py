"""ratio_mix: two parts of one whole in a ratio, or a mixture of two ingredients (same unit for both).

Roles:  a, b   Qty   the two parts, in one unit
Text:   setup  the situation with {a} and {b}
        a_one  the first part's noun, singular or mass noun: "blue paint"
        b_one  "yellow paint"
        whole  the mixture or the whole: "the green paint"
Derived: total = a + b and the ratio a/b, which must lie between 1/20 and 20.
Templates: le2.mixture_solve, le2.model_percent, rr.mix_statement, rr.partner, rr.ratio_expression.
Not every case is a batch someone mixes again: NOT_MIXES lists the cases that are two parts of one whole or a single serving (a day's
drive, a resort's terrain, a paycheck). A template that says "a batch", "mixes" or "a second batch" draws with
where=lambda c: c.id not in NOT_MIXES (case reviewer W7, 2026-12-07).
"""
from fractions import Fraction as F

from .. import Case, Contract, Qty


def derive(case, v):
    if not F(1, 20) <= v["a"] / v["b"] <= 20:
        raise ValueError(f"ratio {v['a']}:{v['b']} is outside 1:20 to 20:1")
    return {"total": v["a"] + v["b"]}


NOT_MIXES = frozenset({
    "rm.road_trip.highway", "rm.hiking_club.trail", "rm.tour_bus.stops", "rm.wetland.marsh", "rm.ski_resort.terrain",
    "rm.dietitian.meal", "rm.paycheck.savings", "rm.painting_crew.day", "rm.soil_lab.sample", "rm.solar_farm.output",
    "rm.video_editor.files", "rm.swim_team.practice", "rm.dog_owner.dinner",
})


CONTRACT = Contract("ratio_mix", "rm", ("a", "b"), ("setup", "a_one", "b_one", "whole"), derive=derive,
                    doc=__doc__)

CASES = [
    Case("rm.cafe.lemonade", "s1", "ratio_mix", "food", "a cafe", "mixes lemonade from a concentrate",
         roles={"a": Qty("lemon concentrate", "cup", 2, 8, 1, kind="volume.container.small"),
                "b": Qty("water", "cup", 6, 30, 2, kind="volume.container.small")},
         text={"setup": "To make a batch of lemonade, a cafe stirs {a} of lemon concentrate into {b} of cold water.",
               "a_one": "lemon concentrate", "b_one": "water", "whole": "the lemonade"},
         model=("ratios_rates_proportions_and_units/1.1",), note="concentrates are diluted about 1 part to 3 to 5"),
    Case("rm.trail_mix.nuts", "s1", "ratio_mix", "food", "a grocery store", "sells a trail mix by the pound",
         roles={"a": Qty("peanuts", "pound", 3, 20, 1, kind="mass.produce"),
                "b": Qty("raisins", "pound", 2, 15, 1, kind="mass.produce")},
         text={"setup": "A grocery store makes a batch of trail mix from {a} of peanuts and {b} of raisins.",
               "a_one": "peanuts", "b_one": "raisins", "whole": "the trail mix"},
         model=("ratios_rates_proportions_and_units/1.3",), note="bulk bins are refilled 5 to 40 pounds at a time"),
    Case("rm.concrete.sand_cement", "s1", "ratio_mix", "build", "a contractor", "mixes concrete for a patio",
         roles={"a": Qty("sand", "pound", 100, 400, 20, kind="mass.material.batch"),
                "b": Qty("cement", "pound", 50, 200, 10, kind="mass.material.batch")},
         text={"setup": "For a patio, a contractor mixes {a} of sand with {b} of cement.",
               "a_one": "sand", "b_one": "cement", "whole": "the dry mix"},
         model=("ratios_rates_proportions_and_units/1.6",),
         note="concrete is about 2 to 3 parts sand to 1 part cement; a patio takes a few hundred pounds"),
]
