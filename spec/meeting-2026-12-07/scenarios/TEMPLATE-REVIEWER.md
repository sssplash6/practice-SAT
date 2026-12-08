# Task 3 template reviewer brief (one fresh reviewer per topic group; never the writer)

You review the scenario siblings one template writer added (group and templates in your prompt), repo
`/home/satgen/satbank`. Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md`, `TOPIC-GUIDE.md`,
`spec/math/m2/briefs/REVIEWER.md` (its checklist applies in full), `spec/meeting-2026-12-07/scenarios/TEMPLATE-WRITER.md`
(its rules bind you too) and the pattern `satbank/topics/linear_equations_in_two_variables/families/scenario.py`.

## Do
1. **Find the new templates:** names in `satbank/serving.py` VARIANTS added for your group, and any template of the
   topic not in `spec/math/m2/snapshot.json` that is not in `spec/math/m2/REPORT.md` either.
2. **Render and read** at least 10 draws per template (`tools/preview.py <slug> --per 3 --out <scratch>/<slug>.html`
   and a one-off that prints stem, choices, key, reasons and `params["case"]` over many seeds), plus one draw per
   case with `case_id=` so every situation is seen.
3. **Check, per template** (m2 REVIEWER.md items, plus the scenario ones):
   - same mathematics, named pool and difficulty labels as the parent; the parent's shapes all made
     (`python -m satbank.serving check`);
   - the stem reads as one SAT question whatever the case: the case's sentences and the template's question fit
     together (tense, singular and plural, "each jar of honey", units in the question match the case);
   - realistic numbers after the template's own arithmetic (no "2.5 tickets", no total a stand could not take in,
     no time longer than the day);
   - exactly one correct option, answerable from the page; the closest/nearest and money guard;
   - key letters 15% to 35% over seeds 0 to 999 (MCQ); capacity 300+ in 1,200 draws; no pinned draw;
   - the case is picked by `pick(...)` with the template's wave pinned, the narrowing independent of the rng, and
     params carry `case`; the audit never reads the case;
   - option_check reads the printed text and its injected fault is caught.
4. **Gate:** `check --topic <slug> --quick` PASS and `math_wave.py status --topic <slug>` COMPLETE (stable, tiers at
   30% or more, served, no em dash).
5. **Blind solve packet** for the blind solver (BLIND-SOLVER.md):
   `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.blind --out <scratch>/blind/<group> <templates...>`
   Give the blind solver only `items.md`. When its answers come back, compare them with `key.json` and resolve every
   disagreement and every flag (fix the template, or explain why the key stands).
6. **Fix** small things yourself inside the topic dir (wording, a guard, a label, a key-spread tweak), keeping old
   templates byte-identical; list big ones as BLOCKING.

## Hard rules
As TEMPLATE-WRITER.md: no git of any kind, SAT material only, no em dash, CPU rule (topic-scoped commands only,
nice'd, one at a time), edit only your group's topic dirs, scratch only under
`/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/task3/review-<group>/`. Leave no process running.

## Report (final message)
Verdict (PASS or BLOCKING with the list); per template: draws read, cases seen, key letters, capacity, what you
fixed; blind-solve agreement before and after fixes and how each disagreement was resolved; the final status and
quick-check lines.
