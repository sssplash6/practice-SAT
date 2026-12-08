"""Algebra -> Linear Equations in One Variable.

Sixty-five official items across three tiers, and eighteen templates. The axes
the source actually varies are which side the unknown sits on, whether a
bracket has to be expanded, whether the numbers are integers, fractions or
decimals, whether the question wants the unknown or some other expression in
it, and whether the answer is a value, an equation, or a count of solutions.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import algebra as A
from .families import alts as X
from .families import easy as Y
from .families import hard as H
from .families import newkinds as N
from .families import context as C
from .families import structure as S
from .families import supply as U
from .families import traps as T
from .families import scenario as SC
from .families import scenario_w2 as SW2
from .families import scenario_w3 as SW3
from .families import fillers as FL
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "lin1.nested_distribution_grid": U.nested_distribution,
    "lin1.fraction_sum_grid": U.fraction_sum,
    "lin1.solve": A.solve,
    "lin1.distribute": A.distribute,
    "lin1.then_value": A.then_value,
    "lin1.chunk": A.chunk,
    "lin1.reciprocal": A.reciprocal,
    "lin1.count_solutions": S.count_solutions,
    "lin1.identity_constant": S.identity_constant,
    "lin1.no_solution_constant": S.no_solution_constant,
    "lin1.identity_pair": S.identity_pair,
    "lin1.no_solution_conditions": S.no_solution_conditions,
    "lin1.zero_chunk": S.zero_chunk,
    "lin1.equivalent_equation": S.equivalent_equation,
    "lin1.context_solve": C.context_solve,
    "lin1.model_count_mix": C.model_count_mix,
    "lin1.model_context": C.model_context,
    "lin1.expression_in_terms": C.expression_in_terms,
    "lin1.interpret_coefficient": C.interpret_coefficient,
    "lin1.percent_original": C.percent_original,
    # math wave m1: new wording (A) and the easy tier (B)
    "lin1.interpret_coefficient_alt1": X.interpret_rate,
    "lin1.interpret_coefficient_alt2": X.interpret_revenue,
    "lin1.context_solve_easy1": Y.context_part,
    "lin1.context_solve_easy2": Y.context_rate,
    "lin1.then_value_easy1": Y.then_value_easy,
    "lin1.count_solutions_easy1": Y.count_solutions_easy,
    "lin1.identity_constant_easy1": Y.identity_constant_easy,
    "lin1.model_context_easy1": Y.model_easy,
    "lin1.distribute_easy1": Y.distribute_easy,
    # math wave m1 C2: new kinds from the Bluebook practice tests
    "lin1.times_more": N.times_more,
    "lin1.no_solution_coef": N.no_solution_coef,
    "lin1.grouped_sum": N.grouped_sum,
    "lin1.context_decrease": N.context_decrease,
    "lin1.same_solution": N.same_solution,
    "lin1.model_fixed_rate": N.model_fixed_rate,
    "lin1.combined_total": N.combined_total,
    "lin1.chunk_expression": N.chunk_expression,
    "lin1.context_two_items": N.context_two_items,
    # math wave m2 D: the hard tier
    "lin1.context_solve_hard1": H.rate_two_readings,
    "lin1.model_context_hard1": H.model_two_step,
    "lin1.chunk_hard1": H.chunk_hard,
    "lin1.expression_in_terms_hard1": H.two_kinds_hard,
    "lin1.count_solutions_hard1": H.count_hard,
    "lin1.identity_constant_hard1": H.identity_two_constants,
    # m2 review: decimals alone do not make 3.14's steps hard, so medium
    "lin1.distribute_decimal": H.distribute_decimal,
    # meeting 2026-12-07 task 5: corrected siblings, served in place of their parents
    "lin1.chunk_alt1": T.chunk_alt,
    "lin1.reciprocal_alt1": T.reciprocal_alt,
    "lin1.identity_constant_alt1": T.identity_constant_alt,
    "lin1.then_value_easy1_alt1": T.then_value_easy_alt,
    "lin1.context_two_items_alt1": T.context_two_items_alt,
    "lin1.combined_total_alt1": T.combined_total_alt,
    "lin1.times_more_alt1": T.times_more_alt,
    "lin1.context_solve_easy2_alt1": T.context_rate_alt,
    "lin1.identity_constant_easy1_alt1": T.identity_constant_easy_alt,
    "lin1.no_solution_constant_alt1": T.no_solution_constant_alt,
    "lin1.percent_original_alt1": T.percent_original_alt,
    "lin1.context_solve_alt1": T.context_solve_alt,
    "lin1.count_solutions_alt1": T.count_solutions_alt,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "lin1.distribute_alt1": FL.distribute_alt1,
    "lin1.then_value_alt1": FL.then_value_alt1,
    # meeting 2026-12-07 task 3: scenario siblings, served as VARIANTS of their parents
    "lin1.context_solve_alt2": SC.context_solve_alt2,
    "lin1.model_context_alt1": SC.model_context_alt1,
    "lin1.interpret_coefficient_alt3": SC.interpret_coefficient_alt3,
    "lin1.model_fixed_rate_alt1": SC.model_fixed_rate_alt1,
    "lin1.context_decrease_alt1": SC.context_decrease_alt1,
    # task 3 wave 2: scenario sibling (families/scenario_w2.py)
    "lin1.expression_in_terms_alt1": SW2.expression_in_terms_alt1,
    # task 3 wave 3: scenario siblings (families/scenario_w3.py)
    "lin1.context_two_items_alt2": SW3.context_two_items_alt2,
    "lin1.percent_original_alt2": SW3.percent_original_alt2,
}

TOPIC = Topic(
    slug="linear_equations_in_one_variable",
    name="Linear Equations in One Variable",
    domain="Algebra",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
