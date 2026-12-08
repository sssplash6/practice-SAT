# SAT Freshman: feature video script

Task 7 of `spec/meeting-2026-12-07/TASKS.md`. Written 2026-12-08 from the code in this tree, not from plans.

## 1. Intro

**Product name:** SAT Freshman (`brand/BRAND.md`, `README.md`, every page title in `web/`). The meeting notes say
"Freshman SAT"; the brand file and the site say SAT Freshman, so the video uses SAT Freshman. Logo: `brand/` (stacked
lockup for the opening and closing cards). Orange `#F18508`, graphite `#3F3F3F`; no white text on orange.

**Audience:** SAT students in Uzbekistan and their parents. Students want to know it feels like test day and tells
them what to fix. Parents want to see progress without learning the SAT, in their own language.

**Voice:** plain and calm, like the README and the site: short sentences, what it does, no hype. No score-gain
promises, no comparisons with other products, no claims the code cannot back.

**Language:** the student site and the SAT itself are in English, so the voice-over below is in English. The parent
page and the progress PDF are in Uzbek, Russian and English, so an Uzbek or Russian voice-over or subtitles fit the
parent scenes well.

**Filming rules:**
- Use a demo learner with sample data. Leaderboards, the parent page and the report show names: no real student may appear.
- Do not film `/admin/`, `/exports/` or `/dev/`.
- Scenes 6 and 7 show launch work that is staged, not deployed. Film them after the Dec 9 deploy.
- Do not show College Board or Bluebook logos. Say "the real test" or "test day" rather than naming Bluebook.

## 2. Features worth showing, ranked

| # | feature | value, in one line | screen to film |
|---|---|---|---|
| 1 | Every wrong answer names the mistake, then a repair question | A miss tells you which mistake you made, and the next question sets the same trap with new numbers until you beat it. | `/practice/session/` (answer one wrong) |
| 2 | Full adaptive SAT, built fresh for every sitting | The whole test as on test day: Reading and Writing, a 10-minute break, then Math, 98 questions in 2 h 14 min, module 2 set by how module 1 went. | `/tests/` (Full SAT), then `/test/` |
| 3 | A test window that works like test day | Desmos calculator, reference sheet, mark for review, annotate, strike out options, the clock: nothing to learn on the day. | `/test/` |
| 4 | Scores on College Board's own conversions (launch) | Each section is scored with the conversion tables from College Board's official practice tests; full marks is 800. | `/results/full/`, `/results/report/` |
| 5 | A report that says what to fix | Where the points went, each miss by its mistake, and one button that turns the misses into fresh questions. | `/results/report/` (Fix these) |
| 6 | Practice that does not run out or repeat (part launch) | Math questions are generated fresh; Reading and Writing has over 15,000 reviewed questions; module 2 never repeats module 1; word problems come from over 1,000 real situations; grammar is spread like the real test. | `/practice/`, then a module 2 in `/test/` |
| 7 | Practice by skill, with a mentor's pick | 19 Math and 10 Reading and Writing skills; 5, 10, 22 or endless questions; the next set is already chosen for you. | `/practice/` |
| 8 | Review: every open mistake in one place | Mistakes wait until you fix them; walk your misses, redo them, or print a worksheet. | `/review/` |
| 9 | A study plan to your SAT date | Pick your SAT date and minutes a day; get a day-by-day plan to test day, and add it to your calendar. | `/plan/` |
| 10 | Parents can follow along, in their language | A progress PDF in Uzbek, Russian or English, and a parent page by invite link that changes nothing for the student. | `/results/` (Share progress), `/parent/` |
| 11 | Today: the day is ready when you open it | The next set, the question of the day and the days left to your SAT on one screen. | `/` |
| 12 | Words and the daily challenge | 1,244 SAT words and 80 transitions with spaced review; ten challenge questions a day, the same for everyone, with a board. | `/words/`, `/challenge/` |

## 3. Video script (3 minutes; about 2:50 without scene 12)

Voice-over is about 320 words at a calm pace. Captions are short and stay on screen for the whole scene.

| # | time | on screen | voice-over | caption |
|---|---|---|---|---|
| 1 | 0:00-0:08 | Stacked logo on white, then fade to the Today page `/`. | This is SAT Freshman: SAT practice for Freshman Academy students. | SAT Freshman |
| 2 | 0:08-0:20 | Today page `/`: the hero card, Up next, the question of the day, the exam countdown. | Open it and your day is ready. The next set to practise, the question of the day, and how many days are left to your SAT. | Your day, ready when you are |
| 3 | 0:20-0:36 | `/practice/`: the skill map, switch Math to Reading and Writing, choose 10 questions, Start. | Practise any skill: 19 in Math, 10 in Reading and Writing. Five questions, twenty-two, or endless. Math questions are made fresh every time, and Reading and Writing has more than fifteen thousand. | 19 Math skills. 10 Reading and Writing skills. |
| 4 | 0:36-0:58 | `/practice/session/`: pick a wrong option. The verdict names the mistake and shows the right answer and the explanation. Next question carries the "Again" tag: "Same trap, new numbers". | Get one wrong, and it tells you which mistake you made. Not just "wrong". Then the next question sets the same trap with new numbers, so you can prove you've fixed it. | Every wrong answer has a name |
| 5 | 0:58-1:20 | `/tests/`: the Full SAT row, Start. Cut to `/test/`: open Desmos, the reference sheet, mark a question for review, strike out an option, the clock. | When you're ready, sit a full SAT. Reading and Writing, a ten-minute break, then Math. The second module depends on how the first one went, like the real test. The calculator, the reference sheet and every tool are where you'll find them on test day. | Full SAT: 98 questions, 2 h 14 min |
| 6 | 1:20-1:36 | `/test/`: module 2 of a Math section. Then `/practice/session/` with two word problems in different settings. | Every test is built new for you. Module 2 never repeats a question from module 1. Word problems come from over a thousand real situations, and grammar questions are spread the way the real test spreads them. | Built fresh for every sitting |
| 7 | 1:36-1:50 | `/results/full/`: the total and both section scores. | Your score uses College Board's own conversion tables from its official practice tests. A perfect section is 800. | An estimate from our questions, not an official College Board score |
| 8 | 1:50-2:06 | `/results/report/`: Where the points went, the mistakes list, then tap Fix these. | The report shows where your points went and every miss by its mistake. One tap turns those misses into fresh questions on the same traps. | See it. Fix it. |
| 9 | 2:06-2:16 | `/review/`: the Due and Redo tabs with counts, Start review, then Print worksheet. | Mistakes you haven't fixed wait in Review. Redo them, walk through them, or print a worksheet. | Nothing slips away |
| 10 | 2:16-2:28 | `/plan/`: the four-step wizard, the month calendar, Add to calendar. | Set your SAT date and the time you have each day. You get a plan for every day to the test, and it goes into your phone's calendar. | A plan to test day |
| 11 | 2:28-2:42 | `/results/`: Share progress, pick O'zbekcha, the PDF opens. Then `/parent/` with the language switch on Russian. | Parents can follow along. Send them a progress report in Uzbek, Russian or English, or invite them to a page of their own. | For parents: Uzbek, Russian, English |
| 12 | 2:42-2:52 | `/words/` flashcards, then `/challenge/` and its board (demo names only). | Learn SAT words with spaced review, and try the daily challenge: the same ten questions for everyone. | Words and a daily challenge |
| 13 | 2:52-3:00 | Stacked logo on white, the site address under it. | SAT Freshman. Practise for the real test. | prac.fsat.io |

## 4. Facts checked

Every claim above, and where it is proved. Routes are FastAPI routers in `server/`; pages are in `web/`.

| claim | proof |
|---|---|
| Name is SAT Freshman | `brand/BRAND.md` ("The name"), `README.md` title, `<title>` of every page in `web/` |
| Today: next set, question of the day, exam countdown | `web/index.html` (`#next`, `#qotd`, `#exam`); `GET /api/today`, `GET /api/qotd` (`server/api_today.py`); `server/daily.py` |
| 19 Math skills, 10 R&W skills | `README.md` ("all 19 SAT Math topics", "10 skills"); `satbank/rw/*.json` hold 10 skills; `GET /api/map`, `GET /api/bank` (`server/api_practice.py`) |
| 5, 10, 22 or endless; mentor picks the next set | `ENGINEERING.md` table (`/practice/`) and F4 "Mastery and the mentor"; `web/practice/builder.js` (Endless); `server/progress.py` |
| Math questions made fresh every time | `README.md` ("The idea"); `ENGINEERING.md` F5 "Nothing is used up"; `server/drill.py` |
| Math answers checked twice (not in the VO; for questions) | `README.md`; `ENGINEERING.md` "Why every answer is computed twice"; 1,030 of 1,039 College Board questions reproduced (`README.md`) |
| Over 15,000 R&W questions, each reviewed and blind-solved | `spec/rw/waves/w6/vps/count20k.py` header: "15,023 live (laptop promotion 2026-11-16, w1-w15)"; 15,023 items counted in `satbank/rw/*.json`, loaded by `satbank/topics/rw.py`; review and blind solve per `spec/rw/waves/WAVE.md`. The README's 4,819 is from wave 5 and out of date. |
| A miss names the mistake; next question is the same trap with new numbers | `ENGINEERING.md` F4 "A wrong answer is a diagnosis"; `web/assets/question.js` ("Same trap, new numbers", "Next: one like this, with new numbers"); `POST /api/drill/{sid}/answer` |
| Every wrong option named (launch review) | `spec/meeting-2026-12-07/STATUS.md` task 5 (R&W: 0 missing reasons; Math names fixed in 19 topics; unnamed filler options replaced). Caveat: a Math grid-in has no options, so a wrong grid-in is filed under its skill (`ENGINEERING.md` F4). The VO says "wrong answer" only for scene 4's multiple-choice miss. |
| Full SAT: R&W, 10-minute break, Math; 98 questions; 2 h 14 min | `web/tests/start.js` (`SPEC`, `FULL`: 2 x (27 + 22) = 98; 2 x (1920 + 2100) s = 134 min; `breakMins: 10`); `web/test/test.js` (`BREAK_S = 600`); `web/results/full/` |
| Module 2 set by module 1 | `ENGINEERING.md` S5 "The adaptive half"; `server/scoring.py` `route_after`; `server/blueprint.py` |
| Desmos, reference sheet, mark for review, annotate, strike out, clock | `web/assets/runner.js` (`cfg`: calc, ref, annotate, scratch; "Mark for review"); `web/assets/ui.js` (Desmos `GraphingCalculator`); `POST /api/drill/{sid}/strike`; `web/test/test.js` |
| Every test built new for the sitting | `ENGINEERING.md` S5 and F5; `POST /api/mock/new` (`server/api_tests.py`) |
| Module 2 never repeats module 1 (launch) | `STATUS.md` task 2: 0 repeats on all 11 Math paths by template, family, masked stem and exact item; R&W 0 (`tools/m2_repeats.py`) |
| Over 1,000 real situations in word problems (launch) | `STATUS.md` task 3: 1,033 cases in `satbank/scenarios/`, 133 scenario variants in `satbank/serving.py`; same situation twice in a section 0% (was 63%) |
| Grammar spread like the real test (launch) | `STATUS.md` task 4: module grammar weighted to official rule shares, module 2 shares 0.00 templates with module 1 (was 5.90); `server/blueprint.py`, `server/drill.py` |
| College Board's conversion tables; 800 full marks (launch) | `STATUS.md` task 1; `server/data/cb_conversion.json` from the official scoring guides of practice tests 4 to 11 (`material/bluebook/scoring.json`, `tools/bluebook_scoring.py`); "every question right: 780-800" |
| "An estimate, not an official College Board score" | The site says the same: `web/tests/tests.js` help ("It is an estimate from our questions, not a College Board score.") |
| Report: where points went, misses by mistake, Fix these | `web/results/report/page.js` header; `web/review/review.js` ("Fix these"); `GET /api/session/{sid}/results` (`server/api_results.py`) |
| Review: open mistakes, redo, walk, print worksheet | `web/review/review.js` (tabs Due, Redo, Marked, Saved, History, Fixed; "Print worksheet"); `web/review/walk/`; `/api/review/*` (`server/api_review.py`) |
| Plan to the SAT date, calendar export | `web/plan/wizard.js` (four steps); `web/plan/plan.js` ("Add to calendar"); `/api/plan`, `GET /api/plan/{pid}/ics`, `/cal/{token}.ics` (`server/api_plan.py`); SAT dates in `server/satdates.py` |
| Progress PDF in Uzbek, Russian, English | `web/results/page.js` (`shareChoose`, `LANGS`); `GET /api/results/progress.pdf` (`server/api_results.py`, `server/progress_pdf.py`) |
| Parent page by invite link, in three languages, read-only | `server/api_parent.py` docstring ("Nothing here lets a parent change anything"); `POST /api/guardians/invite`, `/api/parent/*`; `web/parent/parent.js` (English, Uzbek, Russian) |
| 1,244 SAT words and 80 transitions, spaced review | `server/words_index.json` counts (`sat` 1,244, `transitions` 80); `server/words.py` (`INTERVALS` 1, 3, 7, 16, 35 days); `/api/words/*` (`server/api_words.py`) |
| Daily challenge: the same ten for everyone, a board | `server/challenge.py` docstring and `CHALLENGE_SIZE = 10` (the `/challenge/` set is drawn from the Math mix); `/api/challenge`, `/api/challenge/board` (`server/api_compete.py`) |
| Site address | `README.md` ("live at prac.fsat.io") |

## Left out on purpose

- **Branded question cards (task 6):** not staged yet (`STATUS.md`: not started; no card code in `web/` or `server/`). Not shown, not "coming soon".
- **Explain (a hand solves a Math question step by step):** in the code but marked beta, needs an AI key on the server and has a daily cap (`server/api_explain.py`). Add it only if it is switched on in production.
- **Weekly emails to parents:** in the code (`server/parent_mail.py`), but nothing is sent unless mail is configured on the server. Not claimed until that is confirmed.
- **"Free":** the help page says "All of SAT Freshman is free", but the meeting left open what the $50 price applies to. The video says nothing about price until that is settled.
- **Contests, Weekly Module and Season Final** (`/compete/`): built, but they need other players to look alive. A good second video.
- **Exports** (`/exports/`): admin-only.
- **Ideas in `spec/feature-ideas.md`:** only B9 (trap names and rematches) is built and shown (feature 1). The rest are ideas and are not mentioned.
- **No score-gain or comparison claims:** there are no student outcome data to back one.
