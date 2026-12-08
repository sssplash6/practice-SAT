"""The admin pages' API: how the academy, each group and each student is doing, and the approved list.

Each route needs one right (rights.need: the owner token, sent as X-Admin, or a signed-in admin), shown here:
  students  GET  /api/admin/overview                  the platform over a date range (admin_stats.py)
  students  GET  /api/admin/students                  one row per student over a date range (admin_stats.py)
  students  GET  /api/admin/students/{ref}            everything about one student, grouped, and their range stats
  students  PUT  /api/admin/students/{ref}            rename, move to a group
  students  POST /api/admin/students/{ref}/signout    sign out every device of theirs
  students  GET  /api/admin/students/{ref}/pdf        their progress PDF
  students  GET  /api/admin/log                       the changes made here: each row only with its page's right
  tests     GET  /api/admin/tests                     every test sitting in a window, integrity first
  access    GET  /api/admin/access                    the approved list for email sign-in
  access    POST /api/admin/access                    add pasted addresses to it
  access    PUT  /api/admin/access                    edit one address
  access    POST /api/admin/access/group              move addresses to a group
  access    POST /api/admin/access/remove             take addresses that never signed in off the list
  (the Admins page's routes: api_admins.py; Reports: reports.py)
A student's group is the group of their address on the approved list. A student is addressed by `ref`, a
hash of the learner id, never the id: an `a:` id from before email sign-in is itself a sign-in credential.
Every write is kept in admin_log with who made it. Overview, the students table and the student page share
admin_stats.py's filters (range, group, subject, q, status); its router is included in this one.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from . import account, api_me, api_tests, db, deps, progress, rights, scoring
from .rights import need

router = APIRouter()
STUDENTS, TESTS_R, ACCESS = (Depends(need(r)) for r in ("students", "tests", "access"))

COUNTED = progress.COUNTED
TESTS = ("mock", "section", "module", "paper", "twin", "custom", "diagnostic", "shared")
SKIP = ("gone:", "sample:")
REF = re.compile(r"^[0-9a-f]{16}$")


def _minutes(ms) -> int:
    return round((ms or 0) / 60000)


def _ago(**kw) -> str:
    return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(**kw)).isoformat(timespec="seconds")


def ref(learner: str) -> str:
    return hashlib.sha256(learner.encode()).hexdigest()[:16]


def _learner(r: str):
    """The learner row behind a ref, or 404."""
    if REF.match(r or ""):
        lid = next((x["id"] for x in db.rows("SELECT id FROM learners") if ref(x["id"]) == r), None)
        if lid:
            return db.one("SELECT * FROM learners WHERE id=?", lid)
    raise HTTPException(404, "no such student")


PRIMARY = "ORDER BY u.verified DESC, u.created"     # a learner's own address: verified first, the oldest of those


def _emails() -> dict[str, str]:
    """Each learner's address, the one every admin view and the parent view show (detail() orders the same)."""
    out: dict[str, str] = {}
    for r in db.rows(f"SELECT u.learner, u.email FROM users u WHERE u.learner IS NOT NULL {PRIMARY}"):
        out.setdefault(r["learner"], r["email"])
    return out


def _groups() -> dict[str, str]:
    """Each learner's group: the approved list's group for their address, else for another address of theirs."""
    out: dict[str, str] = {}
    for r in db.rows("SELECT u.learner, a.grp FROM users u JOIN email_allow a ON a.email=lower(u.email)"
                     f" WHERE u.learner IS NOT NULL AND COALESCE(a.grp,'')<>'' {PRIMARY}"):
        out.setdefault(r["learner"], r["grp"])
    return out


def _week(x_tz: int = 0) -> tuple[str, str]:
    """This week and last, as every admin view counts them: from local midnight 6 days ago (today and the 6 days
    before it, the admin's days by X-Tz), and the 7 days before that. UTC stamps, compared with attempts.at."""
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=x_tz)).date()
    start = dt.datetime.combine(today - dt.timedelta(days=6), dt.time(), dt.timezone.utc) + dt.timedelta(minutes=x_tz)
    return start.isoformat(timespec="seconds"), (start - dt.timedelta(days=7)).isoformat(timespec="seconds")


def _log(request: Request, action: str, target: str = "", detail: str = "") -> None:
    db.run("INSERT INTO admin_log(at,ip,action,target,detail,who) VALUES (?,?,?,?,?,?)",
           deps.now(), account._ip(request), action, target[:200], detail[:500], rights.caller(request).by)


def _log_right(r) -> str:
    """The right a log row belongs to: who may read it."""
    if r["action"].startswith("admin "):
        return "admins"
    if r["action"].startswith("lead "):
        return "leads"
    if r["action"] in ("add", "edit", "remove") or (r["action"] == "group" and " address" in (r["target"] or "")):
        return "access"
    return "students"       # rename, a student's group, sign out


def log_rows(request: Request, limit: int, ip: bool = True) -> list[dict]:
    """The latest admin_log rows the caller may see: each only with the right of the page that made it; who made
    it and from where only for the owner and holders of admins (an admin's address opens their account)."""
    me = rights.caller(request)
    see_who = me.owner or "admins" in me.rights
    out = []
    for r in db.rows("SELECT at, ip, action, target, detail, who FROM admin_log ORDER BY id DESC LIMIT 2000"):
        if _log_right(r) not in me.rights:
            continue
        row = dict(r)
        if not (ip and see_who):
            row.pop("ip")
        if not see_who:
            row.pop("who")
        out.append(row)
        if len(out) >= max(1, min(limit, 500)):
            break
    return out


def _fuller(request: Request, learner: str) -> None:
    """A student account that is also an admin holding a right the caller lacks is the owner's (or a fuller
    admin's) to rename, regroup or sign out."""
    me = rights.caller(request)
    lack = set(rights.rights_of(learner)) - me.rights
    if not me.owner and lack:
        raise HTTPException(403, "This account is an admin with rights you don't hold, so only the owner can change it.")


def _group_names() -> list[str]:
    return [r["grp"] for r in db.rows("SELECT DISTINCT grp FROM email_allow WHERE COALESCE(grp,'')<>'' ORDER BY grp")]


@router.get("/api/admin/students/{r}", dependencies=[STUDENTS])
def student(r: str, rng: str | None = Query(None, alias="range"), subject: str = "", x_tz: int = Depends(deps.tz_of)) -> dict:
    """detail() and, under `stats`, the range's numbers (admin_stats.student_stats): the student page."""
    from . import admin_stats
    l = _learner(r)
    stats = admin_stats.student_stats(l["id"], rng, subject, x_tz)      # a bad range or subject is a 422 before any work
    out = detail(l, x_tz)
    learner = l["id"]
    out["profile"]["group"] = _groups().get(learner) or ""
    out["devices"] = [{"label": d["label"], "method": d["method"], "created": d["created"], "last_seen": d["last_seen"],
                       "shared": bool(d["session_only"]), "revoked": d["revoked"]}
                      for d in db.rows("SELECT label, method, created, last_seen, session_only, revoked FROM devices"
                                       " WHERE learner=? ORDER BY revoked IS NOT NULL, COALESCE(last_seen, created) DESC LIMIT 20", learner)]
    out["groups"] = _group_names()
    out["stats"] = stats
    return out


def detail(l, tz: int = 0) -> dict:
    """Everything about one learner row, grouped. The admin page shows it whole, the parent view a part.
    `tz` (X-Tz) makes last30 the reader's own days; the parent view keeps UTC days."""
    learner = l["id"]
    users = [dict(r) for r in db.rows(
        "SELECT email, verified, created, last_login FROM users WHERE learner=? ORDER BY verified DESC, created", learner)]
    plan = db.one("SELECT 1 FROM plans WHERE learner=? LIMIT 1", learner) if _has_table("plans") else None
    profile = {"ref": ref(l["id"]), "name": l["name"], "handle": l["handle"], "country": l["country"], "joined": l["created"],
               "email": users[0]["email"] if users else None, "email_verified": bool(users and users[0]["verified"]),
               "last_login": users[0]["last_login"] if users else None, "exam_date": l["exam_date"], "target": l["target"],
               "current": l["current"], "rw_target": l["rw_target"], "rw_now": l["rw_now"],
               "daily_minutes": l["minutes"], "has_plan": bool(plan or l["plan"]), "board": l["board"]}

    tot = db.one(f"SELECT COUNT(*) n, SUM(correct) rt, MIN(at) first, MAX(at) last, SUM(MIN(COALESCE(ms,0),600000)) ms,"
                 f" COUNT(DISTINCT substr(at,1,10)) days,"
                 f" SUM(difficulty='hard') hard, SUM(difficulty='hard' AND correct=1) hard_rt,"
                 f" SUM(guess) guesses, SUM(hints) hints FROM attempts WHERE learner=? AND {COUNTED}", learner)
    n = tot["n"] or 0
    activity = {"answers": n, "accuracy": round((tot["rt"] or 0) / n, 3) if n else None, "first": tot["first"], "last": tot["last"],
                "minutes": _minutes(tot["ms"]), "active_days": tot["days"] or 0,
                "hard_answers": tot["hard"] or 0, "hard_accuracy": round((tot["hard_rt"] or 0) / tot["hard"], 3) if tot["hard"] else None,
                "hints_used": tot["hints"] or 0}
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=tz)).date()
    by_day = {r["d"]: r for r in db.rows(
        f"SELECT date(at, ?) d, COUNT(*) n, SUM(correct) rt FROM attempts WHERE learner=? AND {COUNTED} AND at>=? GROUP BY d",
        f"{-tz:+d} minutes", learner, _ago(days=31))}
    last30 = []
    for i in range(30):
        d = (today - dt.timedelta(days=29 - i)).isoformat()
        r = by_day.get(d)
        last30.append({"day": d, "answers": r["n"] if r else 0, "right": (r["rt"] or 0) if r else 0})
    try:
        streak = progress.days(learner, 0, 8).get("streak")
    except Exception:
        streak = None
    activity["streak"] = streak

    # both subjects' skills, by their own names and domains (an R&W row never shows its slug)
    names = {slug: (t.name, t.domain, s) for s in ("rw", "math") for slug, t in progress.topics(s).items()}
    skills = []
    for r in db.rows(
            f"SELECT topic, COUNT(*) n, SUM(correct) rt, MAX(at) last, SUM(difficulty='hard') hard, SUM(difficulty='hard' AND correct=1) hrt,"
            f" AVG(NULLIF(ms,0)) ms FROM attempts WHERE learner=? AND {COUNTED} GROUP BY topic", learner):
        nm, dom, subject = names.get(r["topic"], (r["topic"], "", "rw" if r["topic"].startswith("rw") else "math"))
        skills.append({"topic": r["topic"], "name": nm, "domain": dom, "subject": subject, "answers": r["n"], "right": r["rt"] or 0,
                       "accuracy": round((r["rt"] or 0) / r["n"], 3),
                       "hard_accuracy": round((r["hrt"] or 0) / r["hard"], 3) if r["hard"] else None, "last": r["last"],
                       "seconds": round((r["ms"] or 0) / 1000) or None})
    skills.sort(key=lambda s: (s["subject"] != "rw", s["domain"], s["accuracy"]))     # R&W first, as on the test
    activity["subjects"] = {}
    for s in ("rw", "math"):
        mine = [x for x in skills if x["subject"] == s]
        n_s = sum(x["answers"] for x in mine)
        activity["subjects"][s] = {"answers": n_s, "accuracy": round(sum(x["right"] for x in mine) / n_s, 3) if n_s else None}

    sittings = []
    for r in db.rows(
            f"SELECT id, kind, subject, cfg, started, finished, result, route, number, qstate FROM sessions WHERE learner=? AND finished IS NOT NULL"
            f" AND abandoned IS NULL AND kind IN ({','.join('?' * len(TESTS))}) ORDER BY finished DESC LIMIT 25", learner, *TESTS):
        res = json.loads(r["result"] or "{}")
        est = res.get("estimate") if isinstance(res.get("estimate"), dict) else {}
        full = (json.loads(r["cfg"] or "{}") or {}).get("full") or {}
        mins = None
        try:
            mins = round((dt.datetime.fromisoformat(r["finished"]) - dt.datetime.fromisoformat(r["started"])).total_seconds() / 60)
        except Exception:
            pass
        sittings.append({"id": r["id"], "kind": r["kind"], "subject": r["subject"] or "math", "full": full.get("id") if isinstance(full, dict) else None,
                         "number": r["number"], "finished": r["finished"], "route": r["route"],
                         "right": res.get("right"), "asked": res.get("asked"), "low": est.get("low"), "high": est.get("high"),
                         "mid": est.get("mid"), "minutes": mins, "integrity": res.get("integrity") or api_tests.integrity_of(r)})
    sittings = _full_rows(sittings)
    practice = db.one("SELECT COUNT(*) n FROM sessions WHERE learner=? AND kind='drill' AND finished IS NOT NULL", learner)["n"]

    traps = db.rows("SELECT label, topic, hits, relapses, opened, closed FROM traps WHERE learner=? ORDER BY closed IS NOT NULL, hits DESC LIMIT 40", learner)
    open_ = [dict(t) for t in traps if t["closed"] is None]
    mistakes = {"open": len(open_), "fixed": sum(1 for t in traps if t["closed"] is not None),
                "top": [{"label": t["label"], "skill": names.get(t["topic"], (t["topic"],))[0], "hits": t["hits"]} for t in open_[:8]]}

    cont = db.rows("SELECT s.contest, s.points, s.finished, c.title, c.kind FROM sessions s LEFT JOIN contests c ON c.id=s.contest"
                   " WHERE s.learner=? AND s.contest IS NOT NULL AND s.finished IS NOT NULL ORDER BY s.finished DESC LIMIT 10", learner)
    compete = {"rating": round(l["rating"]) if l["rated"] else None, "rated_sittings": l["rated"] or 0,
               "contests_played": db.one("SELECT COUNT(*) n FROM sessions WHERE learner=? AND contest IS NOT NULL AND finished IS NOT NULL", learner)["n"],
               "daily_challenges": db.one("SELECT COUNT(*) n FROM sessions WHERE learner=? AND kind='challenge' AND finished IS NOT NULL", learner)["n"],
               "recent": [{"title": c["title"] or c["contest"], "kind": c["kind"], "points": c["points"], "at": c["finished"]} for c in cont]}

    today = dt.date.today().isoformat()
    w = db.one("SELECT COUNT(*) n, SUM(reps) reps, SUM(lapses) lapses, SUM(saved) saved, SUM(due<=?) due FROM word_state WHERE learner=?", today, learner)
    words = {"touched": w["n"] or 0, "reviews": w["reps"] or 0, "lapses": w["lapses"] or 0, "saved": w["saved"] or 0, "due_now": w["due"] or 0}

    badges = [dict(r) for r in db.rows("SELECT id, MAX(tier) tier FROM earned WHERE learner=? GROUP BY id", learner)]
    reports = [dict(r) for r in db.rows("SELECT title, kind, at FROM reports WHERE learner=? ORDER BY at DESC LIMIT 5", learner)]
    parents = [{"name": r["name"], "email": r["email"], "since": r["created"]} for r in db.rows(
        "SELECT g.created, l.name, (SELECT email FROM users WHERE learner=g.parent LIMIT 1) email"
        " FROM guardians g LEFT JOIN learners l ON l.id=g.parent WHERE g.student=? ORDER BY g.created", learner)]
    return {"profile": profile, "parents": parents, "scores": api_me.scores(learner), "activity": activity, "last30": last30,
            "skills": skills, "tests": {"practice_sets": practice, "sittings": sittings},
            "mistakes": mistakes, "compete": compete, "words": words, "badges": len(badges), "reports": reports}


def _full_rows(sittings: list[dict]) -> list[dict]:
    """A full SAT is two linked sittings (cfg.full.id, R&W then Math): one row with its total and both parts.
    A full SAT stopped after R&W stays an R&W section row."""
    parts: dict[str, list[dict]] = {}
    for s in sittings:
        if s["full"]:
            parts.setdefault(s["full"], []).append(s)
    out, done = [], set()
    for s in sittings:
        both = parts.get(s["full"]) if s["full"] else None
        if not both or len(both) < 2 or {x["subject"] for x in both} != {"rw", "math"}:
            out.append(s)
            continue
        if s["full"] in done:
            continue
        done.add(s["full"])
        rw, math = (next(x for x in both if x["subject"] == k) for k in ("rw", "math"))
        mids = [x["mid"] if x["mid"] is not None else (x["low"] + x["high"]) / 2 if x["low"] is not None else None for x in (rw, math)]
        total = scoring.total_band(*mids) if None not in mids else {}
        out.append({**s, "id": rw["id"], "kind": "full", "subject": "both",
                    "finished": max(rw["finished"], math["finished"]), "right": (rw["right"] or 0) + (math["right"] or 0),
                    "asked": (rw["asked"] or 0) + (math["asked"] or 0), "low": total.get("low"), "high": total.get("high"),
                    "mid": total.get("mid"), "minutes": (rw["minutes"] or 0) + (math["minutes"] or 0) or None,
                    "parts": [{k: x[k] for k in ("id", "subject", "low", "high", "right", "asked")} for x in (rw, math)],
                    "integrity": _ig_sum(rw.get("integrity"), math.get("integrity"))})
    return out


IG_COUNTS = ("away_n", "away_ms", "blur_n", "blur_ms", "copy_n", "paste_n", "fs_n", "left_n", "left_ms")


def _ig_sum(*parts) -> dict:
    """Both sections of a full SAT as one integrity record: counts and times added, reasons kept in order."""
    parts = [p for p in parts if p]
    out = {k: sum(p.get(k) or 0 for p in parts) for k in IG_COUNTS}
    out["why"] = list(dict.fromkeys(w for p in parts for w in p.get("why") or []))
    out["flagged"] = any(p.get("flagged") for p in parts)
    out["events"] = [e for p in parts for e in p.get("events") or []]
    return out


def _has_table(name: str) -> bool:
    return bool(db.one("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", name))


# ------------------------------------------------------------------ one student: changes

class StudentIn(BaseModel):
    name: str | None = Field(None, max_length=80)
    group: str | None = Field(None, max_length=80)


@router.put("/api/admin/students/{r}", dependencies=[STUDENTS])
def edit_student(r: str, body: StudentIn, request: Request, x_tz: int = Depends(deps.tz_of)) -> dict:
    """A new name (the one the student and the boards see) or group (kept on their address in the approved
    list, which is added for an address from before the list)."""
    l = _learner(r)
    _fuller(request, l["id"])
    who = l["name"] or ref(l["id"])
    if body.name is not None:
        name = " ".join(body.name.split())
        if not deps.NAME_OK.fullmatch(name) or len(name) > 40:
            raise HTTPException(422, "A name is letters and spaces, at most 40 characters.")
        if name != (l["name"] or ""):
            db.run("UPDATE learners SET name=?, updated=? WHERE id=?", name, deps.now(), l["id"])
            _log(request, "rename", who, name)
            who = name
    if body.group is not None:
        grp = " ".join(body.group.split())[:40]
        email = _emails().get(l["id"])
        if not email:
            raise HTTPException(422, "This student has no email address, and a group is kept on the address.")
        email = email.strip().lower()
        db.run("INSERT OR IGNORE INTO email_allow(email,name,grp,added) VALUES (?,?,?,?)", email, l["name"] or "", grp, deps.now())
        db.run("UPDATE email_allow SET grp=? WHERE email IN (SELECT lower(email) FROM users WHERE learner=?)", grp, l["id"])
        _log(request, "group", who, grp or "no group")
    return student(r, None, "", x_tz)


@router.post("/api/admin/students/{r}/signout", dependencies=[STUDENTS])
def sign_out(r: str, request: Request) -> dict:
    """Every device of theirs signed out, and a code from before email sign-in retired (as Settings' Sign out
    everywhere else does). Only with an address to sign back in with: without one the old code is the only key."""
    l = _learner(r)
    _fuller(request, l["id"])
    if not _emails().get(l["id"]):
        raise HTTPException(409, "This student has no email address to sign back in with.")
    n = db.run("UPDATE devices SET revoked=? WHERE learner=? AND revoked IS NULL", deps.now(), l["id"]).rowcount
    db.run("UPDATE learners SET swap_until=? WHERE id=?", deps.now(), l["id"])
    _log(request, "sign out", l["name"] or ref(l["id"]), f"{n} device{'' if n == 1 else 's'}")
    return {"devices": n}


@router.get("/api/admin/students/{r}/pdf", dependencies=[STUDENTS])
def student_pdf(r: str, lang: str = "en", x_tz: int = Depends(deps.tz_of)) -> Response:
    from . import progress_pdf
    if lang not in progress_pdf.LANGS:
        raise HTTPException(422, "lang is one of uz, en, ru")
    l = _learner(r)
    return Response(progress_pdf.build(l["id"], x_tz, lang), media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="progress.pdf"', "Cache-Control": "no-store"})


# ------------------------------------------------------------------ access (the approved list)

@router.get("/api/admin/access", dependencies=[ACCESS])
def access() -> dict:
    """Every approved address, newest first, and whether it has signed in yet (with the student it opens)."""
    joined = {r["e"]: r["learner"] for r in db.rows(
        "SELECT lower(email) e, learner FROM users WHERE email IS NOT NULL AND learner IS NOT NULL")}
    rows = [{"email": r["email"], "name": r["name"] or "", "group": r["grp"] or "", "added": r["added"],
             "joined": r["email"] in joined, "ref": ref(joined[r["email"]]) if r["email"] in joined else None}
            for r in db.rows("SELECT email, name, grp, added FROM email_allow ORDER BY added DESC, email")]
    return {"total": len(rows), "joined": sum(r["joined"] for r in rows), "rows": rows, "groups": _group_names()}


class AccessIn(BaseModel):
    text: str = Field(min_length=1, max_length=200_000)
    update: bool = False


_LETTER = re.compile(r"[^\W\d_]")


@router.post("/api/admin/access", dependencies=[ACCESS])
def give_access(body: AccessIn, request: Request) -> dict:
    """A pasted roster, one person a line: an address, optionally with a name and a group, split by
    commas, semicolons or tabs (a spreadsheet or document table pastes tabs, often with a row number
    and a phone too: the address is the part with an @, the name and group the first parts with
    letters). New addresses are added; listed ones keep their row unless `update`, which fills in the
    name and group given (an empty part leaves that one as it was)."""
    out: dict[str, list[str]] = {"added": [], "already": [], "invalid": []}
    for line in body.text.splitlines():
        parts = [p.strip() for p in re.split(r"[\t,;]", line) if p.strip()]
        if not parts:
            continue
        email = next((p for p in parts if "@" in p), parts[0])
        words = [p for p in parts if p is not email and _LETTER.search(p)]
        got = account.allow(email, *(words + ["", ""])[:2], update=body.update)
        out[got].append(email.strip().lower().rstrip(".") if got != "invalid" else line.strip())
    if out["added"] or (body.update and out["already"]):
        _log(request, "add", f"{len(out['added'])} added", ", ".join(out["added"][:20])
             + (f"; {len(out['already'])} updated" if body.update and out["already"] else ""))
    return {**out, "updated": body.update, "total": db.one("SELECT COUNT(*) n FROM email_allow")["n"]}


class AccessEdit(BaseModel):
    email: str = Field(max_length=200)
    new_email: str | None = Field(None, max_length=200)
    name: str | None = Field(None, max_length=80)        # None keeps what is there
    group: str | None = Field(None, max_length=80)


def _joined(email: str) -> bool:
    return bool(db.one("SELECT 1 FROM users WHERE lower(email)=? AND learner IS NOT NULL", email))


@router.put("/api/admin/access", dependencies=[ACCESS])
def edit_access(body: AccessEdit, request: Request) -> dict:
    """One address: its name and group, and (while nobody has signed in with it) the address itself, for a typo."""
    email = body.email.strip().lower()
    row = db.one("SELECT * FROM email_allow WHERE email=?", email)
    if row is None:
        raise HTTPException(404, "That address is not on the list.")
    keep = lambda v, old: (old or "") if v is None else " ".join(v.split())[:40]
    name, grp = keep(body.name, row["name"]), keep(body.group, row["grp"])
    new = (body.new_email or email).strip().lower().rstrip(".")
    if new != email:
        if not account.EMAIL_SHAPE.match(new):
            raise HTTPException(422, "That is not an email address.")
        if _joined(email):
            raise HTTPException(409, "Someone has signed in with this address, so it stays as it is.")
        if db.one("SELECT 1 FROM email_allow WHERE email=?", new):
            raise HTTPException(409, "That address is on the list already.")
        if _joined(new):
            raise HTTPException(409, "Another student signs in with that address.")
    db.run("UPDATE email_allow SET email=?, name=?, grp=? WHERE email=?", new, name, grp, email)
    changes = [f"{k} {a or '-'} -> {b or '-'}" for k, a, b in (("email", email, new), ("name", row["name"] or "", name),
                                                               ("group", row["grp"] or "", grp)) if (a or "") != b]
    if changes:
        _log(request, "edit", email, "; ".join(changes))
    return {"email": new, "name": name, "group": grp}


class Emails(BaseModel):
    emails: list[str] = Field(min_length=1, max_length=5000)
    group: str = Field("", max_length=80)


@router.post("/api/admin/access/group", dependencies=[ACCESS])
def group_access(body: Emails, request: Request) -> dict:
    grp = " ".join(body.group.split())[:40]
    emails = sorted({e.strip().lower() for e in body.emails})
    n = sum(db.run("UPDATE email_allow SET grp=? WHERE email=?", grp, e).rowcount for e in emails)
    _log(request, "group", f"{n} address{'' if n == 1 else 'es'}", f"to {grp or 'no group'}: {', '.join(emails[:20])}")
    return {"updated": n, "group": grp}


@router.post("/api/admin/access/remove", dependencies=[ACCESS])
def remove_access(body: Emails, request: Request) -> dict:
    """Off the list, for an address nobody has signed in with (a typo, a student who never came). One that
    has been used is kept: the account behind it opens with or without the list, and its group lives there."""
    removed, kept = [], []
    for e in sorted({e.strip().lower() for e in body.emails}):
        if _joined(e):
            kept.append(e)
        elif db.run("DELETE FROM email_allow WHERE email=?", e).rowcount:
            removed.append(e)
    if removed:
        _log(request, "remove", f"{len(removed)} address{'' if len(removed) == 1 else 'es'}", ", ".join(removed[:20]))
    return {"removed": removed, "kept": kept}


@router.get("/api/admin/log", dependencies=[STUDENTS])
def admin_log(request: Request, limit: int = 100) -> dict:
    return {"rows": log_rows(request, limit)}


# ------------------------------------------------------------------ tests and integrity (proctoring)

@router.get("/api/admin/tests", dependencies=[TESTS_R])
def tests(hours: int = 24) -> dict:
    """Every test sitting started in the last `hours` (live ones too), with who sat it, where it stands and
    its integrity: flagged first, then the most time outside the test. A teacher's view during a mock."""
    since = _ago(hours=max(1, min(hours, 24 * 30)))
    names = {r["id"]: r["name"] for r in db.rows("SELECT id, name FROM learners")}
    emails, groups = _emails(), _groups()
    rows = []
    for r in db.rows(f"SELECT * FROM sessions WHERE started>=? AND kind IN ({','.join('?' * len(TESTS))})"
                     " AND learner IS NOT NULL ORDER BY started DESC LIMIT 1000", since, *TESTS):
        if (r["learner"] or "").startswith(SKIP):
            continue
        res = json.loads(r["result"] or "{}") if r["finished"] else {}
        cfg = json.loads(r["cfg"] or "{}") or {}
        est = res.get("estimate") if isinstance(res.get("estimate"), dict) else {}
        status = ("discarded" if r["abandoned"] else "finished" if r["finished"]
                  else f"module {r['module'] or 1}" if r["module_started"] else "not begun")
        full = cfg.get("full") if isinstance(cfg.get("full"), dict) else {}
        rows.append({"id": r["id"], "ref": ref(r["learner"]), "name": names.get(r["learner"]) or "",
                     "email": emails.get(r["learner"]) or "", "group": groups.get(r["learner"]) or "",
                     "kind": api_tests.kind_label(r), "subject": r["subject"] or "math",
                     "full": full.get("number") if full else None, "started": r["started"], "finished": r["finished"],
                     "status": status, "right": res.get("right"), "asked": res.get("asked"),
                     "low": est.get("low"), "high": est.get("high"),
                     "integrity": res.get("integrity") or api_tests.integrity_of(r)})
    rows.sort(key=lambda x: (not x["integrity"]["flagged"], -x["integrity"]["left_ms"], -(dt.datetime.fromisoformat(x["started"]).timestamp())))
    return {"hours": hours, "rows": rows, "flagged": sum(x["integrity"]["flagged"] for x in rows),
            "live": sum(x["status"].startswith("module") for x in rows), "groups": _group_names()}


# Overview and the students table (admin_stats.py), under this router's guard as well as their own
from . import admin_stats as _stats  # noqa: E402

router.include_router(_stats.router)
from . import api_admins as _admins  # noqa: E402

router.include_router(_admins.router)
