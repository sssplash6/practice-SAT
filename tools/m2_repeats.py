"""Does a sitting's module 2 show module 1's questions again? Measured on every path that builds one.

    PYTHONPATH=. .venv/bin/python tools/m2_repeats.py [--n 40] [--only section-math,paper-weekly-math]

Each path is driven in-process through the real builders (server/api_tests.py, blueprint, papers,
compete, sets) against a throwaway database, never the live one. Between module 1 and module 2 the
sitting's module 1 is remembered the way /begin does (api_tests._remember), so module 2's builder sees
what a real one sees. Per sitting, each measure counts module 2 questions that match some module 1
question by:

  template  the same template id
  family    the same family (blueprint.family: _alt/_easy/_med/_hard<k> stripped until stable, a serving
            sibling counted as its parent's)
  stem      the same whole stem once numbers are masked
  stem8     the same first 8 masked words of the stem (near-same wording)
  kind      the same audit kind (item.params['kind']); a topic-level tag, reported, never failing
  item      the same exact item: (template, seed) or the whole rendered question
  rw_id     R&W: the same written item id
  passage   R&W: the same passage
  dup2      inside module 2: questions whose family module 2 already showed (a swap must not pick one twice)

Math fails on template, family, stem, item and dup2; R&W on item, rw_id and passage (an R&W template is a
question type and its stems are shared wording, so those columns are shown for R&W but never fail).
stem8 never fails: across families it is mostly the SAT's shared wording ("the function f is defined by
f(x) = ...", "in the right triangle shown, what is the value of ..."); its top pairs are listed to read.

Paths: section (Math and R&W, Test-day and Training, harder/easier module 1; a full SAT is an R&W section
then a Math section), paper (weekly Math and R&W, the launch papers #1-#7), the archive shelf (mocks.json),
twin, shared test (exact and fresh), the Season Final, and /api/exports/test.
Exits 1 when any path has a failing repeat.
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import pathlib
import re
import statistics
import sys
import tempfile
import time

os.environ.setdefault("SATF_EMAIL_ONLY", "0")
os.environ.pop("SATF_SMTP_HOST", None)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

_TMP = tempfile.TemporaryDirectory(prefix="m2_repeats_")
from server import db  # noqa: E402

db.DB_PATH = pathlib.Path(_TMP.name) / "m2.db"

MEASURES = ("template", "family", "stem", "stem8", "kind", "item", "rw_id", "passage", "dup2")
FAIL = {"math": ("template", "family", "stem", "item", "dup2"), "rw": ("item", "rw_id", "passage")}
_NUM = re.compile(r"[-−]?\$?\d[\d.,]*%?")


def family(name: str) -> str:
    """blueprint.family: a serving sibling is its parent's, and stacked suffixes all go."""
    from server import blueprint
    return blueprint.family(name)


def masked(stem: str) -> str:
    return " ".join(_NUM.sub("#", (stem or "").lower()).split())


@functools.lru_cache(maxsize=None)
def _item(key: str, seed: int):
    from server import practice
    return practice.generate(key, seed)


def _face(q: dict) -> dict:
    from server import practice
    it = _item(q["key"], q["seed"])
    stem = masked(it.stem)
    return {"template": q["key"], "family": family(q["key"]), "stem": stem,
            "stem8": " ".join(stem.split()[:8]), "kind": (it.params or {}).get("kind"),
            "item": practice.question_hash(it), "pair": (q["key"], q["seed"]),
            "rw_id": it.source_id if it.text else None, "passage": it.text or None}


def compare(m1: list[dict], m2: list[dict]) -> tuple[dict[str, int], list[tuple]]:
    """Per measure, how many module 2 questions match some module 1 question; and the matches."""
    f1 = [_face(q) for q in m1 if "key" in q]
    f2 = [_face(q) for q in m2 if "key" in q]
    sets = {m: {f[m] for f in f1 if f[m] is not None} for m in MEASURES[:-1]}
    pairs = {f["pair"] for f in f1}
    out = dict.fromkeys(MEASURES, 0)
    hits = []
    inside: set[str] = set()
    for f in f2:
        if f["family"] in inside:
            out["dup2"] += 1
            hits.append(("dup2", f["template"], f["family"]))
        inside.add(f["family"])
        for m in MEASURES[:-1]:
            hit = f[m] is not None and f[m] in sets[m]
            if m == "item":
                hit = hit or f["pair"] in pairs
            if hit:
                out[m] += 1
                hits.append((m, f["template"], next(g["template"] for g in f1
                                                    if g[m] == f[m] or (m == "item" and g["pair"] == f["pair"]))))
    return out, hits


# ------------------------------------------------------------------ the paths

def _remember(learner: str, qs: list[dict]) -> None:
    """As api_tests._remember does at /begin."""
    from server import drill, practice
    db.remember(learner, [{"key": q["key"], "seed": q["seed"],
                           "stem_hash": drill._hash_of(q) if q.get("text") else practice.stem_hash(q["stem"])}
                          for q in qs if "key" in q], "2026-01-01T00:00:00+00:00")


def _avoid(m1: list[dict], subject: str):
    """What api_tests._module2 passes as avoid."""
    from server import api_tests
    return api_tests.m2_avoid(m1, subject)


def section(subject: str, training: bool = False, m1_forms=("module1",)):
    """kind section (and each part of a full SAT): fresh_module for module 1, then _module2's fresh branch."""
    from server import api_tests

    def run(i: int):
        learner = f"m2r:sec:{subject}:{int(training)}:{'-'.join(m1_forms)}:{i}"
        m1 = api_tests.fresh_module(learner, m1_forms[i % len(m1_forms)], training, subject)
        _remember(learner, m1)
        for route in ("lower", "upper"):
            yield route, m1, api_tests.fresh_module(learner, "module2_" + route, training, subject,
                                                    _avoid(m1, subject))
    return run


def paper(slot_lists: list[dict], subject: str):
    """kind paper: twin_slots of the paper's module 1, then of its module 2 with avoid (as _module2)."""
    from server import api_tests, blueprint

    def run(i: int):
        learner = f"m2r:paper:{subject}:{id(slot_lists)}:{i}"
        p = slot_lists[i % len(slot_lists)]
        m1 = blueprint.twin_slots(p["module1"], api_tests._twin_builder(learner), "m1")
        _remember(learner, m1)
        for route in ("lower", "upper"):
            yield route, m1, blueprint.twin_slots(p["module2_" + route], api_tests._twin_builder(learner),
                                                  blueprint.PREFIX["module2_" + route], avoid=_avoid(m1, subject))
    return run


def _mocks() -> list[dict]:
    from server import papers
    return sorted(json.loads(papers.MOCKS_PATH.read_text())["mocks"], key=lambda m: m["id"])


def shelf():
    """A new archive shelf sitting (/api/mock/{num}): module 1 from mocks.json, module 2 the shelf's with the
    positions that repeat module 1 swapped (api_tests.shelf_module2, the _module2 shelf branch)."""
    from server import api_tests
    mocks = _mocks()
    api_tests.MOCKS.update({m["id"]: m for m in mocks})     # app.py's startup fills it

    def run(i: int):
        m = mocks[i % len(mocks)]
        learner = f"m2r:shelf:{i}"
        _remember(learner, m["module1"])
        for route in ("lower", "upper"):
            yield route, m["module1"], api_tests.shelf_module2(learner, m["id"], route, _avoid(m["module1"], "math"))
    return run


def twin(subject: str):
    """kind twin of a finished section: module 1 twinned, module 2 twinned from the source's (route kept)
    with module 1's avoid (the _module2 twin_source branch)."""
    from server import api_tests, blueprint
    src = section(subject)

    def run(i: int):
        owner_runs = list(src(10_000 + i))
        learner = f"m2r:twin:{subject}:{i}"
        _, s1, _ = owner_runs[0]
        m1 = blueprint.twin(s1, api_tests._twin_builder(learner))
        _remember(learner, m1)
        for route, _, s2 in owner_runs:
            yield route, m1, blueprint.twin(s2, api_tests._twin_builder(learner), avoid=_avoid(m1, subject))
    return run


def shared(subject: str, exact: bool):
    """kind shared (a test set from a section sitting): the set's module 1 and module 2 pairs, exact or
    fresh twins (sets._twins), then _module2's share branch (blueprint.unrepeat with module 1's avoid)."""
    from server import api_tests, blueprint, sets
    src = section(subject)

    def run(i: int):
        for route, s1, s2 in src(20_000 + i):
            learner = f"m2r:share:{subject}:{int(exact)}:{route}:{i}"
            items = [[q["key"], q["seed"]] for q in s1 + s2]
            if not exact:
                slots = [[q["key"], q["difficulty"], q["type"]] for q in s1 + s2]
                items = sets._twins(f"CODE{i}", learner, slots, {tuple(p) for p in items})
            m1 = api_tests._pairs_questions(items[:len(s1)], "m1")
            _remember(learner, m1)
            m2 = api_tests._pairs_questions(items[len(s1):], blueprint.PREFIX["module2_" + route])
            yield route, m1, blueprint.unrepeat(m2, _avoid(m1, subject), api_tests._twin_builder(learner))
    return run


def export(subject: str):
    """/api/exports/test?route=both (a printable test): api_exports.section_modules, one Builder."""
    from server import api_exports, practice

    def run(i: int):
        b = practice.Builder(f"export:m2r:{subject}:{i}", set(), set())
        m1, up, low = api_exports.section_modules(subject, ["module1", "module2_upper", "module2_lower"], b)
        yield "upper", m1, up
        yield "lower", m1, low
    return run


def final(cids: list[str]):
    """The Season Final: compete.final_slots, then compete.twin_questions over module 1's slots and over
    slots_m2[route] with module 1's avoid (the _module2 final branch)."""
    from server import compete
    specs = {}
    for cid in cids:
        m1, m2 = compete.final_slots(cid)
        specs[cid] = {"m1": m1, "m2": m2}

    def run(i: int):
        cid = cids[i % len(cids)]
        learner = f"m2r:final:{i}"
        m1 = compete.twin_questions(learner, cid, specs[cid]["m1"])
        _remember(learner, m1)
        for route in ("lower", "upper"):
            yield route, m1, compete.twin_questions(learner, cid, specs[cid]["m2"][route], start_slot=len(m1) + 1,
                                                    avoid=_avoid(m1, "math"))
    return run, specs


def slot_overlap(m1: list[list], m2: list[list]) -> tuple[int, int]:
    """A slot list's own overlap: module 2 slots whose template / family module 1's slots already hold."""
    t1 = {s[0] for s in m1}
    return sum(s[0] in t1 for s in m2), sum(family(s[0]) in {family(t) for t in t1} for s in m2)


# ------------------------------------------------------------------ running

def measure(name: str, subject: str, run, n: int, rows: list, examples: dict) -> None:
    t = time.time()
    per: dict[str, list[int]] = {m: [] for m in MEASURES}
    sittings = 0
    for i in range(n):
        for route, m1, m2 in run(i):
            got, hits = compare(m1, m2)
            sittings += 1
            for m in MEASURES:
                per[m].append(got[m])
            for h in hits:
                examples.setdefault((name, h[0]), {}).setdefault((h[2], h[1]), 0)
                examples[(name, h[0])][(h[2], h[1])] += 1
    rows.append((name, subject, sittings, per, time.time() - t))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10, help="module 1 builds per path (each meets both module 2s)")
    ap.add_argument("--only", default="", help="comma-separated path names")
    ap.add_argument("--examples", type=int, default=4, help="top (module 1, module 2) template pairs per failing cell")
    args = ap.parse_args()
    t0 = time.time()
    db.init()
    from server import blueprint, compete, papers
    blueprint.abilities()

    weekly = {s: [papers._build(f"paper:2026-W{w:02d}" + ("" if s == "math" else ":rw"), s)["sections"][0]
                  for w in range(40, 44)] for s in ("math", "rw")}
    launch = [{f: papers._slots(m[f]) for f in papers.FORMS}
              for m in sorted(json.loads(papers.MOCKS_PATH.read_text())["mocks"], key=lambda m: m["id"])]
    final_ids = ["final-2027-03-06", "final-2027-05-01"]

    paths = {
        "section-math": ("math", lambda: section("math")),
        "section-math-training": ("math", lambda: section("math", True)),
        "section-math-m1-upper/lower": ("math", lambda: section("math", False, ("module1_upper", "module1_lower"))),
        "section-rw": ("rw", lambda: section("rw")),
        "section-rw-training": ("rw", lambda: section("rw", True)),
        "paper-weekly-math": ("math", lambda: paper(weekly["math"], "math")),
        "paper-launch-math": ("math", lambda: paper(launch, "math")),
        "paper-weekly-rw": ("rw", lambda: paper(weekly["rw"], "rw")),
        "shelf-archive": ("math", shelf),
        "twin-math": ("math", lambda: twin("math")),
        "twin-rw": ("rw", lambda: twin("rw")),
        "shared-exact-math": ("math", lambda: shared("math", True)),
        "shared-fresh-math": ("math", lambda: shared("math", False)),
        "season-final": ("math", lambda: final(final_ids)[0]),
        "export-test-math": ("math", lambda: export("math")),
        "export-test-rw": ("rw", lambda: export("rw")),
    }
    only = [p for p in args.only.split(",") if p]
    rows, examples, notes = [], {}, []
    for name, (subject, make) in paths.items():
        if only and name not in only:
            continue
        n = args.n
        if name == "season-final":
            run, specs = final(final_ids)
            for cid, s in specs.items():
                for r in ("lower", "upper"):
                    notes.append(f"{cid} slots: module2_{r} repeats module 1's template in "
                                 f"{slot_overlap(s['m1'], s['m2'][r])[0]}, family in "
                                 f"{slot_overlap(s['m1'], s['m2'][r])[1]} of 22 slots")
        else:
            run = make()
        measure(name, subject, run, n, rows, examples)
    for label, lists in (("weekly math", weekly["math"]), ("launch (mocks.json: finished shelf sittings read it)", launch),
                         ("weekly rw", weekly["rw"])):
        t = [slot_overlap(p["module1"], p["module2_" + r]) for p in lists for r in ("lower", "upper")]
        notes.append(f"{label} paper slot lists: module 2 holds module 1's template in "
                     f"{statistics.mean(x[0] for x in t):.1f} slots (max {max(x[0] for x in t)}), family in "
                     f"{statistics.mean(x[1] for x in t):.1f} (max {max(x[1] for x in t)})")

    w = max(len(r[0]) for r in rows) + 2
    print(f"{'path':<{w}}{'subj':<6}{'sits':>5}  " + "".join(f"{m:>13}" for m in MEASURES) + "   (mean/max per sitting)")
    failed = []
    for name, subject, sittings, per, secs in rows:
        cells = []
        bad = False
        for m in MEASURES:
            mean, top = statistics.mean(per[m]), max(per[m])
            fails = m in FAIL[subject] and top > 0
            bad |= fails
            cells.append(f"{mean:7.2f}/{top:<3d}{'!' if fails else ' '}")
        print(f"{name:<{w}}{subject:<6}{sittings:>5}  " + " ".join(f"{c:>12}" for c in cells) + f"  {secs:5.1f}s")
        if bad:
            failed.append(name)
    print("\n! = a failing repeat (math: template/family/stem/item/dup2; R&W: item/rw_id/passage); stem8 and kind are shown only")
    for line in notes:
        print("  " + line)
    if args.examples:
        print("\nmost common matches (module 1 template -> module 2 template: sittings):")
        for name, subject, *_ in rows:
            for m in FAIL[subject] + (("stem8",) if subject == "math" else ()):
                top = sorted(examples.get((name, m), {}).items(), key=lambda kv: -kv[1])[:args.examples]
                if top:
                    print(f"  {name} {m}: " + "; ".join(f"{a} -> {b}: {c}" for (a, b), c in top))
    print(f"\n{time.time() - t0:.0f}s; {'repeats on: ' + ', '.join(failed) if failed else 'no path repeats'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
