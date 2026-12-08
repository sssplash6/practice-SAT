# Admin stats renovation

Owner: the VPS admin session (satgen, tab "admin", Opus 5.5 high). Asked by the user 2026-11-19:

> admin panel stats suck, i can see how much hours spent on platform across all users, i can see total time spent by a student in overview, i cant filter, fully renovate the stats panels, they should tell more about the platform and students in needed way.

## What exists (built 2026-11-01, live on prac.fsat.io)

- **Server:** `server/api_admin.py` (overview, students, student detail and PUT, access, tests, log). Guard: `reports.admin` covers every route.
  - Students are addressed by `ref` = sha256(id)[:16], never the raw `a:` id, because that id can be a credential.
  - Group = `email_allow.grp` of the student's address.
  - "This week" = local midnight 6 days ago by `X-Tz`.
  - Check: `server/checks/admin.py`.
- **Pages:** `web/admin/` (Overview at `/admin/`, students, student, access, tests, reports), with a shared bar in `web/admin/admin.js` (`AD.nav`).
  - Students, Access and Tests already keep their filters in the URL.
  - `AD.csv` has a formula-injection guard.
- **Data:** `server/db.py` (`attempts`, `tries`, `sessions`, `practice_seen`, `plans`, `plan_days`, `plan_marks`, `earned`, `email_allow`, `outside_scores`, `reports`, `flags` and more).

**Inventory first.** Before designing anything, list what the database records and what each admin endpoint returns today.

## Goal

Every stats panel should answer what a teacher or the director actually asks. Platform health:
- Is it used?
- By whom?
- Is it working?

And per student:
- Who is working?
- Who is falling behind?
- Where are they weak?
- Are scores moving?

**Everything filters:**
- date range (presets plus custom)
- group
- subject (Math, R&W, both)
- student search
- status

Filters live in the URL so a view can be shared.

Ideas to choose from (use what the data can honestly support, drop what it cannot):

- **Platform:**
  - active students per day and week;
  - time on the platform and questions answered over time;
  - accuracy over time;
  - practice vs tests;
  - tests taken and score bands;
  - new sign-ups;
  - the most-missed skills and traps, by subject and domain;
  - the most-reported questions.
- **Groups:** side-by-side averages (activity, time, accuracy, score, score change).
- **Students table:** sortable by
  - last active;
  - time in range;
  - questions;
  - accuracy;
  - current R&W, Math and total;
  - change since start;
  - plan adherence;
  - mocks taken;
  - integrity flags.

  Risk flags: inactive 7+ days, falling score, low plan adherence, flagged sittings.
- **Student page:**
  - activity calendar;
  - time per day;
  - score history;
  - skills from weakest up;
  - recent sittings;
  - mistakes by trap;
  - plan progress.

## Constraints

- **Design:** product UI. Calm and uncluttered: few visible controls, room between groups, no dashboard clutter.
  - Reuse `web/assets/ui.css`, `ui.js` and `web/admin/admin.css`.
  - Buttons only `.pill` / `.btn` / `.quiet` (see `CLAUDE.md`); run `python3 tools/check-ui.py`.
  - Charts in plain inline SVG/JS, readable in light and dark, with no new external libraries.
  - No em dashes anywhere.
  - Long helper text folds (`FOLD_SEL`).
- **Cost:** SQLite with 4 workers. The database has locked under load before.
  - Aggregates must be bounded by the date range, use indexes, and never run one query per student.
  - New indexes go in `db.py` as `CREATE INDEX IF NOT EXISTS`.
  - No other schema change without saying so in the report.
  - Seed a realistic fictional database (300 students, 200,000 attempts, a few groups, 60 days) and keep each admin endpoint under about 300 ms on it. Report the timings.
- **Security:** every new route goes behind `reports.admin`, students only by `ref`, CSV through `AD.csv`.
- **Data:** fictional only. Production data is not reachable from this account; do not try.
  - Seed with a script in `~/scratch/admin/` and use `SATF_DB=~/scratch/admin/dev.db`.
- **Run it:** `cd ~/satbank && SATF_DB=$HOME/scratch/admin/dev.db SATF_ADMIN_TOKEN=dev-admin nice -n 10 .venv/bin/python -m uvicorn server.app:app --host 127.0.0.1 --port 3115`. Loopback only; 3110 to 3112 are taken.
- **Look at it:**
  - Screenshot every page at 1440 and 390 wide with Playwright (Chromium is already in `~/.cache/ms-playwright`; install the matching `playwright` package into `~/scratch/admin/pw`).
  - Fix what looks off before calling it done.
- **Scope:** `server/api_admin.py` (or a new `server/admin_stats.py`), `web/admin/**`, `server/checks/admin.py`, indexes in `server/db.py`.
  - Do not touch `satbank/topics`, `material/`, `tools/math_wave.py` or `spec/math` (the math wave runs in the other tab), or `spec/rw`.
- **Shared box:** this box serves the live sites, and the math lead runs here too.
  - Run tests and the dev server under `nice`.
  - No git, no deploy. The laptop pulls this back and deploys only when the user says so.

## Done means

1. **The pages, built and screenshotted:**
   - Overview rebuilt;
   - Students table rebuilt;
   - Student page rebuilt;
   - filters everywhere;
   - screenshots taken and fixed.
2. **Tests pass:** `server/checks/admin.py` extended for the new endpoints and filters. It and `server/test_flow.py` pass (under `nice`).
3. **An independent review is done.** A fresh subagent, not the builder, audits:
   - auth on every route;
   - aggregates checked against hand-written SQL on the seed;
   - query timings;
   - the screenshots.

   Fix what it finds.
4. **`spec/admin-stats/REPORT.md` is written, covering:**
   - what each panel answers;
   - files changed;
   - endpoints;
   - timings;
   - screenshot paths;
   - anything the laptop must do before deploy (new indexes build on first start; how long they take on 200,000 rows).
5. **Stop.** Write the last line of the Log below and launch nothing more.

## Every wake

Continue from the Log. If the usage limit stopped you, carry on where it left off.

## Log

- 2026-11-19 (user, from the laptop) brief written; session started in Herdr tab "admin".
- 2026-11-19 05:36 admin session: read the brief; starting the inventory.
- 2026-11-19 05:39 inventory written to spec/admin-stats/INVENTORY.md (tables the stats read, what each admin endpoint returns, the gaps). Seeding the fictional database next.
- 2026-11-19 06:00 seed built (~/scratch/admin/seed.py: 300 students, 200,016 answers incl. test sittings' own, 1,503 sittings, 142 plans, 60 days). Old endpoints on it: overview 749 ms, students 1,059 ms. New server/admin_stats.py (filters range/group/subject/q/status; per-day reads over new covering index attempts_stats, partial index attempts_miss; bulk scores, no per-student queries) replaces /overview and /students and adds /overview/skills and the student page's stats. In-process 30 days: overview ~300 cold / ~160 warm, skills ~250 / ~100, students ~180 / ~70, student ~90. Building the pages next.
- 2026-11-19 06:23 pages rebuilt (Overview, Students, Student) with shared filters in admin.js; screenshots in ~/scratch/admin/shots/ at 1440 and 390 plus dark, fixed: overflow on phone, crowded groups table, wide students table (now 50 rows a page), custom-date popover, empty Filters button. checks/admin.py extended and passing; test_flow.py running; independent review subagent launched.
- 2026-11-19 07:08 review done and its findings fixed (tests trend counted full SATs twice before; trap skill; future ranges; student page read platform-wide; live/reported/status filters; minute rounding; cache sweep). checks/admin.py passes; test_flow.py all good except two bank-side sub-checks (S3 like_drill: nleq.graph_solution gives 2 distinct stems; S5 orders: 79-template pool, statistical), both for the math lead. Timings at load 1.2: 30-day overview 262 ms cold / 127 warm, students 222 / 81, student 51; 90-day overview 470 / 175. REPORT.md written; dev server stopped. Done, stopping here.
