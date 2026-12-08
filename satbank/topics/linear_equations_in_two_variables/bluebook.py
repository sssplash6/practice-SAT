"""The 30 Linear Equations in Two Variables items of Bluebook practice tests 4 to 11.

Each record pins a template to the printed item's own numbers, and where the
template keeps a named pool, to the three wrong answers College Board printed,
in printed order. No answer is written here: `tools/math_wave.py status` drives
each template and compares against `material/bluebook/transcript.json`.

These items stay out of `sources.py` and the official keys, so the official
fidelity and coverage figures are untouched.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.bb import (coef_gap_mcq, coefficient_gridin, graph_budget_equation,
                          graph_unit_mass, intercept_fraction_form,
                          interpret_constant_alt1, interpret_excess, line_slope_point,
                          model_rates, parallel_through, rate_plus_fixed,
                          substitute_alt1, table_context_standard, table_from_graph,
                          table_symbolic_equation)
from .families.graphs import line_from_graph
from .families.interpret import interpret_coefficient
from .families.lines import (intercepts, line_equation, parallel_perpendicular,
                             slope_of_line)
from .families.model import model_standard
from .families.solve import substitute

ALL: list[Source] = [
    # ---------------------------------------------------------------- test 4
    S("t4.m1.11", lambda r: substitute(r, 0, ctx=6, a=F(25, 10), b=5, given=16, other=0)),
    S("t4.m1.12", lambda r: line_from_graph(r, 0, ask="equation", m=-1, b=-8,
                                            wrongs=["double", "negm", "neg_double"])),
    S("t4.m1.15", lambda r: line_slope_point(r, 0, ask="point", m=F(-1, 3), x1=9, y1=10,
                                             name="t", style="over",
                                             wrongs=["swap", "coords", "y1_int"])),
    # ---------------------------------------------------------------- test 5
    S("t5.m1.9", lambda r: substitute(r, 0, ctx=5, given=670, other=770, acres=14)),
    S("t5.m1.14", lambda r: coefficient_gridin(r, 0, ctx=0, a=F(451, 100),
                                               b=F(607, 100), c=F(89686, 100))),
    S("t5.m1.18", lambda r: interpret_excess(r, 0, ctx=0, a=5, k=6)),
    S("t5.m2.5", lambda r: rate_plus_fixed(r, 0, ctx=0, m=25, b=11)),
    S("t5.m2.8", lambda r: line_equation(r, 0, frame=1, m=4, b=6,
                                         wrongs=["swap", "negb", "negm"])),
    S("t5.m2.13", lambda r: slope_of_line(r, 0, form="grouped", p=29, d=3, r=10, s=5)),
    # ---------------------------------------------------------------- test 6
    S("t6.m1.16", lambda r: line_slope_point(r, 0, ask="rate", m=8, x1=2, y1=18,
                                             wrongs=["coords", "x1_slope", "back_wrong"])),
    S("t6.m1.20", lambda r: intercept_fraction_form(r, 0, ask="y", a=3, d1=7, b=5, d2=9,
                                                    c=21, s=-1)),
    S("t6.m2.18", lambda r: parallel_perpendicular(r, 0, form="slope_intercept",
                                                   relation="perpendicular", m=7,
                                                   b=F(1, 8), given="k", other="j",
                                                   wrongs=["same", "negm", "invm"])),
    S("t6.m2.19", lambda r: table_context_standard(r, 0, ctx=0, m=55, b=9,
                                                   xs=[3, 5, 10])),
    # ---------------------------------------------------------------- test 7
    S("t7.m1.6", lambda r: line_slope_point(r, 0, ask="coef", m=9, b=-5, which="p")),
    S("t7.m1.24", lambda r: table_symbolic_equation(r, 0, ks=[-2, -1, 1], d=3, b=18)),
    S("t7.m2.11", lambda r: coef_gap_mcq(r, 0, ctx=0, a=80, b=90, c=1120,
                                         wrongs=["rest", "big", "small"])),
    # ---------------------------------------------------------------- test 8
    S("t8.m1.10", lambda r: parallel_through(r, 0, frame=0, m=7, c=4, b=5,
                                             wrongs=["bslope", "swap", "noconst"])),
    S("t8.m2.1", lambda r: intercepts(r, 0, mode="graph_point", m=F(1, 2), b=5)),
    S("t8.m2.9", lambda r: model_standard(r, 0, ctx=3, a=1, b=3, c=70)),
    S("t8.m2.17", lambda r: interpret_coefficient(r, 0, ctx=3, a=5, b=24, c=4529)),
    # ---------------------------------------------------------------- test 9
    S("t9.m1.8", lambda r: model_rates(r, 0, ctx=1, a=3, b=5, c=14,
                                       wrongs=["divide", "divscaled", "scaled"])),
    S("t9.m2.5", lambda r: line_equation(r, 0, frame=1, m=F(1, 9), b=14,
                                         wrongs=["negboth", "negm", "negb"])),
    # --------------------------------------------------------------- test 10
    S("t10.m2.3", lambda r: table_from_graph(r, 0, m=2, b=-5, xs=[0, 1, 2],
                                             wrongs=["origin_negm", "origin", "negm"])),
    S("t10.m2.16", lambda r: graph_budget_equation(r, 0, ctx=0, xi=60, yi=40, total=480,
                                                   wrongs=["slopeint", "slopeint_swap",
                                                           "swap"])),
    S("t10.m2.19", lambda r: interpret_constant_alt1(r, 0, ctx=0, a=3, b=5, c=32,
                                                     which="y")),
    S("t10.m2.21", lambda r: parallel_perpendicular(r, 0, form="standard",
                                                    relation="perpendicular", A=12, B=3,
                                                    C=5, layout="yx", given="ℓ",
                                                    other="n", fmt="spr")),
    # --------------------------------------------------------------- test 11
    S("t11.m1.8", lambda r: model_rates(r, 0, ctx=0, a=1, b=3, c=41,
                                        wrongs=["swap", "divide", "divswap"])),
    S("t11.m1.13", lambda r: substitute_alt1(r, 0, ctx=0, a=8, b=11, given=6, other=13)),
    S("t11.m2.12", lambda r: parallel_through(r, 0, frame=1, m=6, c=4, b=5, given="k",
                                              other="j",
                                              wrongs=["negb_slope", "negm", "b_slope"])),
    S("t11.m2.19", lambda r: graph_unit_mass(r, 0, ctx=0, mx=811, my=938, na=64, nb=81,
                                             ask="x", wrongs=["other", "part_x",
                                                              "part_y"])),
]

# Bluebook items no template reproduces, and why.
EXCLUDED: dict[str, str] = {}
