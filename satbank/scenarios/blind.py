"""Make a blind-solve packet for new scenario templates: the items as a student sees them, with no key, no reasons
and no case id, and the key in a separate file that only the reviewer opens.

  SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.blind \
      --out <scratch>/blind/<slug> le2.coefficient_gridin_alt2 [more templates ...]

Per template, 40 items: one per case where the template takes `case_id=` (up to 20, so every situation is seen),
then random seeds from 0 to 99,999 to make 40. Writes <out>/items.md (give this to the blind solver) and
<out>/key.json (never to the solver).
"""

from __future__ import annotations

import argparse
import inspect
import json
import pathlib
import random
import sys

from satbank.registry import generate, templates


def packet(name: str, n: int = 40, seed: int = 7) -> list:
    fn = templates()[name]
    rng = random.Random(seed)
    items, used = [], set()
    if "case_id" in inspect.signature(fn).parameters:
        from . import all_cases
        ids = [c.id for cs in all_cases().values() for c in cs]
        rng.shuffle(ids)
        for cid in ids:
            if len(items) >= n // 2:
                break
            for s in range(5):
                try:
                    it = generate(name, rng.randrange(100_000), case_id=cid)
                except Exception:                                         # noqa: BLE001
                    continue
                items.append(it)
                break
    while len(items) < n:
        s = rng.randrange(100_000)
        if s in used:
            continue
        used.add(s)
        try:
            items.append(generate(name, s))
        except Exception:                                                 # noqa: BLE001
            continue
    return items


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("templates", nargs="+")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lines, key = ["# Blind solve: answer every item from the page alone. Do not open key.json.", ""], {}
    k = 0
    for name in a.templates:
        for it in packet(name, a.n):
            k += 1
            qid = f"Q{k:03d}"
            lines.append(f"## {qid}  ({'grid-in' if it.fmt == 'spr' else 'multiple choice'})")
            if it.figure:
                lines.append(f"[figure: {getattr(it, 'figure_alt', None) or 'see the rendered preview'}]")
            if it.table:
                lines += [" | ".join(str(c) for c in row) for row in it.table]
            lines.append(it.stem)
            for letter, choice in zip("ABCD", it.choices):
                lines.append(f"{letter}) {choice}")
            lines.append("")
            key[qid] = {"template": name, "seed": it.seed, "answer": it.answer,
                        "case": (it.params or {}).get("case"), "difficulty": it.difficulty}
    (out / "items.md").write_text("\n".join(lines))
    (out / "key.json").write_text(json.dumps(key, indent=1))
    print(f"{k} items -> {out / 'items.md'} (solver) and {out / 'key.json'} (reviewer only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
