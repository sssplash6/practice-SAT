"""The 17 Bluebook practice-test items (tests 4 to 11) filed under Linear
Inequalities, encoded as the parameters that reproduce them (math wave m1, C2).

No answer is written here: `material/bluebook/transcript.json` holds the
printed answers, and the check drives each template with the item's own
numbers. These items never enter `sources.py`, `material/keys` or
`material/transcripts`.

Four items reuse an older template as it is (t4.m2.5, t4.m2.11 and t10.m1.7
are the official 1.12, 2.12 and 2.16 again; t8.m1.22 is a point_solution
system), one uses a new scene of ineq.pair_max_alt1, and the rest use the new kinds in
`families/bluebook_kinds.py`. A table of values is printed as the transcript
writes it, x column then y column: "x: 2, 4, 6; y: 19, 30, 41".
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.alts import pair_max_alt
from .families.bluebook_kinds import (band_extremes_alt, consecutive_model,
                                      fee_rate_model_easy, graph_shaded,
                                      rate_goal_easy, table_solution,
                                      two_price_alt)
from .families.counting import whole_number_bound
from .families.points import point_solution

ALL: list[Source] = [
    S("t4.m2.5", lambda r: point_solution(r, 0, ask="system", x=8, y=2)),
    S("t4.m2.11", lambda r: whole_number_bound(r, 0, scene="trailer", fee=500,
                                               rate=120, limit=4600)),
    S("t5.m1.12", lambda r: band_extremes_alt(r, 0, scene="snowfall",
                                              lo=F(3, 5), hi=F(9, 5),
                                              wrongs=["sum_floor", "hi_floor",
                                                      "zero_lo"])),
    S("t5.m2.19", lambda r: table_solution(
        r, 0, rows=[("lin", 2, -1, 883, ">")], tier="hard",
        tables=[([440, 441, 442], [0, -2, -4]), ([440, 442, 441], [0, -2, -4]),
                ([442, 440, 441], [0, -2, -4]), ([442, 441, 440], [0, -2, -4])])),
    S("t6.m1.4", lambda r: band_extremes_alt(r, 0, scene="airplane", lo=150,
                                             hi=170,
                                             wrongs=["diff_cap", "lo_cap",
                                                     "hi_cap"])),
    S("t6.m1.11", lambda r: table_solution(
        r, 0, rows=[("y", 4, 8, ">")],
        tables=[([2, 4, 6], [19, 30, 41]), ([2, 4, 6], [8, 16, 24]),
                ([2, 4, 6], [13, 18, 23]), ([2, 4, 6], [13, 21, 29])])),
    S("t7.m1.23", lambda r: consecutive_model(r, 0, parity="odd", count=4, m=12,
                                              target=4, pair=[1, 3], d=26,
                                              op="<=", phrase="less",
                                              wrongs=["reversed", "position",
                                                      "both"])),
    S("t7.m2.16", lambda r: table_solution(
        r, 0, rows=[("y", 1, 0, "<"), ("var", "x", 22, "<")],
        tables=[([19, 20, 21], [18, 19, 20]), ([19, 20, 21], [20, 21, 22]),
                ([23, 24, 25], [22, 23, 24]), ([23, 24, 25], [24, 25, 26])])),
    S("t8.m1.21", lambda r: pair_max_alt(r, 0, scene="candles", w1=F(49, 10),
                                         w2=F(58, 5), least=200, cap=2200,
                                         fmt="spr")),
    S("t8.m1.22", lambda r: point_solution(r, 0, ask="point",
                                           rows=[("y", 1, 7, "<="),
                                                 ("y", -2, -1, ">=")],
                                           cands=[(-14, 0), (0, -14), (0, 14),
                                                  (14, 0)], frame=1)),
    S("t9.m1.3", lambda r: rate_goal_easy(r, 0, scene="hike", rate=4, goal=24,
                                          who="Ty",
                                          wrongs=["rate", "subtract", "goal"])),
    S("t9.m2.22", lambda r: table_solution(
        r, 0, rows=[("y", 13, -18, ">")],
        tables=[([3, 5, 8], [21, 47, 86]), ([3, 5, 8], [26, 42, 86]),
                ([3, 5, 8], [16, 42, 81]), ([3, 5, 8], [26, 52, 91])])),
    S("t10.m1.3", lambda r: fee_rate_model_easy(r, 0, scene="surfboard", fee=25,
                                                rate=10, cap=75,
                                                wrongs=["no_fee", "swapped",
                                                        "fee_only"])),
    S("t10.m1.7", lambda r: whole_number_bound(r, 0, scene="venue", fee=35,
                                               rate=F(41, 4), limit=300)),
    S("t10.m1.19", lambda r: table_solution(
        r, 0, rows=[("y", 5, 6, "<")],
        tables=[([3, 5, 7], [17, 27, 37]), ([3, 5, 7], [17, 35, 37]),
                ([3, 5, 7], [25, 35, 45]), ([3, 5, 7], [21, 31, 41])])),
    S("t11.m2.8", lambda r: two_price_alt(r, 0, scene="packing",
                                          p1=F(187, 100), p2=F(12, 5), total=15,
                                          who="Leo",
                                          wrongs=["flip", "swap", "swap_flip"])),
    S("t11.m2.10", lambda r: graph_shaded(r, 0, shape="horizontal", c=36,
                                          op=">=", window="tall",
                                          wrongs=["axis_flip", "axis",
                                                  "flip"])),
]

EXCLUDED: dict[str, str] = {}
