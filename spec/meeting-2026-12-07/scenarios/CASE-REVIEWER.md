# Task 3 case reviewer brief (one fresh reviewer per case batch; never the writer)

You review one writer's case files (named in your prompt, e.g. `satbank/scenarios/cases/two_item_w4.py`) for the
math scenario library, repo `/home/satgen/satbank`. Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md`,
`spec/meeting-2026-12-07/scenarios/CASE-WRITER.md` (its rules bind you too), the design note
`spec/meeting-2026-12-07/notes/scenarios-design.md` (section 3) and the structure's contract
(`satbank/scenarios/structures/<structure>.py`) first. The writer's report is in your prompt.

## Do
1. `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.check --file <file>` and
   `--structure <structure>`: must end `scenarios: ok`.
2. `... -m satbank.scenarios.render --file <file>` and read **every** case: its low corner, its high corner and its
   draw, then the derived values.
3. For each case, judge:
   - **Real and believable.** Would a student, or a parent who runs that business, find any number odd? Check the
     ranges against what you know of the world (prices, speeds, sizes, counts, rates). Check the corners in
     combination: the cheapest price with the largest count, the fastest rate with the longest time. Unrealistic
     numbers were the m2 wave's most common reviewer fix (fertilizer 10 to 30 times too high, a ramp rise of
     10 feet).
   - **Units right**, including the `per` unit in the sentence; nothing typed by hand that should be `{role}`.
   - **SAT voice:** plain, short, neutral; no whimsy, no jokes, no brands, no real people, no place names, nothing
     sensitive; the setup states facts and asks nothing.
   - **Fits its structure:** the roles mean what the contract says (`price_a` is the cheaper item, `sign` matches
     the story), and the templates listed in the contract could use it.
   - **Fresh:** not a reworded copy of another case in the structure, not one of the bank's crowded scenes beyond
     the 10% cap, and not close to an official stem.
   - **The note** gives a real basis for the ranges.
4. **NEW_KINDS:** approve each only if the bounds are honest outer limits for that kind of quantity; reject one
   that is stretched to fit a case (then fix the case).
5. **Fix** small things yourself in the writer's file (a range, a word, a unit, a step, a note); keep ids, never
   delete a case another agent may already use (retire it by fixing it). Send big problems back by listing them as
   BLOCKING.

## Hard rules
As CASE-WRITER.md: no git of any kind, SAT material only, no em dash, CPU rule (only `scenarios.check`,
`scenarios.render` and small one-offs, nice'd, one at a time), edit only the files you review, scratch only under
`/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/task3/review-<wN>/`. Leave no process running.

## Report (final message)
Verdict (PASS, or BLOCKING with the list); cases read; what you fixed (case id and change); NEW_KINDS approved or
rejected; the 3 weakest cases that still pass and why; the final `check` output.
