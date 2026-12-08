"""rate: y = m x, a unit rate and a proportional relationship (rate times time, price times count).

Roles:  rate   Qty   the amount per one unit of x; `per` names that unit
        x      Var   the count or the time (range)
        y      Var   the total (no range)
Text:   setup  the situation with {rate}, no question
        x_def  "the number of minutes the machine runs"
        y_def  "the number of bottles the machine fills"
Derived: y at every corner; inside limits["y"] if given.
Templates: rr.rate_expression, ineq.band_scale, rr.unit_rate, lin.model_equation (its rate frames).
"""
from .. import Case, Contract, Qty, Var


def derive(case, v):
    return {"y": v["rate"] * v["x"]}


CONTRACT = Contract("rate", "rt", ("rate", "x", "y"), ("setup", "x_def", "y_def"), derive=derive, doc=__doc__)

CASES = [
    Case("rt.bottling_line.bottles", "s1", "rate", "commerce", "a juice company", "fills bottles on a machine",
         roles={"rate": Qty("filling rate", "count", 40, 240, 10, kind="rate.production.minute", per="minute"),
                "x": Var("time", "minute", "t", 5, 60, 5, kind="time.task.minutes"),
                "y": Var("bottles filled", "count", "b")},
         text={"setup": "A machine at a juice company fills {rate} bottles per minute.",
               "x_def": "the number of minutes the machine runs",
               "y_def": "the number of bottles the machine fills"},
         model=("linear_functions/1.18",), note="small bottling lines fill 20 to 300 bottles a minute"),
    Case("rt.cyclist.commute", "s1", "rate", "transport", "a cyclist", "rides to work at a steady speed",
         roles={"rate": Qty("speed", "mile", 9, 16, 1, kind="speed.bicycle", per="hour"),
                "x": Var("time", "hour", "h", "0.25", 2, "0.25", kind="time.trip.hours"),
                "y": Var("distance", "mile", "d")},
         text={"setup": "A cyclist rides at a constant speed of {rate} per hour on a flat bike path.",
               "x_def": "the number of hours the cyclist rides",
               "y_def": "the distance, in miles, the cyclist rides"},
         model=("ratios_rates_proportions_and_units/1.12",), note="commuting cyclists average 10 to 16 mph"),
    Case("rt.court_reporter.words", "s1", "rate", "work", "a court reporter", "types a hearing word for word",
         roles={"rate": Qty("typing speed", "count", 160, 240, 10, kind="rate.typing.minute", per="minute"),
                "x": Var("time", "minute", "m", 10, 90, 5, kind="time.task.minutes"),
                "y": Var("words typed", "count", "w")},
         text={"setup": "A court reporter types an average of {rate} words per minute while recording a "
                        "hearing.",
               "x_def": "the number of minutes the reporter types",
               "y_def": "the number of words the reporter types"},
         model=("ratios_rates_proportions_and_units/2.16",),
         note="certified court reporters type 180 to 225 words a minute on a stenotype"),
]
