"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md, group T4): each keeps its parent's
mathematics, difficulty and formats, and its named wrong answers (the corrected task-5 pool where the parent is
REPLACED), and draws its situation from the scenario library (satbank/scenarios), structure initial_rate, wave s1,
one case per seed.

  lin1.context_solve_alt2   a start plus (or minus) a rate, and a total: solve for the input (medium, multiple
                            choice and grid-in). Parent lin1.context_solve, which serves lin1.context_solve_alt1
                            (task 5); the wrong answers are that corrected sibling's routes (the grid-in pool of
                            `_context_gridin` and the membership and candle routes of `_context_more`), named in
                            the case's own words, and its `spread` picks the printed trio.
  lin1.model_context_alt1   which equation models the setup and a stated total (medium, multiple choice, equation
                            options). Parent lin1.model_context ("phrase" shape: the multiplier and the added
                            amount swapped, multiplied together, or the added amount moved to the other side).

The pattern is le2.coefficient_gridin_alt2 (linear_equations_in_two_variables/families/scenario.py): the case comes
from `pick(rng, "initial_rate", upto=WAVE)`, every number from the case's own ranges (`draw`), the stem is the
case's setup plus this module's own question sentence, and params carry `case` (the id) and every number the
audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....scenarios import draw, fill, pick, units
from .kit import sent
from .traps import finish

__all__ = ["context_solve_alt2", "model_context_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped (a later wave is a new template)
MINUS = "\N{MINUS SIGN}"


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


def _case(rng, case_id):
    return pick(rng, "initial_rate", upto=WAVE, where=lambda c: _ok(c) and (case_id is None or c.id == case_id))


def _n(v, places=None) -> str:
    """A bare number as the page prints it: 1,250, 3.5, 412.50."""
    return units.number(v, places)


def _mid(phrase: str) -> str:
    """A definition used mid-sentence closes its own aside: 'the child's height, in inches,' before 'is'."""
    i = phrase.rfind(", ")
    # an aside is open only when it is the last of an odd number of commas: 'the amount, in dollars, in the trip
    # fund' has closed its aside already
    open_ = phrase.count(",") % 2 == 1
    return phrase + "," if open_ and i >= 0 and re.match(r", (in|as|including) ", phrase[i:]) else phrase


def _terminates(v, most: int = 2) -> bool:
    """A decimal of at most `most` places."""
    return (Q(v) * 10 ** most).denominator == 1


def _total(case, rng):
    """(start, rate, input, total) for one draw: the total the setup gives at a drawn input, inside the case's
    limits, a whole count where y is counted, and whole cents where it is money."""
    s = case.sign
    b, m, x = draw(rng, case, "fixed"), draw(rng, case, "rate"), draw(rng, case, "x")
    if m == b:
        raise ItemError("the start and the rate must be told apart")
    T = b + s * m * x
    lo, hi = case.limits.get("y", (0, 10 ** 12))
    if not (T > 0 and Q(str(lo)) <= T <= Q(str(hi))):
        raise ItemError("the total is outside what this situation allows")
    if case.roles["y"].unit == "count" and T.denominator != 1:
        raise ItemError("a count must come out whole")
    if case.roles["y"].unit == "dollar" and (T * 100).denominator != 1:
        raise ItemError("no half-cent")
    return b, m, x, T


# a one-time charge a student might read as covering the first unit ("the visit fee", "a delivery charge")
_FEE = re.compile(r"\b(fee|charge|deposit)\b")


def _amt(case, v) -> str:
    """One amount as the page prints it: money that is not whole to the cent (21.50), anything else bare."""
    return _n(v, 2 if case.roles["y"].unit == "dollar" and Q(v).denominator != 1 else None)


# A decreasing case whose setup says "about" gives a rate a student cannot solve exactly ("dropped about 2.5 degrees
# each minute"), and one whose setup names a period must run out inside it: dough mixed "each morning" lasts a
# working day, not 28 hours (blind solve W2small, Q324 and Q339). Hours each period allows:
_ABOUT = re.compile(r"\babout\b")
_PERIOD = ((re.compile(r"\beach morning\b"), 12), (re.compile(r"\bmorning use\b"), 6),
           (re.compile(r"\bduring lunch\b"), 3))
_PER_HOUR = {"hour": 1, "minute": 60, "second": 3600}


def _period(case):
    """The longest run, in the rate's own unit of x, the setup's named period allows (None: no named period)."""
    per = case.roles["rate"].per
    for pat, hours in _PERIOD:
        if pat.search(case.text["setup"]) and per in _PER_HOUR:
            return Q(hours * _PER_HOUR[per])
    return None


def _steady(case) -> bool:
    """An exact rate, and a run-out inside the named period at the case's smallest start over its largest rate."""
    if _ABOUT.search(case.text["setup"]):
        return False
    cap = _period(case)
    return cap is None or Q(str(case.roles["fixed"].lo)) / Q(str(case.roles["rate"].hi)) <= cap


def _runs_out_in_time(case, b, m) -> bool:
    cap = _period(case)
    return cap is None or b / m <= cap


# ======================================================== lin1.context_solve_alt2

# Key letters over seeds 0 to 999. Options print in ascending order, so the letter is the key's place among them.
# Most named routes land above the key (an undivided total, the fee added back), so a pool that lets `spread` pick
# its own place puts the key on A most of the time. Instead the place is drawn first, with these weights, and a
# draw whose pool cannot put the key there is refused (the numbers are drawn again), so the letter follows the
# seed and not the pool. The place, like the format, is fixed by the seed, or the registry's redraws would keep
# the places that are easy to fill.
CONTEXT_WEIGHTS = (1, 1, 1, 1)
SPR_SHARE = 0.35        # the parent's share of grid-ins


def _fmt(seed: int, share: float) -> str:
    """Grid-in or multiple choice, fixed by the seed so that a refused draw does not move the mix."""
    return "spr" if random.Random(f"fmt-{seed}").random() < share else "mcq"


def context_solve_alt2(rng: random.Random, seed: int, *, case_id=None, fmt=None) -> Item:
    """The setup and a total; the input that gives that total is asked for."""
    case = _case(rng, case_id)
    s = case.sign
    if s < 0 and not _steady(case):
        raise ItemError("an approximate rate, or a supply that outlasts the period the setup names")
    b, m, x, T = _total(case, rng)
    if s < 0 and not _runs_out_in_time(case, b, m):
        raise ItemError("the supply would outlast the period the setup names")
    fmt = fmt or _fmt(seed, SPR_SHARE)
    place = random.Random(f"place-{seed}").choices(range(4), weights=CONTEXT_WEIGHTS)[0]
    per = case.roles["rate"].per
    F, R, Yl = _names(case)             # a start and a total named alike are told apart ("at the start", "at the end")
    if s > 0:                                       # b + m*u = T
        pool = [
            Mis(f"added the {F} instead of subtracting it", (T + b) / m),
            Mis(f"reported the {F} given in the problem", b),
            Mis(f"reported the {Yl} given in the problem", T),
            Mis(f"took off the {F} but did not divide by the {R}", T - b),
            Mis(f"divided the {Yl} by the {R} without taking off the {F}", T / m),
            Mis(f"added the {F} to the {R} and divided the {Yl} by that", T / (m + b)),
            Mis(f"reported the {R} given in the problem", m),
            Mis(f"swapped the {F} and the {R}", (T - m) / b),
            Mis(f"divided by the {F} instead of by the {R}", (T - b) / b),
            Mis(f"divided the {Yl} by the {R} before taking off the {F}", T / m - b),
            Mis(f"treated the {F} as paying for the first {per} too", x + 1 if _FEE.search(F) else None),
        ]
    else:                                           # b - m*u = T
        pool = [
            Mis(f"added the {Yl} to the {F} instead of subtracting it", (b + T) / m),
            Mis(f"reported the {F} given in the problem", b),
            Mis(f"reported the {Yl} given in the problem", T),
            Mis(f"found the amount used up but did not divide by the {R}", b - T),
            Mis(f"divided the {Yl} by the {R} instead of the amount used up", T / m),
            Mis(f"divided the {F} by the {R}, finding when all of it would be gone", b / m),
            Mis(f"reported the {R} given in the problem", m),
            Mis(f"divided the amount used up by the {F} instead of by the {R}", (b - T) / b),
        ]
    whole = case.roles["x"].whole
    lo, hi = x / 25, x * 25
    if s < 0:       # no route past the point where the supply is used up (as context_decrease_alt1)
        hi = min(hi, (b - max(Q(0), Q(str(case.limits.get("y", (0, 0))[0])))) / m)
    pool = [mi for mi in pool if mi.value is not None and mi.value > 0 and mi.value != x and lo <= mi.value <= hi
            and (mi.value.denominator == 1 if whole else _terminates(mi.value))]
    Ts = _amt(case, T)
    stem = sent(f"{fill(case, 'setup', {'fixed': b, 'rate': m})} If {_mid(case.text['y_def'])} is {Ts}, what is "
                f"{case.text['x_def']}?")
    sign = "+" if s > 0 else MINUS
    rationale = (f"The setup gives {_amt(case, b)} {sign} {_amt(case, m)}u = {Ts}, where u is "
                 f"{case.text['x_def']}, so u = {_n(x)}.")
    P = {"kind": "lin1_context_alt2", "scene": "scenario", "m": float(s * m), "k": float(b), "total": float(T),
         "money": False, "case": case.id}
    if fmt == "spr" and len(E(x).gridin()) > 5:
        raise ItemError("the answer does not fit a grid-in")
    show = lambda v: _n(Q(v.coef))                                          # noqa: E731
    only = tuple(1 if i == place else 0 for i in range(4))
    try:
        return finish("lin1.context_solve_alt2", "linear equation in context", "medium", seed, stem, fmt, x,
                      [Mis(mi.reason, E(mi.value)) for mi in pool], rationale, P, rng, weights=only,
                      fmt_value=show, given=(b, m, T))
    except ValueError:                  # no trio puts the key at the drawn place
        raise ItemError("this draw's named routes cannot put the key at the drawn place") from None


# ======================================================== lin1.model_context_alt1

def model_context_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """The setup and a stated total; which equation finds the input."""
    case = _case(rng, case_id)
    s = case.sign
    b, m, x, T = _total(case, rng)
    X = case.roles["x"].letter
    if not (len(X) == 1 and X.isalpha()) or X in "aiIeE":
        X = "x"
    B, M, Ts = _amt(case, b), _amt(case, m), _amt(case, T)
    F, R, Yl = case.roles["fixed"].label, case.roles["rate"].label, case.roles["y"].label

    def mx(c):
        return X if c == "1" else f"{c}{X}"          # a coefficient of 1 prints bare
    if s > 0:
        key = (f"{mx(M)} + {B} = {Ts}", (T - b) / m)
        pool = [
            Mis(f"multiplied the {F} by the {R} instead of adding the {F}", (f"({B})({mx(M)}) = {Ts}", T / (b * m))),
            Mis(f"added the {F} to the {Yl} instead of to the {R} times {X}", (f"{mx(M)} = {Ts} + {B}", (T + b) / m)),
            Mis(f"swapped the {F} and the {R}", (f"{mx(B)} + {M} = {Ts}", (T - m) / b)),
            Mis(f"subtracted the {R} times {X} from the {F} instead of adding it",
                (f"{B} {MINUS} {mx(M)} = {Ts}", (b - T) / m)),
            Mis(f"added the {R} to the {F} and multiplied the sum by {X}", (f"({B} + {M}){X} = {Ts}", T / (b + m))),
        ]
    else:
        key = (f"{B} {MINUS} {mx(M)} = {Ts}", (b - T) / m)
        pool = [
            Mis(f"added the {R} times {X} to the {F} instead of subtracting it",
                (f"{mx(M)} + {B} = {Ts}", (T - b) / m)),
            Mis(f"subtracted the {F} from the {R} times {X} instead of the other way around",
                (f"{mx(M)} {MINUS} {B} = {Ts}", (T + b) / m)),
            Mis(f"swapped the {F} and the {R}", (f"{M} {MINUS} {mx(B)} = {Ts}", (m - T) / b)),
            Mis(f"multiplied the {F} by the {R} instead of subtracting the {R} times {X}",
                (f"({B})({mx(M)}) = {Ts}", T / (b * m))),
            Mis(f"subtracted the {R} from the {F} and multiplied the difference by {X}",
                (f"({B} {MINUS} {M}){X} = {Ts}", T / (b - m) if b != m else None)),
        ]
    # two equations with the same solution are the same equation, however differently they print
    pool = [mi for mi in pool if mi.value[1] is not None and mi.value[1] != key[1]]
    picked = rng.sample(pool, len(pool))[:3]
    if len(picked) < 3:
        raise ItemError("too few equations with their own solution")
    choices, reasons, letter = assemble_text(key[0], [Mis(mi.reason, mi.value[0]) for mi in picked], rng)
    stem = sent(f"{fill(case, 'setup', {'fixed': b, 'rate': m})} Which equation can be used to find {X}, "
                f"{case.text['x_def']}, if {_mid(case.text['y_def'])} is {Ts}?")
    per = case.roles["rate"].per
    rationale = (f"The {Yl} starts at {B} and {'gains' if s > 0 else 'loses'} {M} for each {per}, so after {X} of "
                 f"them it is {key[0].split(' = ')[0]}, which the question sets equal to {Ts}: {key[0]}.")
    P = {"kind": "lin1_model_context_alt1", "sign": s, "m": float(m), "b": float(b), "total": float(T),
         "var": X, "money": case.roles["y"].unit == "dollar", "case": case.id}
    return Item("lin1.model_context_alt1", "modelling", "medium", seed, stem, "mcq", E(1), letter, rationale,
                choices, reasons, choices, params=P)


# ============================================ task 3, group T4, second batch (three more parents)
#
#   lin1.interpret_coefficient_alt3  M X + B = T in the situation's words: the best interpretation of M (medium,
#                                    multiple choice, sentence options). Parent lin1.interpret_coefficient, the
#                                    growth frame: the rate, the units to double, the value at 1, and the units to
#                                    grow by the total. Growing cases only, and only cases whose definitions read
#                                    without the setup (the stem prints no setup, so the rate stays unread).
#   lin1.model_fixed_rate_alt1       a start plus a rate and a stated total: which equation (easy, multiple choice,
#                                    equation options). Parent lin1.model_fixed_rate and its free-draw pool (the
#                                    start subtracted, the two amounts swapped, swapped and subtracted). Growing
#                                    cases only: the parent adds.
#   lin1.context_decrease_alt1       a supply used up at a constant rate: the input at which it reaches a stated
#                                    amount (medium, multiple choice and grid-in, the parent's 30% grid-in share
#                                    fixed by the seed). Parent lin1.context_decrease, its "per" frame (the cases
#                                    give an amount per unit, never one unit every so many periods). Its four named
#                                    routes all land above the key or just below it, so four more named routes
#                                    on both sides let the drawn place be met.

__all__ += ["interpret_coefficient_alt3", "model_fixed_rate_alt1", "context_decrease_alt1"]

# A definition that points back into the setup ("since then", "on the second day") cannot stand under an opening
# that leaves the setup out (as linear_functions/families/scenario.py `_standalone`).
# the same list as linear_functions/families/scenario.py (reviewer, 2026-12-07): events and things only the setup names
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


def _case_where(rng, ok, case_id):
    return pick(rng, "initial_rate", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


_MANY = {"person": "people", "sheep": "sheep", "copy": "copies", "lunch": "lunches"}


def _many(per: str) -> str:
    """The plural of the unit x counts: 'hours', 'square feet', 'people', 'sheep'."""
    try:
        return units.unit(per).many
    except KeyError:
        return _MANY.get(per, per + ("es" if per.endswith(("ch", "sh", "s", "x")) else "s"))


def _var(case) -> str:
    X = case.roles["x"].letter
    return X if len(X) == 1 and X.isalpha() and X not in "aiIeE" else "x"


def _names(case):
    """The start's, the rate's and the total's names for the trap reasons; a start and a total the case names alike
    ('snow depth' and 'snow depth') are told apart."""
    F, R, Yl = case.roles["fixed"].label, case.roles["rate"].label, case.roles["y"].label
    if F == Yl:
        F, Yl = f"{F} at the start", f"{Yl} at the end"
    if R in (F, Yl):
        R = "rate"
    return F, R, Yl


# ================================================ lin1.interpret_coefficient_alt3

def interpret_coefficient_alt3(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """M X + B = T, the equation that finds the input at a stated total; what the number M means."""
    case = _case_where(rng, lambda c: _standalone(c) and c.sign > 0, case_id)
    b, m, x, T = _total(case, rng)
    # each wrong reading is a number too: the units to double the start, the value at 1, the units to grow by the
    # total. One that comes out at M itself is a true interpretation of the asked number (the parent's guard).
    for also in (b / m, b + m, T / m):
        if also == m:
            raise ItemError("a wrong interpretation would be true of this number")
    if m == 1:
        raise ItemError("a coefficient of 1 is not printed")
    X = _var(case)
    M, B, Ts = _amt(case, m), _amt(case, b), _amt(case, T)
    xd, yd = case.text["x_def"], case.text["y_def"]
    xm, ym = _mid(xd), _mid(yd)
    per = case.roles["rate"].per
    many = _many(per)
    says = {
        "rate": f"The increase in {ym} for each additional {per}",
        "double": f"The number of {many} it takes for {ym} to double",
        "at_one": f"{_cap(ym)} when {xm} is 1",
        "reach": f"The number of {many} it would take for {ym} to increase by {Ts}",
    }
    why = {
        "double": f"read the coefficient as a count of {many} rather than a rate",
        "at_one": f"read the coefficient as the value when {X} is 1 rather than a rate of change",
        "reach": f"attached the rate to the total {Ts} instead of to each {per}",
    }
    wrong = [Mis(why[k], says[k]) for k in rng.sample(list(why), 3)]
    eq = f"{M}{X} + {B} = {Ts}"
    stem = (f"{_cap(case.actor)} {case.scene}. The equation {eq} can be used to find {X}, {xd}, when {ym} is {Ts}. "
            f"Which of the following is the best interpretation of the number {M} in this context?")
    choices, reasons, letter = assemble_text(says["rate"], wrong, rng)
    by_text = {v: k for k, v in says.items()}
    rationale = (f"{M} multiplies {X}, so each additional {per} adds {M} to {yd}; {B} is its value when {X} is 0. "
                 f"The number {M} is the increase for each additional {per}.")
    P = {"kind": "lin1_interpret_alt3", "coef": float(m), "b": float(b), "total": float(T), "var": X,
         "case": case.id, "roles": [by_text[c] for c in choices], "texts": list(choices)}
    return Item("lin1.interpret_coefficient_alt3", "modelling", "medium", seed, sent(stem), "mcq", E(1), letter,
                rationale, choices, reasons, choices, params=P)


# ===================================================== lin1.model_fixed_rate_alt1

def model_fixed_rate_alt1(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """start + rate*X = total. Which equation, not which number."""
    case = _case_where(rng, lambda c: _ok(c) and c.sign > 0, case_id)
    b, m, x, T = _total(case, rng)
    X = _var(case)
    B, M, Ts = _amt(case, b), _amt(case, m), _amt(case, T)
    MX, BX = (X if v == "1" else f"{v}{X}" for v in (M, B))    # a coefficient of 1 prints bare
    F, R, _ = _names(case)
    root = (T - b) / m
    key = f"{MX} + {B} = {Ts}"
    pool = [
        Mis(f"subtracted the {F} instead of adding", (f"{MX} {MINUS} {B} = {Ts}", (T + b) / m)),
        Mis(f"swapped the {F} and the {R}", (f"{BX} + {M} = {Ts}", (T - m) / b)),
        Mis(f"swapped the {F} and the {R}, and subtracted the {R}", (f"{BX} {MINUS} {M} = {Ts}", (T + m) / b)),
    ]
    if any(mi.value[1] == root for mi in pool):
        raise ItemError("a wrong equation would have the same solution as the key")
    setup = fill(case, "setup", {"fixed": b, "rate": m})
    if rng.random() < 0.5:
        stem = (f"{setup} {_cap(_mid(case.text['y_def']))} is {Ts}. Which equation represents this situation, "
                f"where {X} is {case.text['x_def']}?")
    else:
        stem = (f"{setup} If {_mid(case.text['y_def'])} is {Ts}, which of the following equations can be used "
                f"to find {X}, {case.text['x_def']}?")
    choices, reasons, letter = assemble_text(key, [Mis(mi.reason, mi.value[0]) for mi in pool], rng)
    per = case.roles["rate"].per
    rationale = (f"Each {per} adds {M}, giving {MX}, and the {F}, {B}, is counted once, so {key}.")
    P = {"kind": "lin1_model_fixed_rate_alt1", "sign": 1, "m": float(m), "b": float(b), "total": float(T),
         "var": X, "money": case.roles["y"].unit == "dollar", "case": case.id}
    return Item("lin1.model_fixed_rate_alt1", "modelling", "easy", seed, sent(stem), "mcq", E(1), letter,
                rationale, choices, reasons, choices, params=P)


# ===================================================== lin1.context_decrease_alt1

# Key letters over seeds 0 to 999: options print in ascending order, so the place is drawn first (fixed by the
# seed, as the format is) and a draw whose named routes cannot put the key there is refused, as in
# context_solve_alt2.
DECREASE_WEIGHTS = (1, 1, 1, 1)
DECREASE_SPR = 0.3      # the parent's share of grid-ins


def context_decrease_alt1(rng: random.Random, seed: int, *, case_id=None, fmt=None) -> Item:
    """start - rate*u = left; the input u."""
    case = _case_where(rng, lambda c: _ok(c) and c.sign < 0 and _steady(c), case_id)
    b, m, x, L = _total(case, rng)
    if not _runs_out_in_time(case, b, m):
        raise ItemError("the supply would outlast the period the setup names")
    if x.denominator != 1 or x <= 1:
        raise ItemError("the input must come out as a whole number above 1")
    fmt = fmt or _fmt(seed, DECREASE_SPR)
    place = random.Random(f"decrease-place-{seed}").choices(range(4), weights=DECREASE_WEIGHTS)[0]
    F, R, Yl = _names(case)
    used = b - L
    pool = [
        # the parent's four
        Mis(f"divided the {Yl} by the {R} instead of the decrease", L / m),
        Mis(f"divided the {F} by the {R} instead of the decrease", b / m),
        Mis(f"added the {Yl} to the {F} instead of subtracting", (b + L) / m),
        Mis(f"found the decrease but did not divide by the {R}", used),
        # more routes, on both sides of the key
        Mis(f"reported the {R} given in the problem", m),
        Mis(f"divided the decrease by the {Yl} instead of by the {R}", used / L),
        Mis(f"multiplied the decrease by the {R} instead of dividing", used * m),
    ]
    whole = case.roles["x"].whole
    lo, hi = x / 12, x * 12           # within a factor of 12 of the key, as the parent's routes are
    # no route past the point where the supply is used up (the case's lowest total, else 0): 62 candles from
    # wax for 34, or a spool printing for 73 hours when it empties at 50, is an impossible value
    floor = max(Q(0), Q(str(case.limits.get("y", (0, 0))[0])))
    hi = min(hi, (b - floor) / m)
    pool = [mi for mi in pool if mi.value > 0 and mi.value != x and lo <= mi.value <= hi
            and (mi.value.denominator == 1 if whole else _terminates(mi.value))]
    Ls = _amt(case, L)
    stem = sent(f"{fill(case, 'setup', {'fixed': b, 'rate': m})} What is {case.text['x_def']} when "
                f"{_mid(case.text['y_def'])} is {Ls}?")
    rationale = (f"The setup gives {_amt(case, b)} {MINUS} {_amt(case, m)}u = {Ls}, where u is "
                 f"{case.text['x_def']}, so {_amt(case, m)}u = {_amt(case, used)} and u = {_n(x)}.")
    P = {"kind": "lin1_context_decrease_alt1", "every": False, "start": float(b), "rate": float(m),
         "left": float(L), "case": case.id}
    if fmt == "spr" and len(E(x).gridin()) > 5:
        raise ItemError("the answer does not fit a grid-in")
    show = lambda v: _n(Q(v.coef))                                          # noqa: E731
    only = tuple(1 if i == place else 0 for i in range(4))
    try:
        return finish("lin1.context_decrease_alt1", "linear equation in context", "medium", seed, stem, fmt, x,
                      [Mis(mi.reason, E(mi.value)) for mi in pool], rationale, P, rng, weights=only,
                      fmt_value=show, given=(b, m, L))
    except ValueError:                  # no trio puts the key at the drawn place
        raise ItemError("this draw's named routes cannot put the key at the drawn place") from None
