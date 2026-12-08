"""Algebra -> Linear Functions.

Eighty-six official items across three tiers, collapsed to twenty-three
templates in six families. The axes the source actually varies are the surface
form of the rule (mx + b, b - kx, (ax + c)/d, a table, a drawn line), what is
asked for (a value, a coefficient, an intercept, an equation, a sentence), and
-- the one that matters most here -- which family of wrong answers the item
writer reached for, since an interpretation item's distractors are as much a
part of the item as its numbers.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import basic as B
from .families import context as C
from .families import define as D
from .families import easy as EZ
from .families import graph as G
from .families import interpret as I
from .families import m2 as M2
from .families import printed as BB
from .families import symbolic as S
from .families import traps as T
from .families import variety as V
from .families import scenario as SC
from .families import scenario_w3 as SW3
from .families import fixes_t5 as T5F
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "lin.evaluate": B.evaluate,
    "lin.coefficient": B.coefficient,
    "lin.combine": B.combine,
    "lin.inner_scale": B.inner_scale,
    "lin.from_points": D.from_points,
    "lin.from_table": D.from_table,
    "lin.define_line": D.define_line,
    "lin.table_facts": D.table_facts,
    "lin.x_intercept": D.x_intercept,
    "lin.y_intercept": D.y_intercept,
    "lin.model_equation": C.model_equation,
    "lin.per_unit_model": C.per_unit_model,
    "lin.tiered_cost": C.tiered_cost,
    "lin.model_value": C.model_value,
    "lin.context_two_points": C.context_two_points,
    "lin.interpret_slope": I.interpret_slope,
    "lin.interpret_constant": I.interpret_constant,
    "lin.interpret_x_intercept": I.interpret_x_intercept,
    "lin.graph_read": G.graph_read,
    "lin.graph_shifted": G.graph_shifted,
    "lin.parameter_intercept": S.parameter_intercept,
    "lin.affine_conversion": S.affine_conversion,
    "lin.unit_relation": S.unit_relation,
    # m1 wording siblings (families/variety.py) and easy siblings (families/easy.py)
    "lin.affine_conversion_alt1": V.affine_conversion_alt1,
    "lin.interpret_x_intercept_alt1": V.interpret_x_intercept_alt1,
    "lin.tiered_cost_alt1": V.tiered_cost_alt1,
    "lin.unit_relation_alt1": V.unit_relation_alt1,
    "lin.interpret_slope_easy1": EZ.interpret_slope_easy1,
    "lin.interpret_constant_easy1": EZ.interpret_constant_easy1,
    "lin.interpret_constant_easy2": EZ.interpret_constant_easy2,
    "lin.model_value_easy1": EZ.model_value_easy1,
    "lin.model_value_easy2": EZ.model_value_easy2,
    # m1 Bluebook new kinds (families/printed.py)
    "lin.solve_input": BB.solve_input,
    "lin.coefficient_easy1": BB.coefficient_easy1,
    "lin.y_intercept_easy1": BB.y_intercept_easy1,
    "lin.describe_growth": BB.describe_growth,
    "lin.slope_of_rule": BB.slope_of_rule,
    "lin.fee_and_rate": BB.fee_and_rate,
    "lin.intercept_sum": BB.intercept_sum,
    "lin.quotient_table": BB.quotient_table,
    "lin.table_shifted": BB.table_shifted,
    "lin.parameter_value": BB.parameter_value,
    "lin.tiered_from_total": BB.tiered_from_total,
    "lin.shift_constant": BB.shift_constant,
    # m2 wording siblings and medium depth (families/m2.py)
    "lin.fee_and_rate_alt1": M2.fee_and_rate_alt1,
    "lin.tiered_from_total_alt1": M2.tiered_from_total_alt1,
    "lin.shift_constant_alt1": M2.shift_constant_alt1,
    "lin.x_intercept_med1": M2.x_intercept_med1,
    "lin.from_table_med1": M2.from_table_med1,
    "lin.context_two_points_med1": M2.context_two_points_med1,
    "lin.model_change": M2.model_change,
    # task-5 corrected siblings (families/traps.py), each serving in place of its parent
    "lin.affine_conversion_alt2": T.affine_conversion_alt2,
    "lin.combine_alt1": T.combine_alt1,
    "lin.inner_scale_alt1": T.inner_scale_alt1,
    "lin.x_intercept_alt1": T.x_intercept_alt1,
    "lin.model_value_easy1_alt1": T.model_value_easy1_alt1,
    "lin.model_value_easy2_alt1": T.model_value_easy2_alt1,
    "lin.slope_of_rule_alt1": T.slope_of_rule_alt1,
    "lin.graph_read_alt1": T.graph_read_alt1,
    # task-3 scenario siblings (families/scenario.py), served as VARIANTS of their parents
    "lin.model_value_alt1": SC.model_value_alt1,
    "lin.interpret_slope_alt1": SC.interpret_slope_alt1,
    "lin.graph_read_alt2": SC.graph_read_alt2,
    "lin.interpret_constant_alt1": SC.interpret_constant_alt1,
    "lin.interpret_x_intercept_alt2": SC.interpret_x_intercept_alt2,
    "lin.fee_and_rate_alt2": SC.fee_and_rate_alt2,
    "lin.context_two_points_alt1": SC.context_two_points_alt1,
    "lin.model_equation_alt1": SC.model_equation_alt1,
    # task-3 wave-3 scenario siblings (families/scenario_w3.py), served as VARIANTS of their parents
    "lin.tiered_from_total_alt2": SW3.tiered_from_total_alt2,
    "lin.shift_constant_alt2": SW3.shift_constant_alt2,
    "lin.from_table_med1_alt1": SW3.from_table_med1_alt1,
    # meeting 2026-12-07 task 5: corrected siblings, served in place of their parents (families/fixes_t5.py;
    # satbank/serving.py REPLACED)
    "lin.tiered_from_total_alt3": T5F.tiered_from_total_alt3,
}

TOPIC = Topic(
    slug="linear_functions",
    name="Linear Functions",
    domain="Algebra",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
