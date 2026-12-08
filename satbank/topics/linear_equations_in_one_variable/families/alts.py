"""New wording for `interpret_coefficient` (math wave m1, work item A).

The parent asks what one number in a linear model means, in two settings that
never change: a tree that grows, and a company's profit. These siblings keep
its mathematics and its misconceptions and move them into other situations
and other sentence shapes.

  interpret_rate_alt1     r*v + s = f, where s is a starting amount, v counts
                          equal periods of time and f is the amount reached;
                          the number r is the amount added each period
  interpret_revenue_alt2  profit = p*v - c, where c is a fixed cost; the term
                          p*v is the revenue from all v units

Nothing here touches the parent or its helpers. Each scene is one situation
with its own sentence structure, and the question that closes the stem is
drawn from a short list, so the same scene does not always read the same way.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from .kit import dec, num, pick, sent

__all__ = ["interpret_rate", "interpret_revenue"]

MINUS = "\N{MINUS SIGN}"


def _dollars(v) -> str:
    """$40, $1,250 or $2.50: whole dollars print without cents."""
    v = Q(v)
    return f"${num(v)}" if v.denominator == 1 else f"${float(v):,.2f}"


# ------------------------------------------------- alt1: a rate added each period

RATE_ASKS = [
    "Which of the following is the best interpretation of the number {r} in this "
    "context?",
    "What is the best interpretation of {r} in this context?",
    "Which choice best describes what the number {r} represents in this situation?",
    "What does the number {r} represent in this equation?",
]

RATE_SCENES = ["savings", "tank", "hike", "reading", "snow", "road"]

NAMES = ["Maya", "Diego", "Aisha", "Tomas", "Keiko", "Noah", "Leila", "Samir",
         "Grace", "Mateo"]


def _rate_pool(period: str, periods: str) -> dict:
    """The parent's three wrong readings of a rate, named."""
    return {
        "double": f"read the coefficient as a count of {periods} rather than a rate",
        "at_one": "read the coefficient as an amount rather than a rate of change",
        "to_final": f"attached the rate to the final amount instead of to each {period}",
    }


def _rate_scene(rng: random.Random, scene: str, kw: dict) -> dict:
    g = lambda k_, d: Q(kw[k_]) if k_ in kw else Q(d)                   # noqa: E731
    name = kw.get("name", rng.choice(NAMES))

    if scene == "savings":
        r = g("rate", 5 * rng.randint(2, 12))
        s = g("start", 10 * rng.randint(2, 30))
        n = g("steps", rng.randint(4, 20))
        f = s + r * n
        v = kw.get("var", "w")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"{name} had ${num(s)} in a savings account and then deposited the same "
                f"amount of money into the account each week. The equation {eq} can be "
                f"used to find the number of weeks, {v}, it took for the account to "
                f"hold ${num(f)}.")
        says = {
            "key": f"The amount of money, in dollars, {name} deposited into the account "
                   f"each week",
            "double": f"The number of weeks it took {name} to double the amount of money "
                      f"in the account",
            "at_one": "The amount of money, in dollars, in the account after 1 week",
            "to_final": f"The number of weeks it would take to save ${num(f)} starting "
                        f"from an empty account",
        }
        period, periods = "week", "weeks"
    elif scene == "tank":
        r = g("rate", rng.randint(6, 40))
        s = g("start", 10 * rng.randint(3, 40))
        n = g("steps", rng.randint(5, 30))
        f = s + r * n
        v = kw.get("var", "m")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"{eq} A water tank held {num(s)} gallons of water when a hose began to "
                f"fill it at a constant rate. In the equation above, {v} is the number "
                f"of minutes the hose ran before the tank held {num(f)} gallons.")
        says = {
            "key": "The number of gallons of water the hose added to the tank each minute",
            "double": "The number of minutes it took for the amount of water in the tank "
                      "to double",
            "at_one": "The number of gallons of water in the tank after 1 minute",
            "to_final": f"The number of minutes it would take the hose to put "
                        f"{num(f)} gallons into an empty tank",
        }
        period, periods = "minute", "minutes"
    elif scene == "hike":
        r = g("rate", 50 * rng.randint(6, 18))
        s = g("start", 100 * rng.randint(8, 40))
        n = g("steps", rng.randint(2, 6))
        f = s + r * n
        v = kw.get("var", "h")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"A hiker started at an elevation of {num(s)} feet above sea level and "
                f"climbed at a constant rate until reaching an elevation of {num(f)} "
                f"feet. The equation {eq} can be used to find {v}, the number of hours "
                f"the hiker spent climbing.")
        says = {
            "key": "The number of feet the hiker climbed each hour",
            "double": "The number of hours it took the hiker to double the starting "
                      "elevation",
            "at_one": "The elevation, in feet, of the hiker after 1 hour of climbing",
            "to_final": f"The number of hours it would take to climb {num(f)} feet "
                        f"starting from sea level",
        }
        period, periods = "hour", "hours"
    elif scene == "reading":
        r = g("rate", rng.randint(12, 45))
        s = g("start", rng.randint(20, 150))
        n = g("steps", rng.randint(3, 12))
        f = s + r * n
        v = kw.get("var", "d")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"Before a school break, {name} had read {num(s)} pages of a novel. "
                f"During the break, {name} read the same number of pages each day. "
                f"After {v} days of the break, {name} had read {num(f)} pages of the "
                f"novel in all, where {eq}.")
        says = {
            "key": f"The number of pages {name} read each day of the break",
            "double": f"The number of days it took {name} to double the number of pages "
                      f"read",
            "at_one": f"The total number of pages {name} had read after 1 day of the break",
            "to_final": f"The number of days it would take {name} to read {num(f)} pages "
                        f"starting from the first page",
        }
        period, periods = "day", "days"
    elif scene == "snow":
        r = g("rate", rng.randint(2, 4))
        s = g("start", rng.randint(3, 15))
        n = g("steps", rng.randint(2, 9))
        f = s + r * n
        v = kw.get("var", "t")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"When a snowstorm began, the snow on the ground at a weather station was "
                f"{num(s)} inches deep. Snow then fell at a constant rate until the snow "
                f"was {num(f)} inches deep. The number of hours, {v}, that this took can "
                f"be found with the equation {eq}.")
        says = {
            "key": "The number of inches of snow that fell each hour",
            "double": "The number of hours it took for the depth of the snow to double",
            "at_one": "The depth of the snow, in inches, after 1 hour of the storm",
            "to_final": f"The number of hours it would take for {num(f)} inches of snow "
                        f"to fall on bare ground",
        }
        period, periods = "hour", "hours"
    else:                                               # road
        r = g("rate", 10 * rng.randint(4, 30))
        s = g("start", 50 * rng.randint(4, 60))
        n = g("steps", rng.randint(3, 15))
        f = s + r * n
        v = kw.get("var", "x")
        eq = f"{num(r)}{v} + {num(s)} = {num(f)}"
        lead = (f"A road crew had already paved {num(s)} meters of a new road when it "
                f"began to pave the same length of road each day. The crew used the "
                f"equation {eq} to find {v}, the number of days it would take until "
                f"{num(f)} meters of the road were paved.")
        says = {
            "key": "The number of meters of road the crew paved each day",
            "double": "The number of days it took the crew to double the length of road "
                      "paved",
            "at_one": "The total length, in meters, of road that had been paved after "
                      "1 day",
            "to_final": f"The number of days it would take to pave {num(f)} meters of "
                        f"road if none had been paved at the start",
        }
        period, periods = "day", "days"
    return {"r": r, "s": s, "n": n, "f": f, "var": v, "lead": lead, "says": says,
            "period": period, "periods": periods, "name": name}


def interpret_rate(rng: random.Random, seed: int, *, scene=None, ask=None, wrongs=None,
                   **kw) -> Item:
    """What the coefficient of a growing amount means: the amount per period."""
    scene = scene or rng.choice(RATE_SCENES)
    s = _rate_scene(rng, scene, kw)
    r, start, final = s["r"], s["s"], s["f"]
    if r <= 0 or s["n"] <= 0:
        raise ItemError("the amount has to grow")
    # The wrong readings are numbers too: the periods to double the start, the
    # amount after one period, and the periods to reach the final amount from
    # nothing. When one of them is the rate itself, that sentence is true of
    # the number the stem asks about, and the item has two right answers.
    for also in (start / r, start + r, final / r):
        if also == r:
            raise ItemError("a wrong interpretation would be true of this number")
    ask = ask if ask is not None else rng.randrange(len(RATE_ASKS))
    stem = sent(f"{s['lead']} {RATE_ASKS[ask].format(r=num(r))}")
    reasons = _rate_pool(s["period"], s["periods"])
    pool = {k: Mis(reasons[k], s["says"][k]) for k in ("double", "at_one", "to_final")}
    key = s["says"]["key"]
    ch, why, letter = assemble_text(key, pick(pool, wrongs), rng)
    P = {"kind": "lin1_interpret_rate", "scene": scene, "rate": float(r),
         "start": float(start), "steps": float(s["n"]), "var": s["var"],
         "name": s["name"]}
    rationale = (f"{num(r)} multiplies {s['var']}, the number of {s['periods']}, and "
                 f"{num(start)} is the amount at the start, so {num(r)} is the amount "
                 f"added each {s['period']}: {key[0].lower()}{key[1:]}.")
    return Item("lin1.interpret_coefficient_alt1", "modelling", "medium", seed, stem,
                "mcq", E(1), letter, rationale, ch, why, ch, params=P)


# -------------------------------------------- alt2: revenue in a profit equation

REVENUE_ASKS = [
    "Which of the following is the best interpretation of {t} in this context?",
    "What is the best interpretation of {t} in this context?",
    "Which statement best describes what {t} represents in this situation?",
]

REVENUE_SCENES = ["food_truck", "play", "car_wash", "farm_stand", "pottery", "bikes"]

REVENUE_POOL = {
    "each_revenue": "read the whole term as the price of a single unit",
    "each_cost": "read revenue as cost and the term as a single unit",
    "all_cost": "read revenue as cost",
}


def _revenue_scene(rng: random.Random, scene: str, kw: dict) -> dict:
    g = lambda k_, d: Q(kw[k_]) if k_ in kw else Q(d)                   # noqa: E731
    name = kw.get("name", rng.choice(NAMES))

    if scene == "food_truck":
        p = g("price", rng.choice([7, 8, 9, 10, 11, 12, 13, 14, 15]))
        c = g("costs", 25 * rng.randint(8, 40))
        n = g("units", rng.randint(60, 250))
        v = kw.get("var", "x")

        def lead(eq):
            return (f"The owner of a food truck finds the truck's daily profit, in "
                    f"dollars, by subtracting the daily operating costs, in dollars, "
                    f"from the daily revenue, in dollars, from selling meals. On one day "
                    f"the truck sold {v} meals, and the equation {eq} represents the "
                    f"situation for that day.")
        says = {
            "key": f"The daily revenue, in dollars, from selling {v} meals",
            "each_revenue": "The daily revenue, in dollars, from each meal sold",
            "each_cost": "The daily cost, in dollars, of preparing each meal",
            "all_cost": f"The daily cost, in dollars, of preparing {v} meals",
        }
        profit_first = True
    elif scene == "play":
        p = g("price", rng.choice([5, 6, 8, 10, 12, 15]))
        c = g("costs", 50 * rng.randint(4, 24))
        n = g("units", rng.randint(80, 400))
        v = kw.get("var", "t")

        def lead(eq):
            return (f"A drama club is putting on a play. The club's profit, in dollars, "
                    f"is the revenue from ticket sales minus the {_dollars(c)} the club "
                    f"spent on costumes and sets. The equation {eq} gives the number of "
                    f"tickets, {v}, the club must sell to make a profit of "
                    f"{_dollars(p * n - c)}.")
        says = {
            "key": f"The revenue, in dollars, from selling {v} tickets",
            "each_revenue": "The revenue, in dollars, from each ticket sold",
            "each_cost": "The cost, in dollars, of printing each ticket",
            "all_cost": f"The cost, in dollars, of printing {v} tickets",
        }
        profit_first = False
    elif scene == "car_wash":
        p = g("price", rng.choice([5, 6, 8, 10, 12]))
        c = g("costs", rng.randint(30, 120))
        n = g("units", rng.randint(25, 90))
        v = kw.get("var", "c")

        def lead(eq):
            return (f"{eq} A soccer team held a car wash to raise money. The team's "
                    f"profit, in dollars, was its revenue from washing {v} cars minus a "
                    f"fixed amount it paid for soap, sponges and towels. The equation "
                    f"above represents this situation.")
        says = {
            "key": f"The revenue, in dollars, from washing {v} cars",
            "each_revenue": "The revenue, in dollars, from each car washed",
            "each_cost": "The cost, in dollars, of supplies for each car washed",
            "all_cost": f"The cost, in dollars, of supplies for {v} cars",
        }
        profit_first = True
    elif scene == "farm_stand":
        p = g("price", rng.choice([Q(7, 2), 4, Q(9, 2), 5, Q(11, 2), 6, 7]))
        c = g("costs", 10 * rng.randint(6, 30))
        n = g("units", 2 * rng.randint(30, 150))
        v = kw.get("var", "b")

        def lead(eq):
            return (f"A farm sells baskets of strawberries at a roadside stand. Each "
                    f"week, the farm's profit, in dollars, from the stand is the revenue "
                    f"from basket sales minus a fixed weekly cost for running the stand. "
                    f"In a week when {v} baskets were sold, {eq}.")
        says = {
            "key": f"The weekly revenue, in dollars, from selling {v} baskets",
            "each_revenue": "The weekly revenue, in dollars, from each basket sold",
            "each_cost": "The weekly cost, in dollars, of growing each basket of "
                         "strawberries",
            "all_cost": f"The weekly cost, in dollars, of growing {v} baskets of "
                        f"strawberries",
        }
        profit_first = False
    elif scene == "pottery":
        p = g("price", rng.choice([12, 15, 18, 20, 22, 24, 25, 28, 30]))
        c = g("costs", 10 * rng.randint(5, 25))
        n = g("units", rng.randint(15, 60))
        v = kw.get("var", "m")

        def lead(eq):
            return (f"{name} sells handmade mugs at a craft fair and pays a fee to rent "
                    f"a booth. {name}'s profit, in dollars, at the fair is the revenue "
                    f"from the mugs minus the booth fee. If {name} sold {v} mugs at the "
                    f"fair, the equation {eq} represents this situation.")
        says = {
            "key": f"The revenue, in dollars, from selling {v} mugs",
            "each_revenue": "The revenue, in dollars, from each mug sold",
            "each_cost": "The cost, in dollars, of making each mug",
            "all_cost": f"The cost, in dollars, of making {v} mugs",
        }
        profit_first = True
    else:                                               # bikes
        p = g("price", rng.choice([18, 20, 24, 25, 30, 35, 40]))
        c = g("costs", 50 * rng.randint(10, 60))
        n = g("units", rng.randint(60, 300))
        v = kw.get("var", "r")

        def lead(eq):
            return (f"A bike rental shop charges the same price for each bike rented for "
                    f"a day. The shop's monthly profit, in dollars, is its rental revenue "
                    f"minus its fixed monthly costs, such as rent and insurance. In a "
                    f"month with {v} bike rentals, the shop's profit is given by the "
                    f"equation {eq}.")
        says = {
            "key": f"The monthly revenue, in dollars, from {v} bike rentals",
            "each_revenue": "The monthly revenue, in dollars, from each bike rental",
            "each_cost": "The monthly cost, in dollars, of maintaining each bike rental",
            "all_cost": f"The monthly cost, in dollars, of maintaining {v} bike rentals",
        }
        profit_first = True
    return {"p": p, "c": c, "n": n, "var": v, "lead": lead, "says": says,
            "profit_first": profit_first, "name": name}


def interpret_revenue(rng: random.Random, seed: int, *, scene=None, ask=None,
                      wrongs=None, **kw) -> Item:
    """In profit = price*v - costs, the term price*v is the revenue from all v."""
    scene = scene or rng.choice(REVENUE_SCENES)
    s = _revenue_scene(rng, scene, kw)
    p, c, n, v = s["p"], s["c"], s["n"], s["var"]
    profit = p * n - c
    if profit <= 0 or profit.denominator != 1:
        raise ItemError("the profit must be a positive whole number of dollars")
    term = f"{dec(p)}{v}"
    eq = (f"{num(profit)} = {term} {MINUS} {num(c)}" if s["profit_first"]
          else f"{term} {MINUS} {num(c)} = {num(profit)}")
    ask = ask if ask is not None else rng.randrange(len(REVENUE_ASKS))
    stem = sent(f"{s['lead'](eq)} {REVENUE_ASKS[ask].format(t=term)}")
    pool = {k: Mis(REVENUE_POOL[k], s["says"][k]) for k in REVENUE_POOL}
    key = s["says"]["key"]
    ch, why, letter = assemble_text(key, pick(pool, wrongs), rng)
    P = {"kind": "lin1_interpret_revenue", "scene": scene, "price": float(p),
         "costs": float(c), "profit": float(profit), "var": v}
    rationale = (f"{dec(p)} is the amount for one unit, and multiplying it by {v}, the "
                 f"number of units, gives the total for all {v} of them before the "
                 f"{_dollars(c)} of fixed costs is subtracted. So {term} is "
                 f"{key[0].lower()}{key[1:]}.")
    return Item("lin1.interpret_coefficient_alt2", "modelling", "medium", seed, stem,
                "mcq", E(1), letter, rationale, ch, why, ch, params=P)
