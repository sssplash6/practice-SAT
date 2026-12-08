"""Algebra -> Linear Equations in Two Variables.

Eighty-one official items across three tiers, collapsed to twenty-two
templates in six families. Where Linear Functions varies the surface form of a
rule and asks what it does to a number, this topic varies what the two
variables are *for*: the same equation ax + by = c is a shopping bill, a
perimeter, a mixture and a pair of intercepts, and the question is as often
what one of its pieces means as what number solves it.

The axes the source actually varies are the form the equation arrives in
(standard, slope-intercept, a graph, a table, four tables to choose between),
what is asked of it (a value, a coefficient, an interpretation, an equation, a
slope, an intercept), and which family of wrong answers the item writer reached
for -- which for an interpretation item is the whole of the item.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import alts as X
from .families import bb as BB
from .families import graphs as G
from .families import interpret as I
from .families import lines as L
from .families import m2alts as A2
from .families import m2hard as H2
from .families import m2tiers as D2
from .families import model as M
from .families import scenario as SC
from .families import scenario_t1 as SC1
from .families import scenario_t1b as SC1B
from .families import scenario_w3 as SC3
from .families import solve as V
from .families import tables as T
from .families import traps as TR
from .families import traps_t1 as TR1
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "le2.model_standard": M.model_standard,
    "le2.model_percent": M.model_percent,
    "le2.material_table": M.material_table,
    "le2.interpret_coefficient": I.interpret_coefficient,
    "le2.interpret_constant": I.interpret_constant,
    "le2.interpret_point": I.interpret_point,
    "le2.substitute": V.substitute,
    "le2.context_substitute": V.context_substitute,
    "le2.mixture_solve": V.mixture_solve,
    "le2.slope_of_line": L.slope_of_line,
    "le2.parallel_perpendicular": L.parallel_perpendicular,
    "le2.slope_two_points": L.slope_two_points,
    "le2.point_on_line": L.point_on_line,
    "le2.line_equation": L.line_equation,
    "le2.intercepts": L.intercepts,
    "le2.equivalent_system": L.equivalent_system,
    "le2.line_from_graph": G.line_from_graph,
    "le2.graph_combinations": G.graph_combinations,
    "le2.table_equation": T.table_equation,
    "le2.which_table": T.which_table,
    "le2.table_symbolic": T.table_symbolic,
    "le2.table_line": T.table_line,
    # wave m1: new wordings of templates whose stems all opened the same way
    "le2.interpret_point_alt1": X.interpret_point_alt1,
    "le2.material_table_alt1": X.material_table_alt1,
    "le2.mixture_solve_alt1": X.mixture_solve_alt1,
    "le2.model_percent_alt1": X.model_percent_alt1,
    # wave m1 C2: new kinds from the Bluebook practice tests (families/bb.py)
    "le2.coefficient_gridin": BB.coefficient_gridin,
    "le2.interpret_excess": BB.interpret_excess,
    "le2.rate_plus_fixed": BB.rate_plus_fixed,
    "le2.line_slope_point": BB.line_slope_point,
    "le2.intercept_fraction_form": BB.intercept_fraction_form,
    "le2.table_context_standard": BB.table_context_standard,
    "le2.table_symbolic_equation": BB.table_symbolic_equation,
    "le2.coef_gap_mcq": BB.coef_gap_mcq,
    "le2.parallel_through": BB.parallel_through,
    "le2.model_rates": BB.model_rates,
    "le2.table_from_graph": BB.table_from_graph,
    "le2.graph_budget_equation": BB.graph_budget_equation,
    "le2.interpret_constant_alt1": BB.interpret_constant_alt1,
    "le2.substitute_alt1": BB.substitute_alt1,
    "le2.graph_unit_mass": BB.graph_unit_mass,
    # wave m2 F: new wordings of templates whose families opened too few ways
    "le2.coef_gap_mcq_alt1": A2.coef_gap_mcq_alt1,
    "le2.coefficient_gridin_alt1": A2.coefficient_gridin_alt1,
    "le2.graph_budget_equation_alt1": A2.graph_budget_equation_alt1,
    "le2.graph_unit_mass_alt1": A2.graph_unit_mass_alt1,
    "le2.interpret_constant_alt1_alt1": A2.interpret_constant_alt1_alt1,
    "le2.interpret_excess_alt1": A2.interpret_excess_alt1,
    "le2.model_rates_alt1": A2.model_rates_alt1,
    "le2.rate_plus_fixed_alt1": A2.rate_plus_fixed_alt1,
    "le2.substitute_alt1_alt1": A2.substitute_alt1_alt1,
    "le2.table_context_standard_alt1": A2.table_context_standard_alt1,
    # wave m2 D: hard and medium depth (families/m2tiers.py)
    "le2.parallel_perpendicular_hard1": D2.parallel_perpendicular_hard1,
    "le2.parallel_perpendicular_hard2": D2.parallel_perpendicular_hard2,
    "le2.which_table_hard1": D2.which_table_hard1,
    "le2.intercepts_hard1": D2.intercepts_hard1,
    "le2.graph_combinations_hard1": D2.graph_combinations_hard1,
    "le2.interpret_coefficient_hard1": D2.interpret_coefficient_hard1,
    "le2.slope_two_points_hard1": D2.slope_two_points_hard1,
    "le2.model_rates_hard1": D2.model_rates_hard1,
    "le2.model_percent_med1": D2.model_percent_med1,
    "le2.translate_intercept": D2.translate_intercept,
    "le2.model_standard_med1": D2.model_standard_med1,
    "le2.rate_plus_fixed_med1": D2.rate_plus_fixed_med1,
    "le2.interpret_constant_alt1_med1": D2.interpret_constant_alt1_med1,
    "le2.interpret_excess_med1": D2.interpret_excess_med1,
    # wave m2 D follow-up: two hard kinds on official 3.3 (families/m2hard.py)
    "le2.constants_to_graph": H2.constants_to_graph,
    "le2.graph_constant_signs": H2.graph_constant_signs,
    # task 3: scenario-driven siblings, situations from satbank/scenarios (families/scenario.py)
    "le2.coefficient_gridin_alt2": SC.coefficient_gridin_alt2,
    # task 3 group T1: scenario siblings of eight more parents (families/scenario_t1.py)
    "le2.graph_combinations_alt1": SC1.graph_combinations_alt1,
    "le2.graph_budget_equation_alt2": SC1.graph_budget_equation_alt2,
    "le2.interpret_coefficient_alt1": SC1.interpret_coefficient_alt1,
    "le2.model_rates_alt2": SC1.model_rates_alt2,
    "le2.graph_unit_mass_alt2": SC1.graph_unit_mass_alt2,
    "le2.rate_plus_fixed_alt2": SC1.rate_plus_fixed_alt2,
    "le2.mixture_solve_alt2": SC1.mixture_solve_alt2,
    "le2.model_percent_alt2": SC1.model_percent_alt2,
    # task 3 wave 2 (families/scenario_t1b.py)
    "le2.interpret_excess_alt3": SC1B.interpret_excess_alt3,
    "le2.interpret_constant_alt1_alt2": SC1B.interpret_constant_alt1_alt2,
    "le2.substitute_alt2": SC1B.substitute_alt2,
    "le2.interpret_point_alt2": SC1B.interpret_point_alt2,
    "le2.coef_gap_mcq_alt4": SC1B.coef_gap_mcq_alt4,
    # task 5: corrected siblings that replace a parent in serving (families/traps.py)
    "le2.intercepts_alt1": TR.intercepts_alt1,
    "le2.line_from_graph_alt1": TR.line_from_graph_alt1,
    "le2.interpret_excess_alt2": TR.interpret_excess_alt2,
    "le2.coef_gap_mcq_alt2": TR.coef_gap_mcq_alt2,
    "le2.coef_gap_mcq_alt3": TR.coef_gap_mcq_alt3,
    "le2.context_substitute_alt1": TR.context_substitute_alt1,
    # task 3 T1 review: corrected sibling that replaces le2.graph_unit_mass_alt1 in serving (families/traps_t1.py)
    "le2.graph_unit_mass_alt3": TR1.graph_unit_mass_alt3,
    # task 3 wave 3 (families/scenario_w3.py)
    "le2.table_context_standard_alt2": SC3.table_context_standard_alt2,
    "le2.context_substitute_alt2": SC3.context_substitute_alt2,
    "le2.model_standard_alt1": SC3.model_standard_alt1,
}

TOPIC = Topic(
    slug="linear_equations_in_two_variables",
    name="Linear Equations in Two Variables",
    domain="Algebra",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
