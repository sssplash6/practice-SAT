"""Task 3 wave 2 scenario siblings (spec/meeting-2026-12-07/scenarios/WAVE2.md), lead writer's share. The
pattern and its helpers are wave 1's (families/scenario.py): a case per seed from the scenario library, the
parent's mathematics, tiers and named wrong answers, params carrying `case` and every number the audit needs.

  nlfunc.interpret_rate_alt2   exponential   a model whose input counts a period (weeks, years); which statement
                                             about a smaller unit of time (days, months) it predicts (medium)
  nlfunc.graph_meaning_alt1    motion        what the drawn x-intercept of a launched object's height means (easy)
                               exponential   what the drawn y-intercept of an amount over time means (easy)

graph_meaning's third frame, a marked point on a rising curve with decimal coordinates, is not carried: an
exponential case's values run to the thousands and a coordinate printed as (3, 1,331) reads as three numbers.
"""

from __future__ import annotations

import math
import random
import re
from fractions import Fraction as Q

from ....scenarios import draw, fill, units
from ..common import dec, pair, pick, sig, text_item
from ..figures import context_curve
from ....item import ItemError
from .scenario2_exp import _mid
from .scenario import (NO_LANDING, SMALLER, XSTEPS, YSTEPS, _amt, _cap, _case, _fac, _letter, _motion,
                       _period, _scene, _smaller_ok, _when, _when_ok)

__all__ = ["interpret_rate_alt2", "graph_meaning_alt1", "TEMPLATES"]


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


# ============================================== interpret_rate: the input's unit is scaled

def interpret_rate_alt2(rng: random.Random, seed: int, *, case_id=None) -> object:
    """nlfunc.interpret_rate in scenario-library situations: the model's input counts one period (a week),
    the statements count a smaller unit (days), so the percent belongs to every k of them, not to each one."""
    case = _case(rng, "exponential", case_id, _smaller_ok)
    x = _letter(case)
    period, one, many = _period(case)
    small, k, _ = SMALLER[period]
    small_many = units.unit(small).many
    start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
    a, r, sign = Q(start), Q(pct) / 100, case.sign
    base = 1 + sign * r
    if base <= 0:
        raise ItemError("the model must stay positive")
    yd = case.text["y_def"]
    change = "increase" if sign > 0 else "decrease"
    P_ = units.qty(pct, "percent")
    A = _amt(a)

    def say(n, amount):
        when = f"each {small}" if n == 1 else f"every {n} {small_many}"
        return f"An {change} of {amount} in {_mid(yd)} {when}" if change == "increase" else \
            f"A {change} of {amount} in {_mid(yd)} {when}"

    key = say(k, P_)
    lost = "gained" if sign > 0 else "lost"
    pool = {
        "one_unit_pct": (f"attached the per-{one} percent to a single {small}", pair(say(1, P_), 1, "percent")),
        "one_unit_count": (f"read the coefficient as the amount {lost}, and {lost} each single {small}",
                           pair(say(1, A), 1, "count")),
        "step_count": (f"read the coefficient as the amount {lost} per {one}", pair(say(k, A), k, "count")),
    }
    stem = (f"{_scene(case)} The function f defined by f({x}) = {A}({_fac(base)})^{x} models {yd}, where {x} is "
            f"{case.text['t_def']}. Which of the following does the model predict?")
    why = (f"Each increase of 1 in {x} multiplies the amount by {_fac(base)}, {units.an(change)} {change} of {P_}, and 1 in {x} "
           f"is one {one}, which is {k} {small_many}.")
    P = {"kind": "nlf_interpret_rate_alt2", "a": _r(a), "r": _r(r), "sign": sign, "step": k, "case": case.id}
    return text_item("nlfunc.interpret_rate_alt2", "a rate whose unit is scaled", "medium", seed, stem, key,
                     sig(k, "percent"), pick(pool, ["one_unit_pct", "one_unit_count", "step_count"]), rng, P,
                     why)


# ============================================== graph_meaning: what a drawn intercept means

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def _at_start(case) -> str:
    """When the model's input is 0, said from the case's t_def ('the number of years after X')."""
    _, _, many = _period(case)
    rest = case.text["t_def"][len(f"the number of {many} after "):]
    words = rest.split()
    if re.fullmatch(r"\d{4}", rest) or rest in MONTHS:
        return f"in {rest}"
    if words[-1] in ("week", "month", "year", "summer", "season", "program"):
        return f"in {rest}"
    if rest.startswith("the first ") or len(words) < 3:
        return f"at the time of {rest}"
    return f"when {rest}"


SPANS = (4, 5, 6, 8, 10)


def _stock_ok(case) -> bool:
    """A t_def of the shape 'the number of years after X' and an amount, not a total per period ('the number
    of rides in a year ... each year' reads twice)."""
    _, one, _ = _period(case)
    yd = case.text["y_def"]
    return _when_ok(case) and f" in {units.an(one)} {one}" not in yd and f" per {one}" not in yd


def _axis_label(case) -> str:
    u = case.roles["start"].unit
    return {"dollar": "Value (dollars)", "count": "Number"}.get(u, f"Amount ({units.unit(u).many})")


_CUTS = (" of the ", " of a ", " counted ", " in ", " on ", " at ", " to ", " the ", " for ", " from ", " per ",
         " of ", " that ")


def _short(phrase: str, room: int) -> str:
    """The head of a noun phrase, cut at the first preposition or clause that leaves it within `room`."""
    if len(phrase) <= room and not any(c in phrase for c in _CUTS[:-2]):
        return phrase
    for cut in _CUTS:
        if cut in phrase and len(phrase.split(cut, 1)[0]) <= room:
            return phrase.split(cut, 1)[0]
    return ""


def _axis_title(case) -> str:
    """A short vertical-axis title from the case's own quantity: 'Weekly ticket sales (dollars)', 'Monthly rent
    (dollars)', 'Chlorine (grams)', 'Mussels' (blind solve of wave 2: 'Value (dollars)' over weekly ticket
    sales, 'Amount (meters)' over a walking distance). The generic title when no short one can be made."""
    s = re.sub(r"^the ", "", case.text["y_def"])
    s = re.sub(r"^(?:[\w\-]+ )?[\w\-]+'s ", "", s)               # "the movie's weekly ticket sales"
    m = re.match(r"(.+?), in ([a-z ]+?)(?:,(.*))?$", s)
    if m:
        head, unit, tail = m.group(1), m.group(2), (m.group(3) or "").strip()
        if head == "amount" and tail.startswith("of "):
            head = _short(re.sub(r"^the ", "", tail[3:]), 18)
        title = f"{_cap(head)} ({unit})" if head else ""
    elif s.startswith("number of "):
        title = _cap(_short(s[len("number of "):], 26))
    else:
        title = _cap(_short(s, 26))
    return title if 0 < len(title) <= 32 else _axis_label(case)


def _nice_steps(top):
    """Gridline steps 1, 2, 2.5, 5 times a power of ten, smallest first."""
    out = []
    e = 0
    while 10 ** e <= top:
        e += 1
    for p in range(max(e - 3, 0), e + 1):
        for m in (Q(1), Q(2), Q(5, 2), Q(5)):
            out.append(m * 10 ** p)
    return sorted(set(out))


def graph_meaning_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.graph_meaning in scenario-library situations: what the drawn x-intercept (a launched object
    landing) or y-intercept (an amount at the start) of a graph means."""
    mode = mode or rng.choice(["x_int", "y_int"])

    if mode == "x_int":
        for _ in range(25):
            # the key says the object lands: never of one that is caught, tipped, bursts or drifts down on a
            # parachute (motion.NO_LANDING; review of wave 2)
            case, unit, g, h0, v0 = _motion(rng, case_id, lambda c: c.id not in NO_LANDING)
            land = (float(v0) + math.sqrt(float(v0) ** 2 + 4 * float(g) * float(h0))) / (2 * float(g))
            p = float(v0 / (2 * g))
            zr, pr = Q(math.floor(land * 10 + 0.5), 10), Q(math.floor(p * 10 + 0.5), 10)
            near_half = abs(land * 10 - math.floor(land * 10) - 0.5) < 0.05 or \
                abs(p * 10 - math.floor(p * 10) - 0.5) < 0.05
            xs = [s for s in XSTEPS if math.ceil(land / float(s)) <= 10]
            top = h0 + v0 ** 2 / (4 * g)
            ys = [s for s in YSTEPS if 4 <= math.ceil(top / s) <= 10]
            if not near_half and zr - pr >= Q(1, 2) and pr > 0 and xs and ys:
                break
        else:
            raise ItemError("no launch in these draws reads cleanly to a tenth of a second")
        xstep, ystep = xs[0], ys[0]
        xmax = xstep * math.ceil(land / float(xstep))
        if float(xmax) - land < 0.2 * float(xstep):
            xmax += xstep                   # keep the landing off the right edge
        ytop = ystep * math.ceil(top / ystep)
        if ytop - top < ystep / 5:
            ytop += ystep

        def height(t, g=float(g), v0=float(v0), h0=float(h0)):
            return h0 + v0 * t - g * t * t

        many = units.unit(unit).many
        what = case.text["what"]
        What = _cap(what)
        fig = context_curve(height, 0, float(xmax), 0, float(ytop), xstep=float(xstep), ystep=float(ystep),
                            xlabel="Time (seconds)", ylabel=f"Height ({many})", fit_title=True)
        stem = (f"{fill(case, 'setup', {'h0': h0, 'v0': v0})} The graph shown gives the height y, in {many}, "
                f"of {what} x seconds after launch. What is the best interpretation of the x-intercept of the "
                f"graph?")

        def said(kind, t):
            # units.qty: "1 second", never "1 seconds" (review of wave 2)
            return (f"{What} lands {units.qty(t, 'second')} after launch." if kind == "hit" else
                    f"{What} reaches the greatest height {units.qty(t, 'second')} after launch.")
        key = said("hit", zr)
        pool = {
            "max_z": ("took the x-intercept for the time of the greatest height", pair(said("max", zr), "max", zr)),
            "hit_p": ("used the time of the greatest height as the landing time", pair(said("hit", pr), "hit", pr)),
            "max_p": ("described the vertex rather than the x-intercept", pair(said("max", pr), "max", pr)),
        }
        why = "An x-intercept is where the height is zero, the moment the object lands."
        P = {"kind": "nlf_graph_meaning_alt1", "mode": mode, "h0": _r(h0), "v0": _r(v0), "g": _r(g),
             "case": case.id}
        return text_item("nlfunc.graph_meaning_alt1", "what a feature of a graph means", "easy", seed, stem,
                         key, sig("hit", zr), pick(pool, ["max_z", "hit_p", "max_p"]), rng, P, why, figure=fig)

    # y_int: an amount drawn over time from an exponential case
    for _ in range(25):
        case = _case(rng, "exponential", case_id, _stock_ok)
        start, pct = draw(rng, case, "start"), draw(rng, case, "pct")
        a, r, sign = Q(start), Q(pct) / 100, case.sign
        base = 1 + sign * r
        span = max([s for s in SPANS if s <= int(case.roles["t"].hi)], default=None)
        if span is None or base <= 0:
            continue
        top = max(a, a * base ** span)
        steps = [s for s in _nice_steps(top) if (a / s).denominator == 1 and a / s >= 2
                 and 4 <= math.ceil(top / s) <= 10]
        if steps:
            break
    else:
        raise ItemError("no amount in these draws sits on a readable gridline")
    ystep = steps[0]
    ytop = ystep * math.ceil(top / ystep)
    if ytop - top < ystep / 5:
        ytop += ystep
    period, one, many = _period(case)
    xstep = 1 if span <= 6 else 2

    def amount(t, a=float(a), b=float(base)):
        return a * b ** t

    yd = case.text["y_def"]
    fig = context_curve(amount, 0, span, 0, float(ytop), xstep=xstep, ystep=float(ystep),
                        xlabel=f"Time ({many})", ylabel=_axis_title(case), dots=[(0, float(a))],
                        fit_title=True)
    A = _amt(a)
    start_at = _at_start(case)
    later = _when(case, span)
    change = "increase" if sign > 0 else "decrease"
    art = "An" if change == "increase" else "A"
    ym = _mid(yd)      # "the boutique's yearly sales, in dollars," before more of the sentence (review of wave 2)
    key = f"The model estimates {A} for {ym} {start_at}."
    pool = {
        "later": ("attached the starting value to the end of the graph",
                  pair(f"The model estimates {A} for {ym} {later}.", "later", a)),
        "total": (f"read the starting value as the total {change} over the graph",
                  pair(f"{art} {change} of {A} in {ym} over the {span} {many} shown.", "total", a)),
        "each": (f"read the starting value as the {change} each {one}",
                 pair(f"{art} {change} of {A} in {ym} each {one}.", "each", a)),
    }
    stem = (f"{_scene(case)} The graph shown models {yd}, where x is {case.text['t_def']}. What is the best "
            f"interpretation of "
            f"the y-intercept of the graph in this context?")
    why = f"The y-intercept is the model's value at x = 0, which is {start_at}."
    P = {"kind": "nlf_graph_meaning_alt1", "mode": "y_int", "a": _r(a), "case": case.id}
    return text_item("nlfunc.graph_meaning_alt1", "what a feature of a graph means", "easy", seed, stem, key,
                     sig("start", a), pick(pool, ["later", "total", "each"]), rng, P, why, figure=fig)


TEMPLATES = {
    "nlfunc.interpret_rate_alt2": interpret_rate_alt2,
    "nlfunc.graph_meaning_alt1": graph_meaning_alt1,
}
