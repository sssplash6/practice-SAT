"""Task 3 wave 2 audit solvers (merged into audit.AUDITS at the end of audit.py). Written from the mathematics;
imports only audit.py's own helpers (r, S, pick), never a family module."""

from __future__ import annotations

import math
from fractions import Fraction as F                                     # noqa: F401

from .audit import S, pick, r                                           # noqa: F401


def interpret_rate_alt2(p):
    # one unit of the input is `step` of the statements' unit, and the percent belongs to that one unit
    return pick(p, S(int(p["step"]), "percent"))


def graph_meaning_alt1(p):
    if p["mode"] == "x_int":
        h0, v0, g = float(r(p["h0"])), float(r(p["v0"])), float(r(p["g"]))
        z = (v0 + math.sqrt(v0 * v0 + 4 * g * h0)) / (2 * g)       # h0 + v0 t - g t^2 = 0, t > 0
        return pick(p, S("hit", F(math.floor(z * 10 + 0.5), 10)))
    return pick(p, S("start", r(p["a"])))


AUDITS: dict = {
    "nlf_interpret_rate_alt2": interpret_rate_alt2,
    "nlf_graph_meaning_alt1": graph_meaning_alt1,
}
