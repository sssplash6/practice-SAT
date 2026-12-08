# Task 5 R&W: remove elimination tells (one writer per group of skills)

Repo `/home/satgen/satbank`. Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md` (binding), TASKS.md task 5,
`spec/meeting-2026-12-07/notes/rw-trap-sample.md`, `spec/rw/waves/WAVE.md` (the house style and the lessons) and
`spec/rw/<skill>.md` for each of your skills.

## The problem (measured by `tools/trap_audit_rw.py`, against College Board's own items in `satbank/rw/cb_api/`)
In some items one feature is carried by the key alone, so a student can find the key without reading the passage:

| skill | tell | ours | official |
|---|---|---|---|
| inferences | only the key hedges (may, can, some, likely, tends to ...) | 25% | 7% |
| inferences | only the key has a negation | 14% | 9% |
| cross_text_connections | only the key hedges | 20% | 3% |
| command_of_evidence | only the key has a negation | 9% | 3% |
| central_ideas_and_details | only the key hedges | 13% | 8% |
| central_ideas_and_details | only the key has a comma | 11% | 3% |
| central_ideas_and_details | the key alone breaks the shared first word | 6% | 0% |

The goal is to bring each tell down to the official rate or below. This is about the OPTIONS, not the reasons.

## What you may change, and what you may not
- Find the items: `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/trap_audit_rw.py --skill <skill> --list <CLASS>`
  (read the tool's class names in its source, e.g. `hedge`, `neg`, `1stwd`, `comma`; `--json` gives every hit).
- Fix an item by rewriting ONE or TWO WRONG options (traps) so the tell is gone. For example, give a trap its own
  honest hedge, or its own negation, or the same first word. Do this so that:
  - **every trap stays clearly wrong** for the same reason as before: same recipe, and its `distractors[L].why_wrong`
    still true (edit `why_wrong` to match the new wording if needed; keep it free of the key's wording);
  - **the trap stays plausible** and in the item's register;
  - **its length stays within the item's range**: do not make the key the shortest or longest when it was not.
- Never change the item id, the key letter, the key's text, the passage, the stem or the item's `plan` fields beyond
  what the rewrite needs. Never add a second defensible answer: a hedge can make a wrong claim true, so check.
- Items live in `satbank/rw/<skill>__w*.json`. Edit with a small Python script that loads, changes the one option
  (and its `why_wrong`), and writes back with the same JSON formatting (check: a diff of an unchanged file must be
  empty, so match indent, key order and `ensure_ascii` exactly). One script run per batch; keep a backup of every
  file you change in your scratch dir first.
- `tools/check_rw.py` (read how to run it for one file) must stay clean on every file you touch, and
  `tools/trap_audit_rw.py --skill <skill>` must show the tell rates falling.
- Work a sample first (10 items), read them back as a student would, then the rest.
- **No em dashes** in anything you write (the bank's existing text may contain some; do not add any).

## Report
- Per skill and tell: the count before and after, and the number of items edited.
- Ten before/after examples: item id, option letter, old text, new text.
- The `check_rw` output on every file you touched.
- Every file changed.
- Items you skipped because no honest rewrite existed, with their ids. Skipping is fine; a wrong fix is not.
A fresh reviewer and a blind solver check your work afterwards.
Scratch: `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/rw-tells/<your id>/`.
