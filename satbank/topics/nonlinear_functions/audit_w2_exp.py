"""Task 3 wave 2 audit solvers (merged into audit.AUDITS at the end of audit.py). Written from the mathematics;
imports only audit.py's own helpers (r, S, pick), never a family module."""

from __future__ import annotations

from fractions import Fraction as F                                     # noqa: F401

from ...audit import AuditError
from .audit import S, pick, r                                           # noqa: F401


def exp_fit_alt1(p):
    """A table or a start: the model starts at a and is multiplied by 1 ± r each period. From a start and one
    later value: the one option that starts at the printed start and passes through the printed later value
    (to its printed rounding)."""
    if p["mode"] != "balance":
        return pick(p, S(r(p["a"]), 1 + int(p["sign"]) * r(p["r"])))
    a, later, n = r(p["a"]), r(p["later"]), int(p["n"])
    tol = F(1, 2 * 10 ** int(p["places"]))
    hits = []
    for i, s in enumerate(p["sigs"]):
        head, base = F(int(s[0]), int(s[1])), F(int(s[2]), int(s[3]))
        if head == a and abs(head * base ** n - later) <= tol:
            hits.append(i)
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} options start at {a} and reach {later} after {n} periods")
    return p["texts"][hits[0]]


def interpret_initial_alt3(p):
    """The coefficient and the y-intercept are both the model's value at 0: a(b)^0 = a."""
    return pick(p, S("start"))


def exp_steps_alt2(p):
    a, rate, sign = r(p["a"]), r(p["r"]), int(p["sign"])
    factor = 1 + sign * rate
    if p["mode"] in ("drop", "chain"):
        return float(a * factor ** int(p["n"]))
    # the table prints a·factor^1, ^2, ^3; the asked value of the input is the step whose value rounds to the
    # printed target
    target, tol = r(p["target"]), F(1, 2 * 10 ** int(p["places"]))
    hits = [k for k in range(1, 60) if abs(a * factor ** k - target) <= tol]
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} steps reach the printed target {target}")
    return pick(p, S(hits[0]))


AUDITS: dict = {
    "nlf_exp_fit_alt1": exp_fit_alt1,
    "nlf_interpret_initial_alt3": interpret_initial_alt3,
    "nlf_exp_steps_alt2": exp_steps_alt2,
}
