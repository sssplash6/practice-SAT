# m1b writer brief (old defects in named templates)

You fix old defects in one topic (`<slug>`, given in your prompt) for wave m1b, repo /home/satgen/satbank. Your prompt names the templates and the defects. Read `spec/math/m1/RUNBOOK.md` section "m1b: old defects and test_flow" (authoritative), then `TOPIC-GUIDE.md`, then the code of the named templates (families, `audit.py`, `option_check.py`, `sources.py`, `bluebook.py`).

## What may change
- Rule 1 is lifted **only for the templates named in your prompt**: their output at old seeds may change, for the stated defect only.
- Their `_alt` / `_easy` siblings (new in m1) may change with them when they share the code; fix the same defect there too.
- **Every other template must make exactly what it made before.** Run `status --topic` after every change; "stable" must stay clean. If a fix lives in a helper that an unnamed template also calls, copy the helper or add a keyword that defaults to the old behaviour.
- **Official reproductions must not change.** Before your first edit, save the fingerprint of every `sources.py` and `bluebook.py` item of your topic (stem, choices, answer, figure, table, reasons) to your scratch folder; after your edits, compare. The only allowed differences are the defect itself (for example an em dash in a reason) where the official item uses the named template. Acceptance (`check --topic --quick`) must stay green.
- Do not append to `allowed_changes.txt` yourself. Put the line you want, `<template>  user 2026-11-19: old defect fix (<what>)`, in your report; the lead appends it.

## Key position (item 3)
- Over 1,000 draws (seeds 0 to 999) each letter A to D must be the key 15% to 35% of the time. Print the counts in your report, per template and per sibling you touched.
- Do it with **named misconception distractors that land on both sides of the key**: add real misconceptions to the template's pool (each a `Mis` with a reason a student would recognise) whose values fall below and above the key, and let the rng choose which ones a draw uses, so the key's rank among the four ascending options varies. Do not shuffle the letter separately from the values: options stay ascending as the structure check requires, and every distractor stays named. No filler values.
- Keep the guards: closest/nearest, money, distinct options, plausible values (no negative lengths, counts or prices). Update `audit.py` and `option_check.py` entries to match.

## Em dashes (item 1)
- Replace U+2014 (literal or `\u2014`) with a colon, comma or parentheses, whichever reads best. Check over draws, not by grepping source: generate 300 seeds of each template you touched and confirm no stem, choice, reason, rationale or table cell contains U+2014.

## Other rules (from the m1 writer brief, still in force)
1. Edit only inside `satbank/topics/<slug>/`. Shared modules (`check.py`, `expr.py`, `item.py`, `plot.py`, `figures.py`, `registry.py`, ...) are off limits; say so in your report if you need one.
2. No git, no requests to local ports, no `server/`, `web/`, `spec/rw`, `satbank/rw`.
3. CPU: only these, under `nice -n 19`, one at a time:
   - `PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank check --topic <slug> --quick`
   - `PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status --topic <slug>`
   - `PYTHONPATH=. nice -n 19 .venv/bin/python tools/preview.py <slug> --per 3 --out <scratch>/<slug>.html`
   - small python one-offs (1,000 draws of one template is fine).
   Never the full check or the full status. Run nothing in the background, and leave no process running when you finish.
4. Capacity stays at least 200 distinct items in 1,200 draws for every template you touch: count it after any range change.
5. No em dashes anywhere you write: code, stems, comments, report.
6. Scratch: `/tmp/claude-1000/-home-satgen-satbank/e65f388d-3682-4f05-9f1c-90989d41e98e/scratchpad/m1b/<slug>/` only.

## Done
- `check --topic <slug> --quick` green, `status --topic <slug>` COMPLETE.
- Read 10 draws of each touched template as a student would (preview or print).

## Report (final message, short and factual)
- Per template: what you changed, the key counts over 1,000 draws (before and after), the new misconceptions with their reasons.
- The `allowed_changes.txt` lines you want added.
- The official-reproduction comparison result (which items differ, and why).
- Final `status --topic` output and the quick-check summary lines.
- Anything the reviewer should look at closely.
