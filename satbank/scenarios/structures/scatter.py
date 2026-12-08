"""scatter: two measurements taken on each member of a group, with a linear trend (sign +1 rising, -1 falling).

Roles:  x, y   Qty   the two measurements; lo..hi of each is the believable spread across members
Text:   setup  "The scatterplot shows the age, in years, and the height, in feet, of 12 maple trees in a park."
               (no numbers needed; a template may add the count itself)
        x_def  "the age, in years, of a tree"         y_def  "the height, in feet, of a tree"
        member_many  "trees"
Derived: the typical slope (y range over x range, times sign), which a template's line of best fit should be
         near; limits["slope"] if given. limits["intercept"] (not derived: the drawn line's value at x = 0, which
         two_variable_data's scenario._scatter honors) where a line of best fit must start near a real value.
         limits["spread"] = (0, f): no dot further than f times the y range from the drawn line, for
         measurements that follow their trend closely (fares, children's heights); two_variable_data's
         scenario2 templates honor it.
Templates: tvdata.interpret_slope, tvdata.fit_slope, tvdata.fit_equation, tvdata.best_model, nlfunc.graph_context.
"""
from .. import Case, Contract, Qty


def derive(case, v):
    rx, ry = case.roles["x"], case.roles["y"]
    from fractions import Fraction as F
    slope = case.sign * (F(str(ry.hi)) - F(str(ry.lo))) / (F(str(rx.hi)) - F(str(rx.lo)))
    return {"slope": slope}


CONTRACT = Contract("scatter", "sc", ("x", "y"), ("setup", "x_def", "y_def", "member_many"), derive=derive,
                    doc=__doc__)

CASES = [
    Case("sc.park.maple_height", "s1", "scatter", "nature", "a park ranger", "measures maple trees",
         roles={"x": Qty("age", "year", 5, 40, 1, kind="time.model.years"),
                "y": Qty("height", "foot", 5, 75, 1, kind="length.tree.height")},
         text={"setup": "The scatterplot shows the age and the height of each maple tree in a city park.",
               "x_def": "the age, in years, of a tree", "y_def": "the height, in feet, of a tree",
               "member_many": "trees"},
         model=("two_variable_data/1.1",), limits={"slope": ("1.2", 2), "intercept": (0, 8)},
         note="sugar maples grow about 1 to 2 feet a year; a fitted line keeps 1.2 to 1.6 feet a year and a "
              "5-year-old tree under about 16 feet (fixer T6, blind solve)"),
    Case("sc.used_cars.price_mileage", "s1", "scatter", "commerce", "a car dealer", "prices used cars",
         roles={"x": Qty("mileage", "mile", 10000, 120000, 1000, kind="length.odometer"),
                "y": Qty("price", "dollar", 6000, 28000, 500, kind="price.vehicle")},
         text={"setup": "The scatterplot shows the mileage and the asking price of each used car of one model "
                        "on a dealer's lot.",
               "x_def": "the mileage, in miles, of a car", "y_def": "the asking price, in dollars, of a car",
               "member_many": "cars"},
         sign=-1, model=("two_variable_data/1.3",), note="used compact cars $6,000 to $30,000"),
    Case("sc.study.sleep_scores", "s1", "scatter", "school", "a researcher", "compares sleep and reaction time",
         roles={"x": Qty("sleep", "hour", 4, 10, "0.5", kind="time.work.hours.day"),
                "y": Qty("reaction time", "second", "0.2", "0.6", "0.01", kind="time.event.seconds")},
         text={"setup": "The scatterplot shows, for each student in a study, the number of hours the student "
                        "slept the night before a test and the student's reaction time on the test.",
               "x_def": "the number of hours a student slept", "y_def": "the reaction time, in seconds",
               "member_many": "students"},
         sign=-1, model=("two_variable_data/1.6",), note="simple reaction times 0.2 to 0.6 seconds"),
]
