"""The mock-test portal for new leads (server/api_lead.py): one sign-up per phone, no answer key in
anything a lead receives, a module's questions only after its Begin, module 2 refused until module 1
is in, a late answer refused, a hand-in counted once, the score at the end, integrity flags, and the
staff routes closed without the Leads right; a staff link moves the test, a delete frees the phone.
Run with test_flow.py, or: SATF_DB=$PWD/server/lead.db PYTHONPATH=. python3 server/checks/lead.py"""

from __future__ import annotations

import json
import os
import secrets

from fastapi.testclient import TestClient

from server import account, api_lead, db


def check(c: TestClient) -> None:
    was = os.environ.get("SATF_ADMIN_TOKEN")
    os.environ["SATF_ADMIN_TOKEN"] = tok = "lead-" + secrets.token_hex(8)
    account._limits.pop(("lead-start", "testclient"), None)
    try:
        A = {"X-Admin": tok}
        local = "9" + str(secrets.randbelow(10 ** 8)).zfill(8)
        r = c.post("/api/lead/start", json={"name": "Check Lead", "phone": local, "grade": "11"})
        assert r.status_code == 200, r.text
        H = {"X-Lead": r.json()["token"]}
        assert c.post("/api/lead/start", json={"name": "Again", "phone": f"+998 {local}"}).status_code == 409, "one sitting per phone"
        assert c.get("/api/lead/me").status_code == 401
        assert "module" not in c.get("/api/lead/me", headers=H).json(), "no questions before Begin"
        assert c.post("/api/lead/answer", headers=H, json={"question_id": "rw.m1q01", "answer": 1}).status_code == 409

        m = c.post("/api/lead/begin", headers=H).json()["module"]
        assert len(m["questions"]) == 27 and not any(k in q for q in m["questions"] for k in ("answer", "rationale", "reasons", "key"))
        m1 = api_lead.test()["sections"][0]["module1"]
        for q in m1:
            assert c.post("/api/lead/answer", headers=H, json={"question_id": q["id"], "answer": "ABCD".index(q["answer"])}).status_code == 200
        assert c.post("/api/lead/answer", headers=H, json={"question_id": "rw.m2uq01", "answer": 1}).status_code == 409, "module 2 before module 1 is in"
        for e in ({"kind": "blur", "ms": 4000, "q": "3"}, {"kind": "paste", "q": "4"}, {"kind": "reload", "ms": 2000},
                  {"kind": "reload", "ms": 150_000}):
            assert c.post("/api/lead/event", headers=H, json=e).status_code == 200
        assert c.post("/api/lead/submit", headers=H, json={"step": 0}).json()["step"] == 1
        assert c.post("/api/lead/submit", headers=H, json={"step": 0}).json()["step"] == 1, "a second hand-in does nothing"
        row = db.one("SELECT * FROM leads WHERE token=?", api_lead._hash(H["X-Lead"]))
        assert json.loads(row["routes"]) == {"rw": "upper"}, "a full module 1 earns the harder module 2"

        qid = c.post("/api/lead/begin", headers=H).json()["module"]["questions"][0]["id"]
        assert qid.startswith("rw.m2u")
        db.run("UPDATE leads SET started='2020-01-01T00:00:00+00:00' WHERE id=?", row["id"])
        assert c.post("/api/lead/answer", headers=H, json={"question_id": qid, "answer": 0}).status_code == 409, "late answer"
        assert c.get("/api/lead/me", headers=H).json()["step"] == 2, "a module past its clock is handed in"
        for step in (2, 3):
            c.post("/api/lead/begin", headers=H)
            c.post("/api/lead/submit", headers=H, json={"step": step})
        done = c.get("/api/lead/me", headers=H).json()
        assert done["done"] and set(done["score"]) == {"total", "rw", "math"}, done

        assert c.get("/api/admin/leads").status_code in (403, 404)
        rows = [x for x in c.get("/api/admin/leads", headers=A).json()["rows"] if x["id"] == row["id"]]
        ig = rows[0]["integrity"]
        assert ig["flagged"] and "tried to paste" in ig["why"], rows
        assert ig["left_n"] == 2 and ig["left_ms"] == 154_000 and any(w.startswith("outside the test 2:34") for w in ig["why"]), ig
        d = c.get(f"/api/admin/leads/{row['id']}", headers=A).json()
        assert sum(q["correct"] for q in d["modules"][0]["questions"]) == 27 and len(d["events"]) == 4

        path = c.post(f"/api/admin/leads/{row['id']}/link", headers=A).json()["path"]
        assert c.get("/api/lead/me", headers=H).status_code == 401, "the old device is signed out"
        assert c.get("/api/lead/me", headers={"X-Lead": path.split("t=")[1]}).json()["done"]
        assert c.delete(f"/api/admin/leads/{row['id']}", headers=A).json() == {"ok": True}
        assert c.post("/api/lead/start", json={"name": "Again", "phone": local}).status_code == 200, "a deleted lead's phone is free"
        print("ok  leads: one sitting per phone, no keys, server clock, routes, score, flags, staff link and delete")
    finally:
        db.run("DELETE FROM leads WHERE name IN ('Check Lead', 'Again')")
        if was is None:
            os.environ.pop("SATF_ADMIN_TOKEN", None)
        else:
            os.environ["SATF_ADMIN_TOKEN"] = was


if __name__ == "__main__":
    from server.app import app
    db.init()
    with TestClient(app) as client:
        check(client)
