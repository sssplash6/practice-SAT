"""Admin rights (spec/admin-rights, server/rights.py, api_admins.py): every /api/admin and /api/exports route names
exactly one right and answers 403 without it; the owner token holds all; a signed-in admin gets exactly theirs;
add, edit and remove work, are logged with who, and refuse self-edits and rights the editor lacks; an unlisted
address added as an admin can sign in; Exports follow the right, not the domain; the staff migration keeps
existing staff on Exports and runs once.
Run with test_flow.py, or: SATF_DB=$PWD/server/ar.db PYTHONPATH=. python3 server/checks/admin_rights.py"""

from __future__ import annotations

import json
import os
import re
import secrets

from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from server import account, db, deps, rights

PARAMS = {"r": "0" * 16, "rid": "1", "name": "1.png", "fid": "d1", "lid": "Lnone"}


def guards(dep, out: list) -> list:
    for d in dep.dependencies:
        if getattr(d.call, "right", None):
            out.append(d.call.right)
        guards(d, out)
    return out


def admin_routes(app) -> list[tuple[str, str, str]]:
    """(method, path, right) for every /api/admin and /api/exports route; fails on one without exactly one right."""
    out = []
    for r in app.routes:
        if not isinstance(r, APIRoute) or not r.path.startswith(("/api/admin", "/api/exports")):
            continue
        got = set(guards(r.dependant, []))
        assert len(got) == 1, f"{sorted(r.methods)} {r.path} needs exactly one right, has {sorted(got) or 'none'}"
        right = got.pop()
        assert right in rights.RIGHTS or (right == rights.ANY and r.path == "/api/admin/me"), (r.path, right)
        for m in r.methods:
            out.append((m, r.path, right))
    return out


def person(email: str, name: str = "Test Admin", verified: int = 1) -> str:
    lid = "a:ar" + secrets.token_hex(8)
    db.ensure_learner(lid)
    db.run("UPDATE learners SET name=? WHERE id=?", name, lid)
    db.run("INSERT INTO users(id,first,last,email,verified,created,learner) VALUES (?,?,?,?,?,?,?)",
           secrets.token_urlsafe(12), "", "", email, verified, deps.now(), lid)
    return lid


def grant(email: str, rs, name: str = "Test Admin") -> None:
    db.run("INSERT OR REPLACE INTO admins(email,name,rights,added,added_by) VALUES (?,?,?,?,?)",
           email, name, rights.dump(rs), deps.now(), "owner")


def check(c: TestClient) -> None:
    was = os.environ.get("SATF_ADMIN_TOKEN")
    os.environ["SATF_ADMIN_TOKEN"] = tok = "adm-" + secrets.token_hex(8)
    OWN = {"X-Admin": tok}
    account._limits.pop(("admin-token", "testclient"), None)
    try:
        app = c.app
        routes = admin_routes(app)
        assert len(routes) >= 35 and {r for _, _, r in routes} == set(rights.RIGHTS) | {rights.ANY}, len(routes)
        call = lambda m, path, h, body=None: c.request(m, re.sub(r"\{(\w+)\}", lambda x: PARAMS[x.group(1)], path), headers=h,
                                                     json=body if body is not None else ({} if m in ("POST", "PUT") else None))

        # people: a non-admin, a staff-domain account with no row, and one admin per right holding all the others
        tag = secrets.token_hex(3)
        plain = person(f"ar.plain{tag}@example.com")
        staff = person(f"ar.staff{tag}@freshman.academy")
        assert rights.of_learner(staff) is None, "the domain alone is no admin"
        less = {}
        for r in rights.RIGHTS:
            e = f"ar.no-{r}{tag}@example.com"
            less[r] = person(e)
            grant(e, set(rights.RIGHTS) - {r})

        # every route: 403 without its right (no credentials, a non-admin, an admin holding every other right)
        for m, path, right in routes:
            for h in ({}, {"X-Learner": plain}, {"X-Learner": staff}):
                got = call(m, path, h).status_code
                assert got == 403, (m, path, h, got)
            if right != rights.ANY:
                got = call(m, path, {"X-Learner": less[right]}).status_code
                assert got == 403, f"{m} {path} without {right}: {got}"
        account._limits.pop(("admin-token", "testclient"), None)

        # the owner token holds every right; a signed-in admin exactly theirs
        assert c.get("/api/admin/me", headers=OWN).json()["rights"] == list(rights.RIGHTS)
        assert c.get("/api/admin/me", headers=OWN).json()["owner"] is True
        e_te = f"ar.te{tag}@example.com"
        te = person(e_te, "Tess Exports")
        grant(e_te, {"tests", "exports"}, "Tess Exports")
        H = {"X-Learner": te}
        me = c.get("/api/admin/me", headers=H).json()
        assert me["rights"] == ["tests", "exports"] and not me["owner"] and me["email"] == e_te and te not in json.dumps(me)
        for path, want in (("/api/admin/tests", 200), ("/api/exports", 200), ("/api/admin/students", 403), ("/api/admin/overview", 403),
                           ("/api/admin/access", 403), ("/api/admin/reports", 403), ("/api/admin/admins", 403), ("/api/admin/log", 403)):
            assert c.get(path, headers=H).status_code == want, path
        assert all(c.get(p, headers=OWN).status_code == 200 for p in ("/api/admin/tests", "/api/exports", "/api/admin/students",
                                                                       "/api/admin/access", "/api/admin/admins", "/api/admin/log"))
        dev = deps.mint_device(te, "email", "Test browser")
        assert c.get("/api/admin/tests", headers={"X-Learner": dev}).status_code == 200, "a device token is the same account"
        assert c.get("/api/admin/tests", headers={"X-Learner": te, "X-Admin": "wrong"}).status_code == 403, "a sent token is judged alone"
        account._limits.pop(("admin-token", "testclient"), None)
        unverified = person(f"ar.unv{tag}@example.com", verified=0)
        grant(f"ar.unv{tag}@example.com", rights.RIGHTS)
        assert c.get("/api/admin/me", headers={"X-Learner": unverified}).status_code == 403, "an unverified address is not the admin"
        db.run("DELETE FROM admins WHERE email=?", f"ar.unv{tag}@example.com")

        # Exports follow the right, not the domain; the shell's menu says which
        assert c.get("/api/exports/words?list_id=roots", headers={"X-Learner": staff}).status_code == 403
        assert c.get("/api/exports/words?list_id=roots", headers=H).json()["rows"]
        assert c.get("/api/exports/test?subject=math&route=upper", headers=OWN).status_code == 200, "the owner exports too"
        assert c.get("/api/shell", headers=H).json()["me"]["admin"] == ["tests", "exports"]
        assert c.get("/api/shell", headers={"X-Learner": staff}).json()["me"]["admin"] == []

        # the Admins page: add (an unlisted address goes on the list and can then sign in), edit, remove, all logged
        e_new = f"ar.new{tag}@example.com"
        assert account.listed(e_new) is None
        r = c.put("/api/admin/admins", headers=OWN, json={"email": f"  {e_new.upper()}. ", "name": " Nodira   New ", "rights": ["students", "admins"]}).json()
        assert r["created"] and r["listed"] and r["admin"]["rights"] == ["students", "admins"] and r["admin"]["name"] == "Nodira New", r
        assert account.listed(e_new) == "Nodira New", "on the approved list now"
        fresh = "a:arfresh" + secrets.token_hex(8)
        account._limits.pop(("beta-ip", "testclient"), None)
        got = c.post("/api/account/beta", headers={"X-Learner": fresh}, json={"email": e_new}).json()
        if got.get("needs_name"):      # email-only on: a new browser names the account first (off in test_flow)
            got = c.post("/api/account/beta", headers={"X-Learner": fresh}, json={"email": e_new, "name": "Nodira New"}).json()
        N = {"X-Learner": got["credential"]}
        assert c.get("/api/admin/me", headers=N).json()["rights"] == ["students", "admins"], "signed in with it: their rights, at once"
        assert c.get("/api/admin/students", headers=N).status_code == 200 and c.get("/api/admin/tests", headers=N).status_code == 403
        listed_before = account.listed(e_te)
        r = c.put("/api/admin/admins", headers=OWN, json={"email": e_te, "rights": ["tests"]}).json()
        assert not r["created"] and not r["listed"] and r["admin"]["name"] == "Tess Exports", "an address already an admin is edited"
        assert account.listed(e_te) == listed_before, "a linked address needs no list row"
        assert c.get("/api/exports", headers=H).status_code == 403, "taken away at once"
        assert c.get("/api/shell", headers=H).json()["me"]["admin"] == ["tests"]
        for bad in ({"email": "nope", "rights": []}, {"email": e_te, "rights": ["root"]}):
            assert c.put("/api/admin/admins", headers=OWN, json=bad).status_code == 422, bad

        # a non-owner admin: never their own row, only rights they hold, and only admins whose rights they all hold
        assert c.put("/api/admin/admins", headers=N, json={"email": e_new, "rights": list(rights.RIGHTS)}).status_code == 403, "no self-edit"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_new.upper(), "rights": []}).status_code == 403, "not even to drop rights"
        assert c.post("/api/admin/admins/remove", headers=N, json={"email": e_new}).status_code == 403, "no self-remove"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_te, "rights": ["tests", "students"]}).status_code == 200, "Students is theirs to give"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_te, "rights": ["students"]}).status_code == 403, "Tests is not theirs to take"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_te, "rights": ["tests"]}).status_code == 200, "and Students back off"
        e_s = f"ar.s{tag}@example.com"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_s, "rights": ["students", "exports"]}).status_code == 403, "can't give Exports"
        assert c.put("/api/admin/admins", headers=N, json={"email": e_s, "name": "Sam", "rights": ["students"]}).status_code == 200
        assert c.put("/api/admin/admins", headers=N, json={"email": e_s, "rights": ["students", "admins"]}).json()["admin"]["rights"] == ["students", "admins"]
        assert c.post("/api/admin/admins/remove", headers=N, json={"email": e_te}).status_code == 403, "Tess holds tests"
        assert c.post("/api/admin/admins/remove", headers=N, json={"email": e_s}).json() == {"removed": [e_s], "unlisted": [e_s]}, "its list row with it"
        assert account.listed(e_s) is None
        assert c.post("/api/admin/admins/remove", headers=N, json={"email": e_s}).status_code == 404
        listing = c.get("/api/admin/admins", headers=N).json()
        mine = next(x for x in listing["rows"] if x["email"] == e_new)
        assert mine["self"] and mine["signed_in"] and not any(x["self"] for x in listing["rows"] if x["email"] != e_new)
        assert fresh not in json.dumps(listing) and te not in json.dumps(listing), "no learner ids"
        # the owner may edit and remove anyone, that admin too; removing keeps their account and list row
        assert c.put("/api/admin/admins", headers=OWN, json={"email": e_new, "rights": ["admins"]}).status_code == 200
        assert c.post("/api/admin/admins/remove", headers=OWN, json={"email": e_new}).json() == {"removed": [e_new], "unlisted": []}
        assert c.get("/api/admin/me", headers=N).status_code == 403 and c.get("/api/me", headers=N).status_code == 200, "rights gone, account kept"
        assert account.listed(e_new) == "Nodira New"

        log = db.rows("SELECT action, target, detail, who FROM admin_log WHERE target IN (?,?,?) ORDER BY id", e_new, e_te, e_s)
        seen = [(x["action"], x["target"], x["who"]) for x in log]
        assert ("admin add", e_new, "owner") in seen and ("admin edit", e_te, "owner") in seen and ("admin remove", e_new, "owner") in seen, seen
        assert ("admin add", e_s, e_new) in seen and ("admin edit", e_s, e_new) in seen and ("admin remove", e_s, e_new) in seen, seen
        assert next(x for x in log if x["action"] == "admin add" and x["target"] == e_new)["detail"].endswith("added to the approved list")
        assert "rights Tests, Exports -> Tests" in next(x["detail"] for x in log if x["action"] == "admin edit" and x["target"] == e_te)
        # the other pages' writes say who made them too, and admin-rights rows show only to holders of admins
        e_st = f"ar.st{tag}@example.com"
        st = person(e_st)
        grant(e_st, {"students"})
        S = {"X-Learner": st}
        c.post("/api/admin/access", headers=OWN, json={"text": f"ar.listed{tag}@example.com, Listed Person"})
        for rows in (c.get("/api/admin/log?limit=500", headers=S).json()["rows"], c.get("/api/admin/overview", headers=S).json()["log"]):
            assert all(x["action"] in ("rename", "sign out", "group") and " address" not in x["target"] for x in rows), ("only Students' own rows", rows)
            assert all("who" not in x and "ip" not in x for x in rows), "who and where only for holders of admins"
        assert any(x["action"] == "add" for x in c.get("/api/admin/log?limit=500", headers=OWN).json()["rows"])
        assert any(x["action"].startswith("admin ") for x in c.get("/api/admin/log?limit=500", headers=OWN).json()["rows"])
        from server import api_admin
        c.put(f"/api/admin/students/{api_admin.ref(plain)}", headers=S, json={"name": "Plain Renamed"})
        assert dict(db.one("SELECT action, who FROM admin_log ORDER BY id DESC LIMIT 1")) == {"action": "rename", "who": e_st}
        assert c.get("/api/admin/log", headers=S).json()["rows"][0]["action"] == "rename", "their own change, without who"

        # the audit (spec/admin-rights/REPORT.md): a Students admin can't rename or sign out a fuller admin
        boss_e = f"ar.boss{tag}@example.com"
        boss = person(boss_e, "Boss Person")
        grant(boss_e, rights.RIGHTS)
        assert c.put(f"/api/admin/students/{api_admin.ref(boss)}", headers=S, json={"name": "Mallory"}).status_code == 403
        assert c.post(f"/api/admin/students/{api_admin.ref(boss)}/signout", headers=S).status_code == 403
        assert c.put(f"/api/admin/students/{api_admin.ref(boss)}", headers=OWN, json={"name": "Boss Renamed"}).status_code == 200
        # an address claimed in advance: adding it names the account and waits for a yes
        account._limits.pop(("beta-ip", "testclient"), None)
        e_fut = f"ar.future{tag}@example.com"
        assert c.post("/api/account/beta", headers={"X-Learner": plain}, json={"email": e_fut}).status_code == 200
        r = c.put("/api/admin/admins", headers=OWN, json={"email": e_fut, "rights": ["reports"]})
        assert r.status_code == 409 and r.json()["detail"]["account"]["name"] == "Plain Renamed", r.json()
        assert c.get("/api/admin/me", headers={"X-Learner": plain}).status_code == 403, "no rights before the yes"
        assert c.put("/api/admin/admins", headers=OWN, json={"email": e_fut, "rights": ["reports"], "account_ok": True}).json()["created"]
        assert c.get("/api/admin/me", headers={"X-Learner": plain}).json()["rights"] == ["reports"]
        c.post("/api/admin/admins/remove", headers=OWN, json={"email": e_fut})
        # a second address of one's own grants nothing, and removing an admin removes the account's rows
        e_al, e_alt = f"ar.al{tag}@example.com", f"ar.alt{tag}@example.com"
        al = person(e_al, "Alice Admin")
        grant(e_al, {"students", "admins"})
        AL = {"X-Learner": al}
        assert c.put("/api/admin/admins", headers=AL, json={"email": e_alt, "name": "Bob Helper", "rights": ["students", "admins"]}).status_code == 200
        account._limits.pop(("beta-ip", "testclient"), None)
        assert c.post("/api/account/beta", headers=AL, json={"email": e_alt}).status_code == 200, "linked to her own account"
        assert c.put("/api/admin/admins", headers=AL, json={"email": e_alt, "drop": ["admins"]}).status_code == 403, "her own account now"
        alt_row = next(x for x in c.get("/api/admin/admins", headers=OWN).json()["rows"] if x["email"] == e_alt)
        assert alt_row["same_as"] == [e_al], alt_row
        assert c.put("/api/admin/admins", headers=OWN, json={"email": e_al, "rights": ["students"]}).status_code == 200
        assert c.get("/api/admin/me", headers=AL).json()["rights"] == ["students"], "the row she added herself grants nothing"
        assert c.post("/api/admin/admins/remove", headers=OWN, json={"email": e_al}).json()["removed"] == [e_al, e_alt]
        assert c.get("/api/admin/me", headers=AL).status_code == 403
        # Admins alone can't use an add to put an address on the list: a right is needed, and remove takes it back
        assert c.put("/api/admin/admins", headers=OWN, json={"email": f"ar.none{tag}@example.com", "rights": []}).status_code == 422
        # switches send one right: a page opened earlier can't undo another change
        assert c.put("/api/admin/admins", headers=OWN, json={"email": e_te, "add": ["exports"]}).json()["admin"]["rights"] == ["tests", "exports"]
        assert c.put("/api/admin/admins", headers=OWN, json={"email": e_te, "drop": ["tests"], "name": " "}).status_code == 200
        tess = next(x for x in c.get("/api/admin/admins", headers=OWN).json()["rows"] if x["email"] == e_te)
        assert tess["rights"] == ["exports"] and tess["name"] == "Tess Exports", "a blank name keeps the stored one"

        # an admin's address that fell off the list can't be linked by a learner from before
        e_off = f"ar.off{tag}@example.com"
        grant(e_off, {"exports"})
        account._limits.pop(("beta-ip", "testclient"), None)
        old = "a:arold" + secrets.token_hex(6)
        db.ensure_learner(old)
        assert c.post("/api/account/beta", headers={"X-Learner": old}, json={"email": e_off}).status_code == 403

        # no token configured: a signed-in admin still works; anyone else finds no admin API (404), Exports stay 403
        os.environ.pop("SATF_ADMIN_TOKEN")
        assert c.get("/api/admin/students", headers=S).status_code == 200
        assert c.get("/api/admin/tests", headers=S).status_code == 403, "an admin without the right: 403"
        assert c.get("/api/admin/students", headers={"X-Learner": plain}).status_code == 404
        assert c.get("/api/admin/students", headers=OWN).status_code == 404
        assert c.get("/api/exports", headers={"X-Learner": plain}).status_code == 403
        os.environ["SATF_ADMIN_TOKEN"] = tok

        # the migration: verified @freshman.academy accounts become admins with Exports only, once
        e_m = f"ar.m{tag}@freshman.academy"
        m = person(e_m.upper(), "Malika Staff")
        e_unv = f"ar.munv{tag}@freshman.academy"
        person(e_unv, verified=0)
        grant(staff_e := f"ar.staff{tag}@freshman.academy", {"students"})     # one already an admin keeps what they have
        db.run("DELETE FROM kv WHERE k=?", db.STAFF_FLAG)
        db._once(db.conn(), db.STAFF_FLAG, db._staff_admins)
        row = db.one("SELECT * FROM admins WHERE email=?", e_m)
        assert row and rights.parse(row["rights"]) == {"exports"} and row["added_by"] == "migration" and row["name"] == "Malika Staff"
        assert not db.one("SELECT 1 FROM admins WHERE email=?", e_unv), "an unverified address is not staff"
        assert rights.parse(db.one("SELECT rights FROM admins WHERE email=?", staff_e)["rights"]) == {"students"}
        assert c.get("/api/exports", headers={"X-Learner": m}).status_code == 200 and c.get("/api/admin/students", headers={"X-Learner": m}).status_code == 403
        assert db.one("SELECT who FROM admin_log WHERE action='admin add' ORDER BY id DESC LIMIT 1")["who"] == "migration"
        c.post("/api/admin/admins/remove", headers=OWN, json={"email": e_m})
        n_log = db.one("SELECT COUNT(*) n FROM admin_log")["n"]
        db._once(db.conn(), db.STAFF_FLAG, db._staff_admins)
        db.init()
        assert not db.one("SELECT 1 FROM admins WHERE email=?", e_m), "runs once: a removed staff admin stays removed"
        assert db.one("SELECT COUNT(*) n FROM admin_log")["n"] == n_log
        with db.transaction() as cx:     # and inside, twice in a row (two workers), adds nobody twice
            cx.execute("DELETE FROM kv WHERE k=?", (db.STAFF_FLAG,))
            db._staff_admins(cx)
            k = cx.execute("SELECT COUNT(*) n FROM admins WHERE added_by='migration'").fetchone()["n"]
            db._staff_admins(cx)
            assert cx.execute("SELECT COUNT(*) n FROM admins WHERE added_by='migration'").fetchone()["n"] == k
            cx.execute("INSERT OR REPLACE INTO kv(k,v) VALUES (?,?)", (db.STAFF_FLAG, deps.now()))
        print(f"ok  admin rights: {len(routes)} routes each need one right and 403 without it; owner all, admins exactly theirs; "
              "add, edit, remove logged with who; no self-edits, self-grants or rights they lack; linked addresses confirmed; "
              "the log by right; new addresses sign in; Exports by right; migration once")
    finally:
        account._limits.pop(("admin-token", "testclient"), None)
        if was is None:
            os.environ.pop("SATF_ADMIN_TOKEN", None)
        else:
            os.environ["SATF_ADMIN_TOKEN"] = was


if __name__ == "__main__":
    from server.app import app
    db.init()
    with TestClient(app) as client:
        check(client)
