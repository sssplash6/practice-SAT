# Meeting 2026-12-07: tasks for satgen

Source: the owner's "Meeting Notes - Dec 7" (PDF on the laptop). Assigned 2026-12-07 from the laptop.

## Deadline

From the notes, verbatim:
- "The SAT platform will launch right after the Valera meeting on Wed Dec 9, with question and grading fixes visible by then."
- "All fixes should be visible by the Valera meeting; about two days of work remain."
- Valera meeting: Wed Dec 9, 11:00 Tashkent.

So the launch tasks (1 to 5) must be staged and tested here by **Tue Dec 8, 18:00 Tashkent**, leaving the laptop time to pull, retest, back up and deploy before Wed 11:00. If something will not make it, say so early in STATUS.md instead of rushing it.

## Rules (unchanged)

- Stage only. Never deploy, never touch prod. The laptop pulls, retests and deploys.
- SAT material only, never PSAT (NMSQT, 10, 8/9) or other non-SAT sources.
- Existing template ids and their answers do not change.
- No em dashes anywhere. UI follows CLAUDE.md (`.pill` / `.btn` / `.quiet`, `python3 tools/check-ui.py`).
- Run `test_flow.py` and `rw_bank.py` (and check-ui.py for UI work) on the final tree before reporting.
- This tree is shared with the other chat (tab "admin") and may hold earlier staged work (math m2 wording siblings, admin rights). Revert nothing that is not yours. For every task, list the files you changed.
- No agent limit (owner, 2026-12-07): run as many sub-agents in parallel as the work needs.
- Measure first. The notes say what was felt, not what is wrong: find the cause and report it before fixing.

## Tasks, in priority order

### 1. Grading (launch, top priority)
Notes, verbatim: "Grading is a major problem on the platform." "Test grading with simulated attempts on Bluebook tests, varying mistakes per section." Action item: "run grading simulations with varied mistakes per section".

- Build a runnable simulator that pushes simulated sittings through our real scoring path (`server/scoring.py`, `server/estimate.py`, module-2 routing), varying the number of mistakes, which module, and which difficulty, per section (R&W and Math).
- **Get the Bluebook practice tests with answers from the web yourself** (update from the owner, 2026-12-07): download every official College Board digital SAT practice test you can find, with its answers and its official scoring guide or score conversion, from College Board's own site (satsuite.collegeboard.org). SAT only, never PSAT. Save them under `material/bluebook/` next to the tests 4 to 11 already there, and list in STATUS.md what you got and from which URL.
- Run the simulations on those tests: the same pattern of mistakes per section scored by the official conversion and by our grading. Report where we disagree and why.
- **Never rebuild a score conversion from memory.** Use only the official numbers you downloaded. If a test has no official conversion, say so and leave it out of the comparison.
- Report where we disagree with official scoring and why, fix it, rerun. Leave the simulator as a check the laptop can run.

### 2. Module 1 questions in module 2 (launch)
Notes, verbatim: "Math questions mostly change only numbers; module 1 questions reappear in module 2."

Laptop record (2026-11-05): module 2 was reusing about 9 to 12 of module 1's 22 math templates; the fix passes module 1's templates as `avoid` through `fill` / `module` / `fresh_module` / `twin_slots`, measured 10.2 -> 0.3 per paper and 12.2 -> 0.0 per fresh build. Exact (template, seed) repeats were about 0.

- Measure again on every path that builds a module 2 (papers, fresh mocks, full SAT, anything the fix missed).
- Check whether "the same question" is really a different template or sibling with the same look (same stem, numbers changed). If so, avoid by family or look, not only template id.
- Fix so a sitting never shows a module-1 question again in module 2.

### 3. Math scenario diversity, about 1,000 cases (launch)
Notes, verbatim: "Diversify math questions with about 1,000 scenario cases (farmer, seller, retailer)." Action item: "diversify math questions with ~1,000 scenario cases before launch".

- Word-problem templates should read as different situations, not only new numbers: a library of about 1,000 real-world scenario cases the templates draw from.
- Units and number ranges must stay realistic per scenario.
- Same writer, reviewer and blind-check discipline as the math waves.
- Target (owner, 2026-12-07), measured with `tools/scenario_measure.py` on the final tree: same situation twice in one 44-question section under 10% (was 63%); same family in the same situation with new numbers across 5 sections under 5% (was 34%). Keep the 1,000 cases. If 30 families do not reach the target, give scenario variants to more word-problem families (highest traffic first) and/or raise how often a variant replaces its parent, until it does. If it cannot be reached by the deadline, report the numbers you reached.

### 4. Grammar diversity (launch)
Action item, verbatim: "improve grammar question diversity before launch".

- Measure repetition in the Standard English Conventions items first (sentence frames, topics, rule tested, blank position, distractor patterns), then fix the worst.

### 5. Review the traps (launch)
Action item, verbatim: "review the traps before launch".

- Traps are the wrong answers and the trap names a student sees after falling for one (each item's `distractors` field; feature-ideas B9).
- Audit across math and R&W: wrong labels, traps that give the answer away or make it findable by elimination, implausible traps, names that do not match the wrong answer. Fix or flag, with counts.

**When 1 to 5 are staged and tested: stop, report what changed with numbers, and give the exact list of files the laptop must pull. Then carry on with 6 to 9.**

### 6. Freshman SAT branded question cards (soon, tentative)
Notes, verbatim: "Question cards will be "Freshman SAT" branded." "Feature videos are being made; branded cards are wanted soon." Action item: "implement Freshman SAT branded question cards soon (tentative)".

- This is feature-ideas C3 (`spec/feature-ideas.md`): save a question as a Freshman SAT branded card. Brand assets are in `brand/`. Stage it, do not deploy.

### 7. Feature list as a video script
Action item, verbatim: "have Claude produce a list of features to highlight, as a video script".

- Base it only on what the platform really does today. Write it to `spec/marketing/feature-video-script.md`.

### 8. Removed by the owner (2026-12-07)

### 9. Separate VPS (plan only)
Notes, verbatim: "move hosting to a separate, more stable VPS, paid personally and expensed".

- A plan for moving the SAT platform: sizing from what you can measure, provider options with prices, steps, rollback. No purchases, no changes. Write it to `spec/meeting-2026-12-07/vps-plan.md`.

## Not for you
- Shokhrukh: "send Samandar some SAT past papers, ideally hard-to-find prep materials". They arrive through the laptop.
- Task 8 (Claude talking in meetings) was removed by the owner: do not work on it.
- Fixing the Valera invite (15th -> Wed Dec 9): a calendar job, done from the laptop.
- Open question from the meeting, not to answer: what the $50 price applies to.

## Progress
Keep `spec/meeting-2026-12-07/STATUS.md` current: one section per task with state, numbers, files changed, and anything blocked.
