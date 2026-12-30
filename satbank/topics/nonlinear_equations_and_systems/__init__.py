"""Advanced Math -> Nonlinear Equations in One Variable and Systems of Equations
in Two Variables.

Eighty-five official items across three tiers, and thirty-two templates in five
families. The axes the source varies are the surface the nonlinearity is written
on -- a square, an absolute value, a radical, a denominator, a product already
factored -- what is asked for (one solution, the positive one, their sum, the
set, a pair, a constant) and, for the hard tier, whether the question is about a
root at all or about a condition: how many solutions there are, and which value
of a constant leaves exactly one.

Two things run through the whole topic and are the reason it is built the way it
is. Squaring a radical and clearing a denominator both invent roots the printed
equation does not have, so every template that does either tests its candidates
against the printed equation rather than against the equation squaring produced.
And nearly a third of the items are grid-ins, several of which admit more than
one answer -- the key file carries all of them and the engine only has to land on
one.
"""

from __future__ import annotations

from ...multikey import keyed_all
from ...topic import Topic
from .audit import AUDITS
from .families import bluebook_kinds as BK
from .families import condition as C
from .families import easy as EZ
from .families import graph as G
from .families import literal as L
from .families import solve as S
from .families import system as Y
from .families import traps_alt as TA
from .families import fillers as FL
from .families import scenario_w3 as SW3
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "nleq.isolate_sum": L.isolate_sum,
    "nleq.isolate_bracket": L.isolate_bracket,
    "nleq.isolate_factor": L.isolate_factor,
    "nleq.isolate_denominator": L.isolate_denominator,
    "nleq.scale_relation": L.scale_relation,
    "nleq.square_equation": S.square_equation,
    "nleq.absolute_equation": S.absolute_equation,
    "nleq.quadratic_solve": S.quadratic_solve,
    "nleq.quadratic_formula": S.quadratic_formula,
    "nleq.factored_equation": S.factored_equation,
    "nleq.shared_factor": S.shared_factor,
    "nleq.cancel_squares": S.cancel_squares,
    "nleq.scaled_quadratic": S.scaled_quadratic,
    "nleq.radical_equation": S.radical_equation,
    "nleq.rational_linear": S.rational_linear,
    "nleq.rational_quadratic": S.rational_quadratic,
    "nleq.rational_combine": S.rational_combine,
    "nleq.product_roots_constant": S.product_roots_constant,
    "nleq.paired_quadratics": S.paired_quadratics,
    "nleq.curve_line_system": Y.curve_line_system,
    "nleq.sum_product": Y.sum_product,
    "nleq.secant_slope": Y.secant_slope,
    "nleq.count_real_solutions": C.count_real_solutions,
    "nleq.count_system_solutions": C.count_system_solutions,
    "nleq.symbolic_intersections": C.symbolic_intersections,
    "nleq.discriminant_constant": C.discriminant_constant,
    "nleq.tangent_constant": C.tangent_constant,
    "nleq.tangent_point": C.tangent_point,
    "nleq.integer_roots_constant": C.integer_roots_constant,
    "nleq.graph_solution": G.graph_solution,
    "nleq.graph_count": G.graph_count,
    "nleq.function_meets": G.function_meets,
    # m1 easy tier: one-step versions of the official easy shapes
    "nleq.radical_equation_easy1": EZ.radical_equation_easy1,
    "nleq.curve_line_system_easy1": EZ.curve_line_system_easy1,
    "nleq.isolate_factor_easy1": EZ.isolate_factor_easy1,
    "nleq.factored_equation_easy1": EZ.factored_equation_easy1,
    "nleq.square_equation_easy1": EZ.square_equation_easy1,
    "nleq.absolute_equation_easy1": EZ.absolute_equation_easy1,
    # m1 Bluebook new kinds (bluebook.py encodes the practice-test items)
    "nleq.square_fraction": BK.square_fraction,
    "nleq.absolute_offset": BK.absolute_offset,
    "nleq.line_x_system": BK.line_x_system,
    "nleq.which_count_vertex": BK.which_count_vertex,
    "nleq.which_count_standard": BK.which_count_standard,
    "nleq.difference_product": BK.difference_product,
    "nleq.radical_value": BK.radical_value,
    "nleq.formula_constant": BK.formula_constant,
    "nleq.rectangle_quadratic": BK.rectangle_quadratic,
    "nleq.absolute_inside": BK.absolute_inside,
    "nleq.count_product_roots": BK.count_product_roots,
    "nleq.isolate_radical": BK.isolate_radical,
    "nleq.isolate_group": BK.isolate_group,
    "nleq.isolate_letter_bracket": BK.isolate_letter_bracket,
    "nleq.isolate_reciprocals": BK.isolate_reciprocals,
    "nleq.isolate_offset": BK.isolate_offset,
    "nleq.extreme_integer_constant": BK.extreme_integer_constant,
    "nleq.horizontal_tangent": BK.horizontal_tangent,
    "nleq.abs_radical": BK.abs_radical,
    "nleq.solutions_roman": BK.solutions_roman,
    "nleq.radical_symbolic": BK.radical_symbolic,
    "nleq.graph_off_grid": BK.graph_off_grid,
    "nleq.factored_three": BK.factored_three,
    "nleq.ratio_substitution": BK.ratio_substitution,
    # task 5 (meeting 2026-12-07): corrected siblings, each serving in place of
    # its parent (satbank.serving.REPLACED)
    "nleq.cancel_squares_alt1": TA.cancel_squares_alt1,
    "nleq.rational_combine_alt1": TA.rational_combine_alt1,
    "nleq.radical_equation_easy1_alt1": TA.radical_equation_easy1_alt1,
    "nleq.square_equation_easy1_alt1": TA.square_equation_easy1_alt1,
    "nleq.absolute_offset_alt1": TA.absolute_offset_alt1,
    "nleq.square_fraction_alt1": TA.square_fraction_alt1,
    "nleq.radical_value_alt1": TA.radical_value_alt1,
    "nleq.ratio_substitution_alt1": TA.ratio_substitution_alt1,
    "nleq.isolate_factor_alt1": TA.isolate_factor_alt1,
    "nleq.solutions_roman_alt1": TA.solutions_roman_alt1,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "nleq.factored_equation_alt1": FL.factored_equation_alt1,
    "nleq.tangent_point_alt1": FL.tangent_point_alt1,
    # task 3 wave 3 (meeting 2026-12-07): scenario-driven siblings, served through
    # satbank/serving.py VARIANTS (families/scenario_w3.py)
    "nleq.absolute_equation_easy1_alt1": SW3.absolute_equation_easy1_alt1,
    "nleq.isolate_factor_easy1_alt1": SW3.isolate_factor_easy1_alt1,
    "nleq.square_equation_easy1_alt2": SW3.square_equation_easy1_alt2,
}

# Grid-ins asking for one of several solutions key every one, as College Board's keys do
# ("15, -5"): satbank.multikey, meeting 2026-12-10 task 2. Other asks and every
# multiple-choice draw are unchanged.
for _name, _asks in {
    "nleq.absolute_equation": {"one_possible"},
    "nleq.absolute_offset": {"one_possible"},
    "nleq.absolute_offset_alt1": {"one_possible"},
    "nleq.curve_line_system_easy1": {"one_possible_x"},
    "nleq.difference_product": {"a_solution"},
    "nleq.square_equation": {"one_possible"},
    "nleq.square_fraction": {"a_solution"},
    "nleq.square_fraction_alt1": {"a_solution"},
    "nleq.sum_product": {"one_solution_x"},
}.items():
    TEMPLATES[_name] = keyed_all(TEMPLATES[_name], _asks)

TOPIC = Topic(
    slug="nonlinear_equations_and_systems",
    name="Nonlinear Equations and Systems",
    domain="Advanced Math",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
