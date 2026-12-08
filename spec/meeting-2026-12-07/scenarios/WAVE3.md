# Task 3 wave 3: the next 45 families by traffic

After waves 1 and 2, 94 families have a scenario variant, carrying 65% of word-problem traffic (run4 measure). These
45 bring it to about 78%. Same brief (TEMPLATE-WRITER.md with the lead's added sections), same gates, same review and
blind solve. Code goes in a NEW file `families/scenario_w3.py` in each topic (other writers' files are theirs).

| group | families (word problems per 1,000 module items) |
|---|---|
| W3a one_variable_data | ovd.sd_compare 2.05, ovd.table_stat 1.67, ovd.freq_choose 1.44, ovd.reason_center 1.29, ovd.mean_totals 0.91, ovd.grouped_median 0.83 |
| W3b nonlinear_functions | nlfunc.exp_evaluate 1.36, nlfunc.build_expression 1.17, nlfunc.exp_anchor 1.14, nlfunc.y_intercept_easy2 1.14, nlfunc.build_square 0.91, nlfunc.exp_offset 0.83 |
| W3c linear_functions + linear_equations_in_one_variable | lin.per_unit_model 1.44, lin.tiered_from_total 1.36, lin.shift_constant 1.2, lin.from_table 1.06, lin1.context_two_items 0.91, lin1.percent_original 0.91 |
| W3d percentages + ratios | pct.reverse 1.39, pct.repeated_rate 1.21, pct.of 0.84, pct.conclusion 0.83, rr.convert 1.0, rr.cube_density 0.91, rr.pop_density 0.91 |
| W3e le2 + linear_inequalities | le2.table_context_standard 1.44, le2.context_substitute 0.98, le2.model_standard 0.98, ineq.band_from_extremes 1.36, ineq.band_formula 1.06, ineq.value_in_range 1.06 |
| W3f two_variable_data + nonlinear_equations_and_systems | tvdata.scaled_fit 1.32, tvdata.graph_statement 1.12, tvdata.series_extreme 0.98, nleq.absolute_equation 1.21, nleq.isolate_factor 0.98, nleq.square_equation 0.93 |
| W3g sample_statistics + systems + area + probability | sstat.count_interval 1.21, sstat.count_claim 1.06, sstat.scale_two_way 0.91, sys.purchase_solve 1.44, sys.model_purchase 0.91, context.formula_solve 1.06, circle.equal_area_square 0.84, prob.two_way.nearest_row 1.29 |

Many of these parents are REPLACED by task-5 corrected siblings (check satbank/serving.py): build on the corrected
pool and names. Before writing a family, check VARIANTS: if its parent already has a line, skip it. A family that is
bare mathematics in most draws, or that no case structure carries, is skipped with one line of reason.
Lessons from the blind solves so far (all must hold):
- every stem introduces its actor (no "the truck" from nowhere);
- the key is never the odd one out by form, length, wording, or sign;
- no "its" for people;
- no question an organisation's own records already answer;
- no impossible values (more than the supply, a probability above 1);
- axis titles short enough to fit;
- whole-number ticks on count axes;
- no duplicate items within 40 draws;
- coefficient 1 printed as the bare letter;
- "fee for each", not "fee of each".
