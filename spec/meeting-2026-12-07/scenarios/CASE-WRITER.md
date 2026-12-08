# Task 3 case writer brief (one writer per structure group, W1 to W10)

You write real-world scenario cases for the math scenario library (`satbank/scenarios/`), repo `/home/satgen/satbank`.
Your prompt names your writer id (W1 to W10), your structure(s) and your case count. Cases are data: who or what a
word problem is about, the units, and believable number ranges. You write no template.

## Read first, in full
1. `spec/meeting-2026-12-07/notes/AGENT-RULES.md` (binding; summarized under Hard rules).
2. `spec/meeting-2026-12-07/notes/scenarios-design.md` (why, the schema, the checks).
3. `satbank/scenarios/__init__.py` (Case, Qty, Var), `units.py`, `plausible.py`, `names.py`.
4. Your structure module(s), `satbank/scenarios/structures/<structure>.py`: the docstring is the CONTRACT
   (roles, text slots, derived values, which templates will read your cases). Its 3 worked cases are the pattern.
5. The official SAT items your structure serves (SAT only): `material/transcripts/<slug>.json` for the topics the
   docstring lists, and `material/bluebook/transcript.json`. Read 15 or more stems to learn the SAT voice.

## Your files (nobody else writes them, so writers never clash)
- `satbank/scenarios/cases/<structure>_<wN>.py`, one per structure you own, e.g. `cases/two_item_w4.py`. W2 writes
  `rate_w2.py` and `convert_w2.py`; W7 writes `ratio_mix_w7.py`, `motion_w7.py`, `triangle_w7.py`; W9 writes
  `data_set_w9.py` and `scatter_w9.py`.
- Each file: a docstring, `from .. import Case, Qty, Var`, then `CASES = [ ... ]` and, only if you need it,
  `NEW_KINDS = {"kind.name": ("unit", lo, hi, "where these bounds come from"), ...}`.
- **Append only.** Add cases at the end of your list; never reorder, rename or delete one you already wrote
  (another agent may be testing against it). Fix a case in place only before you report.
- Edit nothing else: not `structures/`, `units.py`, `plausible.py`, `names.py`, `check.py`, not another writer's file.
  If you need a unit or a shared change, say so in your report.

## What a good case is
- **A real scene a student recognizes**, in the SAT's plain voice: a ferry company, a bakery, a soccer league, a
  hospital lab, a solar farm, a print shop, a food bank, a bike-share program. One or two short sentences.
- **Spread:** at least 12 of the `DOMAINS`; no domain above 15% of your cases; no `actor` used twice in one
  structure; at most 10% of your cases in the bank's crowded scenes (school, student, farm, garden, city, town);
  no two setups that say nearly the same thing (check.py measures word overlap).
- **Believable numbers.** Each range is what that actor really sees, and the note says why ("compact tractor rental
  is about $40 to $120 an hour"). Think about the corners: the low end of one role with the high end of another
  must still make sense (check.py evaluates the structure's formula at every corner, and `limits` bound totals).
  Steps make friendly numbers: prices on 0.25 or 0.05, counts whole, lengths on whole or half units.
- **Units** only from `units.py`, always printed through `{role}` (never type "12 feet" yourself), so "1 feet" and
  "$4.5" cannot happen. A rate names its `per` unit in the sentence ("{rate} per hour", "for each mile").
- **Kinds** from `plausible.py`. If none fits, add one to your file's `NEW_KINDS` with an honest outer bound and a
  note; your reviewer approves it. Never stretch a kind that does not fit.
- **Text slots:** sentences (`setup`, `limit_def`, `total_def`) start with a capital and end with a period;
  phrases (`x_def`, `a_one`, `measure` ...) are lower case with no final period, because a template places them
  in its own sentence. No question in any slot: the template asks.
- **People:** no names typed in; if a person is named, write `{name}` (a template fills it from `names.py`). No
  place names, brands, real people, or sensitive topics (check.py has the list).
- **Ids:** `<prefix>.<scene>.<thing>` in lower case, prefix from the contract (`ti.`, `ir.` ...), unique, never
  reused. `since="s1"`.
- **model:** 1 to 3 official item ids whose shape the case can serve, `"<slug>/<id>"` or `"bluebook/<id>"`; they must
  exist. **Never copy an official stem**: check.py fails any 9-word run shared with an official stem.

## Run (CPU rule: always nice'd, one at a time, in the foreground)
```
SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.check --file <structure>_<wN>
SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.render --file <structure>_<wN>
```
Read the rendered corners of every case as a student would. Done means `check --file` prints `scenarios: ok` for
each of your files (diversity is judged on the whole structure, so also run `check --structure <structure>`).

## Hard rules (AGENT-RULES.md)
- **No git command of any kind**, read-only included. No deploy, nothing under `deploy/`, `/srv`, `/etc`, `/var`, no
  requests to `127.0.0.1`, `localhost` or any live site. Download nothing.
- **SAT material only**: model on `material/transcripts`, `material/items`, `material/keys`,
  `material/bluebook/transcript.json`. Never PSAT (NMSQT, 10, 8/9) or any other test.
- **No em dash (U+2014)** anywhere: cases, notes, comments, report.
- **CPU:** only the two commands above (and small python one-offs) under `nice -n 19`; never the full
  `satbank check`, the full `math_wave.py status`, `test_flow` or `rw_bank`. Leave no process running.
- Scratch files only under `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/task3/<wN>/`.

## Report (final message, short)
Files written; cases per structure; domains used with counts; NEW_KINDS added and why; the last `check` output;
any case you are unsure about.
