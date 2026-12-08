# Math wave m1: wording variety, easy tier, Bluebook practice tests

Lead: the satgen Claude session on the VPS (Opus 5.5, effort high, pinned in `.claude/settings.local.json`).
Asked by the user 2026-11-19: "do math 1 and 2, bluebook practice tests".

1. **Wording variety.** Many templates reuse one sentence and only swap nouns and numbers ("A shipment contains 375 objects, of which 319 are balls..."). Add new scenarios and sentence structures.
2. **Easy tier.** Several topics draw under 30% easy, so a student asking for easy practice cannot reliably get it.
3. **Bluebook practice tests 4 to 11** (the official paper versions, 54 math questions each, 432 in all) are a new source. Where an existing template reproduces an item, encode it. Where none can, the item is a new kind of question: write a template for it.

## Done means

`PYTHONPATH=. nice -n 19 python3 tools/math_wave.py status` prints COMPLETE. The script's docstring says exactly what it checks. Then write `spec/math/m1/REPORT.md`, add a RUN COMPLETE line to the Log, run `systemctl --user stop satgen-wake.timer` and launch nothing more.

Baseline on 2026-11-19:
- 414 templates.
- 174 originals with fewer than 4 distinct openings in 60 draws.
- 11 topics under 30% easy: linear_equations_in_one_variable and nonlinear_functions 16%, right_triangles_and_trigonometry 18%, circles and nonlinear_equations_and_systems 22%, area_and_volume 23%, evaluating_statistical_claims 25%, linear_functions 26%, one_variable_data 28%, percentages and equivalent_expressions 29%.

## Hard rules

1. **Never change what an existing template makes.** Saved questions, notes, reports, mistake reviews, rematches and Explain re-create a question from (template, seed). If a template's output at an old seed changes, a student's saved question silently becomes a different question.
   - `status` fingerprints every template in `snapshot.json` at 218 seeds and fails on any difference.
   - New wording ships as new templates named `<name>_alt<k>`.
   - Easy variants are named `<name>_easy<k>`.
   - Bluebook new kinds get their own new names with the topic's family prefix.
   - Do not edit an existing template's frames, pools, rng calls or difficulty labels. Do not edit a helper it calls either: copy the helper if a sibling needs it changed.
   - The only allowed edits to existing templates are prose typo fixes, listed one per line in `spec/math/m1/allowed_changes.txt` (`<template>  <reason>`). Known: "a 8% sales tax" (should be "an 8%") and "750 ?" (stray space before ?), both in percentages. A scan for "a 8", "a 11", "a 18", "a 80" and " ?" across all templates may find more.
   - The reviewer diffs old against new stems for every allowed template and confirms only those strings changed.
2. **Edit only inside `satbank/topics/<slug>/`,** plus `material/bluebook/` and `spec/math/m1/`.
   - Shared modules (`exact.py`, `expr.py`, `item.py`, `plot.py`, `figures.py`, `shapes.py`, `check.py`, `registry.py`, `topic.py`) are off limits for agents.
   - If one truly needs a change, the lead decides, makes it, and records it under "Outside topic dirs" in REPORT.md. The stable check then shows whether it moved anything.
3. **No git, no promote, no deploy.** No requests to the live sites' local ports. Do not touch `spec/rw`, `satbank/rw` or any R&W wave. The R&W 20k push is NOT approved, so start no R&W work.
4. **CPU.** This box serves the live sites on 4 cores.
   - Agents run only `satbank check --topic X --quick`, `math_wave.py status --topic X` and `tools/preview.py`.
   - The full `satbank check --topic X` and the full `math_wave.py status` are the lead's, run one at a time under `nice -n 19`.
5. **Every agent reads `TOPIC-GUIDE.md` in full first.** It holds the template contract, audits, named distractor pools, option_check, the closest/nearest guard and the capacity floor. A new template must pass all of them like the old ones did.

## Work items

### A. Wording variety (topic agents)

`math_wave.py status --topic X` lists every original with fewer than 4 openings whose family (itself plus its `_alt`/`_easy` siblings) has fewer than 8.

For each one, choose one of two routes:

- **Exempt it** if the stem is bare mathematics with no situation, like "If 3x + 5 = 17, what is x?". The SAT's own items read that way and new wording adds nothing. Add `<template>  <reason>` to `spec/math/m1/exempt.txt`. Never exempt a word problem, a data or chart context, or a geometry figure with a story.
- **Write siblings** `<name>_alt1`, `_alt2`, and so on:
  - **Same mathematics, same named wrong answers:** reuse the parent's misconception pool, and keep the same difficulty labels per frame.
  - **Genuinely different situations and sentence structures:** science, economics, sports, travel, school, community, health, engineering, agriculture, arts and similar. Swapping synonyms or reordering the first words is not variety, and the reviewer rejects it. The 8-opening count is a floor, not the goal.
  - **Numbers that are realistic for each situation,** and units spelled out on first use.
  - **SAT voice** (TOPIC-GUIDE rule 4), plain and short.
  - **Per new template:** its own `kind` and an audit entry (the solver may be shared when the params mean the same mathematics). It must also be in `option_check.py` when the topic has one.

### B. Easy tier (topic agents)

Raise every topic to at least 30% easy draws (`status` weights each template equally).

- **What easy means:** model easy templates on the topic's official easy items, `material/transcripts/<slug>.json` (tier easy) and `material/items/<slug>/easy/`. That means one step, friendly numbers and a direct question, not a hard structure with smaller numbers.
- **Prefer real shapes:** early Bluebook module-1 questions are mostly easy, so new kinds from item C count here too.
- **Never relabel an existing template's difficulty** (rule 1).

### C. Bluebook practice tests 4 to 11

Material in `material/bluebook/`:
- `pages/t<n>-p<NN>.png`: the math pages at 150 dpi; module 1 starts at the first page.
- `t<n>-math-answers.txt`: the official answer explanations for the math modules, as text.
- The original PDFs.

**C1. Transcribe** (8 agents, one per test).
- **Read every math page image.** Write `material/bluebook/t<n>.json` with items `{"id": "t<n>.m<module>.<q>", "topic": "<one of the 19 slugs>", "format": "mcq"|"spr", "stem", "options": [printed order], "answer": "<letter, or the accepted grid-in values comma-separated>", "answer_value", "figure": "<one sentence>", "table": rows or null, "notes"}`.
- **Check every answer against the explanations text.** Transcribe exactly as printed, typos included.
- **Choose the topic from the mathematics,** using the College Board domain and skill wording the explanations use, if any.
- **Merging:** when all 8 are in, the lead merges them into `material/bluebook/transcript.json` (`{"items": [...]}`), and is the only writer of that file.

**C2. Triage and encode** (the topic agent, once the merged transcript exists).
- **Add a `satbank/topics/<slug>/bluebook.py`** with `ALL = [S("t4.m1.7", lambda r: template(r, 0, ...)), ...]` and `EXCLUDED = {id: reason}`, in the same pattern as `sources.py`.
- **Encode each item of the topic with one of three routes:**
  - with an existing template, which must reproduce the printed answer;
  - if no template can, it is a new kind: write a new template (it counts toward A and B), then encode it;
  - exclude it with a reason a person can review (for example, the item is about a printed picture that cannot be regenerated). At most 15% overall.
- **Keep Bluebook items out of the official set.** They never go into `material/keys`, `material/transcripts` or `sources.py`, so the 1,030 of 1,039 fidelity figure and the coverage check stay as they are.
- **How it is checked:** `status` checks reproduction with the same acceptance logic as `satbank check`.

## Order and concurrency (20 agents at most)

0. **Lead first:** `nice -n 19 python3 tools/math_wave.py snapshot spec/math/m1/snapshot.vps.json`, then `cmp` it against `spec/math/m1/snapshot.json` (made on the laptop under Python 3.11).
   - If they are identical, delete the .vps file.
   - If not, keep the VPS one as `snapshot.json` (this box's Python is what the agents test against) and log it.
   - This must happen before any template is edited.
1. **Launch the 8 transcribers (C1) and 12 topic writers (A+B),** smallest easy share first (the 11 slugs listed under Done means, in that order), then lines_angles_and_triangles (most variety shortfalls: 23).
2. **As slots free,** launch the remaining topic writers, then one reviewer per finished topic.
3. **After the merge,** send each topic its C2 work: resume its writer with SendMessage if it is still alive, otherwise launch a fresh one with this runbook.

## Review (one fresh agent per topic, never the writer)

- **Render and read:** `PYTHONPATH=. python3 tools/preview.py <slug> --per 3 --out /tmp/<slug>.html`, then read every new template's items.
- **Check each item for:**
  - SAT voice;
  - a situation that is truly new;
  - realistic numbers;
  - answerable from the text and figure;
  - exactly one correct option;
  - the closest/nearest and money guard;
  - plausible difficulty (easy really easy);
  - misconception names a teacher would use.
- **Check the exemptions:** every one in `exempt.txt` must be bare mathematics.
- **Check the allowed edits:** diff old against new stems for any template listed in `allowed_changes.txt`.
- **Fixes:** fix small things itself, send big ones back to a writer.
- **Then the lead runs:** `nice -n 19 python3 -m satbank check --topic <slug>` (full) and `math_wave.py status --topic <slug>`. Both must be clean before the topic counts as done.

## Every wake

1. **Check the agents:** results from agents that finished, agents that died (relaunch them), and agents blocked by the limit.
2. **Run status sparingly:** the full `status` (nice) at most once an hour, or when a topic finishes. Log the headline numbers.
3. **Fill free slots** from the order above.
4. **At COMPLETE:** run "Done means" and stop.
5. **At the usage limit:** wait. `satgen-wake.timer` brings you back after the reset.

## REPORT.md (at the end)

- **Per topic:** new templates (alt, easy, bluebook), openings and easy share before and after, the exemptions, and Bluebook encoded, new-kind and excluded counts with reasons.
- **Typo fixes:** every allowed change.
- **Shared code:** anything changed outside topic dirs.
- **Anything the laptop must do before deploy.** Known: rebuild `server/cache/twin_supply.json` so rematches can use the new templates, then run `server/test_flow.py` and the server checks. The laptop pulls `satbank/topics`, `material/bluebook`, `spec/math` and `tools/math_wave.py` back and deploys only when the user says so.


## m1b: old defects and test_flow (user, 2026-11-19 ~10:15)

The user read REPORT.md and said "fix those old defects too". So rule 1 is lifted **for the templates below only**: their output at old seeds may change. The user accepted that saved questions from these templates change. List each one in `allowed_changes.txt` as `<template>  user 2026-11-19: old defect fix (<what>)`.

1. **Em dashes:**
   - prob.subset reasons (`probability/families/simple.py`);
   - the two two-way templates (`families/twoway.py`);
   - the blood-type text in `world.py`.

   Use a colon, comma or parentheses instead. Afterwards, no generated stem, choice, reason or rationale in any topic may contain an em dash (U+2014). Check over draws, not by grepping source.
2. **nleq.curve_line_system:** the wrong-sign "read the coefficient" distractor label.
3. **Key position:** the answer letter is fixed or nearly fixed in these templates:
   - sys.two_rates
   - rr.table_constant
   - rr.pop_density
   - lat.similar_side
   - tvdata.curve_read
   - tvdata.predict_from_line
   - tvdata.fit_slope
   - tvdata.residual
   - tvdata.above_line

   Spread the keys so that over 1,000 draws each letter is the key 15% to 35% of the time. Do it with named misconception distractors that land on both sides of the key. Options stay ascending as the structure check requires, and every distractor stays named.

   The skewed new templates are optional: ovd.append_compare, the lat.shadow alts. Fix them only if it is cheap. lat.angle_possible stays as it is, since it mirrors its source.
4. **tvdata:**
   - model_type's garbled SHAPE_WHY reasons;
   - invest_compare's "always more" label;
   - series_extreme's month frame: it says "each month" while showing fewer than 12 and labels every other month.
5. **test_flow:** fix the two bank-side failures the admin session saw.
   - S3 like_drill: nleq.graph_solution gives 2 distinct stems.
   - S5 orders: a 79-template pool.

   Find the cause. Fix it on the bank side if it is a bank defect. If the check's assumption is simply outdated by the larger pool, make the smallest check change and record it in REPORT.md under Outside topic dirs.

**How:**
- **Agents:** writers plus one fresh independent reviewer per topic touched, as before. The reviewer checks the key distribution over 1,000 draws, reads the reasons, confirms there are no em dashes, and diffs old against new stems to confirm only the intended things changed.
- **Done when:**
  - full `satbank check --topic` passes for every touched topic;
  - full `math_wave.py status` says COMPLETE;
  - `nice -n 19 .venv/bin/python server/test_flow.py` passes;
  - every `server/checks/*.py` that test_flow does not already run passes.

  Use `nice` throughout.
- **Finish:**
  - add an "Old defects fixed (m1b)" section to REPORT.md;
  - log a line beginning `M1B COMPLETE`;
  - stop.
- **Limits:** no git, no deploy. Touch server/ or web/ only for item 5, and say so in REPORT.md.

## Log

- 2026-11-19 (user, from the laptop) wave opened; material, gate and runbook copied over; lead cleared and started on this runbook.
- 05:37 lead: read RUNBOOK and TOPIC-GUIDE; step 0 snapshot already made on this box (snapshot.json, Python 3.12; laptop 3.11 differed at one seed of lat.crossing_triangles), so starting at step 1.
- 05:39 lead: full status baseline on this box: 414 templates, 174 low-variety originals, 0 exempt, stable clean, 11 topics under 30% easy (as listed above), bluebook 432 of 432 not transcribed; CONTINUE (57 s under nice). Briefs written to spec/math/m1/briefs/ (WRITER.md, TRANSCRIBER.md). Launching 8 transcribers (t4..t11) and 12 writers: leq1, nonlinear_functions, right_triangles, circles, nonlinear_eq_systems, area_and_volume, eval_stat_claims, linear_functions, one_variable_data, percentages, equivalent_expressions, lines_angles_and_triangles.
- 05:39 lead: 20 agents running (8 C1, 12 writers); roster in spec/math/m1/agents.txt. Queue: two_variable_data, sample_statistics, linear_inequalities, ratios, leq2, systems, probability.
- 05:40 lead: copied the pre-wave topic code to spec/math/m1/pre/topics/ (no topic file had changed since launch) so reviewers diff allowed typo fixes without git. Briefs C2.md and REVIEWER.md added.
- 05:42 C1 t11 done: 54 items (40 mcq, 14 spr), answers all agree with the explanations; m1.18 has graph choices, 9 items read values off a figure; m2.22 (form showing the maximum) filed under nonlinear_functions. Slot goes to writer two_variable_data.
- 05:43 C1 t9 done: 54 items (40 mcq, 14 spr), no answer disagreements; picture-bound m2.6 (angles), m2.17 (dot plots, counts in figure text); m1.17, m2.22 have table options. Judgment calls: m1.1 triangle perimeter to area_and_volume, m1.26 poll scaling to sample_statistics. Slot goes to writer sample_statistics_and_margin_of_error.
- 05:43 C1 t7 done: 54 items (40 mcq, 14 spr), no answer disagreements; 7 items read off a graph or chart, m2.16 has table options. Topic calls to revisit at C2: m1.3 abs-value to nonlinear_eq_systems, m1.22 to circles, m2.13 circle area to area_and_volume, m1.19 literal solve to equivalent_expressions. Slot goes to writer linear_inequalities.
- 05:43 C1 t10 done: 54 items (40 mcq, 14 spr), no disagreements; m1.4 graph choices, m1.19 and m2.3 table choices, 7 items read off a graph; topics follow the official transcripts where t10 reuses an item. C1 t6 done: 54 items (40 mcq, 14 spr); one explanations misprint, m2.20 lists 0.219 among the accepted entries for 7/24, recorded as 0.291 with a note (kept: the misprint would accept a wrong entry); m1.2 graph choices, m1.11 table choices, ~10 picture-bound items. Slots go to writers ratios_rates_proportions_and_units and linear_equations_in_two_variables.
- 05:43 C1 t4 done: 54 items (40 mcq, 14 spr), no disagreements; 6 picture-bound (bar/line/graph reads, m2.16 angles, m2.22 system given only by graph), m2.8 table choices. C1 t5 done: 54 items (40 mcq, 14 spr), no disagreements; m1.16 stem and options are graphs, m2.19 table choices; calls to revisit: m1.5 linear vs exponential table to linear_functions, m1.19 tan(92π/3) to circles. Agents shared the scratchpad root and one t5 draft was overwritten (final file is fine); WRITER.md now gives each agent its own scratch folder. 7 of 8 tests in, all ids and option shapes validated. Slots go to writers systems_of_linear_equations and probability (queue now empty).
- 05:44 C1 t8 done: 54 items (40 mcq, 14 spr), no disagreements; calls to revisit: m1.27 to right_triangles, m2.20 to circles, m2.14 to nonlinear_eq_systems. All 8 in. Lead merged material/bluebook/transcript.json: 432 items, ids complete, every topic a known slug, option shapes valid. Per topic: nonlinear_functions 73, linear_functions 42, nonlinear_eq_systems 38, leq2 30, equivalent_expressions 29, leq1 27, systems 27, lat 20, one_variable_data 19, circles 19, right_triangles 19, area_and_volume 18, linear_inequalities 17, percentages 15, ratios 14, two_variable_data 12, probability 8, sample_statistics 5, evaluating_statistical_claims 0. Exclusion cap 64 overall; C2.md asks each topic for 10% or less and to regenerate figures where the topic already draws them. 19 writers running; C2 goes to each writer as it reports A+B.
- 05:45 W equivalent_expressions A+B done: 3 easy templates (eqx.monomial_power_easy1, eqx.match_constant_easy1, eqx.radical_form_easy1; bare expressions like the official easy items), 2 exemptions (collect_coefficient, distribute_coefficient), no typo fixes, easy 29% to ~37%, status --topic COMPLETE, quick check green. Note for REPORT: check._num reads a trailing m as metres, so the writer avoided m as a variable. Lead decision: each topic is reviewed once, after C2, so the reviewer and writer never share a dir; C2 sent to the writer.
- 05:47 W lines_angles_and_triangles A+B done: 4 alts (lat.shadow_alt1/2 easy, lat.similar_side_alt1/2 medium; shadow family 1 to 10 openings, similar_side 1 to 9), 21 exemptions (bare figure stems, as 46 of the 48 official items read), no typo fixes, easy 37.8%, COMPLETE, quick green. Reviewer to weigh the 21 exemptions. C2 sent (20 items).
- 05:48 W circles A+B done: 7 new (radius_from_circumference_alt1/2, diameter_from_area_alt1/2, sector_alt1, arc_easy1, equation_read_easy1), 5 exemptions (arc_angle, chord_angle, equation_write, exact_trig, interior), 1 typo fix (circles.degree_radian 'a 850-degree' to 'an'), easy 22% to 40%, COMPLETE, quick green. C2 sent (19 items).
- 05:50 W systems A+B done: sys.two_rates_alt1/alt2 (hard; journeys and work/flow rates; family 3 to 15 openings), sys.purchase_solve_easy1 (easy, modelled on official 1.12), 6 exemptions (bare systems and graphs), no typo fixes, easy 34.8%, COMPLETE, quick green. C2 sent (27 items).
- 05:52 W leq1 A+B done: 9 new (interpret_coefficient_alt1/2 medium; 7 easy: context_solve_easy1/2, then_value_easy1, count_solutions_easy1, identity_constant_easy1, model_context_easy1, distribute_easy1), 3 exemptions, no typo fixes, easy 16% to 35.1%, COMPLETE, quick green. Lead decision: the space before ? after a displayed equation in kit.py's for_what frame stays (official 1.11 prints it so). C2 sent (27 items).
- 05:53 W evaluating_statistical_claims done: 5 new (generalize_table_alt1, study_conclusion_supply_alt1, sampling_method_supply_alt1, sample_quality_easy1/2), no exemptions, no typo fixes, easy 25% to 38%, COMPLETE, quick green. No Bluebook items, so the topic goes straight to review; reviewer launched.
- 05:53 W area_and_volume A+B done: 8 alts (combined_area, missing_side, expression.measure, circle.convert, remaining_volume, container_percent, symbolic_volume, scaling.solid) and 5 easy (measure.forward_easy1/2/3, measure.inverse_easy1, circle.convert_easy1), 3 exemptions (coord.circle_3pt, coord.triangle_area, coord.leg_from_area), no typo fixes, easy 23% to 38.8%, COMPLETE, quick green. C2 sent (18 items).
- 05:54 W right_triangles A+B done: 10 alts (hypotenuse_grid, missing_leg_grid, sine_ratio_grid, rectangle_diagonal, equilateral_logo, two each) and 3 easy (special_triangle_easy1, trig_ratio_easy1, similar_ratio_easy1, modelled on official 1.2 to 1.4), 3 exemptions (leg_expression, special_triangle, complement_tangent), no typo fixes, easy 18% to 37%, COMPLETE, quick green. C2 sent (19 items).
- 05:54 W percentages A+B done: 5 alts (percent_table, reverse, repeated_rate, remainder_total, conclusion) and 2 easy (find_percent_easy1, of_easy1), no exemptions, typo fixes in pct.increase_decrease ('an 8%', '750 ?', '$50 ?'; writer proved the snapshot is reproduced with only those strings undone), easy 29% to 35.5%, COMPLETE, quick green. Lead decision: revert its pct.expression fix ('x > 0 ?' as official 2.3 prints), consistent with the leq1 call. C2 sent (15 items).
- 05:54 W probability A+B done: 6 alts (freq_grouped, two_way.nearest_row, two_way.percent_columns, two each), no easy needed (36%), no exemptions, typo fix prob.subset ('an 8-/11-/18-sided'), COMPLETE, quick green. Lead decision: pre-existing em dashes in old probability templates (prob.subset and twoway reasons, world.py official text) stay, outside m1 typo scope; to REPORT for the user. C2 sent (8 items).
- 05:56 R evaluating_statistical_claims PASS (reviewer fixed per-answer labels in study_conclusion_supply_alt1, a wrong population in the museum study, two wording nits). Lead full check --topic PASS (3,900 audited, capacity 12,253+) and status --topic COMPLETE. Topic DONE.
- 05:57 W nonlinear_equations_and_systems A+B done: 6 easy (radical_equation, curve_line_system, isolate_factor, factored_equation, square_equation, absolute_equation _easy1), 12 exemptions (bare equations and plain graphs), no typo fixes, easy 22% to 34%, COMPLETE. Quick check failed acceptance on official 2.10 and 3.9: their templates key every correct grid-in root ('7, 8, 13'; condition.py did so at HEAD, graph.py from an uncommitted pre-wave Nov 5 edit), and check._acceptance compared the whole string. OUTSIDE TOPIC DIRS (lead): satbank/check.py _acceptance now also accepts a multi-value spr key when every listed value is official (a wrong value still fails; original saved as spec/math/m1/pre/check.py.orig). Check-only, no template output moves. nles quick check now PASS 84/84. C2 next.
- 05:57 W leq2 A+B done: 4 alts (interpret_point, material_table, mixture_solve, model_percent), no easy needed (38%), 4 exemptions, typo fixes le2.interpret_coefficient and le2.substitute ('an 8-/11-/18-'; writer diffed 20,000 streams against pre/, only the article differs), COMPLETE, quick green. C2 sent to nles (38) and leq2 (30).
- 05:58 W linear_functions A+B done: 4 alts (affine_conversion, interpret_x_intercept, tiered_cost, unit_relation) and 5 easy (interpret_slope_easy1, interpret_constant_easy1/2, model_value_easy1/2), 4 exemptions, no typo fixes, easy 26% to 34%, COMPLETE, quick green. C2 sent (42 items).
- 05:58 W equivalent_expressions C2 done: 25 encoded (6 with existing templates, 19 with 10 new kinds in families/bluebook_kinds.py), 0 excluded, distractors 70% recreated, easy 35.2%, COMPLETE, quick green. Lead moved 4 literal-equation items (t6.m1.17, t7.m1.19, t8.m1.17, t9.m1.10) to nonlinear_equations_and_systems in transcript.json, as the official transcripts file them; nles writer told. Reviewer launched for equivalent_expressions.
- 05:59 W circles C2 done: 19 of 19 encoded (5 existing templates, 14 with 13 new kinds in families/bluebook_kinds.py), 0 excluded, 95% distractors, plus circles.radius_from_circumference_easy1 to hold easy at 33% (39 templates), COMPLETE, quick green. Reviewer launched.
- 06:00 W probability C2 done: 8 of 8 encoded (6 existing templates, 4 of them in the template's own situation with the item's numbers; new prob.two_way.marginal_alt1 easy and prob.three_groups medium), 0 excluded, 62% distractors, easy 37.5%, COMPLETE, quick green. Reviewer launched.
- 06:00 W one_variable_data A+B done: 10 alts (one per low-variety original) and 4 easy (freq_stat_easy1, new_data_set_easy1, mean_totals_easy1, unknown_value_easy1), no exemptions, typo fixes ovd.must_be_true ('classs') and ovd.sd_compare ('masse'), easy 28% to 33.8%, COMPLETE, quick green. C2 sent (19 items).
- 06:02 W area_and_volume C2 done: 18 of 18 encoded (11 existing, 7 new kinds in families/newkinds.py), 0 excluded, 56% distractors, easy 34.4%. Lead checked t7.m1.2 and t8.m2.22 against the page images (writer doubted two options): both transcribed correctly. W lines_angles_and_triangles C2 done: 20 of 20 encoded (5 existing incl. regenerated transversal figures, 13 new kinds), 0 excluded, 96% distractors, easy 35.6%. Reviewers launched for both. W sample_statistics A+B done: 12 alts, no exemptions, no typo fixes, easy 41%, COMPLETE, quick green; C2 sent (5 items).
- 06:03 W percentages C2 done: 15 of 15 encoded (10 existing, 5 with new kinds result_of_increase, growth_factor, cost_from_sale) plus pct.increase_decrease_easy1, 0 excluded, 83% distractors, easy 34.0%; pct.expression reverted (0 of 218 seeds differ). Lead removed pct.expression from allowed_changes.txt; status --topic percentages COMPLETE with it back under the stable check. Lead fixed tools/math_wave.py bluebook(): res.summary to res.stat (Result has no summary; it would crash on any failing topic), reported by two writers. Rule for ' ?' settled: after a bare number in prose it is the runbook's typo (fix); after a variable, expression or equation College Board prints the space (t8 page shows '∠N ?'), keep. W leq1 C2 done: 27 of 27 encoded (14 existing, 13 with 9 new kinds), 0 excluded, 79% distractors, easy 37.3%. W linear_inequalities A+B done: 7 alts, 3 easy, 4 exemptions, typo fix ineq.model_one_var ('an 8-/18-minute', 'at least 90 ?'), easy 37.8%, COMPLETE, quick green; C2 sent (17). Reviewers launched for percentages and leq1.
- 06:03 W two_variable_data A+B done: 13 alts (one per non-bare low-variety original), 4 exemptions (table_slope_grid, residual_grid, growth_compare, nonlinear_table), no typo fixes, easy 41%, COMPLETE, quick green; C2 sent (12).
- 06:04 R equivalent_expressions PASS (reviewer fixed a coefficient glued to a raised root index in exponent_solve, which the web renders as a power, and 'th' ordinals in radical_rescale). Lead full check --topic PASS (10,800 audited, capacity 37,840+), status --topic COMPLETE. Topic DONE. Lead scanned 40 draws of every math template for a glued index before √ (regex [0-9A-Za-z)][⁰-⁹]+√): 0 hits after the fix.
- 06:06 R probability PASS (reviewer made three realism fixes in new scenarios: league percentages, factory failure rates, shelter shares; diffed prob.subset over 11,800 draws, only the article changed). Lead full check --topic PASS (7,200 audited, capacity 28,031+), status --topic COMPLETE. Topic DONE. W nonlinear_functions A+B done: 5 alts and 9 easy, 8 exemptions, typo fixes nlfunc.exp_model and nlfunc.interpret_value (articles), easy 16% to 33.3%, COMPLETE. Its quick check failed prose on nlfunc.quad_must_be_true only: a pre-wave uncommitted edit moved the I/II list after the question, as CB prints it. OUTSIDE TOPIC DIRS (lead): satbank/check.py prose rule also accepts a stem ending in a question followed by a Roman-numeral statement list (_ROMAN_LIST); quick check now PASS. C2 sent (73). W ratios A+B done: 6 alts and 2 easy, 3 exemptions (rr.equivalent, rr.chain_unknown, rr.similar_rect), typo fix rr.unit_rate (articles), easy 37.8%, COMPLETE; C2 sent (14). W right_triangles C2 done: 19 of 19 encoded (6 existing, 12 new kinds), 0 excluded, 95% distractors, easy 34%; reviewer launched.
- 06:06 W sample_statistics C2 done: 5 of 5 encoded (3 existing, new sstat.poll_margin hard and sstat.mean_money easy), 0 excluded, 100% distractors, easy 41%; reviewer launched.
- 06:07 W systems C2 done: 26 of 27 encoded (11 existing, 15 with 9 new kinds), 1 excluded (t11.m1.18, graph choices, as official 2.3), Bluebook distractors 88%, easy 32.3%. Its status --topic crashed: tools/math_wave.py bluebook() did seen.update(mod.EXCLUDED), and a Counter adds the dict's reason strings as counts (TypeError on any topic with an exclusion). Lead fixed it to seen.update(list(mod.EXCLUDED)); status --topic systems now COMPLETE. Reviewer launched.
- 06:07 R circles PASS from the reviewer (fixed key position in arc_easy1 and radius_from_circumference_easy1, friendlier squares in the diameter_from_area alts; degree_radian diff over 40,000 seeds: only the article). Lead full check --topic FAILED capacity: diameter_from_area_alt1 189 and _alt2 166 distinct in 1,200 (floor 200), caused by the reviewer's step-10 radii; quick check does not measure this. Sent back to the reviewer; status --topic COMPLETE.
- 06:08 R area_and_volume PASS (reviewer fixed 'share a side' wording in flux_squares, an impossible-solid bound in solid_sum, fractional options on easy inverse squares). Re-situated encodings accepted; t8.m1.18 (circle radii 3n and 129n encoded as squares with k = 43) is weaker than the printed item, noted for REPORT. Lead full check --topic PASS (11,700 audited, capacity 35,649+), status --topic COMPLETE. Topic DONE. REVIEWER.md gains a capacity rule (count 1,200 seeds after narrowing a range); running reviewers told.
- 06:10 R percentages PASS (relabelled two mislabelled wrong answers, made result_of_increase's commonest slip print; pct.increase_decrease diff over 1,500 seeds: only the allowed strings; pct.expression byte-identical). Lead full check PASS (8,700 audited, capacity 31,777+), status COMPLETE. Topic DONE. R circles capacity repaired by the reviewer (315 and 325 distinct); lead full check PASS (capacity 34,461+), status COMPLETE. Topic DONE. R lines_angles_and_triangles PASS (reviewer fixed an answer-validity bug in four_angles: two key forms were reachable sums at a 45-degree given angle; option check strengthened and proven; all 21 exemptions confirmed bare). Lead full check PASS (15,900 audited, capacity 46,698+), status COMPLETE. Topic DONE. R leq1 PASS (wording and realism fixes in new templates); reviewer found the old lin1.context_solve option reader fails on its science-centre scene (pre-wave too, items correct), asked to fix the reader only.
- 06:10 Lead full check --topic leq1 PASS (11,400 audited, capacity 44,291+), status COMPLETE. Topic DONE (option-reader fix for the old template is check-only and follows).
- 06:11 R leq1 reader fix done: the old lin1.context_solve museum reader wanted an ASCII minus where the item prints a typeset one; it now accepts either (0 defects in 200 draws), template untouched, OPTION-CHECK.md corrected.
- 06:12 W two_variable_data C2 done: 11 of 12 encoded (3 existing, 6 via alts incl. 3 new alts, 2 new kinds above_line and scaled_fit), 1 excluded (t6.m1.2, graph choices), 80% distractors, easy 38.5%, COMPLETE, quick green; reviewer launched.
- 06:13 R sample_statistics PASS (reviewer restored the parent's spread on scale_count_alt1 free draws, fixed reasons and stems in subgroup_claim_alt1, margin_size_alt1, scale_group_alt1). Lead full check PASS (8,700 audited, capacity 30,939+), status COMPLETE. Topic DONE. R right_triangles PASS (dropped a 115,600 MCQ distractor, reworded a helicopter stem, fixed one label). Lead full check PASS (14,100 audited, capacity 40,517+), status COMPLETE. Topic DONE. W linear_functions C2 done: 42 of 42 encoded (13 old templates, 9 A/B templates, 20 with 12 new kinds), 0 excluded, 88% distractors, easy 39%; reviewer launched. W leq2 C2 done: 30 of 30 encoded (11 existing, 19 with 15 new templates), 0 excluded, 88% distractors, easy 41.8%; reviewer launched.
- 06:14 R systems PASS (reviewer shortened the bike race to 158 km max and the truck day to 290 miles, clarified the bakery stem, removed fillers from split_total, raised partner_equation no-solution to medium, fixed three labels; easy now 31.8%). Lead full check PASS (9,600 audited, capacity 34,989+), status COMPLETE. Topic DONE (11 of 19).
- 06:15 W one_variable_data C2 done: 19 of 19 encoded (10 existing incl. 2 wave-new easy templates extended, 9 with 6 new kinds; all chart-only items redrawn from transcribed counts), 0 excluded, 89% distractors, easy 33.7%; reviewer launched.
- 06:16 W ratios C2 done: 14 of 14 encoded (3 existing, 11 with 9 new kinds), 0 excluded, 90% distractors, easy 38.7%; reviewer launched.
- 06:18 W linear_inequalities C2: 16 of 17 encoded (4 existing, 12 with 7 new kinds incl. a drawn shaded half-plane read back by option_check), 100% distractors, easy 38.7%; t4.m2.5 excluded only because its transcript options held line breaks. Lead rewrote those options as 'a, b' (house style, noted on the item) instead of changing shared norm_text; writer asked to encode it.
- 06:19 W linear_inequalities: t4.m2.5 now encoded; 17 of 17, 0 excluded, 100% distractors, COMPLETE; reviewer launched.
- 06:20 R linear_functions PASS (reviewer fixed '1c/3' printing, a sign label, 'about' before exact tenths, courier rates up to $21 a pound; four encodings use an old template in another situation with CB's numbers, noted for REPORT). Lead full check PASS (13,200 audited, capacity 47,755+), status COMPLETE. Topic DONE (12 of 19).
- 06:23 R leq2 PASS (reviewer rebuilt graph_unit_mass's figure at official resolution with a reading-tolerance guard and page-derivable distractors, separated near-equal intercepts in graph_budget_equation, realism fixes; typo diffs over 20,358 draws: only the articles). Reviewer found a pre-wave typo 'an 1,148-square-inch' in le2.substitute (already listed); asked to fix it in that template only and rediff.
- 06:26 R leq2: 'an 1,1xx' fixed in le2.substitute only (new _spoken_article; _article kept for le2.mixture_solve), allowed line appended, rediff 486 of 20,358 draws differ, all articles. Lead full check PASS (12,300 audited, capacity 45,636+), status COMPLETE. Topic DONE (13 of 19).
- 06:28 R one_variable_data PASS (reviewer flattened dot_pair's nested SVG, which ui.css would have mis-sized on the site, fixed I/II reasons and several unrealistic frames; typo diffs over 600 seeds of 21 old templates: only 'classs' and 'masse'). Lead decision: line_read and t10.m1.1 stay in one_variable_data (percent of cars by model year read as one variable's distribution). Lead full check PASS (12,300 audited, capacity 45,299+), status COMPLETE. Topic DONE (14 of 19). Note for REPORT: append_compare's histogram shape keys 'II only' in 94% of draws.
- 06:34 R ratios PASS (reviewer fixed mixed-precision and absurd distractors in cube_density_easy1 and pop_density_easy1, bulk pricing realism, rug sizes, wording; rr.unit_rate diff over 20,000 seeds: only the article; fixed the old rr.growth_table option reader's case bug, check-only). Lead full check PASS (11,700 audited, capacity 41,161+), status COMPLETE. Topic DONE. R linear_inequalities PASS (reviewer fixed table_solution's first-bad-row reasons, two wordings, whole-dollar free prices; model_one_var diff over 12,935 items: only the articles and the '?' spaces). Lead full check PASS (11,700 audited, capacity 40,493+), status COMPLETE. Topic DONE (16 of 19). W nonlinear_functions C2 done: 69 of 73 encoded (12 existing, 57 with 22 new kinds), 4 excluded (graph or table choices), 97% distractors, easy 36.3%. t4.m2.19 failed only on a curly apostrophe; lead straightened it in transcript.json (as official 3.35, the same item, is transcribed); status --topic nonlinear_functions now COMPLETE, linear_functions still COMPLETE. Reviewer launched.
- 06:38 Lead full status (06:34, 83 s): 755 templates (snapshot 414), 174 low-variety originals, 82 exempt, stable/variety/easy all clean; only failure: t8.m2.14 in no bluebook.py. W nles C2 done: 41 of 42 encoded, t8.m2.14 left out as a topic doubt; lead kept it in nles, writer added nleq.ratio_substitution and encoded it: 42 of 42, 0 excluded, 84% distractors, easy 34%; reviewer launched. R two_variable_data PASS (reviewer fixed dots overlapping the fit line in above_line with a pixel guard and a matching option check, key-position spread in two alts, 12-month frames, tie guards, realism, American spelling; listed parent defects for REPORT). Lead full check PASS (11,700 audited, capacity 42,264+), status COMPLETE. Topic DONE (17 of 19).
- 06:39 Lead stopped the nles writer (its work accepted; it kept a background job alive after being told to stop editing) so the reviewer is the only editor. Report data gathered (scratch report_data.json).
- 06:49 R nonlinear_functions PASS (reviewer fixed a real grid-in defect in x_intercept_easy1, which keyed one of three zeros, now all three as CB does; t6.m1.15's printed date; physics realism; several printing nits; typo diffs over 3,000 seeds: only the articles). Lead full check PASS (21,600 audited, capacity 63,376+), status COMPLETE. Topic DONE (18 of 19).
- 06:52 R nles PASS (reviewer fixed two always-equal options in isolate_radical, rectangle realism, two printing nits, friendlier easy numbers; 12 exemptions confirmed bare). Lead full check PASS (18,600 audited, capacity 59,670+), status COMPLETE. Topic DONE (19 of 19). Reviewer's leftover background job stopped.
- 06:55 RUN COMPLETE. Final full status (06:43, 63 s): templates 756 (snapshot 414), low-variety originals 174, exempt 82, all checks pass, COMPLETE. All 19 topics reviewed and passed the lead's full check. Bluebook 426 encoded, 6 excluded. REPORT.md written. Lead did NOT run 'systemctl --user stop satgen-wake.timer': the timer also wakes the admin stats lead (.wake w1:p7) and restarts Herdr after a reboot. Instead the m1 lead's own entry (w1:p5) was removed from .wake, so nothing wakes this lead again; the user decides on the timer. Nothing more launched.
- 10:12 M1B start: lead read section m1b. .wake holds only w1:p5 (m1b). Plan: lead investigates item 5 (test_flow) and the all-topic em dash scan; writers for probability, nles, systems, ratios, lat, tvdata (and ovd optional), then one fresh reviewer each.
- 10:20 M1B lead: briefs M1B_WRITER.md and M1B_REVIEWER.md written; pre-m1b copy of the 7 topics saved in spec/math/m1/pre_m1b/topics (2.7 MB, review only). 7 writers launched (probability, nles, systems, ratios, lat, tvdata, ovd optional); roster agents_m1b.txt.
- 10:22 M1B item 5 diagnosed. S5 orders: check's fixed 200 shuffles predates the 79-template pool (6 never first at 200, 0 at 400); smallest check change in server/checks/s5.py: 25 shuffles per template. S3 like_drill: not a stem-count problem (graph_solution makes 399 distinct questions in 400 seeds) but P13: drill.pinned() skips draws whose stem equals an official stem, and graph_solution's three frames are CB's verbatim stems pinned by sources 1.2/1.18/1.19, so 40 of 40 draws are skipped (reproduced: forced QOTD -> 409 pool_empty). Bank defect: sent to the nles writer (random draws get own wording, sources/bluebook pass the CB frame). Lead scan: 10 templates fully pinned this way (tvdata.nonlinear_table, tvdata.best_model, sys.graph_solution, nlfunc.graph_equation, nleq.graph_solution, nleq.graph_off_grid, nleq.graph_count, lat.vertical_isosceles, lat.three_lines_triangle, lat.isosceles_cross) and 76 partly; only graph_solution is in m1b scope, the rest go to REPORT for the user. Em dash scan (120 draws, all math): 6 templates, all probability (subset, two_way conditional/grouped/marginal/joint/missing_cell); forwarded to the probability writer.
- 10:24 W probability done: 4 strings changed (subset reason, two-way complement and reverse reasons, blood-type text), 0 em dashes in 1,200 draws of all 24 templates, 14 official items differ by the dash only; 6 allowed_changes lines appended by lead. W one_variable_data done (optional): append_compare histogram keys II only 95% -> 25/21/31/23%, official t11.m2.25 byte-identical. Reviewers launched for both.
- 10:25 W systems done: sys.two_rates D 1000 -> A 231/B 242/C 263/D 264, alts 1 and 2 spread too, stems/rationales unchanged, 87 official items byte-identical; allowed line appended. Writer flagged: A-keyed draws are findable by elimination (all above-key options at or above the total); reviewer to rule. Reviewer launched.
- 10:25 W lat done: similar_side D 980 -> A 210/B 237/C 275/D 278 (alts 1 and 2 spread too), 68 official items byte-identical; shadow alts left (optional; no honest below-key misconception when the ratio is under 1). Allowed line appended; reviewer launched.
- 10:27 W nles done: curve_line_system coefficient options take the printed sign (15 mismatches in 1,000 draws -> 0; 20 seeds changed; easy1 keeps its old pool, byte-identical; permanent option_check added). graph_solution: 6 bank frames for free draws (rng call last, so only the stem changes), pinned draws 400/400 -> 0/400, no 40-char overlap with any pinned stem; 126 official items identical. Both allowed lines appended; reviewer launched.
- 10:27 Lead: forced S3 repro (QOTD = nleq.graph_solution) now passes. R probability PASS (no fixes; 0 em dashes in 7,200 draws of all 24 templates and 44 official items; only the 4 strings changed; noted older key skews in joint/subset/conditional/grouped, out of scope). Lead full check for probability started.
- 10:28 Lead full check probability PASS (7,200 audited, capacity 28,031+). Topic DONE (1 of 7).
- 10:28 R one_variable_data PASS (append_compare histogram keys 20-30% per letter, median logic verified by hand on 12 and by brute force on 452 draws, one wording fix in the need-not-move reason; other 40 templates and 68 official items byte-identical). Lead full check started.
- 10:29 Lead full check one_variable_data PASS (12,300 audited, capacity 45,299+). Topic DONE (2 of 7).
- 10:30 R systems PASS after its own fix: A-keyed two_rates draws had 0 wrong options below the total (key findable by elimination); added named hours_off (m - t, slower-leg hours subtracted unconverted), now 76% of A-keyed and all alt A-keyed draws have one; keys 250/253/254/243, alts unchanged; stems/rationales identical; allowed line replaced. Lead full check started.
- 10:30 Lead full check systems PASS (9,600 audited, capacity 35,230+). Topic DONE (3 of 7). W ratios done: table_constant D 785 -> 180/202/206/200, alt1 spread too, pop_density B 664 -> 154/174/154/182; only MCQ choices/reasons/letter change; sources 1.6 and 1.4 pass spread_keys=False, 71 official items byte-identical; pop_density_easy1 (new in m1, own code) still skewed, left. Allowed lines appended; reviewer launched.
- 10:32 R lat PASS after its own fixes (cube mistake limited to k <= 3 and the top option only, first-place weight 5/2, 'longer' reworded): similar_side 210/245/270/275, alt1 192/262/284/262, alt2 271/247/248/234; only choices/letter/reasons differ; 68 official items byte-identical; 99% named predates m1b (three_lines_point, shadow, isosceles, perp_transversal). Shadow alts left (optional): reviewer notes a below-key 'shadow read as height' exists when the ratio is over 1, but ratio-under-1 draws (about a third) stay A. Lead full check started.
- 10:32 Lead full check lat PASS (15,900 audited, capacity 47,338+). Topic DONE (4 of 7). R nles PASS (no fixes; independent coefficient parser 0 mismatches over 8,600 draws; 20 seeds changed, all coefficient-pool effects; easy1 identical; graph_solution 0/400 pinned, only the stem differs over 1,200 seeds, official stems unchanged). Noted for REPORT (pre-existing): 64/1,000 curve_line_system stems print '(x)'; 'const' option can be 0 when the line prints no constant; graph_solution free draws 971 absolute/29 parabola/0 exponential. Lead full check started.
- 10:33 Lead full check nles PASS (18,600 audited, capacity 59,694+). Topic DONE (5 of 7).
- 10:35 Lead: server/checks/rw_bank.py (the one check test_flow does not run) PASS, exit 0 (8 ok lines, about 12 CPU min). Will rerun after the last topic lands.
- 10:35 R ratios PASS (no fixes; every new reason checked against its own stem over all MCQ draws, 0 mismatches; 'dropped the final zero' sound since densities are multiples of 10; 71 official items byte-identical; pop_density_easy1 confirmed skewed A 437/B 372/C 7/D 0, untouched, for REPORT). Lead full check started.
- 10:36 Lead full check ratios PASS (11,700 audited, capacity 41,164+). Topic DONE (6 of 7). Waiting on the two_variable_data writer.
- 11:00 W two_variable_data done: helper common.spread for free draws; curve_read B 1000 -> 278/281/217/224, predict_from_line 194/199/203/214, fit_slope 200/273/288/239, residual 229/248/233/290, above_line 252/245/260/243 (alts spread too); stems/figures/keys unchanged for the key-spread templates; model_type reasons rewritten (shape_why), invest_compare always more/less labels made true, series_extreme frame names the span and labels every month (460 px). 48 of 50 official items identical; 2.5 and 3.7 differ in reasons only. 7 allowed lines appended; reviewer launched.
- 11:02 (user, from the laptop: "yes fix those 9 too") m1b scope widened: give the 9 other fully pinned templates the graph_solution treatment (own wording for free draws, rng call last so only the stem changes, sources/bluebook keep the CB frame): tvdata.nonlinear_table, tvdata.best_model, sys.graph_solution, nlfunc.graph_equation, nleq.graph_off_grid, nleq.graph_count, lat.vertical_isosceles, lat.three_lines_triangle, lat.isosceles_cross. Every one of their free draws was skipped as pinned, so no student has seen them. Allowed lines, one fresh reviewer per topic, full check, then M1B COMPLETE as before. The 76 partly pinned stay for REPORT.
- 11:10 Lead: pinned-stem scope (11:02) under way. Brief briefs/M1B_PIN.md; post-round-1 copies in spec/math/m1/pre_pin/topics for nles, systems, nonlinear_functions, lat (1.9 MB, review only). 4 pin writers launched; the tvdata pair waits until the tvdata reviewer (only editor there now) finishes. nonlinear_functions joins the touched topics (8).
- 11:11 PW systems done: sys.graph_solution 2 bank frames (rng last), pinned 0/400, only the stem differs over 1,200 seeds, 87 official items identical, capacity 1,198. Allowed line appended; pin reviewer launched.
- 11:12 PW nonlinear_functions done: nlfunc.graph_equation 2 bank frames (rng last), source 2.31 passes frame='official', pinned 0/400, only the stem differs over 1,200 seeds, 174 official items identical, capacity 982. Allowed line appended; pin reviewer launched.
- 11:12 PW nles done: graph_count and graph_off_grid (new in m1) 2 bank frames each (rng last), source 2.1 and bluebook t7.m1.11 pass frame='official', pinned 400 -> 0 of 400 each, only the stem differs over 1,200 seeds, 126 official items identical. Allowed lines appended; pin reviewer launched.
- 11:13 PW lat done: vertical_isosceles, three_lines_triangle, isosceles_cross 2 bank frames each (rng last; in_stem stems untouched), sources 3.3/3.4/3.6 pass frame='cb', pinned 400 -> 0 of 400 each, only the stem differs over 1,200 seeds, 68 official items identical. Allowed lines appended; pin reviewer launched.
- 11:13 PR systems PASS (sys.graph_solution: pinned 0/400, only the stem differs over 1,200 seeds, 261 official builds identical, 'exactly one point' always true). Lead full check started.
- 11:14 Lead full check systems PASS again after the pin fix (9,600 audited, capacity 35,223+). Systems DONE.
- 11:14 PR nonlinear_functions PASS after one wording fix ('above' -> 'shown', since wide screens put the figure in a side pane): pinned 0/400, only the stem differs, 174 official items identical, capacity 813. Lead full check started.
- 11:14 Lead full check nonlinear_functions PASS (21,600 audited, capacity 63,575+). nonlinear_functions DONE.
- 11:15 PR nles PASS (graph_count, graph_off_grid: pinned 0/400 each, only the stem differs over 1,200 seeds, 126 official items identical, frames true of 0/1/2-crossing draws and exactly-one-crossing off_grid draws). Noted for REPORT (pre-existing, out of scope): graph_count keys follow the count over fixed choices, A 535/B 27/C 438. Lead full check started.
- 11:16 Lead full check nles PASS after the pin fix (18,600 audited, capacity 59,805+). nles DONE. PR lat PASS after one wording fix (a three_lines frame said 'two angles are marked'; the figure marks three, now 'the measures of two ... are given'): pinned 0/400 each, only the stem differs over 1,200 seeds, 68 official items identical. Lead full check started.
- 11:16 Lead full check lat PASS after the pin fix (15,900 audited, capacity 47,670+). lat DONE. Left: two_variable_data (reviewer running, then its 2 pinned templates).
- 11:42 R two_variable_data PASS after its own fixes (predict_from_line other-x misreadings only where the chart shows the line; fit_slope intercept slip only when the line reaches the axis; fit_slope spacing over the drawn run; residual_alt1 as_before; option_check assertion added; predict_from_line stem capitalised, official 1.15 now 'Twelve' as CB prints; 13+6 em dashes removed from OPTION-CHECK.md and HANDOFF.md). Keys 19-31% per letter in all 11 touched templates; 47 of 50 official items identical (2.5, 3.7 reasons; 1.15 capital). Residual negative/0 options ruled fair (stems ask actual minus predicted). predict_from_line allowed line updated. pre_pin copy of tvdata saved; pin writer launched.
- 11:42 Lead stopped the tvdata reviewer's leftover background work (its review was complete) so the pin writer is the only editor there.
- 11:45 PW two_variable_data done: best_model (2 frames per context) and nonlinear_table (2 frames), rng last, sources 1.1/2.9/3.5 pass frame='official', pinned 400 -> 0 of 400 each, only the stem differs over 1,200 seeds, 50 official items identical. Allowed lines appended; pin reviewer launched.
- 11:51 PR two_variable_data PASS after one wording fix ('tables of values below' -> 'Each of the four tables', since the choices render above the stem): pinned 0/400 each, only these two stems differ over 1,200 seeds across all 39 templates, official items identical, wording asserted on every draw. Lead full check started.
- 11:53 Lead full check two_variable_data PASS (11,700 audited, capacity 42,789+). All 8 touched topics DONE. Full status started.
- 11:54 Lead full status (54 s): templates 756 (snapshot 414), low-variety originals 173, exempt 82, all checks pass, COMPLETE. Em dash rescan started.
- 11:57 Lead em dash rescan: 0 of 756 math templates over 300 draws each (stem, choices, reasons, rationale, table, figure, grid-in mistakes). test_flow started.
- 12:17 Lead test_flow run 1 (nice -n 19, ~20 min): S3 like_drill ok, S5 X2 orders ok, 164 ok lines, then exit 1 in S7 check_create_schedule: 'warm create must finish within one second' (a timing assert). Alone, S7 passes twice (create about 0.35 to 0.85 s); profile shows only server/plan.py work (allocate, day_view), no bank generation on that path. Rerunning test_flow in full.
- 12:21 Lead test_flow run 2 (nice -n 19): exit 0, 'all good', 182 ok lines (S3 like_drill and S5 X2 orders included; S7 passed). Run 1's S7 failure was the one-second timing assert, not bank-related. rw_bank rerun started.
- 12:23 M1B COMPLETE. 28 old templates fixed in 8 topics (em dashes 6, curve_line_system 1, key position 8 named plus siblings and optional append_compare, tvdata wording 3, pinned stems 10 including graph_solution for S3), each reviewed by a fresh agent and passed by the lead's full check --topic; full status COMPLETE (756 templates, 173 low-variety originals, 82 exempt); em dash scan 0 of 756 over 300 draws; test_flow exit 0 'all good' (182 ok; run 1's S7 timing flake noted); rw_bank exit 0. Outside topic dirs: server/checks/s5.py only. REPORT.md section 'Old defects fixed (m1b)' written. Lead removed its own .wake entry (w1:p5; backup in scratch). Satgen-wake.timer left running for the user. Nothing more launched.
