"""Print cases as a reader sees them: every text slot at the low corner, the high corner and a middle draw, and the
derived values across all corners. Writers and reviewers read this, not the source.

  python -m satbank.scenarios.render [--structure S] [--id CASE_ID] [--file cases/two_item_w4.py]
"""

from __future__ import annotations

import argparse
import itertools
import random
import sys

from . import ORIGIN, STRUCTURES, all_cases, fill, placeholders

__all__ = ["corners", "mid", "render_case"]


def ranged(case) -> list[str]:
    return [r for r, role in case.roles.items() if role.grid()]


def corners(case, cap: int = 256) -> list[dict]:
    """Every combination of each ranged role at its lowest and highest value."""
    names = ranged(case)
    ends = [(case.roles[r].grid()[0], case.roles[r].grid()[-1]) for r in names]
    out = []
    for combo in itertools.product(*ends):
        out.append(dict(zip(names, combo)))
        if len(out) >= cap:
            break
    return out


def mid(case, seed: int = 0) -> dict:
    rng = random.Random(seed)
    return {r: (g := case.roles[r].grid())[rng.randrange(len(g))] for r in ranged(case)}


def render_slots(case, values: dict) -> dict:
    """Every text slot filled; a role with no range takes the structure's derived value of that name."""
    c = STRUCTURES[case.structure]
    if c.derive and values:
        try:
            values = {**{k: v for k, v in c.derive(case, values).items() if k in case.roles}, **values}
        except Exception:                                                 # noqa: BLE001
            pass
    out = {}
    for slot, text in case.text.items():
        extra = {k: "Rosa" for k in placeholders(text) if k == "name"}
        out[slot] = fill(case, slot, values, **extra)
    return out


def render_case(case) -> str:
    c = STRUCTURES[case.structure]
    lines = [f"{case.id}  [{case.structure}, {case.domain}, {case.since}]  {case.actor} {case.scene}"]
    for r, role in case.roles.items():
        rng = f"{role.lo} to {role.hi} step {role.step}" if role.grid() else "(no range)"
        per = f" per {role.per}" if getattr(role, "per", None) else ""
        lines.append(f"   {r:9s} {role.label}: {rng} {role.unit}{per}  kind={role.kind or '-'}")
    cs = corners(case)
    for tag, values in (("low", cs[0]), ("high", cs[-1]), ("draw", mid(case))):
        for slot, text in render_slots(case, values).items():
            lines.append(f"   {tag:4s} {slot:10s} {text}")
    if c.derive:
        derived: dict = {}
        for v in cs:
            try:
                for k, x in c.derive(case, v).items():
                    derived.setdefault(k, []).append(float(x))
            except Exception as exc:                                  # noqa: BLE001
                lines.append(f"   DERIVE FAILS at {v}: {exc}")
                break
        for k, xs in derived.items():
            lines.append(f"   derived {k}: {min(xs):,.4g} to {max(xs):,.4g}")
    lines.append(f"   note: {case.note}   model: {', '.join(case.model)}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--structure")
    ap.add_argument("--id")
    ap.add_argument("--file", help="only cases defined in this cases/ module, e.g. two_item_w4")
    a = ap.parse_args()
    shown = 0
    for s, cases in sorted(all_cases().items()):
        if a.structure and s != a.structure:
            continue
        for case in cases:
            if a.id and case.id != a.id:
                continue
            if a.file and not any(o.endswith(a.file.replace(".py", "").split("/")[-1]) for o in ORIGIN[case.id]):
                continue
            print(render_case(case))
            print()
            shown += 1
    print(f"{shown} cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
