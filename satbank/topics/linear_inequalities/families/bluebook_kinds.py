"""New kinds for the Bluebook practice tests (math wave m1, work item C2).

Each template here exists because a Bluebook item asks something no older
template can print: a table of values as the page prints it (an x column and a
y column), a range read off two records with decimal ends, a goal reached at a
constant rate, a fee plus an hourly charge, two prices with cents, four
consecutive odd integers, and a shaded half-plane on a graph.

Nothing here edits an older template, its pools or its helpers; the point
helpers in `points.py` are imported and called as they are. Every pool is
named ({key: Mis}), so a Bluebook item names the three wrong answers it
printed with `wrongs=`, and a free draw takes three in a shuffled order.
"""

from __future__ import annotations

import random

from ....exact import E
from ....item import Item, ItemError, Mis
from .kit import (FLIP, MINUS, Q, WORD, band, dec, num, rel, sent, side,
                  term, text_choices, value_choices)
from .points import boundary, satisfies, show

__all__ = ["table_solution", "band_extremes_alt", "rate_goal_easy",
           "fee_rate_model_easy", "two_price_alt", "consecutive_model",
           "graph_shaded"]

KIND_WHO = ["Ty", "Leo", "Mara", "Dana", "Jun", "Keisha", "Omar", "Elena",
            "Ravi", "Tess"]


def _draw(rng: random.Random, spec) -> int:
    """A list is a choice; (lo, hi) is inclusive; (lo, stop, step) is a range."""
    if isinstance(spec, list):
        return rng.choice(spec)
    if len(spec) == 3:
        return rng.randrange(*spec)
    return rng.randint(spec[0], spec[1])


def _pick(pool: dict, wrongs, rng: random.Random) -> list:
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return [pool[w] for w in wrongs]
    keys = list(pool)
    rng.shuffle(keys)
    return [pool[k] for k in keys]


def _an(v) -> str:
    """The article before a number read aloud: an $8 fee, an $18 fee, a $25
    fee. Eight, eleven, eighteen and the eighty-somethings take "an"."""
    text = str(int(v))
    if text.startswith("8") or (text.startswith(("11", "18")) and
                                len(text) % 3 == 2):
        return "an"
    return "a"


def _plain(v):
    return v if isinstance(v, str) else float(v)


# ------------------------------------------------------- ineq.table_solution

TABLE_STEM = ("{q}\nFor which of the following tables are all the values of x "
              "and their corresponding values of y solutions to the given "
              "{what}?")


def _cols(pairs) -> str:
    """A two-column table on one line, x column first: 'x: 2, 4, 6; y: 8, 9, 10'."""
    return (f"x: {', '.join(num(x) for x, _ in pairs)}; "
            f"y: {', '.join(num(y) for _, y in pairs)}")


def _rows_q(raw):
    out = []
    for r in raw:
        if r[0] == "y":
            out.append(("y", Q(r[1]), Q(r[2]), r[3]))
        elif r[0] == "lin":
            out.append(("lin", Q(r[1]), Q(r[2]), Q(r[3]), r[4]))
        else:
            out.append(("var", r[1], Q(r[2]), r[3]))
    return out


def _on_line(row, x, y) -> bool:
    if row[0] == "y":
        return Q(y) == row[1] * Q(x) + row[2]
    if row[0] == "lin":
        return row[1] * Q(x) + row[2] * Q(y) == row[3]
    return (Q(x) if row[1] == "x" else Q(y)) == row[2]


def _why_table(rows, pairs, key_pairs) -> str:
    """The slip that lets this table through, read off the table itself."""
    bad = [p for p in pairs if not satisfies(rows, *p)]
    first = bad[0]
    at = f"({num(first[0])}, {num(first[1])})"
    if len(rows) > 1:
        broken = [r for r in rows if any(not satisfies([r], *p) for p in pairs)]
        if all(not satisfies([r], *p) for r in rows for p in pairs):
            return ("read both inequalities the wrong way round, so every "
                    f"pair is on the wrong side of each; {at} is not a "
                    "solution")
        if len(broken) == len(rows):
            return ("checked each pair against only one of the two "
                    f"inequalities; {at} is not a solution")
        kept = next(r for r in rows if r not in broken)
        return (f"checked {show(kept)} but not {show(broken[0])}, which {at} "
                f"does not satisfy")
    row = rows[0]
    if (sorted(x for x, _ in pairs) == sorted(x for x, _ in key_pairs)
            and [y for _, y in pairs] == [y for _, y in key_pairs]):
        xs = ", ".join(num(x) for x, _ in pairs)
        return (f"paired the x-values with the y-values in a different order, "
                f"{xs}; the pair {at} is not a solution")
    if all(_on_line(row, *p) for p in pairs):
        return (f"counted pairs on the boundary line {boundary(row)} as "
                f"solutions, although a strict inequality leaves the line out")
    if row[0] == "y" and row[2] != 0 and all(
            Q(y) == row[1] * Q(x) for x, y in pairs):
        return (f"left the constant out of the boundary and used "
                f"y = {term(row[1], 'x')}, so {at} is not a solution")
    if len(bad) == len(pairs):
        if row[0] == "y":
            gaps = {Q(y) - (row[1] * Q(x) + row[2]) for x, y in pairs}
            if len(gaps) == 1:
                g = gaps.pop()
                return (f"kept every y {num(abs(g))} "
                        f"{'below' if g < 0 else 'above'} the boundary line, "
                        f"which is the wrong side for {show(row)}")
        return ("put every value of y on the wrong side of the boundary line, "
                "as though the inequality pointed the other way")
    # read the table top to bottom: the slip is stopping before the first bad row
    seen = list(pairs).index(first)
    if seen == 0:
        return (f"checked the other pairs but not the first; the pair {at} is "
                f"not a solution")
    if len(bad) > 1:
        rest = ", ".join(f"({num(x)}, {num(y)})" for x, y in bad)
        return (f"checked {'only the first pair' if seen == 1 else 'the first two pairs'}"
                f" and stopped; the pairs {rest} are not solutions")
    return (f"checked {'only the first pair' if seen == 1 else 'the first two pairs'}"
            f" and stopped; the pair {at} is not a solution")


def _undupe(rows, wrong: list, table_of: dict) -> list:
    """Two tables that fail at the same pair would carry the same name. When
    the only failing pair is the middle one, the later table is named for the
    other way to miss it: checking the two ends of the table only."""
    out, seen = [], set()
    for m in wrong:
        pairs = table_of.get(m.value)
        if m.reason in seen and pairs is not None:
            bad = [p for p in pairs if not satisfies(rows, *p)]
            if bad == [pairs[1]]:
                at = f"({num(bad[0][0])}, {num(bad[0][1])})"
                m = Mis(f"checked only the first and last pairs; the middle "
                        f"pair {at} is not a solution", m.value)
        seen.add(m.reason)
        out.append(m)
    return out


def _table_line(rng):
    m = Q(rng.randint(2, 15))
    b = Q(rng.choice([i for i in range(-20, 21) if i]))
    op = rng.choice(["<", "<=", ">", ">="])
    row = ("y", m, b, op)
    start = rng.randint(1, 6)
    gap = rng.choice([1, 2, 3])
    xs = [start, start + gap, start + 2 * gap + rng.choice([0, 1])]
    s = rng.randint(2, 6)
    g = s if op in (">", ">=") else -s
    grow = rng.random() < 0.4
    key_off = [g, 2 * g, 3 * g] if grow else [g, g, g]

    def build(offs):
        return [(Q(x), m * x + b + o) for x, o in zip(xs, offs)]

    offs = {"boundary": [0, 0, 0], "wrong_side": [-o for o in key_off],
            "one_wrong": [g, -g, g], "mixed": [g, -g, 0],
            "first_only": [g, -g, -g], "no_constant": [-b, -b, -b]}
    return [row], build(key_off), {k: build(v) for k, v in offs.items()}, "medium"


def _table_order(rng):
    a = rng.choice([2, 3, 4])
    x0 = rng.randint(120, 480)
    op = rng.choice([">", ">="])
    c = a * x0 - 1 if op == ">" else a * x0
    up = rng.random() < 0.5
    sgn = 1 if up else -1
    ys = [Q(0), Q(sgn * a), Q(2 * sgn * a)]
    key_xs = [x0, x0 + sgn, x0 + 2 * sgn]
    row = ("lin", Q(a), Q(-1), Q(c), op)
    orders = {"reversed": [key_xs[2], key_xs[1], key_xs[0]],
              "swap_first": [key_xs[1], key_xs[0], key_xs[2]],
              "swap_last": [key_xs[0], key_xs[2], key_xs[1]],
              "rotate": [key_xs[2], key_xs[0], key_xs[1]],
              "rotate_back": [key_xs[1], key_xs[2], key_xs[0]]}
    key = [(Q(x), y) for x, y in zip(key_xs, ys)]
    return ([row], key, {k: [(Q(x), y) for x, y in zip(v, ys)]
                         for k, v in orders.items()}, "hard")


def _table_system(rng):
    b = Q(rng.randint(-5, 5))
    op1 = rng.choice(["<", ">"])
    c = rng.randint(-20, 40)
    op2 = rng.choice(["<", ">"])
    rows = [("y", Q(1), b, op1), ("var", "x", Q(c), op2)]
    inside = [c - 3, c - 2, c - 1] if op2 == "<" else [c + 1, c + 2, c + 3]
    outside = [c + 1, c + 2, c + 3] if op2 == "<" else [c - 3, c - 2, c - 1]
    good = -1 if op1 == "<" else 1

    def build(xs, off):
        return [(Q(x), Q(x) + b + off) for x in xs]

    return (rows, build(inside, good),
            {"row1": build(inside, -good), "row2": build(outside, good),
             "both": build(outside, -good)}, "medium")


TABLE_SHAPES = {"line": _table_line, "order": _table_order,
                "system": _table_system}


def table_solution(rng: random.Random, seed: int, *, shape=None, rows=None,
                   tables=None, tier="medium", wrongs=None) -> Item:
    """Which printed table of values holds only solutions (Bluebook tables)."""
    if rows is not None:
        rows = _rows_q(rows)
        tabs = [[(Q(x), Q(y)) for x, y in zip(xs, ys)] for xs, ys in tables]
        good = [t for t in tabs if all(satisfies(rows, *p) for p in t)]
        if len(good) != 1:
            raise ItemError(f"{len(good)} of the printed tables are solutions")
        key_pairs = good[0]
        wrong = [Mis(_why_table(rows, t, key_pairs), _cols(t))
                 for t in tabs if t is not key_pairs]
    else:
        shape = shape or rng.choice(["line", "line", "order", "system"])
        rows, key_pairs, pool_tabs, tier = TABLE_SHAPES[shape](rng)
        if not all(satisfies(rows, *p) for p in key_pairs):
            raise ItemError("the keyed table does not satisfy the inequality")
        pool = {}
        for name, t in pool_tabs.items():
            if all(satisfies(rows, *p) for p in t):
                continue                      # this slip happens to be right
            pool[name] = Mis(_why_table(rows, t, key_pairs), _cols(t))
        wrong = _pick(pool, wrongs, rng)
        tabs = [key_pairs] + list(pool_tabs.values())
    wrong = _undupe(rows, wrong, {_cols(t): t for t in tabs})
    what = "inequality" if len(rows) == 1 else "system of inequalities"
    stem = sent(TABLE_STEM.format(q="\n".join(show(r) for r in rows), what=what))
    key = _cols(key_pairs)
    P = {"kind": "ineq_table_solution", "ask": "table",
         "rows": [list(map(_plain, r)) for r in rows],
         "tables": [[_cols(t), [[float(x), float(y)] for x, y in t]]
                    for t in tabs]}
    rule = " and ".join(show(r) for r in rows)
    rationale = (f"Substituting each pair of the table {key} into {rule} gives "
                 f"a true statement every time; each of the other tables has "
                 f"at least one pair that is not a solution.")
    ch, wh, letter = text_choices(key, wrong, rng)
    shown = {_cols(t): t for t in tabs}
    P["tables"] = [[c, [[float(x), float(y)] for x, y in shown[c]]] for c in ch]
    return Item("ineq.table_solution", "testing a candidate against an "
                "inequality", tier, seed, stem, "mcq", E(0), letter, rationale,
                ch, wh, list(ch), params=P)


# ------------------------------------------- ineq.band_from_extremes_alt1

EXTREME_ALT = {
    "snowfall": dict(
        var="s", tenths=True, lo=(2, 15), gap=(3, 20),
        stem="For a snowstorm in a certain town, the minimum rate of snowfall "
             "recorded was {lo} inches per hour, and the maximum rate of "
             "snowfall recorded was {hi} inches per hour. Which inequality is "
             "true for all values of {var}, where {var} represents a rate of "
             "snowfall, in inches per hour, recorded for this snowstorm?"),
    "airplane": dict(
        var="s", tenths=False, lo=(120, 180, 5), gap=(10, 45, 5),
        stem="During a portion of a flight, a small airplane's cruising speed "
             "varied between {lo} miles per hour and {hi} miles per hour. "
             "Which inequality best represents this situation, where {var} is "
             "the cruising speed, in miles per hour, during this portion of "
             "the flight?"),
    "heart": dict(
        var="h", tenths=False, lo=(110, 140), gap=(10, 40),
        stem="During a workout, {who}'s heart rate stayed between {lo} and "
             "{hi} beats per minute. Which inequality represents this "
             "situation, where {var} is {who}'s heart rate, in beats per "
             "minute, during the workout?"),
    "river": dict(
        var="d", tenths=True, lo=(20, 60), gap=(5, 30),
        stem="Over one summer, the depth of a river at a gauging station "
             "ranged from a low of {lo} feet to a high of {hi} feet. Which "
             "inequality is true for every depth {var}, in feet, recorded at "
             "the station that summer?"),
    "stock": dict(
        var="p", tenths=False, lo=(20, 90), gap=(3, 25),
        stem="During one trading day, the price of a share of a company's "
             "stock was never lower than ${lo} and never higher than ${hi}. "
             "Which inequality represents the price {var}, in dollars, of a "
             "share of the stock at any time during that day?"),
    "market": dict(
        var="a", tenths=False, lo=(150, 600, 10), gap=(50, 400, 10),
        stem="This season, attendance at a weekly farmers market was as low "
             "as {lo} people and as high as {hi} people. Which inequality "
             "represents the attendance {var} at any market this season?"),
    "points": dict(
        var="p", tenths=False, lo=(60, 90), gap=(10, 40),
        stem="In one season, a basketball team scored at least {lo} points "
             "and at most {hi} points in each game. Which inequality is true "
             "for the number of points {var} the team scored in any game that "
             "season?"),
}


def band_extremes_alt(rng: random.Random, seed: int, *, scene=None, lo=None,
                      hi=None, who=None, wrongs=None) -> Item:
    """The least and greatest recorded values bound every recorded value
    (parent: band_from_extremes)."""
    scene = scene or rng.choice(list(EXTREME_ALT))
    d = EXTREME_ALT[scene]
    var = d["var"]
    step = 10 if d["tenths"] else 1
    lo = Q(lo) if lo is not None else Q(_draw(rng, d["lo"]), step)
    hi = Q(hi) if hi is not None else lo + Q(_draw(rng, d["gap"]), step)
    if hi <= lo or lo <= 0:
        raise ItemError("the largest recorded value has to beat the smallest")
    show_ = dec

    def span(a, b, op="<="):
        return band(show_(a), op, var, op, show_(b))

    key = span(lo, hi)
    pool = {
        "hi_floor": Mis("kept only the largest recorded value and read it as a "
                        "floor rather than as the top of the range",
                        rel(var, ">=", show_(hi))),
        "lo_cap": Mis("kept only the smallest recorded value and read it as a "
                      "cap rather than as the bottom of the range",
                      rel(var, "<=", show_(lo))),
        "sum_floor": Mis("added the two recorded values instead of using them "
                         "as the two ends of the range",
                         rel(var, ">=", show_(lo + hi))),
        "hi_cap": Mis("used the largest recorded value as a cap and left the "
                      "smallest out altogether", rel(var, "<=", show_(hi))),
        "zero_lo": Mis("used zero as the bottom of the range and the smallest "
                       "recorded value as the top", span(Q(0), lo)),
        "diff_cap": Mis("subtracted the smallest recorded value from the "
                        "largest and used the difference as a cap",
                        rel(var, "<=", show_(hi - lo))),
        "strict": Mis("left both recorded values out of the range, although "
                      "each of them was recorded and so is possible",
                      span(lo, hi, "<")),
    }
    who = who or rng.choice(KIND_WHO)
    stem = sent(d["stem"].format(lo=show_(lo), hi=show_(hi), var=var, who=who))
    P = {"kind": "ineq_band_extremes_alt1", "lo": [lo.numerator, lo.denominator],
         "hi": [hi.numerator, hi.denominator], "var": var, "scene": scene}
    rationale = (f"Every recorded value is at least the smallest, {show_(lo)}, "
                 f"and at most the largest, {show_(hi)}; both were recorded, "
                 f"so both ends belong to the range and {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.band_from_extremes_alt1", "a range read off two records",
                "easy", seed, stem, "mcq", E(0), letter, rationale, ch, wh,
                list(ch), params=P)


# ------------------------------------------- ineq.whole_number_bound_easy3

RATE_GOAL = {
    "hike": dict(
        rate=(3, 6), times=(3, 8), unit="hours",
        stem="{who} set a goal to walk at least {goal} kilometers every day to "
             "prepare for a multiday hike. On a certain day, {who} plans to "
             "walk at an average speed of {rate} kilometers per hour. What is "
             "the minimum number of hours {who} must walk on that day to "
             "fulfill the daily goal?"),
    "bakery": dict(
        rate=(12, 40, 2), times=(3, 10), unit="hours",
        stem="A bakery must bake at least {goal} loaves of bread for a large "
             "order. Its oven bakes {rate} loaves per hour. What is the "
             "minimum number of hours the oven must run to fill the order?"),
    "pump": dict(
        rate=(15, 60, 5), times=(4, 20), unit="minutes",
        stem="A pump moves water into an irrigation tank at a rate of {rate} "
             "gallons per minute. What is the least number of minutes the "
             "pump must run to put at least {goal} gallons of water into the "
             "tank?"),
    "savings": dict(
        rate=(15, 60, 5), times=(4, 16), unit="weeks",
        stem="{who} saves ${rate} each week from a part-time job. What is the "
             "minimum number of weeks {who} must save to have at least "
             "${goal}?"),
    "packing": dict(
        rate=(20, 80, 5), times=(3, 9), unit="hours",
        stem="Volunteers at a food bank pack {rate} boxes of food each hour. "
             "What is the least number of hours the volunteers must work to "
             "pack at least {goal} boxes?"),
    "printer": dict(
        rate=(20, 60, 5), times=(4, 15), unit="minutes",
        stem="A school's printer prints {rate} pages per minute. What is the "
             "minimum number of minutes the printer must run to print at "
             "least {goal} pages?"),
    "swim": dict(
        rate=(20, 40, 2), times=(2, 6), unit="hours",
        stem="During training, a swimmer swims {rate} laps each hour. What is "
             "the least number of hours the swimmer must train to swim at "
             "least {goal} laps?"),
}


def rate_goal_easy(rng: random.Random, seed: int, *, scene=None, rate=None,
                   goal=None, who=None, wrongs=None) -> Item:
    """rate·t ≥ goal: the least t, the goal a whole multiple of the rate."""
    scene = scene or rng.choice(list(RATE_GOAL))
    d = RATE_GOAL[scene]
    rate = int(rate if rate is not None else _draw(rng, d["rate"]))
    goal = int(goal if goal is not None else rate * _draw(rng, d["times"]))
    if goal % rate or goal // rate < 2:
        raise ItemError("the goal has to be a whole multiple of the rate")
    count = goal // rate
    if count in (rate, goal - rate):
        raise ItemError("a slip would land on the key")
    key = E(count)
    pool = {
        "rate": Mis("gave the rate itself rather than the time it takes",
                    E(rate)),
        "subtract": Mis("subtracted the rate from the goal instead of dividing",
                        E(goal - rate)),
        "goal": Mis("gave the goal itself rather than the time needed to "
                    "reach it", E(goal)),
        "times": Mis("multiplied the goal by the rate instead of dividing",
                     E(goal * rate)),
    }
    who = who or rng.choice(KIND_WHO)
    stem = sent(d["stem"].format(rate=num(rate), goal=num(goal), who=who))
    rationale = (f"The time t has to satisfy {num(rate)}t ≥ {num(goal)}, so "
                 f"t ≥ {num(goal)}/{num(rate)} = {num(count)}. The minimum is "
                 f"{num(count)} {d['unit']}.")
    P = {"kind": "ineq_easy_rate_goal", "rate": rate, "goal": goal,
         "scene": scene}
    ch, tex, wh, letter = value_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.whole_number_bound_easy3", "a whole-number bound", "easy",
                seed, stem, "mcq", key, letter, rationale, ch, wh, tex,
                params=P)


# ------------------------------------------------ ineq.model_one_var_easy2

FEE_RATE = {
    "surfboard": dict(
        op="<=", var="t", fee=(15, 40, 5), rate=(5, 20), cap=(60, 160, 5),
        fee_word="service fee", rate_word="hourly rental fee", one="hour",
        stem="The total cost, in dollars, to rent a surfboard consists of {a_fee} "
             "${fee} service fee and {a_rate} ${rate} per hour rental fee. A person "
             "rents a surfboard for {var} hours and intends to spend a maximum "
             "of ${cap} to rent the surfboard. Which inequality represents "
             "this situation?"),
    "plumber": dict(
        op="<=", var="h", fee=(40, 100, 5), rate=(50, 95, 5),
        cap=(250, 600, 10), fee_word="trip fee", rate_word="hourly charge",
        one="hour",
        stem="A plumber charges {a_fee} ${fee} trip fee plus ${rate} for each hour "
             "of work. A homeowner wants the bill for a repair that takes {var} "
             "hours to be no more than ${cap}. Which inequality represents "
             "this situation?"),
    "tennis": dict(
        op="<=", var="h", fee=(20, 60, 5), rate=(8, 20), cap=(100, 250, 5),
        fee_word="membership fee", rate_word="charge for each hour of court "
        "time", one="hour",
        stem="A tennis club charges {a_fee} ${fee} monthly membership fee plus "
             "${rate} for each hour of court time. {who} plans to spend at most "
             "${cap} at the club this month and to play for {var} hours. Which "
             "inequality represents this situation?"),
    "fundraiser": dict(
        op=">=", var="n", fee=(100, 400, 25), rate=(5, 25), cap=(800, 2000, 50),
        fee_word="amount already donated", rate_word="price of a ticket",
        one="ticket",
        stem="A school club has already received ${fee} in donations for a "
             "trip and sells raffle tickets for ${rate} each. The club wants "
             "to raise at least ${cap} in all. Which inequality represents the "
             "number of tickets, {var}, the club must sell to reach its goal?"),
    "tank": dict(
        op="<=", var="m", fee=(20, 120, 10), rate=(4, 15), cap=(200, 500, 10),
        fee_word="water already in the tank", rate_word="rate the hose adds "
        "water", one="minute",
        stem="A tank already contains {fee} liters of water. A hose adds "
             "{rate} liters of water to the tank each minute. Which inequality represents the "
             "numbers of minutes, {var}, for which the tank holds no more than "
             "{cap} liters of water?"),
    "pottery": dict(
        op="<=", var="c", fee=(25, 60, 5), rate=(15, 35), cap=(150, 400, 10),
        fee_word="materials fee", rate_word="price of a class", one="class",
        stem="A pottery studio charges a one-time ${fee} materials fee plus "
             "${rate} for each class. {who} can spend no more than ${cap} on "
             "pottery this term. Which inequality represents the number of "
             "classes, {var}, {who} can take this term?"),
    "scooter": dict(
        op="<=", var="d", fee=(2, 5), rate=(2, 4), cap=(20, 45),
        fee_word="charge to unlock the scooter", rate_word="charge per mile",
        one="mile",
        stem="An electric scooter rental costs ${fee} to unlock the scooter "
             "plus ${rate} for each mile ridden. {who} wants to spend at most "
             "${cap} on one ride. Which inequality represents the number of "
             "miles, {var}, {who} can ride?"),
}


def fee_rate_model_easy(rng: random.Random, seed: int, *, scene=None, fee=None,
                        rate=None, cap=None, who=None, wrongs=None) -> Item:
    """fee + rate·t against a limit: which inequality (Bluebook t10.m1.3)."""
    scene = scene or rng.choice(list(FEE_RATE))
    d = FEE_RATE[scene]
    op, var = d["op"], d["var"]
    fee = int(fee if fee is not None else _draw(rng, d["fee"]))
    rate = int(rate if rate is not None else _draw(rng, d["rate"]))
    cap = int(cap if cap is not None else _draw(rng, d["cap"]))
    if fee == rate or rate < 2 or cap <= fee + 2 * rate:
        raise ItemError("the limit has to leave room for several units")

    def with_fee(c, r):
        return side([(r, var)], c, const_first=True)

    key = rel(with_fee(fee, rate), op, num(cap))
    limit = "a maximum" if op == "<=" else "a minimum"
    other = "a minimum" if op == "<=" else "a maximum"
    pool = {
        "no_fee": Mis(f"left the {d['fee_word']} out of the total",
                      rel(term(rate, var), op, num(cap))),
        "swapped": Mis(f"multiplied {var} by the {d['fee_word']} instead of "
                       f"by the {d['rate_word']}",
                       rel(with_fee(rate, fee), op, num(cap))),
        "fee_only": Mis(f"multiplied {var} by the {d['fee_word']} and left the "
                        f"{d['rate_word']} out",
                        rel(term(fee, var), op, num(cap))),
        "flip": Mis(f"read the limit as {other} instead of {limit}",
                    rel(with_fee(fee, rate), FLIP[op], num(cap))),
    }
    who = who or rng.choice(KIND_WHO)
    stem = sent(d["stem"].format(fee=num(fee), rate=num(rate), cap=num(cap),
                                 var=var, who=who, a_fee=_an(fee),
                                 a_rate=_an(rate)))
    rationale = (f"The {d['fee_word']} is counted once, {num(fee)}, and the "
                 f"{d['rate_word']} once for each {d['one']}, "
                 f"{term(rate, var)}; together they have to be {WORD[op]} "
                 f"{num(cap)}, so {key}.")
    P = {"kind": "ineq_easy_fee_rate", "fee": fee, "rate": rate, "cap": cap,
         "op": op, "var": var, "scene": scene}
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.model_one_var_easy2", "modelling a constraint", "easy",
                seed, stem, "mcq", E(0), letter, rationale, ch, wh, list(ch),
                params=P)


# --------------------------------------------------- ineq.model_two_var_alt1

def _cents(v) -> str:
    """A price with its cents, as the page prints a coefficient: 2.40."""
    return f"{float(Q(v)):.2f}"


TWO_PRICE = {
    "packing": dict(
        op="<=", u="c", v="t", p1=(100, 300), p2=(150, 450), total=(10, 40),
        stem="{who} goes to a packing store to buy containers and tape. {who} "
             "has ${total}. Each container costs ${p1} and each roll of tape "
             "costs ${p2}. Which inequality represents the relationship "
             "between the number of containers, {u}, and the number of rolls "
             "of tape, {v}, {who} can buy?"),
    "market": dict(
        op="<=", u="a", v="p", p1=(120, 300), p2=(150, 350), total=(10, 30),
        stem="At a farmers market, apples cost ${p1} per pound and pears cost "
             "${p2} per pound. {who} wants to spend no more than ${total} on "
             "fruit. Which inequality represents the possible numbers of "
             "pounds of apples, {u}, and pounds of pears, {v}, {who} can buy?"),
    "supplies": dict(
        op="<=", u="n", v="p", p1=(150, 400), p2=(40, 150), total=(25, 80),
        stem="A teacher has ${total} to spend on notebooks and pens for a "
             "class. Each notebook costs ${p1}, and each pen costs ${p2}. "
             "Which inequality represents the numbers of notebooks, {u}, and "
             "pens, {v}, the teacher can buy?"),
    "bake_sale": dict(
        op=">=", u="w", v="g", p1=(100, 250, 25), p2=(75, 200, 25),
        total=(100, 400, 10),
        stem="A club is selling bottles of water for ${p1} each and granola "
             "bars for ${p2} each. The club wants to raise at least ${total}. "
             "Which inequality represents the numbers of bottles of water, "
             "{u}, and granola bars, {v}, the club must sell to meet this "
             "goal?"),
    "copies": dict(
        op="<=", u="b", v="c", p1=(8, 25), p2=(45, 120, 5), total=(20, 60),
        stem="A print shop charges ${p1} for each black-and-white copy and "
             "${p2} for each color copy. An artist can spend at most ${total} "
             "on copies for a portfolio. Which inequality represents the "
             "numbers of black-and-white copies, {u}, and color copies, {v}, "
             "the artist can make?"),
    "road_trip": dict(
        op="<=", u="g", v="m", p1=(289, 489), p2=(600, 1500, 25),
        total=(150, 300, 10),
        stem="On a road trip, gas costs ${p1} per gallon and {who} spends "
             "${p2} on each meal. {who} has budgeted "
             "at most ${total} for gas and meals. Which inequality represents "
             "the numbers of gallons of gas, {u}, and meals, {v}, that fit "
             "the budget?"),
}


def two_price_alt(rng: random.Random, seed: int, *, scene=None, p1=None,
                  p2=None, total=None, who=None, wrongs=None) -> Item:
    """Two prices with cents and one bound: 1.87c + 2.40t ≤ 15
    (parent: model_two_var)."""
    scene = scene or rng.choice(list(TWO_PRICE))
    d = TWO_PRICE[scene]
    op, u, v = d["op"], d["u"], d["v"]
    a = Q(p1) if p1 is not None else Q(_draw(rng, d["p1"]), 100)
    b = Q(p2) if p2 is not None else Q(_draw(rng, d["p2"]), 100)
    total = int(total if total is not None else _draw(rng, d["total"]))
    if a == b:
        raise ItemError("two equal prices make the swapped option the key")
    if (p1 is None and a.denominator == 1) or (p2 is None and b.denominator == 1):
        raise ItemError("a whole-dollar price prints as 1.00g in the options")

    def lhs(x, y):
        return f"{_cents(x)}{u} + {_cents(y)}{v}"

    key = rel(lhs(a, b), op, num(total))
    limit = "a maximum" if op == "<=" else "a minimum"
    other = "a minimum" if op == "<=" else "a maximum"
    swap = "attached each price to the other kind of item"
    pool = {
        "flip": Mis(f"read the limit as {other} instead of {limit}",
                    rel(lhs(a, b), FLIP[op], num(total))),
        "swap": Mis(swap, rel(lhs(b, a), op, num(total))),
        "swap_flip": Mis(f"{swap} and read the limit as {other} instead of "
                         f"{limit}", rel(lhs(b, a), FLIP[op], num(total))),
    }
    who = who or rng.choice(KIND_WHO)
    stem = sent(d["stem"].format(p1=_cents(a), p2=_cents(b), total=num(total),
                                 u=u, v=v, who=who))
    rationale = (f"{u} items at ${_cents(a)} each cost {_cents(a)}{u}, and {v} "
                 f"items at ${_cents(b)} each cost {_cents(b)}{v}; together "
                 f"they have to come to {WORD[op]} ${num(total)}, so {key}.")
    P = {"kind": "ineq_model_two_alt1", "a": [a.numerator, a.denominator],
         "b": [b.numerator, b.denominator], "total": total, "op": op, "u": u,
         "v": v, "scene": scene}
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.model_two_var_alt1", "modelling a constraint", "easy",
                seed, stem, "mcq", E(0), letter, rationale, ch, wh, list(ch),
                params=P)


# ---------------------------------------------------- ineq.consecutive_model

ORDINAL = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth"}
COUNT = {3: "three", 4: "four", 5: "five"}
PARITY = {"odd": ("odd integers", "odd integer", 2),
          "even": ("even integers", "even integer", 2),
          "plain": ("integers", "integer", 1)}


def _nth(var: str, step: int, n: int) -> str:
    return var if n == 1 else f"({var} + {step * (n - 1)})"


def _nth_slip(var: str, n: int) -> str:
    """The nth integer written as x + n, the slip of counting the position."""
    return var if n == 1 else f"({var} + {n})"


def _same_set(a, b) -> bool:
    """Two relations c·x + k ⋈ 0, the same set of x?"""
    (c1, k1, op1), (c2, k2, op2) = a, b
    if c1 == 0 or c2 == 0:
        return (c1, k1, op1) == (c2, k2, op2)
    edge1, edge2 = Q(-k1, c1), Q(-k2, c2)
    dir1 = op1 if c1 > 0 else FLIP[op1]
    dir2 = op2 if c2 > 0 else FLIP[op2]
    return edge1 == edge2 and dir1 == dir2


def consecutive_model(rng: random.Random, seed: int, *, parity=None, count=None,
                      m=None, target=None, pair=None, d=None, op=None,
                      phrase=None, var="x", wrongs=None) -> Item:
    """m times one of n consecutive integers against d less (more) than the sum
    of two others (Bluebook t7.m1.23)."""
    parity = parity or rng.choice(["odd", "odd", "even", "plain"])
    count = int(count or rng.choice([3, 4, 4, 5]))
    plural_, single, step = PARITY[parity]
    target = int(target or rng.randint(2, count))
    if pair is None:
        others = [i for i in range(1, count + 1) if i != target]
        pair = sorted(rng.sample(others, 2))
    i, j = pair
    m = int(m or rng.randint(2, 15))
    d = int(d or rng.randint(5, 40))
    op = op or rng.choice(["<=", ">="])
    phrase = phrase or rng.choice(["less", "less", "more"])
    sign = 1 if phrase == "less" else -1                 # less: minus d
    if count < max(target, j):
        raise ItemError("the positions have to exist in the set")

    def summed(n1, n2, slip=False) -> str:
        f = (lambda n: _nth_slip(var, n)) if slip else (lambda n: _nth(var, step, n))
        return f"{f(n1)} + {f(n2)}"

    def times(n, slip=False) -> str:
        inner = _nth_slip(var, n) if slip else _nth(var, step, n)
        inner = inner if inner.startswith("(") else f"({inner})"
        return f"{m}{inner}"

    def right(n1, n2, slip=False) -> str:
        s = summed(n1, n2, slip)
        return f"{s} {MINUS} {d}" if sign > 0 else f"{s} + {d}"

    def reversed_(n1, n2, slip=False) -> str:
        s = summed(n1, n2, slip)
        return f"{d} {MINUS} ({s})" if sign > 0 else f"{s} {MINUS} {d}"

    key = rel(times(target), op, right(i, j))
    # the position slip (x + n for the nth) only shows where it changes a term
    moved = [k for k in (target, i, j) if _nth_slip(var, k) != _nth(var, step, k)]
    if not moved:
        raise ItemError("the position slip changes nothing here")
    k0 = moved[0]
    pool = {
        "reversed": Mis(f"wrote '{d} {phrase} than the sum' as "
                        + (f"{d} minus the sum" if sign > 0 else
                           f"the sum minus {d}")
                        + " and turned the inequality around",
                        rel(times(target), FLIP[op], reversed_(i, j))),
        "position": Mis(f"wrote the {ORDINAL[k0]} {single} as "
                        f"{_nth_slip(var, k0).strip('()')} instead of "
                        f"{_nth(var, step, k0).strip('()')}, counting the "
                        f"position rather than the steps",
                        rel(times(target, True), op, right(i, j, True))),
        "both": Mis(f"counted the position rather than the steps and also "
                    f"wrote '{d} {phrase} than the sum' backward",
                    rel(times(target, True), FLIP[op],
                        reversed_(i, j, True))),
        "flip": Mis(f"read '{WORD[op]}' as '{WORD[FLIP[op]]}'",
                    rel(times(target), FLIP[op], right(i, j))),
        "d_sign": Mis(f"{'added' if sign > 0 else 'subtracted'} {d} instead "
                      f"of {'subtracting' if sign > 0 else 'adding'} it",
                      rel(times(target), op, f"{summed(i, j)} "
                          + (f"+ {d}" if sign > 0 else f"{MINUS} {d}"))),
    }
    # each option as (coefficient of x, constant, relation) of lhs - rhs, so a
    # slip that happens to describe the key's own set of x is refused
    t_off, s_off = step * (target - 1), step * (i - 1) + step * (j - 1)
    pt_off = 0 if target == 1 else target
    ps_off = (0 if i == 1 else i) + (0 if j == 1 else j)
    lins = {
        "key": (m - 2, m * t_off - s_off + sign * d, op),
        "reversed": ((m + 2, m * t_off + s_off - d, FLIP[op]) if sign > 0 else
                     (m - 2, m * t_off - s_off + d, FLIP[op])),
        "position": (m - 2, m * pt_off - ps_off + sign * d, op),
        "both": ((m + 2, m * pt_off + ps_off - d, FLIP[op]) if sign > 0 else
                 (m - 2, m * pt_off - ps_off + d, FLIP[op])),
        "flip": (m - 2, m * t_off - s_off + sign * d, FLIP[op]),
        "d_sign": (m - 2, m * t_off - s_off - sign * d, op),
    }
    if m == 2:
        raise ItemError("x cancels, so the relation does not depend on it")
    for name, lin in lins.items():
        if name != "key" and _same_set(lins["key"], lin):
            raise ItemError(f"the {name} slip describes the key's own set")
    words = {"less": "less than", "more": "more than"}[phrase]
    stem = sent(f"In a set of {COUNT[count]} consecutive {plural_}, where the "
                f"integers are ordered from least to greatest, the first "
                f"integer is represented by {var}. The product of {m} and the "
                f"{ORDINAL[target]} {single} is {WORD[op]} {d} {words} the sum "
                f"of the {ORDINAL[i]} and {ORDINAL[j]} {plural_}. Which "
                f"inequality represents this situation?")
    P = {"kind": "ineq_consecutive", "step": step, "count": count, "m": m,
         "target": target, "pair": [i, j], "d": d, "op": op, "sign": sign,
         "var": var, "parity": parity}
    bare = lambda k: _nth(var, step, k).strip("()")            # noqa: E731
    rationale = (f"Consecutive {plural_} go up by {step}, so the "
                 f"{ORDINAL[target]} is {bare(target)} and the "
                 f"{ORDINAL[i]} and {ORDINAL[j]} are {bare(i)} and "
                 f"{bare(j)}. {d} {words} their sum is "
                 f"{right(i, j)}, and {m} times the {ORDINAL[target]} is "
                 f"{WORD[op]} that, so {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.consecutive_model", "writing an inequality from a "
                "description", "hard", seed, stem, "mcq", E(0), letter,
                rationale, ch, wh, list(ch), params=P)


# -------------------------------------------------------- ineq.graph_shaded

GRAPH_CSS = (".ax{stroke:currentColor;stroke-width:1.4;fill:none}"
             ".gr{stroke:currentColor;stroke-width:.6;opacity:.35}"
             ".bd{stroke:currentColor;stroke-width:3;fill:none}"
             ".sh{fill:currentColor;opacity:.22;stroke:none}"
             ".pt{fill:currentColor}"
             ".lb{fill:currentColor;font:11px ui-sans-serif,system-ui,sans-serif}"
             ".it{fill:currentColor;font:italic 13px ui-serif,Georgia,serif}")


def _clip(corners, inside):
    """The window polygon cut down to one side of a line (one clip pass)."""
    out = []
    for k in range(len(corners)):
        p, q = corners[k], corners[(k + 1) % len(corners)]
        fp, fq = inside(*p), inside(*q)
        if fp >= 0:
            out.append(p)
        if (fp > 0 > fq) or (fp < 0 < fq):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def shaded_svg(x0, x1, y0, y1, step, label_step, line, op) -> str:
    """An xy-plane with the solution region of one linear inequality shaded.

    `line` is ("h", c) for y = c, ("v", c) for x = c, or ("s", m, b) for
    y = mx + b. A strict relation draws the boundary dashed.
    """
    w_units, h_units = x1 - x0, y1 - y0
    px = Q(300, max(w_units, h_units))
    pad_l, pad_t, pad_r, pad_b = 34, 22, 24, 30
    W = int(w_units * px) + pad_l + pad_r
    H = int(h_units * px) + pad_t + pad_b

    def X(x):
        return round(float(pad_l + (Q(x) - x0) * px), 2)

    def Y(y):
        return round(float(pad_t + (y1 - Q(y)) * px), 2)

    up = op in (">", ">=")
    if line[0] == "h":
        f = (lambda x, y: (Q(y) - line[1]) if up else (line[1] - Q(y)))
        ends = [(Q(x0), line[1]), (Q(x1), line[1])]
    elif line[0] == "v":
        f = (lambda x, y: (Q(x) - line[1]) if up else (line[1] - Q(x)))
        ends = [(line[1], Q(y0)), (line[1], Q(y1))]
    else:
        m, b = line[1], line[2]
        f = (lambda x, y: (Q(y) - m * x - b) if up else (m * x + b - Q(y)))
        pts = []
        for x in (Q(x0), Q(x1)):
            pts.append((x, m * x + b))
        for yy in (Q(y0), Q(y1)):
            if m != 0:
                pts.append(((yy - b) / m, yy))
        inwin = sorted({p for p in pts if x0 <= p[0] <= x1 and y0 <= p[1] <= y1})
        if len(inwin) < 2:
            raise ItemError("the boundary line misses the window")
        ends = [inwin[0], inwin[-1]]
    corners = [(Q(x0), Q(y0)), (Q(x1), Q(y0)), (Q(x1), Q(y1)), (Q(x0), Q(y1))]
    region = _clip(corners, f)
    if len(region) < 3:
        raise ItemError("the shaded side is outside the window")
    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'xmlns="http://www.w3.org/2000/svg"><style>{GRAPH_CSS}</style>']
    poly = " ".join(f"{X(x)},{Y(y)}" for x, y in region)
    out.append(f'<polygon class="sh" points="{poly}"/>')
    v = x0
    while v <= x1:
        out.append(f'<line class="gr" x1="{X(v)}" y1="{Y(y0)}" x2="{X(v)}" '
                   f'y2="{Y(y1)}"/>')
        v += step
    v = y0
    while v <= y1:
        out.append(f'<line class="gr" x1="{X(x0)}" y1="{Y(v)}" x2="{X(x1)}" '
                   f'y2="{Y(v)}"/>')
        v += step
    ax_y = 0 if y0 <= 0 <= y1 else y0
    ax_x = 0 if x0 <= 0 <= x1 else x0
    out.append(f'<line class="ax" x1="{X(x0)}" y1="{Y(ax_y)}" x2="{X(x1) + 12}" '
               f'y2="{Y(ax_y)}"/>')
    out.append(f'<line class="ax" x1="{X(ax_x)}" y1="{Y(y0)}" x2="{X(ax_x)}" '
               f'y2="{Y(y1) - 12}"/>')
    out.append(f'<path class="pt" d="M{X(x1) + 12},{Y(ax_y)} l-6,-3.5 v7 z"/>')
    out.append(f'<path class="pt" d="M{X(ax_x)},{Y(y1) - 12} l-3.5,6 h7 z"/>')
    out.append(f'<text class="it" x="{X(x1) + 8}" y="{Y(ax_y) + 18}">x</text>')
    out.append(f'<text class="it" x="{X(ax_x) - 14}" y="{Y(y1) - 10}">y</text>')
    v = x0
    while v <= x1:
        if v and v % label_step == 0:
            out.append(f'<text class="lb xl" x="{X(v)}" y="{Y(ax_y) + 15}" '
                       f'text-anchor="middle">{num(v)}</text>')
        v += step
    v = y0
    while v <= y1:
        if v and v % label_step == 0:
            out.append(f'<text class="lb yl" x="{X(ax_x) - 6}" y="{Y(v) + 4}" '
                       f'text-anchor="end">{num(v)}</text>')
        v += step
    out.append(f'<text class="it" x="{X(ax_x) - 12}" y="{Y(ax_y) + 15}">O</text>')
    dash = ' stroke-dasharray="7 5"' if op in ("<", ">") else ""
    (ax_, ay_), (bx_, by_) = ends
    out.append(f'<line class="bd" x1="{X(ax_)}" y1="{Y(ay_)}" x2="{X(bx_)}" '
               f'y2="{Y(by_)}"{dash}/>')
    out.append("</svg>")
    return "".join(out)


GRAPH_WINDOWS = {
    # x0, x1, y0, y1, gridline step, label step
    "tall": (-15, 15, 0, 60, 5, 5),
    "square": (-10, 10, -10, 10, 1, 2),
    "wide": (0, 60, -15, 15, 5, 5),
}


def graph_shaded(rng: random.Random, seed: int, *, shape=None, c=None, m=None,
                 b=None, op=None, window=None, wrongs=None) -> Item:
    """Which inequality the shaded half-plane shows (Bluebook t11.m2.10)."""
    shape = shape or rng.choice(["horizontal", "vertical", "slanted"])
    op = op or rng.choice(["<", "<=", ">", ">="])
    if shape == "horizontal":
        window = window or rng.choice(["tall", "square"])
        x0, x1, y0, y1, step, lab = GRAPH_WINDOWS[window]
        c = Q(c if c is not None else rng.randint(y0 + 2, y1 - 2))
        if c == 0:
            raise ItemError("a boundary on the axis hides the line")
        line, var, other = ("h", c), "y", "x"
        key = rel("y", op, num(c))
        pool = {
            "axis": Mis(f"read the horizontal line y = {num(c)} as the "
                        f"vertical line x = {num(c)}", rel("x", op, num(c))),
            "axis_flip": Mis(f"used x for the boundary and read the shaded "
                             f"side the wrong way round",
                             rel("x", FLIP[op], num(c))),
            "flip": Mis("read the shaded side the wrong way round",
                        rel("y", FLIP[op], num(c))),
            "strict": Mis(_strict_reason(op), rel("y", _toggle(op), num(c))),
        }
        tier = "easy"
    elif shape == "vertical":
        window = window or rng.choice(["wide", "square"])
        x0, x1, y0, y1, step, lab = GRAPH_WINDOWS[window]
        c = Q(c if c is not None else rng.randint(x0 + 2, x1 - 2))
        if c == 0:
            raise ItemError("a boundary on the axis hides the line")
        line = ("v", c)
        key = rel("x", op, num(c))
        pool = {
            "axis": Mis(f"read the vertical line x = {num(c)} as the "
                        f"horizontal line y = {num(c)}", rel("y", op, num(c))),
            "axis_flip": Mis("used y for the boundary and read the shaded side "
                             "the wrong way round", rel("y", FLIP[op], num(c))),
            "flip": Mis("read the shaded side the wrong way round",
                        rel("x", FLIP[op], num(c))),
            "strict": Mis(_strict_reason(op), rel("x", _toggle(op), num(c))),
        }
        tier = "easy"
    else:
        window = "square"
        x0, x1, y0, y1, step, lab = GRAPH_WINDOWS[window]
        m = Q(m if m is not None else rng.choice([-3, -2, -1, 1, 2, 3]))
        b = Q(b if b is not None else rng.randint(-5, 5))
        if b == 0 or abs(m) == abs(b):
            raise ItemError("the slope and intercept have to be told apart")
        line = ("s", m, b)
        rhs = side([(m, "x")], b)
        key = rel("y", op, rhs)
        pool = {
            "flip": Mis("read the shaded side the wrong way round",
                        rel("y", FLIP[op], rhs)),
            "slope_sign": Mis("read the slope with the wrong sign",
                              rel("y", op, side([(-m, "x")], b))),
            "swapped": Mis("exchanged the slope and the y-intercept",
                           rel("y", op, side([(b, "x")], m))),
            "strict": Mis(_strict_reason(op), rel("y", _toggle(op), rhs)),
        }
        tier = "medium"
    figure = shaded_svg(x0, x1, y0, y1, step, lab, line, op)
    stem = ("The shaded region shown in the graph represents all the solutions "
            "to which inequality?")
    P = {"kind": "ineq_graph_shaded", "shape": shape, "op": op,
         "line": [line[0]] + [float(v) for v in line[1:]], "window": window}
    side_word = {"<": "below", "<=": "below", ">": "above", ">=": "above"}[op]
    if shape == "vertical":
        side_word = {"below": "to the left of", "above": "to the right of"}[
            side_word]
    style = "dashed, so the line itself is not included" if op in ("<", ">") \
        else "solid, so the line itself is included"
    edge = {"horizontal": f"y = {num(c) if c is not None else ''}",
            "vertical": f"x = {num(c) if c is not None else ''}"}.get(shape)
    if shape == "slanted":
        edge = f"y = {side([(m, 'x')], b)}"
    rationale = (f"The boundary line is {edge}, "
                 f"the shaded region lies {side_word} it, and the line is "
                 f"{style}; so the region is {key}.")
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.graph_shaded", "reading an inequality off a graph", tier,
                seed, stem, "mcq", E(0), letter, rationale, ch, wh, list(ch),
                figure=figure, params=P)


def _toggle(op: str) -> str:
    return {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}[op]


def _strict_reason(op: str) -> str:
    if op in ("<", ">"):
        return ("treated the dashed boundary line as solid, so the line was "
                "counted as part of the solutions")
    return ("treated the solid boundary line as dashed, so the line was left "
            "out of the solutions")
