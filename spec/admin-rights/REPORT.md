# Admin rights: report

2026-11-20, the VPS session (w1:p7). Brief: `spec/admin-rights/BRIEF.md` (its Log has every decision with its time).

## What it does

- **Six rights**, one per area: `students`, `tests`, `access`, `reports`, `exports`, `admins`. Every `/api/admin*`
  and `/api/exports*` route needs exactly one, checked in the API by `rights.need(right)`.
- **The owner** is whoever sends `SATF_ADMIN_TOKEN` as `X-Admin`: every right, not a row, cannot be edited or
  removed. The wrong-token limit is unchanged (20 wrong tokens in 10 minutes from one address: 429 for that
  address, the right token too).
- **An admin** is an address in the new `admins` table. A signed-in account (`X-Learner`) whose verified address
  (`verified=1` or a Google sign-in, the rule `account.staff()` used) matches a row holds that row's rights, at
  once, on every request. An account with several such addresses holds the union, leaving out any row that
  account added itself.
- A request that sends `X-Admin` is judged by the token alone.
- Without the right: 403. With no token configured on the server, an `/api/admin` request from someone who is no
  admin at all stays 404 (the panel is off, as before); signed-in admins still work; Exports stay 403.
- **Exports are a right.** The `@freshman.academy` rule is gone (`account.staff()` removed). The menu shows Exports
  to accounts holding the right (`/api/shell` now sends `me.admin`, the account's rights), and an Admin item to
  accounts holding any admin-page right.
- **The Admins tab** (`/admin/admins/`, in `PAGES`, shown to the owner and to holders of `admins`):
  - one list: name, email, a switch per right (saved at once), when and by whom added, Remove;
  - Add an admin: a form closed until asked for (email, name, rights). An address that is an admin already is
    edited instead (the form says so and loads their rights as you type). An address that cannot sign in yet
    (not on the approved list, not linked) goes on the approved list too;
  - Remove takes the admin rows of that account (this address and any other address of the same account, shown
    as "Same account as ..."), after a plain confirm; the account and its progress stay, and so does its approved
    list row, unless the add put it there and nobody has signed in with it;
  - adding an address that already opens an account names that account (name, since when, last sign-in) and
    adds only after the adder confirms it;
  - Recent changes: the last 12 admin changes with who made them.
- **Rules for anyone but the owner** (enforced in the API, mirrored in the UI as disabled switches with a reason):
  - never their own row, nor a new row for another verified address of their own account;
  - only rights they hold, both to give and to take away (a change is judged by the rights it flips);
  - only remove an admin whose rights they all hold;
  - a row that an account added through another address of its own grants that account nothing;
  - a new admin needs at least one right; a switch sends one right on or off, never the whole set.
- **Every change is in `admin_log`** with a new `who` column: `owner`, the admin's address, or `migration`. Every
  existing write (rename, group, sign out, the list) records `who` too. Overview's log and `/api/admin/log`
  (both `students`) show each row only to holders of the right of the page that made it (Students, Access,
  Admins), and `who` and the IP only to the owner and holders of `admins`.
- **Students actions on admins:** rename, group and sign out refuse an account that is an admin holding a right
  the caller lacks.
- **The admin pages for a signed-in admin**: no token box; the nav shows only their tabs; a tab they lack shows a
  plain "No access" card (a link to a tab they have, or to Exports, and "Use the admin token") and asks for none
  of its data; their name sits where Lock is. The owner-token path keeps the token box and Lock. A signed-in
  account with no rights and no token sees the token box.

## Route to right

| Right | Routes |
|---|---|
| `students` | `GET /api/admin/overview`, `GET /api/admin/overview/skills`, `GET /api/admin/students`, `GET /api/admin/students/{ref}`, `PUT /api/admin/students/{ref}`, `POST /api/admin/students/{ref}/signout`, `GET /api/admin/students/{ref}/pdf`, `GET /api/admin/log` |
| `tests` | `GET /api/admin/tests` |
| `access` | `GET /api/admin/access`, `POST /api/admin/access`, `PUT /api/admin/access`, `POST /api/admin/access/group`, `POST /api/admin/access/remove` |
| `reports` | `GET /api/admin/reports`, `GET /api/admin/reports/{rid}`, `PUT /api/admin/reports/{rid}`, `GET /api/admin/question`, `GET /api/admin/files/{rid}/{name}`, `GET /api/admin/quarantine`, `POST /api/admin/quarantine`, `POST /api/admin/quarantine/release`, `GET /api/admin/labels`, `GET /api/admin/cb_unknown`, `GET /api/admin/words/suppressed`, `POST /api/admin/words/unsuppress` |
| `exports` | `GET /api/exports`, `GET /api/exports/test`, `GET /api/exports/set`, `GET /api/exports/form/{fid}`, `GET /api/exports/words` |
| `admins` | `GET /api/admin/admins`, `PUT /api/admin/admins`, `POST /api/admin/admins/remove` |
| any right | `GET /api/admin/me` (who is asking, for the nav; the one route allowed this guard) |

35 routes. `server/checks/admin_rights.py` walks `app.routes`, fails on any `/api/admin*` or `/api/exports*` route
without exactly one right, and calls each one without credentials, as a non-admin, as a staff-domain account
with no row, and as an admin holding every right but its own: 403 every time.

The static pages (`/admin/*`, `/exports/`) are public HTML with no data, as before; their data comes only from
these routes.

## The migration

`db._staff_admins`, run from `db.init()` through `db._once("admins:staff_exports")`:

- adds every account signed in under a verified `@freshman.academy` address (`users.learner` set, `verified=1`
  or `google_sub`) to `admins` with `["exports"]` only, `added_by='migration'`, the learner's name;
- `INSERT OR IGNORE`: an address already an admin keeps what it has;
- one `admin_log` row (`admin add`, who `migration`) listing the addresses, when any were added;
- remembered in `kv`, and the flag is read again inside the write, so the 4 workers starting together add
  nobody twice and a restart never re-adds an admin the owner removed.

Schema: `CREATE TABLE IF NOT EXISTS admins (email TEXT PRIMARY KEY, name TEXT, rights TEXT NOT NULL DEFAULT '[]',
added TEXT, added_by TEXT)`, then `ALTER TABLE admins ADD COLUMN listed INTEGER NOT NULL DEFAULT 0` and
`ALTER TABLE admin_log ADD COLUMN who TEXT`, all in `db.init()`.

The migration trusts `verified=1`, the same rule that gave these accounts Exports until now. An address that was
linked without a code under an older sign-in rule would carry over too, so **the owner should read the migrated
list** on the Admins page ("kept from staff") after deploy and remove anyone unexpected.

## Changed files

Server:
- `server/rights.py` (new): the rights, `Who`, `resolve()`, `need(right)`, `of_learner()`, `account_of()`, `rights_of()`.
- `server/api_admins.py` (new): `/api/admin/me`, `/api/admin/admins` (list, add or edit, remove).
- `server/api_admin.py`: per-route rights in place of the router-wide token guard; `_log` records `who`;
  `log_rows()` shows rows by right; `_fuller()` guards rename, group and sign out; includes the Admins router.
- `server/admin_stats.py`: its router needs `students`; Overview's log through `log_rows()`.
- `server/reports.py`: the 12 admin routes need `reports`; `admin()` stays as the owner-token check (`rights`
  and `api_explain`'s demo use it).
- `server/api_exports.py`: every route needs `exports`.
- `server/account.py`: `staff()` removed; `beta_account` also refuses a learner from before linking an admin's
  address that is off the approved list.
- `server/db.py`: the `admins` table (with `listed`: the add put the address on the approved list), `admin_log.who`, the migration.
- `server/api_shell.py`: `me.admin`, the account's rights.
- `server/checks/admin_rights.py` (new), `server/checks/exports.py` (Exports by the right).

Web:
- `web/admin/admin.js`: who is asking (`/api/admin/me`), headers (token, else the signed-in learner), the nav by
  rights, the No access card, `AD.headers/who/can/noAccess/forget`.
- `web/admin/admins/index.html` (new): the Admins page.
- `web/admin/admin.css`: the Admins list, the add form, the No access card, the signed-in name.
- `web/admin/reports/index.html`: the same identity flow (its own gate kept for the token).
- `web/admin/index.html`: Overview's log names admin changes and who made each change.
- `web/assets/ui.js`: the account menu's Exports and Admin items by right.
- `web/exports/index.html`: the 403 message and subtitle; sends the owner token when this tab holds it.

Spec: `spec/admin-rights/BRIEF.md` (Log), `spec/admin-rights/REPORT.md`.

## Checks

- `nice -n 19 .venv/bin/python server/test_flow.py`: **all good** (it runs `checks/admin.py`,
  `checks/admin_rights.py`, `checks/exports.py`, `checks/explain.py` and F6's reports checks among the rest).
- `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python server/checks/rw_bank.py`: passes (exit 0).
- `server/checks/admin_rights.py` alone passes with `SATF_EMAIL_ONLY` on and off. It proves: the `app.routes`
  walk (35 routes, exactly one right each, 403 without it for no credentials, a non-admin, a staff-domain account
  and an admin holding every other right); the owner has all; a signed-in admin gets exactly theirs, through an
  `a:` code or a device token, and an unverified address grants nothing; add, edit and remove work and are logged
  with who; self-edits, self-grants through a second address, and rights the editor lacks are refused; adding an
  unlisted address puts it on the list and it signs in, and removing it before use takes it off again; a linked
  address needs the adder's yes; removing an admin removes their account's rows; the log by right, `who` and IP
  hidden; Students actions refuse a fuller admin; Exports follow the right, not the domain (and the shell's menu
  says so); with no token configured, admins work and others get 404 (Exports 403); the migration keeps verified
  staff on Exports only, skips unverified ones, keeps an existing admin's rights, runs once (a removed staff
  admin stays removed across `db.init()`), and adds nobody twice when run twice in one write.
- `checks/admin.py` passes unchanged (the token, its limit, refs, the stats, edits, the list, the log).
- `python3 tools/check-ui.py`: ok. No em dashes in the new or changed text.
- Preview: a copy of the fictional seed (`~/scratch/admin/dev.db`, every address `@example.com`, plus one made-up
  `ms.teacher@freshman.academy` for the migration) at 127.0.0.1:3117 with token `dev-admin`. 20 screenshots
  (Admins as owner at 1440, 390 and dark; the add form at 1440 and 390; the remove confirm; the linked-account
  confirm; a non-owner admin's Admins page at 1440 and 390; Overview for them; No access pages; the token box
  for a non-admin; Reports; Exports with the owner token and the Exports 403 card). No sideways scroll; the only
  console errors are the expected 403 and 409 responses. Kept in the session scratchpad, not the repo.

## Audit

One fresh agent, not the writer, audited the finished work (its scripts in the session scratchpad, `audit/`).
It walked all 349 app routes, and checked self-edit variants (case, spaces, trailing dot, unicode), raw ids,
XSS, the token limit, revocation and the migration with 4 processes at once: all sound.

**Found, and fixed**

1. *Holding Students or Access made every admin address visible, and the log named who did what.* With no-code
   sign-in an address opens its account. Fixed what can be fixed without changing sign-in: the log shows each
   row only to the right that made it, and `who` and the IP only to the owner and `admins` holders. The
   addresses on the Students and Access pages remain (that is those pages' content); see Known and accepted.
2. *A signed-in student could link a future admin's address first and inherit its rights when it was added.*
   Adding an address that already opens an account now answers 409 naming that account (name, since when, last
   sign-in); the page asks "Is that the person you mean?" and adds only on yes (`account_ok`).
3. *A removed admin kept rights through a second address they had added and linked to their own account.* A row
   that an account added through an address of its own grants it nothing, editing a row of one's own account is
   refused, removing an admin removes every admin row of that account, and the list shows "Same account as".
4. *Admins alone could put any address on the approved list* (add with no rights, then remove). A new admin
   needs a right, and removing one takes off the list row its add made while nobody has signed in with it.
5. *Overview's log showed Access rows, who and IP to Students holders.* As in 1.
6. *A Students admin could rename or sign out a fuller admin.* Rename, group and sign out now refuse an account
   holding admin rights the caller lacks.
7. *The owner token could not open Exports in the browser.* The page sends the token this tab holds.
8. *(suspected) The migration trusts any verified staff address.* Kept (it is the rule that gave them Exports),
   and the owner is told to read the migrated list after deploy.
9. *(suspected) A switch sent the whole rights list, so a stale page could undo another change.* A switch now
   sends one right (`add` or `drop`).
10. *(suspected) The add form could wipe an admin's name.* A blank name keeps the stored one.

**Left**

11. A stale token in the tab shows a signed-in admin the token box once; the token is then cleared.

## Known and accepted

- **Sign-in sends no mail on prod** (the user chose sign-in knowing this): anyone who knows an admin's address
  can sign in as that admin, and an address added before its owner signs in can be claimed by whoever signs in
  with it first. The rights are only as private as the addresses. Mail sign-in codes would close this.
- Holders of `students` and `access` see every student's address, and admin accounts are students too, so
  they can learn admin addresses; with no-code sign-in that is enough to open those accounts. `who` is hidden
  from them in the log, but the addresses themselves are the Students and Access pages' content.
- A signed-in student can still link a free, unlisted address to their own account with no code (the existing
  rule for accounts from before email sign-in). Adding such an address as an admin now names the account and
  needs a yes, so the owner sees it; the link itself is unchanged.
- The owner opens Exports from a browser that is signed in to some account (`/exports/` is a student-shell
  page) and that has the token in this tab (entered on an admin page).
- A browser holding a stale token shows the token box once to a signed-in admin; after that try it is cleared
  and they get their own access.
- A student page or an Access row links to a student; an admin without `students` gets the No access card there.

## Before deploy (the laptop)

1. Pull `server/`, `web/` and `spec/admin-rights/` from the VPS.
2. Test the exact tree you will deploy: `nice -n 19 .venv/bin/python server/test_flow.py` ("all good") and
   `SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python server/checks/rw_bank.py`.
3. Back up the production DB first. The first start runs the migration: it creates `admins`, adds
   `admin_log.who` and makes every verified `@freshman.academy` account an Exports-only admin (look for the
   `admin add` row by `migration` in Overview's log, or on the Admins page).
4. Deploy only when the user says. Nothing new to configure: `SATF_ADMIN_TOKEN` stays the owner's key.
5. After deploy, the owner opens `/admin/admins/` with the token, checks the migrated staff list, and adds the
   first admins.
