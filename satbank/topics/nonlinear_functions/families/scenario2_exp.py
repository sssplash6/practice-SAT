"""Task 3 wave 2 scenario siblings (spec/meeting-2026-12-07/scenarios/WAVE2.md). See families/scenario.py for the
pattern and its helpers. Registered through TEMPLATES below (nonlinear_functions/__init__.py merges it).

  nlfunc.exp_fit_alt1            exponential   an exponential fitted to printed values (medium): a table at
                                               t = 0, 1, 2 with the factor written 1 + r (savings), a table at
                                               x = 0, 2, 4 (table), or the start and one later value (balance)
  nlfunc.interpret_initial_alt3  exponential   what the coefficient, or the y-intercept, means (medium). The
                                               parent is served as interpret_initial_alt2 (REPLACED), so each
                                               frame keeps that sibling's direction: the traffic and employees
                                               frames rise, the beetles and adverts frames fall
  nlfunc.exp_steps_alt2          exponential   repeated multiplication by the case's factor. The parent is served
                                               as exp_steps_alt1 (REPLACED). The value after n periods as a grid-in
                                               (medium, the drop frame) and as four options (medium); the period at
                                               which a printed amount is reached, read from a table (hard, the
                                               culture frame)

Not carried: exp_steps' moore frame (a count that doubles every k years; the year it reaches 2^p times the start)
rests on a whole-number ratio of two counts, and a case's percent factor never gives one, so its named wrong
answers (the ratio added as years, the period times the ratio) have no value. Its shape, a medium MCQ, is carried
by the value after n periods with the drop frame's named wrong answers. The bounce frame (one-half, one-third of
the height) is not a percent per period either; the drop frame carries its shape (a medium grid-in).

exp_fit's table frame offers the savings frame's "rate in front, start in the base" in place of the parent's
"factor in front, start minus 1 in the base", which only reads as a mistake when the start is near 1 (a height of
1.25 meters); every case's start is 8 or more.

Neither the coefficient question nor the fit question prints the case's setup: the setup states the starting
amount (and the percent) in words, which is the very thing those items ask about, so they open with the case's
actor and scene instead, as wave 1 does for a motion case's launch height.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ....scenarios import draw, fill, units
from ..common import dec, num, pair, pick, q, sig, text_item, unambiguous, value_item
from .scenario import _amt, _and, _cap, _case, _fac, _letter, _period, _r, _scene, _spread_fit, _when, _when_ok
from .t5_alts import _gives_away

__all__ = ["exp_fit_alt1", "interpret_initial_alt3", "exp_steps_alt2", "TEMPLATES"]


# ------------------------------------------------------------------ helpers

def _mid(phrase: str) -> str:
    """A definition with more of the sentence after it: an open aside (', in dollars') is closed with a comma."""
    return phrase + "," if phrase.count(",") % 2 else phrase


def _money(case) -> bool:
    return case.roles["start"].unit == "dollar"


def _places(case, size) -> int:
    """How a rounded value of this case prints: to the cent for money, whole for a count or anything of 100 or
    more, tenths below that."""
    if _money(case):
        return 2
    if case.roles["start"].unit == "count" or size >= 100:
        return 0
    return 1


def _rnd(v, places: int) -> Q:
    s = Q(10) ** places
    return Q(math.floor(q(v) * s + Q(1, 2)), s)


def _exact(case, v) -> bool:
    """A value the page can print exactly: a whole number of a count, else at most two decimal places."""
    v = q(v)
    if case.roles["start"].unit == "count":
        return v.denominator == 1
    return (v * 100).denominator == 1


def _shown(values: list, money: bool) -> list:
    """The printed form of a set of values that sit together (a table, four options): money all to the cent or
    all whole, anything else at the longest decimal any of them needs."""
    vals = [q(v) for v in values]
    if money:
        cents = any(v.denominator != 1 for v in vals)
        return [dec(v, 2) if cents else num(v) for v in vals]
    places = max(len(dec(v).split(".")[1]) if "." in dec(v) else 0 for v in vals)
    return [dec(v, places) if places else num(v) for v in vals]


def _head(v, money: bool) -> str:
    """A coefficient in front of a power: 18,000, 3,336.60 (money to the cent), 9.5."""
    v = q(v)
    return dec(v, 2) if money and v.denominator != 1 else _amt(v)


# ============================================== exp_fit: an exponential from printed values

def exp_fit_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.exp_fit in scenario-library situations: which equation fits a table, or a start and a later value."""
    mode = mode or rng.choice(["balance", "savings", "table"])
    # the savings frame writes the factor as 1 + r, and its wrong answers put the start inside 1 + ( ): a growth
    # frame, as the parent's savings account is
    case = _case(rng, "exponential", case_id, (lambda c: c.sign > 0) if mode == "savings" else None)
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r, sign = Q(start), Q(pct) / 100, case.sign
    b = 1 + sign * r
    if b <= 0 or b == r or r == 1:
        # a 100% rate makes the rate-as-factor option a model that never changes, (1.00)^t (review of wave 2)
        raise ItemError("the factor must be positive and differ from the rate, and the rate must not be 1")
    money = _money(case)
    places = _places(case, a)
    step = Q(1, 10 ** places)
    td, yd = case.text["t_def"], case.text["y_def"]
    P = {"kind": "nlf_exp_fit_alt1", "mode": mode, "a": _r(a), "r": _r(r), "sign": sign, "case": case.id}

    if mode in ("savings", "table"):
        v = _letter(case) if mode == "savings" else "x"
        xs = [0, 1, 2] if mode == "savings" else [0, 2, 4]
        if xs[-1] > case.roles["t"].hi:
            raise ItemError("the table runs past the case's range of time")
        exact = [a * b ** x for x in xs]
        if not all(unambiguous(e, step) for e in exact):
            raise ItemError("a printed value would sit halfway between two roundings")
        rows = [_rnd(e, places) for e in exact]
        if len(set(rows)) < 3:
            raise ItemError("the table must show the amount changing")
        if rows[1] - rows[0] == rows[2] - rows[1]:
            # rounding can make an exponential's rows evenly spaced (12, 16, 20 hives): a table that reads as
            # linear under "the exponential relationship" (review of wave 2)
            raise ItemError("the rounded table would look linear")
        table = [[v, "y" if mode == "savings" else "h(x)"]] + [[str(x), s] for x, s in zip(xs, _shown(rows, money))]
        if mode == "savings":
            A, R = _amt(a), dec(r)
            key = f"y = {A}(1 + {R})^{v}"
            pool = {
                "start_in": ("put the starting amount inside the growth factor",
                             pair(f"y = (1 + {A})^{v}", 1, 1 + a)),
                "no_start": ("left the starting amount out", pair(f"y = (1 + {R})^{v}", 1, 1 + r)),
                "swap": ("put the rate in front and the starting amount inside",
                         pair(f"y = {R}(1 + {A})^{v}", r, 1 + a)),
            }
            stem = (f"{_scene(case)} The table shows the exponential relationship between {v}, {td}, and y, "
                    f"{yd}. Which of the following equations best represents the relationship between {v} "
                    f"and y?")
            why = (f"The table starts at {A} when {v} = 0, and each row is about 1 + {R} times the row before "
                   f"it, so {key}.")
            return text_item("nlfunc.exp_fit_alt1", "an exponential fitted to a table", "medium", seed, stem,
                             key, sig(a, 1 + r), pick(pool, list(pool)), rng, P, why, table=table)

        def eq(head, base):
            return f"h(x) = {head}({base})^x"

        key = eq(_head(a, money), _fac(b))
        # the parent's third wrong answer here, the factor in front and the start minus 1 in the base, is built
        # for a start near 1 (a height of 1.25 meters); a case's start is 8 or more, where 1.10(449,999)^x is no
        # one's mistake, so the third is the savings frame's swap: the rate in front, the start in the base
        pool = {
            "swap_rate": ("put the rate in front and the starting amount in the base",
                          pair(eq(_fac(r), _head(a, money)), r, a)),
            "swap": ("swapped the start and the factor", pair(eq(_fac(b), _head(a, money)), b, a)),
            "rate": ("used the rate itself as the factor", pair(eq(_head(a, money), _fac(r)), a, r)),
        }
        stem = (f"{_scene(case)} The table shows the exponential relationship between x, {td}, and h(x), {yd}. "
                f"Which of the following functions best represents this relationship, where x ≤ 4?")
        why = (f"h(0) = {_head(a, money)}, and each increase of 2 in x multiplies h(x) by about "
               f"{dec(b * b)}, which is {_fac(b)} squared.")
        return text_item("nlfunc.exp_fit_alt1", "an exponential fitted to a table", "medium", seed, stem, key,
                         sig(a, b), pick(pool, list(pool)), rng, P, why, table=table)

    v = _letter(case)
    n = rng.randint(max(2, int(case.roles["t"].lo)), int(case.roles["t"].hi))
    exact = a * b ** n
    if not unambiguous(exact, step):
        raise ItemError("the printed later value would sit halfway between two roundings")
    later = _rnd(exact, places)
    gain = abs(later - a)
    if gain <= 0 or gain == a:
        raise ItemError("the amount gained or lost must differ from the start")
    A, L = _shown([a, later], True) if money else (_amt(a), _amt(later))

    def eq(head, base):
        return f"f({v}) = {head}({base})^{v}"

    what = "gained" if sign > 0 else "lost"
    key = eq(_head(a, money), _fac(b))
    pool = {
        "gain_factor": (f"used the amount {what} as the starting value", pair(eq(_head(gain, money), _fac(b)), gain, b)),
        "gain_rate": (f"used the amount {what} as the starting value and the rate itself as the factor",
                      pair(eq(_head(gain, money), _fac(r)), gain, r)),
        "rate": (f"used the rate itself as the {'growth' if sign > 0 else 'decay'} factor",
                 pair(eq(_head(a, money), _fac(r)), a, r)),
    }
    told = f"is approximately {L}" if later != exact else f"= {L}"
    stem = (f"{_scene(case)} An exponential function f models {yd}, where {v} is {td}. According to the model, "
            f"f(0) = {A} and f({n}) {told}. Which equation could define f?")
    why = (f"f(0) = {A} fixes the starting value, and {_head(a, money)}({_fac(b)})^{n} is about {L}, so the factor "
           f"is {_fac(b)}.")
    P.update({"later": _r(later), "n": n, "places": places})
    return text_item("nlfunc.exp_fit_alt1", "an exponential from a later value", "medium", seed, stem, key,
                     sig(a, b), pick(pool, list(pool)), rng, P, why)


# ============================================== interpret_initial: what the coefficient means

# frame -> (the way its model goes, the named wrong answers it offers), as interpret_initial_alt2 keeps them
INIT_FRAMES = {"traffic": (1, ["increase", "percent", "any_year"]),
               "employees": (1, ["increase", "years", "percent"]),
               "beetles": (-1, ["later", "percent", "percent_span"]),
               "adverts": (-1, ["max_last", "min_first", "last"])}


def interpret_initial_alt3(rng: random.Random, seed: int, *, frame=None, case_id=None) -> object:
    """nlfunc.interpret_initial (served as interpret_initial_alt2) in scenario-library situations: the number in
    front of the base, or the y-intercept, is the model's value at the start."""
    from .scenario2 import _at_start, _stock_ok          # here: scenario2 imports this module
    frame = frame or rng.choice(list(INIT_FRAMES))
    way, order = INIT_FRAMES[frame]

    # every frame says the start in the case's words ("when the laptop was bought", from a t_def "the number
    # of years after X"), and none speaks of a total per period: "the bookings the website takes in a month
    # each month" reads twice (blind solve of wave 2)
    def need(c):
        return c.sign == way and _stock_ok(c)
    case = _case(rng, "exponential", case_id, need)
    v = _letter(case) if frame in ("traffic", "employees") else "x"
    _, one, many = _period(case)
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r = Q(start), Q(pct) / 100
    b = 1 + way * r
    if b <= 0:
        raise ItemError("a factor must be positive")
    lo, hi = max(3, int(case.roles["t"].lo)), int(case.roles["t"].hi)
    if hi < lo:
        raise ItemError("the case's time range is too short")
    cap = rng.randint(lo, hi)
    # a wrong sentence that is true for this draw would be a second answer: the coefficient must not also be
    # the percent per period, the percent over the whole span, the span itself, or the change over the first
    # period (a factor of 2)
    if a in (q(pct), 100 * abs(b ** cap - 1), cap) or b == 2:
        raise ItemError("the coefficient would also be another number the options name")
    A, B = _amt(a), _fac(b)
    td, yd = case.text["t_def"], case.text["y_def"]
    ym = _mid(yd)
    chg = "increase" if way > 0 else "decrease"
    P = {"kind": "nlf_interpret_initial_alt3", "frame": frame, "a": _r(a), "base": _r(b), "cap": cap,
         "case": case.id}
    reason = {
        "increase": f"read the coefficient as the amount of {chg} in the first {one}",
        "percent": f"read the coefficient as the percent {chg} each {one}",
        "percent_span": f"read the coefficient as a percent {chg} over all {cap} {many}",
        "any_year": f"read the coefficient as the value at any time rather than when {v} = 0",
        "years": f"read the coefficient as a count of {many}",
        "later": f"read the coefficient as the value at the end of the period, when x = {cap}",
        # blind solve of wave 2: the old least-value option printed f(cap - 1), one period short of the least.
        # f(cap) is the true least of a falling model, so a least-value option with it would be true; the
        # mistake it carries is reading the falling model as growing, which makes f(cap) the greatest
        "max_last": (f"read the model as growing and gave its value at the end, x = {cap}, as the greatest "
                     f"value"),
        "min_first": "read the y-intercept as the least value over the period rather than the value at the start",
        "last": f"attached the model's value at the end of the period, x = {cap}, to x = 0",
    }
    start_at = _at_start(case)

    if frame == "adverts":
        end_exact = a * b ** cap
        if not unambiguous(end_exact, 1):
            raise ItemError("the printed value would sit halfway between two whole numbers")
        end = _rnd(end_exact, 0)
        if end <= 0 or a - end < max(2, a / 50):
            raise ItemError("the value at the end must stand clear of the start")
        Lt = units.number(end)
        est = f"The model's estimate of {ym} {start_at} is"
        least = f"The model's least estimate of {ym} for 0 ≤ x ≤ {cap} is"
        most = f"The model's greatest estimate of {ym} for 0 ≤ x ≤ {cap} is"
        texts = {"max_last": f"{most} {Lt}.", "min_first": f"{least} {A}.", "last": f"{est} {Lt}."}
        key = f"{est} {A}."
        stem = (f"{_scene(case)} The function f defined by f(x) = {A}({B})^x models {yd}, where x is {_and(td)} "
                f"0 ≤ x ≤ {cap}. If y = f(x) is graphed in the xy-plane, which of the following is the best "
                f"interpretation of the y-intercept of the graph in this context?")
        why = f"The y-intercept is the point where x = 0, and f(0) = {A}, the model's value at the start."
    else:
        rest = td[len(f"the number of {many} "):]
        texts = {
            "increase": f"The {chg} in {ym} over the first {one}",
            "percent": f"The percent {chg} in {ym} each {one}",
            "percent_span": f"The percent {chg} in {ym} every {cap} {many}",
            "any_year": f"{_cap(ym)} {v} {many} {rest}",
            "years": _cap(td),
            "later": f"{_cap(ym)} {_when(case, cap)}",
        }
        key = f"{_cap(ym)} {start_at}"
        if frame == "traffic":
            stem = (f"{_scene(case)} The function f defined by f({v}) = {A}({B})^{v} models {yd}, where {v} is "
                    f"{td}. What is the best interpretation of the number {A} in this context?")
        elif frame == "employees":
            stem = (f"{_scene(case)} The equation f({v}) = {A}({B})^{v} gives {yd}, where {v} is {td}. Which of "
                    f"the following is the best interpretation of the number {A} in this context?")
        else:
            stem = (f"{_scene(case)} The function f defined by f(x) = {A}({B})^x estimates {yd}, where x is "
                    f"{_and(td)} x ≤ {cap}. Which of the following is the best interpretation of {A} in this "
                    f"context?")
        why = f"When {v} = 0 the power is 1, so {A} is the model's value at the start."
    pool = {k: (reason[k], pair(texts[k], k)) for k in order}
    return text_item("nlfunc.interpret_initial_alt3", "what the coefficient stands for", "medium", seed, stem,
                     key, sig("start"), pick(pool, order), rng, P, why)


# ============================================== exp_steps: repeated multiplication

STEP_TRIES = 60          # a draw whose values do not print exactly is redrawn here, so the three frames keep
                         # their shares
CHAIN_W = (1, 1, 1, 1)   # weights over 0..3 wrong answers below the key (the four-option value frame)


def _value_pool(a, r, sign: int, n: int, mcq: bool) -> list:
    """The drop frame's named mistakes, in the case's direction; the four-option frame adds wrong answers above
    and below the key so its letter can move."""
    f = 1 + sign * r
    up = sign > 0
    word = "increase" if up else "decrease"
    pool = [
        Mis(f"applied the {word} only once", a * f),
        Mis(f"counted one fewer {word} step", a * f ** (n - 1)),
        Mis(f"treated each {word} as {'a decrease' if up else 'an increase'}", a * (1 - sign * r) ** n),
        Mis(f"{'added' if up else 'subtracted'} the original amount's fixed percentage each time",
            a * (1 + sign * n * r) if 1 + sign * n * r > 0 else None),
    ]
    if mcq:
        dec10 = 1 + sign * 10 * r
        key = a * f ** n
        pool += [
            Mis(f"counted one more {word} step than there are", a * f ** (n + 1)),
            Mis("multiplied by the number of steps instead of raising the factor to that power", n * a * f),
            Mis(f"used the total percent for all {n} steps as the percent for each step",
                a * (1 + sign * n * r) ** n if 1 + sign * n * r > 0 else None),
            Mis("moved the decimal point only one place when writing the percent as a decimal",
                a * dec10 ** n if dec10 > 0 and key / 20 <= a * dec10 ** n <= 20 * key else None),
        ]
    return pool


def _gridable(v) -> bool:
    return len(dec(v).replace(",", "").replace(".", "")) <= 5


def _steps_value(rng, case_id, mcq: bool):
    for _ in range(STEP_TRIES):
        case = _case(rng, "exponential", case_id)
        try:
            v = _letter(case)
        except ItemError:
            continue
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        a, r, sign = Q(start), Q(pct) / 100, case.sign
        f = 1 + sign * r
        n = rng.randint(2, 3)
        key = a * f ** n
        if f <= 0 or n > case.roles["t"].hi or not _exact(case, key) or (not mcq and not _gridable(key)):
            continue
        pool = [m for m in _value_pool(a, r, sign, n, mcq)
                if m.value is not None and m.value > 0 and _exact(case, m.value)
                and (not mcq or key / 10 <= m.value <= 10 * key)]
        if mcq:
            try:
                pool = _spread_fit(key, pool, rng, CHAIN_W)
            except ItemError:
                continue
        return case, v, start, pct, a, r, sign, n, key, pool
    raise ItemError("no draw in these tries prints its values exactly")


def _steps_table(rng, case_id):
    for _ in range(STEP_TRIES):
        case = _case(rng, "exponential", case_id, lambda c: c.roles["t"].hi >= 6)
        try:
            v = _letter(case)
        except ItemError:
            continue
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        a, r, sign = Q(start), Q(pct) / 100, case.sign
        f = 1 + sign * r
        if f <= 0:
            continue
        rows = [a * f ** x for x in (1, 2, 3)]
        if not all(_exact(case, y) for y in rows):
            continue
        # the parent's rule: the target lies well past the rows the table prints (5 or more steps from row 1)
        m = rng.randint(6, min(8, int(case.roles["t"].hi)))
        exact = a * f ** m
        # the target is printed to the table's own precision: the cent for money, else the most decimals a row has
        places = 2 if _money(case) else max(len(dec(y).split(".")[1]) if "." in dec(y) else 0 for y in rows)
        if not unambiguous(exact, Q(1, 10 ** places)):
            continue
        return case, v, start, pct, a, r, sign, f, rows, m, exact, places
    raise ItemError("no draw in these tries prints its table exactly")


def exp_steps_alt2(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.exp_steps (served as exp_steps_alt1) in scenario-library situations: an amount multiplied by the
    case's factor once per period, a whole number of times."""
    mode = mode or rng.choice(["drop", "chain", "culture"])

    if mode in ("drop", "chain"):
        mcq = mode == "chain"
        case, v, start, pct, a, r, sign, n, key, pool = _steps_value(rng, case_id, mcq)
        f = 1 + sign * r
        stem = (f"{fill(case, 'setup', {'start': start, 'pct': pct})} Let f({v}) be {case.text['y_def']}, "
                f"where {v} is {case.text['t_def']}. What is the value of f({n})?")
        why = (f"Each {_period(case)[1]} multiplies the amount by {_fac(f)}, so f({n}) = "
               f"{_amt(a)}({_fac(f)})^{n} = {_amt(key)}.")
        P = {"kind": "nlf_exp_steps_alt2", "mode": mode, "a": _r(a), "r": _r(r), "sign": sign, "n": n,
             "case": case.id}
        if not mcq:
            return value_item("nlfunc.exp_steps_alt2", "a geometric sequence step by step", "medium", seed, stem,
                              key, pool, rng, P, why, fmt="spr")
        printed = dict(zip([key] + [q(m.value) for m in pool], _shown([key] + [m.value for m in pool],
                                                                       _money(case))))
        return value_item("nlfunc.exp_steps_alt2", "a geometric sequence step by step", "medium", seed, stem,
                          key, pool, rng, P, why, fmt_value=lambda x: printed[q(x)])

    case, v, start, pct, a, r, sign, f, rows, m, exact, places = _steps_table(rng, case_id)
    target = _rnd(exact, places)
    power = m - 1                       # steps from the first row (v = 1) to the target
    _, one, many = _period(case)
    shown = _shown(rows + [target], _money(case))
    table = [[v, "y"]] + [[str(x), s] for x, s in zip((1, 2, 3), shown)]
    pool = {
        "no_offset": (f"counted the {many} of change but forgot that the table starts at {v} = 1",
                      pair(f"{v} = {power}", power)),
        "half": (f"halved the number of {many} of change", pair(f"{v} = {power // 2 + 1}", power // 2 + 1)),
        "from_third": (f"counted the {many} of change from the third row of the table and forgot to add those "
                       f"first rows on", pair(f"{v} = {power - 2}", power - 2)),
        "two_short": (f"counted two {many} of change too few", pair(f"{v} = {power - 1}", power - 1)),
        "plus_two": (f"counted one {one} of change too many", pair(f"{v} = {power + 2}", power + 2)),
        "past_last": (f"counted the {many} of change needed from the first row but added them to the last row "
                      f"shown, {v} = 3", pair(f"{v} = {power + 3}", power + 3)),
    }
    # the parent offers no_offset, from_third and half first (two_short when two of them coincide), which
    # leaves the key the greatest of the four. One draw in three offers the one too many instead of no_offset
    # (the key second greatest), one in three offers both mistakes above the key (the key second least), so
    # the greatest value is right in about a third of draws, not two thirds (review of wave 2: options are
    # shuffled text, so a spread of letters alone hid a key that was never in the lower half). Never no_offset
    # with plus_two, nor two_short with past_last, which would make the key their midpoint
    parent = ["no_offset", "from_third", "half", "two_short"]
    over = ["plus_two", "from_third", "two_short", "half"]
    both = ["plus_two", "past_last", "from_third", "half"]
    order = []
    u = rng.random()
    for names in ([over, parent] if u < 1 / 3 else [both, over, parent] if u < 2 / 3 else [parent]):
        seen, order = set(), []
        for nm in names:
            d = pool[nm][1][1][0]
            if d >= 1 and d != m and d not in seen:
                seen.add(d)
                order.append(nm)
        order = order[:3]
        if len(order) == 3 and not _gives_away(m, [m] + [pool[nm][1][1][0] for nm in order]):
            break
    else:
        raise ItemError("the four values would give the key away")
    what = "grows" if sign > 0 else "decreases"
    stem = (f"{_scene(case)} The table shows y, {case.text['y_def']}, for three values of {v}, where {v} is "
            f"{case.text['t_def']}. The value of y {what} at an exponential rate, as shown in the table. At this "
            f"rate, for what value of {v} would y be approximately {shown[-1]}?")
    why = (f"Each row is {_fac(f)} times the row before, and the row at {v} = 1 must be multiplied by "
           f"{_fac(f)} {power} more times to reach about {shown[-1]}, so {v} = {m}.")
    P = {"kind": "nlf_exp_steps_alt2", "mode": "culture", "a": _r(a), "r": _r(r), "sign": sign,
         "target": _r(target), "places": places, "case": case.id}
    return text_item("nlfunc.exp_steps_alt2", "the period an amount is reached", "hard", seed, stem, f"{v} = {m}",
                     sig(m), pick(pool, order), rng, P, why, table=table)


TEMPLATES: dict = {
    "nlfunc.exp_fit_alt1": exp_fit_alt1,
    "nlfunc.interpret_initial_alt3": interpret_initial_alt3,
    "nlfunc.exp_steps_alt2": exp_steps_alt2,
}
