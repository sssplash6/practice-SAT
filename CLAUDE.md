# SAT Freshman: project rules

## Buttons
- Primary action is `.pill` (amber, 42px, 10px corners; `.pill.sm` is a size down). Secondary is `.btn`, quiet is `.quiet`. Never write a new button style.
- Banned: fully rounded buttons (`border-radius: 999px` or anything 24px and up), round buttons (`50%`; an answer bubble opts out with `/* check-ui: round-ok */` in its rule) and buttons taller than 48px.
- `python3 tools/check-ui.py` checks this; run it before committing UI changes.

## Writing
- No em dashes in code, UI text, docs or commits.

## Extra detail
- Long helper text, intro lines, notes and banner text fold behind a small toggle automatically (`ui.js` fold, selectors in `FOLD_SEL`); question.js folds the Explanation card the same way. Nothing that holds a button or field folds. Open boxes are remembered. Put a new kind of info box in `FOLD_SEL`, or add `data-nofold` where text must always show (errors, live status, anything the user must read first).

## Past questions and marks
- Show a question someone already answered through `review.asked` (or `progress.served`), never `generate(template, seed)`: adding R&W items moves every old seed to another passage, and right answers then read as wrong (2026-12-30).
- Fixing a key needs nothing else: `server/remark.py` re-marks the old answers it had refused at the next start. A mark ruled right by hand goes through `progress.remark`, never a raw UPDATE.
- An `ItemError` in a math template does not drop the seed: `registry.generate` draws again, so that seed becomes another question. Before adding one, check which stored seeds on live it moves, and update `answers_snapshot.json` and `spec/math/m2/allowed_changes.txt` for that template (2026-12-30).
