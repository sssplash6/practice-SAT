"""Scenario-driven siblings, wave 3 (task 3 of spec/meeting-2026-12-07/TASKS.md, scenarios/WAVE3.md, row W3e).

Each keeps its parent's mathematics, difficulty labels, formats and named wrong answers, and takes its situation
from the shared scenario library (satbank/scenarios), one case per seed, as the pattern in scenario.py does. The
few helpers shared with scenario_t1.py and scenario_t1b.py are copied here, not imported, so the files can be
reviewed (and fixed) apart.

  le2.table_context_standard_alt2  initial_rate  a table of a growing amount, to mx − y = −b in the situation's
                                                 own letters (medium MCQ). Parent bb.py (Bluebook t6.m2.19).
  le2.context_substitute_alt2      two_item      no equation printed: the two unit values, the total and one
                                                 count given, the other count asked (medium MCQ and grid-in, as
                                                 the parent's counts frames: official 1.18, 1.27, 2.2). Parent
                                                 solve.py, which serves as its corrected sibling
                                                 le2.context_substitute_alt1 (traps.py); the wrong answers are
                                                 that sibling's names for its counts frames.
  le2.model_standard_alt1          two_item      two unit values and a total as ax + by = c (easy MCQ, the
                                                 parent's per-unit frames: official 1.8, 1.15, Bluebook
                                                 t8.m2.9). Parent model.py; the parent's named pool.

Every case is picked with `pick(rng, structure, upto=WAVE, where=...)`, the narrowing reads case fields only, every
number is drawn from the case's own ranges, and params carry `case` plus every number the audit needs.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis, gridin_mistakes
from ....scenarios import draw, fill, pick, units
from ..common import MINUS, choose, dec, ex, numtext, q, sig, std_text, text_item

__all__ = ["table_context_standard_alt2", "context_substitute_alt2", "model_standard_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ helpers (copied, see the docstring)

def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _case(rng, structure, ok, case_id):
    return pick(rng, structure, upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _in_limits(case, name, v) -> bool:
    lo, hi = case.limits.get(name, (0, 10 ** 9))
    return Q(str(lo)) <= v <= Q(str(hi))


def _whole(rng, case, role, least=Q(0)) -> Q:
    """A whole-number value from the role's own range (the parent's tables use whole rates and inputs)."""
    grid = [v for v in case.roles[role].grid() if v.denominator == 1 and v > least]
    if not grid:
        raise ItemError(f"{case.id}: {role} has no whole-number value")
    return grid[rng.randrange(len(grid))]


# a letter that reads as another quantity's unit symbol (g for grams beside a count of gifts) is replaced
_SYMBOL = {"gram": "g", "meter": "m", "second": "s", "hour": "h", "liter": "l", "kilogram": "k"}


def _two_letters(X, Y, own, others):
    """The case's two letters, unless they read as the axes swapped, as a word, as a digit, or as a unit symbol of
    another quantity on the page; then x and y."""
    if not (len(X) == 1 and len(Y) == 1 and X.isalpha() and Y.isalpha() and X != Y) or \
            {X, Y} & {"a", "i", "I", "l", "o", "O"}:
        return "x", "y"
    if X == "y" or Y == "x" or X.lower() == Y.lower():
        return "x", "y"
    syms = {_SYMBOL.get(u) for u in others}
    for letter, unit in ((X, own[0]), (Y, own[1])):
        if letter != _SYMBOL.get(unit) and letter in syms:
            return "x", "y"
    return X, Y


def _unit_words(unit: str, label: str) -> str:
    """' (hours)', ' (dollars)'; nothing for a bare count, or when the label already names the unit ('Days')."""
    if unit == "count":
        return ""
    u = units.unit(unit)
    if re.search(rf"\b({re.escape(u.one)}|{re.escape(u.many)})\b", label.lower()):
        return ""
    return f" ({u.many})"


_TIME_WORDS = ("night", "day", "week", "weekend", "month", "morning", "evening", "afternoon", "year", "season")


def _self_contained(case) -> bool:
    """The definitions say 'that night' only if the setup names the night (scenario_t1.py, blind solve)."""
    for d_ in (case.text["a_def"], case.text["b_def"]):
        for w in re.findall(r"\bthat (\w+)", d_):
            if w in _TIME_WORDS and w not in case.text["setup"].lower():
                return False
    return True


def _of(meas: str) -> str:
    """'the price of each ticket' but 'the fee for each license' (reviewer)."""
    return "for" if meas.split()[-1] in ("fee", "charge", "toll", "rate") else "of"


def _ti_ok(case) -> bool:
    """Both items in one printable unit, a measure that reads 'the <measure> of each <item>', and definitions that
    are counts ('the number of ...')."""
    ua, ub = case.roles["price_a"].unit, case.roles["price_b"].unit
    m = case.text.get("measure", "")
    return (ua == ub and ua not in ("count", "percent") and bool(m) and not m.startswith("number")
            and m.split()[-1] != "value"     # a coin's "value" needs a collector's framing (blind solve)
            and case.text["a_def"].startswith("the number of ") and case.text["b_def"].startswith("the number of ")
            and _self_contained(case))


def _each(case, side, v) -> str:
    """'The price of each carton of eggs is $4.25.' (the unit from the case, through units.qty)."""
    one = case.text["a_one" if side == "a" else "b_one"]
    m = case.text["measure"]
    if m == "number of points":
        return f"Each {one} is worth {units.number(v)} {'point' if v == 1 else 'points'}."
    if m == "number of calories":
        return f"Each {one} contains {units.qty(v, case.roles['price_a'].unit)}."
    return f"The {m} {_of(m)} each {one} is {units.qty(v, case.roles['price_a'].unit)}."


# ================================================== le2.table_context_standard_alt2

# definitions that point back at something only the setup says; this stem does not print the setup (it holds the
# numbers the table is for), so they would hang
_DANGLING = re.compile(r"\b(since then|from now|since the break|first night|second day|that day|tonight|"
                       r"the shift change|the test|the permit|the plan)\b")

# the printed opening ('<actor> <scene>') of a charge must name its fixed part as well as its rate (blind solve:
# "a translator charges by the page" over a table with a fixed charge in it); the last three name it in other
# words (rents clubs, delivers the sofa, tunes the skis)
_FIXED_NAMED = re.compile(r"\b(plus|fee|deposit|bonus|charge|rents clubs|delivers a rented|tunes)\b")


def _tab_ok(case) -> bool:
    """A growing amount in one unit (y = b + mx, the parent's tables), whole rates above 1, a whole starting
    amount, at least three whole inputs, and definitions that stand without the setup."""
    r = case.roles
    defs = case.text["x_def"] + " " + case.text["y_def"]
    return (case.sign == 1 and r["fixed"].unit == r["rate"].unit and r["x"].lo is not None
            and "{" not in defs and not _DANGLING.search(defs)
            and any(v.denominator == 1 and v > 1 for v in r["rate"].grid())
            and any(v.denominator == 1 and v > 0 for v in r["fixed"].grid())
            and sum(1 for v in r["x"].grid() if v.denominator == 1) >= 3
            and r["x"].label and r["y"].label
            and (r["y"].unit != "dollar" or bool(_FIXED_NAMED.search(case.scene))))


def table_context_standard_alt2(rng: random.Random, seed: int, *, case_id=None, m=None, b=None, xs=None,
                                ask=None) -> Item:
    """A situation table whose rule is printed as mx − y = −b in its own letters."""
    case = _case(rng, "initial_rate", _tab_ok, case_id)
    M = Q(m) if m is not None else _whole(rng, case, "rate", Q(1))
    Bv = Q(b) if b is not None else _whole(rng, case, "fixed")
    if xs is not None:
        XS = [Q(x) for x in xs]
    else:
        grid = [v for v in case.roles["x"].grid() if v.denominator == 1 and v > 0]
        XS = sorted(rng.sample(grid, 3))
    if M <= 1 or Bv <= 0 or M == Bv or len(set(XS)) != 3:
        raise ItemError("the rule must slope, start above zero and show three rows")
    YS = [M * x + Bv for x in XS]
    if not all(_in_limits(case, "y", y) for y in YS):
        raise ItemError("a total is outside what this situation allows")
    rx, ry = case.roles["x"], case.roles["y"]
    u, v = _two_letters(rx.letter, ry.letter, (rx.unit, ry.unit), (case.roles["fixed"].unit,))
    head = [f"{_cap(rx.label)}, {u}{_unit_words(rx.unit, rx.label)}",
            f"{_cap(ry.label)}, {v}{_unit_words(ry.unit, ry.label)}"]
    table = [head] + [[numtext(x), numtext(y)] for x, y in zip(XS, YS)]

    def std(c_, first, second, tag):
        return (std_text(M, -1, c_, first, second), sig(tag, M, c_))
    key, ks = std(-Bv, u, v, "std")
    wrong = [Mis("changed the sign of the constant term when moving it across", std(Bv, u, v, "std")),
             Mis("attached the rate to the wrong letter", std(-Bv, v, u, "swap")),
             Mis("attached the rate to the wrong letter and changed the sign of the constant",
                 std(Bv, v, u, "swap")),
             Mis("used the first row's output as the constant term", std(-YS[0], u, v, "std"))]
    ask = ask or rng.choice(["between", "relates"])
    q_ = (f"Which equation represents the linear relationship between {u} and {v}?" if ask == "between"
          else f"Which of the following equations relates {u} and {v}?")
    stem = (f"{_cap(case.actor)} {case.scene}. The table shows the linear relationship between "
            f"{case.text['x_def']}, {u}, and {case.text['y_def']}, {v}. {q_}")
    one = units.unit(rx.unit).one if rx.unit != "count" else "unit"
    why = (f"Each extra {one} adds {numtext(M)}, and running back to {u} = 0 leaves {numtext(Bv)}, so {v} = "
           f"{numtext(M)}{u} + {numtext(Bv)}; moving {v} and the {numtext(Bv)} across gives the equation.")
    P = {"kind": "le2_table_std_alt2", "xs": [_r(x) for x in XS], "ys": [_r(y) for y in YS], "case": case.id}
    return text_item("le2.table_context_standard_alt2", "an equation from a table", "medium", seed, stem, key, ks,
                     wrong, rng, P, why, table=table)


# ================================================== le2.context_substitute_alt2

def _price(rng, case, role) -> Q:
    """A unit value from the case's range, whole when the range holds at least three whole values (the parent's
    counts frames use whole rates: boxes of 2 to 12 pounds, snails at $2 to $14)."""
    whole = [v for v in case.roles[role].grid() if v.denominator == 1 and v > 0]
    if len(whole) >= 3:
        return whole[rng.randrange(len(whole))]
    return draw(rng, case, role)


def _exactly(key, mistakes, rng, below_n):
    """Three named mistakes, exactly `below_n` of them below the key (options print ascending, so that is the
    key's letter), none of them the key, a repeat, zero or fifty times off; None if this pool cannot."""
    seen, below, above = {float(key)}, [], []
    for m in mistakes:
        v = float(m.value)
        if any(abs(v - o) < 1e-9 for o in seen) or v <= 0 or not float(key) / 50 < v < float(key) * 50:
            continue
        seen.add(v)
        (below if v < float(key) else above).append(m)
    if len(below) < below_n or len(above) < 3 - below_n:
        return None
    return rng.sample(below, below_n) + rng.sample(above, 3 - below_n)


def context_substitute_alt2(rng: random.Random, seed: int, *, case_id=None, fmt=None, ask=None) -> Item:
    """No equation is printed: the two unit values, the total and one count are, and the other count is asked."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    # the key's letter is drawn first and the numbers are drawn again (within this case and format) until the
    # named mistakes can put it there: few slips land below a count, so letting the numbers decide would leave the
    # key at A or B (named mistakes on both sides of the key, never a filler, options ascending)
    below_n = rng.randrange(4)
    err = None
    for _ in range(40):
        try:
            return _context_once(rng, seed, case, fmt, ask, below_n)
        except ItemError as e:
            err = e
    raise err


_PRESENT_TOTAL = re.compile(r"\b(weigh|weighs|have|has|is|are|contain|contains)\b")


def _context_once(rng, seed, case, fmt, ask, below_n) -> Item:
    A, B = _price(rng, case, "price_a"), _price(rng, case, "price_b")
    if A <= 0 or B <= A:
        raise ItemError("the a item is the cheaper one")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    if NA == NB:
        raise ItemError("the two counts must differ")
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    # the asked count is the larger of the two in three draws of four: the stated count is then a named mistake
    # below the key, which a count-sized key otherwise rarely has
    larger = "b" if NB > NA else "a"
    ask = ask or (larger if rng.random() < 0.75 else ("a" if larger == "b" else "b"))
    t = case.text
    if ask == "a":
        key, g, ca, ck, adef, kdef, aone, kone = Q(NA), Q(NB), A, B, t["a_def"], t["b_def"], t["a_one"], t["b_one"]
    else:
        key, g, ca, ck, adef, kdef, aone, kone = Q(NB), Q(NA), B, A, t["b_def"], t["a_def"], t["b_one"], t["a_one"]
    meas = t["measure"]
    part, left = ck * g, C - ck * g
    known = kdef[len("the number of "):]
    mcq = fmt == "mcq"
    cands = [(f"gave the number of {known}, which the question already states", g),
             (f"gave the {meas} {_of(meas)} one {aone} rather than how many there were", ca if mcq else None),
             (f"gave the {meas} {_of(meas)} one {kone}", ck if mcq else None),
             ("took the other kind off the total but never divided", left),
             ("subtracted the number of the other kind rather than what they account for", (C - g) / ca),
             ("divided the total by the value of the kind asked about without taking off the other kind", C / ca),
             ("gave what the other kind accounts for in total rather than how many of the kind asked about there "
              "are", part),
             ("took the number of the other kind off the total instead of what they account for, and never "
              "divided", C - g),
             # below the key as often as above it: the remainder divided by the other kind's value, the stated
             # count put in for the wrong letter, the total shared out as if the two counts were equal, and the
             # other kind's share divided by the asked kind's value
             ("divided what was left by the value of the other kind instead of the kind asked about", left / ck),
             ("put the stated number in for the wrong letter and solved for the other one", (C - ca * g) / ck),
             ("divided the total by the two values added together, as though the two counts were equal",
              C / (ca + ck) if mcq else None),
             ("divided what the other kind accounts for by the value of the kind asked about", part / ca)]
    seen, values = {key}, [q(v) for _, v in cands if v is not None]
    mistakes = []
    for reason, v in cands:
        if v is None:
            continue
        v = q(v)
        # a count: a wrong count that is not whole is no slip a student makes; a grid-in value two routes give
        # cannot say which route was taken
        if v in seen or v.denominator != 1 or v <= 0 or (not mcq and values.count(v) > 1):
            continue
        # a printed choice is a count of the asked kind: one whose value alone would pass the total is no count
        # the page allows (blind solve: no impossible values), so it is not offered; a grid-in still names it
        if mcq and v * ca > C:
            continue
        seen.add(v)
        mistakes.append(Mis(reason, ex(v)))
    unit = case.roles["price_a"].unit
    # a total told in the present ("The cartons on the pallet weigh a total of 340 pounds") keeps the question in
    # the present (reviewer: the tense agrees)
    be = "is" if _PRESENT_TOTAL.search(t["total_def"]) else "was"
    stem = (f"{fill(case, 'setup')} {_each(case, 'a', A)} {_each(case, 'b', B)} "
            f"{fill(case, 'total_def', {'total': C})} If {kdef} {be} {numtext(g)}, what {be} {adef}?")
    why = (f"The {numtext(g)} {known} account for {units.qty(part, unit)} of the {units.qty(C, unit)}, which leaves "
           f"{units.qty(left, unit)} for the other kind at {units.qty(ca, unit)} each: {numtext(key)}.")
    P = {"kind": "le2_context_alt2", "shape": "counts", "ask": ask, "a": _r(ca), "b": _r(ck), "c": _r(C),
         "given": _r(g), "case": case.id}
    keyx = ex(key)
    if not mcq:
        if len(keyx.gridin()) > 6:
            raise ItemError("the answer does not fit a grid-in")
        return Item("le2.context_substitute_alt2", "writing and solving an equation", "medium", seed, stem, "spr",
                    keyx, keyx.gridin(), why, params=P, spr_mistakes=gridin_mistakes(keyx, mistakes))
    # the stem prints the stated count and the two unit values; if all three wrong options were those, the key
    # would be the one number on the page the stem does not print, so at least one wrong option is worked out
    printed = {q(g), q(ca), q(ck)}
    for _ in range(12):
        picked = _exactly(key, mistakes, rng, below_n)
        if picked is None:
            raise ItemError("these numbers cannot put the key at the letter drawn")
        vals = [q(m_.value.coef) for m_ in picked]
        # nor may the key sit far from three wrong options bunched together (19, 20, 21 and 60): the trap audit's
        # outlier signal, with a margin (reviewer)
        apart = min(abs(key - v) for v in vals) >= 2 * (max(vals) - min(vals))
        if any(v not in printed for v in vals) and not apart:
            break
    else:
        raise ItemError("every three wrong options the pool allows are numbers the stem prints or leave the key "
                        "standing apart")
    choices, latex, reasons, letter = choose(keyx, picked, rng, signed=True, fillers="shift", named_only=True,
                                             fmt_value=lambda x: numtext(q(x)))
    return Item("le2.context_substitute_alt2", "writing and solving an equation", "medium", seed, stem, "mcq",
                keyx, letter, why, choices, reasons, latex, params=P)


# ================================================== le2.model_standard_alt1

def _round_to(v, places: int) -> Q:
    """The value a student would write after rounding to `places` decimals (copied from model.py)."""
    v = q(v)
    scale = 10 ** places
    n = (abs(v) * scale + Q(1, 2)).__floor__()
    return Q(-n if v < 0 else n, scale)


def _ms_ok(case) -> bool:
    """The parent's per-unit frames: two unit values in one unit (minutes, dollars, points), a total, and two
    counts named 'the number of ...'."""
    ua, ub = case.roles["price_a"].unit, case.roles["price_b"].unit
    m = case.text.get("measure", "")
    return (ua == ub and ua != "percent" and bool(m) and m.split()[-1] != "value"
            and (not m.startswith("number") or m in ("number of points", "number of calories"))
            and case.text["a_def"].startswith("the number of ") and case.text["b_def"].startswith("the number of ")
            and _self_contained(case))


# the parent's orders of its named pool, by frame: decimals (frames 0 and 2), a pass bought by the month
# (frame 1, money), whole points (frame 3)
MS_ORDERS = {"dec": [["swap", "count", "divide", "sub", "swapsub"], ["swapsub", "sub", "swap", "count"],
                     ["swap", "count", "sumrates", "sub", "swapsub"]],
             "whole": [["swap", "count", "sub", "swapsub"], ["swapsub", "sub", "swap", "count"]],
             "points": [["prod", "sumscale", "swap", "count"]]}


def model_standard_alt1(rng: random.Random, seed: int, *, case_id=None, wrongs=None, ask=None) -> Item:
    """A context, and the equation ax + by = c that records it."""
    case = _case(rng, "two_item", _ms_ok, case_id)
    A, B = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    if A <= 0 or B <= A:
        raise ItemError("the second value is the larger")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    unit = case.roles["price_a"].unit
    ra, rb = case.roles["n_a"], case.roles["n_b"]
    xv, yv = _two_letters(ra.letter, rb.letter, ("count", "count"), (unit,))
    decimal = any(v.denominator != 1 for v in (A, B, C))
    money = unit == "dollar"
    frame = "points" if case.text["measure"] == "number of points" else ("dec" if decimal else "whole")
    places = 2 if decimal else None

    def n_(v) -> str:
        """A printed number: dollars with cents to the cent, anything else as short as it is (5.50, 14, 4.5)."""
        v = q(v)
        if v.denominator == 1:
            return numtext(v)
        return dec(v, 2) if money else dec(v)

    def term(c_, var) -> str:
        return var if c_ == 1 else f"{n_(c_)}{var}"

    def std_opt(u_, v_, w=None):
        w = C if w is None else w
        u_, v_ = q(u_), q(v_)
        left = f"{term(u_, xv)} {'+' if v_ > 0 else MINUS} {term(abs(v_), yv)}"
        return (f"{left} = {n_(w)}", sig("std", u_, v_, w))
    key, ks = std_opt(A, B)
    pool = {"swap": Mis("swapped the two rates", std_opt(B, A)),
            "count": Mis("counted the items instead of what each one is worth", std_opt(1, 1)),
            "sub": Mis("subtracted the second amount instead of adding it", std_opt(A, -B)),
            "swapsub": Mis("swapped the two rates and subtracted one amount from the other", std_opt(B, -A))}
    if frame == "dec" and max(C / A, C / B) <= 200:
        u_, v_ = _round_to(C / A, places), _round_to(C / B, places)
        if u_ > 0 and v_ > 0:
            pool["divide"] = Mis("divided the total by each rate, which is how many of one kind alone would fill "
                                 "it rather than how the two shares add up", std_opt(u_, v_))
    if frame == "dec":
        # the parent's name says prices; a weight or a mass says what it adds (reviewer)
        meas = case.text["measure"]
        what = ("prices" if money else meas[len("number of "):] if meas.startswith("number of ")
                else meas + ("es" if meas.endswith("s") else "s"))
        pool["sumrates"] = Mis(f"added the two {what} on the right and counted the items on the left",
                               (f"{xv} + {yv} = {n_(B)} + {n_(A)}",
                                sig("sumrates", B, A)))
    if frame == "points":
        k = A + B
        pool["prod"] = Mis(f"added the two point values, {numtext(A)} + {numtext(B)}, and multiplied the two counts "
                           f"together", (f"{numtext(k)}{xv}{yv} = {numtext(C)}", sig("prod", k, C)))
        pool["sumscale"] = Mis("added the two point values and gave every item the sum",
                               (f"{numtext(k)}({xv} + {yv}) = {numtext(C)}", sig("sumscale", k, C)))
    order = wrongs or rng.choice(MS_ORDERS[frame])
    wrong = [pool[nm] for nm in order if nm in pool] + [m_ for nm, m_ in pool.items() if nm not in order]
    ask = ask or rng.choice(["where", "if"])
    t = case.text
    if ask == "where":
        q_ = (f"Which equation represents this situation, where {xv} represents {t['a_def']} and {yv} represents "
              f"{t['b_def']}?")
    else:
        q_ = (f"If {xv} represents {t['a_def']} and {yv} represents {t['b_def']}, which of the following equations "
              f"best represents the relationship between {xv} and {yv}?")
    stem = f"{fill(case, 'setup')} {_each(case, 'a', A)} {_each(case, 'b', B)} {fill(case, 'total_def', {'total': C})} {q_}"
    why = (f"Each {t['a_one']} gives {n_(A)}, so {xv} of them give {term(A, xv)}, and {yv} of the other kind "
           f"give {term(B, yv)}; the two add to the {n_(C)}.")
    P = {"kind": "le2_model_alt1", "shape": "per_unit", "a": _r(A), "b": _r(B), "c": _r(C), "case": case.id}
    return text_item("le2.model_standard_alt1", "an equation for a situation", "easy", seed, stem, key, ks, wrong,
                     rng, P, why)
