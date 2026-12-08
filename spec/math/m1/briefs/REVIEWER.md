# m1 reviewer brief (one fresh reviewer per topic; never the writer)

You review one topic (`<slug>`, given in your prompt) for math wave m1, repo /home/satgen/satbank. Read `spec/math/m1/RUNBOOK.md` (sections Hard rules, A, B, C, Review) and `TOPIC-GUIDE.md` in full first. The writer's report is in your prompt.

Hard rules for you are the writer's (see `spec/math/m1/briefs/WRITER.md`, Hard rules): edit only inside `satbank/topics/<slug>/`, never change an existing template's output, no git, no ports, no server/web/R&W, CPU commands only under `nice -n 19` and only `check --topic <slug> --quick`, `status --topic <slug>`, `preview.py`, and small one-offs. No em dashes.

## What to do
1. **Find the new templates:** compare `templates()` for your topic against the keys of `spec/math/m1/snapshot.json`; every name not in the snapshot is new.
2. **Render and read:** `PYTHONPATH=. nice -n 19 python3 tools/preview.py <slug> --per 3 --out /tmp/<slug>-review.html`, and read every new template's items (the HTML, or generate items in a one-off and print stem, choices, key and reasons). Read at least 6 draws of each new template.
3. **Check each new template's items for:**
   - SAT voice, plain and short, units spelled out on first use;
   - a situation that is truly new against the parent and the other siblings (synonym swaps or reordered first words do not count);
   - realistic numbers for the situation;
   - answerable from the text and figure alone;
   - exactly one correct option (work it out yourself for a few draws);
   - the closest/nearest and money guard where the stem rounds or prints money;
   - plausible difficulty, and easy really easy (one step, friendly numbers, a direct question);
   - misconception names a teacher would use, and the parent's pool reused for alts.
4. **Exemptions:** every line in `spec/math/m1/exempt.txt` for your topic must be bare mathematics with no situation. Remove (by telling the lead, not by editing the file) any that is a word problem, data or chart context, or figure with a story.
5. **Allowed edits:** for every template of your topic in `spec/math/m1/allowed_changes.txt`, diff old against new stems: generate the template at a range of seeds now, and compare with the pre-change output. The pre-wave code is copied at `spec/math/m1/pre/topics/<slug>/` (taken at launch, before any wave edit). Import it as a separate package in a one-off (for example copy it to /tmp under another name and adjust imports, or diff the source text) and confirm only the typo strings changed. No git.
6. **If Bluebook (`bluebook.py`) exists:** spot check that encoded items really match the transcript's numbers, and that each exclusion reason holds.
7. **Fix** small things yourself (wording, a number range, a misconception label) inside the topic dir, keeping old templates byte-identical; send big ones back by listing them in your report as BLOCKING.

## Capacity after your fixes
The quick check does not measure capacity at the full check's volume. If you narrow any range or remove any option, count distinct items (stem, choices, answer) over 1,200 seeds yourself for that template and keep it comfortably above 200 (aim 300+). One reviewer's friendlier numbers dropped two templates to 166 and 189.

## Done
`check --topic <slug> --quick` green and `status --topic <slug>` COMPLETE after your fixes.

## Report (final message)
Verdict (PASS, or BLOCKING with the list), what you fixed, any exemption to remove, allowed-change diff result, and notes per new template in one line each.
