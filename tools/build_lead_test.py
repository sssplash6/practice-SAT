"""Freeze the one mock test new leads sit (the /mock/ portal, server/api_lead.py).

A full SAT in Bluebook's shape: Reading and Writing (module 1, then the harder or easier
module 2), a 10-minute break, then Math the same way. Built once from the live bank and
written with its answer keys to server/lead_test.json, so every lead sits the same paper.
Re-running it makes a new paper: leads already past module 1 keep the ids they were
given, so only rebuild between intakes.

    PYTHONPATH=. python3 tools/build_lead_test.py [--seed-learner NAME]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from server import blueprint, practice                          # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent.parent / "server" / "lead_test.json"
BREAK_S = 600


def section(subject: str, who: str) -> dict:
    b = practice.Builder(f"{who}:{subject}", set(), set())
    m1 = blueprint.module("module1", b, subject=subject)
    # a math template module 1 used would come back as the same wording with new numbers
    avoid = {q["key"] for q in m1} if subject == "math" else set()
    out = {"subject": subject, "seconds": blueprint.SPEC[subject]["module_seconds"], "module1": m1}
    for route in ("upper", "lower"):
        out["module2_" + route] = blueprint.module("module2_" + route, b, subject=subject, avoid=avoid)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-learner", default="lead-test", help="where the builder starts in the seed space")
    a = ap.parse_args()
    test = {"built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "break_s": BREAK_S,
            "sections": [section("rw", a.seed_learner), section("math", a.seed_learner)]}
    for s in test["sections"]:
        for k in ("module1", "module2_upper", "module2_lower"):
            assert s[k], f"{s['subject']} {k} came out empty"
            print(f"{s['subject']:4} {k:14} {len(s[k])} questions")
    OUT.write_text(json.dumps(test, ensure_ascii=False, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
