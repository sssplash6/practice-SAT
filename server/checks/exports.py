"""Exports (/exports/) open only for an account holding the exports right (server/rights.py; a
@freshman.academy address alone no longer does), and a learner from before email-only access may not link an
unlisted staff address to get in.
Run with test_flow.py, or: SATF_DB=$PWD/server/ex.db PYTHONPATH=. python3 server/checks/exports.py"""

from __future__ import annotations

import secrets

from fastapi.testclient import TestClient

from server import db, deps, rights


def check(c: TestClient) -> None:
    student, teacher = "a:exs" + secrets.token_hex(6), "a:ext" + secrets.token_hex(6)
    for who, email in ((student, f"s{secrets.token_hex(4)}@example.com"), (teacher, f"t{secrets.token_hex(4)}@freshman.academy")):
        db.ensure_learner(who)
        db.run("INSERT INTO users(id,first,last,email,verified,created,learner) VALUES (?,?,?,?,1,?,?)",
               secrets.token_urlsafe(12), "", "", email, deps.now(), who)
    hs, ht = {"X-Learner": student}, {"X-Learner": teacher}
    for path in ("/api/exports", "/api/exports/words"):
        assert c.get(path, headers=ht).status_code == 403, "the domain alone: no Exports"
    db.run("INSERT INTO admins(email,name,rights,added,added_by) VALUES (?,?,?,?,?)",
           db.one("SELECT lower(email) e FROM users WHERE learner=?", teacher)["e"], "Teacher", rights.dump({"exports"}), deps.now(), "owner")
    for path in ("/api/exports", "/api/exports/test", "/api/exports/set", "/api/exports/form/d1", "/api/exports/words"):
        assert c.get(path, headers=hs).status_code == 403, path

    cat = c.get("/api/exports", headers=ht).json()
    assert cat["skills"]["math"] and cat["skills"]["rw"] and cat["forms"] and cat["words"]
    secs = c.get("/api/exports/test?subject=both&route=both", headers=ht).json()["sections"]
    assert [s["subject"] for s in secs] == ["rw", "math"] and [len(m["questions"]) for m in secs[1]["modules"]] == [22, 22, 22]
    q = secs[0]["modules"][0]["questions"][0]
    assert q["answer"] and q["text"], "an R&W question goes out with its passage and key"
    ids = [q["key"] + str(q["seed"]) for m in secs[1]["modules"] for q in m["questions"]]
    assert len(ids) == len(set(ids)), "no question twice in one test"
    qs = c.get("/api/exports/set?subject=rw&n=8&tiers=hard", headers=ht).json()["sections"][0]["modules"][0]["questions"]
    assert len(qs) == 8 and {q["difficulty"] for q in qs} == {"hard"}
    assert c.get("/api/exports/set?n=500", headers=ht).status_code == 422
    assert c.get("/api/exports/form/m1.1", headers=ht).status_code == 200
    rows = c.get("/api/exports/words?list_id=second-sense", headers=ht).json()["rows"]
    assert rows and all(r["meaning"] and "[[" not in r["example"] for r in rows)
    assert c.get("/api/exports/words?list_id=roots", headers=ht).json()["rows"]

    old = "a:exold" + secrets.token_hex(6)
    db.ensure_learner(old)
    r = c.post("/api/account/beta", headers={"X-Learner": old}, json={"email": f"x{secrets.token_hex(4)}@freshman.academy"})
    assert r.status_code == 403, "an unlisted staff address can't be linked"
    print("ok  exports: the exports right only, full tests, sets, forms and word lists with keys; staff addresses not self-linked")


if __name__ == "__main__":
    from server.app import app
    db.init()
    with TestClient(app) as client:
        check(client)
