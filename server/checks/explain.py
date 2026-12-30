"""Explain (beta): the reply check, and who may ask. No model is called: a canned explanation goes in the cache.
Run with test_flow.py, or: SATF_DB=$PWD/server/xp.db SATF_EMAIL_ONLY=0 PYTHONPATH=. python3 server/checks/explain.py"""

from __future__ import annotations

import json
import os
import secrets
from unittest.mock import patch

from fastapi.testclient import TestClient
from satbank.registry import generate

from server import api_explain as ex, db


def check(c: TestClient) -> None:
    it = generate("circle.equal_area_square", 1)
    key = it.answer
    good = {"steps": [{"why": "Find the circle's area.", "work": "A=\\pi(18)^2=324\\pi",
                       "mark": {"do": "circle", "quote": "diameter of 36"}},
                      {"why": "The side is its square root.", "work": "s=\\sqrt{324\\pi}", "mark": {"do": "underline", "quote": "not in it"}}],
            "result": {"say": "So the perimeter is 72√π.", "work": "72\\sqrt{\\pi}", "choice": key},
            "traps": {"A": "used the radius", "B": "a note far too long to fit beside a choice", key: "the key"}}
    clean, bad = ex.check(it, good)
    assert not bad, bad
    assert clean["steps"][0]["mark"] == {"do": "circle", "quote": "diameter of 36"}
    assert "mark" not in clean["steps"][1], "a quote that is not in the question is dropped"
    assert clean["traps"] == {"A": "used the radius"}, clean["traps"]
    wrong = json.loads(json.dumps(good))
    wrong["result"]["choice"] = "A" if key != "A" else "B"
    wrong["steps"][0]["work"] = "\\tfrac12\\mathbb{R}"
    _, bad = ex.check(it, wrong)
    assert any("verified answer" in b for b in bad) and any("\\mathbb" in b for b in bad), bad
    spr = generate("nleq.integer_roots_constant", 1)                  # several right answers, "33, 37, ..."
    ok = {"steps": [{"why": "w", "work": "p+q=r"}], "result": {"say": "s", "work": "37", "choice": None}}
    assert not ex.check(spr, ok)[1]
    ok["result"]["work"] = "34"
    assert ex.check(spr, ok)[1]

    db.run("INSERT OR REPLACE INTO explains VALUES (?,?,?,?,?,?,?)", "circle.equal_area_square", 1,
           json.dumps(clean), "canned", 0, 0, ex._now())
    me = "a:xp" + secrets.token_hex(6)
    db.ensure_learner(me)
    hs = {"X-Learner": me}
    r = c.post("/api/explain", headers=hs, json={"template": "circle.equal_area_square", "seed": 1})
    assert r.status_code == 403, "not before this learner has answered it"
    assert c.post("/api/explain", headers=hs, json={"template": "rw_transitions.x", "seed": 1}).status_code in (400, 404)
    db.run("INSERT INTO attempts(learner,template,seed,topic,difficulty,fmt,correct,at) VALUES (?,?,?,?,?,?,?,?)",
           me, "circle.equal_area_square", 1, "area_and_volume", it.difficulty, it.fmt, 0, ex._now())
    r = c.post("/api/explain", headers=hs, json={"template": "circle.equal_area_square", "seed": 1})
    assert r.status_code == 200 and r.json()["result"]["choice"] == key, r.text
    # the bank has since put another question at this seed: its steps are not for the one that was answered
    copy = {"key": "circle.equal_area_square", "seed": 1, "stem": it.stem, "text": it.text, "choices": list(it.choices)}
    for was, want in ((copy, 200), ({**copy, "stem": "Reworded: " + it.stem}, 200), ({**copy, "stem": it.stem + " 7"}, 409),
                      ({**copy, "choices": copy["choices"][::-1]}, 409)):
        with patch("server.progress.served", return_value=was):
            assert c.post("/api/explain", headers=hs, json={"template": copy["key"], "seed": 1}).status_code == want
    if os.environ.get("SATF_EXPLAIN_DEMO") != "1":
        assert c.get("/api/explain/demo").status_code in (403, 404), "the demo is admin only unless switched on"
    print("ok  explain: reply check (key, LaTeX subset, quotes, notes, several grid-in answers); answered items only; demo admin only")


if __name__ == "__main__":
    from server.app import app
    db.init()
    ex.init()
    with TestClient(app) as client:
        check(client)
