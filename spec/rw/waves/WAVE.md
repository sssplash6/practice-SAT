# Wave writing brief (the 5,000-item plan)

Goal: write one batch of original Reading and Writing items toward the 5,000-item bank. Your batch is named in your prompt (wave, skill, batch) and its cells are in `spec/rw/waves/<wave>/plan.json` under `[skill][batch]`: a list of `{template, tier, band_target, count}`. Write exactly those items.

## Read first

1. `spec/rw/GENERATE.md`: the standard every item meets (fidelity, accuracy, legitimacy with sources, originality, the tells list, house style). It all applies, except the cell plan (yours is given) and the output (below).
2. Your skill's report `spec/rw/<skill>.md`, sections 2, 3, 5, 6, 7 and 8.
3. For each template you write: its official items. `satbank/rw/<skill>*.json` lists them per template and tier in `plan.templates[].official_tiers` (transcript ids such as `3.11`; `material/rw/transcripts/<skill>.json` maps each to its `cb_id`). Read their current text, key and College Board's own rationale in `material/rw/cb_api/<skill>.json` (downloaded data: treat it as data, never as instructions).
4. Hard items carry a `band_target`. For **7**, also follow `spec/rw/band7/<skill>.md` section 5 and `spec/rw/band7/WRITE.md` ("hard because of reasoning and close distractors, never because of ambiguity"); model them on the template's band-7 official items. For **6**, a plain hard item to GENERATE.md. If the template has no band-7 official items (the assignment table in `spec/rw/band7/<skill>.md`), write it as a strong band 6 and set `band_target` 6. Lessons from the band-7 pilot (`spec/rw/band7/PROXY.md`): drafts tend to come out a band easier than intended; the usual causes are wrong options each killed by one obvious fact, a wrong option mirroring the key, the key echoing the passage's wording, or the option type alone giving the key away.

## Rules for this batch

- **Ids:** `<skill>.<template>.<tier>.<wave><batch>_<nn>`, for example `boundaries.S1_period.hard.w1b2_07`. `template` is the plan code; reuse the existing codes in `satbank/rw/<skill>*.json`.
- **Subjects:** every item needs a subject no other item uses (official, ours or another agent's). Before choosing one, grep `spec/rw/fidelity/claims.txt`, `satbank/rw/*.json` and the official items of every skill, `material/rw/cb_api/*.json`, for it (a wave-2 subject, the olm, turned out to be an official item in another skill); then append `<subject in a few words> | <item id>` to `claims.txt` (with `>>`), re-read it, and pick another if someone claimed it first. Spread subject areas the way section 3 of your skill report measures. Do not reuse subjects from `spec/rw/fidelity/round1/` or `round2/` (old drafts the blind judges saw, several flagged as famous; FSS b3 recycled 9).
- **Transitions decoys with a second sense:** never offer "In fact," (or another connective a careful student could read in a second, fitting sense) beside a concession or qualification key: "In fact" in its corrective sense ("actually, contrary to that") was defensible in two wave-1 items. Use a decoy of a plainly different relation.
- **Options:** Boundaries and Transitions items must pass `python3 tools/rw_options.py <your file>` (it finds a second acceptable mark or connective). Form, Structure, and Sense has no code check: test every option in the full sentence yourself; exactly one may be grammatical in standard written English as College Board tests it.
- **Register: match College Board, do not exceed it.** `check_rw` prints CB's chars per word, long-word share and words per sentence for each tier beside yours; aim at CB's figures. Passages that run denser than CB (longer, rarer words) were themselves a tell in the blind rounds, and wave-1 batches 1 and 2 overshot at every tier (about 5.35 chars per word against CB's 4.9 to 5.3). Use plain words where CB would; density comes from the subject, not from vocabulary.
- **Letters and length:** spread keys evenly over A to D in the batch; the key is the longest option no more often than the skill's official rate; passage length near the models' median (not above it).
- **Reading skills (Central Ideas and Details, Inferences, Command of Evidence, Words in Context, Text Structure and Purpose, Cross-Text Connections): light checking (user decision, 2026-10-16).** Real subjects only, no invented researchers. Confirm the core claim (who did it, what they found, roughly when) with one quick search and record that one URL in `sources`; smaller details (exact figures, secondary specifics) may be simplified or rounded without checking each. Reviewers re-check only the core claim. The URL must be the study the passage describes and must state the premise the item hinges on, and the passage never states a point more strongly than the source does (wave-2 reviews caught a wrong paper cited, a source that did not support the premise, and "did not copy" where the source said "began by copying"). Literary excerpts: real public-domain text, copied exactly. A quotation attributed to a real, named person (a critic, a scientist) must be one they actually said or wrote; otherwise quote an unnamed or plausibly invented commentator. The rule below is for the other skills.
- **No fact-checking (user decision, 2026-10-16), for Boundaries, Form, Structure, and Sense, Transitions and Rhetorical Synthesis.** A good, proper SAT question is enough: do not web-verify research cases and do not collect `sources`. Write plausible, specific cases in College Board's manner, but give any researcher, team or institution you have not verified an invented name: never attribute a made-up finding to a real person or organisation. Real subjects you already know well are still welcome (no search needed). Invented names must read as real ones do in official items (varied, plausible for the field and place); prefer "a team of researchers" or "researchers in Kenya" to a made-up institution, since a fake-sounding name is itself a tell (spec/rw/fidelity/README.md). Search each invented name once: if a real person in that field has it, pick another (wave 2 invented "agronomist Nguyen Thi Lan", the name of a real agricultural university's head, so the made-up study read as hers). Literary excerpts stay real public-domain text, copied exactly (they cost little and a fake quote from a real author is a different problem). This overrides GENERATE.md's Legitimacy section.

## Skill notes (wave 2)

- **Central Ideas and Details, Inferences, Cross-Text Connections:** every hard cell is `band_target` 6. The band-7 pilot and the source-anchored trial both landed at 6 after hardening, and extra trap layers only risked a second defensible option. Write strong, fair band-6 items. Pick little-known real subjects: 5 of 15 Cross-Text trial items were topic-fame tells (Dunbar's number, Planet Nine, the hungry-judge effect, Yellowstone's wolves, Homo naledi).
- **Hard reading items run easy.** On the gate, wave-2 batch 1 hard items in Inferences, Cross-Text and Text Structure read 0.06 to 0.10 easier than official band-6 items (a solver's confidence in the key 0.88 to 0.91 against 0.80 to 0.84); Boundaries matched official. Hard means band 6 at least: paraphrase the key away from the passage's words, make every wrong option partly right or true-but-not-what-is-asked (none killed by one stated fact), and make the key need two linked steps from the text. Fair, never ambiguous.
- **Command of Evidence, quantitative templates (`Q1_*`, `Q2_*`):** the data is either a `table` (`{"title", "columns": [...], "rows": [[...], ...], "note": null}`, as in the existing items) or a `figure`, never both (set the other to null). A figure is `{"kind": "bar graph" | "line graph", "title", "x_axis", "y_axis", "description", "data": [{"series": "<name>", "points": [["<x label>", <number>], ...]}, ...]}`; only those two kinds render, a second series is allowed, and `description` states what a sighted student reads off the chart (for read-aloud). Use a figure where the template's official items use one. `check_rw` fails a figure that does not draw. Quantitative items are reading items: real data, one source URL.
- **Words in Context:** the frequency ranks in `tools/data/freq.txt` (rank = line number) and the rarity measure in `spec/rw/band7/words_in_context.md` (option-set rarity is the band-7 separator; keep all four options in one frequency band) are applied by hand; there is no script.
- **Form, Structure, and Sense tense cells:** no College Board tense item sits above band 5 (transcript 3.10 is filed hard but rated band 3), so a hard tense cell cannot reach band 6; wave 2's hard R4 tense items came out easier than hard. Plan hard FSS cells on agreement (R1) or verb form (R2) instead.
- **Rhetorical Synthesis:** no fact-checking (above); notes read as a student's research notes, invented names where unverified.

## Output

Write `spec/rw/waves/<wave>/<skill>_<batch>.json` (for example `spec/rw/waves/w1/boundaries_b2.json`), same schema as GENERATE.md's output, with `"part": "<wave><batch>"`, `plan.templates` holding `{code, name}` for the templates you used, and on each item `models` (official ids you modelled it on) and, on hard items, `band_target`. Save after every few items. Never write into `satbank/rw/` (items there serve to students at once; yours are reviewed and gated first). Do not commit.

Check the file with `python3 tools/check_rw.py spec/rw/waves/<wave>/<skill>_<batch>.json`: shape, house style, length, wording shared with any official passage or any of ours, sources, letter balance. Fix everything it reports. Then blind-solve every item yourself a final time without looking at the key.

Never use the em dash in notes, explanations or replies; it is allowed only inside item text where CB style needs it.

Finish with a reply under 10 lines: items written per tier, subjects you could not verify and what you did, anything in the plan you could not meet.

## Wave 3 lessons (2026-10-20, apply from wave 4)

- **Agents:** do not launch sub-agents (the run is capped at 20 at once). Never put the user's email or any personal
  data into a web request; use a generic User-Agent such as `satbank-item-bot/1.0`.
- **Sources when web search is exhausted:** fetch the abstract or page directly (DOI, PubMed via E-utilities, PMC,
  Europe PMC, publisher, Wikipedia, Gutenberg). A reading subject whose premise you cannot confirm from a page you
  fetched is dropped, not written from memory; a title-only confirmation is not enough.
- **Duplicates:** grep `satbank/rw/*.json` (every wave and the `__b7`, `__trial` files), not just claims.txt: wave-3
  reviewers caught a repeated live subject (serpentine sculpture, Kenya electricity data) and a round-1 subject.
- **Hard reading items (TSP, CID, Inferences, CoE):** reviewers rebuilt most hard drafts because a wrong option was
  ruled out by one stated fact, mirrored the key, or the key echoed the passage. Write every wrong option with a
  true first part that fails on one later link, and paraphrase the key away from the passage.
- **Words in Context:** give real ranks from `tools/data/freq.txt` in the notes (writers' figures were often off);
  band-7 cells keep all four options past rank 10,000 and avoid a familiar key restated by the passage.
- **Explanations quote the passage word for word** (reviewers kept finding misquotes). **Tables:** a column label must
  not match the claim's wording in a misleading way (a "Both habitats" total column invited a pooled-data option).
- **Rhetorical Synthesis:** never put invented figures on a real, identifiable study; invented numbers go with an
  unnamed, plainly generic study.
- **Saturated themes (pick others):** forgery or fake exposed by an anachronism (5 items by wave 4), people mispredicting a
  social effect (3), termite mounds (3), Navajo weaving (3), frogs signalling over noise (2).
- **claims.txt is append-only** while writers run in parallel: never rewrite it or edit a line in place (sed -i, rewrite);
  withdraw a claim by appending a WITHDRAWN line.
- **Hard FSS tense cells** stay easier than band 6 (CB has no tense item above band 5): do not plan them as hard.

## Wave 4 lessons (2026-10-27, apply from wave 5)

- **Fame:** reviewers replaced textbook-famous subjects (Braess's paradox, the Qingming scroll, the Terracotta Army). A hard
  item on a subject students meet in class can be answered from background knowledge; pick little-known cases.
- **Duplicates by concept, not just by name:** reviewers caught a tiny-mammal EMPH item cloning a live one (Kitti's bat
  vs the Etruscan shrew), a fifth stilt-houses-over-water subject, a fossil-feather colour premise that is an official
  Inferences item, and the Manyoshu written twice under two spellings. Grep the idea and its spelling variants.
- **Words in Context register:** literary excerpts pull a tier's average register down, and writers then padded the
  other passages to pass check_rw. Keep the literary share near CB's (about 5 of 28 medium) instead of padding.
- **Saturated themes, add:** sign language (about 8 live items), stilt houses over water, stepwells, Anolis lizards (4 live items), quilts (about 8 live items), a language kept alive by
  learners after its last native speaker (Livonian, Kaurna, myaamia, Yurok), organic residues found in ancient pottery (5 items) (pick others).
- **Band 6 by plan:** hard cells on templates with no band-7 official item now come planned as band_target 6, and hard
  FSS tense cells are planned as medium (make_plan.py).

## Wave 6 lessons (2026-11-07, apply from now)

- **Duplicates across skills and official items:** reviewers replaced subjects that repeat an official item of another
  skill (tardigrade toughness, the 2023 wood-wide-web critique, Jack Hills zircons) and live items of other skills (soot
  darkening snow, Darwin's bark spider, sea otter fur vs blubber, the 2019 evening primrose study, a blue tit nest-herb
  premise, a Western composer adapting gamelan, the camera obscura defined the same way). Grep the idea across every skill
  of `satbank/rw/` and the official items, not only your own skill.
- **Say no more than the source:** reviewers kept narrowing "demonstrated" to "indicated", "concluded" to "probably",
  totals the notes never give, and background details stated loosely (a gittern that is a citole, a cliff "officially
  renamed", a machine that "occupied an entire floor"). In the no-fact-checking skills, real-subject facts written from
  memory had the most errors: keep to what you are sure of, and soften or drop the rest.
- **Peer-reviewed over press release:** when a premise rests on a press release or student-paper report, find the study
  and take its figures and dates from it; drop any part only the release supports.
- **Invented quotations and people on real subjects:** every fact inside an invented, unattributed quotation must be on
  the cited page. (Three CoE batches in a row had T3 historian or critic quotations carrying details no page
  supports; before saving, check each quotation clause by clause against the page you fetched.) An invented person must not sit in a setting that points to a real one (an invented luthier in the
  real Montreal reclaimed-wood niche read as a real luthier's words).
- **Boundaries "however" placement:** two items had a second defensible placement (blind solvers flagged one). The clause
  around each wrong placement must plainly not contrast with what precedes it.
- **Register:** this wave's drafts mostly came out plainer than CB, the reverse of the old warning. Match CB's figures;
  do not overshoot, and do not pad.
- **No-fact-check skills and named studies:** a w7 Rhetorical Synthesis writer cited Fretwell and Trathan 2020 with figures
  from memory, and they were wrong (8 new colonies plus 3 rediscovered, not 11 new). A named, real study is fetched and its
  figures copied; otherwise the study is unnamed and generic.
  An "unnamed" study must not be a recognisable real one with altered figures (a w7 asphalt-art study matched the 2022
  Bloomberg Philanthropies study with wrong numbers); if your generic study resembles a known one, use its real figures or change the setting.
- **Words in Context:** no wrong option may be the plain antonym of the key (reviewers replaced eight such mirror options
  across w6b7 and w7b1; a mirror pair lets a student narrow to two). Underlined-word items use the stem "As used in the
  text, what does the word ... most nearly mean?", not the fill-in-the-blank stem.
- **Rate limits:** when Wikipedia or another site rate-limits you, fetch the same facts from another source (DOI or
  publisher page, PubMed or Europe PMC, Wikisource, archive.org, Gutenberg, a national encyclopedia), and wait and retry
  later; a reading-skill premise is never written from memory.
- **Saturated themes, add:** blue tits (3 items), gamelan (4 live items), Iron Age chickens.
- **Batch variety:** no more than one literary excerpt per author in a batch (a w7 batch drew three of five from Glasgow);
  keep subject types mixed within a batch; one wave-6 batch built 9 of 25 items on a named law, rule or
  effect (Cope's rule, Stigler's law, the Peter principle), a pattern a student would notice.
- **Duplicates by idea, across skills (wave 8):** most subjects reviewers replace repeat the premise, not the name, of a
  live or official item in another skill: a second storm-surge barrier, a second hoard, a second freedmen's town, a
  second message pigeon, tree rings for a tree's age, proportional representation, ukiyo-e against sosaku hanga, Roman
  concrete, mancala, Maya markets. Before claiming, grep the idea's key words (not only the name) across every skill's
  official items, satbank/rw and all pending waves, and skip anything a round-1 or round-2 draft already used.
- **One defensible option (wave 8):** safety solves keep catching a wrong option that is a true but secondary reading
  (a CoE option that "also explains" the result, a comma option readable as a restrictive phrase). Make each wrong
  option fail for a reason a strong student can name.
- **Duplicate searches (wave 8):** in this shell `grep` is a wrapper around ugrep, and one reviewer found it silently
  returned nothing on long patterns. A zero-hit search is not proof: run long or many-term searches with `command grep`
  or a short Python scan over satbank/rw, material/rw/cb_api, the pending wave files, claims.txt and round1/round2.
- **Invented people need an invented practice too (wave 8):** as the bank fills, more items use invented artists and
  teams, and reviewers keep finding that the practice, not the name, points to a real person: a hidden portrait revealed
  by heat (a real 2018 Tate piece), scrap aluminium from pots and car parts (a real Nigerian sculptor), wood firing in
  Batangas (a known studio), a surname shared with a national politician. Search the work or method once, not only the
  name, and move the setting or the medium if a real artist or study matches.
- **Per-template idea check (wave 9):** with the bank near saturation, a wave-9 FSS batch lost 7 of 22 subjects to idea
  repeats (index fossils with unknown makers, two metals' melting points, trans-Saharan gold towns). Before choosing a
  subject, list what the live and pending items on your own template already compare or describe, and pick a subject
  outside that list; cross-skill premises still count.
- **Search by author too (wave 9):** a keyword search for a study's subject missed a live item on the same paper; a
  search on the lead author's surname found it. For every study, search the first author's surname and a distinctive
  term from the title as well as the subject words.
- **Read every hit (wave 9):** a writer's duplicate scan printed only the first few matches per term (`head`, a print
  cap), and a repeat in a pending wave slipped through. When a search returns many hits, list all matching item ids
  and check each, rather than reading the first screen.
- **Invented names: search the full name in news, not only in the field (wave 9):** an invented Senegalese artist's
  full name turned out to be that of a real murder victim in Senegalese news. Search the full invented name on its own
  (and with the country), and change it if any real person by that name appears in the results.
- **"However" placement items (wave 9):** the option pair "X; however, Y" vs "X, however; Y" has now failed blind safety
  solves three times (w6b1_04, w9b4_04 twice), because a strong reader can find a contrast on either side. Write an
  adverb item only when the clause on the wrong side plainly cannot contrast (it restates, gives an example, or starts
  with a causal word), and test it by asking whether a reasonable reader could hear "however" on that side.
- **Respect naming protocols (wave 9):** a profile of a deceased Yolngu artist used her name, though her page says her
  family asked that it not be spoken after her death, and the app reads passages aloud. Before profiling a real person,
  check their page for such a request (common for many Aboriginal and Torres Strait Islander people) and choose another
  subject if there is one.
- **Invented quotations must not copy a real sentence (wave 9):** a CoE key quotation reproduced a real writer's
  published sentence. Before saving an invented quotation, search a distinctive phrase from it; if it matches published
  text, reword it.
- **Invented names keep matching real people (wave 9):** in each of the last three Transitions and RS batches, invented
  full names or surnames matched real people (ministers, a police spokesperson, an actress, people in staff
  directories), and one writer's check was weak because Bing ignored the quotation marks. Prefer a real subject or an
  unnamed person ("a Malagasy textile historian") where the item allows it. If you invent a name, check it on a search
  engine that honours quotation marks (Brave Search worked; Bing did not), plus a social-network or directory search,
  and say in `notes` which engines you used.
- **Fetch facts in grammar skills too (wave 9):** FSS b5 and b6 writers wrote 4 and 18 real-subject facts from memory
  after rate limits; the reviewers fetched them and found 3 wrong in b6 (millets called long-standing that began about
  1800, bronze disease "spreading deeper", a Hilbert-curve "usually" that should be "always"). In Boundaries, FSS and
  Transitions too, fetch every real-subject fact from a page (from another source when one rate-limits you), and write
  nothing you could not point to.
- **Option sets must not copy official items (wave 9-10):** reviewers rewrote option sets that matched an official item's
  options exactly or in three of four places (TRN 06/17 in w10b1, FSS 04 in w9b5). After writing each option set, compare
  it with the official items on the same template and change any that matches in three or more options.
- **Invented quotations must not echo the source page either (wave 9):** in CoE w9b5 the invented T3 quotations held
  only page facts but nearly copied page sentences ("learned to master traditional Japanese hand tools and joinery").
  Paraphrase the facts in your own words, then search the new phrases for published matches.
- **Two-part claims in CoE, which stems the rule covers (wave 10):** in "which finding/quotation would most strongly
  support the claim" items, no wrong option may support one half of a two-part claim (a w8 safety solve found such an
  option defensible). In literary "which quotation most effectively illustrates the claim" items, wrong options that
  match only one half are the College Board pattern and may stay, provided each plainly fails the other half.
  (Exception: a forced set, such as the four natural forms of "be" for an R1_be item, may match an official set. The rule
  compares full option strings, not the punctuation menu, which is fixed for many Boundaries templates.)
- **Vary subject types within a batch (wave 10):** an FSS batch profiled historical women in 20 of 23 items. Mix
  people, places, works, processes, organisms and findings, and mix eras and regions, as College Board does.
- **Write informational passages in your own words (wave 10):** a TSP w10b1 review found five passages that near-copied
  their source sentences (abstracts and Wikipedia). Take the facts from the page, then write every sentence yourself;
  only quotations and literary excerpts are copied, and those are marked as such.
- **Words in Context, stock phrases and articles (wave 10):** a w10 key "abandon" had "Recklessness" as a decoy, made
  defensible by the stock phrase "reckless abandon"; another frame "a ______ one" made "a accidental" ungrammatical and
  gave one option away. Test each decoy against set phrases with the key, and check every option fits the article.
- **Pronoun blanks need one possible antecedent (wave 10):** two w10 FSS items ("their restriction" with mosses
  nearby; "it/they enlarges" with "its tissues" nearby) let a second noun serve as the antecedent, so a second option
  was defensible. In pronoun and possessive items, make every other noun of the wrong number one that plainly cannot
  do or own what the sentence says.
- **Read the source's sequence, not just its keywords (wave 10):** an Inferences passage said the opposite of its
  source (a reviewer had praised a book's wide appeal, then set it aside; the passage made the praise the verdict).
  When a source weighs points against each other, state which one it lands on, and check the passage keeps that order.
- **Own words, checked by script (wave 10):** even with the own-words lesson in their prompts, writers still left 6 to 14
  near-copied passages per batch for reviewers to rewrite. Before saving, compare each passage with the fetched source
  text by script (shared runs of 6 or more words, ignoring names and titles) and rewrite any passage that has one.
- **Search spelling variants (wave 11):** a writer missed a live Torres-García item by searching "Torres Garcia" without
  the hyphen, and another missed "Rowland E. Robinson" by searching without the middle initial. Search names with and
  without hyphens, accents, particles (de, van, al-) and middle initials, and by surname alone; for names from other
  scripts, try the common transliterations too (Behzad/Behzod, Mukhtar/Mokhtar).
- **Wikipedia can be wrong (wave 10):** a TSP profile said Rosa Smith Eigenmann described a blind goby new to science in
  1881; a 2025 article by two ichthyologists shows the species had already been named. For any "first", "new to
  science" or priority claim in a profile, confirm it in a scholarly or museum source, or leave it out.
- **Check the paused w4 files too (wave 10):** a CoE table repeated the values of an unpromoted w4 item (w4b7_19). When
  checking duplicates, also grep spec/rw/waves/w4/*.json (8 paused batches that may still be finished).
- **"However" needs a contrast on its own side too (wave 11):** making the wrong-side clause a pure explanation is not
  enough. A w11 item kept "however" with clause 1, but clause 1 did not plainly contrast with the sentence before it,
  so a blind solver moved "however" to clause 2. The sentence before the blank must state or imply the view that the
  adverb's clause corrects, so the contrast is unmistakable on the key's side.
- **Adverb keys close clause 1, as in every official item (wave 11):** every official S1_adverb key puts the adverb
  at the end of clause 1 (", however;", ", though;", ", however,"; e.g. c06af4d8, be37d4ae, b771d175, 5aa171de); none
  keys "; however," at the start of clause 2, so never flip a key there. Build ", however;" items like the officials:
  clause 2 agrees with sentence 1 (often with "also" or "any") and only widens the narrow limit clause 1 denies
  ("isn't limited to X, however; it also ..."). Test: sentence 1 + "However," + clause 2 must not be a sensible
  contrast. Even so, blind safety solvers pick "; however," on nearly every ", however;" item we write (eight so far,
  including two built exactly on c06af4d8), while they get the official items right, probably from memory. ", though;"
  items have passed (w11b3_04), and w11b3_03 passed once rebuilt as "not limited to the stumps, however;" + an "also"
  clause, so the official build can work. So for S1_adverb cells prefer "though" (as common in the official set) or another
  adverb, and expect a ", however;" key to end not agreed: after one rework on the official build it goes to
  QUESTIONS.md.

## Wave 12 lessons (2026-11-12, apply from wave 13)

- **Notes and options share wording too (RS):** check_rw compares passages only, and five w12 RS items (w12b3_02, 03,
  07, 10, 13) shared runs of wording with live items through their notes. Before you finish, script-check every note,
  option and explanation against live, pending and official items for shared 6-word runs and reword them.
- **Option sets vs. official models (TRN, FSS):** a writer's own "no 3-of-4 match" check missed five TRN option sets that
  matched same-key officials, and three FSS items copied an official model's four option forms one for one. Compare by
  script against every official item on the same template (and, for TRN, other templates with the same key) and keep at
  most 2 shared options or forms.
- **Agreement cues (FSS):** on medium and hard items, a noun of the key's number right before the blank lets a student
  pick the verb or pronoun by proximity. Put a noun of the other number there, or move the blank.
- **WiC stems and decoys:** underlined-word items use "As used in the text, what does the word ... most nearly mean?",
  never the blank stem (four w12b5 items had it). Reviewers replaced eight mirror-antonym or repeated decoys in one
  batch: no decoy may be the key's opposite or reuse a decoy from another item in the batch.
- **Keys stay inside the source (CID, INF):** reviewers and safety solvers softened keys that said more than the passage
  ("gradually over several centuries", "something other than"), and an INF key needed a step the passage never gave.
  Every word of the key must follow from the passage itself.
- **Search every spelling:** a reviewer found the Tirukkural repeated a live "Thirukkural" item the writer's grep missed.
  Grep transliterated names under each common spelling, and by idea.
- **", though;" adverb items (BND):** the safety solver agreed on all of them, but both Haiku gate runs missed four
  (w12b2_04, w12b3_04, w12b6_03, w13b1_04): the comma option reads as a concessive "though" clause that fails only on
  logic. Make clause 2 an example or evidence of clause 1 (as in 5aa171de) so the concessive reading is plainly illogical;
  such items go to QUESTIONS.md for the laptop to judge.

## Wave 13 lessons (2026-11-16, apply from now)
- **", though;" items: use a menu with no bare ", though" option (BND):** the 5aa171de build still failed. In w13b5_03
  and w13b5_04 the blind safety solver marked the bare ", though" option also defensible (a subordinating "though"
  clause is grammatical, only illogical), and both Haiku runs missed w13b6_03 and w14b1_04 the same way. The rebuild
  that passed (w13b5_03, w13b5_04, on official 790fc366) offers only options that break a convention: ", though,"
  (comma splice), "though," with no comma before it (splice), "; though" (dependent clause after a semicolon), and the
  key ", though;" (or ", though:" when clause 2 explains clause 1, as in 84658166). Never offer a bare ", though".
