# Task 3 template writer brief (one writer per topic group, T1 to T8)

You write scenario-driven siblings of existing math templates, repo `/home/satgen/satbank`: each new template
keeps its parent's mathematics and named wrong answers and draws its situation from the scenario library
(`satbank/scenarios`), one case per seed, so one template shows dozens of situations instead of five.

## Read first, in full
1. `spec/meeting-2026-12-07/notes/AGENT-RULES.md` (binding).
2. `TOPIC-GUIDE.md` (template contract, audit, named distractor pools, option_check, the closest/nearest and money
   guard, capacity) and `spec/math/m2/RUNBOOK.md` Hard rules plus `spec/math/m2/briefs/WRITER.md` (the m2 gate).
3. `spec/meeting-2026-12-07/notes/scenarios-design.md`, `satbank/scenarios/__init__.py`, the contract of each
   structure you use (`satbank/scenarios/structures/<structure>.py`), `satbank/serving.py`.
4. **The pattern, end to end:** `satbank/topics/linear_equations_in_two_variables/families/scenario.py`
   (`le2.coefficient_gridin_alt2`), its lines in that topic's `__init__.py`, `audit.py` (`le2_coef_gridin_alt2`),
   `option_check.py` (`check_coef_gridin_alt2`, `SPR_CHECKS`, selftest fault 13) and its `serving.py` line.
5. Each parent you are given, its family's existing `_alt` siblings, and the official items it encodes.

## Your families (group in your prompt; structure in brackets; serve share 0.6 unless the lead says otherwise)

| group | topic(s) | parents |
|---|---|---|
| T1 | linear_equations_in_two_variables | le2.graph_combinations [two_item], le2.graph_budget_equation [two_item], le2.mixture_solve [ratio_mix], le2.model_percent [ratio_mix], le2.model_rates [two_item or rate], le2.graph_unit_mass [two_item], le2.interpret_coefficient [two_item], le2.rate_plus_fixed [initial_rate] |
| T2 | nonlinear_functions | nlfunc.exp_rate, nlfunc.exp_model, nlfunc.exp_reach, nlfunc.exp_period, nlfunc.interpret_value [exponential]; nlfunc.quad_feature [motion]; nlfunc.graph_context [motion or scatter] |
| T3 | linear_inequalities | ineq.model_one_var, ineq.whole_number_bound, ineq.budget_max_grid, ineq.model_two_var [budget]; ineq.band_scale [rate] |
| T4 | linear_functions, linear_equations_in_one_variable | lin.model_value, lin.graph_read, lin.interpret_slope, lin1.model_context, lin1.context_solve [initial_rate] |
| T5 | one_variable_data, probability | ovd.hist_mean_gap, ovd.new_data_set, prob.freq_grouped [data_set]; prob.two_way.joint, prob.two_way.conditional [survey] |
| T6 | two_variable_data | tvdata.interpret_slope, tvdata.fit_slope, tvdata.best_model [scatter] |
| T7 | evaluating_statistical_claims, sample_statistics_and_margin_of_error | esc.sample_quality, esc.study_conclusion_supply, esc.sampling_method_supply, esc.generalize, esc.inference, sstat.sample_percent_grid [survey] |
| T8 | ratios_rates_proportions_and_units, percentages, systems_of_linear_equations, area_and_volume | rr.rate_expression, rr.coverage_equation [rate]; pct.growth_factor [percent]; sys.relation_pair, sys.model_total_value [two_item]; context.container_percent [shape] |

If a parent truly does not fit any structure's cases, say so and skip it; do not bend the cases.

## How to write one
- **Name** `<parent>_alt<k>`, k the next free number in that family (so `math_wave.family()` and task 2's
  family-level avoid keep it with its parent). Its own `kind`, e.g. `<parent kind>_alt<k>`.
- **Same mathematics, same named wrong answers, same difficulty label per frame, same shapes.** The sibling must make
  every (difficulty, format) its parent makes (`python -m satbank.serving check` tests 18 seeds), because it serves
  in the parent's slots. If the parent mixes MCQ and grid-in, so does the sibling.
- **Situation from the library only:** `case = pick(rng, "<structure>", upto=WAVE, where=...)` with `WAVE = "s1"`;
  `where` may narrow by case fields (unit, measure, sign) but never by the rng or by a hard-coded case id. Draw
  every number with `draw(rng, case, role)`; apply the parent's rejections (ItemError) and the case's `limits`.
  Accept a `case_id=None` keyword (as the pattern does) so `satbank.scenarios.blind` can show every case.
- **Stem** = the case's text slots (`fill(case, slot, values)`) plus your own question sentence in the parent's SAT
  wording. Print every quantity through `fill`/`units.qty` (never "{n} feet" by hand). Plural agreement for
  things the case names ("of each jar of honey") comes from the case's `a_one`/`b_one`-style slots.
- **params** carry `case` (the id) and every number the audit needs; the audit maps the new kind to a solver
  written from the mathematics (reusing the parent's solver for the same mathematics is fine); it never reads the
  case.
- **option_check:** an entry that reads the printed text back, as the topic already does for the parent; for a
  grid-in, a stem reader as `check_coef_gridin_alt2` does (the asked thing names exactly one quantity and the key is
  the number the page gives for it). Add one injected fault to the selftest and see it caught.
- **Guards:** the closest/nearest and money guard where the stem rounds or prints money (`values.unambiguous` or the
  topic's own); no half-cent; no "1 feet" (units.qty handles it if you use it); no em dash.
- **Register it for serving** (one line, the helper takes a lock):
  `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.serving add-variant <parent> <sibling> 0.6`
  Task-3 writers append VARIANTS lines only, never REPLACED (that is task 5's).
- Cases are still being written in parallel (W1 to W10, `satbank/scenarios/cases/`). Write against the contract,
  not against particular cases: your template must work with the 3 worked cases now and with any case that passes
  `scenarios.check`. Its draws will change as cases land; that is expected until the lead freezes wave s1.

## The gate (all must hold when you report)
- `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank check --topic <slug> --quick`: PASS.
- `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status --topic <slug>`: COMPLETE.
  That means: no old template changed (stable), easy, medium and hard each at 30% or more of the topic
  (each template weighted equally; a sibling of an easy parent raises easy and dilutes the others, so watch all
  three and keep a margin), no draw pinned as an official stem, no em dash.
- `python <topic dir>/option_check.py --template <sibling>` clean and `--selftest` catching your fault.
- `python -m satbank.serving check`: ok.
- Per new MCQ template: key letters 15% to 35% each over seeds 0 to 999. Capacity: 300 or more distinct
  (stem, choices, answer) in 1,200 draws. At least 3 distinct cases in 40 draws today (more as cases land).
- Read at least 8 draws of each new template as a student would.

## Hard rules
- **Existing template ids and their output never change** (AGENT-RULES rule 3): do not edit an existing template's
  frames, pools, rng calls or labels, nor any helper an existing template calls (copy it). Existing `_alt`
  siblings stay as they are.
- Edit only inside your topic dirs (`satbank/topics/<slug>/`), plus `satbank/serving.py` through the helper. Never
  `satbank/scenarios/` (ask the lead), `server/`, `web/`, `tools/`, other topics, R&W.
- **No git command of any kind.** No deploy, no live ports, nothing downloaded. **SAT material only**, never PSAT.
- **No em dash** anywhere. **CPU:** only the commands above, nice'd, one at a time, in the foreground; never the
  full check or status, `test_flow` or `rw_bank`. Leave no process running.
- Scratch only under `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/task3/<group>/`.

## Report (final message, short and factual)
Per new template: name, parent, structure, kind, difficulty and formats, cases seen in 40 draws, key letter counts,
capacity; the serving line you added; tier shares before and after; the final `status --topic` and quick-check
lines; anything the reviewer should look at closely; any case a template had to refuse and why (that is feedback
for the case writers).

## Added by the lead (meeting 2026-12-07, after task 5's trap fixes)
- Task 5 has corrected many trap pools: a parent listed in `satbank/serving.py` REPLACED now serves a corrected
  sibling (`<parent>_alt<k>`). If your parent is REPLACED, build your variant's wrong answers on the CORRECTED
  sibling's pool and names (read its code), never the parent's: serving draws your variant by its share first, and
  the rest of the share goes to the corrected sibling (server/practice.py `_serve_as`). Register your VARIANTS line
  on the parent as usual.
- Trap rules from task 5 (`spec/meeting-2026-12-07/traps/MATH-WRITER.md`, kind B) bind your variants too: no key that
  is the midpoint, hub, only-of-its-kind or middle of an evenly spaced set; no implausible values; key letters 15% to
  35% each over seeds 0 to 999; every trap name a verb phrase naming the mistake that gives exactly that value.
  Check with `tools/trap_audit_math.py --template <name>`.
- Percent cases (W3) whose sign is -1 can be "share taken away" scenes (`percent.share`, e.g. the patient's part of a
  bill). If your stem says "decreased by p%", filter those cases with `where=`.
- `tools/math_wave.py status` tier floors leave out serving siblings, so a variant does not move the tier shares.
- ratio_mix: `satbank/scenarios/structures/ratio_mix.NOT_MIXES` lists 12 cases that are parts of a whole, not a batch;
  a template that speaks of mixing or a second batch filters them out with `where=`.
- motion: a few objects are caught or tipped (mo.pizzeria.dough, mo.sidewalk.juggler, mo.tipoff.referee) or fall on a
  parachute (mo.safety_drill.flare); do not ask "when does it hit the ground" of those. triangle:
  tr.soccer_league.field and tr.hospital.courtyard have two horizontal legs; do not call a leg a height there.
- Plural a_one/b_one phrases exist ("peanuts", "jelly beans"): never make a verb agree with them.
- 'time it lands' exclusions now live in satbank/scenarios/structures/motion.NO_LANDING (lead)
