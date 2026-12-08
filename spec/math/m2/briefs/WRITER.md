# m2 topic writer brief (work items D and F)

You are the topic writer for one topic (`<slug>`, given in your prompt) in math wave m2, repo /home/satgen/satbank. You do work items D (difficulty depth) and F (wording variety) for that topic only. Your prompt lists the topic's current failures from the lead's step 0 status.

## Read first, in full
1. `spec/math/m2/RUNBOOK.md` (authoritative where this brief is shorter).
2. `TOPIC-GUIDE.md` at the repo root, in full: template contract, audit, named distractor pools, option_check, the closest/nearest and money guard, capacity.
3. `spec/math/m1/briefs/M1B_PIN.md` (why a stem must never equal an official stem).
4. Your package `satbank/topics/<slug>/`: families, `audit.py`, `sources.py`, `bluebook.py`, `option_check.py` and any `OPTION-CHECK.md`.
5. The official items of your topic, by tier: `material/transcripts/<slug>.json`, the images in `material/items/<slug>/<tier>/`, `material/keys/<slug>.json`, and your topic's items in `material/bluebook/transcript.json` (the ids your `bluebook.py` encodes).

Then run `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status --topic <slug>`. It lists your variety shortfalls and any tier under 30%.

## Hard rules
1. **Never change what an existing template makes, at any seed.** This covers all templates in `spec/math/m2/snapshot.json` (the 414 originals and the 342 m1 added). Do not edit an existing template's frames, pools, rng calls or difficulty labels, nor any helper an existing template calls: copy the helper under a new name. Watch for indirect breakage: a mutable pool list shared with an old template (copy it, do not append to it), module-level state, anything that shifts an old template's rng stream, a registry order an old template depends on. `status --topic` fails on any change ("stable"); run it after every batch of changes.
2. The only allowed edits to existing templates are prose typo fixes. Put the line you want, `<template>  <reason>`, in your report; the lead appends it to `spec/math/m2/allowed_changes.txt`. Expect none.
3. **Edit only inside `satbank/topics/<slug>/`**, plus appending lines to `spec/math/m2/exempt.txt`. Other agents append at the same time: append only with one `echo '<line>' >> spec/math/m2/exempt.txt` per line; never rewrite, reorder or Edit it.
4. Shared modules are off limits: everything outside your topic dir (`exact.py`, `expr.py`, `item.py`, `plot.py`, `figures.py`, `shapes.py`, `check.py`, `registry.py`, `topic.py`, `server/`, `web/`, `tools/`, other topics). If you truly need a shared change, say so in your report and work around it meanwhile.
5. **SAT material only.** Model new questions on `material/transcripts/<slug>.json`, `material/items/<slug>/`, `material/keys` and `material/bluebook/transcript.json`, nothing else. No PSAT, PSAT 8/9 or PSAT 10 material, nothing from the web, nothing from memory of other tests. Download nothing.
6. No git, no promote, no deploy, no requests to local ports. Do not touch `spec/rw`, `satbank/rw` or any R&W file.
7. **CPU.** The box serves live sites on 4 cores and up to 20 agents share it. Run only these, always under `nice -n 19`, one at a time, in the foreground:
   - `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank check --topic <slug> --quick`
   - `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status --topic <slug>`
   - `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/preview.py <slug> --per 3 --out <scratch>/<slug>.html`
   - small python one-offs (1,200 draws of one template is fine).
   Never the full `satbank check` (no `--quick`) or the full `status` (no `--topic`), `test_flow` or `rw_bank`: those are the lead's. Leave no process running when you finish.
8. No em dashes (U+2014) anywhere: code, stems, choices, reasons, rationales, tables, figures, comments, report. `status` checks generated draws.
9. **No pinned draws.** No draw of a new template may be skipped by `server/drill.py` `pinned()`: never copy an official stem, write the bank's own wording. `status --topic` reports any ("served").
10. Scratch files go in `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/m2/<slug>/` only, never loose in the scratchpad root.

## D. Difficulty depth
The topic must draw at least 30% easy, 30% medium and 30% hard, each template weighted equally (`status` does the weighting). Every new template you add moves all three shares, alts included: an alt of a hard template raises hard and dilutes the other two. Check all three after every addition and finish with a little margin (about 32% or more in each tier the runbook lists as short; never let a tier that passes drop under 30%).
- **Learn the tier first.** Read your topic's official items of the tier you are adding, side by side.
  - **Hard on the SAT** means more steps, a less direct question, an unfamiliar representation, or one key insight. It does not mean bigger numbers, uglier arithmetic or longer text.
  - **Medium** means two steps or one translation from words or a figure.
  - **Easy** means one step, friendly numbers and a direct question.
- **Prefer a tier variant** of an existing template (`<name>_hard<k>`, `_med<k>`, `_easy<k>`; a variant of a variant is named on the variant, e.g. `pct.of_easy1_hard1`) where the official items show that skill at that tier. Keep the parent's mathematics and named misconception pool, and add the misconceptions the harder structure invites.
- Otherwise write a **new kind** (a new name with the topic's family prefix), modelled on an official item of that tier that no template yet covers at that tier. Cite the official item ids you modelled on in your report.
- **Never relabel** an existing template's difficulty.
- **The floor is a minimum, not a target to pad.** A topic well below needs enough distinct new kinds of question, not one template copied with new numbers. A student who asks for hard practice in this topic should meet many kinds of question.

## F. Wording variety
For each template `status --topic` lists (fewer than 4 openings in 60 draws, family under 8):
- **Exempt it** only if the stem is bare mathematics with no situation ("If 3x + 5 = 17, what is x?"). Append `<template>  bare mathematics: "<sample stem>", no situation` to `spec/math/m2/exempt.txt`. Never exempt a word problem, a data or chart context, or a geometry figure with a story.
- **Otherwise write siblings** `<name>_alt1`, `_alt2`, ...:
  - same mathematics, the same named wrong answers (reuse the parent's misconception pool), same difficulty label per frame;
  - genuinely different situations and sentence structures (science, economics, sports, travel, school, community, health, engineering, agriculture, arts and similar). Synonym swaps or reordered first words are not variety and the reviewer rejects them. 8 family openings is a floor: several distinct sentence frames per sibling is better;
  - realistic numbers for each situation, units spelled out on first use, SAT voice (TOPIC-GUIDE rule 4), plain and short.
- Give your new D templates alts too where a single wording would make them repetitive (not gated, but it is what "max" means).

## Every new template
- Its own `kind`, an audit entry written from the mathematics (`audit.py`), an `option_check.py` entry when the topic has one, named distractors (100% where the parent manages it), the closest/nearest and money guard where it applies, capacity of at least 200 distinct items in 1,200 draws (aim 300+).
- **Key letters spread:** over 1,000 draws (seeds 0 to 999) each letter A to D is the key 15% to 35% of the time (MCQ). Get there with named misconceptions on both sides of the key, never filler values or a separate letter shuffle (options stay ascending). Print the counts in your report.
- Exactly one correct option, answerable from the text and figure alone.

## Done
- `check --topic <slug> --quick` all green, and `status --topic <slug>` prints COMPLETE.
- Read at least 6 draws of every new template as a student would (preview or a one-off print of stem, choices, key and reasons).

## Report (your final message, short and factual)
- New templates: name, parent (or "new kind"), difficulty, kind, official item ids modelled on (D), situations and frames used (F).
- Tier shares before and after; variety failures before and after.
- Exemptions appended; any allowed_changes line you want (expect none); any shared-code change you needed.
- Key letter counts per new MCQ template.
- Final `status --topic` output and the quick-check summary lines.
- Anything the reviewer should look at closely.
