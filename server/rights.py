"""Admin rights (spec/admin-rights): who may open which admin area.

One right per area, and every /api/admin and /api/exports route names exactly one through need(right):
  students  Overview, Students and each student page, with rename, group, sign out and the PDF
  tests     the Tests page
  access    the Access page (the approved list, groups, remove)
  reports   the Reports page and everything it calls (quarantine, question, labels, files, cb_unknown, words)
  exports   /exports/ and /api/exports*
  admins    the Admins page
  leads     the Leads page (the /mock/ portal's sittings: server/api_lead.py)
server/checks/admin_rights.py walks app.routes and fails on a route without one.

Who holds them:
  - the owner: X-Admin carrying SATF_ADMIN_TOKEN (reports.admin, with its wrong-token limit) holds every right.
    The owner is not a row, so nobody can edit or remove it and nobody is locked out.
  - an admin: a signed-in account (X-Learner) whose verified address (verified=1, or a Google sign-in, the rule
    account.staff() used) has a row in `admins`. Several such addresses give the union of their rights, except
    a row that this same account added (through another address of its own): that one grants nothing.
A request that sends X-Admin is judged by the token alone. Without a right: 403. When no token is configured an
/api/admin request from someone who is no admin at all is 404, as before (the panel is off); exports stay 403.
"""

from __future__ import annotations

import functools
import json
import os
from dataclasses import dataclass, field

from fastapi import Header, HTTPException, Request

from . import db, deps

RIGHTS = ("students", "tests", "access", "reports", "exports", "admins", "leads")
LABELS = {"students": "Students", "tests": "Tests", "access": "Access", "reports": "Reports",
          "exports": "Exports", "admins": "Admins", "leads": "Leads"}
HELP = {"students": "Overview, Students and each student page, with rename, group, sign out and the PDF",
        "tests": "Every test sitting and its integrity",
        "access": "The approved list: add, edit, group and remove addresses",
        "reports": "Reported questions, quarantine, labels and suppressed words",
        "exports": "Print or download tests, sets, forms and word lists with their keys",
        "admins": "This page: add admins, change their rights, remove them",
        "leads": "New leads' mock tests: contacts, scores and integrity"}
ANY = "any"                       # /api/admin/me alone: who is asking, for the nav


@dataclass(frozen=True)
class Who:
    owner: bool
    rights: frozenset
    email: str | None = None      # the first matching admin address; None for the owner
    name: str = ""
    learner: str | None = None
    emails: frozenset = field(default_factory=frozenset)    # every admin row that is this account (self-edits)

    @property
    def by(self) -> str:
        """Who made a change, as admin_log keeps it."""
        return "owner" if self.owner else (self.email or "")

    def public(self) -> dict:
        return {"owner": self.owner, "email": self.email, "name": self.name,
                "rights": [r for r in RIGHTS if r in self.rights]}


OWNER = Who(owner=True, rights=frozenset(RIGHTS))


def parse(text: str | None) -> frozenset:
    try:
        got = json.loads(text or "[]")
    except ValueError:
        return frozenset()
    return frozenset(r for r in got if r in RIGHTS) if isinstance(got, list) else frozenset()


def dump(rights) -> str:
    return json.dumps([r for r in RIGHTS if r in set(rights)])


def addresses(learner: str) -> list[str]:
    """An account's verified addresses, lowercased: the rule account.staff() used for Exports."""
    return [r["e"] for r in db.rows("SELECT DISTINCT lower(email) e FROM users WHERE learner=? AND email IS NOT NULL"
                                    " AND (verified=1 OR google_sub IS NOT NULL) ORDER BY created", learner)]


def of_learner(learner: str | None) -> Who | None:
    """The admin a signed-in account is, or None."""
    if not learner:
        return None
    mine = addresses(learner)
    if not mine:
        return None
    # a row added by this same account (through another address of its own) grants nothing: no self-grants
    rows = [r for r in db.rows(f"SELECT * FROM admins WHERE email IN ({','.join('?' * len(mine))})", *mine)
            if (r["added_by"] or "").lower() not in mine]
    if not rows:
        return None
    rows = sorted(rows, key=lambda r: mine.index(r["email"]))
    rights = frozenset().union(*(parse(r["rights"]) for r in rows))
    name = next((r["name"] for r in rows if r["name"]), "") or (db.one("SELECT name FROM learners WHERE id=?", learner) or {"name": ""})["name"] or ""
    return Who(owner=False, rights=rights, email=rows[0]["email"], name=name, learner=learner,
               emails=frozenset(r["email"] for r in rows))


def account_of(email: str) -> str | None:
    """The learner an address signs in to, or None."""
    r = db.one("SELECT learner FROM users WHERE lower(email)=? AND learner IS NOT NULL ORDER BY verified DESC, created LIMIT 1", email)
    return r["learner"] if r else None


def rights_of(learner: str | None) -> list[str]:
    """The rights a signed-in account holds, in order (the shell's menu)."""
    who = of_learner(learner)
    return [r for r in RIGHTS if who and r in who.rights]


def resolve(request: Request, x_admin: str | None, x_learner: str | None, panel: bool = True) -> Who:
    """The owner (X-Admin), the signed-in admin (X-Learner), or an HTTP error."""
    from .reports import admin
    if x_admin:
        admin(request, x_admin)          # 404 when no token is set, 429 past the limit, 403 when wrong
        return OWNER
    who = None
    if x_learner:
        try:
            who = of_learner(deps.learner_of(x_learner))
        except HTTPException:
            who = None
    if who is None:
        if panel and not os.environ.get("SATF_ADMIN_TOKEN"):
            raise HTTPException(404, "Not Found")
        raise HTTPException(403, "This account has no admin rights.")
    return who


@functools.cache
def need(right: str):
    """The guard for one right. FastAPI runs it before the route; it returns the Who and keeps it on
    request.state.admin, where api_admin._log reads who made a change."""
    if right not in RIGHTS and right != ANY:
        raise ValueError(right)

    def guard(request: Request, x_admin: str | None = Header(default=None),
              x_learner: str | None = Header(default=None)) -> Who:
        who = resolve(request, x_admin, x_learner, panel=right != "exports")
        if right != ANY and right not in who.rights:
            raise HTTPException(403, f"This needs the {LABELS[right]} right.")
        if right == ANY and not who.rights:
            raise HTTPException(403, "This account has no admin rights.")
        request.state.admin = who
        return who

    guard.right = right
    guard.__name__ = guard.__qualname__ = f"need_{right}"
    return guard


def caller(request: Request) -> Who:
    who = getattr(request.state, "admin", None)
    if who is None:
        raise RuntimeError("an admin write ran without its guard")
    return who
