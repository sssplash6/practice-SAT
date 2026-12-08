"""Scenario measure: which real-world situations math students actually meet (task 3 of
spec/meeting-2026-12-07/TASKS.md, "about 1,000 scenario cases"). Read only: no writes to any
database, no HTTP. Run from the repo root:

  SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python tools/scenario_measure.py
      [--seeds 40] [--sittings 120] [--sets 60] [--top 40] [--json OUT.json] [--templates]

What it does, in order:
  1. Bank. Every math template (registry minus rw_*) is drawn at seeds 0..SEEDS-1. Each draw gets a
     situation label: the earliest "specific" situation word in the stem (farm, store, tank, gym,
     phone plan ...; LEXICON below), else the earliest "generic" one (company, city, student ...),
     else none. A draw with a label is a word problem; a template is a word problem when at least
     half of its draws are. Counts: distinct situations per template, per family
     (tools/math_wave.py family()), per topic; draws that reuse a situation their template already
     showed; the most used situations bank-wide.
  2. Student view. SITTINGS math sections built in process with server/blueprint.py, the way
     api_tests.fresh_module builds them (module 1, then module 2 with blueprint.Avoid.of(module 1) as avoid,
     on one Builder so module 1's items count as seen), plus SITTINGS paper sittings
     (papers._build slots, then blueprint.twin_slots per learner, as api_tests does for a paper).
     Module 2's avoid is blueprint.Avoid.of(module 1), as api_tests.m2_avoid gives a math module 2 (meeting
     2026-12-07 task 3: it carries module 1's situations; phase 1 passed module 1's template ids only).
     Every item is labelled on its own (so a mixed template counts where its draw has a situation).
     Per module (22) and per section (44): how often one situation appears twice or more. JOURNEYS
     learners then sit 5 fresh sections each on one Builder: how many word problems in sections 2 to 5
     repeat a family, or a family in the same situation, met in an earlier section. Also SETS topic
     practice sets of 10 and 20 with a mimic of drill._pick's default path.
  3. Serving. How often each template and family is drawn into a module, parent against
     _alt/_easy/_med/_hard siblings, so the families students meet most can be ranked.

The heuristic is a word list, not a parser. Spot reads of the labels are in
spec/meeting-2026-12-07/notes/scenarios-design.md; pass --templates to print every word-problem
template with its labels for your own spot reads.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import random
import re
import statistics
import sys
import tempfile
import time
import zlib

# never touch a real database: point the server code at a throwaway file before it is imported
os.environ.setdefault("SATF_DB", str(pathlib.Path(tempfile.mkdtemp(prefix="scenario_measure_")) / "none.db"))
os.environ.setdefault("SATF_EMAIL_ONLY", "0")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from satbank.registry import generate, templates, topic_of  # noqa: E402

# ------------------------------------------------------------------ the lexicon
# The labeller lives in satbank/scenarios/situation.py (meeting 2026-12-07 task 3), so serving avoids exactly what
# this measure counts. Unchanged from phase 1; imported here under its old names.
from satbank.scenarios.situation import (  # noqa: E402,F401
    GENERIC, LEX, MATH_PHRASES, MERGE, SPECIFIC, situation)


_NUM = re.compile(r"\$?\d[\d,.]*%?")
_CAP = re.compile(r"(?<=[a-z,;] )[A-Z][a-z]+")


def frame(stem: str) -> str:
    """The first sentence with numbers and mid-sentence capitalised names flattened."""
    first = re.split(r"(?<=[.?])\s", stem.strip(), maxsplit=1)[0]
    return _CAP.sub("N", _NUM.sub("#", first))[:120]


def family(name: str) -> str:
    return re.sub(r"_(alt|easy|med|hard)\d*$", "", name)


# ------------------------------------------------------------------ 1. the bank


def bank(seeds: int) -> dict:
    names = sorted(n for n in templates() if not n.startswith("rw_"))
    per: dict[str, dict] = {}
    for n in names:
        actors, kinds, frames, specific, made = [], [], set(), 0, 0
        for s in range(seeds):
            try:
                it = generate(n, s, verify=False)
            except Exception:                                       # noqa: BLE001
                continue
            made += 1
            actor, kind, spec = situation(it.stem)
            actors.append(actor)
            kinds.append(kind)
            specific += spec
            frames.add(frame(it.stem))
        hit = [x for x in actors if x]
        per[n] = {"topic": topic_of(n), "family": family(n), "draws": made, "labelled": len(hit),
                  "specific": specific, "actors": collections.Counter(hit),
                  "kinds": collections.Counter(x for x in kinds if x), "frames": len(frames),
                  "word": made > 0 and len(hit) >= made / 2}
    return per


def _pct(a, b) -> str:
    return f"{100 * a / b:.1f}%" if b else "n/a"


def _hist(values: list[int]) -> str:
    return (f"median {statistics.median(values)}, mean {statistics.mean(values):.1f}, max {max(values)}; "
            f"1: {sum(d == 1 for d in values)}, 2-3: {sum(2 <= d <= 3 for d in values)}, "
            f"4-7: {sum(4 <= d <= 7 for d in values)}, 8+: {sum(d >= 8 for d in values)}")


def report_bank(per: dict, top: int) -> dict:
    words = {n: p for n, p in per.items() if p["word"]}
    print(f"\n== 1. bank: {len(per)} math templates, {sum(p['draws'] for p in per.values())} draws")
    mixed = [n for n, p in per.items() if not p["word"] and p["labelled"] >= p["draws"] / 10]
    drawn = sum(p["draws"] for p in per.values())
    print(f"word problems: {len(words)} templates ({_pct(len(words), len(per))}) with a situation in at least "
          f"half their draws; mixed (10% to 50%): {len(mixed)}; bare mathematics: {len(per) - len(words) - len(mixed)}. "
          f"Draws with a situation: {sum(p['labelled'] for p in per.values())} of {drawn} "
          f"({_pct(sum(p['labelled'] for p in per.values()), drawn)})")
    fam_t = collections.defaultdict(list)
    for n, p in words.items():
        fam_t[p["family"]].append(n)
    labelled = sum(p["labelled"] for p in words.values())
    out = {"templates": len(per), "word_templates": len(words), "families": len(fam_t), "labelled": labelled}
    for level, what in (("actors", "actors (who or what: farm, orchard, aquarium, gym)"),
                        ("kinds", "kinds (LEXICON lines: farm, tank, store)")):
        dist_t = [len(p[level]) for p in words.values()]
        fam_d = {f: len(set().union(*(per[n][level] for n in ns))) for f, ns in fam_t.items()}
        reuse_t = labelled - sum(dist_t)
        reuse_f = labelled - sum(fam_d.values())
        print(f"\n-- level: {what}")
        print(f"distinct per word-problem template ({seeds_note(per)}): {_hist(dist_t)}")
        print(f"distinct per word-problem family ({len(fam_d)} families): {_hist(list(fam_d.values()))}")
        print(f"draws repeating one their template already showed: {reuse_t} of {labelled} "
              f"({_pct(reuse_t, labelled)}); one their family already showed: {reuse_f} ({_pct(reuse_f, labelled)})")
        topics = collections.defaultdict(list)
        for n, p in per.items():
            topics[p["topic"]].append(n)
        by_topic = {}
        print("per topic: templates, word problems, distinct in topic, labelled draws, share of the top 5, top 4")
        for t, ns in sorted(topics.items()):
            wn = [n for n in ns if per[n]["word"]]
            c = collections.Counter()
            for n in wn:
                c.update(per[n][level])
            tot = sum(c.values())
            top5 = sum(v for _, v in c.most_common(5))
            by_topic[t] = {"templates": len(ns), "word": len(wn), "distinct": len(c), "draws": tot,
                           "top5_share": round(top5 / tot, 3) if tot else None, "top": c.most_common(5)}
            print(f"  {t:40s} {len(ns):3d} {len(wn):3d} {len(c):4d} {tot:5d} {_pct(top5, tot):>6s}  "
                  f"{', '.join(f'{k} {v}' for k, v in c.most_common(4))}")
        allc, tmpl_of = collections.Counter(), collections.defaultdict(set)
        for n, p in words.items():
            allc.update(p[level])
            for k in p[level]:
                tmpl_of[k].add(n)
        print(f"bank-wide: {len(allc)} distinct over {sum(allc.values())} labelled draws; top {top} "
              f"(draws, templates):")
        print("  " + "; ".join(f"{k} {v} ({len(tmpl_of[k])})" for k, v in allc.most_common(top)))
        out[level] = {"per_template": dist_t and statistics.median(dist_t),
                      "per_family": statistics.median(list(fam_d.values())),
                      "template_hist": _hist(dist_t), "family_hist": _hist(list(fam_d.values())),
                      "reuse_template": [reuse_t, labelled], "reuse_family": [reuse_f, labelled],
                      "by_topic": by_topic, "top": [(k, v, len(tmpl_of[k])) for k, v in allc.most_common(top)],
                      "distinct": len(allc), "family_distinct": fam_d}
    dom = collections.Counter()
    for p in words.values():
        for k, v in p["kinds"].items():
            dom[_domain_of(k)] += v
    print("\nby domain: " + "; ".join(f"{k} {_pct(v, sum(dom.values()))}" for k, v in dom.most_common()))
    frames_t = [p["frames"] for p in words.values()]
    print(f"distinct first sentences (numbers and names flattened) per word-problem template: "
          f"median {statistics.median(frames_t)}, mean {statistics.mean(frames_t):.1f}")
    out["domains"] = dom.most_common()
    return out


def seeds_note(per: dict) -> str:
    return f"{max(p['draws'] for p in per.values())} draws each"


_DOMAIN = {canon: dom for _a, canon, dom, _t in LEX.values()}


def _domain_of(canon: str) -> str:
    return _DOMAIN.get(canon, "?")


# ------------------------------------------------------------------ 2. what a student sees


def _label(q: dict, level: int = 0) -> str | None:
    return situation(q["stem"])[level]


def _repeats(labels: list) -> tuple[int, int]:
    """(1 if any situation appears twice, number of items repeating an earlier one)."""
    seen, extra = set(), 0
    for x in labels:
        if x is None:
            continue
        extra += x in seen
        seen.add(x)
    return int(extra > 0), extra


def sittings(n: int) -> dict:
    from server import blueprint, papers, practice
    blueprint.abilities()                                    # the survey every build uses, made once
    out = {"fresh": [], "paper": []}
    traffic = collections.Counter()
    t0 = time.time()
    for i in range(n):
        learner = f"scenario-measure-{i}"
        b = practice.Builder(learner, set(), set())
        m1 = blueprint.module("module1", b, order="shuffle")
        route = "module2_upper" if i % 2 else "module2_lower"
        m2 = blueprint.module(route, b, order="shuffle", avoid=blueprint.Avoid.of(m1))
        out["fresh"].append((m1, m2))
        traffic.update(q["key"] for q in m1 + m2)
        if i < n // 2:                       # papers: one shelf build per salt, sat by two learners each
            built = papers._build(f"scenario-paper-{i}")["sections"][0]
            for k in range(2):
                tb = practice.Builder(f"{learner}-p{k}", set(), set(), dedupe="question")
                p1 = blueprint.twin_slots(built["module1"], tb, "m1")
                avoid = blueprint.Avoid.of(p1)
                p2 = blueprint.twin_slots(built[route], tb, "m2", avoid=avoid)
                out["paper"].append((p1, p2))
    print(f"\n== 2. student view: {n} fresh sections and {len(out['paper'])} paper sittings built in "
          f"{time.time() - t0:.0f} s")
    res = {}
    for path, sits in out.items():
        for li, level in ((0, "actor"), (1, "kind")):
            r = collections.defaultdict(list)
            for m1, m2 in sits:
                for mod in (m1, m2):
                    labs = [_label(q, li) for q in mod]
                    r["word_items"].append(sum(x is not None for x in labs))
                    r["distinct"].append(len({x for x in labs if x}))
                    any_, extra = _repeats(labs)
                    r["m_any"].append(any_)
                    r["m_extra"].append(extra)
                    r["m_family"].append(int(len({family(q["key"]) for q in mod}) < len(mod)))
                labs = [_label(q, li) for q in m1 + m2]
                any_, extra = _repeats(labs)
                r["s_any"].append(any_)
                r["s_extra"].append(extra)
                r["s_word"].append(sum(x is not None for x in labs))
                r["s_distinct"].append(len({x for x in labs if x}))
                pair = collections.Counter(x for x in labs if x)
                r["s_dupes"].extend(k for k, v in pair.items() if v > 1)
            m = statistics.mean
            x = res[f"{path}/{level}"] = {
                "module_word_items": round(m(r["word_items"]), 2), "module_distinct": round(m(r["distinct"]), 2),
                "module_any_repeat": round(m(r["m_any"]), 3), "module_repeat_items": round(m(r["m_extra"]), 2),
                "section_word_items": round(m(r["s_word"]), 2), "section_distinct": round(m(r["s_distinct"]), 2),
                "section_any_repeat": round(m(r["s_any"]), 3), "section_repeat_items": round(m(r["s_extra"]), 2),
                "section_repeated": collections.Counter(r["s_dupes"]).most_common(12),
                "module_same_family_twice": round(m(r["m_family"]), 3),
            }
            print(f"  {path} by {level}: module of 22: {x['module_word_items']} word problems, "
                  f"{x['module_distinct']} distinct, P(one twice) {x['module_any_repeat']:.0%}, "
                  f"repeat items {x['module_repeat_items']}; section of 44: {x['section_word_items']} word "
                  f"problems, {x['section_distinct']} distinct, P(one twice) {x['section_any_repeat']:.0%}, "
                  f"repeat items {x['section_repeat_items']}")
            print(f"      most often twice in a section: "
                  + ", ".join(f"{k} {v}" for k, v in x["section_repeated"]))
        print(f"  {path}: P(two templates of one family in a module) "
              f"{res[path + '/actor']['module_same_family_twice']:.0%}")
    return {"paths": res, "traffic": traffic, "modules": n * 2}


def journeys(n: int, sections: int = 5) -> dict:
    """A learner who sits SECTIONS fresh math sections in a row (one Builder, so nothing is served twice):
    of the word problems in sections 2 onward, how many repeat a family met earlier, the same family in
    the same situation (the "only the numbers changed" experience), or a situation met earlier at all."""
    from server import blueprint, practice
    fam_seen_c = pair_seen_c = actor_seen_c = word_c = 0
    for i in range(n):
        b = practice.Builder(f"scenario-journey-{i}", set(), set())
        fams, pairs, actors = set(), set(), set()
        for k in range(sections):
            m1 = blueprint.module("module1", b, order="shuffle")
            m2 = blueprint.module("module2_upper" if (i + k) % 2 else "module2_lower", b, order="shuffle",
                                  avoid=blueprint.Avoid.of(m1))
            now = []
            for q in m1 + m2:
                actor = situation(q["stem"])[0]
                if actor is None:
                    continue
                f = family(q["key"])
                now.append((f, actor))
                if k:
                    word_c += 1
                    fam_seen_c += f in fams
                    pair_seen_c += (f, actor) in pairs
                    actor_seen_c += actor in actors
            for f, actor in now:
                fams.add(f)
                pairs.add((f, actor))
                actors.add(actor)
    res = {"learners": n, "sections": sections, "word_items_after_first": word_c,
           "family_met_before": round(fam_seen_c / max(word_c, 1), 3),
           "family_and_situation_met_before": round(pair_seen_c / max(word_c, 1), 3),
           "situation_met_before": round(actor_seen_c / max(word_c, 1), 3)}
    print(f"\n   {n} learners x {sections} fresh sections each; of the word problems in sections 2 to {sections}: "
          f"family met before {res['family_met_before']:.0%}, same family in the same situation (actor) met "
          f"before {res['family_and_situation_met_before']:.0%}, situation met before in any family "
          f"{res['situation_met_before']:.0%}")
    return res


def practice_sets(n: int, sizes=(10, 20)) -> dict:
    """A mimic of drill._pick's default path for a one-topic set (no zone, no traps, no repairs):
    least used templates first, tie-broken by crc32(session:template), seven candidates, the least
    similar by practice.penalty plus 3 per named reason."""
    from server import blueprint, practice
    kinds = blueprint.kinds()
    cat = practice.catalogue()["by_topic"]
    math_topics = sorted(t for t in cat if not t.startswith("rw_"))
    rng = random.Random(7)
    out = {(s, li): [] for s in sizes for li in (0, 1)}
    traffic = collections.Counter()
    for i in range(n):
        topic = rng.choice(math_topics)
        pool = cat[topic]
        b = practice.Builder(f"scenario-set-{i}", set(), set())
        salt, used, chosen = f"set{i}", collections.Counter(), []
        for _slot in range(max(sizes)):
            cards = []
            for t in sorted(pool, key=lambda t: (used[t], zlib.crc32(f"{salt}:{t}".encode()))):
                c = b.draw(t, topic)
                if c:
                    cards.append(c)
                if len(cards) >= practice.CANDIDATES:
                    break
            if not cards:
                break
            best = min(cards, key=lambda c: practice.penalty(c, chosen, dict(used))
                       + 3 * len(kinds[c.key]["reasons"]))
            b.keep(best)
            chosen.append(best)
            used[best.key] += 1
        traffic.update(c.key for c in chosen)
        for s in sizes:
            for li in (0, 1):
                labs = [situation(c.item.stem)[li] for c in chosen[:s]]
                out[(s, li)].append(_repeats(labs) + (sum(x is not None for x in labs),))
    print(f"\n   topic practice sets (drill mimic, {n} sets on random math topics):")
    res = {}
    for (s, li), rows in out.items():
        k = f"{s}/{('actor', 'kind')[li]}"
        res[k] = {"any_repeat": round(statistics.mean(r[0] for r in rows), 3),
                  "repeat_items": round(statistics.mean(r[1] for r in rows), 2),
                  "word_items": round(statistics.mean(r[2] for r in rows), 2)}
        print(f"  set of {k}: {res[k]['word_items']} word problems, P(one situation twice) "
              f"{res[k]['any_repeat']:.0%}, repeat items {res[k]['repeat_items']}")
    return {"sets": res, "traffic": traffic}


# ------------------------------------------------------------------ 3. serving


def report_serving(per: dict, traffic: collections.Counter, modules: int, set_traffic: collections.Counter,
                   fam_sit: dict, top: int) -> list[dict]:
    from server import blueprint
    can = blueprint.abilities()
    print(f"\n== 3. serving: {modules} modules, {sum(traffic.values())} items")
    fams = collections.defaultdict(list)
    for n in per:
        fams[per[n]["family"]].append(n)
    parent_rate, sib_rate = [], []
    for f, ns in fams.items():
        if len(ns) < 2 or f not in ns:
            continue
        parent_rate.append(traffic[f])
        sib_rate.extend(traffic[n] for n in ns if n != f)
    if parent_rate:
        print(f"families with siblings: {len(parent_rate)}; module draws per template: parent mean "
              f"{statistics.mean(parent_rate):.2f}, sibling mean {statistics.mean(sib_rate):.2f} "
              "(every template is one entry in its slot's pool: no per-template weight)")
    served = sum(1 for n in per if traffic[n])
    print(f"templates drawn at least once: {served} of {len(per)}; templates that can make no module slot "
          f"(no tier or format a slot asks): {sum(1 for n in per if not can.get(n))}")
    rows = []
    total = sum(traffic.values()) or 1
    stotal = sum(set_traffic.values()) or 1
    for f, ns in fams.items():
        if not any(per[n]["word"] for n in ns):
            continue
        draws = sum(traffic[n] for n in ns)
        word_draws = sum(traffic[n] * per[n]["labelled"] / max(per[n]["draws"], 1) for n in ns)
        rows.append({"family": f, "topic": per[ns[0]]["topic"], "templates": len(ns),
                     "word_per_1000": round(1000 * word_draws / total, 2),
                     "word_templates": sum(per[n]["word"] for n in ns),
                     "per_1000_module_items": round(1000 * draws / total, 2),
                     "per_section": round(44 * draws / total, 3),
                     "per_1000_practice_items": round(1000 * sum(set_traffic[n] for n in ns) / stotal, 2),
                     "situations": fam_sit.get(f, 0)})
    rows.sort(key=lambda r: -r["word_per_1000"])
    print(f"families by word-problem module traffic (word-problem items per 1,000 module items, all items per "
          f"1,000, per 44-question section, items per 1,000 in one-topic practice sets, templates, distinct "
          f"actors now); top {top}:")
    for r in rows[:top]:
        print(f"  {r['family']:42s} {r['topic'][:26]:26s} {r['word_per_1000']:6.2f} {r['per_1000_module_items']:6.2f} "
              f"{r['per_section']:5.2f} {r['per_1000_practice_items']:6.2f} {r['templates']:3d} {r['situations']:3d}")
    share = sum(r["word_per_1000"] for r in rows[:top]) / 10
    allw = sum(r["word_per_1000"] for r in rows) / 10
    print(f"word problems are {allw:.1f}% of module items; the top {top} families carry {share:.1f}% of module "
          f"items ({100 * share / max(allw, 1e-9):.0f}% of the word problems)")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--sittings", type=int, default=120)
    ap.add_argument("--sets", type=int, default=60)
    ap.add_argument("--journeys", type=int, default=40, help="learners who sit 5 sections in a row")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--json")
    ap.add_argument("--templates", action="store_true", help="print every word-problem template's labels")
    a = ap.parse_args()
    t0 = time.time()
    per = bank(a.seeds)
    summary = report_bank(per, a.top)
    if a.templates:
        for n, p in sorted(per.items()):
            if p["word"]:
                print(f"  {n:46s} {p['labelled']:2d}/{p['draws']:2d} "
                      + ", ".join(f"{k} {v}" for k, v in p["actors"].most_common()))
    view = sittings(a.sittings)
    trips = journeys(a.journeys)
    sets = practice_sets(a.sets)
    rows = report_serving(per, view["traffic"], view["modules"], sets["traffic"],
                          summary["actors"]["family_distinct"], a.top)
    print(f"\ndone in {time.time() - t0:.0f} s")
    if a.json:
        blob = {"summary": summary, "view": view["paths"], "journeys": trips, "sets": sets["sets"],
                "families": rows, "traffic": dict(view["traffic"]),
                "templates": {n: {**p, "actors": dict(p["actors"]), "kinds": dict(p["kinds"])}
                              for n, p in per.items()}}
        pathlib.Path(a.json).write_text(json.dumps(blob, indent=1, default=str))
    return 0


if __name__ == "__main__":
    assert situation("A farmer sprays liquid fertilizer on 3 fields.")[0] == "farm"
    assert situation("A circle has a diameter of 70 centimeters.")[0] is None
    assert situation("The box plot summarizes the data.")[0] is None
    assert situation("A company sells 3 phones.")[0] == "phone"
    assert family("lin.model_equation_alt2") == "lin.model_equation"
    sys.exit(main())
