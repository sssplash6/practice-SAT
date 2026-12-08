"""Scenario-driven siblings, group T1 of task 3 (spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md).

Each keeps its parent's mathematics, frames, difficulty labels and named wrong answers, and takes its situation
from the shared scenario library (satbank/scenarios), one case per seed, as the pattern in scenario.py does.

  le2.graph_combinations_alt1      two_item      what one total gives, read off a drawn line or points (easy,
                                                 medium, hard MCQ; hard grid-in). Parent: graphs.py
  le2.graph_budget_equation_alt2   two_item      the equation behind a drawn total line (medium MCQ). Parent: bb.py
  le2.interpret_coefficient_alt1   two_item      what a coefficient means (easy and medium MCQ; medium grid-in).
                                                 Parent: interpret.py (its township frame has no two_item reading
                                                 and is left out; its medium MCQ slot is served by the meaning frame)
  le2.model_rates_alt2             two_item      two unit values and a total as an equation (easy MCQ). Parent: bb.py
  le2.graph_unit_mass_alt2         two_item      one item's value, estimated off a total line (hard MCQ). Parent: bb.py
  le2.rate_plus_fixed_alt2         initial_rate  a rate times a count plus a fixed amount (easy MCQ). Parent: bb.py
  le2.mixture_solve_alt2           ratio_mix     how much of a stronger mix to add (hard grid-in). Parent: solve.py
  le2.model_percent_alt2           ratio_mix     the equation for blending two strengths (easy MCQ; the parent's
                                                 mixture frame). Parent: model.py

Every case is picked with `pick(rng, structure, upto=WAVE, where=...)`, the narrowing reads case fields only, every
number is drawn from the case's own ranges, and params carry `case` plus every number the audit needs.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q
from math import gcd

from ....item import Item, ItemError, Mis, gridin_mistakes
from ....plot import _ticks, chart_series, line_graph, scatter
from ....scenarios import draw, fill, pick, units
from ..common import MINUS, choose, coef_text, dec, ex, lin_text, numtext, q, sig, std_text, text_item

__all__ = ["graph_combinations_alt1", "graph_budget_equation_alt2", "interpret_coefficient_alt1",
           "model_rates_alt2", "graph_unit_mass_alt2", "rate_plus_fixed_alt2", "mixture_solve_alt2",
           "model_percent_alt2"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ------------------------------------------------------------------ helpers

def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _case(rng, structure, ok, case_id):
    return pick(rng, structure, upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))


def _bare(phrase: str) -> str:
    """'the lemonade' -> 'lemonade', 'the number of jars sold' -> 'number of jars sold'."""
    for art in ("the ", "a ", "an "):
        if phrase.lower().startswith(art):
            return phrase[len(art):]
    return phrase


def _of(meas: str) -> str:
    """'the price of each ticket' but 'the fee for each license', 'the charge for each cleaning' (reviewer)."""
    return "for" if meas.split()[-1] in ("fee", "charge", "toll", "rate") else "of"


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _axis(def_: str) -> str:
    return _cap(_bare(def_))


def _whole(rng, case, role) -> Q:
    """A whole-number value from the role's own range (the parent's rule that a price or rate is whole)."""
    grid = [v for v in case.roles[role].grid() if v.denominator == 1]
    if not grid:
        raise ItemError(f"{case.id}: {role} has no whole-number value")
    return grid[rng.randrange(len(grid))]


def _in_limits(case, name, v) -> bool:
    lo, hi = case.limits.get(name, (0, 10 ** 9))
    return Q(str(lo)) <= v <= Q(str(hi))


# ---- two_item

def _ti_ok(case) -> bool:
    """Both items measured in one printable unit, with a measure that reads as 'the <measure> of each <item>'."""
    ua, ub = case.roles["price_a"].unit, case.roles["price_b"].unit
    m = case.text.get("measure", "")
    return (ua == ub and ua not in ("count", "percent") and bool(m) and not m.startswith("number")
            and m.split()[-1] != "value")      # a coin's "value" needs a collector's framing (blind solve)


# two counts that only make sense together (no shoe rentals without games): not a line of every combination
NOT_COMBINATIONS = frozenset({"ti.bowling_alley.shoes_games"})

_TIME_WORDS = ("night", "day", "week", "weekend", "month", "morning", "evening", "afternoon", "year", "season")


def _self_contained(case) -> bool:
    """The definitions say 'that night' only if the setup names the night: a frame that prints the setup without
    total_def must not leave 'rented that night' hanging (blind solve)."""
    for d_ in (case.text["a_def"], case.text["b_def"]):
        for w in re.findall(r"\bthat (\w+)", d_):
            if w in _TIME_WORDS and w not in case.text["setup"].lower():
                return False
    return True


def _graph_ok(case) -> bool:
    return _ti_ok(case) and case.id not in NOT_COMBINATIONS and _self_contained(case) and \
        bool(_title(case, "a")) and bool(_title(case, "b")) and _title(case, "a") != _title(case, "b")


_IRREGULAR = {"person": "people", "child": "children", "sheep": "sheep", "fish": "fish", "deer": "deer",
              "loaf": "loaves", "shelf": "shelves", "leaf": "leaves", "half": "halves", "man": "men",
              "woman": "women", "series": "series", "goose": "geese", "foot": "feet", "tooth": "teeth"}


def _pl(word: str) -> str:
    if word in _IRREGULAR:
        return _IRREGULAR[word]
    if word.endswith("y") and word[-2:-1] not in "aeiou":
        return word[:-1] + "ies"
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es"
    return word + "s"


def _title(case, side) -> str:
    """A short axis title, the plural of the item's own name ('Cartons of eggs', 'Child skate rentals'): the
    definitions run off a rotated axis title (blind solve). Empty when even that is too long to fit."""
    one = case.text["a_one" if side == "a" else "b_one"]
    if " of " in one:
        head, tail = one.split(" of ", 1)
        ws = head.split()
        phrase = " ".join(ws[:-1] + [_pl(ws[-1])]) + " of " + tail
    else:
        ws = one.split()
        phrase = " ".join(ws[:-1] + [_pl(ws[-1])])
    phrase = _cap(phrase)
    return phrase if len(phrase) <= 25 else ""


def _whole_ticks(lo, hi) -> bool:
    """Count axes are ticked at whole numbers only (no 2.5, 7.5 gridlines under a count)."""
    return all(abs(t - round(t)) < 1e-9 for t in _ticks(lo, hi))


_SYMBOL = {"gram": "g", "meter": "m", "second": "s", "hour": "h", "liter": "l", "kilogram": "k"}


def _plural(word: str) -> str:
    """'price' -> 'prices', 'mass' -> 'masses': the measure named twice in a trap name."""
    return word + ("es" if word.endswith(("s", "sh", "ch", "x")) else "s")


def _unit(case):
    return units.unit(case.roles["price_a"].unit)


def _money(case) -> bool:
    return case.roles["price_a"].unit == "dollar"


def _each(case, side, v) -> str:
    one = case.text["a_one" if side == "a" else "b_one"]
    return f"The {case.text['measure']} {_of(case.text['measure'])} each {one} is {units.qty(v, case.roles['price_a'].unit)}."


def _total_label(case) -> str:
    """What the line holds fixed, read off the unit: 'total amount of money', 'total weight', 'total mass'."""
    if _money(case):
        return "total amount of money"
    m = case.text["measure"]
    return m if m.startswith("total") else f"total {m}"


def _vals_fmt(case, values):
    """How the options print: money at two places when any of them has cents, otherwise as is."""
    vs = [q(v) for v in values]
    if _money(case) and any(v.denominator != 1 for v in vs):
        if any((v * 100).denominator != 1 for v in vs):
            raise ItemError("an option would land on a fraction of a cent")
        return lambda x: dec(q(x), 2)
    if any(v.denominator != 1 for v in vs):
        return lambda x: dec(q(x))
    return lambda x: numtext(q(x))


def _spread(key, mistakes, rng, prefer=None):
    """Which three named mistakes print. Options stay ascending, so the key's letter is how many printed wrong
    answers sit below it: pick that count among the counts this pool can make (named mistakes on both sides of
    the key, never a filler), then pick the mistakes. `prefer` weights a count, for a pool that can reach one
    end of the letters only on some draws."""
    seen, below, above = {float(key)}, [], []
    for m in mistakes:
        if m.value is None:
            continue
        v = float(m.value)
        if any(abs(v - o) < 1e-9 for o in seen) or v <= 0:
            continue
        if not float(key) / 50 < v < float(key) * 50:
            continue                  # fifty times off reads as a different kind of number, not a slip
        seen.add(v)
        (below if v < float(key) else above).append(m)
    feas = [p for p in range(4) if p <= len(below) and 3 - p <= len(above)]
    if not feas:
        raise ItemError("too few named mistakes to print three")
    weights = [(prefer or {}).get(p, 1) for p in feas]
    p = rng.choices(feas, weights)[0]
    return rng.sample(below, p) + rng.sample(above, 3 - p)


def _on_tick(v, lo, hi) -> bool:
    return any(abs(t - float(v)) < 1e-9 for t in _ticks(lo, hi))


def _eq_places(case, *vals):
    """Two places for money with cents; any other unit prints its own shortest decimal (no '31.00 pounds')."""
    if all(Q(v).denominator == 1 for v in vals) or not _money(case):
        return None
    return 2


# ================================================== le2.graph_combinations_alt1

COMBO_ASKS = ["value", "equation", "total", "unit_price"]
# intercept windows per frame, as the parent's frames draw them (readable on the drawn axes)
COMBO_SPAN = {"value": (3, 30), "equation": (10, 150), "total": (4, 60), "unit_price": (3, 60)}


def graph_combinations_alt1(rng: random.Random, seed: int, *, case_id=None, ask=None) -> Item:
    """A drawn line (or row of points) of every combination of two items that gives one total."""
    case = _case(rng, "two_item", _graph_ok, case_id)
    ask = ask or COMBO_ASKS[rng.randrange(len(COMBO_ASKS))]
    PA, PB = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    if not PA < PB:
        raise ItemError("the a item is the cheaper one")
    ratio = PB / PA                       # = XI / YI
    u, v = ratio.numerator, ratio.denominator
    L = PA * u                            # the smallest total both items divide into whole counts
    lo, hi = COMBO_SPAN[ask]
    ks = [k for k in range(1, 200) if lo <= k * v and k * u <= hi and _in_limits(case, "total", k * L)
          and (ask != "value" or k >= 2) and (ask != "unit_price" or 3 <= k <= 6)]
    if not ks:
        raise ItemError("no total puts both intercepts where the graph can show them")
    k = ks[rng.randrange(len(ks))]
    XI, YI, C = k * u, k * v, k * L
    if XI <= 1 or YI <= 1 or XI == YI:
        raise ItemError("the two intercepts must differ and must be more than one")
    xl, yl = _title(case, "a"), _title(case, "b")
    adef, bdef = case.text["a_def"], case.text["b_def"]
    meas, unit = case.text["measure"], _unit(case)
    base = {"kind": "le2_combo_alt1", "ask": ask, "xi": int(XI), "yi": int(YI), "case": case.id}

    if ask in ("value", "equation", "total"):
        if not (_on_tick(XI, 0, float(XI)) and _on_tick(YI, 0, float(YI) * 1.1)):
            raise ItemError("an intercept falls between the gridlines")
        if not (_whole_ticks(0, float(XI)) and _whole_ticks(0, float(YI) * 1.1)):
            raise ItemError("a count axis would be ticked between whole numbers")

    if ask == "value":
        # the parent gives the count of one kind and asks the other off the line; here either kind can be the
        # given one (g, read along its own axis) and the other the asked one (h)
        given = rng.choice(["x", "y"])
        j = rng.randint(1, k // 2)     # the stated count takes at most half the line, so the asked one is no stub
        G, H, gstep, hstep = (XI, YI, u, v) if given == "x" else (YI, XI, v, u)
        gdef, hdef = (adef, bdef) if given == "x" else (bdef, adef)
        g1, h1 = (case.text["a_one"], case.text["b_one"]) if given == "x" else (case.text["b_one"],
                                                                                case.text["a_one"])
        n = j * gstep
        key = (k - j) * hstep
        fig = line_graph([(0, YI), (XI, 0)], xl, yl)
        stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The graph shows the possible "
                f"combinations of x, {adef}, and y, {bdef}, that give this total. According to the graph, if "
                f"{gdef} was {numtext(n)}, what was {hdef}?")
        haxis = "vertical" if given == "x" else "horizontal"
        why = (f"The line meets the axes at ({numtext(XI)}, 0) and (0, {numtext(YI)}), so {numtext(G)} of the "
               f"given kind are worth {numtext(H)} of the other; {numtext(n)} of the given kind use up "
               f"{numtext(H - key)} of the other kind's worth, which leaves {numtext(key)}.")
        mistakes = [Mis(f"subtracted the {numtext(n)} straight from the {haxis} intercept, as though each {g1} and "
                        f"each {h1} had the same {meas}", ex(H - n) if H - n > 0 else None),
                    Mis("read the stated number off the other axis, as a count of the asked kind, and answered "
                        "with the given kind", ex(G * (1 - Q(n) / H)) if G * (1 - Q(n) / H) > 0 else None),
                    Mis(f"read the value where the line meets the {haxis} axis, which is what the whole total "
                        f"gives of the asked kind alone", ex(H)),
                    Mis("read the value where the line meets the given kind's own axis", ex(G)),
                    Mis("gave the number the question already states", ex(n)),
                    Mis("added the two amounts instead of reading the line", ex(H + n)),
                    Mis(f"found how many of the asked kind the {numtext(n)} replace instead of how many are left",
                        ex(H - key)),
                    Mis(f"turned the {numtext(n)} into the asked kind with the ratio of the two intercepts upside "
                        f"down before subtracting", ex(H - n * Q(G, H)) if H - n * Q(G, H) > 0 else None)]
        # a count: a wrong answer that is not a whole number is no count a student would give
        mistakes = [m for m in mistakes if m.value is not None and q(m.value).denominator == 1]
        # fewer named mistakes fall below the key than above it, so a draw that can print two or three below
        # is taken that way more often
        mistakes = _spread(key, mistakes, rng, prefer={2: 2, 3: 4})
        P = dict(base, c=_r(C), x=_r(n), given=given)
        keyx = ex(key)
        choices, latex, reasons, letter = choose(keyx, mistakes, rng, signed=True, fillers="shift",
                                                 named_only=True)
        return Item("le2.graph_combinations_alt1", "reading a combinations graph", "easy", seed, stem, "mcq",
                    keyx, letter, why, choices, reasons, latex, figure=fig, params=P)

    if ask == "equation":
        A, B, step = v, u, k * u * v      # the smallest whole coefficients: lcm(XI, YI) / XI and / YI
        fig = line_graph([(0, YI), (XI, 0)], xl, yl)
        stem = (f"{fill(case, 'setup')} The graph shows the possible combinations of x, {adef}, and y, {bdef}, "
                f"that give the same {_total_label(case)}. Which equation could represent this relationship?")
        key = std_text(A, B, step, "x", "y")
        ks_ = sig("std", A, B, step)
        # the slope-intercept options fall, as the drawn line does, so their sign rules nothing out; the right
        # coefficients with the wrong total always print, so knowing which item is worth more does not find the
        # key (blind solve)
        slopeint = [Mis(f"found the coefficients {numtext(A)} and {numtext(B)} but wrote them as the slope and "
                        f"y-intercept of a falling line", (f"y = {lin_text(-A, B)}", sig("line", -A, B))),
                    Mis(f"found the coefficients {numtext(A)} and {numtext(B)} but wrote them as the y-intercept "
                        f"and slope of a falling line", (f"y = {lin_text(-B, A)}", sig("line", -B, A)))]
        wrong = [Mis("used the sum of the two intercepts as the right-hand side",
                     (std_text(A, B, XI + YI, "x", "y"), sig("std", A, B, XI + YI))),
                 Mis("read each intercept off the wrong axis, which swaps the two coefficients",
                     (std_text(B, A, step, "x", "y"), sig("std", B, A, step))),
                 slopeint[rng.randrange(2)]]
        why = (f"The same total gives {numtext(XI)} of the first kind or {numtext(YI)} of the second, so "
               f"{numtext(XI)} of the first are worth {numtext(YI)} of the second; the smallest whole numbers in "
               f"that ratio are {numtext(A)} for each of the first and {numtext(B)} for each of the second, "
               f"against a total of {numtext(step)}.")
        return text_item("le2.graph_combinations_alt1", "an equation from a combinations graph", "medium", seed,
                         stem, key, ks_, wrong, rng, dict(base), why, figure=fig)

    if ask == "total":
        letter_total = f"s {unit.many}" if not _money(case) else "s dollars"
        fig = line_graph([(0, YI), (XI, 0)], xl, yl)
        stem = (f"{fill(case, 'setup')} {_each(case, 'a', PA)} {_each(case, 'b', PB)} "
                f"{fill(case, 'total_def', total=letter_total)} The graph shows all possible combinations of x, "
                f"{adef}, and y, {bdef}, that give a total of {letter_total}. What is the value of s?")
        key = PA * XI
        a1, b1 = case.text["a_one"], case.text["b_one"]
        cands = [(f"multiplied the two intercepts together instead of using either {meas}", XI * YI),
                 (f"multiplied the two {_plural(meas)} together", PA * PB),
                 ("added what each end of the line is worth instead of seeing that both ends give the same "
                  "total", PA * XI + PB * YI),
                 (f"used the {meas} {_of(meas)} each {b1} with the horizontal intercept, which counts the other kind",
                  PB * XI),
                 (f"used the {meas} {_of(meas)} each {a1} with the vertical intercept, which counts the other kind",
                  PA * YI),
                 (f"added the two intercepts and used the {meas} {_of(meas)} each {a1} for all of them", PA * (XI + YI)),
                 ("gave the horizontal intercept, a count, instead of the total it is worth", XI),
                 ("gave the vertical intercept, a count, instead of the total it is worth", YI),
                 (f"added the two {_plural(meas)} instead of using the graph", PA + PB)]
        if _money(case):
            cands = [(n, x) for n, x in cands if (x * 100).denominator == 1]
        mistakes = _spread(key, [Mis(n, ex(x)) for n, x in cands], rng)
        fmt = _vals_fmt(case, [key] + [m.value for m in mistakes])
        why = (f"With only the first kind, the line meets the horizontal axis at {numtext(XI)}, and "
               f"{numtext(XI)} of them at {units.qty(PA, case.roles['price_a'].unit)} each is the total; the "
               f"other end gives the same: {numtext(YI)} at {units.qty(PB, case.roles['price_a'].unit)}.")
        P = dict(base, rate=_r(PA), rate_b=_r(PB))
        keyx = ex(key)
        choices, latex, reasons, letter = choose(keyx, mistakes, rng, signed=True, fillers="shift",
                                                 fmt_value=fmt, named_only=True)
        return Item("le2.graph_combinations_alt1", "a total from a combinations graph", "hard", seed, stem,
                    "mcq", keyx, letter, why, choices, reasons, latex, figure=fig, params=P)

    # ask == "unit_price": whole-number combinations plotted as points
    pts = [(j * u, (k - j) * v) for j in range(k + 1)]
    if not (_on_tick(XI, -0.12 * float(XI), 1.12 * float(XI))
            and _on_tick(YI, -0.12 * float(YI), 1.12 * float(YI))
            and _whole_ticks(-0.12 * float(XI), 1.12 * float(XI))
            and _whole_ticks(-0.12 * float(YI), 1.12 * float(YI))):
        raise ItemError("an end point falls between the gridlines")
    fig = scatter(pts, xl, yl)
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} Each point plotted shows a possible "
            f"combination of x, {adef}, and y, {bdef}, that gives this total. The {meas} {_of(meas)} each "
            f"{case.text['a_one']} is the same, and the {meas} {_of(meas)} each {case.text['b_one']} is the same. What "
            f"is the {meas}, in {unit.many}, {_of(meas)} each {case.text['a_one']}?")
    keyx = ex(PA)
    if not keyx.is_rational or len(keyx.gridin()) > 6:
        raise ItemError("the value does not fit a grid-in")
    why = (f"The point furthest along the horizontal axis is the one where the whole total went on the first "
           f"kind: {numtext(XI)} of them and none of the second, so each is worth the total divided by "
           f"{numtext(XI)}.")
    P = dict(base, c=_r(C))
    return Item("le2.graph_combinations_alt1", "a price from a combinations graph", "hard", seed, stem, "spr",
                keyx, keyx.gridin(), why, figure=fig, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis(f"divided the total by the vertical intercept, which gives the {meas} {_of(meas)} each "
                        f"{case.text['b_one']}", ex(C / YI)),
                    Mis("divided the total by both intercept counts together", ex(C / (XI + YI))),
                    Mis("multiplied the total by the horizontal intercept instead of dividing", ex(C * XI)),
                    Mis(f"reported the number at the horizontal intercept instead of its {meas}", ex(XI)),
                ]))


# ================================================== le2.graph_budget_equation_alt2

def graph_budget_equation_alt2(rng: random.Random, seed: int, *, case_id=None, wrongs=None) -> Item:
    """A total line from (xi, 0) to (0, yi), and the equation px + qy = T behind it."""
    case = _case(rng, "two_item", _graph_ok, case_id)
    PX, PY = _whole(rng, case, "price_a"), _whole(rng, case, "price_b")
    if not PX < PY:
        raise ItemError("the a item is the cheaper one")
    step = int(PX) * int(PY) // gcd(int(PX), int(PY))
    ks = [k for k in range(1, 200) if 5 <= k * step // PY and k * step // PX <= 150
          and _in_limits(case, "total", k * step)]
    if not ks:
        raise ItemError("no total puts both intercepts on the graph")
    T = Q(step * ks[rng.randrange(len(ks))])
    XI, YI = int(T / PX), int(T / PY)
    if abs(XI - YI) < 10 or XI < 2 or YI < 2:
        raise ItemError("the two intercepts must differ by a gridline, or the swapped equation looks the same "
                        "on the graph")
    if not (_on_tick(XI, 0, XI) and _on_tick(YI, 0, YI * 1.1)):
        raise ItemError("an intercept falls between the gridlines")
    if not (_whole_ticks(0, XI) and _whole_ticks(0, YI * 1.1)):
        raise ItemError("a count axis would be ticked between whole numbers")
    fig = line_graph([(0, YI), (XI, 0)], _title(case, "a"), _title(case, "b"))
    stem = (f"{fill(case, 'setup')} The graph shows all the combinations of x, {case.text['a_def']}, and y, "
            f"{case.text['b_def']}, that would give one particular {_total_label(case)}. Which equation could "
            f"represent this relationship?")
    key = std_text(PX, PY, T, "x", "y")
    pool = {
        "slopeint": Mis(f"found the coefficients {numtext(PX)} and {numtext(PY)} but wrote them as the slope and "
                        f"y-intercept of a falling line", (f"y = {lin_text(-PX, PY)}", sig("line", -PX, PY))),
        "slopeint_swap": Mis(f"found the coefficients {numtext(PX)} and {numtext(PY)} but wrote them as the "
                             f"y-intercept and slope of a falling line", (f"y = {lin_text(-PY, PX)}",
                                                                          sig("line", -PY, PX))),
        "swap": Mis("read each intercept off the wrong axis, which swaps the two coefficients",
                    (std_text(PY, PX, T, "x", "y"), sig("std", PY, PX, T))),
        "oneside": Mis("used the sum of the two intercepts as the right-hand side",
                       (std_text(PX, PY, XI + YI, "x", "y"), sig("std", PX, PY, XI + YI))),
    }
    # the right coefficients with the wrong total and the swapped coefficients always print, with one falling
    # slope-intercept form, so neither the line's sign nor which item is worth more finds the key (blind solve)
    order = wrongs or ["oneside", "swap", rng.choice(["slopeint", "slopeint_swap"])]
    wrong = [pool[k] for k in order if k in pool]
    why = (f"The whole total gives {XI} of the first kind or {YI} of the second, so the line meets the axes at "
           f"({XI}, 0) and (0, {YI}). {key} does both: with y = 0 it gives x = {XI}, and with x = 0 it gives "
           f"y = {YI}.")
    P = {"kind": "le2_graph_budget_alt2", "xi": XI, "yi": YI, "t": _r(T), "case": case.id}
    return text_item("le2.graph_budget_equation_alt2", "an equation from a combinations graph", "medium", seed,
                     stem, key, sig("std", PX, PY, T), wrong, rng, P, why, figure=fig)


# ================================================== le2.interpret_coefficient_alt1

# the parent's frames by weight: one 'expression' (easy), the salad and polygon 'meaning' frames plus the township
# 'variable' frame's medium share (the township reading has no two_item case), two 'difference' grid-ins
COEF_ASKS = ["expression", "meaning", "meaning", "meaning", "difference", "difference"]


def interpret_coefficient_alt1(rng: random.Random, seed: int, *, case_id=None, ask=None) -> Item:
    """What the number multiplying a variable stands for, in a scenario-library situation."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    ask = ask or COEF_ASKS[rng.randrange(len(COEF_ASKS))]
    A, B = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    if not A < B:
        raise ItemError("the a item is the cheaper one")
    if _money(case) and B - A < Q(60, 100):
        raise ItemError("the two prices must be far enough apart to tell apart")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    places = _eq_places(case, A, B)
    cpl = 0 if C.denominator == 1 else 2
    eq = std_text(A, B, C, "x", "y", "dec", places, rhs=dec(C, cpl))
    at, bt = dec(A, places), dec(B, places)
    meas, unit = case.text["measure"], _unit(case)
    a1, b1 = case.text["a_one"], case.text["b_one"]
    lead = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': C})} The equation {eq} represents this "
            f"situation, where x is {case.text['a_def']} and y is {case.text['b_def']}.")
    which = "x" if ask == "expression" else rng.choice(["x", "y"])
    queried = A if which == "x" else B
    P = {"kind": "le2_coef_alt1", "ask": ask, "which": which, "queried": _r(queried), "a": _r(A), "b": _r(B),
         "c": _r(C), "case": case.id}

    if ask == "difference":
        key = ex(B - A)
        stem = (f"{lead} According to the equation, how much greater is the {meas}, in {unit.many}, {_of(meas)} each {b1} "
                f"than the {meas} {_of(meas)} each {a1}?")
        why = (f"Each {a1} adds {at} to the total and each {b1} adds {bt}, so the gap between the two is what is "
               f"asked for.")
        if len(key.gridin()) > 6:
            raise ItemError("the difference does not fit a grid-in")
        return Item("le2.interpret_coefficient_alt1", "reading a coefficient", "medium", seed, stem, "spr", key,
                    key.gridin(), why, params=P,
                    spr_mistakes=gridin_mistakes(key, [
                        Mis(f"reported only the {meas} {_of(meas)} each {a1}", ex(A)),
                        Mis(f"reported only the {meas} {_of(meas)} each {b1}", ex(B)),
                        Mis(f"added the two {_plural(meas)} instead of finding their difference", ex(A + B)),
                        Mis(f"halved the difference between the two {_plural(meas)}", ex((B - A) / 2)),
                    ]))

    if ask == "expression":
        stem = (f"{lead} According to the equation, which of the following represents the {meas}, in "
                f"{unit.many}, {_of(meas)} each {a1}?")
        why = (f"Each {a1} adds its own {meas} to the total, so the number multiplying x is that {meas}; {at}x is "
               f"what all x of them come to.")
        wrong = [Mis(f"gave the whole term {at}x, what all x of them come to, rather than the {meas} of one {a1}",
                     (f"{at}x", sig("term", "x"))),
                 Mis(f"gave the {meas} {_of(meas)} each {b1}", (bt, sig("coef", "y"))),
                 Mis(f"gave the whole term {bt}y, what all y of the other item come to", (f"{bt}y", sig("term", "y")))]
        return text_item("le2.interpret_coefficient_alt1", "reading a coefficient", "easy", seed, stem, at,
                         sig("coef", "x"), wrong, rng, P, why)

    num = at if which == "x" else bt
    stem = f"{lead} Which of the following is the best interpretation of the number {num} in this context?"
    texts = {("rate", "x"): f"The {meas}, in {unit.many}, {_of(meas)} each {a1}",
             ("rate", "y"): f"The {meas}, in {unit.many}, {_of(meas)} each {b1}",
             ("count", "x"): _cap(case.text["a_def"]),
             ("count", "y"): _cap(case.text["b_def"])}
    other = "y" if which == "x" else "x"
    named = {("rate", other): f"named the {meas} of the other item, but {num} multiplies {which}",
             ("count", "x"): f"read {num} as {case.text['a_def']} rather than as the {meas} of one item",
             ("count", "y"): f"read {num} as {case.text['b_def']} rather than as the {meas} of one item"}
    want = ("rate", which)
    wrong = [Mis(named[kk], (t, sig(*kk))) for kk, t in texts.items() if kk != want]
    why = (f"{which} is {case.text['a_def' if which == 'x' else 'b_def']}, so the number multiplying {which} is "
           f"added once for each of them: it is the {meas} of one.")
    return text_item("le2.interpret_coefficient_alt1", "reading a coefficient", "medium", seed, stem,
                     texts[want], sig(*want), wrong, rng, P, why)


# ================================================== le2.model_rates_alt2

def _letters(case):
    u, v = case.roles["n_a"].letter, case.roles["n_b"].letter
    if not (len(u) == 1 and len(v) == 1 and u.isalpha() and v.isalpha() and u != v) or {u, v} & {"a", "i", "I"}:
        return "x", "y"
    if u == "y" or v == "x":
        return "x", "y"       # y for the first count (or x for the second) reads as the axes swapped (reviewer)
    if _SYMBOL.get(case.roles["price_a"].unit) in (u, v):
        return "x", "y"       # g for figurines beside grams reads as the unit (blind solve)
    return u, v


def model_rates_alt2(rng: random.Random, seed: int, *, case_id=None, wrongs=None) -> Item:
    """Two unit values, each times its own count, adding to a total."""
    case = _case(rng, "two_item", _ti_ok, case_id)
    A, B = _whole(rng, case, "price_a"), _whole(rng, case, "price_b")
    if A <= 0 or B <= A:
        raise ItemError("the second value is the larger")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    C = A * NA + B * NB
    if not _in_limits(case, "total", C):
        raise ItemError("the total is outside what this situation takes in")
    u, v = _letters(case)

    def opt(p_, q_, r_, tag="std"):
        return (f"{coef_text(p_, u)} + {coef_text(q_, v)} = {numtext(r_)}", sig(tag, p_, q_, r_))
    stem = (f"{fill(case, 'setup')} {_each(case, 'a', A)} {_each(case, 'b', B)} "
            f"{fill(case, 'total_def', {'total': C})} Which equation represents this situation, where {u} is "
            f"{case.text['a_def']} and {v} is {case.text['b_def']}?")
    key, ks = opt(A, B, C)
    lab = _total_label(case)
    pool = {
        "swap": Mis("attached each value to the other quantity", opt(B, A, C)),
        "divide": Mis("divided each count by its value instead of multiplying", opt(1 / A, 1 / B, C)),
        "divswap": Mis("divided by the values and attached each to the other quantity", opt(1 / B, 1 / A, C)),
        "divscaled": Mis("divided by the values and multiplied the total by the sum of the values",
                         opt(1 / A, 1 / B, C * (A + B))),
        "scaled": Mis("multiplied the total by the sum of the values as well", opt(A, B, C * (A + B))),
        "count": Mis(f"counted the items themselves instead of the {lab} they give", opt(Q(1), Q(1), C)),
    }
    order = wrongs or ["swap", "divide", "divswap", "scaled", "divscaled", "count"]
    wrong = [pool[k] for k in order if k in pool] + [x for k, x in pool.items() if k not in order]
    why = (f"Each {case.text['a_one']} gives {numtext(A)} and each {case.text['b_one']} "
           f"gives {numtext(B)}, so {coef_text(A, u)} + {coef_text(B, v)} is the {numtext(C)}.")
    P = {"kind": "le2_model_rates_alt2", "a": _r(A), "b": _r(B), "c": _r(C), "case": case.id}
    return text_item("le2.model_rates_alt2", "an equation for a situation", "easy", seed, stem, key, ks, wrong,
                     rng, P, why)


# ================================================== le2.graph_unit_mass_alt2

GRID, SLACK = 20, 5     # gridlines every 20 on both axes; a reading is good to a quarter of a gridline


def graph_unit_mass_alt2(rng: random.Random, seed: int, *, case_id=None, ask=None, wrongs=None) -> Item:
    """The total divided by an intercept read off the graph, to the nearest choice."""
    case = _case(rng, "two_item", _graph_ok, case_id)
    MX, MY = draw(rng, case, "price_a"), draw(rng, case, "price_b")
    NA, NB = int(draw(rng, case, "n_a")), int(draw(rng, case, "n_b"))
    ask = ask or rng.choice(["x", "y"])
    T = MX * NA + MY * NB
    if not _in_limits(case, "total", T):
        raise ItemError("the total is outside what this situation takes in")
    XI, YI = T / MX, T / MY
    if MY < Q(6, 5) * MX:
        raise ItemError("the second kind is the clearly larger one")
    if not (60 <= XI <= 200 and 60 <= YI <= 200):
        raise ItemError("both intercepts must be readable on a grid labelled by 20s")
    key, other = (MX, MY) if ask == "x" else (MY, MX)
    I_ask, I_other = (XI, YI) if ask == "x" else (YI, XI)
    read, read_other = round(float(I_ask)), round(float(I_other))
    est = T / read
    meas = case.text["measure"]
    a1, b1 = case.text["a_one"], case.text["b_one"]
    own, oth = (a1, b1) if ask == "x" else (b1, a1)
    cents = 2 if (MX.denominator != 1 or MY.denominator != 1) else 0

    def near(v):
        """A value from a reading, printed as the options print (to the cent, or whole)."""
        return Q(round(v * 10 ** cents), 10 ** cents)
    # every wrong answer is the size of a value of one item, so none can be ruled out by size alone (reviewer):
    # the other item's value, the total over the two intercepts added or averaged, and the total over the right
    # intercept misread by one gridline either way
    pool = {
        "other": Mis(f"divided by the intercept on the other axis, which gives the {meas} {_of(meas)} each {oth}",
                     ex(other)),
        "sum": Mis("divided the total by the sum of the two intercepts", ex(near(T / (read + read_other)))),
        "avg": Mis("divided the total by the average of the two intercepts",
                   ex(near(2 * T / (read + read_other)))),
        "grid_up": Mis("read the intercept one gridline too far from the origin",
                       ex(near(T / (read + GRID)))),
        "grid_down": Mis("read the intercept one gridline too near the origin",
                         ex(near(T / (read - GRID))) if read - GRID > 0 else None),
    }
    if wrongs:
        mistakes = [pool[k] for k in wrongs[:3]]
    else:
        # asking for the smaller value (x) leaves two of these below the key, asking for the larger (y) leaves
        # one above it: the weights even out the letters across the two asks
        mistakes = _spread(key, list(pool.values()), rng,
                           prefer={0: 3, 1: 3, 2: 1} if ask == "x" else {2: 2, 3: 3})
    opts = [float(key)] + [float(m.value) for m in mistakes]
    if len(set(opts)) != 4 or min(opts) <= 0:
        raise ItemError("the four options must differ")
    # the reading guard (the parent's): the total over the intercept read to the nearest whole number sits close
    # to the key and far from every other option, and a reading anywhere within a quarter gridline still lands
    # nearest the key
    kf = float(key)
    if abs(float(est) - kf) > 0.02 * kf or min(abs(float(est) - o) for o in opts[1:]) < 0.10 * kf:
        raise ItemError("the estimate read off the graph does not single out the key")
    for r_ in (I_ask - SLACK, I_ask + SLACK):
        e_ = float(T / r_)
        if min(abs(e_ - o) for o in opts[1:]) <= abs(e_ - kf):
            raise ItemError("a reading within a quarter gridline picks another option")
    fmt = _vals_fmt(case, [key] + [m.value for m in mistakes])
    top = GRID * -(-max(XI, YI) // GRID)
    fig = chart_series([(0, YI), (XI, 0)], x0=0, x1=top, y0=0, y1=top, xstep=GRID, ystep=GRID,
                       xlabel=_title(case, "a"), ylabel=_title(case, "b"))
    unit = _unit(case)
    stem = (f"{fill(case, 'setup')} {fill(case, 'total_def', {'total': T})} The graph shows the possible "
            f"combinations of x, {case.text['a_def']}, and y, {case.text['b_def']}, that give this total if each "
            f"{a1} has the same {meas} and each {b1} has the same {meas}. Based on the graph, which of the "
            f"following is closest to the {meas}, in {unit.many}, {_of(meas)} each {own}?")
    why = (f"The line meets the {'horizontal' if ask == 'x' else 'vertical'} axis at about {read}, which is the "
           f"count of the asked kind when there are none of the other; the total divided by {read} is about "
           f"{fmt(Q(round(float(est) * 100), 100))}, and the closest choice is {fmt(key)}.")
    P = {"kind": "le2_unit_mass_alt2", "ask": ask, "mx": _r(MX), "my": _r(MY), "na": NA, "nb": NB,
         "case": case.id}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True, fillers="shift",
                                             fmt_value=fmt, named_only=True)
    return Item("le2.graph_unit_mass_alt2", "a unit amount from a combinations graph", "hard", seed, stem, "mcq",
                ex(key), letter, why, choices, reasons, latex, figure=fig, params=P)


# ================================================== le2.rate_plus_fixed_alt2

def _ir_ok(case) -> bool:
    """A starting amount plus a rate (the parent adds), both printed in one unit."""
    return case.sign == 1 and case.roles["fixed"].unit == case.roles["rate"].unit


def _ir_letters(case):
    X, Y = case.roles["x"].letter, case.roles["y"].letter
    if not (len(X) == 1 and len(Y) == 1 and X.isalpha() and Y.isalpha() and X != Y) or {X, Y} & {"a", "i", "I"}:
        return "x", "y"
    if X == "y" or Y == "x":
        return "x", "y"       # y for the input (or x for the output) reads as the axes swapped (reviewer)
    for letter, role in ((X, "x"), (Y, "y")):
        own = _SYMBOL.get(case.roles[role].unit)
        if letter != own and letter in {_SYMBOL.get(case.roles[r_].unit) for r_ in ("fixed", "rate")}:
            return "x", "y"   # a letter that reads as another quantity's unit symbol (blind solve)
    return X, Y


def rate_plus_fixed_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """A rate for each unit plus a fixed amount, written as y = mx + b in the situation's letters."""
    case = _case(rng, "initial_rate", _ir_ok, case_id)
    M, B = draw(rng, case, "rate"), draw(rng, case, "fixed")
    if M <= 0 or B <= 0 or M == B:
        raise ItemError("the rate and the fixed amount must differ")
    X, Y = _ir_letters(case)
    money = case.roles["rate"].unit == "dollar"

    def n(val):
        val = Q(val)
        return dec(val, 2) if money and val.denominator != 1 else dec(val)

    def opt(m_, b_):
        m_, b_ = Q(m_), Q(b_)
        head = X if m_ == 1 else f"{n(m_)}{X}"
        if b_ == 0:
            text = f"{Y} = {head}"
        else:
            text = f"{Y} = {head} {'+' if b_ > 0 else MINUS} {n(abs(b_))}"
        return text, sig("line", m_, b_)
    stem = (f"{fill(case, 'setup', {'fixed': B, 'rate': M})} Which equation represents this situation, where {X} "
            f"is {case.text['x_def']} and {Y} is {case.text['y_def']}?")
    key, ks = opt(M, B)
    wrong = [Mis("left out the fixed amount", opt(M, 0)),
             # not "charging": a case may be a deposit, a weight or a water level (reviewer)
             Mis("added the fixed amount to the rate, counting it once for every unit", opt(M + B, 0)),
             Mis("swapped the rate and the fixed amount", opt(B, M)),
             Mis("subtracted the fixed amount instead of adding it", opt(M, -B))]
    why = (f"{n(M)} for each of the {X} units is {n(M)}{X}, and the {n(B)} is added once, whatever {X} is.")
    P = {"kind": "le2_rate_fixed_alt2", "m": _r(M), "b": _r(B), "case": case.id}
    return text_item("le2.rate_plus_fixed_alt2", "an equation for a situation", "easy", seed, stem, key, ks,
                     wrong, rng, P, why)


# ================================================== ratio_mix: le2.mixture_solve_alt2, le2.model_percent_alt2

_BLEND = re.compile(r"\b(mix|mixes|mixed|blend|blends|dilute|dilutes)\b")


def _rm_ok(case) -> bool:
    """A blend someone makes (the scene says the actor mixes, blends or dilutes), its two parts measured in one
    unit of volume or weight, so 'p% <part> by volume' (or weight) reads true and a second batch of another
    strength can be poured in. Parts of a whole that are not a blend (a day's drive, a lunch, a truck's load) have
    no stronger batch to add, so they are left out."""
    ua, ub = case.roles["a"].unit, case.roles["b"].unit
    return ua == ub and units.unit(ua).dim in ("volume", "mass") and bool(_BLEND.search(case.scene))


def _by(case) -> str:
    return "by volume" if units.unit(case.roles["a"].unit).dim == "volume" else "by weight"


def _pct_span(case) -> tuple[int, int]:
    """The strengths this case's own amounts can make: the share of the first part at the range corners."""
    ga, gb = case.roles["a"].grid(), case.roles["b"].grid()
    lo = 100 * min(ga) / (min(ga) + max(gb))
    hi = 100 * max(ga) / (max(ga) + min(gb))
    lo_i, hi_i = max(2, -(-lo.numerator // lo.denominator)), min(98, hi.numerator // hi.denominator)
    return int(lo_i), int(hi_i)


def mixture_solve_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """A batch of one strength, and how much of a stronger mix brings it to a third strength."""
    case = _case(rng, "ratio_mix", _rm_ok, case_id)
    a, b = draw(rng, case, "a"), draw(rng, case, "b")
    V = a + b
    P2q = 100 * a / V
    if P2q.denominator != 1:
        raise ItemError("the batch must come to a whole-number percent")
    P2 = int(P2q)
    lo, hi = _pct_span(case)
    if P2 + 6 > hi:
        raise ItemError("no stronger mix is possible for this case")
    P1 = rng.randint(P2 + 6, hi)
    if P1 <= P2 + 5:
        raise ItemError("the added mix must be clearly the stronger of the two")
    PM = rng.randint(P2 + 2, P1 - 2)
    if not (P2 + 1 < PM < P1 - 1):
        raise ItemError("the blend must land well between the two strengths")
    key = V * Q(PM - P2, P1 - PM)
    keyx = ex(key)
    if float(keyx) <= 0 or not keyx.is_rational or len(keyx.gridin()) > 6:
        raise ItemError("the answer does not fit a grid-in")
    if (key * 100).denominator != 1 or key > 4 * V:
        raise ItemError("the amount added must be a tidy and plausible quantity")
    unit = units.unit(case.roles["a"].unit)
    wb, a1, by = _bare(case.text["whole"]), case.text["a_one"], _by(case)
    stem = (f"{fill(case, 'setup', {'a': a, 'b': b})} The {wb} is {P2}% {a1} {by}. How many {unit.many} of {wb} "
            f"that is {P1}% {a1} {by} must be added to the {wb} to make {wb} that is {PM}% {a1} {by}?")
    over, under = P1 - PM, PM - P2
    why = (f"The batch is {units.qty(V, case.roles['a'].unit)} in all. Each {unit.one} added carries {P1}% {a1} "
           f"into a blend that is only {PM}%, a surplus of {over} percentage {'point' if over == 1 else 'points'}, "
           f"and each {unit.one} already there is {under} {'point' if under == 1 else 'points'} short; the "
           f"surpluses have to cancel the shortfalls exactly.")
    P = {"kind": "le2_mixture_alt2", "p1": P1, "p2": P2, "pm": PM, "v": _r(V), "a": _r(a), "b": _r(b),
         "case": case.id}
    return Item("le2.mixture_solve_alt2", "a mixture of two concentrations", "hard", seed, stem, "spr", keyx,
                keyx.gridin(), why, params=P,
                spr_mistakes=gridin_mistakes(keyx, [
                    Mis("used the full difference between the two strengths as the denominator",
                        ex(V * Q(PM - P2, P1 - P2))),
                    Mis("reversed the target's shortfall and the added mix's surplus", ex(V * Q(P1 - PM, PM - P2))),
                    Mis("multiplied the batch by the shortfall but did not divide by the surplus",
                        ex(V * (PM - P2))),
                    Mis("reported the size of the batch rather than the amount to add", ex(V)),
                ]))


def model_percent_alt2(rng: random.Random, seed: int, *, case_id=None) -> Item:
    """Two strengths of one mix blended to a third: the equation for the first part's amount."""
    case = _case(rng, "ratio_mix", _rm_ok, case_id)
    lo, hi = _pct_span(case)
    if hi - lo < 4:
        raise ItemError("this case's strengths are too close together to blend")
    pa, pb = rng.randint(lo, hi), rng.randint(lo, hi)
    if pa == pb:
        raise ItemError("the two percentages must differ")
    if pa > pb:
        raise ItemError("the first mix named is the weaker one")
    if pb - pa < 3:
        raise ItemError("the two strengths must be far enough apart to blend")
    pm = rng.randint(pa + 1, pb - 1)
    V = draw(rng, case, "a") + draw(rng, case, "b")
    da, db, dm = Q(pa, 100), Q(pb, 100), Q(pm, 100)
    C = dm * V
    rhs = f"({dec(dm)})({dec(V)})"
    rsig = sig("prod", dm, V)
    unit = units.unit(case.roles["a"].unit)
    wb, a1, by = _bare(case.text["whole"]), case.text["a_one"], _by(case)
    actor = _cap(case.actor)
    stem = (f"{actor} mixes x {unit.many} of {wb} that is {pa}% {a1} {by} with y {unit.many} of {wb} that is "
            f"{pb}% {a1} {by} to make {units.qty(V, case.roles['a'].unit)} of {wb} that is {pm}% {a1} {by}. "
            f"Which equation represents this situation?")
    key = std_text(da, db, C, "x", "y", "dec", None, None, rhs)
    ks = sig("p", da, db) + rsig

    def built(u_, v_, r_, rs):
        return (std_text(u_, v_, C, "x", "y", "dec", None, None, r_), sig("p", u_, v_) + rs)
    plain, psig = dec(V), sig("plain", V)
    wrong = [Mis("attached each percentage to the other mix", built(db, da, rhs, rsig)),
             Mis(f"set the {a1} equal to the whole {units.qty(V, case.roles['a'].unit)} rather than to the {a1} "
                 f"in it", built(da, db, plain, psig)),
             Mis(f"attached each percentage to the other mix and set the {a1} equal to the whole mixture",
                 built(db, da, plain, psig))]
    wrong = [Mis(m.reason, m.value) for m in wrong if m.value[0] != key]
    why = (f"The {a1} in the two mixes is {dec(da)}x and {dec(db)}y, and the "
           f"{units.qty(V, case.roles['a'].unit)} made is {pm}% {a1}, so the {a1} on each side must match.")
    P = {"kind": "le2_percent_alt2", "mode": "mixture", "pa": pa, "pb": pb, "pm": pm, "v": _r(V), "c": _r(C),
         "case": case.id}
    return text_item("le2.model_percent_alt2", "a percentage model", "easy", seed, stem, key, ks, wrong, rng, P,
                     why)
