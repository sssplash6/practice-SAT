# Task 3 tuning lead: reach the owner's measured target

Repo `/home/satgen/satbank`. Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md` (binding), TASKS.md task 3 (the
owner's target), `spec/meeting-2026-12-07/notes/scenarios-design.md`, `satbank/serving.py`, and the measure
`tools/scenario_measure.py`. Read the serving code that the measure exercises: `server/practice.py` (Builder, draw,
`_serve_as`, penalty, Card features), `server/blueprint.py` (fill, Avoid, `_FamilyUses`), and `server/api_tests.py`
(`fresh_module`, `m2_avoid`).

## Target (owner, 2026-12-07), measured by `tools/scenario_measure.py` on the final tree
1. The same situation twice in one 44-question section: under 10% of sections (63% at the start).
2. The same family in the same situation with new numbers, across 5 sections: under 5% (34% at the start).
Keep the 1,000-case library. If the target cannot be reached by Tue Dec 8 18:00 Tashkent, the report gives the
numbers reached.

## Levers (use them in this order, and measure after each)
1. **Baseline.** Run the measure on today's tree and save the output. The run options are in the script.
2. **Situation-aware serving.** This is the lever that works for EVERY word-problem template, not only the ones
   with variants. Math only; R&W unchanged.
   - Within a section: a card whose situation already appears in the module (and, for module 2, in module 1)
     costs more in `practice.penalty` / `blueprint.fill`, and is skipped when an alternative exists. It is
     soft: a slot is never left empty.
   - Across sittings: the learner's Builder prefers a card whose (family, situation) the learner has not met. The
     choice is soft: other seeds or templates first, never an empty slot. Find how the Builder learns what a learner
     has seen (seen, seen_stems), and add the least it needs.
   - Put the situation labeller in one place both use, e.g. `satbank/scenarios/situation.py`: the measure's own
     heuristic, moved and imported by both. A scenario variant's situation is its case id or actor (in params).
   - Keep it cheap. Building a module must not get noticeably slower: time `fresh_module` before and after and
     report it.
3. **Share.** Raise the per-variant share in `satbank/serving.py` (it is a per-line number; the helper refuses a
   second line, so edit the existing lines with care, or add a `set-share` command to the helper) from 0.6 up to
   0.8 or 1.0, as the measure needs.
4. **More families.** If 1 to 3 are not enough, list the next word-problem families by traffic (the measure prints
   traffic), with structure mapping and assignments of about 6 to 8 parents per topic group. Then STOP and report
   the list. The lead launches more template writers; you do not write templates.

## Rules
- Existing templates stay byte-identical (`tools/answers_stable.py check`).
- `tools/m2_repeats.py --n 10` must still exit 0.
- `tools/grading_sim.py --quick` must still pass. It does not depend on selection, but check it anyway.
- Do not run `test_flow` or `rw_bank`; the lead does.
- Template writers are adding variants in topic dirs at the same time. Do not edit topic packages.
- Other agents may edit the server files you touch: re-read before each edit and keep each change small and
  commented ("meeting 2026-12-07 task 3").

## Report
- The measure's numbers after each lever: (1) and (2) above, plus the module-level figures.
- What you changed, and why.
- Timings.
- Files changed.
- The next-families list, if needed.
