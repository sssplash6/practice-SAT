# Admin stats renovation: report

2026-11-19, the VPS admin session. Brief: `spec/admin-stats/BRIEF.md`. Inventory taken first: `spec/admin-stats/INVENTORY.md`.

## What each panel answers

Every stats page takes the same filters, kept in the address so a view can be shared:
**Dates** (Today, 7, 30 or 90 days, or Custom From and To; 30 by default, at most 366 days),
**Group** (any group, or No group), **Subject** (Math, R&W, both), and on Students also **Search** and **Status**
(active this week, inactive 7+ days, not started, any risk, or one risk). The range is always compared with the
same number of days just before it.

### Overview (`/admin/`): is it used, by whom, is it working

| Panel | Answers |
|---|---|
| Tiles: Active students, Time answering, Questions, Accuracy, Tests finished | How much the platform is used in the range, against the period before (arrow and %); new sign-ups, time and questions per active student, flagged and live test sittings |
| Activity | Day by day (a week a bar past 92 days): students active, questions, time or accuracy; different students each week |
| Groups | The groups side by side: students, share active, time per active student, questions per student, accuracy, average score now and average change since the first test. A row filters to that group |
| Needs attention | How many students carry each risk (inactive 7+ days, score falling, behind on plan, flagged test), signed in but not started, approved but never signed in; each count opens that filtered Students list; the five most at-risk students |
| Weakest skills | Skills from weakest up (20+ answers, 3+ students), or each domain, in the range |
| Most-missed traps | The Math mistakes (the named wrong option) and R&W question types missed most, with how many students |
| Practice and tests | Time in practice against time in test sittings; section scores of the range in 100-point bands, Math or R&W |
| Most-reported questions | The questions students reported most in the range, open count, a link to Reports filtered to that question |
| Admin changes | The latest edits made from the admin pages |

### Students (`/admin/students/`): who is working, who is falling behind

One row per student, sortable by every column and 50 rows a page: last active, time, questions and accuracy in
the range, score now (R&W, Math, Total, or the one subject filtered), change since the first test, plan kept,
tests in the range with how many were flagged, and the risk tags under the name. A summary line counts each
risk and toggles that status. Export CSV (through `AD.csv`) has every column plus the range.

### Student (`/admin/student/?s=<ref>`): where are they weak, are scores moving

Dates and Subject filters; tiles for time, questions, accuracy, active days and tests against the period
before; Activity day by day (time or questions) with the 26-week calendar; Score history (every scored test and
logged score, Total from full SATs); Skills from weakest up (10, then Show all); Scores now with target and
change; Study plan (days kept as a strip, next 7 planned days, days to the SAT); Mistakes by trap and by the
cause the student gave; Tests (latest first, with integrity); then the account cards as before.

### What the numbers are (said on each page in a folding note)

- **Time** is time answering questions (`attempts.ms`, each answer at most 10 minutes). Nothing else is timed,
  so time on pages outside answering is not shown anywhere.
- **Accuracy** counts first answers only (`progress.COUNTED`).
- **Score now** is `estimate.current` (what the student sees); **change** is against the first scored sitting or
  logged score in that subject (two or more needed).
- **Plan kept**: of the active plan's practice and test days in the range up to today, the share where answering
  time reached 80% of the planned minutes (the done rule of `plan._summary`; overrides respected). It uses
  answering time on the admin's local days, so it can differ a little from the student's own plan page, which
  also counts other study time.
- **Risks**: inactive (no answer in the last 7 local days), falling (latest score 40+ under the one before, in
  either subject), plan (under 50% kept with 4+ planned days so far), flagged (a flagged test sitting in the range).

Dropped as not supported by the data: page time and sessions outside answering, sign-up funnels beyond
`learners.created`, and any dropout reason.

## Endpoints

All behind `reports.admin` (the stats router has the guard itself and is included in `api_admin`'s guarded
router). Students only by `ref`.

| Route | What | Change |
|---|---|---|
| `GET /api/admin/overview?range&group&subject&q&status` | tiles, series, weeks, mix, bands, by_group, attention, log | replaced (was fixed 7/30 days, group only) |
| `GET /api/admin/overview/skills?...` | skills, domains, traps, reported | new; the page fetches it beside `/overview` |
| `GET /api/admin/students?range&group&subject&q&status` | one row per student, risks counts | replaced (was all-time, no filters, a score read per student) |
| `GET /api/admin/students/{ref}?range&subject` | as before plus `stats` (days, calendar, totals, skills, traps, causes, tests, plan, history, change, risks) | extended; the old `weak` list is gone (the page uses `stats.skills`) |

A bad `range`, `subject` or `status` is a 422.

## Files changed

- `server/admin_stats.py` (new): the filters, the per-day reads and their cache, bulk scores, sittings, plans,
  traps, reports, the three views.
- `server/api_admin.py`: old `_roster`, `students`, `overview`, `_weak` removed; `student()` takes `range` and
  `subject` and adds `stats`; the stats router included at the end. `detail()` (also used by the parent view) unchanged.
- `server/db.py`: two indexes in `init()` (below). No other schema change.
- `server/checks/admin.py`: the stats routes behind the guard, every filter checked against hand counts, bad
  filters 422, the bulk scores equal `api_me.scores` for every student.
- `web/admin/admin.js`: `AD.filters` (the shared filter bar on `UI.filterBar`, with a Custom dates popover),
  `AD.query`, `span`, `before`, `delta`, `hours`, `signed`, risk tags.
- `web/admin/admin.css`: a few rules for the stats pages (risk tags, sub-headings, filter line).
- `web/admin/index.html`, `web/admin/students/index.html`, `web/admin/student/index.html`: rebuilt. These three
  no longer carry `data-nofold` on `<main>`, so their method notes (`.help`) fold.
- Not touched: `satbank/topics`, `material/`, `tools/math_wave.py`, `spec/math`, `spec/rw`, `web/assets/*`.

## Cost and indexes

- Answers are read one local day at a time over the new covering index `attempts_stats` (at first), so each
  day's GROUP BY sorts a few thousand rows rather than the whole range. Finished days are kept 10 minutes per
  worker, today 30 seconds; a changed group, subject, status or search re-slices in Python.
- Wrong answers for the trap lists come from the partial index `attempts_miss`.
- First and last answer per student: two index seeks per learner in one statement (was a full index read).
- Scores: one read of the scored sittings and one of the logged scores for everyone (was `api_me.scores` per
  student, about 6 queries each).
- Nothing runs once per student.

```sql
CREATE INDEX IF NOT EXISTS attempts_stats ON attempts(at,learner,topic,correct,ms,repeat,disputed,void);
CREATE INDEX IF NOT EXISTS attempts_miss ON attempts(at,learner,topic,norm,template,reason,miss_kind)
  WHERE correct=0 AND repeat=0 AND disputed=0 AND void IS NULL;
```

## Timings

Measured on the seed (300 students, 200,016 answers, 60 days). Requests run in-process through TestClient
(`~/scratch/admin/timing.py`); "cold" means the day cache was cleared first, "warm" is the median of 5 repeats.
The box load average was 1.1 to 1.2 on 4 cores. The list is in `~/scratch/admin/timings.txt`.

| Request | Cold | Warm |
|---|---|---|
| Overview, 7 days | 100 ms | 76 ms |
| Overview skills, 7 days | 67 ms | 32 ms |
| Students, 7 days | 94 ms | 72 ms |
| Student page, 7 days | 51 ms | 53 ms |
| **Overview, 30 days (default)** | **262 ms** | **127 ms** |
| **Overview skills, 30 days** | **276 ms** | **109 ms** |
| **Students, 30 days** | **222 ms** | **81 ms** |
| **Student page, 30 days** | **51 ms** | **51 ms** |
| Overview, 90 days | 470 ms | 175 ms |
| Overview skills, 90 days | 469 ms | 185 ms |
| Students, 90 days | 298 ms | 108 ms |
| Student page, 90 days | 62 ms | 66 ms |
| Overview, Weekend group, R&W, 30 days | 223 ms | 82 ms |
| Students, any risk, 30 days | 197 ms | 90 ms |
| Students, 90 days, Math, inactive | 336 ms | 104 ms |
| Tests, 7 days (unchanged) | 16 ms | 14 ms |
| Access (unchanged) | 7 ms | 7 ms |

The old endpoints on the same seed took 749 ms (overview) and 1,059 ms (students).

Every view of 7 and 30 days stays under 300 ms, even cold. Ranges of 90 days or more go over it when cold
(Overview about 470 ms): reading answers costs about 4 ms per day of range on this seed. They are under 200 ms
once the days are cached.

The first stats request in a new worker also loads the bank catalogue once (about 120 ms here, up to 500 ms
under load). When the box was busy (load 3 to 7 during the other tab's work), the 30-day cold Overview ran
250 to 470 ms.

If longer ranges matter, the next step would be a daily rollup table. That is a schema change, so it was not done.

## Tests

- **`server/checks/admin.py` passes** (on a scratch database, and inside `test_flow.py`). What it covers:
  - every stats route returns 403 without the token;
  - every filter (7 days, 30 days, custom, today, at most a year, a future start, group, subject, search, status)
    against hand counts;
  - bad `range`, `subject` and `status` return 422;
  - the tests trend counts a full SAT once;
  - traps, skills, per-day series, groups, risks, plan and scores;
  - the bulk scores equal `api_me.scores` for every student on the board;
  - no learner id in any response.
- **`server/test_flow.py` ended "all good" (180 ok lines, exit 0)**, with 2 sub-checks swapped out by a scratch
  wrapper (`~/scratch/admin/flow_wo_orders.py`, `s5_runner.py`). Both fail on the bank as it stands today, not
  on this work, and need the math lead (`satbank/topics` is theirs):
  1. **S3 `like_drill`.** It builds a set of 5 questions like today's question of the day. Today that is
     `nleq.graph_solution`, which now produces only 2 distinct questions across 399 seeds, so the drill returns
     409 `pool_empty`. The template is in `satbank/topics/nonlinear_equations_and_systems`, which has uncommitted
     edits. The first full run of the day passed S3.
  2. **S5 X2 `orders`.** It asserts that each of the Algebra module-1 pool's templates comes first at least once
     in 200 seeded shuffles. With 79 templates, about 79 × (78/79)^200 ≈ 6 are expected never to come first, and
     6 don't. This is deterministic (fixed seeds, no database), so it fails with or without this work. It needs
     more draws, or a check that suits a larger pool.
- With those two left in, the plain `test_flow.py` stops at whichever one it reaches first.
- `python3 tools/check-ui.py`: ok. No em dashes in the changed files.

## Independent review

A fresh subagent (not the builder) audited the work on a copy of the seed, with its own SQL. Its scripts are in
`~/scratch/admin/review/`.

**Verified correct by the review**

- **Auth:** all 26 `/api/admin` routes carry `reports.admin`. Every GET returns 403 with no token or a wrong one.
  No `a:` id appears in any response.
- **Safety:** CSV goes through `AD.csv`. Pages set text with `textContent`, so names cannot inject HTML.
  `check-ui.py` passes and there are no em dashes.
- **Aggregates:** checked over 10 filter combinations against its own SQL, and all match: tiles and their previous
  period, every per-day series row, trap counts, group rows, each student's answers, minutes, accuracy and active
  days, and the student page's totals, days and skills. `admin_stats.scores` equals `api_me.scores` for all 300
  seed students. Day boundaries are right (Tashkent midnight is 19:00 UTC).
- **Query plans:** the per-day reads use the covering index, and nothing runs a query per student.

**Found, and fixed**

1. **"Tests finished" compared sittings with sessions.** The previous period counted both halves of a full SAT, so
   the seed showed 588 vs 643 (▼ 9%) when the truth was 588 vs 502 (▲ 17%). Now both periods use `sittings()`,
   and `checks/admin.py` covers it.
2. **Every Math trap was labelled with one arbitrary skill** (`MAX(topic)`). A trap seen in several skills now says
   "N skills". The seed reuses mistake names across topics, so it shows "19 skills" there. Real data names a
   mistake per template.
3. **A custom range starting after today ran past today.** The start is now clamped to today, and the check covers it.
4. **The student page read platform-wide data for one student.** The trap and cause reads forced the platform-wide
   index (84,000 rows over 90 days); they now go through `attempts_at_learner`. Scores, sittings and logged
   scores are now read for that student only.
5. **Plan "kept" days near the line differed from the plan page.** Minutes are now rounded as the plan rounds them,
   and the docstring and this report say plainly that the plan page also counts repeats and word reviews.
6. **Filters ignored in places:**
   - "live now" counted the whole platform under a group filter;
   - the reported questions were cut to 40 before the subject filter;
   - Overview had no Status control (it has one now);
   - the Tests tile link was wrong for a past custom range (it now opens only for a range ending today).
7. **Minutes summed after per-day rounding** (1 or 2 minutes off). Now the milliseconds are summed first.
8. **The cache sweep could crash** when another thread wrote to the cache mid-sweep. It now walks a copy.
9. **Screenshots:**
   - the student page's columns were unbalanced (Compete and Words moved left);
   - the Activity control wrapped on a phone (fixed before the review's last look, on its own row now).

**Left as is**

- On a phone the Groups table scrolls sideways inside its card (UI.table's scroll shadow marks it).
- The admin bar's nav scrolls and cuts "Reports" at 390 wide (it predates this work).
- The "Sent 2 reports" line shows report titles as stored.
- The day cache is per worker, so with 4 workers a view is often cold. The cold timings below are the honest
  figure.

## Screenshots

`~/scratch/admin/shots/` on the VPS (1440 and 390 wide, two dark):
`overview-1440.png`, `overview-390.png`, `overview-weekend-rw-7-1440.png`, `overview-weekend-rw-7-390.png`,
`students-1440.png`, `students-390.png`, `students-risk-math-1440.png`, `students-risk-math-390.png`,
`student-1440.png`, `student-390.png`, `student-busy-90-math-1440.png`, `student-busy-90-math-390.png`,
`overview-1440-dark.png`, `student-1440-dark.png`.
Fixed after looking: Overview wider than a phone (long template ids), the Groups table squeezed into a column,
risk tags crowding names, a students table past the card's edge and 26,000 px tall (now one score number, 50
rows a page), the Tests table cut off on the student page, an empty Filters button on a phone, the Custom dates
popover not opening, a custom range shown raw until a reload.

## Before deploy (the laptop)

1. Pull and deploy as usual; no migration step. On first start `db.init()` builds the two indexes. On the
   200,000-answer seed they took 0.41 s (`attempts_stats`) and 0.24 s (`attempts_miss`); production scales
   with its answer count, and the file grows by the indexes' size: on the seed 19.3 MB (`attempts_stats`) and
   14.1 MB (`attempts_miss`) per 200,000 answers, beside 130.7 MB for the table itself. The first worker to start builds them; the others find them there.
2. The first stats request in each worker also loads the bank catalogue for skill names (about 0.3 to 0.5 s once).
3. Nothing else: no new settings, no new tables, no data change.

## Seed and tools (VPS only, not in the repo)

- `~/scratch/admin/seed.py`: the fictional academy (300 students in 4 groups and 30 without, 30 approved never
  signed in, about 200,000 answers including test sittings' own, about 1,500 sittings with scores and
  integrity, about 140 plans, 180 reports, 60 days). Names and addresses are made up (`@example.com`).
- `~/scratch/admin/timing.py`, `shots.py`, `interact.py` (clicks through the filters), `pw/` (Playwright 1.65.0),
  `libs/` (Chromium's missing system libraries, unpacked locally).
