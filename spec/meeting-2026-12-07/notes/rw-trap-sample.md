# R&W trap review: audit numbers and the judgement sample (task 5, R&W half)

Measured 2026-12-07 on the live bank: 15,023 items, 45,069 traps, 10 skills (every `satbank/rw/*.json`, as
`satbank/topics/rw.py` serves them). No item was edited.

- Automated pass: `PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py [--skill x] [--list CLASS] [--json out.json]`
- This sample: `PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --sample 15` (seed 20261207: 15 items per skill,
  5 per tier, 150 items, 450 traps). The verdicts below were made by reading each item in full without looking at the
  automated hits first.

## What the student sees

- Each wrong option has `distractors[L] = {recipe, why_wrong}`. Only `why_wrong` reaches students: `satbank/topics/rw.py`
  turns it into `Item.reasons`, and `web/assets/question.js` shows it under the option after answering, in the verdict
  line and in "struck X: ..." lines.
- `recipe` (the trap name) is not shown for R&W today: `server/progress.py` `miss_norm()` files every R&W miss unnamed
  ("name R&W traps by distractor recipe once the bank repeats recipes"). So B9 trap chips for R&W would be new.
- The strike hint (`server/drill.py` `hint()`) strikes a wrong option **before the student answers** and shows its
  `why_wrong` ("Struck A: ..."). Any `why_wrong` that states the key therefore gives the answer away in the hint, even
  though it is fine after answering. This turned out to be the largest problem class.

## Rubric (per trap)

- label: `ok`, `imprecise` (names a neighbouring archetype or misuses a code), `wrong` (contradicts what the option
  does), `nonstandard` (right description but a sentence-long name in another code set).
- reason (`why_wrong`): `ok`, `false`, or `names the key` (it states the key's word, mark or relation, so the
  pre-answer strike hint gives the answer).
- plausible: `ok` or `implausible` (nothing in the passage invites it).
- second defensible answer: yes or no.
- item: findable by elimination or by the options' shape alone.

## Results

Traps flagged, of 45 sampled per skill:

| skill | label wrong | label imprecise | label nonstandard | reason false | implausible | defensible | reason names the key | any trap error |
|---|---|---|---|---|---|---|---|---|
| boundaries | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| central_ideas_and_details | 0 | 2 | 6 | 0 | 1 | 0 | 0 | 3 |
| command_of_evidence | 0 | 1 | 0 | 0 | 2 | 0 | 5 | 3 |
| cross_text_connections | 1 | 5 | 0 | 0 | 0 | 0 | 0 | 6 |
| form_structure_and_sense | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| inferences | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| rhetorical_synthesis | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| text_structure_and_purpose | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| transitions | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 0 |
| words_in_context | 0 | 1 | 0 | 0 | 0 | 0 | 16 | 1 |
| **all (450)** | **1** | **11** | **6** | **0** | **3** | **0** | **61** | **15** |

"Any trap error" = label wrong or imprecise, reason false, implausible, or a second defensible answer.

Projected to the bank (each skill's sample rate times its trap count; 95% Wilson interval on the raw rate):

| class | sample | raw rate (95% CI) | bank-weighted | projected traps |
|---|---|---|---|---|
| any trap error | 15 / 450 | 3.3% (2.0 to 5.4) | 2.4% | about 1,090 of 45,069 |
| label wrong | 1 / 450 | 0.2% (0.0 to 1.2) | 0.1% | about 40 |
| label imprecise | 11 / 450 | 2.4% (1.4 to 4.3) | 1.6% | about 730 |
| implausible trap | 3 / 450 | 0.7% (0.2 to 1.9) | 0.7% | about 320 |
| reason false | 0 / 450 | 0.0% (0.0 to 0.8) | 0% | under about 360 (upper bound) |
| second defensible answer | 0 / 450 | 0.0% (0.0 to 0.8) | 0% | under about 360 (upper bound) |
| reason names the key (strike hint) | 61 / 450 | 13.6% (10.7 to 17.0) | 16.3% | about 7,360 traps in about 4,160 items (28%) |
| label nonstandard | 6 / 450 | 1.3% | (see note) | at most 135: all six are in the 45 `__trial` items |

Items: 12 of 150 have at least one trap error (projected about 890 items, 5.9%); 7 of 150 are findable by elimination
or shape (5 Inferences items where only the key hedges, 2 Command of Evidence items), projected about 590 items (3.9%).

Reading: the traps themselves are sound. No false reason, no second defensible answer, no wrong key in 450 traps; label
problems are concentrated in Cross-Text (the D6 code misused) and a few Inferences REV labels. The real launch risk is
the strike hint: in Transitions every sampled item, and in Words in Context 9 of 15, the hint's reason states the key's
relation or meaning ("it is a later event" with key "Later,"; "describes him uniting them" with key "integrates").

## Worst examples in the sample

- `cross_text_connections.S1_framework_critique.easy.w4b2_16` (cross_text_connections__w4.json) C: named "D6 wrong
  verdict, unaddressed reason"; D6 means right verdict, wrong reason. B is also coded D6 with the wrong verdict
  ("outdated"). Same misuse in `S1_case_fits_frame.easy.w8b1_18` B and C and `S1_case_fits_frame.medium.w10b2_09` B.
- `command_of_evidence.Q1_P3_pairwise.easy.w5b4_22` (command_of_evidence__w5.json): all three reasons state both of the
  key's comparisons; D's is the key word for word ("Stromboli has both a smaller area and a taller peak").
- `form_structure_and_sense.R6_grid.hard.w14b5_06` (form_structure_and_sense__w14.json) B and C: "“Colonies’” is
  correct" and "“Rings” is correct" together spell the key in a hint.
- `transitions.E1_consequence.medium.w4b3_11` (transitions__w4.json): all three reasons say the sentence is a result
  ("because of it", "what follows from", "a result of the channel"); key "Hence,".
- `words_in_context.B1.medium.w2b1_09` (words_in_context__w2.json): all three reasons say Lugo unites or combines the
  traditions; key "integrates".
- `command_of_evidence.T3_person_quote.hard.w3b3_07` (command_of_evidence__w3.json): a hard item that reads easy. The
  key restates the claim ("never a museum piece" for "not fixed relics"); A and D are plainly off topic.
- `inferences.S1.medium.w9b1_16` (inferences__w9.json): only the key hedges ("may help keep ... steadier"); A, B and C
  are flat claims. Same tell in 4 more sampled Inferences items.
- `central_ideas_and_details.T3.easy.w7b2_21` (central_ideas_and_details__w7.json) C: "stopped making books after he won
  an important award": nothing invites it.

## What the automated pass found (all 15,023 items)

Full output: run the tool. Headline numbers:

- Structure: 0 missing or empty entries, 0 entries on the key, 0 duplicate options, 0 reasons describing another
  option (no letter swaps), 1 item with two identical reasons
  (`form_structure_and_sense.R3_past_participle.medium.w5b1_12`, A and D).
- Names: 1 generic ("unsupported"), 142 bare codes ("inv", "VAGUE", "future"), 60 outside the skill's vocabulary
  (section 5 of `spec/rw/<skill>.md`; mostly Command of Evidence one-offs such as "NEARBY: confession of deceit").
  Names are free text: 13,942 distinct strings (summed per skill); Command of Evidence has 5,177 and Rhetorical Synthesis 3,129, and only
  0.4% and 0.1% of their traps are a bare vocabulary name; 1,654 names run over 60 characters. 3,156 items repeat a
  name and 2,644 give all three traps one archetype (mostly Form, Structure, and Sense number items, where College
  Board does the same).
- Rule checks (label against the option): Boundaries 5 of 4,369 checkable traps, Transitions 3 of 4,416 ("false
  parallel" on "In comparison,", a contrast connective), Form, Structure, and Sense 0 of 3,476, Cross-Text 13 of 23
  checkable D6 traps (verdict opposite the key's).
- Reasons that name the key: 29 quote it (`leak_key_quote`), 111 name the key connective or word unquoted
  (`leak_key_word`, Transitions and Words in Context), 57 share a 6-word run with it (`leak_key_echo`), 813 grammar
  reasons prescribe the fix ("a comma is needed"; `hint_prescribes`, 660 items).
- Option shape against the official items in `material/rw/cb_api`: key-longest rate is within 5 points of College
  Board in every skill (Text Structure and Purpose and Form, Structure, and Sense run lower). Key letters are flat
  (chi-square 0.2 to 2.6). The tells are elsewhere: only the key hedges in 25% of Inferences items (CB 7%), 20% of
  Cross-Text (CB 3%) and 13% of Central Ideas (CB 8%); only the key has a negation in 9% of Command of Evidence (CB 3%);
  in Central Ideas the key alone breaks the shared first word in 6% (CB 0%) and alone has a comma in 11% (CB 3%).

## What fixing would take (ids and keyed letters unchanged)

- Code, one change, no item edits: in the R&W strike hint show a neutral line or the trap's vocabulary name instead of
  `why_wrong`. Removes the largest class (about 7,400 traps) at once; the reasons stay right after answering.
- Automated relabels of `recipe` (or a new canonical `trap` field for B9, mapped by `VOCAB` in the tool): 142 bare
  codes, 1 generic, 3 Transitions "false parallel (comparison)", 60 off-vocabulary names (a one-line map each, then a
  look). A canonical name for all 45,069 traps is a script run, needed before any B9 chip for R&W.
- Hand relabels: the 13 Cross-Text D6 traps the tool flags plus a look at all 52 D6 and the D7 labels (6 of 45 sampled
  Cross-Text traps, 13%, about 220 projected); 5 Boundaries labels (3 "added word" on options that drop
  "that"); Inferences REV/OUT mix-ups (about 130 projected).
- Hand rewrites of `why_wrong` only if the hint is not changed in code: 29 key quotes, 111 key words, 57 echoes,
  1 key-letter mention, 1 duplicate reason; the 813 grammar prescriptions and the paraphrase leaks (about 7,000) are
  too many to rewrite before launch.
- Hand rewrites of options (key meaning and letter kept): Inferences key-only hedge, about 180 items above the CB
  rate (246 flagged); Cross-Text about 90 above CB (110 flagged); Command of Evidence negation about 115 above CB
  (177 flagged); Central Ideas first word and comma, about 135 above CB; plus about 320 implausible traps projected.

## Verdicts (150 items, 450 traps)

Format: item (file, key). Each trap: letter, name, verdict (note).

### boundaries

- `boundaries.S2_intro_comma.easy.w6b1_20` (boundaries__w6.json, key B). A `missing required mark`: reason names the key ("Without a comma, ..." names the key's mark in a strike hint) | C `semicolon with a non-clause`: ok | D `period leaves a fragment`: ok
- `boundaries.S1_semicolon.easy.w7b5_22` (boundaries__w7.json, key D). A `comma splice`: ok | B `fused sentence`: ok | C `conjunction without comma`: ok
- `boundaries.S2_intro_comma.easy.w3b4_23` (boundaries__w3.json, key A). B `semicolon with a non-clause`: ok | C `missing required mark`: reason names the key ("Without a comma" points at the key) | D `period leaves a fragment`: ok
- `boundaries.S2_intro_comma.easy.w3b2_23` (boundaries__w3.json, key B). A `period leaves a fragment`: ok | C `semicolon with a non-clause`: ok | D `colon in the wrong place`: ok
- `boundaries.S4_object.easy.w5b1_19` (boundaries__w5.json, key B). A `colon in the wrong place`: ok | C `stray dash`: ok | D `comma intrudes into a unit`: ok
- `boundaries.S1_period.medium.w5b5_14` (boundaries__w5.json, key C). A `comma splice`: ok | B `misplaced boundary (opener glued to clause 1)`: ok | D `added word creates the error`: ok
- `boundaries.S1_period.medium.w4b3_14` (boundaries__w4.json, key A). B `comma splice`: ok | C `misplaced boundary (opener glued to clause 1)`: ok | D `added word creates the error`: ok
- `boundaries.S1_comma_conj.medium.w13b6_11` (boundaries__w13.json, key D). A `conjunction without comma`: reason names the key ("a comma belongs before it [but]" is the key) | B `comma splice`: ok | C `fused sentence`: ok
- `boundaries.S1_adverb.medium.w5b1_18` (boundaries__w5.json, key A). B `fused sentence`: ok | C `logic-wrong adverb placement`: ok | D `comma splice`: ok
- `boundaries.S1_comma_conj.medium.w13b5_11` (boundaries__w13.json, key D). A `comma splice`: ok | B `fused sentence`: ok | C `conjunction without comma`: reason names the key ("a comma is conventionally placed before it" is the key)
- `boundaries.S3_dash_pair.hard.w13b1_08` (boundaries__w13.json, key C). A `mark at the wrong nesting level (mismatched pair)`: ok | B `missing required mark`: ok | D `semicolon with a non-clause`: ok
- `boundaries.S3_comma_pair.hard.w7b5_10` (boundaries__w7.json, key B). A `missing required mark (pair partner)`: ok | C `stray dash`: ok | D `missing required mark (pair partner)`: ok
- `boundaries.S4_subj_verb.hard.w2b1_12` (boundaries__w2.json, key B). A `comma intrudes into a unit`: ok | C `colon in the wrong place`: ok | D `stray dash`: ok
- `boundaries.S1_period.hard.w2b2_02` (boundaries__w2.json, key C). A `comma splice`: ok | B `fused sentence`: ok | D `added word creates the error`: ok
- `boundaries.S3_dash_pair.hard.w8b5_07` (boundaries__w8.json, key D). A `mismatched pair`: ok | B `missing required mark`: ok | C `missing required mark`: ok

### central_ideas_and_details

- `central_ideas_and_details.T1.easy.w9b3_19` (central_ideas_and_details__w9.json, key A). B `plausible but unsupported`: ok | C `contradicts the text`: ok | D `contradicts the text (reverses the prediction)`: ok
- `central_ideas_and_details.T5.easy.w9b3_17` (central_ideas_and_details__w9.json, key C). A `contradicts the text`: ok | B `plausible but unsupported (outside reason)`: ok | D `twisted detail`: label imprecise (an invented act, closer to plausible-but-unsupported than twisted detail)
- `central_ideas_and_details.T4_prose.easy.w12b2_20` (central_ideas_and_details__w12.json, key C). A `tonal misreading`: ok | B `plausible but unsupported`: ok | D `contradicts the text`: ok
- `central_ideas_and_details.T1.easy.w10b3_19` (central_ideas_and_details__w10.json, key B). A `plausible but unsupported`: ok | C `plausible but unsupported`: ok | D `contradicts the text`: ok
- `central_ideas_and_details.T3.easy.w7b2_21` (central_ideas_and_details__w7.json, key D). A `plausible but unsupported`: ok | B `plausible but unsupported`: ok | C `plausible but unsupported`: implausible ("stopped making books after he won an award": nothing invites it)
- `central_ideas_and_details.T5.medium.w10b1_10` (central_ideas_and_details__w10.json, key A). B `contradicts the text`: label imprecise ("anonymous" makes recognition unsupported more than contradicted) | C `plausible but unsupported (invented comparison)`: ok | D `plausible but unsupported`: ok
- `central_ideas_and_details.T5.medium.w12b1_10` (central_ideas_and_details__w12.json, key C). A `true detail that does not answer the question`: ok | B `twisted detail`: ok | D `plausible but unsupported (taken from the name)`: ok
- `central_ideas_and_details.T1.medium.w6b3_10` (central_ideas_and_details__w6.json, key B). A `contradicts the text`: ok | C `invented comparison`: ok | D `invented comparison`: ok
- `central_ideas_and_details.T2.medium.w9b2_13` (central_ideas_and_details__w9.json, key D). A `contradicts the text`: ok | B `plausible but unsupported (invented cause)`: ok | C `plausible but unsupported`: ok
- `central_ideas_and_details.T2.medium.w7b2_14` (central_ideas_and_details__w7.json, key D). A `plausible but unsupported (invented link)`: ok | B `plausible but unsupported`: ok | C `twisted detail (misstates the earlier view)`: ok
- `central_ideas_and_details.T2.hard.w8b2_05` (central_ideas_and_details__w8.json, key D). A `invented comparison`: ok | B `contradicts the text (invented chronology)`: ok | C `twisted detail (misattributed finding)`: ok
- `central_ideas_and_details.T6.hard.w12b3_03` (central_ideas_and_details__w12.json, key D). A `twisted detail (partly right)`: ok | B `invented comparison`: ok | C `contradicts the text (partly right)`: ok
- `central_ideas_and_details.trial.hard.t_01` (central_ideas_and_details__trial.json, key C). A `the team’s own argument with the overturned assumption kept in the tail (CON-half)`: label nonstandard (right description, but a sentence-long name with a code (CON-half) from another taxonomy) | B `key content plus a tail that hardens the authors’ hedge (TWI)`: label nonstandard (same (TWI)) | D `the overturned assumption misplaced and the result reached by the wrong route (ATT), hedged`: label nonstandard (same (ATT))
- `central_ideas_and_details.trial.hard.t_10` (central_ideas_and_details__trial.json, key C). A `the finding with an invented comparison as its tail (CMP), hedged`: label nonstandard (same (CMP)) | B `background credited as the finding, and “rarely employed” misread (ATT)`: label nonstandard (same (ATT)) | D `an invented caution built on the text’s own obstacle (UNS), hedged`: label nonstandard (same (UNS))
- `central_ideas_and_details.T6.hard.w3b3_03` (central_ideas_and_details__w3.json, key D). A `contradicts the text (half-true)`: ok | B `invented sequence`: ok | C `too broad (generalizes one find)`: ok

### command_of_evidence

- `command_of_evidence.T1_single.easy.w3b1_19` (command_of_evidence__w3.json, key B). A `OFF: residents' taste`: ok | C `OFF: cost`: ok | D `OFF: upkeep`: ok
- `command_of_evidence.Q2_P4_trend.easy.w15b3_23` (command_of_evidence__w15.json, key C). A `PART: the wrong period`: ok | B `PART: the slowdown years`: ok | D `INACC: a rise the graph does not show`: ok
- `command_of_evidence.Q1_P2_extreme.easy.w15b2_20` (command_of_evidence__w15.json, key C). item: findable by elimination (key alone says "Argentina, not Mexico," (only option with a negation and a comma, and the longest), echoing the passage's "beyond its homeland") | A `wrong extreme (the homeland)`: ok | B `wrong extreme`: ok | D `accurate but irrelevant (the smallest)`: ok
- `command_of_evidence.Q1_P3_pairwise.easy.w5b4_22` (command_of_evidence__w5.json, key C). A `REVERSED: area wrong`: reason names the key (why_wrong states both of the key's comparisons) | B `REVERSED: elevation wrong`: reason names the key (same) | D `REVERSED: both wrong`: reason names the key ("Stromboli has both a smaller area and a taller peak" is the key verbatim)
- `command_of_evidence.Q1_P1_lookup.easy.w4b3_17` (command_of_evidence__w4.json, key D). A `WGRP: navigation survey`: ok | B `WGRP: navigation survey`: ok | C `WGRP: habitat survey`: ok
- `command_of_evidence.T1_compete.medium.w13b1_17` (command_of_evidence__w13.json, key A). B `OPP: evidence for the rival (predation) explanation`: ok | C `TRAP: restates the pattern that both explanations account for`: ok | D `OFF: a habitat variable unrelated to the ants`: ok
- `command_of_evidence.T1_compete.medium.w6b6_17` (command_of_evidence__w6.json, key B). A `TRAP: true under both hypotheses (who attacked and where)`: ok | C `OPP: the first hypothesis’s prediction`: ok | D `partial: prey numbers without any attack data`: ok
- `command_of_evidence.Q2_P8_multipart.medium.w13b5_16` (command_of_evidence__w13.json, key C). A `PART: one speed only`: ok | B `INACC: compound with a reversed clause`: ok | D `IRREL: a true comparison that does not show the claimed loss`: ok
- `command_of_evidence.Q1_P3_pairwise.medium.w2b7_13` (command_of_evidence__w2.json, key C). A `CONTRA: accurate, but wider and taller together`: ok | B `INACC: height comparison reversed`: ok | D `WDIR: both comparisons reversed`: reason names the key ("lower and wider than the Suleymaniye dome" is the key)
- `command_of_evidence.Q1_P3_pairwise.medium.w9b6_14` (command_of_evidence__w9.json, key A). B `WDIR: the two comparisons swapped`: reason names the key (states where the groups differ and where they are close: the key) | C `INACC: sameness claimed for two large differences`: ok | D `INACC: differences claimed where the groups are close or reversed`: ok
- `command_of_evidence.T3_person_quote.hard.w3b3_07` (command_of_evidence__w3.json, key C). item: findable by elimination (hard item reads easy: key restates the claim ("never a museum piece" / "not fixed relics", "listeners of her own day" / "contemporary audiences")) | A `OFF: true detail about the same composer, different topic`: implausible (plainly about Hughes, not spirituals) | B `SUBJ / GEN: right idea, wrong agent and time`: ok | D `OFF: same work, different property`: implausible (plainly about technique and training)
- `command_of_evidence.T1_single.hard.w6b1_03` (command_of_evidence__w6.json, key D). A `TRAP: consistent with the researchers’ reasoning (about the other regions)`: ok | B `OPP: supports the conclusion`: ok | C `TRAP: wrong time window (an earlier loss in the same regions)`: label imprecise ("TRAP" (consistent with both) fits loosely: the option in fact supports the conclusion)
- `command_of_evidence.Q1_P67_criterion.hard.w10b1_11` (command_of_evidence__w10.json, key A). B `ignores the passage's filter (uses the flank sites the researchers set aside)`: ok | C `proxy applied the wrong way`: ok | D `inaccurate comparison`: ok
- `command_of_evidence.T1_single.hard.w2b6_01` (command_of_evidence__w2.json, key C). A `SUBJ: the conditioned bats' behavior, not the learners'`: ok | B `TRAP: consistent with learning alone`: ok | D `OPP: no benefit from a conditioned companion`: ok
- `command_of_evidence.Q2_P4_trend.hard.w7b1_11` (command_of_evidence__w7.json, key D). A `IRREL: size of a change instead of the sign that marks net imports`: ok | B `IRREL: accurate levels in one year`: ok | C `INACC: near-miss threshold (−3.5 is still below zero)`: ok

### cross_text_connections

- `cross_text_connections.S1_framework_critique.easy.w4b2_16` (cross_text_connections__w4.json, key D). A `D6 right verdict, wrong reason`: ok | B `D6 right verdict, wrong reason`: label imprecise (coded D6 (right verdict) but 'outdated' is not Text 2's verdict; an unaddressed add-on (D1)) | C `D6 wrong verdict, unaddressed reason`: label wrong (named 'D6 wrong verdict': D6 means right verdict, wrong reason; this is a wrong-side verdict with an add-on reason (D2/D1))
- `cross_text_connections.S1_case_fits_frame.easy.w8b1_18` (cross_text_connections__w8.json, key A). B `D6 wrong reason (twisted detail)`: label imprecise (coded D6 but 'puzzling' is the wrong verdict; the flaw is the twisted detail (D3)) | C `D6 wrong reason (unaddressed add-on)`: label imprecise (coded D6 but 'unusual' is the wrong verdict; the flaw is an add-on (D1)) | D `D6 wrong reason (unsupported claim)`: ok
- `cross_text_connections.S1_refute_data.easy.w15b1_17` (cross_text_connections__w15.json, key A). B `D1 unaddressed add-on`: ok | C `D2 reversal`: ok | D `D1 unaddressed add-on`: ok
- `cross_text_connections.S2_shared_premise.easy.w11b2_16` (cross_text_connections__w11.json, key A). B `D4 one text only`: ok | C `D4 one text only`: ok | D `D1 unaddressed add-on`: ok
- `cross_text_connections.S1_limit_degree.easy` (cross_text_connections.json, key C). A `D1 unaddressed add-on`: ok | B `D3 twisted detail`: ok | D `D1 unaddressed add-on`: ok
- `cross_text_connections.S1_solution.medium.w14b2_16` (cross_text_connections__w14.json, key D). A `D1 unaddressed recommendation`: ok | B `D2 reversal`: ok | C `D3 twisted detail`: ok
- `cross_text_connections.S1_rival_hypothesis.medium.w2b2_13` (cross_text_connections__w2.json, key D). A `D7 half right / D3`: ok | B `D3 twisted detail`: ok | C `D1 unaddressed add-on`: ok
- `cross_text_connections.S1_solution.medium.w8b1_16` (cross_text_connections__w8.json, key B). A `D3 twisted detail`: ok | C `D1 unaddressed recommendation`: ok | D `D1 unaddressed add-on`: ok
- `cross_text_connections.S1_case_fits_frame.medium.w10b2_09` (cross_text_connections__w10.json, key A). B `D6 right attitude word, wrong reason`: label imprecise (named 'right attitude word' but 'surprising' is not the key's attitude) | C `D2 wrong side (contradicts Text 2)`: ok | D `D3 twisted detail`: ok
- `cross_text_connections.S2_shared_premise.medium.w9b1_13` (cross_text_connections__w9.json, key A). B `D4 one text only (the conflict point)`: ok | C `D1 unaddressed add-on (recommendation)`: ok | D `D1 add-on`: ok
- `cross_text_connections.S2_joint_inference.hard.w5b1_05` (cross_text_connections__w5.json, key D). A `D2 wrong side`: ok | B `D3 twisted detail (conflates the two texts’ reactions)`: ok | C `D5 overstatement built on a passage detail`: ok
- `cross_text_connections.S1_refute_data.hard.w15b1_05` (cross_text_connections__w15.json, key B). A `D7 half right (concession contradicted)`: ok | C `D3 twisted detail (reversed sequence)`: ok | D `D7 half right (wrong location)`: ok
- `cross_text_connections.S2_hidden_assumption.hard.w4b1_04` (cross_text_connections__w4.json, key C). A `D4 one text only`: ok | B `D4 one text only`: ok | D `D4 one text only (contradicted by the other)`: ok
- `cross_text_connections.S4_relate.hard.w13b2_08` (cross_text_connections__w13.json, key B). A `D2 wrong side`: ok | C `D5 overstatement plus D2`: ok | D `D3 misassigned function`: ok
- `cross_text_connections.S3_difference.hard.w7b1_08` (cross_text_connections__w7.json, key B). A `D7 both halves unsupported`: label imprecise (coded D7 (half right) for an option with both halves unsupported) | C `D7 half right`: ok | D `D3 twisted details in both halves`: ok

### form_structure_and_sense

- `form_structure_and_sense.R4_present.easy.w3b4_13` (form_structure_and_sense__w3.json, key A). B `simple past where the present is needed`: ok | C `past perfect where the present is needed`: ok | D `past progressive`: ok
- `form_structure_and_sense.R2_ing.easy.w7b1_22` (form_structure_and_sense__w7.json, key A). B `finite where a nonfinite phrase is needed`: ok | C `comma splice via pronoun + finite verb`: ok | D `comma splice via pronoun + finite verb`: ok
- `form_structure_and_sense.R4_present.easy.w6b2_18` (form_structure_and_sense__w6.json, key A). B `simple past where present is needed`: ok | C `past perfect where the cue is present`: ok | D `past progressive`: ok
- `form_structure_and_sense.R1_be.easy.w3b3_17` (form_structure_and_sense__w3.json, key B). A `wrong number (plural present)`: ok | C `wrong number (plural past)`: ok | D `wrong number (plural present perfect)`: ok
- `form_structure_and_sense.R1_lex.easy.w2b1_18` (form_structure_and_sense__w2.json, key A). B `wrong number (plural), present`: ok | C `wrong number (plural), present progressive`: ok | D `wrong number (plural), present perfect`: ok
- `form_structure_and_sense.R6_grid.medium.w12b6_08` (form_structure_and_sense__w12.json, key A). B `plural possessive where one owner is named`: ok | C `needless apostrophe on a plain plural`: ok | D `missing apostrophe and needless apostrophe`: ok
- `form_structure_and_sense.R1_lex.medium.w10b6_08` (form_structure_and_sense__w10.json, key C). A `wrong number verb, plural present (agrees with “States”)`: ok | B `wrong number verb, plural present perfect`: ok | D `wrong number verb, plural present progressive`: ok
- `form_structure_and_sense.R6_grid.medium.w13b1_10` (form_structure_and_sense__w13.json, key B). A `missing apostrophe on the possessor, wrong number`: reason names the key ("requires the singular possessive noun country's") | C `needless apostrophe on a plain plural`: reason names the key ("requires the plural noun regions") | D `wrong possessor number and needless apostrophe`: reason names the key (names both halves of the key)
- `form_structure_and_sense.R5_personal.medium.w3b2_10` (form_structure_and_sense__w3.json, key C). A `wrong-number pronoun (matches residents, educators)`: ok | B `plural demonstrative`: ok | D `plural demonstrative`: ok
- `form_structure_and_sense.R6_grid.medium.w11b1_09` (form_structure_and_sense__w11.json, key C). A `missing apostrophe on the possessor`: reason names the key ("should be singular" plus "needs an apostrophe" narrows to the key) | B `needless apostrophe on a plain plural`: ok | D `wrong possessor number`: ok
- `form_structure_and_sense.R6_individual.hard.w10b2_06` (form_structure_and_sense__w10.json, key B). A `joint possession where possession is individual`: ok | C `missing apostrophe on the second possessor`: ok | D `wrong possessor number (s’ for ’s)`: ok
- `form_structure_and_sense.R6_grid.hard.w14b5_06` (form_structure_and_sense__w14.json, key A). B `needless apostrophe on the plain plural`: reason names the key ("Colonies' is correct ... rings are simply plural" spells the key) | C `wrong possessor number (singular possessive)`: reason names the key ("Rings is correct" plus "colony's" wrong leaves only the key) | D `singular possessive in both slots`: ok
- `form_structure_and_sense.R2_ing.hard.w11b6_05` (form_structure_and_sense__w11.json, key D). A `finite verb where a nonfinite one is needed (past)`: ok | B `finite verb where a nonfinite one is needed (present)`: ok | C `finite verb where a nonfinite one is needed (present perfect)`: ok
- `form_structure_and_sense.R1_be.hard.w10b4_03` (form_structure_and_sense__w10.json, key A). B `wrong number (singular), past`: ok | C `wrong number (singular), present perfect`: ok | D `wrong number (singular), present`: ok
- `form_structure_and_sense.R3_past_participle.hard.w11b6_01` (form_structure_and_sense__w11.json, key D). A `wrong noun as subject (W): the place instead of its climate`: ok | B `wrong noun as subject (W): the cause`: ok | C `nominalised subject (N): “the shelter that Winter Ridge provides”`: ok

### inferences

- `inferences.S9.easy.w2b1_21` (inferences__w2.json, key C). A `off-topic claim (OUT)`: ok | B `reversal (REV)`: label imprecise (coded REV, but a path home is a rival purpose (CAUSE), not a reversal) | D `misreading of the experiment (MIX)`: ok
- `inferences.S6.easy.w5b3_19` (inferences__w5.json, key B). A `unsupported comparison (CMP)`: ok | C `off-topic claim (OUT)`: ok | D `reversal (REV)`: label imprecise (coded REV; the claim about unrelated adopters has no data at all (OUT))
- `inferences.S7.easy.w7b2_22` (inferences__w7.json, key A). B `reversal (REV)`: ok | C `off-topic claim (OUT)`: ok | D `off-topic claim (OUT)`: ok
- `inferences.S2.easy.w10b3_21` (inferences__w10.json, key A). item: findable by elimination (key alone hedges ("may sound different")) | B `recommendation (REC)`: ok | C `unsupported comparison (CMP)`: ok | D `overreach (EXT)`: ok
- `inferences.S1.easy.w7b1_21` (inferences__w7.json, key B). item: findable by elimination (key alone hedges ("may affect")) | A `unsupported comparison (CMP)`: ok | C `wrong variable (VAR)`: ok | D `recommendation (REC)`: ok
- `inferences.S1.medium.w9b1_16` (inferences__w9.json, key D). item: findable by elimination (key alone hedges ("may help")) | A `wrong variable (VAR)`: ok | B `unsupported comparison (CMP)`: ok | C `reversal (REV)`: ok
- `inferences.S8.medium.w5b1_14` (inferences__w5.json, key A). item: findable by elimination (key alone hedges ("may give a rough indication")) | B `unsupported comparison (CMP)`: ok | C `off-topic claim (OUT)`: ok | D `reversal (REV)`: ok
- `inferences.S2.medium.w7b3_13` (inferences__w7.json, key A). B `reversal (REV)`: ok | C `reversal (REV)`: ok | D `off-topic claim (OUT)`: ok
- `inferences.S8.medium.w5b4_13` (inferences__w5.json, key B). item: findable by elimination (key alone hedges ("may have come to")) | A `rival mechanism (CAUSE)`: ok | C `rival mechanism (CAUSE)`: ok | D `unsupported comparison (CMP)`: ok
- `inferences.S8.medium.w12b2_17` (inferences__w12.json, key B). A `rival explanation (CAUSE)`: ok | C `unsupported claim (OUT)`: ok | D `unsupported claim (OUT)`: ok
- `inferences.S9.hard.w11b3_06` (inferences__w11.json, key C). A `rival motive (CAUSE)`: ok | B `swap (MIX)`: ok | D `rival motive (CAUSE)`: ok
- `inferences.S2.hard.w13b2_04` (inferences__w13.json, key C). A `reversal of direction (REV)`: ok | B `rival mechanism (CAUSE)`: ok | D `overreach (EXT)`: ok
- `inferences.S2.hard.w9b3_03` (inferences__w9.json, key D). A `swap (MIX)`: ok | B `rival mechanism (CAUSE)`: ok | C `off-topic claim (OUT)`: ok
- `inferences.S3.hard.w6b1_07` (inferences__w6.json, key A). B `swap (MIX)`: ok | C `overreach (EXT)`: ok | D `reversal (REV)`: ok
- `inferences.S9.hard.w2b3_06` (inferences__w2.json, key A). B `wrong quality (MIX)`: ok | C `rival mechanism (CAUSE)`: ok | D `reversal (REV)`: ok

### rhetorical_synthesis

- `rhetorical_synthesis.RANK.easy.w12b2_20` (rhetorical_synthesis__w12.json, key B). A `PART (one value only)`: ok | C `OG (a different trait)`: ok | D `PART (one value only)`: ok
- `rhetorical_synthesis.DESC.easy.w6b1_20` (rhetorical_synthesis__w6.json, key B). A `OG (who uses it)`: ok | C `OG (covering and smoke opening)`: ok | D `OG (who the Sámi are)`: ok
- `rhetorical_synthesis.EMPH.easy.w10b2_19` (rhetorical_synthesis__w10.json, key A). B `OG (opening and construction time)`: ok | C `OG (function)`: ok | D `OG (type and location)`: ok
- `rhetorical_synthesis.OVERVIEW.easy.w15b2_22` (rhetorical_synthesis__w15.json, key C). A `PART (one step only)`: ok | B `OG (what couscous is)`: ok | D `PART (the last step only)`: ok
- `rhetorical_synthesis.DESC.easy.w4b5_22` (rhetorical_synthesis__w4.json, key B). A `OG (scientific name and range)`: ok | C `OG (function)`: ok | D `VAGUE`: ok
- `rhetorical_synthesis.RANK.medium.w4b1_15` (rhetorical_synthesis__w4.json, key D). A `VAGUE (both films, no order)`: ok | B `PART (one film only)`: ok | C `REL (similarity: same city)`: ok
- `rhetorical_synthesis.EMPH.medium.w15b3_11` (rhetorical_synthesis__w15.json, key C). A `OG (who founded it, no date or duration)`: ok | B `OG (present-day size and visitors)`: ok | D `OG (dates of a building and its restaurant, not of the zoo)`: ok
- `rhetorical_synthesis.DIFF.medium.w3b4_05` (rhetorical_synthesis__w3.json, key C). A `OG (origin of one script’s name)`: ok | B `PART (one script only)`: ok | D `VAGUE (a difference asserted without content)`: ok
- `rhetorical_synthesis.SIM.medium.w4b1_14` (rhetorical_synthesis__w4.json, key C). A `REL (contrast instead of similarity)`: ok | B `PART (one work only)`: ok | D `OG (background and dates)`: ok
- `rhetorical_synthesis.AUD_NEW.medium.w3b4_09` (rhetorical_synthesis__w3.json, key A). B `AUD (place named but not identified)`: ok | C `OG (discovery of the ruins)`: ok | D `AUD (place not identified, one detail only)`: ok
- `rhetorical_synthesis.DIFF.hard.w8b5_03` (rhetorical_synthesis__w8.json, key A). B `FALSE (difference on the wrong dimension)`: ok | C `REL/OG (contrasts the novels, not the narration)`: ok | D `PART (one side only)`: ok
- `rhetorical_synthesis.STUDY.hard.w5b5_01` (rhetorical_synthesis__w5.json, key D). A `FALSE (goal-shaped: the two percentages swapped)`: ok | B `FALSE (goal-shaped: one finding reversed)`: ok | C `OG (aim and method instead of findings)`: ok
- `rhetorical_synthesis.OVERVIEW.hard.w11b1_03` (rhetorical_synthesis__w11.json, key D). A `PART (purpose and one rule, no history)`: ok | B `FALSE (goal-shaped: wrong teams for the first matches)`: ok | C `FALSE (goal-shaped: overclaim)`: ok
- `rhetorical_synthesis.DIFF.hard.w7b1_03` (rhetorical_synthesis__w7.json, key D). A `REL (true contrast on the wrong dimension)`: ok | B `FALSE (goal-shaped: the two technologies swapped)`: ok | C `OG (similarity plus cost)`: ok
- `rhetorical_synthesis.RANK.hard.w10b2_04` (rhetorical_synthesis__w10.json, key D). A `FALSE (goal-shaped: arrival order reversed)`: ok | B `REL (wrong dimension: launch order)`: ok | C `LIST (both dates, no relation)`: ok

### text_structure_and_purpose

- `text_structure_and_purpose.F_example.easy.w10b4_20` (text_structure_and_purpose__w10.json, key D). A `off-text invention (INV)`: ok | B `stance flip (STANCE)`: ok | C `reversal (REV)`: ok
- `text_structure_and_purpose.P_argue.easy.w9b3_23` (text_structure_and_purpose__w9.json, key B). A `reversal (REV)`: ok | C `invented comparison (INV)`: ok | D `invented comparison (INV)`: ok
- `text_structure_and_purpose.P_lit.easy.w8b3_19` (text_structure_and_purpose__w8.json, key C). A `partial (PART)`: ok | B `invented reaction (INV)`: ok | D `reversal (REV)`: ok
- `text_structure_and_purpose.P_profile.easy.w4b3_19` (text_structure_and_purpose__w4.json, key B). A `invented comparison (INV)`: ok | C `stance flip (STANCE)`: ok | D `invented motive (INV)`: ok
- `text_structure_and_purpose.F_lit.easy.w11b1_16` (text_structure_and_purpose__w11.json, key C). A `reversal of the feeling (REV)`: ok | B `invented cause (INV)`: ok | D `invented comparison (INV)`: ok
- `text_structure_and_purpose.S6_field_distinction.medium.w7b4_14` (text_structure_and_purpose__w7.json, key A). B `wholly wrong template (INV)`: ok | C `invented stance, reversed (STANCE/REV)`: ok | D `wrong first move and invented second (INV)`: ok
- `text_structure_and_purpose.F_setup.medium.w6b4_15` (text_structure_and_purpose__w6.json, key B). A `wrong label (REL)`: ok | C `neighbor sentence’s job (PART)`: ok | D `wrong label (REL)`: ok
- `text_structure_and_purpose.S6_field_distinction.medium.w9b1_15` (text_structure_and_purpose__w9.json, key D). A `wholly wrong template (INV)`: ok | B `wholly wrong template (INV)`: ok | C `first move right, later move a stance the text never takes (STANCE)`: ok
- `text_structure_and_purpose.P_lit.medium.w7b3_08` (text_structure_and_purpose__w7.json, key C). A `invented reaction (INV)`: ok | B `invented change (INV)`: ok | D `wrong stance: deliberate for unaware (STANCE)`: ok
- `text_structure_and_purpose.P_lit.medium.w7b1_08` (text_structure_and_purpose__w7.json, key B). A `surface praise read literally (LIT)`: ok | C `off-text invention (INV)`: ok | D `reversal (REV)`: ok
- `text_structure_and_purpose.F_setup.hard.w6b2_06` (text_structure_and_purpose__w6.json, key C). A `wrong relation label (REL)`: ok | B `neighbor sentence’s content (PART)`: ok | D `invented limitation, reversal (INV)`: ok
- `text_structure_and_purpose.S16_finding_pattern_exception.hard.w9b3_07` (text_structure_and_purpose__w9.json, key B). A `moves 1 and 2 right, move 3 reversed (REV)`: ok | C `moves 1 and 2 right, stance flip in move 3 (STANCE)`: ok | D `moves 1 and 2 right, invented move 3 (INV)`: ok
- `text_structure_and_purpose.F_example.hard.w14b1_03` (text_structure_and_purpose__w14.json, key D). A `first part true, later comparison invented (INV)`: ok | B `first part true, reluctance given to the wrong target (SWAP)`: ok | C `invented causal link to the following sentence (INV)`: ok
- `text_structure_and_purpose.S14_project_approach_critique.hard.w13b3_05` (text_structure_and_purpose__w13.json, key A). B `first two moves true, third invented (INV)`: ok | C `wholly wrong template (INV)`: ok | D `first two moves true, third a stance flip (STANCE)`: ok
- `text_structure_and_purpose.S14_project_approach_critique.hard.w2b1_07` (text_structure_and_purpose__w2.json, key C). A `wholly wrong template (INV)`: ok | B `first two moves right, third reversed (STANCE)`: ok | D `second move invented, third a word hook (INV/LIT)`: ok

### transitions

- `transitions.E1_consequence.easy.w12b1_19` (transitions__w12.json, key A). B `wrong grain (example)`: reason names the key (names the key's relation: "it is what the decline led to") | C `false opposition (contrast)`: reason names the key (names the key's relation: "follows from the shrinking supply") | D `wrong time`: reason names the key (names the key's relation: "collapsed because of it")
- `transitions.C3_limiting_fact.easy.w6b2_22` (transitions__w6.json, key B). A `wrong grain (example)`: reason names the key (names the key's relation: "works against the picture") | C `false parallel`: reason names the key (names the key's relation: "contrasts with it") | D `phantom sequence`: ok
- `transitions.X1_example.easy.w2b1_18` (transitions__w2.json, key D). A `false opposition`: reason names the key (names the key's relation: "it is a case of it") | B `premature summary`: reason names the key (names the key's relation: "introduces a specific new case") | C `wrong time`: ok
- `transitions.C1_two_subject.easy.w1b3_20` (transitions__w1.json, key B). A `wrong grain (example)`: reason names the key (names the key's relation: "they work the opposite way") | C `unearned cause`: ok | D `false parallel`: reason names the key (names the key's relation: "cut in the opposite direction")
- `transitions.T1_sequence_time.easy.w14b4_13` (transitions__w14.json, key D). A `false parallel`: reason names the key (names the key's relation: "arrived decades after") | B `wrong grain (example)`: reason names the key (names the key's relation: "happened long after") | C `false opposition`: ok
- `transitions.C1_two_subject.medium.w15b5_05` (transitions__w15.json, key C). A `wrong grain (restatement)`: ok | B `false parallel`: reason names the key (names the key's relation: "their situations differ") | D `unearned cause`: ok
- `transitions.C1_two_subject.medium.w8b2_07` (transitions__w8.json, key D). A `wrong grain (restatement)`: reason names the key (names the key's relation: "a different bird that feeds differently") | B `wrong grain (example)`: reason names the key (names the key's relation: "the opposite way of feeding") | C `unearned cause`: ok
- `transitions.C2_belief_finding.medium.w2b3_10` (transitions__w2.json, key B). A `additive decoy`: reason names the key (names the key's relation: "it overturns it") | C `unearned cause`: reason names the key (names the key's relation: "the finding contradicts it") | D `wrong grain`: ok
- `transitions.E1_consequence.medium.w4b3_11` (transitions__w4.json, key B). A `false opposition (concession)`: reason names the key (names the key's relation: "because of it") | C `false parallel`: reason names the key (names the key's relation: "what follows from") | D `phantom time`: reason names the key (names the key's relation: "a result of the channel")
- `transitions.U1_culmination_alt.medium.w12b4_14` (transitions__w12.json, key A). B `false parallel`: reason names the key (names the key's relation: "carried out at Kisumu") | C `wrong grain (restatement)`: ok | D `false opposition (contrast)`: ok
- `transitions.M1_emphasis.hard.w2b4_03` (transitions__w2.json, key C). A `false opposition`: reason names the key (names the key's relation: "supports the claim") | B `false opposition`: reason names the key (names the key's relation: "it is evidence that tidal power is marginal") | D `additive decoy`: reason names the key (names the key's relation: "the strongest evidence for the claim")
- `transitions.U1_culmination_alt.hard.w3b4_03` (transitions__w3.json, key A). B `unearned cause`: reason names the key (names the key's relation: "the final outcome of the long puzzle") | C `additive`: reason names the key (names the key's relation: "it ends the debate") | D `unearned cause (purpose)`: ok
- `transitions.M1_emphasis.hard.w7b4_04` (transitions__w7.json, key A). B `false opposition (concession)`: ok | C `additive`: reason names the key (names the key's relation: "supports the claim") | D `unearned cause`: ok
- `transitions.A1_addition.hard.w8b1_06` (transitions__w8.json, key D). A `wrong grain (restatement)`: ok | B `wrong grain (specification)`: reason names the key (names the key's relation: "it is a new method") | C `false opposition`: ok
- `transitions.K2_qualification.hard.w5b2_02` (transitions__w5.json, key D). A `unearned cause`: reason names the key (names the key's relation: "a problem for the claim") | B `wrong grain (specification)`: reason names the key (names the key's relation: "weakens rather than illustrates") | C `additive`: reason names the key (names the key's relation: "a fact that complicates that link")

### words_in_context

- `words_in_context.B5.easy.w9b4_24` (words_in_context__w9.json, key A). B `plausible but unsupported (UNSUP)`: ok | C `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B6.easy.w3b7_18` (words_in_context__w3.json, key B). A `reversal (ANT)`: ok | C `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B1.easy.w8b4_15` (words_in_context__w8.json, key D). A `near miss: right field, wrong relation (a result of sensing, not the sensing itself) (CONNOT)`: reason names the key ("the first sentence is about sensing" defines the key) | B `plausible but unsupported (UNSUP)`: ok | C `plausible but unsupported (UNSUP)`: reason names the key ("ways plants notice them" defines the key)
- `words_in_context.B6.easy.w12b2_18` (words_in_context__w12.json, key C). A `plausible but unsupported (UNSUP)`: ok | B `plausible but unsupported (UNSUP)`: reason names the key ("evidence linking him to it" defines the key) | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B6.easy.w8b6_19` (words_in_context__w8.json, key C). A `plausible but unsupported (UNSUP)`: ok | B `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B1.medium.w5b1_09` (words_in_context__w5.json, key A). B `near miss: built from half of the clue (CONNOT)`: label imprecise (name mixes HALF and CONNOT; a word built on the 'lost' detail is a topic echo (ASSOC)) | C `reversal (ANT)`: ok | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B1.medium.w2b1_09` (words_in_context__w2.json, key A). B `right field, wrong nuance (CONNOT)`: reason names the key ("describes him uniting them") | C `reversal (ANT)`: reason names the key ("brings the traditions together") | D `plausible but unsupported (UNSUP)`: reason names the key ("combine the traditions")
- `words_in_context.B6.medium.w13b1_08` (words_in_context__w13.json, key B). A `plausible but unsupported (UNSUP)`: reason names the key ("the part of recovery that is still incomplete") | C `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: reason names the key ("the part of recovery that is still missing")
- `words_in_context.B3.medium.w3b2_11` (words_in_context__w3.json, key C). A `reversal (ANT)`: reason names the key ("the opposite of receptive" names the key) | B `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: ok
- `words_in_context.B1.medium.w2b2_09` (words_in_context__w2.json, key D). A `reversal (ANT)`: reason names the key ("the gears time that movement") | B `plausible but unsupported (UNSUP)`: reason names the key ("control the timing of the legs") | C `reversal (ANT)`: ok
- `words_in_context.B2.hard.w13b6_05` (words_in_context__w13.json, key C). A `wrong nuance, degree or agent (CONNOT)`: reason names the key ("an unreliable guide" defines the key) | B `plausible but unsupported (UNSUP)`: ok | D `plausible but unsupported (UNSUP)`: reason names the key ("the absence of marks can mislead")
- `words_in_context.B4.hard.w6b5_06` (words_in_context__w6.json, key C). A `reversal (ANT)`: ok | B `plausible but unsupported (UNSUP)`: ok | D `half the clue (HALF)`: reason names the key ("the genus offers the whole range" defines the key)
- `words_in_context.B5.hard.w2b3_04` (words_in_context__w2.json, key B). A `reversal: negation flip (ANT)`: ok | C `plausible but unsupported (UNSUP)`: ok | D `reversal: negation flip (ANT)`: ok
- `words_in_context.M1.hard.w8b5_05` (words_in_context__w8.json, key A). B `another sense of the target (SENSE)`: reason names the key ("as a person's manner can") | C `another sense of the target (SENSE)`: reason names the key ("his everyday manner" is the key's meaning) | D `another sense of the target (SENSE)`: ok
- `words_in_context.B5.hard.w10b3_05` (words_in_context__w10.json, key C). A `wrong nuance, degree or agent (CONNOT)`: ok | B `reversal: implied logic (ANT)`: ok | D `plausible but unsupported (UNSUP)`: ok
