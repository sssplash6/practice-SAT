"""The automated checks on the scenario library (design note section 3.7). Run before handing anything in:

  SATF_EMAIL_ONLY=0 PYTHONPATH=. nice -n 19 .venv/bin/python -m satbank.scenarios.check [--structure S] [--file F]
  ... -m satbank.scenarios.check --freeze s1      (lead only: record the digests of a wave that ships)

Exit 0 and "scenarios: ok" means every check passed. Each failure names the case and what is wrong.

  schema    unique ids with the structure's prefix, a known wave, structure and domain, every role and text slot
            the CONTRACT asks for, placeholders that are roles, official model ids that exist, a note
  ranges    lo < hi, the step divides the span, whole counts are whole, money is whole cents, every kind known
            and every range inside its kind's outer bounds (plausible.py or the file's NEW_KINDS), a rate names
            its `per` unit in the text
  derived   the structure's own formula at every corner of the ranges: no failure, nothing negative, inside limits
  wording   every slot rendered at the corners and at 1 where 1 is in range: no em dash, no double space, no
            leftover brace, no "1 feet" and no "3 foot", a or an by sound, sentences and phrases shaped as the
            contract says, no "pi" as a word, no brand, no sensitive topic, variable letters that are not words
  diversity per structure: no domain above 15% and no repeated actor above 3% (from 40 cases), no setup that
            is a near copy of another (word overlap above 0.7), the bank's crowded scenes at most 10%
  official  no 9-word run of a rendered setup (numbers flattened) appears in an official SAT stem
  frozen    a shipped wave's cases are unchanged (frozen.json)
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import pathlib
import re
import sys
from collections import Counter
from fractions import Fraction as F

from . import DOMAINS, ORIGIN, STRUCTURES, WAVES, Qty, Var, all_cases, new_kinds, placeholders
from . import plausible as P
from . import units as U
from .names import NAMES
from .render import corners, render_slots

ROOT = pathlib.Path(__file__).resolve().parents[2]
FROZEN = pathlib.Path(__file__).with_name("frozen.json")
SENTENCE_SLOTS = {"setup", "limit_def", "total_def"}
TEMPLATE_PLACEHOLDERS = {"name"}
NOT_NEGATIVE_EXEMPT = {"slope", "angle"}
BAD_LETTERS = {"a", "A", "I", "O", "o", "l", "e"}
BRANDS = {"Amazon", "Walmart", "Costco", "Starbucks", "McDonald", "Nike", "Google", "Netflix", "Uber", "Lyft",
          "Tesla", "Coca", "Pepsi", "Disney", "iPhone", "Samsung", "Spotify", "YouTube", "Instagram", "TikTok",
          "Facebook", "Target", "Home Depot", "IKEA", "Lego", "LEGO"}
SENSITIVE = re.compile(r"\b(gun|guns|rifle|weapon|alcohol|beer|wine|liquor|casino|gambl\w*|lottery|cigarette\w*|"
                       r"vap(e|ing)|drugs?|killed|death|dead|war|church|mosque|temple|religio\w*|election\w*|"
                       r"democrat\w*|republican\w*|diet pill\w*)\b", re.I)
PI_WORD = re.compile(r"(?<![A-Za-z])pi(?![A-Za-z])")
CROWDED = re.compile(r"\b(school|student|farm|farmer|garden|gardener|city|town)\b", re.I)
EM = "\u2014"


def _f(v) -> F:
    return F(str(v)) if isinstance(v, (str, float)) else F(v)


def _models() -> set[str]:
    ids = set()
    for f in glob.glob(str(ROOT / "material/transcripts/*.json")):
        slug = pathlib.Path(f).stem
        ids |= {f"{slug}/{it['id']}" for it in json.loads(pathlib.Path(f).read_text())["items"]}
    bb = ROOT / "material/bluebook/transcript.json"
    if bb.exists():
        ids |= {f"bluebook/{it['id']}" for it in json.loads(bb.read_text())["items"]}
    return ids


def _flat(text: str) -> list[str]:
    return re.sub(r"\$?\d[\d,.]*%?", "#", text.lower()).replace(".", " ").replace(",", " ").split()


def _official_shingles(n: int = 9) -> set[tuple]:
    out = set()
    paths = glob.glob(str(ROOT / "material/transcripts/*.json")) + [str(ROOT / "material/bluebook/transcript.json")]
    for f in paths:
        p = pathlib.Path(f)
        if not p.exists():
            continue
        for it in json.loads(p.read_text())["items"]:
            w = _flat(it.get("stem") or "")
            out |= {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    return out


def _plural_res():
    ones = sorted({u.one for u in U.UNITS.values() if u.one and u.one != u.many}, key=len, reverse=True)
    manys = sorted({u.many for u in U.UNITS.values() if u.many and u.one != u.many}, key=len, reverse=True)
    after_one = re.compile(r"(?<![\d.,])1 (" + "|".join(map(re.escape, manys)) + r")\b")
    after_many = re.compile(r"(?<![\d.,])((?:\d[\d,]*)?\.?\d+) (" + "|".join(map(re.escape, ones)) + r")\b(?!-)")
    return after_one, after_many


AFTER_ONE, AFTER_MANY = _plural_res()
ARTICLE = re.compile(r"\b([Aa]n?) (\$?[A-Za-z0-9][\w,.-]*)")


def digest(case) -> str:
    return hashlib.sha1(repr(case).encode()).hexdigest()[:16]


def kind_bounds(kind: str):
    if kind in P.BOUNDS:
        return P.bounds(kind)
    nk = new_kinds()
    if kind in nk:
        unit, lo, hi, note = nk[kind][:4]
        return unit, _f(lo), _f(hi), note
    return None


def in_kind(value: F, unit: str, kind: str, per: str | None = None) -> bool:
    b = kind_bounds(kind)
    ku, lo, hi, _ = b
    if per and f"{unit} per {per}" in U.UNITS and " per " in ku:
        unit = f"{unit} per {per}"                       # 12 miles per hour against a speed kind
    if ku != unit:
        try:
            value = U.convert(value, unit, ku)
        except ValueError:
            return False
    return lo <= value <= hi


class Report:
    def __init__(self):
        self.bad: list[str] = []

    def __call__(self, case_id: str, msg: str):
        self.bad.append(f"{case_id}: {msg}")


def check_case(case, fail: Report, models: set[str], shingles: set[tuple]) -> None:
    c = STRUCTURES.get(case.structure)
    cid = case.id
    # ---- schema
    if c is None:
        return fail(cid, f"unknown structure {case.structure!r}")
    if not re.fullmatch(rf"{c.prefix}\.[a-z0-9_]+\.[a-z0-9_]+", cid):
        fail(cid, f"id must look like {c.prefix}.<scene>.<thing> in lower case")
    if case.since not in WAVES:
        fail(cid, f"wave {case.since!r} is not in {WAVES}")
    if case.domain not in DOMAINS:
        fail(cid, f"domain {case.domain!r} is not one of {DOMAINS}")
    for r in c.roles:
        if r not in case.roles:
            fail(cid, f"missing role {r!r}")
    for r, role in case.roles.items():
        if not isinstance(role, (Qty, Var)):
            fail(cid, f"role {r} is not a Qty or a Var")
    for slot in c.text:
        if not case.text.get(slot, "").strip():
            fail(cid, f"missing text slot {slot!r}")
    for slot, text in case.text.items():
        for ph in placeholders(text):
            role = case.roles.get(ph)
            if ph in TEMPLATE_PLACEHOLDERS:
                continue
            if role is None:
                fail(cid, f"slot {slot} has {{{ph}}}, which is not a role")
            elif not role.grid() and ph not in _derived_names(case):
                fail(cid, f"slot {slot} prints {{{ph}}}, a role with no range that the structure does not derive")
    if not case.model:
        fail(cid, "model: name the official SAT items this follows")
    for m in case.model:
        if m not in models:
            fail(cid, f"model id {m!r} is not in material/transcripts or the Bluebook transcript")
    if len(case.note.strip()) < 15:
        fail(cid, "note: say where the ranges come from")
    if not re.match(r"(a|an|the) [a-z]", case.actor):
        fail(cid, f"actor {case.actor!r} should start with a, an or the, in lower case")
    letters = [role.letter for role in case.roles.values() if isinstance(role, Var) and role.letter]
    for L in letters:
        if L in BAD_LETTERS or len(L) != 1:
            fail(cid, f"variable letter {L!r} reads as a word or a digit; pick another")
    if len(letters) != len(set(letters)):
        fail(cid, "two roles share a variable letter")
    # ---- ranges
    for r, role in case.roles.items():
        try:
            U.unit(role.unit)
        except KeyError as exc:
            fail(cid, f"role {r}: {exc.args[0]}")
            continue
        if not isinstance(role, Qty) and role.lo is None:
            continue
        lo, hi, step = _f(role.lo), _f(role.hi), _f(role.step)
        if not lo < hi or step <= 0:
            fail(cid, f"role {r}: needs lo < hi and a positive step")
            continue
        if ((hi - lo) / step).denominator != 1:
            fail(cid, f"role {r}: the step {step} does not divide {lo} to {hi}")
        if len(role.grid()) > 5000:
            fail(cid, f"role {r}: more than 5,000 values; use a coarser step")
        if (role.whole or role.unit == "count") and (lo.denominator != 1 or step.denominator != 1):
            fail(cid, f"role {r}: a count must be whole")
        if role.unit == "dollar" and ((lo * 100).denominator != 1 or (step * 100).denominator != 1):
            fail(cid, f"role {r}: money must be whole cents")
        if isinstance(role, Qty) and not role.kind:
            fail(cid, f"role {r}: a printed quantity needs a kind")
        if role.kind:
            b = kind_bounds(role.kind)
            if b is None:
                fail(cid, f"role {r}: kind {role.kind!r} is in neither plausible.py nor the file's NEW_KINDS")
            elif not (in_kind(lo, role.unit, role.kind, getattr(role, "per", None))
                      and in_kind(hi, role.unit, role.kind, getattr(role, "per", None))):
                fail(cid, f"role {r}: {lo} to {hi} {role.unit} is outside {role.kind} "
                          f"({b[1]} to {b[2]} {b[0]}: {b[3]})")
        per = getattr(role, "per", None)
        if per:
            word_forms = {per, per + "s", per + "es"}
            try:
                word_forms |= {U.unit(per).one, U.unit(per).many}
            except KeyError:
                pass
            slots = [t for t in case.text.values() if f"{{{r}}}" in t]
            if slots and not any(re.search(rf"\b({'|'.join(map(re.escape, word_forms))})\b", t) for t in slots):
                fail(cid, f"role {r} is a rate per {per}, but its sentence never says per {per}")
    # ---- derived
    cs = corners(case)
    if c.derive and cs:
        for v in cs:
            try:
                d = c.derive(case, v)
            except Exception as exc:                                     # noqa: BLE001
                fail(cid, f"at {_show(v)}: {exc}")
                break
            for k, x in d.items():
                lim = case.limits.get(k)
                if lim is not None and not _f(lim[0]) <= _f(x) <= _f(lim[1]):
                    fail(cid, f"derived {k} = {float(x):,.4g} at {_show(v)} is outside limits {lim}")
                    break
                if k not in NOT_NEGATIVE_EXEMPT and x < 0 and (lim is None or _f(lim[0]) >= 0):
                    fail(cid, f"derived {k} is negative at {_show(v)}")
                    break
    # ---- wording, rendered
    values_sets = list(cs)
    for r, role in case.roles.items():
        g = role.grid()
        if g and F(1) in g and cs:
            values_sets.append({**cs[0], r: F(1)})
    for values in values_sets:
        try:
            out = render_slots(case, values)
        except Exception as exc:                                         # noqa: BLE001
            fail(cid, f"does not render: {exc}")
            return
        for slot, text in out.items():
            _wording(cid, slot, text, fail)
    for slot, text in case.text.items():
        _style(cid, slot, text, fail)
    # ---- official stems
    setup = render_slots(case, cs[0] if cs else {}).get("setup", "")
    w = _flat(setup)
    for i in range(len(w) - 8):
        if tuple(w[i:i + 9]) in shingles:
            fail(cid, f"setup repeats an official stem's words: \"{' '.join(w[i:i + 9])}\"; reword it")
            break


def _derived_names(case) -> set[str]:
    c = STRUCTURES[case.structure]
    cs = corners(case)
    try:
        return set(c.derive(case, cs[0])) if c.derive and cs else set()
    except Exception:                                                     # noqa: BLE001
        return set()


def _show(v: dict) -> str:
    return ", ".join(f"{k}={float(x):g}" for k, x in v.items())


def _wording(cid, slot, text, fail):
    if EM in text:
        fail(cid, f"{slot}: em dash")
    if "  " in text:
        fail(cid, f"{slot}: double space")
    if "{" in text or "}" in text:
        fail(cid, f"{slot}: a brace is left in the text")
    m = AFTER_ONE.search(text)
    if m:
        fail(cid, f"{slot}: \"{m.group(0)}\" (singular after 1)")
    m = AFTER_MANY.search(text)
    if m and F(m.group(1).replace(",", "")) != 1:
        fail(cid, f"{slot}: \"{m.group(0)}\" (plural after anything but 1)")
    for m in ARTICLE.finditer(text):
        art, nxt = m.group(1).lower(), m.group(2)
        if nxt.lower() in ("few", "lot", "total", "one-time"):
            continue
        want = U.an(nxt)
        if art != want:
            fail(cid, f"{slot}: \"{m.group(0)}\" should be \"{want} {nxt}\"")


def _style(cid, slot, text, fail):
    if PI_WORD.search(text):
        fail(cid, f"{slot}: 'pi' as a word reads as the number pi")
    for b in BRANDS:
        if re.search(rf"\b{re.escape(b)}\b", text):
            fail(cid, f"{slot}: brand name {b!r}")
    m = SENSITIVE.search(text)
    if m:
        fail(cid, f"{slot}: {m.group(0)!r} is not an SAT topic")
    if slot in SENTENCE_SLOTS:
        if not text[:1].isupper() and not text.startswith("{"):
            fail(cid, f"{slot} is a sentence: start with a capital")
        if not text.rstrip().endswith("."):
            fail(cid, f"{slot} is a sentence: end with a period")
    else:
        if text.rstrip().endswith((".", "?")):
            fail(cid, f"{slot} is a phrase the template places in its own sentence: no final period")
    for word in re.findall(r"(?<=[a-z,] )[A-Z][a-z]+", text):
        if word not in NAMES and word not in ALLOWED_PROPER:
            fail(cid, f"{slot}: {word!r}: a person's name must come from names.py through {{name}}, and a place "
                      "name is best avoided (or ask the lead to allow it)")


ALLOWED_PROPER = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                  "November", "December", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
                  "Sunday", "Fahrenheit", "Celsius", "Earth", "Moon", "Sun", "Spanish", "French", "English",
                  "Chinese", "Arabic"}


def check_structure(name: str, cases: list, fail: Report) -> None:
    n = len(cases)
    if n >= 40:
        for dom, k in Counter(c.domain for c in cases).items():
            if k > 0.15 * n:
                fail(name, f"domain {dom} holds {k} of {n} cases (at most 15%)")
        cap = max(1, int(0.03 * n))
        for actor, k in Counter(c.actor for c in cases).items():
            if k > cap:
                fail(name, f"actor {actor!r} appears in {k} cases (at most {cap})")
        crowded = [c.id for c in cases if CROWDED.search(c.actor + " " + c.scene)]
        if len(crowded) > 0.10 * n:
            fail(name, f"{len(crowded)} of {n} cases use the bank's crowded scenes (school, farm, garden, city, "
                       f"town); at most 10%")
    sets = [(c.id, set(_flat(c.text.get("setup", "")))) for c in cases]
    for i, (a, wa) in enumerate(sets):
        for b, wb in sets[i + 1:]:
            if wa and wb and len(wa & wb) / len(wa | wb) > 0.7:
                fail(a, f"setup is a near copy of {b}'s")


def check_frozen(cases: dict, fail: Report) -> None:
    if not FROZEN.exists():
        return
    frozen = json.loads(FROZEN.read_text())
    now = {c.id: digest(c) for cs in cases.values() for c in cs}
    for wave, ids in frozen.items():
        for cid, d in ids.items():
            if cid not in now:
                fail(cid, f"was shipped in {wave} and is gone (a shipped case is never removed)")
            elif now[cid] != d:
                fail(cid, f"was shipped in {wave} and has changed (add a new case instead)")


def run(structure: str | None = None, file: str | None = None) -> int:
    cases = all_cases()
    fail = Report()
    seen = Counter(cid for cid, origins in ORIGIN.items() for _ in origins)
    for cid, k in seen.items():
        if k > 1:
            fail(cid, f"defined {k} times ({', '.join(ORIGIN[cid])})")
    models, shingles = _models(), _official_shingles()
    for kind, v in new_kinds().items():
        unit, lo, hi, note, origin = v
        try:
            U.unit(unit)
        except KeyError:
            fail(kind, f"NEW_KINDS in {origin}: unknown unit {unit!r}")
        if not _f(lo) < _f(hi) or len(note) < 15:
            fail(kind, f"NEW_KINDS in {origin}: needs lo < hi and a note on where the bounds come from")
        if kind in P.BOUNDS:
            fail(kind, f"NEW_KINDS in {origin}: already in plausible.py; use it")
    from . import KIND_CLASH
    for clash in KIND_CLASH:            # the later file silently won before (meeting 2026-12-07 review of W9)
        fail("NEW_KINDS", f"one kind, two different bounds: {clash}")
    total = 0
    for s, cs in sorted(cases.items()):
        if structure and s != structure:
            continue
        pick = [c for c in cs if not file or any(o.endswith(file.replace(".py", "").split("/")[-1])
                                                 for o in ORIGIN[c.id])]
        for case in pick:
            check_case(case, fail, models, shingles)
        check_structure(s, cs, fail)
        total += len(pick)
        print(f"  {s:12s} {len(cs):4d} cases in waves {sorted({c.since for c in cs})}")
    check_frozen(cases, fail)
    if new_kinds():
        print("NEW_KINDS for the case reviewer to approve:")
        for k, v in sorted(new_kinds().items()):
            print(f"  {k}: {v[1]} to {v[2]} {v[0]} ({v[3]}) in {v[4]}")
    if fail.bad:
        print("\n".join(fail.bad))
        print(f"scenarios: {len(fail.bad)} problems in {total} cases checked")
        return 1
    print(f"scenarios: ok ({total} cases checked)")
    return 0


def freeze(wave: str) -> int:
    cases = all_cases()
    frozen = json.loads(FROZEN.read_text()) if FROZEN.exists() else {}
    frozen[wave] = {c.id: digest(c) for cs in cases.values() for c in cs if c.since == wave}
    FROZEN.write_text(json.dumps(frozen, indent=1, sort_keys=True) + "\n")
    print(f"froze {len(frozen[wave])} cases of wave {wave}")
    return 0


def selftest() -> int:
    """Inject known faults into a copy of a worked case and prove each is caught."""
    import dataclasses
    base = all_cases()["initial_rate"][0]
    models, shingles = _models(), _official_shingles()
    faults = {
        "em dash": dict(text={**base.text, "setup": base.text["setup"].replace("plus", "plus \u2014")}),
        "1 feet": dict(text={**base.text, "setup": "A yard is 1 feet wide. " + base.text["setup"]}),
        "a/an": dict(text={**base.text, "setup": base.text["setup"].replace("a one-time", "an one-time")
                           .replace("from an equipment", "from a equipment")}),
        "range outside its kind": dict(roles={**base.roles, "rate": Qty("rental", "dollar", 40, 900, 5,
                                                                        kind="rate.hourly.rental", per="hour")}),
        "missing role": dict(roles={k: v for k, v in base.roles.items() if k != "fixed"}),
        "unknown unit": dict(roles={**base.roles, "fixed": Qty("fee", "dollarz", 25, 90, 5, kind="fee.delivery")}),
        "unknown model id": dict(model=("linear_functions/99.99",)),
        "brand": dict(text={**base.text, "setup": base.text["setup"] + " It is paid with a Walmart card."}),
        "official copy": dict(text={**base.text, "setup": "A store sells two different-sized containers of a "
                                    "certain yogurt, and its sales totaled $12."}),
    }
    worst = 0
    for what, change in faults.items():
        bad = dataclasses.replace(base, **change)
        r = Report()
        try:
            check_case(bad, r, models, shingles)
        except Exception as exc:                                         # noqa: BLE001
            r.bad.append(f"raised {exc}")
        print(f"  {'ok  ' if r.bad else 'FAIL'} {what}: {r.bad[0] if r.bad else 'not caught'}")
        worst |= not r.bad
    return int(worst)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--structure")
    ap.add_argument("--file", help="check only the cases defined in this cases/ module (diversity still uses all)")
    ap.add_argument("--freeze", help="lead only: record the digests of this wave in frozen.json")
    a = ap.parse_args()
    sys.exit(freeze(a.freeze) if a.freeze else run(a.structure, a.file))
