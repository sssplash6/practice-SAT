# Wave 15: laptop runbook (lead = the laptop Claude session)

Started 2026-11-12 03:20 at the user's request ("start producing some questions yourself as well, use fable 5.0 or
5.1"). The VPS lead (user satgen, spec/rw/waves/w6/RUNBOOK.md) writes waves 12-14; this laptop writes wave 15
(plan.json: 47 batches, 1,053 items, sized like the VPS's wave 14 so the three waves land on the 15,000 target).
The VPS never touches w15. Stage only, as on the VPS: promoting (`wave_lead.py finish`) and deploying wait for the user.

## Models and effort

Writers, reviewers and safety solvers: Agent `model: "fable"` (Fable 5.1), `effort: "high"`. Gate runs: `model: "haiku"`
(the band rule is calibrated on Haiku). Cap: 20 agents at once (10 -> 15 -> 20 on 2026-11-12 at the user's request). 20 is also Claude Code's hard limit per session (CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS), so Haiku gate runs count too; waiting stages go in `~/freshbot/rw-scratch/w15/queue.txt` (one `<batch> <stage>` per line), launched first on every handback (solvers and gates, then reviewers, then writers).

## Sync with the VPS

`~/freshbot/rw-scratch/sync_loop.sh` (background, every 3 minutes, log `sync.log`) runs `sync_w15.py`: VPS spec/rw
-> laptop (not w15, not claims.txt; a JSON only if it parses), laptop w15 -> VPS, claims.txt merged append-only both
ways. Start it again after a laptop restart. Never rsync spec/rw from the laptop to the VPS in bulk.

## Every handback

Same stages as `w3/RUNBOOK.md` with `WAVE=w15 W3_SCRATCH=~/freshbot/rw-scratch/w15`:
status `WAVE=w15 python3 spec/rw/waves/scripts/wave_status.py`; prep `... wave_lead.py prep <batch>`; registry
`python3 ~/freshbot/rw-scratch/w15/reg.py add|rm|ls`. When the safety solve (and both gate runs, if prep made a gate
set) are in, append the batch to `STAGED.txt`. Reviewers and solvers before writers. Prompts: `w5/writer_prompt.txt`
and `reviewer_prompt.txt` with w15 and the scratch path, plus: "Do not launch sub-agents. Never put the user's email or
any personal data into a web request; use the User-Agent satbank-item-bot/1.0." The writer prompt also says the claims
come from two machines. Safety and gate prompts as in `w3/RUNBOOK.md`. Agents start in whatever directory this session is in, so every prompt gives the repo root and absolute paths (`/Users/workingmyassof/freshbot/satbank/...`); solver prompts also say: read only safety.json / gate.json, never key.json or answers/ (a TSP b2 gate run opened key.json and had to be redone).

## Log

- 03:20 plan copied from a throwaway VPS copy (make_plan 14 --pending w6..w13); sync running; VPS lead told w14 is its last wave.
- 03:17 10 Fable writers launched (effort high): b1 of all ten skills. Running 10.
- 03:38 user: 5 more Fable agents; cap 10 -> 15. Writers launched: b2 of WiC, CoE, BND, FSS, RS. Running 15.
- 03:48 user: 5 more; cap 15 -> 20. Writers launched: b2 of CID, INF, TSP, TRN, CTC (every skill now has b1 and b2 writing). Running 20.
- 03:58 boundaries_b1 written (23: 11 hard (7 b7), 6 medium, 6 easy; check_rw ok; 1 claim withdrawn) -> reviewer (Fable, told to apply the however-placement test). Running 20.
- 04:05 form_structure_and_sense_b1 written (24: 7 hard (4 b7), 6 medium, 11 easy; check_rw ok; blind solve agrees) -> reviewer. Running 20.
- 04:11 boundaries_b1 reviewed (17 pass, 6 fixed; 21 viscacha (live RS w11b1_17) -> loquat; 04, 05 ', though;' pass the however test, listed in QUESTIONS.md; 01-05, 07, 08 b7) -> prepped (11 safety, gate 29) -> safety launched; gate1, gate2 queued (session hard limit 20).
- 04:17 BND b1 safety in (11 of 11, 0 flagged); gate1+2 launched. FSS b1 reviewed (18 pass, 6 fixed; azulejos dropped (official BND a7fdf862); 01, 04, 06, 07 b7) -> prepped (7 safety, gate 25) -> safety + gates launched. Written: RS b1 (22: 5 hard), TSP b1 (24: 7 hard), TRN b1 (21: 5 hard), WiC b1 (24: 6 hard). RS b1 reviewer launched (told: replace Villepreux-Power at 08, FSS b1 claimed it first; judge Milan Cathedral). Queued reviewers: TSP b1, TRN b1, WiC b1. Running 20.
- 04:19 BND b1 gates in (b6 0.75, b7 0.45, pilot 0.54 -> review, b7 kept) -> STAGED. FSS b1 safety (7 of 7, 0 flagged) and gates in (b6 0.87, b7 0.76, pilot 0.76 -> review) -> STAGED (w15: 2). INF b1 written (23: 12 hard b6) -> reviewer. Reviewers launched: TSP b1, TRN b1, WiC b1, INF b1. Writers launched: WiC b3, CoE b3. Queue empty. Running 20.
- 04:20 boundaries_b2 written (23: 11 hard (4 b7); blind solve agrees) -> reviewer (however test). Running 20.
- 04:21 form_structure_and_sense_b2 written (23: 7 hard (2 b7); 2 claims withdrawn) -> reviewer (told to check Wong-Staal as a possible repeat and rebalance 10 women profiles). Running 20.
- 04:25 central_ideas_and_details_b1 written (23: 8 hard b6; 2 claims withdrawn; writer reports model claude-fable-5-1) -> reviewer (told to judge Tunguska, Hart Crane date, Roridula). Running 20.
- 04:26 command_of_evidence_b1 written (23: 10 hard (7 b7); Volpone withdrawn for The White Devil; hornbill table (live w2b6_04) -> World Bank infant mortality) -> reviewer. Running 20.
- 04:31 boundaries_b2 reviewed (20 pass, 3 fixed; 04 ', though;' rebuilt as evidence of clause 1, in QUESTIONS.md; 05, 06, 09, 10 b7) -> prepped (11 safety, gate 29) -> safety launched; gates queued. Running 20.
- 04:31 USER: "stop spinning up more agents". No new laptop agents of any kind (not even reviewers or solvers for finished batches); the 20 running finish. Held stages in ~/freshbot/rw-scratch/w15/queue_held.txt. Resume only when the user says so.
- 04:31 RS b1 reviewed (22 fixed, all for the missing period before 'Which choice'; 08 Villepreux-Power -> Alice Catherine Evans; 18 option C replaced; 01, 03 b7) -> prepped; solves held (user stop).
- 04:32 BND b2 safety in (11 of 11, 0 flagged); gates still held (user stop).
- 04:34 written: TRN b2 (21: 5 hard (4 b7)), CoE b2 (23: 10 hard; Q1_P3 hard band 6, no b7 official). Reviews held (user stop).
- 04:35 WiC b1 reviewed (15 pass, 9 fixed; 23 Vivien Thomas years corrected; 04 hardened to b7; 01, 04 b7) -> prepped; safety held (user stop).
- 04:36 INF b1 reviewed (21 pass, 2 fixed; 04 Martu fire (live WiC w3b6_09 setting) -> Doris Humphrey; hockey kept) -> prepped; safety held. Told the running CoE b1 reviewer: replace w15b1_20 (Tibetan antelope, INF w15b1_21 claimed first) and judge w15b1_19 Ain Dubai overlap with RS w15b1_18.
- 04:40 TSP b1 reviewed (13 pass, 11 fixed; 22 chimp self-medication (live TSP w3b4_22) -> ILO informal economy; 16 tiger colour (live TRN w8b2_25) -> te/cha; 01-03, 07 b7) -> prepped; solves held.
- 04:41 CTC b1 written (19: 9 hard b6; Black Sea deluge withdrawn (w13b1_19 first)) -> review held.
- 04:43 TRN b1 reviewed (16 pass, 5 fixed; 06 sloth sleep and 19 Arctic tern (round-1 drafts) replaced; 03, 05 b7) -> prepped; solves held.
- 04:43 FSS b2 reviewed (15 pass, 8 fixed; 4 subjects replaced (Lewis chessmen, Fauset, Tarsila, Cobb); Wong-Staal kept; 02, 03 b7) -> prepped + reviewer-written mediums 12, 13 added to the safety set; solves held. WiC b2 w15b2_23 Walter Hunt safety pin must be swapped by its reviewer (FSS b2 claimed it first; noted in queue_held.txt).
- 04:44 WiC b2 written (23: 6 hard (4 b7); 2 claims withdrawn) -> review held.
- 04:45 CID b2 written (23: 7 hard b6) -> review held.
- 04:50 INF b2 written (23: 12 hard b6; 2 claims withdrawn) -> review held.
- 04:50 CID b1 reviewed (14 pass, 9 fixed; 02 Roridula (live CID w3b3_02 premise) -> yellow rattle; 18 Purdue paint (live BND w1b3_02) -> solar bottle bulb; Hart Crane dated 1920; Tunguska kept, in QUESTIONS.md) -> prepped + reviewer-written easy 18 added to safety; safety held.
- 04:55 CoE b1 reviewed (12 pass, 11 fixed; 18 Kongo Gumi (live BND w2b4_24), 19 Ferris wheels (RS w15b1_18 first), 20 Tibetan antelope (INF w15b1_21 first) replaced; 01-03, 05-07, 09, 10 b7) -> prepped + reviewer-written easies 18-20 added to safety; solves held.
- 04:58 TSP b2 written (23: 7 hard; Lazarus sonnet 104 words over easy max) -> review held (note: Francis Johnson also in CID b2).
- 05:01 USER: resume (VPS too: wake timer started, lead told). Launched 18 held solves/gates. Written: WiC b3 (23: 6 hard (4 b7)), RS b2 (22: 5 hard (3 b7)). Queue (queue.txt): CoE b1 gates, then 9 reviewers. Running 20.
- 05:03 STAGED: FSS b2 (b6 0.84 b7 0.73 pilot 0.80), INF b1, RS b1 (b6 0.80 b7 0.82 pilot 0.71), TRN b1 (b6 0.71 b7 0.48 pilot 0.67), WiC b1, BND b2 (b6 0.82 b7 0.56 pilot 0.47), CID b1, CoE b1 (all safeties 0 flagged). Launched reviewers WiC b2 (Walter Hunt swap), CID b2, INF b2, TSP b2 (Francis Johnson swap), WiC b3, RS b2; writers BND b3, FSS b3, RS b3, TRN b3, TSP b3, WiC b4, CoE b4. Queue empty. Running 20.
- 05:05 TSP b1 safety in (7 of 7, 0 flagged; gate b6 0.83 b7 0.74 pilot 0.72 -> review) -> STAGED (w15: 11). Writer CID b3 launched. Running 20.
- 05:12 TRN b2 reviewed (17 pass, 4 fixed; 04 rebuilt so 'Similarly' is not defensible; 02, 03, 04, 05 b7) -> prepped -> safety launched; gates queued. Running 20.
- 05:14 TRN b2 gates in (b6 0.73 b7 0.37 pilot 0.66 -> review) -> STAGED (w15: 12). CTC b2 written (19: 8 hard b6) -> reviewer (judge Amazon oxygen fame). Writer BND b4 launched. Running 20.
- 05:21 WiC b2 reviewed (18 pass, 5 fixed; 23 Walter Hunt -> Clarence Birdseye; 02, 03, 05, 06 b7) -> prepped (6 hard + reviewer-written easy 23 = 7 safety, no gate) -> safety launched. Running 20.
- 05:21 CID b2 reviewed (3 pass, 20 fixed; 8 explanations named the wrong letter; 01 wood frog (live CID w6b2_02 premise) -> sailfish and terns; 12 passages reworded off source runs) -> prepped (7 safety, no gate) -> safety launched. Running 20.
- 05:21 WiC b2 safety in (7 of 7, 0 flagged) -> STAGED (w15: 13). Writer FSS b4 launched. Running 20.
- 05:22 TSP b2 reviewed (18 pass, 5 fixed; 11 Francis Johnson -> Oliver Evans; 16 Lazarus sonnet (over length) -> Millay; 05 b7) -> prepped + reviewer-written 11, 16 added to safety; safety launched, gates next. CID b2 safety in (7 of 7, 0 flagged) -> STAGED.
- 05:23 TSP b2 safety in (9 of 9, 0 flagged), gate1 in, gate2 running. Writer WiC b5 launched. Running 20.
- 05:24 TSP b2 gate2 voided (solver opened key.json; no answers written) -> rerun launched with strict no-peek wording. WiC b3 reviewed (17 pass, 6 fixed; 04 home advantage (live CoE w3b1_02 premise) -> Varamin Plain, reviewer-written hard) -> prepped (6 safety, no gate) -> safety launched. Running 20.
- 05:24 TSP b2 gate2 rerun in (clean; b6 0.82 b7 0.75 pilot 0.81 -> rule six, band-7 cells drop to 6 at finish) -> STAGED (w15: 15). Writer RS b4 launched. Running 20.
- 05:25 CTC b1 reviewed (17 pass, 2 fixed; 05 10:1 bacteria ratio and 11 Stegosaurus plates replaced as too famous) -> prepped (9 hard + reviewer-written medium 11 = 10 safety, no gate) -> safety launched. WiC b3 safety in (6 of 6, 0 flagged) -> STAGED.
- 05:25 Writer TRN b4 launched. Running 20.
- 05:27 CTC b1 safety in (10 of 10, 0 flagged) -> STAGED (w15: 17). Writer BND b5 launched. Running 20.
- 05:31 INF b2 reviewed (9 pass, 14 fixed; 02 Vernby -> Rubenson and Dawes; 23 Ribe -> Manning and Hart; hard passages trimmed) -> prepped (12 + reviewer-written easy 23) -> safety launched. CoE b2 reviewed (9 pass, 14 fixed; 10 telescope table (live w2b4_21) -> lake islands; 19 sheep strontium -> assassin-bug resin; bear 69 -> 70 approx; 03, 04, 09, 10 b7) -> prepped (10 + easy 19) -> safety launched; gates queued. Running 20.
- 05:32 USER: HOLD again, no new agents on either machine. Queue moved to queue_held.txt; VPS lead told, wake timer stopped.
- 05:35 INF b2 safety in (13 of 13, 0 flagged) -> STAGED (w15: 18). RS b2 reviewed (22 fixed: missing periods; 03 Jiaohe, 07 Geysir, 20 Hope/Tianwen-1 replaced; 18 Herschel quotation corrected; 02-04 b7) -> prepped + reviewer-written 07, 20 added to safety; solves held.
- 05:36 CTC b2 reviewed (15 pass, 4 fixed; 01 Amazon oxygen (2019 news) -> Jericho tower and wall; 03 hardened) -> prepped (8 safety, no gate); safety held.
- 05:39 BND b3 written (23: 10 hard (5 b7)) -> review held.
- 05:45 CoE b3 written (23: 10 hard (7 b7)) -> review held.
- 05:48 INF b3 written (23: 11 hard b6; 11 humanities/history) -> review held.
- 05:48 TRN b3 written (21: 4 hard b6) -> review held.
- 05:51 FSS b3 written (23: 6 hard (2 b7); Darden (paused FSS w4b5_02 premise) and 2 women profiles replaced) -> review held.
- 06:02 FSS b4 written (23: 6 hard (2 b7); blind solve agrees) -> review held.
- 06:04 BND b4 written (23: 10 hard) -> review held.
- 06:05 BND b5 written (23: 10 hard (6 b7); 4 claims withdrawn as live repeats) -> review held.
- 06:06 CID b3 written (22: 7 hard b6) -> review held.
- 06:08 TSP b3 written (23: 6 hard (4 b7)) -> review held.
- 06:09 WiC b4 written (23: 5 hard (2 b7)) -> review held.
- 06:12 RS b3 written (22: 5 hard (3 b7)) -> review held.
- 06:22 CoE b4 written (23: 10 hard) -> review held.
- 06:22 TRN b4 written (20: 4 hard (2 b7)) -> review held.
- 06:32 WiC b5 written (23: 5 hard (3 b7); about 10 toy/game subjects) -> review held, told to rebalance.
- 06:38 RS b4 written (21: 4 hard (2 b7)) -> review held. Laptop now idle: 0 agents running; held steps in queue_held.txt.
