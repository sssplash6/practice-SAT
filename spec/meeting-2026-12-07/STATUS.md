# Meeting 2026-12-07: status

Lead: satgen (this box). Stage only, nothing deployed. Times are Tashkent (box clock, from `date`).
Deadline for tasks 1 to 5: staged and tested by Tue Dec 8, 18:00.

Baseline taken 11:33: md5 of every tracked and every uncommitted file in the tree (the tree already held the other chat's
staged work: math m2, admin rights, R&W). Files listed under each task are the ones this work changed against that baseline.

## 1. Grading (launch)
State: staged and tested. `tools/grading_sim.py` passes (full run, 2026-12-07 21:05); test_flow passes on the final tree
(2026-12-08, see the log).

**Downloaded (2026-12-07, College Board's own site, SAT only)**, from the links on
https://satsuite.collegeboard.org/practice/practice-tests/paper:
- `material/bluebook/scoring-sat-practice-test-<n>-digital.pdf`, n = 4 to 11: the official scoring guides, from
  https://satsuite.collegeboard.org/media/pdf/scoring-sat-practice-test-<n>-digital.pdf (new).
- The tests and answer explanations 4 to 11 (`sat-practice-test-<n>-digital.pdf`, `-answers-digital.pdf`) from the same
  page are byte-identical to the copies already in `material/bluebook/`, so nothing changed there. These are every SAT
  practice test the page lists. Tests 1 to 3 are retired and not listed; the Bluebook page and the accommodations page
  link no PDFs. The page's PSAT tests were left alone.
- `material/bluebook/digital-sat-suite-technical-manual.pdf`, from
  https://research.collegeboard.org/media/pdf/Digital%20SAT%20Suite%20of%20Assessments%20Technical%20Manual-FINAL.pdf
  (College Board research site), for the routing facts (p. 88: a lower-route student "would, at most, earn a 580" on
  Math; "Similar results are seen for the Reading and Writing section").

**Official conversions.** Each guide scores the paper (linear) version of its test: R&W raw 0 to 66 (33 + 33), Math raw
0 to 54 (27 + 27). The raw score is the number right, whatever the module or difficulty, and maps to a printed lower
and upper section score. `tools/bluebook_scoring.py` reads all 8 tables out of the PDFs. The box has no PDF library,
so the tool carries a small reader; no number is typed by hand. It checks each table (complete, on the 200-800 scale,
middles never falling) and writes `material/bluebook/scoring.json`. One quirk is kept as printed: test 6, R&W raw 41
reads 530-590 after raw 40's 540-580.

**Simulator.** `tools/grading_sim.py` (`PYTHONPATH=. .venv/bin/python tools/grading_sim.py`, about 1 minute; `--quick`
skips the API part):
- A grid of 1,587 Math and 2,352 R&W sittings: every number of mistakes in module 1 x every number in module 2 x where
  they fall (the easiest questions first, spread over the tiers, or the hardest first). Each is routed by
  `scoring.route_after` and scored by `scoring.score` + `scoring.section_score`, the functions the hand-in calls.
- 14 full sittings through the API (`/api/mock/new` section, answer, route, hand in, results) on a scratch database.
  Each must score the same as the direct call.
- Fixed-skill students, to check that routing up never costs points.
- The comparison to the official tables at the same share right. Our sections are 22 + 22 and 27 + 27; the paper
  forms are 27 + 27 and 33 + 33.

**What was wrong (before the fix, measured):**
| check | Math | R&W |
|---|---|---|
| one more right answer lowers the score | 22 cases | 27 cases |
| same number right, routed up scores below routed down | 19 of 45 counts, worst 340 vs 550 at 20 right | 24 of 55, worst 360 vs 570 |
| spread-mistake sittings more than 30 off the official mid | 95 of 529 (worst -73) | 33 of 784 (worst -84) |
| every question right | 770-790, never 800 | 770-790 |
| skill +0.0 student: routed up vs routed down | 404 vs 454 | 401 vs 448 |

Causes:
1. **The conversion was invented.** Five hand-set anchors (0 -> 200, 25% -> 300, 50% -> 480, 75% -> 620,
   100% -> 780) instead of College Board's tables: up to 70 points low at 25% right, and a ceiling of 780.
2. **Difficulty weights (easy 1, medium 2, hard 3) were set against what was asked.** A harder module 2 has more
   hard weight to lose. So routing up cost a student of the same skill about 50 points. The same count right could
   differ by 200 points depending on which questions were missed, and one more right answer in module 1 that routed
   a student up could lower the score by up to 60.

**Fix (staged):**
- The section score is College Board's conversion: the middle of the printed range, averaged over tests 4 to 11, at
  the sitting's share right. Full marks is 800. `tools/bluebook_scoring.py` writes the curve to
  `server/data/cb_conversion.json`, which the server reads (material/ is not deployed).
- The share is equated to module 1's tier mix: accuracy on easy, medium and hard, weighted 7/8/7 (R&W 9/9/9). An
  adaptive sitting's harder or easier module 2 then neither costs nor buys points.
- The route only helps, as on the real test: an upper route never scores below the plain count, and a lower route
  never above it.
- The lower-route ceiling of 580 stays; it is now checked against the Technical Manual.
- The same conversion feeds re-marking (`estimate._score`, used by ledgers, rescore and pressure), targets
  (`estimate.need`, `fraction_for`), the practice model and the plan.
- The plan's 780 cap became 800 (server/plan.py, web/plan/wizard.js, web/plan/progress.js). The wizard's note
  "A perfect section reads 770-790 here" is gone, since a perfect section now reads 780-800.
- Saved results keep the band they were given at hand-in. Re-marking a sitting handed in before today (a
  removed or re-keyed question, its ledger) uses the conversion it was marked with
  (`scoring.legacy_centre`; code review, 13:11). New hand-ins use College Board's conversion.

**After the fix:**
| check | Math | R&W |
|---|---|---|
| one more right answer lowers the score | 0 | 0 |
| routed up below routed down at the same count | 0 | 0 |
| spread sittings vs official mid | mean abs 7, worst +26, 0 outside | mean abs 6, worst +21, 0 outside |
| every question right | 780-800 | 780-800 |
| skill +0.0 student: routed up vs routed down | 457 vs 458 | 458 vs 462 |
| API sittings scored the same as the direct call | 7 of 7 | 7 of 7 |

Where we still differ from the paper tables, and why: a lower-route sitting with a high share right is held at 580,
where the paper table (no routing) gives up to 640. That is the adaptive test's own ceiling (Technical Manual), so it
is kept on purpose.

Files changed: `server/scoring.py`, `server/estimate.py`, `server/plan.py`, `server/db.py` (one argument),
`web/plan/wizard.js`, `web/plan/progress.js`. New: `tools/bluebook_scoring.py`, `tools/grading_sim.py`,
`server/data/cb_conversion.json`, `material/bluebook/scoring.json`, `material/bluebook/scoring-sat-practice-test-{4..11}-digital.pdf`,
`material/bluebook/digital-sat-suite-technical-manual.pdf`.

## 2. Module 1 questions in module 2 (launch)
State: staged and tested. `tools/m2_repeats.py --n 10` exits 0 on the final tree (no path repeats); test_flow passes.

Measured with `tools/m2_repeats.py` (new; `PYTHONPATH=. .venv/bin/python tools/m2_repeats.py [--n N]`; real builders,
temp DB, exits 1 on any repeat). 120 sittings per path, both routes. Numbers are module 2 questions per sitting
matching a module 1 question, mean/max.

| path | same template | same family (alt/easy/med/hard sibling) | same stem, numbers masked |
|---|---|---|---|
| Math section (Test-day, the full SAT's Math) | 0/0 | 0.72/3 | 0/0 |
| Math section, training | 0/0 | 0.60/3 | 0.02/1 |
| weekly Math paper | 0/0 | 0.56/3 | 0/0 |
| launch papers #1-#7 | 0.46/2 | 2.02/6 | 0.04/1 (and 1 exact item in 120) |
| twin / shared | 0/0 | 0.57-0.64/3 | up to 0.02/1 |
| Compete Season Final | 1.75/4 | 2.75/5 | 0.49/3 |
| `/api/exports/test` | 9.48/14 | 9.59/14 | 1.57/5 |
| archive shelf (`/api/mock/{num}`, mocks.json) | 11.71/15 | 11.71/15 | 2.21/4 |

R&W: 0 repeats of an item, its id or its passage on every path.

Causes:
1. The November fix avoids module 1's template ids only. Module 1's `_alt` / `_easy` / `_med` / `_hard` siblings (the
   same question, new numbers) still come back, and `twin_slots`' fallback even swaps an avoided template for its own
   sibling. This is what the owner sees: "only the numbers change".
2. Launch papers keep a template when the topic has no other at that tier and format (`ovd.mean_identity`). An
   identical item slipped past once, because module 1 items are remembered by stem hash but twins compare question
   hashes.
3. The Season Final builds module 2's slots without module 1's (no `avoid`).
4. `/api/exports/test` builds both module 2s with no `avoid` at all.
5. The archive shelf's static module 2s share about 12 templates with module 1.

Fix (approved 11:56, staged 12:07; test_flow on the final tree pending):
- `blueprint.Avoid` holds module 1's template families, its stems with numbers masked, and its question hashes.
  `fill`, `twin_slots` and `_fallback` avoid all three: another family of the topic, then of the domain, at the same
  tier and format, then the nearest tier. Every module 2 branch in `api_tests._module2` passes it.
- Exact re-sits and shares keep everything except the positions that would repeat module 1 (`blueprint.unrepeat`).
- Season Final: module 2's slots now avoid module 1's families (`compete.final_slots`).
- `papers._build` and `/api/exports/test` (`api_exports.section_modules`) now pass the avoid too.
- Archive shelf: finished shelf sittings re-read `mocks.json`, so the file is untouched. A new shelf sitting gets
  module 2 with the repeating positions swapped, stored on the session at routing.
- R&W is unchanged (it had no repeats). No template touched.

After (`tools/m2_repeats.py --n 20`, 40 sittings per path): 0/0 on template, family, masked stem and exact item,
on all 11 Math paths, including the shelf (was 11.71), the exports test (9.48) and the Season Final (1.75). Each
swap keeps its slot's tier, format, domain and question id: 0 changed in 3,520 positions checked.

Also inside one module (12:22): `blueprint.fill` counted uses by template, so a module could hold a template and
its own sibling (0.13 extra same-family questions per module, 120 fresh modules). It now counts by family:
0 in 120. This also stops a scenario variant (task 3) from sitting next to its parent.

Code-review fixes (13:57), measured:
- Shelf module 2 had the same template twice 125 times in 40 modules: now 0. Launch papers had 43 family
  duplicates in 40 module 2s: now 0. Swaps now share one family counter per module and exclude, not just rank,
  families already present.
- `blueprint.family` maps a serving sibling to its parent and strips suffixes until stable. 0 siblings now miss
  their parent's family.
- Contests record the template actually served, and pin one template per contest slot, so every entrant gets
  the same type.
- The Season Final no longer 409s when every seed repeats a module 1 stem: it serves the repeat after 40 skips.
- R&W twins never leave the skill.
- The server's Math strike text uses the same verb check as the page.
- `tools/m2_repeats.py --n 20`: 0 on every Math path and every column, including a new within-module-2 family
  column. R&W: 0 repeated items or passages; one same-type pair in 80 weekly-paper sittings (different passages).

Files changed: `server/blueprint.py`, `server/api_tests.py`, `server/compete.py`, `server/papers.py`,
`server/api_exports.py`, `server/test_flow.py` (the shelf sitting reads its own module 2). New: `tools/m2_repeats.py`.

## 3. Math scenario diversity, about 1,000 cases (launch)
State: staged and tested. **Both owner targets met** on the final tree (`tools/scenario_measure.py --sittings 300
--sets 200`): the same situation twice in one 44-question section **0%** (was 63% to 64%); the same family in the same
situation across 5 sections **0%** (was 34%).

Result:
- **Library** `satbank/scenarios/`: 1,033 cases (991 written plus 42 worked) over 14 structures, each with units,
  ranges, plausibility bounds and the official ids it follows. Every batch was written, reviewed by a fresh reviewer,
  and checked by `python -m satbank.scenarios.check`.
- **Templates:** 133 scenario variants of word-problem families, registered in `satbank/serving.py` VARIANTS at a
  0.6 share. Waves 1 to 3 across 19 topic groups.
  - Each group: writer, fresh reviewer, then a blind solver of 40 items per template. Every packet's answers matched
    the key, apart from 3 solver slips the lead checked.
  - Every blind-solve flag (two answers, unreadable precision, giveaways, wording, realism) was fixed and re-gated;
    3 packets were re-solved after the fixes.
  - Two variants were dropped by the lead: rr.rate_product_alt2 (medium work in a hard slot) and
    prob.two_way.nearest_row_alt3 (a purposeless question).
- **Serving** (lever 2): situation-aware.
  - A card whose situation the module (and module 1) already shows costs more.
  - The learner's Builder prefers a (family, situation) not met before; the labeller is `satbank/scenarios/situation.py`.
  - The cost looks back one module's length in practice sets.
  - Shares stayed at 0.6, and no more families were needed.
- **Side effects measured:**
  - returning learners get about 8% fewer word problems in sections 2 to 5;
  - `fresh_module` is at most about 0.1 s slower;
  - situation repeats at the coarser "kind" level (farm vs orchard) are unchanged at about 94% per section; this was
    not a target.

Files: see the report list (satbank/scenarios/*, satbank/serving.py, the topic packages' scenario*.py, __init__,
audit and option_check; server/practice.py, server/blueprint.py, tools/scenario_measure.py).

Measured with `tools/scenario_measure.py` (new). 886 math templates, 40 seeds each; situations labelled by the
first situation word of the stem (about 600 words; 40 of 40 spot reads right on word vs bare maths).
- Word problems: 464 templates (52%). Distinct situations per word-problem template: median 5. 31 templates
  show one situation only (e.g. `ineq.budget_max_grid`: a club buying tickets, 40 of 40 draws).
- 85% of a template's draws repeat a situation it already showed. The bank as a whole has 494 situations, but
  school, town, garden, farm and craft make 32% of the labelled draws.
- What a student meets: in one 44-question section, the same situation twice 63% of the time. Across 5 sections,
  34% of word problems in sections 2 to 5 are the same family in the same situation with new numbers: the
  owner's "only the numbers change".
- Serving has no per-template weighting; a family's siblings are drawn about as often as the parent.

**Target (owner, 12:46), measured by `tools/scenario_measure.py` on the final tree:**
- the same situation twice in one 44-question section under 10% (63% at the start);
- the same family in the same situation, new numbers only, across 5 sections under 5% (34% at the start).
Levers, in order: the 30 variant families; more word-problem families by traffic; a share above 60%; and serving that
avoids a situation already met (in the section, and in the learner's earlier sittings).

Plan (design note `spec/meeting-2026-12-07/notes/scenarios-design.md`):
- A library `satbank/scenarios/` of about 1,000 real-world cases over 14 mathematical structures. Each case has
  units, realistic ranges per quantity, plausibility bounds and the official SAT ids it follows.
- New `_alt<k>` siblings of the 30 highest-traffic word-problem families draw a case per seed, so one template
  gives hundreds of situations. Existing templates stay byte-identical.
- Serving: a variant replaces its parent's draw 60% of the time (`server/practice.py`), so the skill mix is
  unchanged.
- Discipline as in the math waves: 10 case writers (about 100 cases each), a fresh reviewer per case batch,
  template writers by topic, a fresh reviewer per topic, a blind solver per topic (40 items per new template), then
  the lead's full checks.

## 4. Grammar diversity (launch)
State: staged and tested. The code-review fixes are in (zone filter, a salt per sitting, a weight floor with a warning).
`tools/sec_diversity.py` and test_flow pass on the final tree.

Measured with `tools/sec_diversity.py` (new; 1,959 Boundaries and 1,928 Form, Structure, and Sense items, against
College Board's 213 + 208 official items in `material/rw/cb_api`).
- **The bank itself is mostly in line with College Board.**
  - Rule shares are within 4 points of official, except Boundaries periods (15.1% vs 11.7%) and parentheses (0.8%
    vs 3.3%).
  - Key letters are 24% to 26% each.
  - No near-duplicate passages.
- **What students notice comes from how questions are picked:**
  1. Module 2 reused module 1's grammar types: 5.9 of its 7 grammar questions shared a template with module 1, and
     6.2 a rule (official at random: 3.1). Cause: R&W module 2 avoided nothing (`m2_avoid` returned an empty
     Avoid), and papers used one salt for all modules.
  2. "For me" practice narrowed to a few types once a student was placed. In Form, Structure, and Sense, 95% of
     second sets repeated a type. A placed student almost never saw colons (0%), conjunctive adverbs (0%) or
     modifier placement (1%, official 13%). Causes:
     - `drill._aim` let the odds pick the template;
     - a pick bonus favoured types with short wrong-answer notes;
     - easy sets reached only 24 seeds of a type.
  3. Practice could not see what makes grammar items look alike. The "opening" feature was the stem, which is the
     same for every grammar item. Same passage opener: 1.80 pairs per set vs 0.65 official.
  4. Modules chose evenly across templates, not by rule share. A one-item template (`R2_interrupter`) appeared in
     about 9% of sections.

Fix (R&W only; Math unchanged, `tools/m2_repeats.py` still 0):
- **Module 2:** avoids module 1's grammar templates (`blueprint.rw_avoid`), including on papers.
- **Practice:** spreads templates and rule families toward the official shares, and the odds choose only the tier.
  R&W gets no short-note bonus and walks deeper for a tier (`server/drill.py`).
- **Similarity:** R&W cards are compared by passage opener and rule family (`server/practice.py`).
- **Module grammar slots:** weighted toward the official rule shares; templates with fewer than 5 items dropped
  (`server/blueprint.py`).

| measure | before | after | official at random |
|---|---|---|---|
| module 2 grammar sharing a template with module 1 (of 7) | 5.90 | 0.00 | n/a |
| module 2 grammar sharing a rule with module 1 (of 7) | 6.20 | 2.76 | 3.07 |
| section (14 grammar questions), same-rule pairs | 9.92 | 3.66 | 6.04 |
| one module, same passage opener (share of modules) | 48% | 3% | 34% |
| practice sets repeating a type (no repairs): Boundaries / FSS | 18% / 48% | 0% / 0% | n/a |
| after placement: Boundaries period / colon / adverb | 2 / 0 / 0% | 7 / 8 / 7% | 12 / 9 / 8% |
| after placement: FSS modifier / pronoun / nonfinite | 1 / 8 / 33% | 14 / 12 / 19% | 13 / 13 / 24% |

Post-launch (no items written now; a writer brief note): about 60 parentheses items, 35 semicolon-between-clauses,
30 question items. Keep "Nationality occupation Name" openers to 5% or less (now 12.7% in FSS). Make about a third
of FSS passages a single sentence (86% are two sentences now).

Files: `server/blueprint.py`, `server/api_tests.py`, `server/papers.py`, `server/drill.py`, `server/practice.py`;
new `tools/sec_diversity.py`.

## 5. Review the traps (launch)
State: staged and tested.
- **Math:**
  - All 19 topics are trap-fixed, each reviewed by a fresh reviewer.
  - Wrong and vague names were corrected in place; `answers_stable` holds for all 886 baseline templates.
  - Giveaways, implausible pools and stuck letters each got a corrected sibling in REPLACED (184 lines).
  - 16 more siblings remove unnamed filler options; they were reviewed and blind-solved, 479 of 480 matching the key.
  - Five live templates had defects found during task 3 and got corrected siblings:
    - `lat.isosceles`: the stem contradicts the figure (wrong key);
    - `pct.change`: the key is computed on an unrounded value (wrong key in 19.7% of draws);
    - `tvdata.graph_statement` and its `_alt1`: two defensible answers in about 25% of draws;
    - `lin.tiered_from_total`: the key is the only option with its constant (400 of 400);
    - `nlfunc.y_intercept_easy2`: the key is the only option not printed on the page;
    - `sstat.scale_two_way`: no rounding instruction, so the exact value was graded wrong.
- **R&W:** three tell writers (RW-A, RW-B, RW-C) brought every measured tell to the official rate or below. That was
  942 trap options rewritten, each reviewed and blind-solved (180 of 180 matched).
- **UI:** the strike hint no longer shows a reason before the answer.

### Math (`tools/trap_audit_math.py`, new; 886 templates x 40 seeds; plus a hand recheck of one draw of every MCQ template)
- **Wrong trap names:** 122 of 2,295 rechecked traps (5.3%), in 88 templates. The name describes a mistake that
  does not give the printed number. Examples: `nleq.quadratic_formula` builds the trap from a*a where b*b belongs;
  `expression.symbolic_volume`'s names fit only one of its two stem wordings; `circles.exact_tan`'s sign names are
  wrong whenever the key is positive. A further 136 (5.9%) are vague: they name the option, not a mistake.
- **Giveaways (key findable by elimination):** 65 template flags (key the midpoint of two options, the only option of
  its kind, the hub of x2 / /2 / sign variants, the middle of an evenly spaced set). Worst: `context.open_box` key the
  midpoint in 22 of 22 draws; `esc.generalize_table` key the only option without a number.
- **Implausible traps:** 67 flags. Examples: a probability of 2 (`prob.subset`, 26 of 31 draws), 850% of a set
  (`pct.find_percent`), 296 degrees in a triangle (`lat.similar_angle`).
- **Key letter stuck:** 84 flags; 29 templates key one letter in 100% of draws (e.g. `rr.convert_chain` always D).
- **Clean:** 0 duplicate options, 0 traps equal to the key, 0 items with two right answers.

Fix: one writer per topic (`spec/meeting-2026-12-07/traps/MATH-WRITER.md`; work lists in `traps/math/<slug>.txt`),
then a fresh reviewer per topic (`MATH-REVIEWER.md`).
- **Wrong or vague names** are corrected in place, names only. `tools/answers_stable.py` (new; baseline
  `answers_snapshot.json`, taken 12:06 before any edit) proves that every stem, option, key, figure and difficulty is
  unchanged. Those templates are listed in `spec/math/m2/allowed_changes.txt`.
- **Giveaways, implausible pools and stuck letters** get a corrected `_alt<k>` sibling. It replaces the parent in
  serving through `satbank/serving.py` REPLACED; the parent still regenerates saved questions.

UI fixes staged by the lead (12:22):
- Math trap names that do not start with a verb no longer read as "you <name>"; they read as "trap: <name>"
  (`web/assets/question.js`; 1,437 of 27,520 math draws had one).
- The R&W strike hint no longer shows a reason before the answer (`server/drill.py` hint): "Struck B: a trap, not
  the answer." Every reason still shows after answering. This removes the about 7,400 traps whose reason named the key
  before the student answered.

### R&W (`tools/trap_audit_rw.py`, new; all 15,023 items; plus a judged sample of 150 items, 450 traps; `notes/rw-trap-sample.md`)
- **The traps are sound.** Sample: 0 false reasons, 0 second defensible answers, 0 wrong keys. Projected trap errors
  are about 2.4%, mostly imprecise labels: Cross-Text "D6" used for the opposite verdict, and Inferences
  REV/OUT mix-ups.
- **The real problem is the strike hint.** It shows a wrong option's reason *before* the student answers
  (`server/drill.py` hint), and in about 28% of items that reason states the key: about 7,400 traps, about 4,160
  items.
- **Elimination tells above the official rate:**
  - only the key hedges: Inferences 25% vs 7% official, Cross-Text 20% vs 3%;
  - only the key negates: Command of Evidence 9% vs 3%;
  - Central Ideas: 6% vs 0% and 11% vs 3% on two further tells.
  About 590 items in all.
- **Structure:**
  - 0 missing reasons, 0 reasons on the key, 0 duplicate options, 1 item with two identical reasons;
  - 142 bare-code trap names, 60 off the skill's vocabulary.

## 6. Freshman SAT branded question cards
State: staged (2026-12-08 02:02), not deployed. Client-side only: no server route, no new dependency. check-ui passes;
`node --check` passes on the changed JS (the repo has no JS linter). No browser on this box, so the canvas path was
checked by running card.js's layout in node and replaying its draw ops with PIL (Geist font, real bank items), plus a
stub-DOM smoke test of the sheet; the first look in a real browser is the laptop's.

What it does (feature-ideas C3): a **Card** button (`.btn sm`, image icon) in the question's action row draws the
question as a branded PNG and saves it. The card: the brand band and the horizontal lockup (`#F18508`, graphite
`#3F3F3F`), subject, difficulty and skill (never the template or type name, X9), then the figure (the item's inline
SVG, drawn in graphite), table, R&W passage (Text 1/2 labels, underlines, blanks), stem and options (or the grid-in
box), and a footer with the site name "SAT Freshman" (brand/BRAND.md). The sheet ("Save as card") shows a preview, a
"With answer" checkbox (off by default) and Save image (`.btn`) / Cancel (`.quiet`). The key is on the card only when
that box is ticked; the student's own pick never is.

When it shows: the action row exists only under a verdict (after answering) or in review. Never in a timed test (the
runner passes no actions in exam mode, and now `card: false` against any countdown clock), never while a challenge is
open (`ctx.challengeOpen` returns an empty row) or live (`ctx.live`), and in a contest only in the review after it has
finished (contest.js asks for the row only when `finished()`). In review with answers hidden, "With answer" is not
offered. In the Mistakes pane it sits in the ⋯ menu as "Save as card".

Files changed:
- `web/assets/card.js` (new): layout (pure, runs in node too), canvas paint, PNG export, the sheet.
- `web/assets/card-logo.png` (new, 30 KB): the horizontal lockup cropped from `brand/logo-horizontal.png`, 848x144.
- `web/assets/question.js`: the Card button in `UI.questionActions`, card.js loaded on first tap.
- `web/assets/runner.js`: no card against a countdown; the pane's ⋯ menu entry.
- `web/assets/runner.css`: the preview's styles (`.card-prev`, `.card-key`, `.card-status`).

How to try: answer any practice question (or open a finished test's review) and tap Card under the verdict; tick With
answer to see the key added; Save image downloads `sat-freshman-question.png`. Samples rendered offline:
`/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/task6/cards-overview.png`
(and `card-<kind>-plain.png` / `-keyed.png` beside it).

Open points: the meeting says "Freshman SAT" but BRAND.md names it "SAT Freshman", which the card follows. Brand
typeface is still unknown (BRAND.md), so the card text uses the site's Geist like the rest of the UI; the wordmark is
the designer's artwork.

## 7. Feature list as a video script
State: done (2026-12-08). `spec/marketing/feature-video-script.md`:
- 12 ranked features, each with the screen to film;
- a 13-scene script of about 3 minutes;
- a facts-checked table mapping every claim to the route or file that proves it.

Built only on what the platform does today. The task 1 to 5 launch changes appear in plain words; branded cards are left out.

Notes for the owner:
- The README's R&W count (4,819) is stale: the bank holds 15,023 items.
- Left out pending a production check: Explain (beta, needs an AI key), weekly parent email (needs mail configured), and any price.
- The name used is "SAT Freshman" (BRAND.md), where the meeting notes say "Freshman SAT".
- The closing card uses prac.fsat.io; confirm it is the launch domain.
Files: `spec/marketing/feature-video-script.md` (new).

## 8. Removed by the owner (2026-12-07)
Not worked on.

## 9. Separate VPS (plan only)
State: done (2026-12-08), plan only: nothing bought, changed or signed up for. `spec/meeting-2026-12-07/vps-plan.md`.

Recommendation:
- **Hetzner Cloud CCX23** in Helsinki: 4 dedicated vCPU, 16 GB RAM, 160 GB NVMe, EUR 73.49 a month excl. VAT. With backups and a Storage Box, about EUR 80 to 90 a month.
- If CCX orders are still "currently unavailable" (as on 2026-12-08): the CPX42 at EUR 59.49.
- Fallback provider: DigitalOcean Frankfurt, USD 48 plus USD 14.40 for backups.
- Launch on the current host on Dec 9 and move the week after: about 3 to 6 minutes of downtime, the old host forwarding during the DNS change, and rollback through a 60 s TTL with the old host kept for 14 days.

Measured:
- the current box is shared with about 15 other apps, its swap is 3.3 of 4 GiB used, and the SAT app's four workers use 1.7 GB;
- startup takes 114 s of CPU per process, run five times per restart;
- a Math section build takes 0.5 to 1.6 s of CPU.

Owner decisions: DNS control for fsat.io; EU hosting under the 2026 data law; personal card and invoice for expensing.

For the laptop: the four workers were replaced on Dec 7 between 21:10 and 21:35 for a reason not visible without root, so check the journal.

Files: `spec/meeting-2026-12-07/vps-plan.md` (new).

## Log
- 11:33 Read TASKS.md; baseline of the tree taken.
- 11:36 Owner update read: task 1 downloads College Board's practice tests and scoring guides; task 8 dropped.
- 11:36-11:38 (between two `date` stamps) Agents launched (measure first, report before fixing): task 2 (module-1 repeats), task 3 (scenario measure and design), task 4 (grammar measure), task 5 math traps, task 5 R&W traps.
- 11:38 Task 1: College Board scoring guides 4 to 11 downloaded; tests and answers re-downloaded and identical to the copies here.
- 11:51 Task 1: conversions extracted (tools/bluebook_scoring.py), simulator built (tools/grading_sim.py), causes found, fix staged; simulator all checks pass; test_flow running.
- 11:56 Task 2 measured (tools/m2_repeats.py): family siblings 0.5-0.7 per sitting on every Math path; Season Final, exports test and shelf pass no avoid. Fix approved, agent resumed.
- 11:59 Task 3 measured (tools/scenario_measure.py); design approved (option B serving); infrastructure agent resumed.
- 12:06 Task 5 audits in (math, R&W). Math trap writers launched for 17 topics; systems_of_linear_equations and two_variable_data queued (the session's hard cap is 20 concurrent agents).
- 12:07 Task 2 fix staged: m2_repeats 0 on every path. Trap writer for systems_of_linear_equations launched; two_variable_data still queued.
- 12:07 test_flow exit 0, 183 ok (tasks 1 and 2 changes in; mid-flight tree, so rerun on the final tree). Also fixed in test_flow: the profile check's exam date 2026-12-05 had passed (now 2027-03-13); server/checks/s7.py expects 700 = 86% of the paper form and 800 reachable.
- 12:22 Lead: R&W strike hint fixed (no reason before answering); trap-name 'you' wording fixed; module fill counts by family (0.13 -> 0 same-family per module). Task 3 infrastructure done (satbank/scenarios, satbank/serving.py, practice.py swap, pattern template le2.coefficient_gridin_alt2); case writers wait for agent slots.
- 12:26 Trap writers done: evaluating_statistical_claims, sample_statistics_and_margin_of_error, linear_equations_in_two_variables (all five gates pass; lead reran esc gates). Case writers W1, W2, W3 launched. Lead: tools/math_wave.py tier floors now leave out serving siblings (satbank/serving.py), since they only serve in a parent's place.
- 12:30 Trap writer done: probability (12 fixed, gates pass; one new hard template prob.freq_grouped_hard1). Case writer W4 launched.
- 12:31 Trap writer done: equivalent_expressions (12 fixed incl. eqx.growth_root always-A; gates pass). Case writer W5 launched.
- 12:34 Trap writer done: circles (19 fixed, 2 kept; 8 corrected siblings incl. sector central angles above 360 in 269 of 315 draws; gates pass). Case writer W6 launched.
- 12:34 Trap writer done: systems_of_linear_equations (26 items: 13 renamed, 8 corrected siblings incl. sys.count_intersections always B; gates pass). Case writer W7 launched.
- 12:36 Trap writer done: lines_angles_and_triangles (33 fixed, 1 kept; 8 siblings; found a 1.6% two-answer defect in lat.similar_sufficient, queued for its reviewer). Case writer W8 launched.
- 12:37 Trap writer done: linear_functions (20 fixed, 8 kept; 8 siblings incl. lin.affine_conversion key A in 100%; gates pass). Case writer W9 launched.
- 12:38 Trap writer done: one_variable_data (28 renamed, 9 kept, 5 siblings; gates pass). Case writer W3 done (percent, 100 cases, checks ok). Lead: serving swap now lets a task-3 variant serve ahead of a task-5 corrected sibling (server/practice.py _serve_as); TEMPLATE-WRITER.md gains the trap rules.
- 12:38 Trap writer done: area_and_volume (31 fixed, 5 kept; 14 siblings; gates pass). Template writer tmpl-t1 (le2) launched.
- 12:38 Case writer W1 done (initial_rate, 110 cases, checks ok); case reviewer W1 launched.
- 12:39 Case writer W2 done (rate 60, convert 40; checks ok). Trap reviewer launched for esc + sstat + probability.
- 12:41 Case review W3: PASS (13 small fixes; 7 NEW_KINDS approved). Case reviewer W2 launched.
- 12:42 Trap writer done: ratios_rates_proportions_and_units (21 fixed, 6 kept, 2 open: rr.convert_chain key D; 8 siblings). Trap reviewer launched for circles + systems + ratios.
- 12:42 Case review W1: PASS (5 range fixes, kind overlaps merged). Trap reviewer launched for lines_angles_and_triangles + linear_functions + one_variable_data (incl. the lat.similar_sufficient two-answer fix).
- 12:44 Trap writers done: right_triangles_and_trigonometry (23 fixed, 12 siblings), nonlinear_functions (41 fixed, 9 kept, 10 siblings; also fixed a second true answer in interpret_initial's advertisements frame). Case writer W5 done (budget 90). Launched: case reviewer W5, template writer tmpl-t2 (nlfunc). Lead: serving check now verifies every parent of a shared sibling.
- 12:44 Done: case review W2 PASS (6 fixes); case writer W4 (two_item 100); trap writer linear_inequalities (29 of 30 fixed, 7 siblings). Launched: case reviewer W4, template writer tmpl-t3 (ineq), R&W tells writers RW-A (inferences, cross-text) and RW-B (command of evidence, central ideas) under traps/RW-TELLS.md.
- 12:45 Case writer W8 done (survey 100). Trap reviewer launched for le2 + eqx + rtt. Queue: case reviewer W8, trap reviewer nlfunc + ineq, tmpl-t5/t7 after their topic reviews.
- 12:45 Case writer W6 done (exponential 90). Case reviewer launched for W6 + W8.
- 12:46 Owner: task 3 gets a measured target (same situation in a section < 10%, same family + situation across 5 sections < 5%). Plan: a tuning agent measures and works the levers as template writers land.
- 12:47 Case review W5: PASS (23 range and wording fixes). Task 3 tuning lead launched (scenarios/TUNING.md).
- 12:48 Case writer W10 done (shape 100). Trap reviewer launched for nonlinear_functions + linear_inequalities.
- 12:48 Case review W4: PASS (10 fixes; duplicate lodging kind removed). Case reviewer W10 launched.
- 12:48 Trap writer done: two_variable_data (34 fixed, 2 kept; 1 sibling). Template writer tmpl-t6 (tvdata) launched.
- 12:48 Trap writer done: nonlinear_equations_and_systems (23 names, 3 giveaways, 7 of 8 key letters fixed; 10 siblings; square_equation_easy1_alt1 never keys D, open). Trap reviewer launched for nleq + tvdata.
- 12:49 Case writer W7 done (ratio_mix 60, motion 20, triangle 20). Trap reviewer launched for nleq + tvdata. All 10 case writers but W9 have reported.
- 12:49 All 10 case writers done (W9: data_set 60, scatter 41). Case reviewer launched for W7 + W9.
- 12:50 Case review W6 + W8: both PASS (5 + 7 fixes).
- 12:50 Owner: no agent limit means use it; memory cap 6 GB for the user slice, stagger heavy runs. Session hard cap is 20 concurrent agents (CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS); kept full. Memory at 3.9 of 6 GB, load 10 on 4 cores.
- 12:51 Case review W10: PASS (9 range fixes). Code reviewer launched for tasks 1, 2 and the serving swap.
- 12:54 Trap writer done: linear_equations_in_one_variable (30 fixed, 3 kept; 12 siblings). Template writer tmpl-t4 (lin + lin1) launched. All 19 math trap writers except percentages have reported.
- 12:56 Trap review esc + sstat + probability: all PASS (sstat: a wrong name fixed in the count siblings; scale_count_alt2/alt3 registered). Found outside traps: probability scenarios print false real-world data (53 US presidents, 73 states); queued for tmpl-t5. Template writer tmpl-t4 (lin + lin1) launched.
- 12:58 Case review W7 + W9: both PASS (fixes incl. a skate-park launch that could never land, a 80-degree guy wire, duplicate kinds merged). All 10 case files written and reviewed: 991 cases + 42 worked = 1,033; scenarios check ok on all. Lead: check.py now fails when two files define one kind with different bounds; ratio_mix.NOT_MIXES lists 12 parts-of-a-whole cases; template brief notes added. Template writer tmpl-t7 (esc + sstat) launched.
- 13:01 Trap writer done: percentages (15 of 15 fixed via 13 siblings; open: unnamed filler options in 6 parents, 0.1% to 6% of their MCQ draws). All 19 math trap writers have reported. Template writer tmpl-t8 (rr, pct, sys, area) launched; trap reviewer pct + lin1 queued.
- 13:02 RW-B done: Command of Evidence 'only the key negates' 9.1% -> 1.4% (official 2.9%); Central Ideas hedge 13.3% -> 0, comma 10.9% -> 0, first word 6.4% -> 0. 419 trap options rewritten in 419 items across 32 satbank/rw files; keys, ids, passages unchanged; check_rw clean but for one pre-existing passage-overlap note. 27 literary-quote items skipped. Trap reviewer launched for percentages + lin1; RW-B reviewer and blind solver next.
- 13:07 RW-A done: Inferences 'only the key hedges' 24.8% -> 4.1% (official 7%), negation 13.7% -> 6.7% (9%); Cross-Text hedge 20.1% -> 0 (3%). 386 edits in 364 items across 32 satbank/rw files; keys, ids, passages unchanged; check_rw clean. RW-A reviewer launched.
- 13:09 RW-B review: PASS (80 items read, 0 second answers created; 1 wording fix in command_of_evidence__w11.json). Blind solver launched on 60 other edited items.
- 13:09 RW-B blind solve: 60 of 60 match the key (54 sure, 6 fairly sure). The solver called B also defensible in command_of_evidence.T1_single.hard.w6b1_02 and .T3_person_quote.hard.w3b2_07; in both, B was NOT edited (the edits were D and A), so these are pre-existing item notes, flagged for the R&W bank, not caused by task 5.
- 13:10 Template writer T2 (nonlinear_functions) done: 7 scenario variants (exp_rate, exp_model, exp_reach, exp_period, interpret_value, quad_feature, graph_context), all gates green. Template reviewer T2 launched.
- 13:11 Fresh code review of tasks 1, 2 and the serving swap: 2 HIGH (module 2 swaps put one template twice inside module 2: shelf about 3 per module, launch papers 43 in 40), 3 MEDIUM (nested-suffix families, contest rows naming the parent not the served sibling, old sittings re-marked on the new scale), 5 LOW. Task 2 agent resumed to fix 1-4 and lows; lead fixed the re-marking (old sittings re-mark with the legacy conversion).
- 13:13 RW-A review: PASS (80 items read plus 55 non-trivial edits read in full; 0 second answers; 2 fixes: a cross-text comparison restored, one why_wrong updated). Blind solver launched on 60 other edited items.
- 13:14 Trap review circles + systems + ratios: circles PASS, systems PASS (2 sibling fixes: purchase_solve_easy1_alt1 offered impossible counts in 6 of 290 draws; all_solutions_alt1 key was the hub in 100%; count_intersections_alt1 C never keyed, accepted: 'Exactly two' is College Board's own option), ratios BLOCKING on rr.cube_density_easy1_alt1 (A 4%) and rr.convert_chain (key always D). Writer launched for both (mixed multiply/divide chain sibling; new named mistakes for cube_density).
- 13:14 RW-A blind solve: 60 of 60 match the key (58 sure, 2 fairly sure, no second defensible answer named). Task 5 R&W tells: both writers reviewed and blind-solved, PASS.
- 13:16 Trap review le2 + eqx + rtt: le2 PASS, eqx PASS (open non-blocking: eqx.factor_constant A 61%), rtt BLOCKING on rtt.special_triangle_alt1 (angle key 60 in 76%; 45 never MCQ); also rtt.trig_ratio prints sines above 1 as traps. Writer launched for all three.
- 13:22 Trap review nleq + tvdata: both PASS (5 fixes incl. a real giveaway in nleq.solutions_roman_alt1: two printed one-numeral options' union was the key in 283 of 1000 draws, now refused). Lead accepts the documented exception nleq.square_equation_easy1_alt1 (never keys D; every honest smaller mistake is a simple multiple of the key; parent keyed A in 95%). Template writer tmpl-t5 (ovd + prob, plus the false real-world data fix) launched.
- 13:23 Task 3 coverage: the 46 first-wave families carry 43% of word-problem traffic; wave 2 adds 60 families (to about 75%), listed in scenarios/WAVE2.md, each topic to its first-wave writer as it finishes.
- 13:24 Template writer T3 (linear_inequalities) done: 5 variants (whole_number_bound, budget_max_grid, model_one_var_easy2, model_two_var via two_item, band_scale); option_check caught and refused 2 two-answer shapes. Resumed for wave 2 (6 ineq families). T3 reviewer queued.
- 13:27 Trap review lat + lin + ovd: all PASS after reviewer fixes. Biggest find: lat.similar_sufficient had a second correct option in 1,568 of 3,000 draws (not 48): side-side-angle options that do prove similarity, and angle sets matching out of order; now REPLACED by similar_sufficient_alt1 (strict check, 3,000 draws clean). Also fixed: lin.slope_of_rule_alt1 hub giveaway (191 of 830 draws), ovd.unknown_value key A 70% (new sibling), ovd.sd_compare_alt2 always 'Group B wider', wrong names in compare_sets, reason_center, freq_stat. Writer launched for ovd key-content patterns (sd_compare histogram, compare_sets which_differ).
- 13:28 Template review T2 (nonlinear_functions): PASS after 5 fixes (one would have blocked: 'time it lands' asked of caught or parachuted objects; refusals now applied). Blind solver T2 launched (280 items).
- 13:30 Template writer T1 (le2) done: 8 variants (graph_combinations, graph_budget_equation, interpret_coefficient, model_rates, graph_unit_mass, rate_plus_fixed, mixture_solve, model_percent), gates green. Resumed for wave 2 (6 le2 families). T1 reviewer queued.
- 13:31 Blind solve T2: 280 of 280 match the key (no item with two answers or none). Quality flags sent to the T2 writer: missing setup sentence in 43 items (exp_rate_alt1, exp_period_alt1), a form giveaway in exp_reach_alt2 (9 of 40), 'its' for people, once-a-year events modelled monthly, a few duplicates.
- 13:35 Trap review nlfunc + ineq: both PASS. Real fix: ineq.whole_number_bound_easy3_alt1 keyed a whole number where time is continuous (31 km at 3 km/h: 10 1/3 h, key 11); now asks for the least whole number. Two option_check failures in nlfunc were checker bugs (singular units), fixed. Wave-2 writer launched for the small topics (rr, sys, prob, area, lin1, rtt, circles: 16 families).
- 13:35 Note: agents' own sub-agents count against the session's 20-agent cap; the wave-2 small-topics writer waits for a slot.
- 13:36 Trap review pct + lin1: both PASS (fixes in siblings: wrong names, negative options under 'r > 0', '2 voters beside 19,200', a $111/4 price; lin1.count_solutions_alt1 refuses the '21 = 18' draws). Lead accepts documented exception lin1.context_solve_easy2_alt1: no fraction options, key A 75% / B 25% (the only honest whole-number slip below a one-division answer is the rate). ALL 19 math topics now trap-fixed and reviewed. Wave-2 writer for the small topics launched (no nested sub-agents).
- 13:37 Template writer T7 (esc + sstat) done: 10 variants (5 of 6 parents plus 5 more survey-shaped families); esc.study_conclusion_supply skipped (needs an experiment structure, not a survey). T7 reviewer launched.
- 13:39 Template writer T3 wave 2 (ineq) done: 3 variants (model_system, pair_max, interpret); 3 families skipped with reasons (no case structure fits). Early tuning measure (tuning agent's scratch, lever 2 = situation-aware serving): same situation (actor) twice in a 44-question section 64% -> 0% on fresh sections, 1% on papers (100 sittings each; target under 10%). The cross-sitting measure (target under 5%) is still running.
- 13:41 ovd key-content fix done: sd_compare histogram key now either way (was 'A less than B' 400 of 400); compare_sets which_differ / one_two / means_statement keys spread over every outcome via new siblings compare_sets_alt2/_alt3 (REPLACED). Gates pass.
- 13:41 Launched: RW-C (Central Ideas 'only the key negates' 9.9% vs 6.5%; CoE 'only the key is absolute' 7.8% vs 5.8%) and a math filler-name fixer (named_only siblings for the served templates that still print an unnamed 'nearby value' option).
- 13:42 Task 4 fix staged (R&W selection only). m2_repeats.py currently crashes on the task-2 agent's in-progress 'dup2' edit; flagged to it.
- 13:44 rtt + eqx fixes done: special_triangle_alt1 angle keys now 30/45/60 even (was 60 in 76%); new trig_ratio_alt1 / _easy1_alt1 never print a sine or cosine of 1 or more (parents: 690 and 484 of 1,000 draws), letters spread; new eqx.factor_constant_alt1 (was A 61%, D 0%) now 25/23/28/23. All REPLACED; gates pass.
- 13:45 Wave 2 le2 done: 5 of 6 (material_table skipped: four kinds of one thing, no structure). Reviewer launched for wave-2 le2 + ineq.
- 13:45 Template writer T6 (tvdata) done: 6 variants (interpret_slope, fit_slope, best_model via motion cases, fit_equation_alt1, association, predict_from_line). T6 reviewer launched; T6 wave 2 (residual, above_line, interval_change, fit_equation) queued.
- 13:45 rr fixes done: new rr.convert_chain_alt1 (one step multiplies, one divides, via a shared unit; key letters 26/28/23/23, was D in 100%) REPLACES rr.convert_chain; rr.cube_density_easy1_alt1 rebuilt (A 4% -> 21%). Gates pass. Task 5 math: every BLOCKING item resolved; documented exceptions: sys.count_intersections_alt1 (C never keyed: 'Exactly two' is College Board's own option for two lines), nleq.square_equation_easy1_alt1 (never D), lin1.context_solve_easy2_alt1 (A 75% / B 25%, no fraction options).
- 13:51 Template review T3 (ineq): PASS after fixes. Two fake tiers found and fixed (whole_number_bound_alt2 medium carried the easy cue; band_scale_alt4 medium was the easy structure, rebuilt to official 2.8's), and a real bug (budget_max_grid_alt2 keyed a whole number where the true answer was not, in 20 of 64 cases). Blind solver T3 launched (200 items).
- 13:53 Blind solve T3 (ineq): 200 of 200 match the key. One possible second answer (Q015: 'cars' vs 'passenger cars') and voice issues (model_two_var_alt2 'points of these items', '1x', a $20 half-dollar) sent back to the T3 writer.
- 13:56 RW-C done: Central Ideas 'only the key negates' 9.9% -> 4.6% (official 6.5%); Command of Evidence 'only the key is absolute' 7.8% -> 3.5% (official 5.8%). 137 traps rewritten in 137 items across 31 satbank/rw files; keys, ids, passages unchanged; check_rw unchanged (one pre-existing passage-overlap note). RW-C reviewer launched.
- 13:57 Task 2 review fixes done (within-module duplicates 0; contest template pinning; family mapping). m2_repeats n=20 exits 0.
- 13:57 Template writer T4 done: 10 variants (8 linear_functions incl. 5 wave-2, 2 lin1); 3 wave-2 families skipped with reasons. A T4 sub-agent is still adding 3 lin1 templates (lin1 status was red at hand-back, 29% hard, because they were not yet in VARIANTS). Lead re-checks lin1 at the end. T4 reviewer launched.
- 13:58 Template review T7 (esc + sstat): PASS after 6 fixes (a wrong trap name; a 'most' threshold too loose for small samples; generalize_alt1 key the odd one out by wording in 102 of 200 draws; two keys odd by form or length). Lead fixed 3 survey cases it flagged (internet provider homes vs customers, bookstore 'active accounts' as people, food truck kind). Blind solver T7 launched (400 items).
- 13:59 Template review T1 (le2): 7 of 8 PASS (3 small fixes); BLOCKING le2.graph_unit_mass_alt2: key findable by size alone in 40% of draws (wrong options are counts or a slope next to a price); the served m2 sibling graph_unit_mass_alt1 has the same flaw in 23%. Sent back to the T1 writer (rework wrong answers; corrected sibling for _alt1). rm.dog_owner.dinner added to NOT_MIXES. T1 blind solve queued (packet with PNG figures ready).
- 13:59 T2 (nlfunc): wave-1 blind-solve fixes done (setup sentences, target-on-left options, no 'its' for people, a deny list for once-a-year events, fewer duplicates) and wave 2: 7 siblings built, 6 families skipped (bare maths in 82% to 90% of draws, or no structure carries them). Launched: T1 blind solver (320 items, PNG figures), reviewer for nlfunc wave 2 and the fixes.
- 14:01 RW-C review: PASS (80 items read; 0 second answers; absolute words checked against the data in 11 items). Blind solver launched on 60 other edited items.
- 14:02 Blind solve T7 (esc + sstat): 400 of 400 match the key; realism flags fixed by the lead in 4 survey cases (tax service, taxi, blood bank, fitness app asked things their own records show). Template writer T8 done: 11 variants (6 assigned + 5 wave-2), 3 families skipped.
- 14:02 RW-C blind solve: 60 of 60 match. Task 5 R&W: all three tell writers reviewed and blind-solved (180 of 180 blind answers matched across RW-A, RW-B and RW-C). T8 reviewer launched; T7 writer given two template-text fixes.
- 14:03 T4 sub-agent done: 3 more lin1 variants (interpret_coefficient, model_fixed_rate, context_decrease), registered; lin1 status COMPLETE again (hard back over 30%). Review queued with the wave-2 small topics.
- 14:06 T7 wording fixes done (no 'washing machines easiest to reach'; households not homes); esc gates pass.
- 14:06 Blind solve T1 (le2): 320 of 320 match the key (no item with two answers or none). Flags sent to the T1 writer: 16 graphs with cut-off y-axis titles, a 'which equation' giveaway (falling line rules out the positive-slope options; key always puts the larger coefficient on the pricier item), non-whole count ticks, coin values, bowling complements, wording. T3 wave-1 blind fixes done (n named exactly, model_two_var wording, coefficient 1 bare, direction from the case); lead fixed the rain-barrel case wording.
- 14:08 Wave-2 small-topics writer done: 6 variants (prob marginal, symbolic, rate_share; circles radius; lin1 expression_in_terms; rr rate_product), 11 families skipped (already written by others, or no structure fits). Reviewer launched for these plus the 3 lin1 extras.
- 14:17 Code review task 4: no crash, slowdown or Math change; MEDIUM: For me Warm-up and Challenge lost their R&W difficulty control (Warm-up 16% of questions under 50% odds); LOW: same grammar types in every Test-day sitting of one learner (salt), weight-0 templates starved silently; LOW accepted: old R&W shares and exact paper re-sits now get repeating grammar positions swapped. Task 4 agent resumed for 1, 2 and 4.
- 14:18 Template review T6 (tvdata): PASS after fixes (a real giveaway: best_model_alt2's setup printed h0 and v0, so the stem wrote the key; dangling 'that day' in predict_from_line_alt3; clipped axis labels; comma subjects). Blind solver T6 launched (240 charted items).
- 14:18 T6 wave 2 done: 3 variants (residual, above_line, fit_equation); interval_change skipped. Reviewer launched. serving check currently fails on pct.of_alt1 (cannot make hard mcq); the filler fixer is likely mid-work on it; lead re-checks at the end.
- 14:21 Task 3 coverage: 94 families with variants = 65% of word-problem traffic. Wave 3 (45 families, to about 78%) launched as 7 writers (scenarios/WAVE3.md). Stopped 4 agents that had reported but lingered on background work, to free slots.
- 14:21 Template writer T5 done: 13 variants (probability 6, one_variable_data 7) plus the false real-world data fix: 3 REPLACED siblings for served two-way templates that printed the US-states table (also fixing a never-A key and options above 1); presidents scenario now a community choir. T5 reviewer launched.
- 14:22 Blind solve T6 (tvdata): 239 of 240 match the key (the miss, Q194, checked by the lead: the data rise clearly, key right, solver misread). Flags: grid-ins in predict_from_line_alt3 ask for more precision than the gridlines allow (8 items); best_model_alt2 stems lack a named moment; rounding mismatches; 4 case realism slips. Fixer launched. Wave-2 review le2 + ineq: PASS after fixes (a giveaway in substitute_alt2: all three wrong options were numbers printed on the page in 29% of draws, now 0%). Blind solver launched for W2-le2 + W2-ineq (320 items).
- 14:24 T1 fix round done: le2.graph_unit_mass_alt2 rebuilt (key found by size alone 40% -> 0%); new REPLACED sibling graph_unit_mass_alt3 for the served m2 alt1 (22.8% -> 0%); blind-solve fixes (short axis titles, the 'which equation' giveaway, whole count ticks, coin and bowling cases out, 'fee for each', money-only decimals). Lead narrowed the airport-shuttle prices so a round trip never costs more than two one-ways.
- 14:25 Blind solve wave-2 le2 + ineq: 320 of 320 match the key. Lead fixed the case slips it flagged (robotics 'practice field' -> 'practice area'; piano hour vs half-hour price gap; quilt price; coin collector setup now says collector values). Template review T4: PASS after 4 fixes (back-referencing definitions filtered, a key odd by form, cooling tea at '0 degrees' dropped, money cents). Blind solver T4 launched (400 items).
- 14:26 Template review T8: PASS for all 11 after fixes (pulse case read badly on coverage_equation; a '60 hours in a minute' explanation; two-increase frame after a tip; wrong-direction names). The frozen parent rr.rate_convert carries the same '60 hours in a minute' sentence (cannot change it; noted). Blind solver T8 launched (440 items). rr.rate_product_alt2 serving failure sent to the wave-2 small-topics reviewer.
- 14:29 Blind solve T4: 400 of 400 match the key. Sent back to the T4 writer: a form giveaway in interpret_x_intercept_alt2 (the key the only 'Y is 0 when X is' option), implausible run-out times, 'what is the value' asked between gridlines, and wording slips.
- 14:30 Blind solve T8: 439 of 440 match the key (Q241 solver slip; key checked right). Giveaways found and sent back to the T8 writer: symbolic_volume_alt2 key the only option with both 2 and k (24 items); systems key the only option showing the stated sum (18); pct key the only option under 2 (3); an aquarium top ambiguity; wording.
- 14:40 Template review T2 wave 2 (nlfunc): PASS after fixes (landing frame used for caught objects; a 100% rate; rounded tables that looked linear; exp_steps_alt2 keyed the largest value 66% of the time, now about a third each; duplicates in vertex_value/quad_fit halved; 'its' for people; an exp_rate_alt1 wrong-answer name that was not honest; interpret_initial_alt2 two-key clash in 0.9% of employees draws). Blind solver T2w2 launched (280 items). Open for task 5: REPLACED sibling exp_steps_alt1 table frame keys the largest value in 100% of draws.
- 14:44 Blind solve T2w2 (nlfunc): 280 of 280 match the key. Sent back to the reviewer: an off-by-one in a wrong option ('least estimate' used f(n-1)); generic axis titles, and the y title drawn over long tick labels (shared plot code, figures only); fountain wording; sourdough mass growing 30% an hour.
- 14:52 T6 blind-solve fixes done: predict_from_line_alt3 grid-ins now land on a gridline at the asked x (option_check enforces it); best_model_alt2 names the launch moment and introduces the object; option precision matches the equation; flight, spring, trail and maple cases given realistic intercepts (new per-case limits['intercept'] in _scatter). status COMPLETE, serving 302 ok. The quick-check structure failure on wave-3 tvdata.scaled_fit_alt1 was sent to the W3f writer.
- 19:50 **Task 3 owner targets met** (tuning lead; tools/scenario_measure.py --sittings 300 --sets 200, final tree at 14:21 with 1,158 templates and 129 variants):
  - Target 1, same situation twice in a 44-question section: 64% to **0%** (module 24% to 0%; paper section 60% to 2%).
  - Target 2, same family and situation across 5 sections: 34% to **0%**.
  - Lever 2 (situation-aware serving) alone was enough. Shares stay at 0.6, no more families are needed, and the 1,000 cases are kept.
  - Production-path check (10 learners x 5 sections through api_tests.fresh_module): 0 of 50 sections and 0.0%; with the feature off, 50% and 32.4%. Side effect: returning learners got about 8% fewer word problems in sections 2 to 5.
  - fresh_module: no noticeable slowdown, at most about 0.1 s.
  - Files: satbank/scenarios/situation.py (new), server/practice.py, server/blueprint.py, tools/scenario_measure.py, satbank/serving.py (set-share helper).
  - To rerun on the final tree.
- 19:50 Wave 3 written by 7 writers: 37 new variants at 0.6 (W3a ovd 6, W3b nlfunc 4, W3c lin/lin1 5, W3d pct/rr 4, W3e le2/ineq 6, W3f tvdata/nleq 5, W3g sstat/sys/area/prob 7). 7 families skipped with reasons. Seven fresh reviewers launched.
- 19:50 Task 5 fillers: 16 corrected siblings registered in REPLACED, with unnamed fillers going to 0, e.g. lat.shadow 355/1000. Fresh reviewer launched. exp_steps_alt1 table frame fixed in place (not live yet): key largest 100% to 32%.
- 19:50 Task 4 review fixes done: zone filter (Warm-up over 80% odds 99% to 71%; Challenge under 50% 98% to 69%); per-sitting salt (a second sitting shares 1.96 of 7 grammar types, was 7 of 7); weight floor with a warning. m2_repeats exit 0, sec_diversity exit 0. Trade-off: second FSS practice sets repeat a type in 50% of sets (0 before this fix, 95% originally).
- 19:50 Reviews passed: T8 (all fixes from its blind solve in), T4 (blind-solve fixes in), T2w2 (blind-solve fixes in; the plot.py y-title fix is opt-in, fit_title=True, so existing figure fingerprints stay stable), W2small (pass), T6w2 (pass), T5 (pass).
  - Lead decisions: rr.rate_product_alt2 variant line dropped, because its long_run frame is medium work in a hard slot. Grocery-delivery setup now names standard and express. The soil sampling 'what' is 'the sampling cylinder'.
  - Blind solvers launched: W2small 360, T6w2 120, T5 520 (two solvers).
- 19:53 Blind solve W2small: 360 of 360 match the key. Realism and wording flags sent back to its reviewer (dough lasting 28 h, 12-hour jobs, 'items' for services, 'the two items'). T5 blind part A: 260 items answered, 3 minor flags; scoring waits for part B.
- 19:56 Blind solve T6w2: 120 of 120 match the key, but 2 giveaways found in residual_alt2: the key is always the positive twin of a negative option, and the two big options subtract to the key. Sent back to its reviewer with realism fixes (taxi and rail fares, child heights, trail times).
- 19:58 Blind solve T5 (ovd + prob, two solvers): 520 of 520 match the key. Flags sent back to its reviewer: box_read asks for an exact quartile between gridlines; the added dot-plot value is always above the max (mean always rises); a shift above a case's range; an axis noun. Lead reworded ds.residential_street.car_speeds (no playground; a street with speeding complaints).
- 20:06 Review W3g: 6 of 7 PASS (fixes: round options in table order, subscriptions out of model_purchase). Lead dropped the prob.two_way.nearest_row_alt3 variant line (asking which survey round is nearest a share has no purpose). The library survey trait now names the library. Blind solver W3g launched (280 items, prob.nearest_row items to be ignored).
- 20:08 T5 blind-solve fixes done: box_read_alt2 says 'closest to' unless the key is on a gridline (937 of 1,000 draws); the value added to a new data set falls above, below or inside the data, so the key mix now has three answers (was two); the shift goes both ways and is 2 to range/6; axis 'Number of X'. ovd status COMPLETE, quick PASS.
- 20:09 Review W3d: PASS. Fixes:
  - rr.convert_alt2: hard frame keyed A 87%; official 3.8's square-root traps restored.
  - rr.convert_alt2 and rr.pop_density_alt1: padding of non-money options.
  - rr.pop_density_alt1: an antecedent, and a decimal-slip run that marked the key.
  Lead calls:
  - The hard frame stays: same key idea and traps as official 3.8. More area convert cases are wanted.
  - The 'x1,760 twice' magnitude trap stays: official items print such traps, and removing it would make the key the largest option in about 30% of draws.
  Blind solver W3d launched (160 items).
- 20:10 Blind solve W3g: 280 of 280 match the key. Real defects sent back to its reviewer: scale_two_way_alt2 estimates not whole in 20 of 40 with no rounding instruction (4 do not fit a grid-in); purchase_solve_alt1 grid-in keys of 6 characters; options larger than the stated total count; a comma clash in a two-equation option; per-person counts.
- 20:10 Blind solve W3d: 160 of 160 match the key. Wording flags sent back to its reviewer (pop_density 'If the cost ... is 45.50' template-wide; a pepper-seed antecedent; 'Friday's packages'; a duplicate; channels that do not fit an app).
- 20:14 W2small blind-solve fixes done (run-out guard by period, 'about' cases out, case nouns for services, jobs 4 to 8 hours, comma, fountain basin). Lead unregistered rr.rate_product_alt2 and prob.two_way.nearest_row_alt3 from their topics, not only from VARIANTS (they had pulled probability's easy floor to 29%); probability and rr status COMPLETE again.
- 20:15 Review W3f: PASS after 4 fixes: container ship out of the speed graphs; back-to-back flat stretches refused; no square gym floors; format mix 70/30 to match the parents. Blind solver W3f launched (200 items).
- 20:16 Review W3a: PASS after 6 fixes: wording; dollar means print with cents; fractional count ticks refused; sums of temperatures and speeds print bare. Blind solver W3a launched (240 items).
- 20:18 Review W3e: PASS after 8 fixes. Two wrong-option giveaways: the key sat apart from three bunched options (outlier count 37 to 0 per 1,000), and value_in_range keys sat far from bunched wrong values (171 to 64 of 760). Also fixed: an upside-down band in 221 of 1,000 draws; recorded ranges too narrow to be realistic in 315 of 1,000; 'more than 3 but less than 5 rooms'; tense; money cents. Blind solver W3e launched (240 items).
- 20:19 W3d round 2: blind-solve fixes in (pop_density stem now a plain sentence; keys of 1 refused; 'packages delivered on Friday'; channels that fit the actor; 'each cargo box'). Lead fixed two cases: the delivery van's daily-route gallons are now 3 to 12 (max about 290 miles); curtain lengths step by 6 inches.
- 20:19 Blind solves: W3a 240 of 240, W3f 200 of 200.
  - W3f graph_statement_alt2 found a real 'two' defect: the peak sits on the window boundary in 12 of 40. Sent back to the W3f reviewer.
  - W3a fixes sent (a grid-in key of 7 characters; the 'four separate records' wording; 'Calories (calories)').
  - W3g round-2 fixes in:
    - scale_two_way_alt2 now says 'Round your answer to the nearest whole number' when needed.
    - Grid-ins over 5 characters refused.
    - Count options at most the total count.
    - The two equations are joined with 'and'.
    - Counts per person capped at 2 to 6.
  - **Found in a live template (not changed; existing templates are frozen):** the parent sstat.scale_two_way asks for an estimate that is not whole, with no rounding instruction, and grid_equal marks the exact value (e.g. 269.09 against 269) wrong. To report to the owner.
  - Lead started a sweep of every new template for grid-in keys over 5 characters.
- 20:21 Blind solve W3e: 240 of 240 match the key, but it found a real giveaway in ineq.band_from_extremes_alt2: only the key used both the stated min and max (27 of 40). Sent back to the W3e reviewer with the wording and case fixes.
- 20:26 W3a blind-solve fixes in: grid-in keys over 5 characters refused; 'four different groups'; 'Calories' once; wider score spread; group means from the middle half of the range. ovd status COMPLETE, quick PASS.
- 20:26 Task 5 fillers review: PASS after 8 fixes.
  Two defects in **live parents**, which their REPLACED siblings now fix in serving; the parents stay frozen:
  - lat.isosceles exterior frame: the stem contradicts the figure (x is the apex in the figure, a base angle by the text), so the key is wrong in about half its draws.
  - pct.change: the key is computed from an unrounded new value (316.8) while the stem prints 317, so it is wrong in 19.7% of draws.
  Other fixes:
  - a half/double tell in 5 siblings (key-only from 29 to 49% down to 0%);
  - a size tell in factored_equation (largest magnitude wins 45% to 34%);
  - implausible table values (lows up to 202 °F, rain up to 224 inches);
  - 'the values of 33 values'.
  Residual: the freq_two_groups median frame keys B about 50%.
  Blind solve launched (480 items, two solvers).
- 20:26 Review W3b: PASS after fixes.
  - exp_evaluate_easy1_alt1: the key was the only 'unround' number in 577 of 1,000 draws; now 0 (the parent does this in 285 of 1,000).
  - exp_anchor_alt2: the key start was the rounder number; now balanced.
  - Wording fixed: doubled time phrase, unclosed aside, tense.
  - y_intercept_easy2_alt2: its bare frame now carries a computed slip.
  Found in a live template, not changed: nlfunc.y_intercept_easy2's bare MCQ frame has the key as the only option not printed on the page (a task 5 class tell).
  Blind solver W3b launched (160 items).
- 20:28 Lead sweep of grid-in key length (459 new templates, 200 seeds).
  - Scenario templates: the ones the blind solves flagged are fixed; only 1 to 4 in 400 draws remain (le2.mixture_solve_alt2, nlfunc.exp_steps_alt2).
  - **Pre-existing in live parents, which their task-5 siblings copy:** grid-in keys longer than Bluebook's 5-character box:
    - pct.repeated_rate 63 of 69 grid-ins (e.g. 787500);
    - pct.increase_decrease 24 of 93;
    - rr.rate_product 34 of 123 (120000);
    - rr.exchange_fee 11 of 28 (2234.4).
  - The app's grid-in field takes 7 characters (question.js maxlength 7), so students can enter them; it is a fidelity gap, not a grading bug.
  - Not changed (existing templates are frozen). To report to the owner.
- 20:28 W3e blind-solve fixes in: band_from_extremes_alt2 now has at least two wrong options printing both values (key never the odd one out over 1,000 seeds; option_check enforces it). The parent and official 1.11 carry the same 'only the key prints both values' pattern; the parent is frozen. Table stems name the fixed charge. Paint and trivia cases fixed. Both topics COMPLETE.
- 20:29 Blind solve W3b: 160 of 160 match the key, with no none, two, odd or giveaway flags. Voice items and duplicates in 40 draws (5 exact) sent back to its reviewer.
- 20:31 Blind solve fillers (task 5, two solvers): 479 of 480 match the key (Q364 solver slip). Page defect found in lat.perp_transversal_alt1: the perpendicular is neither stated nor marked. Sent back to the fillers reviewer with parent-text slips. T6w2 residual fixes in: negative keys now 203 of 400 (was 0); the sign-twin giveaway 61% to 0; subtract-two-options 16% to 0; dot spread capped; pediatric heights now 2 to 2.5 in a year. Blind re-solve T6w2b launched (120 items).
- 20:33 W3f blind-solve fixes in (peak-on-edge refused and checked; paint intercept; short stops; 'each poster'; repeats). **Found in live templates:** tvdata.graph_statement (246 of 1,000 draws) and graph_statement_alt1 (272 of 1,000) have two defensible answers, because the peak sits on the 'last N minutes' window edge. A corrected-sibling fixer was launched (task 5 pattern). Blind re-solve W3f-r2 launched (200 items).
- 20:34 Review W3c: PASS after 6 fixes. The main one: percent_original_alt2's key was the only round option in 36% of draws, now 13%. Also antecedent gaps (a _named filter), a comma, slope ±1, keys equal to printed numbers, and the first mention of 'the coat'. Blind solver W3c launched (200 items). The same antecedent filter was sent to the T4 writer for scenario.py.
- 20:36 Blind re-solve T6w2b: 120 of 120 match the key, with no none, two or giveaway flags. The residual giveaways are confirmed gone. Three small figure and wording items sent back.
- 20:37 Blind solve W3c: 200 of 200 match the key, but it found a giveaway in lin.tiered_from_total_alt2: the key is the only option with a constant that is neither the first total nor 0 (all 40). Sent back with near-twin, rounding-midpoint and key-equals-price fixes.
- 20:37 Blind re-solve W3f-r2: 200 of 200 match the key, and the graph_statement edge cases are gone. Remaining 'two': square_equation_alt2 asks 'which value of s satisfies s² = 289' with −17 offered; sent back to be worded as a side length. Lead reworded the car-speeds case (a 25 mph limit, not 'complaints about speeding', since low draws undercut the setup).
- 20:38 Fillers follow-up done:
  - perp_transversal_alt1 now states the perpendicular in its stem. The parent's figure does draw the right-angle mark; the task-3 rasteriser skipped <path>, so the packet PNGs lacked it.
  - Parent-text slips fixed in the siblings: 'an album'; bill and price ranges; shops that sell the item; 'traveling'; chorus and hiking club; 'books read by'.
  - The rounding split in table_share is refused.
  - Gates PASS and COMPLETE; serving 308 ok.
- 20:38 T4 antecedent filter in (8 cases out of the actor-and-scene templates, plus the lin1 _BACKREF phrases); lin and lin1 PASS and COMPLETE; serving 308 ok.
- 20:38 W3b follow-up done: the person named consistently; 'that first survey' case filtered; 'Each poster is a rectangle'; −4(4)^x printed in SAT style in the sibling; bare options. Repeats in 40 draws stay at about 0.8 (limited by the cases' number grids). Gates PASS and COMPLETE.
- 20:39 W3f square_equation fix: every frame asks for the side length, and option_check requires it (a selftest fault is caught). nleq PASS and COMPLETE.
- 20:41 T6w2 last fixes in (axis titles without a doubled unit; sugar-cube temperatures under boiling; 'that depth' filtered). tvdata status shows CONTINUE only because of the in-progress graph_statement_alt3 sibling (official-stem draws); its fixer has been told.
- 20:44 graph_statement corrected siblings registered in REPLACED: alt3 for graph_statement, alt4 for graph_statement_alt1. Peak-on-edge went from 246 and 272 of 1,000 to 0. Gates PASS and COMPLETE. With the edge draws gone, 'maximum' became the false statement in 69% of draws (a tell); the lead asked for it to be rebalanced to about 50% in alt2, alt3 and alt4.
- 20:50 graph_statement rebalance done: 'maximum' is the false statement in 505, 512 and 524 of 1,000 for alt2, alt3 and alt4 (parents 500 and 492); peak on edge 0; tvdata gates PASS and COMPLETE, answers stable.
- 20:56 W3c round 2 done.
  - tiered_from_total_alt2: the key is the only option with its constant 382 of 382 before, 0 of 1,200 after.
  - percent_original_alt2: midpoint keys refused.
  - two_items: the key never equals a printed count or price.
  - Lead accepted about 0.15 near-twin pairs per 40 draws in percent_original_alt2; reducing it brings back the round-key giveaway, and the Builder already skips seen stems.
  - **Found in a live template:** lin.tiered_from_total keys the only option with its constant in 400 of 400 draws, and it still serves 40%.
  - A task-5 fixer was launched for corrected siblings of 3 live parents found today: lin.tiered_from_total, nlfunc.y_intercept_easy2 (the key is the only option not on the page) and sstat.scale_two_way (no rounding instruction; the exact value is graded wrong).
- 21:07 Corrected siblings for 3 live parents registered: lin.tiered_from_total_alt3 (key the only option with its constant: 400/400 to 0); nlfunc.y_intercept_easy2_alt3 (key the only option not on the page: 458/458 to 0); sstat.scale_two_way_alt3 (non-whole estimates without a rounding instruction: 976/1000 to 0). Gates PASS and COMPLETE; serving 311 ok. Final integration on the final tree is starting (heavy runs one at a time).
- 23:08 Final integration run (21:07 to 23:04, one heavy job at a time):
  - Passed: answers_stable (886 stable); serving (311 ok); scenarios (1,033 cases); status (1,198 templates, COMPLETE); full check (18,000 audited, 67,871+ distinct); m2_repeats exit 0; sec_diversity; scenario_measure; rw_bank; check-ui.
  - test_flow failed: in a 60-question probability practice set two neighbours shared an opening, then the same template ran twice. Causes, both in practice.build:
    - the task-3 situation cost (300 per earlier same situation, over the whole set) outweighed the template and opening weights;
    - a card served as a sibling was counted under the sibling's key only, so the pool ranking kept offering its parent (18 templates in 60 questions).
  - Fix (server/practice.py):
    - the situation cost looks back 22 cards (one module);
    - the pool key is counted as well;
    - a card repeating the previous template or opening loses to any card that does not.
    Result: 34 templates in 60, no back-to-back. Rerunning test_flow, scenario_measure, sec_diversity and m2_repeats.
- 01:26 (2026-12-08) **test_flow passes on the final tree** (exit 0, 'all good'). Bringing it green found real gaps that the serving swaps (task 3 VARIANTS, task 5 REPLACED) opened in paths that name a template. All fixed:
  - Mistakes drill came back empty when the mistake was on a served sibling (siblings were filtered out of the drill pools). drill.py now keeps siblings whose parent is in the bank.
  - An answer on a sibling now pays down a mistake recorded on its parent (progress.py). Before, old mistakes on a replaced template could never close.
  - Type notes follow a template to its sibling (drill.py, api_tests.py).
  - Templates a set names (a 'like' drill, chosen types, the student's mistakes, history and saved items, rematch and paper slots) serve as themselves or their corrected sibling, never a per-learner scenario variant: Builder.pinned (practice.py, drill.py, blueprint.twin_slots).
  - Contests serve no scenario variants: Builder.variants=False (compete.py, drill.py for contest sessions). Contest rematches now store the served template, not the slot's name: storing the name had regenerated the uncorrected parent at a seed chosen for the sibling, in a different format.
  - Look-alikes and tier siblings no longer offer a serving sibling (blueprint.py); 'pct.change' had offered its own sibling as a look-alike, so a Mix-up served it twice in a row.
  - Set twins walk 120 seeds, not 40, for the sharer's trap (sets.py). The task-5 trap-name corrections made some names rarer: circle.convert's 'halved the radius instead of doubling it' is on 10% of draws.
  - Practice: the situation cost is windowed to 22 cards, the pool key is counted, and back-to-back template or opening repeats lose (see 23:12).
  - Checks updated to compare served keys through the sibling map: test_flow (probability coverage), checks/s3.py, s4.py, s5.py; s8.py's two messages now print the mismatch.
  - Measured: a named trap returns within 60 fresh seeds on 87% of scenario-variant draws, against 97% on parents (25 families). Contests now avoid variants; elsewhere a named trap the variant does not re-offer is simply drawn again later.
  The heavy checks are rerunning on this tree.
- 01:48 Final rerun on this tree, all exit 0: m2_repeats (no path repeats); sec_diversity (module 2 shares 0.00 of 7 grammar types with module 1); scenario_measure (section same situation 0%, across 5 sections 0%, set of 10 0%, set of 20 8%); grading_sim; serving (311 ok); rw_bank; check-ui. Trap audit for the task 5 final numbers running.
- 01:49 Task 5 final, math trap audit on what students are served (1,014 templates, REPLACED parents left out; before = the 886-template baseline). Per 1,000 MCQ draws, before -> after:
  - labels: L_generic 5.2 -> 0.5; L_dup 30.2 -> 3.7; L_frame 52.2 -> 0.2;
  - giveaway signals on the key: G_odd 21.7 -> 7.6, G_hub 21.8 -> 8.3, G_mid 19.4 -> 8.2, G_outlier 13.0 -> 6.4;
  - implausible: P_prob 2.2 -> 0, P_pct 1.4 -> 0, P_angle 0.9 -> 0;
  - templates with one key letter on 70%+: 84 -> 1 (on 100%: 29 -> 0).
  Pull list written: spec/meeting-2026-12-07/PULL-LIST.txt (267 changed, 175 new, plus the list itself). **Tasks 1 to 5 staged and tested.**
- 02:13 Tasks 6, 7, 9 done.
  - Task 6: branded cards staged. Lead viewed the sample PNGs (figure, R&W passage, table with the answer, grid-in). check-ui ok, no em dashes. test_flow passes on the final tree with the cards in (exit 0, 'all good'). Not yet run in a real browser: none on this box.
  - Task 7: video script.
  - Task 9: VPS plan.
  PULL-LIST.txt has these files appended.
- 02:16 rw_bank passes on the final tree with task 6 in.

## Deploy blocker (laptop, 2026-12-08 09:15): retired templates on the question of the day
State: fixed and tested on the final tree (all exit 0, 10:32): test_flow 'all good', rw_bank, m2_repeats (no path repeats), grading_sim (all checks pass), check-ui.

1. **daily.py.** The question of the day keeps its date-to-template pick (`_pick`, unchanged) and serves it through `served()`.
   - `served()` maps a task-5 REPLACED parent to its corrected sibling (chains followed) and walks the sibling's seeds until the slot's format fits.
   - No scenario VARIANTS apply, so the day's question is one question, the same for everyone.
   - The R&W daily goes through `served()` too (0 R&W templates are retired today).
   - Stored answers still rebuild from their own (template, seed).
   - Today to +60 days: 30 of 122 Math picks land on a REPLACED parent; 0 are served.
2. **Date-proof checks.**
   - `checks/s3.py daily_never_retired`: today to +60 days, both Math slots and the R&W slot. It asserts no REPLACED key and that the span really holds REPLACED picks.
   - The like-drill check now also runs with `daily.local_now` and `deps.live_days` patched to the first day whose grid-in pick is a REPLACED parent (2026-12-11 today).
   - Both pass.
   - The blocker hid a second bug, also fixed: drill validation, and the template ring in `drill._pick`, only knew catalogue pool names. A 'like' twin of a sibling (the day's lin1.then_value_alt1) was refused: 422 'unknown template', then pool_empty.
3. **Other paths** (audit agent; every site classified in its report). Fixed, all serving the REPLACED sibling, never a variant, keeping each slot's tier and format:
   - new diagnostic sittings (forms.json: 47 of 200 positions are retired parents, every form affected);
   - new shelf mock sittings, module 1 and module 2 (mocks.json: 100 of 462);
   - printed fixed forms (api_exports);
   - fresh set twins (sets._twins and _marks);
   - worked examples (api_bank.example, drill._example, api_plan trapsheet);
   - the 'same setup, another question' axis (drill.more);
   - Spot the Trap (api_review.spot);
   - contest trap families (compete.trap_families: 33 entries would have dealt nothing);
   - paper board labels (papers._designed).
   Sittings already started or finished keep reading their stored questions unchanged.
   - Left as they are, on purpose: regenerating saved, reviewed, attempted or exported items from their stored (template, seed); surveys.
   - **Owner decision:** an EXACT share (sets.serve exact, shared exact tests) hands the taker the sharer's own item, which can be a retired parent, including the wrong-key ones (pct.change, lat.isosceles). Map it, or keep 'exact' exact?
   - Also hardened: a rematch or official slot walks its own tier and format up to 5 times before any other shape (one run had served easy grid-in for a medium multiple-choice slot).
4. **Files:** see spec/meeting-2026-12-07/BLOCKER-FILES.txt.
