# Math wave m1 report: wording variety, easy tier, Bluebook practice tests

Run on the VPS on 2026-11-19, 05:37 to 06:55 (Asia/Tashkent). The gate `PYTHONPATH=. nice -n 19 python3 tools/math_wave.py status` prints COMPLETE:

```
templates 756 (snapshot 414), low-variety originals 174, exempt 82
all checks pass
COMPLETE
```

Every topic also passed the lead's full `satbank check --topic <slug>` and `status --topic <slug>` after a fresh reviewer (never the writer) read every new template.

A follow-up, m1b (same day, 10:15 to 12:22), fixed 28 old templates' defects at the user's request; see "Old defects fixed (m1b)". After it the gate reads templates 756, low-variety originals 173, exempt 82, COMPLETE.

## Summary

- **342 new templates** (414 to 756): 118 `_alt` wording siblings, 64 `_easy` templates and 160 other new kinds, almost all written to encode Bluebook items.
- **Stable:** every snapshot template makes byte-identical items at all 218 snapshot seeds, except the 11 templates listed under Typo fixes (each diffed by its reviewer: only the typo strings changed).
- **Variety:** all 174 low-variety originals are cleared, 82 exempted as bare mathematics and 92 given siblings. Every sibling family has at least 8 openings in 60 draws.
- **Easy:** every topic now draws at least 31.9% easy (the floor is 30%). The 11 topics under 30% at baseline are now 33.0% to 38.6%.
- **Bluebook tests 4 to 11:** all 432 math items transcribed and checked against the answer explanations. 426 are encoded and reproduce the printed answer (163 with existing templates, 263 with new kinds), and 6 are excluded (1.4%, cap 15%).

## Per topic

"Low-variety" counts the snapshot originals with fewer than 4 openings in 60 draws (at baseline almost all had 1 to 3); "min family openings" is the smallest family among those given siblings, after the wave.

| Topic | New (alt / easy / other) | Easy before → after | Low-variety: exempt / siblings, min family openings | Bluebook items: existing / new kind / excluded |
|---|---|---|---|---|
| area_and_volume | 20 (8 / 5 / 7) | 23.2% → 34.4% | 11: 3 / 8, 8 | 11 / 7 / 0 |
| circles | 21 (5 / 3 / 13) | 22.2% → 33.0% | 8: 5 / 3, 10 | 5 / 14 / 0 |
| equivalent_expressions | 13 (0 / 4 / 9) | 29.0% → 35.2% | 2: 2 / 0, n/a | 6 / 19 / 0 |
| evaluating_statistical_claims | 5 (3 / 2 / 0) | 25.0% → 38.5% | 3: 0 / 3, 10 | no items |
| linear_equations_in_one_variable | 18 (2 / 7 / 9) | 15.8% → 37.3% | 4: 3 / 1, 30 | 14 / 13 / 0 |
| linear_equations_in_two_variables | 19 (6 / 0 / 13) | 36.2% → 41.8% | 8: 4 / 4, 9 | 11 / 19 / 0 |
| linear_functions | 21 (4 / 7 / 10) | 26.1% → 38.6% | 8: 4 / 4, 9 | 22 / 20 / 0 |
| linear_inequalities | 17 (9 / 5 / 3) | 31.7% → 41.5% | 11: 4 / 7, 9 | 5 / 12 / 0 |
| lines_angles_and_triangles | 17 (4 / 0 / 13) | 36.5% → 35.6% | 23: 21 / 2, 9 | 5 / 15 / 0 |
| nonlinear_equations_and_systems | 30 (0 / 6 / 24) | 21.9% → 33.9% | 13: 12 / 1, 11 | 14 / 28 / 0 |
| nonlinear_functions | 36 (7 / 11 / 18) | 15.6% → 36.3% | 12: 8 / 4, 9 | 12 / 57 / 4 |
| one_variable_data | 20 (10 / 4 / 6) | 27.8% → 33.7% | 10: 0 / 10, 9 | 10 / 9 / 0 |
| percentages | 11 (5 / 3 / 3) | 29.3% → 34.0% | 5: 0 / 5, 9 | 10 / 5 / 0 |
| probability | 8 (7 / 0 / 1) | 50.0% → 37.5% | 3: 0 / 3, 9 | 6 / 2 / 0 |
| ratios_rates_proportions_and_units | 17 (8 / 3 / 6) | 38.0% → 38.7% | 9: 3 / 6, 9 | 3 / 11 / 0 |
| right_triangles_and_trigonometry | 25 (10 / 3 / 12) | 18.2% → 34.0% | 8: 3 / 5, 10 | 6 / 13 / 0 |
| sample_statistics_and_margin_of_error | 14 (12 / 0 / 2) | 40.0% → 41.4% | 12: 0 / 12, 9 | 3 / 2 / 0 |
| systems_of_linear_equations | 12 (2 / 1 / 9) | 35.0% → 31.9% | 7: 6 / 1, 16 | 11 / 15 / 1 |
| two_variable_data | 18 (16 / 0 / 2) | 38.1% → 38.5% | 17: 4 / 13, 9 | 9 / 2 / 1 |
| **total** | **342 (118 / 64 / 160)** | | **174: 82 / 92** | **163 / 263 / 6** |

"Existing" Bluebook routes include templates written earlier in this wave (alts and easy templates); for linear_functions 13 items use pre-wave templates and 9 use this wave's A/B templates.

### Bluebook exclusions (6)

| Item | Topic | Reason |
|---|---|---|
| t5.m1.16 | nonlinear_functions | the stem and all four choices are graphs; no template draws graph choices |
| t10.m1.4 | nonlinear_functions | the four choices are graphs of shifted parabolas |
| t4.m2.8 | nonlinear_functions | the four choices are tables; it is official item 1.21 again, which sources.py already excludes for the same reason |
| t9.m1.17 | nonlinear_functions | the four choices are tables |
| t11.m1.18 | systems_of_linear_equations | the four choices are graphs (official 2.3 is excluded for the same reason) |
| t6.m1.2 | two_variable_data | the four choices are scatterplots each with a different model drawn |

Every other picture-bound item (values read off a graph, scatterplot, dot plot, histogram, bar graph or geometry figure) is encoded with the figure regenerated from parameters.

### Exemptions (82)

All in `spec/math/m1/exempt.txt` with a sample stem; every reviewer confirmed each one prints bare mathematics with no situation.

- area_and_volume 3: coord.circle_3pt, coord.triangle_area, coord.leg_from_area
- circles 5: arc_angle, chord_angle, equation_write, exact_trig, interior
- equivalent_expressions 2: collect_coefficient, distribute_coefficient
- linear_equations_in_one_variable 3: equivalent_equation, fraction_sum_grid, nested_distribution_grid
- linear_equations_in_two_variables 4: slope_of_line, equivalent_system, table_symbolic, table_line
- linear_functions 4: combine, inner_scale, x_intercept, graph_shifted
- linear_inequalities 4: interval_count_grid, two_sided_bound_grid, y_range_from_system, greatest_value
- lines_angles_and_triangles 21: altitude_legs, angle_algebra, area_range, big_chain, crossing_triangles, eight_angles, exterior_angle_algebra_grid, exterior_sum_grid, isosceles_cross, linear_pair_grid, midsegment_angle, parallel_angle_algebra_grid, parallel_cut_area, parallel_segments, similar_needed, similar_sufficient, three_lines_point, three_lines_triangle, two_transversals, vertical_isosceles, vertical_similar (46 of the topic's 48 official items are bare figures too)
- nonlinear_equations_and_systems 12: cancel_squares, function_meets, graph_count, graph_solution, paired_quadratics, product_roots_constant, rational_combine, rational_quadratic, scale_relation, secant_slope, sum_product, tangent_constant
- nonlinear_functions 8: exp_power_table, exp_rewrite, factor_from_table, graph_equation, graph_zeros, param_value, quad_must_be_true, shift_max
- ratios_rates_proportions_and_units 3: equivalent, chain_unknown, similar_rect
- right_triangles_and_trigonometry 3: leg_expression, special_triangle, complement_tangent
- systems_of_linear_equations 6: all_solutions, chunk, count_intersections, graph_solution, other_equation, pick_no_solution
- two_variable_data 4: table_slope_grid, residual_grid, growth_compare, nonlinear_table

### Defects reviewers caught in new work (all fixed)

- equivalent_expressions `exponent_solve`: a coefficient glued to a raised root index (`6⁵√...`), which the web renders as 6 to the fifth; a scan of every math template found no other case.
- lines_angles_and_triangles `four_angles`: two "could NOT be the sum" key forms were reachable sums at a 45° given angle; option check strengthened and proven to catch it.
- nonlinear_functions `x_intercept_easy1`: a grid-in on a cubic with three zeros keyed only one of them; now keys all three, as CB's own key does.
- nonlinear_equations_and_systems `isolate_radical`: two options always simplified to the same expression.
- one_variable_data `dot_pair`: nested SVGs that `ui.css` (`.q-fig svg { height: auto }`) would have mis-sized; flattened into one SVG, and the option check fails on a nested one.
- two_variable_data `above_line`: dots overlapping the fit line in up to 55% of draws; pixel guard added with a matching option check.
- linear_equations_in_two_variables `graph_unit_mass`: a "closest to" read on gridlines too coarse to read; redrawn at the official resolution with a reading-tolerance guard.
- Many realism and wording fixes (absurd ranges, mislabelled wrong answers, key-position skews in new templates). Two reviewer edits dropped capacity under 200 at the full check (circles diameter alts); restored to 315 and 325 before sign-off.

## Typo fixes (allowed changes)

From `spec/math/m1/allowed_changes.txt`; each was diffed by its reviewer against the pre-wave code in `spec/math/m1/pre/topics/` and only these strings changed:

- pct.increase_decrease: "a 8% sales tax" now "an 8%"; stray space removed in "than 750 ?" and "$50 ?"
- circles.degree_radian: "a 850-degree angle" now "an" (80, 85, 800 to 895)
- ovd.must_be_true: "Two different classs" now "classes"
- ovd.sd_compare: "The median masse of Group B" now "mass"
- prob.subset: "a 8-sided", "a 11-sided", "a 18-sided" now "an"
- le2.interpret_coefficient: "a 8-/11-/18-hectare" now "an"
- le2.substitute: "a 18-acre" (also 8, 11) now "an"; and the pre-wave "an 1,148-square-inch" (any 1,1xx) now "a", via a new spoken-article helper used by this template only
- rr.unit_rate: "a 8,400-square-foot room", "a 11,280-..." now "an"
- ineq.model_one_var: "a 8-minute", "a 18-minute" now "an"; stray space removed in "of at least 90 ?"
- nlfunc.exp_model: "a 18.3% increase", "a 11% increase" now "an"
- nlfunc.interpret_value: "a 80-gram", "a 88-gram" now "an"

Rule applied for " ?": a space before "?" after a bare number in prose is the runbook's typo and was fixed; after a variable, expression or equation it stays, because College Board prints it so (the t8 module 2 page shows "∠N ?"). On that basis pct.expression's "where x > 0 ?" was reverted and is byte-identical to the snapshot.

## Outside topic dirs

Shared changes the lead made; the stable check shows no template output moved.

- **`satbank/check.py`** (original saved as `spec/math/m1/pre/check.py.orig`):
  1. `_acceptance`: a grid-in may key several values ("7, 8, 13"), as CB's keys do; it now passes when every listed value is official (a wrong value still fails). Needed because nonlinear_equations_and_systems official items 2.10 and 3.9 already keyed all roots before the wave (condition.py at HEAD, graph.py from an uncommitted pre-wave edit) and failed acceptance.
  2. `_prose`: a stem may end in a question followed by a Roman-numeral statement list (`_ROMAN_LIST`), as CB prints "...must be true? I. c < 0 II. a ≥ 1". Needed because an uncommitted pre-wave edit put nlfunc.quad_must_be_true in that form.
- **`tools/math_wave.py`** (`bluebook()`), two bugs that only fire on a failing or excluding topic: `res.summary` changed to `res.stat` (Result has no `summary`), and `seen.update(mod.EXCLUDED)` changed to `seen.update(list(mod.EXCLUDED))` (a Counter added the reason strings as counts and raised TypeError).
- **`material/bluebook/transcript.json`** (the lead is its only writer; each change noted on the item):
  - 4 literal-equation items moved from equivalent_expressions to nonlinear_equations_and_systems, where the official transcripts file such items: t6.m1.17, t7.m1.19, t8.m1.17, t9.m1.10.
  - t4.m2.5: options printed on two lines written as "x > 0, y > 0" (house style), so no `norm_text` change was needed.
  - t4.m2.19: curly apostrophes straightened, as official 3.35 (the same item) is transcribed.
  - t6.m2.20 (transcriber): the explanations list "0.219" among the accepted entries for 7/24, an evident misprint; recorded as 0.291.
- Not shared code but worth knowing: `expr.parse` misreads numbers with both thousands commas and decimals ("11,200.00"), and `check._num` reads a trailing "m" as metres ("8m³"). Writers worked around both inside their topics.

## For the user to decide (not changed, rule 1)

- **Pre-existing em dashes** (fixed in m1b, see "Old defects fixed (m1b)") in old probability code, all from before the wave: wrong-answer reasons in prob.subset (`families/simple.py`, written as `\u2014`) and in two two-way templates (`families/twoway.py`, one escaped, one literal: "the conditional the other way round"), plus the official blood-type text in `world.py` (CB's own wording). Removing them changes old output, so each needs its own allowed-changes line. This wave added none (literal or escaped).
- **Old-template defects reviewers found** (fixing would change saved questions; the first three bullets were fixed in m1b, see "Old defects fixed (m1b)"):
  - nleq.curve_line_system can label a "read the coefficient" distractor with the wrong sign (its new easy wrapper redraws those cases).
  - Key position fixed or nearly fixed: sys.two_rates always D, rr.table_constant always D, rr.pop_density always B, lat.similar_side 98% D, tvdata.curve_read and predict_from_line nearly always B; fit_slope, residual and above_line spread keys over two letters.
  - tvdata.model_type's SHAPE_WHY reasons are garbled; tvdata.invest_compare mislabels "always more"; tvdata.series_extreme's month frame says "each month" with fewer than 12 shown and labels every other month.
  - lin1.context_solve's option reader (check code, now fixed) and rr.growth_table's (now fixed) had false failures before the wave; OPTION-CHECK.md for lin1 had claimed 0 defects.
- **New templates with skewed keys, acceptable but worth balancing later:** ovd.append_compare histogram shape keys "II only" in 94% of draws (fixed in m1b); lat.shadow alts key A about 80% (the realistic numbers put the key lowest); lat.angle_possible is always A by construction, as is its source item.
- **Weaker Bluebook encodings** (the answer reproduces but the item reads differently from the page):
  - Existing templates telling their own story with CB's numbers: area_and_volume t6.m2.16 (cylinder asked as a prism, V = Bh both ways), t8.m1.18 (radii 3n and 129n given directly as scale factor 43, so the student skips one division), t10.m1.22, t6.m1.14, t9.m1.1; linear_functions t4.m2.7, t7.m2.6, t9.m2.10, t5.m2.2 (hydrogen graph for argon); probability t6.m2.3, t8.m1.2, t9.m2.3, t11.m1.5; linear_equations_in_two_variables t5.m1.9, t8.m2.9; nonlinear_functions t5.m1.23.
  - Two figures drawn differently from the page with the same mathematics: lines_angles t8.m2.3 (horizontal instead of vertical parallels), systems t5.m1.6 (falling line slope −2 against about −5/3 on the page, same crossing).

## Old defects fixed (m1b)

Run on the VPS on 2026-11-19, 10:15 to 12:22 (Asia/Tashkent), after the user read this report and said "fix those old defects too". Rule 1 was lifted only for the templates named in the runbook's m1b section; at 11:02 the user added the 9 other fully pinned templates (see item 5). The user accepted that saved questions from these templates change. Each topic had a writer, then one fresh independent reviewer (never the writer), then the lead's full `satbank check --topic`. All 28 changed templates are listed in `allowed_changes.txt` as `<template>  user 2026-11-19: ...`.

**Gates:** full `math_wave.py status` COMPLETE (templates 756, low-variety originals 173, exempt 82, all checks pass); full `check --topic` PASS for all 8 touched topics; em dash scan over 300 draws of all 756 math templates: 0; `nice -n 19 .venv/bin/python server/test_flow.py`: exit 0, "all good", 182 ok lines (S3 like_drill and S5 orders pass; a first run failed once on S7's one-second plan-create timing assert, which passes alone and on the rerun, and whose path runs no bank code); `server/checks/rw_bank.py` (the one check test_flow does not run): exit 0, 10 ok lines.

**Official reproductions:** every `sources.py` and `bluebook.py` item in the touched topics is unchanged, except: 14 probability items lose an em dash in a reason or stem; two_variable_data 2.5 and 3.7 have corrected reasons; two_variable_data 1.15 opens "Twelve data points" with a capital, as CB prints it.

### 1. Em dashes (probability)

The lead's scan found U+2014 in 6 templates, all in probability (the runbook named three places; the scan found which templates render them):

- prob.subset reason: "(the one item selected)" in parentheses.
- prob.two_way.marginal complement reason: now a comma.
- prob.two_way.conditional and grouped, reversed-conditional reason: now parentheses.
- The blood-type text in `world.py` ("four common blood types: A, B, AB, and O."), rendered by marginal, joint, conditional, grouped and missing_cell.

The reviewer diffed old against new over 300 seeds of all 24 probability templates: only these four strings changed.

### 2. nleq.curve_line_system

The "read the coefficient" options took their value from an internal reduced form that flips the sign of a term printed on the right (y = 4x - 1 offered -4). They now show the coefficient as printed, sign included. That was 15 wrong labels in 1,000 draws, now 0, and 20 seeds changed. A permanent check (`_check_coef_reasons`) was added to the topic's `option_check.py`. nleq.curve_line_system_easy1 keeps its old pool and is byte-identical.

### 3. Key position

Each letter is now the key 15% to 35% of the time over seeds 0 to 999. This uses named misconceptions on both sides of the key; options stay ascending and every distractor is named. Stems, figures and keys are unchanged. Only the options, the letter and the reasons moved.

| Template | Before (A/B/C/D) | After (A/B/C/D) | New named mistakes |
|---|---|---|---|
| sys.two_rates | 0/0/0/1000 | 250/253/254/243 | total; total plus slower leg; total plus k times slower leg; slower-leg hours subtracted unconverted |
| rr.table_constant | 0/3/0/785 (+212 grid-in) | 180/202/206/200 | first row's y taken as the ratio; change in y taken as the ratio |
| rr.pop_density | 0/664/0/0 (+336 grid-in) | 154/174/154/182 | decimal moved two places; density given as the area; final zero dropped from the density |
| lat.similar_side | 0/0/20/980 | 210/245/270/275 | side times (k + 1); cube of the scale factor (k up to 3, top option only) |
| tvdata.curve_read | 0/1000/0/0 | 278/281/217/224 | read two gridlines low |
| tvdata.predict_from_line | 11/735/64/0 (+190 grid-in) | 188/204/203/215 | existing misreadings, now on both sides; other-x readings only where the chart shows the line |
| tvdata.fit_slope | 15/253/732/0 | 200/273/288/239 | existing slips on both sides; intercept slip only when the drawn line reaches the axis |
| tvdata.residual | 313/687/0/0 | 229/248/233/290 | predicted minus actual (negative); gap at the point left or right; gap at the second highest point |
| tvdata.above_line | 0/486/514/0 | 252/245/260/243 | missed two; counted two near the line; half the points; other side, missed two |

Their m1 siblings got the same treatment where they share code: sys.two_rates_alt1/2, rr.table_constant_alt1, lat.similar_side_alt1/2, tvdata.curve_read_alt1, fit_slope_alt1 and residual_alt1, all now 19% to 30% per letter. Optional templates:

- ovd.append_compare: histogram keys were "II only" in 95% of draws. They are now 21% to 31% across the four Roman choices, and the official t11.m2.25 is byte-identical.
- lat.shadow_alt1/2: left unchanged. When the height-to-shadow ratio is under 1 (about a third of draws), no honest misconception lands below the key.

Reviewer rulings:

- The A-keyed sys.two_rates draws were first findable by elimination, since every wrong option was at or above the total. The systems reviewer added the between-key-and-total mistake, so 76% of A-keyed draws now have a wrong option below the total.
- Residual draws may now show 0 and a negative option. This is fair, because every residual stem asks for actual minus predicted.

### 4. two_variable_data wording

- tvdata.model_type: the garbled SHAPE_WHY reasons are replaced by `shape_why(key, wrong)`, which names the actual slip. The letter is unchanged.
- tvdata.invest_compare: the "always more" and "always less" reasons now depend on the numbers and are true of the sentence they label. This fixes official 3.7's reason.
- tvdata.series_extreme: the month frame names the span shown ("in each month from January through July of 1991"). The chart is drawn 460 px wide with every month labelled, and no stray end labels.

Reviewer extras (both allowed under the old prose rule):

- The predict_from_line stems that opened in lowercase ("ten data points") are capitalised.
- The em dashes in the topic's OPTION-CHECK.md (13) and HANDOFF.md (6) are replaced.

### 5. test_flow: the two bank-side failures

- **S5 orders (check change).** The check asserted that every template in the Algebra module-1 pool comes first at least once in 200 seeded shuffles. With 79 templates, 6 never came first at 200 shuffles, and none missed at 400. This is the check's fixed 200 being outdated by the larger pool, not a defect. The smallest change: `server/checks/s5.py` now runs 25 shuffles per template (about e^-25 odds of a miss per template).
- **S3 like_drill (bank defect).** The cause was not a shortage of stems: nleq.graph_solution makes 399 distinct questions in 400 seeds. Instead, `server/drill.py` `pinned()` skips any practice draw whose stem equals an official item's stem (P13: "every pool skips an official item's exact numbers and wording"). graph_solution's three stems were CB's verbatim stems, all pinned by sources 1.2, 1.18 and 1.19, so every free draw was skipped. The lead reproduced the failure: with the question of the day forced to graph_solution, the like drill returned 409 `pool_empty`. The fault predates the wave (sources and frames unchanged since HEAD). S3 failed only on days whose question of the day was this template, because the question of the day itself does not apply `pinned()`. The admin session met such a day; today's pick has since moved.
  - Fix, on the bank side: free draws use the bank's own wording (two frames per kind, chosen by the last rng call, so only the stem changes), and every official reproduction passes CB's frame explicitly. 400 of 400 draws were pinned before, 0 after. No 40-character run is shared with any pinned stem, since `server/checks/s4.py` tests for that. The forced repro now passes.
  - **The 9 other fully pinned templates (user, 11:02):** tvdata.nonlinear_table, tvdata.best_model, sys.graph_solution, nlfunc.graph_equation, nleq.graph_off_grid, nleq.graph_count, lat.vertical_isosceles, lat.three_lines_triangle and lat.isosceles_cross. Every free draw of each was pinned, so drills and twins never served them and no student saw a free draw. Each got the same fix (brief `briefs/M1B_PIN.md`). All are now at 0 of 400 pinned, with only the stem changed over 1,200 seeds and official items identical. Reviewers made three wording fixes so each frame is true of its figure: "above" became "shown", because wide screens move the figure into a side pane; "two angles are marked" was corrected, because the figure marks three; and "tables of values below" became "Each of the four tables", because the tables render above the stem.
  - The lead's rescan of all 756 math templates (40 seeds each) now finds **no** fully pinned template (was 10). 76 templates are still partly pinned, from tvdata.fit_slope (85% of draws) and le2.table_equation (75%) down to 1 in 40. Drills simply skip those draws, so this costs capacity but nothing else. Full list: `spec/math/m1/pinned_partial.txt`.

### Outside topic dirs (m1b)

- `server/checks/s5.py`: the one S5 change above (a comment and `range(25 * len(pool))`). Nothing else in `server/` or `web/` was touched.
- No shared bank module (`check.py`, `expr.py`, ...) changed in m1b.

### Found in m1b, not fixed (out of scope; for the user)

- **Key skews in templates not on the list:**
  - prob.two_way.joint is about 82% A;
  - prob.subset, conditional and grouped are about 39% C;
  - rr.pop_density_easy1 runs A 437, B 372, C 7, D 0 (new in m1);
  - nleq.graph_count's key follows the crossing count over fixed choices (A 535, B 27, C 438);
  - lat.shadow_alt1/2 are 80% to 86% A;
  - lat.angle_possible is always A, by design.
- **Old defects seen by reviewers:**
  - tvdata.predict_from_line's grape-juice context draws no line, but its multiple-choice reasons say "read the line" and its rationale names a line of best fit.
  - tvdata.series_extreme prints month options in shuffled order.
  - curve_read's square-sheet context can never be drawn (a raising `randrange`).
  - Several "one gridline" reasons use a step that is not the chart's gridline (predict_from_line Lake Tahoe and the x 24 to 36 chart, residual charities, fit_slope rise step 0.8).
  - series_extreme's graduates rationale says "has the fewest reading".
  - 64 in 1,000 curve_line_system stems print "(x)", as in "y = (x)²".
  - curve_line_system's "constant" option can be 0 when the line prints no constant.
  - nleq.graph_solution free draws are 971 absolute, 29 parabola and 0 exponential (the default a = 1 rejects exponentials).
  - In sys.two_rates_alt1, three scenes always have t = 1, so the new hours_off option reads like an off-by-one.
  - 39 of 4,398 lines_angles distractors are unnamed (three_lines_point, shadow, isosceles, perp_transversal), unchanged since before m1b.
- **Em dashes in docs:** the OPTION-CHECK.md and HANDOFF.md files of 17 other topics still contain em dashes (on about 320 lines), against CLAUDE.md. They are docs only and never reach a student; a mechanical sweep would clear them. The one in `probability/option_check.py` is a regex that matches dashes in input, and should stay.

## Before deploy (laptop)

1. Pull back `satbank/topics`, `material/bluebook`, `spec/math` and `tools/math_wave.py`, **and also `satbank/check.py`** (the two shared changes above) **and `server/checks/s5.py`** (m1b, one check line). Nothing in `server/`, `web/`, `spec/rw` or `satbank/rw` was touched by this wave (an admin stats session works in server/ and web/ in tab 2).
2. Several uncommitted changes predate this wave and are not m1 work: `satbank/expr.py`, `lines_angles_and_triangles/families/triangles.py`, `nonlinear_equations_and_systems/{audit.py, families/graph.py, option_check.py}`, `nonlinear_functions/{families/quadratic.py, option_check.py}`. The snapshot was taken with them in place, so they ship with this wave unless reverted (reverting would change those templates' output against the snapshot).
3. `spec/math/m1/pre/` (about 4.8 MB), `spec/math/m1/pre_m1b/` (2.7 MB) and `spec/math/m1/pre_pin/` (2.3 MB) are copies of topic code for the reviewers' diffs; drop them before committing unless you want them kept.
4. Rebuild `server/cache/twin_supply.json` so rematches can use the new templates, then run `server/test_flow.py` and the server checks.
5. Deploy only when the user says so.

## Files

- `spec/math/m1/RUNBOOK.md`: the runbook and the run's Log.
- `spec/math/m1/briefs/`: WRITER.md, TRANSCRIBER.md, C2.md, REVIEWER.md (the agents' instructions).
- `spec/math/m1/agents.txt`: roster of the 46 agents (8 transcribers, 19 writers, 19 reviewers).
- `material/bluebook/t4.json` to `t11.json` and the merged `transcript.json`.
- `satbank/topics/<slug>/bluebook.py` in 18 topics.
- m1b: `spec/math/m1/briefs/M1B_WRITER.md`, `M1B_REVIEWER.md`, `M1B_PIN.md`; roster `spec/math/m1/agents_m1b.txt`; review copies `spec/math/m1/pre_m1b/` and `spec/math/m1/pre_pin/`; `spec/math/m1/pinned_partial.txt`.
