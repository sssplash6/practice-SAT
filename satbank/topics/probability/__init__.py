"""Problem-Solving and Data Analysis -> Probability.

Sixteen templates over the 36 official items. Two thirds of the set reads a
printed table, and the sharp edge throughout is the denominator: "given that"
turns P(A and B) into P(A|B), and choosing P(B|A) instead is both the mistake
the items exist to test and the mistake an engine can make without anybody
noticing, because the audit would re-derive the same wrong thing.

So the arithmetic is arranged to make that impossible rather than unlikely.
`world.py` builds a table from its cells alone and derives every margin; a
question is an event and a condition, each a set of cells; and the value is
always

    count(event and condition) / count(condition)

with the condition the whole table when the question is unconditional. No
template picks a numerator and a denominator, so there is no line of code in
which the wrong denominator could be written. The reversed conditional is a
named member of every conditional pool -- `reverse` -- and prints as a wrong
answer with the teacher's sentence beside it.

Three further rules the topic keeps:

* **Exactness.** Every count and every probability is a `fractions.Fraction`
  from the cell to the page. `values.PVal` carries the exact value *and* the
  string printed for it, because the College Board prints the same number as
  10/40, as 1/4, as 0.40 and as 13.3%, and `Exact` can hold only the second.
* **The halfway guard.** Any stem that says *closest*, *nearest* or
  *approximately*, or that asks for a percent, refuses a draw whose value sits
  exactly between two printable answers (`values.unambiguous`, copied from
  `percentages`), and a "closest to" page additionally refuses a draw where
  two printed options are equally near the exact value.
* **Griddable answers.** A grid-in whose value will not fit the digital SAT's
  five characters is refused at draw time by `values.grid`, not discovered
  later: 23/60 and 0.26 are answers a student can enter, 415/799 is not.

`option_check.py` reads the printed page back -- adding the table up from its
own cells, finding the event and the condition in the printed stem, and
recomputing every printed option -- and shares nothing with the code above.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import depth as H
from .families import derived as D
from .families import freq as F
from .families import fictional as R
from .families import scenario as SC
from .families import scenario_w2 as SW2
from .families import scenario_w3 as SW3
from .families import simple as S
from .families import traps as X
from .families import twoway as T
from .families import variety as V
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "prob.bag": S.bag,
    "prob.subset": S.subset,
    "prob.data_set": S.data_set,
    "prob.count_from_prob": S.count_from_prob,
    "prob.symbolic": S.symbolic,
    "prob.rate_share": S.rate_share,
    "prob.freq_table": F.freq_table,
    "prob.freq_grouped": F.freq_grouped,
    "prob.two_way.marginal": T.marginal,
    "prob.two_way.joint": T.joint,
    "prob.two_way.conditional": T.conditional,
    "prob.two_way.grouped": T.grouped,
    "prob.two_way.missing_cell": D.missing_cell,
    "prob.two_way.cell_from_total": D.cell_from_total,
    "prob.two_way.percent_columns": D.percent_columns,
    "prob.two_way.nearest_row": D.nearest_row,
    # wave m1: new situations and sentence frames for three one-voice templates
    "prob.freq_grouped_alt1": V.freq_grouped_alt1,
    "prob.freq_grouped_alt2": V.freq_grouped_alt2,
    "prob.two_way.nearest_row_alt1": V.nearest_row_alt1,
    "prob.two_way.nearest_row_alt2": V.nearest_row_alt2,
    "prob.two_way.percent_columns_alt1": V.percent_columns_alt1,
    "prob.two_way.percent_columns_alt2": V.percent_columns_alt2,
    # wave m1 Bluebook: a larger two-way table, and the three-group count as mcq
    "prob.two_way.marginal_alt1": V.marginal_alt1,
    "prob.three_groups": V.three_groups,
    # wave m2: hard kinds the topic asked only at easy or medium (official 3.2 to 3.9)
    "prob.two_way.conditional_hard1": H.conditional_hard1,
    "prob.two_way.fill_then_conditional": H.fill_then_conditional,
    "prob.reverse_conditional": H.reverse_conditional,
    "prob.count_from_prob_hard1": H.count_from_prob_hard1,
    "prob.two_way.missing_event_cell": H.missing_event_cell,
    # task 5 (2026-12-07): corrected traps, each replacing its parent in serving
    "prob.subset_alt1": X.subset_alt1,
    "prob.data_set_alt1": X.data_set_alt1,
    "prob.freq_grouped_alt3": X.freq_grouped_alt3,
    "prob.freq_grouped_alt4": X.freq_grouped_alt4,
    "prob.freq_grouped_hard1": X.freq_grouped_hard1,
    "prob.two_way.cell_from_total_alt1": X.cell_from_total_alt1,
    "prob.two_way.joint_alt1": X.joint_alt1,
    # task 3 (2026-12-07): served siblings that never print a real-world table with made-up cells
    "prob.two_way.marginal_alt2": R.marginal_alt2,
    "prob.two_way.conditional_alt1": R.conditional_alt1,
    "prob.two_way.missing_cell_alt1": R.missing_cell_alt1,
    # task 3 group T5: scenario siblings, situations from satbank/scenarios (families/scenario.py)
    "prob.freq_grouped_alt5": SC.freq_grouped_alt5,
    "prob.two_way.joint_alt2": SC.joint_alt2,
    "prob.two_way.conditional_alt2": SC.conditional_alt2,
    "prob.two_way.cell_from_total_alt2": SC.cell_from_total_alt2,
    "prob.count_from_prob_alt1": SC.count_from_prob_alt1,
    "prob.two_way.grouped_alt1": SC.grouped_alt1,
    # task 3 wave 2: scenario siblings (families/scenario_w2.py)
    "prob.two_way.marginal_alt3": SW2.marginal_alt3,
    "prob.symbolic_alt1": SW2.symbolic_alt1,
    "prob.rate_share_alt1": SW2.rate_share_alt1,
    # task 3 wave 3 group W3g: scenario sibling (families/scenario_w3.py)
    # "prob.two_way.nearest_row_alt3": SW3.nearest_row_alt3,  # lead 2026-12-07: unregistered with its VARIANTS line (asking which round is nearest a share has no purpose)
}

TOPIC = Topic(
    slug="probability",
    name="Probability",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
