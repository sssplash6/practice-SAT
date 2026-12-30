"""Old wrong marks that today's bank calls right.

A key gets corrected (a second solution, a rounded estimate), and the answers already marked against the old key
used to stay wrong for good (found 2026-12-30: 57 typed answers from October and November). init() runs at every
start, which is the only way a new bank goes live, and re-marks them when the bank or the marking changed since.
A mark only ever moves from wrong to right, and only on a question that still reads the same.

    SATF_DB=<db> PYTHONPATH=. python3 -m server.remark        lists what would be re-marked, changes nothing
"""

from __future__ import annotations

import hashlib
import json
import logging
import pathlib

from . import db, progress, scoring

BANK = pathlib.Path(__file__).resolve().parents[1] / "satbank"
KEY = "remark:bank"
log = logging.getLogger("satf")


def fingerprint() -> str:
    h = hashlib.sha1()
    for p in [*sorted(p for p in BANK.rglob("*") if p.suffix in (".py", ".json")), pathlib.Path(scoring.__file__)]:
        h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()


def owed() -> list[dict]:
    """Every wrong answer that is right on the same question today, one set aside with its old key included."""
    out, papers = [], {}
    for a in db.rows(f"SELECT * FROM attempts WHERE correct=0 AND void IS NULL AND given IS NOT NULL"
                     f" AND given!='' AND {db.NOT_SAMPLE} ORDER BY id"):
        try:
            it = progress._item(a["template"], a["seed"])
        except Exception:                       # a template since retired
            continue
        given = int(a["given"]) if a["fmt"] == "mcq" and a["given"].isdigit() else a["given"]
        if it.fmt != a["fmt"] or not scoring.is_correct({"type": it.fmt, "answer": it.answer}, given):
            continue
        was = progress.served(a["learner"], a["template"], a["seed"], (a["session"], a["qid"]), papers) \
            if a["session"] and a["qid"] else None
        now = {"stem": it.stem, "text": it.text, "choices": list(it.choices)}
        # no copy (a question of the day): the attempt kept the stem's first 200 characters, enough for a typed answer
        if progress.same_question(was, now) if was else a["fmt"] == "spr" and a["stem"] == it.stem[:200]:
            out.append(dict(a))
    return out


def init() -> None:
    print_ = fingerprint()
    was = db.one("SELECT v FROM kv WHERE k=?", KEY)
    if was and was["v"] == print_:
        return
    done, failed = [], 0
    try:
        rows = owed()
    except Exception:
        log.exception("could not look for old wrong marks")
        return
    for a in rows:
        try:                                    # one odd sitting never holds up the others, or the site
            progress.remark(a["learner"], a["id"])
            done.append(a["id"])
        except Exception:
            failed += 1
            log.exception("re-marking answer %d failed", a["id"])
    if done:
        db.run("INSERT OR REPLACE INTO kv(k,v) VALUES (?,?)", f"remark:{progress.now()}", json.dumps(done))
        log.warning("re-marked %d old answers that today's keys accept", len(done))
    if not failed:                              # else the next start tries again
        db.run("INSERT OR REPLACE INTO kv(k,v) VALUES (?,?)", KEY, print_)


if __name__ == "__main__":
    rows = owed()
    for a in rows:
        print(a["id"], a["at"][:10], a["template"], a["seed"], "given", a["given"])
    print(len(rows), "answers marked wrong that are right today")
