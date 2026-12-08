"""Advanced Math -> Nonlinear Functions.

A hundred and ten official items, the largest topic in the set, collapsed to
thirty-five templates in seven families. Three axes run through all of it: the
*surface* the rule is written on (vertex form, factored form, a table, a drawn
curve, an exponent with a period folded into it), what is asked for (a value,
an intercept, a model, a sentence, an equivalent form), and -- the axis that
matters most here -- whether the question is about the mathematics or about
the writing, because "which of the following is equivalent" items have three
equivalent options and only one that *displays* the thing the stem names.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import evaluate as E
from .families import exp_forms as X
from .families import exponential as P
from .families import graphs as G
from .families import intercepts as I
from .families import interpret as N
from .families import polynomial as Y
from .families import quadratic as Q
from .families import word as W
from .families import m1_alts as M1A
from .families import m1_easy as M1E
from .families import bb_easy as BBE
from .families import bb_more as BBM
from .families import m2_alts as M2A
from .families import m2_med as M2M
from .families import t5_alts as T5
from .families import fixes_t5 as T5B
from .families import scenario as SC
from .families import scenario2 as SC2
from .families import scenario2_exp as SC2X
from .families import scenario2_motion as SC2M
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "nlfunc.evaluate": E.evaluate,
    "nlfunc.exp_evaluate": E.exp_evaluate,
    "nlfunc.solve_value": E.solve_value,
    "nlfunc.param_value": E.param_value,
    "nlfunc.abs_value": E.abs_value,
    "nlfunc.y_intercept": I.y_intercept,
    "nlfunc.x_intercept": I.x_intercept,
    "nlfunc.graph_intercept": G.graph_intercept,
    "nlfunc.graph_context": G.graph_context,
    "nlfunc.graph_zeros": G.graph_zeros,
    "nlfunc.graph_equation": G.graph_equation,
    "nlfunc.exp_model": P.exp_model,
    "nlfunc.exp_period": P.exp_period,
    "nlfunc.exp_from_table": P.exp_from_table,
    "nlfunc.exp_offset": P.exp_offset,
    "nlfunc.exp_anchor": P.exp_anchor,
    "nlfunc.exp_reach": P.exp_reach,
    "nlfunc.exp_rate": X.exp_rate,
    "nlfunc.exp_two_points": X.exp_two_points,
    "nlfunc.exp_display": X.exp_display,
    "nlfunc.exp_rewrite": X.exp_rewrite,
    "nlfunc.exp_steps": X.exp_steps,
    "nlfunc.exp_power_table": X.exp_power_table,
    "nlfunc.vertex_value": Q.vertex_value,
    "nlfunc.vertex_symmetry": Q.vertex_symmetry,
    "nlfunc.shift_max": Q.shift_max,
    "nlfunc.quad_must_be_true": Q.quad_must_be_true,
    "nlfunc.quad_fit": Q.quad_fit,
    "nlfunc.interpret_value": N.interpret_value,
    "nlfunc.interpret_initial": N.interpret_initial,
    "nlfunc.interpret_rate": N.interpret_rate,
    "nlfunc.quad_feature": N.quad_feature,
    "nlfunc.quad_word": W.quad_word,
    "nlfunc.build_expression": W.build_expression,
    "nlfunc.factor_from_table": Y.factor_from_table,
    "nlfunc.zeros_constant": Y.zeros_constant,
    # wave m1: new situations for single-frame originals, and the easy tier
    "nlfunc.exp_anchor_alt1": M1A.exp_anchor_alt1,
    "nlfunc.exp_reach_alt1": M1A.exp_reach_alt1,
    "nlfunc.interpret_rate_alt1": M1A.interpret_rate_alt1,
    "nlfunc.graph_context_alt1": M1A.graph_context_alt1,
    "nlfunc.graph_context_alt2": M1A.graph_context_alt2,
    "nlfunc.interpret_value_alt1": M1A.interpret_value_alt1,
    "nlfunc.exp_model_easy1": M1E.exp_model_easy1,
    "nlfunc.exp_evaluate_easy1": M1E.exp_evaluate_easy1,
    "nlfunc.evaluate_easy1": M1E.evaluate_easy1,
    "nlfunc.evaluate_easy2": M1E.evaluate_easy2,
    "nlfunc.quad_feature_easy1": M1E.quad_feature_easy1,
    "nlfunc.quad_feature_easy2": M1E.quad_feature_easy2,
    "nlfunc.y_intercept_easy1": M1E.y_intercept_easy1,
    "nlfunc.exp_steps_easy1": M1E.exp_steps_easy1,
    # wave m1: new kinds for the Bluebook practice tests
    "nlfunc.interpret_statement": BBE.interpret_statement,
    "nlfunc.graph_meaning": BBE.graph_meaning,
    "nlfunc.graph_read": BBE.graph_read,
    "nlfunc.graph_values": BBE.graph_values,
    "nlfunc.evaluate_easy3": BBE.evaluate_easy3,
    "nlfunc.x_intercept_easy1": BBE.x_intercept_easy1,
    "nlfunc.shift_graph": BBE.shift_graph,
    "nlfunc.y_intercept_easy2": BBE.y_intercept_easy2,
    "nlfunc.factor_from_zeros": BBE.factor_from_zeros,
    "nlfunc.solve_quadratic": BBE.solve_quadratic,
    "nlfunc.build_square": BBM.build_square,
    "nlfunc.abs_solve": BBM.abs_solve,
    "nlfunc.form_shows": BBM.form_shows,
    "nlfunc.exp_doubling": BBM.exp_doubling,
    "nlfunc.exp_fit": BBM.exp_fit,
    "nlfunc.exp_model_alt1": BBM.exp_model_alt1,
    "nlfunc.factored_param": BBM.factored_param,
    "nlfunc.quad_constants": BBM.quad_constants,
    "nlfunc.exp_constants": BBM.exp_constants,
    "nlfunc.exp_roman": BBM.exp_roman,
    "nlfunc.radical_must": BBM.radical_must,
    "nlfunc.shift_rule": BBM.shift_rule,
    # wave m2: new situations for single-frame templates, and the medium tier
    "nlfunc.build_square_alt1": M2A.build_square_alt1,
    "nlfunc.exp_model_alt1_alt1": M2A.exp_model_alt1_alt1,
    "nlfunc.graph_read_alt1": M2A.graph_read_alt1,
    "nlfunc.graph_values_alt1": M2A.graph_values_alt1,
    "nlfunc.y_intercept_easy2_alt1": M2A.y_intercept_easy2_alt1,
    "nlfunc.exp_constants_alt1": M2A.exp_constants_alt1,
    "nlfunc.interpret_initial_alt1": M2A.interpret_initial_alt1,
    "nlfunc.solve_value_alt1": M2A.solve_value_alt1,
    "nlfunc.evaluate_med1": M2M.evaluate_med1,
    "nlfunc.interpret_value_med1": M2M.interpret_value_med1,
    "nlfunc.quad_feature_med1": M2M.quad_feature_med1,
    "nlfunc.exp_rate_med1": M2M.exp_rate_med1,
    # meeting 2026-12-07 task 5: corrected siblings, served in place of their parents
    # (satbank.serving.REPLACED)
    "nlfunc.abs_solve_alt1": T5.abs_solve_alt1,
    "nlfunc.exp_evaluate_alt1": T5.exp_evaluate_alt1,
    "nlfunc.exp_steps_alt1": T5.exp_steps_alt1,
    "nlfunc.graph_context_alt3": T5.graph_context_alt3,
    "nlfunc.graph_context_alt4": T5.graph_context_alt4,
    "nlfunc.graph_context_alt5": T5.graph_context_alt5,
    "nlfunc.solve_value_alt2": T5.solve_value_alt2,
    "nlfunc.exp_constants_alt2": T5.exp_constants_alt2,
    "nlfunc.x_intercept_easy1_alt1": T5.x_intercept_easy1_alt1,
    "nlfunc.interpret_initial_alt2": T5.interpret_initial_alt2,
    # second batch (families/fixes_t5.py)
    "nlfunc.y_intercept_easy2_alt3": T5B.y_intercept_easy2_alt3,
    # meeting 2026-12-07 task 3: scenario siblings, situations from satbank/scenarios, served
    # in a share of their parents' draws (satbank.serving.VARIANTS)
    "nlfunc.exp_rate_alt1": SC.exp_rate_alt1,
    "nlfunc.exp_model_alt2": SC.exp_model_alt2,
    "nlfunc.exp_reach_alt2": SC.exp_reach_alt2,
    "nlfunc.exp_period_alt1": SC.exp_period_alt1,
    "nlfunc.interpret_value_alt2": SC.interpret_value_alt2,
    "nlfunc.quad_feature_alt1": SC.quad_feature_alt1,
    "nlfunc.graph_context_alt6": SC.graph_context_alt6,
}
# task 3 wave 2 scenario siblings: each module keeps its own TEMPLATES dict
TEMPLATES.update(SC2.TEMPLATES)
TEMPLATES.update(SC2X.TEMPLATES)
TEMPLATES.update(SC2M.TEMPLATES)
# task 3 wave 3 scenario siblings (row W3b): families/scenario_w3.py
from .families import scenario_w3 as SC3B  # noqa: E402
TEMPLATES.update(SC3B.TEMPLATES)

TOPIC = Topic(
    slug="nonlinear_functions",
    name="Nonlinear Functions",
    domain="Advanced Math",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
