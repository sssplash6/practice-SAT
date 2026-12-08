"""Task 3 wave 2 audit solvers (merged into audit.AUDITS at the end of audit.py). Written from the mathematics;
imports only audit.py's own helpers (r, S, pick), never a family module."""

from __future__ import annotations

from fractions import Fraction as F                                     # noqa: F401

from .audit import S, pick, r                                           # noqa: F401


def vertex_value_alt1(p):
    # h0 + v0 t - g t^2 (or -g(t - p)^2 + K, the same parabola) turns where its derivative v0 - 2 g t is zero
    v0, g = r(p["v0"]), r(p["g"])
    return float(v0 / (2 * g))


def quad_fit_alt1(p):
    # the parabola through (0, h0) with its vertex at (v0/(2g), h0 + v0^2/(4g)): solve for its coefficient from
    # the two printed facts, then evaluate at the asked time
    h0, v0, g, t = r(p["h0"]), r(p["v0"]), r(p["g"]), r(p["t"])
    tp = v0 / (2 * g)
    k = h0 + v0 * tp - g * tp * tp
    a = (h0 - k) / tp ** 2
    return float(k + a * (t - tp) ** 2)


AUDITS: dict = {
    "nlf_vertex_value_alt1": vertex_value_alt1,
    "nlf_quad_fit_alt1": quad_fit_alt1,
}
