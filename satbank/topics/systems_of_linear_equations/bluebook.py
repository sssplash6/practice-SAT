"""The Bluebook practice-test items (tests 4 to 11) of this topic, encoded as the
parameters that reproduce them.

Same pattern as `sources.py`: no answer is written here. The answers live in
`material/bluebook/transcript.json`, and `tools/math_wave.py status` drives these
templates with each item's own numbers and compares. `wrongs` names the printed
wrong answers, in printed order, where the template models them. These items
never go into `sources.py` or the official material.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.arranged import bracket_pair, solve_arranged, solve_eliminate
from .families.drawn import graph_third_line, graph_value
from .families.graph import graph_solution
from .families.partner import all_solutions_y, no_solution_scattered, partner_equation
from .families.solve import solve_pair, solve_standard, solve_substitution
from .families.structure import no_solution_gathered
from .families.variety import split_total

ALL: list[Source] = [
    # ---------------------------------------------------------------- test 4
    S("t4.m1.14", lambda r: solve_standard(r, 0, a1=24, b1=1, c1=48, a2=6, b2=1,
                                           c2=72, ask="y", fmt="spr",
                                           frame="solution_value"),
      "the same system as official item 3.15"),
    S("t4.m2.4", lambda r: solve_pair(r, 0, e1=("std", 1, 1, 18),
                                      e2=("solved", 5, "y", 1, 0),
                                      frame="what_solution", offsets=[1, 2, 3],
                                      wrongs=["along1_1", "along1_2", "along1_3"]),
      "the same system as official item 1.20"),
    S("t4.m2.22", lambda r: graph_third_line(r, 0, m1=0, b1=2, m2=F(-1, 4), b2=4,
                                             third=(1, 4, -16),
                                             window=(-10, 10, -10, 10), step=2,
                                             marks=[(-4, 5), (8, 2)],
                                             frame="new_graph"),
      "drawn lines y = 2 and x + 4y = 16, read off the printed graph"),

    # ---------------------------------------------------------------- test 5
    S("t5.m1.4", lambda r: solve_arranged(r, 0, shape="value_then", letters=("r", "s"),
                                          e1=([(1, "s"), (7, "r")], [(27, None)]),
                                          e2=([(1, "r")], [(3, None)]), ask="pair",
                                          frame="what_solution",
                                          wrongs=["swap", "const_as", "const_swap"])),
    S("t5.m1.6", lambda r: graph_value(r, 0, m1=-2, b1=9, m2=2, b2=-7, ask="x",
                                       frame="shown", window=(-1, 9, -2, 5), step=1,
                                       fmt="spr"),
      "the printed lines are only drawn; these two cross at the printed (4, 1)"),
    S("t5.m2.20", lambda r: solve_substitution(r, 0, e1=("solved", 5, "y", 10, 11),
                                               e2=("solved", -5, "y", 5, -21),
                                               ask="kx", k=30, fmt="spr",
                                               frame="solution_value")),

    # ---------------------------------------------------------------- test 6
    S("t6.m2.6", lambda r: solve_substitution(r, 0, e1=("solved", 1, "x", 0, 8),
                                              e2=("std", 1, 3, 26), ask="y",
                                              fmt="spr", frame="solution_value")),
    S("t6.m2.21", lambda r: bracket_pair(r, 0, h=-2, j=7, kk=4, c1=117, c2=442,
                                         mult=6, ask="x_br", fmt="spr")),
    S("t6.m2.27", lambda r: no_solution_gathered(r, 0, shape="x_first", alpha=48,
                                                 beta=-112, delta=24, phi=12,
                                                 eta=F(1, 8), split=-64,
                                                 letter="r")),

    # ---------------------------------------------------------------- test 7
    S("t7.m1.12", lambda r: partner_equation(r, 0, shape="scaled", outcome="many",
                                             m=6, b=3, f=2, phrasing="in_this",
                                             wrongs=["x_only", "right_only",
                                                     "no_const"])),
    S("t7.m1.14", lambda r: solve_substitution(r, 0, e1=("solved", 1, "y", 9, 12),
                                               e2=("std", 1, 7, 20), ask="y",
                                               fmt="spr", frame="solution_value")),
    S("t7.m2.18", lambda r: solve_eliminate(r, 0, shape="opposite",
                                            e1=([(3, "y")], [(4, "x"), (17, None)]),
                                            e2=([(-3, "y")], [(9, "x"), (-23, None)]),
                                            k=39, fmt="mcq", frame="solution_value",
                                            wrongs=["negate", "neg_elim",
                                                    "elim_value"])),

    # ---------------------------------------------------------------- test 8
    S("t8.m1.13", lambda r: solve_eliminate(r, 0, shape="match", letters=("a", "b"),
                                            e1=([(2, "a"), (8, "b")], [(198, None)]),
                                            e2=([(2, "a"), (4, "b")], [(98, None)]),
                                            ask="b", fmt="spr",
                                            frame="solution_value")),
    S("t8.m2.11", lambda r: solve_substitution(r, 0, e1=("solved", 1, "y", -3, 0),
                                               e2=("std", 4, 1, 15), ask="x",
                                               fmt="mcq", frame="solution_value",
                                               wrongs=["neg_other", "other",
                                                       "negate"]),
      "printed 1 and 5 come from no modelled slip"),
    S("t8.m2.23", lambda r: partner_equation(r, 0, shape="standard", outcome="none",
                                             m=6, b=18, d=22, phrasing="of_two",
                                             wrongs=["same", "double_all",
                                                     "double_slope"])),
    S("t8.m2.25", lambda r: all_solutions_y(r, 0, a=2, b=3, c=7, k=5, var="r",
                                            wrongs=["by_factor", "sign_y",
                                                    "swapped"])),

    # ---------------------------------------------------------------- test 9
    S("t9.m1.13", lambda r: solve_substitution(r, 0, e1=("solved", 1, "y", -2, 0),
                                               e2=("std", 3, 1, 40), ask="x",
                                               fmt="spr", frame="solution_value")),
    S("t9.m1.16", lambda r: split_total(r, 0, scene="wire", g=106, k=4, d=6, ask="x",
                                        fmt="mcq",
                                        wrongs=["over_k", "wrong_sign_k",
                                                "half_plus"])),
    S("t9.m1.19", lambda r: no_solution_scattered(r, 0, alpha=4, beta=-18, delta=5,
                                                  phi=-4, eta=2, split=-9,
                                                  letter="h",
                                                  wrongs=["left_coef", "zero",
                                                          "missing_y"])),
    S("t9.m2.4", lambda r: solve_standard(r, 0, a1=3, b1=0, c1=12, a2=-3, b2=1,
                                          c2=-6, ask="y", fmt="mcq",
                                          frame="solution_value",
                                          wrongs=["flip2", "other", "rhs1"]),
      "printed −3 and 30 come from no modelled slip"),

    # --------------------------------------------------------------- test 10
    S("t10.m1.2", lambda r: graph_solution(r, 0, m1=-2, b1=3, m2=F(-3, 4), b2=-2,
                                           ask="pair", frame="shown",
                                           window=(-6, 6, -6, 6), step=1,
                                           wrongs=["y_axis1", "y_axis2", "swap"]),
      "lines y = −2x + 3 and y = −(3/4)x − 2 read off the printed graph; printed "
      "(−2, 3) comes from no modelled slip"),
    S("t10.m1.13", lambda r: solve_eliminate(r, 0, shape="match", letters=("x", "y"),
                                             e1=([(3, "x"), (6, None)], [(4, "y")]),
                                             e2=([(3, "x"), (4, None)], [(2, "y")]),
                                             ask="y", fmt="spr",
                                             frame="solution_value")),
    S("t10.m1.20", lambda r: solve_substitution(r, 0, e1=("solved", 1, "y", 4, 1),
                                                e2=("solved", 4, "y", 15, -8),
                                                ask="diff", fmt="spr",
                                                frame="solution_value")),

    # --------------------------------------------------------------- test 11
    S("t11.m1.7", lambda r: solve_arranged(r, 0, shape="repeat", letters=("x", "y"),
                                           e1=([(1, "x"), (1, "y")], [(125, None)]),
                                           e2=([(1, "x"), (1, "y"), (1, "y")],
                                               [(155, None)]),
                                           ask="y", fmt="spr",
                                           frame="solution_value")),
    S("t11.m1.25", lambda r: partner_equation(r, 0, shape="roman", outcome="some",
                                              a=2, bb=9, c=7,
                                              statements=[("same", F(3, 2), 0),
                                                          ("flip_y", F(3, 2), 0)])),
    S("t11.m2.4", lambda r: solve_arranged(r, 0, shape="value_then",
                                           letters=("x", "y"),
                                           e1=([(10, "x")], [(110, None)]),
                                           e2=([(6, "x"), (-63, None)], [(1, "y")]),
                                           ask="y", fmt="mcq",
                                           frame="solution_value",
                                           wrongs=["printed_const", "other",
                                                   "fixed_coef"]),
      "source lists its options in descending order"),
]

EXCLUDED: dict[str, str] = {
    "t11.m1.18": "the four answer choices are themselves graphs (two lines drawn in "
                 "the first quadrant for each choice); no template draws a graph as an "
                 "option, the same reason official item 2.3 is excluded",
}
