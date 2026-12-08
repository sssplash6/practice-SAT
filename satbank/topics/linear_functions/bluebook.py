"""The 42 Linear Functions items of the Bluebook practice tests 4 to 11.

Each record drives a template with the printed item's own numbers, in the
pattern of `sources.py`, and names College Board's three wrong answers through
the template's named pool where it has one. No answer is written here: the
check reads it from `material/bluebook/transcript.json`. These items stay out
of `material/keys`, `material/transcripts` and `sources.py`.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.basic import evaluate
from .families.define import define_line, from_table, table_facts, x_intercept
from .families.easy import (interpret_constant_easy1, interpret_slope_easy1,
                            model_value_easy1, model_value_easy2)
from .families.graph import graph_read
from .families.printed import (coefficient_easy1, describe_growth, fee_and_rate,
                               intercept_sum, parameter_value, quotient_table,
                               shift_constant, slope_of_rule, solve_input,
                               table_shifted, tiered_from_total, y_intercept_easy1)
from .families.variety import tiered_cost_alt1

T9_TABLE = ("The table shows three values of x and their corresponding values of y. There "
            "is a linear relationship between x and y. Which of the following equations "
            "represents this relationship?")

ALL: list[Source] = [
    # ---------------------------------------------------------- test 4
    S("t4.m1.5", lambda r: interpret_slope_easy1(r, 0, ctx=5, m=25, b=100,
                                                 wrongs=["start_as_rate", "after_one",
                                                         "count"])),
    S("t4.m1.8", lambda r: from_table(r, 0, mode="affine", m=3, b=29, xs=[0, 1, 2],
                                      name="f", var="x", frame=1, wrong_style="outputs")),
    S("t4.m2.7", lambda r: evaluate(r, 0, m=7, b=1, x0=7, name="f",
                                    frame="given_equation", fmt="spr")),
    S("t4.m2.14", lambda r: slope_of_rule(r, 0, mode="parallel", m=2, b=3, name="f",
                                          fmt="spr")),
    # ---------------------------------------------------------- test 5
    S("t5.m1.2", lambda r: model_value_easy1(r, 0, ctx=5, b=90, m=10, x=4, fmt="mcq",
                                             wrongs=["grouped", "count_for_rate", "start"]),
      "source lists the options descending"),
    S("t5.m1.3", lambda r: y_intercept_easy1(r, 0, given="graph", m=F(-16, 11), b=8,
                                             name="f", frame="of_f", span=(0, 11),
                                             wrongs=["origin", "slope", "sign"])),
    S("t5.m1.5", lambda r: describe_growth(r, 0, mode="table", cls="inc_lin", x0=-1,
                                           y0=16, k=1)),
    S("t5.m2.2", lambda r: graph_read(r, 0, ctx=1, m=F(1, 50), x=600, fmt="mcq")),
    S("t5.m2.3", lambda r: evaluate(r, 0, m=4, b=-3, x0=10, name="f", frame="defined_by",
                                    fmt="mcq", wrong="structural")),
    # ---------------------------------------------------------- test 6
    S("t6.m1.7", lambda r: model_value_easy2(r, 0, ctx=4, b=14, m=4, x=11, fmt="spr")),
    S("t6.m1.8", lambda r: coefficient_easy1(r, 0, m=1, b=30, x1=0, name="f",
                                             frame="when", fmt="mcq",
                                             wrongs=["sign", "neg_recip", "recip"])),
    S("t6.m1.26", lambda r: quotient_table(r, 0, m=4, c=3, D=24, ts=[-24, -6, 24],
                                           wrongs=["g_at_0", "slope", "x_int"])),
    S("t6.m2.1", lambda r: solve_input(r, 0, form="proportional", m=8, x=9, name="f",
                                       frame="does", fmt="mcq",
                                       wrongs=["coef", "minus", "plus"])),
    S("t6.m2.4", lambda r: describe_growth(r, 0, mode="graph", cls="inc_lin", k=F(1, 2),
                                           y0=0)),
    S("t6.m2.5", lambda r: y_intercept_easy1(r, 0, given="graph", m=4, b=-4, name="f",
                                             frame="of_graph",
                                             wrongs=["neg_xi_as_y", "xi_as_y", "sign"])),
    S("t6.m2.11", lambda r: interpret_constant_easy1(r, 0, ctx=5, b=9, m=14,
                                                     wrongs=["duration", "rate_b",
                                                             "maximum"])),
    # ---------------------------------------------------------- test 7
    S("t7.m1.10", lambda r: evaluate(r, 0, form="quotient", a=1, c=6, d=2, x0=4, name="f",
                                     frame="defined_by", fmt="mcq"),
      "source lists the options descending"),
    S("t7.m1.26", lambda r: tiered_cost_alt1(r, 0, ctx=6, a=52, b=26,
                                             wrongs=["first_const", "rate_minus",
                                                     "rate_both"])),
    S("t7.m2.6", lambda r: evaluate(r, 0, m=45, b=600, x0=50, name="f",
                                    frame="given_equation", fmt="spr")),
    S("t7.m2.22", lambda r: table_shifted(r, 0, m=5, x0=-4, y0=0, k=13,
                                          wrongs=["first_input", "first_input_shift",
                                                  "f_itself"])),
    S("t7.m2.23", lambda r: parameter_value(r, 0, k=15, p=7, qd=4,
                                            wrongs=["value_slope", "slope_value_input",
                                                    "no_value"])),
    # ---------------------------------------------------------- test 8
    S("t8.m1.1", lambda r: model_value_easy1(r, 0, ctx=6, m=30, x=2, fmt="mcq",
                                             wrongs=["one_unit", "count_added",
                                                     "one_more"])),
    S("t8.m1.8", lambda r: coefficient_easy1(r, 0, m=4, b=0, x1=7, name="f",
                                             frame="value", fmt="mcq",
                                             wrongs=["over_product", "over_input",
                                                     "over_coef"])),
    S("t8.m2.4", lambda r: fee_and_rate(r, 0, ctx=0, m=11, b=10,
                                        wrongs=["factored", "swapped_factored",
                                                "swapped"])),
    S("t8.m2.6", lambda r: solve_input(r, 0, form="proportional", m=6, x=9, name="g",
                                       frame="is", fmt="spr")),
    S("t8.m2.8", lambda r: y_intercept_easy1(r, 0, given="equation", m=F(1, 10), b=-2,
                                             name="f",
                                             wrongs=["b_as_x", "slope", "slope_as_x"])),
    # ---------------------------------------------------------- test 9
    S("t9.m1.7", lambda r: solve_input(r, 0, form="profit", m=5, b=-220, x=224,
                                       fmt="spr")),
    S("t9.m1.23", lambda r: describe_growth(r, 0, mode="percent", p=201)),
    S("t9.m2.7", lambda r: evaluate(r, 0, m=1, b=F(8, 11), x0=F(3, 11), name="f",
                                    frame="given_equation", fmt="spr")),
    S("t9.m2.8", lambda r: from_table(r, 0, mode="affine", m=-5, b=18, xs=[0, 1, 2],
                                      name="f", var="x", dep="y", labels=["x", "y"],
                                      context=T9_TABLE, wrong_style="outputs")),
    S("t9.m2.10", lambda r: x_intercept(r, 0, given="slope_intercept", m=7, b=-84,
                                        fmt="mcq")),
    S("t9.m2.12", lambda r: slope_of_rule(r, 0, mode="drain", ctx=0, m=4, b=300, name="w",
                                          fmt="mcq",
                                          wrongs=["start", "after_one", "empty_time"]),
      "source lists the options descending"),
    S("t9.m2.13", lambda r: coefficient_easy1(r, 0, m=1, b=45, x1=0, name="h",
                                              frame="value", fmt="spr")),
    # ---------------------------------------------------------- test 10
    S("t10.m1.5", lambda r: model_value_easy1(r, 0, ctx=7, b=40, m=3, x=5, fmt="mcq",
                                              wrongs=["start", "one_unit",
                                                      "count_for_rate"])),
    S("t10.m1.18", lambda r: intercept_sum(r, 0, m=4, a=-7, name="h",
                                           wrongs=["b_only", "slope_a", "sign_a"])),
    S("t10.m1.26", lambda r: tiered_from_total(r, 0, ctx=0, F=220, k=2, n=5, r=60,
                                               wrongs=["fee_const", "average",
                                                       "average_fee"])),
    S("t10.m2.7", lambda r: solve_input(r, 0, form="proportional", m=4, x=2, name="f",
                                        frame="does", fmt="spr")),
    S("t10.m2.9", lambda r: interpret_constant_easy1(r, 0, ctx=6, b=4, m=8,
                                                     wrongs=["duration", "maximum",
                                                             "rate_b"])),
    # ---------------------------------------------------------- test 11
    S("t11.m1.3", lambda r: define_line(r, 0, given="slope_intercept",
                                        phrase="passes_through", m=7, b=5, name="f")),
    S("t11.m1.27", lambda r: shift_constant(r, 0, ctx=0, x1=3331, x2=4500, y1=433,
                                            s=F(1, 7))),
    S("t11.m2.5", lambda r: solve_input(r, 0, form="scaled", a=9, bb=2, c=3, x=2,
                                        name="f", frame="does", fmt="mcq",
                                        wrongs=["sign", "outer", "no_outer"])),
    S("t11.m2.17", lambda r: table_facts(r, 0, ask="intercept", m=-4, b=36,
                                         xs=[1, 2, 3, 4], name="g", fmt="mcq")),
]

# Bluebook items no template reproduces, and why.
EXCLUDED: dict[str, str] = {}
