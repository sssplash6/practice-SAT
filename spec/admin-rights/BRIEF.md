# Admin rights: an Admins tab, per-admin rights, adding admins

Lead: the satgen Claude session on the VPS (pane w1:p7, the one that did `spec/admin-stats/`).
Asked by the user 2026-11-20: "on admin panel there should be admins tab, where rights can be toggled including exporting tests from the platform, as well as adding new admins".
Sign-in decision, by the user (asked 2026-11-20): **admins use their normal sign-in.** An admin is added by email; their rights follow the account they sign in with; no extra key.

## What exists today (read these first)

- `server/reports.py` `admin()`: the one guard on every `/api/admin` route: a single shared token `SATF_ADMIN_TOKEN`, sent as `X-Admin`, with the wrong-token rate limit.
- `server/api_admin.py`, `server/admin_stats.py` and the admin routes in `server/reports.py`: the routes.
- `web/admin/admin.js`: the token gate, `PAGES` (Overview, Students, Tests, Access, Reports) and `AD.nav`; pages under `web/admin/`.
- `server/api_exports.py` + `web/exports/`: Exports, open today to any account signed in under a `@freshman.academy` address (`account.staff()`). Find every place that shows the Exports menu item or calls `account.staff`.
- `server/account.py` `beta_account`: email sign-in. Prod sends no mail, so an address on the approved list (`email_allow`) or already linked opens its account with no code. The user knows this and chose sign-in anyway.
- `server/deps.py` `learner_of`: who is signed in (X-Learner).
- `server/db.py`: schema (`EXTRA_SCHEMA`), `admin_log`.
- `spec/admin-stats/REPORT.md` and `server/checks/admin.py`: how the last admin work was built and checked.

## What to build

1. **Rights.** One right per area, each route needing exactly one:
   - `students`: Overview, Students and Student pages, with their actions (rename, group, sign out, PDF);
   - `tests`: Tests page;
   - `access`: Access page (approved list, groups, remove);
   - `reports`: Reports page and everything it calls (quarantine, question, labels, files, cb_unknown, suppressed words);
   - `exports`: exporting tests and the rest of `/exports/` and `/api/exports*`;
   - `admins`: the new Admins tab.
   Every `/api/admin*` and `/api/exports*` route must name its right. A check walks `app.routes` and fails on any such route without one.
2. **Who has them.**
   - New table `admins` (email primary key, name, rights, added, added_by).
   - A signed-in account counts as that admin when its address matches. Use the same verified-address rule `account.staff()` uses today.
   - **The owner:** the existing `SATF_ADMIN_TOKEN` keeps working with every right, so nobody can be locked out. The owner is not a row and cannot be edited or removed.
3. **Exports become a right.** The blanket `@freshman.academy` rule goes.
   - So no current staff member loses access, the schema migration adds every already-verified `@freshman.academy` account as an admin with only `exports`. It is idempotent and runs once.
   - Show the Exports menu item to accounts with the right, not to staff by domain.
4. **Admins tab** (`/admin/admins/`, in `PAGES`, shown only to the owner and to admins with `admins`):
   - **The list:** every admin (name, email, a switch per right, added by and when).
   - **Add an admin:** email, name, rights.
     - If the address cannot sign in yet (not on `email_allow` and not linked), add it to `email_allow` too.
     - Adding an address that is already an admin edits that admin instead.
   - **Remove an admin:** removes the row only, never their account.
   - **Changes apply at once.** Write every change to `admin_log` with who made it (the owner, or the admin's email).
   - **Self-edits:** an admin cannot change or remove their own row. Only the owner token can.
5. **The admin pages for a signed-in admin.**
   - No token box.
   - Nav shows only the tabs they hold rights for.
   - A tab they lack shows a plain "no access" message and never their data.
   - The owner-token path keeps today's gate.
   - A signed-in account with no rights and no token sees today's token box.
6. **UI.**
   - Match the existing admin pages (`admin.css`, `AD.*` helpers).
   - The user wants it premium, not cluttered: one calm list, switches inline, the add form closed until asked for.
   - Keyboard and screen reader basics, a plain-language confirm before remove.
   - Buttons follow `CLAUDE.md` (`.pill`, `.btn`, `.quiet` only). `python3 tools/check-ui.py` must pass.

## Rules

1. **Edit only** `server/` (the admin, exports, account, deps, db and reports code this needs), `web/admin/`, `web/exports/`, the shared web file that holds the menu, `server/checks/` and `spec/admin-rights/`.
2. **No git, no promote, no deploy.** No requests to the live sites' local ports.
   - Do not touch math topics, `spec/math`, `spec/rw` or `satbank/rw`.
3. **Fictional data only.** Prod data never leaves the server and is never copied here.
   - Preview locally against a seeded fictional DB on a free port. `spec/admin-stats/` says how the last one was done.
4. **CPU.** The box serves the live sites on 4 cores.
   - Run tests with `nice -n 19 .venv/bin/python`, one at a time.
   - At most 3 helper agents at once.
5. **No em dashes** in code, UI text or docs. Keep `admin_log` and the wrong-token rate limit working.
6. **Security beats convenience.**
   - **Every admin and exports route answers 403 without its right**, in the API, not only in the UI.
   - **Students stay addressed by `ref`**, never the raw learner id.
   - **Have one fresh agent (not the writer) audit the finished work** for missed routes, privilege escalation (an admin granting rights they lack, editing themselves, reaching another tab's API) and leaks. Fix what it finds.

## Done means

- `server/checks/admin.py` (or a new `server/checks/admin_rights.py`) proves:
  - every route needs its right (the `app.routes` walk);
  - the owner token has all;
  - a signed-in admin gets exactly their rights;
  - add, edit and remove work and are logged;
  - self-edit is refused;
  - adding an unlisted address lets it sign in;
  - exports follow the right, not the domain;
  - the migration keeps existing staff on exports and runs once.
- `nice -n 19 .venv/bin/python server/test_flow.py` prints "all good".
- `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python server/checks/rw_bank.py` passes.
- `spec/admin-rights/REPORT.md` lists:
  - every changed file;
  - the route-to-right table;
  - the migration;
  - the audit's findings and fixes;
  - what the laptop must do before deploy (pull `server/`, `web/`, `spec/admin-rights/`; test the exact deploy tree; back up the DB; deploy only when the user says).
- Add a line beginning `ADMIN RIGHTS COMPLETE` to the Log.
- Remove your own entry (`w1:p7`) from `~/satbank/.wake`, leaving valid JSON (`{}` if empty). Leave `satgen-wake.timer` running.

## Every wake

Collect finished agents, relaunch dead ones, continue from the Log. At the usage limit, wait: `satgen-wake.timer` brings you back.

## Log

- 2026-11-20 (laptop session) brief written from the user's request; sign-in decision "their normal sign-in" taken by the user; the VPS's server/ and web/ match prod (math m2 deployed 13:54).
- 2026-11-20 14:11 (VPS w1:p7) started as lead. Read the guard (reports.admin), api_admin, admin_stats, api_exports, account.staff, deps.learner_of, db (kv + _once), admin.js, the five admin pages, exports page and ui.js menu. 31 routes today: 26 /api/admin, 5 /api/exports.
- 2026-11-20 14:11 decisions: (1) new server/rights.py holds RIGHTS, the admins table helpers and need(right), one cached guard per right that marks itself (.right) for the app.routes walk and puts the caller on request.state.admin; reports.admin stays as the owner-token check (api_explain's demo still uses it). (2) X-Admin sent wins (token path, today's limit); else X-Learner, matched by the staff() verified-address rule (verified=1 or google_sub) against admins; several matching addresses give the union. (3) No token configured: an /api/admin request from a non-admin stays 404 (panel off, as today); exports is always 403. (4) /api/admin/me (who am I, for the nav) is the one route with the any-right guard; the walk allows it there only. (5) /api/admin/log and the Overview log panel sit under students; rows of admin-rights changes (action "admin ...") show only to holders of admins. (6) admin_log gains a who column ("owner" or the email; "migration" for the migration). (7) A non-owner may only turn on or off rights they hold, and may remove only an admin whose rights they all hold; self rows (any of their verified addresses) refused. (8) Migration via db._once("admins:staff_exports"), re-checked inside the transaction for the 4 workers. (9) api_shell gains me.admin (the rights list) so ui.js shows Exports by right; ui.js also shows an Admin item for any admin-page right. (10) Admins routes live in server/api_admins.py included in api_admin's router, so app.py is untouched.
- 2026-11-20 14:23 built: server/rights.py, server/api_admins.py, db (admins table, admin_log.who, _staff_admins once), every /api/admin and /api/exports route on need(right) (35 routes), account.staff removed, beta_account also refuses linking an unlisted admin address to a learner from before, shell me.admin; web: admin.js identity + filtered nav + no-access, reports page ported, Admins page, menu by right, exports message. New server/checks/admin_rights.py passes; checks/exports.py moved to the right; checks/admin.py passes unchanged.
- 2026-11-20 14:23 decision: a non-owner's edit is judged by the rights it changes (want XOR had must all be theirs), so an admin with Students may add Students to someone who also holds Tests, but never take Tests away.
- 2026-11-20 14:27 preview: copy of the fictional seed (~/scratch/admin/dev.db, @example.com) at the scratchpad, uvicorn on 127.0.0.1:3117, token dev-admin; the migration ran on start (one made-up ms.teacher@freshman.academy became Exports-only). 15 screenshots (owner list 1440/390/dark, add form, remove confirm, a non-owner admin's Admins page, no-access pages, the token box for a non-admin, Reports): no sideways scroll, no console errors besides the expected 403 behind the token box. Fixed after looking: the no-access text named the page, not the right; the Added column cut "set up automatically"; the remove confirm's "Exports too".
- 2026-11-20 14:27 launching one fresh audit agent (not the writer); running test_flow meanwhile.
- 2026-11-20 14:31 test_flow run 1 stopped in admin_rights: test_flow runs with SATF_EMAIL_ONLY=0, so sign-in returns the credential without asking a name. The check now handles both and resets the sign-in limit; passes with email-only on and off. test_flow run 2 started.
- 2026-11-20 14:35 test_flow run 2: all good (admin, admin_rights, exports checks among them). rw_bank next, after the audit, one at a time.
- 2026-11-20 14:40 audit back (fresh agent; scripts in the scratchpad audit/). Routes, self-edit, ids, XSS, the limit and the migration under 4 workers sound. Confirmed: (1) no-code sign-in makes any admin address a key, and Students/Access holders see admin addresses and the log's who; (2) a signed-in learner can link a future admin's address in advance and inherit its rights; (3) a removed admin keeps rights through a second address of their own that they added; (4) Admins alone can put any address on the approved list (empty rights, then remove); (5) the log shows Access rows, who and ip to Students holders; (6) a Students admin can rename or sign out a fuller admin; (7) the owner token can't open /exports/ in the browser. Suspected: (8) the migration trusts any verified staff address; (9) switches send the whole rights list (stale overwrite); (10) the add form can wipe a name; (11) a stale token shows the token box once.
- 2026-11-20 14:40 decisions on the audit: (1) sign-in stays as the user chose; I narrow what leaks (who and ip only for holders of admins, log rows only for the right that made them) and say it plainly in the report. (2) adding an address already linked to an account needs the adder to confirm that account (409 naming it, then confirm). (3) a row added by an address of the same account grants nothing (self-grant through a second address), and removing an admin removes every admin row of that account; the list shows "same account as". (4) a new row needs a right; removing a row drops the list row its add created when nobody signed in with it (admins.listed column). (5) as in (1). (6) rename, group and sign out refuse an account holding rights the caller lacks. (7) /exports/ sends the stored owner token. (8) report tells the owner to review the migrated list. (9) switches send one right (add or drop). (10) a blank name keeps the stored one. (11) left: one retry recovers.
- 2026-11-20 14:48 audit fixes in (server: rights.py no self-grant rows + account_of; api_admins.py account_ok 409, one-right add/drop, a new row needs a right, removal takes the account's rows and its own list row, blank name kept; api_admin.py log rows by right with who/ip for admins holders only, _fuller guard on rename/group/sign out; db admins.listed. web: Admins page sends one right, confirms a linked account, shows Same account as; admin.js errors carry data; exports page sends a stored owner token). admin_rights.py covers findings 2 to 6 and 9 to 10; passes with email-only on and off; admin.py passes.
- 2026-11-20 14:50 preview re-shot after the fixes: linked-account confirm, Same account as, the Added column on two lines, Exports with the owner token (needs a signed-in browser: /exports/ is a shell page), the Exports 403 card; Exports subtitle no longer says Staff only. Preview server stopped. Final test_flow started.
- 2026-11-20 14:55 final test_flow: all good (admin, admin rights, explain, exports, F6 reports among them). rw_bank started.
- 2026-11-20 14:57 rw_bank: passes. REPORT.md written (files, route-to-right table, migration, the audit's 11 findings and their fixes, checks, known and accepted, before deploy). Own entry removed from ~/satbank/.wake; satgen-wake.timer left running. Nothing committed, promoted or deployed.
- 2026-11-20 14:57 ADMIN RIGHTS COMPLETE: 6 rights on all 35 /api/admin* and /api/exports* routes, Admins tab, staff kept on Exports by a once-only migration, audited and fixed; test_flow all good, rw_bank passes. See spec/admin-rights/REPORT.md, Before deploy.
