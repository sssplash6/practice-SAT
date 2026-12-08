"""The Bluebook practice-test items (tests 4 to 11) of Equivalent Expressions,
encoded as the parameters that reproduce them.

Kept apart from `sources.py`: these items are never part of the official set,
so the fidelity figure and the coverage check stay as they are. No answer is
written here; `tools/math_wave.py status` drives each template with the item's
own numbers and compares against `material/bluebook/transcript.json`.

Four items filed under this topic are literal equations ("which equation
correctly expresses C in terms of P and N"), which the official transcripts put
under nonlinear_equations_and_systems; they are left for the lead to reassign
and are neither encoded nor excluded here: t6.m1.17, t7.m1.19, t8.m1.17,
t9.m1.10.
"""

from __future__ import annotations

from ...topic import S, Source
from .families.basics import add_polys, combine_like, distribute
from .families.bluebook_kinds import (combine_like_easy, exponent_solve,
                                      factor_unknown, gcf_common, gcf_constant,
                                      growth_root, monomial_exponents,
                                      radical_rescale, rational_rewrite,
                                      square_plus)
from .families.factoring import factor_gcf

ALL: list[Source] = [
    # ---------------------------------------------------------------- test 4
    S("t4.m1.21", lambda r: exponent_solve(r, 0, shape="radical_product", c=6, n=5,
                                           q=3, e=9, s=8, k=2)),
    S("t4.m1.23", lambda r: factor_unknown(r, 0, shape="integer", L=4, C=45,
                                           neg=True, wrongs=["b_h", "b_k", "c_h"])),
    S("t4.m2.3", lambda r: combine_like(r, 0, shape="same_power", a=12, b=-5, k=3,
                                        var="x", slips="exponent", frame="which_sp")),
    # ---------------------------------------------------------------- test 5
    S("t5.m2.4", lambda r: gcf_common(r, 0, shape="two_var", var="x", var2="y",
                                      A=16, a=3, b=2, B=14, c=1, d=1, g=2, neg=False,
                                      frame="which_sp",
                                      wrongs=["second_out", "no_reduce", "drop_y"])),
    S("t5.m2.17", lambda r: add_polys(r, 0, op="difference", P=[8, 0, 0, 8],
                                      R=[-2, 0, 0, 1], var="x", frame="which_sp",
                                      slips="partial")),
    S("t5.m2.23", lambda r: rational_rewrite(r, 0, shape="monomial_sum", var="a",
                                             var2="k", A=42,
                                             wrongs=["add_num", "add_mult", "no_mult"])),
    # ---------------------------------------------------------------- test 6
    S("t6.m1.12", lambda r: square_plus(r, 0, shape="plus", var="x", a=11, b=5,
                                        frame="which_sp",
                                        wrongs=["unsquared_const", "no_double_no_b",
                                                "no_middle_wrong_b"])),
    S("t6.m2.8", lambda r: gcf_common(r, 0, shape="trinomial", var="x", A=5, a=5,
                                      B=-6, b=4, C=8, c=3, frame="which_sp",
                                      wrongs=["drop_last", "last_out", "lead_out"])),
    S("t6.m2.20", lambda r: exponent_solve(r, 0, shape="root_eq", base=4, k=8, n=3,
                                           m=7)),
    S("t6.m2.23", lambda r: growth_root(r, 0, base="1.84", n=4, fname="f",
                                        wrongs=["per_n", "base_n", "whole"])),
    # ---------------------------------------------------------------- test 7
    S("t7.m2.9", lambda r: gcf_common(r, 0, shape="trinomial", var="x", A=23, a=3,
                                      B=2, b=2, C=9, c=1, frame="which_sp",
                                      wrongs=["lead_out", "last_out_raw", "sum_out"])),
    S("t7.m2.10", lambda r: add_polys(r, 0, op="sum", P=[7, 5, 0, 9],
                                      R=[-5, 0, 5, 6], var="x", frame="which_sp",
                                      slips="powers")),
    S("t7.m2.17", lambda r: monomial_exponents(r, 0, shape="quotient",
                                               names=("h", "q"), a=15, b=7, c=5,
                                               d=21,
                                               wrongs=["divide", "numerator",
                                                       "divide_numerator"])),
    # ---------------------------------------------------------------- test 8
    S("t8.m1.4", lambda r: add_polys(r, 0, op="sum", P=[-9, 1, 2], R=[1, 6, 1],
                                     var="x", frame="which_sp", slips="signs")),
    S("t8.m1.14", lambda r: gcf_constant(r, 0, var="y", letter="r", r=6, a=15, b=9,
                                         m=5, n=4, neg=True)),
    S("t8.m2.18", lambda r: radical_rescale(r, 0, var="a", m=11, n=12,
                                            wrongs=["kept_index", "square_top",
                                                    "top_index"])),
    # ---------------------------------------------------------------- test 9
    S("t9.m1.5", lambda r: factor_gcf(r, 0, shape="monomial", a=9, b=5, e=2, f=1,
                                      var="x", frame="which_sp")),
    S("t9.m2.2", lambda r: distribute(r, 0, shape="paren_const", k=16, e=1, b=15,
                                      c=0, var="x", frame="which_sp",
                                      slips="constant")),
    S("t9.m2.25", lambda r: rational_rewrite(r, 0, shape="unsimplified", var="x",
                                             var2="y", a=12, b=8,
                                             wrongs=["add_prod", "add_all",
                                                     "prod_den"])),
    # --------------------------------------------------------------- test 10
    S("t10.m1.11", lambda r: monomial_exponents(r, 0, shape="product",
                                                names=("m", "q", "z"),
                                                first=(4, 4, -1), second=(1, 5, 3),
                                                wrongs=["multiply", "drop_neg",
                                                        "subtract"])),
    S("t10.m2.17", lambda r: rational_rewrite(r, 0, shape="common_bracket", var="x",
                                              A=8, B=3, C=2, r=7,
                                              wrongs=["bracket_left", "constants_bare",
                                                      "constants_coef"])),
    S("t10.m2.25", lambda r: factor_unknown(r, 0, shape="parameter", L=3, s=2, M=14,
                                            b0=7,
                                            wrongs=["b_zero", "times_s",
                                                    "times_lead"])),
    # --------------------------------------------------------------- test 11
    S("t11.m1.11", lambda r: gcf_common(r, 0, shape="two_var", var="t", var2="s",
                                        A=64, a=2, b=3, B=56, c=3, d=1, g=4,
                                        neg=True, frame="which",
                                        wrongs=["no_reduce", "undivided",
                                                "drop_y"])),
    S("t11.m2.1", lambda r: combine_like_easy(r, 0, shape="xxy", var="x", var2="y",
                                              a=6, b=5, c=4, frame="which",
                                              wrongs=["all_first", "all_second",
                                                      "multiply"])),
    S("t11.m2.20", lambda r: exponent_solve(r, 0, shape="chain", n=3, m=2, u=9, w=7,
                                            a=3, d=1)),
]

EXCLUDED: dict[str, str] = {}
