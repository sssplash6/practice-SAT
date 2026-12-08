# Task 3 wave 2: more families (owner: "more writers rather than fewer families")

The 46 first-wave families carry 43% of word-problem traffic (tools/scenario_measure.py run4, word problems per 1,000
module items). These 60 bring coverage to about 75%. Same brief: TEMPLATE-WRITER.md (with the lead's added sections),
same gates, same review and blind solve. Each first-wave writer takes its own topic's list when it finishes.

| topic | families (traffic per 1,000 module items, distinct situations now) |
|---|---|
| nonlinear_functions | graph_values 2.74 (8), exp_steps 2.59 (5), interpret_rate 2.27 (9), graph_read 2.24 (7), graph_meaning 2.12 (9), solve_quadratic 2.08 (1), exp_doubling 1.89 (4), exp_fit 1.82 (4), vertex_value 1.79 (2), interpret_initial 1.76 (10), exp_constants 1.74 (8), solve_value 1.55 (8), quad_fit 1.48 (2) |
| linear_functions | affine_conversion 4.47 (8), unit_relation 2.42 (8), context_two_points 2.27 (9), interpret_constant 2.05 (16), fee_and_rate 1.89 (11), slope_of_rule 1.88 (3), interpret_x_intercept 1.67 (9) |
| one_variable_data | dot_pair 2.79 (4), freq_stat 2.35 (15), sd_compare 2.05 (11), table_stat 1.67 (14), line_read 1.59 (11), box_compare 1.52 (4), box_read 1.52 (5) |
| linear_inequalities | model_system 2.5 (16), pair_max 2.35 (10), which_interval 1.97 (11), allowable_dimension 1.75 (8), range_solve 1.74 (8), interpret 1.68 (13) |
| linear_equations_in_two_variables | interpret_excess 2.5 (13), material_table 2.5 (9), substitute 2.06 (10), interpret_point 1.87 (8), interpret_constant_alt1 1.59 (9), coef_gap_mcq 1.52 (9) |
| two_variable_data | fit_equation_alt1 3.79 (11), residual 1.89 (7), above_line 1.64 (3), interval_change 1.59 (11), fit_equation 1.56 (2) |
| ratios_rates_proportions_and_units | rate_convert 2.05 (5), rate_product 2.05 (3), growth_table 1.97 (9), accel_convert 1.52 (12) |
| systems_of_linear_equations | two_rates 1.91 (11), relation_pair_easy1 1.89 (6), model_relation 1.66 (12) |
| probability | two_way.marginal 1.89 (18), symbolic 1.67 (5), rate_share 1.52 (4) |
| area_and_volume | expression.symbolic_volume 2.27 (8), measure.forward 1.71 (23) |
| linear_equations_in_one_variable | expression_in_terms 1.79 (15), interpret_coefficient 1.7 (16) |
| right_triangles_and_trigonometry | equilateral_logo 8.79 (10) (figure-led: a variant only if the scene can change without breaking the figure) |
| circles | radius_from_circumference 2.12 (21) |

A family whose parent is REPLACED (serving.py) gets its variant built on the corrected sibling. A family that is bare
mathematics in most draws, or whose figure carries the item, may be skipped with one line of reason.
