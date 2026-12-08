"""The Admins page (/admin/admins/): who may use the admin pages and Exports, and with which rights (rights.py).

  any     GET  /api/admin/me             who is asking: the owner or a signed-in admin, and their rights (the nav)
  admins  GET  /api/admin/admins         every admin, the rights, the latest changes
  admins  PUT  /api/admin/admins         add an admin, or edit one when the address is one already
  admins  POST /api/admin/admins/remove  take an admin off (the rows only: their account stays)

An admin is an address; whoever signs in with it holds its rights, at once. An address that cannot sign in yet
(not on the approved list and not linked to an account) goes on the approved list too, and comes off it again
when the admin is removed before anyone signed in with it. An address that already opens an account is added
only once the adder has confirmed that account (`account_ok`), so nobody inherits rights by claiming an address
first. Removing an admin removes every admin row of their account.
Rules for anyone but the owner: never their own account's rows, and only rights they hold themselves, both to
give and to take away; an admin holding a right they lack is the owner's to remove. Every change is in admin_log.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from . import account, db, deps, rights
from .rights import ANY, HELP, LABELS, RIGHTS, Who, need

router = APIRouter()

LOG_ACTIONS = ("admin add", "admin edit", "admin remove")


def _norm(email: str) -> str:
    return (email or "").strip().lower().rstrip(".")


def _label(rs) -> str:
    return ", ".join(LABELS[r] for r in RIGHTS if r in set(rs)) or "no rights"


def _account(email: str) -> dict | None:
    """The account an address opens, as the adder may see it: its name and since when the address is on it."""
    r = db.one("SELECT u.learner, u.created, u.last_login, l.name FROM users u LEFT JOIN learners l ON l.id=u.learner"
               " WHERE lower(u.email)=? AND u.learner IS NOT NULL ORDER BY u.verified DESC, u.created LIMIT 1", email)
    return {"name": r["name"] or "", "since": r["created"], "last_login": r["last_login"]} if r else None


def _rows(who: Who) -> list[dict]:
    rows = db.rows("SELECT * FROM admins ORDER BY lower(COALESCE(NULLIF(name,''), email))")
    owner = {r["email"]: rights.account_of(r["email"]) for r in rows}
    out = []
    for r in rows:
        acct = owner[r["email"]]
        out.append({"email": r["email"], "name": r["name"] or "", "rights": [x for x in RIGHTS if x in rights.parse(r["rights"])],
                    "added": r["added"], "added_by": r["added_by"] or "", "self": r["email"] in who.emails,
                    "signed_in": acct is not None,
                    # other admin addresses that open the same account (a removal takes them all)
                    "same_as": [e for e, a in owner.items() if acct and a == acct and e != r["email"]]})
    return out


@router.get("/api/admin/me")
def me(who: Who = Depends(need(ANY))) -> dict:
    return {**who.public(), "labels": LABELS}


@router.get("/api/admin/admins")
def admins(who: Who = Depends(need("admins"))) -> dict:
    log = [dict(r) for r in db.rows(f"SELECT at, action, target, detail, who FROM admin_log WHERE action IN ({','.join('?' * len(LOG_ACTIONS))})"
                                    " ORDER BY id DESC LIMIT 12", *LOG_ACTIONS)]
    return {"me": who.public(), "rights": [{"key": r, "label": LABELS[r], "help": HELP[r]} for r in RIGHTS],
            "rows": _rows(who), "log": log}


class AdminIn(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    name: str | None = Field(None, max_length=80)               # None keeps the name an existing admin has
    rights: list[str] | None = Field(None, max_length=len(RIGHTS))   # the whole set, or:
    add: list[str] = Field(default_factory=list, max_length=len(RIGHTS))    # rights to turn on
    drop: list[str] = Field(default_factory=list, max_length=len(RIGHTS))   # and off (a switch sends one)
    account_ok: bool = False                                    # the adder saw which account the address opens


def _not_self(who: Who, email: str) -> None:
    """An admin's own rows, or any address of their own account: the owner's to change."""
    if not who.owner and (email in who.emails or email in rights.addresses(who.learner or "")
                          or (who.learner and rights.account_of(email) == who.learner)):
        raise HTTPException(403, "You can't change your own admin rights. Only the owner token can.")


def _mine_only(who: Who, touched: set[str]) -> None:
    lack = touched - who.rights
    if not who.owner and lack:
        raise HTTPException(403, f"Only someone who holds {_label(lack)} can give or take {'it' if len(lack) == 1 else 'them'}.")


@router.put("/api/admin/admins")
def put_admin(body: AdminIn, request: Request, who: Who = Depends(need("admins"))) -> dict:
    """Add an admin, or edit the admin with that address (their name and rights)."""
    email = _norm(body.email)
    if not account.EMAIL_SHAPE.match(email):
        raise HTTPException(422, "That is not an email address.")
    unknown = set(body.rights or ()) | set(body.add) | set(body.drop)
    unknown -= set(RIGHTS)
    if unknown:
        raise HTTPException(422, f"No such right: {', '.join(sorted(unknown))}.")
    _not_self(who, email)
    old = db.one("SELECT * FROM admins WHERE email=?", email)
    had = rights.parse(old["rights"]) if old else frozenset()
    want = frozenset(body.rights) if body.rights is not None else frozenset((had | set(body.add)) - set(body.drop))
    _mine_only(who, set(want ^ had))
    if old is None and not want:
        raise HTTPException(422, "Give a new admin at least one right.")
    acct = _account(email)
    if old is None and acct and not body.account_ok:
        raise HTTPException(409, {"reason": "linked", "account": acct,
                                  "message": f"This address already opens {acct['name'] or 'an account'}'s account."
                                             " Whoever uses that account gets these rights."})
    name = (old["name"] or "") if old else ""
    if body.name is not None and (body.name.strip() or old is None):
        name = " ".join(body.name.split())[:60]
    listed = False
    with db.transaction():
        if old:
            db.run("UPDATE admins SET name=?, rights=? WHERE email=?", name, rights.dump(want), email)
        else:
            listed = acct is None and account.listed(email) is None and account.allow(email, name, "", update=False) == "added"
            db.run("INSERT INTO admins(email,name,rights,added,added_by,listed) VALUES (?,?,?,?,?,?)",
                   email, name, rights.dump(want), deps.now(), who.by, int(listed))
    if old:
        changes = [f"rights {_label(had)} -> {_label(want)}"] if want != had else []
        if name != (old["name"] or ""):
            changes.append(f"name {old['name'] or '-'} -> {name or '-'}")
        if changes:
            _log(request, "admin edit", email, "; ".join(changes))
    else:
        _log(request, "admin add", email, f"rights {_label(want)}" + ("; added to the approved list" if listed
                                                                      else f"; opens {acct['name'] or 'an existing'}'s account" if acct else ""))
    row = next(r for r in _rows(who) if r["email"] == email)
    return {"admin": row, "created": old is None, "listed": listed}


class AdminOut(BaseModel):
    email: str = Field(min_length=3, max_length=200)


@router.post("/api/admin/admins/remove")
def remove_admin(body: AdminOut, request: Request, who: Who = Depends(need("admins"))) -> dict:
    """The admin rows of that account (this address and any other of theirs): the account, its progress and
    its history stay. A list row the add made comes off too while nobody has signed in with it."""
    email = _norm(body.email)
    _not_self(who, email)
    row = db.one("SELECT * FROM admins WHERE email=?", email)
    if row is None:
        raise HTTPException(404, "That address is not an admin.")
    acct = rights.account_of(email)
    rows = [row] + ([r for r in db.rows("SELECT * FROM admins WHERE email<>?", email) if rights.account_of(r["email"]) == acct] if acct else [])
    had = frozenset().union(*(rights.parse(r["rights"]) for r in rows))
    if not who.owner and had - who.rights:
        raise HTTPException(403, f"This admin holds {_label(had - who.rights)}, which you don't, so only the owner can remove them.")
    removed, unlisted = [], []
    with db.transaction():
        for r in rows:
            db.run("DELETE FROM admins WHERE email=?", r["email"])
            removed.append(r["email"])
            if r["listed"] and rights.account_of(r["email"]) is None and db.run("DELETE FROM email_allow WHERE email=?", r["email"]).rowcount:
                unlisted.append(r["email"])
    for r in rows:
        _log(request, "admin remove", r["email"], f"had {_label(rights.parse(r['rights']))}"
             + (f"; with {email}" if r["email"] != email else "") + ("; off the approved list" if r["email"] in unlisted else ""))
    return {"removed": removed, "unlisted": unlisted}


def _log(request: Request, action: str, target: str, detail: str) -> None:
    from .api_admin import _log as log
    log(request, action, target, detail)
