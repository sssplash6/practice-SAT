"""The Lines, Angles and Triangles items of Bluebook practice tests 4 to 11.

Same pattern as `sources.py`: each record drives a template with the printed
item's own numbers and letters and, through `wrongs`, names the printed wrong
answers in printed order. No answer is written here; the gate compares the
engine against `material/bluebook/transcript.json`. These items never go into
`sources.py` or the official key set.

Figures are regenerated from the parameters. Two printed figures are turned a
quarter turn or drawn to scale where the page was not; the relation the item
tests (which angles are equal, which are supplementary) is the same.
"""

from __future__ import annotations

from ...topic import S, Source
from .families.bluebook_kinds import (angle_possible, congruent_sufficient,
                                      coordinate_similar, correspond, four_angles,
                                      parallel_cut_ratio, parallel_right_angle,
                                      parallel_sum_grid, scale_factor,
                                      transversal_algebra, transversal_compare,
                                      triangle_marked, vertical_pair)
from .families.parallels import transversal
from .families.similar import vertical_similar
from .families.triangles import triangle_sum

UP, LOW = "upper", "lower"

ALL: list[Source] = [
    # ------------------------------------------------------------ test 4
    S("t4.m1.9", lambda r: correspond(r, 0, mode="right_other", a=18,
                                      names=("P", "Q", "R"), partner=("S", "T", "U"),
                                      wrongs=["same", "hundred", "supplement"])),
    S("t4.m2.16", lambda r: transversal_algebra(r, 0, k=21, x=139, a1=6, a2=8,
                                                pair="ar_bl", z_spot=(LOW, "above", "left"),
                                                labels=("m", "n"), cutter="t",
                                                wrongs=["sum_setup", "k_value", "x_value"]),
      "unreachable: 3 is explained only as 'conceptual or calculation errors'; "
      "21 (k) and 139 (x) are matched"),
    # ------------------------------------------------------------ test 5
    S("t5.m1.8", lambda r: transversal_compare(r, 0, given=145,
                                               given_spot=(LOW, "below", "right"),
                                               ask_spot=(LOW, "above", "left"),
                                               labels=("m", "n"), cutter="k")),
    S("t5.m2.16", lambda r: angle_possible(r, 0, a=63, d=1, e=1, names=("R", "S", "T"),
                                           style="symbol",
                                           wrongs=["just_over", "double", "straight"])),
    # ------------------------------------------------------------ test 6
    S("t6.m1.27", lambda r: parallel_cut_ratio(r, 0, bc=162, n=2, orient="ce",
                                               names=("A", "B", "C", "D", "E"))),
    S("t6.m2.2", lambda r: vertical_pair(r, 0, g=72, relation="vertical",
                                         wrongs=["supplement", "double", "full"])),
    # ------------------------------------------------------------ test 7
    S("t7.m1.9", lambda r: correspond(r, 0, mode="congruent", a=45, b=20, ask=0,
                                      names=("E", "F", "G"), partner=("J", "K", "L"),
                                      wrongs=["other_given", "supp_key", "supp_other"])),
    S("t7.m2.14", lambda r: parallel_right_angle(r, 0, given="Z", g=63,
                                                 names=("X", "Y", "Z", "P", "Q"))),
    S("t7.m2.21", lambda r: parallel_sum_grid(r, 0, m=9, c=560, given="acute", many=3)),
    # ------------------------------------------------------------ test 8
    S("t8.m1.9", lambda r: correspond(r, 0, mode="right_direct", a=53, ask=1,
                                      names=("L", "M", "N"), partner=("P", "Q", "R"),
                                      wrongs=["complement", "supplement", "plus90"])),
    # printed with vertical parallel lines; drawn here horizontal, the same
    # same-side exterior pair
    S("t8.m2.3", lambda r: transversal(r, 0, given=33,
                                       given_spot=(LOW, "below", "right"),
                                       ask_spot=(UP, "above", "right"),
                                       labels=("m", "n"), cutter="t", unknown="x",
                                       wrongs=["supplement", "complement", "plus90"])),
    S("t8.m2.24", lambda r: coordinate_similar(r, 0, p=4, q=5, a=2, given="Q",
                                               wrongs=["minus_k", "plus_k", "right_plus"])),
    # ------------------------------------------------------------ test 9
    S("t9.m2.6", lambda r: transversal(r, 0, given=110,
                                       given_spot=(LOW, "above", "left"),
                                       ask_spot=(UP, "above", "right"),
                                       labels=("s", "t"), cutter="c", unknown="x",
                                       fmt="spr")),
    S("t9.m2.19", lambda r: correspond(r, 0, mode="scaled", a=20, k=2, ask=2, side=0,
                                       names=("X", "Y", "Z"), partner=("R", "S", "T"),
                                       wrongs=["scale", "divide", "times"])),
    # ------------------------------------------------------------ test 10
    S("t10.m1.9", lambda r: triangle_sum(r, 0, frame="congruent", names=("A", "B", "C"),
                                         partner=("D", "E", "F"), a=18, fmt="mcq",
                                         unit=True, wrongs=["same", "right", "one_only"])),
    S("t10.m1.24", lambda r: congruent_sufficient(r, 0, a=27, b=41, given=(1, 2), side=0,
                                                  one_side="AB", names=("A", "B", "C"),
                                                  partner=("D", "E", "F"),
                                                  wrongs=["third_angle", "one_side",
                                                          "none"])),
    S("t10.m2.11", lambda r: scale_factor(r, 0, p=29, q=28, names=("S", "T"),
                                            direction="greater",
                                            shape="equilateral triangle", length=False)),
    # ------------------------------------------------------------ test 11
    S("t11.m1.1", lambda r: triangle_marked(r, 0, a=132, b=24, iso=True,
                                            names=("P", "Q", "R"),
                                            wrongs=["other_only", "half_apex",
                                                    "one_only"])),
    S("t11.m1.24", lambda r: four_angles(r, 0, m=9, c=140, key_form="drop360")),
    S("t11.m2.23", lambda r: vertical_similar(r, 0, wq=70, xq=120, wx=60, yq=21,
                                              fmt="mcq", wrongs=["zq", "swap", "ratio"]),
      "unreachable: 120 is XQ copied from the stem; 36 (ZQ) and 200 (the proportion "
      "set up the wrong way round) are matched"),
]

EXCLUDED: dict[str, str] = {}
