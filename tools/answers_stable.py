"""Existing math templates keep their questions and answers (meeting 2026-12-07 rule: "Existing template ids and
their answers do not change").

    PYTHONPATH=. .venv/bin/python tools/answers_stable.py snapshot   once, before the meeting's template edits
    PYTHONPATH=. .venv/bin/python tools/answers_stable.py check [--topic SLUG]   fails if any snapshot template is gone or makes
                                                                     a different stem, option, answer, key, figure,
                                                                     table, format or difficulty at a snapshot seed

The trap names (reasons) and the rationale are left out on purpose: task 5 corrects wrong trap names in place.
Everything a student answers stays byte-identical, so saved questions, notes and reviews regenerate the same item.
Use it next to `tools/math_wave.py status`, whose 'stable' line also covers reasons; the templates whose names were
corrected are listed in spec/math/m2/allowed_changes.txt so that line stays green, and this check covers them instead.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

from satbank.registry import generate, templates

SNAP = pathlib.Path("spec/meeting-2026-12-07/answers_snapshot.json")
SEEDS = list(range(20)) + list(range(503, 100_060, 503))


def fingerprint(name: str, seed: int) -> str:
    try:
        it = generate(name, seed)
    except Exception as exc:                                        # noqa: BLE001
        return f"ERR {type(exc).__name__}"
    blob = json.dumps([it.stem, it.choices, it.answer, str(it.key), it.figure, it.table, it.fmt, it.difficulty],
                      default=str)
    return hashlib.sha1(blob.encode()).hexdigest()[:16]


def names(only: str | None = None) -> list[str]:
    return sorted(n for n in templates() if not n.startswith("rw_") and (not only or n.startswith(only)))


if __name__ == "__main__":
    if sys.argv[1] == "snapshot":
        if SNAP.exists() and "--force" not in sys.argv:
            sys.exit(f"{SNAP} exists; it is the baseline, so it is never overwritten without --force")
        out = {n: [fingerprint(n, s) for s in SEEDS] for n in names()}
        SNAP.write_text(json.dumps(out))
        print(f"snapshot: {len(out)} templates x {len(SEEDS)} seeds")
    else:
        snap = json.loads(SNAP.read_text())
        live = set(templates())
        # check --topic <slug> limits it to one topic's templates
        topic = sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--topic" else None
        from satbank.registry import topic_of
        mine = [n for n in snap if not topic or (n in live and topic_of(n) == topic)]
        bad = [f"{n} was removed or renamed" for n in mine if n not in live]
        bad += [f"{n} makes a different question or answer at an old seed" for n in mine
                if n in live and [fingerprint(n, s) for s in SEEDS] != snap[n]]
        print("\n".join(bad) if bad else f"answers stable: {len(mine)} templates")
        sys.exit(1 if bad else 0)
