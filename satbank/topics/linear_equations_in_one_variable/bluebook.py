"""The 27 Linear Equations in One Variable items of the Bluebook practice tests
4 to 11, encoded as the parameters that reproduce them (math wave m1, C2).

No answer is written here: `math_wave.py status` drives each template with the
item's own numbers and compares against `material/bluebook/transcript.json`.
Bluebook items stay out of `sources.py`, `material/keys` and
`material/transcripts`, so the official fidelity figures are untouched.

Where a template keeps a named pool, `wrongs` names the printed wrong answers
in printed order. Thirteen items are new kinds of question, written for this
file in `families/newkinds.py`.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.algebra import reciprocal, solve, then_value
from .families.context import context_solve, model_context
from .families.easy import context_part, count_solutions_easy, then_value_easy
from .families.newkinds import (chunk_expression, combined_total, context_decrease,
                                context_two_items, grouped_sum, model_fixed_rate,
                                no_solution_coef, same_solution, times_more)

ALL: list[Source] = [
    # ------------------------------------------------------------- test 4
    S("t4.m1.4", lambda r: model_context(r, 0, shape="phrase", var="x", mult=8, add=3,
                                         total=83)),
    S("t4.m1.7", lambda r: context_solve(r, 0, scene="coupon", n=9, price=10, off=63,
                                         name="Nasir", thing="storage bins", fmt="spr")),
    S("t4.m1.13", lambda r: reciprocal(r, 0, var="x", a=8, b=5, c=8, fmt="spr")),
    S("t4.m2.15", lambda r: times_more(r, 0, scene="vote", m=3, d=15000,
                                       thing="library", fmt="mcq",
                                       wrongs=["difference", "larger",
                                               "times_difference"])),
    S("t4.m2.17", lambda r: no_solution_coef(r, 0, var="x", letter="p", a=-3, k=21,
                                             d=84, first=True, fmt="mcq",
                                             wrongs=["zero", "rhs_over_both",
                                                     "rhs_over_k"])),
    # ------------------------------------------------------------- test 5
    S("t5.m1.11", lambda r: then_value_easy(r, 0, shape="divide", var="x", a=4, k=-7,
                                            d=-24, frame="if_value", fmt="mcq",
                                            wrongs=["rhs", "neg_solved", "solved"])),
    S("t5.m2.6", lambda r: then_value(r, 0, shape="standard", a=6, b=0, c=0, d=12,
                                      var="n", m=1, k=4, fmt="spr")),
    # ------------------------------------------------------------- test 6
    S("t6.m1.1", lambda r: grouped_sum(r, 0, var="p", a=3, b=8, c=10, order="after",
                                       frame="displayed", fmt="mcq",
                                       # the page prints the key as its only
                                       # negative, which `assemble` refuses, so
                                       # one negative slip is offered with them
                                       wrongs=["inner_sign", "outer_sign",
                                               "both_signs", "reversed"])),
    # the page's 20, 60 and 80 are days checked against the estimate, not
    # slips, so the template's own named slips print in their place
    S("t6.m1.10", lambda r: context_decrease(r, 0, scene="cups", start=4500, rate=70,
                                             left=1700, fmt="mcq",
                                             wrongs=["remaining", "start", "used_up"])),
    S("t6.m2.10", lambda r: same_solution(r, 0, shape="divide", var="x", a=7, p=2, q=-3,
                                          d=63, wrongs=["sub_factor", "const_only",
                                                        "const_only_add"])),
    # ------------------------------------------------------------- test 7
    S("t7.m1.4", lambda r: model_fixed_rate(r, 0, scene="grocery", var="p", f=2,
                                            r=F(19, 10), total=F(48, 5), name="Lorenzo",
                                            wrongs=["sub_fixed", "swapped_first",
                                                    "reversed"])),
    S("t7.m1.13", lambda r: then_value(r, 0, shape="standard", a=F(6, 7), b=18, c=0,
                                       d=54, var="p", m=7, k=0, fmt="spr")),
    S("t7.m1.21", lambda r: combined_total(r, 0, scene="cars", m=3, a=15, x=87,
                                           fmt="spr")),
    S("t7.m2.1", lambda r: context_part(r, 0, scene="charity", total=165, part=130,
                                        fmt="mcq", wrongs=["part", "total", "sum"])),
    S("t7.m2.8", lambda r: then_value_easy(r, 0, shape="scale", var="x", a=8, d=6, m=9,
                                           frame="if_value", fmt="mcq",
                                           wrongs=["ratio_plus_rhs", "solved",
                                                   "ratio_times_x"])),
    # ------------------------------------------------------------- test 8
    S("t8.m1.6", lambda r: solve(r, 0, shape="standard", a=1, b=F(13, 5), c=0,
                                 d=F(14, 5), cf_l=True, var="x", frame="displayed",
                                 decimal=True, fmt="spr")),
    S("t8.m2.15", lambda r: context_decrease(r, 0, scene="bowl", start=20, rate=4,
                                             left=9, fmt="mcq",
                                             wrongs=["per_time", "sub_time",
                                                     "remaining"])),
    S("t8.m2.16", lambda r: chunk_expression(r, 0, var="x", p=4, q=3, a=9, b=2, c=8,
                                             d=18, lead=True, fmt="mcq",
                                             wrongs=["sign", "solved", "neg_solved"])),
    # ------------------------------------------------------------- test 9
    S("t9.m1.2", lambda r: same_solution(r, 0, shape="move", var="x", a=16, b=30,
                                         d=190, wrongs=["constant", "twice", "rhs"])),
    S("t9.m1.9", lambda r: model_fixed_rate(r, 0, scene="payments", var="p", f=37, r=16,
                                            total=165, name="John", thing="microscope",
                                            wrongs=["sub_fixed", "swapped_sub",
                                                    "swapped"])),
    S("t9.m2.1", lambda r: solve(r, 0, shape="standard", a=1, b=7, c=0, d=357, var="w",
                                 frame="displayed", fmt="mcq",
                                 wrongs=["add_constant", "right_side",
                                         "sub_coefficient"])),
    # ------------------------------------------------------------ test 10
    S("t10.m1.10", lambda r: then_value_easy(r, 0, shape="scale_shift", var="x", a=4,
                                             b=2, d=12, m=4, frame="if_value",
                                             fmt="mcq",
                                             wrongs=["no_const", "added_again",
                                                     "solved"])),
    S("t10.m2.12", lambda r: count_solutions_easy(r, 0, outcome="many", var="x",
                                                  words="text", frame="given", a=66,
                                                  b=0, flip=False, mirror=True)),
    S("t10.m2.13", lambda r: context_two_items(r, 0, scene="party", p1=3, n1=10, p2=1,
                                               total=71, name="Vivian", fmt="spr")),
    # ------------------------------------------------------------ test 11
    S("t11.m1.2", lambda r: same_solution(r, 0, shape="move", var="x", a=4, b=1, d=33,
                                          wrongs=["constant", "coef_plus_const",
                                                  "negated"])),
    S("t11.m1.17", lambda r: model_context(r, 0, shape="base_after", var="t", base=950,
                                           hrs=3, rate=50, total=1150, thing="a bus")),
    S("t11.m2.6", lambda r: solve(r, 0, shape="standard", a=10, b=0, c=0, d=86, var="x",
                                  frame="displayed", fmt="spr")),
]

EXCLUDED: dict[str, str] = {}
