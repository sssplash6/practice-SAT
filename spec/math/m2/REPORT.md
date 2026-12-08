# Math wave m2: report

Run on the VPS by the lead session on 2026-11-20, 06:10 to 07:45 (Asia/Tashkent), following `spec/math/m2/RUNBOOK.md`. The Log section there has every step with its time. The agent roster is in `spec/math/m2/agents.txt`.

## Outcome

- `math_wave.py status` (full): **COMPLETE**. templates 886 (snapshot 756), low-variety snapshot templates 256, exempt 135, all checks pass (stable, variety, easy, medium, hard, served, bluebook).
- Full `satbank check --topic` PASS for all 19 topics (each run by the lead after a fresh reviewer passed the topic).
- `server/test_flow.py`: exit 0, "all good", 182 ok lines (20 min 41 s under nice).
- `server/checks/rw_bank.py`: exit 0, all ok.
- **Templates: 756 before, 886 after (130 new).** By tier: 59 hard, 50 medium, 21 easy. By route: 39 alts, 38 `_hard` variants, 29 `_med` variants, 7 `_easy` variants, 17 new kinds.
- **Tier shares over all math (each template weighted equally):** easy 36.4 / medium 32.5 / hard 31.0 before, 33.5 / 33.4 / 33.1 after. Every topic now draws at least 30% of each tier.
- **Variety:** 83 failures before (15 topics), 0 after. 53 by exemption (bare mathematics, each checked by a fresh reviewer over 20 to 300 draws), 30 by `_alt` or tier siblings that add openings to the family.
- **Nothing old changed:** `stable` passes for all 756 snapshot templates at 218 seeds. `allowed_changes.txt` is empty (no typo fixes were needed).
- **SAT material only:** every new template cites official item ids from `material/transcripts/<slug>.json` or `material/bluebook/transcript.json`; each reviewer confirmed the cited ids exist. No PSAT material, nothing downloaded.

How the work ran: 19 topic writers (one per topic, all had at least one failure), then one fresh reviewer per topic. Reviewers fixed many things themselves (realism, wrong labels, giveaway options, fake tiers); three templates submitted as hard were judged not hard the SAT way and relabelled medium (`lin1.distribute_decimal`, `le2.model_percent_med1`, `rr.ratio_difference`). Where a relabel left le2v's hard share resting on a borderline template, the writer added two more hard kinds and the same reviewer checked them.

## Per topic

Tier shares are easy / medium / hard in percent, before -> after. Variety is failures before -> after (0 after everywhere). "Exempt" counts lines added to `spec/math/m2/exempt.txt` in m2.

| topic | templates | tiers before | tiers after | variety | exempt |
|---|---|---|---|---|---|
| area_and_volume | 39 -> 58 | 34.4 / 22.9 / 42.7 | 31.7 / 32.6 / 35.6 | 4 -> 0 | 0 |
| circles | 39 -> 47 | 33.0 / 38.6 / 28.4 | 31.7 / 32.0 / 36.3 | 9 -> 0 | 9 |
| equivalent_expressions | 36 -> 36 | 35.2 / 33.0 / 31.8 | unchanged | 2 -> 0 | 2 |
| evaluating_statistical_claims | 13 -> 16 | 38.5 / 23.1 / 38.5 | 31.2 / 37.5 / 31.2 | 0 | 0 |
| linear_equations_in_one_variable | 38 -> 45 | 37.3 / 41.7 / 21.1 | 31.5 / 37.4 / 31.1 | 0 | 0 |
| linear_equations_in_two_variables | 41 -> 67 | 41.8 / 33.9 / 24.2 | 34.6 / 32.7 / 32.7 | 13 -> 0 | 3 |
| linear_functions | 44 -> 51 | 38.6 / 28.8 / 32.6 | 35.3 / 32.6 / 32.1 | 7 -> 0 | 4 |
| linear_inequalities | 39 -> 47 | 41.5 / 30.5 / 28.0 | 34.4 / 31.7 / 33.9 | 2 -> 0 | 2 |
| lines_angles_and_triangles | 53 -> 53 | 35.6 / 32.3 / 32.1 | unchanged | 5 -> 0 | 5 |
| nonlinear_equations_and_systems | 62 -> 62 | 33.9 / 35.5 / 30.6 | unchanged | 9 -> 0 | 9 |
| nonlinear_functions | 72 -> 84 | 36.3 / 27.5 / 36.2 | 34.7 / 33.1 / 32.3 | 14 -> 0 | 8 |
| one_variable_data | 41 -> 47 | 33.7 / 36.3 / 30.0 (29.96) | 33.7 / 31.7 / 34.6 | 2 -> 0 | 0 |
| percentages | 29 -> 29 | 34.0 / 30.5 / 35.5 | unchanged | 1 -> 0 | 1 |
| probability | 24 -> 29 | 37.5 / 41.7 / 20.8 | 31.0 / 34.5 / 34.5 | 0 | 0 |
| ratios_rates_proportions_and_units | 39 -> 48 | 38.7 / 36.4 / 24.9 | 31.5 / 35.8 / 32.7 | 3 -> 0 | 0 |
| right_triangles_and_trigonometry | 47 -> 50 | 34.0 / 29.8 / 36.2 | 32.0 / 34.0 / 34.0 | 8 -> 0 | 7 |
| sample_statistics_and_margin_of_error | 29 -> 34 | 41.4 / 27.6 / 31.0 | 35.3 / 32.4 / 32.4 | 0 | 0 |
| systems_of_linear_equations | 32 -> 37 | 31.9 / 28.3 / 39.8 | 33.0 / 32.6 / 34.5 | 3 -> 0 | 3 |
| two_variable_data | 39 -> 46 | 38.5 / 38.5 / 23.1 | 32.6 / 34.8 / 32.6 | 1 -> 0 | 0 |
| **all math** | **756 -> 886** | **36.4 / 32.5 / 31.0** | **33.5 / 33.4 / 33.1** | **83 -> 0** | **53** |

### New templates (tier in brackets)

- **area_and_volume (19):** alts context.flux_squares_alt1 [hard], context.glued_prisms_alt1 [hard, grid-in], expression.prism_surface_alt1 [hard], similar.solid_sum_alt1 [hard], context.open_box_alt1 [medium], similar.area_alt1 [medium]; medium measure.forward_med1, measure.inverse_med1, measure.inverse_med2, context.container_percent_med1, circle.equal_area_square_med1, circle.convert_med1, similar.linear_med1; new kind context.tri_prism_volume [medium]; easy measure.forward_easy4, measure.inverse_easy2, similar.linear_easy1, similar.linear_easy2; new kind expression.prism_volume [easy].
- **circles (8):** hard circles.arc_hard1, arc_pair_hard1, diameters_arcs_hard1, inscribed_square_hard1, axis_tangent_hard1, diameter_endpoints_hard1; easy circles.diameter_endpoints_easy1, point_on_easy1.
- **evaluating_statistical_claims (3):** medium esc.generalize_med1, esc.inference_med1; new kind esc.mean_claims [medium].
- **linear_equations_in_one_variable (7):** hard lin1.context_solve_hard1, model_context_hard1, chunk_hard1, expression_in_terms_hard1, count_solutions_hard1, identity_constant_hard1; lin1.distribute_decimal [medium] (submitted as distribute_hard1, relabelled by the reviewer: harder arithmetic only).
- **linear_equations_in_two_variables (26):** alts le2.coef_gap_mcq_alt1 [medium], coefficient_gridin_alt1 [easy], graph_budget_equation_alt1 [medium], graph_unit_mass_alt1 [hard], interpret_constant_alt1_alt1 [easy], interpret_excess_alt1 [easy], model_rates_alt1 [easy], rate_plus_fixed_alt1 [easy], substitute_alt1_alt1 [easy], table_context_standard_alt1 [medium]; hard le2.parallel_perpendicular_hard1, parallel_perpendicular_hard2, which_table_hard1, intercepts_hard1, graph_combinations_hard1, interpret_coefficient_hard1, slope_two_points_hard1, model_rates_hard1; new kinds le2.translate_intercept, constants_to_graph, graph_constant_signs [all hard]; medium le2.model_standard_med1, rate_plus_fixed_med1, interpret_constant_alt1_med1, interpret_excess_med1, model_percent_med1 (submitted as hard, relabelled: official 1.12/1.34 are easy, one extra step makes it medium).
- **linear_functions (7):** alts lin.fee_and_rate_alt1 [easy], tiered_from_total_alt1 [hard], shift_constant_alt1 [hard]; medium lin.x_intercept_med1, from_table_med1, context_two_points_med1; new kind lin.model_change [medium].
- **linear_inequalities (8):** hard ineq.model_system_hard1, y_range_from_system_hard1, graph_shaded_hard1, interpret_hard1, whole_number_bound_hard1; medium ineq.band_formula_alt1, which_interval_alt1, model_one_var_med1.
- **nonlinear_functions (12):** alts nlfunc.build_square_alt1 [medium], exp_model_alt1_alt1 [medium], graph_read_alt1 [easy], graph_values_alt1 [easy], y_intercept_easy2_alt1 [easy], exp_constants_alt1 [hard], interpret_initial_alt1 [medium], solve_value_alt1 [medium]; medium nlfunc.evaluate_med1, interpret_value_med1 (rising branch only, by lead decision, so it never repeats the easy parent's half-life structure), quad_feature_med1, exp_rate_med1.
- **one_variable_data (6):** alts ovd.line_read_alt1, line_read_alt2 [easy], hist_mean_gap_alt1, hist_mean_gap_alt2 [hard]; hard ovd.freq_stat_hard1 (official 3.2), table_stat_hard1 (official 3.8).
- **probability (5):** hard prob.two_way.conditional_hard1, count_from_prob_hard1; new kinds prob.two_way.fill_then_conditional, prob.reverse_conditional, prob.two_way.missing_event_cell [all hard].
- **ratios_rates_proportions_and_units (9):** alts rr.accel_convert_alt1 [hard], rate_expression_alt1 [medium], coverage_equation_alt1 [medium]; hard rr.rate_expression_hard1, coverage_equation_hard1; new kinds rr.volume_cost, density_convert, scale_area [hard], rr.ratio_difference [medium] (submitted as hard, relabelled: same two-step move as official medium 2.23).
- **right_triangles_and_trigonometry (3):** medium rtt.cofunction_angles_med1, equilateral_radical_med1, ratio_to_side_alt1.
- **sample_statistics_and_margin_of_error (5):** medium sstat.interpret_mean_med1, margin_lower_grid_med1; new kind sstat.count_interval [medium]; hard sstat.plausible_count_hard1, count_interval_hard1.
- **systems_of_linear_equations (5):** medium sys.graph_solution_med1, model_relation_med1, model_total_value_med1; easy sys.relation_pair_easy1, relation_pair_easy1_alt1.
- **two_variable_data (7):** alt tvdata.fit_equation_alt1_alt1 [medium]; hard tvdata.fit_equation_alt1_hard1, best_model_hard1, fit_slope_hard1, nonlinear_table_hard1, interpret_slope_hard1; new kind tvdata.shifted_fit [hard].
- **equivalent_expressions, lines_angles_and_triangles, nonlinear_equations_and_systems, percentages:** no new templates (tiers already passed; every variety failure was bare mathematics).

Every new template has its own kind, an audit entry, an option_check reader where options are text (with injected faults proving the reader can fail), 100% named distractors, key letters 15% to 35% over seeds 0 to 999 (the tightest are 15.5% and 34.3%), capacity of at least 300 distinct in 1,200 draws (lowest 308, most over 900), 0 pinned draws and no em dash in any draw.

### Exemptions added (53)

All bare mathematics, each confirmed by the topic's fresh reviewer.
- percentages: pct.result_of_increase
- lines_angles_and_triangles: lat.coordinate_similar, four_angles, parallel_cut_ratio, parallel_sum_grid, vertical_pair
- equivalent_expressions: eqx.factor_unknown, growth_root
- nonlinear_equations_and_systems: nleq.graph_off_grid, horizontal_tangent, line_x_system, radical_equation_easy1, radical_symbolic, radical_value, solutions_roman, which_count_standard, which_count_vertex
- right_triangles_and_trigonometry: rtt.cofunction_expression, decimal_leg, hypotenuse_radicand, letters_expression, right_area, special_triangle_easy1, trig_ratio_easy1
- linear_functions: lin.intercept_sum, parameter_value, quotient_table, table_shifted
- circles: circles.axis_tangent, center_radius, diameter_endpoints, diameters_arcs, exact_tan, inscribed_rectangle, inscribed_square, right_chord, shift_and_scale
- systems_of_linear_equations: sys.all_solutions_y, graph_third_line, graph_value
- linear_inequalities: ineq.graph_shaded, consecutive_model (a bare statement about consecutive integers, as m1's ineq.greatest_value; borderline, reviewer ruled it holds)
- nonlinear_functions: nlfunc.abs_solve, evaluate_easy3, exp_roman, factor_from_zeros, factored_param, radical_must, shift_graph, x_intercept_easy1
- linear_equations_in_two_variables: le2.intercept_fraction_form, table_from_graph, table_symbolic_equation

## Typo fixes

None. `spec/math/m2/allowed_changes.txt` holds only its header.

## Shared code

Nothing changed outside topic dirs except `spec/math/m2/` (snapshot, exemptions, briefs, roster, pre-wave copy, this report). `tools/math_wave.py` came from the laptop and was not edited here. Some new templates import existing topic helpers read-only (for example le2's bb.py `_r`, plot.py `_ticks`); none was modified. Several reviewers also removed old em dashes from topic `OPTION-CHECK.md` docs (systems, area_and_volume, le2v); those are docs, not template output.

## Known and left alone

- **Partly pinned m1 templates (rule 8),** untouched: nlfunc.graph_values (22 of 60 draws skipped as official stems), rtt.special_triangle_easy1 (3 of 60), rtt.trig_ratio_easy1 (3 of 60), nleq.curve_line_system_easy1 (1 of 60). The new nlfunc.graph_values_alt1 has 0 pinned draws.
- **Pre-existing defects found in m2, not changed (rule 1):**
  - prob.two_way.joint raises TypeError at seed 15090 (probability/values.py `dec()` gets places=None); the registry redraws. New probability templates guard it in their own wrapper.
  - eqx.growth_root keys A in 1,000 of 1,000 seeds.
  - lin.table_shifted and lin.quotient_table free draws can print CB's exact stem when the numbers match an official item.
  - le2.interpret_constant_alt1's painter context can print "1x"; le2.intercept_fraction_form's rationale can print "−1y/6"; le2.graph_combinations' total ask draws intercepts off labelled gridlines.
  - Labels below CB's tier for the same structure: sys.model_relation (2.22 is CB medium, labelled easy), similar.area in area_and_volume (3.10/3.15/3.17 CB hard, labelled medium), nlfunc.interpret_value (encodes 2.5/2.11/2.24 at easy), lin1 parents that serve their official hard items at medium.
  - Bank-wide: each draw is seeded by the seed alone, so sibling templates make the same numbers at the same seed (systems' relation_pair_easy1_alt1 was given its own stream by its reviewer; others were left, since each learner starts each template at a different seed).

## Before deploy, the laptop must

- pull back `satbank/topics`, `spec/math/m2` and `tools/math_wave.py`;
- run `test_flow` and `rw_bank` on the exact deploy tree;
- back up the database;
- deploy only when the user says so.

After a deploy the four workers rebuild `server/cache/twin_supply.json` for about 12 minutes.

`spec/math/m2/pre/topics` (7.2 MB) is the pre-wave copy used for review diffs; it need not ship.
