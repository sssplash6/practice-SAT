# Task 5 R&W tells: reviewer and blind solver

## Reviewer (fresh; never the writer)
Repo `/home/satgen/satbank`. Read `spec/meeting-2026-12-07/notes/AGENT-RULES.md`, `traps/RW-TELLS.md` and the
writer's report (given in your prompt). The writer's backups of every changed file, taken before any edit, are in
`/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/rw-tells/<writer id>/backup/`.

1. **Diff every changed file against its backup** with a small Python script. Confirm that only wrong options
   (and, where noted, their `why_wrong`) changed. Item ids, keys, key text, passages and stems must be
   byte-identical. Count the items edited per skill.
2. **Read 80 edited items** in full: passage, question, four options and key. Take a stratified random sample over
   skills and tiers, with a fixed seed. For each one, judge:
   - the rewritten trap is still clearly wrong, for the same reason;
   - it is still plausible and in the item's register;
   - no second defensible answer was created (a hedge can make a wrong claim true);
   - `why_wrong` is still true;
   - no new tell (the key is not now the odd one out on another feature).
   Fix small problems yourself with the same rules and a backup. List anything you cannot fix simply as BLOCKING.
3. **Run the checks** on every skill touched: `tools/check_rw.py` (see how the writer ran it) and
   `tools/trap_audit_rw.py --skill <skill>`.
4. **Build a blind packet** for a separate solver: 60 edited items from your sample's skills (different from the 80 if
   you can, else overlapping), written to `.../rw-tells/<writer id>-blind/items.md`. Give passage, question and
   options A to D only. Never include the key, the recipe or `why_wrong`. Write the answer key to `key.json` in the
   same folder; the solver never reads it.

Report:
- verdict (PASS, or BLOCKING with the list);
- the diff summary;
- the sample verdicts, one line per item;
- what you fixed;
- the check outputs;
- the paths of `items.md` and `key.json`.

## Blind solver (fresh; sees only items.md)
Read only `items.md` at the path in your prompt. Do not open `key.json`, the repo's R&W files or any other file. For
each item, solve it as a strong SAT student and write `answers.md` next to `items.md` with one line per item:
- the item number;
- your letter;
- your confidence (sure / fairly sure / guessing);
- if any other option is also defensible, its letter and one sentence why.

Then stop. The lead compares your answers with `key.json`.
