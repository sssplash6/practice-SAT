"""The Two-Variable Data items of Bluebook practice tests 4 to 11 (math wave m1, C2).

The same pattern as `sources.py`: no answer is written here. Each record pins a
template to the printed item's own numbers -- the line the page draws, the
points it plots, the x it asks about -- and the check drives the template and
asks whether the engine lands on the printed answer in
`material/bluebook/transcript.json`. Where a record names `wrongs=`, it names
the misconceptions the page printed as the other options, in printed order.

These items stay out of `material/keys`, `material/transcripts` and
`sources.py`, so the official fidelity figures are untouched.
"""

from __future__ import annotations

from fractions import Fraction as Q

from ...topic import S, Source
from .families.alt_describe import model_type_alt1
from .families.alt_fit import fit_equation_alt1, predict_from_line_alt1
from .families.alt_read import rate_of_change_alt1
from .families.extra import above_line, scaled_fit
from .families.fit import fit_slope
from .families.read import series_extreme

# t4.m2.1 prints the official chipmunk graph again (official item 1.18): the
# same eleven readings, read off the page.
CHIPMUNKS = [38, 38, 98, 101, 52, 158, 49, 98, 93, 52, 112]

# t5.m2.11: the ten printed points as read off the page. Their own least-squares
# line is close to y = x, with six points above it and four below.
T5_POINTS = [(Q(3, 10), Q(9, 10)), (1, Q(3, 2)), (2, Q(13, 5)), (Q(14, 5), Q(3, 2)),
             (Q(19, 5), Q(33, 10)), (Q(21, 5), Q(47, 10)), (Q(24, 5), Q(41, 10)),
             (Q(61, 10), Q(13, 2)), (Q(37, 5), Q(69, 10)), (Q(46, 5), 10)]

# t7.m1.20: the seven printed readings at x = 1 to 7.
CHAMBER = [4, 6, 12, 10, 14, 16, 24]

ALL: list[Source] = [
    S("t4.m1.10", lambda r: fit_equation_alt1(r, 0, ctx=0, m=Q(-9, 10), b=Q(47, 5), n=10,
                                              wrongs=["swap_intercept_sign",
                                                      "swap_both_signs", "slope_sign"])),
    S("t4.m2.1", lambda r: series_extreme(r, 0, ctx=1, values=CHIPMUNKS, x0=1_989,
                                          ask="most", offer=[0, 5, 6, 9])),
    S("t5.m2.11", lambda r: above_line(r, 0, ctx=0, pts=T5_POINTS,
                                       wrongs=["other_side_one_less", "other_side",
                                               "one_more"])),
    S("t6.m2.26", lambda r: scaled_fit(r, 0, ctx=0, b=12, m=Q(3, 2), k=Q(39, 10), n=11,
                                       wrongs=["intercept_only", "slope_only",
                                               "unscaled"])),
    S("t7.m1.1", lambda r: predict_from_line_alt1(r, 0, ctx=0, m=Q(-3, 1_000), b=47,
                                                  xq=4_000, n=6,
                                                  wrongs=["intercept", "one_low",
                                                          "two_low"]),
      "the source lists the options in descending order"),
    S("t7.m1.20", lambda r: rate_of_change_alt1(r, 0, ctx=7, ys=CHAMBER, i=4, j=6)),
    S("t7.m2.12", lambda r: fit_slope(r, 0, ctx=3, m=2, b=Q(3, 2), gap=Q(1, 2), n=12,
                                      wrongs=["reciprocal", "two_down", "one_down"]),
      "the source prints 1/2 as a stacked fraction; the engine prints 0.5"),
    S("t8.m1.11", lambda r: fit_equation_alt1(r, 0, ctx=1, m=Q(-19, 10), b=Q(101, 10),
                                              n=10,
                                              wrongs=["intercept_sign", "both_signs",
                                                      "slope_sign"])),
    S("t10.m1.12", lambda r: model_type_alt1(r, 0, scene=0, a=9_500, b=5_000, r=400)),
    S("t10.m2.2", lambda r: fit_equation_alt1(r, 0, ctx=2, m=1, b=Q(17, 5),
                                              xs=[4, 6, 8, 10, 12, 14],
                                              wrongs=["intercept_sign", "slope_sign",
                                                      "both_signs"])),
    S("t11.m1.15", lambda r: fit_slope(r, 0, ctx=0, m=Q(3, 5), b=Q(16, 5),
                                       xs=[1, 3, 5, 7, 9], places=2)),
]

EXCLUDED: dict[str, str] = {
    "t6.m1.2": "the four answer choices are four graphs, each redrawing the scatterplot "
               "with a different model on it; no template in this topic prints graphs "
               "as options",
}
