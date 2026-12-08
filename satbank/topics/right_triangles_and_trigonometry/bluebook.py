"""The 19 Bluebook practice-test items (tests 4 to 11) of this topic, as parameters.

Same pattern as `sources.py`: each record pins a template to the item's own
numbers and names the printed wrong answers, in printed order, where the
template's pool models them. No answer is written here; `math_wave.py status`
compares the engine against `material/bluebook/transcript.json`.

These items never enter `material/keys`, `material/transcripts` or
`sources.py`. Where the printed item carries its numbers only in the figure
(t5.m1.20, t6.m1.24, t8.m2.5, t8.m2.12, t11.m1.19, t11.m2.13) the figure is
regenerated, to scale, from the same numbers.
"""

from __future__ import annotations

from ...shapes import UNITS
from ...topic import S, Source
from .families.practice import (altitude_tangent, complement_value, cofunction_expression,
                                decimal_leg, equilateral_radical, hypotenuse_radicand,
                                letters_expression, ratio_perimeter, right_area,
                                scaled_hypotenuse, side_expression, special_ratio)
from .families.ratios import complement_ratio, trig_ratio
from .families.sides import special_perimeter, special_triangle
from .families.similar import similar_ratio
from .kit import Surd

IN = UNITS[1]

ALL: list[Source] = [
    # ------------------------------------------------------------- test 4
    S("t4.m1.22", lambda r: right_area(r, 0, k1=2, k2=6, m=2, order="legs_first",
                                       wrongs=["perimeter", "all_three", "product"]),
      "√80 is printed unsimplified, and so is the product 24√80"),
    S("t4.m1.25", lambda r: special_perimeter(r, 0, shape="isosceles", given="hyp",
                                              value=Surd.of(58), ask="perimeter",
                                              unit=IN, frame="has", fmt="mcq",
                                              wrongs=["leg", "double_leg", "legs_as_hyp"]),
      "the same item as official 3.16"),
    S("t4.m2.20", lambda r: complement_ratio(r, 0, triple=(8, 15, 17), scale=3, fn="cos",
                                             ask="cos", names=("J", "K", "L"), fmt="spr"),
      "the same item as official 3.14"),
    # ------------------------------------------------------------- test 5
    S("t5.m1.20", lambda r: trig_ratio(r, 0, hyp=28, leg=11, mode="two_sides", fn="cos",
                                       at="q", letter="x", names=False, layout="left",
                                       fmt="spr", note=True),
      "the leg of 11 is adjacent to the angle marked x°"),
    # ------------------------------------------------------------- test 6
    S("t6.m1.24", lambda r: special_ratio(r, 0, alpha=30, given="hyp", value=54, fn="tan",
                                          ask_at="p", names=("C", "A", "B"),
                                          layout="left", flip=True, note=True,
                                          wrongs=["over_side", "marked", "side"]),
      "the 30° angle is at B, so angle A is 60°; 1/√3 is printed unrationalized"),
    S("t6.m2.22", lambda r: scaled_hypotenuse(r, 0, a=10, b=24, n=37,
                                              names=("A", "B", "C"),
                                              wrongs=["difference", "sum",
                                                      "root_of_sum"])),
    # ------------------------------------------------------------- test 7
    S("t7.m1.25", lambda r: cofunction_expression(r, 0, a=24,
                                                  wrongs=["doubled", "dropped_products",
                                                          "squares_mixed"])),
    S("t7.m2.24", lambda r: ratio_perimeter(r, 0, triple=(12, 35, 37), scale=2, fn="tan",
                                            given="opp", names=("X", "Y", "Z"),
                                            unit="units",
                                            wrongs=["legs_as_hyp", "primitive",
                                                    "ratio_plus_side"])),
    # ------------------------------------------------------------- test 8
    S("t8.m1.27", lambda r: equilateral_radical(r, 0, perimeter=852, ask="circumradius",
                                                letter="w", unit="centimeters"),
      "the circle through the vertices: its radius is two thirds of the height"),
    S("t8.m2.5", lambda r: letters_expression(r, 0, mode="hyp", a=4, b=5, layout="left",
                                              note=True,
                                              wrongs=["sum", "root_product",
                                                      "no_squares"])),
    S("t8.m2.12", lambda r: trig_ratio(r, 0, hyp=171, leg=35, mode="two_sides", fn="sin",
                                       at="p", names=("C", "A", "B"), layout="left",
                                       fmt="mcq", note=True,
                                       wrongs=["unit_leg", "reciprocal",
                                               "diff_over_hyp"]),
      "the printed option 171 matches no modelled mistake"),
    # ------------------------------------------------------------- test 9
    S("t9.m1.15", lambda r: decimal_leg(r, 0, hyp="196.8", leg="43.2", unit="millimeters",
                                        wrongs=["given", "average", "added"]),
      "201.5 is √(196.8² + 43.2²) rounded to a tenth"),
    S("t9.m2.15", lambda r: similar_ratio(r, 0, given_fn="sin", given_at="A", p=308,
                                          q=317, ask_fn="sin", ask_at="D",
                                          names=(("F", "H", "G"), ("J", "L", "K")),
                                          fmt="mcq",
                                          wrongs=["complement", "reciprocal",
                                                  "sum_denominator"]),
      "the right angles are G and K, so the template lists them last: FHG and JLK"),
    # ------------------------------------------------------------- test 10
    S("t10.m1.21", lambda r: hypotenuse_radicand(r, 0, a=24, b=21, g=3,
                                                 unit="centimeters")),
    S("t10.m2.15", lambda r: complement_value(r, 0, n=4, k=1, given_fn="sin",
                                              names=("R", "S", "T"),
                                              wrongs=["tan_S", "reciprocal", "tan_R"])),
    S("t10.m2.27", lambda r: equilateral_radical(r, 0, perimeter=624, ask="height",
                                                 letter="k", unit="centimeters")),
    # ------------------------------------------------------------- test 11
    S("t11.m1.19", lambda r: side_expression(r, 0, given="opp", ask="hyp", value=18,
                                             angle=60, names=("R", "Q", "S"),
                                             layout="right", compare=True, note=True,
                                             wrongs=["mul_cos", "mul_sin", "div_cos"]),
      "SR is opposite angle Q and QS is the hypotenuse"),
    S("t11.m2.13", lambda r: special_triangle(r, 0, alpha=45, given="p", value=15,
                                              ask="angle_p", layout="right", label="x",
                                              mark="p", fmt="spr", note=True),
      "the same shape as official 2.7: two equal legs, so x is 45"),
    S("t11.m2.26", lambda r: altitude_tangent(r, 0, triple=(3, 4, 5), scale=143,
                                              side="WY", fn="tan", at="Z",
                                              names=("X", "Y", "Z", "W"),
                                              wrongs=["cos", "other_angle", "sin"]),
      "WX : WY is 3 : 4, so tan Y = 3/4 and tan Z = 4/3"),
]

# Bluebook items no template reproduces, and why.
EXCLUDED: dict[str, str] = {}
