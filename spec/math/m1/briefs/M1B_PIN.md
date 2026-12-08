# m1b pinned-stem brief (scope added by the user at 11:02)

Read `spec/math/m1/briefs/M1B_WRITER.md` first: all its rules hold (topic dir only, CPU, no em dashes, official reproductions unchanged, report the allowed_changes line, do not append it). This brief adds the task.

## The defect
`server/drill.py` `pinned()` skips any practice draw whose stem, lowercased with whitespace collapsed, equals an official item's stem (P13: "every pool skips an official item's exact numbers and wording"). Some templates print College Board's verbatim stem in every free draw, because the numbers live only in the figure or table. Every free draw of these templates is skipped, so drills and twins can never serve them. nleq.graph_solution was fixed this way in m1b; read its `BANK_FRAMES` in `satbank/topics/nonlinear_equations_and_systems/families/graph.py` as the model.

## The fix, per template
- Free draws (no official frame or ctx pinned by the caller) take the bank's own wording: at least two frames, chosen by an rng call made **last**, after everything else is built, so the figure, table, options, reasons, rationale, params and key stay identical at every seed and only the stem changes.
- If the stem is assembled from parts, keep the parts that are not CB-verbatim; the rule is about the whole stem, but prefer wording that differs clearly.
- Each new frame asks exactly the same question in SAT voice, fits every context the template draws, and shares no run of 40 characters with any pinned stem.
- Every official reproduction (`sources.py`, `bluebook.py`, and any other caller) keeps CB's exact stem: pass the CB frame explicitly where a caller relied on the default. Fingerprint all of them before and after: identical.
- No other template changes.

## Prove it
- Over seeds 0 to 399: 0 draws whose flattened stem is in `drill._pinned()[1]`, and 0 whose (template, frozen params) is in `drill._pinned()[0]`. Use `from server import drill` with `PYTHONPATH=. SATF_EMAIL_ONLY=0` under `nice -n 19` (it only reads files; no server, no ports). Flatten as `drill._flat(stem)`.
- No 40-character window of any new frame occurs in any pinned stem.
- Old against new over 1,200 seeds: only the stem differs.
- Capacity stays at least 200 distinct in 1,200 draws.

Allowed line form: `<template>  user 2026-11-19: m1b pinned-stem fix (free draws no longer reuse CB's exact stem, which P13 skips)`.
