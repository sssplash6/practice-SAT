"""Which template serves in place of another: data only, read by server/practice.py (Builder.draw).

Two maps. In both, the SIBLING is left out of the practice and module pools, the PARENT stays in them, and
whenever any path draws the parent through `practice.Builder.draw` (modules, papers, twins, custom tests, practice,
repairs, review slots) the sibling is drawn in its place:

  VARIANTS  (task 3, scenario siblings): {parent: [(variant, p), ...]}. Each variant is drawn with probability p
            (the p's of one parent add up to at most 1); otherwise the parent itself. The choice is deterministic per
            learner and per draw. If the variant has nothing left for the learner, the parent is drawn.
  REPLACED  (task 5, corrected siblings): {parent: sibling}. Always the sibling, never the parent; if the sibling
            has nothing left, nothing is drawn (the parent's fault is never served again).

The parent template itself is untouched and still generates by (template, seed), so saved questions, notes,
reviews, mistakes, exact replays and Explain regenerate exactly as before. A served card carries the sibling's
name, so attempts and mistakes name the template that really made the item.

A sibling must make every (difficulty, format) its parent makes, or slots that ask for the parent's shape would
come back empty: `python -m satbank.serving check` verifies it, and that every name exists.

Format, one entry per line, so parallel writers never edit the same line:
  * task-3 template writers append VARIANTS lines only:   "parent": [("variant", 0.6)],
  * task-5 topic writers append REPLACED lines only:      "parent": "sibling",
Append with the helper (it takes a file lock, so two agents cannot clash), not by hand:
  python -m satbank.serving add-variant <parent> <variant> <p>
  python -m satbank.serving add-replaced <parent> <sibling>
Change a variant's share (task 3 tuning) with the helper too, never by hand:
  python -m satbank.serving set-share <parent> <variant> <p>
  python -m satbank.serving set-share --all <p>     (every parent: its variants share p, the parent keeps 1 - p)
"""

from __future__ import annotations

import sys

__all__ = ["VARIANTS", "REPLACED", "siblings", "sibling_of"]

VARIANTS: dict[str, list[tuple[str, float]]] = {
    "le2.coefficient_gridin": [("le2.coefficient_gridin_alt2", 0.6)],
    "nlfunc.exp_rate": [("nlfunc.exp_rate_alt1", 0.6)],
    "nlfunc.exp_model": [("nlfunc.exp_model_alt2", 0.6)],
    "nlfunc.exp_reach": [("nlfunc.exp_reach_alt2", 0.6)],
    "nlfunc.exp_period": [("nlfunc.exp_period_alt1", 0.6)],
    "nlfunc.interpret_value": [("nlfunc.interpret_value_alt2", 0.6)],
    "nlfunc.quad_feature": [("nlfunc.quad_feature_alt1", 0.6)],
    "nlfunc.graph_context": [("nlfunc.graph_context_alt6", 0.6)],
    "tvdata.interpret_slope": [("tvdata.interpret_slope_alt2", 0.6)],
    "tvdata.fit_slope": [("tvdata.fit_slope_alt2", 0.6)],
    "tvdata.best_model": [("tvdata.best_model_alt2", 0.6)],
    "rr.rate_expression": [("rr.rate_expression_alt2", 0.6)],
    "rr.coverage_equation": [("rr.coverage_equation_alt2", 0.6)],
    "ineq.whole_number_bound": [("ineq.whole_number_bound_alt2", 0.6)],
    "ineq.budget_max_grid": [("ineq.budget_max_grid_alt2", 0.6)],
    "ineq.model_one_var_easy2": [("ineq.model_one_var_easy2_alt1", 0.6)],
    "ineq.model_two_var": [("ineq.model_two_var_alt2", 0.6)],
    "ineq.band_scale": [("ineq.band_scale_alt4", 0.6)],
    "esc.inference": [("esc.inference_alt1", 0.6)],
    "esc.sample_quality": [("esc.sample_quality_alt1", 0.6)],
    "esc.sampling_method_supply": [("esc.sampling_method_supply_alt3", 0.6)],
    "sstat.sample_percent_grid": [("sstat.sample_percent_grid_alt2", 0.6)],
    "sstat.population_estimate_grid": [("sstat.population_estimate_grid_alt2", 0.6)],
    "pct.growth_factor": [("pct.growth_factor_alt1", 0.6)],
    "esc.generalize": [("esc.generalize_alt1", 0.6)],
    "sstat.scale_count": [("sstat.scale_count_alt4", 0.6)],
    "le2.graph_combinations": [("le2.graph_combinations_alt1", 0.6)],
    "le2.graph_budget_equation": [("le2.graph_budget_equation_alt2", 0.6)],
    "le2.mixture_solve": [("le2.mixture_solve_alt2", 0.6)],
    "le2.model_percent": [("le2.model_percent_alt2", 0.6)],
    "le2.model_rates": [("le2.model_rates_alt2", 0.6)],
    "le2.graph_unit_mass": [("le2.graph_unit_mass_alt2", 0.6)],
    "le2.interpret_coefficient": [("le2.interpret_coefficient_alt1", 0.6)],
    "le2.rate_plus_fixed": [("le2.rate_plus_fixed_alt2", 0.6)],
    "esc.inference_med1": [("esc.inference_med1_alt1", 0.6)],
    "esc.must_be_true": [("esc.must_be_true_alt1", 0.6)],
    "esc.sample_quality_easy1": [("esc.sample_quality_easy1_alt2", 0.6)],
    "sys.relation_pair": [("sys.relation_pair_alt2", 0.6)],
    "sys.model_total_value": [("sys.model_total_value_alt1", 0.6)],
    "lin.model_value": [("lin.model_value_alt1", 0.6)],
    "lin.graph_read": [("lin.graph_read_alt2", 0.6)],
    "lin.interpret_slope": [("lin.interpret_slope_alt1", 0.6)],
    "lin1.model_context": [("lin1.model_context_alt1", 0.6)],
    "lin1.context_solve": [("lin1.context_solve_alt2", 0.6)],
    "tvdata.fit_equation_alt1_alt1": [("tvdata.fit_equation_alt1_alt2", 0.6)],
    "tvdata.association": [("tvdata.association_alt2", 0.6)],
    "context.container_percent": [("context.container_percent_alt2", 0.6)],
    "ineq.model_system": [("ineq.model_system_alt1", 0.6)],
    "ineq.pair_max": [("ineq.pair_max_alt4", 0.6)],
    "ineq.interpret": [("ineq.interpret_alt1", 0.6)],
    "nlfunc.interpret_rate": [("nlfunc.interpret_rate_alt2", 0.6)],
    "nlfunc.graph_meaning": [("nlfunc.graph_meaning_alt1", 0.6)],
    "tvdata.predict_from_line": [("tvdata.predict_from_line_alt3", 0.6)],
    "lin.interpret_constant": [("lin.interpret_constant_alt1", 0.6)],
    "lin.interpret_x_intercept": [("lin.interpret_x_intercept_alt2", 0.6)],
    "lin.fee_and_rate": [("lin.fee_and_rate_alt2", 0.6)],
    "lin.context_two_points": [("lin.context_two_points_alt1", 0.6)],
    "sys.relation_pair_easy1": [("sys.relation_pair_easy1_alt2", 0.6)],
    "le2.interpret_excess": [("le2.interpret_excess_alt3", 0.6)],
    "le2.interpret_constant_alt1": [("le2.interpret_constant_alt1_alt2", 0.6)],
    "le2.substitute": [("le2.substitute_alt2", 0.6)],
    "le2.interpret_point": [("le2.interpret_point_alt2", 0.6)],
    "le2.coef_gap_mcq": [("le2.coef_gap_mcq_alt4", 0.6)],
    "sys.model_relation": [("sys.model_relation_alt1", 0.6)],
    "ovd.hist_mean_gap": [("ovd.hist_mean_gap_alt3", 0.6)],
    "ovd.new_data_set": [("ovd.new_data_set_alt2", 0.6)],
    "prob.freq_grouped": [("prob.freq_grouped_alt5", 0.6)],
    "prob.two_way.joint": [("prob.two_way.joint_alt2", 0.6)],
    "prob.two_way.conditional": [("prob.two_way.conditional_alt2", 0.6)],
    "lin.model_equation": [("lin.model_equation_alt1", 0.6)],
    "nlfunc.vertex_value": [("nlfunc.vertex_value_alt1", 0.6)],
    "nlfunc.quad_fit": [("nlfunc.quad_fit_alt1", 0.6)],
    "rr.rate_convert": [("rr.rate_convert_alt1", 0.6)],
    "expression.symbolic_volume": [("expression.symbolic_volume_alt2", 0.6)],
    "prob.two_way.marginal": [("prob.two_way.marginal_alt3", 0.6)],
    "prob.symbolic": [("prob.symbolic_alt1", 0.6)],
    "prob.rate_share": [("prob.rate_share_alt1", 0.6)],
    "ovd.dot_pair": [("ovd.dot_pair_alt1", 0.6)],
    "circles.radius_from_circumference": [("circles.radius_from_circumference_alt3", 0.6)],
    "prob.two_way.cell_from_total": [("prob.two_way.cell_from_total_alt2", 0.6)],
    "measure.forward": [("measure.forward_alt1", 0.6)],
    "nlfunc.exp_fit": [("nlfunc.exp_fit_alt1", 0.6)],
    "nlfunc.interpret_initial": [("nlfunc.interpret_initial_alt3", 0.6)],
    "nlfunc.exp_steps": [("nlfunc.exp_steps_alt2", 0.6)],
    "prob.count_from_prob": [("prob.count_from_prob_alt1", 0.6)],
    "ovd.freq_stat": [("ovd.freq_stat_alt2", 0.6)],
    "lin1.expression_in_terms": [("lin1.expression_in_terms_alt1", 0.6)],
    "lin1.interpret_coefficient": [("lin1.interpret_coefficient_alt3", 0.6)],
    "lin1.model_fixed_rate": [("lin1.model_fixed_rate_alt1", 0.6)],
    "lin1.context_decrease": [("lin1.context_decrease_alt1", 0.6)],
    "ovd.line_read": [("ovd.line_read_alt4", 0.6)],
    "prob.two_way.grouped": [("prob.two_way.grouped_alt1", 0.6)],
    "ovd.box_compare": [("ovd.box_compare_alt1", 0.6)],
    # "rr.rate_product": [("rr.rate_product_alt2", 0.6)],  # lead 2026-12-07: dropped; its long_run frame is medium work in a hard slot
    "ovd.box_read": [("ovd.box_read_alt2", 0.6)],
    "tvdata.residual": [("tvdata.residual_alt2", 0.6)],
    "tvdata.above_line": [("tvdata.above_line_alt1", 0.6)],
    "tvdata.fit_equation": [("tvdata.fit_equation_alt2", 0.6)],
    "sstat.count_interval": [("sstat.count_interval_alt1", 0.6)],
    "sstat.count_claim": [("sstat.count_claim_alt2", 0.6)],
    "sstat.scale_two_way": [("sstat.scale_two_way_alt2", 0.6)],
    "ineq.band_from_extremes": [("ineq.band_from_extremes_alt2", 0.6)],
    "ineq.band_formula": [("ineq.band_formula_alt2", 0.6)],
    "ineq.value_in_range": [("ineq.value_in_range_alt2", 0.6)],
    "sys.purchase_solve": [("sys.purchase_solve_alt1", 0.6)],
    "sys.model_purchase": [("sys.model_purchase_alt1", 0.6)],
    "nlfunc.exp_evaluate_easy1": [("nlfunc.exp_evaluate_easy1_alt1", 0.6)],
    "nlfunc.exp_anchor": [("nlfunc.exp_anchor_alt2", 0.6)],
    "nlfunc.y_intercept_easy2": [("nlfunc.y_intercept_easy2_alt2", 0.6)],
    "nlfunc.build_expression": [("nlfunc.build_expression_alt1", 0.6)],
    "circle.equal_area_square": [("circle.equal_area_square_alt2", 0.6)],
    "pct.reverse": [("pct.reverse_alt2", 0.6)],
    "pct.conclusion": [("pct.conclusion_alt3", 0.6)],
    "rr.convert": [("rr.convert_alt2", 0.6)],
    "rr.pop_density": [("rr.pop_density_alt1", 0.6)],
    "le2.table_context_standard": [("le2.table_context_standard_alt2", 0.6)],
    "le2.context_substitute": [("le2.context_substitute_alt2", 0.6)],
    "le2.model_standard": [("le2.model_standard_alt1", 0.6)],
    # "prob.two_way.nearest_row": [("prob.two_way.nearest_row_alt3", 0.6)],  # lead 2026-12-07: dropped; asking which survey round is nearest a share has no purpose in the situation
    "tvdata.scaled_fit": [("tvdata.scaled_fit_alt1", 0.6)],
    "tvdata.graph_statement": [("tvdata.graph_statement_alt2", 0.6)],
    "nleq.absolute_equation_easy1": [("nleq.absolute_equation_easy1_alt1", 0.6)],
    "nleq.isolate_factor_easy1": [("nleq.isolate_factor_easy1_alt1", 0.6)],
    "ovd.sd_compare": [("ovd.sd_compare_alt4", 0.6)],
    "ovd.table_stat": [("ovd.table_stat_alt2", 0.6)],
    "ovd.freq_choose": [("ovd.freq_choose_alt2", 0.6)],
    "ovd.reason_center": [("ovd.reason_center_alt1", 0.6)],
    "ovd.mean_totals": [("ovd.mean_totals_alt2", 0.6)],
    "ovd.grouped_median": [("ovd.grouped_median_alt1", 0.6)],
    "nleq.square_equation_easy1": [("nleq.square_equation_easy1_alt2", 0.6)],
    "lin.tiered_from_total": [("lin.tiered_from_total_alt2", 0.6)],
    "lin.shift_constant": [("lin.shift_constant_alt2", 0.6)],
    "lin.from_table_med1": [("lin.from_table_med1_alt1", 0.6)],
    "lin1.context_two_items": [("lin1.context_two_items_alt2", 0.6)],
    "lin1.percent_original": [("lin1.percent_original_alt2", 0.6)],
    # VARIANTS END (task 3 appends above this line)
}

REPLACED: dict[str, str] = {
    "circles.arc_fraction": "circles.arc_fraction_alt1",
    "circles.arc_hard1": "circles.arc_hard1_alt1",
    "circles.diameter_endpoints": "circles.diameter_endpoints_alt1",
    "circles.diameters_arcs": "circles.diameters_arcs_alt1",
    "circles.radian_sum": "circles.radian_sum_alt1",
    "circles.right_chord": "circles.right_chord_alt1",
    "sstat.poll_margin": "sstat.poll_margin_alt1",
    "sstat.scale_group_alt1": "sstat.scale_group_alt2",
    "eqx.radical_form_easy1": "eqx.radical_form_easy1_alt1",
    "eqx.growth_root": "eqx.growth_root_alt1",
    "esc.generalize_table": "esc.generalize_table_alt2",
    "esc.generalize_table_alt1": "esc.generalize_table_alt3",
    "esc.sampling_method_supply_alt1": "esc.sampling_method_supply_alt2",
    "esc.sample_quality_easy1": "esc.sample_quality_easy1_alt1",
    "esc.sample_quality_easy2": "esc.sample_quality_easy2_alt1",
    "le2.intercepts": "le2.intercepts_alt1",
    "le2.line_from_graph": "le2.line_from_graph_alt1",
    "le2.interpret_excess_alt1": "le2.interpret_excess_alt2",
    "le2.coef_gap_mcq": "le2.coef_gap_mcq_alt2",
    "le2.coef_gap_mcq_alt1": "le2.coef_gap_mcq_alt3",
    "le2.context_substitute": "le2.context_substitute_alt1",
    "sstat.scale_group": "sstat.scale_group_alt2",
    "prob.subset": "prob.subset_alt1",
    "prob.data_set": "prob.data_set_alt1",
    "prob.freq_grouped": "prob.freq_grouped_alt3",
    "prob.freq_grouped_alt1": "prob.freq_grouped_alt4",
    "prob.freq_grouped_alt2": "prob.freq_grouped_alt4",
    "prob.two_way.cell_from_total": "prob.two_way.cell_from_total_alt1",
    "prob.two_way.joint": "prob.two_way.joint_alt1",
    "sys.solve_standard": "sys.solve_standard_alt1",
    "sys.solve_substitution": "sys.solve_substitution_alt1",
    "sys.all_solutions": "sys.all_solutions_alt1",
    "sys.count_intersections": "sys.count_intersections_alt1",
    "sys.graph_value": "sys.graph_value_alt1",
    "sys.purchase_solve_easy1": "sys.purchase_solve_easy1_alt1",
    "sys.relation_pair": "sys.relation_pair_alt1",
    "eqx.match_constant": "eqx.match_constant_alt1",
    "lat.similar_angle": "lat.similar_angle_alt1",
    "lat.similar_needed": "lat.similar_needed_alt1",
    "ovd.line_read": "ovd.line_read_alt3",
    "ovd.sd_compare": "ovd.sd_compare_alt2",
    "lat.three_lines_point": "lat.three_lines_point_alt1",
    "ovd.sd_compare_alt1": "ovd.sd_compare_alt3",
    "lat.angle_possible": "lat.angle_possible_alt1",
    "lat.isosceles_cross": "lat.isosceles_cross_alt1",
    "ovd.box_read": "ovd.box_read_alt1",
    "lat.shadow_alt1": "lat.shadow_alt3",
    "ovd.mean_totals": "ovd.mean_totals_alt1",
    "lat.shadow_alt2": "lat.shadow_alt4",
    "lat.transversal_algebra": "lat.transversal_algebra_alt1",
    "lin.affine_conversion": "lin.affine_conversion_alt2",
    "lin.combine": "lin.combine_alt1",
    "lin.inner_scale": "lin.inner_scale_alt1",
    "lin.x_intercept": "lin.x_intercept_alt1",
    "lin.model_value_easy1": "lin.model_value_easy1_alt1",
    "lin.model_value_easy2": "lin.model_value_easy2_alt1",
    "lin.slope_of_rule": "lin.slope_of_rule_alt1",
    "lin.graph_read": "lin.graph_read_alt1",
    "circles.sector": "circles.sector_alt2",
    "circles.sector_alt1": "circles.sector_alt3",
    "nlfunc.abs_solve": "nlfunc.abs_solve_alt1",
    "nlfunc.exp_evaluate": "nlfunc.exp_evaluate_alt1",
    "nlfunc.exp_steps": "nlfunc.exp_steps_alt1",
    "nlfunc.graph_context": "nlfunc.graph_context_alt3",
    "nlfunc.graph_context_alt2": "nlfunc.graph_context_alt4",
    "nlfunc.graph_context_alt1": "nlfunc.graph_context_alt5",
    "nlfunc.solve_value": "nlfunc.solve_value_alt2",
    "nlfunc.exp_constants": "nlfunc.exp_constants_alt2",
    "nlfunc.x_intercept_easy1": "nlfunc.x_intercept_easy1_alt1",
    "nlfunc.interpret_initial": "nlfunc.interpret_initial_alt2",
    "sys.solve_pair": "sys.solve_pair_alt1",
    "context.removed_area": "context.removed_area_alt1",
    "context.open_box": "context.open_box_alt2",
    "context.flux_squares": "context.flux_squares_alt2",
    "context.glued_prisms": "context.glued_prisms_alt2",
    "context.cube_minus_sphere": "context.cube_minus_sphere_alt1",
    "context.combined_area": "context.combined_area_alt2",
    "context.combined_area_alt1": "context.combined_area_alt3",
    "circle.convert": "circle.convert_alt2",
    "circle.equal_area_square": "circle.equal_area_square_alt1",
    "coord.leg_from_area": "coord.leg_from_area_alt1",
    "measure.forward_easy1": "measure.forward_easy1_alt1",
    "measure.inverse_easy1": "measure.inverse_easy1_alt1",
    "similar.linear": "similar.linear_alt1",
    "similar.area_alt1": "similar.area_alt2",
    "rtt.rectangle_diagonal": "rtt.rectangle_diagonal_alt3",
    "rtt.rectangle_diagonal_alt1": "rtt.rectangle_diagonal_alt3",
    "rtt.rectangle_diagonal_alt2": "rtt.rectangle_diagonal_alt3",
    "rtt.equilateral_logo": "rtt.equilateral_logo_alt3",
    "rtt.equilateral_logo_alt1": "rtt.equilateral_logo_alt3",
    "rtt.equilateral_logo_alt2": "rtt.equilateral_logo_alt3",
    "rtt.special_triangle": "rtt.special_triangle_alt1",
    "rtt.special_triangle_easy1": "rtt.special_triangle_easy1_alt1",
    "rtt.complement_value": "rtt.complement_value_alt1",
    "rtt.ratio_perimeter": "rtt.ratio_perimeter_alt1",
    "rtt.scaled_hypotenuse": "rtt.scaled_hypotenuse_alt1",
    "rtt.cofunction_angles": "rtt.cofunction_angles_alt1",
    "ineq.band_scale": "ineq.band_scale_alt2",
    "ineq.band_scale_alt1": "ineq.band_scale_alt3",
    "ineq.pair_max": "ineq.pair_max_alt2",
    "ineq.pair_max_alt1": "ineq.pair_max_alt3",
    "ineq.value_in_range": "ineq.value_in_range_alt1",
    "ineq.whole_number_bound": "ineq.whole_number_bound_alt1",
    "ineq.whole_number_bound_easy3": "ineq.whole_number_bound_easy3_alt1",
    "rr.exchange_fee": "rr.exchange_fee_alt1",
    "rr.rate_product": "rr.rate_product_alt1",
    "rr.cube_density": "rr.cube_density_alt2",
    "rr.cube_density_easy1": "rr.cube_density_easy1_alt1",
    "rr.area_convert": "rr.area_convert_alt1",
    "rr.part_rate": "rr.part_rate_alt1",
    "rr.chain_unknown": "rr.chain_unknown_alt1",
    "rr.repeated_factor": "rr.repeated_factor_alt1",
    "pct.find_percent": "pct.find_percent_alt1",
    "pct.find_percent_easy1": "pct.find_percent_easy1_alt1",
    "pct.of_easy1": "pct.of_easy1_alt1",
    "pct.result_of_increase": "pct.result_of_increase_alt1",
    "pct.compound_share": "pct.compound_share_alt1",
    "pct.two_step": "pct.two_step_alt1",
    "pct.repeated_rate": "pct.repeated_rate_alt2",
    "pct.repeated_rate_alt1": "pct.repeated_rate_alt3",
    "pct.remainder_total": "pct.remainder_total_alt2",
    "pct.percent_table": "pct.percent_table_alt2",
    "pct.percent_table_alt1": "pct.percent_table_alt3",
    "pct.series": "pct.series_alt1",
    "pct.conclusion_alt1": "pct.conclusion_alt2",
    "tvdata.predict_from_line": "tvdata.predict_from_line_alt2",
    "nleq.cancel_squares": "nleq.cancel_squares_alt1",
    "nleq.rational_combine": "nleq.rational_combine_alt1",
    "nleq.radical_equation_easy1": "nleq.radical_equation_easy1_alt1",
    "nleq.square_equation_easy1": "nleq.square_equation_easy1_alt1",
    "nleq.absolute_offset": "nleq.absolute_offset_alt1",
    "nleq.square_fraction": "nleq.square_fraction_alt1",
    "nleq.radical_value": "nleq.radical_value_alt1",
    "nleq.ratio_substitution": "nleq.ratio_substitution_alt1",
    "nleq.isolate_factor": "nleq.isolate_factor_alt1",
    "nleq.solutions_roman": "nleq.solutions_roman_alt1",
    "lin1.chunk": "lin1.chunk_alt1",
    "lin1.reciprocal": "lin1.reciprocal_alt1",
    "lin1.identity_constant": "lin1.identity_constant_alt1",
    "lin1.then_value_easy1": "lin1.then_value_easy1_alt1",
    "lin1.context_two_items": "lin1.context_two_items_alt1",
    "lin1.combined_total": "lin1.combined_total_alt1",
    "lin1.times_more": "lin1.times_more_alt1",
    "lin1.context_solve_easy2": "lin1.context_solve_easy2_alt1",
    "lin1.identity_constant_easy1": "lin1.identity_constant_easy1_alt1",
    "lin1.no_solution_constant": "lin1.no_solution_constant_alt1",
    "lin1.percent_original": "lin1.percent_original_alt1",
    "lin1.context_solve": "lin1.context_solve_alt1",
    "sstat.scale_count": "sstat.scale_count_alt2",
    "sstat.scale_count_alt1": "sstat.scale_count_alt3",
    "lat.similar_sufficient": "lat.similar_sufficient_alt1",
    "ovd.unknown_value": "ovd.unknown_value_alt1",
    "rtt.trig_ratio": "rtt.trig_ratio_alt1",
    "rtt.trig_ratio_easy1": "rtt.trig_ratio_easy1_alt1",
    "rr.convert_chain": "rr.convert_chain_alt1",
    "lin1.count_solutions": "lin1.count_solutions_alt1",
    "prob.two_way.marginal": "prob.two_way.marginal_alt2",
    "prob.two_way.conditional": "prob.two_way.conditional_alt1",
    "prob.two_way.missing_cell": "prob.two_way.missing_cell_alt1",
    "eqx.factor_constant": "eqx.factor_constant_alt1",
    "ovd.compare_sets": "ovd.compare_sets_alt2",
    "ovd.compare_sets_alt1": "ovd.compare_sets_alt3",
    "lat.shadow": "lat.shadow_alt5",
    "lat.isosceles": "lat.isosceles_alt1",
    "lat.perp_transversal": "lat.perp_transversal_alt1",
    "nleq.factored_equation": "nleq.factored_equation_alt1",
    "nleq.tangent_point": "nleq.tangent_point_alt1",
    "ovd.list_stat": "ovd.list_stat_alt1",
    "ovd.table_stat": "ovd.table_stat_alt1",
    "ovd.freq_two_groups": "ovd.freq_two_groups_alt2",
    "ovd.freq_two_groups_alt1": "ovd.freq_two_groups_alt3",
    "le2.graph_unit_mass_alt1": "le2.graph_unit_mass_alt3",
    "pct.change": "pct.change_alt1",
    "pct.of": "pct.of_alt1",
    "pct.increase_decrease": "pct.increase_decrease_alt1",
    "pct.table_share": "pct.table_share_alt1",
    "pct.remainder_total_alt1": "pct.remainder_total_alt3",
    "lin1.distribute": "lin1.distribute_alt1",
    "lin1.then_value": "lin1.then_value_alt1",
    "tvdata.graph_statement": "tvdata.graph_statement_alt3",
    "tvdata.graph_statement_alt1": "tvdata.graph_statement_alt4",
    "lin.tiered_from_total": "lin.tiered_from_total_alt3",
    "nlfunc.y_intercept_easy2": "nlfunc.y_intercept_easy2_alt3",
    "sstat.scale_two_way": "sstat.scale_two_way_alt3",
    # REPLACED END (task 5 appends above this line)
}


def siblings() -> set[str]:
    """Every template that serves only in place of a parent (left out of the pools)."""
    return {v for vs in VARIANTS.values() for v, _ in vs} | set(REPLACED.values())


def sibling_of() -> dict[str, str]:
    """sibling -> its parent."""
    out = {v: p for p, vs in VARIANTS.items() for v, _ in vs}
    out.update({s: p for p, s in REPLACED.items()})
    return out


# ------------------------------------------------------------------ helpers


def _append(marker: str, line: str) -> None:
    import fcntl
    import pathlib
    path = pathlib.Path(__file__)
    with open(path, "r+", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        text = fh.read()
        key = line.split(":", 1)[0].strip()
        section = text[:text.index(marker)]
        section = section[section.rindex("= {"):]
        if key in section:
            sys.exit(f"{key} already has an entry: one line per parent (edit that line to add to it)")
        at = text.index(marker)
        at = text.rindex("\n", 0, at) + 1
        text = text[:at] + line + "\n" + text[at:]
        fh.seek(0)
        fh.write(text)
        fh.truncate()
    print("added:", line.strip())


def _set_share(parent: str | None, variant: str | None, p: float) -> None:
    """Rewrite VARIANTS shares in place (meeting 2026-12-07 task 3, lever 3), under the helpers' file lock.
    One pair: that variant's share becomes p. All (parent and variant None): every parent's variants share p
    equally (one variant: p; two: p/2 each), so a parent is served with probability 1 - p."""
    import fcntl
    import pathlib
    import re
    if not 0 < p <= 1:
        sys.exit("p must be in (0, 1]")
    path = pathlib.Path(__file__)
    with open(path, "r+", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        text = fh.read()
        start = text.index("VARIANTS: dict")
        end = text.index("# VARIANTS END")
        lines, done = text[start:end].split("\n"), 0
        for i, line in enumerate(lines):
            m = re.match(r'(\s*)"([^"]+)": \[(.*)\],\s*$', line)
            if not m or (parent and m.group(2) != parent):
                continue
            pairs = re.findall(r'\("([^"]+)", ([0-9.]+)\)', m.group(3))
            if variant:
                if variant not in [v for v, _ in pairs]:
                    continue
                pairs = [(v, p if v == variant else float(x)) for v, x in pairs]
            else:
                pairs = [(v, round(p / len(pairs), 4)) for v, _ in pairs]
            if sum(float(x) for _, x in pairs) > 1 + 1e-9:
                sys.exit(f"{m.group(2)}: shares would add up to more than 1")
            lines[i] = f'{m.group(1)}"{m.group(2)}": [' + ", ".join(f'("{v}", {float(x)})' for v, x in pairs) + "],"
            done += 1
        if parent and not done:
            sys.exit(f"no VARIANTS line {parent} -> {variant}")
        text = text[:start] + "\n".join(lines) + text[end:]
        fh.seek(0)
        fh.write(text)
        fh.truncate()
    print(f"set-share: {done} VARIANTS line(s) now at p={p}")


def check() -> int:
    """Every name exists, p's are sane, no template is both a parent and a sibling, and every sibling makes every
    (difficulty, format) its parent makes over 18 seeds (as server/blueprint.survey does)."""
    from satbank.registry import generate, templates, topic_of
    names, bad = templates(), []
    kids = sibling_of()
    # every (sibling, parent) pair: one sibling may stand in for several parents (task 5 rectangle_diagonal_alt3
    # replaces three), and sibling_of() keeps only one parent per sibling
    pairs = sorted({(v, p) for p, vs in VARIANTS.items() for v, _ in vs} | {(s, p) for p, s in REPLACED.items()})
    for p, vs in VARIANTS.items():
        if sum(x for _, x in vs) > 1 or any(not 0 < x <= 1 for _, x in vs):
            bad.append(f"{p}: variant shares must be in (0, 1] and add up to at most 1")
    for p in set(VARIANTS) | set(REPLACED):
        if p in kids:
            bad.append(f"{p} is both a parent and a sibling")
    for kid, p in pairs:
        for n in (kid, p):
            if n not in names:
                bad.append(f"{n}: no such template")
        if kid not in names or p not in names:
            continue
        if topic_of(kid) != topic_of(p):
            bad.append(f"{kid}: not in its parent's topic")

        def shapes(n):
            out = set()
            for s in range(18):
                try:
                    it = generate(n, s)
                except Exception:                                    # noqa: BLE001
                    continue
                out.add((it.difficulty, it.fmt))
            return out
        miss = shapes(p) - shapes(kid)
        if miss:
            bad.append(f"{kid}: cannot make {sorted(miss)}, which its parent {p} makes")
    print("\n".join(bad) if bad else f"serving: {len(kids)} siblings ok ({len(pairs)} parent pairs)")
    return 1 if bad else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "add-variant" and len(sys.argv) == 5:
        _append("# VARIANTS END", f'    "{sys.argv[2]}": [("{sys.argv[3]}", {float(sys.argv[4])})],')
    elif cmd == "set-share" and len(sys.argv) == 5:          # meeting 2026-12-07 task 3
        _set_share(sys.argv[2], sys.argv[3], float(sys.argv[4]))
    elif cmd == "set-share" and len(sys.argv) == 4 and sys.argv[2] == "--all":
        _set_share(None, None, float(sys.argv[3]))
    elif cmd == "add-replaced" and len(sys.argv) == 4:
        _append("# REPLACED END", f'    "{sys.argv[2]}": "{sys.argv[3]}",')
    elif cmd == "check":
        sys.exit(check())
    else:
        sys.exit(__doc__)
