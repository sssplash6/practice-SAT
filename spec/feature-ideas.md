# satbank feature ideas

One list, three sources. Nothing here is started; none is a commitment. Costs are rough.

Last updated 2026-11-02.

---

## Source A: satashkent comparison (2026-10-30)

From walking `1600.satashkent.uz` and `duels.satashkent.uz` (your other platform) and comparing feature-by-feature against satbank. Full write-up was saved to that session's scratchpad as `satashkent-vs-satbank.md`.

Where we are already ahead (do not copy): wrong-answer handling (names the trap + repair question vs their "Try again"), bigger and cleaner bank (4,819 R&W + 414 Math templates vs 2,977 with duplicates), full adaptive SAT, parent page and emails, calmer screens.

**Cheap wins**
- A1. Fix our broken push notifications. The Settings switch calls `/api/push/key`, `/subscribe`, `/next`, `/stop`, but those server routes do not exist. Build them or hide the switch.
- A2. "Ask later" button during a test that feeds a review inbox.
- A3. Pronunciation on word cards via the browser's free `speechSynthesis` (no audio files).
- A4. Bank progress counter ("X of 4,819 seen"), split by subject and difficulty.
- A5. Make sure Today's "Up next" card actually shows the plain-words "why" we already store.

**Medium effort**
- A6. Discussion under each question (with moderation from day one).
- A7. Simple async duels built on our existing rivals, rematch and rating: challenge a rival to the same 5 questions, each plays when they like, then compare.
- A8. Goal university sets the target score (SAT ranges, aid, deadlines for ~50 schools students actually apply to).
- A9. AI video explanation + AI assistant (overlaps Source B #2 and #5).
- A10. One page for fixing mistakes (weak topics sorted by "most to repair", next badge and how close).
- A11. Announcements (mock dates, new content).

**Big, only if the business needs it**
- A12. Homework with due dates (reuse `/api/sets/{code}/results` as the gradebook; do not rebuild a school platform, sat26 does classes).
- A13. Support tickets with replies.
- A14. Topic roadmap map, PDF library, referrals, booking, payments, customizable dashboard (last one fights our calm-screen rule).

**Their mistakes to never ship:** raw LaTeX on results, internal IDs as question titles, a Desmos trial watermark, duplicate/near-identical questions, wrong "1 / 10 correct" headers, 403 on reload, stale tab titles, no duel moderation (slurs in tournament names), slow calculator.

---

## Source B: cool-ideas shortlist (2026-10-28)

Kept after three rounds. The chess.com-style game mechanics (bot rivals, titles, berserk, school wars, etc.) were all rejected as "bs": do not re-pitch.

- B1. **Step replay.** Math worked solution drawn line by line on a browser board from the item's own `steps` (shows the student's actual numbers). No AI, $0/view.
- B2. **AI whiteboard video, kept narrow.** R&W only (fixed items), the most-missed ones, generated once and cached. Uses the `tools/explainer` prototype, played live by `board.html`. Measured ~$0.018 script + ~$0.045 voice per video.
- B5. **"Ask about this question" chat.** Grounded in the item's explanation and wrong-choice notes, with a daily cap.
- B7. **Snap your scratch work.** Photo of handwritten Math working; a vision model points to the first wrong line (~1 cent).
- B8. **"Show me the evidence".** R&W explanations quote the passage verbatim, so one tap highlights those phrases. Free.
- B9. **Trap names + rematches.** Name the stored distractor recipe when a student falls for it, then serve another item with the same trap type. Free (recipes already in each item's `distractors` field).
- B15. **Grammar arcade.** 60-second rapid-fire Boundaries/Transitions rounds with combos, phone-first.

---

## Source C: new ideas (2026-11-02)

- C1. **Notes and annotation right on the question.** Draw or write directly on a question on the platform. Mainly for teachers (annotate a question, leave a margin note to explain it), but also a strong student feature (personal notes attached to a question, kept with it). Pairs with Source B #1 (step replay board) and #8 (evidence highlight): the same on-page markup layer could serve all three.
- C2. **Tag a word during a test to make a flashcard.** While taking a test, select/tag a word and it becomes a vocabulary flashcard. Pairs with Source A #3 (free pronunciation) and satashkent's vocab decks.
- C3. **Question flashcards, Freshman design.** Save a question as a Freshman-branded card (a "question card") for later review. Pairs with Source A #2 ("ask later" inbox), A#10 (fix-mistakes page) and B#9 (trap rematches): saved cards feed the review flow.

---

## Where the three sources overlap

- **AI video + ask chat:** A9 = B2 + B5. Same feature from two directions.
- **Fixing mistakes / review loop:** A2 ("ask later") + A10 (fix page) + B9 (trap rematch) + C3 (saved question cards) are one coherent review system.
- **On-page markup layer:** B1 (step board) + B8 (evidence highlight) + C1 (notes/annotation) could share one rendering layer over the question.
- **Vocabulary:** A3 (pronunciation) + C2 (tag-to-flashcard) + satashkent's decks.

Highest value for least new surface area: the review loop (A2 + A10 + B9 + C3) and the markup layer (B1 + B8 + C1), because each bundles several ideas onto one piece of code.
