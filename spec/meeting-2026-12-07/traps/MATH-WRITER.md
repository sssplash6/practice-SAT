# Task 5 math trap writer (one topic per writer)

You fix the traps of one math topic (`<slug>`, given in your prompt) for task 5 of
`spec/meeting-2026-12-07/TASKS.md` ("review the traps before launch"). Repo `/home/satgen/satbank`.

## Read first
1. `spec/meeting-2026-12-07/notes/AGENT-RULES.md` (binding), then TASKS.md.
2. `TOPIC-GUIDE.md` (named distractor pools, option_check, audit, the closest/nearest and money guard, capacity).
3. Your work list: `spec/meeting-2026-12-07/traps/math/<slug>.txt`. It comes from `tools/trap_audit_math.py` and a
   hand recheck of ONE draw per template. Treat it as a pointer, not the whole truth: check every frame and branch of
   each template, and you may find more.
4. What the student sees: `web/assets/question.js` prints `reasons[i]` under each option after answering, and reads
   it as "you <reason>" in two places. So a trap name is a short verb phrase naming the mistake that gives exactly
   the printed number ("multiplied the rate by the time instead of dividing"), never a description of the option
   ("the larger value") and never a claim that is false for that draw.
5. Your package `satbank/topics/<slug>/`.

## The two kinds of fix

### A. Trap names wrong, vague or mismatched: correct them IN PLACE
- Change only the reason strings, or the code that chooses a reason string, so that each name describes the mistake
  that really produces its printed value, in every frame. Use the seed's own values where the name quotes numbers.
- NEVER change the options, their order, the stem, the key, the figure, the table, the format, the difficulty, or any
  rng call or rng order. The baseline `spec/meeting-2026-12-07/answers_snapshot.json` guards this. After every batch:
  `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/answers_stable.py check --topic <slug>`
  must print "answers stable".
- If the printed value comes from a code slip (e.g. `a*a` where `b*b` belongs), you cannot change the value. Name the
  mistake that does give it, if one is honest; otherwise fix it with kind B (a corrected sibling).
- For every template whose names you changed, append exactly one line (one `echo` per line, never Edit the file):
  `echo '<template>  trap names corrected (meeting 2026-12-07 task 5)' >> spec/math/m2/allowed_changes.txt`
  That keeps `tools/math_wave.py status --topic <slug>` free of a "stable" line, since that gate also fingerprints
  reasons. `answers_stable.py` is the guard that the rest is unchanged.

### B. Giveaway, implausible trap pool, or key stuck on one letter: a corrected sibling that REPLACES the parent
- Write `<parent>_alt<k>` (next free k for that family) with the parent's mathematics, stems, tiers and formats.
  Keep the same named misconception pool, corrected: no key that is the only option of its kind, the midpoint of
  two options, the hub the others are x2 / /2 / sign / reciprocal of, or the middle of an evenly spaced set; no
  probability above 1, percent of a whole above 100, negative length, triangle angle of 180 or more, or non-whole
  count unless its name explains it. Options stay in ascending order.
- The key spread over seeds 0 to 999 must have each letter A to D as the key 15% to 35% of the time. Get there with
  named misconceptions on both sides of the key, never filler values or a letter shuffle. Print the counts.
- The sibling must make every (difficulty, format) the parent makes. It needs its own `kind`, an audit entry, an
  option_check entry where the topic has one, named distractors, the guard, and a capacity of at least 200 distinct
  items in 1,200 draws.
- Register it to replace the parent in serving (the parent keeps generating by template and seed for saved questions):
  `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.serving add-replaced <parent> <sibling>`
  then `... -m satbank.serving check`.
- Not every flag is real. The giveaway signals are statistical. Read 10 draws as a student would and decide: is the
  key findable without the mathematics? P_mag (an option 100 times off) is often a named place-value mistake; keep
  those. Record each decision (fixed / kept, with the reason) in your report.

## Gates for the topic (all must pass before you report)
- `tools/answers_stable.py check --topic <slug>`: answers stable.
- `python -m satbank check --topic <slug> --quick`: green.
- `tools/math_wave.py status --topic <slug>`: COMPLETE. No "stable" line other than via allowed_changes, every tier
  at 30% or more, no pinned or em-dash draw.
- `tools/trap_audit_math.py --topic <slug>`: rerun and compare with the work list; say what remains and why.
- `python -m satbank.serving check`: ok.
- Read at least 6 draws of every template you touched (stem, options, key, names) as a student would.

All Python commands: `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python ...`, one at a time, in the foreground.
Edit only inside `satbank/topics/<slug>/`, plus the `echo` appends above and the `satbank.serving add-replaced` helper.
Other agents work in other topics at the same time. A task-3 writer will add scenario siblings to your topic later,
so leave the package tidy. Scratch: `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/traps/<slug>/`.

## Report (short, factual)
- **Per template:** the names changed (old -> new, one example draw), or the sibling written plus its REPLACED line,
  key counts and capacity, or "kept" with the reason.
- **Counts:** work-list items fixed, kept as correct, still open.
- **Gates:** the final output of all five gate commands.
- **Files:** every file you changed.
