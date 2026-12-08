"""percent: a percent of an amount, and an amount changed by a percent (increase when sign is +1, decrease -1).

Roles:  base  Qty   the starting amount
        pct   Qty   the percent (unit "percent")
Text:   setup     the situation with {base} and {pct}
        base_def  "the regular price of the jacket"
        new_def   "the sale price of the jacket"
Derived: new = base x (100 + sign x pct)/100 at every corner; must stay above 0; limits["new"] if given.
Templates: pct.growth_factor, pct.of, pct.increase_decrease, pct.cost_from_sale, le2.model_percent.
"""
from .. import Case, Contract, Qty


def derive(case, v):
    return {"new": v["base"] * (100 + case.sign * v["pct"]) / 100, "part": v["base"] * v["pct"] / 100}


CONTRACT = Contract("percent", "pc", ("base", "pct"), ("setup", "base_def", "new_def"), derive=derive, doc=__doc__)

CASES = [
    Case("pc.outdoor_store.jacket_sale", "s1", "percent", "commerce", "an outdoor store", "puts rain jackets on sale",
         roles={"base": Qty("regular price", "dollar", 60, 140, 10, kind="price.clothing"),
                "pct": Qty("discount", "percent", 10, 40, 5, kind="percent.discount")},
         text={"setup": "An outdoor store sells a rain jacket for {base}. During a sale, the price of the "
                        "jacket is reduced by {pct}.",
               "base_def": "the regular price of the jacket", "new_def": "the sale price of the jacket"},
         sign=-1, model=("percentages/1.1",), note="rain jackets $50 to $200; sales 10% to 50% off"),
    Case("pc.library.cardholders", "s1", "percent", "civic", "a town library", "counts its cardholders",
         roles={"base": Qty("cardholders", "count", 2400, 9600, 100, kind="count.people.town"),
                "pct": Qty("increase", "percent", 2, 15, 1, kind="percent.growth.year")},
         text={"setup": "A town library had {base} cardholders at the start of last year. By the end of the "
                        "year, the number of cardholders had increased by {pct}.",
               "base_def": "the number of cardholders at the start of the year",
               "new_def": "the number of cardholders at the end of the year"},
         model=("percentages/1.15",), note="a town library serves a few thousand to tens of thousands"),
    Case("pc.bakery.flour_cost", "s1", "percent", "food", "a bakery", "pays more for flour",
         roles={"base": Qty("monthly flour cost", "dollar", 400, 1600, 50, kind="money.business_total"),
                "pct": Qty("increase", "percent", 4, 30, 2, kind="percent.change.moderate")},
         text={"setup": "A bakery spent {base} on flour in March. In April, it spent {pct} more on flour "
                        "than in March.",
               "base_def": "the amount the bakery spent on flour in March",
               "new_def": "the amount the bakery spent on flour in April"},
         model=("percentages/2.4",), note="a small bakery buys a few hundred to a few thousand dollars of flour a month"),
]
