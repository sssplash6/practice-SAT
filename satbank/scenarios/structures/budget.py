"""budget: a fixed amount plus a cost per item, at most (or at least) a limit: fixed + per x n <= limit.

Roles:  fixed  Qty   the one-time amount (a fee, a delivery charge, what is already done)
        per    Qty   the amount for each item or unit; `per` names the unit ("ticket", "hour")
        limit  Qty   the budget, the cap, or the goal
        n      Var   how many (whole when items, range: what the answer may be)
Extra:  sense        "at most" (a budget or a cap) or "at least" (a goal)
Text:   setup      the situation with {fixed} and {per}
        limit_def  a sentence with {limit}: "The club can spend at most {limit} on the trip."
        n_def      "the number of tickets the club buys"
        n_many     "tickets"
Derived: spend = fixed + per x n at the corners; the answer n_star = floor or ceiling of (limit - fixed)/per must
         be at least 1 at every corner. A template refuses a draw whose answer falls outside n's range.
Templates: ineq.whole_number_bound, ineq.model_one_var, ineq.budget_max_grid, ineq.model_two_var, ineq.pair_max.
"""
from fractions import Fraction as F
import math

from .. import Case, Contract, Qty, Var


def derive(case, v):
    room = (v["limit"] - v["fixed"]) / v["per"]
    star = math.floor(room) if case.extra.get("sense", "at most") == "at most" else math.ceil(room)
    if star < 1:
        raise ValueError(f"the limit leaves room for no item at all (answer {star})")
    return {"spend": v["fixed"] + v["per"] * v["n"], "answer": F(star)}


CONTRACT = Contract("budget", "bg", ("fixed", "per", "limit", "n"), ("setup", "limit_def", "n_def", "n_many"),
                    derive=derive, doc=__doc__)

CASES = [
    Case("bg.robotics_club.parts", "s1", "budget", "school", "a robotics club", "orders motors for its robots",
         roles={"fixed": Qty("shipping charge", "dollar", 8, 25, 1, kind="fee.delivery"),
                "per": Qty("price of a motor", "dollar", 12, 30, 1, kind="price.supply", per="motor"),
                "limit": Qty("budget", "dollar", 300, 600, 25, kind="money.budget.organization"),
                "n": Var("motors", "count", "m", 8, 45, 1, whole=True, kind="count.items.small")},
         text={"setup": "A robotics club is ordering small motors that cost {per} each. The supplier adds a "
                        "shipping charge of {fixed} to the order.",
               "limit_def": "The club can spend at most {limit} on the order.",
               "n_def": "the number of motors the club orders", "n_many": "motors"},
         extra={"sense": "at most"}, model=("linear_inequalities/1.7", "linear_inequalities/2.2"),
         note="hobby motors $10 to $40; a club order budget a few hundred dollars"),
    Case("bg.bike_share.rides", "s1", "budget", "transport", "a commuter", "uses a bike-share program",
         roles={"fixed": Qty("unlocking fee", "dollar", 1, 3, "0.5", kind="fee.per_use"),
                "per": Qty("charge per minute", "dollar", "0.15", "0.40", "0.05", kind="rate.per_minute.charge", per="minute"),
                "limit": Qty("most to spend", "dollar", 5, 12, "0.5", kind="money.budget.household"),
                "n": Var("minutes", "minute", "t", 10, 70, 1, whole=True, kind="time.task.minutes")},
         text={"setup": "A bike-share ride costs {fixed} to unlock the bike plus {per} for each minute the bike "
                        "is ridden.",
               "limit_def": "A rider wants to spend no more than {limit} on one ride.",
               "n_def": "the number of minutes the bike is ridden", "n_many": "minutes"},
         extra={"sense": "at most"}, model=("linear_inequalities/1.9",),
         note="bike share: $1 to unlock, $0.15 to $0.45 a minute"),
    Case("bg.food_drive.cans", "s1", "budget", "civic", "a food bank", "runs a canned-food drive",
         roles={"fixed": Qty("cans already collected", "count", 120, 400, 10, kind="count.items.sold.day"),
                "per": Qty("cans per volunteer shift", "count", 30, 80, 5, kind="count.items.sold.day", per="shift"),
                "limit": Qty("goal", "count", 1000, 2500, 100, kind="count.items.sold.period"),
                "n": Var("shifts", "count", "s", 8, 75, 1, whole=True, kind="count.items.small")},
         text={"setup": "A food bank has collected {fixed} cans of food so far. Each volunteer shift at a "
                        "grocery store collects about {per} cans.",
               "limit_def": "The food bank's goal is to collect at least {limit} cans in all.",
               "n_def": "the number of volunteer shifts", "n_many": "shifts"},
         extra={"sense": "at least"}, model=("linear_inequalities/3.12",),
         note="store food drives collect a few dozen cans a shift; drives aim for 1,000 to 5,000"),
]
