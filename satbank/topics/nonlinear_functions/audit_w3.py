"""Task 3 wave 3 audit solvers, row W3b (merged into audit.AUDITS at the end of audit.py). Written from the
mathematics; imports only audit.py's own helpers (r, S, pick), never a family module. None reads the case."""

from __future__ import annotations

from ...audit import AuditError
from .audit import S, pick, r


def exp_evaluate_easy1_alt1(p):
    """f(x) = a · b^x at a whole-number input."""
    x0 = r(p["x0"])
    if x0.denominator != 1:
        raise AuditError("a whole-number input is expected here")
    return float(r(p["a"]) * r(p["base"]) ** int(x0))


def exp_anchor_alt2(p):
    """The value one period in is v and each period multiplies by the factor, so the start is v / factor."""
    factor = r(p["factor"])
    if factor <= 0:
        raise AuditError("a factor must be positive")
    return pick(p, S(r(p["v"]) / factor, factor))


def y_intercept_easy2_alt2(p):
    """A(a)^0 = A for any positive a; a(b)^0 + c = a + c."""
    if p["mode"] == "initial":
        return float(r(p["a"]))
    return pick(p, S(0, int(p["a"]) + int(p["c"])))


def build_expression_alt1(p):
    """Area = width × length with width w, so the length is the other factor; volume = height × length ×
    width with the width d less than the length x."""
    if p["mode"] == "length":
        return pick(p, S("w+d"))
    h, d = r(p["h"]), r(p["d"])
    if h <= 0 or d <= 0:
        raise AuditError("a height and an offset must be positive")
    return pick(p, S(h, d, "minus"))


AUDITS = {
    "nlf_exp_evaluate_easy1_alt1": exp_evaluate_easy1_alt1,
    "nlf_exp_anchor_alt2": exp_anchor_alt2,
    "nlf_y_intercept_easy2_alt2": y_intercept_easy2_alt2,
    "nlf_build_expression_alt1": build_expression_alt1,
}
