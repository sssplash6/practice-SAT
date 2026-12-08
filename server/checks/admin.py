"""The admin pages' API (api_admin.py, admin_stats.py): one guard with a wrong-token limit on every route,
students addressed by a hash and never by their id, groups joined from the approved list, the stats and their
filters (range, group, subject, q, status) against hand counts, edits to a student and to the list, sign-out,
and the log every change leaves.
Run with test_flow.py, or: SATF_DB=$PWD/server/adm.db PYTHONPATH=. python3 server/checks/admin.py"""

from __future__ import annotations

import datetime as dt
import json
import os
import secrets

from fastapi.testclient import TestClient

from server import account, admin_stats, api_admin, api_me, db, deps, progress


def check(c: TestClient) -> None:
    was = os.environ.get("SATF_ADMIN_TOKEN")
    os.environ.pop("SATF_ADMIN_TOKEN", None)
    try:
        assert c.get("/api/admin/overview").status_code == 404, "no token set: the admin API is not there"
        os.environ["SATF_ADMIN_TOKEN"] = tok = "adm-" + secrets.token_hex(8)
        H = {"X-Admin": tok}
        account._limits.pop(("admin-token", "testclient"), None)
        for _ in range(20):
            assert c.get("/api/admin/students", headers={"X-Admin": "nope"}).status_code == 403
        assert c.get("/api/admin/students", headers={"X-Admin": "nope"}).status_code == 429, "past 20 wrong tokens: 429"
        assert c.get("/api/admin/students", headers=H).status_code == 429, "the right token too: a guesser learns nothing"
        account._limits.pop(("admin-token", "testclient"), None)
        assert c.get("/api/admin/students", headers=H).status_code == 200
        admin_stats._DAYS.clear()

        # two students in a fresh group, one from before the list with no email
        grp = "G " + secrets.token_hex(3)
        a, old = "a:adm" + secrets.token_hex(6), "a:admold" + secrets.token_hex(6)
        mail_a = f"adm.{secrets.token_hex(4)}@example.com"
        for lid in (a, old):
            db.ensure_learner(lid)
        db.run("UPDATE learners SET name='Aziza Test' WHERE id=?", a)
        db.run("INSERT INTO users(id,first,last,email,verified,created,learner) VALUES (?,?,?,?,1,?,?)",
               secrets.token_urlsafe(12), "", "", mail_a, deps.now(), a)
        db.run("INSERT INTO email_allow(email,name,grp,added) VALUES (?,?,?,?)", mail_a, "Aziza Test", grp, deps.now())
        mail_b = f"adm.b{secrets.token_hex(4)}@example.com"
        db.run("INSERT INTO users(id,first,last,email,verified,created,learner) VALUES (?,?,?,?,1,?,?)",
               secrets.token_urlsafe(12), "", "", mail_b, "2999-01-01T00:00:00+00:00", a)
        trap = "forgot to square"
        for i in range(12):        # 8 right; the 4 wrong name one trap
            wrong = i % 3 == 0
            db.run("INSERT INTO attempts(learner,template,seed,topic,difficulty,fmt,correct,reason,norm,ms,at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                   a, "circle.convert", i, "circles", "medium", "mcq", int(not wrong), trap if wrong else None,
                   progress.norm(trap) if wrong else None, 60000, deps.now())
        old_at = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=8)).isoformat(timespec="seconds")
        db.run("INSERT INTO attempts(learner,template,seed,topic,difficulty,fmt,correct,ms,at) VALUES (?,?,?,?,?,?,?,?,?)",
               a, "circle.convert", 99, "circles", "medium", "mcq", 0, 60000, old_at)
        # two scored Math sections in the last week, the second 60 points under the first (falling) and flagged;
        # score now is their mean, 530, so the change since the first is -30
        for k, (mid, flagged) in enumerate(((560, False), (500, True))):
            at = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=30 - k * 24)).isoformat(timespec="seconds")
            res = {"estimate": {"low": mid - 30, "high": mid + 30, "mid": mid}, "right": 30, "asked": 44,
                   "integrity": {**{k: 0 for k in api_admin.IG_COUNTS}, "left_n": 5 * flagged, "away_n": 5 * flagged, "events": [],
                                 "flagged": flagged, "why": ["left the test 5 times"] if flagged else []}}
            db.run("INSERT INTO sessions(id,kind,learner,started,finished,result,cfg,subject) VALUES (?,?,?,?,?,?,?,?)",
                   f"adm-sit-{secrets.token_hex(4)}", "mock", a, at, at, json.dumps(res), "{}", "math")
        dev = deps.mint_device(a, "email", "Test browser")

        # every stats route sits behind the guard
        for path in ("/api/admin/overview", "/api/admin/overview/skills", "/api/admin/students?range=7"):
            assert c.get(path).status_code == 403, path
        account._limits.pop(("admin-token", "testclient"), None)
        TZ = {**H, "X-Tz": "-300"}
        get = lambda path: c.get(path, headers=TZ).json()

        board = get(f"/api/admin/students?range=7&group={grp}")
        assert [r["email"] for r in board["students"]] == [mail_a], board["students"]
        row = board["students"][0]
        assert row["group"] == grp and row["status"] == "active" and row["answers"] == 12 and row["accuracy"] == 0.667, row
        assert row["minutes"] == 12 and row["active_days"] == 1 and row["tests"] == 2 and row["flagged"] == 1, row
        assert row["change"]["math"] == -30 and set(row["risks"]) == {"falling", "flagged"}, row
        assert "id" not in row and a not in json.dumps(board), "no learner id in the board"
        assert grp in board["groups"] and board["filters"]["days"] == 7
        assert get(f"/api/admin/students?range=30&group={grp}")["students"][0]["answers"] == 13, "30 days hold the 8-day-old one"
        assert get(f"/api/admin/students?range=7&group={grp}&subject=rw")["students"][0]["answers"] == 0, "no R&W answers"
        assert get(f"/api/admin/students?range=7&group={grp}&status=falling")["total"] == 1
        assert get(f"/api/admin/students?range=7&group={grp}&status=quiet")["total"] == 0
        assert get("/api/admin/students?q=Aziza%20Te")["total"] >= 1 and get(f"/api/admin/students?group={grp}&q=nobody-zz")["total"] == 0
        for bad in ("range=lots", "subject=art", "status=sleepy", "range=2026-13-01..2026-12-01"):
            assert c.get(f"/api/admin/students?{bad}", headers=H).status_code == 422, bad
        today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=300)).date()
        span = get(f"/api/admin/students?range={today - dt.timedelta(days=1)}..{today}&group={grp}")
        assert span["filters"]["days"] == 2 and span["students"][0]["answers"] == 12, span["filters"]
        assert get("/api/admin/students?range=900")["filters"]["days"] == admin_stats.MAX_DAYS, "a range is at most a year"
        assert get("/api/admin/students?range=2099-01-01..")["filters"] == {**get("/api/admin/students?range=today")["filters"], "range": "2099-01-01.."}, \
            "a range starting after today is today, never days ahead"
        # the bulk scores are api_me.scores, for every student on the board
        for r in get("/api/admin/students?range=7")["students"]:
            lid = next(x["id"] for x in admin_stats.people(0) if x["ref"] == r["ref"])
            want = api_me.scores(lid)
            assert r["score"] == {k: ([want[k]["low"], want[k]["high"]] if want[k]["low"] is not None else None) for k in ("total", "rw", "math")}, (r["ref"], r["score"], want)

        ref = api_admin.ref(a)
        assert c.get(f"/api/admin/students/{a}", headers=H).status_code == 404, "an id is not a ref"
        one = get(f"/api/admin/students/{ref}?range=7")
        assert one["profile"]["ref"] == ref and one["profile"]["group"] == grp and one["profile"]["email"] == mail_a and a not in json.dumps(one)
        assert one["devices"] and one["devices"][0]["label"] == "Test browser"
        st = one["stats"]
        assert st["totals"]["answers"] == 12 and st["totals"]["prev"]["answers"] == 1 and len(st["days"]) == 7, st["totals"]
        assert [(x["label"], x["misses"]) for x in st["traps"]] == [("Forgot to square", 4)], st["traps"]
        assert st["skills"][0]["topic"] == "circles" and st["skills"][0]["accuracy"] == 0.667
        assert st["change"]["math"] == -30 and set(st["risks"]) == {"falling", "flagged"} and st["tests"]["flagged"] == 1
        assert sum(x["questions"] for x in st["calendar"]) == 13, "26 weeks hold both days"
        assert c.get(f"/api/admin/students/{ref}?subject=art", headers=H).status_code == 422

        ov = get(f"/api/admin/overview?group={grp}&range=7")
        t = ov["tiles"]
        assert (t["students"], t["active"], t["answers"], t["answers_prev"], t["active_prev"], t["minutes"]) == (1, 1, 12, 1, 1, 12), t
        assert t["accuracy"] == 0.667 and t["accuracy_prev"] == 0.0 and t["tests"] == 2 and t["flagged"] == 1, t
        assert len(ov["series"]) == 7 and sum(x["answers"] for x in ov["series"]) == 12 and ov["series"][-1]["active"] == 1
        mine_g = next(g for g in ov["by_group"] if g["group"] == grp)
        assert mine_g["students"] == 1 and mine_g["answers_per_student"] == 12 and mine_g["accuracy"] == 0.667, mine_g
        assert ov["attention"]["counts"]["falling"] == 1 and ov["attention"]["rows"][0]["ref"] == ref
        assert t["listed"] == t["joined"] == 1 and ov["mix"]["tests"]["sittings"] == 2
        assert sum(b["n"] for b in ov["bands"]["math"]) == 2 and ov["bands"]["math"][3]["n"] == 2, ov["bands"]
        # a full SAT is one test in both periods: its two halves, finished 8 days ago, are one "before" sitting
        fid = "full-" + secrets.token_hex(3)
        for subj in ("rw", "math"):
            db.run("INSERT INTO sessions(id,kind,learner,started,finished,result,cfg,subject) VALUES (?,?,?,?,?,?,?,?)",
                   f"adm-full-{subj}-{fid}", "mock", a, old_at, old_at, json.dumps({"estimate": {"low": 500, "high": 520}, "integrity": {"flagged": False}}),
                   json.dumps({"full": {"id": fid}}), subj)
        admin_stats._DAYS.clear()
        assert get(f"/api/admin/overview?group={grp}&range=7")["tiles"]["tests_prev"] == 1
        sk = get(f"/api/admin/overview/skills?group={grp}&range=7")
        assert [(x["label"], x["misses"], x["students"]) for x in sk["traps"]] == [("Forgot to square", 4, 1)], sk["traps"]
        assert sk["skills"] == [] and sk["domains"][0]["answers"] == 12, "a skill needs 20 answers to be called weak"
        assert get(f"/api/admin/overview?group={grp}&range=7&subject=rw")["tiles"]["answers"] == 0
        assert get("/api/admin/overview")["tiles"]["students"] >= 1 and get("/api/admin/overview?range=today")["filters"]["days"] == 1

        # a student: rename (checked), move to a group, sign out; the one with no email can't be signed out
        assert c.put(f"/api/admin/students/{ref}", headers=H, json={"name": "Aziza 2"}).status_code == 422
        got = c.put(f"/api/admin/students/{ref}", headers=H, json={"name": "  Aziza   Karimova ", "group": grp + " B"}).json()
        assert got["profile"]["name"] == "Aziza Karimova" and got["profile"]["group"] == grp + " B"
        assert {r["grp"] for r in db.rows("SELECT grp FROM email_allow WHERE email IN (?,?)", mail_a, mail_b)} == {grp + " B"}
        assert c.put(f"/api/admin/students/{api_admin.ref(old)}", headers=H, json={"group": grp}).status_code == 422
        assert c.post(f"/api/admin/students/{api_admin.ref(old)}/signout", headers=H).status_code == 409
        assert c.post(f"/api/admin/students/{ref}/signout", headers=H).json()["devices"] == 1
        assert c.get("/api/me", headers={"X-Learner": dev}).status_code == 401, "signed out: the device is refused"
        assert c.get("/api/me", headers={"X-Learner": a}).status_code == 401, "and the old code with it"

        # the list: paste with update, fix a typo, never touch a used address, move, remove
        typo = f"adm.typo{secrets.token_hex(3)}@example.con"
        bad = "17\tKarimov Jasur Alisherovich\t+998 90 123 45 67\tjasur.karimov.2009gmail.com\t10 Economics, evening shift group"
        r = c.post("/api/admin/access", headers=H, json={"text": f"{typo}, Bobur Typo, {grp}\n{mail_a}, Renamed Here, {grp}\n{bad}"}).json()
        assert r["added"] == [typo] and r["already"] == [mail_a] and r["invalid"] == [bad], r["invalid"]
        assert db.one("SELECT name FROM email_allow WHERE email=?", mail_a)["name"] == "Aziza Test", "listed rows kept"
        c.post("/api/admin/access", headers=H, json={"text": f"{mail_a}, Renamed Here, {grp}", "update": True})
        assert db.one("SELECT name FROM email_allow WHERE email=?", mail_a)["name"] == "Renamed Here", "update fills them in"
        fixed = typo[:-1] + "m"
        assert c.put("/api/admin/access", headers=H, json={"email": typo, "new_email": mail_b}).status_code == 409, "someone's address"
        assert c.put("/api/admin/access", headers=H, json={"email": typo, "new_email": fixed, "name": "Bobur"}).json() == \
            {"email": fixed, "name": "Bobur", "group": grp}, "no group sent: the group is kept"
        assert c.put("/api/admin/access", headers=H, json={"email": mail_a, "new_email": "x" + mail_a}).status_code == 409
        assert c.put("/api/admin/access", headers=H, json={"email": fixed, "new_email": mail_a}).status_code == 409
        assert c.put("/api/admin/access", headers=H, json={"email": fixed, "new_email": "not-an-email"}).status_code == 422
        assert c.post("/api/admin/access/group", headers=H, json={"emails": [fixed, mail_a.upper()], "group": grp}).json()["updated"] == 2
        rm = c.post("/api/admin/access/remove", headers=H, json={"emails": [fixed, mail_a]}).json()
        assert rm == {"removed": [fixed], "kept": [mail_a]}
        lst = c.get("/api/admin/access", headers=H).json()
        mine = next(x for x in lst["rows"] if x["email"] == mail_a)
        assert mine["joined"] and mine["ref"] == ref and not any(x["email"] == fixed for x in lst["rows"])

        log = c.get("/api/admin/log", headers=H).json()["rows"]
        assert {"rename", "group", "sign out", "add", "edit", "remove"} <= {x["action"] for x in log}
        assert c.get("/api/admin/log").status_code == 403
        tests = c.get("/api/admin/tests?hours=24", headers=H).json()
        assert all("learner" not in x and x["ref"] for x in tests["rows"])
        print("ok  admin: one guard and its limit, refs not ids, groups, the stats and their filters, edits, sign-out, the list, the log")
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
