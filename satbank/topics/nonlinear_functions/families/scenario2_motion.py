"""Task 3 wave 2 scenario siblings (spec/meeting-2026-12-07/scenarios/WAVE2.md). See families/scenario.py for the
pattern and its helpers. Registered through TEMPLATES below (nonlinear_functions/__init__.py merges it).

  nlfunc.vertex_value_alt1   motion   the time a launched object is highest: read off a vertex form
                                      h(t) = −16(t − p)² + K (medium), or found as −b/(2a) from
                                      y = −16x² + v0x + h0 (hard). The parent's named wrong answers: the
                                      coefficient without its sign, the greatest value rather than the input,
                                      dividing without the factor 2, swapping the coefficients, the constant term.
  nlfunc.quad_fit_alt1       motion   the parent's vertex_value mode: from the initial height, the greatest
                                      height and the time it is reached, the height at a later time (hard),
                                      as MCQ and as a grid-in.

Both read feet cases only (`where=` on the unit): with g = 4.9 the time of the greatest height v0/9.8 is a
repeating decimal for every meter case's launch speed. Launch speeds are kept to multiples of 8 feet per second,
so that time is a whole number of quarter seconds. quad_fit_alt1 also leaves out the objects that are caught,
tipped, burst or drift down on a parachute (scenario.NO_LANDING): it asks for a height after the peak.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ....scenarios import draw, fill, pool, units
from ..common import MINUS, q, value_item
from .scenario import G, NO_LANDING, WAVE, _cap, _motion, _scene, _spread_fit, _term, _val  # noqa: F401

__all__ = ["vertex_value_alt1", "quad_fit_alt1", "TEMPLATES"]


def _r(v) -> list:
    v = Q(v)
    return [v.numerator, v.denominator]


def _feet(where=None):
    return lambda c: c.roles["h0"].unit == "foot" and (where is None or where(c))


_LAUNCHES: dict = {}


def _launches(case) -> int:
    """How many (launch height, launch speed) pairs this case's grid offers with the speed a multiple of 8."""
    if case.id not in _LAUNCHES:
        _LAUNCHES[case.id] = (len(case.roles["h0"].grid())
                              * sum(1 for v in case.roles["v0"].grid() if Q(v) % 8 == 0))
    return _LAUNCHES[case.id]


def _launch(rng: random.Random, case_id=None, where=None):
    """A feet case with a launch speed that is a multiple of 8 feet per second (the peak on a quarter second).
    The speed is redrawn within the case. A case is kept in proportion to how many such launches its grid
    offers: drawn as often as the others, a case with a short grid (the teeterboard: 14 distinct items in 65
    draws) repeated whole items within 40 draws (review of wave 2, as graph_context_alt6 does in wave 1)."""
    ok = _feet(where)
    gmax = max((_launches(c) for c in pool("motion", WAVE) if ok(c)), default=1) if case_id is None else 1
    for _ in range(40):
        case, unit, g, h0, v0 = _motion(rng, case_id, ok)
        if case_id is None and rng.random() > _launches(case) / gmax:
            continue
        for _ in range(16):
            if v0 % 8 == 0:
                return case, g, h0, v0
            v0 = Q(draw(rng, case, "v0"))
        raise ItemError("no launch speed in this case puts the peak on a quarter second")
    raise ItemError("no case kept in these draws")


def _short(v) -> bool:
    """An option a page prints: a terminating decimal of at most three places."""
    v = q(v)
    return _term(v) and (v * 1000).denominator == 1


def _sane(key, pool: list) -> list:
    """Wrong answers a student could believe: printable, not negative, and within 50 times the key."""
    key = q(key)
    out = []
    for m in pool:
        if m.value is None:
            continue
        v = q(m.value)
        if v < 0 or not _short(v) or (key > 0 and v > 0 and (v >= 50 * key or 50 * v <= key)):
            continue
        out.append(m)
    return out


# ============================================== vertex_value: when is the launched object highest?

# the medium frame rarely has three readings below the key (only a launch height under the peak time);
# the hard frame's swapped and over-divided coefficients sit below it, so it carries D
VV_MEDIUM_W = (1, 2, 0.6, 1)
VV_HARD_W = (0.7, 1.2, 0.6, 4)


def vertex_value_alt1(rng: random.Random, seed: int, *, mode=None, case_id=None) -> object:
    """nlfunc.vertex_value for launched objects: the time the height model reaches its maximum."""
    mode = mode or rng.choices(["vertex", "standard"], weights=(2, 3))[0]
    case, g, h0, v0 = _launch(rng, case_id)
    what = case.text["what"]
    p = v0 / (2 * g)
    top = h0 + v0 ** 2 / (4 * g)
    P = {"kind": "nlf_vertex_value_alt1", "mode": mode, "h0": _r(h0), "v0": _r(v0), "g": _r(g),
         "case": case.id}

    if mode == "vertex":
        # the parent's fan frame: a vertex form with a negative coefficient, asked for the input of the maximum
        pool = [
            Mis("gave the coefficient outside the square without its negative sign", g),
            Mis(f"gave the greatest height rather than the time at which {what} reaches it", top),
            Mis("halved the number inside the square", p / 2),
            Mis(f"gave the time at which {what} is back at its launch height", 2 * p),
            Mis("gave the moment of launch, t = 0, rather than the time of the greatest height", q(0)),
        ]
        stem = (f"{_scene(case)} The function h defined by h(t) = {MINUS}{_val(g)}(t {MINUS} {_val(p)})² + "
                f"{_val(top)} models the height, in feet, of {what} t seconds after launch. According to the "
                f"model, at what time t, in seconds after launch, does {what} reach the greatest height?")
        why = (f"The square is never negative and its coefficient is negative, so the height is greatest when "
               f"t {MINUS} {_val(p)} = 0, that is, {units.qty(p, 'second')} after launch.")
        return value_item("nlfunc.vertex_value_alt1", "the time that maximises a height model", "medium",
                          seed, stem, p, _spread_fit(p, _sane(p, pool), rng, VV_MEDIUM_W), rng, P, why,
                          fmt_value=_val)

    # the parent's tickets frame: a standard-form model, asked where the maximum of its graph is
    pool = [
        Mis("divided by the coefficient of x² without the factor of 2", v0 / g),
        Mis(f"swapped the two coefficients in {MINUS}b/(2a)", g / (2 * v0)),
        Mis("swapped the two coefficients and left out the factor of 2", g / v0),
        Mis("divided by 4a, as in the formula for the greatest value, instead of by 2a", v0 / (4 * g)),
        Mis("gave the constant term", h0),
        Mis("gave the maximum value of y rather than the value of x at which it occurs", top),
        Mis("gave the coefficient of x, the launch speed", v0),
        Mis("took the maximum to be where the graph meets the y-axis, at x = 0", q(0)),
    ]
    stem = (f"{fill(case, 'setup', {'h0': h0, 'v0': v0})} The equation y = {MINUS}{_val(g)}x² + {_val(v0)}x + {_val(h0)} models "
            f"the height y, in feet, of {what} x seconds after launch. If this equation is graphed in the "
            f"xy-plane, at what value of x is the maximum of the graph?")
    why = (f"The maximum of a parabola is at x = {MINUS}b/(2a) = {_val(v0)}/{_val(2 * g)} = {_val(p)}.")
    return value_item("nlfunc.vertex_value_alt1", "the time that maximises a height model", "hard", seed,
                      stem, p, _spread_fit(p, _sane(p, pool), rng, VV_HARD_W), rng, P, why, fmt_value=_val)


# ============================================== quad_fit: a height from the peak and the start

QF_W = (1, 0.85, 1, 1.8)


def quad_fit_alt1(rng: random.Random, seed: int, *, fmt=None, case_id=None) -> object:
    """nlfunc.quad_fit's vertex_value mode for launched objects: the initial height, the greatest height and
    its time pin the parabola; the question asks for the height at a later time."""
    fmt = fmt or rng.choice(["mcq", "spr"])
    case, g, h0, v0 = _launch(rng, case_id, lambda c: c.id not in NO_LANDING)
    what = case.text["what"]
    p = v0 / (2 * g)
    top = h0 + v0 ** 2 / (4 * g)

    def height(t):
        return top - g * (t - p) ** 2

    # a later time on a half second, past the peak, the object still in the air and not back at its
    # launch height (where the answer would be a number the stem prints)
    times = [Q(k, 2) for k in range(1, 240) if Q(k, 2) > p and Q(k, 2) != 2 * p and height(Q(k, 2)) >= 1]
    if not times:
        raise ItemError("no half second after the peak with the object still in the air")
    t = rng.choice(times)
    key = height(t)
    d = t - p
    pool = [
        Mis("used the time of the maximum as the coefficient and the time itself as the distance",
            top - p * t ** 2),
        Mis("subtracted the square of the coefficient rather than the square of the time past the maximum",
            top - g ** 2),
        Mis("multiplied the time past the maximum by the initial height instead of squaring and scaling",
            top - d * h0),
        Mis("gave the greatest height rather than the height at the stated time", top),
        Mis("multiplied the coefficient by the time past the maximum rather than by its square", top - g * d),
        Mis("divided the rise to the maximum by the time it takes rather than by the square of that time",
            top - (top - h0) / p * d),
        Mis("subtracted the drop from the initial height rather than from the greatest height",
            h0 - g * d ** 2),
    ]
    pool = [m for m in _sane(key, pool) if m.value > 0]
    T, H0, K, Pt = (units.qty(t, "second"), units.qty(h0, "foot"), units.qty(top, "foot"),
                    units.qty(p, "second"))
    stem = (f"{_scene(case)} A quadratic function models the height, in feet, of {what} in terms of the time, "
            f"in seconds, after launch. The model indicates that {what} has an initial height of {H0} and "
            f"that, {Pt} after launch, {what} reaches a maximum height of {K}. Based on the model, what is the "
            f"height, in feet, of {what} {T} after launch?")
    a = (h0 - top) / p ** 2
    why = (f"The model is h = {_val(top)} {MINUS} {_val(-a)}(t {MINUS} {_val(p)})², where {_val(-a)} comes from "
           f"the rise of {_val(top - h0)} feet over {Pt}; at t = {_val(t)} the height is {_val(top)} {MINUS} "
           f"{_val(-a * d ** 2)} = {_val(key)}.")
    P = {"kind": "nlf_quad_fit_alt1", "mode": "vertex_value", "h0": _r(h0), "v0": _r(v0), "g": _r(g),
         "t": _r(t), "case": case.id}
    if fmt == "spr":
        return value_item("nlfunc.quad_fit_alt1", "a height from a fitted parabola", "hard", seed, stem, key,
                          pool, rng, P, why, fmt="spr")
    return value_item("nlfunc.quad_fit_alt1", "a height from a fitted parabola", "hard", seed, stem, key,
                      _spread_fit(key, pool, rng, QF_W), rng, P, why, fmt_value=_val)


TEMPLATES: dict = {
    "nlfunc.vertex_value_alt1": vertex_value_alt1,
    "nlfunc.quad_fit_alt1": quad_fit_alt1,
}
