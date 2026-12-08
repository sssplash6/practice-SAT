# Admin stats: inventory (2026-11-19, before the rebuild)

## What the database records (the tables the stats can read)

| Table | One row is | Columns the stats use |
|---|---|---|
| `learners` | a student (or a parent's own account) | `id`, `name`, `handle`, `created`, `exam_date`, `target` (Math), `rw_target`, `current` / `rw_now` (typed scores), `minutes` (daily goal), `country`, `rating` / `rated` |
| `users` | a sign-in address | `email`, `verified`, `created`, `last_login`, `learner` |
| `email_allow` | an approved address | `email`, `name`, `grp` (the group), `added` |
| `attempts` | one answer, any mode | `learner`, `session`, `template`, `topic` (skill slug; `rw_*` is R&W), `difficulty`, `correct`, `reason` / `norm` (the trap an MC option names), `miss_kind` (the student's own cause), `ms` (time on it), `at`, `repeat` / `disputed` / `void` (the COUNTED filter), `guess`, `hints` |
| `sessions` | a practice set, test sitting, challenge or contest | `kind` (drill = practice; mock, section, module, paper, twin, custom, diagnostic, shared = tests), `subject`, `started`, `finished`, `abandoned`, `result` JSON (`estimate {low, high, mid}`, `right`, `asked`, `integrity`), `cfg` (`full.id` links the two halves of a full SAT), `qstate` (integrity stamps while live) |
| `outside_scores` | a logged outside score (Bluebook, the real SAT) | `day`, `math`, `rw`, `source` |
| `traps` | an open or fixed mistake | `label`, `topic`, `hits`, `opened`, `closed` |
| `plans`, `plan_days` | a study plan and its planned days | `plans.learner`, `archived`, `result`; `plan_days.day`, `kind` (practice, test, rest, off), `minutes` |
| `plan_marks` | a task ticked on a plan day | `status`, `minutes` |
| `reports` | a student's report about a question, word or page | `kind`, `template`, `seed`, `category`, `status`, `at`, `parent` (a reply thread) |
| `flags` | a question a student flagged in a set | `learner`, `topic`, `at` |
| `devices` | a signed-in browser | `label`, `method`, `created`, `last_seen`, `revoked` |
| `word_state`, `word_reviews` | vocabulary progress | counts only |
| `earned`, `guardians`, `admin_log` | badges, parent links, admin changes | counts, the log |

Not recorded: page views or time on pages outside answering. "Time" in every admin view is therefore
time answering questions: `attempts.ms`, each answer capped at 10 minutes (the existing convention).
There is no sign-up event beyond `learners.created` and `users.created`, and no dropout reason.

## What each admin endpoint returns today

| Route | Returns | Filters | Cost notes |
|---|---|---|---|
| `GET /api/admin/overview?group=` | tiles (this week vs last: active, questions, minutes, accuracy, tests, flagged, live, approved / joined, open reports), 30 days of answers per day, every group (students, active, questions each, all-time accuracy), "needs a word" (quiet, struggling, SAT soon), the 8 weakest skills (30 days), the last 6 admin changes | group only; the window is fixed (7 and 30 days) | builds the full roster (all-time aggregate over every attempt) |
| `GET /api/admin/students` | one row per student: email, group, last active, answers, all-time accuracy, all-time minutes, active days, tests, open mistakes, this week and last week answers, score now (total, R&W, Math), targets, SAT date, rating | none on the server (the page filters q, group, status in the browser) | `api_me.scores` per student: about 6 queries each, the N+1 the brief rules out |
| `GET /api/admin/students/{ref}` | profile, parents, scores, all-time activity, last 30 days answers, every skill, the last 25 sittings with integrity, open mistakes (top 8), compete, words, badges, reports, devices, the weakest skills | none | per student, fine |
| `PUT /api/admin/students/{ref}`, `POST .../signout`, `GET .../pdf` | edits, sign-out, the PDF | | |
| `GET /api/admin/tests?hours=` | every sitting in the window with integrity, flagged first | hours (page adds group, kind, status) | |
| `GET/POST/PUT /api/admin/access`, `/access/group`, `/access/remove` | the approved list and its edits | | |
| `GET /api/admin/log` | admin changes | | |

## The gaps the user named

- No date range anywhere: Overview is fixed at 7 and 30 days, the students table is all-time.
- No subject filter: Math and R&W are always mixed.
- Students table cannot say "time in range", "questions in range", accuracy in range, score change since
  start, plan adherence, mocks in range, or integrity flags, and has no risk flags.
- Student page: no calendar, no time per day, no mistakes by trap, no plan progress.
- Platform: no trend of accuracy, no practice vs tests split, no score bands, no sign-ups, no most-missed
  traps, no most-reported questions, no side-by-side groups with score change.
