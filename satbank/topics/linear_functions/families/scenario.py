"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md, group T4): each keeps its parent's
mathematics, difficulty and formats, and its named wrong answers (the corrected task-5 pool where the parent is
REPLACED), and draws its situation from the scenario library (satbank/scenarios), structure initial_rate, wave s1,
one case per seed.

  lin.model_value_alt1       a fixed amount plus (or minus) a rate, stated in words, evaluated at a printed input
                             (medium, multiple choice and grid-in). Parent lin.model_value, forward frames.
  lin.interpret_slope_alt1   the best interpretation of the coefficient of the input in y = b + mx (medium,
                             multiple choice, sentence options). Parent lin.interpret_slope.
  lin.graph_read_alt2        a value read off the drawn line at an input on a gridline (easy, multiple choice).
                             Parent lin.graph_read, which serves lin.graph_read_alt1 (task 5); the wrong answers
                             are that corrected sibling's pool.

And, for the next most-served word-problem families of the topic (same rules):

  lin.interpret_constant_alt1     the best interpretation of the constant b in y = b + mx (medium, multiple
                                  choice). Parent lin.interpret_constant, "start" frames.
  lin.interpret_x_intercept_alt2  the best interpretation of the x-intercept of y = b - mx for an amount that runs
                                  down (medium, multiple choice). Parent lin.interpret_x_intercept.
  lin.fee_and_rate_alt2           the equation for a start plus a rate for each unit (easy, multiple choice).
                                  Parent lin.fee_and_rate.
  lin.context_two_points_alt1     two readings of a quantity that changes at a constant rate, and its value at a
                                  third input (hard, multiple choice and grid-in). Parent lin.context_two_points,
                                  "predict" frames.
  lin.model_equation_alt1         a starting amount and a constant rate (added or taken away) as an equation
                                  (easy, multiple choice). Parent lin.model_equation, "model" frames.

Skipped from the topic's wave-2 list: lin.affine_conversion (an affine temperature scale; the convert structure
covers proportional conversions only and says so), lin.unit_relation (one fixed table of three macronutrients'
energy per gram; no structure carries a three-row per-gram table) and lin.slope_of_rule (its drain question has
no honest slip below the key, so the key letter cannot reach C or D without fillers; the corrected sibling
balances its letters with bare "parallel" frames, which have no situation to vary).

The pattern is le2.coefficient_gridin_alt2 (linear_equations_in_two_variables/families/scenario.py):

  * the case comes from `pick(rng, "initial_rate", upto=WAVE, where=...)`, the narrowing on case fields only;
  * every number is drawn from the case's own ranges (`draw`), then the parent's rejections and the case's
    `limits` apply;
  * the stem is the case's text slots plus this module's own question sentence;
  * params carry `case` (the id) and every number the audit needs; the audit never reads the case.

Two stems print no numbers in their opening (the interpretation and the graph ask the student to find them in the
equation or the picture), so they open with the case's actor and scene instead of its `setup`, and they take only
cases whose definitions read on their own (`_standalone`).
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text, gridin_mistakes
from ....plot import _ticks, line_graph
from ....scenarios import draw, fill, pick, units
from ...linear_functions.common import MINUS, ex
from .traps import _options, _plain, _spread, _under

__all__ = ["model_value_alt1", "interpret_slope_alt1", "graph_read_alt2", "interpret_constant_alt1",
           "interpret_x_intercept_alt2", "fee_and_rate_alt2", "context_two_points_alt1",
           "model_equation_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped (a later wave is a new template)


# ------------------------------------------------------------------ helpers

def _ok(case) -> bool:
    """The start, the rate and the total are amounts of one unit (the case contract)."""
    r = case.roles
    return r["fixed"].unit == r["rate"].unit == r["y"].unit and bool(r["rate"].per) and _clean(case)


# Definitions a stem can use as they stand (blind-solve review, 2026-12-07): the rate's unit is the unit x counts
# ("for each additional day" beside "the number of workdays" is not), and no tense that clashes with a present
# "is" ("had been downloaded is", "minutes from now ... sorted tonight").
_PLURAL = {"person": "people"}
_TENSE = re.compile(r"\b(had|from now)\b")


def _clean(case) -> bool:
    per = case.roles["rate"].per
    words = re.findall(r"[a-z\-]+", case.text["x_def"].lower())
    counted = any(w == per or w == _PLURAL.get(per) or w.startswith(per) or (len(w) > 3 and per.startswith(w))
                  for w in words)
    return counted and not _TENSE.search(case.text["x_def"] + " " + case.text["y_def"])


# A definition that points back into the setup ("since then", "on the second day") cannot stand under an opening
# that leaves the setup out. Cases whose definitions do are left to the templates that print the setup. The
# second line (reviewer, 2026-12-07) holds events and things only the setup names: "since the food drive ended",
# "since the delivery", "since the pump was started", "since the shift change", "the test and the tutoring".
_BACKREF = re.compile(r"\b(since then|second day|first night|the break|the plan|the instructions"
                      r"|the food drive|since the delivery|the pump was|the shift change|the test and)\b")


# A person or thing the definitions name with "the" ("the golfer's total cost", "the customer pays") that the actor
# and scene never named: the case's setup introduces it, and the stems that open with the actor and scene do not
# print the setup (wave-3 review; the same rule as linear_functions/families/scenario_w3.py `_named`).
_AGENT = re.compile(r"\bthe ([a-z-]+)(?:'s\b| (?:pays|plays|buys|rents|makes|uses|works|sells|delivers|takes"
                    r"|charges|harvests|spends)\b)")


def _named(case) -> bool:
    intro = f"{case.actor} {case.scene}".lower()
    return all(w in intro for w in _AGENT.findall(case.text["x_def"] + " " + case.text["y_def"]))


def _standalone(case) -> bool:
    return _ok(case) and not _BACKREF.search(case.text["x_def"] + " " + case.text["y_def"]) and _named(case)


def _case(rng, ok, case_id):
    return pick(rng, "initial_rate", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _intro(case) -> str:
    """'A farmer rents a tractor from an equipment yard.': who and what, with no numbers."""
    return f"{_cap(case.actor)} {case.scene}."


def _mid(phrase: str) -> str:
    """A definition used mid-sentence closes its own aside: 'the child's height, in inches,' before 'when'."""
    i = phrase.rfind(", ")
    # an aside is open only when it is the last of an odd number of commas: 'the amount, in dollars, in the trip
    # fund' has closed its aside already
    open_ = phrase.count(",") % 2 == 1
    return phrase + "," if open_ and i >= 0 and re.match(r", (in|as) ", phrase[i:]) else phrase


def _letters(case):
    X, Y = case.roles["x"].letter, case.roles["y"].letter
    if not (len(X) == 1 and len(Y) == 1 and X.isalpha() and Y.isalpha() and X.lower() != Y.lower()) \
            or {X, Y} & {"a", "i", "I"}:
        return "x", "y"           # d and D side by side read as one letter
    return X, Y


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _n(v, places=None) -> str:
    """A bare number as the page prints it: 1,250, 3.5, 412.50."""
    return units.number(v, places)


def _y_ok(case, y) -> bool:
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    return y > 0 and Q(str(lo)) <= y <= Q(str(hi))


def _whole_y(case) -> bool:
    return case.roles["y"].unit == "count"


def _money(case) -> bool:
    return case.roles["y"].unit == "dollar"


# ============================================================ lin.model_value_alt1

# Key letters over seeds 0 to 999 (options print in ascending order, so the letter is how many slips print under
# the key). A falling amount has fewer slips above the key and a growing one fewer below it, so the ends are drawn
# a little more often to keep each letter near a quarter.
VALUE_WEIGHTS = (1.3, 1, 1, 1.1)


def model_value_alt1(rng: random.Random, seed: int, *, case_id=None, fmt=None) -> Item:
    """The setup states the start and the rate; the total at a printed input is asked for."""
    case = _case(rng, _ok, case_id)
    s = case.sign
    b, m, x = draw(rng, case, "fixed"), draw(rng, case, "rate"), draw(rng, case, "x")
    if m == b:
        raise ItemError("the start and the rate must be told apart")
    if x <= 1:
        raise ItemError("an input of 1 or less leaves the rate's own slips equal to the key")
    key = b + s * m * x
    if not _y_ok(case, key):
        raise ItemError("the total is outside what this situation allows")
    if _whole_y(case) and key.denominator != 1:
        raise ItemError("a count must come out whole")
    money = _money(case)
    if money and (key * 100).denominator != 1:
        raise ItemError("no half-cent")
    places = 2 if money and any(v.denominator != 1 for v in (b, m, key)) else None
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    under = _under(rng, VALUE_WEIGHTS)

    F, R, per = case.roles["fixed"].label, case.roles["rate"].label, case.roles["rate"].per
    xs = _n(x)
    if s > 0:
        pool = [
            Mis(f"added the {R} once instead of once for each {per}", b + m),
            Mis(f"added {xs} to the {R} instead of multiplying the {R} by {xs}", b + m + x),
            Mis(f"left out the {F}", m * x),
            Mis(f"gave the {F} without adding the {R} for {xs} {_plural(per, x)}", b),
            Mis(f"subtracted the {R} for {xs} {_plural(per, x)} instead of adding it", b - m * x),
            Mis(f"added the {R} to the {F} and multiplied the sum by {xs}", (b + m) * x),
            Mis(f"swapped the {F} and the {R}, multiplying the {F} by {xs}", m + b * x),
            Mis(f"counted the {F} twice", 2 * b + m * x),
            Mis(f"multiplied the {R} by {_n(x + 1)} instead of {xs}", b + m * (x + 1)),
        ]
    else:
        pool = [
            Mis(f"gave the amount taken away in {xs} {_plural(per, x)} instead of the amount left", m * x),
            Mis(f"subtracted the {R} once instead of once for each {per}", b - m),
            Mis(f"gave the {F} without taking away the {R} for {xs} {_plural(per, x)}", b),
            Mis(f"added the {R} for {xs} {_plural(per, x)} instead of subtracting it", b + m * x),
            Mis(f"subtracted the {R} from the {F} and multiplied the difference by {xs}", (b - m) * x),
            Mis(f"multiplied the {R} by {_n(x + 1)} instead of {xs}", b - m * (x + 1)),
            Mis(f"multiplied the {R} by {_n(x - 1)} instead of {xs}", b - m * (x - 1)),
            Mis(f"took away the {R} for {xs} {_plural(per, x)} twice", b - 2 * m * x),
        ]

    def fine(v):
        if v is None or v <= 0 or v == key or not Q(1, 20) <= v / key <= 20:
            return False
        if s < 0 and v > b and v != b + m * x:
            return False                # more than there ever was, and not the named sign slip
        if s > 0 and v > 5 * key:
            return False
        if _whole_y(case) and v.denominator != 1:
            return False
        if money and (v * 100).denominator != 1:
            return False
        return v.denominator == 1 or _terminates(v)
    pool = [mi for mi in pool if fine(mi.value)]

    sign = "+" if s > 0 else MINUS
    rationale = (f"The amount starts at {_n(b, places)} and {'grows' if s > 0 else 'falls'} by {_n(m, places)} "
                 f"for each {per}, so at {xs} {_plural(per, x)} it is {_n(b, places)} {sign} {_n(m, places)}({xs}) = "
                 f"{_n(key, places)}.")
    stem = (f"{fill(case, 'setup', {'fixed': b, 'rate': m})} What is {_mid(case.text['y_def'])} when "
            f"{_mid(case.text['x_def'])} is {xs}?")
    P = {"kind": "lf_model_value_alt1", "direction": "forward", "m": _r(s * m), "b": _r(b), "x": _r(x),
         "approx": False, "money": False, "case": case.id}
    keyx = ex(key)
    if fmt == "spr":
        if len(keyx.gridin()) > 5:
            raise ItemError("the total does not fit a grid-in")
        return Item("lin.model_value_alt1", "evaluating a linear model", "medium", seed, stem, "spr", keyx,
                    keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, [Mis(mi.reason, ex(mi.value)) for mi in pool]))

    def show(v):
        return _n(Q(v.coef) if hasattr(v, "coef") else v, places)
    picked = _spread(key, pool, rng, show, under)
    if places:
        P["places"] = 2
    choices, latex, reasons, letter = _options(key, picked, rng, fmt_value=show, signed=False)
    return Item("lin.model_value_alt1", "evaluating a linear model", "medium", seed, stem, "mcq", keyx, letter,
                rationale, choices, reasons, latex, params=P)


def _plural(per: str, v) -> str:
    """The rate's own unit after a count: 'hour'/'hours', and a unit the table does not know (sheep, person)
    taken from the table when it is there and otherwise left as the case names it after 1."""
    try:
        return units.word(v, per)
    except KeyError:
        if Q(v) == 1:
            return per
        return {"person": "people", "sheep": "sheep", "copy": "copies", "lunch": "lunches",
                "coffee": "coffees", "bucket": "buckets"}.get(per, per + "s")


def _terminates(v) -> bool:
    d = Q(v).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1 and Q(v).denominator <= 100


# ======================================================== lin.interpret_slope_alt1

def interpret_slope_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """y = b + mx (or b - mx) in the situation's letters; which sentence says what m means."""
    case = _case(rng, _standalone, case_id)
    s = case.sign
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    if m == 1 or m == b or (s < 0 and b == 2 * m):
        raise ItemError("the rate must not also be the start, the value at 1, or its own reciprocal")
    X, Y = _letters(case)
    M, B = _n(m), _n(b)
    eq = f"{Y} = {M}{X} + {B}" if s > 0 else f"{Y} = {B} {MINUS} {M}{X}"
    xd, yd = case.text["x_def"], case.text["y_def"]
    xm, ym = _mid(xd), _mid(yd)          # the same, inside a sentence
    per = case.roles["rate"].per
    up, down = ("increases", "increase") if s > 0 else ("decreases", "decrease")
    roles = {
        "rate": f"{_cap(ym)} {up} by {M} for each increase of 1 in {xd}.",
        "start_as_rate": f"{_cap(ym)} is {M} when {xm} is 0.",
        "after_one": f"{_cap(ym)} is {M} when {xm} is 1.",
        "swapped": f"{_cap(xm)} increases by {M} for each {down} of 1 in {yd}.",
        "inverted": f"{_cap(ym)} {up} by 1 for each increase of {M} in {xd}.",
    }
    why = {
        "start_as_rate": f"took the rate for the value of {Y} when {X} is 0, which is the constant {B}",
        "after_one": f"read the rate as the value of {Y} when {X} is 1, leaving out the constant {B}",
        "swapped": f"swapped the two quantities in the rate, as if {X} changed by {M} for each 1 of {Y}",
        "inverted": "inverted the rate",
    }
    wrong = [Mis(why[k], roles[k]) for k in rng.sample(list(why), 4)]
    stem = (f"{_intro(case)} The equation {eq} models this situation, where {Y} is {ym} and {X} is {xd}. "
            f"What is the best interpretation of {M} in this context?")
    rationale = (f"{M} multiplies {X}, so it is the rate: each additional {per} "
                 f"{'adds' if s > 0 else 'takes away'} {M} {'to' if s > 0 else 'from'} {Y}. "
                 f"The constant {B} is the value of {Y} when {X} is 0.")
    choices, reasons, letter = assemble_text(roles["rate"], wrong, rng)
    by_text = {v: k for k, v in roles.items()}
    P = {"kind": "lf_interpret_slope_alt1", "ask": "slope", "m": _r(s * m), "b": _r(b), "case": case.id,
         "roles": [by_text[c] for c in choices], "texts": list(choices)}
    return Item("lin.interpret_slope_alt1", "interpreting a rate of change", "medium", seed, stem, "mcq", E(0),
                letter, rationale, choices, reasons, list(choices), params=P)


# ============================================================ lin.graph_read_alt2

def _axis(var) -> str:
    """'Time (hours)', 'Total cost (dollars)', 'Sheep sheared'."""
    name = _cap(var.label)
    if var.unit == "count":
        return name
    return f"{name} ({units.unit(var.unit).many})"


GRAPH_WEIGHTS = (1, 1, 1, 1)


def graph_read_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """lin.graph_read_alt1's value question on a scenario line: read y at a printed x off the drawn line.

    The line runs from x = 0 (the start, on the vertical axis) to the case's largest input, and the asked input
    sits on a labelled vertical gridline. When the value there lands on a horizontal gridline or halfway between
    two, the stem asks for the value; otherwise it asks which option is closest to it. Either way every printed
    slip is at least half a gridline from the key, as the corrected sibling demands, so a reading anywhere within
    a quarter gridline picks the key and nothing else.
    """
    case = _case(rng, _standalone, case_id)
    s = case.sign
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    xr = case.roles["x"]
    x1 = Q(xr.grid()[-1])
    if x1 <= 0:
        raise ItemError("no input range to draw")
    pts = [(0, b), (x1, b + s * m * x1)]
    if not all(_y_ok(case, y) or y == 0 for _, y in pts) or pts[1][1] < 0:
        raise ItemError("the line leaves what this situation allows")
    ys = [float(y) for _, y in pts]
    yt = _ticks(min(min(ys), 0.0), max(ys) * 1.1 or 1.0)
    if len(yt) < 3:
        raise ItemError("too few gridlines to read a value")
    gap = Q(str(yt[1] - yt[0]))
    xt = [Q(str(v)) for v in _ticks(0.0, float(x1))]
    grid = set(xr.grid())
    inner = [v for v in xt if 0 < v < x1 and v in grid and b + s * m * v > 0]
    if not inner or len(xt) < 3:
        raise ItemError("no gridline input to ask about")
    # the key's place (and so its letter) is fixed by the seed, so the registry's redraws cannot drift towards the
    # places that are easy to fill
    under = random.Random(f"place-{seed}").choices(range(4), weights=GRAPH_WEIGHTS)[0]
    step = xt[1] - xt[0]
    tol = gap / 2
    top = Q(str(max(max(ys) * 1.1, yt[-1])))     # a value above the drawn frame is off the picture
    # money prints to the cent only when a printed value has cents: a value read off a picture as 85.00 claims a
    # precision no reader has (reviewer, 2026-12-07)
    places = None
    money = _money(case)

    def show(v):
        return _n(Q(v.coef) if hasattr(v, "coef") else v, places)

    # the asked input is drawn among the gridlines where this letter's slips exist (a key near the top of a
    # rising line has nothing above it to print), in a random order fixed by the rng
    order = rng.sample(inner, len(inner))
    for x in order:
        key = b + s * m * x
        if (_whole_y(case) and key.denominator != 1) or (money and (key * 100).denominator != 1):
            continue
        X = _n(x)
        moved = "risen" if s > 0 else "fallen"
        pool = [Mis(f"read the line at x = {_n(x - step)} instead of x = {X}",
                    b + s * m * (x - step) if x - step in grid else None),
                Mis(f"read the line at x = {_n(x + step)} instead of x = {X}",
                    b + s * m * (x + step) if x + step in grid else None),
                Mis("read the value where the line meets the vertical axis", b),
                Mis(f"read the line at its right end, x = {_n(x1)}, instead of at x = {X}", b + s * m * x1),
                Mis("gave the rate rather than the value at that input", m),
                Mis(f"gave how much the line has {moved} from x = 0 to x = {X} instead of its value there",
                    m * x),
                Mis(f"added the value where the line meets the vertical axis to the value at x = {X}", key + b),
                Mis(f"multiplied the value at x = 1 by {X}, as if the line went through the origin",
                    (b + s * m) * x)]
        pool = [mi for mi in pool if mi.value is not None and mi.value > 0 and abs(mi.value - key) >= tol
                and Q(1, 20) < mi.value / key < 20 and mi.value <= top
                and (not _whole_y(case) or mi.value.denominator == 1) and _terminates(mi.value)
                and (not money or (mi.value * 100).denominator == 1)]
        try:
            picked = _spread(key, pool, rng, show, under)
        except ItemError:
            continue
        break
    else:
        raise ItemError("no gridline input has slips on both sides of the key for this letter")
    exact = (key / gap).denominator == 1      # the line crosses a gridline crossing at the asked x
    if money and any(v.denominator != 1 for v in [key] + [mi.value for mi in picked]):
        places = 2
    choices, latex, reasons, letter = _options(key, picked, rng, fmt_value=show)
    fig = line_graph(pts, _axis(xr), _axis(case.roles["y"]))
    ask = (f"what is the value of y when x is {X}?" if exact else
           f"which of the following is closest to the value of y when x is {X}?")
    stem = (f"{_intro(case)} The graph shows the relationship between x, {case.text['x_def']}, and y, "
            f"{case.text['y_def']}. According to the graph, {ask}")
    P = {"kind": "lf_graph_read_alt2", "ask": "value", "m": _r(s * m), "b": _r(b), "x": _r(x), "case": case.id}
    rationale = (f"The line starts at {_n(b)} on the vertical axis and {'rises' if s > 0 else 'falls'} "
                 f"{_n(m)} for every 1 along, so at x = {X} it reads {_n(b)} "
                 f"{'+' if s > 0 else MINUS} {_n(m)}({X}) = {_n(key)}.")
    return Item("lin.graph_read_alt2", "reading a value off a graph", "easy", seed, stem, "mcq", ex(key), letter,
                rationale, choices, reasons, latex, figure=fig, params=P)


# ===================================================== lin.interpret_constant_alt1

def interpret_constant_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """lin.interpret_constant's "start" question on y = b + mx (or b - mx): which sentence says what b means.

    The parent's wrong readings, in this situation's words: the constant read as the rate, as the value after
    one unit, and as the input at which the amount reaches zero.
    """
    case = _case(rng, _standalone, case_id)
    s = case.sign
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    if m == 1 or m == b or b + s * m == b:
        raise ItemError("the constant must not also be the rate, or the value after one unit")
    X, Y = _letters(case)
    M, B = _n(m), _n(b)
    eq = f"{Y} = {M}{X} + {B}" if s > 0 else f"{Y} = {B} {MINUS} {M}{X}"
    xd, yd = case.text["x_def"], case.text["y_def"]
    xm, ym = _mid(xd), _mid(yd)
    up = "increases" if s > 0 else "decreases"
    roles = {
        "start": f"{_cap(ym)} is {B} when {xm} is 0.",
        "rate": f"{_cap(ym)} {up} by {B} for each increase of 1 in {xd}.",
        "after_one": f"{_cap(ym)} is {B} when {xm} is 1.",
        "zero_time": f"{_cap(xm)} is {B} when {ym} is 0.",
    }
    why = {
        "rate": "interpreted the rate of change rather than the constant term",
        "after_one": f"read the constant term as the value of {Y} after the first {case.roles['rate'].per}",
        "zero_time": f"read the constant term as the value of {X} at which {Y} reaches 0",
    }
    wrong = [Mis(why[k], roles[k]) for k in rng.sample(list(why), 3)]
    stem = (f"{_intro(case)} The equation {eq} models this situation, where {Y} is {ym} and {X} is {xd}. "
            f"What is the best interpretation of {B} in this context?")
    rationale = (f"When {X} is 0 the term with {X} is 0, so {Y} = {B}: the constant is the value of {Y} at the "
                 f"start. The coefficient {M} is the rate.")
    choices, reasons, letter = assemble_text(roles["start"], wrong, rng)
    by_text = {v: k for k, v in roles.items()}
    P = {"kind": "lf_interpret_constant_alt1", "mode": "start", "ask": "start", "m": _r(s * m), "b": _r(b),
         "case": case.id, "roles": [by_text[c] for c in choices], "texts": list(choices)}
    return Item("lin.interpret_constant_alt1", "interpreting a constant term", "medium", seed, stem, "mcq", E(0),
                letter, rationale, choices, reasons, list(choices), params=P)


# =================================================== lin.interpret_x_intercept_alt2

def _falling(case) -> bool:
    # an amount that runs down to 0 (a temperature never "runs out" at 0 degrees)
    return _standalone(case) and case.sign < 0 and units.unit(case.roles["y"].unit).dim != "temperature"


def interpret_x_intercept_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """lin.interpret_x_intercept on y = b - mx in a situation that runs down: the x-intercept is when the
    amount is used up.

    Every option has the one form "y is k when x is m" (blind solve, 2026-12-07: a key alone in the form "y is 0
    when ..." was findable from the meaning of an x-intercept without the division), so the arithmetic decides.
    The wrong readings: the y-intercept read as the x-intercept, the rate read as the x-value, the decrease added
    instead of subtracted, the rate divided by the start instead of the start by the rate. The intercept must lie
    within twice the longest input the case describes, so a morning's water use does not run for two days.
    """
    case = _case(rng, _falling, case_id)
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    if m == 1 or m == b:
        raise ItemError("the rate must be told apart from the start")
    xi = b / m
    whole = case.roles["x"].whole
    if (whole and xi.denominator != 1) or not _terminates(xi) or (xi * 10).denominator != 1:
        raise ItemError("the time to run out must print as the page would give it")
    if xi > 2 * Q(case.roles["x"].grid()[-1]):
        raise ItemError("the amount would last far beyond the period the situation describes")
    if xi in (b, m):
        raise ItemError("the intercept must be told apart from the start and the rate")
    M, B, XI = _n(m), _n(b), _n(xi)
    xd, yd = case.text["x_def"], case.text["y_def"]
    xm, ym = _mid(xd), _mid(yd)
    inv = m / b

    def says(y, x):
        return f"{_cap(ym)} is {_n(y)} when {xm} is {_n(x)}."
    roles = {"time": says(0, xi),
             "start_as_x": says(0, b),
             "rate_as_x": says(0, m),
             "added": says(b + m * xi, xi),
             "inverted": says(0, inv) if _terminates(inv) and inv not in (xi, b, m) else None}
    why = {"start_as_x": "read the y-intercept as the x-intercept",
           "rate_as_x": "took the rate for the value of x where y is 0",
           "added": "added the decrease instead of subtracting it",
           "inverted": "divided the rate by the start instead of the start by the rate"}
    keys = [k for k in why if roles[k] is not None]
    wrong = [Mis(why[k], roles[k]) for k in rng.sample(keys, len(keys))][:3]
    stem = (f"{_intro(case)} The equation y = {B} {MINUS} {M}x models this situation, where y is {ym} and x is "
            f"{xd}. The graph of this equation in the xy-plane is a line. What is the best interpretation of the "
            f"x-intercept of the graph in this context?")
    rationale = (f"The x-intercept is where y = 0: {B} {MINUS} {M}x = 0 gives x = {B}/{M} = {XI}, the value of x "
                 f"at which the amount is used up.")
    choices, reasons, letter = assemble_text(roles["time"], wrong, rng)
    by_text = {v: k for k, v in roles.items() if v is not None}
    P = {"kind": "lf_interpret_x_intercept_alt2", "ask": "time", "b": _r(b), "m": _r(m), "case": case.id,
         "roles": [by_text[c] for c in choices], "texts": list(choices)}
    return Item("lin.interpret_x_intercept_alt2", "interpreting an x-intercept", "medium", seed, stem, "mcq", E(0),
                letter, rationale, choices, reasons, list(choices), params=P)


# =========================================================== lin.fee_and_rate_alt2

def _growing(case) -> bool:
    return _ok(case) and case.sign > 0


def fee_and_rate_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """lin.fee_and_rate in a scenario: a start plus a rate for each unit, written as an equation. The parent's
    pool: the start multiplied by the rate as well, the two swapped (and multiplied), the start subtracted."""
    from .define import _text_item, sig
    case = _case(rng, _growing, case_id)
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    if m == b or m == 1:
        raise ItemError("the rate and the start must differ, and the rate must print")
    X, Y = _letters(case)
    money = _money(case)

    def a(v):
        return _n(v, 2 if money and Q(v).denominator != 1 else None)
    M, B = a(m), a(b)
    xd, yd = case.text["x_def"], case.text["y_def"]
    key = f"{Y} = {M}{X} + {B}"
    pool = [Mis(f"multiplied the {case.roles['fixed'].label} by the rate as well",
                (f"{Y} = {M}({X} + {B})", sig(m, m * b))),
            Mis(f"swapped the rate and the {case.roles['fixed'].label} and multiplied both",
                (f"{Y} = {B}({X} + {M})", sig(b, b * m))),
            Mis(f"swapped the rate and the {case.roles['fixed'].label}", (f"{Y} = {B}{X} + {M}", sig(b, m))),
            Mis(f"subtracted the {case.roles['fixed'].label} instead of adding it",
                (f"{Y} = {M}{X} {MINUS} {B}", sig(m, -b)))]
    pool = rng.sample(pool, len(pool))
    stem = (f"{fill(case, 'setup', {'fixed': b, 'rate': m})} Which equation gives {Y}, {yd}, in terms of "
            f"{X}, {xd}?")
    rationale = f"The rate multiplies the number of units and the {case.roles['fixed'].label} is added once: {key}."
    P = {"kind": "lf_fee_and_rate_alt2", "m": _r(m), "b": _r(b), "case": case.id}
    return _text_item("lin.fee_and_rate_alt2", "a linear model from a description", "easy", seed, stem, key,
                      sig(m, b), pool, rng, P, rationale)


# ===================================================== lin.context_two_points_alt1

TWO_POINT_WEIGHTS = (1, 1, 1, 1)
TWO_POINT_SPR = 0.4         # the parent's share of grid-ins


def context_two_points_alt1(rng: random.Random, seed: int, *, case_id=None, fmt=None) -> Item:
    """lin.context_two_points' "predict" question in a scenario: two readings of a quantity that changes at a
    constant rate, and its value at a third input (hard; multiple choice and grid-in, the grid-in share fixed by
    the seed). The start and the rate are never printed: the student finds the rate from the two readings.

    Wrong answers: the parent's (the nearer reading unchanged, the value halfway between the two inputs, one and
    two steps too far from the nearer reading) and the slips the two-step route invites (the change between
    the readings used as the change per unit, the change counted from 0 instead of from the nearer reading, the
    change found but not added on, the change subtracted).
    """
    case = _case(rng, _standalone, case_id)
    s = case.sign
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    xs = [v for v in case.roles["x"].grid() if v.denominator == 1]
    if len(xs) < 4:
        raise ItemError("too few whole inputs for three readings")
    x1, x2, x3 = sorted(rng.sample(xs, 2)) + [rng.choice(xs)]
    if x3 in (x1, x2) or 2 * x3 == x1 + x2:
        raise ItemError("the asked input must differ from both readings and from their midpoint")
    slope = s * m
    y1, y2, key = b + slope * x1, b + slope * x2, b + slope * x3
    if not all(_y_ok(case, v) for v in (y1, y2, key)):
        raise ItemError("a reading leaves what this situation allows")
    if _whole_y(case) and any(v.denominator != 1 for v in (y1, y2, key)):
        raise ItemError("a count must come out whole")
    if _money(case) and any((v * 100).denominator != 1 for v in (y1, y2, key)):
        raise ItemError("no half-cent")
    fmt = fmt or ("spr" if random.Random(f"fmt-{seed}").random() < TWO_POINT_SPR else "mcq")
    near = x1 if abs(x3 - x1) < abs(x3 - x2) else x2 if abs(x3 - x2) < abs(x3 - x1) else None
    per = case.roles["rate"].per
    pool = [Mis("evaluated the model halfway between the two given inputs", (y1 + y2) / 2),
            Mis("used the change between the two readings as the change for each "
                f"{per}", (y1 if near == x1 else y2) + (y2 - y1) * (x3 - (near or x1)) if near else None)]
    if near is not None:
        yn = y1 if near == x1 else y2
        away = 1 if x3 > near else -1
        pool += [Mis("used the nearer reading unchanged", yn),
                 Mis("stepped one unit too far from the nearer known point", key + away * slope),
                 Mis("stepped two units too far from the nearer known point", key + 2 * away * slope),
                 Mis(f"added the change from 0 to {_n(x3)} to the reading at {_n(near)} instead of the change "
                     f"from {_n(near)} to {_n(x3)}", yn + slope * x3),
                 Mis(f"found the change from {_n(near)} to {_n(x3)} but did not add it to the reading at "
                     f"{_n(near)}", slope * (x3 - near)),
                 Mis(f"subtracted the change from {_n(near)} to {_n(x3)} instead of adding it",
                     yn - slope * (x3 - near))]
    pool = [mi for mi in pool if mi.value is not None and mi.value > 0 and mi.value != key
            and Q(1, 20) < mi.value / key < 20 and _terminates(mi.value)
            and (not _whole_y(case) or mi.value.denominator == 1)]
    places = 2 if _money(case) and any(v.denominator != 1 for v in (y1, y2, key)) else None
    X1, X2, X3 = _n(x1), _n(x2), _n(x3)
    xm, ym = _mid(case.text["x_def"]), _mid(case.text["y_def"])
    stem = (f"{_intro(case)} {_cap(ym)} changes at a constant rate as {xm} increases. It is "
            f"{_n(y1, places)} when {xm} is {X1} and {_n(y2, places)} when {xm} is {X2}. Based on this, what "
            f"is {ym} when {xm} is {X3}?")
    rate = (y2 - y1) / (x2 - x1)
    rationale = (f"The rate of change is ({_n(y2, places)} {MINUS} {_n(y1, places)})/({X2} {MINUS} {X1}) = "
                 f"{_n(rate)} for each {per}, so at {X3} the value is {_n(y1, places)} + {_n(rate)}({X3} {MINUS} "
                 f"{X1}) = {_n(key, places)}.").replace("+ " + MINUS, MINUS + " ")
    P = {"kind": "lf_two_points_ctx_alt1", "ask": "predict", "x1": int(x1), "x2": int(x2), "x3": int(x3),
         "y1": _r(y1), "y2": _r(y2), "approx": False, "case": case.id}
    keyx = ex(key)
    if fmt == "spr":
        if len(keyx.gridin()) > 5:
            raise ItemError("the value does not fit a grid-in")
        return Item("lin.context_two_points_alt1", "a linear model from two readings", "hard", seed, stem, "spr",
                    keyx, keyx.gridin(), rationale, params=P,
                    spr_mistakes=gridin_mistakes(keyx, [Mis(mi.reason, ex(mi.value)) for mi in pool]))
    under = random.Random(f"place-{seed}").choices(range(4), weights=TWO_POINT_WEIGHTS)[0]

    def show(v):
        return _n(Q(v.coef) if hasattr(v, "coef") else v, places)
    picked = _spread(key, pool, rng, show, under)
    choices, latex, reasons, letter = _options(key, picked, rng, fmt_value=show)
    return Item("lin.context_two_points_alt1", "a linear model from two readings", "hard", seed, stem, "mcq", keyx,
                letter, rationale, choices, reasons, latex, params=P)


# =========================================================== lin.model_equation_alt1

def model_equation_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """lin.model_equation's "model" frames in a scenario: a starting amount and a constant rate (added or taken
    away), written as an equation (easy, multiple choice). The parent's three pools, merged and read in this
    situation's direction: the two numbers swapped (and subtracted), the rate's sign flipped, the starting amount
    reused as the rate, the rate reused as the constant, the rate or the starting amount left out."""
    from .define import _text_item, sig
    case = _case(rng, _ok, case_id)
    s = case.sign
    b, m = draw(rng, case, "fixed"), draw(rng, case, "rate")
    if m == b or m == 1 or b == 1:
        raise ItemError("the rate and the starting amount must be distinct, and each must print")
    X, Y = _letters(case)
    money = _money(case)

    def a(v):
        return _n(v, 2 if money and Q(v).denominator != 1 else None)
    M, B = a(m), a(b)
    if s > 0:
        key, ks = f"{Y} = {M}{X} + {B}", sig(m, b)
        pool = [Mis("swapped the rate and the starting amount", (f"{Y} = {B}{X} + {M}", sig(b, m))),
                Mis("subtracted the rate where the situation adds it", (f"{Y} = {B} {MINUS} {M}{X}", sig(-m, b))),
                Mis("swapped the two numbers and subtracted", (f"{Y} = {B}{X} {MINUS} {M}", sig(b, -m))),
                Mis("used the starting amount as the rate and left out the constant term",
                    (f"{Y} = {B}{X}", sig(b, 0))),
                Mis("used the rate as both the rate and the constant term", (f"{Y} = {M}{X} + {M}", sig(m, m))),
                Mis("left the rate off the variable term", (f"{Y} = {X} + {B}", sig(1, b))),
                Mis("left out the starting amount", (f"{Y} = {M}{X}", sig(m, 0)))]
    else:
        key, ks = f"{Y} = {B} {MINUS} {M}{X}", sig(-m, b)
        pool = [Mis("swapped the rate and the starting amount", (f"{Y} = {M} {MINUS} {B}{X}", sig(-b, m))),
                Mis("added the rate where the situation subtracts it", (f"{Y} = {M}{X} + {B}", sig(m, b))),
                Mis("swapped the two numbers and added", (f"{Y} = {B}{X} + {M}", sig(b, m))),
                Mis("used the starting amount as both the rate and the constant term",
                    (f"{Y} = {B} {MINUS} {B}{X}", sig(-b, b))),
                Mis("used the rate as both the rate and the constant term",
                    (f"{Y} = {M} {MINUS} {M}{X}", sig(-m, m))),
                Mis("left the rate off the variable term", (f"{Y} = {B} {MINUS} {X}", sig(-1, b))),
                Mis("left out the starting amount", (f"{Y} = {MINUS}{M}{X}", sig(-m, 0)))]
    pool = rng.sample(pool, len(pool))
    stem = (f"{fill(case, 'setup', {'fixed': b, 'rate': m})} Which equation best represents this situation, where "
            f"{X} is {_mid(case.text['x_def'])} and {Y} is {case.text['y_def']}?")
    rationale = (f"The constant rate is the coefficient of {X} ({'added' if s > 0 else 'taken away'} for each "
                 f"{case.roles['rate'].per}) and the starting amount is the constant term, so {key}.")
    P = {"kind": "lf_model_eq_alt1", "m": _r(s * m), "b": _r(b), "case": case.id}
    return _text_item("lin.model_equation_alt1", "modelling with a linear equation", "easy", seed, stem, key, ks,
                      pool, rng, P, rationale)

