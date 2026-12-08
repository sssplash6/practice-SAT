"""Math wave gate (spec/math/<wave>/RUNBOOK.md; MATH_WAVE picks the wave, default m2; m1 closed 2026-11-19).
Run from the repo root with PYTHONPATH=.

  python3 tools/math_wave.py snapshot spec/math/m2/snapshot.json   once, before any template changes
  python3 tools/math_wave.py status [--topic SLUG]                   every wake; ends COMPLETE or CONTINUE

status checks four things:
  stable   every template in the snapshot still makes byte-identical items at the snapshot seeds
           (students' saved questions, notes, reports and reviews regenerate from template + seed);
           only templates listed in <wave>/allowed_changes.txt may differ
  variety  every snapshot template with fewer than LOW distinct openings has a family (itself plus
           its <name>_alt<k> / _easy<k> / _med<k> / _hard<k> siblings) with at least FAMILY openings, or is
           listed in <wave>/exempt.txt
  easy     every topic draws at least EASY of its items easy (each template weighted equally; a serving sibling,
           satbank/serving.py, is left out since it is only ever drawn in its parent's place)
  medium   every topic draws at least MEDIUM of its items medium (same weighting)
  hard     every topic draws at least HARD of its items hard (same weighting)
  served   no draw of a template new since the snapshot is skipped by server/drill.py pinned() (it
           would reproduce an official stem, so practice never serves it), and no draw of any
           template has an em dash. Needs the server deps: run with .venv/bin/python, SATF_EMAIL_ONLY=0
  bluebook every item of material/bluebook/transcript.json is encoded (topics/<slug>/bluebook.py ALL)
           and reproduced, or excluded with a reason (EXCLUDED); at most 15% excluded overall
"""
from __future__ import annotations

import collections, hashlib, importlib, json, os, pathlib, re, sys, types

from satbank import check
from satbank.registry import generate, templates, topic_of

WAVE = pathlib.Path("spec/math") / os.environ.get("MATH_WAVE", "m2")
SNAP_SEEDS = list(range(20)) + list(range(503, 100_060, 503))   # practice starts anywhere in 0..99,999
LOW, FAMILY, EASY, MEDIUM, HARD, SEEDS = 4, 8, 0.30, 0.30, 0.30, 60
TESTS, PER_MODULE = range(4, 12), 27


def math_templates() -> list[str]:
    return sorted(n for n in templates() if not n.startswith("rw_"))


def fingerprint(name: str, seed: int) -> str:
    try:
        it = generate(name, seed)
    except Exception as exc:                                        # noqa: BLE001
        return f"ERR {type(exc).__name__}"
    blob = json.dumps([it.stem, it.choices, it.answer, str(it.key), it.figure, it.table,
                       it.fmt, it.difficulty, it.rationale, it.reasons], default=str)
    return hashlib.sha1(blob.encode()).hexdigest()[:16]


def family(name: str) -> str:
    return re.sub(r"_(alt|easy|med|hard)\d*$", "", name)


def opening(stem: str) -> str:
    return " ".join(re.sub(r"\$?\d[\d.,]*%?", "#", stem).split()[:6])


def listed(path: pathlib.Path) -> set[str]:
    return {l.split()[0] for l in path.read_text().splitlines() if l.strip() and not l.startswith("#")} \
        if path.exists() else set()


def draws(names: list[str]):
    """name -> (openings, tier counter, pinned draws, em dash draws) over SEEDS seeds, audit off for
    speed (the topic check audits)."""
    from server import drill
    params, stems = drill._pinned()
    out = {}
    for n in names:
        ops, tiers, pin, dash = set(), collections.Counter(), 0, 0
        for s in range(SEEDS):
            try:
                it = generate(n, s, verify=False)
            except Exception:                                       # noqa: BLE001
                continue
            ops.add(opening(it.stem)); tiers[it.difficulty] += 1
            pin += (n, drill._frozen(getattr(it, "params", None) or {})) in params or drill._flat(it.stem) in stems
            dash += "\u2014" in json.dumps([it.stem, it.choices, it.rationale, it.reasons, it.table, it.figure],
                                           default=str, ensure_ascii=False)
        out[n] = (ops, tiers, pin, dash)
    return out


def bluebook(slugs: set[str], full: bool) -> list[str]:
    """Per topic: bluebook.py reproduces its printed answers. full: also coverage and the 15% cap."""
    path = pathlib.Path("material/bluebook/transcript.json")
    want = {f"t{t}.m{m}.{q}" for t in TESTS for m in (1, 2) for q in range(1, PER_MODULE + 1)}
    tr = {r["id"]: r for r in json.loads(path.read_text())["items"]} if path.exists() else {}
    bad = [f"bluebook: {len(want - tr.keys())} of {len(want)} items not transcribed"] \
        if full and want - tr.keys() else []
    seen, excluded = collections.Counter(), 0
    for slug in sorted(slugs):
        try:
            mod = importlib.import_module(f"satbank.topics.{slug}.bluebook")
        except ModuleNotFoundError:
            continue
        ids = [s.id for s in mod.ALL]
        seen.update(ids); seen.update(list(mod.EXCLUDED)); excluded += len(mod.EXCLUDED)
        bad += [f"bluebook {slug}: excluded {i} needs a reason" for i, why in mod.EXCLUDED.items() if len(why) < 30]
        key = {"items": [{"id": i, "cb_id": i, "answer": tr[i]["answer"]} for i in ids if i in tr]}
        res = check._acceptance(types.SimpleNamespace(sources=mod.ALL), key, tr)
        if not res.ok:
            bad += [f"bluebook {slug}: {res.stat}"] + [f"  {d}" for d in res.detail]
    if not full:
        return bad
    bad += [f"bluebook: {i} encoded or excluded {n} times" for i, n in seen.items() if n > 1]
    missing = sorted(set(tr) - set(seen))
    if missing:
        bad.append(f"bluebook: {len(missing)} transcribed items in no topic's bluebook.py, e.g. {missing[:5]}")
    if excluded > 0.15 * max(len(tr), 1):
        bad.append(f"bluebook: {excluded} of {len(tr)} excluded, the cap is 15%")
    return bad


def status(only: str | None) -> int:
    snap = json.loads((WAVE / "snapshot.json").read_text())
    names = [n for n in math_templates() if not only or topic_of(n) == only]
    bad = []
    allowed, live = listed(WAVE / "allowed_changes.txt"), templates()
    for n, prints in snap.items():
        if n not in live:
            bad += [] if only else [f"stable: {n} was removed or renamed"]
        elif (not only or topic_of(n) == only) and n not in allowed \
                and [fingerprint(n, s) for s in SNAP_SEEDS] != prints:
            bad.append(f"stable: {n} makes different items at old seeds")
    d = draws(names)
    exempt, fam = listed(WAVE / "exempt.txt"), collections.defaultdict(set)
    for n, (ops, *_) in d.items():
        fam[family(n)] |= ops
    low = [n for n in names if n in snap and len(d[n][0]) < LOW]
    bad += [f"variety: {n} family has {len(fam[n] | d[n][0])} openings (need {FAMILY})"
            for n in low if n not in exempt and len(fam[n] | d[n][0]) < FAMILY]
    by_topic = collections.defaultdict(collections.Counter)
    # A serving sibling (satbank/serving.py: a task-3 scenario variant or a task-5 corrected sibling) is drawn only
    # in its parent's place, so the tier mix students meet is the parent's; weighting it as a template of its own
    # would move the floors with no change in what is served (meeting 2026-12-07).
    try:
        from satbank.serving import siblings
        swapped = siblings()
    except ImportError:
        swapped = set()
    for n, (_, tiers, *_) in d.items():
        if n in swapped:
            continue
        total = sum(tiers.values()) or 1
        by_topic[topic_of(n)].update({k: v / total for k, v in tiers.items()})
    for t, c in sorted(by_topic.items()):
        share = c["easy"] / sum(c.values())
        if share < EASY:
            bad.append(f"easy: {t} draws {share:.0%} easy (need {EASY:.0%})")
        for tier, floor in (("medium", MEDIUM), ("hard", HARD)):
            if c[tier] / sum(c.values()) < floor:
                bad.append(f"{tier}: {t} draws {c[tier] / sum(c.values()):.0%} {tier} (need {floor:.0%})")
    bad += [f"served: {n} has {pin} of {SEEDS} draws skipped as official stems" for n, (_, _, pin, _) in d.items()
            if pin and n not in snap]
    bad += [f"served: {n} has an em dash in {dash} of {SEEDS} draws" for n, (*_, dash) in d.items() if dash]
    bad += bluebook({only} if only else set(by_topic), full=not only)
    print(f"templates {len(names)} (snapshot {len(snap)}), low-variety snapshot templates {len(low)}, "
          f"exempt {len(exempt & set(low))}")
    print("\n".join(bad) if bad else "all checks pass")
    print("CONTINUE" if bad else "COMPLETE")
    return 1 if bad else 0


if __name__ == "__main__":
    assert family("pct.of_alt2") == family("pct.of_easy") == family("pct.of_hard1") == family("pct.of_med2") == family("pct.of") == "pct.of"
    assert opening("There are 750 blocks in a container. Of these") == "There are # blocks in a"
    if sys.argv[1] == "snapshot":
        out = {n: [fingerprint(n, s) for s in SNAP_SEEDS] for n in math_templates()}
        pathlib.Path(sys.argv[2]).write_text(json.dumps(out))
        print(f"snapshot: {len(out)} templates x {len(SNAP_SEEDS)} seeds")
    else:
        sys.exit(status(sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--topic" else None))
