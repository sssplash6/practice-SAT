"""The 15 Percentages items of Bluebook practice tests 4 to 11, encoded as the
parameters that reproduce them (spec/math/m1/RUNBOOK.md, item C2).

No answer appears here: `tools/math_wave.py status` drives each template with
these numbers and compares against `material/bluebook/transcript.json`. These
items stay out of `material/keys`, `material/transcripts` and `sources.py`.

Ten are asked the way an existing template asks them. Five are shapes no
original template asked, and have their own templates in `families/kinds.py`:
an increase of more than 100% undone (t5.m1.25, t10.m1.25), one or two
increases as a multiplier (t9.m2.16, t6.m1.22), and a store's cost found back
from a marked-down price (t8.m2.21).
"""

from __future__ import annotations

from fractions import Fraction as F

from ...topic import S, Source
from .families.basic import change, find_percent, percent_of
from .families.chains import two_step
from .families.easy import CHERRIES, SEEDS, of_easy1
from .families.kinds import cost_from_sale, growth_factor, result_of_increase

ALL: list[Source] = [
    S("t4.m1.2", lambda r: find_percent(r, 0, frame="what_percentage_of", part=75,
                                        whole=300, fmt="mcq",
                                        wrongs=["part_as_percent", "difference",
                                                "doubled"])),
    S("t4.m2.27", lambda r: change(r, 0, frame="p_greater", old=30, new=210, fmt="spr")),
    S("t5.m1.25", lambda r: result_of_increase(r, 0, result=60, pct=400, fmt="mcq",
                                               wrongs=["percent_as_multiple",
                                                       "multiplied_by_percent",
                                                       "percent_less_result"])),
    # 44 and 1,760 are 10% and 400% of 440; the original pool names only the 200%
    S("t5.m2.1", lambda r: percent_of(r, 0, frame="bare", pct=20, n=440, fmt="mcq",
                                      wrongs=["ten_times", "complement", "doubled"])),
    S("t6.m1.22", lambda r: growth_factor(r, 0, frame="two", ctx=0, pcts=(14, 4),
                                          name="Zinah", y0=2007, fmt="mcq",
                                          wrongs=["percents_multiplied",
                                                  "changes_multiplied_plus_one",
                                                  "changes_added"])),
    S("t6.m2.7", lambda r: percent_of(r, 0, frame="tip_bill", pct=20, n=50, fmt="spr")),
    # 75 is 30% of 250, which the original pool does not name
    S("t7.m2.2", lambda r: percent_of(r, 0, frame="inventory", pct=6, n=250, fmt="mcq",
                                      ctx=("trees", "park", "birch trees", False),
                                      wrongs=["percent_itself", "whole_less_percent",
                                              "complement"])),
    S("t8.m1.7", lambda r: of_easy1(r, 0, ctx=SEEDS, pct=80, n=300, fmt="spr")),
    S("t8.m2.21", lambda r: cost_from_sale(r, 0, regular=F(117, 10), off=80, markup=30,
                                           thing="shirt", fmt="spr")),
    S("t9.m1.20", lambda r: find_percent(r, 0, frame="is_p_percent_of", part=13, whole=25,
                                         fmt="spr")),
    S("t9.m2.16", lambda r: growth_factor(r, 0, frame="one", ctx=0, pcts=(7,),
                                          town="Greenville", y0=2015, fmt="mcq",
                                          wrongs=["change_only", "decimal_slip",
                                                  "factor_decimal_slip"])),
    S("t10.m1.25", lambda r: result_of_increase(r, 0, result=684, pct=1800, fmt="mcq",
                                                wrongs=["multiplied_by_factor",
                                                        "multiplied_by_percent",
                                                        "percent_as_multiple"])),
    # 33 is half the 66 the difference gives; the original pool does not name it
    S("t10.m2.8", lambda r: find_percent(r, 0, frame="of_n_things", part=234000,
                                         whole=300000, fmt="mcq",
                                         ctx=("paper clips", "box", "size large", True),
                                         wrongs=["complement", "difference_in_thousands",
                                                 "halved"])),
    S("t11.m1.6", lambda r: of_easy1(r, 0, ctx=CHERRIES, pct=10, n=750, fmt="spr")),
    S("t11.m2.21", lambda r: two_step(r, 0, pct1=55, up1=False, pct2=320, up2=True,
                                      start=160, ask="value", letters=("a", "b"),
                                      fmt="spr")),
]

EXCLUDED: dict[str, str] = {}
