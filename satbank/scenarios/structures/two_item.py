"""two_item: two kinds of item, each with its own price (or weight, or points), and a total: a x + b y = c.

Roles:  price_a, price_b  Qty   what one item of each kind costs, weighs or is worth (one unit for both;
                                `per` stays None: the item is named by a_one and b_one)
        n_a, n_b          Var   how many of each (whole, ranges)
        total             Var   the total (no range)
Text:   setup    names the seller or the place and the two items, no numbers:
                 "A movie theater sells small and large bags of popcorn."
        a_def    "the number of small bags sold"            b_def  "the number of large bags sold"
        a_one    "small bag"                               b_one  "large bag"
        total_def a phrase that takes {total}: "Its popcorn sales totaled {total} last weekend."
        measure  "price" (or "weight", "number of points"): what one item's number is
Derived: total = price_a x n_a + price_b x n_b at the corners; inside limits["total"]. price_a < price_b
         (the a item is the cheaper, lighter or lower one), so a template can ask for either by name.
Templates: le2.coefficient_gridin, le2.graph_combinations, le2.graph_budget_equation, le2.graph_unit_mass,
           le2.interpret_coefficient, sys.model_total_value, sys.relation_pair.
"""
from .. import Case, Contract, Qty, Var


def derive(case, v):
    return {"total": v["price_a"] * v["n_a"] + v["price_b"] * v["n_b"]}


CONTRACT = Contract("two_item", "ti", ("price_a", "price_b", "n_a", "n_b", "total"),
                    ("setup", "a_def", "b_def", "a_one", "b_one", "total_def", "measure"), derive=derive,
                    doc=__doc__)

CASES = [
    Case("ti.farm_stand.eggs_honey", "s1", "two_item", "agriculture", "a farm stand",
         "sells cartons of eggs and jars of honey",
         roles={"price_a": Qty("price of a carton of eggs", "dollar", "3.25", "6.50", "0.25", kind="price.grocery"),
                "price_b": Qty("price of a jar of honey", "dollar", "7.50", 14, "0.25", kind="price.grocery"),
                "n_a": Var("cartons sold", "count", "x", 10, 90, 1, whole=True, kind="count.items.sold.day"),
                "n_b": Var("jars sold", "count", "y", 5, 50, 1, whole=True, kind="count.items.sold.day"),
                "total": Var("sales", "dollar")},
         text={"setup": "A farm stand sells cartons of eggs and jars of honey.",
               "a_def": "the number of cartons of eggs sold", "b_def": "the number of jars of honey sold",
               "a_one": "carton of eggs", "b_one": "jar of honey",
               "total_def": "On Saturday, its sales of these two items totaled {total}.", "measure": "price"},
         model=("linear_equations_in_two_variables/1.1", "linear_equations_in_two_variables/1.30"),
         limits={"total": (50, 1500)}, note="farm-stand eggs $3 to $7 a dozen, local honey $7 to $15 a jar"),
    Case("ti.ice_rink.skate_rentals", "s1", "two_item", "sport", "an ice rink",
         "rents skates to children and adults",
         roles={"price_a": Qty("price of a child's rental", "dollar", "3.50", 6, "0.25", kind="fee.per_use"),
                "price_b": Qty("price of an adult's rental", "dollar", "6.50", 10, "0.25", kind="fee.per_use"),
                "n_a": Var("child rentals", "count", "x", 20, 150, 1, whole=True, kind="count.items.sold.day"),
                "n_b": Var("adult rentals", "count", "y", 20, 150, 1, whole=True, kind="count.items.sold.day"),
                "total": Var("rental income", "dollar")},
         text={"setup": "An ice rink rents skates to children and to adults at two different prices.",
               "a_def": "the number of child skate rentals", "b_def": "the number of adult skate rentals",
               "a_one": "child skate rental", "b_one": "adult skate rental",
               "total_def": "Last Sunday, the rink collected {total} in skate rentals.", "measure": "price"},
         model=("linear_equations_in_two_variables/1.1", "bluebook/t5.m1.14"),
         limits={"total": (100, 2500)}, note="public-session skate rental $4 to $10"),
    Case("ti.craft_fair.cards_posters", "s1", "two_item", "art", "an artist",
         "sells greeting cards and posters at a craft fair",
         roles={"price_a": Qty("price of a greeting card", "dollar", "1.50", 4, "0.25", kind="price.craft_item"),
                "price_b": Qty("price of a poster", "dollar", 9, 24, "0.50", kind="price.craft_item"),
                "n_a": Var("cards", "count", "x", 20, 200, 1, whole=True, kind="count.items.sold.day"),
                "n_b": Var("posters", "count", "y", 5, 60, 1, whole=True, kind="count.items.sold.day"),
                "total": Var("sales", "dollar")},
         text={"setup": "At a craft fair, an artist sells printed greeting cards and posters of her paintings.",
               "a_def": "the number of greeting cards sold", "b_def": "the number of posters sold",
               "a_one": "greeting card", "b_one": "poster",
               "total_def": "Her sales of cards and posters at the fair totaled {total}.", "measure": "price"},
         model=("linear_equations_in_two_variables/1.30",), limits={"total": (60, 2500)},
         note="craft-fair cards $2 to $6, art prints $10 to $40"),
]
