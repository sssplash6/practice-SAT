"""The mock-test portal for new leads (/mock/, admin /admin/leads/).

One fixed full SAT (tools/build_lead_test.py -> server/lead_test.json), sat by everyone the
same way: Reading and Writing module 1, the module 2 it earns, a break, then Math the same.
A lead is never a learner: their own table, their own bearer token (X-Lead), so nothing here
reaches estimates, plans, the student admin pages, exports or the daily mail.

The server owns the clock. A module's questions leave only at its Begin (public fields, never
the key); answers after its deadline are refused; a module past its deadline is handed in on
the next request that touches it. The runner's integrity events (another window, a hidden tab,
fullscreen exits, copy and paste tries) are kept per lead and flagged with the Tests page's
thresholds. Flags inform staff; they never void a sitting.
"""
from __future__ import annotations

import datetime as dt
import functools
import hashlib
import json
import pathlib
import re
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field

from . import account, db, scoring
from .api_tests import AWAY_MAX_MS, IG_LEAVES, _checked_answer, public
from .deps import now

router = APIRouter()
try:
    from .rights import need
    LEADS = Depends(need("leads"))
except ImportError:         # ponytail: prod before the admin-rights deploy has the owner token only; drop with it
    from .reports import admin
    LEADS = Depends(admin)
TEST_PATH = pathlib.Path(__file__).resolve().parent / "lead_test.json"
SHOW_SCORE = True           # the lead sees their score at the end; False: only "we will be in touch"
GRACE_S = 10                # network slack after the clock hits 0
MAX_EVENTS = 300
STEPS = ((0, 1), (0, 2), (1, 1), (1, 2))      # (section, module) in the order they are sat
KINDS = ("blur", "hidden", "fullscreen", "copy", "paste", "reload")
REOPEN_MS = 10_000          # a page reopened after longer than this counts as leaving the test
SUBJECT_NAME = {"rw": "Reading and Writing", "math": "Math"}


@functools.cache
def test() -> dict:
    t = json.loads(TEST_PATH.read_text())
    for s in t["sections"]:          # ids carry their section: rw.m1q01, math.m2uq05
        for k in ("module1", "module2_upper", "module2_lower"):
            s[k] = [{**q, "id": f"{s['subject']}.{q['id']}"} for q in s[k]]
    return t


def _routes(row) -> dict:
    return json.loads(row["routes"] or "{}")


def questions(row, step: int) -> list[dict]:
    sec, mod = STEPS[step]
    s = test()["sections"][sec]
    return s["module1"] if mod == 1 else s["module2_" + _routes(row).get(s["subject"], "lower")]


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _ip(request: Request) -> str:
    # behind Caddy (header_up X-Forwarded-For {client_ip}); uvicorn alone sees 127.0.0.1
    fwd = request.headers.get("x-forwarded-for", "").split(",")[0].strip()
    return fwd[:64] or account._ip(request)


def _deadline(row) -> dt.datetime | None:
    if not row["started"] or row["step"] >= len(STEPS):
        return None
    secs = test()["sections"][STEPS[row["step"]][0]]["seconds"]
    return dt.datetime.fromisoformat(row["started"]) + dt.timedelta(seconds=secs)


def _left(row) -> float:
    d = _deadline(row)
    return (d - dt.datetime.now(dt.timezone.utc)).total_seconds() if d else 0.0


def _section_score(row, answers: dict, sec: int, route: str) -> dict:
    s = test()["sections"][sec]
    qs = s["module1"] + s["module2_" + route]
    res = scoring.score(qs, answers)
    band = scoring.section_score(res, route, s["subject"])
    return {"low": band["low"], "high": band["high"], "mid": band["mid"], "route": route,
            "right": res["right"], "asked": res["asked"],
            "domains": [{"domain": d["domain"], "right": d["right"], "asked": d["asked"]} for d in res["domains"]]}


def hand_in(lead_id: str, step: int) -> None:
    """Hand in module `step`; a second call for the same step does nothing."""
    with db.transaction() as c:
        row = c.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
        if row is None or row["step"] != step or not row["started"]:
            return
        answers = json.loads(row["answers"] or "{}")
        routes, score = _routes(row), json.loads(row["score"] or "{}")
        sec, mod = STEPS[step]
        subject = test()["sections"][sec]["subject"]
        if mod == 1:
            m1 = questions(row, step)
            right = sum(scoring.is_correct(q, answers.get(q["id"])) for q in m1)
            routes[subject] = scoring.route_after(right, len(m1))
        else:
            score[subject] = _section_score(row, answers, sec, routes[subject])
            if "rw" in score and "math" in score:
                score["total"] = scoring.total_band(score["rw"]["mid"], score["math"]["mid"])
        done = step + 1 >= len(STEPS)
        c.execute("UPDATE leads SET step=?, started=NULL, handed=?, routes=?, score=?, finished=? WHERE id=?",
                  (step + 1, now(), json.dumps(routes), json.dumps(score), now() if done else None, lead_id))


def settle(row):
    """The row, with a module whose clock ran out (plus grace) handed in."""
    if row["started"] and _left(row) < -GRACE_S:
        hand_in(row["id"], row["step"])
        row = db.one("SELECT * FROM leads WHERE id=?", row["id"])
    return row


def lead_of(x_lead: str | None = Header(default=None)):
    row = db.one("SELECT * FROM leads WHERE token=?", _hash(x_lead)) if x_lead and len(x_lead) < 100 else None
    if row is None:
        raise HTTPException(401, "not signed up")
    return settle(row)


# ------------------------------------------------------------------ the lead's side

class Start(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    phone: str = Field(min_length=7, max_length=24)
    email: str = Field(default="", max_length=120)
    grade: str = Field(default="", max_length=40)


def phone_of(text: str) -> str:
    """Digits only, Uzbek numbers given without the country code get it: 90 123 45 67 -> 998901234567."""
    d = re.sub(r"\D", "", text)
    if len(d) == 9:
        d = "998" + d
    if not 10 <= len(d) <= 15:
        raise HTTPException(422, "Enter a phone number with its code, like +998 90 123 45 67.")
    return d


@router.post("/api/lead/start")
def start(body: Start, request: Request) -> dict:
    name = " ".join(body.name.split())
    email = body.email.strip().lower()
    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(422, "That email doesn't look right.")
    phone = phone_of(body.phone)
    ip = _ip(request)
    account._limit("lead-start", ip, 60, 3600)      # a classroom on one Wi-Fi signs up together
    token = secrets.token_urlsafe(24)
    lid = "L" + secrets.token_hex(5)
    try:
        db.run("INSERT INTO leads(id,token,name,phone,email,grade,ip,ua,created) VALUES (?,?,?,?,?,?,?,?,?)",
               lid, _hash(token), name, phone, email or None, " ".join(body.grade.split()) or None, ip,
               request.headers.get("user-agent", "")[:300], now())
    except db.sqlite3.IntegrityError:
        raise HTTPException(409, "This phone number has already been used for the mock test. "
                                 "If that was you on another device, ask us for a link to continue.")
    return {"token": token}


def view(row) -> dict:
    """What the page needs: the plan, where the lead is, and the running module's questions."""
    t = test()
    out = {"name": row["name"], "step": row["step"], "break_s": t["break_s"],
           "steps": [{"subject": t["sections"][s]["subject"], "module": m,
                      "n": len(t["sections"][s]["module1"]), "seconds": t["sections"][s]["seconds"]} for s, m in STEPS]}
    if row["step"] >= len(STEPS):
        out["done"] = True
        sc = json.loads(row["score"] or "{}")
        if SHOW_SCORE and "total" in sc:
            out["score"] = {k: {"low": sc[k]["low"], "high": sc[k]["high"]} for k in ("total", "rw", "math")}
        return out
    if row["step"] == 2 and row["handed"] and not row["started"]:
        gone = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(row["handed"])).total_seconds()
        out["break_left"] = max(0, int(t["break_s"] - gone))
    if row["started"]:
        answers = json.loads(row["answers"] or "{}")
        qs = questions(row, row["step"])
        out["module"] = {"left": max(0.0, round(_left(row), 1)),
                         "questions": [public(q) for q in qs],
                         "answers": {q["id"]: answers[q["id"]] for q in qs if q["id"] in answers}}
    return out


@router.get("/api/lead/me")
def me(row=Depends(lead_of)) -> dict:
    return view(row)


@router.post("/api/lead/begin")
def begin(row=Depends(lead_of)) -> dict:
    if row["step"] < len(STEPS) and not row["started"]:
        db.run("UPDATE leads SET started=? WHERE id=? AND step=? AND started IS NULL", now(), row["id"], row["step"])
        row = db.one("SELECT * FROM leads WHERE id=?", row["id"])
    return view(row)


class AnswerIn(BaseModel):
    question_id: str = Field(pattern=r"^(rw|math)\.m[0-9a-z]{1,8}$")
    answer: int | str | None = None


@router.post("/api/lead/answer")
def answer(body: AnswerIn, row=Depends(lead_of)) -> dict:
    if not row["started"] or _left(row) < -GRACE_S:
        raise HTTPException(409, "time is up")
    q = next((q for q in questions(row, row["step"]) if q["id"] == body.question_id), None)
    if q is None:
        raise HTTPException(409, "not in this module")
    value = _checked_answer(q, body.answer)
    path = f'$."{q["id"]}"'
    if value is None:
        db.run("UPDATE leads SET answers=json_remove(answers, ?) WHERE id=? AND step=?", path, row["id"], row["step"])
    else:
        db.run("UPDATE leads SET answers=json_set(answers, ?, ?) WHERE id=? AND step=?", path, value, row["id"], row["step"])
    return {"ok": True}


class EventIn(BaseModel):
    kind: str = Field(max_length=12)
    ms: int = Field(default=0, ge=0, le=36_000_000)
    q: str = Field(default="", max_length=32)


@router.post("/api/lead/event")
def event(body: EventIn, row=Depends(lead_of)) -> dict:
    if body.kind not in KINDS:
        raise HTTPException(422, "unknown event")
    e = {"kind": body.kind, "ms": body.ms, "m": row["step"], "q": body.q, "at": now()}
    db.run("UPDATE leads SET events=json_insert(events, '$[#]', json(?)) WHERE id=? AND json_array_length(events) < ?",
           json.dumps(e), row["id"], MAX_EVENTS)
    return {"ok": True}


class Submit(BaseModel):
    step: int = Field(ge=0, lt=len(STEPS))


@router.post("/api/lead/submit")
def submit(body: Submit, row=Depends(lead_of)) -> dict:
    hand_in(row["id"], body.step)
    return view(db.one("SELECT * FROM leads WHERE id=?", row["id"]))


# ------------------------------------------------------------------ staff (the Leads right)

def integrity(events: list[dict]) -> dict:
    """The Tests page's rule (api_tests.integrity_of): over 2 minutes outside, 3 leaves, or any copy or paste."""
    # a reopened page carries the gap since this device last had the module open (Leave, a closed tab); a quick refresh is not leaving
    left = [e for e in events if e["kind"] in ("blur", "hidden") or (e["kind"] == "reload" and e["ms"] >= REOPEN_MS)]
    out = {"left_n": len(left), "left_ms": sum(e["ms"] for e in left),
           **{f"{k}_n": sum(e["kind"] == k for e in events) for k in ("copy", "paste", "fullscreen", "reload")}}
    why = []
    if out["left_ms"] > AWAY_MAX_MS:
        why.append(f"outside the test {out['left_ms'] // 60000}:{out['left_ms'] // 1000 % 60:02d}")
    if out["left_n"] >= IG_LEAVES:
        why.append(f"left the test {out['left_n']} times")
    for k in ("copy", "paste"):
        if out[f"{k}_n"]:
            why.append(f"tried to {k}" + (f" {out[f'{k}_n']} times" if out[f"{k}_n"] > 1 else ""))
    out["flagged"], out["why"] = bool(why), why
    return out


def status(row) -> str:
    if row["finished"]:
        return "finished"
    if row["step"] == 0 and not row["started"]:
        return "signed up"
    sec, mod = STEPS[min(row["step"], len(STEPS) - 1)]
    where = f"{'R&W' if sec == 0 else 'Math'} module {mod}"
    return f"in {where}" if row["started"] else f"before {where}"


def summary(row) -> dict:
    events = json.loads(row["events"] or "[]")
    return {"id": row["id"], "name": row["name"], "phone": row["phone"], "email": row["email"], "grade": row["grade"],
            "created": row["created"], "finished": row["finished"], "status": status(row), "step": row["step"],
            "live": bool(row["started"]), "routes": _routes(row), "score": json.loads(row["score"] or "{}"),
            "integrity": integrity(events)}


@router.get("/api/admin/leads", dependencies=[LEADS])
def admin_list(days: int = 30) -> dict:
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=max(1, min(days, 3650)))).isoformat(timespec="seconds")
    rows = [summary(settle(r)) for r in db.rows("SELECT * FROM leads WHERE created>=? ORDER BY created DESC", since)]
    return {"rows": rows, "built": test()["built"]}


@router.get("/api/admin/leads/{lid}", dependencies=[LEADS])
def admin_detail(lid: str) -> dict:
    row = db.one("SELECT * FROM leads WHERE id=?", lid)
    if row is None:
        raise HTTPException(404, "no such lead")
    row = settle(row)
    answers, events = json.loads(row["answers"] or "{}"), json.loads(row["events"] or "[]")
    modules = []
    for step in range(min(row["step"] + (1 if row["started"] else 0), len(STEPS))):
        sec, mod = STEPS[step]
        subject = test()["sections"][sec]["subject"]
        qs = questions(row, step)
        modules.append({"title": f"{SUBJECT_NAME[subject]} · Module {mod}" + (f" ({_routes(row).get(subject)})" if mod == 2 else ""),
                        "questions": [{"n": i, "domain": q["domain"], "skill": q.get("topic_name"), "difficulty": q["difficulty"],
                                       "given": answers.get(q["id"]), "key": q["answer"],
                                       "correct": scoring.is_correct(q, answers.get(q["id"]))} for i, q in enumerate(qs, 1)]})
    return {**summary(row), "ip": row["ip"], "ua": row["ua"], "events": events, "modules": modules}


@router.post("/api/admin/leads/{lid}/link", dependencies=[LEADS])
def admin_link(lid: str, request: Request) -> dict:
    """A fresh link that opens this lead's test on another device (the old device is signed out)."""
    token = secrets.token_urlsafe(24)
    if not db.run("UPDATE leads SET token=? WHERE id=?", _hash(token), lid).rowcount:
        raise HTTPException(404, "no such lead")
    _log(request, "lead link", lid)
    return {"path": f"/mock/?t={token}"}


@router.delete("/api/admin/leads/{lid}", dependencies=[LEADS])
def admin_delete(lid: str, request: Request) -> dict:
    """Remove a lead and their answers; their phone number may sit the test again."""
    row = db.one("SELECT name, phone FROM leads WHERE id=?", lid)
    if row is None:
        raise HTTPException(404, "no such lead")
    db.run("DELETE FROM leads WHERE id=?", lid)
    _log(request, "lead delete", lid, f"{row['name']} {row['phone']}")
    return {"ok": True}


def _log(request: Request, action: str, target: str, detail: str = "") -> None:
    from .api_admin import _log as log
    log(request, action, target, detail)
