# Math wave m2: every difficulty tier deep in every topic, and wording variety for every template

Lead: the satgen Claude session on the VPS (Opus 5.5, effort high), as in m1.
Asked by the user 2026-11-20: "can we get it to 1k templates", then "get it to max it can get by delegating to vps ... make the most sane choice", and "dont make that psat type of stupid mistakes".

**What "max" means here.** The official SAT sources are used up: the question bank (`material/transcripts`, `material/keys`) and Bluebook tests 4 to 11 (`material/bluebook`) are fully encoded, and there is no SAT practice test 12. The user rejected PSAT material outright ("psat is not sat"). So the bank grows only where a student would notice a real gap, never padding to reach a number:

1. **Every tier deep in every topic.** A student who asks for hard (or medium) practice in a topic should get many kinds of question, not a handful.
2. **Every template's wording varied.** The m1 variety rule now covers all 756 templates, including the 342 that m1 added.

## Done means

`SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status` prints COMPLETE (the script defaults to wave m2; its docstring says exactly what it checks). Also:
- the full `satbank check --topic` passes for every touched topic;
- `nice -n 19 .venv/bin/python server/test_flow.py` passes;
- `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python server/checks/rw_bank.py` passes.

Then write `spec/math/m2/REPORT.md`, add a line beginning `M2 COMPLETE` to the Log, remove your own entry (`w1:p5`) from `~/satbank/.wake` (leave the file as valid JSON, `{}` if empty) and launch nothing more. Leave `satgen-wake.timer` running.

Baseline on 2026-11-20 (the code live on prac.fsat.io since 2026-11-19 13:15). 756 templates, 36% easy, 33% medium and 31% hard overall. Against 30% floors:
- **hard:**
  - linear_equations_in_one_variable 21%
  - probability 21%
  - two_variable_data 23%
  - linear_equations_in_two_variables 24%
  - ratios_rates_proportions_and_units 25%
  - circles 28%
  - linear_inequalities 28%
  - one_variable_data 30% (borderline)
- **medium:**
  - area_and_volume 23%
  - evaluating_statistical_claims 23%
  - nonlinear_functions 27%
  - sample_statistics_and_margin_of_error 28%
  - systems_of_linear_equations 28%
  - linear_functions 29%

The variety count for the m1 templates is only known after step 0. Adding one tier dilutes the other two, so check all three after every addition.

## Hard rules

1. **Never change what an existing template makes.** Same as m1, and now for all 756 templates. Saved questions, notes, reports, mistake reviews, rematches and Explain re-create a question from (template, seed).
   - `status` fingerprints every template in `spec/math/m2/snapshot.json` at 218 seeds and fails on any difference.
   - New wording ships as `<name>_alt<k>`; new tiers as `<name>_easy<k>`, `<name>_med<k>`, `<name>_hard<k>`; genuinely new kinds get new names with the topic's family prefix.
   - A variant of a variant is named on the variant, e.g. `pct.of_easy1_alt1`.
   - Do not edit an existing template's frames, pools, rng calls or difficulty labels, or a helper it calls (copy the helper instead).
   - The only allowed edits are prose typo fixes, listed in `spec/math/m2/allowed_changes.txt` and diffed by the reviewer.
2. **Edit only inside `satbank/topics/<slug>/` and `spec/math/m2/`.**
   - Shared modules (`exact.py`, `expr.py`, `item.py`, `plot.py`, `figures.py`, `shapes.py`, `check.py`, `registry.py`, `topic.py`), `server/`, `web/` and `tools/` are off limits for agents.
   - If one truly needs a change, the lead decides, makes it, and records it under "Outside topic dirs" in REPORT.md.
3. **SAT material only. No PSAT, PSAT 8/9 or PSAT 10 material, and nothing else that is not the SAT.**
   - Model new questions on `material/transcripts/<slug>.json`, `material/items/<slug>/`, `material/keys` and `material/bluebook/transcript.json`, nothing else.
   - Download nothing.
4. **No git, no promote, no deploy.**
   - No requests to the live sites' local ports.
   - Do not touch `spec/rw`, `satbank/rw` or any R&W wave. The R&W 20k push is NOT approved.
5. **CPU.** The box serves the live sites on 4 cores.
   - Agents run only `satbank check --topic X --quick`, `math_wave.py status --topic X` and `tools/preview.py`.
   - Always run them with `nice -n 19 .venv/bin/python` and `SATF_EMAIL_ONLY=0 PYTHONPATH=.`, because `status` imports `server/drill.py`.
   - The full `satbank check --topic X`, the full `status`, `test_flow` and `rw_bank` are the lead's, run one at a time under `nice -n 19`.
6. **Every agent reads `TOPIC-GUIDE.md` in full first.** It holds the template contract, audits, named distractor pools, option_check, the closest/nearest guard and the capacity floor. A new template must pass all of them.
7. **What m1b established holds for every new template; `status` checks both:**
   - no em dash (U+2014) in any generated stem, choice, reason, rationale, table or figure;
   - no draw that `server/drill.py` `pinned()` skips, so practice can serve every draw. Never copy an official stem: write the bank's own wording, as `spec/math/m1/briefs/M1B_PIN.md` describes.
8. **Known and left alone:** four m1 templates where some draws are skipped as official stems, none of them never-served. Do not change them (rule 1); list them in REPORT.md.
   - nlfunc.graph_values: 22 of 60 draws
   - rtt.special_triangle_easy1: 3 of 60
   - rtt.trig_ratio_easy1: 3 of 60
   - nleq.curve_line_system_easy1: 1 of 60

## Work items

### D. Difficulty depth (topic agents)

Every topic must draw at least 30% easy, 30% medium and 30% hard (`status` weights each template equally).

- **Learn what each tier looks like first.** Before writing, read the topic's official items of that tier: `material/transcripts/<slug>.json` by tier, `material/items/<slug>/<tier>/`, and the Bluebook items of the topic.
  - **Hard on the SAT** means more steps, a less direct question, an unfamiliar representation, or one key insight. It does not mean bigger numbers, uglier arithmetic or longer text.
  - **Medium** means two steps or one translation from words or a figure.
  - **Easy** means one step, friendly numbers and a direct question.
- **Prefer a tier variant of an existing template** (`_hard<k>`, `_med<k>`, `_easy<k>`) where the official items show that skill at that tier.
  - Keep the parent's mathematics and its named misconception pool, and add the misconceptions the harder structure invites.
  - Otherwise write a new kind, modeled on an official item of that tier that no template yet covers at that tier.
- **Never relabel an existing template's difficulty** (rule 1).
- **The floor is a minimum.** A topic just above 30% does not need more; a topic well below needs enough distinct new kinds, not one template copied with new numbers.

### F. Wording variety (topic agents)

`status --topic X` lists every snapshot template with fewer than 4 openings in 60 draws whose family (itself plus its `_alt`/`_easy`/`_med`/`_hard` siblings) has fewer than 8. After step 0 this includes the m1 templates.

For each one, the m1 routes apply:
- **Exempt it** when the stem is bare mathematics with no situation. Add it to `spec/math/m2/exempt.txt` with a sample stem; m1's 82 exemptions are already there. Never exempt a word problem, a data or chart context, or a geometry figure with a story.
- **Or write `_alt<k>` siblings:**
  - same mathematics, same named wrong answers, same difficulty labels per frame;
  - genuinely different situations and sentence structures (swapping synonyms is not variety);
  - realistic numbers, units spelled out on first use, SAT voice.
- **Per new template:** its own `kind`, an audit entry, and an `option_check.py` entry when the topic has one.
- **Siblings for the new D templates too:** give them alts where a single wording would make them repetitive. This is not required by the gate, but it is what "max" means.

## Order and concurrency (20 agents at most)

0. **Lead first, before any template is edited:**
   - copy this runbook's tools: `tools/math_wave.py` (already updated from the laptop) and `spec/math/m2/` (already here);
   - run `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py snapshot spec/math/m2/snapshot.json`;
   - then run the full `status` and log the headline numbers (templates, variety failures per topic, tier failures).
1. **Launch topic writers,** one per topic with failures, most failures first; 19 topics, so up to 19 writers.
   - Briefs go in `spec/math/m2/briefs/`. Adapt m1's `briefs/WRITER.md` and `REVIEWER.md` with this runbook's rules, including rules 3 and 7.
2. **As writers finish,** launch one fresh reviewer per topic (never the writer).
3. **The lead runs** the full `satbank check --topic <slug>` and `status --topic <slug>` per reviewed topic. Both must be clean before the topic counts as done.

## Review (one fresh agent per topic, never the writer)

- **Render and read:** `PYTHONPATH=. python3 tools/preview.py <slug> --per 3 --out /tmp/<slug>.html`, then read every new template's items.
- **Check each item for:**
  - **For a new tier template, a real tier:** a hard item really is hard the SAT way, compared side by side with two official items of that tier; an easy one really is easy.
  - SAT voice.
  - A genuinely new situation (for alts).
  - Realistic numbers.
  - Answerable from the text and figure.
  - Exactly one correct option.
  - The closest/nearest and money guard.
  - Misconception names a teacher would use.
  - Answer letters spread: over 1,000 draws each letter is the key 15% to 35% of the time (m1b's rule).
- **Check the exemptions:** every one added in m2 is bare mathematics.
- **Check that nothing old changed:** confirm with `status --topic <slug>` (stable).
- **Fixes:** fix small things yourself, send big ones back to a writer.

## Every wake

1. **Check the agents:** collect results from agents that finished, relaunch agents that died, and note agents blocked by the limit.
2. **Run status sparingly:** the full `status` (nice) at most once an hour, or when a topic finishes. Log the headline numbers.
3. **Fill free slots** from the order above.
4. **At COMPLETE:** run "Done means" and stop.
5. **At the usage limit:** wait. `satgen-wake.timer` brings you back after the reset.

## REPORT.md (at the end)

- **Per topic:**
  - new templates (alt, easy, med, hard, new kind);
  - tier shares before and after;
  - variety failures before and after;
  - exemptions added.
- **Totals:** templates before and after.
- **Typo fixes:** every allowed change, if any.
- **Shared code:** anything changed outside topic dirs.
- **Known and left alone:** the four partly pinned m1 templates (rule 8).
- **Before deploy, the laptop must:**
  - pull back `satbank/topics`, `spec/math/m2` and `tools/math_wave.py`;
  - run `test_flow` and `rw_bank` on the exact deploy tree;
  - back up the database;
  - deploy only when the user says so.

  After a deploy the four workers rebuild `server/cache/twin_supply.json` for about 12 minutes.

## Log

- 2026-11-20 (laptop session, on the user's request above) wave opened; gate updated (`tools/math_wave.py`: m2 default, 30% floor per tier, `_med`/`_hard` siblings, served check); `spec/math/m2/` seeded with m1's exemptions; lead cleared and started on this runbook. PSAT material was downloaded by mistake and deleted before the wave started; none of it is on the box.
- 06:11 Lead (VPS, Opus 5.5) started step 0. tools/math_wave.py and spec/math/m2/ already on the box (math_wave.py is the only file newer than the 2026-11-19 13:15 deploy, so the tree is the live code). Pre-wave copy of satbank/topics saved at spec/math/m2/pre/topics (review only). Snapshot running.
- 06:12 Lead snapshot done: spec/math/m2/snapshot.json, 756 templates x 218 seeds (96 s). Full status started.
- 06:15 Lead full status (115 s), step 0 headline: templates 756 (snapshot 756), low-variety snapshot templates 256, exempt 82, so 83 variety failures in 15 topics: nonlinear_functions 14, linear_equations_in_two_variables 13, circles 9, nonlinear_equations_and_systems 9, right_triangles_and_trigonometry 8, linear_functions 7, lines_angles_and_triangles 5, area_and_volume 4, ratios 3, systems 3, equivalent_expressions 2, linear_inequalities 2, one_variable_data 2, percentages 1, two_variable_data 1. Tier failures 15: hard le1v 21%, probability 21%, two_variable_data 23%, le2v 24%, ratios 25%, circles 28%, linear_inequalities 28%, one_variable_data 30% (under by rounding); medium area_and_volume 23%, evaluating_statistical_claims 23%, nonlinear_functions 27%, sample_statistics 28%, systems 28%, linear_functions 29%, right_triangles 30% (under by rounding, not in the runbook baseline list). No easy failures. Every one of the 19 topics has at least one failure. Pre-existing, left alone (rule 1), for REPORT: prob.two_way.joint raises TypeError at seed 15090 (probability/values.py dec() gets places=None); its snapshot fingerprint is 'ERR TypeError', so stable holds.
- 06:15 Lead decisions: briefs spec/math/m2/briefs/WRITER.md and REVIEWER.md adapted from m1 (rules 3 and 7 included, key letters 15-35% and capacity 200 asked of writers so reviews do not bounce, 32% margin on short tiers). Launching all 19 writers now (19 + lead's reviewers stay within 20 because reviewers only start as writers finish), order by failures: nlfunc, le2v, circles, le1v, probability, nles, rtt, linear_functions, two_variable_data, area_and_volume, esc, ratios, lat, systems, sample_statistics, linear_inequalities, one_variable_data, equivalent_expressions, percentages. Roster in spec/math/m2/agents.txt.
- 06:16 Lead launched 19 topic writers (step 1), one per topic, prompts carry each topic's step 0 failures plus notes (variant-of-variant naming, rule 8 templates, tier margins). Roster spec/math/m2/agents.txt. Reviewers start as writers finish.
- 06:18 W percentages done: pct.result_of_increase exempted (single fixed frame 'The result of increasing the quantity x by p% is R', bare mathematics), no new templates; tiers unchanged easy 34.0/medium 30.5/hard 35.5; status --topic COMPLETE, quick check PASS. Reviewer launched.
- 06:19 W lat done: 5 exemptions (coordinate_similar, four_angles, parallel_cut_ratio, parallel_sum_grid, vertical_pair; bare geometry, vertical_pair's figure is two crossing lines), no new templates, tiers 35.6/32.3/32.1 unchanged; status --topic COMPLETE, quick PASS. W equivalent_expressions done: 2 exemptions (factor_unknown, growth_root; both bare, as their official items t4.m1.23, t10.m2.25, t6.m2.23), no new templates, tiers 35.2/33.0/31.8; COMPLETE, quick PASS. For REPORT (pre-existing, rule 1): eqx.growth_root keys A in 1,000 of 1,000 seeds. Reviewers launched for both.
- 06:19 W nles done: 9 exemptions (graph_off_grid, horizontal_tangent, line_x_system, radical_equation_easy1, radical_symbolic, radical_value, solutions_roman, which_count_standard, which_count_vertex; 300 draws each, no story frame), no new templates, tiers 33.9/35.5/30.6 unchanged (hard thin, noted); COMPLETE, quick PASS. Reviewer launched.
- 06:19 R percentages PASS (no new templates; exemption holds over 200 seeds, 41 stems, one fixed frame; topic dir identical to pre). Lead full check started.
- 06:20 Lead full check percentages PASS (8,700 audited, capacity 31,777+), status --topic COMPLETE. Topic DONE (1 of 19).
- 06:20 R equivalent_expressions PASS (both exemptions bare over 25 draws each, topic dir identical to pre). Lead full check started.
- 06:21 Lead full check equivalent_expressions PASS (10,800 audited, capacity 37,840+), status --topic COMPLETE. Topic DONE (2 of 19). R lat PASS (5 exemptions bare over 25 draws each, vertical_pair figure text only '1' and '2'; topic dir identical to pre). Lead full check started.
- 06:21 Lead full check lat PASS (15,900 audited, capacity 47,670+), status --topic COMPLETE. Topic DONE (3 of 19).
- 06:22 R nles PASS (9 exemptions bare over 25 draws each plus a vocabulary scan of 300 seeds; graph_off_grid figure text only ticks, O, x, y; topic dir identical to pre). Lead full check started.
- 06:23 Lead full check nles PASS (18,600 audited, capacity 59,805+), status --topic COMPLETE. Topic DONE (4 of 19).
- 06:30 W esc done: 3 new medium templates (generalize_med1 from 2.2, inference_med1 from 1.2/2.1/2.3, new kind mean_claims from 2.1/2.3), 8 situations each; tiers 38.5/23.1/38.5 -> 31.2/37.5/31.2; keys 15-35% each (mean_claims D 17.6%); capacity 952+; option_check readers and 4 injected faults added; COMPLETE, quick PASS. Reviewer launched.
- 06:32 W rtt done: 3 new medium templates (cofunction_angles_med1 grid-in, equilateral_radical_med1 grid-in with 5 story frames, ratio_to_side_alt1 with 8 situations), 7 exemptions (cofunction_expression, decimal_leg, hypotenuse_radicand, letters_expression, right_area, special_triangle_easy1, trig_ratio_easy1; rule 8 pair untouched); tiers 34.0/29.8/36.2 -> 32.0/34.0/34.0; variety 8 -> 0; ratio alt keys 23-27%; COMPLETE, quick PASS. Reviewer launched (told to check every exemption over 20+ draws).
- 06:33 W circles done: 9 exemptions (all coordinate, trig or bare figure stems), 8 new templates in families/depth.py (6 hard: arc_hard1, arc_pair_hard1, diameters_arcs_hard1, inscribed_square_hard1, axis_tangent_hard1, diameter_endpoints_hard1; 2 easy: diameter_endpoints_easy1, point_on_easy1), modelled on 3.1/3.2/3.7/3.9/3.10/1.2/2.7/t9.m1.12/t9.m2.24/t10.m1.23/t10.m2.20; tiers 33.0/38.6/28.4 -> 31.7/32.0/36.3; keys 18-30%; capacity 1,101+; COMPLETE, quick PASS. Reviewer launched.
- 06:33 W linear_functions done: 7 new (alts fee_and_rate_alt1 easy, tiered_from_total_alt1 hard, shift_constant_alt1 hard; medium x_intercept_med1 from 2.28/t9.m2.10, from_table_med1 from 2.27, context_two_points_med1 from 2.18/2.11, new kind model_change from 2.6/2.16/2.21), 4 exemptions (intercept_sum, parameter_value, quotient_table, table_shifted); tiers 38.6/28.8/32.6 -> 35.3/32.6/32.1; variety 7 -> 0; keys 15.6-28.4%; COMPLETE, quick PASS. For REPORT (pre-existing): lin.table_shifted and lin.quotient_table free draws can print CB's exact stem when the numbers match. Reviewer launched.
- 06:33 W sample_statistics done: 5 new (medium interpret_mean_med1, margin_lower_grid_med1, new kind count_interval; hard plausible_count_hard1, count_interval_hard1; from 1.1/1.3/1.4/2.2/2.3/2.4/2.7/2.8/3.4), no exemptions; tiers 41.4/27.6/31.0 -> 35.3/32.4/32.4; keys 22.6-27.5%; capacity 1,188+; COMPLETE, quick PASS. Reviewer launched.
- 06:36 W le1v done: 7 new hard templates in families/hard.py (context_solve_hard1 3.1, model_context_hard1 3.2/3.4, chunk_hard1 3.5, expression_in_terms_hard1 3.10, count_solutions_hard1 3.12, distribute_hard1 3.14, identity_constant_hard1 3.16), no alts (an alt would drop easy near 30.8%), no exemptions; tiers 37.3/41.7/21.1 -> 31.5/35.2/33.3; keys 17-31%; capacity 1,196+; COMPLETE, quick PASS. Reviewer launched (told to scrutinize distribute_hard1 as possibly hard by arithmetic only).
- 06:36 W systems done: 5 new in families/depth.py (medium graph_solution_med1 from 2.11, model_relation_med1 from 2.22/3.11/2.19, model_total_value_med1 from 2.7/1.14; easy relation_pair_easy1 from 1.8/1.12 and its alt1), 3 exemptions (all_solutions_y, graph_third_line, graph_value); tiers 31.9/28.3/39.8 -> 33.0/32.6/34.5; variety 3 -> 0; keys 22-27%; COMPLETE, quick PASS. Reviewer launched.
- 06:37 R rtt PASS after its own fixes in medium.py: truck ramp rise capped at 48 in (21 of 30 triangles kept); two ratio labels dropped where the ratio does not link the given and asked sides (about 50 of 700 MCQ draws mislabelled before, e.g. seed 93). ratio_to_side_alt1 keys 25.1/23.8/23.8/27.4, capacity 1,165; all 7 exemptions bare over 300 draws; tiers 32/34/34 confirmed real medium against 2.4/2.8/2.9 and 3.17. Lead full check started.
- 06:38 Lead full check rtt PASS (15,000 audited, capacity 43,327+), status --topic COMPLETE. Topic DONE (5 of 19). W one_variable_data done: 6 new in families/depth.py (line_read_alt1/alt2 easy, hist_mean_gap_alt1/alt2 hard, new hard kinds freq_stat_hard1 from 3.2 and table_stat_hard1 from 3.8), no exemptions; tiers 33.74/36.30/29.96 -> 33.69/31.67/34.65; variety 2 -> 0; keys 19-32%; COMPLETE, quick PASS. Reviewer launched.
- 06:38 W ratios done: 9 new in families/depth.py (alts accel_convert_alt1 hard, rate_expression_alt1 medium, coverage_equation_alt1 medium; hard rate_expression_hard1, coverage_equation_hard1; new hard kinds volume_cost, density_convert, scale_area, ratio_difference; from t7.m2.26, t9.m1.18, t9.m1.25, t9.m2.23, 1.3, 2.3, 2.5, 2.17, 2.23, 3.4, 3.5, 3.6, 3.8, 3.9), no exemptions; tiers 38.7/36.4/24.9 -> 31.5/33.8/34.8; variety 3 -> 0; keys 20-32%; capacity 666+; COMPLETE, quick PASS. Reviewer launched.
- 06:39 R esc PASS after its own fixes: mean_claims printed no population statement in 373 of 1,000 draws (off topic), now always one, plus a new true 'estimate' statement (audit, option_check and injected fault 19 added), household water 160 to 320 gal; inference_med1 minority draws now ask a two-way question as 1.2 does; generalize_med1 drivers key now 'All professional drivers in the city', restaurant 'manager'. Keys 18.8-28.4%, capacity 1,193+, tiers 31.2/37.5/31.2. Lead full check started.
- 06:39 Lead full check esc PASS (4,800 audited, capacity 15,561+), status --topic COMPLETE. Topic DONE (6 of 19). R linear_functions PASS after its own fixes in m2.py: model_change train frame printed '1 hours' in 44 of 1,200 draws (input range now 2 to 9), two slip labels reworded to teacher wording; 4 exemptions bare over 300 draws; x_intercept_med1 ruled a real medium (2.28 is CB-medium, bank encodes it under the hard parent). R circles PASS after its own fix: axis_tangent_hard1 key was the only negative square among the options in 256 of 700 MCQ draws, now always prints the other-axis radius slip (_spread gains optional must=, other 7 templates byte-identical over 300 seeds). Note for REPORT: sibling templates draw the same numbers at the same seed (seeding uses the seed alone), bank-wide. Lead full checks for both started.
- 06:41 Lead full check linear_functions PASS (15,300 audited, capacity 55,966+) and circles PASS (14,100 audited, capacity 43,796+), status --topic COMPLETE for both. Topics DONE (8 of 19). W probability done: 5 new hard (two_way.conditional_hard1 3.6/3.7, new kinds two_way.fill_then_conditional, reverse_conditional, two_way.missing_event_cell from 3.2/3.9/1.5, count_from_prob_hard1 3.4), no exemptions, the dec(places=None) bug guarded in a depth.py wrapper; tiers 37.5/41.7/20.8 -> 31.0/34.5/34.5; keys 16.5-28.3%. W nonlinear_functions done: 12 new (8 alts: build_square, exp_model_alt1, graph_read, graph_values, y_intercept_easy2, exp_constants, interpret_initial, solve_value; 4 medium: evaluate_med1 2.8, interpret_value_med1 2.5/2.11/2.24/t4.m1.16, quad_feature_med1 2.18/2.30, exp_rate_med1 2.2), 8 exemptions; tiers 36.3/27.5/36.2 -> 34.7/33.1/32.3; variety 14 -> 0. W linear_inequalities done: 8 new (5 hard: model_system_hard1 3.2, y_range_from_system_hard1 3.11, graph_shaded_hard1 t11.m2.10, interpret_hard1 3.12/3.14, whole_number_bound_hard1 3.3; 3 medium: band_formula_alt1, which_interval_alt1, model_one_var_med1), 2 exemptions (graph_shaded; consecutive_model borderline, reviewer to rule); tiers 41.5/30.5/28.0 -> 34.4/31.7/33.9. All three COMPLETE, quick PASS; reviewers launched. R sample_statistics PASS after its own fix: printed margins did not fit the printed n (0.25x to 2.5x the 95% margin, e.g. 28 of 100 with 4%); now between the 90% and 99% margin (new helpers _pct_margins, _mean_margins), every draw 0.6x to 1.4x the 95% margin as in 1.4/2.3/2.7; keys 22.4-28.2%, capacity 1,188+. Lead full check started.
- 06:41 Lead full check sample_statistics PASS (10,200 audited, capacity 36,836+), status --topic COMPLETE. Topic DONE (9 of 19).
- 06:42 W two_variable_data done: 7 new in families/m2.py (fit_equation_alt1_alt1 medium; hard fit_equation_alt1_hard1 3.2/3.6, best_model_hard1 3.5, fit_slope_hard1 3.8/3.4, nonlinear_table_hard1 2.9, interpret_slope_hard1 3.1/3.6, new kind shifted_fit t6.m2.26), no exemptions; tiers 38.5/38.5/23.1 -> 32.6/34.8/32.6; variety 1 -> 0; keys 20.6-28.6%; capacity 1,200; COMPLETE, quick PASS. Reviewer launched.
- 06:43 R systems PASS after its own fixes: relation_pair_easy1_alt1 now on its own seeded stream (it matched easy1's key at 1,000 of 1,000 seeds; now 259, chance); model_total_value_med1 cents pool gains swap_unit_mix (the 1.14 two-by-two), draws with the key as the only whole-number system refused; old em dashes removed from OPTION-CHECK.md. graph_solution_med1 rasterized (12 draws, crossing matches key, 3+ grid points per line, narrowest angle 15 degrees). Exemptions bare. Keys 22.2-26.6%. Lead full check started.
- 06:44 Lead full check systems PASS (11,100 audited, capacity 40,009+), status --topic COMPLETE. Topic DONE (10 of 19). For REPORT (pre-existing, rule 1): sys.model_relation (bare form of official 2.22, CB medium) is labelled easy.
- 06:45 R le1v PASS after its own fixes: distribute_hard1 was hard by arithmetic only (parent's steps, decimal and fractional numbers), renamed lin1.distribute_decimal and labelled medium (tiers now 31.5/37.4/31.1); context_solve_hard1's two weak distractors dropped or renamed as a real procedure error, key weights retuned (keys 23.8-25.7%); model_context_hard1 drops price x pages products of 100 or more; expression_in_terms_hard1 no '1 points', vans at most 15 seats, buses at least 24. Other six ruled hard against 3.1-3.16 side by side. Lead full check started.
- 06:45 Lead full check le1v PASS (13,500 audited, capacity 52,675+), status --topic COMPLETE. Topic DONE (11 of 19).
- 06:46 R linear_inequalities PASS after two reason-text fixes (model_system_hard1 ratio_flip quoted the wrong phrase in 'no more than' scenes; which_interval_alt1 at_threshold said 'stops' where the interval starts). Both exemptions hold (consecutive_model is a bare integer statement, as m1's greatest_value and t7.m1.23). graph_shaded_hard1 rasterized (8 draws, lattice points and dashes readable). Hard ruled real against 3.2/3.3/3.11-3.14. Keys 17.6-30.7%. Lead full check started.
- 06:47 Lead full check linear_inequalities PASS (14,100 audited, capacity 49,209+), status --topic COMPLETE. Topic DONE (12 of 19). R probability PASS after its own fixes in depth.py: conditional_hard1 half-drew the parent's medium shape (totals printed), now never prints totals (the 3.6 shape, 0 of 1,200 with totals); 8 of 10 new table intros now mention the table; '1x' printed as 'x'; count_from_prob_hard1 population change 4-20% (3.4 is about 17%). Keys 16.5-27.0%, 100% named, rounding guards verified. Lead full check started.
- 06:48 Lead full check probability PASS (8,700 audited, capacity 34,031+), status --topic COMPLETE. Topic DONE (13 of 19).
- 06:48 R ratios PASS after its own fixes in depth.py (and one option_check regex): ratio_difference relabelled medium (same two-step move as official medium 2.23; tiers now 31.5/35.8/32.7); scale_area water tower and silo also ask the way back (always keyed D before) and sizes checked for realism; density_convert fertilizer 10-30x too high, now limestone at 0.27-1.35 lb per sq yd; 'Use' added to stated approximations as t7.m2.26 prints; coverage_equation_hard1 mulch replaced by driveway sealer; '1728' comma. rate_expression_hard1 kept hard, borderline. Keys 20.3-31.0%, capacity 636+. Lead full check started.
- 06:49 Lead full check ratios PASS (14,400 audited, capacity 48,301+), status --topic COMPLETE. Topic DONE (14 of 19). R one_variable_data PASS after its own fixes in depth.py: line-plot alts drew random zigzags (least common value mid-range), peak frames now one skewed peak and ask only 'most'; freq_stat_hard1 mean-minus-median draws were findable by elimination (key smallest 58%, mean, median and difference printed side by side in 54 of 301), now 33% with two real below-key wrongs; out-of-data 'range' option dropped; wording. Keys 19.7-31.8%, capacity 734+. R nonlinear_functions PASS after 5 realism fixes (growth caps, cliff diver replaced, per-situation bases, two solve_value frames, town growth 1-6%); all 8 exemptions bare over 300 draws. Lead decision on its caveat: interpret_value_med1's falling draws duplicate the easy parent's isotope structure, so the reviewer is told to keep only the rising branch (2.5 plus a calendar-year translation as t4.m1.16). Lead full check ovd started; nlfunc waits for that fix.
- 06:50 Lead full check one_variable_data PASS (14,100 audited, capacity 52,497+), status --topic COMPLETE. Topic DONE (15 of 19).
- 06:50 R nonlinear_functions follow-up done: interpret_value_med1 rising branch only (4 situations, keys 24.1-25.9%, capacity 1,200, 0 pinned), quick PASS, status --topic COMPLETE. Lead full check started.
- 06:51 Lead full check nonlinear_functions PASS (25,200 audited, capacity 74,485+), status --topic COMPLETE. Topic DONE (16 of 19). W area_and_volume still working (waiting on its own background job); le2v writer and tvdata reviewer running.
- 06:53 W le2v done: 24 new (10 alts; 10 hard: parallel_perpendicular_hard1/hard2, which_table_hard1, intercepts_hard1, graph_combinations_hard1, interpret_coefficient_hard1, slope_two_points_hard1, model_rates_hard1, model_percent_hard1, new kind translate_intercept, from 3.1-3.22; 4 medium from 2.3/2.7/2.12/2.14/2.20), 3 exemptions (intercept_fraction_form, table_from_graph, table_symbolic_equation); tiers 41.8/33.9/24.2 -> 35.6/32.2/32.2; variety 13 -> 0; keys 21.4-30.8%; capacity 705+; COMPLETE, quick PASS. For REPORT (pre-existing): le2.interpret_constant_alt1 painter context can print '1x'; le2.graph_combinations total ask draws intercepts off labelled gridlines. Reviewer launched.
- 06:54 R two_variable_data PASS after its own fixes: fit_equation_alt1_hard1 absurd slope/intercept swap (462 of 1,000 draws) replaced by back_add (worked back the wrong way); shifted_fit had a near-twin wrong option under one gridline from the drawn line in 132 of 1,000 draws (seed 221), now refused in generator and option_check (new --prove injection, 21 ok); interpret_slope_hard1 label; nonlinear_table_hard1 'below' wording. Charts rasterized; wrongs at least 1 gridline from the line. Keys 20.6-28.6%, capacity 1,078+. Lead full check started.
- 06:58 Lead full check two_variable_data PASS (13,800 audited, capacity 51,189+), status --topic COMPLETE. Topic DONE (17 of 19).
- 07:03 R le2v PASS after its own fixes: model_percent_hard1 not hard (same question as official easy 1.34/1.12 plus one step), now le2.model_percent_med1 medium; nitrogen capped at 45%; graph_budget_equation_alt1 swapped-intercepts distractor kept a gridline away; '1 feet'/'1 hours' artifacts fixed in three templates; interpret_coefficient_hard1 price ratios capped per context; jeweler wording; OPTION-CHECK.md m2 section. Tiers now 35.6/33.7/30.7; model_rates_hard1 kept hard but borderline (strictly model plus convert; 2.4 is medium). Keys 21.4-30.8%, capacity 695+. Lead full check started.
- 07:04 Lead full check le2v PASS (19,500 audited, capacity 72,872+), status --topic COMPLETE. Lead decision: hard at 30.7% rests on model_rates_hard1, which the reviewer calls borderline (29.1% without it), and the topic started furthest short after le1v; so the le2v writer is resumed to add two more genuinely hard kinds from uncovered official hard items, and the same fresh reviewer will review just those. le2v not counted DONE until then.
- 07:05 W area_and_volume done: 19 new (4 hard alts: flux_squares, glued_prisms grid-in, prism_surface, solid_sum; 10 medium: forward_med1, inverse_med1, inverse_med2, container_percent_med1, equal_area_square_med1, convert_med1, linear_med1, new kind tri_prism_volume, area_alt1, open_box_alt1; 5 easy: forward_easy4, linear_easy1, linear_easy2, inverse_easy2, new kind prism_volume), no exemptions; tiers 34.4/22.9/42.7 -> 31.7/32.6/35.6; variety 4 -> 0; keys 16-33%; capacity 268+; COMPLETE, quick PASS. Reviewer launched.
- 07:09 W le2v follow-up done: 2 more hard in families/m2hard.py, le2.constants_to_graph and le2.graph_constant_signs (official 3.3, the one hard item with no hard coverage, asked in printable form both ways; also 3.12); keys 23.6-26.2%, capacity 1,018+; tiers 34.6/32.7/32.7 (31.2% hard even without model_rates_hard1); COMPLETE, quick PASS. Same reviewer resumed for the two.
- 07:11 R le2v follow-up PASS after one fix: graph_constant_signs segment stopped on the y-axis in 6 of 400 draws, now refused unless it crosses; both ruled hard as 3.3 read both ways and distinct kinds; keys 23.6-26.0%, capacity 982+. Lead full check started.
- 07:12 Lead full check le2v PASS (20,100 audited, capacity 75,037+), status --topic COMPLETE. Topic DONE (18 of 19). Left: area_and_volume (reviewer running).
- 07:17 R area_and_volume PASS after its own fixes: flux_squares_alt1 grass-seed frame was the parent's fertilizer frame with words swapped, replaced by lettuce plants; realistic sizes in solid_sum_alt1, glued_prisms_alt1, area_alt1, linear_med1, container_percent_med1 (per-frame percent caps), tri_prism_volume, inverse_med1, inverse_easy2; filler wrongs dropped in inverse_med1, inverse_med2, linear_easy2; '1 feet'/'1 meters' fixed; equal_area_square_med1 capacity 268 -> 357; 11 old em dashes out of OPTION-CHECK.md. container_percent_med1 and equal_area_square_med1 confirmed as CB-medium 2.4 and 2.2. Keys 15.7-33.2%. For REPORT (pre-existing, rule 1): similar.area labelled medium where CB rates 3.10/3.15/3.17 hard. Lead full check started.
- 07:17 Lead full check area_and_volume PASS (17,400 audited, capacity 51,981+), status --topic COMPLETE. Topic DONE (19 of 19). No agent running. Done means: full status started.
- 07:19 Lead full status (118 s): templates 886 (snapshot 756), low-variety snapshot templates 256, exempt 135, all checks pass, COMPLETE. test_flow started.
- 07:24 Wake (timer): no agents running, all 19 topics DONE; test_flow still running; nothing to launch.
- 07:40 Lead test_flow (nice -n 19, 20 min 41 s): exit 0, 'all good', 182 ok lines. rw_bank started.
- 07:42 Lead rw_bank (nice -n 19, 74 s): exit 0, all ok lines (10 skills, 152 types). Gathering REPORT numbers.
- 07:44 M2 COMPLETE. 19 of 19 topics reviewed by a fresh agent and passed by the lead's full check --topic; full status COMPLETE (886 templates, snapshot 756 stable, 256 low-variety, 135 exempt, every topic at 30% or more of each tier); test_flow exit 0 'all good' (182 ok); rw_bank exit 0. 130 new templates (59 hard, 50 medium, 21 easy; 39 alts, 74 tier variants, 17 new kinds), 53 exemptions, 0 typo fixes, no shared-code change. All math tiers 36.4/32.5/31.0 -> 33.5/33.4/33.1. REPORT.md written. Lead removed its own .wake entry (w1:p5; file now {}; backup in scratch). satgen-wake.timer left running. Nothing more launched.
