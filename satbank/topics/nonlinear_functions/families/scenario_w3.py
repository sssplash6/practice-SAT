"""Task 3 wave 3 scenario siblings (spec/meeting-2026-12-07/scenarios/WAVE3.md, row W3b). See families/scenario.py
for the pattern and its helpers. Registered through TEMPLATES below (nonlinear_functions/__init__.py merges it).

  nlfunc.exp_evaluate_easy1_alt1  exponential  a printed model evaluated at one stated input (easy). The family's
                                               word problems are exp_evaluate_easy1's; exp_evaluate itself (and
                                               its corrected sibling exp_evaluate_alt1) is bare mathematics
  nlfunc.exp_anchor_alt2          exponential  the value one period in is given; the model's starting value has
                                               to be worked back (hard)
  nlfunc.y_intercept_easy2_alt2   exponential  y = A(a)^x with a unknown: the value at x = 0 as a grid-in (easy).
                                               The parent's multiple-choice frame, the y-intercept of a(b)^x + c,
                                               is bare mathematics that no case carries; it is kept as the
                                               parent makes it, so the sibling serves every slot its parent does
  nlfunc.build_expression_alt1    shape        the other factor of a rectangle's area w(w + d) (medium); the
                                               volume of a box whose length x is d more than its width (hard)

Not carried: nlfunc.build_square (two squares of different sizes; no case is a square object, and calling a
rectangle case square bends it) and nlfunc.exp_offset (a drink cooling toward a room's temperature: no structure
carries an amount that approaches a level other than zero).

Every number is drawn from the case's own ranges. A draw that needs a whole-number value (a count, a key the
parent keeps whole) redraws the case's numbers a few times inside the same case before refusing, so a case with
few whole combinations is not crowded out by one with many.
"""

from __future__ import annotations

import random
import re
from itertools import combinations
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ....scenarios import draw, fill, units
from ..common import MINUS, dec, pair, pick, sig, text_item
from .bb_easy import y_intercept_easy2
from .scenario import PER_PERIOD, _amt, _cap, _case, _fac, _letter, _period, _r, _scene, _when, _when_ok
from .scenario import value_item
from .scenario2_exp import _mid
from .t5_alts import _gives_away, _renamed

__all__ = ["exp_evaluate_easy1_alt1", "exp_anchor_alt2", "y_intercept_easy2_alt2", "build_expression_alt1",
           "TEMPLATES"]

TRIES = 60          # redraws of one case's numbers before the case is refused for this seed
EVAL_W = (4.8, 0.64, 0.56, 2.2)  # exp_evaluate_easy1_alt1: weights of 0..3 wrong answers below the key


# ------------------------------------------------------------------ helpers

def _whole(v) -> bool:
    return Q(v).denominator == 1


def _in_limits(case, name: str, v) -> bool:
    lo, hi = case.limits.get(name, (None, None))
    return (lo is None or Q(str(lo)) <= v) and (hi is None or v <= Q(str(hi)))


def _yd(case) -> str:
    """The case's y_def as a phrase a time phrase can follow: 'the number of X in a year' becomes 'the yearly
    number of X' (no 'in a year 2 years after 2020', no 'in a month ... each month'), and 'that week's episode',
    which has no week to point back to here, becomes 'the week's episode'."""
    yd = case.text["y_def"]
    one = _period(case)[1]
    tail = f" in a {one}"
    if yd.startswith("the ") and yd.endswith(tail) and one in PER_PERIOD:
        yd = f"the {PER_PERIOD[one][0]} {yd[4:-len(tail)]}"
    return yd.replace(f"that {one}'s ", f"the {one}'s ")


def _who(case, text: str) -> str:
    """'the person' in a definition, when the scene's actor is someone named ('an office worker'), becomes that
    actor ('the office worker'), so one person is not called two things."""
    actor = case.actor
    if "the person" not in text or "person" in actor:
        return text
    return text.replace("the person", "the " + re.sub(r"^(a|an|the) ", "", actor))


def _no_first(case) -> bool:
    """A setup that says 'that first survey' without saying earlier that there was a survey is not used."""
    m = re.search(r"\bthat first (\w+)", case.text["setup"])
    return m is None or m.group(1) in case.text["setup"][:m.start()]


def _figures(v) -> int:
    """Significant figures of a printed number: 59,535 has 5, 59,400 has 3 and 10.5 has 3."""
    v, k = abs(Q(v)), 0
    while v.denominator != 1 and k < 12:
        v, k = v * 10, k + 1
    return len(str(int(v)).rstrip("0")) or 1


def _least_round(key, values) -> bool:
    """True when the key has more significant figures than every other option, so a student could pick the
    one 'unround' number without the mathematics."""
    return all(_figures(key) > _figures(v) for v in values if Q(v) != Q(key))


def _rest(case) -> str:
    """'after 2020' from t_def 'the number of years after 2020' (cases that pass _when_ok)."""
    _, _, many = _period(case)
    return case.text["t_def"][len(f"the number of {many} "):]


# ============================================== exp_evaluate_easy1: the model at one input

def _eval_pool(a, b, n: int, r, sign: int, one: str, key) -> list:
    """The parent's named slips in evaluating a · b^n, plus the change read as the amount; only values a page
    can print as a whole number (a count is never a fraction)."""
    way = "added" if sign > 0 else "subtracted"
    simple = f"{way} the same amount, the percent of the starting amount, each {one} instead of compounding"
    pool = [
        Mis("multiplied by the base once regardless of the exponent", a * b),
        Mis(f"raised the base to the power {n - 1} instead of {n}", a * b ** (n - 1)),
        Mis(f"raised the base to the power {n + 1} instead of {n}", a * b ** (n + 1)),
        Mis("multiplied the base by the exponent instead of raising the base to that power", a * b * n),
        Mis(simple, a * (1 + sign * r * n)),
        # the amount lost, for a falling amount only: a rise printed beside the key shares its last digits
        # (6,912 beside 26,912), which points at the key without the mathematics
        Mis("gave the amount lost since the start rather than the amount left", a - key) if sign < 0 else None,
        Mis("raised the coefficient to the power as well as the base",
            (a * b) ** n if (a * b) ** n <= 20 * key else None),
    ]
    return [m for m in pool if m is not None and m.value is not None and Q(m.value) > 0 and _whole(m.value)]


def _sides_of(key, pool: list) -> tuple:
    seen, below, above = {Q(key)}, [], []
    for m in pool:
        v = Q(m.value)
        if v in seen:
            continue
        seen.add(v)
        (below if v < key else above).append(m)
    return below, above


def exp_evaluate_easy1_alt1(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.exp_evaluate_easy1 in scenario-library situations: a printed model, evaluated at one input.

    The key's letter is drawn first (how many wrong answers sit below it) and the case's numbers are redrawn
    until the named slips can fill both sides, so the letters spread evenly over A to D."""
    case = _case(rng, "exponential", case_id, _no_first)
    x = _letter(case)
    sign = case.sign
    one = _period(case)[1]
    inputs = [int(t) for t in case.roles["t"].grid() if 2 <= t <= 5]          # the parent's inputs, 2 to 5
    if not inputs:
        raise ItemError("the case's time range has no input from 2 to 5")
    # the key's letter (how many slips sit below it) is drawn first and the case's numbers are redrawn to make
    # it. A (three slips above the key, none of them rounder than it) is the rare letter, so it is asked for
    # most; a case that cannot make the letter is refused for this seed (a falling amount makes A more often,
    # so falling cases are drawn somewhat more than rising ones)
    want = rng.choices(range(4), weights=EVAL_W)[0]
    for _ in range(TRIES):
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        n = rng.choice(inputs)
        a, r = Q(start), Q(pct) / 100
        b = 1 + sign * r
        key = a * b ** n
        if not (b > 0 and _whole(key) and _in_limits(case, "end", key)):
            continue
        below, above = _sides_of(key, _eval_pool(a, b, n, r, sign, one, key))
        # every set of three slips, with `want` of them below the key, that gives nothing away. The compounded
        # key is often the one value with more figures than the slips (59,535 beside 56,700, 59,400 and
        # 113,400), so a set needs a wrong answer at least as unround
        sets = [m for m in (list(lo) + list(hi) for lo in combinations(below, want)
                            for hi in combinations(above, 3 - want))
                if not _gives_away(key, [key] + [w.value for w in m])
                and not _least_round(key, [key] + [w.value for w in m])]
        if sets:
            picked = rng.choice(sets)
            break
    else:
        raise ItemError("no whole-number value of the model, with its letter's wrong answers, in this case")
    setup = fill(case, "setup", {"start": start, "pct": pct})
    yd, td = _yd(case), case.text["t_def"]
    when = _when(case, n) if _when_ok(case) else f"when {x} = {n}"
    model = f"f({x}) = {_amt(a)}({_fac(b)})^{x}"
    be = "are" if yd.split(",")[0].endswith(" sales") else "is"      # 'the movie's weekly ticket sales'
    stem = (f"{setup} The function f defined by {model} models {yd}, where {x} is {td}. According to the "
            f"model, what {be} {_mid(yd)} {when}?")
    why = (f"{_fac(b)} raised to the power {n} is {dec(b ** n)}, so the model gives {_amt(a)} · "
           f"{dec(b ** n)} = {_amt(key)}.")
    P = {"kind": "nlf_exp_evaluate_easy1_alt1", "a": _r(a), "base": _r(b), "x0": _r(n), "case": case.id}
    return value_item("nlfunc.exp_evaluate_easy1_alt1", "evaluating an exponential model", "easy", seed,
                      stem, key, picked, rng, P, why, signed=False)


# ============================================== exp_anchor: the value given is not the start

def exp_anchor_alt2(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.exp_anchor in scenario-library situations: the value one period in, worked back to the start.

    The three wrong answers always make a two-by-two grid with the key (two starting values, two factors), so
    no option is the one the others share their parts with."""
    case = _case(rng, "exponential", case_id, _when_ok)
    x = _letter(case)
    if x == "y":
        raise ItemError("the case's time letter is the model's output letter")
    sign = case.sign
    _, one, _ = _period(case)
    # the case's drawn amount is either the value one period in, with the start worked back from it (as the
    # parent draws it), or the start itself, carried one period on when that value is at least as round as the
    # start (so the key's start is not made the rounder number more often); the start is still often the
    # rounder number (82,000 / 1.025 = 80,000), see the wrong start below
    for _ in range(TRIES):
        drawn, pct = Q(draw(rng, case, "start")), draw(rng, case, "pct")
        r = Q(pct) / 100
        f = 1 + sign * r
        if not (f > 0 and r < 1):
            continue
        if rng.random() < 0.5:
            v, a = drawn, drawn / f
        else:
            a, v = drawn, drawn * f
            if not (_whole(v) and _figures(v) <= _figures(a) and _in_limits(case, "end", v)):
                continue
        if _whole(a) and a > 0 and v != a:
            break
    else:
        raise ItemError("no whole-number starting value in this case's ranges")
    flip = 1 - sign * r                 # the percent applied the other way
    w = v * flip                        # the percent taken off (or put back on) the later value
    A, V = _amt(a), _amt(v)

    def eq(head, base) -> str:
        return f"y = {_amt(head)}({_fac(base)})^{x}"

    way = "growth" if sign > 0 else "decay"
    if sign > 0:
        off = "took the percent off the value one year in instead of dividing it by the growth factor"
        turn = "subtracted the percent from 1 instead of adding it"
    else:
        off = "added the percent to the value one year in instead of dividing it by the decay factor"
        turn = "added the percent to 1 instead of subtracting it"
    off = off.replace("one year", f"one {one}")
    coefs = {"later": (v, "used the value one {one} in as the starting value".format(one=one))}
    if _whole(w) and w > 0 and w != a:
        coefs["off"] = (w, off)
    factors = {"raw": (r, "used the percent itself as the factor"), "flip": (flip, turn)}
    # the key's start is often rounder than a wrong start (80,000 beside 79,950); where one wrong start is at
    # least as round as the key's, it is the one shown, so "pick the rounder start" does not find the key
    names = sorted(coefs)
    c_name = rng.choice([k for k in names if _figures(coefs[k][0]) <= _figures(a)] or names)
    g_name = rng.choice(sorted(factors))
    c, c_why = coefs[c_name]
    g, g_why = factors[g_name]
    if g == f or c == a or g <= 0:
        raise ItemError("a wrong answer would repeat the key")
    pool = {
        "coef": (c_why, pair(eq(c, f), c, f)),
        "factor": (g_why, pair(eq(a, g), a, g)),
        "both": (f"{c_why}, and {g_why}", pair(eq(c, g), c, g)),
    }
    key = eq(a, f)
    rest = _who(case, _rest(case))
    yd = _who(case, _yd(case))
    change = "increase" if sign > 0 else "decrease"
    per = units.qty(pct, "percent")
    # 'a 4% increase each year in <y_def>, with a value of': no verb to agree with a plural y_def ('ticket
    # sales'), no tense to clash with the t_def's, and the comma closes an open aside (', in dollars')
    stem = (f"{_scene(case)} A model predicts {units.an(per)} {per} {change} each {one} in {yd}, with a value "
            f"of {units.qty(v, case.roles['start'].unit)} one {one} {rest}. Which equation gives y, {yd}, in "
            f"terms of {x}, {_who(case, case.text['t_def'])}, according to this model?")
    why = (f"A change of {units.qty(pct, 'percent')} each {one} multiplies by {_fac(f)}, so the value at {x} = 0 "
           f"was {V}/{_fac(f)} = {A}, and the {way} model is {key}.")
    P = {"kind": "nlf_exp_anchor_alt2", "v": _r(v), "factor": _r(f), "case": case.id}
    return text_item("nlfunc.exp_anchor_alt2", "working an exponential back to its start", "hard", seed,
                     stem, key, sig(a, f), pick(pool, ["coef", "factor", "both"]), rng, P, why)


# ============================================== y_intercept_easy2: the value at x = 0

def y_intercept_easy2_alt2(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.y_intercept_easy2: the starting value of y = A(a)^x in a scenario-library situation (a grid-in),
    or the parent's own y-intercept of a(b)^x + c (multiple choice, bare mathematics)."""
    mode = mode or rng.choice(["expo_shift", "initial"])
    if mode != "initial":
        # the parent's frame offers the base, the constant and the coefficient: all three printed in the rule,
        # so the key a + c is the one option a student cannot find on the page. Its fourth slip (the
        # coefficient times the base, plus c) is computed too, so it is always one of the three here
        wrongs = ["times_base"] + rng.sample(["base", "constant", "coef"], 3)
        item = _renamed(y_intercept_easy2(rng, seed, mode="expo_shift", wrongs=wrongs),
                        "nlfunc.y_intercept_easy2_alt2")
        # the parent prints a negative coefficient in parentheses, (−4)(4)^x; the SAT prints −4(4)^x
        item.stem = re.sub(rf"= \(({MINUS}\d+)\)\(", r"= \1(", item.stem)
        return item
    # a grid-in holds at most five characters
    case = _case(rng, "exponential", case_id, lambda c: Q(str(c.roles["start"].hi)) < 100000)
    start = draw(rng, case, "start")
    a = Q(start)
    A = _amt(a)
    yd, td = _who(case, case.text["y_def"]), _who(case, case.text["t_def"])
    stem = (f"{_scene(case)} The equation y = {A}(a)^x, where a is a positive constant, models y, {yd}, where "
            f"x is {td}. According to the equation, what is the value of y when x = 0?")
    P = {"kind": "nlf_y_intercept_easy2_alt2", "mode": "initial", "a": _r(a), "case": case.id}
    return value_item("nlfunc.y_intercept_easy2_alt2", "a starting value from a model", "easy", seed, stem, a,
                      [Mis("gave the value of a^0 alone", Q(1))], rng, P,
                      f"At x = 0, a^0 = 1 for any positive a, so y = {A}.", fmt="spr")


# ============================================== build_expression: an area or a volume as an expression

def _depth_word(case) -> str:
    s = case.text["setup"]
    return "depth" if ("{height} deep" in s or "depth of {height}" in s) else "height"


def _each(case) -> str:
    """The object as the stem names it: 'one poster', 'the rug' or 'the room's floor' after a scene of posters,
    rugs or rooms becomes 'each poster', 'each rug' or 'each room's floor', and 'the water in the channel' after
    a scene of channels 'the water in each channel' (never a plural scene, then one of them as 'the'). Only a
    head noun counts: 'the vehicle deck' of a ferry that carries vehicles stays as it is."""
    what = case.text["what"]
    if what.startswith("one "):
        return "each " + what[4:]
    scene = f"{case.actor} {case.scene}".lower()
    for m in re.finditer(r"\bthe ((?:[a-z-]+ )*?)([a-z-]+)(?:'s\b|(?= (?:in|of|for|on)\b)|$)", what):
        head = m.group(2)
        if re.search(rf"\b{re.escape(head)}e?s\b", scene):
            return what[:m.start()] + "each " + what[m.start() + 4:]
    return what


def _sides(rng, case, need_height: bool):
    for _ in range(TRIES):
        length, width = Q(draw(rng, case, "length")), Q(draw(rng, case, "width"))
        h = Q(draw(rng, case, "height")) if need_height else Q(1)
        d = length - width
        if d > 0 and _whole(d) and _whole(h):
            return length, width, h, d
    raise ItemError("no whole-number difference of length and width in this case's ranges")


def build_expression_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.build_expression's two situations in scenario-library objects: the other factor of an area
    w(w + d) (medium), and a box's volume in terms of its length (hard)."""
    mode = mode or rng.choice(["length", "volume"])
    shape = "rectangle" if mode == "length" else "rectangular prism"
    case = _case(rng, "shape", case_id, lambda c: c.extra.get("shape") == shape)
    unit = case.roles["length"].unit
    many = units.unit(unit).many
    what = _each(case)

    if mode == "length":
        _, _, _, d = _sides(rng, case, False)
        D = _amt(d)
        key = f"w + {D}"
        pool = {
            "width": ("gave the width, which the expression already names", pair("w", "w")),
            "offset": ("gave the number added to the width rather than the length", pair(D, "d")),
            "area": ("gave the area rather than one of its factors", pair(f"w(w + {D})", "area")),
            "doubled": ("doubled the width instead of adding the offset", pair(f"2w + {D}", "2w+d")),
        }
        order = ["width", "offset", "area", "doubled"]
        rng.shuffle(order)
        stem = (f"{_scene(case)} {_cap(what)} is a rectangle. Its area A, in square {many}, can be represented "
                f"by the expression w(w + {D}), where w is its width, in {many}. Which expression represents the "
                f"length, in {many}, of {what}?")
        why = f"The area is width × length, and the expression is w times (w + {D}), so the length is w + {D}."
        P = {"kind": "nlf_build_expression_alt1", "mode": mode, "d": _r(d), "case": case.id}
        return text_item("nlfunc.build_expression_alt1", "naming a factor of an area", "medium", seed, stem,
                         key, sig("w+d"), pick(pool, order), rng, P, why)

    _, _, h, d = _sides(rng, case, True)
    H, D = _amt(h), _amt(d)
    hw = _depth_word(case)
    key = f"V(x) = {H}x(x {MINUS} {D})"
    pool = {
        "plus": ("added the offset to the length instead of subtracting it",
                 pair(f"V(x) = {H}x(x + {D})", h, d, "plus")),
        "height_factor": (f"used x + {H}, the length plus the {hw}, as a factor instead of multiplying by the "
                          f"{hw}, {H}", pair(f"V(x) = x(x + {H})(x {MINUS} {D})", h, d, "factor_minus")),
        "both": (f"used x + {H} as a factor instead of multiplying by the {hw}, and added the offset to the "
                 f"length instead of subtracting it", pair(f"V(x) = x(x + {H})(x + {D})", h, d, "factor_plus")),
        "no_height": (f"left the {hw} out altogether", pair(f"V(x) = x(x {MINUS} {D})", 1, d, "none")),
    }
    order = ["plus", "height_factor", "both", "no_height"]
    rng.shuffle(order)
    stem = (f"{_scene(case)} {_cap(what)} is shaped like a right rectangular prism with a {hw} of "
            f"{units.qty(h, unit)}. Its length is x {many}, which is {units.qty(d, unit)} more than "
            f"its width. Which function V gives the volume, in cubic {many}, of {what} in terms of its length?")
    why = f"The width is x {MINUS} {D}, so the volume is {H} · x · (x {MINUS} {D})."
    P = {"kind": "nlf_build_expression_alt1", "mode": mode, "h": _r(h), "d": _r(d), "case": case.id}
    return text_item("nlfunc.build_expression_alt1", "a volume written as a function", "hard", seed, stem,
                     key, sig(h, d, "minus"), pick(pool, order), rng, P, why)


TEMPLATES = {
    "nlfunc.exp_evaluate_easy1_alt1": exp_evaluate_easy1_alt1,
    "nlfunc.exp_anchor_alt2": exp_anchor_alt2,
    "nlfunc.y_intercept_easy2_alt2": y_intercept_easy2_alt2,
    "nlfunc.build_expression_alt1": build_expression_alt1,
}
