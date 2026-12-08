"""The Bluebook practice-test items of this topic (wave m1, C2).

Same pattern as `sources.py`, and the same rule: no answer is written here.
Each record drives a template with the page's own numbers and, where the
template has a named pool, names the wrong answers College Board printed, in
printed order; the engine works out which option is right.

These items never go into `material/keys`, `material/transcripts` or
`sources.py`.
"""

from __future__ import annotations

from ...topic import S
from .families.bluebook_kinds import mean_money, poll_margin
from .families.estimate_alt import scale_count_alt
from .families.interpret import interpret_percent

ALL = [
    # the same page as official item 2.8
    S("t4.m2.10", lambda r: interpret_percent(r, 0, ctx="characteristic",
                                              est="49/100", moe="1/25",
                                              options=["interval", "plausible_below",
                                                       "point_exact",
                                                       "plausible_above"],
                                              tier="medium")),
    S("t5.m1.10", lambda r: scale_count_alt(r, 0, ctx="employees", N=400, n=20,
                                            k=16,
                                            wrongs=["sample_complement",
                                                    "not_selected",
                                                    "pop_minus_count"],
                                            tier="easy")),
    S("t8.m1.5", lambda r: mean_money(r, 0, ctx="tomatoes", n=30, est=423, moe=8,
                                      options=["interval", "outside",
                                               "below_lower", "above_upper"],
                                      tier="easy")),
    S("t9.m1.26", lambda r: poll_margin(r, 0, ctx="mayor", a=483, b=320, N=6_424,
                                        wrongs=["sample_difference",
                                                "leader_votes",
                                                "pop_minus_sample"],
                                        tier="hard")),
    S("t11.m1.10", lambda r: scale_count_alt(r, 0, ctx="cable", N=30_000, n=300,
                                             k=8,
                                             wrongs=["sample_count", "added_zero",
                                                     "dropped_zero"],
                                             tier="easy")),
]

EXCLUDED: dict[str, str] = {}
