"""Problem-Solving and Data Analysis -> One-Variable Data: Distributions and
Measures of Centre and Spread.

Eighteen templates over the 49 official items. The topic has two halves that
need different machinery: the half that computes a number off a list, a table,
a bar graph, a dot plot or a box plot, and the half that decides which of four
sentences about centre and spread is true. Both are checked the same way --
every answer is re-derived in `audit.py` from the item's own parameters, and
for a sentence the re-derivation fills in the comparison itself.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import basic as B
from .families import boxes as X
from .families import compare as C
from .families import freq as Q
from .families import means as M
from .families import supply as U
from .families import alts as A
from .families import easy as Y
from .families import kinds as K
from .families import depth as D
from .families import traps as T
from .families import traps2 as T2
from .families import scenario as SC
from .families import fillers as FL
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "ovd.shifted_mean_grid": U.shifted_mean,
    "ovd.scaled_range_grid": U.scaled_range,
    "ovd.list_stat": B.list_stat,
    "ovd.table_stat": B.table_stat,
    "ovd.bar_read": B.bar_read,
    "ovd.freq_stat": Q.freq_stat,
    "ovd.freq_order": Q.freq_order,
    "ovd.freq_two_groups": Q.freq_two_groups,
    "ovd.freq_choose": Q.freq_choose,
    "ovd.compare_sets": C.compare_sets,
    "ovd.sd_compare": C.sd_compare,
    "ovd.measure_effect": C.measure_effect,
    "ovd.odd_measure": C.odd_measure,
    "ovd.new_data_set": C.new_data_set,
    "ovd.box_read": X.box_read,
    "ovd.box_compare": X.box_compare,
    "ovd.unknown_value": M.unknown_value,
    "ovd.mean_totals": M.mean_totals,
    "ovd.mean_identity": M.mean_identity,
    "ovd.reason_center": M.reason_center,
    "ovd.must_be_true": M.must_be_true,
    # math wave m1: second wordings and the easy tier
    "ovd.shifted_mean_grid_alt1": A.shifted_mean_alt1,
    "ovd.scaled_range_grid_alt1": A.scaled_range_alt1,
    "ovd.freq_stat_alt1": A.freq_stat_alt1,
    "ovd.freq_order_alt1": A.freq_order_alt1,
    "ovd.freq_two_groups_alt1": A.freq_two_groups_alt1,
    "ovd.freq_choose_alt1": A.freq_choose_alt1,
    "ovd.compare_sets_alt1": A.compare_sets_alt1,
    "ovd.sd_compare_alt1": A.sd_compare_alt1,
    "ovd.new_data_set_alt1": A.new_data_set_alt1,
    "ovd.must_be_true_alt1": A.must_be_true_alt1,
    "ovd.freq_stat_easy1": Y.freq_stat_easy1,
    "ovd.new_data_set_easy1": Y.new_data_set_easy1,
    "ovd.mean_totals_easy1": Y.mean_totals_easy1,
    "ovd.unknown_value_easy1": Y.unknown_value_easy1,
    # math wave m1: new kinds from the Bluebook practice tests
    "ovd.table_gap": K.table_gap,
    "ovd.line_read": K.line_read,
    "ovd.grouped_median": K.grouped_median,
    "ovd.dot_pair": K.dot_pair,
    "ovd.hist_mean_gap": K.hist_mean_gap,
    "ovd.append_compare": K.append_compare,
    # math wave m2: wording variety and the hard tier
    "ovd.line_read_alt1": D.line_read_alt1,
    "ovd.line_read_alt2": D.line_read_alt2,
    "ovd.hist_mean_gap_alt1": D.hist_mean_gap_alt1,
    "ovd.hist_mean_gap_alt2": D.hist_mean_gap_alt2,
    "ovd.freq_stat_hard1": D.freq_stat_hard1,
    "ovd.table_stat_hard1": D.table_stat_hard1,
    # meeting 2026-12-07 task 5: corrected siblings, each serving in place of
    # its parent (satbank/serving.py REPLACED)
    "ovd.line_read_alt3": T.line_read_alt3,
    "ovd.sd_compare_alt2": T.sd_compare_alt2,
    "ovd.sd_compare_alt3": T.sd_compare_alt3,
    "ovd.box_read_alt1": T.box_read_alt1,
    "ovd.mean_totals_alt1": T.mean_totals_alt1,
    "ovd.unknown_value_alt1": T.unknown_value_alt1,
    "ovd.compare_sets_alt2": T2.compare_sets_alt2,
    "ovd.compare_sets_alt3": T2.compare_sets_alt3,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "ovd.list_stat_alt1": FL.list_stat_alt1,
    "ovd.table_stat_alt1": FL.table_stat_alt1,
    "ovd.freq_two_groups_alt2": FL.freq_two_groups_alt2,
    "ovd.freq_two_groups_alt3": FL.freq_two_groups_alt3,
    # meeting 2026-12-07 task 3: scenario siblings, situations from satbank/scenarios
    # (families/scenario.py), serving as VARIANTS of their parents
    "ovd.hist_mean_gap_alt3": SC.hist_mean_gap_alt3,
    "ovd.new_data_set_alt2": SC.new_data_set_alt2,
    "ovd.dot_pair_alt1": SC.dot_pair_alt1,
    "ovd.freq_stat_alt2": SC.freq_stat_alt2,
    "ovd.line_read_alt4": SC.line_read_alt4,
    "ovd.box_compare_alt1": SC.box_compare_alt1,
    "ovd.box_read_alt2": SC.box_read_alt2,
}

# meeting 2026-12-07 task 3, wave 3 (W3a): scenario siblings in families/scenario_w3.py, serving as VARIANTS
from .families import scenario_w3 as SC3  # noqa: E402

TEMPLATES.update({
    "ovd.sd_compare_alt4": SC3.sd_compare_alt4,
    "ovd.table_stat_alt2": SC3.table_stat_alt2,
    "ovd.freq_choose_alt2": SC3.freq_choose_alt2,
    "ovd.reason_center_alt1": SC3.reason_center_alt1,
    "ovd.mean_totals_alt2": SC3.mean_totals_alt2,
    "ovd.grouped_median_alt1": SC3.grouped_median_alt1,
})

TOPIC = Topic(
    slug="one_variable_data",
    name="One-Variable Data: Distributions and Measures of Centre and Spread",
    domain="Problem-Solving and Data Analysis",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
