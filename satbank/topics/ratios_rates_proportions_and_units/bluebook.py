"""The 14 Ratios, Rates, Proportional Relationships, and Units items of Bluebook
practice tests 4 to 11, encoded as the parameters that reproduce them
(spec/math/m1/RUNBOOK.md, item C2).

No answer appears here: `tools/math_wave.py status` drives each template with
these numbers and compares against `material/bluebook/transcript.json`. These
items stay out of `material/keys`, `material/transcripts` and `sources.py`.

Three are asked exactly the way an original template asks them (t4.m1.6 and
t4.m1.17 are official items 1.23 and 2.23 again; t6.m1.6 is the bare
conversion of 1.8). The other eleven are shapes no original template asked, and
have templates in `families/kinds.py`: a segment ratio, a conversion inside a
story, an area carried to a smaller unit with the factor squared, a ratio
written as an expression, a rate in two variables, a coverage rate used for two
coats, a rate per second squared, a population density asked directly, and a
fraction of a weekly amount carried over weeks.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.kinds import (AREA_DECIMAL, AREA_WHOLE, accel_convert, area_convert,
                             convert_alt1, coverage_equation, part_rate,
                             partner_alt1, pop_density_easy1, rate_expression,
                             ratio_expression)
from .families.ratios import dimension_shift
from .families.rates import unit_rate
from .families.units import convert

INCH_YARD = ("inches", "inch", "yard", "yards", 36)
FOOT_YARD = ("feet", "foot", "yard", "yards", 3)
YARD_MILE = ("yards", "yard", "mile", "miles", 1760)
ORANGES = ("oranges", "pound")

ALL: list[Source] = [
    S("t4.m1.6", lambda r: unit_rate(r, 0, frame="buy", per=3, total=27,
                                     ctx=ORANGES, fmt="spr")),
    S("t4.m1.17", lambda r: dimension_shift(r, 0, length=35, width=10, change=7,
                                            up=True, moved="width")),
    S("t4.m2.2", lambda r: convert_alt1(r, 0, frame="swim", n=5104, op="div",
                                        units=YARD_MILE, who="fish", fmt="mcq",
                                        wrongs=["reciprocal", "subtract", "add"])),
    S("t5.m1.17", lambda r: ratio_expression(r, 0, frame=0, b=26, given="first",
                                             var="x",
                                             wrongs=["divided", "added", "reciprocal"])),
    S("t6.m1.6", lambda r: convert(r, 0, n=1116, op="div", units=INCH_YARD,
                                   frame="bare", fmt="spr")),
    S("t6.m2.9", lambda r: partner_alt1(r, 0, frame=0, a=6, b=1, n=102,
                                        given="first", seg=("XY", "ZV"),
                                        unit="inches", fmt="mcq",
                                        wrongs=["minus_term", "repeated", "inverted"])),
    S("t6.m2.13", lambda r: part_rate(r, 0, frame=0, frac=(2, 5), base=215,
                                      periods=9, who=("Brian", "he", "his"),
                                      fmt="spr")),
    # 149 and 2,376 are the key added to each given number; CB's explanation
    # names no error for them, so the pool does not pretend to: 131 is the
    # area itself, the one it does name
    S("t7.m2.4", lambda r: pop_density_easy1(r, 0, frame=0, area=131, count=2358,
                                             fmt="mcq",
                                             wrongs=["area", "add", "subtract"])),
    S("t7.m2.26", lambda r: accel_convert(r, 0, frame=0, v=F(73, 10), fmt="mcq",
                                          wrongs=["time_once", "both_wrong",
                                                  "factor_over"])),
    S("t9.m1.18", lambda r: rate_expression(r, 0, frame=0, a=88, t1=5, t2=9,
                                            wrongs=["divided", "inverted_time",
                                                    "reciprocal"])),
    S("t9.m1.25", lambda r: coverage_equation(r, 0, frame=0, c=170, k=2,
                                              wrongs=["once", "times", "times_coats"])),
    S("t9.m2.23", lambda r: area_convert(r, 0, frame="town", n=F(436, 100),
                                         units=AREA_WHOLE[0], fmt="mcq",
                                         wrongs=["reciprocal_once", "once",
                                                 "reciprocal_squared"])),
    # 94 is 64 + 30, which CB's explanation leaves unexplained; 61 and 67 are
    # the subtraction and the addition of the 3
    S("t10.m2.1", lambda r: convert_alt1(r, 0, frame="speed", n=64, op="mul",
                                         units=FOOT_YARD, fmt="mcq",
                                         wrongs=["subtract", "add", "inverted"])),
    S("t11.m2.27", lambda r: area_convert(r, 0, frame="equiv_k", n=46,
                                          units=AREA_DECIMAL[0], n_places=2,
                                          fmt="spr")),
]

EXCLUDED: dict[str, str] = {}
