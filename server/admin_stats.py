"""The admin pages' numbers: Overview, the students table and the student page, every one filtered the same way.

  GET /api/admin/overview      the platform, or a slice of it, over a date range
  GET /api/admin/overview/skills   its second half (weakest skills, domains, traps, reported questions),
                               fetched beside it so each request stays quick
  GET /api/admin/students      one row per student over a date range, with risk flags
  (the student page: api_admin.student adds student_stats() for one student)
Both need the students right (rights.need, on this router); students only by ref.

The filters, one query string everywhere (each page keeps it in its address, so a view can be shared):
  range    today | a number of days (7, 30, 90) | FROM..TO (YYYY-MM-DD, either end may be empty); 30 by default,
           at most 366 days, never past today
  group    a group's name, '-' for students without one, empty for all
  subject  math | rw | empty for both: answers, time, accuracy, skills, traps, tests and scores of that subject
  q        part of a name, email or handle
  status   active (answered in the last 7 days) | quiet (answered before, not in 7 days) | not_started |
           risk (any risk below) | falling | plan | flagged (that one risk)
Days are the admin's own (X-Tz). The previous period is the same number of days just before the range.

What the numbers are:
  time       time answering questions: attempts.ms, each answer capped at 10 minutes (nothing else is recorded)
  accuracy   right / answered over COUNTED answers (progress.COUNTED: no repeats, disputes or voids)
  active     answered at least one question that day / in that period
  score now  estimate.current's rule (api_me.scores), computed for everyone from one read of the scored sittings
  change     score now minus the first scored sitting or logged score in that subject (two or more needed)
  plan       of the active plan's practice and test days in the range up to today: the share where answering
             time, in whole minutes, reached 80% of the planned minutes (plan._summary's done rule; overrides
             respected). The plan page counts the day from progress.days, which also holds repeats and word
             reviews, so a day near the line can read partial here and done there
  risks      inactive (no answer in 7+ days), falling (latest score 40+ under the one before, either subject),
             plan (under 50% kept, 4+ planned days so far), flagged (a flagged test sitting in the range)

Cost (SQLite, 4 workers): answers are read one local day at a time over the covering index attempts_stats
(at first, so each day is a short range and its GROUP BY sorts a few thousand rows, not the whole range); a
finished day's rows stay in memory 10 minutes per worker and today's 30 seconds, so a changed filter
re-slices in Python. Wrong answers come from the partial index attempts_miss. Nothing runs once per student.
"""

from __future__ import annotations

import datetime as dt
import json
import time
from dataclasses import dataclass, field
from functools import lru_cache

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from . import api_tests, db, deps, estimate, progress, scoring
from .rights import need

router = APIRouter(dependencies=[Depends(need("students"))])

COUNTED = progress.COUNTED
MS = "MIN(COALESCE(ms,0),600000)"          # an answer counts at most 10 minutes (the admin convention)
RW = "(topic>='rw' AND topic<'rx')"        # an R&W skill's slug starts rw (attempts_stats covers topic)
TESTS = ("mock", "section", "module", "paper", "twin", "custom", "diagnostic", "shared")
SKIP = ("gone:", "sample:")
MAX_DAYS = 366
WEEKLY_PAST = 92                           # a longer range draws a bar a week, not a day
FALL = 40                                  # points under the sitting before that call a score falling
PLAN_LOW, PLAN_MIN_DAYS = 0.5, 4
STATUSES = ("active", "quiet", "not_started", "risk", "falling", "plan", "flagged")
RISKS = ("inactive", "falling", "plan", "flagged")
SUBJECTS = ("math", "rw")


def _is_rw(topic: str) -> bool:
    return topic.startswith("rw")


def _subj_ok(topic: str, subject: str) -> bool:
    return not subject or _is_rw(topic) == (subject == "rw")


def _subj_sql(subject: str) -> str:
    return "" if not subject else f" AND {RW}" if subject == "rw" else f" AND NOT {RW}"


# ------------------------------------------------------------------ the filters

@dataclass
class Window:
    days: list[str]                 # the admin's local days, oldest first
    start: str                      # UTC stamps, compared with attempts.at
    end: str
    prev_start: str
    prev_days: list[str]
    tz: int
    today: str
    key: str
    day_bounds: list[tuple[str, str, str]] = field(default_factory=list)       # (day, start, end)
    prev_bounds: list[tuple[str, str, str]] = field(default_factory=list)


def _midnight(d: dt.date, tz: int) -> dt.datetime:
    return dt.datetime.combine(d, dt.time(), dt.timezone.utc) + dt.timedelta(minutes=tz)


def _stamp(t: dt.datetime) -> str:
    return t.isoformat(timespec="seconds")


def window(rng: str | None, tz: int) -> Window:
    """A range as the pages send it (UI.filterBar's date values, plus a plain number of days)."""
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=tz)).date()
    rng = (rng or "30").strip()
    try:
        if rng == "today":
            first = last = today
        elif rng.isdigit():
            last, first = today, today - dt.timedelta(days=max(1, min(int(rng), MAX_DAYS)) - 1)
        elif ".." in rng:
            a, b = (x.strip() for x in rng.split("..", 1))
            last = min(dt.date.fromisoformat(b), today) if b else today
            first = min(dt.date.fromisoformat(a), today) if a else last - dt.timedelta(days=29)
            if first > last:
                first, last = last, first
            first = max(first, last - dt.timedelta(days=MAX_DAYS - 1))
        else:
            raise ValueError(rng)
    except ValueError:
        raise HTTPException(422, "range is today, a number of days, or FROM..TO (YYYY-MM-DD)")
    n = (last - first).days + 1
    days = [(first + dt.timedelta(days=i)) for i in range(n)]
    prev = [(first - dt.timedelta(days=n - i)) for i in range(n)]
    bounds = lambda ds: [(d.isoformat(), _stamp(_midnight(d, tz)), _stamp(_midnight(d + dt.timedelta(days=1), tz))) for d in ds]
    w = Window([d.isoformat() for d in days], _stamp(_midnight(first, tz)), _stamp(_midnight(last + dt.timedelta(days=1), tz)),
               _stamp(_midnight(prev[0], tz)), [d.isoformat() for d in prev], tz, today.isoformat(), rng)
    w.day_bounds, w.prev_bounds = bounds(days), bounds(prev)
    return w


def _subject(subject: str | None) -> str:
    s = (subject or "").strip().lower()
    if s in ("", "both", "all"):
        return ""
    if s not in SUBJECTS:
        raise HTTPException(422, "subject is math, rw or empty for both")
    return s


# ------------------------------------------------------------------ answers, a day at a time

_DAYS: dict[tuple[str, str, bool], tuple[float, tuple]] = {}
LIVE_TTL, PAST_TTL = 30, 600


def _keep(key: tuple, value, b: str):
    now = time.monotonic()
    if len(_DAYS) > 1500:
        for k in [k for k, v in list(_DAYS.items()) if v[0] <= now] or list(_DAYS)[:500]:
            _DAYS.pop(k, None)
    _DAYS[key] = (now + (LIVE_TTL if b > deps.now() else PAST_TTL), value)
    return value


def _day_rows(a: str, b: str, skills: bool = False) -> tuple[dict, list]:
    """Answers stamped in [a, b), one short range of attempts_stats: per learner [math answers, right, ms,
    R&W answers, right, ms], and with `skills` also (learner, topic, answers, right). Without skills the read
    groups by learner alone (a third of the rows); a day read with skills serves both."""
    now = time.monotonic()
    for k in ((a, b, True),) if skills else ((a, b, True), (a, b, False)):
        hit = _DAYS.get(k)
        if hit and hit[0] > now:
            return hit[1]
    per: dict[str, list] = {}
    topics = []
    if not skills:
        for lid, n, rt, ms, nr, rtr, msr in db.rows(
                f"SELECT learner, COUNT(*), SUM(correct), SUM({MS}), SUM({RW}), SUM(correct*{RW}), SUM({MS}*{RW}) FROM attempts"
                f" WHERE at>=? AND at<? AND {COUNTED} GROUP BY learner", a, b):
            per[lid] = [n - nr, (rt or 0) - (rtr or 0), (ms or 0) - (msr or 0), nr, rtr or 0, msr or 0]
        return _keep((a, b, False), (per, topics), b)
    for lid, topic, n, rt, ms in db.rows(
            f"SELECT learner, topic, COUNT(*), SUM(correct), SUM({MS}) FROM attempts"
            f" WHERE at>=? AND at<? AND {COUNTED} GROUP BY learner, topic", a, b):
        x = per.get(lid)
        if x is None:
            x = per[lid] = [0, 0, 0, 0, 0, 0]
        k = 3 if topic.startswith("rw") else 0
        x[k] += n
        x[k + 1] += rt or 0
        x[k + 2] += ms or 0
        topics.append((lid, topic, n, rt or 0))
    return _keep((a, b, True), (per, topics), b)


def _facts(bounds, ids: set[str], subject: str, skills: bool = False) -> dict:
    """Every answer in the range for the students in `ids`, rolled up: per day [answers, right, ms, who, math
    answers, R&W answers], per student [answers, right, ms, days], per student per day (ms, every subject: a
    plan day counts all of it), and with `skills` per skill [answers, right, who]."""
    lo, hi = (0, 6) if not subject else (3, 6) if subject == "rw" else (0, 3)
    per_day, per_student, student_day, per_topic = {}, {}, {}, {}
    for d, a, b in bounds:
        per, topics = _day_rows(a, b, skills)
        n = rt = ms = nm = nr = 0
        who = set()
        for lid, x in per.items():
            if lid not in ids:
                continue
            student_day.setdefault(lid, {})[d] = x[2] + x[5]
            dn = sum(x[lo:hi:3])
            if not dn:
                continue
            drt, dms = sum(x[lo + 1:hi:3]), sum(x[lo + 2:hi:3])
            n += dn
            rt += drt
            ms += dms
            nm += x[0] if lo == 0 else 0
            nr += x[3] if hi == 6 else 0
            who.add(lid)
            s = per_student.get(lid)
            if s is None:
                s = per_student[lid] = [0, 0, 0, 0]
            s[0] += dn
            s[1] += drt
            s[2] += dms
            s[3] += 1
        per_day[d] = [n, rt, ms, who, nm, nr]
        if skills:
            for lid, topic, tn, trt in topics:
                if lid in ids and _subj_ok(topic, subject):
                    t = per_topic.get(topic)
                    if t is None:
                        t = per_topic[topic] = [0, 0, set()]
                    t[0] += tn
                    t[1] += trt
                    t[2].add(lid)
    return {"day": per_day, "student": per_student, "student_day": student_day, "topic": per_topic}


def _totals(w: Window, ids: set[str], subject: str, everyone: bool) -> dict:
    """The previous period: answers, right and ms in one aggregate over attempts_stats, and how many of these
    students answered in it by one seek each on attempts_at_learner (no COUNT(DISTINCT) sort). The period
    is wholly past, so it is kept like a finished day."""
    key = ("prev", w.prev_start, w.start, subject, hash(frozenset(ids)), everyone)
    hit = _DAYS.get(key)
    if hit and hit[0] > time.monotonic():
        return hit[1]
    who, args = ("", []) if everyone else (" AND learner IN (SELECT value FROM json_each(?))", [json.dumps(sorted(ids))])
    r = db.one(f"SELECT COUNT(*) n, SUM(correct) rt, SUM({MS}) ms FROM attempts INDEXED BY attempts_stats"
               f" WHERE at>=? AND at<? AND {COUNTED}{_subj_sql(subject)}{_skip_sql()}{who}", w.prev_start, w.start, *args)
    active = db.one(f"SELECT COUNT(*) n FROM json_each(?) j WHERE EXISTS (SELECT 1 FROM attempts WHERE learner=j.value"
                    f" AND at>=? AND at<? AND {COUNTED}{_subj_sql(subject)})", json.dumps(sorted(ids)), w.prev_start, w.start)["n"]
    return _keep(key, {"answers": r["n"] or 0, "right": r["rt"] or 0, "minutes": _min(r["ms"]), "active": active}, w.start)


def _skip_sql(col: str = "learner") -> str:
    return "".join(f" AND {col} NOT LIKE '{p}%'" for p in SKIP)


def _min(ms) -> int:
    return round((ms or 0) / 60000)


def _acc(right, n):
    return round(right / n, 3) if n else None


# ------------------------------------------------------------------ the students

def people(tz: int) -> list[dict]:
    """Every student, the same set the old roster had: not a sample or a deleted one, not a parent's own
    account, not someone who opened the site and did nothing. Status is against the last 7 local days."""
    from .api_admin import _emails, _groups, _week, ref
    week, _ = _week(tz)
    tested = {r["learner"] for r in db.rows(
        f"SELECT DISTINCT learner FROM sessions WHERE kind IN ({','.join('?' * len(TESTS))}) AND finished IS NOT NULL", *TESTS)}
    emails, groups = _emails(), _groups()
    guardians = {r["parent"] for r in db.rows("SELECT DISTINCT parent FROM guardians")}
    out = []
    # each learner's first and last answer ever: two seeks on attempts_at_learner (learner, at) per row of
    # this one statement, where a GROUP BY would read the whole index
    for l in db.rows("SELECT id, name, handle, created, exam_date, target, rw_target, current, rw_now, updated,"
                     " (SELECT MIN(at) FROM attempts WHERE learner=l.id) first, (SELECT MAX(at) FROM attempts WHERE learner=l.id) last"
                     " FROM learners l"):
        lid = l["id"]
        if lid.startswith(SKIP):
            continue
        first, last = l["first"], l["last"]
        if lid in guardians and not last:
            continue
        if not last and lid not in tested and not emails.get(lid) and not l["name"]:
            continue
        out.append({"id": lid, "ref": ref(lid), "name": l["name"] or l["handle"] or "", "handle": l["handle"],
                    "email": emails.get(lid), "group": groups.get(lid) or "", "joined": l["created"],
                    "first": first, "last": last, "exam_date": l["exam_date"],
                    "status": "not_started" if not last else "active" if last >= week else "quiet",
                    "_row": l})
    return out


def _in_group(p: dict, group: str) -> bool:
    return not group or (not p["group"] if group == "-" else p["group"] == group)


def _matches(p: dict, q: str) -> bool:
    q = q.strip().lower()
    return not q or q in f"{p['name']} {p['email'] or ''} {p['handle'] or ''}".lower()


# ------------------------------------------------------------------ scores, for everyone at once

def scores(ids: set[str], rows_of: dict[str, object]) -> dict[str, dict]:
    """estimate.current and estimate.total for every student in `ids`, from one read of the scored sittings
    and one of the logged scores (the typed score from the learner row when there is neither), with each
    subject's history for change and falling. rows_of: learner id -> learners row (current, rw_now, updated)."""
    items: dict[tuple[str, str], list[dict]] = {}
    one = next(iter(ids)) if len(ids) == 1 else None          # one student: their own sittings (sessions_abandoned)
    for r in db.rows("SELECT id, learner, kind, subject, cfg, finished, result FROM sessions WHERE finished IS NOT NULL"
                     " AND result IS NOT NULL AND instr(result, '\"estimate\"')>0" + (" AND learner=?" if one else ""), *([one] if one else [])):
        if r["learner"] not in ids:
            continue
        band = json.loads(r["result"] or "{}").get("estimate") or {}
        if not isinstance(band, dict) or band.get("low") is None or band.get("high") is None:
            continue
        subj = r["subject"] or estimate._cfg(r).get("subject") or "math"
        items.setdefault((r["learner"], subj), []).append(
            {"id": r["id"], "kind": r["kind"], "low": band["low"], "high": band["high"], "mid": estimate._mid(band),
             "at": r["finished"], "capped": bool(band.get("capped")), "outside": False})
    for r in db.rows("SELECT id, learner, day, math, rw, source FROM outside_scores" + (" WHERE learner=?" if one else ""), *([one] if one else [])):
        if r["learner"] not in ids:
            continue
        for subj in SUBJECTS:
            v = r["math" if subj == "math" else "rw"]
            if v is not None:
                items.setdefault((r["learner"], subj), []).append(
                    {"id": r["id"], "kind": "outside", "low": v, "high": v, "mid": v, "at": r["day"] + "T12:00:00+00:00",
                     "capped": False, "outside": True, "source": r["source"]})
    out = {}
    for lid in ids:
        lr = rows_of.get(lid)
        mine = {}
        for subj in SUBJECTS:
            its = sorted(items.get((lid, subj), []), key=lambda x: (x["at"], str(x["id"])), reverse=True)
            if its:
                now = estimate.current(lid, subj, its)
            else:
                typed = (lr["rw_now"] if subj == "rw" else lr["current"]) if lr is not None else None
                now = {**scoring.band(typed), "source": "self"} if typed else None
            first = its[-1]["mid"] if len(its) >= 2 else None
            mine[subj] = {"now": now, "n": len(its), "change": round(now["mid"] - first) if now and first is not None else None,
                          "falling": len(its) >= 2 and its[0]["mid"] <= its[1]["mid"] - FALL, "last": its[0]["at"] if its else None}
        rw, ma = mine["rw"]["now"], mine["math"]["now"]
        total = scoring.total_band(rw["mid"], ma["mid"]) if rw and ma else None
        ch = [mine[s]["change"] for s in SUBJECTS]
        mine["total"] = {"now": total, "change": sum(ch) if None not in ch else None}
        out[lid] = mine
    return out


def _band(x: dict | None) -> list | None:
    return [x["low"], x["high"]] if x and x.get("low") is not None else None


def _mid(x: dict | None):
    return round(x["mid"]) if x and x.get("mid") is not None else None


# ------------------------------------------------------------------ test sittings

def sittings(w: Window, ids: set[str], subject: str, span: tuple[str, str] | None = None) -> list[dict]:
    """Test sittings finished in the range, or in `span` (start, end) (sessions_kind_open), a full SAT as one:
    kind, subject, score band, integrity. Discarded ones (abandoned in it) come back with discarded=True."""
    out, parts = [], {}
    a, b = span or (w.start, w.end)
    one = next(iter(ids)) if len(ids) == 1 else None
    q = f"kind IN ({','.join('?' * len(TESTS))})" + (" AND learner=?" if one else "")
    qa = (*TESTS, *([one] if one else []))
    for r in db.rows(f"SELECT id, learner, kind, subject, cfg, started, finished, result, qstate FROM sessions"
                     f" WHERE {q} AND finished>=? AND finished<? AND abandoned IS NULL", *qa, a, b):
        if r["learner"] not in ids or (subject and (r["subject"] or "math") != subject):
            continue
        res = json.loads(r["result"] or "{}")
        est = res.get("estimate") if isinstance(res.get("estimate"), dict) else {}
        full = (json.loads(r["cfg"] or "{}") or {}).get("full") or {}
        try:
            mins = (dt.datetime.fromisoformat(r["finished"]) - dt.datetime.fromisoformat(r["started"])).total_seconds() / 60
        except (TypeError, ValueError):
            mins = 0
        x = {"id": r["id"], "learner": r["learner"], "kind": r["kind"], "subject": r["subject"] or "math",
             "finished": r["finished"], "mid": est.get("mid") if est.get("mid") is not None else
             ((est["low"] + est["high"]) / 2 if est.get("low") is not None else None),
             "minutes": max(0, min(mins, 240)), "flagged": bool((res.get("integrity") or api_tests.integrity_of(r)).get("flagged")),
             "asked": res.get("asked") or 0, "full": full.get("id") if isinstance(full, dict) and not subject else None}
        if x["full"]:
            parts.setdefault(x["full"], []).append(x)
        else:
            out.append(x)
    for fid, ps in parts.items():
        if {p["subject"] for p in ps} == {"rw", "math"}:
            out.append({**ps[0], "kind": "full", "subject": "both", "flagged": any(p["flagged"] for p in ps),
                        "minutes": sum(p["minutes"] for p in ps), "asked": sum(p["asked"] for p in ps), "sections": ps,
                        "finished": max(p["finished"] for p in ps)})
        else:
            out.extend({**p, "full": None} for p in ps)
    for r in db.rows(f"SELECT learner, subject FROM sessions WHERE {q} AND finished IS NULL AND abandoned>=? AND abandoned<?",
                     *qa, a, b):
        if r["learner"] in ids and (not subject or (r["subject"] or "math") == subject):
            out.append({"learner": r["learner"], "discarded": True})
    return out


def _test_answers(sits: list[dict], subject: str) -> dict:
    """Answers given inside the test sittings finished in the range (attempts_session), to split practice from tests."""
    sids = [p["id"] for x in sits if not x.get("discarded") for p in x.get("sections") or [x]]
    if not sids:
        return {"answers": 0, "minutes": 0}
    r = db.one(f"SELECT COUNT(*) n, SUM({MS}) ms FROM attempts WHERE session IN (SELECT value FROM json_each(?))"
               f" AND {COUNTED}{_subj_sql(subject)}", json.dumps(sids))
    return {"answers": r["n"] or 0, "minutes": _min(r["ms"])}


# ------------------------------------------------------------------ study plans

def plans(w: Window, ids: set[str], student_day: dict[str, dict[str, int]]) -> dict[str, dict]:
    """Each active plan's study days in the range up to today, against answering time on those days."""
    rows = [r for r in db.rows("SELECT id, learner FROM plans WHERE archived IS NULL AND result IS NULL") if r["learner"] in ids]
    if not rows:
        return {}
    last = min(w.days[-1], w.today)
    pids = json.dumps([r["id"] for r in rows])
    days: dict[str, dict[str, list]] = {}
    for r in db.rows("SELECT plan, day, kind, minutes FROM plan_days WHERE plan IN (SELECT value FROM json_each(?))"
                     " AND day>=? AND day<=?", pids, w.days[0], last):
        days.setdefault(r["plan"], {})[r["day"]] = [r["kind"], r["minutes"] or 0]
    for r in db.rows("SELECT plan, day, minutes, off FROM plan_overrides WHERE plan IN (SELECT value FROM json_each(?))"
                     " AND day>=? AND day<=?", pids, w.days[0], last):
        d = days.get(r["plan"], {}).get(r["day"])
        if d:
            if r["off"]:
                d[0] = "off"
            elif r["minutes"] is not None:
                d[1] = r["minutes"]
    out = {}
    for p in rows:
        mine = student_day.get(p["learner"], {})
        study = [(day, m) for day, (kind, m) in sorted(days.get(p["id"], {}).items()) if kind in ("practice", "test") and m]
        marks = []
        for day, m in study:
            done = round(mine.get(day, 0) / 60000)
            marks.append({"day": day, "planned": m, "done": round(done), "status": "done" if done >= .8 * m else "partial" if done else "missed"})
        n = len(marks)
        kept = sum(x["status"] == "done" for x in marks)
        out[p["learner"]] = {"plan": p["id"], "days": n, "done": kept, "partial": sum(x["status"] == "partial" for x in marks),
                             "adherence": round(kept / n, 3) if n else None, "marks": marks}
    return out


# ------------------------------------------------------------------ the shared pass

def _load(w: Window, subject: str, group: str, q: str, status: str, tz: int, skills: bool = False) -> dict:
    """The students in scope and everything about them in the range: the one pass every view starts from."""
    if status and status not in STATUSES:
        raise HTTPException(422, f"status is one of {', '.join(STATUSES)}")
    everyone = people(tz)
    pool = [p for p in everyone if _in_group(p, group) and _matches(p, q)]
    ids = {p["id"] for p in pool}
    facts = _facts(w.day_bounds, ids, subject, skills and not status)
    sc = scores(ids, {p["id"]: p["_row"] for p in pool})
    sits = sittings(w, ids, subject)
    pl = plans(w, ids, facts["student_day"])
    by: dict[str, list] = {}
    for s in sits:
        by.setdefault(s["learner"], []).append(s)
    for p in pool:
        lid = p["id"]
        mine = [s for s in by.get(lid, []) if not s.get("discarded")]
        st = facts["student"].get(lid)
        pr = pl.get(lid)
        s = sc.get(lid, {})
        risks = []
        if p["status"] == "quiet":
            risks.append("inactive")
        if any(s.get(x, {}).get("falling") for x in ((subject,) if subject else SUBJECTS)):
            risks.append("falling")
        if pr and pr["adherence"] is not None and pr["days"] >= PLAN_MIN_DAYS and pr["adherence"] < PLAN_LOW:
            risks.append("plan")
        if any(x["flagged"] for x in mine):
            risks.append("flagged")
        p.update(answers=st[0] if st else 0, right=st[1] if st else 0, ms=st[2] if st else 0, active_days=st[3] if st else 0,
                 tests=len(mine), flagged=sum(x["flagged"] for x in mine), plan=pr, risks=risks, sc=s)
    keep = (lambda p: True) if not status else (lambda p: bool(p["risks"])) if status == "risk" else \
        (lambda p: status in p["risks"]) if status in RISKS else (lambda p: p["status"] == status)
    scope = [p for p in pool if keep(p)]
    if status:                     # the numbers again, for the students the status keeps
        ids = {p["id"] for p in scope}
        facts = _facts(w.day_bounds, ids, subject, skills)
    return {"everyone": everyone, "pool": pool, "scope": scope, "ids": ids, "facts": facts,
            "sittings": [s for s in sits if s["learner"] in ids], "all_people": not group and not q and not status}


def _filters(w: Window, subject: str, group: str, q: str, status: str) -> dict:
    return {"range": w.key, "from": w.days[0], "to": w.days[-1], "days": len(w.days), "prev_from": w.prev_days[0],
            "prev_to": w.prev_days[-1], "group": group, "subject": subject, "q": q, "status": status}


def _group_names() -> list[str]:
    return [r["grp"] for r in db.rows("SELECT DISTINCT grp FROM email_allow WHERE COALESCE(grp,'')<>'' ORDER BY grp")]


@lru_cache(maxsize=1)
def _names() -> dict[str, tuple[str, str, str]]:
    return {slug: (t.name, t.domain, s) for s in SUBJECTS for slug, t in progress.topics(s).items()}


def _skill(topic: str) -> tuple[str, str, str]:
    return _names().get(topic, (topic, "", "rw" if _is_rw(topic) else "math"))


# ------------------------------------------------------------------ traps and reports

def misses(w: Window, ids: set[str], subject: str, everyone: bool, one: str | None = None) -> list[dict]:
    """The traps missed most in the range: a Math trap by its named mistake (the option's reason, numbers
    folded), an R&W miss by its question type (R&W distractors are never named twice), an arithmetic slip
    as one. Unnamed Math misses (grid-ins) are left out. From attempts_miss, the wrong answers only."""
    who, args = ("", [])
    if one:
        who, args = " AND learner=?", [one]
    elif not everyone:
        who, args = " AND learner IN (SELECT value FROM json_each(?))", [json.dumps(sorted(ids))]
    where = f"at>=? AND at<? AND correct=0 AND {COUNTED}{_skip_sql()}{who}"
    idx = "" if one else " INDEXED BY attempts_miss"      # one student: attempts_at_learner reads only theirs
    rows = []
    if subject != "rw":             # Math: by the named mistake (two separate reads sort far less than one)
        rows += db.rows(f"SELECT norm k, 0 rw, MAX(topic) topic, COUNT(DISTINCT topic) topics, MAX(reason) reason, COUNT(*) n,"
                        f" COUNT(DISTINCT learner) students FROM attempts{idx} WHERE {where} AND NOT {RW} AND norm IS NOT NULL"
                        f" AND norm NOT IN ('', '~unsure') GROUP BY norm", w.start, w.end, *args)
    if subject != "math":           # R&W: by the question type
        rows += db.rows(f"SELECT template k, 1 rw, MAX(topic) topic, 1 topics, NULL reason, COUNT(*) n, COUNT(DISTINCT learner) students"
                        f" FROM attempts{idx} WHERE {where} AND {RW} GROUP BY template", w.start, w.end, *args)
    out = []
    for r in rows:
        if r["rw"]:
            label = progress.rw_label(r["k"])
        elif r["k"] == progress.FILLER:
            label = "Arithmetic slip"
        else:
            label = (r["reason"] or r["k"])[:1].upper() + (r["reason"] or r["k"])[1:]
        name, dom, subj = _skill(r["topic"])
        if r["topics"] > 1:            # the same named mistake met in several skills: no one skill is its own
            name, dom = f"{r['topics']} skills", ""
        out.append({"label": label, "subject": "rw" if r["rw"] else "math", "skill": name, "domain": dom,
                    "misses": r["n"], "students": r["students"]})
    return sorted(out, key=lambda x: (-x["misses"], x["label"]))


def reported(w: Window, ids: set[str], everyone: bool, subject: str) -> list[dict]:
    """The questions students reported most in the range (question reports, not replies or corrections)."""
    who, args = ("", []) if everyone else (" AND learner IN (SELECT value FROM json_each(?))", [json.dumps(sorted(ids))])
    out = []
    for r in db.rows("SELECT template, COUNT(*) n, SUM(status IN ('new','checking')) open, MAX(at) last,"
                     " group_concat(DISTINCT category) cats FROM reports WHERE parent IS NULL AND kind='question'"
                     f" AND template IS NOT NULL AND at>=? AND at<?{who} GROUP BY template ORDER BY n DESC, last DESC",
                     w.start, w.end, *args):
        topic = progress._topic_of(r["template"]) or (r["template"].split(".", 1)[0] if _is_rw(r["template"]) else "")
        if subject and topic and _is_rw(topic) != (subject == "rw"):
            continue
        name, dom, subj = _skill(topic) if topic else (r["template"], "", "rw" if _is_rw(r["template"]) else "math")
        out.append({"template": r["template"], "skill": name, "subject": subj, "label": progress.rw_label(r["template"]) if subj == "rw" else name,
                    "reports": r["n"], "open": r["open"] or 0, "categories": sorted((r["cats"] or "").split(",")) if r["cats"] else [],
                    "last": r["last"]})
    return out[:8]


# ------------------------------------------------------------------ the overview

@router.get("/api/admin/overview")
def overview(request: Request, rng: str | None = Query(None, alias="range"), group: str = "", subject: str = "", q: str = "",
             status: str = "", x_tz: int = Depends(deps.tz_of)) -> dict:
    """Is it used, by whom, is it working: the range against the one before, day by day, group by group,
    the weakest skills and most-missed traps, tests and score bands, the most-reported questions."""
    w, subject = window(rng, x_tz), _subject(subject)
    d = _load(w, subject, group, q, status, x_tz)
    scope, ids, facts = d["scope"], d["ids"], d["facts"]
    everyone = d["all_people"]
    prev = _totals(w, ids, subject, everyone)

    # day by day, or week by week past WEEKLY_PAST days
    series = [{"day": day, "answers": x[0], "right": x[1], "minutes": _min(x[2]), "active": len(x[3]), "math": x[4], "rw": x[5]}
              for day, x in facts["day"].items()]
    weekly = len(series) > WEEKLY_PAST
    if weekly:
        buckets: dict[str, dict] = {}
        for x, (day, raw) in zip(series, facts["day"].items()):
            mon = (dt.date.fromisoformat(day) - dt.timedelta(days=dt.date.fromisoformat(day).weekday())).isoformat()
            b = buckets.setdefault(mon, {"day": mon, "answers": 0, "right": 0, "ms": 0, "who": set(), "math": 0, "rw": 0})
            for k in ("answers", "right", "math", "rw"):
                b[k] += x[k]
            b["ms"] += raw[2]
            b["who"] |= raw[3]
        series = [{**{k: v for k, v in b.items() if k not in ("who", "ms")}, "minutes": _min(b["ms"]), "active": len(b["who"])}
                  for b in buckets.values()]
    weeks = []                     # students active in each 7-day block, counted back from the last day
    days = list(facts["day"].items())
    for i in range(len(days), 0, -7):
        block = days[max(0, i - 7):i]
        if len(block) == 7:
            weeks.append({"from": block[0][0], "to": block[-1][0], "active": len(set().union(*(x[3] for _, x in block)))})
    weeks.reverse()

    n = sum(x[0] for x in facts["day"].values())
    right = sum(x[1] for x in facts["day"].values())
    ms = sum(x[2] for x in facts["day"].values())
    active = set().union(*(x[3] for x in facts["day"].values())) if facts["day"] else set()
    sits = [s for s in d["sittings"] if not s.get("discarded")]
    discarded = sum(1 for s in d["sittings"] if s.get("discarded"))
    in_tests = _test_answers(sits, subject)
    prev_tests = sum(1 for s in sittings(w, ids, subject, (w.prev_start, w.start)) if not s.get("discarded"))
    new = [p for p in scope if p["joined"] and w.start <= p["joined"] < w.end]
    allow = db.rows("SELECT a.email, a.grp, u.learner FROM email_allow a LEFT JOIN users u ON lower(u.email)=a.email AND u.learner IS NOT NULL")
    listed = [a for a in allow if _in_group({"group": a["grp"] or ""}, group)]
    live = sum(1 for r in db.rows(f"SELECT learner FROM sessions WHERE kind IN ({','.join('?' * len(TESTS))}) AND finished IS NULL"
                                  " AND abandoned IS NULL AND module_started IS NOT NULL AND started>=?", *TESTS,
                                  (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=4)).isoformat(timespec="seconds"))
               if r["learner"] in ids)
    tiles = {"students": len(scope), "active": len(active), "active_prev": prev["active"], "new": len(new),
             "answers": n, "answers_prev": prev["answers"], "minutes": _min(ms), "minutes_prev": prev["minutes"],
             "accuracy": _acc(right, n), "accuracy_prev": _acc(prev["right"], prev["answers"]),
             "tests": len(sits), "tests_prev": prev_tests, "flagged": sum(s["flagged"] for s in sits), "discarded": discarded,
             "live": live, "listed": len({a["email"] for a in listed}), "joined": len({a["email"] for a in listed if a["learner"]}),
             "reports_open": db.one("SELECT COUNT(*) n FROM reports WHERE parent IS NULL AND kind!='correction' AND status IN ('new','checking')")["n"]}

    # practice against tests, and where the section scores of the range landed
    kinds: dict[str, int] = {}
    for s in sits:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
    mix = {"practice": {"answers": max(0, n - in_tests["answers"]), "minutes": max(0, _min(ms) - in_tests["minutes"])},
           "tests": {"sittings": len(sits), "answers": in_tests["answers"], "minutes": round(sum(s["minutes"] for s in sits)),
                     "kinds": kinds, "discarded": discarded}}
    bands = {s: [{"band": f"{lo}-{lo + 90 if lo < 700 else 800}", "n": 0} for lo in range(200, 800, 100)]
             for s in SUBJECTS if not subject or s == subject}
    for s in sits:
        for part in s.get("sections") or [s]:
            if part["mid"] is not None and part["subject"] in bands:
                bands[part["subject"]][max(0, min(5, int(part["mid"] // 100) - 2))]["n"] += 1

    # groups side by side, over the same range and subject (every group, whatever the group filter)
    groups = _groups_table(w, subject, d, x_tz)

    risky = {k: sum(k in p["risks"] for p in scope) for k in ("inactive", "falling", "plan", "flagged")}
    order = {"flagged": 0, "falling": 1, "plan": 2, "inactive": 3}
    at_risk = sorted((p for p in scope if p["risks"]), key=lambda p: (min(order[r] for r in p["risks"]), -(len(p["risks"])), p["last"] or ""))
    attention = {"counts": risky, "students": sum(1 for p in scope if p["risks"]),
                 "not_started": sum(1 for p in scope if p["status"] == "not_started"),
                 "not_joined": tiles["listed"] - tiles["joined"],
                 "rows": [{"ref": p["ref"], "name": p["name"], "group": p["group"], "risks": p["risks"], "last": p["last"],
                           "answers": p["answers"]} for p in at_risk[:8]]}
    from .api_admin import log_rows
    log = log_rows(request, 6, ip=False)
    return {"filters": _filters(w, subject, group, q, status), "groups": _group_names(), "tiles": tiles,
            "series": series, "bucket": "week" if weekly else "day", "weeks": weeks, "mix": mix, "bands": bands,
            "by_group": groups, "attention": attention, "log": log}


@router.get("/api/admin/overview/skills")
def overview_skills(rng: str | None = Query(None, alias="range"), group: str = "", subject: str = "", q: str = "", status: str = "",
                    x_tz: int = Depends(deps.tz_of)) -> dict:
    """Overview's second half, fetched beside the first so each stays quick: where the students in scope are
    weak (skills from weakest up, each domain), the traps they miss most, the questions they report most."""
    w, subject = window(rng, x_tz), _subject(subject)
    if status:                        # a status needs the risks, so the whole pass
        d = _load(w, subject, group, q, status, x_tz, skills=True)
        ids, facts, everyone = d["ids"], d["facts"], False
    else:
        pool = [p for p in people(x_tz) if _in_group(p, group) and _matches(p, q)]
        ids = {p["id"] for p in pool}
        facts, everyone = _facts(w.day_bounds, ids, subject, skills=True), not group and not q
    # skills from weakest up (20 answers and, past 5 students, 3 of them), and each domain
    floor = 3 if len(ids) >= 6 else 1
    skills, doms = [], {}
    for topic, (tn, trt, who) in facts["topic"].items():
        name, dom, subj = _skill(topic)
        k = doms.setdefault((subj, dom), [0, 0])
        k[0] += tn
        k[1] += trt
        if tn >= 20 and len(who) >= floor:
            skills.append({"topic": topic, "name": name, "domain": dom, "subject": subj, "answers": tn,
                           "accuracy": _acc(trt, tn), "students": len(who)})
    skills.sort(key=lambda x: (x["accuracy"], -x["answers"]))
    domains = sorted(({"subject": s, "domain": dm, "answers": v[0], "accuracy": _acc(v[1], v[0])} for (s, dm), v in doms.items() if v[0]),
                     key=lambda x: (x["subject"] != "rw", x["accuracy"]))

    return {"filters": _filters(w, subject, group, q, status), "skills": skills[:10], "skills_n": len(skills), "domains": domains,
            "traps": misses(w, ids, subject, everyone)[:10], "reported": reported(w, ids, everyone, subject)}


def _groups_table(w: Window, subject: str, d: dict, tz: int) -> list[dict]:
    """Every group side by side over the range: how many students, how many were active, time per active
    student, questions per student, accuracy, the average total score now and its change since the start.
    The whole roster is read once; the current scope's scores are reused."""
    everyone = d["everyone"]
    ids = {p["id"] for p in everyone}
    facts = d["facts"] if d["all_people"] else _facts(w.day_bounds, ids, subject)
    have = {p["id"]: p.get("sc") for p in d["pool"] if p.get("sc")}
    missing = ids - set(have)
    if missing:
        have.update(scores(missing, {p["id"]: p["_row"] for p in everyone if p["id"] in missing}))
    rows: dict[str, dict] = {}
    for p in everyone:
        g = p["group"]
        r = rows.setdefault(g, {"group": g, "students": 0, "active": 0, "answers": 0, "right": 0, "ms": 0, "score": [], "change": []})
        r["students"] += 1
        st = facts["student"].get(p["id"])
        if st:
            r["active"] += 1
            r["answers"] += st[0]
            r["right"] += st[1]
            r["ms"] += st[2]
        s = have.get(p["id"]) or {}
        key = subject or "total"
        now = (s.get(key) or {}).get("now")
        if now:
            r["score"].append(now["mid"])
        ch = (s.get(key) or {}).get("change")
        if ch is not None:
            r["change"].append(ch)
    out = []
    for g, r in sorted(rows.items(), key=lambda kv: (kv[0] == "", kv[0].lower())):
        out.append({"group": g, "students": r["students"], "active": r["active"],
                    "active_share": _acc(r["active"], r["students"]),
                    "minutes_per_active": round(r["ms"] / 60000 / r["active"]) if r["active"] else 0,
                    "answers_per_student": round(r["answers"] / r["students"]) if r["students"] else 0,
                    "accuracy": _acc(r["right"], r["answers"]),
                    "score": round(sum(r["score"]) / len(r["score"]) / 10) * 10 if r["score"] else None, "scored": len(r["score"]),
                    "change": round(sum(r["change"]) / len(r["change"])) if r["change"] else None, "changed": len(r["change"])})
    return out


# ------------------------------------------------------------------ the students table

@router.get("/api/admin/students")
def students(rng: str | None = Query(None, alias="range"), group: str = "", subject: str = "", q: str = "", status: str = "",
             x_tz: int = Depends(deps.tz_of)) -> dict:
    """One row per student in scope: activity in the range, scores now and their change, plan adherence,
    tests and flagged sittings in the range, open mistakes and the risk flags. Sorting is the page's."""
    w, subject = window(rng, x_tz), _subject(subject)
    d = _load(w, subject, group, q, status, x_tz)
    mistakes = {r["learner"]: r["n"] for r in db.rows("SELECT learner, COUNT(*) n FROM traps WHERE closed IS NULL GROUP BY learner")}
    rows = []
    for p in d["scope"]:
        s = p["sc"]
        sc = {k: _band((s.get(k) or {}).get("now")) for k in ("total", "rw", "math")}
        mid = {k: _mid((s.get(k) or {}).get("now")) for k in ("total", "rw", "math")}
        ch = {k: (s.get(k) or {}).get("change") for k in ("total", "rw", "math")}
        pr = p["plan"]
        rows.append({"ref": p["ref"], "name": p["name"], "handle": p["handle"], "email": p["email"], "group": p["group"],
                     "joined": p["joined"], "last": p["last"], "status": p["status"], "risks": p["risks"],
                     "minutes": _min(p["ms"]), "answers": p["answers"], "accuracy": _acc(p["right"], p["answers"]),
                     "active_days": p["active_days"], "score": sc, "mid": mid, "change": ch,
                     "plan": {"adherence": pr["adherence"], "days": pr["days"], "done": pr["done"]} if pr else None,
                     "tests": p["tests"], "flagged": p["flagged"], "open_mistakes": mistakes.get(p["id"], 0),
                     "exam_date": p["exam_date"]})
    rows.sort(key=lambda x: x["last"] or x["joined"] or "", reverse=True)
    risky = {k: sum(k in r["risks"] for r in rows) for k in ("inactive", "falling", "plan", "flagged")}
    return {"filters": _filters(w, subject, group, q, status), "groups": _group_names(), "students": rows,
            "total": len(rows), "everyone": len(d["everyone"]), "active": sum(1 for r in rows if r["answers"]),
            "answers": sum(r["answers"] for r in rows), "minutes": sum(r["minutes"] for r in rows), "risks": risky}


# ------------------------------------------------------------------ one student

def student_stats(lid: str, rng: str | None, subject: str, tz: int) -> dict:
    """One student over the range: day by day (time and answers), the 26-week calendar, against the period
    before, skills from weakest up, mistakes by trap and by cause, plan progress, score history, risks."""
    w, subject = window(rng, tz), _subject(subject)
    shift = f"{-tz:+d} minutes"
    sub = _subj_sql(subject)
    by_day = {r["d"]: r for r in db.rows(
        f"SELECT date(at, ?) d, COUNT(*) n, SUM(correct) rt, SUM({MS}) ms, SUM({RW}) rw FROM attempts"
        f" WHERE learner=? AND at>=? AND at<? AND {COUNTED}{sub} GROUP BY d", shift, lid, w.start, w.end)}
    days = []
    for d in w.days:
        r = by_day.get(d)
        days.append({"day": d, "answers": r["n"] if r else 0, "right": (r["rt"] or 0) if r else 0,
                     "minutes": _min(r["ms"]) if r else 0, "rw": (r["rw"] or 0) if r else 0})
    today = dt.date.fromisoformat(w.today)
    cal_from = _stamp(_midnight(today - dt.timedelta(days=7 * 26 + 6), tz))
    calendar = [{"day": r["d"], "questions": r["n"], "right": r["rt"] or 0, "minutes": _min(r["ms"])} for r in db.rows(
        f"SELECT date(at, ?) d, COUNT(*) n, SUM(correct) rt, SUM({MS}) ms FROM attempts"
        f" WHERE learner=? AND at>=? AND {COUNTED}{sub} GROUP BY d ORDER BY d", shift, lid, cal_from)]
    prev = db.one(f"SELECT COUNT(*) n, SUM(correct) rt, SUM({MS}) ms, COUNT(DISTINCT date(at, ?)) days FROM attempts"
                  f" WHERE learner=? AND at>=? AND at<? AND {COUNTED}{sub}", shift, lid, w.prev_start, w.start)
    n, rt = sum(x["answers"] for x in days), sum(x["right"] for x in days)
    totals = {"answers": n, "accuracy": _acc(rt, n), "minutes": _min(sum(r["ms"] or 0 for r in by_day.values())),
              "active_days": sum(1 for x in days if x["answers"]),
              "prev": {"answers": prev["n"] or 0, "accuracy": _acc(prev["rt"] or 0, prev["n"] or 0), "minutes": _min(prev["ms"]),
                       "active_days": prev["days"] or 0}}

    skills = []
    for r in db.rows(f"SELECT topic, COUNT(*) n, SUM(correct) rt, MAX(at) last, AVG(NULLIF(ms,0)) ms FROM attempts"
                     f" WHERE learner=? AND at>=? AND at<? AND {COUNTED}{sub} GROUP BY topic", lid, w.start, w.end):
        name, dom, subj = _skill(r["topic"])
        skills.append({"topic": r["topic"], "name": name, "domain": dom, "subject": subj, "answers": r["n"],
                       "accuracy": _acc(r["rt"] or 0, r["n"]), "last": r["last"], "seconds": round((r["ms"] or 0) / 1000) or None})
    skills.sort(key=lambda x: (x["accuracy"], -x["answers"]))

    causes = {r["k"] or "not said": r["n"] for r in db.rows(
        f"SELECT miss_kind k, COUNT(*) n FROM attempts WHERE at>=? AND at<? AND correct=0 AND {COUNTED}{sub}"
        " AND learner=? GROUP BY k", w.start, w.end, lid)}
    sits = sittings(w, {lid}, subject)
    pl = plans(w, {lid}, _all_subject_ms(lid, w, shift))
    plan = pl.get(lid)
    if plan:
        row = db.one("SELECT cfg, start FROM plans WHERE id=?", plan["plan"])
        cfg = json.loads(row["cfg"] or "{}") if row else {}
        try:
            plan["days_left"] = (dt.date.fromisoformat(cfg.get("exam_date")) - today).days
        except (TypeError, ValueError):
            plan["days_left"] = None
        plan["start"], plan["exam_date"] = row["start"] if row else None, cfg.get("exam_date")
        upcoming = db.rows("SELECT day, kind, minutes FROM plan_days WHERE plan=? AND day>? ORDER BY day LIMIT 7", plan["plan"], w.today)
        plan["next"] = [dict(r) for r in upcoming]

    history = {}
    for s in SUBJECTS:
        if subject and s != subject:
            continue
        its = estimate._sittings(lid, s)
        history[s] = [{"id": x["id"], "at": x["at"], "low": x["low"], "high": x["high"], "mid": x["mid"], "kind": x["kind"],
                       "outside": x["outside"], "source": x.get("source")} for x in reversed(its)]
    lr = db.one("SELECT current, rw_now, updated FROM learners WHERE id=?", lid)
    sc = scores({lid}, {lid: lr}).get(lid, {})
    from .api_admin import _week
    last = db.one("SELECT MAX(at) last FROM attempts WHERE learner=?", lid)["last"]
    risks = []
    if last and last < _week(tz)[0]:
        risks.append("inactive")
    if any((sc.get(x) or {}).get("falling") for x in ((subject,) if subject else SUBJECTS)):
        risks.append("falling")
    if plan and plan["adherence"] is not None and plan["days"] >= PLAN_MIN_DAYS and plan["adherence"] < PLAN_LOW:
        risks.append("plan")
    if any(s.get("flagged") for s in sits if not s.get("discarded")):
        risks.append("flagged")
    return {"filters": _filters(w, subject, "", "", ""), "days": days, "calendar": calendar, "totals": totals,
            "skills": skills, "traps": misses(w, set(), subject, False, one=lid)[:10], "causes": causes,
            "tests": {"sittings": sum(1 for s in sits if not s.get("discarded")), "flagged": sum(1 for s in sits if s.get("flagged")),
                      "discarded": sum(1 for s in sits if s.get("discarded"))},
            "plan": plan, "history": history,
            "change": {k: (sc.get(k) or {}).get("change") for k in ("total", "rw", "math")}, "risks": risks}


def _all_subject_ms(lid: str, w: Window, shift: str) -> dict:
    """A plan day counts every subject's time, whatever the subject filter."""
    return {lid: {r["d"]: r["ms"] or 0 for r in db.rows(
        f"SELECT date(at, ?) d, SUM({MS}) ms FROM attempts WHERE learner=? AND at>=? AND at<? AND {COUNTED} GROUP BY d",
        shift, lid, w.start, w.end)}}
