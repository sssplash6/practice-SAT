"""Grading simulator: simulated sittings through our real scoring path, against College Board's official conversions.

    PYTHONPATH=. .venv/bin/python tools/grading_sim.py            the full report; exits 1 if a check fails
    PYTHONPATH=. .venv/bin/python tools/grading_sim.py --quick    the grid only (no API sittings)

Two parts.

1. API sittings (the real path, end to end, against a scratch database as server/test_flow.py does): fresh Math and
   Reading and Writing sections are started, module 1 is answered with a chosen number of mistakes on chosen
   difficulties, the sitting routes, module 2 is answered the same way, and the results' estimate is read back. Each
   one is re-scored directly with scoring.score + scoring.section_score, which must give the same band: that is what
   makes part 2 the real path too.

2. The grid: every number of mistakes in module 1 x every number in module 2 x where they fall (the easiest
   questions, the hardest, or spread over the tiers), on modules with blueprint's tier mixes, scored by the same
   functions.

The official side is material/bluebook/scoring.json (tools/bluebook_scoring.py reads it out of College Board's scoring
guides for practice tests 4 to 11). Those guides score the paper version, a linear form of 27 + 27 Math and 33 + 33
Reading and Writing questions, where the section score is a function of the number right alone. A sitting here has
22 + 22 and 27 + 27, so it is placed on the official table by its share right: official raw = round(share x 54) for
Math, x 66 for R&W. The official "mid" is the middle of the printed range, averaged over the eight tests; the
envelope is the lowest lower and highest upper over the eight.

Checks (any failure exits 1):
  monotonic   one more right answer never lowers the score (same mistakes elsewhere, the route as it falls)
  route       at the same number right, an upper-route sitting never scores below a lower-route one
  official    a sitting whose mistakes are spread over the tiers lands within 30 points of the official mid at its
              share right, and inside the official envelope widened by 20 (a lower-route sitting against the lower of
              that and the Technical Manual's 580 ceiling)
  perfect     every question right gives a band whose top is 800
  fairness    simulated students of fixed skill (P(right) = 1 / (1 + e^-(a - b)), b = -1, 0, 1 for easy, medium,
              hard: a test-harness assumption, never a conversion) score, on average, no less when routed up than
              when the same student is routed down, by more than 5 points, at every skill below the 580 ceiling;
              and the average score as routed rises with skill
"""
from __future__ import annotations

import json
import os
import pathlib
import statistics
import sys
import tempfile
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ["SATF_EMAIL_ONLY"] = "0"
_tmp = tempfile.TemporaryDirectory()
from server import db                                        # noqa: E402

db.DB_PATH = pathlib.Path(_tmp.name) / "sim.db"
os.environ.pop("SATF_SMTP_HOST", None)

from server import blueprint, mail, scoring                  # noqa: E402

mail.OUTBOX = pathlib.Path(_tmp.name) / "outbox"

OFFICIAL = json.loads((ROOT / "material/bluebook/scoring.json").read_text())
SIZE = {"math": blueprint.MODULE_SIZE, "rw": blueprint.RW_MODULE_SIZE}
TIERS = {"math": blueprint.TIERS, "rw": blueprint.RW_TIERS}
RANK = {"easy": 0, "medium": 1, "hard": 2}
PATTERNS = ("easy", "spread", "hard")          # which questions the mistakes fall on
TOL, ENVELOPE_PAD = 30, 20


# ------------------------------------------------------------------ official side

def official(subject: str, right: int, asked: int) -> dict:
    """The eight practice tests' printed ranges at this share right."""
    top = OFFICIAL["raw_max"][subject]
    raw = str(round(right / asked * top)) if asked else "0"
    ranges = [t[subject][raw] for t in OFFICIAL["tests"].values()]
    return {"raw": int(raw), "mid": statistics.mean((lo + hi) / 2 for lo, hi in ranges),
            "low": min(lo for lo, _ in ranges), "high": max(hi for _, hi in ranges)}


# ------------------------------------------------------------------ which questions are missed

def misses(qs: list[dict], n: int, pattern: str) -> set:
    """The ids of the n questions missed: the easiest first, the hardest first, or spread evenly over the tiers."""
    order = sorted(range(len(qs)), key=lambda i: (RANK[qs[i]["difficulty"]], i))
    if pattern == "hard":
        order.reverse()
    if pattern == "spread":
        pick = [order[int((k + .5) * len(order) / n)] for k in range(n)] if n else []
    else:
        pick = order[:n]
    return {qs[i]["id"] for i in pick}


# ------------------------------------------------------------------ the grid (scoring.score + section_score)

def synthetic(subject: str, form: str, prefix: str) -> list[dict]:
    qs = []
    for tier, k in TIERS[subject][form].items():
        for _ in range(k):
            qs.append({"id": f"{prefix}{len(qs) + 1}", "type": "mcq", "answer": "A", "difficulty": tier,
                       "domain": "Algebra" if subject == "math" else "Craft and Structure", "topic_name": "x"})
    return qs


def mark(subject: str, m1: list[dict], m2_of, w1: int, w2: int, pattern: str) -> dict:
    """One sitting: w1 mistakes in module 1, route as it falls, w2 in module 2."""
    miss1 = misses(m1, w1, pattern)
    route = scoring.route_after(len(m1) - w1, len(m1))
    m2 = m2_of(route)
    miss2 = misses(m2, min(w2, len(m2)), pattern)
    answers = {q["id"]: (1 if q["id"] in miss1 | miss2 else 0) for q in m1 + m2}
    result = scoring.score(m1 + m2, answers)
    est = scoring.section_score(result, route, subject)
    return {"route": route, "right": result["right"], "asked": result["asked"], "low": est["low"], "high": est["high"],
            "mid": (est["low"] + est["high"]) / 2, "centre": est["mid"], "w1": w1, "w2": w2, "pattern": pattern}


def grid(subject: str) -> list[dict]:
    m1 = synthetic(subject, "module1", "m1-")
    forms = {r: synthetic(subject, f"module2_{r}", f"m2{r[0]}-") for r in ("upper", "lower")}
    n = SIZE[subject]
    return [mark(subject, m1, forms.__getitem__, w1, w2, p) for p in PATTERNS for w1 in range(n + 1)
            for w2 in range(n + 1)]


# ------------------------------------------------------------------ API sittings (the whole path)

def api_sittings(cases: dict[str, list[tuple[int, int, str]]]) -> list[dict]:
    from fastapi.testclient import TestClient

    from server import api_tests
    from server.app import app

    out = []
    with TestClient(app) as c:
        for subject, plan in cases.items():
            for i, (w1, w2, pattern) in enumerate(plan):
                H = {"X-Learner": f"a:gsim{subject}{i:03d}"}
                st = c.post("/api/mock/new", headers=H, json={"kind": "section", "subject": subject}).json()
                sid = st["id"]

                def live():
                    return api_tests.questions_of(db.one("SELECT * FROM sessions WHERE id=?", sid))

                def sit(n_wrong):
                    c.post(f"/api/session/{sid}/begin", headers=H)
                    qs = live()
                    wrong = misses(qs, min(n_wrong, len(qs)), pattern)
                    for q in qs:
                        c.post(f"/api/session/{sid}/answer", headers=H,
                               json={"question_id": q["id"], "answer": answer(q, q["id"] not in wrong)})
                    return qs, c.post(f"/api/session/{sid}/finish", headers=H).json()

                m1, _ = sit(w1)
                m2, _ = sit(w2)
                res = c.get(f"/api/session/{sid}/results", headers=H).json()
                e = res["estimate"]
                # the same sitting through the functions the grid calls
                ans = {q["id"]: (None if False else _given(q, q["id"] not in misses(qs_, min(w, len(qs_)), pattern)))
                       for qs_, w in ((m1, w1), (m2, w2)) for q in qs_}
                direct = scoring.section_score(scoring.score(m1 + m2, ans), e["route"], subject)
                out.append({"subject": subject, "w1": w1, "w2": w2, "pattern": pattern, "route": e["route"],
                            "right": res["right"], "asked": res["asked"], "low": e["low"], "high": e["high"],
                            "mid": (e["low"] + e["high"]) / 2, "same_as_direct":
                                (direct["low"], direct["high"]) == (e["low"], e["high"]),
                            "tiers_m2": {t: sum(q["difficulty"] == t for q in m2) for t in RANK}})
    return out


def answer(q: dict, right: bool):
    k = q.get("answer")
    if q["type"] == "mcq":
        idx = "ABCD".index(k)
        return idx if right else (idx + 1) % 4
    return scoring.keys(k)[0] if right else "-99999"


_given = answer


# ------------------------------------------------------------------ the report

def report(subject: str, rows: list[dict]) -> list[str]:
    name = scoring.SECTION_NAME[subject]
    n = 2 * SIZE[subject]
    fails = []
    print(f"\n== {name}: {len(rows)} simulated sittings (grid), {SIZE[subject]} + {SIZE[subject]} questions")
    print(f"{'right':>5} {'share':>6} {'official mid':>12} {'envelope':>10} | {'ours min':>8} {'ours max':>8} "
          f"{'spread-up':>9} {'spread-low':>10}")
    by_right = defaultdict(list)
    for r in rows:
        by_right[r["right"]].append(r)
    for right in range(0, n + 1, 4 if subject == "math" else 6):
        rs = by_right.get(right)
        if not rs:
            continue
        o = official(subject, right, n)
        sp = {route: [r["mid"] for r in rs if r["pattern"] == "spread" and r["route"] == route] for route in ("upper", "lower")}
        fmt = lambda v: f"{statistics.mean(v):.0f}" if v else "-"      # noqa: E731
        print(f"{right:>5} {right / n:>6.0%} {o['mid']:>12.0f} {o['low']:>4}-{o['high']:<5} | "
              f"{min(r['mid'] for r in rs):>8.0f} {max(r['mid'] for r in rs):>8.0f} {fmt(sp['upper']):>9} {fmt(sp['lower']):>10}")

    # monotonic: one more right in either module, same pattern
    idx = {(r["pattern"], r["w1"], r["w2"]): r for r in rows}
    drops = []
    for (p, w1, w2), r in idx.items():
        for nxt in ((p, w1 - 1, w2), (p, w1, w2 - 1)):
            better = idx.get(nxt)
            if better and better["right"] > r["right"] and better["mid"] < r["mid"]:
                drops.append((r, better))
    print(f"monotonic: {len(drops)} cases where one more right answer lowers the score")
    for r, b in drops[:4]:
        print(f"   {r['pattern']}: m1 wrong {r['w1']}, m2 wrong {r['w2']} ({r['route']}) {r['mid']:.0f}  ->  "
              f"m1 wrong {b['w1']}, m2 wrong {b['w2']} ({b['route']}) {b['mid']:.0f}")
    if drops:
        fails.append(f"{name}: monotonic ({len(drops)})")

    # route: same right, upper never below lower
    inv = []
    for right, rs in by_right.items():
        ups = [r for r in rs if r["route"] == "upper"]
        lows = [r for r in rs if r["route"] == "lower"]
        if ups and lows and min(u["mid"] for u in ups) < max(lo["mid"] for lo in lows):
            u = min(ups, key=lambda r: r["mid"])
            lo = max(lows, key=lambda r: r["mid"])
            inv.append((right, u, lo))
    print(f"route: {len(inv)} counts of right answers where an upper-route sitting scores below a lower-route one")
    for right, u, lo in sorted(inv, key=lambda t: t[2]["mid"] - t[1]["mid"], reverse=True)[:4]:
        print(f"   {right} right: upper ({u['pattern']}, m1 wrong {u['w1']}) {u['mid']:.0f} < lower "
              f"({lo['pattern']}, m1 wrong {lo['w1']}) {lo['mid']:.0f}")
    if inv:
        fails.append(f"{name}: route ({len(inv)})")

    # official: spread mistakes against the official table
    diffs, outside = [], []
    for r in rows:
        if r["pattern"] != "spread":
            continue
        o = official(subject, r["right"], r["asked"])
        if r["route"] == "lower":          # the Technical Manual's ceiling for the lower route, CB's own number too
            o = {k: min(v, scoring.LOWER_ROUTE_CEILING) if k != "raw" else v for k, v in o.items()}
        diffs.append(r["mid"] - o["mid"])
        if abs(r["mid"] - o["mid"]) > TOL or not (o["low"] - ENVELOPE_PAD <= r["mid"] <= o["high"] + ENVELOPE_PAD):
            outside.append((r, o))
    print(f"official: ours minus official mid over spread sittings: mean {statistics.mean(diffs):+.0f}, "
          f"mean absolute {statistics.mean(map(abs, diffs)):.0f}, worst {max(diffs, key=abs):+.0f}; "
          f"{len(outside)} of {len(diffs)} off by more than {TOL} or outside the envelope")
    for r, o in sorted(outside, key=lambda t: abs(t[0]["mid"] - t[1]["mid"]), reverse=True)[:4]:
        print(f"   {r['right']}/{r['asked']} right ({r['route']}, m1 wrong {r['w1']}): ours {r['mid']:.0f}, "
              f"official {o['mid']:.0f} ({o['low']}-{o['high']})")
    if outside:
        fails.append(f"{name}: official ({len(outside)} of {len(diffs)})")

    top = idx[("spread", 0, 0)]
    print(f"perfect: every question right gives {top['low']}-{top['high']} (official 790-800 or 800-800)")
    if top["high"] != 800:
        fails.append(f"{name}: perfect ({top['low']}-{top['high']})")
    return fails


def fairness(subject: str, trials: int = 200) -> tuple[list[tuple], list[str]]:
    import math
    import random
    rnd = random.Random(7)
    B = {"easy": -1.0, "medium": 0.0, "hard": 1.0}
    m1 = synthetic(subject, "module1", "m1-")
    forms = {r: synthetic(subject, f"module2_{r}", f"m2{r[0]}-") for r in ("upper", "lower")}
    rows, bad = [], []
    for a10 in range(-30, 41, 5):
        a = a10 / 10
        got = {"upper": [], "lower": [], "routed": []}
        for _ in range(trials):
            ans1 = {q["id"]: 0 if rnd.random() < 1 / (1 + math.exp(-(a - B[q["difficulty"]]))) else 1 for q in m1}
            routed = scoring.route_after(sum(v == 0 for v in ans1.values()), len(m1))
            for route in ("upper", "lower"):
                m2 = forms[route]
                ans = {**ans1, **{q["id"]: 0 if rnd.random() < 1 / (1 + math.exp(-(a - B[q["difficulty"]]))) else 1
                                  for q in m2}}
                v = scoring.section_score(scoring.score(m1 + m2, ans), route, subject)["mid"]
                got[route].append(v)
                if route == routed:
                    got["routed"].append(v)
        up, lo, rt = (statistics.mean(got[k]) for k in ("upper", "lower", "routed"))
        rows.append((a, rt, up, lo))
        if lo < scoring.LOWER_ROUTE_CEILING - 5 and up < lo - 5:
            bad.append(f"skill {a:+.1f}: routed up {up:.0f} < routed down {lo:.0f}")
    bad += [f"skill {b[0]:+.1f}: {b[1]:.0f} after {c[1]:.0f}" for c, b in zip(rows, rows[1:]) if b[1] < c[1] - 1e-9]
    return rows, bad


def main() -> int:
    fails = []
    for subject in ("math", "rw"):
        mix = TIERS[subject]["module1"]
        want = {t: n / sum(mix.values()) for t, n in mix.items()}
        if any(abs(scoring.TIER_REF[subject][t] - want[t]) > 1e-9 for t in want):
            fails.append(f"scoring.TIER_REF[{subject}] is not module 1's tier mix {mix}")
    for subject in ("math", "rw"):
        fails += report(subject, grid(subject))
        rows, bad = fairness(subject)
        print("fairness (skill: as routed, routed up / routed down): " +
              "  ".join(f"{a:+.1f}: {r:.0f} ({u:.0f}/{lo:.0f})" for a, r, u, lo in rows))
        if bad:
            fails.append(f"{scoring.SECTION_NAME[subject]}: fairness ({'; '.join(bad[:3])})")
    if "--quick" not in sys.argv:
        cases = {s: [(0, 0, "spread"), (2, 4, "spread"), (5, 5, "hard"), (8, 3, "easy"), (9, 0, "spread"),
                     (12, 12, "spread"), (20, 20, "spread")] for s in ("math", "rw")}
        got = api_sittings(cases)
        print("\n== API sittings (fresh sections through /api/mock/new, routed, handed in, results read)")
        for g in got:
            o = official(g["subject"], g["right"], g["asked"])
            print(f"   {g['subject']:>4} m1 wrong {g['w1']:>2} m2 wrong {g['w2']:>2} {g['pattern']:>6}: {g['right']}/{g['asked']} "
                  f"{g['route']:>5} -> {g['low']}-{g['high']} (official {o['low']}-{o['high']}, mid {o['mid']:.0f})"
                  f"{'' if g['same_as_direct'] else '  DIFFERS FROM THE DIRECT SCORE'}")
        bad = [g for g in got if not g["same_as_direct"]]
        if bad:
            fails.append(f"API: {len(bad)} sittings scored differently from scoring.score + section_score")
    print("\n" + ("FAIL: " + "; ".join(fails) if fails else "all checks pass"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
