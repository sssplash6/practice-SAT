"""initial_rate: y = b + m x, a starting amount plus (or minus) a constant rate.

Roles:  fixed  Qty   the starting or one-time amount (b)
        rate   Qty   the amount per unit of x (m); `per` names that unit
        x      Var   what is counted or timed (range: the values a template may use)
        y      Var   the total or the amount at x (no range)
Text:   setup  the situation with {fixed} and {rate}, one or two sentences, no question
        x_def  "the number of hours the tractor is rented"   (lower case, no final period)
        y_def  "the total cost, in dollars, of renting the tractor"
sign:   +1 when y grows with x, -1 when it falls (a tank draining, a balance paid down)
Derived: y at every corner of fixed, rate and x; y must stay at 0 or more, and inside limits["y"] if given.
Templates: lin.model_value, lin.graph_read, le2.rate_plus_fixed, lin1.model_context, lin1.context_solve.
"""
from .. import Case, Contract, Qty, Var


def derive(case, v):
    return {"y": v["fixed"] + case.sign * v["rate"] * v["x"]}


CONTRACT = Contract("initial_rate", "ir", ("fixed", "rate", "x", "y"), ("setup", "x_def", "y_def"),
                    derive=derive, doc=__doc__)

CASES = [
    Case("ir.equipment_yard.tractor", "s1", "initial_rate", "agriculture", "a farmer",
         "rents a tractor from an equipment yard",
         roles={"fixed": Qty("delivery fee", "dollar", 25, 90, 5, kind="fee.delivery"),
                "rate": Qty("rental charge", "dollar", 40, 95, 5, kind="rate.hourly.rental", per="hour"),
                "x": Var("time", "hour", "h", 2, 10, 1, whole=True, kind="time.rental.hours"),
                "y": Var("total cost", "dollar", "C")},
         text={"setup": "Renting a tractor from an equipment yard costs {rate} per hour plus a one-time "
                        "delivery fee of {fixed}.",
               "x_def": "the number of hours the tractor is rented",
               "y_def": "the total cost, in dollars, of renting the tractor"},
         model=("linear_functions/1.18", "bluebook/t10.m1.7"),
         note="compact tractor rental is about $40 to $120 an hour; delivery $25 to $150", limits={"y": (0, 1200)}),
    Case("ir.rain_barrel.drain", "s1", "initial_rate", "home", "a homeowner",
         "drains a rain barrel to water a garden",
         roles={"fixed": Qty("water in the barrel", "gallon", 40, 80, 5, kind="volume.tank"),
                "rate": Qty("draining rate", "gallon", "1.5", 4, "0.5", kind="rate.flow.gallon_min", per="minute"),
                "x": Var("time", "minute", "t", 1, 10, 1, kind="time.task.minutes"),
                "y": Var("water left", "gallon", "w")},
         text={"setup": "A rain barrel holds {fixed} of water. When its spigot is opened, water drains from "
                        "the barrel at a constant rate of {rate} per minute.",
               "x_def": "the number of minutes since the spigot was opened",
               "y_def": "the number of gallons of water left in the barrel"},
         sign=-1, model=("linear_equations_in_one_variable/1.10",),
         note="rain barrels hold 50 to 80 gallons; a garden spigot drains 1 to 5 gallons a minute"),
    Case("ir.phone_plan.data", "s1", "initial_rate", "tech", "a phone company",
         "charges a monthly fee plus a charge for each gigabyte of data",
         roles={"fixed": Qty("monthly fee", "dollar", 15, 45, 5, kind="fee.monthly"),
                "rate": Qty("charge per gigabyte", "dollar", 2, 10, 1, kind="rate.per_gigabyte", per="gigabyte"),
                "x": Var("data used", "gigabyte", "g", 1, 8, 1, kind=""),
                "y": Var("monthly bill", "dollar", "B")},
         text={"setup": "A phone plan costs {fixed} each month plus {rate} for each gigabyte of data used "
                        "that month.",
               "x_def": "the number of gigabytes of data used in a month",
               "y_def": "the total charge, in dollars, for that month"},
         model=("linear_inequalities/2.16",), note="prepaid plans $15 to $60 a month; pay-per-gigabyte $2 to $15"),
]
