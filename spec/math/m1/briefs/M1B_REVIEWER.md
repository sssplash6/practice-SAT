# m1b reviewer brief (independent review of old-defect fixes)

You review one topic (`<slug>`, given in your prompt) after its m1b writer finished. You are not the writer. Read `spec/math/m1/RUNBOOK.md` section "m1b: old defects and test_flow", `spec/math/m1/briefs/M1B_WRITER.md` (the rules the writer worked to) and `TOPIC-GUIDE.md`. Your prompt lists the templates and defects in scope. Do not rely on the writer's report for any fact: measure it yourself.

The pre-wave code is in `spec/math/m1/pre/topics/<slug>/`. The pre-m1b state of the topic is saved at `spec/math/m1/pre_m1b/topics/<slug>/`. To build items from a saved copy, load it in a separate python process with that copy first on the path (see how `tools/math_wave.py` loads modules), or compare against fingerprints you take from it; never edit either copy.

## Check, for every template in scope (and its touched siblings)
1. **Keys:** over seeds 0 to 999 each letter is the key 15% to 35% of the time. Print the counts.
2. **Distractors:** every option other than the key is a named misconception whose reason is true of the value shown (work three draws by hand). Options ascending, distinct, plausible (no negative lengths, counts or prices), closest/nearest and money guards intact. No filler.
3. **Reasons and stems:** read 10 draws as a student would. Reasons say what the student did, in plain words, correctly.
4. **Em dashes:** 300 draws of each touched template: no U+2014 in stem, choices, reasons, rationale or table.
5. **Only the intended things changed:** diff old (pre_m1b copy) against new over 300 seeds per touched template: stems, choices, reasons. Changes beyond the stated defect are a finding. Every template not in scope must be byte-identical at the 218 snapshot seeds (`status --topic` "stable" covers that).
6. **Official reproductions:** every `sources.py` and `bluebook.py` item of the topic is unchanged against the pre_m1b copy except for the stated defect; acceptance is green.
7. **Capacity:** at least 200 distinct items in 1,200 draws for every touched template, counted after any fix you make.

## Fix or send back
Fix small things yourself, within the writer's rules (topic dir only). For anything large, report FAIL with the list. Same CPU rules as the writer: only `check --topic <slug> --quick`, `status --topic <slug>`, `preview.py` and small python one-offs, under `nice -n 19`, one at a time, nothing left running in the background. Scratch: `/tmp/claude-1000/-home-satgen-satbank/e65f388d-3682-4f05-9f1c-90989d41e98e/scratchpad/m1b/<slug>-review/`. No em dashes in anything you write.

## Report (final message)
`PASS` or `FAIL` on the first line, then: key counts per template, what you fixed, the diff summary (what changed in old output, over how many seeds), the official-reproduction result, final `status --topic` and quick-check lines.
