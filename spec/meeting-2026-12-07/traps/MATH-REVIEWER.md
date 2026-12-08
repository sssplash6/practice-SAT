# Task 5 math trap reviewer (one fresh reviewer per topic, never its writer)

You review one topic's trap fixes (`<slug>`, given in your prompt, with the writer's report). Repo `/home/satgen/satbank`.
Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md`, `spec/meeting-2026-12-07/traps/MATH-WRITER.md` (its rules bind
you too) and the topic's work list `spec/meeting-2026-12-07/traps/math/<slug>.txt`.

## Check
1. **Every renamed trap:** for at least 6 draws per changed template, across its frames, recompute the named mistake
   yourself and confirm that it gives exactly the printed value, and that the name is a verb phrase that reads right
   after "you". Report any name still wrong or vague.
2. **Nothing a student answers changed:** run `tools/answers_stable.py check --topic <slug>` and get "answers stable".
3. **Every corrected sibling (REPLACED):**
   - same mathematics, tiers and formats as the parent;
   - exactly one correct option, with the rest checked over 10 draws worked yourself;
   - the giveaway, implausible value or letter skew is really gone over 40 draws. Rerun
     `tools/trap_audit_math.py --topic <slug>` and look at the new names;
   - key letters 15% to 35% over seeds 0 to 999 (count them);
   - capacity of at least 200 distinct items in 1,200 draws;
   - the REPLACED line exists and `python -m satbank.serving check` passes.
4. **"Kept" decisions:** read 10 draws of each and say whether you agree.
5. **Gates:** `check --topic <slug> --quick` green; `math_wave.py status --topic <slug>` COMPLETE.

Fix small things yourself (a name, a range) with the same rules. List anything bigger as BLOCKING. All Python under
`SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python`, one at a time. No git. Scratch in
`/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/traps/<slug>-review/`.

## Report
- Verdict: PASS, or BLOCKING with the list.
- What you fixed.
- Per template: one line.
- The gate outputs.
- Files changed.
