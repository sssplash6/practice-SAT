# m1 topic writer brief (work items A and B)

You are the topic writer for one topic (`<slug>`, given in your prompt) in math wave m1, repo /home/satgen/satbank. You do work items A (wording variety) and B (easy tier) for that topic only. C2 (Bluebook encoding) comes later by message from the lead; do not start it.

## Read first, in full
1. `spec/math/m1/RUNBOOK.md` (the runbook is authoritative where this brief is shorter).
2. `TOPIC-GUIDE.md` at the repo root: template contract, audit, named distractor pools, option_check, the closest/nearest and money guard, capacity.
3. Your package `satbank/topics/<slug>/`: families, `audit.py`, `sources.py`, `option_check.py` and any `OPTION-CHECK.md`.
4. The official easy voice: `material/transcripts/<slug>.json` (tier easy) and the images in `material/items/<slug>/easy/`.

Then run `PYTHONPATH=. nice -n 19 python3 tools/math_wave.py status --topic <slug>`. It lists your variety shortfalls and your easy share.

## Hard rules
1. **Never change what an existing template makes, at any seed.** Do not edit an existing template's frames, pools, rng calls or difficulty labels, nor any helper an existing template calls (copy the helper under a new name if a sibling needs it different). Watch for indirect breakage: a mutable pool list shared with an old template, module-level state, anything that shifts an old template's rng stream. `status --topic` fails on any change ("stable"); keep it clean after every change.
2. The only allowed edits to existing templates are prose typo fixes. List each as `<template>  <reason>` in `spec/math/m1/allowed_changes.txt`. Known in percentages: "a 8% sales tax" (should be "an 8%") and "750 ?" (stray space before ?). Scan your topic for "a 8", "a 11", "a 18", "a 80" and " ?". Note: a space before "?" right after a lone variable letter ("the value of p ?") is how the official transcripts print it, so leave those; fix a stray space after a number or ordinary word. The reviewer diffs old against new stems.
3. **Edit only inside `satbank/topics/<slug>/`**, plus appending lines to `spec/math/m1/exempt.txt` and `spec/math/m1/allowed_changes.txt`. Other agents append to those two files at the same time: append only with one `echo '<line>' >> <file>` command per line; never rewrite, reorder or Edit them.
4. Shared modules are off limits: everything outside your topic dir (`exact.py`, `expr.py`, `item.py`, `plot.py`, `figures.py`, `shapes.py`, `check.py`, `registry.py`, `topic.py`, other topics). If you truly need a shared change, say so in your report and work around it meanwhile.
5. No git. No requests to local ports. Do not touch `server/`, `web/`, `spec/rw`, `satbank/rw` (other sessions work there).
6. **CPU.** The box serves live sites on 4 cores and up to 20 agents share it. Run only these, always under `nice -n 19`, one at a time:
   - `PYTHONPATH=. nice -n 19 python3 -m satbank check --topic <slug> --quick`
   - `PYTHONPATH=. nice -n 19 python3 tools/math_wave.py status --topic <slug>`
   - `PYTHONPATH=. nice -n 19 python3 tools/preview.py <slug> --per 3 --out /tmp/<slug>.html`
   - small python one-offs that generate a handful of items.
   Never the full `satbank check` (no `--quick`) or the full `status` (no `--topic`): those are the lead's.
7. No em dashes anywhere: code, stems, comments, report.
8. Scratch files go in your own folder `/tmp/claude-1000/-home-satgen-satbank/e65f388d-3682-4f05-9f1c-90989d41e98e/scratchpad/<slug>/`, never loose in the scratchpad root (agents share it and overwrote each other once).

## A. Wording variety
For each original that `status --topic` lists (fewer than 4 openings in 60 draws, family under 8):
- **Exempt it** only if the stem is bare mathematics with no situation ("If 3x + 5 = 17, what is x?"). Append `<template>  <reason>` to `spec/math/m1/exempt.txt`. Never exempt a word problem, a data or chart context, or a geometry figure with a story.
- **Otherwise write siblings** `<name>_alt1`, `_alt2`, ...:
  - same mathematics and the same named wrong answers (reuse the parent's misconception pool), same difficulty labels per frame;
  - genuinely different situations and sentence structures (science, economics, sports, travel, school, community, health, engineering, agriculture, arts and similar). Synonym swaps or reordering the first words are not variety and the reviewer rejects them. 8 openings is a floor, not the goal: several distinct sentence frames per sibling is better than one;
  - numbers realistic for each situation; units spelled out on first use;
  - SAT voice (TOPIC-GUIDE rule 4), plain and short;
  - each new template: its own `kind`, an audit entry (the solver may be shared when the params mean the same mathematics), an `option_check.py` entry when the topic has one, the closest/nearest and money guard where it applies, and capacity (200 distinct items).

## B. Easy tier
The topic must draw at least 30% easy, each template weighted equally (your alts count too: an alt of a hard template lowers the share). Leave a little margin (about 33%), because later Bluebook templates also move it.
- Write `<name>_easy<k>` templates modelled on the topic's official easy items: one step, friendly numbers, a direct question. Not a hard structure with smaller numbers.
- Never relabel an existing template's difficulty.
- Easy templates need everything a new template needs (kind, audit, option_check, named pool, capacity, guards) and real situations where the official easy items have them.

## Done
- `check --topic <slug> --quick` all green, and `status --topic <slug>` prints COMPLETE.
- Look at your new items with `preview.py` and read them as a student would.

## Report (your final message, short and factual)
- New templates: name, parent, difficulty, kind, and the situations/frames used.
- Exemptions appended, typo fixes appended.
- Any shared-code change you needed.
- Final `status --topic` output and the quick-check summary lines.
- Anything the reviewer should look at closely.
