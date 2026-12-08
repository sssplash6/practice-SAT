"""Algebra -> Linear Inequalities in One or Two Variables.

Forty-six official items across three tiers, and eighteen templates. The axes
the source varies are what the answer looks like -- a relation, a system, a
count, a point, a band -- and, underneath all of them, one rule: which way the
relation points. Every template here can print the mistake that leaves the
boundary right and the direction wrong, because that is the mistake this topic
is written to catch.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import alts as A
from .families import bands as B
from .families import bluebook_kinds as K
from .families import counting as C
from .families import depth as D
from .families import easy as Y
from .families import interpret as N
from .families import model as M
from .families import points as P
from .families import scenario as SC
from .families import scenario2 as SC2
from .families import scenario_w3 as SC3
from .families import solve as S
from .families import supply as U
from .families import traps as T
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "ineq.budget_max_grid": U.budget_max,
    "ineq.interval_count_grid": U.interval_count,
    "ineq.two_sided_bound_grid": U.two_sided_bound,
    "ineq.perimeter_limit_grid": U.perimeter_limit,
    "ineq.solve_linear": S.solve_linear,
    "ineq.greatest_value": S.greatest_value,
    "ineq.y_range_from_system": S.y_range_from_system,
    "ineq.range_solve": S.range_solve,
    "ineq.triangle_third_side": S.triangle_third_side,
    "ineq.allowable_dimension": S.allowable_dimension,
    "ineq.model_two_var": M.model_two_var,
    "ineq.model_one_var": M.model_one_var,
    "ineq.model_system": M.model_system,
    "ineq.whole_number_bound": C.whole_number_bound,
    "ineq.pair_max": C.pair_max,
    "ineq.value_in_range": C.value_in_range,
    "ineq.which_interval": C.which_interval,
    "ineq.point_solution": P.point_solution,
    "ineq.band_from_extremes": B.band_from_extremes,
    "ineq.band_scale": B.band_scale,
    "ineq.band_formula": B.band_formula,
    "ineq.interpret": N.interpret,
    # math wave m1: new wording for older templates, and the easy tier
    "ineq.budget_max_grid_alt1": A.budget_max_alt,
    "ineq.pair_max_alt1": A.pair_max_alt,
    "ineq.perimeter_limit_grid_alt1": A.perimeter_limit_alt,
    "ineq.triangle_third_side_alt1": A.triangle_third_side_alt,
    "ineq.range_solve_alt1": A.range_solve_alt,
    "ineq.allowable_dimension_alt1": A.allowable_dimension_alt,
    "ineq.band_scale_alt1": A.band_scale_alt,
    "ineq.whole_number_bound_easy1": Y.shortfall_easy,
    "ineq.whole_number_bound_easy2": Y.packages_easy,
    "ineq.model_one_var_easy1": Y.per_unit_model_easy,
    # math wave m1 C2: new kinds for the Bluebook practice tests
    "ineq.table_solution": K.table_solution,
    "ineq.band_from_extremes_alt1": K.band_extremes_alt,
    "ineq.whole_number_bound_easy3": K.rate_goal_easy,
    "ineq.model_one_var_easy2": K.fee_rate_model_easy,
    "ineq.model_two_var_alt1": K.two_price_alt,
    "ineq.consecutive_model": K.consecutive_model,
    "ineq.graph_shaded": K.graph_shaded,
    # math wave m2: hard depth (D) and medium siblings that hold the medium tier
    "ineq.model_system_hard1": D.model_system_hard,
    "ineq.y_range_from_system_hard1": D.y_range_hard,
    "ineq.graph_shaded_hard1": D.graph_shaded_hard,
    "ineq.interpret_hard1": D.interpret_hard,
    "ineq.whole_number_bound_hard1": D.membership_hard,
    "ineq.band_formula_alt1": D.band_formula_alt,
    "ineq.which_interval_alt1": D.which_interval_alt,
    "ineq.model_one_var_med1": D.payback_med,
    # meeting 2026-12-07 task 5: corrected siblings that replace their parent
    # in serving (satbank/serving.py REPLACED); the parents still generate
    "ineq.band_scale_alt2": T.band_scale_fix,
    "ineq.band_scale_alt3": T.band_scale_alt_fix,
    "ineq.pair_max_alt2": T.pair_max_fix,
    "ineq.pair_max_alt3": T.pair_max_alt_fix,
    "ineq.value_in_range_alt1": T.value_in_range_fix,
    "ineq.whole_number_bound_alt1": T.whole_number_bound_fix,
    "ineq.whole_number_bound_easy3_alt1": T.rate_goal_fix,
    # meeting 2026-12-07 task 3: scenario siblings, situations from
    # satbank/scenarios (satbank/serving.py VARIANTS); the parents still serve
    "ineq.whole_number_bound_alt2": SC.whole_number_bound_scn,
    "ineq.budget_max_grid_alt2": SC.budget_max_scn,
    "ineq.model_one_var_easy2_alt1": SC.fee_rate_scn,
    "ineq.model_two_var_alt2": SC.two_item_scn,
    "ineq.band_scale_alt4": SC.band_scale_scn,
    # task 3 wave 2 (families/scenario2.py)
    "ineq.model_system_alt1": SC2.model_system_scn,
    "ineq.pair_max_alt4": SC2.pair_max_scn,
    "ineq.interpret_alt1": SC2.interpret_scn,
    # task 3 wave 3 (families/scenario_w3.py)
    "ineq.band_from_extremes_alt2": SC3.band_extremes_w3,
    "ineq.band_formula_alt2": SC3.band_formula_w3,
    "ineq.value_in_range_alt2": SC3.value_in_range_w3,
}

TOPIC = Topic(
    slug="linear_inequalities",
    name="Linear Inequalities",
    domain="Algebra",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
