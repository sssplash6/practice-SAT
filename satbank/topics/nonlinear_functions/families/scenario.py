"""Scenario-driven siblings (task 3 of spec/meeting-2026-12-07/TASKS.md): each keeps its parent's mathematics,
difficulty per frame and named wrong answers, and draws its situation from the shared scenario library
(satbank/scenarios), one case per seed. The pattern is le2.coefficient_gridin_alt2
(linear_equations_in_two_variables/families/scenario.py).

  nlfunc.exp_rate_alt1          exponential   the growth or decay factor behind a percent (medium), the yearly
                                              percent behind a months model (hard), the range r must lie in (hard)
  nlfunc.exp_model_alt2         exponential   words to y = a(b)^t (medium)
  nlfunc.exp_reach_alt2         exponential   the equation to solve for the time to reach a target (hard)
  nlfunc.exp_period_alt1        exponential   the period folded into the exponent: from words (medium), or a
                                              model rescaled to a smaller unit of time (hard)
  nlfunc.interpret_value_alt2   exponential   what "f(t) is approximately equal to v" says (easy)
  nlfunc.quad_feature_alt1      motion        the constant term (medium), the initial height (medium), the
                                              y-intercept (easy), the vertex (hard), the positive x-intercept (hard)
  nlfunc.graph_context_alt6     motion        a launched object's drawn height: its starting value or the time
                                              it peaks (easy). Its parent is served as graph_context_alt3
                                              (satbank.serving.REPLACED), so its wrong answers are built the way
                                              that corrected sibling builds them (t5_alts._spread, _apart).

Rules kept from the pattern: the case comes from `pick(rng, structure, upto=WAVE)` with any narrowing a fixed
property of the case; every number is drawn from the case's own ranges; the stem is the case's text slots plus
this file's own question sentence; params carry `case` and every number the audit needs; the audit never reads
the case. Where a case's setup prints the very number a question asks about (a motion case's launch height),
that question opens with the case's actor and scene instead of its setup.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ....scenarios import draw, fill, pool
from ....scenarios import pick as case_pick
from ....scenarios import units
from ..common import MINUS, dec, num, pair, pick, q, sig, text_item, unambiguous
from ..common import value_item as _value_item
from ..figures import context_curve
from .t5_alts import _apart, _gives_away, _spread

__all__ = ["exp_rate_alt1", "exp_model_alt2", "exp_reach_alt2", "exp_period_alt1",
           "interpret_value_alt2", "quad_feature_alt1", "graph_context_alt6"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ helpers

def value_item(*args, **kw):
    """common.value_item, refusing a draw where `assemble` patched in an unnamed filler: every wrong option
    here is a named mistake (trap review, meeting 2026-12-07)."""
    item = _value_item(*args, **kw)
    if any(r == "near-miss arithmetic slip" for r in (item.reasons or [])):
        raise ItemError("a wrong option would be an unnamed filler")
    return item


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _case(rng: random.Random, structure: str, case_id=None, where=None):
    """One case; a filter that leaves nothing (a case_id this frame cannot use) is a redraw, not a crash."""
    def ok(c):
        return (case_id is None or c.id == case_id) and (where is None or where(c))
    try:
        return case_pick(rng, structure, upto=WAVE, where=ok)
    except LookupError as exc:
        raise ItemError(str(exc))


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _amt(v) -> str:
    """A number inside an equation: 40, 35,000, 9.5 (never 19/2, never a dollar sign)."""
    try:
        return units.number(Q(v))
    except ValueError as exc:
        raise ItemError(str(exc))


def _fac(v, least: int = 2) -> str:
    """A factor or a rate with at least two decimal places: 1.05, 0.90, 1.025, 2.50."""
    v = q(v)
    exact = dec(v)
    places = len(exact.split(".")[1]) if "." in exact else 0
    return dec(v, max(least, places))


def _val(v) -> str:
    """An option value: 20, 1.5, 0.06."""
    v = q(v)
    return num(v) if v.denominator == 1 else dec(v)


def _term(v) -> bool:
    d = q(v).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def _spread_fit(key, pool: list, rng: random.Random, weights=(1, 1, 1, 1)) -> list:
    """t5_alts._spread, with the number of wrong answers below the key drawn only among the counts this
    pool can fill (so a short side shifts the letter instead of rejecting the draw and moving the mode mix)."""
    key = q(key)
    seen, below, above = {key}, [], []
    for m in pool:
        if m is None or m.value is None:
            continue
        v = q(m.value)
        if v in seen or v < 0:
            continue
        seen.add(v)
        (below if v < key else above).append(m)
    feas = [n for n in range(4) if n <= len(below) and 3 - n <= len(above) and weights[n] > 0]
    if not feas:
        raise ItemError("the pool cannot fill three wrong answers")
    nb = rng.choices(feas, weights=[weights[n] for n in feas])[0]
    picked = rng.sample(below, nb) + rng.sample(above, 3 - nb)
    if _gives_away(key, [key] + [m.value for m in picked]):
        raise ItemError("the four options would give the key away")
    return picked


def _and(phrase: str) -> str:
    """A definition followed by 'and': 'the child's age, in years, and', 'the number of years after 2020 and'."""
    return f"{phrase}, and" if "," in phrase else f"{phrase} and"


def _period(case) -> tuple:
    p = case.extra.get("period", "")
    u = units.unit(p)
    return p, u.one, u.many


def _when(case, t) -> str:
    """'3 years after 2020' from t_def 'the number of years after 2020' (cases whose t_def has that shape)."""
    p, _, many = _period(case)
    head = f"the number of {many} "
    rest = case.text["t_def"][len(head):]
    return f"{units.qty(t, p)} {rest}"


def _when_ok(case) -> bool:
    _, _, many = _period(case)
    return case.text["t_def"].startswith(f"the number of {many} after ")


# a smaller unit of time the SAT converts into, and how many fit in one period
SMALLER = {"year": ("month", 12, "m"), "week": ("day", 7, "d"), "day": ("hour", 24, "h"),
           "hour": ("minute", 60, "m")}


# the adjective a total per period goes by: "the movie's weekly ticket sales", "the boutique's yearly sales"
PER_PERIOD = {"year": ("yearly", "annual"), "week": ("weekly",), "day": ("daily",), "hour": ("hourly",),
              "month": ("monthly",)}


# Cases whose amount changes in one step per period (a race or a cleanup day held once a year, hives split
# each spring, a price or a rent raised once a year, a yearly count of a breeding colony or a salmon run, a
# weekly markdown or a weekly step in a walking plan), or whose t_def counts from a later moment than the
# start (tutorial views: counted at the end of day 1, x from posting). A months, days or hours model of them
# describes changes that never happen, so the frames that count a smaller unit refuse them. Blind solve,
# meeting 2026-12-07. Better as a case field (say extra["steps"] = "once per period"); until the case
# writers add one, this list is the filter.
STEPWISE = {
    "ex.lakeside_marathon.runners", "ex.river_cleanup.volunteers", "ex.apiary.hives",
    "ex.accounting_firm.salary", "ex.apartment.rent", "ex.bagel_shop.price", "ex.lumberyard.plywood",
    "ex.minor_league.box_seat", "ex.community_theater.season_tickets", "ex.island_beach.seal_pups",
    "ex.meadow.monarchs", "ex.wetland.herons", "ex.river.salmon", "ex.outlet.sofa_markdown",
    "ex.rehab.walking", "ex.board_game_podcast.downloads", "ex.tutorial.video_views",
    # review of wave 2: the call center "adds staff in stages", a weekly step like the walking plan's
    "ex.call_center.hold_time",
}


def _smaller_ok(case) -> bool:
    """A period with a smaller unit, a t_def that names the period's unit, and an amount (not a total per
    period: 'the number of rides in a year', 'the movie's weekly ticket sales' or 'the downloads of that
    week's episode' is not a quantity a days or months model can track), that changes smoothly (STEPWISE)."""
    p, one, many = _period(case)
    y = case.text["y_def"]
    return (case.id not in STEPWISE and p in SMALLER and case.text["t_def"].startswith(f"the number of {many} ")
            and f" in {units.an(one)} {one}" not in y
            and f" per {one}" not in y
            and f"{one}'s " not in y
            and not any(f"{w} " in y for w in PER_PERIOD.get(p, ())))


def _smaller_def(case) -> str:
    p, _, many = _period(case)
    small = units.unit(SMALLER[p][0]).many
    return case.text["t_def"].replace(f"the number of {many} ", f"the number of {small} ", 1)


def _letter(case) -> str:
    v = case.roles["t"].letter or "t"
    if v in ("a", "r", "y", "f"):
        raise ItemError("the case's time letter is one this item already uses")
    return v


# ============================================== exp_rate: the rate in a form

def _rate_pool(r: Q, sign: int) -> list:
    """The parent's misreadings of a percent as a factor, on both sides of the key (sign: +1 growth, -1 decay)."""
    what = "growth" if sign > 0 else "decay"
    pool = [
        Mis(f"gave the percent itself as a decimal rather than the {what} factor", r),
        Mis("moved the decimal point one place too many when writing the percent as a decimal", r / 10),
        Mis("moved the decimal point only one place in the percent", 10 * r),
        Mis("used the percent as a whole number instead of as a decimal", 100 * r),
    ]
    if sign > 0:
        pool += [
            Mis("subtracted the percent from 1 instead of adding it", 1 - r),
            Mis("moved the decimal point only one place before adding 1", 1 + 10 * r),
            Mis("added 1 to the percent written as a whole number", 1 + 100 * r),
        ]
    else:
        pool += [
            Mis("added the percent to 1 instead of subtracting it", 1 + r),
            Mis("moved the decimal point only one place before subtracting from 1", 1 - 10 * r),
            Mis("moved the decimal point only one place and added the percent to 1", 1 + 10 * r),
        ]
    return pool


def exp_rate_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.exp_rate in scenario-library situations: the rate a model changes at, read out of its form."""
    mode = mode or rng.choice(["base_from_percent", "percent_from_period", "sign"])

    if mode == "base_from_percent":
        case = _case(rng, "exponential", case_id)
        v = _letter(case)
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        r, sign = Q(pct) / 100, case.sign
        key = 1 + sign * r
        if key <= 0:
            raise ItemError("a factor must be positive")
        stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} The function f defined by "
                f"f({v}) = {_amt(start)}a^{v} models {case.text['y_def']}, where {v} is "
                f"{_and(case.text['t_def'])} a is a constant. What is the value of a?")
        how = "rise" if sign > 0 else "fall"
        why = (f"A {how} of {units.qty(pct, 'percent')} each {_period(case)[1]} multiplies the amount by "
               f"1 {'+' if sign > 0 else MINUS} {dec(r)}, so a = {dec(key)}.")
        P = {"kind": "nlf_exp_rate_alt1", "mode": mode, "r": _r(r), "sign": sign, "case": case.id}
        return value_item("nlfunc.exp_rate_alt1", "the growth factor behind a percent", "medium", seed,
                          stem, key, _spread_fit(key, _rate_pool(r, sign), rng, (1, 1, 0.8, 1.3)), rng, P, why,
                          fmt_value=lambda x: dec(x), signed=False)

    if mode == "percent_from_period":
        # the parent's frame: a yearly loss, with the model counting months
        case = _case(rng, "exponential", case_id,
                     lambda c: c.sign < 0 and c.extra.get("period") == "year" and _smaller_ok(c))
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        if Q(pct).denominator != 1:
            raise ItemError("the printed percent must be a whole number")
        key = Q(pct)
        base = 1 - key / 100
        months = _smaller_def(case)
        stem = (f"{_scene(case)} The function f defined by f(m) = {_amt(start)}({dec(base, 2)})^(m/12) models "
                f"{case.text['y_def']}, where m is {months}. According to the model, "
                f"{case.text['y_def']} decreases by p% each year. What is the value of p?")
        monthly = round(100 * (1 - float(base) ** (1 / 12)))
        pool = [
            Mis("gave the yearly decrease as a decimal rather than as a percent", key / 100),
            Mis("gave the percent lost in one month, to the nearest whole percent, rather than in a year",
                q(monthly) if monthly > 0 else None),
            Mis("divided the yearly percent by the number of months in a year",
                key / 12 if _term(key / 12) else None),
            Mis("divided the printed base, as a percent, by the number of months in a year",
                100 * base / 12 if _term(100 * base / 12) else None),
            Mis("gave the percent that remains each year rather than the percent lost", 100 * base),
            Mis("multiplied the yearly percent by the number of months in a year",
                12 * key if 12 * key < 100 else None),
            # 1 - base^12: the base read as a monthly factor (the /12 in the exponent left out) and applied for
            # the 12 months of a year (review of wave 2: "m as years, the percent lost in 12 years" gives the key)
            Mis("left out the division by 12 in the exponent, applied the base once a month for 12 months, and "
                "gave that percent lost, to the nearest whole percent", q(round(100 * (1 - float(base) ** 12)))),
        ]
        why = (f"After 12 months the exponent is 1, so a year multiplies the amount by {dec(base, 2)}, "
               f"a loss of {num(key)}%.")
        P = {"kind": "nlf_exp_rate_alt1", "mode": mode, "base": _r(base), "k": 12, "case": case.id}
        return value_item("nlfunc.exp_rate_alt1", "the yearly percent behind a period form", "hard", seed,
                          stem, key, _spread_fit(key, pool, rng, (2, 1, 1, 2)), rng, P, why,
                          fmt_value=_val, signed=False)

    # the parent draws only a fall: a fall by a fixed percent forces -1 < r < 0
    case = _case(rng, "exponential", case_id, lambda c: c.sign < 0)
    v = _letter(case)
    start = draw(rng, case, "start")
    key = f"{MINUS}1 < r < 0"
    pool = {
        "below_pair": ("chose a range in which 1 + r is negative, so the amount would change sign from one "
                       f"{_period(case)[1]} to the next", pair(f"{MINUS}2 < r < {MINUS}1", -3)),
        "pos": ("chose a positive r where the amount is falling", pair("0 < r < 1", 1)),
        "big": (f"chose r > 1, which would more than double the amount each {_period(case)[1]}",
                pair("r > 1", 2)),
        "below": ("chose the range that would make the factor 1 + r negative", pair(f"r < {MINUS}1", -2)),
    }
    order = ["below_pair", "pos", "big"] if rng.random() < 0.5 else ["below", "pos", "below_pair"]
    stem = (f"{_scene(case)} The equation y = {_amt(start)}(1 + r)^{v} gives y, {case.text['y_def']}, where "
            f"{v} is {_and(case.text['t_def'])} r is a constant. If "
            f"{case.text['y_def']} decreases by a fixed percent each {_period(case)[1]}, which of the "
            f"following must be true?")
    why = "The factor 1 + r must be less than 1 but still positive, so r is between −1 and 0."
    P = {"kind": "nlf_exp_rate_alt1", "mode": "sign", "rising": False, "start": _r(start), "case": case.id}
    return text_item("nlfunc.exp_rate_alt1", "the sign of a growth rate", "hard", seed, stem, key,
                     sig(-1), pick(pool, order), rng, P, why)


# ============================================== exp_model: words to a model

def exp_model_alt2(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.exp_model in scenario-library situations: the starting amount and the per-period factor."""
    case = _case(rng, "exponential", case_id)
    x = _letter(case)
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r, sign = Q(start), Q(pct) / 100, case.sign
    factor = 1 + sign * r
    if factor <= 0:
        raise ItemError("an exponential model needs a positive factor")
    lhs = "y = "

    def eq(head: str, base: str, expo: str = x) -> str:
        return f"{lhs}{head}({base})^{expo}"

    A = _amt(a)
    pool = {
        "raw_rate": ("used the percent itself as the factor", pair(eq(A, _fac(r)), a, r, x)),
        "grow": ("added the percent instead of subtracting it", pair(eq(A, _fac(1 + r)), a, 1 + r, x)),
        "decay": ("subtracted the percent instead of adding it",
                  pair(eq(A, _fac(1 - r)), a, 1 - r, x) if r < 1 else None),
        "one_plus_factor": ("added 1 to the decay factor as well as subtracting the percent",
                            pair(eq(A, _fac(2 - r)), a, 2 - r, x)),
        "swap_factor": ("swapped the starting amount and the factor",
                        pair(eq(_fac(factor), A), factor, a, x)),
        "swap_raw": ("put the percent in front and the starting amount in the base",
                     pair(eq(_fac(r), A), r, a, x)),
        "swap_decay": ("swapped the two numbers and subtracted the percent instead of adding it",
                       pair(eq(_fac(1 - r), A), 1 - r, a, x) if r < 1 else None),
    }
    if sign < 0:
        order = ["raw_rate", "grow", "one_plus_factor", "swap_raw", "swap_factor"]
    else:
        order = ["swap_decay", "swap_factor", "decay", "raw_rate", "swap_raw"]
    key = eq(A, _fac(factor))
    stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} Which equation gives y, "
            f"{case.text['y_def']}, in terms of {x}, {case.text['t_def']}?")
    why = f"The amount starts at {A} and is multiplied by {_fac(factor)} for each {x}, so {key}."
    P = {"kind": "nlf_exp_model_alt2", "a": _r(a), "r": _r(r), "sign": sign, "var": x, "case": case.id}
    return text_item("nlfunc.exp_model_alt2", "an exponential model from a situation", "medium", seed,
                     stem, key, sig(a, factor, x), pick(pool, order), rng, P, why)


# ============================================== exp_reach: the equation to solve

def exp_reach_alt2(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.exp_reach in scenario-library situations: which equation would be solved for t?"""
    case = _case(rng, "exponential", case_id, lambda c: c.sign > 0)
    t = _letter(case)
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r = Q(start), Q(pct) / 100
    factor = 1 + r
    step = Q(str(case.roles["start"].step))
    hi = Q(str(case.limits.get("end", (0, 2 * a))[1]))
    jmax = int((min(2 * a, hi) - a) / step)
    if jmax < 1:
        raise ItemError("no target fits above the start")
    b = a + rng.randint(1, jmax) * step
    if b < a * factor:
        raise ItemError("the target should take at least one period to reach")
    A, B = _amt(a), _amt(b)
    key = f"{B} = {A}({_fac(factor)})^{t}"
    # every option sets the target equal to a growth expression, as the key does (blind solve, meeting
    # 2026-12-07: options with the start on the left marked the key by its form alone)
    pool = {
        "raw": ("used the percent itself as the growth factor", pair(f"{B} = {A}({_fac(r)})^{t}", b, a, r)),
        "percent": ("used the percent as a whole number for the growth factor",
                    pair(f"{B} = {A}({_amt(pct)})^{t}", b, a, 100 * r)),
        "decay": ("subtracted the percent from 1 instead of adding it",
                  pair(f"{B} = {A}({_fac(1 - r)})^{t}", b, a, 1 - r) if r < 1 else None),
        "swap_factor": ("swapped the starting amount and the growth factor",
                        pair(f"{B} = {_fac(factor)}({A})^{t}", b, factor, a)),
    }
    order = ["raw", "percent", "decay", "swap_factor"]
    rng.shuffle(order)
    _, _, many = _period(case)
    # "it takes", not "it will take": many cases tell the growth in the past tense ("grew by 15% per day")
    stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} Which equation can be used to find "
            f"{t}, the number of {many} it takes for {case.text['y_def']} to reach "
            f"{units.qty(b, case.roles['start'].unit)}?")
    why = (f"Starting at {A} and multiplying by {_fac(factor)} each {_period(case)[1]} gives "
           f"{A}({_fac(factor)})^{t}, and that reaches {B}.")
    P = {"kind": "nlf_exp_reach_alt2", "a": _r(a), "b": _r(b), "factor": _r(factor), "case": case.id}
    return text_item("nlfunc.exp_reach_alt2", "the equation a growth question would solve", "hard", seed,
                     stem, key, sig(b, a, factor), pick(pool, order), rng, P, why)


# ============================================== exp_period: the period in the exponent

def exp_period_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.exp_period in scenario-library situations: the unit the factor belongs to is not the unit
    the question counts in."""
    mode = mode or rng.choice(["gather", "rescale"])
    case = _case(rng, "exponential", case_id, _smaller_ok)
    period, one, many = _period(case)
    small, k, sv = SMALLER[period]
    small_many = units.unit(small).many
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r, sign = Q(start), Q(pct) / 100, case.sign
    factor = 1 + sign * r
    if factor <= 0:
        raise ItemError("a factor must be positive")
    A = _amt(a)

    if mode == "gather":
        x = "x"

        def eq(base, expo):
            return f"f(x) = {A}({_fac(base)})^{expo}"

        key = eq(factor, f"(x/{k})")
        pool = {
            "raw_over": ("used the percent itself as the factor", pair(eq(r, f"(x/{k})"), a, r, f"/{k}")),
            "raw_times": ("used the percent itself and multiplied the exponent by the period instead of "
                          "dividing", pair(eq(r, f"({k}x)"), a, r, f"*{k}")),
            "factor_times": ("multiplied the exponent by the period instead of dividing by it",
                             pair(eq(factor, f"({k}x)"), a, factor, f"*{k}")),
            "no_period": (f"applied the factor every {small} instead of every {one}",
                          pair(eq(factor, "x"), a, factor, "/1")),
        }
        order = ["raw_over", "raw_times", "factor_times", "no_period"]
        rng.shuffle(order)
        stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} The function f gives "
                f"{case.text['y_def']}, where {x} is {_smaller_def(case)}. Which equation defines f?")
        why = (f"The amount is multiplied by {_fac(factor)} every {k} {small_many}, so after x {small_many} "
               f"it has been multiplied x/{k} times: {key}.")
        P = {"kind": "nlf_exp_period_alt1", "mode": mode, "a": _r(a), "factor": _r(factor), "k": k,
             "case": case.id}
        return text_item("nlfunc.exp_period_alt1", "folding a period into the exponent", "medium", seed,
                         stem, key, sig(a, factor, f"/{k}"), pick(pool, order), rng, P, why)

    t = _letter(case)
    if t == sv:
        raise ItemError("the two time letters would be the same")
    base = factor

    def eq(head_txt, b_txt, expo):
        return f"g({sv}) = {head_txt}({b_txt})^{expo}"

    pk = base ** k
    pool = {
        "times": (f"multiplied the exponent by the number of {small_many} in {units.an(one)} {one} instead of dividing",
                  pair(eq(A, _fac(base), f"({k}{sv})"), a, base, f"*{k}")),
        "divide_rate": ("divided the rate rather than the exponent",
                        pair(eq(A, dec(1 + (base - 1) / k, 3), f"({k}{sv})"), a, 1 + (base - 1) / k, f"*{k}")),
        "power_k": (f"raised the base to the number of {small_many} instead of dividing the exponent",
                    pair(eq(A, dec(pk, 3), sv), a, pk, "/1") if Q(1, 100) < pk < 100 else None),
        "divide_coef": (f"divided the starting amount by the number of {small_many} in {units.an(one)} {one}",
                        pair(eq(f"{A}/{k}", _fac(base), sv), a / k, base, "/1")),
        "divide_base": (f"divided the base by the number of {small_many} in {units.an(one)} {one}",
                        pair(eq(A, f"{_fac(base)}/{k}", sv), a, base / k, "/1")),
        "divide_both": ("divided the base as well as the exponent",
                        pair(eq(A, f"{_fac(base)}/{k}", f"({sv}/{k})"), a, base / k, f"/{k}")),
    }
    order = (["times", "divide_coef", "power_k", "divide_rate"] if rng.random() < 0.5
             else ["divide_coef", "divide_base", "divide_both", "times"])
    key = eq(A, _fac(base), f"({sv}/{k})")
    stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} The function f defined by "
            f"f({t}) = {A}({_fac(base)})^{t} models {case.text['y_def']}, where "
            f"{t} is {case.text['t_def']}. Which of the following functions best models "
            f"{case.text['y_def']}, where {sv} is {_smaller_def(case)}?")
    why = (f"There are {k} {small_many} in {units.an(one)} {one}, so {sv} {small_many} is {sv}/{k} {many} and the "
           f"exponent becomes {sv}/{k}.")
    P = {"kind": "nlf_exp_period_alt1", "mode": "rescale", "a": _r(a), "factor": _r(base), "k": k,
         "case": case.id}
    return text_item("nlfunc.exp_period_alt1", "changing the unit of time in a model", "hard", seed, stem,
                     key, sig(a, base, f"/{k}"), pick(pool, order), rng, P, why)


# ============================================== interpret_value: f(t) = v in words

def interpret_value_alt2(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.interpret_value in scenario-library situations: what a statement f(t) = v is saying."""
    case = _case(rng, "exponential", case_id, _when_ok)
    x = _letter(case)
    period, one, many = _period(case)
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r, sign = Q(start), Q(pct) / 100, case.sign
    factor = 1 + sign * r
    cap = int(case.roles["t"].hi)
    if cap < 3:
        raise ItemError("the domain is too short to ask about")
    t = rng.randint(2, cap)
    exact = a * factor ** t
    if not unambiguous(exact, 1):
        raise ItemError("the printed value would sit halfway between two whole numbers")
    v = (exact + Q(1, 2)).__floor__()          # half up, as the parent prints
    if v <= 0 or v == a or v == t:
        raise ItemError("the printed value must have moved and differ from the input")
    V, T = units.number(v), units.number(t)
    yd = case.text["y_def"]
    when = _when(case, t)
    swap_when = _when(case, v)
    key = f"{_cap(when)}, {yd} would be approximately {V}."
    texts = {
        "total": (f"{_cap(when)}, {yd} would have increased by a total of approximately {V}.", v),
        "decrease": (f"{_cap(when)}, {yd} would have decreased by a total of approximately {V}.", v),
        "times": (f"When {yd} reaches approximately {V}, that amount is {T} times the amount one {one} "
                  f"earlier.", v),
        "percent": (f"When {yd} reaches approximately {V}, that amount is {T}% "
                    f"{'greater' if sign > 0 else 'less'} than the amount one {one} earlier.", v),
        "swap": (f"{_cap(swap_when)}, {yd} would be approximately {T}.", t),
    }
    reasons = {
        "total": "read the output as the total increase rather than the value itself",
        "decrease": "read the output as the amount lost rather than the amount left",
        "times": f"read the input as a multiplier of the previous {one}'s amount",
        "percent": f"read the input as a percent change from the previous {one}",
        "swap": "swapped the input and the output",
    }
    names = (["total", "times", "percent", "swap"] if sign > 0 else ["decrease", "times", "percent", "swap"])
    rng.shuffle(names)
    pool = {n: (reasons[n], pair(texts[n][0], n, texts[n][1])) for n in names}
    stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} The function f defined by "
            f"f({x}) = {_amt(a)}({_fac(factor)})^{x} models {yd}, where {x} is {_and(case.text['t_def'])} "
            f"0 ≤ {x} ≤ {cap}. What is the best interpretation of the statement “f({T}) is approximately "
            f"equal to {V}” in this context?")
    why = f"f({T}) is the output when the input is {T}, so the model's value at that input is about {V}."
    P = {"kind": "nlf_interpret_value_alt2", "a": _r(a), "factor": _r(factor), "t": t, "case": case.id}
    return text_item("nlfunc.interpret_value_alt2", "what a function value says", "easy", seed, stem, key,
                     sig("value", v), pick(pool, names), rng, P, why)


# ============================================== motion: h(t) = h0 + v0 t - g t^2

G = {"foot": Q(16), "meter": Q(49, 10)}


# objects that do not come back down to h = 0 under the model: caught or tipped (dough, juggling club, jump
# ball) or on a parachute (flare), per the lead's note in TEMPLATE-WRITER.md; a display shell bursts at the
# top. No "when does it land" question is asked of them. Move to the motion structure if it grows a field.
from satbank.scenarios.structures.motion import NO_LANDING  # noqa: E402  (the shared list, in the contract)


def _motion(rng, case_id=None, where=None):
    case = _case(rng, "motion", case_id, where)
    unit = case.roles["h0"].unit
    if unit not in G:
        raise ItemError("a launch height in feet or meters")
    h0, v0 = Q(draw(rng, case, "h0")), Q(draw(rng, case, "v0"))
    if h0 <= 0 or v0 <= 0:
        raise ItemError("the object starts above the ground and moves up")
    return case, unit, G[unit], h0, v0


def _scene(case) -> str:
    """The case's actor and scene as a sentence: 'A hiker tosses a pebble up from a cliff edge.'"""
    return f"{_cap(case.actor)} {case.scene}."


def _poly(g, v0, h0, var: str) -> str:
    return f"{MINUS}{_val(g)}{var}² + {_val(v0)}{var} + {_val(h0)}"


def quad_feature_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.quad_feature for launched objects from the scenario library: what a number or a feature of
    the height model means."""
    mode = mode or rng.choice(["number", "kick", "start", "vertex", "time"])
    lands = (lambda c: c.id not in NO_LANDING) if mode == "time" else None
    case, unit, g, h0, v0 = _motion(rng, case_id, lands)
    many = units.unit(unit).many
    what = case.text["what"]
    What = _cap(what)
    top = h0 + v0 ** 2 / (4 * g)
    base = {"kind": "nlf_quad_feature_alt1", "mode": mode, "h0": _r(h0), "v0": _r(v0), "g": _r(g),
            "case": case.id}

    if mode == "number":
        if h0 in (g, v0):
            raise ItemError("the asked number must appear once in the rule")
        speed = units.unit(f"{unit} per second").many
        key = f"The initial height, in {many}, of {what}"
        pool = {
            "max_height": ("named the greatest height rather than the starting height",
                           pair(f"The maximum height, in {many}, of {what}", "max_height")),
            "initial_speed": ("named a speed, which the constant term is not",
                              pair(f"The initial speed, in {speed}, of {what}", "initial_speed")),
            "max_speed": ("named the greatest speed, which the model does not give",
                          pair(f"The maximum speed, in {speed}, of {what}", "max_speed")),
        }
        stem = (f"{_scene(case)} The function h(t) = {_poly(g, v0, h0, 't')} models the height h, in "
                f"{many}, of {what} t seconds after launch. What does the number {_val(h0)} represent in the "
                f"function?")
        why = f"At t = 0 both terms with a t vanish, so {_val(h0)} is the height {what} starts from."
        return text_item("nlfunc.quad_feature_alt1", "what a quadratic model's number means", "medium", seed,
                         stem, key, sig("initial_height"), pick(pool, ["max_height", "initial_speed",
                                                                       "max_speed"]), rng, base, why)

    if mode == "kick":
        p = v0 / (2 * g)
        pool = [
            Mis(f"gave 0, the height of the ground rather than the height {what} was launched from", q(0)),
            Mis(f"gave the size of the coefficient of t², which sets how fast {what} falls, not "
                f"the starting height", g),
            Mis("gave the coefficient of t, which is the launch speed", v0),
            Mis(f"gave the greatest height of {what} rather than the starting height",
                top if _term(top) else None),
            Mis(f"gave the time, in seconds, at which {what} is highest", p if _term(p) else None),
            Mis("gave the height 1 second after launch rather than at launch",
                h0 + v0 - g if h0 + v0 - g > 0 else None),
        ]
        stem = (f"{_scene(case)} The equation h = {_poly(g, v0, h0, 't')} represents this situation, where h "
                f"is the height of {what}, in {many}, t seconds after launch. Which number represents the "
                f"height, in {many}, from which {what} was launched?")
        why = f"At t = 0 both terms with a t vanish, so {_val(h0)} is the height {what} starts from."
        return value_item("nlfunc.quad_feature_alt1", "which number is the initial height", "medium", seed,
                          stem, h0, _spread(h0, pool, rng), rng, base, why, fmt_value=_val)

    if mode == "start":
        if h0 + v0 - g in (h0, 0):
            raise ItemError("a second after launch the height must be neither the start nor zero")
        H, Z = units.qty(h0, unit), units.qty(0, unit)
        key = f"{What} was {H} high at the moment of launch."
        pool = {
            "zero_same": ("read the y-intercept as a zero of the model",
                          pair(f"{What} was {Z} high at the moment of launch.", "start", 0)),
            "zero_next": ("shifted the starting time on by one second and read the value as zero",
                          pair(f"{What} was {Z} high 1 second after launch.", "next", 0)),
            "next": ("shifted the starting time on by one second",
                     pair(f"{What} was {H} high 1 second after launch.", "next", h0)),
        }
        stem = (f"{_scene(case)} The equation y = {_poly(g, v0, h0, 'x')} models the height y, in {many}, of "
                f"{what} x seconds after launch. Which statement is the best interpretation of the "
                f"y-intercept of the graph of this equation in the xy-plane?")
        why = f"x counts seconds after launch, so x = 0 is the moment of launch and the model gives {_val(h0)}."
        return text_item("nlfunc.quad_feature_alt1", "what a y-intercept means", "easy", seed, stem, key,
                         sig("start", h0), pick(pool, ["zero_same", "zero_next", "next"]), rng, base, why)

    if mode == "vertex":
        if unit != "foot" or v0 % 8:
            raise ItemError("the vertex form is printed with friendly numbers in feet")
        p = v0 / 32
        land = (float(v0) + math.sqrt(float(v0) ** 2 + 64 * float(h0))) / 32
        cap = Q(math.floor(land * 2), 2)
        if cap <= p:
            raise ItemError("the vertex must lie inside the stated interval")
        K = top
        Kt, pt = units.qty(K, "foot"), units.qty(p, "foot")
        key = f"The greatest height of {what} was {Kt}."
        pool = {
            "max_h": ("read the vertex's x-coordinate as the height",
                      pair(f"The greatest height of {what} was {pt}.", "max", p)),
            "start_k": ("read the vertex as the starting height",
                        pair(f"{What} was {Kt} high at the moment of launch.", "start", K)),
            "start_h": ("read the vertex's x-coordinate as a starting height",
                        pair(f"{What} was {pt} high at the moment of launch.", "start", p)),
        }
        stem = (f"{_scene(case)} The function h(x) = {MINUS}16(x {MINUS} {_val(p)})² + {_val(K)} gives the "
                f"height, in feet, of {what} x seconds after launch, where 0 ≤ x ≤ {_val(cap)}. Which of the "
                f"following is the best interpretation of the vertex of the graph of y = h(x) in the "
                f"xy-plane?")
        why = (f"The square is never negative, so the greatest height is {Kt}, reached "
               f"{units.qty(p, 'second')} after launch.")
        return text_item("nlfunc.quad_feature_alt1", "what a vertex means in context", "hard", seed, stem,
                         key, sig("max", K), pick(pool, ["max_h", "start_k", "start_h"]), rng, base, why)

    key = f"The time at which {what} lands"
    pool = {
        "initial": ("named the starting height, which is the y-intercept", pair(f"The initial height of {what}",
                                                                                "initial")),
        "max": ("named the greatest height, which is the vertex's y-coordinate",
                pair(f"The maximum height of {what}", "max")),
        "time_max": ("named the time of the greatest height, which is the vertex's x-coordinate",
                     pair(f"The time at which {what} reaches the maximum height", "time_max")),
    }
    stem = (f"{fill(case, 'setup', {'h0': h0, 'v0': v0})} The function h(x) = {_poly(g, v0, h0, 'x')} gives "
            f"the height, in {many}, of {what} x seconds after launch. If y = h(x) is graphed in the "
            f"xy-plane, which of the following represents the real-life meaning of the positive x-intercept "
            f"of the graph?")
    why = (f"An x-intercept is where the height is zero, and the positive one is when {what} comes back "
           f"down and lands.")
    return text_item("nlfunc.quad_feature_alt1", "what an x-intercept means in context", "hard", seed, stem,
                     key, sig("ground_time"), pick(pool, ["initial", "max", "time_max"]), rng, base, why)


# ============================================== graph_context: a launched object's drawn height

YSTEPS = [Q(1), Q(2), Q(4), Q(5), Q(10), Q(20), Q(25), Q(50), Q(100)]
XSTEPS = [Q(1, 4), Q(1, 2), Q(1), Q(2), Q(5)]


# a peak sits early in the flight, so its readings fall mostly above it and it is rarely D; the
# starting-value questions carry D (weights over 0..3 wrong answers below the key)
MODE_W = (1, 1)
START_W = (1, 1, 1, 2.2)
PEAK_W = (1, 1, 1, 0)


def _nearest(v, step):
    return round(Q(v) / step) * step


def _grid_size(case) -> int:
    return len(case.roles["h0"].grid()) * len(case.roles["v0"].grid())


def _window(rng, case_id, mode):
    """A launch whose drawn chart can be read for this mode: 4 to 10 gridlines each way, the starting height
    on a gridline (start) or the peak within a quarter gridline of one (peak). Redrawn here, a few times, so
    the two modes keep their even share."""
    gmax = max(_grid_size(c) for c in pool("motion", WAVE))
    for _ in range(40):
        case, unit, g, h0, v0 = _motion(rng, case_id)
        # a case with a short grid of launches has few readable charts, and drawn as often as the others
        # each of them repeats (blind solve, meeting 2026-12-07: identical items within 40 draws); keep it
        # in proportion to its grid
        if case_id is None and rng.random() > _grid_size(case) / gmax:
            continue
        top = h0 + v0 ** 2 / (4 * g)
        land = (float(v0) + math.sqrt(float(v0) ** 2 + 4 * float(g) * float(h0))) / (2 * float(g))
        ys = [s for s in YSTEPS if 4 <= math.ceil(top / s) <= 10
              and (mode != "start" or (h0 % s == 0 and h0 >= 2 * s))]
        xs = [s for s in XSTEPS if math.ceil(land / float(s)) <= 10]
        if not ys or not xs:
            continue
        # the vertical step is drawn among the readable ones, so one launch gives more than one chart
        ystep, xstep = (rng.choice(ys) if mode == "start" else ys[0]), xs[0]
        xmax = xstep * math.ceil(land / float(xstep))
        if mode == "peak":
            p = v0 / (2 * g)
            kp = _nearest(p, xstep)
            if abs(p - kp) > xstep / 4 or kp < xstep or kp > xmax - xstep:
                continue
        return case, unit, g, h0, v0, top, land, ystep, xstep, xmax
    raise ItemError("no launch in these draws fits a readable window")


def graph_context_alt6(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.graph_context for launched objects: the drawn curve's starting value, or the time it peaks.
    Wrong answers are chart misreadings on both sides of the key, as graph_context_alt3 builds them."""
    mode = mode or rng.choices(["start", "peak"], weights=MODE_W)[0]
    case, unit, g, h0, v0, top, land, ystep, xstep, xmax = _window(rng, case_id, mode)
    many = units.unit(unit).many
    what = case.text["what"]
    ytop = ystep * math.ceil(top / ystep)
    if ytop - top < ystep / 5:
        ytop += ystep                       # keep the peak off the top edge

    def height(t, g=float(g), v0=float(v0), h0=float(h0)):
        return h0 + v0 * t - g * t * t

    P = {"kind": "nlf_graph_context_alt6", "mode": mode, "h0": _r(h0), "v0": _r(v0), "g": _r(g),
         "xstep": _r(xstep), "ystep": _r(ystep), "case": case.id}
    labels = dict(xlabel="Time (seconds)", ylabel=f"Height ({many})", fit_title=True)

    if mode == "start":
        fig = context_curve(height, 0, xmax, 0, ytop, xstep=float(xstep), ystep=float(ystep),
                            dots=[(0, float(h0))], **labels)
        key = h0
        h1 = h0 + v0 - g
        pool = [
            Mis("read the value where the axes meet", q(0)),
            Mis("read the first gridline instead of where the curve meets the vertical axis", ystep),
            Mis("read the gridline just below where the curve meets the vertical axis", h0 - ystep),
            Mis("read the gridline just above where the curve meets the vertical axis", h0 + ystep),
            Mis("read the highest point of the curve instead of where it starts", _nearest(top, ystep)),
            Mis("read the curve at x = 1, one second after launch, instead of at x = 0",
                _nearest(h1, ystep) if 1 < land and h1 > 0 else None),
            Mis("read the vertical scale ten times too large", 10 * h0),
        ]
        pool = _apart(key, pool, ystep)
        ask = rng.choice([f"what was the height, in {many}, of {what} at the moment of launch?",
                          f"from what height, in {many}, was {what} launched?",
                          f"how high, in {many}, was {what} when x = 0?"])
        stem = (f"{_scene(case)} {_cap(what)} starts moving upward at {units.qty(v0, unit + ' per second')}. "
                f"The graph shown models the height, in {many}, of {what} x seconds after launch. According "
                f"to the model, {ask}")
        why = (f"x = 0 is the moment of launch, and the curve meets the vertical axis at {_val(h0)}, so "
               f"{what} started {units.qty(h0, unit)} high.")
        return value_item("nlfunc.graph_context_alt6", "a starting value read off a graph", "easy", seed,
                          stem, key, _spread_fit(key, pool, rng, START_W), rng, P, why, figure=fig,
                          fmt_value=_val)

    p = v0 / (2 * g)
    kp = _nearest(p, xstep)
    fig = context_curve(height, 0, xmax, 0, ytop, xstep=float(xstep), ystep=float(ystep), **labels)
    key = kp
    topv = top if _term(top) and top.denominator <= 4 else q(round(top))
    pool = [
        Mis("read the left end of the horizontal axis instead of the peak", q(0)),
        Mis("read the first gridline instead of the peak", xstep),
        Mis(f"read the gridline just left of the highest point, {_val(kp - xstep)}",
            kp - xstep if kp - xstep > xstep else None),
        Mis(f"read the gridline just right of the highest point, {_val(kp + xstep)}",
            kp + xstep if kp + xstep < xmax else None),
        Mis("gave the time at which the curve is back down to its starting height", 2 * kp),
        Mis("read the far end of the horizontal axis", xmax),
        Mis("gave the greatest height rather than the time at which it happens",
            topv if topv < 50 * kp else None),
    ]
    pool = _apart(key, pool, xstep)
    stem = (f"{fill(case, 'setup', {'h0': h0, 'v0': v0})} The graph shown models the height, in {many}, of "
            f"{what} x seconds after launch. According to the model, which of the following is closest to "
            f"the time, in seconds, at which {what} is highest?")
    why = (f"The curve is highest at about x = {_val(kp)}, so {what} is highest about "
           f"{units.qty(kp, 'second')} after launch; the greatest height itself is about "
           f"{units.qty(topv, unit)}.")
    return value_item("nlfunc.graph_context_alt6", "where a modelled curve peaks", "easy", seed, stem, key,
                      _spread_fit(key, pool, rng, PEAK_W), rng, P, why, figure=fig, fmt_value=_val)
