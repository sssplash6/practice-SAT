"""The Probability items of Bluebook practice tests 4 to 11, as the parameters
that rebuild them.

Same pattern as `sources.py`: no answer appears here; each row hands a template
the numbers the test printed and the check compares the engine's answer with
`material/bluebook/transcript.json`. `wrongs=` names, in printed order, the
printed wrong answers a named misconception reaches. Bluebook items never go
into `sources.py`, `material/keys` or `material/transcripts`.
"""

from __future__ import annotations

from ...topic import S
from .families.freq import freq_table
from .families.simple import data_set, subset
from .families.twoway import marginal
from .families.variety import marginal_alt1, three_groups

TILES = [[10, 20, 25], [20, 10, 15]]
RIVER = [[17, 11], [18, 89]]
MASCOT = [[4, 9, 9], [9, 2, 9], [4, 6, 4], [6, 9, 9]]

ALL = [
    S("t4.m2.13", lambda r: marginal(r, 0, scenario="tiles", cells=TILES, axis="col",
                                     idx=0, margins=True, fmt="spr")),
    S("t5.m2.12", lambda r: three_groups(r, 0, scenario="theater", n=350, p="0.48",
                                         p2="0.24",
                                         wrongs=["rest_as_count", "second", "first"]),
      "option B prints 40, which no modelled mistake reaches; the engine offers "
      "168, the theater A count"),
    S("t6.m2.3", lambda r: subset(r, 0, scenario="class", n=7, k=2, surface="reduced",
                                  wrongs=["one_over_total", "complement", "inverted"],
                                  fmt="mcq"),
      "houses on a street read as students in a class; option D prints 7/7 (every "
      "house blue), which the subset pool does not hold"),
    S("t7.m2.5", lambda r: data_set(r, 0, values=[-11, -9, 26], trait="positive",
                                    wrongs=["none", "complement", "all"], fmt="mcq")),
    S("t8.m1.2", lambda r: subset(r, 0, scenario="shipment", n=100, k=29,
                                  surface="reduced",
                                  wrongs=["one_over_part", "shift1", "one_over_total"],
                                  fmt="mcq"),
      "29 of every 100 beads read as 29 defective items in a shipment of 100; option "
      "A prints 1/2,900, which no modelled mistake reaches"),
    S("t9.m2.3", lambda r: marginal(r, 0, scenario="dealership", cells=RIVER,
                                    axis="row", idx=1, surface="ratio", margins=True,
                                    wrongs=["row0", "col0", "col1"], fmt="mcq"),
      "the columns print as visits to a dealership where the test prints east or "
      "west of the river; the cells, the rows and the question are the same"),
    S("t10.m1.8", lambda r: marginal_alt1(r, 0, scenario="mascot", cells=MASCOT,
                                          axis="row", idx=1, surface="reduced",
                                          margins=True, frame="noun", fmt="mcq"),
      "options 1/9, 1/5 and 2/3 are not any row, column or cell of the printed "
      "table over any of its totals; the engine offers its own named mistakes"),
    S("t11.m1.5", lambda r: freq_table(r, 0, scenario="sandwiches", counts=[15, 23, 3, 9],
                                       cats=["Turkey", "Chicken", "Ham", "Vegetarian"],
                                       idx=3, surface="reduced", total_row=True,
                                       wrongs=["count_as_decimal", "not", "over_others"],
                                       fmt="mcq"),
      "children at a camp read as a shop's sandwich sales; options C 1/4 and D 9/10 "
      "are not modelled"),
]

EXCLUDED: dict[str, str] = {}
