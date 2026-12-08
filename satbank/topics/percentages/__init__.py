"""Problem-Solving and Data Analysis -> Percentages.

Fifty-two official items collapse to eighteen templates in three families:
one percent applied once (`basic`), percents applied in sequence (`chains`),
and percents read off a table (`data`).

The distinguishing feature of this topic is that its wrong answers are
already known. A student who gets a percent item wrong nearly always made one
of a short list of mistakes -- subtracted the percent as if it were a count,
put the decimal point one place out, divided by the new value instead of the
original, added two percents that should have been compounded -- and every
option in this package is one of those, named in the words a teacher would
use when handing the paper back.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import basic as B
from .families import chains as C
from .families import data as D
from .families import alts as A
from .families import easy as E
from .families import kinds as K
from .families import balanced as F1
from .families import balanced_chains as F2
from .families import balanced_data as F3
from .families import scenario_t8 as SC8
from .families import fillers as FL
from .families import scenario_w3 as SW3
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "pct.of": B.percent_of,
    "pct.find_percent": B.find_percent,
    "pct.increase_decrease": B.increase_decrease,
    "pct.reverse": B.reverse,
    "pct.change": B.change,
    "pct.multiplier": B.multiplier,
    "pct.expression": B.expression,
    "pct.compound_share": C.compound_share,
    "pct.successive": C.successive,
    "pct.two_step": C.two_step,
    "pct.markup_discount": C.markup_discount,
    "pct.repeated_rate": C.repeated_rate,
    "pct.remainder_total": C.remainder_total,
    "pct.per_serving_model": C.per_serving_model,
    "pct.table_share": D.table_share,
    "pct.percent_table": D.percent_table,
    "pct.series": D.series_change,
    "pct.conclusion": D.conclusion,
    # wave m1: the same mathematics in new situations, and an easy tier
    "pct.percent_table_alt1": A.percent_table_alt1,
    "pct.reverse_alt1": A.reverse_alt1,
    "pct.repeated_rate_alt1": A.repeated_rate_alt1,
    "pct.remainder_total_alt1": A.remainder_total_alt1,
    "pct.conclusion_alt1": A.conclusion_alt1,
    "pct.find_percent_easy1": E.find_percent_easy1,
    "pct.of_easy1": E.of_easy1,
    # wave m1 C2: Bluebook shapes no original template asks
    "pct.result_of_increase": K.result_of_increase,
    "pct.growth_factor": K.growth_factor,
    "pct.cost_from_sale": K.cost_from_sale,
    "pct.increase_decrease_easy1": K.increase_decrease_easy1,
    # meeting 2026-12-07 task 5: corrected siblings that replace their parent in
    # serving (satbank/serving.py REPLACED); the parents still generate by seed
    "pct.find_percent_alt1": F1.find_percent_alt1,
    "pct.find_percent_easy1_alt1": F1.find_percent_easy1_alt1,
    "pct.of_easy1_alt1": F1.of_easy1_alt1,
    "pct.result_of_increase_alt1": F1.result_of_increase_alt1,
    "pct.compound_share_alt1": F2.compound_share_alt1,
    "pct.two_step_alt1": F2.two_step_alt1,
    "pct.repeated_rate_alt2": F2.repeated_rate_alt2,
    "pct.repeated_rate_alt3": F2.repeated_rate_alt3,
    "pct.remainder_total_alt2": F2.remainder_total_alt2,
    "pct.percent_table_alt2": F3.percent_table_alt2,
    "pct.percent_table_alt3": F3.percent_table_alt3,
    "pct.series_alt1": F3.series_alt1,
    "pct.conclusion_alt2": F3.conclusion_alt2,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "pct.change_alt1": FL.change_alt1,
    "pct.of_alt1": FL.of_alt1,
    "pct.increase_decrease_alt1": FL.increase_decrease_alt1,
    "pct.table_share_alt1": FL.table_share_alt1,
    "pct.remainder_total_alt3": FL.remainder_total_alt3,
    # meeting 2026-12-07, task 3 group T8: a scenario sibling that serves in a share
    # of the parent's draws (satbank/serving.py VARIANTS; families/scenario_t8.py)
    "pct.growth_factor_alt1": SC8.growth_factor_alt1,
    # task 3 wave 3, group W3d: scenario siblings (VARIANTS; families/scenario_w3.py)
    "pct.reverse_alt2": SW3.reverse_alt2,
    "pct.conclusion_alt3": SW3.conclusion_alt3,
}

TOPIC = Topic(
    slug="percentages",
    name="Percentages",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
