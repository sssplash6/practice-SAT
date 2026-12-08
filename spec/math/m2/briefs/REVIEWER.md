# m2 reviewer brief (one fresh reviewer per topic; never the writer)

You review one topic (`<slug>`, given in your prompt) for math wave m2, repo /home/satgen/satbank. Read `spec/math/m2/RUNBOOK.md` (Hard rules, D, F, Review) and `TOPIC-GUIDE.md` in full first, then `spec/math/m2/briefs/WRITER.md`. The writer's report is in your prompt.

The writer's hard rules bind you too (WRITER.md, Hard rules 1 to 10): edit only inside `satbank/topics/<slug>/`, never change an existing template's output, SAT material only (no PSAT, nothing downloaded), no git, no ports, no server/web/tools/R&W, CPU commands only under `nice -n 19` with `SATF_EMAIL_ONLY=0 PYTHONPATH=. .venv/bin/python` and only `check --topic <slug> --quick`, `status --topic <slug>`, `preview.py` and small one-offs, no em dashes, scratch in `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/m2/<slug>-review/`.

## What to do
1. **Find the new templates:** compare `templates()` for your topic against the keys of `spec/math/m2/snapshot.json`; every name not in the snapshot is new. The pre-wave code is at `spec/math/m2/pre/topics/<slug>/` (read or diff it as text; no git).
2. **Render and read:** `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/preview.py <slug> --per 3 --out <scratch>/<slug>.html`, and read every new template's items (the HTML, or a one-off printing stem, choices, key and reasons). Read at least 6 draws of each new template.
3. **Check each new template's items for:**
   - **a real tier** for a new tier template: put a hard item side by side with two official hard items of the topic (`material/transcripts/<slug>.json`, `material/items/<slug>/hard/`) and confirm it is hard the SAT way (more steps, a less direct question, an unfamiliar representation, or one key insight; not bigger numbers or longer text). An easy one is one step, friendly numbers, a direct question. A medium one is two steps or one translation;
   - SAT voice, plain and short, units spelled out on first use;
   - for alts, a situation and sentence structure truly new against the parent and the other siblings (synonym swaps do not count);
   - realistic numbers for the situation;
   - answerable from the text and figure alone;
   - exactly one correct option (work several draws out yourself);
   - the closest/nearest and money guard where the stem rounds or prints money;
   - misconception names a teacher would use, the parent's pool reused for alts;
   - **answer letters spread:** over 1,000 draws (seeds 0 to 999) each letter is the key 15% to 35% of the time, per new MCQ template. Count it yourself;
   - capacity: at least 200 distinct (stem, choices, answer) in 1,200 draws (count it after any range change you make; aim 300+);
   - modelled on SAT material only: the writer's cited official ids exist in the topic's transcript or the Bluebook transcript.
4. **Exemptions:** every line added in m2 to `spec/math/m2/exempt.txt` for your topic (lines after m1's 82, which are the first block) must be bare mathematics with no situation. Report any that is a word problem, a data or chart context, or a figure with a story; the lead removes it.
5. **Nothing old changed:** `status --topic <slug>` must show no "stable" line. If `allowed_changes.txt` lists a template of your topic, diff its old and new stems against `spec/math/m2/pre/topics/<slug>/` and confirm only the typo changed.
6. **Tier shares:** confirm in `status --topic` that easy, medium and hard are each at least 30%.
7. **Fix** small things yourself (wording, a number range, a misconception label, a key-spread tweak) inside the topic dir, keeping old templates byte-identical. Send big ones back by listing them in your report as BLOCKING (a fake tier, an alt that is a synonym swap, two correct options you cannot fix simply).

## Done
`check --topic <slug> --quick` green and `status --topic <slug>` COMPLETE after your fixes. Leave no process running.

## Report (final message)
Verdict (PASS, or BLOCKING with the list), what you fixed, any exemption to remove, letter counts and capacity per new template, the tier comparison you made (which official ids), and one line per new template.
