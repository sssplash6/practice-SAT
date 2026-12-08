"""The 19 Circles items of Bluebook practice tests 4 to 11, encoded as parameters.

Same pattern as sources.py: no answer is written here. `math_wave.py status`
drives each template with the printed numbers and compares the result with
material/bluebook/transcript.json. These items never go into sources.py or
the official material.
"""

from __future__ import annotations

from ...topic import S, Source
from .families.arc import arc_angle
from .families.bluebook_kinds import (axis_tangent, center_radius, diameter_endpoints,
                                      diameters_arcs, exact_tan, inscribed_rectangle,
                                      inscribed_square, point_range, radian_sum,
                                      radii_triangle, right_chord, shift_and_scale,
                                      tangent_point)
from .families.equation import equation_read, transform

ALL: list[Source] = [
    # ---------------------------------------------------- existing templates
    S("t4.m1.20", lambda r: arc_angle(r, 0, theta=100, ask="angle", fmt="spr",
                                      labels=("R", "S"))),
    S("t4.m2.25", lambda r: transform(r, 0, mode="translate", h=0, k=1, r2=49,
                                      direction="down", shift=2, ask="equation")),
    S("t7.m2.25", lambda r: equation_read(r, 0, form="general", h=-7, k=3, r2=167,
                                          ask="radius", fmt="mcq", display=True),
      "the test prints the y-term on the right, x² + 14x + y² = 6y + 109; the template "
      "prints the same equation with every term on the left"),
    S("t11.m1.20", lambda r: transform(r, 0, mode="scale", h=-5, k=5, r2=25, scale=2,
                                       fmt="spr")),
    S("t11.m2.14", lambda r: equation_read(r, 0, form="standard", h=-2, k=-5, r2=169,
                                           ask="radius", fmt="spr", display=False)),

    # ------------------------------------------------------------ new kinds
    S("t5.m1.19", lambda r: exact_tan(r, 0, num_=92, den=3)),
    S("t5.m1.22", lambda r: point_range(r, 0, h=-4, k=19, r=11, axis="a", value=-14,
                                        wrongs=["outside_low", "radius", "center_other"])),
    S("t5.m2.21", lambda r: inscribed_rectangle(r, 0, short=33, ask="diameter",
                                                frame="twice")),
    S("t5.m2.26", lambda r: tangent_point(r, 0, h=-1, k=1, dx=6, dy=-5, step=1, label="t",
                                          wrongs=["intercept", "from_center",
                                                  "no_reciprocal"])),
    S("t6.m1.23", lambda r: shift_and_scale(r, 0, h=-2, k=0, r=3, direction="down",
                                            shift=6, scale=2,
                                            wrongs=["scaled_lhs", "wrong_way", "both"])),
    S("t6.m2.25", lambda r: right_chord(r, 0, p=1, q=102, flip=False, sx=1, sy=1,
                                        wrongs=["double_root", "r2_root2", "r2_root3"])),
    S("t7.m1.15", lambda r: center_radius(r, 0, h=13, r=8, sym="k", which="y",
                                          wrongs=["swap", "swap_square", "square"])),
    S("t7.m1.22", lambda r: radii_triangle(r, 0, mode="perimeter", r=9, perimeter=31,
                                           unit=("inches", "inch"), fmt="mcq",
                                           labels=("P", "Q", "R"),
                                           wrongs=["side_root2", "r_root2", "radius"])),
    S("t8.m1.19", lambda r: radian_sum(r, 0, first=(2, 3), extra=(5, 12), sense="greater",
                                       labels=("R", "T"),
                                       wrongs=["extra_only", "first_only", "double"])),
    S("t8.m2.20", lambda r: radii_triangle(r, 0, mode="angle", central=88, fmt="spr",
                                           labels=("O", "R", "S"))),
    S("t9.m1.12", lambda r: diameters_arcs(r, 0, whole=144, ratio=2, ask="far",
                                           labels=("P", "Q", "R", "S"),
                                           wrongs=["small", "half", "whole_split"]),
      "the test's figure is marked not drawn to scale; the template draws it to scale"),
    S("t9.m2.24", lambda r: inscribed_square(r, 0, side=20, unit=("inches", "inch"),
                                             wrongs=["radius", "diagonal", "times_root2"])),
    S("t10.m1.23", lambda r: axis_tangent(r, 0, r=4, axis="y", key_center=(4, 9), frame=0,
                                          centers={"far": (8, 8), "other_axis": (8, 4),
                                                   "on_axis": (0, 9)})),
    S("t10.m2.20", lambda r: diameter_endpoints(r, 0, ends=((2, 4), (2, 14)), fmt="spr")),
]

EXCLUDED: dict[str, str] = {}
