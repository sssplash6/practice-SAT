# Rules for every agent on the 2026-12-07 meeting tasks

Repo `/home/satgen/satbank` (a VPS working copy; the laptop pulls, retests and deploys). Read
`spec/meeting-2026-12-07/TASKS.md` in full first; it is authoritative.

1. **Stage only.** No git commands of any kind, no deploy, no `deploy/`, never touch `/srv`, `/etc`, `/var`. No requests to
   `127.0.0.1`, `localhost`, any `*.sslip.io`, `prac.fsat.io` or any site on this box (they are live apps). No sign-ups,
   no purchases, no keys.
2. **Shared tree.** Another chat (admin rights, math m2, an R&W wave that stages under `spec/rw/waves/w16`+) works in
   this same tree. Revert nothing that is not yours. Before editing a file, read it as it is now. Keep a list of every file
   you create or change and give it in your report.
3. **Existing template ids and their answers do not change.** For math, every template in
   `spec/math/m2/snapshot.json` must keep making byte-identical items (check with
   `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/math_wave.py status --topic <slug>`, no "stable"
   line). New behaviour goes in new templates (`<name>_alt<k>`, `_easy<k>`, `_med<k>`, `_hard<k>` or a new kind) or in
   new code paths. Existing R&W item ids and their keyed answers do not change.
4. **SAT material only**, never PSAT (NMSQT, 10, 8/9) or other non-SAT sources. Model on `material/` only.
5. **No em dashes (U+2014)** anywhere: code, item text, docs, comments, reports. UI follows `CLAUDE.md`.
6. **CPU.** The box serves live sites on 4 cores and other agents share it. Run Python as
   `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python ...`, one heavy command at a time, in the foreground.
   Do not run the full `python -m satbank check` (no `--quick`), the full `tools/math_wave.py status` (no `--topic`),
   `server/test_flow.py` or `tools/rw_bank.py` (if that is where it lives): the lead runs those on the final tree.
   Topic-scoped checks (`check --topic <slug> --quick`, `status --topic <slug>`) and your own measurement scripts are
   fine. Leave no process running when you finish.
7. **Measure first.** The meeting notes say what was felt, not what is wrong. Find the cause with numbers before fixing.
8. Scratch files go under `/tmp/claude-1000/-home-satgen-satbank/33c1e244-4531-4e62-8e94-ccd715c169c8/scratchpad/mtg/<task>/`.
   Anything the laptop should keep (a runnable check, a findings note) goes in the repo where your brief says.
9. Do not edit `spec/meeting-2026-12-07/STATUS.md` or `TASKS.md`; the lead does. Put your findings in your report.
