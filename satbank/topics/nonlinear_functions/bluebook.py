"""The Bluebook practice-test items (tests 4 to 11) filed under Nonlinear Functions.

Each record drives a template with the printed item's own numbers and, where the
template keeps a named pool, names the printed wrong answers in printed order.
No answer is written here: `math_wave.py status` compares the engine's answer
with `material/bluebook/transcript.json`. These items never enter `sources.py`
or the official material.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.bb_easy import (evaluate_easy3, factor_from_zeros, graph_meaning,
                               graph_read, graph_values, interpret_statement,
                               shift_graph, solve_quadratic, x_intercept_easy1,
                               y_intercept_easy2)
from .families.bb_more import (abs_solve, build_square, exp_constants, exp_doubling,
                               exp_fit, exp_model_alt1, exp_roman, factored_param,
                               form_shows, quad_constants, radical_must, shift_rule)
from .families.evaluate import evaluate, exp_evaluate
from .families.exp_forms import exp_rate, exp_two_points
from .families.exponential import exp_model
from .families.interpret import quad_feature
from .families.m1_easy import exp_model_easy1
from .families.quadratic import vertex_value
from .families.word import build_expression

ALL: list[Source] = [
    # ------------------------------------------------------------- test 4
    S("t4.m1.16", lambda r: interpret_statement(
        r, 0, ctx="bank", a=206, b=F(1034, 1000), y0=1957, t=5,
        wrongs=["input_dollars", "times", "total_every"])),
    S("t4.m1.18", lambda r: build_square(
        r, 0, d=176, unit="inches",
        wrongs=["perimeter_side", "times_quarter", "times_both"])),
    S("t4.m1.26", lambda r: quad_constants(
        r, 0, mode="vertex_sum", h=9, k=-14, j=2, down=5,
        wrongs=["minus_h", "downward", "vertex_y"])),
    S("t4.m1.27", lambda r: exp_two_points(r, 0, mode="shifted", a=5, b=F(13, 7),
                                           shift=15, name="f")),
    S("t4.m2.9", lambda r: exp_evaluate(r, 0, a=270, base=F(1, 10), x0=0, name="f",
                                        frame=0, places=1, bracket=False,
                                        wrongs=["linear", "no_coefficient",
                                                "times_base"])),
    S("t4.m2.18", lambda r: vertex_value(r, 0, form="factored", ask="location", r1=10,
                                         r2=-13, name="f",
                                         wrongs=["product", "one_zero", "flip_first"])),
    S("t4.m2.19", lambda r: quad_feature(r, 0, mode="vertex", den=9, h=7, k=3, cap=10,
                                         wrongs=["min_h", "start_k", "start_h"])),
    S("t4.m2.23", lambda r: exp_rate(r, 0, mode="percent_from_period", a=5470,
                                     base=F(64, 100), k=12,
                                     wrongs=["monthly", "base_over_k", "base"])),

    # ------------------------------------------------------------- test 5
    S("t5.m1.21", lambda r: factored_param(r, 0, p=14, z=24)),
    S("t5.m1.23", lambda r: build_expression(r, 0, mode="volume", h=9, d=7, thing=0,
                                             wrongs=["both", "height_factor", "plus"]),
      "the printed item is a general right rectangular prism; the template's stem "
      "frames the same prism as a park ranger's animal house"),
    S("t5.m1.24", lambda r: exp_roman(r, 0, mode="min_at",
                                      kinds=["exp_shift", "exp_coef"],
                                      nums=(3, 6, 3, 0, 6),
                                      wrongs=["I only", "II only", "I and II"])),
    S("t5.m1.26", lambda r: quad_constants(r, 0, mode="zeros_sum", r1=7, r2=-3,
                                           wrongs=["a_one", "sum", "flip"])),
    S("t5.m1.27", lambda r: shift_rule(r, 0, mode="input_sub", roots=(2, -6), c=7)),
    S("t5.m2.9", lambda r: graph_meaning(r, 0, mode="x_int", ctx=0, h0=10, p=F(2, 10),
                                         wrongs=["max_z", "max_p", "hit_p"])),
    S("t5.m2.10", lambda r: interpret_statement(
        r, 0, ctx="kinetic", c=9, t=34, wrongs=["ten_speed", "swap", "swap_scaled"])),
    S("t5.m2.25", lambda r: exp_constants(r, 0, mode="months", A=260, r=F(4, 100), p=6,
                                          qq=4,
                                          wrongs=["year", "inverted", "numerator"])),

    # ------------------------------------------------------------- test 6
    S("t6.m1.5", lambda r: graph_read(r, 0, mode="increasing", h=2, k=28,
                                      wrongs=["past", "after", "late"])),
    S("t6.m1.9", lambda r: interpret_statement(
        r, 0, ctx="mammals", a=1800, b=F(102, 100),
        wrongs=["factor_count", "factor_rise", "rise"])),
    S("t6.m1.13", lambda r: evaluate_easy3(r, 0, form="linear_den", name="h", fmt="spr",
                                           k=8, m=5, d=6, x0=2)),
    S("t6.m1.15", lambda r: graph_values(r, 0, mode="start", top=9, h=4, d=4,
                                         mo="November", yr=2012,
                                         wrongs=["origin", "later", "max"])),
    S("t6.m1.21", lambda r: quad_constants(r, 0, mode="graph_bc", A=2, h=-1, k=-6)),
    S("t6.m1.25", lambda r: exp_model_alt1(r, 0, ctx=0, a=40, r=F(190, 100),
                                           wrongs=["small", "raw_rate", "whole"])),
    S("t6.m2.24", lambda r: radical_must(r, 0, p=24, qv=24, neg=True,
                                         wrongs=["f0_pos", "f0_neg", "a_big"])),

    # ------------------------------------------------------------- test 7
    S("t7.m1.7", lambda r: x_intercept_easy1(r, 0, lead=3, roots=[14, -5, -4],
                                             fmt="spr")),
    S("t7.m1.8", lambda r: graph_meaning(r, 0, mode="y_int", ctx=0, a=225,
                                         b=F(94, 100),
                                         wrongs=["later", "decrease", "percent"])),
    S("t7.m1.16", lambda r: abs_solve(r, 0, k=4, m=5, target=-15,
                                      wrongs=["neg_kx", "input", "times_coef"])),
    S("t7.m1.17", lambda r: form_shows(r, 0, mode="f0", c0=33, base=F(3, 2), name="f",
                                       style="caret",
                                       wrongs=["shift_plus1", "shift_minus1",
                                               "shift_minus2"])),
    S("t7.m1.18", lambda r: exp_doubling(r, 0, mode="time", a=40000, k=790, fmt="mcq",
                                         wrongs=["base", "twice", "start"])),
    S("t7.m1.27", lambda r: vertex_value(r, 0, form="factored", ask="location", r1=2,
                                         r2=-15, name="f", fmt="spr")),
    S("t7.m2.3", lambda r: graph_read(r, 0, mode="vertex", h=0, k=2, a=3,
                                      wrongs=["sign", "sign_up", "up"])),
    S("t7.m2.7", lambda r: evaluate_easy3(r, 0, form="vertex", name="f", fmt="spr",
                                          a=5, p=F(1, 4), k=F(11, 4))),
    S("t7.m2.15", lambda r: exp_doubling(r, 0, mode="equation", a=890, k=10,
                                         wrongs=["halved", "recip_swap", "swap"])),
    S("t7.m2.19", lambda r: solve_quadratic(r, 0, mode="drop", s=F(29, 2),
                                            wrongs=["half", "over32", "over16"])),

    # ------------------------------------------------------------- test 8
    S("t8.m1.3", lambda r: graph_values(r, 0, mode="asym_int", c=6, d=2, base=2,
                                        wrongs=["neg_swap", "neg_asym", "asymptote"])),
    S("t8.m1.12", lambda r: exp_model(r, 0, ctx=3, a=15000, r=F(4, 100), y0=2005,
                                      wrongs=["swap_decay", "swap_factor", "decay"])),
    S("t8.m1.15", lambda r: graph_values(r, 0, mode="zeros", roots=[-1, 4, 7], lead=-1,
                                         wrongs=["One", "Two", "Four"])),
    S("t8.m1.16", lambda r: build_expression(r, 0, mode="length", d=9,
                                             thing="cutting board",
                                             wrongs=["area", "width", "offset"])),
    S("t8.m1.20", lambda r: vertex_value(r, 0, form="standard", ask="location", a=1,
                                         b=-14, c=22, name="f", fmt="spr")),
    S("t8.m1.26", lambda r: exp_roman(r, 0, mode="display_max",
                                      kinds=["grow_const", "decay"],
                                      nums=(18, F(125, 100), 41, 9, F(73, 100), 0),
                                      wrongs=["I only", "I and II",
                                              "Neither I nor II"])),
    S("t8.m2.7", lambda r: evaluate_easy3(r, 0, form="power", name="f", fmt="spr", a=8,
                                          n=3, k=4, x0=2)),
    S("t8.m2.10", lambda r: shift_graph(r, 0, a=7, n=3, k=2, up=False,
                                        wrongs=["div_coef", "div_exp", "opposite"])),
    S("t8.m2.27", lambda r: quad_constants(r, 0, mode="seal", depth=F(3024, 10), h=6,
                                           t=10)),

    # ------------------------------------------------------------- test 9
    S("t9.m1.4", lambda r: solve_quadratic(r, 0, mode="shift", k=9, r=4, name="g",
                                           wrongs=["root_output", "constant",
                                                   "root_plus"])),
    S("t9.m1.11", lambda r: exp_fit(r, 0, mode="balance", a=36100, r=F(5, 100), n=13,
                                    wrongs=["gain_factor", "gain_rate", "rate"])),
    S("t9.m1.22", lambda r: shift_rule(r, 0, mode="shift_right", roots=[-6, -5, -1],
                                       shift=1, wrongs=["left", "once", "flip_left"])),
    S("t9.m1.24", lambda r: shift_rule(r, 0, mode="vertex_shift", a=4, h=-8, k=6,
                                       shift=5, wrongs=["same", "shift", "wrong_way"])),
    S("t9.m2.11", lambda r: exp_fit(r, 0, mode="savings", who="Rosa", a=604,
                                    r=F(4, 1000),
                                    wrongs=["start_in", "no_start", "swap"])),
    S("t9.m2.18", lambda r: interpret_statement(
        r, 0, ctx="mass", a=(F(-274, 10000), F(73873, 10000), F(75032, 1000)), t=330,
        wrongs=["swap", "week", "week_swap"])),
    S("t9.m2.20", lambda r: exp_doubling(r, 0, mode="time", a=60000, k=410, fmt="spr")),
    S("t9.m2.21", lambda r: exp_constants(r, 0, mode="sum", a=7, b=-26, e=2)),
    S("t9.m2.26", lambda r: exp_roman(r, 0, mode="y_display", kinds=["inner", "outer"],
                                      nums=(F(22, 10),),
                                      wrongs=["I only", "II only", "I and II"])),

    # ------------------------------------------------------------ test 10
    S("t10.m1.6", lambda r: evaluate_easy3(r, 0, form="quad", name="f", fmt="spr", b=1,
                                           k=71, x0=2)),
    S("t10.m1.14", lambda r: shift_rule(r, 0, mode="up_value", roots=[6, 2, -6], k=4)),
    S("t10.m1.15", lambda r: interpret_statement(
        r, 0, ctx="rectangle", c=6, t=14, wrongs=["length", "swap_length", "swap"])),
    S("t10.m1.16", lambda r: exp_model_easy1(r, 0, ctx=8, a=44000,
                                             wrongs=["swap_inverse", "swap_factor",
                                                     "halved"])),
    S("t10.m1.17", lambda r: exp_fit(r, 0, mode="table", ctx=0, who="Hana",
                                     a=F(123, 100), r=F(12, 100),
                                     wrongs=["swap_minus", "swap", "rate"])),
    S("t10.m2.14", lambda r: exp_constants(r, 0, mode="next_value", C=19, a=5, n=3)),
    S("t10.m2.18", lambda r: y_intercept_easy2(r, 0, mode="expo_shift", a=-8, base=2,
                                               c=22,
                                               wrongs=["base", "constant", "coef"])),
    S("t10.m2.23", lambda r: form_shows(r, 0, mode="f1", c0=80, base=F(8, 5), name="f",
                                        style="sup",
                                        wrongs=["shift_plus1", "shift0",
                                                "shift_minus2"])),

    # ------------------------------------------------------------ test 11
    S("t11.m1.9", lambda r: evaluate(r, 0, form="radical", k=300, s=9, name="g",
                                     frame=3, fmt="mcq",
                                     wrongs=["no_constant", "radicand", "product"]),
      "the printed option 300 is the constant alone, which the pool does not name"),
    S("t11.m1.14", lambda r: exp_doubling(r, 0, mode="back", k=75, periods=4, y0=1959,
                                          a=15000)),
    S("t11.m1.23", lambda r: shift_rule(r, 0, mode="graph_rule", B=3, C=9, k=4,
                                        wrongs=["twice", "intercept", "drawn"])),
    S("t11.m2.7", lambda r: y_intercept_easy2(r, 0, mode="initial", a=3600, ctx=0)),
    S("t11.m2.9", lambda r: graph_read(r, 0, mode="shape", shape="exp_up", a=1,
                                       wrongs=["Decreasing exponential",
                                               "Decreasing linear",
                                               "Increasing linear"])),
    S("t11.m2.11", lambda r: exp_doubling(r, 0, mode="eliminated", periods=4, a=15,
                                          wrongs=["last_half", "last_double",
                                                  "double"])),
    S("t11.m2.15", lambda r: graph_meaning(r, 0, mode="point", ctx=0,
                                           x0=F(14902, 100), y0=F(18605, 100),
                                           wrongs=["swap", "minimum", "maximum"])),
    S("t11.m2.16", lambda r: factor_from_zeros(r, 0, zeros=[-5, 1, 4], pick_i=1,
                                               wrongs=["flip_second", "flip_third",
                                                       "flip_first"])),
    S("t11.m2.18", lambda r: quad_constants(r, 0, mode="table", r1=24, r2=30, m=-8,
                                            x3=32,
                                            wrongs=["half_sign", "point_plus",
                                                    "point_minus"])),
    S("t11.m2.22", lambda r: form_shows(r, 0, mode="quad", a=-6, r1=3, r2=7,
                                        wrongs=["split", "grouped", "factored"])),
]

EXCLUDED: dict[str, str] = {
    "t4.m2.8": "the four answer choices are themselves two-row tables of x and h(x); "
               "this is official item 1.21 again, excluded from sources.py for the same "
               "reason: no template prints tables as answer choices",
    "t5.m1.16": "the four answer choices are four drawn graphs of rational curves; the "
                "answer lives entirely in the pictures and no template draws graph "
                "choices",
    "t9.m1.17": "the four answer choices are three-row tables of x and y values of "
                "f(x) − 3; no template prints tables as answer choices",
    "t10.m1.4": "the four answer choices are four drawn parabolas differing only in "
                "where the vertex sits; no template draws graph choices",
}
