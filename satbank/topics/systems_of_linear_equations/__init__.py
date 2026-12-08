"""Algebra -> Systems of Linear Equations in Two Variables.

Sixty-two official items across three tiers, and twenty templates in four
families. The axes the source varies are the surface the two equations are
written on (both in standard form, one already solved for a variable, a bracket
that is itself a total, two drawn lines, or a story), what is asked for (x, y,
the pair, an expression in both, a constant that changes the solution set, or
the system itself), and -- the one that carries the hard tier -- whether the
question is about the point the lines share or about whether they share one at
all.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import context as C
from .families import graph as G
from .families import model as M
from .families import solve as S
from .families import structure as T
from .families import arranged as A
from .families import drawn as D
from .families import partner as R
from .families import variety as V
from .families import depth as W
from .families import corrected as K
from .families import scenario_t8 as SC8
from .families import scenario_w3 as SW3
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "sys.solve_standard": S.solve_standard,
    "sys.solve_substitution": S.solve_substitution,
    "sys.solve_pair": S.solve_pair,
    "sys.chunk": S.chunk,
    "sys.graph_solution": G.graph_solution,
    "sys.model_purchase": M.model_purchase,
    "sys.model_total_value": M.model_total_value,
    "sys.model_relation": M.model_relation,
    "sys.infinite_constant": T.infinite_constant,
    "sys.infinite_normalized": T.infinite_normalized,
    "sys.no_solution_slope": T.no_solution_slope,
    "sys.no_solution_gathered": T.no_solution_gathered,
    "sys.pick_no_solution": T.pick_no_solution,
    "sys.other_equation": T.other_equation,
    "sys.count_intersections": T.count_intersections,
    "sys.unknown_coefficient": T.unknown_coefficient,
    "sys.all_solutions": T.all_solutions,
    "sys.purchase_solve": C.purchase_solve,
    "sys.relation_pair": C.relation_pair,
    "sys.two_rates": C.two_rates,
    "sys.two_rates_alt1": V.two_rates_alt1,
    "sys.two_rates_alt2": V.two_rates_alt2,
    "sys.purchase_solve_easy1": V.purchase_solve_easy1,
    # wave m1 C2: kinds the Bluebook practice tests print that nothing above makes
    "sys.solve_arranged": A.solve_arranged,
    "sys.solve_eliminate": A.solve_eliminate,
    "sys.bracket_pair": A.bracket_pair,
    "sys.graph_value": D.graph_value,
    "sys.graph_third_line": D.graph_third_line,
    "sys.partner_equation": R.partner_equation,
    "sys.all_solutions_y": R.all_solutions_y,
    "sys.no_solution_scattered": R.no_solution_scattered,
    "sys.split_total": V.split_total,
    # wave m2 D: medium and easy kinds the official items show at that tier
    "sys.graph_solution_med1": W.graph_solution_med1,
    "sys.model_relation_med1": W.model_relation_med1,
    "sys.model_total_value_med1": W.model_total_value_med1,
    "sys.relation_pair_easy1": W.relation_pair_easy1,
    "sys.relation_pair_easy1_alt1": W.relation_pair_easy1_alt1,
    # meeting 2026-12-07 task 5: corrected siblings, served in place of their parents
    # (satbank/serving.py REPLACED); the parents still regenerate saved questions
    "sys.solve_standard_alt1": K.solve_standard_alt1,
    "sys.solve_substitution_alt1": K.solve_substitution_alt1,
    "sys.solve_pair_alt1": K.solve_pair_alt1,
    "sys.all_solutions_alt1": K.all_solutions_alt1,
    "sys.count_intersections_alt1": K.count_intersections_alt1,
    "sys.graph_value_alt1": K.graph_value_alt1,
    "sys.purchase_solve_easy1_alt1": K.purchase_solve_easy1_alt1,
    "sys.relation_pair_alt1": K.relation_pair_alt1,
    # meeting 2026-12-07, task 3 group T8: scenario siblings that serve in a share
    # of the parent's draws (satbank/serving.py VARIANTS; families/scenario_t8.py)
    "sys.relation_pair_alt2": SC8.relation_pair_alt2,
    "sys.model_total_value_alt1": SC8.model_total_value_alt1,
    "sys.relation_pair_easy1_alt2": SC8.relation_pair_easy1_alt2,
    "sys.model_relation_alt1": SC8.model_relation_alt1,
    # meeting 2026-12-07, task 3 wave 3 group W3g: scenario siblings (families/scenario_w3.py)
    "sys.purchase_solve_alt1": SW3.purchase_solve_alt1,
    "sys.model_purchase_alt1": SW3.model_purchase_alt1,
}

TOPIC = Topic(
    slug="systems_of_linear_equations",
    name="Systems of Linear Equations",
    domain="Algebra",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
